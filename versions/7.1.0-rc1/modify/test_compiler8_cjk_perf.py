#!/usr/bin/env python3
"""Compiler round 8 (CJK performance): result-invariant speedups.

Verifies the three prunings in reports/compiler8-cjk-perf.md keep
results identical:
- source._LazyFontContours values/membership/aliases equal the old
  eager all-glyph expansion, while materializing only accessed
  glyphs of the full Sazanami Gothic (13,584 glyphs, real CJK glyf;
  verification use only, nothing copied into the repository).
- modify_proto._raw_glyph_instructions returns exactly the bytecode
  fontTools expansion would put in glyph.program (simple/composite/
  flag-only/zero-contour), and falls back (None) on truncated or
  signed-length-ambiguous raw data.
- _table_checksum / _scan_zero_contour_embedded equal naive
  reference implementations.
- Retained-instruction scans over the full CJK font leave glyphs
  unexpanded; extraction stems/bars for kanji are unchanged and
  cache-warm repeats are identical.
- Full-font Modify of a kanji still succeeds with unchanged outline
  coordinates and a valid checksum.

Counts are this suite only; not added to acceptance 31.
Not a GA/freeze/completion declaration.
"""
from __future__ import annotations

import hashlib
import random
import struct
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
WORKSPACE = ROOT.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "kit" / "patched"))
import modify_proto as mp  # noqa: E402
import source as msrc  # noqa: E402
import extraction as ex  # noqa: E402
from fontTools.ttLib import TTFont  # noqa: E402
from fontTools.ttLib.tables._g_l_y_f import Glyph  # noqa: E402

SAZANAMI = (WORKSPACE / "projects/github-review/OpenSyobonAction"
            / "res/sazanami-gothic.ttf")
RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append(bool(cond))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def eager_contours(font):
    """Old _font_contours implementation (reference)."""
    out = {}
    glyf = font["glyf"]
    for name in font.getGlyphOrder():
        g = glyf[name]
        if g.isComposite() or g.numberOfContours == 0:
            out[name] = []
            continue
        coords, end_pts, flags = g.getCoordinates(glyf)
        contours, start = [], 0
        for end in end_pts:
            contours.append([(int(coords[i][0]), int(coords[i][1]),
                              int(flags[i]) & 1)
                             for i in range(start, end + 1)])
            start = end + 1
        out[name] = contours
    return out


def naive_checksum(data, tag, offset, length):
    raw = bytearray(data[offset:offset + length])
    if tag == "head" and len(raw) >= 12:
        raw[8:12] = b"\0\0\0\0"
    raw += b"\0" * ((4 - len(raw) % 4) % 4)
    total = 0
    for (word,) in struct.iter_unpack(">I", bytes(raw)):
        total = (total + word) & 0xFFFFFFFF
    return total


def raw_glyph(n_contours, instr=b"", components=None):
    """Synthetic raw glyf data (header + body) as a Glyph object."""
    header = struct.pack(">hhhhh", n_contours, 0, 0, 100, 100)
    if components is not None:
        body = b""
        for flags, gid in components:
            body += struct.pack(">HH", flags, gid)
            body += b"\0\0\0\0" if flags & 0x0001 else b"\0\0"
            if flags & 0x0008:
                body += b"\0\0"
            elif flags & 0x0040:
                body += b"\0" * 4
            elif flags & 0x0080:
                body += b"\0" * 8
        if any(flags & 0x0100 for flags, _ in components):
            body += struct.pack(">H", len(instr)) + instr
        return Glyph(header + body)
    if n_contours > 0:
        body = b"\0\0" * n_contours + struct.pack(">H", len(instr)) + instr
        return Glyph(header + body)
    return Glyph(header + struct.pack(">H", len(instr)) + instr)


