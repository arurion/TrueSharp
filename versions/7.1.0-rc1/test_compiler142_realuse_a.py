#!/usr/bin/env python3
"""compiler142 system A: real-use verification (beta2 maintenance).

The three required uses were run end to end on fonts/examples
different from compiler130-141 (fib+Collatz, bubble sort, Rule 110,
Game of Life, Brainfuck, Langton's ant, Minsky machine, abelian
sandpile, busy beaver, Tower of Hanoi, Josephus, KMP;
DejaVu/Liberation/Free/Noto Sans+Serif Regular/cmr10/cmmi10/
msam10/msbm10/cmsy10/OpenSymbol faces already used there):

1. Turing-complete play: Dijkstra shortest paths on a 6-node
   graph (edges 0-1:7 0-2:9 0-5:14 1-2:10 1-3:15 2-3:11 2-5:2
   3-4:6 4-5:9; distances [0,7,9,20,20,11], verified against an
   independent Python simulation), outline borrowed from eufm10
   glyph D.  No priority queue: unvisited nodes are scanned.
2. Easier hinting: @ # + ~ from Liberation Sans Regular
   (2/2/1/1 contours), a stem token on # and +, ppem bands on @.
3. Modifying an existing font: Noto Sans Bold (UPEM 1000,
   3,317 glyphs) glyphs copyright and registered, keep-append.

Friction found was diagnostic, not semantic.  Probing the
natural next spellings showed bare/generic or misleading
diagnostics for: inf/Infinity/INT_MAX sentinels, argmin and
priority_queue/heapq, visited-set data.add/has/includes,
var dist: int[6];, tape<int, 6, 6>, tape<int[6]>,
list/set/vector<int> inside prep, tuple assignment,
AtSign/Hash/Tilde/Copyright/Registered/OuterRing/InnerLetter
selectors (Copyright did-you-meaned to CapHeight, the rest
sent to raw_pt), bare Inner/Outer, CenterHorizontally/
CenterInAdvance/AlignCenter methods, and glyph("at-sign"/
"hash"/"plus-sign"/"copyright-sign"/"(c)"/"registered-sign"/
"(tm)").  These tests pin the diag-catalog fixes; normal-input
output bytes are unchanged (hashes compared against the
pre-edit baseline).  Not a GA/freeze/completion declaration.
"""
from __future__ import annotations
import hashlib, heapq, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
EUFM = Path("/usr/share/fonts/truetype/lyx/eufm10.ttf")
SANS = Path("/usr/share/fonts/truetype/liberation/"
            "LiberationSans-Regular.ttf")
NOTO_BOLD = Path("/usr/share/fonts/truetype/noto/"
                 "NotoSans-Bold.ttf")
RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def run(args, cwd=None):
    r = subprocess.run(CLI + args, capture_output=True, text=True,
                       cwd=cwd or ROOT)
    return r.returncode, r.stdout, r.stderr


DIJKSTRA = """\
// Dijkstra: 6 nodes, edges 0-1:7 0-2:9 0-5:14 1-2:10 1-3:15
// 2-3:11 2-5:2 3-4:6 4-5:9. Distances [0,7,9,20,20,11].
tape<int, 64> data;
tape<int, 4> result;
prep {
  var i: int = 0;
  while (i < 36) { data[i] = 0; i += 1; }
  data[0*6+1]=7; data[1*6+0]=7;
  data[0*6+2]=9; data[2*6+0]=9;
  data[0*6+5]=14; data[5*6+0]=14;
  data[1*6+2]=10; data[2*6+1]=10;
  data[1*6+3]=15; data[3*6+1]=15;
  data[2*6+3]=11; data[3*6+2]=11;
  data[2*6+5]=2; data[5*6+2]=2;
  data[3*6+4]=6; data[4*6+3]=6;
  data[4*6+5]=9; data[5*6+4]=9;
  i = 0;
  while (i < 6) { data[40+i] = 999; data[50+i] = 0; i += 1; }
  data[40] = 0;
  var step: int = 0;
  while (step < 6) {
    var u: int = 0 - 1;
    var best: int = 1000;
    i = 0;
    while (i < 6) {
      if (data[50+i] == 0) {
        if (data[40+i] < best) { best = data[40+i]; u = i; }
      }
      i += 1;
    }
    data[50+u] = 1;
    var v: int = 0;
    while (v < 6) {
      var w: int = data[u*6+v];
      if (w > 0) {
        if (data[40+u] + w < data[40+v]) {
          data[40+v] = data[40+u] + w;
        }
      }
      v += 1;
    }
    step += 1;
  }
  result[0] = data[43];
  result[1] = data[44];
  result[2] = data[45];
  result[3] = data[40]+data[41]+data[42]+data[43]+data[44]+data[45];
}
glyph("D") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  compute {
    Contour[0].Extremes.Left.ShiftX(cast<px>(result[0] % 3));
  }
}
glyph("space") {}
"""

