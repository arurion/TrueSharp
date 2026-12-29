#!/usr/bin/env python3
"""compiler178 system A: F2 settlement (beta2, no version bump).

Pins the eight F2 decisions of 2026-12-30
(docs/formal-completion-decisions.md, reports/compiler177-b.md):

1. floor-division tails relocate to ``//`` whenever the code
   before it is unfinished, whatever the tail shape (display
   only; acceptance, TH001, exit 1 unchanged; a completed
   statement plus comment plus a later error does not move).
2. Empty CLI values: path options = CLI-layer unspecified
   (config value kept), enum/bool/numeric empty = exit 2,
   whitespace is a literal path, prefix abbreviation accepted
   but non-contractual (documented).
3. Second and later compose statements in one glyph are
   TH050 (the one breaking change); merging into one
   statement, order/offsets kept, generates identical bytes
   (single-form hashes pinned; split form was byte-identical
   before this round, measured in compiler177-b).
4. TH068 names the exact counterpart from the core checker;
   guessed candidates are gone.  Degenerate interpolation
   has no candidate; unrelated statements are never named.
5. TH002 axis classification unchanged (parallel Shift ok,
   perpendicular-only / no anchor TH002, not TH014).
6. No height selectors beyond Baseline/CapHeight; other
   heights go through Contour[i].Extremes.Top/.Bottom.
7. No string type / general string literal; name-designation
   only; escapes are \\n \\t \\" \\\\ \\u{...} only, and the
   guidance now appears in every non-name position.
8. tokens val is the CVT registration (funits only); px and
   other scalar constants live in const.

Not a GA/freeze/completion declaration.
"""
from __future__ import annotations
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond), detail))
    if not cond:
        print(f"FAIL {name}: {detail[:600]}")


def run(src, args=("--check",)):
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "s.tsharp"
        p.write_text(src)
        r = subprocess.run(
            CLI + ["--no-config", str(p), *args],
            capture_output=True, text=True, cwd=ROOT)
        return r.returncode, r.stdout + r.stderr


def gen(src):
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "s.tsharp"
        o = Path(d) / "o.ttf"
        p.write_text(src)
        r = subprocess.run(
            CLI + ["--no-config", str(p), "-o", str(o)],
            capture_output=True, text=True, cwd=ROOT)
        data = o.read_bytes() if o.exists() else b""
        return r.returncode, data, r.stdout + r.stderr


def code_of(out):
    m = re.search(r"error: (TH\d+)", out)
    return m.group(1) if m else None


def pos_of(out):
    m = re.search(r"s\.tsharp:(\d+):(\d+):", out)
    return (int(m.group(1)), int(m.group(2))) if m else None


GLYPH = ('glyph("%s") { VerticalPair.Leftmost.AlignToGrid(); '
         'Baseline.AlignToGrid(); }\n')
BASE = GLYPH % "A" + GLYPH % "acute" + GLYPH % "H"

# ---- 3. multiple compose -> TH050 ---------------------------
rc, out = run(BASE + 'glyph("X") { compose("A"); '
                     'compose("H"); }\n')
check("compose 2-stmt TH050 rc1", rc == 1
      and code_of(out) == "TH050", out)
check("compose TH050 at 2nd statement",
      pos_of(out) == (4, 28), str(pos_of(out)) + out)
check("compose TH050 merge guidance",
      "1つだけ" in out and "順序とオフセット" in out
      and "生成バイトは変わりません" in out, out)
rc, out = run(BASE + 'glyph("X") { compose("A"); '
                     'compose("H"); compose("acute"); }\n')
check("compose 3-stmt TH050", rc == 1
      and code_of(out) == "TH050", out)
# single merged forms: byte hashes pinned (split forms were
# byte-identical to these before TH050, compiler177-b).
rc, data, out = gen(
    BASE + 'glyph("X") { compose("A", '
           '"acute" @(400.funits, 1550.funits)); }\n')
