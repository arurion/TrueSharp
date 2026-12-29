#!/usr/bin/env python3
"""compiler172 system A: real-use verification (beta2 maintenance).

The three required uses were run end to end on examples
different from compiler130-171 (fib+Collatz, bubble sort,
Rule 110, Game of Life, Brainfuck, Langton's ant, Minsky
machine, abelian sandpile, busy beaver, Tower of Hanoi,
Josephus, KMP, Dijkstra, knapsack, BFS maze, Kruskal,
Levenshtein, Mandelbrot, 8-queens, perceptron, Huffman,
CRC-16, toy RSA, xorshift shuffle, quicksort, heapsort,
mergesort, radix sort, Floyd-Warshall, sieve, Sobel
convolution, Base64, run-length encoding, LEB128,
UTF-8, Hamming(7,4), Kahn topological sort, LIS,
max flow, Bellman-Ford, Viterbi, A* search; minimax,
Manacher, Fenwick and Tarjan were all checked unused
by grep over reports/tests, and Manacher was adopted):

1. Turing-complete play: Manacher's algorithm on the
   12-character string aabaabaaabaa (character codes
   1/2 in tape<int, 12>; odd-centre radii d1 and
   even-centre radii d2 in tape<int, 12> each, reusing
   the mirror radius inside the known right end).
   d1 = [1,1,3,1,1,3,1,5,1,3,1,1],
   d2 = [0,1,0,0,4,0,0,1,1,0,0,1], 30 palindromic
   substrings in total, longest 9 starting at 3,
   weighted checksum 699, verified against an
   independent Python Manacher and a brute-force
   enumeration of all substrings (while loops, no
   recursion, no string type).  Outline borrowed from
   Liberation Mono Regular (UPEM 2048) glyph Y
   (1 contour; every UPEM 2048 outline font on this
   machine has been used by compiler130-171, so the
   file is reused with a glyph and role not used
   before).
2. Easier hinting: Warang Citi capital letters
   NGAA/A/WI/YU in Noto Sans Warang Citi Regular
   (UPEM 1000, 181 glyphs, no cvt/fpgm/prep/
   instructions at all initially; contours 1/1/1/1),
   ppem bands on NGAA, a stem token 70.funits on A
   (VerticalPair.Leftmost.Width), via Modify
   keep-append.  A cvt holding just [70] is created;
   still no fpgm/prep.  That file had not been used
   before (checked against compiler130-171 tests and
   reports; the word warang-citi only occurred as a
   CLI flag name in compiler163).
3. Modifying an existing font: Noto Sans Chakma
   Regular (UPEM 1000, 212 glyphs, already hinted
   with cvt/fpgm/prep) glyphs aa_chakma (AA,
   1 contour, 67->122 bytes) and kaa_chakma (KAA,
   1 contour, 41->96 bytes), keep-append; glyph
   count and cvt unchanged.  That file had not been
   used before (the word chakma only occurred as a
   CLI flag name in compiler160).

Friction found was diagnostic, not semantic.  Probing
the natural next spellings showed bare/generic
diagnostics for: manacher/palindrome/palindromic/
radius/radii/center/centre/substring/d1/d2/
longest_palindrome declarations (bare TH001; string
already explains itself), manacher/palindrome/radius/
radii/center/substring as var types (bare TH051;
string/char already explain themselves), manacher/
palindrome/is_palindrome/longest_palindrome/
palindromic_radius/radius/expand_around_center/
center_expand builtins (bare TH057), tape fields
manacher/palindrome/radius/radii/center/centre/d1/d2/
longest/start (bare TH059; .length is real and
.substring already explains itself), Warang Citi
letter selectors and Chakma letter selectors
(generic TH004 raw_pt hint; Capital did-you-meaned
to CapHeight; the letter names are shared with other
scripts, so the glyph range on the line decides;
At already explains itself in the @ context), and
glyph("warang-citi-capital-ngaa"/"chakma-aa")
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
WARANG = Path("/usr/share/fonts/truetype/noto/"
              "NotoSansWarangCiti-Regular.ttf")
CHAKMA = Path("/usr/share/fonts/truetype/noto/"
              "NotoSansChakma-Regular.ttf")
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


MANACHER = """\
tape<int, 12> s;
tape<int, 12> d1;
tape<int, 12> d2;
tape<int, 6> stats;
prep {
  s[0] = 1; s[1] = 1; s[2] = 2; s[3] = 1;
  s[4] = 1; s[5] = 2; s[6] = 1; s[7] = 1;
  s[8] = 1; s[9] = 2; s[10] = 1; s[11] = 1;
  var l: int = 0;
  var r: int = 0 - 1;
  var i: int = 0;
  while (i < 12) {
    var k: int = 1;
    if (i <= r) {
      k = d1[l + r - i];
      if (k > r - i + 1) { k = r - i + 1; }
    }
    var expanding: int = 1;
    while (expanding == 1) {
      if (i - k < 0 || i + k >= 12) { expanding = 0; }
      if (expanding == 1) {
        var eq: int = 0;
        if (s[i - k] == s[i + k]) { eq = 1; }
        if (eq == 1) { k = k + 1; }
        if (eq == 0) { expanding = 0; }
      }
    }
    d1[i] = k;
    if (i + k - 1 > r) { l = i - k + 1; r = i + k - 1; }
    i = i + 1;
  }
  l = 0; r = 0 - 1; i = 0;
  while (i < 12) {
    var k2: int = 0;
    if (i <= r) {
      k2 = d2[l + r - i + 1];
      if (k2 > r - i + 1) { k2 = r - i + 1; }
    }
    var expanding2: int = 1;
    while (expanding2 == 1) {
      if (i - k2 - 1 < 0 || i + k2 >= 12) { expanding2 = 0; }
      if (expanding2 == 1) {
        var eq2: int = 0;
        if (s[i - k2 - 1] == s[i + k2]) { eq2 = 1; }
        if (eq2 == 1) { k2 = k2 + 1; }
        if (eq2 == 0) { expanding2 = 0; }
      }
    }
    d2[i] = k2;
    if (i + k2 - 1 > r) { l = i - k2; r = i + k2 - 1; }
    i = i + 1;
  }
  var total: int = 0;
  var longest: int = 0;
  var start: int = 0;
  var checksum: int = 0;
  i = 0;
  while (i < 12) {
    total = total + d1[i] + d2[i];
    checksum = checksum + (i + 1) * (d1[i] * 3 + d2[i] * 5);
    if (2 * d1[i] - 1 > longest) {
      longest = 2 * d1[i] - 1; start = i - d1[i] + 1;
    }
    if (2 * d2[i] > longest) {
      longest = 2 * d2[i]; start = i - d2[i];
    }
    i = i + 1;
  }
  stats[0] = total; stats[1] = longest; stats[2] = start;
  stats[3] = checksum; stats[4] = d1[7]; stats[5] = d2[4];
}
glyph("Y") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  compute {
    Contour[0].Extremes.Left.ShiftX(cast<px>(stats[0] - 30));
  }
}
glyph("space") {}
"""

WARANG_SRC = f"""\
tokens {{
  val stem = 70.funits;
}}
glyph("\U000118a0") {{
{aligns(1)}
  when (ppem) {{
    in 9..13 => Contour[0].Extremes.Left.ShiftX(0.5.px);
    in 14..24 => Contour[0].Extremes.Left.ShiftX(0.25.px);
  }}
}}
glyph("\U000118a1") {{
  VerticalPair.Leftmost.Width.ConstrainTo(Tokens.stem);
{aligns(1, skip=((0, "Left"),))}
}}
glyph("\U000118a2") {{
{aligns(1)}
}}
glyph("\U000118a3") {{
{aligns(1)}
}}
"""

CHAKMA_SRC = f"""\
glyph("\U00011103") {{
{aligns(1)}
}}
glyph("\U00011107") {{
{aligns(1)}
}}
"""

H_SRC = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
         ' Baseline.AlignToGrid(); }\n')
ONE = ('Contour[0].Extremes.Left.AlignToGrid();'
       ' Contour[0].Extremes.Bottom.AlignToGrid();')
S = "aabaabaaabaa"


def main():
    for label, font in (("LiberationMono", LIB_MONO),
                        ("NotoSansWarangCiti", WARANG),
                        ("NotoSansChakma", CHAKMA)):
        check(f"real font present {label}", font.is_file(),
              str(font))

    # Independent Manacher cross-check, plus brute-force
    # enumeration of every substring as a second check.
    n = len(S)
    d1 = [0] * n
    left, right = 0, -1
    for i in range(n):
        k = 1 if i > right else min(d1[left + right - i],
                                    right - i + 1)
        while i - k >= 0 and i + k < n and S[i - k] == S[i + k]:
            k += 1
        d1[i] = k
        if i + k - 1 > right:
            left, right = i - k + 1, i + k - 1
    d2 = [0] * n
    left, right = 0, -1
    for i in range(n):
        k = 0 if i > right else min(d2[left + right - i + 1],
                                    right - i + 1)
        while (i - k - 1 >= 0 and i + k < n
               and S[i - k - 1] == S[i + k]):
            k += 1
        d2[i] = k
        if i + k - 1 > right:
            left, right = i - k, i + k - 1
    pals = [S[i:j] for i in range(n) for j in range(i + 1, n + 1)
            if S[i:j] == S[i:j][::-1]]
    check("manacher simulation: radii, total, longest vs brute",
          d1 == [1, 1, 3, 1, 1, 3, 1, 5, 1, 3, 1, 1]
          and d2 == [0, 1, 0, 0, 4, 0, 0, 1, 1, 0, 0, 1]
          and sum(d1) + sum(d2) == len(pals) == 30
          and max(2 * max(d1) - 1, 2 * max(d2))
          == max(map(len, pals)) == 9
          and S[3:12] == "aabaaabaa"
          and sum((i + 1) * (d1[i] * 3 + d2[i] * 5)
                  for i in range(n)) == 699,
          f"d1={d1} d2={d2} pals={len(pals)}")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        # --- 1. Turing-complete play: Manacher ---------
        man_src = src("manacher.tsharp", MANACHER)
        rc, out, err = run(["--no-config", man_src,
                            "--outline-font", str(LIB_MONO),
                            "-o", str(tmp / "manacher.ttf")])
        check("manacher standalone (Liberation Mono Y)",
              rc == 0 and (tmp / "manacher.ttf").is_file(),
              (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            f = TTFont(str(tmp / "manacher.ttf"))
            check("manacher glyphs + instructions + prep",
                  f.getGlyphOrder() == [".notdef", "Y", "space"]
                  and instr(f, "Y") == 104
                  and len(f["prep"].program.bytecode) == 1920
                  and (tmp / "manacher.ttf").stat().st_size
                  == 2992,
                  str(f.getGlyphOrder()))
            got = hashlib.sha256(
                (tmp / "manacher.ttf").read_bytes()).hexdigest()
            check("manacher bytes unchanged from baseline",
                  got == "648e9fb84d6a4d7889062ea4a829a7b9"
                         "3ebf9be192fdba7e460dcc8d8449420b",
                  got[:16])

        # --- 2. Hinting: warang citi letters -----------
        war = src("warang.tsharp", WARANG_SRC)
        rc, out, err = run(["--no-config", war,
                            "--input-font", str(WARANG),
                            "-o", str(tmp / "warang.ttf")])
        check("hinting warang citi (Noto Sans Warang Citi)",
              rc == 0 and (tmp / "warang.ttf").is_file()
              and "warning" not in err, (out + err)[:160])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(WARANG))
            after = TTFont(str(tmp / "warang.ttf"))
            check("warang cvt created, instructions added",
                  "cvt " not in before and "fpgm" not in before
                  and "prep" not in before
                  and list(after["cvt "].values) == [70]
                  and "fpgm" not in after
                  and "prep" not in after
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 181
                  and [instr(before, g) for g in
                       ("NGAA_wara", "A_wara", "WI_wara",
                        "YU_wara")]
                  == [0, 0, 0, 0]
                  and [instr(after, g) for g in
                       ("NGAA_wara", "A_wara", "WI_wara",
                        "YU_wara")]
                  == [169, 72, 55, 55]
                  and (tmp / "warang.ttf").stat().st_size
                  == 25696)
            got = hashlib.sha256(
                (tmp / "warang.ttf").read_bytes()).hexdigest()
            check("warang bytes unchanged from baseline",
                  got == "7aedf434bb8c75f38546d77c92baa755"
                         "0a97ab77ee5d65a102fbc96a81771ebb",
                  got[:16])

        # Post names resolve as written (no fix needed).
        p = src("probe.tsharp",
                'glyph("NGAA_wara") {\n' + aligns(1) + "\n}\n"
                'glyph("A_wara") {\n' + aligns(1) + "\n}\n"
                'glyph("WI_wara") {\n' + aligns(1) + "\n}\n"
                'glyph("YU_wara") {\n' + aligns(1) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(WARANG)])
        check("NGAA_wara/A_wara/WI_wara/YU_wara resolve",
              rc == 0, (out + err)[:160])
        p = src("probe.tsharp",
                'glyph("aa_chakma") {\n' + aligns(1) + "\n}\n"
                'glyph("kaa_chakma") {\n' + aligns(1) + "\n}\n")
        rc, out, err = run(["--no-config", p, "--check",
                            "--input-font", str(CHAKMA)])
        check("aa_chakma/kaa_chakma post names resolve",
              rc == 0, (out + err)[:160])

        # --- 3. Modify Noto Sans Chakma AA/KAA ---------
        mod = src("modify.tsharp", CHAKMA_SRC)
        rc, out, err = run(["--no-config", mod, "--input-font",
                            str(CHAKMA), "-o",
                            str(tmp / "modified.ttf")])
        check("modify Noto Sans Chakma AA+KAA",
              rc == 0 and (tmp / "modified.ttf").is_file(),
              (out + err)[:200])
        if rc == 0:
            from fontTools.ttLib import TTFont
            before = TTFont(str(CHAKMA))
            after = TTFont(str(tmp / "modified.ttf"))
            check("modify appended instructions, kept glyphs",
                  instr(before, "aa_chakma") == 67
                  and instr(after, "aa_chakma") == 122
                  and instr(before, "kaa_chakma") == 41
                  and instr(after, "kaa_chakma") == 96
                  and after["maxp"].numGlyphs
                  == before["maxp"].numGlyphs == 212
                  and list(after["cvt "].values)
                  == list(before["cvt "].values)
                  and (tmp / "modified.ttf").stat().st_size
                  == 59504)
            got = hashlib.sha256(
                (tmp / "modified.ttf").read_bytes()).hexdigest()
            check("modify bytes unchanged from baseline",
                  got == "1930246ebd61808a5f7e57f5f29a6c9c"
                         "7710ec5c08c9dff42ed90c39af3634fa",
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
        for t in ("manacher", "palindrome", "palindromic",
                  "radius", "radii", "center", "centre",
                  "substring", "d1", "d2",
                  "longest_palindrome"):
            diag(f"TH001 {t} decl explained",
                 f"{t} x;\n" + H_SRC,
                 f"`{t}` 型はありません。"
                 "回文型自体が無く")
        for t in ("manacher", "palindrome", "radius",
                  "radii", "center", "substring"):
            diag(f"TH051 var {t} explained",
                 f"prep {{ var x: {t} = 0; }}\n" + H_SRC,
                 f"`{t}` 型はありません。"
                 "文字コード・奇数中心の半径",
                 absent="もしかして")
        for fn in ("manacher", "palindrome",
                   "is_palindrome", "longest_palindrome",
                   "palindromic_radius", "radius",
                   "expand_around_center", "center_expand"):
            diag(f"TH057 {fn} explained",
                 f"prep {{ var x: int = {fn}(1); }}\n" + H_SRC,
                 f"組み込み関数 `{fn}` はありません。"
                 "Manacher法は while")
        for field in ("manacher", "palindrome", "radius",
                      "radii", "center", "centre", "d1",
                      "d2", "longest", "start"):
            diag(f"TH059 {field} is tape elements",
                 "tape<int, 12> s;\n"
                 f"prep {{ var x: int = s.{field}; }}\n"
                 + H_SRC,
                 f"tape に `.{field}` フィールドはありません"
                 "（回文・",
                 absent="もしかして")
        for sel in ("Warang", "Citi", "Capital", "Small",
                    "Digit", "Number", "Ngaa", "Wi", "Yu",
                    "Ya", "Yo", "Ii", "Uu", "Ang", "Ga",
                    "Ko", "Eny", "Yuj", "Uc", "Enn",
                    "Odd", "Tte", "Nung", "Da",
                    "Am", "Bu", "Pu", "Hiyo", "Holo",
                    "Horr", "Har", "Ssuu", "Sii", "Viyo",
                    "A", "E", "O"):
            diag(f"TH004 warang {sel} is contours",
                 f'glyph("\U000118a0") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "Warang Citi文字は文字名では選べず",
                 args=outline, absent="raw_pt(n)")
        for sel in ("Chakma", "Aa", "Ii", "Uu", "Kaa",
                    "Khaa", "Gaa", "Ghaa", "Ngaa", "Caa",
                    "Chaa", "Jaa", "Jhaa", "Nyaa",
                    "Ttaa", "Tthaa", "Ddaa", "Ddhaa",
                    "Nnaa", "Taa", "Thaa", "Daa", "Dhaa",
                    "Naa", "Paa", "Phaa", "Baa", "Bhaa",
                    "Maa", "Yyaa", "Yaa", "Raa", "Laa",
                    "Waa", "Saa", "Haa", "Vaa", "Lhaa",
                    "Vowel", "Sign", "Virama", "Digit",
                    "Danda", "Candrabindu", "Anusvara",
                    "Visarga", "Maayyaa", "A", "E", "U",
                    "I"):
            diag(f"TH004 chakma {sel} is contours",
                 f'glyph("\U00011103") {{ {sel}.AlignToGrid(); '
                 + ONE + " }\n",
                 f"`{sel}` セレクタはありません。"
                 "Chakma文字は文字名では選べず",
                 args=outline, absent="raw_pt(n)")
        # Shared names still resolve by the glyph line:
        # Ngaa is both Warang Citi and Chakma (pinned
        # above in both contexts); Lepcha Aa, Cherokee A
        # and Osage Capital unchanged.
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
        for name, char, post in (
                ("warang-citi-capital-ngaa",
                 "\U000118a0", "NGAA_wara"),
                ("warang-citi-capital-a",
                 "\U000118a1", "A_wara"),
                ("warang-citi-capital-wi",
                 "\U000118a2", "WI_wara"),
                ("warang-citi-capital-yu",
                 "\U000118a3", "YU_wara"),
                ("warang-citi-small-ngaa",
                 "\U000118c0", "ngaa_wara"),
                ("warang-citi-digit-zero",
                 "\U000118e0", "zero_wara"),
                ("warang-citi-number-ten",
                 "\U000118ea", "ten_wara"),
                ("chakma-aa", "\U00011103", "aa_chakma"),
                ("chakma-kaa", "\U00011107", "kaa_chakma"),
                ("chakma-sign-candrabindu",
                 "\U00011100", "candrabindu_chakma"),
                ("chakma-vowel-sign-a",
                 "\U00011127", "aMatra_chakma"),
                ("chakma-digit-zero",
                 "\U00011136", "zero_chakma"),
                ("chakma-question-mark",
                 "\U00011143", "question_chakma")):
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
