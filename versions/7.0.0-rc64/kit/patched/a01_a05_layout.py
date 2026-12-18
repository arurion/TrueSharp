#!/usr/bin/env python3
"""A01/A05 layout-variation comparison (reference-model scope).

Spec draft 5.2: physical layout choices (table order, padding, checksum
placement, ...) must not change acceptance, resource-limit diagnostics, or
generated-code semantics, as long as the layout conforms to the external
spec and preserves semantic equivalence. Byte identity is NOT guaranteed.

This script extends a01_a05_two_impl.py (table order / constant encoding)
with the remaining layout axes named there as FAIL:

  1. padding amount (gaps between tables, trailing padding, unaligned gap)
  2. checksum placement (checkSumAdjustment zero/wrong, directory checksums
     zero/corrupt, sfnt search fields zero)
  3. cmap encoding-record order / GPOS lookup order / GPOS subtable order
  4. shared-helper real size differences (canonical accounting vs real size,
     compact vs inflated helper bytecode with identical semantics)

Method: take a Modify Profile keep-append output (DejaVuSans) as the base
font, rewrite the sfnt container with a small independent raw writer
(directory, offsets, padding, checksums recomputed by hand), and compare
acceptance (modify_proto.open_input + make_plan), first diagnostic,
semantic snapshot (table bytes except head.checkSumAdjustment, cmap
mapping, GPOS feature->lookup contents, maxp, glyph order), FreeType load,
OTS acceptance, and HarfBuzz shaping where relevant.

Known limitations are printed as FAIL lines and in the report; they are not
counted as PASS. A check that violates the profile expectation (e.g.
directory checksum mismatch must be TH070 per modify-profile.md; checksum
verification is implemented in modify_proto.open_input) is a real FAIL and
makes the exit code nonzero.
"""
from __future__ import annotations

import ctypes
import hashlib
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REV = HERE.parent.parent
sys.path.insert(0, str(REV / "modify"))
import modify_proto as mp  # noqa: E402

RESULTS: list[tuple[str, bool, str]] = []
LIMITATIONS: list[str] = []


def record(name: str, ok: bool, detail: str = "") -> None:
    RESULTS.append((name, ok, detail))
    print(f"{'PASS' if ok else 'FAIL'}: {name}" + (f" ({detail})" if detail else ""))


# --- raw sfnt writer (independent of fontTools save) ------------------------

def table_checksum(data: bytes) -> int:
    pad = (-len(data)) % 4
    data = data + b"\0" * pad
    total = 0
    for (word,) in struct.iter_unpack(">I", data):
        total = (total + word) & 0xFFFFFFFF
    return total


def parse_sfnt(data: bytes) -> tuple[bytes, list[str], dict[str, bytes]]:
    sfnt = data[:4]
    num = struct.unpack(">H", data[4:6])[0]
    order: list[str] = []
    tables: dict[str, bytes] = {}
    for i in range(num):
        off = 12 + 16 * i
        tag = data[off:off + 4].decode("latin-1")
        _cs, offset, length = struct.unpack(">III", data[off + 4:off + 16])
        order.append(tag)
        tables[tag] = data[offset:offset + length]
    return sfnt, order, tables


