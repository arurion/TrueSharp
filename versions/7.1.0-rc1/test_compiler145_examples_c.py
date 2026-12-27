#!/usr/bin/env python3
"""compiler145 system C: currency-symbols example.

Pins the measured behaviour documented for
examples/currency-symbols.tsharp (dollar / cent /
sterling / currency / yen / Euro): the example compiles
warning-free and reads back with the documented glyph
order, bboxes, instruction lengths, hmtx, vertical
metrics and no GSUB/GPOS/GDEF/COLR/CPAL table; cmap
Format 4 and 12 both bind the 7 documented codepoints;
literal '$' / pound / euro / yen signs duplicate their
name bindings (TH040); the obvious names pound and euro
bind nothing and coexist dead next to sterling / Euro,
as do Dollar, uni20AC and the suffixed names; the
*Sign spellings and won / rupee / ruble / bitcoin /
peso / IndianRupee bind nothing, while florin / franc /
lira / peseta / dong bind theirs and shekel binds
nothing; literal currency signs bind with literal post
names except the euro sign (uni20AC), fullwidth and
newer currency literals bind with uniFFxx / uni20xx
post names; OS/2 ulUnicodeRange 0x3 and
ulCodePageRange 0x20000001 split as dollar alone
0x1/full codepage, cent alone 0x2/0x1, Euro alone 0/0;
omitting metrics() drops only the asymmetric Euro
1250 -> 1100, advance 4096 warns TH202 and 650 warns
TH201 + TH202 but both build; Baseline is accepted on
dollar / cent despite the stem reaching y = -100 and
on sterling / yen / Euro (replacing Extremes.Bottom
on all five) but TH004 on floating currency;
CapHeight is accepted only on dollar / cent (stem top
1500 = head.yMax, sCapHeight stays 0) and TH004 on
the rest; HorizontalBar.Middle is accepted on
sterling and yen but TH067 on dollar / Euro and TH004
on currency; VerticalPair.Leftmost is accepted on
dollar but TH067 on Euro and TH068 on currency;
Descender / XHeight are TH004 on sterling; and the
examples/ file list, setup.py EXAMPLES and MANIFEST.in
examples entries agree mechanically.

Counts here are this suite only.  Not a GA/freeze/
completion declaration; beta2 maintenance mode, version
unchanged.  Shaper behaviour (currency amount
formatting, right-to-left placement, fallback) and
rasterizer rendering are not verified by this suite.
"""
from __future__ import annotations

import ast
import copy
import json
import re
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
EXAMPLE = ROOT / "examples" / "currency-symbols.tsharp"
OUTLINE = ROOT / "examples" / "outline-currency.json"
RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def run_cli(src_path, outline_path, out_path):
    cmd = CLI + ["--no-config", str(src_path)]
    if outline_path is not None:
        cmd += ["--outline-json", str(outline_path)]
    cmd += ["-o", str(out_path)]
    return subprocess.run(cmd, capture_output=True, text=True,
                          cwd=ROOT)


