#!/usr/bin/env python3
"""compiler145 system A: real-use verification (beta2 maintenance).

The three required uses were run end to end on fonts/examples
different from compiler130-144 (fib+Collatz, bubble sort, Rule 110,
Game of Life, Brainfuck, Langton's ant, Minsky machine, abelian
sandpile, busy beaver, Tower of Hanoi, Josephus, KMP, Dijkstra,
knapsack, BFS maze; DejaVu/Liberation/Free/Noto Sans+Serif+Mono/
cmr10/cmmi10/msam10/msbm10/cmsy10/cmex10/OpenSymbol/eufm10/
esint10 faces already used there):

1. Turing-complete play: Kruskal's MST with union-find (7 nodes,
   11 edges as flattened (u, v, w) triples bubble-sorted by
   weight, parent tape with root chasing; MST weight 39 over
   6 accepted / 5 rejected edges, verified against an
   independent Python Kruskal), outline borrowed from
   Noto Mono Regular glyph K.
2. Easier hinting: quarter/eighth/beamed notes from IPA P Gothic
   (1/1/1/2 contours), a stem token on the quarter note
   (VerticalPair.Leftmost.Width), ppem bands on the beamed
   eighth notes.
3. Modifying an existing font: Noto Sans Symbols Regular
   (UPEM 1000, 1,218 glyphs) glyphs flat and natural,
   keep-append.

Friction found was diagnostic, not semantic.  Probing the
natural next spellings showed bare/generic or misleading
diagnostics for: disjoint_set/union_find/DisjointSet
declarations and a dsu type, tape record fields
parent/rank/root/leader/src/dst/from/to, data.sort_by/sortBy
(reported as .sort()), sort/sorted/union/mst builtins, a
comparator lambda data.sort((a, b) => a - b) (misdiagnosed as
a comma-separated declaration) and sort_by(data, a => a),
NoteHead/Flag/Beam/Note/Accidental/Flat/Natural/Sharp/Clef
selectors (sent to raw_pt), and glyph("quarter-note"/
"eighth-note"/"musical-note"/"beamed-eighth-notes"/
"beamed-sixteenth-notes"/"flat-sign"/"natural-sign"/
"sharp-sign"/"accidental-flat").  These tests pin the
diag-catalog fixes; normal-input output bytes are unchanged
(hashes compared against the pre-edit baseline).
Not a GA/freeze/completion declaration.
"""
from __future__ import annotations
import hashlib, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
MONO = Path("/usr/share/fonts/truetype/noto/NotoMono-Regular.ttf")
IPA = Path("/usr/share/fonts/opentype/ipafont-gothic/ipagp.ttf")
SYM = Path("/usr/share/fonts/truetype/noto/"
           "NotoSansSymbols-Regular.ttf")
RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def run(args, cwd=None):
    r = subprocess.run(CLI + args, capture_output=True, text=True,
                       cwd=cwd or ROOT)
    return r.returncode, r.stdout, r.stderr


KRUSKAL = """\
// Kruskal MST, 7 nodes, 11 edges (u,v,w triples at data[20..]).
// parent tape data[0..6], result tape.
tape<int, 128> data;
tape<int, 4> result;
prep {
  var i: int = 0;
  while (i < 7) { data[i] = i; i += 1; }
  data[20]=0; data[21]=1; data[22]=7;
  data[23]=0; data[24]=3; data[25]=5;
  data[26]=1; data[27]=2; data[28]=8;
  data[29]=1; data[30]=3; data[31]=9;
  data[32]=1; data[33]=4; data[34]=7;
  data[35]=2; data[36]=4; data[37]=5;
  data[38]=3; data[39]=4; data[40]=15;
  data[41]=3; data[42]=5; data[43]=6;
  data[44]=4; data[45]=5; data[46]=8;
  data[47]=4; data[48]=6; data[49]=9;
  data[50]=5; data[51]=6; data[52]=11;
  // bubble sort triples by weight
  var a: int = 0;
  while (a < 11) {
    var b: int = 0;
    while (b < 10 - a) {
      if (data[22 + b * 3] > data[25 + b * 3]) {
        var t: int = 0;
        var k: int = 0;
        while (k < 3) {
          t = data[20 + b * 3 + k];
          data[20 + b * 3 + k] = data[23 + b * 3 + k];
          data[23 + b * 3 + k] = t;
          k += 1;
        }
      }
      b += 1;
    }
    a += 1;
  }
  var total: int = 0;
  var accepted: int = 0;
  var rejected: int = 0;
  var e: int = 0;
  while (e < 11) {
    var ru: int = data[20 + e * 3];
    while (data[ru] != ru) { ru = data[ru]; }
    var rv: int = data[21 + e * 3];
    while (data[rv] != rv) { rv = data[rv]; }
    if (ru != rv) {
      data[ru] = rv;
      total += data[22 + e * 3];
      accepted += 1;
    } else {
      rejected += 1;
    }
    e += 1;
  }
  result[0] = total;
  result[1] = accepted;
  result[2] = rejected;
}
glyph("K") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  compute {
    Contour[0].Extremes.Left.ShiftX(cast<px>(result[0] % 4));
  }
}
glyph("space") {}
"""

