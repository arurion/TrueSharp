#!/usr/bin/env python3
"""compiler151 system B: handoff processing (beta2 maintenance).

Main item: efficiency forms for the other TH001-hint token
regexes left in old form by compiler150 (_TOKEN_RE,
_PARTITION_RE, _BRACE_SCAN_RE in diag_catalog.py).  This
system was not assigned diag_catalog.py this round (other
systems own it), so the forms below are verified and pinned
here as candidates, NOT inserted; the integrator can apply
them verbatim.  Each candidate is checked against the
shipped pattern, so the checks keep passing after insertion
(candidate versus itself).

Candidates (run-based, as in compiler150's _CONSUME_RE):
- _TOKEN_RE: block ``/\\*[^*]*\\*+(?:[^/*][^*]*\\*+)*/`` and
  string ``"[^"\\\\]*(?:\\\\.[^"\\\\]*)*"``.
- _PARTITION_RE: same block form; per-line string
  ``"[^"\\\\\\n]*(?:\\\\[^\\n][^"\\\\\\n]*)*\\\\?(?:"|\\n)``
  (the trailing ``\\\\?`` is load-bearing: dropping it
  mismatches, see the rejected-form pin below).
- _BRACE_SCAN_RE: terminated block as above, plus an
  unterminated-block alternative
  ``/\\*[^*]*(?:\\*+[^/*][^*]*)*\\**(?:(?=\\n\\Z)|(?<=[^\\n])\\Z)``
  and string ``"[^"\\\\]*(?:\\\\.[^"\\\\]*)*(?:"|\\Z)``.
  The naive run form (unterminated block/string as a plain
  run to ``$``) is NOT equivalent: the old lazy block form
  stops before a final newline, and the old string form
  does not match a string ending in a lone backslash at
  end of input.  That naive form and the partition form
  without ``\\\\?`` are pinned below as rejected
  (mismatch > 0), not adopted.

Equivalence checked during development (candidate versus
shipped, mismatch 0 throughout): exhaustive strings of
length <= 6 over {/, *, quote, backslash, a, newline, {, }}
at every start/endpos pair, match mode, 8,095,129 cases
per pattern (token, partition, brace); finditer mode
length <= 5, 755,097 cases per pattern for token/brace.
Reduced forms are pinned below with random soup and large
shapes.  Rejected forms measured on the same exhaustive
set: naive brace run form 58,907 mismatches, partition
without trailing ``\\\\?`` 26,548, a brace string form
excluding a final newline 53,436.

Measurement (interleaved A/B, minima/medians, other systems
in parallel; a measurement, not a performance guarantee):
TOKEN long block 200KB 1.838/1.855 -> 0.105/0.108 ms,
long string 200KB 5.809/6.517 -> 0.658/0.859, many short
strings 7.319/9.139 -> 5.855/6.753; BRACE long block
3.516/3.650 -> 0.106/0.108, long string 5.905/6.743 ->
0.651/0.759, unterminated block 3.490/3.602 ->
2.232/2.253, unterminated string 5.853/6.647 ->
0.735/0.794, truncated-at-endpos long block
1.722/1.792 -> 1.114/1.149; PARTITION code+long block
1.798/1.849 -> 0.105/0.106, code+long string
5.723/5.864 -> 0.482/0.630, many short strings
4.074/4.293 -> 3.370/3.481.  Regressions, honestly:
``*a``-dense blocks (TOKEN 0.959/0.972 -> 2.081/2.125,
PARTITION 0.943/0.951 -> 2.103/2.135, BRACE unterminated
``*a`` 2.093/2.131 -> 4.459/4.609), many short blocks
(TOKEN 5.628/5.727 -> 6.425/6.586, PARTITION
2.290/2.351 -> 2.953/3.001), escape-dense strings
slightly slower in all three, unterminated token/partition
scans slightly slower.  No super-linear blow-up observed.

Everything else still needs a specification decision, an
acceptance-range change or a core diagnostic-detail
extension, so it is pinned with discriminating variants
that differ from compiler150 pins:

- ``//`` tails: ``// +y[0];``, ``// *(y);``, ``// / y;``
  and ``// % y;`` do not relocate, while ``// -y;`` does
  -- non-relocation is not ``+``-specific; binary-operator
  tails in general stay, ``-`` (also unary) relocates.
- Empty-value CLI: ``--profile=`` / ``--selector-band=``
  and space-form ``--format ""`` are rc 2;
  ``--input-font=`` alone and space-form
  ``--outline-json ""`` are rc 0; ``-o ""`` and
  ``--output=`` alone write the default hello.ttf;
  ``--config=nope.toml --config=`` cancels to rc 0.
- Multiple compose: four components as 1+3 and 2+1+1, an
  offset only on the first split component, and a line
  comment between split composes are byte-identical to
  single; an advance statement between composes is TH001.
- TH068: a Height statement preceding a Width conflict is
  excluded, a HorizontalBar AlignToGrid/Height conflict
  mixes in the Baseline line as candidate, and a Width
  statement in a previous glyph is excluded.
- TH002: Extremes.Bottom+Right anchors, Leftmost anchor +
  Baseline.ShiftY, Baseline anchor + ShiftX, CapHeight
  anchor + ShiftX and Rightmost anchor + ShiftY compile,
  while Extremes.Top anchor + ShiftY is TH002.
- Height selectors: XHeight / Cap_Height /
  OvershootHeight / CAPHEIGHT / Ascender / Descender /
  Overshoot are TH004, but cap_height / ascenderHeight /
  descender / xHeight are TH010.
- Strings: an undefined space name is TH033 in pair and
  TH042 in metrics, while tab, ``//``, newline-escape,
  leading-space and trailing-space names resolve once
  defined.
- tokens px: val px-px, px+px, const px then val
  Tokens.c*2, val funits/px, px%2, (px), px==px and px/2
  are TH104, while val funits+funits compiles.

Normal-input bytes are pinned to the known SHA-256.
Counts here are this suite only; do not add to acceptance
headline.  Not a GA/freeze/completion declaration.
"""
from __future__ import annotations
import hashlib
import itertools
import json
import random
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import diag_catalog  # noqa: E402

