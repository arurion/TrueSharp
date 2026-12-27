#!/usr/bin/env python3
"""compiler131 system E: real-bug fixes from the system B report
(reports/compiler131-examples-b.md, handoff 2).

Two spec violations observed in real use, both in Standalone
synthesis (fullpath._synthesize_tables / fullfont.make):

(a) compose glyphs were not Composite Glyph records (spec
    5.5.6): without outline input they came out as the
    placeholder rectangle (offsets dropped), with outline input
    as empty glyphs with the blank advance default 2048, and a
    pure compute inside a composite was dropped with the empty
    direct contours.
(b) AGL glyph names never reached cmap (spec 5.2.5(3)): only a
    literal single-character name was passed as the codepoint,
    so space/acute/Aacute/... and escape-written names were
    unmapped, while a literal U+FFFF leaked into Format 12
    against the sentinel rule.

Fixes: synthesis passes the decoded name's AGL/single-char
codepoint and the compose component list; fullfont builds the
composite record (5.5.6(1) flags), expanded bbox for
head/hhea/OS2, and the maxp composite fields; metrics
completion uses the expanded bbox (5.2.2) and an expanded bbox
outside int16 is TH063; composite bytecode is generated even
with empty direct contours.  Modify is gated out of the
synthesis changes (its output preserves the input structure).

Byte impact is confined to fonts that declare a compose glyph,
an AGL/escape-written glyph name, or a literal U+FFFF glyph;
the normal-input hashes below are the pre-fix measurements.
Not a GA/freeze/completion declaration.
"""
from __future__ import annotations

import hashlib
import json
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
DEJAVU = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
OTS = ROOT / "kit" / "tools" / "ots-build" / "build" / "ots-sanitize"
RESULTS = []
ALIGN = ("VerticalPair.Leftmost.AlignToGrid(); "
         "Baseline.AlignToGrid();")


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def build(tmp, src, outline=None, extra=()):
    srcp = Path(tmp) / "in.tsharp"
    srcp.write_text(src)
    out = Path(tmp) / "out.ttf"
    args = CLI + ["--no-config", str(srcp), "-o", str(out)]
    if outline is not None:
        op = Path(tmp) / "outline.json"
        op.write_text(json.dumps(outline))
        args += ["--outline-json", str(op)]
    args += list(extra)
    r = subprocess.run(args, capture_output=True, text=True, cwd=ROOT)
    font = TTFont(str(out)) if r.returncode == 0 and out.exists() \
        else None
    return r, font


def rect(x0, y0, x1, y1):
    return {"contours": [[
        {"x": x0, "y": y0, "onCurve": True},
        {"x": x1, "y": y0, "onCurve": True},
        {"x": x1, "y": y1, "onCurve": True},
        {"x": x0, "y": y1, "onCurve": True}]]}


def raw_components(font, name):
    """[(flags, gid, x, y)], instructionLength or None, read
    from the raw glyf record (fontTools normalizes flags)."""
    gid = font.getGlyphID(name)
    data = font.getTableData("glyf")
    loca = font["loca"]
    d = data[loca[gid]:loca[gid + 1]]
    off, out = 10, []
    while True:
        fl, gi = struct.unpack(">HH", d[off:off + 4])
        off += 4
        if fl & 1:
            x, y = struct.unpack(">hh", d[off:off + 4])
            off += 4
        else:
            x, y = struct.unpack(">bb", d[off:off + 2])
            off += 2
        out.append((fl, gi, x, y))
        if not fl & 0x20:
            break
    ilen = struct.unpack(">H", d[off:off + 2])[0] \
        if out[-1][0] & 0x100 else None
    return out, ilen


def cmaps(font):
    return [{t.format: t.cmap} for t in font["cmap"].tables]