HINT = """\
tokens {
  val stem = 180.funits;
}
glyph("♩") {
  VerticalPair.Leftmost.Width.ConstrainTo(Tokens.stem);
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
}
glyph("♪") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
}
glyph("♫") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  when (ppem) {
    in 9..13 => Contour[0].Extremes.Left.ShiftX(0.5.px);
    in 14..24 => Contour[0].Extremes.Left.ShiftX(0.25.px);
  }
}
glyph("♬") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
}
glyph("space") {}
"""

MODIFY = """\
glyph("♭") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
}
glyph("♮") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
}
"""

H = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
     ' Baseline.AlignToGrid(); }\n')
ONE = ('Contour[0].Extremes.Left.AlignToGrid();'
       ' Contour[0].Extremes.Bottom.AlignToGrid();')
TWO = (ONE + ' Contour[1].Extremes.Left.AlignToGrid();'
       ' Contour[1].Extremes.Bottom.AlignToGrid();')


def main():
    for label, font in (("NotoMono", MONO), ("IPAPGothic", IPA),
                        ("NotoSansSymbols", SYM)):
        check(f"real font present {label}", font.is_file(),
              str(font))

    # Independent Kruskal cross-check of the graph above.
    edges = [(0, 1, 7), (0, 3, 5), (1, 2, 8), (1, 3, 9),
             (1, 4, 7), (2, 4, 5), (3, 4, 15), (3, 5, 6),
             (4, 5, 8), (4, 6, 9), (5, 6, 11)]
    parent = list(range(7))

    def find(x):
        while parent[x] != x:
            x = parent[x]
        return x

    total = accepted = rejected = 0
    for u, v, w in sorted(edges, key=lambda e: e[2]):
        if find(u) != find(v):
            parent[find(u)] = find(v)
            total += w
            accepted += 1
        else:
            rejected += 1
    check("Kruskal simulation: total 39, accepted 6, "
          "rejected 5",
          (total, accepted, rejected) == (39, 6, 5),
          f"total={total} accepted={accepted} "
          f"rejected={rejected}")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- 1. Turing-complete play: Kruskal MST ----------
        k_src = src("kruskal.tsharp", KRUSKAL)
        rc, out, err = run(["--no-config", k_src,
                            "--outline-font", str(MONO),
                            "-o", str(tmp / "kruskal.ttf")])
        check("Kruskal standalone (Noto Mono K)",
              rc == 0 and (tmp / "kruskal.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "kruskal.ttf"))
            check("Kruskal glyphs + K instructions + prep",
                  f.getGlyphOrder() == [".notdef", "K", "space"]
                  and len(f["glyf"]["K"].program.bytecode) > 0
                  and len(f["prep"].program.bytecode) > 0,
                  str(f.getGlyphOrder()))
            got = hashlib.sha256(
                (tmp / "kruskal.ttf").read_bytes()).hexdigest()
            check("Kruskal bytes unchanged from baseline",
                  got == "a7ed094fe77887bf7def2dfc35c0a3af307b"
                         "e3a4d59478d89275a6f70a31ebde", got[:16])

        # --- 2. Hinting: music notes, token, ppem bands -----
        hint = src("hint.tsharp", HINT)
        rc, out, err = run(["--no-config", hint,
                            "--outline-font", str(IPA),
                            "-o", str(tmp / "hint.ttf")])
        check("hinting standalone (IPA P Gothic)",
              rc == 0 and (tmp / "hint.ttf").is_file()
              and "warning" not in err, (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "hint.ttf"))
            check("hint cvt stem token + glyph order",
                  list(f["cvt "].values) == [180]
                  and f.getGlyphOrder()
                  == [".notdef", "uni2669", "uni266A",
                      "uni266B", "uni266C", "space"],
                  str(list(f["cvt "].values)))
            got = hashlib.sha256(
                (tmp / "hint.ttf").read_bytes()).hexdigest()
            check("hint bytes unchanged from baseline",
                  got == "ac46cd142d81a12835773cf63bc3291e509f"
                         "017554bf7a78766f8689c09f1039", got[:16])

        # Post names resolve as written (no fix needed).
        p = src("probe.tsharp",
                'glyph("musicalnote") { ' + ONE + ' }\n'
                'glyph("musicalnotedbl") { ' + ONE + ' }\n'
                'glyph("uni2669") { ' + ONE + ' }\n'
                'glyph("space") {}\n')
        rc, out, err = run(["--no-config", p, "--check",
                            "--outline-font", str(IPA)])
        check("musicalnote/musicalnotedbl/uni2669 post "
              "names resolve", rc == 0, (out + err)[:160])

        # --- 3. Modify Noto Sans Symbols flat/natural -------
        mod = src("modify.tsharp", MODIFY)
        rc, out, err = run(["--no-config", mod, "--input-font",
                            str(SYM), "-o",
                            str(tmp / "modified.ttf")])
        check("modify Noto Sans Symbols flat+natural",
              rc == 0 and (tmp / "modified.ttf").is_file(),
              (out + err)[:200])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(SYM))
            after = TTFont(str(tmp / "modified.ttf"))
            check("modify grew flat/natural, kept glyphs",
                  len(after["glyf"]["uni266D"].program.bytecode)
                  > len(before["glyf"]["uni266D"]
                        .program.bytecode)
                  and len(after["glyf"]["uni266E"]
                          .program.bytecode)
                  > len(before["glyf"]["uni266E"]
                        .program.bytecode)
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 1218
                  and len(after["fpgm"].program.bytecode)
                  == len(before["fpgm"].program.bytecode)
                  == 3596)
            got = hashlib.sha256(
                (tmp / "modified.ttf").read_bytes()).hexdigest()
            check("modify bytes unchanged from baseline",
                  got == "9ac8ad465d342546cde80b6ce3d22f5514df"
                         "6b2bf1aee3087a5f9fd9ed193ac3", got[:16])

        # --- Diagnostic friction ----------------------------
        def diag(name, text, needle, args=(), absent=None):
            p = src("probe.tsharp", text)
            rc, out, err = run(["--no-config", p, "--check",
                                *args])
            check(name, rc == 1 and needle in err
                  and (absent is None or absent not in err),
                  err.strip()[:240])
            return err

        outline = ("--outline-font", str(IPA))
        tape = "tape<int, 64> data;\n"
        diag("TH001 disjoint_set decl explained",
             "disjoint_set<int> d;\n" + H,
             "`disjoint_set` 型はありません。"
             "素集合は親配列の tape で表してください")
        diag("TH001 union_find decl explained",
             "union_find d;\n" + H,
             "`union_find` 型はありません")
        diag("TH001 DisjointSet decl explained",
             "DisjointSet d;\n" + H,
             "`DisjointSet` 型はありません")
        diag("TH051 dsu type explained",
             "prep { var d: dsu = 0; }\n" + H,
             "`dsu` 型はありません。素集合は親配列の tape")
        diag("TH059 parent is a tape element",
             tape + "prep { var x: int = data.parent; }\n" + H,
             "tape に `.parent` フィールドはありません")
        diag("TH059 rank is a tape section",
             tape + "prep { var x: int = data.rank; }\n" + H,
             "tape に `.rank` フィールドはありません")
        diag("TH059 root is a tape element",
             tape + "prep { var x: int = data.root; }\n" + H,
             "tape に `.root` フィールドはありません")
        diag("TH059 src is an edge triple",
             tape + "prep { var x: int = data.src; }\n" + H,
             "辺は (始点, 終点, 重み) の3つ組を平坦化して")
        diag("TH059 dst is an edge triple",
             tape + "prep { var x: int = data.dst; }\n" + H,
             "tape に `.dst` フィールドはありません")
        diag("TH059 from is an edge triple",
             tape + "prep { var x: int = data.from; }\n" + H,
             "tape に `.from` フィールドはありません")
        diag("TH059 to is an edge triple",
             tape + "prep { var x: int = data.to; }\n" + H,
             "tape に `.to` フィールドはありません")
        diag("TH059 sort_by named as itself",
             tape + "prep { var x: int = data.sort_by(1); }\n"
             + H, "tape に `.sort_by()` はありません",
             absent="tape に `.sort()` はありません")
        diag("TH059 sortBy named as itself",
             tape + "prep { var x: int = data.sortBy(1); }\n"
             + H, "tape に `.sortBy()` はありません")
        diag("TH057 sort explained",
             tape + "prep { sort(data); }\n" + H,
             "組み込み関数 `sort` はありません")
        diag("TH057 sorted explained",
             tape + "prep { var x: int = sorted(data); }\n" + H,
             "組み込み関数 `sorted` はありません")
        diag("TH057 union is parent tape",
             "prep { var x: int = union(1, 2); }\n" + H,
             "組み込み関数 `union` はありません。"
             "素集合は親配列の tape で表し")
        diag("TH057 mst explained",
             "prep { var x: int = mst(1); }\n" + H,
             "組み込み関数 `mst` はありません")
        diag("TH001 comparator lambda is not a declaration",
             tape + "prep { var x: int = "
             "data.sort((a, b) => a - b); }\n" + H,
             "ラムダ式はありません",
             absent="変数は1宣言に1つだけです")
        diag("TH001 key lambda explained",
             tape + "prep { var x: int = "
             "sort_by(data, a => a); }\n" + H,
             "ラムダ式はありません")
        diag("TH004 NoteHead is one contour",
             'glyph("♩") { NoteHead.AlignToGrid(); ' + ONE
             + " }\n",
             "`NoteHead` セレクタはありません。"
             "音符の頭も符幹も旗・連桁も輪郭の一部です",
             args=outline, absent="raw_pt(n)")
        diag("TH004 Flag is one contour",
             'glyph("♪") { Flag.AlignToGrid(); ' + ONE + " }\n",
             "`Flag` セレクタはありません",
             args=outline, absent="raw_pt(n)")
        diag("TH004 Beam is one contour",
             'glyph("♫") { Beam.AlignToGrid(); ' + ONE + " }\n",
             "`Beam` セレクタはありません",
             args=outline, absent="raw_pt(n)")
        diag("TH004 Note is one contour",
             'glyph("♩") { Note.AlignToGrid(); ' + ONE + " }\n",
             "符幹の太さなら VerticalPair.Leftmost.Width",
             args=outline, absent="raw_pt(n)")
        diag("TH004 Accidental is contours",
             'glyph("♭") { Accidental.AlignToGrid(); ' + TWO
             + " }\n", "変化記号は独立した輪郭です",
             args=outline, absent="raw_pt(n)")
        diag("TH004 Flat is contours",
             'glyph("♭") { Flat.AlignToGrid(); ' + TWO + " }\n",
             "`Flat` セレクタはありません",
             args=outline, absent="raw_pt(n)")
        diag("TH004 Natural is contours",
             'glyph("♮") { Natural.AlignToGrid(); ' + TWO
             + " }\n", "`Natural` セレクタはありません",
             args=outline, absent="raw_pt(n)")
        diag("TH004 Sharp is contours",
             'glyph("♯") { Sharp.AlignToGrid(); ' + TWO + " }\n",
             "`Sharp` セレクタはありません",
             args=outline, absent="raw_pt(n)")
        diag("TH004 Clef is a contour",
             'glyph("♩") { Clef.AlignToGrid(); ' + ONE + " }\n",
             "音部記号は独立した輪郭です",
             args=outline, absent="raw_pt(n)")
        diag("TH071 quarter-note decoded",
             'glyph("quarter-note") { ' + ONE + " }\n",
             '`quarter-note` というグリフ名は解決されません。'
             '♩ なら glyph("♩") か post 名 '
             'glyph("uni2669")', args=outline)
        diag("TH071 eighth-note decoded",
             'glyph("eighth-note") { ' + ONE + " }\n",
             '`eighth-note` というグリフ名は解決されません。'
             '♪ なら glyph("♪") か post 名 '
             'glyph("musicalnote")', args=outline)
        diag("TH071 musical-note decoded",
             'glyph("musical-note") { ' + ONE + " }\n",
             '`musical-note` というグリフ名は解決されません。'
             '♪ なら glyph("♪") か post 名 '
             'glyph("musicalnote")', args=outline)
        diag("TH071 beamed-eighth-notes decoded",
             'glyph("beamed-eighth-notes") { ' + ONE + " }\n",
             '`beamed-eighth-notes` というグリフ名は解決'
             'されません。♫ なら glyph("♫") か post 名 '
             'glyph("musicalnotedbl")', args=outline)
        diag("TH071 beamed-sixteenth-notes decoded",
             'glyph("beamed-sixteenth-notes") { ' + TWO
             + " }\n",
             '`beamed-sixteenth-notes` というグリフ名は解決'
             'されません。♬ なら glyph("♬") か post 名 '
             'glyph("uni266C")', args=outline)
        diag("TH071 flat-sign decoded",
             'glyph("flat-sign") { ' + TWO + " }\n",
             '`flat-sign` というグリフ名は解決されません。'
             '♭ なら glyph("♭") か post 名 '
             'glyph("uni266D")', args=outline)
        diag("TH071 natural-sign decoded",
             'glyph("natural-sign") { ' + TWO + " }\n",
             '`natural-sign` というグリフ名は解決されません。'
             '♮ なら glyph("♮") か post 名 '
             'glyph("uni266E")', args=outline)
        diag("TH071 sharp-sign decoded",
             'glyph("sharp-sign") { ' + TWO + " }\n",
             '`sharp-sign` というグリフ名は解決されません。'
             '♯ なら glyph("♯") か post 名 '
             'glyph("uni266F")', args=outline)
        diag("TH071 accidental-flat decoded",
             'glyph("accidental-flat") { ' + TWO + " }\n",
             '`accidental-flat` というグリフ名は解決'
             'されません。♭ なら glyph("♭") か post 名 '
             'glyph("uni266D")', args=outline)

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