HINT = """\
tokens {
  val stem = 280.funits;
}
glyph("@") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
  when (ppem) {
    in 9..13 => Contour[0].Extremes.Left.ShiftX(0.5.px);
    in 14..24 => Contour[0].Extremes.Left.ShiftX(0.25.px);
  }
}
glyph("#") {
  VerticalPair.Leftmost.Width.ConstrainTo(Tokens.stem);
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
}
glyph("+") {
  HorizontalBar.Middle.Height.ConstrainTo(Tokens.stem);
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
}
glyph("~") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
}
glyph("space") {}
"""

MODIFY = """\
glyph("©") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
  Contour[2].Extremes.Left.AlignToGrid();
  Contour[2].Extremes.Bottom.AlignToGrid();
}
glyph("®") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
  Contour[2].Extremes.Left.AlignToGrid();
  Contour[2].Extremes.Bottom.AlignToGrid();
  Contour[3].Extremes.Left.AlignToGrid();
  Contour[3].Extremes.Bottom.AlignToGrid();
}
"""

H = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
     ' Baseline.AlignToGrid(); }\n')
ONE = ('Contour[0].Extremes.Left.AlignToGrid();'
       ' Contour[0].Extremes.Bottom.AlignToGrid();')
TWO = (ONE + ' Contour[1].Extremes.Left.AlignToGrid();'
       ' Contour[1].Extremes.Bottom.AlignToGrid();')


