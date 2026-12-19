#!/usr/bin/env python3
"""Compiler round 23 (compiler25): DSIG adjudication + serif TH067.

DSIG (reports/compiler25-fonts.md): a font whose DSIG table carries
>=1 signature record is refused with TH070 (Modify would stale the
signature; preserving it would ship an invalid signature under a
signed appearance, and silently stripping it would break the
byte-preservation rule without a registered warning code).  A
zero-signature dummy DSIG keeps passing byte-preserved.  Synthetic
signed fonts are built here by raw sfnt table insertion into a real
test font (no real signed font is copied into the repository).

Serif TH067 is characterised, not fixed: serif H has two nested
vertical pairs with exactly the same centre (serif slab pair and
true stem pair), so under spec 3.6.1 items 6-7 the ambiguity is
genuine and TH067 must stay.  The Extremes workaround is exercised.

Counts are this suite only; not added to acceptance 31.
Not a GA/freeze/completion declaration.
"""
from __future__ import annotations

import hashlib
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(ROOT / "kit" / "patched"))
import modify_proto as mp  # noqa: E402
import extraction as ex  # noqa: E402
from fontTools.ttLib import TTFont  # noqa: E402

SYS = Path("/usr/share/fonts/truetype")
SANS = SYS / "dejavu/DejaVuSans.ttf"          # no DSIG
NOTO_SERIF = SYS / "noto/NotoSerif-Regular.ttf"  # dummy DSIG (0 sigs)
SERIFS = [
    ("DejaVuSerif", SYS / "dejavu/DejaVuSerif.ttf"),
    ("LiberationSerif", SYS / "liberation/LiberationSerif-Regular.ttf"),
    ("NotoSerif", NOTO_SERIF),
    ("cmr10", SYS / "lyx/cmr10.ttf"),
]
RESULTS: list[tuple[str, bool, str]] = []


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def expect_th070(name: str, fn, *needles: str) -> None:
    try:
        fn()
    except mp.ModifyError as e:
        check(name, e.code == mp.TH070
              and all(n in e.message for n in needles),
              f"({e.code}: {e.message})")
    except Exception as e:  # noqa: BLE001
        check(name, False, f"(unexpected {type(e).__name__}: {e})")
    else:
        check(name, False, "(no error raised)")


# --- raw sfnt rebuild with a synthetic DSIG table ---------------------------

def _checksum(raw: bytes) -> int:
    raw += b"\0" * ((4 - len(raw) % 4) % 4)
    return sum(struct.unpack(f">{len(raw) // 4}I", raw)) & 0xFFFFFFFF


def rebuild_with_dsig(src: Path, dsig: bytes | None) -> bytes:
    """Copy src's tables verbatim, replacing/adding DSIG with dsig
    (None removes it), with fresh directory checksums and
    head.checkSumAdjustment."""
    data = src.read_bytes()
    sfnt = data[:4]
    num = struct.unpack(">H", data[4:6])[0]
    tables: list[tuple[str, bytes]] = []
    for i in range(num):
        entry = 12 + 16 * i
        tag = data[entry:entry + 4].decode("latin-1")
        _cs, offset, length = struct.unpack(
            ">III", data[entry + 4:entry + 16])
        if tag != "DSIG":
            tables.append((tag, data[offset:offset + length]))
    if dsig is not None:
        tables.append(("DSIG", dsig))
    n = len(tables)
    max_pow = 1 << (n.bit_length() - 1)
    header = sfnt + struct.pack(
        ">HHHH", n, max_pow * 16, max_pow.bit_length() - 1,
        n * 16 - max_pow * 16)
    offset = 12 + 16 * n
    directory = b""
    body = b""
    head_at = None
    for tag, raw in tables:
        if tag == "head":
            raw = raw[:8] + b"\0\0\0\0" + raw[12:]
            head_at = offset
        directory += tag.encode("latin-1") + struct.pack(
            ">III", _checksum(raw), offset, len(raw))
        body += raw + b"\0" * ((4 - len(raw) % 4) % 4)
        offset += len(raw) + ((4 - len(raw) % 4) % 4)
    font = bytearray(header + directory + body)
    adjustment = (0xB1B0AFBA - _checksum(bytes(font))) & 0xFFFFFFFF
    font[head_at + 8:head_at + 12] = struct.pack(">I", adjustment)
    return bytes(font)


def signed_dsig(num_sigs: int) -> bytes:
    """Structurally valid DSIG with num_sigs dummy signature blocks
    (format 1 records; pkcs7 payload is filler, never verified)."""
    payload = b"\x30\x03\x02\x01\x05" + b"\x00" * 11  # 16 filler bytes
    block = struct.pack(">HHI", 0, 0, len(payload)) + payload
    records = b""
    blocks = b""
    base = 8 + 12 * num_sigs
    for i in range(num_sigs):
        records += struct.pack(">III", 1, len(block),
                               base + i * len(block))
        blocks += block
    return struct.pack(">IHH", 1, num_sigs, 0) + records + blocks