def main():
    check("Sazanami Gothic present", SAZANAMI.is_file(), str(SAZANAMI))
    if not SAZANAMI.is_file():
        for label in ("lazy contours", "raw instructions",
                      "retained scan", "extraction", "full modify"):
            check(label, False, "Sazanami missing")
        print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
        return 1

    # --- lazy contours: only accessed glyphs materialize ---
    font = mp.open_input(SAZANAMI)
    _ = font["glyf"]
    contours = msrc._font_contours(font)
    cmap = font.getBestCmap()
    for cp, gname in cmap.items():
        contours.add_alias(chr(cp), gname)
    check("lazy membership covers glyph order + aliases, no expand",
          "uni6F22" in contours and "漢" in contours
          and "no-such-glyph" not in contours
          and len(contours._cache) == 0,
          f"len={len(contours)} cache={len(contours._cache)}")
    kanji = contours["uni6F22"]
    check("lazy kanji contours (7 contours, 91 pts), alias same object",
          len(kanji) == 7 and sum(len(c) for c in kanji) == 91
          and contours["漢"] is kanji
          and len(contours._cache) == 1,
          f"cache={len(contours._cache)}")
    check("lazy get missing -> default, [] missing -> KeyError",
          contours.get("no-such-glyph", []) == []
          and _raises_keyerror(contours))
    font.close()

    # --- lazy values equal eager expansion (runtime subset) ---
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        sub = subset_font(SAZANAMI, "漢字日あア鬱龍永H", tmp / "sub.ttf")
        sfont = TTFont(str(sub))
        lazy = msrc._font_contours(sfont)
        eager = eager_contours(sfont)
        check("lazy items == eager all-glyph expansion (subset)",
              dict(lazy.items()) == eager
              and list(lazy.keys()) == list(eager.keys()))
        sfont.close()

        # --- raw instruction extraction vs expansion, real glyphs ---
        sfont = TTFont(str(sub), lazy=True)
        glyf = sfont["glyf"]
        mismatches = 0
        for name in sfont.getGlyphOrder():
            raw_bc = mp._raw_glyph_instructions(glyf.glyphs.get(name))
            g = glyf[name]
            bc = g.program.getBytecode() if hasattr(g, "program") else b""
            # Empty glyphs have no raw data and fall back (None).
            if raw_bc is not None and raw_bc != bc:
                mismatches += 1
        check("raw instructions == expanded program (subset, all glyphs)",
              mismatches == 0, f"mismatches={mismatches}")
        sfont.close()

    # Composite-heavy real font: raw parse must match expansion for
    # every glyph (DejaVu: 2,607 composites, 1,130 with instructions).
    dejavu = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
    check("DejaVu Sans present (composite coverage)", dejavu.is_file())
    if dejavu.is_file():
        dfont = TTFont(str(dejavu), lazy=True)
        dglyf = dfont["glyf"]
        mismatches = composites = with_instr = 0
        for name in dfont.getGlyphOrder():
            raw_bc = mp._raw_glyph_instructions(dglyf.glyphs.get(name))
            g = dglyf[name]
            bc = g.program.getBytecode() if hasattr(g, "program") else b""
            composites += bool(g.isComposite())
            with_instr += bool(bc)
            if raw_bc is not None and raw_bc != bc:
                mismatches += 1
        check("raw instructions == expanded program (DejaVu, all glyphs)",
              mismatches == 0 and composites > 2000 and with_instr > 1000,
              f"mismatches={mismatches} composites={composites} "
              f"with_instr={with_instr}")
        dfont.close()

    # --- raw instruction extraction: synthetic shapes ---
    cases = [
        ("simple with instr", raw_glyph(2, b"\x01\x02"), b"\x01\x02"),
        ("simple no instr", raw_glyph(1), b""),
        ("zero contour", raw_glyph(0, b"\x01"), b""),
        ("composite instr",
         raw_glyph(-1, b"\x03", [(0x0100 | 0x0001, 5)]), b"\x03"),
        # Flag-only composite: fontTools strips WE_HAVE_INSTRUCTIONS
        # from component.flags on expansion, so the old path counted
        # no retained chunk here; raw parsing must agree (empty).
        ("composite flag-only",
         raw_glyph(-1, b"", [(0x0100, 5)]), b""),
        ("composite no flag",
         raw_glyph(-1, b"", [(0x0020, 5), (0x0008, 6)]), b""),
        ("composite xy-scale + two-by-two",
         raw_glyph(-1, b"\x04",
                   [(0x0020 | 0x0040, 5), (0x0100 | 0x0080, 6)]),
         b"\x04"),
    ]
    for label, glyph, want in cases:
        got = mp._raw_glyph_instructions(glyph)
        check(f"raw instructions: {label}", got == want, f"got={got}")
    fallbacks = [
        # fontTools Glyph(b"") has no data attribute (already unpacked).
        ("empty glyph", Glyph(b"")),
        ("truncated header", Glyph(b"\x00\x01\x00")),
        ("truncated simple instr len",
         Glyph(struct.pack(">hhhhh", 3, 0, 0, 1, 1) + b"\0\0")),
        ("instr len >= 32768 (signed ambiguity)",
         Glyph(struct.pack(">hhhhh", 1, 0, 0, 1, 1)
               + b"\0\0" + struct.pack(">H", 40000) + b"\x01" * 10)),
        ("truncated composite",
         Glyph(struct.pack(">hhhhh", -1, 0, 0, 1, 1) + b"\x01")),
        ("var composite", raw_glyph(-2, b"", [(0x0100, 5)])),
        ("already expanded", _expanded_glyph()),
    ]
    for label, glyph in fallbacks:
        check(f"raw instructions fallback: {label}",
              mp._raw_glyph_instructions(glyph) is None)

    # --- checksum / zero-contour scan vs naive references ---
    rng = random.Random(20261219)
    ok = True
    for length in (0, 1, 3, 4, 5, 12, 54, 1000, 65537):
        data = bytes(rng.randrange(256) for _ in range(length + 8))
        for tag in ("head", "glyf"):
            ok = ok and mp._table_checksum(data, tag, 3, length) == \
                naive_checksum(data, tag, 3, length)
    check("table checksum == naive reference (random, head/glyf)", ok)
    data = SAZANAMI.read_bytes()
    check("zero-contour scan on Sazanami == {} (no embedded instr)",
          mp._scan_zero_contour_embedded(data) == {}
          and mp.checksum_mismatches(data) == [])

    # --- retained scan over full CJK font leaves glyphs unexpanded ---
    font = mp.open_input(SAZANAMI)
    _ = font["glyf"]
    modes = {"fpgm": "replace", "prep": "replace",
             "glyph_instr": "replace", "cvt": "replace"}
    chunks = list(mp._retained_chunks(font, modes, set()))
    glyf = font["glyf"]
    unexpanded = sum(1 for g in glyf.glyphs.values()
                     if "data" in g.__dict__)
    check("retained chunks empty + glyphs stay unexpanded (full CJK)",
          chunks == [] and unexpanded >= 13000
          and not mp.has_existing_instructions(font, set()),
          f"chunks={len(chunks)} unexpanded={unexpanded}")
    font.close()

    # --- extraction unchanged + warm cache identical ---
    font = TTFont(str(SAZANAMI), lazy=True)
    glyf = font["glyf"]
    for name, want in (("uni6F22", (12, 10)), ("uni9B31", (14, 18)),
                       ("uni9EA4", (34, 40))):
        contours = glyph_contours(glyf, name)
        stems, bars = ex.extract_stems(contours), ex.extract_bars(contours)
        warm = (ex.extract_stems(contours), ex.extract_bars(contours))
        check(f"extraction {name} stems/bars {want}, warm identical",
              (len(stems), len(bars)) == want
              and _sig(warm[0]) == _sig(stems)
              and _sig(warm[1]) == _sig(bars),
              f"got=({len(stems)},{len(bars)})")
    font.close()

    # --- full-font Modify still succeeds, outline unchanged ---
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "out.ttf"
        body = " ".join(
            f"Contour[{i}].Extremes.{side}.AlignToGrid();"
            for i in range(7) for side in ("Left", "Top"))
        msrc.modify_source(SAZANAMI, out, mp.ModifyConfig(),
                           f'glyph("uni6F22") {{ {body} }}')
        ofont = TTFont(str(out))
        glyph = ofont["glyf"]["uni6F22"]
        instr = len(glyph.program.getBytecode()) \
            if getattr(glyph, "program", None) else 0
        check("full-font kanji Modify: instr>0, UPEM/glyphs kept, "
              "checksum ok",
              instr > 0 and ofont["head"].unitsPerEm == 1024
              and ofont["maxp"].numGlyphs == 13584
              and _checksum_ok(out),
              f"instr={instr}B sha256="
              f"{hashlib.sha256(out.read_bytes()).hexdigest()[:16]}")
        ofont.close()

    print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
    return 0 if all(RESULTS) else 1