def build_sfnt(sfnt: bytes, order: list[str], tables: dict[str, bytes],
               pad_before: dict[str, int] | None = None,
               trailing: int = 0,
               checksum_mode: str = "correct",
               search_zero: bool = False,
               align: bool = True) -> bytes:
    """Rebuild an sfnt container from raw table bytes.

    checksum_mode: correct | adj_zero | adj_wrong | dir_zero | dir_corrupt
    (dir_corrupt flips the GPOS directory checksum only).
    """
    pad_before = pad_before or {}
    num = len(order)
    header_len = 12 + 16 * num
    offsets: dict[str, int] = {}
    body = bytearray()
    pos = header_len
    for tag in order:
        extra = pad_before.get(tag, 0)
        if extra:
            body += b"\0" * extra
            pos += extra
        if align and pos % 4:
            gap = 4 - pos % 4
            body += b"\0" * gap
            pos += gap
        offsets[tag] = pos
        blob = bytearray(tables[tag])
        if tag == "head":
            blob[8:12] = b"\0\0\0\0"  # checkSumAdjustment, filled below
        body += blob
        pos += len(blob)
    body += b"\0" * trailing

    if search_zero:
        search_range = entry_selector = range_shift = 0
    else:
        import math
        entry_selector = int(math.floor(math.log2(num))) if num else 0
        search_range = 16 * (2 ** entry_selector)
        range_shift = 16 * num - search_range
    header = bytearray()
    header += sfnt
    header += struct.pack(">HHHH", num, search_range, entry_selector, range_shift)
    for tag in order:
        blob = bytearray(tables[tag])
        if tag == "head":
            blob[8:12] = b"\0\0\0\0"
        cs = table_checksum(bytes(blob))
        if checksum_mode == "dir_zero":
            cs = 0
        elif checksum_mode == "dir_corrupt" and tag == "GPOS":
            cs ^= 0xDEADBEEF
        header += tag.encode("latin-1")
        header += struct.pack(">III", cs, offsets[tag], len(tables[tag]))

    font = bytearray(header + body)
    # checkSumAdjustment: whole font (adjustment zero) must sum to 0xB1B0AFBA
    whole = table_checksum(bytes(font))
    adjustment = (0xB1B0AFBA - whole) & 0xFFFFFFFF
    if checksum_mode == "adj_zero":
        adjustment = 0
    elif checksum_mode == "adj_wrong":
        adjustment = (adjustment + 1) & 0xFFFFFFFF
    head_off = offsets["head"]
    font[head_off + 8:head_off + 12] = struct.pack(">I", adjustment)
    return bytes(font)


# --- table-internal layout rewrites -----------------------------------------

def cmap_reorder(cmap: bytes, perm: list[int]) -> bytes:
    """Permute cmap encoding records; subtable bytes unchanged."""
    version, num = struct.unpack(">HH", cmap[:4])
    records = []
    for i in range(num):
        off = 4 + 8 * i
        plat, enc, sub_off = struct.unpack(">HHI", cmap[off:off + 8])
        records.append((plat, enc, cmap[sub_off:]))
    # subtable extents: from each offset to the next distinct offset / EOF
    offs = sorted({struct.unpack(">I", cmap[4 + 8 * i + 4:4 + 8 * i + 8])[0]
                   for i in range(num)})
    extents = {}
    for j, o in enumerate(offs):
        end = offs[j + 1] if j + 1 < len(offs) else len(cmap)
        extents[o] = cmap[o:end]
    records = []
    for i in range(num):
        off = 4 + 8 * i
        plat, enc, sub_off = struct.unpack(">HHI", cmap[off:off + 8])
        records.append((plat, enc, extents[sub_off]))
    out = bytearray(struct.pack(">HH", version, num))
    body = bytearray()
    base = 4 + 8 * num
    seen: dict[bytes, int] = {}
    rec_bytes = []
    for idx in perm:
        plat, enc, sub = records[idx]
        if sub not in seen:
            seen[sub] = base + len(body)
            body += sub
        rec_bytes.append(struct.pack(">HHI", plat, enc, seen[sub]))
    for rb in rec_bytes:
        out += rb
    out += body
    return bytes(out)