check("compose merged 2-comp bytes", rc == 0
      and len(data) == 1172 and hashlib.sha256(data).hexdigest()
      == "72a5cba41293c223a859422a41eb21fb2c82cf14ef844082095c"
         "04d1d6eb9b8f", out)
rc, data, out = gen(
    BASE + 'glyph("X") { compose("A", '
           '"H" @(100.funits, 0.funits), '
           '"acute" @(400.funits, 1550.funits)); }\n')
check("compose merged 3-comp bytes", rc == 0
      and len(data) == 1180 and hashlib.sha256(data).hexdigest()
      == "a55b57592d45ec9d3ffbd2283b11b889c2b5916dc572eb0e9b83"
         "8eab8a4924d5", out)
# priority pins (single-error firing)
rc, out = run(BASE + 'glyph("X") { compose(); '
                     'compose("A"); }\n')
check("empty compose TH001 before TH050", rc == 1
      and code_of(out) == "TH001", out)
rc, out = run(BASE + 'glyph("X") { compose("A"); '
                     'compose("ZZZ"); }\n')
check("unknown component TH028 (name phase)", rc == 1
      and code_of(out) == "TH028", out)
rc, out = run('glyph("X") { compose("Y"); compose("A"); }\n'
              'glyph("Y") { compose("X"); }\n' + GLYPH % "A")
check("TH050 before cycle TH026", rc == 1
      and code_of(out) == "TH050", out)
rc, out = run(BASE + 'glyph("X") { compose("A"); '
                     'compose("H"); '
                     'Baseline.AlignToGrid(); }\n')
check("TH050 before geometry TH032", rc == 1
      and code_of(out) == "TH050", out)
# examples: no glyph with 2+ direct compose statements
bad = []
for f in sorted((ROOT / "examples").glob("*.tsharp")):
    text = re.sub(r"//[^\n]*", "", f.read_text())
    for m in re.finditer(r'glyph\("[^"]*"\)\s*\{', text):
        depth, i, count = 1, m.end(), 0
        while i < len(text) and depth:
            if text[i] == "{":
                depth += 1
            elif text[i] == "}":
                depth -= 1
            elif depth == 1 and text.startswith("compose(", i):
                count += 1
            i += 1
        if count > 1:
            bad.append(f.name)
check("examples have no split compose", not bad, str(bad))

# ---- 4. TH068 exact counterpart -----------------------------
W = ('tokens { val w = 260.funits; }\n'
     'glyph("H") {\n'
     ' VerticalPair.Leftmost.Width.ConstrainTo(Tokens.w);\n'
     ' Contour[0].Extremes.Right.AlignToGrid();\n'
     ' VerticalPair.Leftmost.Width.ConstrainTo(Tokens.w);\n'
     ' Baseline.AlignToGrid();\n}\n')
rc, out = run(W)
check("TH068 width rc1 at line4", rc == 1
      and code_of(out) == "TH068"
      and pos_of(out) == (4, 2), out)
check("TH068 names only true counterpart line3",
      "競合する相手は 3行目" in out
      and "5行目" not in out, out)
rc, out = run(W, ("--check", "--format", "json"))
try:
    diag = json.loads(out)["diagnostics"][0]
    cc = diag["constraint_conflict"]
except Exception:
    cc = {}
check("TH068 JSON exact candidates",
      cc.get("exact") is True
      and cc.get("candidate_count") == 1
      and [c["line"] for c in cc.get("candidates", [])] == [3]
      and cc.get("conflicts") == [
          {"vertex": 1, "axis": "X", "kind": "static",
           "candidate_line": 3}], out)
HT = ('tokens { val w = 260.funits; val v = 300.funits; }\n'
      'glyph("H") {\n'
      ' HorizontalBar.Middle.Height.ConstrainTo(Tokens.w);\n'
      ' Contour[0].Extremes.Right.AlignToGrid();\n'
      ' HorizontalBar.Middle.Height.ConstrainTo(Tokens.v);\n'
      ' VerticalPair.Leftmost.AlignToGrid();\n}\n')