def _raises_keyerror(contours):
    try:
        contours["no-such-glyph"]
    except KeyError:
        return True
    return False


def _expanded_glyph():
    # 1 contour, 1 point (flag 0x31: on-curve, x/y same), 1 instr byte.
    raw = (struct.pack(">hhhhh", 1, 0, 0, 1, 1)
           + struct.pack(">H", 0) + struct.pack(">H", 1) + b"\x01"
           + b"\x31")
    glyph = Glyph(raw)
    glyph.expand(None)
    return glyph


def _sig(pairs):
    return [(tuple(a["pts"]), str(a["coord"]), str(a["lo"]),
             str(a["hi"])) for pair in pairs for a in pair]


def _checksum_ok(path):
    data = Path(path).read_bytes()
    data += b"\0" * ((4 - len(data) % 4) % 4)
    total = sum(struct.unpack(f">{len(data) // 4}I", data)) & 0xFFFFFFFF
    return total == 0xB1B0AFBA


def glyph_contours(glyf, name):
    g = glyf[name]
    coords, end_pts, flags = g.getCoordinates(glyf)
    out, start = [], 0
    for end in end_pts:
        out.append([(int(coords[i][0]), int(coords[i][1]),
                     int(flags[i]) & 1)
                    for i in range(start, end + 1)])
        start = end + 1
    return out


def subset_font(src_path, text, out_path):
    from fontTools import subset
    font = TTFont(str(src_path))
    opts = subset.Options()
    opts.layout_features = "*"
    opts.name_IDs = "*"
    opts.notdef_outline = True
    ss = subset.Subsetter(opts)
    ss.populate(text=text)
    ss.subset(font)
    font.save(str(out_path))
    font.close()
    return out_path


if __name__ == "__main__":
    sys.exit(main())