def gpos_lookup_permute(gpos: bytes, perm: list[int]) -> bytes:
    """Permute GPOS LookupList order; remap Feature lookup indices.

    Lookup data itself stays in place; only the LookupList offset array and
    Feature.LookupListIndex entries are rewritten.
    """
    out = bytearray(gpos)
    _maj, _min, _script_off, feature_off, lookup_off = struct.unpack(
        ">HHHHH", gpos[:10])
    n_lookups = struct.unpack(">H", gpos[lookup_off:lookup_off + 2])[0]
    assert len(perm) == n_lookups
    old_offsets = [struct.unpack(
        ">H", gpos[lookup_off + 2 + 2 * i:lookup_off + 4 + 2 * i])[0]
        for i in range(n_lookups)]
    # new index j holds old lookup perm[j]
    for j in range(n_lookups):
        struct.pack_into(">H", out, lookup_off + 2 + 2 * j, old_offsets[perm[j]])
    inv = {old: new for new, old in enumerate(perm)}
    n_features = struct.unpack(">H", gpos[feature_off:feature_off + 2])[0]
    for i in range(n_features):
        rec = feature_off + 2 + 6 * i
        feat_rel = struct.unpack(">H", gpos[rec + 4:rec + 6])[0]
        feat = feature_off + feat_rel
        count = struct.unpack(">H", gpos[feat + 2:feat + 4])[0]
        for k in range(count):
            pos = feat + 4 + 2 * k
            old_idx = struct.unpack(">H", gpos[pos:pos + 2])[0]
            struct.pack_into(">H", out, pos, inv[old_idx])
    return bytes(out)


def gpos_subtable_reverse(gpos: bytes, lookup_index: int) -> bytes:
    """Reverse subtable order inside one GPOS lookup (offsets only)."""
    out = bytearray(gpos)
    lookup_off = struct.unpack(">H", gpos[8:10])[0]
    rel = struct.unpack(
        ">H", gpos[lookup_off + 2 + 2 * lookup_index:
                   lookup_off + 4 + 2 * lookup_index])[0]
    lookup = lookup_off + rel
    _type, _flag, count = struct.unpack(">HHH", gpos[lookup:lookup + 6])
    offs = [struct.unpack(">H", gpos[lookup + 6 + 2 * i:lookup + 8 + 2 * i])[0]
            for i in range(count)]
    for i, o in enumerate(reversed(offs)):
        struct.pack_into(">H", out, lookup + 6 + 2 * i, o)
    return bytes(out)


# --- semantic snapshot -------------------------------------------------------

def freetype_load(path: Path) -> bool:
    ft = ctypes.CDLL("libfreetype.so.6")
    lib = ctypes.c_void_p()
    if ft.FT_Init_FreeType(ctypes.byref(lib)) != 0:
        return False
    face = ctypes.c_void_p()
    err = ft.FT_New_Face(lib, str(path).encode(), 0, ctypes.byref(face))
    if err != 0:
        ft.FT_Done_FreeType(lib)
        return False
    ok = ft.FT_Set_Pixel_Sizes(face, 0, 16) == 0
    ok = ok and ft.FT_Load_Char(face, 0x41, 0) == 0
    ok = ok and ft.FT_Load_Char(face, 0x41, 0x80) == 0  # PEDANTIC
    ft.FT_Done_Face(face)
    ft.FT_Done_FreeType(lib)
    return ok


OTS = REV / "kit" / "tools" / "ots-build" / "build" / "ots-sanitize"
HB_PY = REV.parent / "audit-rc64-pre6" / "repro" / "venv" / "bin" / "python"


def ots_accept(path: Path) -> bool | None:
    if not OTS.exists():
        return None
    r = subprocess.run([str(OTS), str(path)], capture_output=True)
    return r.returncode == 0


def hb_shape(paths: list[Path]) -> list[str] | None:
    if not HB_PY.exists():
        return None
    code = (
        "import uharfbuzz as hb,sys\n"
        "for p in sys.argv[1:]:\n"
        "    font=hb.Font(hb.Face(open(p,'rb').read()))\n"
        "    out=[]\n"
        "    for text in ['AV kerning 123','fi office','e\\u0301a\\u0308']:\n"
        "        buf=hb.Buffer(); buf.add_str(text)\n"
        "        buf.guess_segment_properties(); hb.shape(font,buf)\n"
        "        out.append([(i.codepoint,p.x_advance,p.x_offset,p.y_offset)"
        " for i,p in zip(buf.glyph_infos,buf.glyph_positions)])\n"
        "    print(repr(out))\n"
    )
    r = subprocess.run([str(HB_PY), "-c", code] + [str(p) for p in paths],
                       capture_output=True, text=True)
    if r.returncode != 0:
        return None
    return r.stdout.strip().splitlines()