rc, out = run(HT)
check("TH068 height names line3 only", rc == 1
      and code_of(out) == "TH068"
      and "競合する相手は 3行目" in out
      and "4行目" not in out.split("注記:")[-1], out)
rc, out = run(
    'glyph("H") {\n'
    ' Contour[0].Extremes.Right.InterpolateBetween('
    'Contour[0].Extremes.Left, Contour[0].Extremes.Left);\n'
    ' VerticalPair.Leftmost.AlignToGrid();\n'
    ' Baseline.AlignToGrid();\n}\n')
check("TH068 degenerate: no candidate", rc == 1
      and code_of(out) == "TH068"
      and "競合相手の文はありません" in out
      and "競合する相手は" not in out, out)
rc, out = run(W, ("--check", "--format", "json"))
check("TH068 JSON note matches text note",
      "3行目" in json.loads(out)["diagnostics"][0]
      .get("cli_note", ""), out)

# ---- 1. floor-division tails --------------------------------
for tail in ["2;", "y;", "-y;", "!y;", "else;", "y<z;",
             "+y;", ">y;", "==y;", "y+=z;", "+=y;",
             "TODO }", "prose words here"]:
    src = ("prep { var y: int = 2; var z: int = 3; "
           f"var x: int = 7 // {tail}\n}}\n")
    rc, out = run(src)
    check(f"floor tail {tail!r} relocates", rc == 1
          and code_of(out) == "TH001"
          and pos_of(out) == (1, 55)
          and "床除算" in out, out)
rc, out = run("prep { var y: int = 2; // done\n"
              " var x: int = ; }\n")
check("completed stmt + comment: no relocation",
      rc == 1 and pos_of(out) == (2, 15), out)
rc, out = run("prep { var x: int = 7 / 2; } // comment\n")
check("real division + comment ok", rc == 0, out)
rc, out = run("prep { var y: int = 2; var x: int = 7 "
              "// TODO fix later")
check("floor EOF prose tail relocates", rc == 1
      and code_of(out) == "TH001"
      and pos_of(out) == (1, 39), out)

# ---- 2. empty CLI values ------------------------------------
SRC = "prep { var x: int = 1; }\n"
for name, args, want in [
        ("empty --output=", ("--output=", "--check"), 0),
        ("empty --format=", ("--format=", "--check"), 2),
        ("empty --check=", ("--check=",), 2),
        ("empty --selector-band=",
         ("--selector-band=", "--check"), 2),
        ("selector-band none",
         ("--selector-band", "none", "--check"), 0),
        ("abbrev --outp=", ("--outp=", "--check"), 0),
        ("space --output literal",
         ("--output", " ", "--check"), 0),
        ("space --input-font literal",
         ("--input-font", " ", "--check"), 2),
        ("empty --profile=", ("--profile=", "--check"), 2),
        ("empty --mode=", ("--mode=", "--check"), 2)]:
    rc, out = run(SRC, args)
    check(f"CLI {name} rc{want}", rc == want, out)
# empty path value keeps the config value (not a reset)
with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    (d / "s.tsharp").write_text(SRC)
    (d / "cfg.toml").write_text(
        f'output = "{d}/from-config.ttf"\n')
    r = subprocess.run(
        CLI + ["--config", str(d / "cfg.toml"),
               str(d / "s.tsharp"), "--output="],
        capture_output=True, text=True, cwd=ROOT)
    check("empty --output= keeps config output",
          r.returncode == 0
          and (d / "from-config.ttf").exists(),
          r.stdout + r.stderr)
cli_doc = (ROOT / "docs" / "cli-reference.md").read_text()
check("CLI doc: abbreviation non-contractual",
      "前方一致略記" in cli_doc and "契約は正式名だけ" in cli_doc
      and "曖昧化" in cli_doc, "")