def main():
    with tempfile.TemporaryDirectory() as tmp:
        # (a) compose without outline input: composite record,
        # offsets kept, expanded bbox/metrics/maxp.
        r, f = build(tmp, f"""
glyph("A") {{ {ALIGN} }}
glyph("B") {{ {ALIGN} }}
glyph("C") {{ compose("A" @(0.funits, 0.funits),
                       "B" @(500.funits, 0.funits)); }}
""")
        g = f["glyf"]["C"] if f else None
        check("compose no-outline is composite",
              r.returncode == 0 and g is not None
              and g.numberOfContours == -1 and g.isComposite(),
              f"(exit={r.returncode})")
        check("compose components+offsets",
              g is not None and [(c.glyphName, c.x, c.y)
                                 for c in g.components]
              == [("A", 0, 0), ("B", 500, 0)])
        check("compose raw flags 0x22/0x03, no instructions",
              f is not None and raw_components(f, "C")
              == ([(0x22, 1, 0, 0), (0x03, 2, 500, 0)], None),
              f"({raw_components(f, 'C') if f else None})")
        check("compose expanded bbox/hmtx/head",
              g is not None
              and (g.xMin, g.yMin, g.xMax, g.yMax)
              == (100, 0, 1400, 1400)
              and f["hmtx"]["C"] == (1500, 100)
              and f["head"].xMax == 1400)
        mp = f["maxp"] if f else None
        check("maxp composite fields",
              mp is not None and (mp.maxCompositePoints,
                                  mp.maxCompositeContours,
                                  mp.maxComponentElements,
                                  mp.maxComponentDepth)
              == (8, 2, 2, 1))

        # (a)+(b) compose with real outlines: A + acute -> Aacute.
        r, f = build(tmp, f"""
glyph("A") {{ {ALIGN} }}
glyph("acute") {{ {ALIGN} }}
glyph("Aacute") {{ compose("A" @(0.funits, 0.funits),
                            "acute" @(200.funits, 1400.funits)); }}
""", outline={"unitsPerEm": 2048, "glyphs": {
            "A": rect(100, 0, 900, 1400),
            "acute": rect(0, 0, 300, 200),
            "Aacute": {"contours": []}}})
        g = f["glyf"]["Aacute"] if f else None
        check("Aacute composite, not empty/2048",
              g is not None and g.isComposite()
              and f["hmtx"]["Aacute"] == (1000, 100)
              and (g.xMin, g.yMin, g.xMax, g.yMax)
              == (100, 0, 900, 1600)
              and f["head"].yMax == 1600)
        check("acute/Aacute in cmap Format 4 and 12",
              f is not None and all(
                  t.cmap.get(0xB4) == "acute"
                  and t.cmap.get(0xC1) == "Aacute"
                  and t.cmap.get(0x41) == "A"
                  for t in f["cmap"].tables),
              f"({cmaps(f) if f else None})")
        if OTS.exists() and f is not None:
            ots = subprocess.run(
                [str(OTS), str(Path(tmp) / "out.ttf"),
                 str(Path(tmp) / "ots.ttf")],
                capture_output=True, text=True)
            check("OTS accepts compose output",
                  ots.returncode == 0, f"({ots.stdout.strip()})")

        # (b) the shipped example: space must be mapped.
        out = Path(tmp) / "H.ttf"
        r = subprocess.run(
            CLI + ["--no-config", "examples/standalone-H.tsharp",
                   "--outline-json", "examples/outline-H.json",
                   "-o", str(out)],
            capture_output=True, text=True, cwd=ROOT)
        f = TTFont(str(out)) if r.returncode == 0 else None
        check("standalone-H space U+0020 in both cmaps",
              f is not None and all(
                  t.cmap == {0x20: "space", 0x48: "H"}
                  for t in f["cmap"].tables)
              and f["OS/2"].usBreakChar == 0x20
              and f["hmtx"]["space"] == (512, 0),
              f"({cmaps(f) if f else r.stderr[-200:]})")

        # (b) AGL set vs development names vs U+FFFF sentinel.
        names = ["acute", "space", "Aacute", "Alpha",
                 "uni0042", "u1F600", "base_stem", "a"]
        src = "".join(f'glyph("{n}") {{ {ALIGN} }}\n' for n in names)
        src += 'glyph("\uFFFF") { ' + ALIGN + ' }\n'
        src += 'glyph("\\u{3042}") { ' + ALIGN + ' }\n'
        r, f = build(tmp, src)
        want = {0x20: "space", 0x61: "a", 0xB4: "acute",
                0xC1: "Aacute", 0x391: "Alpha",
                0x3042: "\\u{3042}"}
        check("AGL+escape mapped, dev names and U+FFFF not",
              f is not None and all(t.cmap == want
                                    for t in f["cmap"].tables),
              f"({cmaps(f) if f else r.stderr[-200:]})")
        check("U+FFFF post name stays uniFFFF",
              f is not None and "uniFFFF" in f.getGlyphOrder())

        # (a) pure compute inside a composite (outline input):
        # bytecode kept under WE_HAVE_INSTRUCTIONS.
        r, f = build(tmp, f"""
glyph("A") {{ {ALIGN} }}
glyph("C") {{ compose("A" @(0.funits, 0.funits));
               compute {{ var x: int = 1; }} }}
""", outline={"unitsPerEm": 2048, "glyphs": {
            "A": rect(100, 0, 900, 1400),
            "C": {"contours": []}}})
        raw = raw_components(f, "C") if f else None
        g = f["glyf"]["C"] if f else None
        check("composite compute kept (WE_HAVE_INSTRUCTIONS)",
              g is not None and g.isComposite()
              and raw == ([(0x102, 1, 0, 0)], 7)
              and g.program.getBytecode().hex()
              == "b001b001423031",
              f"({raw})")

        # Nested composite, .notdef component, omitted offset,
        # Tokens offset, explicit advance, blank component.
        r, f = build(tmp, """
tokens { val W = 250.funits; }
glyph("A") { """ + ALIGN + """ }
glyph("space") {}
glyph("C") { compose("A", ".notdef" @(-10.funits, 20.funits)); }
glyph("D") { compose("C" @(Tokens.W, 0.funits),
                     "space" @(0.funits, 0.funits)); }
metrics("D") { advance = 2000.funits; }
""", outline={"unitsPerEm": 2048, "glyphs": {
            "A": rect(100, 0, 900, 1400),
            "space": {"contours": []}}})
        g = f["glyf"]["D"] if f else None
        check("nested/.notdef/Tokens compose",
              g is not None and g.isComposite()
              and [(c.glyphName, c.x, c.y) for c in g.components]
              == [("C", 250, 0), ("space", 0, 0)]
              and (g.xMin, g.yMin, g.xMax, g.yMax)
              == (340, 0, 1164, 1420)
              and f["hmtx"]["D"] == (2000, 340)
              and f["maxp"].maxComponentDepth == 2,
              f"({r.stderr[-200:]})")

        # All-blank composite is still a composite record.
        r, f = build(tmp, """
glyph("space") {}
glyph("C") { compose("space" @(0.funits, 0.funits)); }
""", outline={"unitsPerEm": 2048, "glyphs": {
            "space": {"contours": []}}})
        g = f["glyf"]["C"] if f else None
        check("all-blank composite record + blank advance",
              g is not None and g.isComposite()
              and f["hmtx"]["C"] == (2048, 0))

        # Expanded bbox outside int16 is TH063, not a silent
        # overflow or TH111.
        r, f = build(tmp, f"""
glyph("A") {{ {ALIGN} }}
glyph("C") {{ compose("A" @(32000.funits, 0.funits)); }}
""")
        check("expanded bbox overflow is TH063",
              r.returncode == 1 and "TH063" in r.stderr,
              f"(exit={r.returncode})")

        # AGL vs literal duplicate mapping stays TH040.
        r, f = build(tmp, f"""
glyph("acute") {{ {ALIGN} }}
glyph("´") {{ {ALIGN} }}
""")
        check("acute vs literal duplicate is TH040",
              r.returncode == 1 and "TH040" in r.stderr)

        # Normal inputs (single-char + development glyph only)
        # keep their pre-fix bytes.
        for name, src, want_hash in [
                ("hello example", None,
                 "9d2643200f39f2b7356ff70b84173395e4befa2e69b"
                 "ff87dfb8edf9a2f4a2004"),
                ("A + base_stem",
                 f'glyph("A") {{ {ALIGN} }}\n'
                 f'glyph("base_stem") {{ {ALIGN} }}\n',
                 "b56490641795189b7fc28aba69af7d6b8b5d1092d0"
                 "e9dabab6e76f09fe86ff46")]:
            if src is None:
                out = Path(tmp) / "hello.ttf"
                r = subprocess.run(
                    CLI + ["--no-config", "examples/hello.tsharp",
                           "-o", str(out)],
                    capture_output=True, text=True, cwd=ROOT)
                data = out.read_bytes() if r.returncode == 0 else b""
            else:
                r, f = build(tmp, src)
                data = (Path(tmp) / "out.ttf").read_bytes() \
                    if r.returncode == 0 else b""
            check(f"normal-input bytes unchanged: {name}",
                  hashlib.sha256(data).hexdigest() == want_hash)

        # Composite instructionLength in (32767, 65535] is
        # legal uint16; fontTools packs it signed, so fullfont
        # splices it (raw bytes checked: fontTools also reads
        # it back signed).
        sys.path.insert(0, str(ROOT / "kit" / "patched"))
        import fullfont
        longp = Path(tmp) / "longcomp.ttf"
        fullfont.make(
            str(longp),
            [("A", 0x41, [[(100, 0), (900, 0), (900, 1400),
                           (100, 1400)]]),
             ("C", 0x43, [], [("A", 0, 0)])],
            [1000, 1000], hint_prog={"C": b"\x00" * 40000})
        data = longp.read_bytes()
        num = struct.unpack(">H", data[4:6])[0]
        tabs = {}
        for i in range(num):
            off = 12 + 16 * i
            tag = data[off:off + 4].decode()
            tabs[tag] = struct.unpack(">III", data[off + 4:off + 16])[1:]
        go, _gl = tabs["glyf"]
        lo, ll = tabs["loca"]
        offs = [x * 2 for x in struct.unpack(
            ">" + "H" * (ll // 2), data[lo:lo + ll])]
        d = data[go + offs[2]:go + offs[3]]
        check("composite instructionLength 40000 raw",
              len(d) == 40018
              and struct.unpack(">H", d[10:12])[0] == 0x102
              and struct.unpack(">H", d[16:18])[0] == 40000)

        # Modify route is untouched: a compose matching the
        # existing composite is preserved as-is.
        if DEJAVU.exists():
            srcp = Path(tmp) / "mod.tsharp"
            srcp.write_text(
                'glyph("Aacute") { compose("A" @(0.funits, '
                '0.funits), "Acute" @(1212.funits, '
                '373.funits)); }\n')
            out = Path(tmp) / "mod.ttf"
            r = subprocess.run(
                CLI + ["--no-config", str(srcp),
                       "--input-font", str(DEJAVU),
                       "-o", str(out)],
                capture_output=True, text=True, cwd=ROOT)
            f = TTFont(str(out)) if r.returncode == 0 else None
            g = f["glyf"]["Aacute"] if f else None
            check("Modify composite preserved",
                  g is not None and g.isComposite()
                  and [(c.glyphName, c.x, c.y)
                       for c in g.components]
                  == [("A", 0, 0), ("Acute", 1212, 373)]
                  and f["hmtx"]["Aacute"] == (1401, 16)
                  and f.getBestCmap().get(0xC1) == "Aacute"
                  and f.getBestCmap().get(0x20) == "space",
                  f"(exit={r.returncode} {r.stderr[-200:]})")

    passed = sum(1 for _n, ok in RESULTS if ok)
    print(f"test_compiler131_bugfix_e: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
