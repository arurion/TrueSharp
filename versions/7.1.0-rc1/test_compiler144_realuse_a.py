#!/usr/bin/env python3
"""compiler144 system A: real-use verification (beta2 maintenance).

The three required uses were run end to end on fonts/examples
different from compiler130-143 (fib+Collatz, bubble sort, Rule 110,
Game of Life, Brainfuck, Langton's ant, Minsky machine, abelian
sandpile, busy beaver, Tower of Hanoi, Josephus, KMP, Dijkstra,
knapsack; DejaVu/Liberation/Free/Noto Sans+Serif+Mono/cmr10/
cmmi10/msam10/msbm10/cmsy10/OpenSymbol/eufm10/esint10 faces
already used there):

1. Turing-complete play: BFS shortest path through a 7x7 maze
   (S(0,0) to G(6,6), goal distance 12, 36 cells visited,
   verified against an independent Python BFS), outline borrowed
   from cmex10 glyph "?" (arrowvertex, 1 contour).
2. Easier hinting: arrowleft/arrowup/arrowright/arrowdown from
   DejaVu Sans Regular (1 contour each), a stem token on
   arrowleft (HorizontalBar.Middle.Height), ppem bands on
   arrowdown.
3. Modifying an existing font: DejaVu Serif Regular (UPEM 2048,
   3,528 glyphs) glyphs bullet and ellipsis, keep-append.

Friction found was diagnostic, not semantic.  Probing the
natural next spellings showed bare/generic or misleading
diagnostics for: tape queue operations append/enqueue/dequeue/
shift (did-you-meaned to Shift)/empty/front/back/peek,
queue/deque/stack declarations, a tuple literal for a maze
coordinate (misdiagnosed as a comma-separated declaration),
Arrow/Arrowhead/Head/Shaft/Tip/Point/Barb/Bullet/Ellipsis/Dots
selectors (sent to raw_pt), and glyph("left-arrow"/"leftarrow"/
"<-"/"right-arrow"/"up-arrow"/"down-arrow"/"bullet-point"/
"middle-dot"/"three-dots"/"horizontal-ellipsis"/"dots").
These tests pin the diag-catalog fixes; normal-input output
bytes are unchanged (hashes compared against the pre-edit
baseline).  Not a GA/freeze/completion declaration.
"""
from __future__ import annotations
import hashlib, subprocess, sys, tempfile
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
CMEX = Path("/usr/share/fonts/truetype/lyx/cmex10.ttf")
SANS = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
SERIF = Path("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf")
RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def run(args, cwd=None):
    r = subprocess.run(CLI + args, capture_output=True, text=True,
                       cwd=cwd or ROOT)
    return r.returncode, r.stdout, r.stderr


BFS = """\
// BFS maze 7x7, S(0,0) to G(6,6), walls flattened y*7+x.
// dist tape 0..48, queue tape 100.., result tape.
tape<int, 256> data;
tape<int, 4> result;
prep {
  var i: int = 0;
  while (i < 256) { data[i] = 0 - 1; i += 1; }
  // walls: encode row bitmasks in data[60..66]
  data[60]=8; data[61]=43; data[62]=16; data[63]=6;
  data[64]=32; data[65]=21; data[66]=8;
  var y: int = 0;
  while (y < 7) {
    var x: int = 0;
    while (x < 7) {
      var bit: int = 1;
      var k: int = 0;
      while (k < x) { bit = bit * 2; k += 1; }
      if ((data[60+y] / bit) % 2 == 1) { data[y*7+x] = 0 - 2; }
      x += 1;
    }
    y += 1;
  }
  data[0] = 0;
  data[100] = 0;
  var head: int = 0;
  var tail: int = 1;
  var visited: int = 1;
  while (head < tail) {
    var cur: int = data[100+head];
    head += 1;
    var cx: int = cur % 7;
    var cy: int = cur / 7;
    var d: int = 0;
    while (d < 4) {
      var nx: int = cx;
      var ny: int = cy;
      if (d == 0) { nx = cx + 1; }
      if (d == 1) { nx = cx - 1; }
      if (d == 2) { ny = cy + 1; }
      if (d == 3) { ny = cy - 1; }
      if (nx >= 0 && nx < 7 && ny >= 0 && ny < 7) {
        if (data[ny*7+nx] == 0 - 1) {
          data[ny*7+nx] = data[cur] + 1;
          data[100+tail] = ny*7+nx;
          tail += 1;
          visited += 1;
        }
      }
      d += 1;
    }
  }
  result[0] = data[48];
  result[1] = visited;
  result[2] = data[6];
}
glyph("?") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  compute {
    Contour[0].Extremes.Left.ShiftX(cast<px>(result[0] % 4));
  }
}
"""