def h_contours(path: Path):
    font = mp.open_input(path)
    gid = mp.resolve_glyph(font, unicode_cp=0x48)
    glyph = font["glyf"][font.getGlyphOrder()[gid]]
    coords, end_pts, flags = glyph.getCoordinates(font["glyf"])
    contours, start = [], 0
    for end in end_pts:
        contours.append([(int(coords[i][0]), int(coords[i][1]),
                          int(flags[i]) & 1)
                         for i in range(start, end + 1)])
        start = end + 1
    return contours


def main() -> int:
    tmp = Path(tempfile.mkdtemp(prefix="compiler25-dsig-"))
    for label, path in [("DejaVuSans", SANS), ("NotoSerif", NOTO_SERIF)] \
            + SERIFS:
        if not path.exists():
            check(f"fixture {label} present", False, f"(missing {path})")
            return 1
    check("fixture DejaVuSans has no DSIG",
          mp.table_bytes(SANS, "DSIG") is None)
    dummy = mp.table_bytes(NOTO_SERIF, "DSIG")
    check("fixture NotoSerif DSIG is zero-signature dummy",
          dummy == struct.pack(">IHH", 1, 0, 0), f"({dummy!r})")

    signed1 = tmp / "signed1.ttf"
    signed1.write_bytes(rebuild_with_dsig(SANS, signed_dsig(1)))
    signed2 = tmp / "signed2.ttf"
    signed2.write_bytes(rebuild_with_dsig(SANS, signed_dsig(2)))
    # Rebuilt font is otherwise sound: removing DSIG makes it pass.
    unsigned = tmp / "unsigned.ttf"
    unsigned.write_bytes(rebuild_with_dsig(SANS, None))
    check("synthetic rebuild without DSIG opens",
          mp.open_input(unsigned) is not None)

    # --- signed DSIG: TH070 on every entry path, no output ----------
    expect_th070("DSIG 1 signature open_input TH070",
                 lambda: mp.open_input(signed1), "DSIG", "実署名が 1 件",
                 "除去")
    expect_th070("DSIG 2 signatures open_input TH070",
                 lambda: mp.open_input(signed2), "実署名が 2 件")
    expect_th070("DSIG allow_checksum_mismatch does not bypass",
                 lambda: mp.open_input(
                     signed1, allow_checksum_mismatch=True), "DSIG")
    out = tmp / "signed-out.ttf"
    before = hashlib.sha256(signed1.read_bytes()).hexdigest()
    expect_th070("DSIG modify_file TH070",
                 lambda: mp.modify_file(signed1, out, mp.ModifyConfig(),
                                        mp.Payload()),
                 "DSIG")
    check("DSIG modify_file leaves no output, input unchanged",
          not out.exists()
          and hashlib.sha256(signed1.read_bytes()).hexdigest() == before)
    direct = TTFont(str(signed1), lazy=True)
    expect_th070("DSIG direct TTFont make_plan TH070",
                 lambda: mp.make_plan(direct, mp.ModifyConfig(),
                                      mp.Payload()), "DSIG")
    direct2 = TTFont(str(signed1), lazy=True)
    plan = mp.Plan(upem=2048, base_fdef=0, base_cvt=0, base_storage=0,
                   stab_slot=None,
                   modes={"fpgm": "keep-append", "prep": "keep-append",
                          "cvt": "keep-append",
                          "glyph_instr": "keep-append", "gasp": "keep"})
    fpgm_before = direct2["fpgm"].program.getBytecode() \
        if "fpgm" in direct2 else b""
    expect_th070("DSIG direct TTFont apply_modify TH070",
                 lambda: mp.apply_modify(
                     direct2, mp.ModifyConfig(),
                     mp.Payload(prep=b"\x01"), plan), "DSIG")
    check("DSIG apply_modify refused before mutating",
          (direct2["fpgm"].program.getBytecode()
           if "fpgm" in direct2 else b"") == fpgm_before
          and "prep" not in direct2.tables)

    materialised = TTFont(str(signed1), lazy=True)
    _ = materialised["DSIG"]  # expand table object before planning
    expect_th070("DSIG materialised table make_plan TH070",
                 lambda: mp.make_plan(materialised, mp.ModifyConfig(),
                                      mp.Payload()), "DSIG")
    # CLI: hint-H on signed font -> TH070 + DSIG hint, no output.
    cli_out = tmp / "cli-out.ttf"
    r = subprocess.run(
        [sys.executable, str(ROOT / "truesharp.py"),
         str(ROOT / "examples/hint-H.tsharp"), "--no-config",
         "--input-font", str(signed1), "-o", str(cli_out)],
        capture_output=True, text=True, timeout=180)
    check("DSIG CLI TH070 with removal hint, no output",
          r.returncode == 1 and "TH070" in r.stderr
          and "DSIG" in r.stderr and "除去" in r.stderr
          and not cli_out.exists(),
          f"(rc={r.returncode} {r.stderr.strip()[:200]})")

    # --- malformed / unprovable DSIG: TH070 --------------------------
    short = tmp / "short-dsig.ttf"
    short.write_bytes(rebuild_with_dsig(SANS, struct.pack(">I", 1)))
    expect_th070("DSIG 4-byte table TH070",
                 lambda: mp.open_input(short), "DSIG", "短すぎる")
    ver2 = tmp / "ver2-dsig.ttf"
    ver2.write_bytes(rebuild_with_dsig(
        SANS, struct.pack(">IHH", 2, 0, 0)))
    expect_th070("DSIG version 2 zero-sig TH070 (unprovable)",
                 lambda: mp.open_input(ver2), "DSIG", "version 2")
    trunc = tmp / "trunc-dsig.ttf"
    trunc.write_bytes(rebuild_with_dsig(
        SANS, struct.pack(">IHH", 1, 1, 0)))  # record missing
    expect_th070("DSIG numSigs=1 truncated record TH070",
                 lambda: mp.open_input(trunc), "実署名が 1 件")

    # --- dummy DSIG: passes, byte-preserved --------------------------
    dummy_out = tmp / "dummy-out.ttf"
    mp.modify_file(NOTO_SERIF, dummy_out, mp.ModifyConfig(),
                   mp.Payload())
    check("dummy DSIG modify passes, bytes preserved",
          mp.table_bytes(dummy_out, "DSIG") == dummy)
    # Dummy variant: flags=1 plus trailing padding bytes.
    variant_raw = struct.pack(">IHH", 1, 0, 1) + b"\0\0\0\0"
    variant = tmp / "dummy-variant.ttf"
    variant.write_bytes(rebuild_with_dsig(SANS, variant_raw))
    variant_out = tmp / "dummy-variant-out.ttf"
    mp.modify_file(variant, variant_out, mp.ModifyConfig(),
                   mp.Payload())
    check("dummy DSIG flags/trailing variant passes, bytes preserved",
          mp.table_bytes(variant_out, "DSIG") == variant_raw)
    nod_out = tmp / "nod-out.ttf"
    mp.modify_file(unsigned, nod_out, mp.ModifyConfig(), mp.Payload())
    check("no-DSIG modify passes, no DSIG invented",
          mp.table_bytes(nod_out, "DSIG") is None)

    # --- serif TH067 characterisation (kept FAIL, not fixed) ---------
    for label, path in SERIFS:
        contours = h_contours(path)
        stems = sorted(
            ex.extract_stems(contours),
            key=lambda s: (s[0]["coord"] + s[1]["coord"]) / 2)
        left = [s for s in stems
                if (s[0]["coord"] + s[1]["coord"]) / 2
                == (stems[0][0]["coord"] + stems[0][1]["coord"]) / 2]
        widths = sorted(b["coord"] - a["coord"] for a, b in left)
        ovs = sorted(a["ov"] for a, _b in left)
        check(f"serif {label} H leftmost centre tied by nested pair",
              len(left) == 2 and widths[0] * 2 < widths[1]
              and ovs[1] > 4 * ovs[0],
              f"(centre={(left[0][0]['coord'] + left[0][1]['coord']) / 2} "
              f"widths={[str(w) for w in widths]} "
              f"ov={[str(o) for o in ovs]})")
        for member in (None, "Left", "Outer"):
            try:
                ex.sel_pair(contours, "Leftmost", member=member)
                ok = False
            except ex.AmbiguousSelector:
                ok = True
            check(f"serif {label} Leftmost member={member} TH067", ok)
    # Extremes workaround: explicit contour extremes compile where
    # VerticalPair.Leftmost stops with TH067 (DejaVuSerif H).
    src = tmp / "extremes.tsharp"
    src.write_text(
        'glyph("H") {\n'
        "  Contour[0].Extremes.Left.AlignToGrid();\n"
        "  Contour[0].Extremes.Top.AlignToGrid();\n"
        "  Baseline.AlignToGrid();\n}\n")
    ext_out = tmp / "extremes-out.ttf"
    r = subprocess.run(
        [sys.executable, str(ROOT / "truesharp.py"), str(src),
         "--no-config", "--input-font",
         str(SYS / "dejavu/DejaVuSerif.ttf"), "-o", str(ext_out)],
        capture_output=True, text=True, timeout=180)
    check("serif Extremes workaround compiles (DejaVuSerif H)",
          r.returncode == 0 and ext_out.exists(),
          f"(rc={r.returncode} {r.stderr.strip()[:200]})")
    # And hint-H on the same font still stops TH067, no output.
    hh_out = tmp / "hint-h-out.ttf"
    r = subprocess.run(
        [sys.executable, str(ROOT / "truesharp.py"),
         str(ROOT / "examples/hint-H.tsharp"), "--no-config",
         "--input-font", str(SYS / "dejavu/DejaVuSerif.ttf"),
         "-o", str(hh_out)],
        capture_output=True, text=True, timeout=180)
    check("serif hint-H still TH067 safe stop, no output",
          r.returncode == 1 and "TH067" in r.stderr
          and not hh_out.exists(),
          f"(rc={r.returncode} {r.stderr.strip()[:200]})")

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"\n{passed} PASS / {len(RESULTS) - passed} FAIL / "
          f"{len(RESULTS)} total (this suite only)")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
