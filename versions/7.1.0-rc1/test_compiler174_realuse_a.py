#!/usr/bin/env python3
"""compiler174 system A: real-use verification (beta2 maintenance).

The three required uses were run end to end on examples
different from compiler130-173 (fib+Collatz, bubble sort,
Rule 110, Game of Life, Brainfuck, Langton's ant, Minsky
machine, abelian sandpile, busy beaver, Tower of Hanoi,
Josephus, KMP, Dijkstra, knapsack, BFS maze, Kruskal,
Levenshtein, Mandelbrot, 8-queens, perceptron, Huffman,
CRC-16, toy RSA, xorshift shuffle, quicksort, heapsort,
mergesort, radix sort, Floyd-Warshall, sieve, Sobel
convolution, Base64, run-length encoding, LEB128,
UTF-8, Hamming(7,4), Kahn topological sort, LIS,
max flow, Bellman-Ford, Viterbi, A* search, Manacher,
Fenwick tree; minimax and Tarjan were both checked
unused as executed examples by grep over reports/tests
-- they only occurred in compiler172/173 as names of
unused candidates -- and minimax was adopted):

1. Turing-complete play: minimax over tic-tac-toe.
   Board X O X / . O . / . . X in tape<int, 9>
   (X=1, O=-1, empty=0), the 8 winning lines in
   tape<int, 24>, per-move values in tape<int, 9>.
   X to move; nested while loops (no recursion, fn
   definitions live in fpgm only, so the winner scan
   is inlined at each ply) evaluate every legal move:
   vals = [99,99,99,-8,99,9,-8,7,99] (99 = occupied),
   best move 5 (completes the 2-5-8 column) with
   value 9, 31 placements evaluated, weighted
   checksum 22, verified against an independent
   recursive Python minimax (root value 9, 32 nodes)
   and alpha-beta (same value 9, 18 nodes).  Outline
   borrowed from Liberation Mono Regular (UPEM 2048)
   glyph X (1 contour; every UPEM 2048 outline font
   on this machine has been used by compiler130-173,
   so the file is reused with a glyph and role not
   used before).  Displacement is best-value - 9.
2. Easier hinting: Wancho letters AA/A/CA/GA in
   Noto Sans Wancho Regular (UPEM 1000, 95 glyphs,
   no cvt/fpgm/prep/instructions at all initially;
   contours 2/3/1/1), ppem bands on AA, a stem token
   80.funits on CA (VerticalPair.Leftmost.Width),
   via Modify keep-append.  A cvt holding just [80]
   is created; still no fpgm/prep.  That file had
   not been used before (checked against
   compiler130-173 tests and reports; the word
   wancho did not occur at all).  An earlier draft
   put the stem token on A (3 contours) and hit a
   TH068 constraint conflict with Contour[1].Left;
   the stem role was moved to CA instead.
3. Modifying an existing font: Noto Sans Adlam
   Regular (UPEM 1000, 361 glyphs, already hinted
   with cvt/fpgm/prep) glyphs u1E900 (capital
   ALIF, 1 contour, 74->129 bytes) and u1E904
   (capital BA, 2 contours, 139->200 bytes),
   keep-append; glyph count and cvt unchanged.
   That file had not been used before (the word
   adlam did not occur in compiler130-173 tests
   or reports).

Friction found was diagnostic, not semantic.  Probing
the natural next spellings showed bare/generic
diagnostics for: minimax/alpha_beta/alphabeta/
game_tree/tic_tac_toe/tictactoe/best_move/negamax/
evaluation/maximizer/minimizer/player/opponent/
winner/move declarations (bare TH001; board already
explains itself in the 8-queens context),
minimax/alpha_beta/best_move/negamax/evaluation/
game_tree as var types (bare TH051; board already
explains itself), minimax/alpha_beta/negamax/
best_move/evaluate/winner/game_over/legal_moves/
make_move/undo_move/tic_tac_toe builtins (bare
TH057), tape fields minimax/alpha/beta/best_move/
bestmove/score/winner/turn/player/opponent/moves/
legal_moves/game_over/nodes (bare TH059; winner
did-you-meaned to Inner; .length is real and
.value/.depth already explain themselves), Wancho
letter selectors and Adlam letter selectors
(generic TH004 raw_pt hint; Tone did-you-meaned to
Tokens, Capital to CapHeight; the letter names are
shared with other scripts, so the glyph range on
the line decides), and
glyph("wancho-letter-aa"/"adlam-capital-letter-alif")
etc. (generic TH071).  Bare letter names are not
decoded in TH071.  These tests pin the diag-catalog
fixes; normal-input output bytes are unchanged
(hashes compared against the pre-edit baseline).
Not a GA/freeze/completion declaration.
"""
from __future__ import annotations
import hashlib, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
LIB_MONO = Path("/usr/share/fonts/truetype/liberation/"
                "LiberationMono-Regular.ttf")