HINT = """\
tokens {
  val stem = 240.funits;
}
glyph("←") {
  HorizontalBar.Middle.Height.ConstrainTo(Tokens.stem);
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
}
glyph("↑") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
}
glyph("→") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
}
glyph("↓") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  when (ppem) {
    in 9..13 => Contour[0].Extremes.Left.ShiftX(0.5.px);
    in 14..24 => Contour[0].Extremes.Left.ShiftX(0.25.px);
  }
}
glyph("space") {}
"""

MODIFY = """\
glyph("•") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
}
glyph("…") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[1].Extremes.Left.AlignToGrid();
  Contour[1].Extremes.Bottom.AlignToGrid();
  Contour[2].Extremes.Left.AlignToGrid();
  Contour[2].Extremes.Bottom.AlignToGrid();
}
"""

H = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
     ' Baseline.AlignToGrid(); }\n')
ONE = ('Contour[0].Extremes.Left.AlignToGrid();'
       ' Contour[0].Extremes.Bottom.AlignToGrid();')
THREE = (ONE + ' Contour[1].Extremes.Left.AlignToGrid();'
         ' Contour[1].Extremes.Bottom.AlignToGrid();'
         ' Contour[2].Extremes.Left.AlignToGrid();'
         ' Contour[2].Extremes.Bottom.AlignToGrid();')