def snapshot(path: Path) -> dict:
    """Acceptance + first diagnostic + semantic content of a font file."""
    data = path.read_bytes()
    _sfnt, order, tables = parse_sfnt(data)
    snap: dict = {"whole_checksum": table_checksum(data)}
    try:
        font = mp.open_input(path)
    except mp.ModifyError as e:
        snap["accept"] = e.code
        return snap
    snap["accept"] = "OK"
    payload = mp.Payload(fpgm=b"\xb0\x08\x2c\x2d", prep=b"\x4d",
                         cvt=[1, -2], new_functions=1, new_storage=4)
    try:
        plan = mp.make_plan(font, mp.ModifyConfig(), payload)
        snap["plan"] = (plan.base_fdef, plan.base_cvt, plan.base_storage)
    except mp.ModifyError as e:
        snap["plan"] = e.code
    for label, kw in [("A", dict(name="A")), ("U+3042", dict(unicode_cp=0x3042)),
                      ("U+10FFFF", dict(unicode_cp=0x10FFFF))]:
        try:
            snap[f"resolve:{label}"] = mp.resolve_glyph(font, **kw)
        except mp.ModifyError as e:
            snap[f"resolve:{label}"] = e.code
    snap["upem"] = font["head"].unitsPerEm
    snap["numGlyphs"] = font["maxp"].numGlyphs
    snap["maxStorage"] = font["maxp"].maxStorage
    snap["maxFunctionDefs"] = font["maxp"].maxFunctionDefs
    snap["glyph_order"] = hashlib.sha256(
        "\0".join(font.getGlyphOrder()).encode()).hexdigest()[:16]
    best = font.getBestCmap()
    snap["cmap_best"] = hashlib.sha256(
        repr(sorted(best.items())).encode()).hexdigest()[:16]
    # GPOS canonical: feature tag -> multiset of lookup contents (raw bytes
    # of each lookup via fontTools compile of the lookup object is unstable,
    # so use lookup type + subtable formats + coverage glyph sets).
    gpos = font["GPOS"].table
    lookups = []
    for lk in gpos.LookupList.Lookup:
        subs = []
        for st in lk.SubTable:
            cov = getattr(st, "Coverage", None)
            glyphs = tuple(sorted(cov.glyphs)) if cov is not None else ()
            subs.append((st.Format, glyphs))
        lookups.append((lk.LookupType, tuple(sorted(subs))))
    snap["gpos_lookups_multiset"] = hashlib.sha256(
        repr(sorted(lookups)).encode()).hexdigest()[:16]
    feat_map = sorted(
        (r.FeatureTag, tuple(sorted(lookups[i] for i in r.Feature.LookupListIndex)))
        for r in gpos.FeatureList.FeatureRecord)
    snap["gpos_feature_map"] = hashlib.sha256(
        repr(feat_map).encode()).hexdigest()[:16]
    # raw table bytes, head checkSumAdjustment zeroed; cmap/GPOS excluded
    # here because their internal order is the variable under test (their
    # semantics are covered by cmap_best / gpos_* above).
    digests = {}
    for tag in order:
        if tag in ("cmap", "GPOS"):
            continue
        blob = bytearray(tables[tag])
        if tag == "head":
            blob[8:12] = b"\0\0\0\0"
        digests[tag] = hashlib.sha256(bytes(blob)).hexdigest()[:16]
    snap["table_digests"] = digests
    snap["freetype"] = freetype_load(path)
    snap["ots"] = ots_accept(path)
    return snap


SEMANTIC_KEYS = ["accept", "plan", "resolve:A", "resolve:U+3042",
                 "resolve:U+10FFFF", "upem", "numGlyphs", "maxStorage",
                 "maxFunctionDefs", "glyph_order", "cmap_best",
                 "gpos_lookups_multiset", "gpos_feature_map",
                 "table_digests", "freetype"]