WANCHO = Path("/usr/share/fonts/truetype/noto/"
              "NotoSansWancho-Regular.ttf")
ADLAM = Path("/usr/share/fonts/truetype/noto/"
             "NotoSansAdlam-Regular.ttf")
RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}",
          flush=True)


def run(args, cwd=None):
    r = subprocess.run(CLI + args, capture_output=True, text=True,
                       cwd=cwd or ROOT)
    return r.returncode, r.stdout, r.stderr


def aligns(n, skip=()):
    out = []
    for i in range(n):
        if (i, "Left") not in skip:
            out.append(f"  Contour[{i}].Extremes.Left.AlignToGrid();")
        if (i, "Bottom") not in skip:
            out.append(f"  Contour[{i}].Extremes.Bottom.AlignToGrid();")
    return "\n".join(out)


def instr(font, glyph):
    gl = font["glyf"][glyph]
    if hasattr(gl, "program") and gl.program:
        return len(gl.program.bytecode)
    return 0


def win(var, tag):
    # Winner scan inlined at each ply (no helper fn in
    # prep): winning lines are tape<int, 24> `lines`.
    return f"""var {var}: int = 0;
    var li{tag}: int = 0;
    while (li{tag} < 8) {{
      var a{tag}: int = board[lines[li{tag} * 3]];
      if (a{tag} != 0) {{
        if (a{tag} == board[lines[li{tag} * 3 + 1]]) {{
          if (a{tag} == board[lines[li{tag} * 3 + 2]]) {{ {var} = a{tag}; }}
        }}
      }}
      li{tag} = li{tag} + 1;
    }}"""


MINIMAX = f"""\
tape<int, 9> board;
tape<int, 24> lines;
tape<int, 9> vals;
tape<int, 6> stats;
prep {{
  board[0] = 1; board[1] = 0 - 1; board[2] = 1;
  board[3] = 0; board[4] = 0 - 1; board[5] = 0;
  board[6] = 0; board[7] = 0; board[8] = 1;
  lines[0] = 0; lines[1] = 1; lines[2] = 2;
  lines[3] = 3; lines[4] = 4; lines[5] = 5;
  lines[6] = 6; lines[7] = 7; lines[8] = 8;
  lines[9] = 0; lines[10] = 3; lines[11] = 6;
  lines[12] = 1; lines[13] = 4; lines[14] = 7;
  lines[15] = 2; lines[16] = 5; lines[17] = 8;
  lines[18] = 0; lines[19] = 4; lines[20] = 8;
  lines[21] = 2; lines[22] = 4; lines[23] = 6;
  var nodes: int = 0;
  var i: int = 0;
  while (i < 9) {{
    vals[i] = 99;
    if (board[i] == 0) {{
      board[i] = 1;
      nodes = nodes + 1;
      {win('wi', 'i')}
      if (wi == 1) {{ vals[i] = 9; }}
      if (wi != 1) {{
        var bestj: int = 99;
        var j: int = 0;
        while (j < 9) {{
          if (board[j] == 0) {{
            board[j] = 0 - 1;
            nodes = nodes + 1;
            {win('wj', 'j')}
            var vj: int = 0;
            if (wj == 0 - 1) {{ vj = 0 - 8; }}
            if (wj != 0 - 1) {{
              var bestk: int = 0 - 99;
              var k: int = 0;
              while (k < 9) {{
                if (board[k] == 0) {{
                  board[k] = 1;
                  nodes = nodes + 1;
                  {win('wk', 'k')}
                  var vk: int = 0;
                  if (wk == 1) {{ vk = 7; }}
                  if (wk != 1) {{
                    var l: int = 0;
                    while (l < 9) {{
                      if (board[l] == 0) {{
                        board[l] = 0 - 1;
                        nodes = nodes + 1;
                        {win('wl', 'l')}
                        if (wl == 0 - 1) {{ vk = 0 - 6; }}
                        board[l] = 0;
                      }}
                      l = l + 1;
                    }}
                  }}
                  board[k] = 0;
                  if (vk > bestk) {{ bestk = vk; }}
                }}
                k = k + 1;
              }}
              vj = bestk;
            }}
            board[j] = 0;
            if (vj < bestj) {{ bestj = vj; }}
          }}
          j = j + 1;
        }}
        vals[i] = bestj;
      }}
      board[i] = 0;
    }}
    i = i + 1;
  }}
  var bestmove: int = 0 - 1;
  var bestval: int = 0 - 99;
  var weighted: int = 0;
  var t: int = 0;
  while (t < 9) {{
    if (vals[t] != 99) {{
      weighted = weighted + (t + 1) * vals[t];
      if (vals[t] > bestval) {{
        bestval = vals[t]; bestmove = t;
      }}
    }}
    t = t + 1;
  }}
  stats[0] = bestmove;
  stats[1] = bestval;
  stats[2] = nodes;
  stats[3] = weighted;
  stats[4] = vals[3];
  stats[5] = vals[7];
}}
glyph("X") {{
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  compute {{
    Contour[0].Extremes.Left.ShiftX(cast<px>(stats[1] - 9));
  }}
}}
glyph("space") {{}}
"""