# ---- 5. TH002 axis classification ---------------------------
for name, body, want in [
        ("h-anchor+ShiftX ok",
         "Baseline.AlignToGrid();\n"
         " Contour[0].Extremes.Right.ShiftX(1.px);", 0),
        ("h-anchor+ShiftY only TH002",
         "Baseline.AlignToGrid();\n"
         " Contour[0].Extremes.Right.ShiftY(1.px);", "TH002"),
        ("v-anchor+ShiftY ok",
         "Contour[0].Extremes.Right.AlignToGrid();\n"
         " Contour[0].Extremes.Top.ShiftY(1.px);", 0),
        ("v-anchor+ShiftX only TH002",
         "Contour[0].Extremes.Right.AlignToGrid();\n"
         " Contour[0].Extremes.Top.ShiftX(1.px);", "TH002"),
        ("Baseline.ShiftY alone TH002",
         "Baseline.ShiftY(1.px);", "TH002"),
        ("ShiftX+ShiftY ok",
         "Contour[0].Extremes.Right.ShiftX(1.px);\n"
         " Contour[0].Extremes.Top.ShiftY(1.px);", 0)]:
    rc, out = run(f'glyph("H") {{\n {body}\n}}\n')
    ok = rc == 0 if want == 0 else (
        rc == 1 and code_of(out) == want)
    check(f"TH002 {name}", ok, out)
rc, out = run('tokens { val w = 260.funits; }\n'
              'glyph("H") { VerticalPair.Leftmost.Height.'
              'ConstrainTo(Tokens.w); }\n')
check("axis-mismatch member stays TH014", rc == 1
      and code_of(out) == "TH014", out)

# ---- 6. height selectors not added --------------------------
for name in ["xHeight", "ascender", "descender",
             "typoAscender", "winDescent"]:
    rc, out = run(f'glyph("H") {{ {name}.AlignToGrid(); '
                  'VerticalPair.Leftmost.AlignToGrid(); '
                  'Baseline.AlignToGrid(); }\n')
    check(f"height {name} TH010 guided", rc == 1
          and code_of(out) == "TH010"
          and "Baseline と CapHeight だけ" in out
          and "Extremes" in out, out)
for name in ["XHeight", "Ascender", "Descender"]:
    rc, out = run(f'glyph("H") {{ {name}.AlignToGrid(); '
                  'VerticalPair.Leftmost.AlignToGrid(); '
                  'Baseline.AlignToGrid(); }\n')
    check(f"height {name} TH004 guided", rc == 1
          and code_of(out) == "TH004"
          and "Baseline と CapHeight だけ" in out
          and "Extremes" in out, out)
rc, out = run('glyph("H") { Baseline.AlignToGrid(); '
              'CapHeight.AlignToGrid(); '
              'VerticalPair.Leftmost.AlignToGrid(); }\n')
check("Baseline/CapHeight accepted", rc == 0, out)

# ---- 7. string literals: name designation only --------------
for name, src in [
        ("return", 'fpgm { fn f() -> int { return "hi"; } }\n'),
        ("var init", 'prep { var s = "hi"; }\n'),
        ("argument", 'fpgm { fn f(x: int) -> int { return x; }'
                     ' fn g() -> int { return f("hi"); } }\n'),
        ("operand", 'prep { var x: int = 1 + "hi"; }\n'),
        ("bare", 'prep { "hi"; }\n')]:
    rc, out = run(src)
    check(f"string {name}: TH001 + no-string-type guidance",
          rc == 1 and code_of(out) == "TH001"
          and "文字列型はありません" in out, out)
rc, out = run('glyph("\\u{48}") { Baseline.AlignToGrid(); '
              'VerticalPair.Leftmost.AlignToGrid(); }\n')