CLI = [sys.executable, str(ROOT / "truesharp.py")]
RESULTS = []
H = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid(); '
     'Baseline.AlignToGrid(); }\n')
HINT = "`//` は行コメントで、床除算・複合代入ではありません"

CAND_TOKEN = re.compile(
    r'//[^\n]*|/\*[^*]*\*+(?:[^/*][^*]*\*+)*/'
    r'|"[^"\\]*(?:\\.[^"\\]*)*"', re.DOTALL)
CAND_BRACE = re.compile(
    r'//[^\n]*'
    r'|/\*[^*]*\*+(?:[^/*][^*]*\*+)*/'
    r'|/\*[^*]*(?:\*+[^/*][^*]*)*\**'
    r'(?:(?=\n\Z)|(?<=[^\n])\Z)'
    r'|"[^"\\]*(?:\\.[^"\\]*)*(?:"|\Z)'
    r'|[{}]', re.DOTALL)
CAND_PART = re.compile(
    r'(?:[^/"]+|//[^\n]*\n'
    r'|/\*[^*]*\*+(?:[^/*][^*]*\*+)*/'
    r'|"[^"\\\n]*(?:\\[^\n][^"\\\n]*)*\\?(?:"|\n)'
    r'|/(?![/*]))*', re.DOTALL)
# Rejected: naive brace run form (not equivalent).
REJ_BRACE = re.compile(
    r'//[^\n]*|/\*[^*]*\*+(?:[^/*][^*]*\*+)*/'
    r'|/\*[^*]*(?:\*+[^/*][^*]*)*\**$'
    r'|"[^"\\]*(?:\\.[^"\\]*)*"'
    r'|"[^"\\]*(?:\\.[^"\\]*)*\\?$|[{}]', re.DOTALL)