WANCHO_SRC = f"""\
tokens {{
  val stem = 80.funits;
}}
glyph("\U0001e2c0") {{
{aligns(2)}
  when (ppem) {{
    in 9..13 => Contour[0].Extremes.Left.ShiftX(0.5.px);
    in 14..24 => Contour[0].Extremes.Left.ShiftX(0.25.px);
  }}
}}
glyph("\U0001e2c1") {{
{aligns(3)}
}}
glyph("\U0001e2c3") {{
  VerticalPair.Leftmost.Width.ConstrainTo(Tokens.stem);
{aligns(1, skip=((0, "Left"),))}
}}
glyph("\U0001e2c5") {{
{aligns(1)}
}}
"""

ADLAM_SRC = f"""\
glyph("\U0001e900") {{
{aligns(1)}
}}
glyph("\U0001e904") {{
{aligns(2)}
}}
"""

H_SRC = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
         ' Baseline.AlignToGrid(); }\n')
ONE = ('Contour[0].Extremes.Left.AlignToGrid();'
       ' Contour[0].Extremes.Bottom.AlignToGrid();')
BOARD = [1, -1, 1, 0, -1, 0, 0, 0, 1]
LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6),
         (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]


def main():
    for label, font in (("LiberationMono", LIB_MONO),
                        ("NotoSansWancho", WANCHO),
                        ("NotoSansAdlam", ADLAM)):
        check(f"real font present {label}", font.is_file(),
              str(font))

    # Independent recursive minimax + alpha-beta
    # cross-check, plus the nested-loop placement count
    # the TrueSharp source performs.
    def winner(b):
        for a, c, d in LINES:
            if b[a] != 0 and b[a] == b[c] == b[d]:
                return b[a]
        return 0

    nodes = [0]

    def mm(b, turn, depth):
        nodes[0] += 1
        w = winner(b)
        if w:
            return w * (10 - depth)
        if all(v != 0 for v in b):
            return 0
        vals = []
        for i in range(9):
            if b[i] == 0:
                b[i] = turn
                vals.append(mm(b, -turn, depth + 1))
                b[i] = 0
        return max(vals) if turn == 1 else min(vals)

    def ab(b, turn, depth, alpha, beta):
        nodes[0] += 1
        w = winner(b)
        if w:
            return w * (10 - depth)
        if all(v != 0 for v in b):
            return 0
        if turn == 1:
            v = -99
            for i in range(9):
                if b[i] == 0:
                    b[i] = 1
                    v = max(v, ab(b, -1, depth + 1,
                                  alpha, beta))
                    b[i] = 0
                    alpha = max(alpha, v)
                    if alpha >= beta:
                        break
            return v
        v = 99
        for i in range(9):
            if b[i] == 0:
                b[i] = -1
                v = min(v, ab(b, 1, depth + 1, alpha, beta))
                b[i] = 0
                beta = min(beta, v)
                if alpha >= beta:
                    break
        return v

    per_move = [99] * 9
    for i in range(9):
        if BOARD[i] == 0:
            b = list(BOARD)
            b[i] = 1
            per_move[i] = mm(b, -1, 1)
    nodes[0] = 0
    root = mm(list(BOARD), 1, 0)
    plain_nodes = nodes[0]
    nodes[0] = 0
    root_ab = ab(list(BOARD), 1, 0, -99, 99)
    ab_nodes = nodes[0]

    # Nested-loop placement count, mirroring the
    # TrueSharp source ply by ply.
    b = list(BOARD)
    placed = [0]
    nested_vals = [99] * 9
    for i in range(9):
        if b[i] != 0:
            continue
        b[i] = 1
        placed[0] += 1
        if winner(b) == 1:
            nested_vals[i] = 9
        else:
            bestj = 99
            for j in range(9):
                if b[j] != 0:
                    continue
                b[j] = -1
                placed[0] += 1
                if winner(b) == -1:
                    vj = -8
                else:
                    bestk = -99
                    for k in range(9):
                        if b[k] != 0:
                            continue
                        b[k] = 1
                        placed[0] += 1
                        if winner(b) == 1:
                            vk = 7
                        else:
                            vk = 0
                            for l in range(9):
                                if b[l] != 0:
                                    continue
                                b[l] = -1
                                placed[0] += 1
                                if winner(b) == -1:
                                    vk = -6
                                b[l] = 0
                        b[k] = 0
                        bestk = max(bestk, vk)
                    vj = bestk
                b[j] = 0
                bestj = min(bestj, vj)
            nested_vals[i] = bestj
        b[i] = 0

    check("minimax simulation: values, best move, nodes",
          per_move == [99, 99, 99, -8, 99, 9, -8, 7, 99]
          and nested_vals == per_move
          and root == root_ab == 9
          and plain_nodes == 32 and ab_nodes == 18
          and placed[0] == 31
          and max((v, i) for i, v in enumerate(per_move)
                  if v != 99) == (9, 5)
          and sum((i + 1) * v for i, v in
                  enumerate(per_move) if v != 99) == 22,
          f"per_move={per_move} plain={plain_nodes} "
          f"ab={ab_nodes} placed={placed[0]}")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- 1. Turing-complete play: minimax ----------
        mm_src = src("minimax.tsharp", MINIMAX)
        rc, out, err = run(["--no-config", mm_src,
                            "--outline-font", str(LIB_MONO),
                            "-o", str(tmp / "minimax.ttf")])
        check("minimax standalone (Liberation Mono X)",
              rc == 0 and (tmp / "minimax.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "minimax.ttf"))
            check("minimax glyphs + instructions + prep",
                  f.getGlyphOrder() == [".notdef", "X", "space"]
                  and instr(f, "X") == 104
                  and len(f["prep"].program.bytecode) == 3062
                  and (tmp / "minimax.ttf").stat().st_size
                  == 4284,
                  str(f.getGlyphOrder()))
            got = hashlib.sha256(
                (tmp / "minimax.ttf").read_bytes()).hexdigest()
            check("minimax bytes unchanged from baseline",
                  got == "0d7481949c2ceee13b5186472a53db"
                         "3654c004e6bff352e6121ef2f5e2a05db2",
                  got[:16])

        # --- 2. Hinting: wancho letters ----------------
        wan = src("wancho.tsharp", WANCHO_SRC)
        rc, out, err = run(["--no-config", wan,
                            "--input-font", str(WANCHO),
                            "-o", str(tmp / "wancho.ttf")])
        check("hinting wancho (Noto Sans Wancho)",
              rc == 0 and (tmp / "wancho.ttf").is_file()
              and "warning" not in err, (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(WANCHO))
            after = TTFont(str(tmp / "wancho.ttf"))
            check("wancho cvt created, instructions added",
                  "cvt " not in before and "fpgm" not in before
                  and "prep" not in before
                  and list(after["cvt "].values) == [80]
                  and "fpgm" not in after
                  and "prep" not in after
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 95
                  and [instr(before, g) for g in
                       ("aa-wcho", "a-wcho", "ca-wcho",
                        "ga-wcho")]
                  == [0, 0, 0, 0]
                  and [instr(after, g) for g in
                       ("aa-wcho", "a-wcho", "ca-wcho",
                        "ga-wcho")]
                  == [175, 67, 76, 55]
                  and (tmp / "wancho.ttf").stat().st_size
                  == 19328)
            got = hashlib.sha256(
                (tmp / "wancho.ttf").read_bytes()).hexdigest()
            check("wancho bytes unchanged from baseline",
                  got == "f2dc8ddaba5e6c8337b07e60b3c3823"
                         "afd8aa7187ff717c8b3dad6f64f3cb425",
                  got[:16])

        # Post names resolve as written (no fix needed).
        p = src("probe.tsharp",
                'glyph("aa-wcho") {\n' + aligns(2) + "\n}\n"
                'glyph("a-wcho") {\n' + aligns(3) + "\n}\n"
                'glyph("ca-wcho") {\n' + aligns(1) + "\n}\n"
                'glyph("ga-wcho") {\n' + aligns(1) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(WANCHO)])
        check("aa/a/ca/ga-wcho post names resolve",
              rc == 0, (out + err)[:160])
        p = src("probe.tsharp",
                'glyph("u1E900") {\n' + aligns(1) + "\n}\n"
                'glyph("u1E904") {\n' + aligns(2) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(ADLAM)])
        check("u1E900/u1E904 post names resolve",
              rc == 0, (out + err)[:160])

        # --- 3. Modify Noto Sans Adlam -----------------
        mod = src("modify.tsharp", ADLAM_SRC)
        rc, out, err = run(["--no-config", mod, "--input-font",
                            str(ADLAM), "-o",
                            str(tmp / "modified.ttf")])
        check("modify Noto Sans Adlam ALIF+BA",
              rc == 0 and (tmp / "modified.ttf").is_file(),
              (out + err)[:200])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(ADLAM))
            after = TTFont(str(tmp / "modified.ttf"))
            check("modify appended instructions, kept glyphs",
                  instr(before, "u1E900") == 74
                  and instr(after, "u1E900") == 129
                  and instr(before, "u1E904") == 139
                  and instr(after, "u1E904") == 200
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 361
                  and list(after["cvt "].values)
                  == list(before["cvt "].values)
                  and (tmp / "modified.ttf").stat().st_size
                  == 94208)
            got = hashlib.sha256(
                (tmp / "modified.ttf").read_bytes()).hexdigest()
            check("modify bytes unchanged from baseline",
                  got == "e38d499afac828c5601b4407fb9be82"
                         "9db17bd6ad6d5a537daac7e0519fca199",
                  got[:16])

        # --- Diagnostic friction ---------------------------
        def diag(name, text, needle, args=(), absent=None):
            p = src("probe.tsharp", text)
            rc, out, err = run(["--no-config", p, "--check",
                                *args])
            check(name, rc == 1 and needle in err
                  and (absent is None or absent not in err),
                  err.strip()[:240])
            return err

        outline = ("--outline-font", str(LIB_MONO))
        for t in ("minimax", "alpha_beta", "alphabeta",
                  "game_tree", "tic_tac_toe", "tictactoe",
                  "best_move", "negamax", "evaluation",
                  "maximizer", "minimizer", "player",
                  "opponent", "winner", "move"):
            diag(f"TH001 {t} decl explained",
                 f"{t} x;\n" + H_SRC,
                 f"`{t}` 型はありません。"
                 "minimax（ゲーム木探索）")
        for t in ("minimax", "alpha_beta", "best_move",
                  "negamax", "evaluation", "game_tree"):
            diag(f"TH051 var {t} explained",
                 f"prep {{ var x: {t} = 0; }}\n" + H_SRC,
                 f"`{t}` 型はありません。"
                 "盤面・勝ち筋・手ごとの評価値",
                 absent="もしかして")
        for fn in ("minimax", "alpha_beta", "negamax",
                   "best_move", "evaluate", "winner",
                   "game_over", "legal_moves", "make_move",
                   "undo_move", "tic_tac_toe"):
            diag(f"TH057 {fn} explained",
                 f"prep {{ var x: int = {fn}(1); }}\n" + H_SRC,
                 f"組み込み関数 `{fn}` はありません。"
                 "minimax探索は while")
        for field in ("minimax", "alpha", "beta",
                      "best_move", "bestmove", "score",
                      "winner", "turn", "player",
                      "opponent", "moves", "legal_moves",
                      "game_over", "nodes"):
            diag(f"TH059 {field} is tape elements",
                 "tape<int, 9> board;\n"
                 f"prep {{ var x: int = board.{field}; }}\n"
                 + H_SRC,
                 f"tape に `.{field}` フィールドはありません"
                 "（minimax・",
                 absent="もしかして")
        for sel in ("Wancho", "Letter", "Tone", "Digit",
                    "Sign", "Ngun", "Tup", "Koini",
                    "Aa", "A", "Ba", "Ca", "Da", "Ga",
                    "Ya", "Pha", "La", "Na", "Pa", "Ta",
                    "Tha", "Fa", "Sa", "Sha", "Ha", "Ka",
                    "Kha", "Nga", "Za", "Ja", "Llha",
                    "Tsa", "Zero", "Nine", "Ang", "Ong",
                    "Aan", "Yih"):
            diag(f"TH004 wancho {sel} is contours",
                 f'glyph("\U0001e2c0") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "Wancho文字は文字名では選べず",
                 args=outline, absent="raw_pt(n)")
        for sel in ("Adlam", "Capital", "Small", "Letter",
                    "Digit", "Initial", "Exclamation",
                    "Question", "Mark", "Vowel",
                    "Lengthener", "Gemination",
                    "Geminate", "Consonant", "Modifier",
                    "Hamza", "Nukta", "Nasalization",
                    "Alif", "Daali", "Laam", "Miim", "Ba",
                    "Sinnyiiyhe", "Pe", "Bhe", "Ra", "E",
                    "Fa", "I", "O", "Dha", "Yhe", "Waw",
                    "Nun", "Kaf", "Ya", "U", "Jiim",
                    "Chi", "Ha", "Qaaf", "Ga", "Nya",
                    "Tu", "Nha", "Va", "Kha", "Gbe",
                    "Zal", "Kpo", "Sha", "Zero", "Nine"):
            diag(f"TH004 adlam {sel} is contours",
                 f'glyph("\U0001e900") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "Adlam文字は文字名では選べず",
                 args=outline, absent="raw_pt(n)")
        # Shared names still resolve by the glyph line:
        # Pa/Ba are Miao/Wancho/Adlam, Aa is Lepcha/
        # Wancho, A is Cherokee/Wancho, Capital is
        # Osage/Adlam (pinned above in the new
        # contexts); the older contexts are unchanged.
        diag("TH004 lepcha Aa unchanged",
             'glyph("\u1c23") { Aa.AlignToGrid(); '
             + ONE + " }\n",
             "`Aa` セレクタはありません。"
             "Lepcha文字は文字名では選べず",
             args=outline)
        diag("TH004 cherokee A unchanged",
             'glyph("\u13a0") { A.AlignToGrid(); '
             + ONE + " }\n",
             "`A` セレクタはありません。"
             "チェロキー文字は音節名では選べず",
             args=outline)
        diag("TH004 osage Capital unchanged",
             'glyph("\U000104b0") { Capital.AlignToGrid(); '
             + ONE + " }\n",
             "`Capital` セレクタはありません。"
             "Osage文字は文字名では選べず",
             args=outline)
        diag("TH004 miao Pa unchanged",
             'glyph("\U00016f00") { Pa.AlignToGrid(); '
             + ONE + " }\n",
             "`Pa` セレクタはありません。"
             "Miao文字は文字名では選べず",
             args=outline)
        diag("TH004 hanifi Ma unchanged",
             'glyph("\U00010d14") { Ma.AlignToGrid(); '
             + ONE + " }\n",
             "`Ma` セレクタはありません。"
             "Hanifi Rohingya文字は文字名では選べず",
             args=outline)
        for name, char, post in (
                ("wancho-letter-aa",
                 "\U0001e2c0", "aa-wcho"),
                ("wancho-letter-a",
                 "\U0001e2c1", "a-wcho"),
                ("wancho-letter-ca",
                 "\U0001e2c3", "ca-wcho"),
                ("wancho-letter-ga",
                 "\U0001e2c5", "ga-wcho"),
                ("wancho-tone-tup",
                 "\U0001e2ec", "tup-wcho"),
                ("wancho-digit-zero",
                 "\U0001e2f0", "zero-wcho"),
                ("wancho-digit-nine",
                 "\U0001e2f9", "nine-wcho"),
                ("wancho-ngun-sign",
                 "\U0001e2ff", "ngunSign-wcho"),
                ("adlam-capital-letter-alif",
                 "\U0001e900", "u1E900"),
                ("adlam-capital-letter-ba",
                 "\U0001e904", "u1E904"),
                ("adlam-small-letter-alif",
                 "\U0001e922", "u1E922"),
                ("adlam-alif-lengthener",
                 "\U0001e944", "u1E944"),
                ("adlam-nasalization-mark",
                 "\U0001e94b", "apostropheadlam"),
                ("adlam-digit-zero",
                 "\U0001e950", "u1E950"),
                ("adlam-initial-question-mark",
                 "\U0001e95f", "u1E95F")):
            diag(f"TH071 {name} decoded",
                 f'glyph("{name}") {{ ' + ONE + " }\n",
                 f'`{name}` というグリフ名は解決されません。'
                 f'{char} なら glyph("{char}") か post 名 '
                 f'glyph("{post}")', args=outline)

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