check("escape \\u{...} accepted", rc == 0, out)
for name, src in [
        ("\\r", 'glyph("a\\rb") { Baseline.AlignToGrid(); }\n'),
        ("\\x", 'glyph("a\\x62") { Baseline.AlignToGrid(); }\n')]:
    rc, out = run(src)
    check(f"escape {name}: TH001, guidance lists \\u{{...}}",
          rc == 1 and code_of(out) == "TH001"
          and "\\u{...}" in out, out)
rc, out = run('glyph("a\\u0062") { Baseline.AlignToGrid(); }\n')
check("escape \\uXXXX: TH001, \\u{...} guided", rc == 1
      and code_of(out) == "TH001" and "\\u{...}" in out, out)
rc, out = run(BASE + 'glyph("X") { compose("A"); }\n')
check("compose component name accepted", rc == 0, out)

# ---- 8. tokens px values ------------------------------------
rc, out = run("tokens { val a = 8.px; }\n")
check("tokens val px TH104 + const guidance", rc == 1
      and code_of(out) == "TH104"
      and "val（CVT登録）" in out
      and "const に置けます" in out, out)
for name, src, want in [
        ("val frames", "tokens { val a = 2.frames; }\n",
         "TH104"),
        ("val int", "tokens { val a = 3; }\n", "TH104"),
        ("val cast px",
         "tokens { val a = cast<funits>(8.px); }\n", "TH044"),
        ("const px ok", "tokens { const a = 8.px; }\n", 0),
        ("const px shift use",
         "tokens { const p = 1.px; }\n"
         'glyph("H") { Baseline.AlignToGrid(); '
         "Contour[0].Extremes.Right.ShiftX(Tokens.p); }\n", 0),
        ("const px arith/cmp",
         "tokens { const p = 8.px; "
         "const q = Tokens.p + 1.px; }\n"
         "prep { var b: bool = Tokens.q > 2.px; }\n", 0),
        ("px const to metrics TH104",
         "tokens { const p = 8.px; }\n"
         'metrics("H") { advance = Tokens.p; }\n'
         + GLYPH % "H", "TH104"),
        ("const to ConstrainTo TH036",
         "tokens { const c = 260.funits; }\n"
         'glyph("H") { VerticalPair.Leftmost.Width.'
         "ConstrainTo(Tokens.c); Baseline.AlignToGrid(); }\n",
         "TH036")]:
    rc, out = run(src)
    ok = rc == 0 if want == 0 else (
        rc == 1 and code_of(out) == want)
    check(f"tokens {name}", ok, out)

# ---- documents ----------------------------------------------
spec = (ROOT / "spec"
        / "truesharp-spec-7.1.0-rc1-draft.md").read_text()
faq = (ROOT / "docs" / "faq.md").read_text()
check("spec: height selectors closed",
      "名前のある水平線は `Baseline` と `CapHeight` のみ"
      in spec, "")
check("spec: string type closed",
      "文字列型および一般の文字列リテラルは追加せず" in spec,
      "")
check("spec: tokens val/const boundary",
      "tokens の val / const 境界" in spec, "")
check("spec: TH002 axis correspondence",
      "アンカー軸と Shift 軸の対応" in spec, "")
check("faq: height/string/tokens closed",
      "名前のある水平線は `Baseline` と `CapHeight` だけです"
      in faq and "文字列型もありません" in faq
      and "CVT 登録値" in faq, "")

# ---- normal-input bytes unchanged ---------------------------
rc, data, out = gen(
    (ROOT / "examples" / "hello.tsharp").read_text())
check("hello bytes unchanged", rc == 0 and len(data) == 968
      and hashlib.sha256(data).hexdigest()
      == "9d2643200f39f2b7356ff70b84173395e4befa2e69bff87dfb8e"
         "df9a2f4a2004", out)

failed = [r for r in RESULTS if not r[1]]
print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} passed")
sys.exit(1 if failed else 0)