def main():
    for label, font in (("eufm10", EUFM),
                        ("LiberationSans-Regular", SANS),
                        ("NotoSans-Bold", NOTO_BOLD)):
        check(f"real font present {label}", font.is_file(),
              str(font))

    # Independent Dijkstra simulation.
    edges = [(0, 1, 7), (0, 2, 9), (0, 5, 14), (1, 2, 10),
             (1, 3, 15), (2, 3, 11), (2, 5, 2), (3, 4, 6),
             (4, 5, 9)]
    adj = [[] for _ in range(6)]
    for a, b, w in edges:
        adj[a].append((b, w))
        adj[b].append((a, w))
    dist = [999] * 6
    dist[0] = 0
    pq = [(0, 0)]
    while pq:
        d, u = heapq.heappop(pq)
        if d != dist[u]:
            continue
        for v, w in adj[u]:
            if d + w < dist[v]:
                dist[v] = d + w
                heapq.heappush(pq, (dist[v], v))
    check("dijkstra simulation: distances + sum 67",
          dist == [0, 7, 9, 20, 20, 11] and sum(dist) == 67,
          f"dist={dist}")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- 1. Turing-complete play: Dijkstra --------------
        dij_src = src("dijkstra.trs", DIJKSTRA)
        rc, out, err = run(["--no-config", dij_src,
                            "--outline-font", str(EUFM),
                            "-o", str(tmp / "dijkstra.ttf")])
        check("dijkstra standalone (eufm10 D)",
              rc == 0 and (tmp / "dijkstra.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "dijkstra.ttf"))
            check("dijkstra glyphs + D instructions + prep",
                  f.getGlyphOrder() == [".notdef", "D", "space"]
                  and len(f["glyf"]["D"].program.bytecode) > 0
                  and len(f["prep"].program.bytecode) > 0,
                  str(f.getGlyphOrder()))
            got = hashlib.sha256(
                (tmp / "dijkstra.ttf").read_bytes()).hexdigest()
            check("dijkstra bytes unchanged from baseline",
                  got == "624630d1b7ae0c0bc931f341a5fb04d91e5"
                         "11ec5243f32544dd393f9a688cfca", got[:16])

        # --- 2. Hinting: @ # + ~, token, ppem bands ----------
        hint = src("hint.tsharp", HINT)
        rc, out, err = run(["--no-config", hint,
                            "--outline-font", str(SANS),
                            "-o", str(tmp / "hint.ttf")])
        check("hinting standalone (Liberation Sans Regular)",
              rc == 0 and (tmp / "hint.ttf").is_file()
              and "warning" not in err, (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "hint.ttf"))
            check("hint cvt stem token + glyph order",
                  list(f["cvt "].values) == [280]
                  and f.getGlyphOrder()
                  == [".notdef", "@", "#", "+", "~", "space"],
                  str(list(f["cvt "].values)))
            got = hashlib.sha256(
                (tmp / "hint.ttf").read_bytes()).hexdigest()
            check("hint bytes unchanged from baseline",
                  got == "adc7178a5a218a88e730e26e79e0ce9c24"
                         "5d9fb4f0e6370a58dc82ed1ec877ef", got[:16])

        # Post names resolve as written (no fix needed).
        p = src("probe.tsharp",
                'glyph("at") { ' + TWO + ' }\n'
                'glyph("numbersign") { ' + TWO + ' }\n'
                'glyph("plus") { ' + ONE + ' }\n'
                'glyph("asciitilde") { ' + ONE + ' }\n'
                'glyph("space") {}\n')
        rc, out, err = run(["--no-config", p, "--check",
                            "--outline-font", str(SANS)])
        check("at/numbersign/plus/asciitilde post names resolve",
              rc == 0, (out + err)[:160])

        # --- 3. Modify Noto Sans Bold copyright/registered --
        mod = src("modify.tsharp", MODIFY)
        rc, out, err = run(["--no-config", mod, "--input-font",
                            str(NOTO_BOLD), "-o",
                            str(tmp / "modified.ttf")])
        check("modify Noto Sans Bold copyright+registered",
              rc == 0 and (tmp / "modified.ttf").is_file(),
              (out + err)[:200])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(NOTO_BOLD))
            after = TTFont(str(tmp / "modified.ttf"))
            check("modify grew copyright/registered, kept glyphs",
                  len(after["glyf"]["copyright"].program.bytecode)
                  > len(before["glyf"]["copyright"]
                        .program.bytecode)
                  and len(after["glyf"]["registered"]
                          .program.bytecode)
                  > len(before["glyf"]["registered"]
                        .program.bytecode)
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 3317
                  and len(after["fpgm"].program.bytecode)
                  == len(before["fpgm"].program.bytecode))
            got = hashlib.sha256(
                (tmp / "modified.ttf").read_bytes()).hexdigest()
            check("modify bytes unchanged from baseline",
                  got == "9866d2326865248d0aa1f2f0a26a71fa3b"
                         "7b4c18d6f5c1d2d5a1837794be1798", got[:16])

        # --- Diagnostic friction ----------------------------
        def diag(name, text, needle, args=(), absent=None):
            p = src("probe.tsharp", text)
            rc, out, err = run(["--no-config", p, "--check",
                                *args])
            check(name, rc == 1 and needle in err
                  and (absent is None or absent not in err),
                  err.strip()[:240])
            return err

        outline = ("--outline-font", str(SANS))
        tape = "tape<int, 64> data;\n"
        diag("TH010 inf sentinel explained",
             tape + "prep { var x: int = inf; }\n" + H,
             "`inf` 定数はありません。無限大もありません")
        diag("TH010 INT_MAX sentinel explained",
             tape + "prep { var x: int = INT_MAX; }\n" + H,
             "`INT_MAX` 定数はありません")
        diag("TH057 argmin explained",
             tape + "prep { var x: int = argmin(data); }\n" + H,
             "組み込み関数 `argmin` はありません")
        diag("TH057 priority_queue explained",
             tape + "prep { var x: int = priority_queue(data);"
             " }\n" + H, "`priority_queue` はありません。"
             "優先度付きキューは無く")
        diag("TH027 data.add is 0/1 elements",
             tape + "prep { data.add(1); }\n" + H,
             "tape に `add()` はありません")
        diag("TH059 data.has is a loop",
             tape + "prep { var x: bool = data.has(1); }\n" + H,
             "tape に検索メソッド `.has()` はありません")
        diag("TH059 data.includes is a loop",
             tape + "prep { var x: bool = data.includes(1); }\n"
             + H, "tape に検索メソッド `.includes()` はありません")
        diag("TH001 int[6] array type explained",
             tape + "prep { var dist: int[6]; }\n" + H,
             "配列型（int[6] 等）はありません")
        diag("TH001 tape<int, 6, 6> explained",
             "tape<int, 6, 6> adj;\n" + H,
             "2次元 tape はありません。1次元に平坦化")
        diag("TH001 tape<int[6]> explained",
             "tape<int[6]> adj;\n" + H,
             "2次元 tape はありません。1次元に平坦化")
        diag("TH001 list<int> in prep explained",
             tape + "prep { list<int> dist; }\n" + H,
             "`list<...>` 型はありません。配列型は tape だけです")
        diag("TH001 set<int> in prep explained",
             tape + "prep { set<int> visited; }\n" + H,
             "`set<...>` 型はありません。配列型は tape だけです")
        diag("TH001 tuple assignment explained",
             tape + "prep { var u: int = 0; var v: int = 1;"
             " (u, v) = (v, u); }\n" + H,
             "タプル代入・分割代入はありません")
        diag("TH004 AtSign is contours",
             'glyph("@") { AtSign.AlignToGrid(); ' + TWO + " }\n",
             "`AtSign` セレクタはありません", args=outline,
             absent="raw_pt(n)")
        diag("TH004 Hash is stem/bar/contours",
             'glyph("#") { Hash.AlignToGrid(); ' + TWO + " }\n",
             "縦棒の太さは VerticalPair.Leftmost.Width",
             args=outline, absent="raw_pt(n)")
        diag("TH004 Tilde is contours",
             'glyph("~") { Tilde.AlignToGrid(); ' + ONE + " }\n",
             "`Tilde` セレクタはありません", args=outline,
             absent="raw_pt(n)")
        diag("TH004 Copyright is contours, not CapHeight",
             'glyph("©") { Copyright.AlignToGrid(); ' + TWO
             + " }\n", "外側の円も内側の文字も独立した輪郭です",
             args=outline, absent="もしかして `CapHeight`")
        diag("TH004 OuterRing is contours",
             'glyph("©") { OuterRing.AlignToGrid(); ' + TWO
             + " }\n", "`OuterRing` セレクタはありません",
             args=outline, absent="raw_pt(n)")
        diag("TH004 InnerLetter is contours",
             'glyph("®") { InnerLetter.AlignToGrid(); ' + TWO
             + " }\n", "`InnerLetter` セレクタはありません",
             args=outline, absent="raw_pt(n)")
        diag("TH010 bare Inner is contours",
             'glyph("©") { Inner.AlignToGrid(); ' + TWO + " }\n",
             "`Inner` セレクタはありません", args=outline)
        diag("TH014 CenterHorizontally explained",
             'glyph("@") { Contour[0].Extremes.Left.'
             'CenterHorizontally(); ' + TWO + " }\n",
             "`CenterHorizontally()` メソッドはありません。"
             "中央へ寄せる拘束は無く", args=outline)
        diag("TH014 CenterInAdvance explained",
             'glyph("@") { Contour[0].Extremes.Left.'
             'CenterInAdvance(); ' + TWO + " }\n",
             "`CenterInAdvance()` メソッドはありません",
             args=outline)
        diag("TH014 AlignCenter explained",
             'glyph("@") { Contour[0].Extremes.Left.'
             'AlignCenter(); ' + TWO + " }\n",
             "`AlignCenter()` メソッドはありません",
             args=outline)
        diag("TH071 at-sign decoded",
             'glyph("at-sign") { ' + TWO + " }\n",
             '`at-sign` というグリフ名は解決されません。'
             '@ なら glyph("@") か post 名 glyph("at")',
             args=outline)
        diag("TH071 hash decoded",
             'glyph("hash") { ' + TWO + " }\n",
             '`hash` というグリフ名は解決されません。'
             '# なら glyph("#") か post 名 '
             'glyph("numbersign")', args=outline)
        diag("TH071 plus-sign decoded",
             'glyph("plus-sign") { ' + ONE + " }\n",
             '`plus-sign` というグリフ名は解決されません。'
             '+ なら glyph("+") か post 名 glyph("plus")',
             args=outline)
        diag("TH071 copyright-sign decoded",
             'glyph("copyright-sign") { ' + TWO + " }\n",
             '`copyright-sign` というグリフ名は解決されません。'
             '© なら glyph("©") か post 名 '
             'glyph("copyright")', args=outline)
        diag("TH071 (c) decoded",
             'glyph("(c)") { ' + TWO + " }\n",
             '`(c)` というグリフ名は解決されません。'
             '© なら glyph("©") か post 名 '
             'glyph("copyright")', args=outline)
        diag("TH071 registered-sign decoded",
             'glyph("registered-sign") { ' + TWO + " }\n",
             '`registered-sign` というグリフ名は解決されません。'
             '® なら glyph("®") か post 名 '
             'glyph("registered")', args=outline)
        diag("TH071 (tm) decoded",
             'glyph("(tm)") { ' + TWO + " }\n",
             '`(tm)` というグリフ名は解決されません。'
             '™ なら glyph("™") か post 名 '
             'glyph("trademark")', args=outline)

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