def main():
    for label, font in (("cmex10", CMEX),
                        ("DejaVuSans", SANS),
                        ("DejaVuSerif", SERIF)):
        check(f"real font present {label}", font.is_file(),
              str(font))

    # Independent BFS cross-check of the maze in BFS above.
    rows = ["S..#...", "##.#.#.", "....#..", ".##....",
            ".....#.", "#.#.#..", "...#..G"]
    dist = {(0, 0): 0}
    queue = deque([(0, 0)])
    while queue:
        x, y = queue.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if (0 <= nx < 7 and 0 <= ny < 7
                    and rows[ny][nx] != "#"
                    and (nx, ny) not in dist):
                dist[(nx, ny)] = dist[(x, y)] + 1
                queue.append((nx, ny))
    check("BFS simulation: goal 12, visited 36, (6,0) 12",
          dist.get((6, 6)) == 12 and len(dist) == 36
          and dist.get((6, 0)) == 12,
          f"goal={dist.get((6, 6))} visited={len(dist)}")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- 1. Turing-complete play: BFS maze -------------
        b_src = src("bfs.tsharp", BFS)
        rc, out, err = run(["--no-config", b_src,
                            "--outline-font", str(CMEX),
                            "-o", str(tmp / "bfs.ttf")])
        check("BFS standalone (cmex10 ?)",
              rc == 0 and (tmp / "bfs.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "bfs.ttf"))
            check("BFS glyphs + ? instructions + prep",
                  f.getGlyphOrder() == [".notdef", "?"]
                  and len(f["glyf"]["?"].program.bytecode) > 0
                  and len(f["prep"].program.bytecode) > 0,
                  str(f.getGlyphOrder()))
            got = hashlib.sha256(
                (tmp / "bfs.ttf").read_bytes()).hexdigest()
            check("BFS bytes unchanged from baseline",
                  got == "17335b6d27337be12b35dbb5b4f75c38eb36"
                         "fe144a9dc91c8ffc2cfd52f01930", got[:16])

        # --- 2. Hinting: arrows, token, ppem bands ----------
        hint = src("hint.tsharp", HINT)
        rc, out, err = run(["--no-config", hint,
                            "--outline-font", str(SANS),
                            "-o", str(tmp / "hint.ttf")])
        check("hinting standalone (DejaVu Sans)",
              rc == 0 and (tmp / "hint.ttf").is_file()
              and "warning" not in err, (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "hint.ttf"))
            check("hint cvt stem token + glyph order",
                  list(f["cvt "].values) == [240]
                  and f.getGlyphOrder()
                  == [".notdef", "uni2190", "uni2191",
                      "uni2192", "uni2193", "space"],
                  str(list(f["cvt "].values)))
            got = hashlib.sha256(
                (tmp / "hint.ttf").read_bytes()).hexdigest()
            check("hint bytes unchanged from baseline",
                  got == "599b6a736eca4c4d41bb0f45989cb674b171"
                         "50bd622071cbf41d4da92f0a9219", got[:16])

        # Post names resolve as written (no fix needed).
        p = src("probe.tsharp",
                'glyph("arrowleft") { ' + ONE + ' }\n'
                'glyph("arrowright") { ' + ONE + ' }\n'
                'glyph("bullet") { ' + ONE + ' }\n'
                'glyph("ellipsis") { ' + THREE + ' }\n'
                'glyph("space") {}\n')
        rc, out, err = run(["--no-config", p, "--check",
                            "--outline-font", str(SANS)])
        check("arrowleft/arrowright/bullet/ellipsis post "
              "names resolve", rc == 0, (out + err)[:160])

        # --- 3. Modify DejaVu Serif bullet/ellipsis ---------
        mod = src("modify.tsharp", MODIFY)
        rc, out, err = run(["--no-config", mod, "--input-font",
                            str(SERIF), "-o",
                            str(tmp / "modified.ttf")])
        check("modify DejaVu Serif bullet+ellipsis",
              rc == 0 and (tmp / "modified.ttf").is_file(),
              (out + err)[:200])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(SERIF))
            after = TTFont(str(tmp / "modified.ttf"))
            check("modify grew bullet/ellipsis, kept glyphs",
                  len(after["glyf"]["bullet"].program.bytecode)
                  > len(before["glyf"]["bullet"]
                        .program.bytecode)
                  and len(after["glyf"]["ellipsis"]
                          .program.bytecode)
                  > len(before["glyf"]["ellipsis"]
                        .program.bytecode)
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 3528
                  and len(after["fpgm"].program.bytecode)
                  == len(before["fpgm"].program.bytecode)
                  == 139)
            got = hashlib.sha256(
                (tmp / "modified.ttf").read_bytes()).hexdigest()
            check("modify bytes unchanged from baseline",
                  got == "cd639e3287b5f0e0464530002fd300246c4e"
                         "603eebff8fa5d0881ea6096e5650", got[:16])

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
        tape = "tape<int, 256> data;\n"
        diag("TH059 append is queue indices",
             tape + "prep { var x: int = data.append(1); }\n"
             + H, "tape にキュー操作 `.append()` はありません")
        diag("TH059 enqueue is queue indices",
             tape + "prep { var x: int = data.enqueue(1); }\n"
             + H, "tape にキュー操作 `.enqueue()` はありません")
        diag("TH059 dequeue is queue indices",
             tape + "prep { var x: int = data.dequeue(); }\n"
             + H, "tape にキュー操作 `.dequeue()` はありません")
        diag("TH059 shift is not Shift",
             tape + "prep { var x: int = data.shift(); }\n"
             + H, "tape にキュー操作 `.shift()` はありません",
             absent="もしかして `Shift`")
        diag("TH059 empty is head<tail",
             tape + "prep { var x: int = data.empty(); }\n"
             + H, "キューの空判定は添字の比較")
        diag("TH059 front is queue indices",
             tape + "prep { var x: int = data.front(); }\n"
             + H, "tape にキュー操作 `.front()` はありません")
        diag("TH059 peek is queue indices",
             tape + "prep { var x: int = data.peek(); }\n"
             + H, "tape にキュー操作 `.peek()` はありません")
        diag("TH001 queue decl explained",
             "queue<int> q;\n" + H,
             "`queue<...>` 型はありません。配列型は tape だけです")
        diag("TH001 deque decl explained",
             "deque<int> q;\n" + H,
             "`deque<...>` 型はありません")
        diag("TH001 stack decl explained",
             "stack<int> s;\n" + H,
             "`stack<...>` 型はありません")
        diag("TH001 tuple literal is not a declaration",
             "prep { var p: int = (1, 2); }\n" + H,
             "タプル型・タプルリテラルはありません",
             absent="変数は1宣言に1つだけです")
        diag("TH004 Arrow is one contour",
             'glyph("←") { Arrow.AlignToGrid(); ' + ONE + " }\n",
             "`Arrow` セレクタはありません。"
             "矢印の軸も矢じりも1つの輪郭です",
             args=outline, absent="raw_pt(n)")
        diag("TH004 Arrowhead is one contour",
             'glyph("←") { Arrowhead.AlignToGrid(); ' + ONE
             + " }\n", "`Arrowhead` セレクタはありません",
             args=outline, absent="raw_pt(n)")
        diag("TH004 Shaft names the stem token",
             'glyph("←") { Shaft.AlignToGrid(); ' + ONE + " }\n",
             "軸の太さなら横向きは HorizontalBar.Middle.Height",
             args=outline, absent="raw_pt(n)")
        diag("TH004 Tip is one contour",
             'glyph("→") { Tip.AlignToGrid(); ' + ONE + " }\n",
             "`Tip` セレクタはありません",
             args=outline, absent="raw_pt(n)")
        diag("TH004 Barb is one contour",
             'glyph("↑") { Barb.AlignToGrid(); ' + ONE + " }\n",
             "`Barb` セレクタはありません",
             args=outline, absent="raw_pt(n)")
        diag("TH004 Bullet is a contour",
             'glyph("•") { Bullet.AlignToGrid(); ' + ONE
             + " }\n", "箇条書きの点は独立した輪郭です",
             args=outline, absent="raw_pt(n)")
        diag("TH004 Ellipsis is contours",
             'glyph("…") { Ellipsis.AlignToGrid(); ' + THREE
             + " }\n", "省略記号の各点は独立した輪郭です",
             args=outline, absent="raw_pt(n)")
        diag("TH004 Dots is contours",
             'glyph("…") { Dots.AlignToGrid(); ' + THREE
             + " }\n", "`Dots` セレクタはありません",
             args=outline, absent="raw_pt(n)")
        diag("TH071 left-arrow decoded",
             'glyph("left-arrow") { ' + ONE + " }\n",
             '`left-arrow` というグリフ名は解決されません。'
             '← なら glyph("←") か post 名 '
             'glyph("arrowleft")', args=outline)
        diag("TH071 leftarrow decoded",
             'glyph("leftarrow") { ' + ONE + " }\n",
             '`leftarrow` というグリフ名は解決されません。'
             '← なら glyph("←") か post 名 '
             'glyph("arrowleft")', args=outline)
        diag("TH071 <- decoded",
             'glyph("<-") { ' + ONE + " }\n",
             '`<-` というグリフ名は解決されません。'
             '← なら glyph("←") か post 名 '
             'glyph("arrowleft")', args=outline)
        diag("TH071 right-arrow decoded",
             'glyph("right-arrow") { ' + ONE + " }\n",
             '`right-arrow` というグリフ名は解決されません。'
             '→ なら glyph("→") か post 名 '
             'glyph("arrowright")', args=outline)
        diag("TH071 -> decoded",
             'glyph("->") { ' + ONE + " }\n",
             '`->` というグリフ名は解決されません。'
             '→ なら glyph("→") か post 名 '
             'glyph("arrowright")', args=outline)
        diag("TH071 up-arrow decoded",
             'glyph("up-arrow") { ' + ONE + " }\n",
             '`up-arrow` というグリフ名は解決されません。'
             '↑ なら glyph("↑") か post 名 '
             'glyph("arrowup")', args=outline)
        diag("TH071 down-arrow decoded",
             'glyph("down-arrow") { ' + ONE + " }\n",
             '`down-arrow` というグリフ名は解決されません。'
             '↓ なら glyph("↓") か post 名 '
             'glyph("arrowdown")', args=outline)
        diag("TH071 bullet-point decoded",
             'glyph("bullet-point") { ' + ONE + " }\n",
             '`bullet-point` というグリフ名は解決されません。'
             '• なら glyph("•") か post 名 '
             'glyph("bullet")', args=outline)
        diag("TH071 middle-dot is middot",
             'glyph("middle-dot") { ' + ONE + " }\n",
             '`middle-dot` というグリフ名は解決されません。'
             '· なら glyph("·") か post 名 '
             'glyph("middot")', args=outline)
        diag("TH071 three-dots decoded",
             'glyph("three-dots") { ' + THREE + " }\n",
             '`three-dots` というグリフ名は解決されません。'
             '… なら glyph("…") か post 名 '
             'glyph("ellipsis")', args=outline)
        diag("TH071 horizontal-ellipsis decoded",
             'glyph("horizontal-ellipsis") { ' + THREE
             + " }\n",
             '`horizontal-ellipsis` というグリフ名は解決'
             'されません。… なら glyph("…") か post 名 '
             'glyph("ellipsis")', args=outline)
        diag("TH071 dots decoded",
             'glyph("dots") { ' + THREE + " }\n",
             '`dots` というグリフ名は解決されません。'
             '… なら glyph("…") か post 名 '
             'glyph("ellipsis")', args=outline)

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