def semantic_equal(a: dict, b: dict) -> tuple[bool, str]:
    diffs = [k for k in SEMANTIC_KEYS if a.get(k) != b.get(k)]
    return (not diffs, ",".join(diffs))


# --- shared-helper real-size accounting -------------------------------------

# Canonical quantitative values from spec draft 5.2 helper table.
# size is the measured kit FDEF length (helper_size_audit.py); peak is
# the normative upper bound (bitop corrected 4->5 by measurement),
# storage/depth normative. schrage leaf realisation 3577B/depth1/peak4 (895B claim withdrawn; optional variant disabled)
# (no matching kit realisation).
HELPERS = {
    "tdiv_pos":    dict(size=2599, peak=6, storage=8, depth=1),
    "signed_tdiv": dict(size=395, peak=6, storage=17, depth=2),
    "signed_mod":  dict(size=390, peak=7, storage=18, depth=2),
    "schrage":     dict(size=284, peak=6, storage=12, depth=2),
    "mod_mul_div": dict(size=5099, peak=7, storage=17, depth=2),
    "lerp32":      dict(size=936, peak=8, storage=39, depth=3),
    "bitop":       dict(size=4528, peak=5, storage=12, depth=1),
    "shl":         dict(size=422, peak=4, storage=4, depth=1),
    "ashr":        dict(size=3556, peak=64, storage=10, depth=1),
    "cast_px":     dict(size=879, peak=7, storage=28, depth=3),
    "cast_funits": dict(size=497, peak=8, storage=27, depth=3),
    "tz":          dict(size=226, peak=3, storage=0, depth=12),
}


def diagnose(user_fpgm: int, helpers: list[str], user_depth: int,
             storage_base: int, real_sizes: dict[str, int] | None = None,
             use_real: bool = False) -> str:
    """Resource diagnosis. Canonical mode ignores real helper sizes (spec
    5.2: optional helper variants disabled, diagnosis by canonical
    accounting); use_real=True is the counterfactual for comparison."""
    total = user_fpgm
    for h in helpers:
        total += (real_sizes or {}).get(h, HELPERS[h]["size"]) if use_real \
            else HELPERS[h]["size"]
    if total > 65535:
        return "TH111"
    depth = user_depth + max((HELPERS[h]["depth"] for h in helpers), default=0)
    if depth > 32:
        return "TH112"
    storage = storage_base + max((HELPERS[h]["storage"] for h in helpers),
                                 default=0)
    if storage > 65535:
        return "TH101"
    return "OK"


def tt_run_helper(body: bytes, arg: int) -> int:
    """Tiny TT stack interpreter subset: PUSHB/PUSHW/POP/ADD/SUB/MUL/CALL
    over a single FDEF body. Semantics check for helper-size variants."""
    stack = [arg]
    i = 0
    while i < len(body):
        op = body[i]
        i += 1
        if 0xB0 <= op <= 0xB7:
            n = op - 0xAF
            stack.extend(body[i:i + n])
            i += n
        elif 0xB8 <= op <= 0xBF:
            n = op - 0xB7
            for k in range(n):
                stack.append(struct.unpack(">h", body[i + 2 * k:i + 2 * k + 2])[0])
            i += 2 * n
        elif op == 0x21:  # POP
            stack.pop()
        elif op == 0x60:  # ADD
            b, a = stack.pop(), stack.pop()
            stack.append(a + b)
        elif op == 0x61:  # SUB
            b, a = stack.pop(), stack.pop()
            stack.append(a - b)
        elif op == 0x63:  # MUL (26.6): (a*b)>>6
            b, a = stack.pop(), stack.pop()
            stack.append((a * b) >> 6)
        elif op == 0x2D:  # ENDF
            break
        else:
            raise ValueError(f"unsupported opcode {op:#x}")
    return stack[-1]