def materialise(path):
    from fontTools.ttLib import TTFont
    f = TTFont(str(path))
    data = Path(path).read_bytes()
    checksum = sum(
        struct.unpack(">I", data[i:i + 4])[0]
        for i in range(0, len(data) // 4 * 4, 4)) & 0xFFFFFFFF
    return {
        "order": f.getGlyphOrder(),
        "cmap_subs": [(t.format, t.platformID, t.platEncID,
                       dict(t.cmap))
                      for t in f["cmap"].tables],
        "hmtx": {g: f["hmtx"][g] for g in f.getGlyphOrder()},
        "bbox": {g: (f["glyf"][g].xMin, f["glyf"][g].yMin,
                     f["glyf"][g].xMax, f["glyf"][g].yMax)
                 if f["glyf"][g].numberOfContours else None
                 for g in f.getGlyphOrder()},
        "instr": {g: len(f["glyf"][g].program.bytecode)
                  if getattr(f["glyf"][g], "program", None)
                  else 0
                  for g in f.getGlyphOrder()},
        "head_bbox": (f["head"].xMin, f["head"].yMin,
                      f["head"].xMax, f["head"].yMax),
        "hhea": (f["hhea"].ascent, f["hhea"].descent,
                 f["hhea"].advanceWidthMax),
        "os2": (f["OS/2"].sTypoAscender,
                f["OS/2"].sTypoDescender,
                f["OS/2"].usWinAscent, f["OS/2"].usWinDescent,
                f["OS/2"].sxHeight, f["OS/2"].sCapHeight),
        "unicode_ranges": (f["OS/2"].ulUnicodeRange1,
                           f["OS/2"].ulUnicodeRange2,
                           f["OS/2"].ulUnicodeRange3,
                           f["OS/2"].ulUnicodeRange4),
        "codepage_ranges": (f["OS/2"].ulCodePageRange1,
                            f["OS/2"].ulCodePageRange2),
        "tables": set(f.keys()),
        "bytes": len(data),
        "checksum": checksum,
    }


def cmap_by_format(font):
    return {fmt: cmap for fmt, _, _, cmap in font["cmap_subs"]}


def run_variant(src, outline):
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        (td / "probe.tsharp").write_text(src, encoding="utf-8")
        outline_path = None
        if outline is not None:
            outline_path = td / "probe.json"
            outline_path.write_text(
                json.dumps(outline, ensure_ascii=False),
                encoding="utf-8")
        r = run_cli(td / "probe.tsharp", outline_path,
                    td / "out.ttf")
        font = (materialise(td / "out.ttf")
                if r.returncode == 0 else None)
        return r.returncode, r.stdout + r.stderr, font


ANCHORS = ("Contour[0].Extremes.Left.AlignToGrid(); "
           "Contour[0].Extremes.Bottom.AlignToGrid();")


def named_src(names):
    return "".join(f'glyph("{n}") {{ {ANCHORS} }}\n'
                   for n in names)


def named_outline(outline, names):
    shape = outline["glyphs"]["sterling"]
    return {"unitsPerEm": 2048,
            "glyphs": {n: copy.deepcopy(shape) for n in names}}


def main():
    src = EXAMPLE.read_text(encoding="utf-8")
    code = src[src.index('metrics("dollar")'):]
    outline = json.loads(OUTLINE.read_text(encoding="utf-8"))

    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "currency.ttf"
        r = run_cli(EXAMPLE, OUTLINE, out)
        check("currency example compiles warning-free",
              r.returncode == 0 and "warning" not in
              (r.stdout + r.stderr).lower(),
              f"rc={r.returncode}")
        font = materialise(out)
    check("glyph order",
          font["order"] == [".notdef", "dollar", "cent",
                            "sterling", "currency", "yen",
                            "Euro", "space"],
          f"{font['order']}")
    subs = {(fmt, pid, eid) for fmt, pid, eid, _
            in font["cmap_subs"]}
    check("cmap subtable formats/platforms",
          subs == {(4, 3, 1), (12, 3, 10)}, f"{subs}")
    expected_cmap = {0x20: "space", 0x24: "dollar",
                     0xA2: "cent", 0xA3: "sterling",
                     0xA4: "currency", 0xA5: "yen",
                     0x20AC: "Euro"}
    by_fmt = cmap_by_format(font)
    check("Format 4 and 12 both bind the 7 codepoints",
          by_fmt.get(4) == expected_cmap
          and by_fmt.get(12) == expected_cmap,
          f"{by_fmt}")
    check("bboxes",
          font["bbox"]["dollar"] == (250, -100, 850, 1500)
          and font["bbox"]["cent"] == (300, -100, 800, 1500)
          and font["bbox"]["sterling"] == (200, 0, 900, 1400)
          and font["bbox"]["currency"] == (200, 200, 900, 1200)
          and font["bbox"]["yen"] == (200, 0, 900, 1400)
          and font["bbox"]["Euro"] == (150, 0, 950, 1400),
          f"{font['bbox']}")
    check("instruction lengths 26/26/14/26/14/14",
          [font["instr"][g] for g in
           ("dollar", "cent", "sterling", "currency",
            "yen", "Euro")] == [26, 26, 14, 26, 14, 14],
          f"{font['instr']}")
    check("hmtx",
          font["hmtx"]["dollar"] == (1100, 250)
          and font["hmtx"]["cent"] == (1100, 300)
          and font["hmtx"]["sterling"] == (1100, 200)
          and font["hmtx"]["currency"] == (1100, 200)
          and font["hmtx"]["yen"] == (1100, 200)
          and font["hmtx"]["Euro"] == (1250, 150)
          and font["hmtx"]["space"] == (512, 0),
          f"{font['hmtx']}")
    check("head bbox", font["head_bbox"] == (100, -100, 950, 1500),
          f"{font['head_bbox']}")
    check("hhea ascent/descent/advanceWidthMax",
          font["hhea"] == (1500, -100, 1250), f"{font['hhea']}")
    check("OS/2 typo/win/x-height/cap-height",
          font["os2"] == (1500, -100, 1500, 100, 0, 0),
          f"{font['os2']}")
    check("ulUnicodeRange 0x3/0/0/0",
          font["unicode_ranges"] == (0x3, 0, 0, 0),
          f"{[hex(x) for x in font['unicode_ranges']]}")
    check("ulCodePageRange 0x20000001/0",
          font["codepage_ranges"] == (0x20000001, 0),
          f"{[hex(x) for x in font['codepage_ranges']]}")
    check("no GSUB/GPOS/GDEF/COLR/CPAL table",
          not ({"GSUB", "GPOS", "GDEF", "COLR", "CPAL"}
               & font["tables"]),
          f"{sorted(font['tables'])}")
    check("1496 bytes, overall checksum 0xB1B0AFBA",
          font["bytes"] == 1496
          and font["checksum"] == 0xB1B0AFBA,
          f"{font['checksum']:#010x} bytes={font['bytes']}")

    # Omitting metrics(): only asymmetric Euro drops.
    no_metrics = re.sub(r'metrics\("[^"]+"\) \{[^}]*\}\n',
                        "", code)
    rc, out, font = run_variant(no_metrics, outline)
    check("no metrics: Euro 1250->1100, rest reproduced",
          rc == 0 and "warning" not in out.lower()
          and font["hmtx"]["Euro"] == (1100, 150)
          and font["hmtx"]["dollar"] == (1100, 250)
          and font["hmtx"]["cent"] == (1100, 300)
          and font["hmtx"]["space"] == (512, 0),
          f"rc={rc}")

    for value, codes in (("4096", ("TH202",)),
                         ("650", ("TH201", "TH202"))):
        variant = code.replace("advance = 1250",
                               f"advance = {value}", 1)
        rc, out, font = run_variant(variant, outline)
        check(f"Euro advance {value} -> "
              f"{'+'.join(codes)} but builds",
              rc == 0 and all(c in out for c in codes)
              and font["hmtx"]["Euro"] == (int(value), 150),
              f"rc={rc}")

    # Literals duplicate their name bindings.
    for label, pair in (("literal $ + dollar",
                         ["$", "dollar"]),
                        ("literal pound + sterling",
                         ["£", "sterling"]),
                        ("literal euro + Euro",
                         ["€", "Euro"]),
                        ("literal yen + yen",
                         ["¥", "yen"])):
        rc, out, _ = run_variant(
            named_src(pair), named_outline(outline, pair))
        check(f"{label} -> TH040",
              rc == 1 and "TH040" in out, f"rc={rc}")

    # The obvious names bind nothing and coexist dead.
    for label, pair, cmap in (
            ("pound dead next to sterling",
             ["pound", "sterling"], {0xA3: "sterling"}),
            ("euro dead next to Euro",
             ["euro", "Euro"], {0x20AC: "Euro"}),
            ("uni20AC dead next to Euro",
             ["uni20AC", "Euro"], {0x20AC: "Euro"}),
            ("Dollar dead next to dollar",
             ["Dollar", "dollar"], {0x24: "dollar"})):
        rc, out, font = run_variant(
            named_src(pair), named_outline(outline, pair))
        check(label,
              rc == 0 and "warning" not in out.lower()
              and cmap_by_format(font).get(4) == cmap,
              f"rc={rc}")
    dead = ["dollarSign", "centSign", "poundSign",
            "yenSign", "euroSign", "currencySign",
            "wonSign", "rupeeSign"]
    rc, out, font = run_variant(
        named_src(dead), named_outline(outline, dead))
    check("*Sign names bind no codepoint",
          rc == 0 and "warning" not in out.lower()
          and cmap_by_format(font).get(4) == {}
          and cmap_by_format(font).get(12) == {},
          f"rc={rc}")
    dead = ["won", "rupee", "ruble", "bitcoin", "peso",
            "IndianRupee", "indianrupee"]
    rc, out, font = run_variant(
        named_src(dead), named_outline(outline, dead))
    check("won/rupee/ruble/bitcoin/peso/IndianRupee dead",
          rc == 0 and "warning" not in out.lower()
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")
    suffixed = ["dollar.oldstyle", "euro.alt", "yen.full",
                "dollar.tabular", "Euro.alt"]
    rc, out, font = run_variant(
        named_src(suffixed), named_outline(outline, suffixed))
    check("suffixed names bind no codepoint",
          rc == 0 and "warning" not in out.lower()
          and cmap_by_format(font).get(4) == {},
          f"rc={rc}")

    # Older AGL names bind; shekel does not.
    others = ["florin", "franc", "lira", "peseta", "dong",
              "shekel"]
    rc, out, font = run_variant(
        named_src(others), named_outline(outline, others))
    check("florin/franc/lira/peseta/dong bind, shekel dead",
          rc == 0 and cmap_by_format(font).get(4) == {
              0x192: "florin", 0x20A3: "franc",
              0x20A4: "lira", 0x20A7: "peseta",
              0x20AB: "dong"},
          f"rc={rc}")

    # Literals bind; post names differ for the euro sign.
    literals = ["$", "¢", "£", "¤", "¥", "€"]
    rc, out, font = run_variant(
        named_src(literals), named_outline(outline, literals))
    check("literal signs bind, euro post name uni20AC",
          rc == 0 and "warning" not in out.lower()
          and font["order"] == [".notdef", "$", "¢", "£",
                                "¤", "¥", "uni20AC"]
          and cmap_by_format(font).get(4) == {
              0x24: "$", 0xA2: "¢", 0xA3: "£",
              0xA4: "¤", 0xA5: "¥", 0x20AC: "uni20AC"},
          f"rc={rc}")
    fullwidth = ["￥", "＄", "￠", "￡", "￦"]
    rc, out, font = run_variant(
        named_src(fullwidth),
        named_outline(outline, fullwidth))
    check("fullwidth literals bind with uniFFxx post names",
          rc == 0 and font["order"] == [
              ".notdef", "uniFFE5", "uniFF04", "uniFFE0",
              "uniFFE1", "uniFFE6"]
          and cmap_by_format(font).get(4) == {
              0xFF04: "uniFF04", 0xFFE0: "uniFFE0",
              0xFFE1: "uniFFE1", 0xFFE5: "uniFFE5",
              0xFFE6: "uniFFE6"},
          f"rc={rc}")
    newer = ["₩", "₹", "₽", "₿", "₺", "₴", "₸"]
    rc, out, font = run_variant(
        named_src(newer), named_outline(outline, newer))
    check("newer currency literals bind with uni20xx names",
          rc == 0 and font["order"] == [
              ".notdef", "uni20A9", "uni20B9", "uni20BD",
              "uni20BF", "uni20BA", "uni20B4", "uni20B8"]
          and cmap_by_format(font).get(4) == {
              0x20A9: "uni20A9", 0x20B4: "uni20B4",
              0x20B8: "uni20B8", 0x20B9: "uni20B9",
              0x20BA: "uni20BA", 0x20BD: "uni20BD",
              0x20BF: "uni20BF"},
          f"rc={rc}")

    # Range bits isolated.
    for label, names, ur, cp in (
            ("dollar alone", ["dollar"],
             (0x1, 0, 0, 0), (0x20000001, 0)),
            ("cent alone", ["cent"],
             (0x2, 0, 0, 0), (0x1, 0)),
            ("Euro alone", ["Euro"],
             (0, 0, 0, 0), (0, 0))):
        rc, out, font = run_variant(
            named_src(names), named_outline(outline, names))
        check(f"range bits: {label}",
              rc == 0 and font["unicode_ranges"] == ur
              and font["codepage_ranges"] == cp,
              f"rc={rc} ur={font['unicode_ranges'] if font else None}")

    # Anchors follow the geometry.
    def insert_selector(glyph, selector):
        old = f'glyph("{glyph}") {{\n  Contour[0].Extremes.Left'
        new = (f'glyph("{glyph}") {{\n'
               f'  {selector}.AlignToGrid();\n'
               '  Contour[0].Extremes.Left')
        assert code.count(old) == 1, (glyph, selector)
        return code.replace(old, new, 1)

    for glyph in ("dollar", "cent", "sterling", "yen",
                  "Euro"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "Baseline"), outline)
        check(f"{glyph} Baseline accepted",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    rc, out, _ = run_variant(
        insert_selector("currency", "Baseline"), outline)
    check("currency Baseline -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    for glyph in ("dollar", "cent"):
        rc, out, font = run_variant(
            insert_selector(glyph, "CapHeight"), outline)
        check(f"{glyph} CapHeight accepted, sCapHeight 0",
              rc == 0 and "warning" not in out.lower()
              and font["os2"][5] == 0,
              f"rc={rc}")
    for glyph in ("sterling", "currency", "yen", "Euro"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "CapHeight"), outline)
        check(f"{glyph} CapHeight -> TH004",
              rc == 1 and "TH004" in out, f"rc={rc}")
    for glyph in ("sterling", "yen"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "HorizontalBar.Middle"),
            outline)
        check(f"{glyph} HorizontalBar.Middle accepted",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    for glyph in ("dollar", "Euro"):
        rc, out, _ = run_variant(
            insert_selector(glyph, "HorizontalBar.Middle"),
            outline)
        check(f"{glyph} HorizontalBar.Middle -> TH067",
              rc == 1 and "TH067" in out, f"rc={rc}")
    rc, out, _ = run_variant(
        insert_selector("currency", "HorizontalBar.Middle"),
        outline)
    check("currency HorizontalBar.Middle -> TH004",
          rc == 1 and "TH004" in out, f"rc={rc}")
    rc, out, _ = run_variant(
        insert_selector("dollar", "VerticalPair.Leftmost"),
        outline)
    check("dollar VerticalPair.Leftmost accepted",
          rc == 0 and "warning" not in out.lower(),
          f"rc={rc}")
    rc, out, _ = run_variant(
        insert_selector("Euro", "VerticalPair.Leftmost"),
        outline)
    check("Euro VerticalPair.Leftmost -> TH067",
          rc == 1 and "TH067" in out, f"rc={rc}")
    rc, out, _ = run_variant(
        insert_selector("currency", "VerticalPair.Leftmost"),
        outline)
    check("currency VerticalPair.Leftmost -> TH068",
          rc == 1 and "TH068" in out, f"rc={rc}")
    for selector in ("Descender", "XHeight"):
        rc, out, _ = run_variant(
            insert_selector("sterling", selector), outline)
        check(f"sterling {selector} -> TH004",
              rc == 1 and "TH004" in out, f"rc={rc}")

    # Replacement forms documented in the example header.
    def replace_selector(glyph, selector, extreme):
        old = f"  Contour[0].Extremes.{extreme}.AlignToGrid();"
        i = code.index(f'glyph("{glyph}")')
        j = code.index(old, i)
        return (code[:j] + f"  {selector}.AlignToGrid();"
                + code[j + len(old):])

    for glyph in ("dollar", "cent", "sterling", "yen",
                  "Euro"):
        rc, out, _ = run_variant(
            replace_selector(glyph, "Baseline", "Bottom"),
            outline)
        check(f"{glyph} Baseline replaces Extremes.Bottom",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    rc, out, font = run_variant(
        replace_selector("dollar", "CapHeight", "Top"),
        outline)
    check("dollar CapHeight replaces Extremes.Top",
          rc == 0 and "warning" not in out.lower()
          and font["os2"][5] == 0,
          f"rc={rc}")
    for glyph in ("sterling", "yen"):
        rc, out, _ = run_variant(
            replace_selector(glyph, "HorizontalBar.Middle",
                             "Bottom"),
            outline)
        check(f"{glyph} HorizontalBar replaces Extremes.Bottom",
              rc == 0 and "warning" not in out.lower(),
              f"rc={rc}")
    rc, out, _ = run_variant(
        replace_selector("dollar", "VerticalPair.Leftmost",
                         "Left"),
        outline)
    check("dollar VerticalPair replaces Extremes.Left",
          rc == 0 and "warning" not in out.lower(),
          f"rc={rc}")

    # Mechanical list agreement: examples/ == setup.py
    # EXAMPLES (+ README.md, sdist-only) == MANIFEST.in
    # examples entries.
    on_disk = {p.name for p in (ROOT / "examples").iterdir()
               if p.is_file()}
    tree = ast.parse((ROOT / "setup.py").read_text(encoding="utf-8"))
    examples_list = None
    for node in tree.body:
        if (isinstance(node, ast.Assign)
                and any(isinstance(t, ast.Name)
                        and t.id == "EXAMPLES"
                        for t in node.targets)):
            examples_list = ast.literal_eval(node.value)
    check("setup.py EXAMPLES == examples/ minus README.md",
          examples_list is not None
          and set(examples_list) == on_disk - {"README.md"}
          and len(examples_list) == len(set(examples_list)),
          f"disk={len(on_disk)} setup={len(examples_list or [])}")
    manifest = set(re.findall(
        r"examples/([A-Za-z0-9._-]+)",
        (ROOT / "MANIFEST.in").read_text(encoding="utf-8")))
    check("MANIFEST.in examples entries == examples/ files",
          manifest == on_disk,
          f"manifest={len(manifest)} disk={len(on_disk)}")

    for doc in ("examples/README.md", "docs/examples.md",
                "docs/tutorial.md", "docs/faq.md"):
        text = (ROOT / doc).read_text(encoding="utf-8")
        check(f"{doc} mentions currency example",
              "currency-symbols.tsharp" in text
              and "outline-currency.json" in text)

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