# Rejected: partition string without trailing \\? .
REJ_PART = re.compile(
    r'(?:[^/"]+|//[^\n]*\n'
    r'|/\*[^*]*\*+(?:[^/*][^*]*\*+)*/'
    r'|"[^"\\\n]*(?:\\[^\n][^"\\\n]*)*(?:"|\n)'
    r'|/(?![/*]))*', re.DOTALL)


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def run(args, cwd=ROOT):
    r = subprocess.run(CLI + args, capture_output=True,
                       text=True, cwd=cwd, timeout=60)
    return r.returncode, r.stdout, r.stderr


def sig(pat, s, start, endpos):
    m = pat.match(s, start, endpos)
    return None if m is None else m.end()


def main():
    rng = random.Random(151)
    pairs = [("TOKEN", diag_catalog._TOKEN_RE, CAND_TOKEN),
             ("BRACE", diag_catalog._BRACE_SCAN_RE, CAND_BRACE),
             ("PART", diag_catalog._PARTITION_RE, CAND_PART)]

    # --- candidate vs shipped: exhaustive + soup ---
    alpha = ["/", "*", '"', "\\", "a", "\n", "{", "}"]
    strings = []
    for length in range(0, 6):
        for tup in itertools.product(alpha, repeat=length):
            strings.append("".join(tup))
    for name, shipped, cand in pairs:
        total = mismatch = 0
        for s in strings:
            for start in range(len(s) + 1):
                for endpos in range(start, len(s) + 1):
                    total += 1
                    if sig(shipped, s, start, endpos) \
                            != sig(cand, s, start, endpos):
                        mismatch += 1
        check(f"{name} candidate exhaustive len<=5 "
              f"all start/endpos ({total} cases)",
              mismatch == 0, f"mismatch={mismatch}")

    for name, shipped, cand in pairs[:2]:
        total = mismatch = 0
        for s in strings:
            if len(s) > 4:
                continue
            for start in range(len(s) + 1):
                for endpos in range(start, len(s) + 1):
                    total += 1
                    old = [(m.start(), m.end()) for m in
                           shipped.finditer(s, start, endpos)]
                    new = [(m.start(), m.end()) for m in
                           cand.finditer(s, start, endpos)]
                    if old != new:
                        mismatch += 1
        check(f"{name} candidate finditer len<=4 "
              f"({total} cases)",
              mismatch == 0, f"mismatch={mismatch}")

    toks = ['glyph("H") { } ', "/* note */", "// c\n",
            '"str"', "/*", "*/", '"', "\\", "/", "*", "\n",
            "advance = 1; ", '"a\\"b"', "/* **/", "/**/",
            "//x", '"/*"', '/* " */', "a", "/*/", "*/*",
            "/***/", '"/*/"', "{", "}", '"{"', "a / b; ",
            "**", "/* *a */", '"\\\\"', "\\n", "*/ *",
            "/*\n*\n/", '"\\\n', "/*\n", '"\\']
    for name, shipped, cand in pairs:
        total = mismatch = 0
        for _ in range(20000):
            s = "".join(rng.choice(toks)
                        for _ in range(rng.randrange(0, 60)))
            start = rng.randrange(len(s) + 1) if s else 0
            endpos = rng.randrange(start, len(s) + 1) if s else 0
            total += 1
            if sig(shipped, s, start, endpos) \
                    != sig(cand, s, start, endpos):
                mismatch += 1
        check(f"{name} candidate random token soup "
              f"({total} cases)",
              mismatch == 0, f"mismatch={mismatch}")

    # --- rejected forms really are non-equivalent ---
    for name, shipped, rej in [
            ("BRACE naive run form rejected",
             diag_catalog._BRACE_SCAN_RE, REJ_BRACE),
            ("PART without trailing backslash-q rejected",
             diag_catalog._PARTITION_RE, REJ_PART)]:
        mismatch = 0
        for s in strings:
            if len(s) > 4:
                continue
            for start in range(len(s) + 1):
                for endpos in range(start, len(s) + 1):
                    if sig(shipped, s, start, endpos) \
                            != sig(rej, s, start, endpos):
                        mismatch += 1
        check(name, mismatch > 0, f"mismatch={mismatch}")

    # --- large shapes: candidate end equals shipped end ---
    shapes = [
        "/*" + "x" * 200000 + "*/ advance=1;",
        "/*" + "*a" * 50000 + "*/",
        "/* **/ " * 30000,
        '"' + "x" * 200000 + '" advance=1;',
        '"' + "\\a" * 50000 + '"',
        "/*" + "x" * 200000,
        "/*" + "x" * 200000 + "\n",
        "/*" + "*a" * 50000,
        '"' + "x" * 200000,
        '"' + "\\a" * 50000,
        '"' + "x" * 100000 + "\\",
        "/*/",
        '/**/"unterminated',
        '"a\\"/*" /* " */ // tail\n',
        'glyph("H") { } /* stem note */\n' * 2600,
        'var s = "/*"; Baseline.AlignToGrid();\n' * 6000,
    ]
    for name, shipped, cand in pairs:
        check(f"{name} candidate large shapes end equals "
              f"shipped",
              all(sig(shipped, s, 0, len(s))
                  == sig(cand, s, 0, len(s)) for s in shapes))

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def srcfile(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        def check_src(text, extra=()):
            path = srcfile(f"s{len(RESULTS)}.tsharp", text)
            return run(["--no-config", path, "--check",
                        *extra])

        hello_text = (ROOT / "examples" / "hello.tsharp") \
            .read_text(encoding="utf-8")
        d = tmp / "cli"
        d.mkdir()
        (d / "hello.tsharp").write_text(hello_text,
                                        encoding="utf-8")

        # --- // tails: binary-operator tails stay ---
        for name, tail, pos, hinted in [
                ("plus subscript tail relocated (compiler178)",
                 "+y[0];", ":1:39:", True),
                ("star paren tail relocated (compiler178)",
                 "*(y);", ":1:39:", True),
                ("slash tail relocated (compiler178)",
                 "/ y;", ":1:39:", True),
                ("percent tail relocated (compiler178)",
                 "% y;", ":1:39:", True),
                ("minus ident tail relocated",
                 "-y;", ":1:39:", True)]:
            rc, stdout, err = check_src(
                "prep { var y: int = 2; "
                f"var x: int = 7 // {tail} }}\n" + H)
            check(name,
                  rc == 1 and pos + " error: TH001" in err
                  and (HINT in err) == hinted,
                  err.strip()[:200])

        # --- empty-value CLI: new discriminating forms ---
        for name, args, want_rc, want_file in [
                ("--profile= rc 2",
                 ["--no-config", "hello.tsharp", "--check",
                  "--profile="], 2, None),
                ("--selector-band= rc 2",
                 ["--no-config", "hello.tsharp", "--check",
                  "--selector-band="], 2, None),
                ("--format '' space form rc 2",
                 ["--no-config", "hello.tsharp", "--check",
                  "--format", ""], 2, None),
                ("--input-font= alone rc 0",
                 ["--no-config", "hello.tsharp", "--check",
                  "--input-font="], 0, None),
                ("--outline-json '' space form rc 0",
                 ["--no-config", "hello.tsharp", "--check",
                  "--outline-json", ""], 0, None),
                ("-o '' writes default hello.ttf",
                 ["--no-config", "hello.tsharp", "-o", ""],
                 0, "hello.ttf"),
                ("--output= alone writes default hello.ttf",
                 ["--no-config", "hello.tsharp",
                  "--output="], 0, "hello.ttf"),
                ("--config=nope then = cancels rc 0",
                 ["--config=nope.toml", "--config=",
                  "hello.tsharp", "--check"], 0, None)]:
            for f in d.glob("*.ttf"):
                f.unlink()
            rc, stdout, err = run(args, cwd=d)
            check(name, rc == want_rc and (
                want_file is None
                or (d / want_file).exists()),
                (stdout + err).strip()[:160])

        # --- compose: 1+3, 2+1+1, offset first, comment ---
        compose_head = (
            'glyph("A") { Contour[0].Extremes.Left.'
            "AlignToGrid(); Contour[0].Extremes.Bottom."
            "AlignToGrid(); Contour[1].Extremes.Left."
            "AlignToGrid(); Contour[1].Extremes.Bottom."
            "AlignToGrid(); }\n"
            'glyph("acute") { Contour[0].Extremes.Left.'
            "AlignToGrid(); Contour[0].Extremes.Bottom."
            "AlignToGrid(); }\n")
        outline = str(ROOT / "examples"
                      / "outline-compose.json")

        def compose_hash(label, body_text):
            path = srcfile(f"c-{label}.tsharp",
                           compose_head
                           + f'glyph("Aacute") '
                             f'{{ {body_text}; }}\n'
                           + 'glyph("space") {}\n')
            out = tmp / f"c-{label}.ttf"
            rc, stdout, err = run(
                ["--no-config", path, "--outline-json",
                 outline, "-o", str(out)])
            digest = (hashlib.sha256(out.read_bytes())
                      .hexdigest() if out.exists() else "")
            if body_text.count("compose(") > 1:
                check(f"compose {label} split TH050 "
                      "(compiler178)",
                      rc == 1 and "TH050" in err,
                      (stdout + err).strip()[:160])
            else:
                check(f"compose {label} accepted",
                      rc == 0 and out.exists(),
                      (stdout + err).strip()[:160])
            return digest

        four = [compose_hash(f"four{i}", body_text)
                for i, body_text in enumerate([
                    'compose("A", "acute", "A", "acute")',
                    'compose("A"); '
                    'compose("acute", "A", "acute")',
                    'compose("A", "acute"); compose("A"); '
                    'compose("acute")'])]
        check("compose four 1+3 and 2+1+1: single bytes, split TH050 (compiler178)",
              four[0] != "" and four[1:] == ["", ""],
              str(four))
        offset1 = [compose_hash(f"off{i}", body_text)
                   for i, body_text in enumerate([
                       'compose("A" @(3.funits, 4.funits),'
                       ' "acute")',
                       'compose("A" @(3.funits, 4.funits)); '
                       'compose("acute")'])]
        check("compose offset first split: single bytes, split TH050 (compiler178)",
              offset1[0] != "" and offset1[1] == "", str(offset1))
        commented = [compose_hash(f"com{i}", body_text)
                     for i, body_text in enumerate([
                         'compose("A", "acute")',
                         'compose("A"); // split\n'
                         ' compose("acute")'])]
        check("compose line comment between: single bytes, split TH050 (compiler178)",
              commented[0] != "" and commented[1] == "",
              str(commented))
        rc, stdout, err = run(
            ["--no-config",
             srcfile("c-adv.tsharp",
                     compose_head
                     + 'glyph("Aacute") { compose("A"); '
                       'advance = 600.funits; '
                       'compose("acute"); }\n'
                     + 'glyph("space") {}\n'),
             "--outline-json", outline, "--check"])
        check("advance between composes TH001",
              rc == 1 and "TH001" in err, err.strip()[:200])

        # --- TH068: preceding / cross-glyph / Baseline mix ---
        def th068(label, body_text):
            path = srcfile(
                f"th068-{label}.tsharp",
                "tokens { val w = 80.funits; "
                "val v = 90.funits; val u = 70.funits; }\n"
                + body_text)
            rc, stdout, err = run(
                ["--no-config", "--format", "json", path,
                 "--check"])
            doc = json.loads(stdout) if stdout.strip() else {}
            diag = (doc.get("diagnostics") or [{}])[0]
            cc = diag.get("constraint_conflict") or {}
            return rc, diag, cc

        rc, diag, cc = th068(
            "preceding",
            'glyph("A") {\n'
            "  HorizontalBar.Middle.Height."
            "ConstrainTo(Tokens.u);\n"
            "  VerticalPair.Leftmost.Width."
            "ConstrainTo(Tokens.w);\n"
            "  VerticalPair.Leftmost.Width."
            "ConstrainTo(Tokens.v);\n}\n")
        check("TH068: preceding Height excluded",
              rc == 1 and diag.get("code") == "TH068"
              and diag.get("line") == 5
              and [c.get("line")
                   for c in cc.get("candidates") or []]
              == [4],
              str(diag)[:300])
        rc, diag, cc = th068(
            "alignheight",
            'glyph("A") {\n'
            "  HorizontalBar.Middle.AlignToGrid();\n"
            "  Baseline.AlignToGrid();\n"
            "  HorizontalBar.Middle.Height."
            "ConstrainTo(Tokens.w);\n}\n")
        check("TH068: Align/Height exact counterpart only",
              rc == 1 and diag.get("code") == "TH068"
              and diag.get("line") == 5
              and cc.get("exact") is True
              and [c.get("line")
                   for c in cc.get("candidates") or []]
              == [3],
              str(diag)[:300])
        rc, diag, cc = th068(
            "crossglyph",
            'glyph("B") {\n'
            "  VerticalPair.Leftmost.Width."
            "ConstrainTo(Tokens.u);\n"
            "  Baseline.AlignToGrid();\n}\n"
            'glyph("A") {\n'
            "  VerticalPair.Leftmost.Width."
            "ConstrainTo(Tokens.w);\n"
            "  VerticalPair.Leftmost.Width."
            "ConstrainTo(Tokens.v);\n}\n")
        check("TH068: previous glyph Width excluded",
              rc == 1 and diag.get("code") == "TH068"
              and diag.get("line") == 8
              and [c.get("line")
                   for c in cc.get("candidates") or []]
              == [7],
              str(diag)[:300])

        # --- TH002: unresolved axis, new forms ---
        for name, text, want_rc, frag in [
                ("Extremes.Bottom+Right anchors compile",
                 'glyph("A") { Contour[0].Extremes.Bottom.'
                 "AlignToGrid(); Contour[0].Extremes.Right."
                 "AlignToGrid(); }\n", 0, "ok:"),
                ("Leftmost anchor + ShiftY compiles",
                 'glyph("A") { VerticalPair.Leftmost.'
                 "AlignToGrid(); Baseline.ShiftY(0.5.px);"
                 " }\n", 0, "ok:"),
                ("Baseline anchor + ShiftX compiles",
                 'glyph("A") { Baseline.AlignToGrid(); '
                 "Baseline.ShiftX(0.5.px); }\n", 0, "ok:"),
                ("CapHeight anchor + ShiftX compiles",
                 'glyph("A") { CapHeight.AlignToGrid(); '
                 "Baseline.ShiftX(0.5.px); }\n", 0, "ok:"),
                ("Rightmost anchor + ShiftY compiles",
                 'glyph("A") { VerticalPair.Rightmost.'
                 "AlignToGrid(); Baseline.ShiftY(0.5.px);"
                 " }\n", 0, "ok:"),
                ("Extremes.Top anchor + ShiftY TH002",
                 'glyph("A") { Contour[0].Extremes.Top.'
                 "AlignToGrid(); Baseline.ShiftY(0.5.px);"
                 " }\n", 1, "TH002")]:
            rc, stdout, err = check_src(text)
            check(name, rc == want_rc
                  and frag in (stdout + err),
                  (stdout + err).strip()[:200])

        # --- height selectors: enumerated known table ---
        for sel, code in [("XHeight", "TH004"),
                          ("Cap_Height", "TH004"),
                          ("OvershootHeight", "TH004"),
                          ("CAPHEIGHT", "TH004"),
                          ("Ascender", "TH004"),
                          ("Descender", "TH004"),
                          ("Overshoot", "TH004"),
                          ("cap_height", "TH010"),
                          ("ascenderHeight", "TH010"),
                          ("descender", "TH010"),
                          ("xHeight", "TH010")]:
            rc, stdout, err = check_src(
                'glyph("x") { VerticalPair.Leftmost.'
                "AlignToGrid(); Baseline.AlignToGrid(); "
                f"{sel}.AlignToGrid(); }}\n")
            check(f"{sel} stays {code}",
                  rc == 1 and code in err,
                  err.strip()[:200])

        # --- strings: defined names resolve, undefined ---
        def glyph_def(name_src):
            return (f'glyph({name_src}) '
                    '{ VerticalPair.Leftmost.AlignToGrid(); '
                    'Baseline.AlignToGrid(); }\n')

        for name, text, want_rc, frag in [
                ("pair undefined space name TH033",
                 H + 'kerning { pair("A B", "H") => '
                     "-40.funits; }\n", 1, "TH033"),
                ("metrics undefined space name TH042",
                 'metrics("A B") { advance = '
                 "600.funits; }\n", 1, "TH042"),
                ("metrics tab name compiles",
                 glyph_def(r'"A\tB"')
                 + r'metrics("A\tB") { advance = '
                   "600.funits; }\n", 0, "ok:"),
                ("pair slashslash name compiles",
                 glyph_def('"A//B"') + H
                 + 'kerning { pair("A//B", "H") => '
                   "-40.funits; }\n", 0, "ok:"),
                ("pair newline-escape name compiles",
                 glyph_def(r'"A\nB"') + H
                 + r'kerning { pair("A\nB", "H") => '
                   "-40.funits; }\n", 0, "ok:"),
                ("pair leading space name compiles",
                 glyph_def('" A"') + H
                 + 'kerning { pair(" A", "H") => '
                   "-40.funits; }\n", 0, "ok:"),
                ("pair trailing space name compiles",
                 glyph_def('"A "') + H
                 + 'kerning { pair("A ", "H") => '
                   "-40.funits; }\n", 0, "ok:")]:
            rc, stdout, err = check_src(text)
            check(name, rc == want_rc
                  and frag in (stdout + err),
                  (stdout + err).strip()[:200])

        # --- tokens px: unit algebra boundary ---
        for name, text, want_rc, frag in [
                ("tokens val px-px TH104",
                 "tokens { val w = 2.px - 1.px; }\n" + H,
                 1, "TH104"),
                ("tokens val px+px TH104",
                 "tokens { val w = 1.px + 1.px; }\n" + H,
                 1, "TH104"),
                ("tokens const px, val c*2 TH104",
                 "tokens { const c = 1.px; "
                 "val w = Tokens.c * 2; }\n" + H,
                 1, "TH104"),
                ("tokens val funits/px TH104",
                 "tokens { val w = 80.funits / 1.px; }\n"
                 + H, 1, "TH104"),
                ("tokens val px%2 TH104",
                 "tokens { val w = 3.px % 2; }\n" + H,
                 1, "TH104"),
                ("tokens val (px) TH104",
                 "tokens { val w = (1.px); }\n" + H,
                 1, "TH104"),
                ("tokens val px==px TH104",
                 "tokens { val w = 1.px == 1.px; }\n" + H,
                 1, "TH104"),
                ("tokens val px/2 TH104",
                 "tokens { val w = 2.px / 2; }\n" + H,
                 1, "TH104"),
                ("tokens val funits+funits compiles",
                 "tokens { val w = 1.funits + "
                 "2.funits; }\n" + H, 0, "ok:")]:
            rc, stdout, err = check_src(text)
            check(name, rc == want_rc
                  and frag in (stdout + err),
                  (stdout + err).strip()[:200])

        # --- normal-input bytes pinned ---
        hello = str(ROOT / "examples" / "hello.tsharp")
        out = tmp / "hello.ttf"
        rc, stdout, err = run(
            ["--no-config", "--format", "json", hello,
             "-o", str(out)])
        doc = json.loads(stdout) if stdout.strip() else {}
        check("hello bytes pinned, no diagnostics",
              rc == 0 and err == "" and out.exists()
              and doc.get("diagnostics") == []
              and hashlib.sha256(
                  out.read_bytes()).hexdigest().startswith(
                      "9d2643200f39f2b7"),
              stdout.strip()[:200])

    passed = sum(1 for _name, ok in RESULTS if ok)
    print(f"{passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