def main() -> int:
    src = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
    if not src.exists():
        record("base font", False, "DejaVuSans.ttf missing (FAIL)")
        return 1
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        base_path = td / "base.ttf"
        payload = mp.Payload(fpgm=b"\xb0\x08\x2c\x2d", prep=b"\x4d",
                             cvt=[1, -2], new_functions=1, new_storage=4)
        mp.modify_file(src, base_path, mp.ModifyConfig(), payload)
        base_data = base_path.read_bytes()
        sfnt, order, tables = parse_sfnt(base_data)
        base = snapshot(base_path)
        record("base: Modify output accepted, whole checksum is magic",
               base["accept"] == "OK" and base["whole_checksum"] == 0xB1B0AFBA,
               f"accept={base['accept']} plan={base.get('plan')} "
               f"ots={base.get('ots')}")

        def variant(name: str, data: bytes, expect_ots: bool | None = True,
                    expect_magic: bool = True) -> Path:
            p = td / f"{name}.ttf"
            p.write_bytes(data)
            snap = snapshot(p)
            eq, diffs = semantic_equal(base, snap)
            ok = eq and data != base_data
            if expect_magic:
                ok = ok and snap["whole_checksum"] == 0xB1B0AFBA
            if expect_ots is not None and snap["ots"] is not None:
                ok = ok and snap["ots"] == expect_ots
            record(name, ok,
                   f"bytes {len(base_data)}->{len(data)} diffs={diffs or '-'} "
                   f"ots={snap['ots']} magic="
                   f"{snap['whole_checksum'] == 0xB1B0AFBA}")
            return p

        # 1. padding amount
        variant("pad: +4 before GPOS",
                build_sfnt(sfnt, order, tables, pad_before={"GPOS": 4}))
        variant("pad: +16 before cmap",
                build_sfnt(sfnt, order, tables, pad_before={"cmap": 16}))
        variant("pad: +100 before glyf",
                build_sfnt(sfnt, order, tables, pad_before={"glyf": 100}))
        variant("pad: +8 before every table",
                build_sfnt(sfnt, order, tables,
                           pad_before={t: 8 for t in order}))
        variant("pad: trailing +64",
                build_sfnt(sfnt, order, tables, trailing=64))
        # unaligned gap: external spec recommends 4-byte alignment; probe
        # acceptance/semantics, do not require OTS acceptance.
        # Characterization probe: semantics/acceptance stay invariant, but
        # unaligned offsets break the checkSumAdjustment word alignment
        # (whole-font magic no longer holds) and OTS rejects the font.
        p_unaligned = variant(
            "pad: unaligned +1 before GPOS (probe: semantics invariant, "
            "magic broken, OTS rejects)",
            build_sfnt(sfnt, order, tables, pad_before={"GPOS": 1},
                       align=False),
            expect_ots=False, expect_magic=False)
        LIMITATIONS.append(
            "unaligned table offsets: accepted by fontTools/FreeType in this "
            f"probe (ots={snapshot(p_unaligned)['ots']}), but OpenType "
            "recommends 4-byte alignment; rc64 layout freedom is limited to "
            "externally conformant layouts, so unaligned output is not "
            "claimed as a permitted variant")

        # 2. checksum placement
        variant("checksum: sfnt search fields zero",
                build_sfnt(sfnt, order, tables, search_zero=True),
                expect_ots=None)
        variant("checksum: checkSumAdjustment zero",
                build_sfnt(sfnt, order, tables, checksum_mode="adj_zero"),
                expect_ots=None, expect_magic=False)
        variant("checksum: checkSumAdjustment wrong (+1)",
                build_sfnt(sfnt, order, tables, checksum_mode="adj_wrong"),
                expect_ots=None, expect_magic=False)
        # Directory checksum mismatch: modify-profile.md says TH070 unless
        # explicitly allowed. modify_proto.open_input verifies checksums.
        for name, mode in [("dir_zero", "dir_zero"),
                           ("dir_corrupt", "dir_corrupt")]:
            p = td / f"checksum_{name}.ttf"
            p.write_bytes(build_sfnt(sfnt, order, tables, checksum_mode=mode))
            snap = snapshot(p)
            record(f"checksum: directory {name} diagnosed TH070 (profile)",
                   snap["accept"] == "TH070",
                   f"actual accept={snap['accept']} ots={snap.get('ots')}")

        # 3. cmap / GPOS subtable order
        n_cmap = struct.unpack(">H", tables["cmap"][2:4])[0]
        tables_cmap_rev = dict(tables)
        tables_cmap_rev["cmap"] = cmap_reorder(
            tables["cmap"], list(reversed(range(n_cmap))))
        p_cmap = variant("cmap: encoding records reversed",
                         build_sfnt(sfnt, order, tables_cmap_rev))
        tables_cmap_rot = dict(tables)
        tables_cmap_rot["cmap"] = cmap_reorder(
            tables["cmap"], [(i + 1) % n_cmap for i in range(n_cmap)])
        variant("cmap: encoding records rotated",
                build_sfnt(sfnt, order, tables_cmap_rot))

        from fontTools.ttLib import TTFont
        n_lookups = len(TTFont(str(base_path))["GPOS"].table.LookupList.Lookup)
        tables_gpos_perm = dict(tables)
        tables_gpos_perm["GPOS"] = gpos_lookup_permute(
            tables["GPOS"], list(reversed(range(n_lookups))))
        p_gpos = variant("GPOS: lookup order reversed + feature remap",
                         build_sfnt(sfnt, order, tables_gpos_perm))
        tables_gpos_sub = dict(tables)
        tables_gpos_sub["GPOS"] = gpos_subtable_reverse(tables["GPOS"], 13)
        p_gsub = variant("GPOS: lookup13 subtable order reversed (6 subs)",
                         build_sfnt(sfnt, order, tables_gpos_sub))
        tables_gpos_sub4 = dict(tables)
        tables_gpos_sub4["GPOS"] = gpos_subtable_reverse(tables["GPOS"], 4)
        variant("GPOS: lookup4 subtable order reversed (2 subs)",
                build_sfnt(sfnt, order, tables_gpos_sub4))
        LIMITATIONS.append(
            "GPOS lookup permutation remaps feature indices but changes the "
            "global lookup application order; invariance is confirmed only "
            "for this font and the shaping samples below. In general a "
            "compiler may only choose orders under which lookups commute; "
            "general semantic equivalence of lookup permutation is not "
            "claimed (FAIL/unproven in general)")

        # HarfBuzz shaping invariance for layout variants
        shaped = hb_shape([base_path, p_cmap, p_gpos, p_gsub])
        if shaped is None:
            record("HarfBuzz shaping invariant across layout variants",
                   False, "uharfbuzz unavailable (FAIL)")
            LIMITATIONS.append("HarfBuzz shaping comparison not run")
        else:
            record("HarfBuzz shaping invariant across layout variants",
                   len(set(shaped)) == 1 and len(shaped) == 4,
                   "texts: AV kerning 123 / fi office / combining marks")

        # 4. shared-helper real size differences
        all_helpers = list(HELPERS)
        canon_total = sum(HELPERS[h]["size"] for h in all_helpers)
        real_half = {h: HELPERS[h]["size"] // 2 for h in all_helpers}
        real_double = {h: HELPERS[h]["size"] * 2 for h in all_helpers}
        # boundary: canonical total exactly at limit / one over
        user_at = 65535 - canon_total
        cases = [
            ("helper: canonical at TH111 boundary, real 0.5x/2x invariant",
             diagnose(user_at, all_helpers, 0, 0, real_half) == "OK"
             and diagnose(user_at, all_helpers, 0, 0, real_double) == "OK"
             and diagnose(user_at + 1, all_helpers, 0, 0, real_half) == "TH111"
             and diagnose(user_at + 1, all_helpers, 0, 0, real_double) == "TH111"),
            ("helper: real-size accounting would flip diagnosis (counterfactual)",
             diagnose(user_at, all_helpers, 0, 0, real_double, use_real=True)
             == "TH111"
             and diagnose(user_at + 1, all_helpers, 0, 0, real_half,
                          use_real=True) == "OK"),
            ("helper: schrage leaf (3577B/depth1) vs canonical (284B/depth2) "
             "TH112 boundary invariant",
             diagnose(0, ["schrage"], 30, 0) == "OK"
             and diagnose(0, ["schrage"], 31, 0) == "TH112"),
            ("helper: storage canonical invariant at TH101 boundary",
             diagnose(0, ["lerp32"], 0, 65535 - 39) == "OK"
             and diagnose(0, ["lerp32"], 0, 65535 - 38) == "TH101"),
        ]
        for name, ok in cases:
            record(name, ok, f"canonical helper total={canon_total}B")
        LIMITATIONS.append(
            "helper canonical sizes are normative upper bounds (spec 5.2 "
            "A05/E06 clause), not estimates: a conforming implementation "
            "must generate at or below the canonical bound (width-adjusted "
            "for slot/FID numbering) and diagnosis is by canonical "
            "accounting only. An implementation that cannot generate "
            "within the bound is non-conforming; it must not convert that "
            "into a program TH111 or silently output over the limit. "
            "Feasibility is shown by the kit realisation at multiple "
            "slot bases in test_a05_e06_boundary.py")

        # actual helper bytecode: compact vs inflated, same semantics
        compact_body = bytes([0xB0, 2, 0x60, 0x2D])          # PUSHB 2; ADD; ENDF
        inflated_body = (bytes([0xB0, 0, 0x21]) * 200         # PUSHB 0; POP x200
                         + compact_body)
        sem_ok = all(tt_run_helper(b, a) == a + 2
                     for b in (compact_body, inflated_body)
                     for a in (0, 40, -5, 1000))
        record("helper: compact vs inflated bytecode semantics (TT subset)",
               sem_ok,
               f"body {len(compact_body)}B vs {len(inflated_body)}B, "
               "result arg+2")
        snaps = []
        for label, body in [("compact", compact_body),
                            ("inflated", inflated_body)]:
            out = td / f"helper_{label}.ttf"
            # FDEF id 8 = BaseFDEF of DejaVuSans (existing max 7)
            fpgm = bytes([0xB0, 8, 0x2C]) + body
            plan = mp.modify_file(
                src, out, mp.ModifyConfig(),
                mp.Payload(fpgm=fpgm, prep=b"\x4d", cvt=[1],
                           new_functions=1, new_storage=4))
            snaps.append((plan, snapshot(out),
                          len(parse_sfnt(out.read_bytes())[2]["fpgm"])))
        # fpgm digest itself differs by construction; compare everything else
        dig0 = {k: v for k, v in snaps[0][1]["table_digests"].items()
                if k != "fpgm"}
        dig1 = {k: v for k, v in snaps[1][1]["table_digests"].items()
                if k != "fpgm"}
        keys = [k for k in SEMANTIC_KEYS if k != "table_digests"]
        record("helper: Modify acceptance/plan/maxp invariant under "
               "helper size difference",
               snaps[0][0] == snaps[1][0]
               and all(snaps[0][1].get(k) == snaps[1][1].get(k) for k in keys)
               and dig0 == dig1
               and snaps[0][2] != snaps[1][2],
               f"fpgm {snaps[0][2]}B vs {snaps[1][2]}B, "
               f"plan={snaps[0][0].base_fdef}/{snaps[0][0].base_cvt}/"
               f"{snaps[0][0].base_storage}")
        LIMITATIONS.append(
            "helper semantics compared only for a PUSH/POP/ADD subset via a "
            "reference interpreter and Modify acceptance; real shared "
            "helpers (tdiv_pos, schrage leaf, lerp32, ...) were not "
            "generated in two sizes and executed on FreeType (FAIL)")

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"\n{passed}/{len(RESULTS)} layout checks PASS "
          "(reference-model scope; acceptance headline unchanged)")
    for lim in LIMITATIONS:
        print(f"FAIL (limitation): {lim}")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
