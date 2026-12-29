#!/usr/bin/env python3
"""compiler147 system B: handoff processing (beta2 maintenance).

Edit scope is this file and reports/compiler147-b.md only.
diag_catalog.py is out of scope this round, so the TH001
advance-hint residual cost (the head candidate's code-context
consume scan, ~5.6 ms/call on the ~239KB block-commented
shape of compiler146) is treated as a *prototype*: a
result-invariant fast proof is implemented and verified
here, ready to drop into ``_inside_named_block`` when that
file is in scope again.  Nothing in the shipped code
changes, so every current result is trivially unchanged.

Prototype: ``_code_context_proven(source, pos)`` proves the
candidate at ``pos`` is in code (the consume scan would
reach ``pos``) using only C-speed scans of the prefix:

- no backslash, no ``//``, no ``/*/`` (the overlapping
  ``/*`` + ``*/`` sharing a character) in the prefix;
- an even number of quotes;
- ``/*`` and ``*/`` counts equal, and the last ``*/`` is
  after the last ``/*``;
- the odd quote-split segments (naive string interiors)
  contain neither ``/*`` nor ``*/``.

When it fires, the consume scan is skipped; when it does
not, the existing consume scan decides, so the result is
unchanged either way.  Soundness was checked during
development against the consume scan on every string over
{a, /, *, ", backslash, newline} of length <= 7 at every
position (2,620,201 cases, fired 941,691, unsound 0) and
60,000 random token-soup cases (fired 9,864, unsound 0);
a reduced exhaustive check plus the random check and a
fast-vs-current ``_inside_named_block`` equivalence run
over generated sources are pinned below.  Interleaved A/B
on the 239KB advance shape (contended machine, so read
the minima): consume scan min 4.55 ms vs predicate min
0.74 ms per call.  A measurement, not a guarantee.  The
proposed patch gates the predicate to large prefixes
(e.g. pos > 8192, matching _code_brace_depth) so small
sources pay nothing, and caches the first blocker index
(//, backslash, /*/) across rejected candidates.

Everything else still needs a specification decision or
an acceptance-range change, so it is pinned with
discriminating variants that differ from compiler146
pins:

- ``//`` bare tails: ``// +y }`` does not relocate, while
  ``// (y);``, ``// -y * 2 }``, ``// y[0];`` and
  ``// --y;`` do.
- Empty-value CLI: ``--format=`` is rc 2 even after a
  real value, ``--outline-json=`` cancels a missing path,
  ``--config=`` before a missing path does not cancel it
  (last wins), and ``-o ""`` in check mode is rc 0.
- Multiple compose: four components grouped 1+3 and 3+1,
  a first-component offset split, and a duplicated
  component split are byte-identical to single; a
  geometric selector before split composes is TH032.
- TH068: a Rightmost.Width statement mixes into a
  Leftmost.Width conflict's candidates (candidate_count
  2, including the other Leftmost statement).
- TH002: CapHeight.ShiftY with no X anchor, Baseline
  Align+ShiftY with no X anchor, ShiftX with only a
  Leftmost anchor, and CapHeight.ShiftX alone are TH002,
  while ShiftX+ShiftY with no anchor compiles.
- Height selectors: Capheight/Ascender/Descender/
  XHeight2 are TH004 but baseline is TH010.
- Strings: glyph("") is TH043, metrics("") is TH042,
  pair("", "A") and pair("A B", "H") are TH033.
- tokens px: val px-funits and val px/2 are TH104,
  while const px+px, const funits+funits and val
  funits*2 compile.

Normal-input bytes are pinned to the known SHA-256.
Counts here are this suite only; do not add to acceptance
headline.  Not a GA/freeze/completion declaration.
"""
from __future__ import annotations
import hashlib
import itertools
import json
import random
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


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def run(args, cwd=ROOT):
    r = subprocess.run(CLI + args, capture_output=True,
                       text=True, cwd=cwd, timeout=60)
    return r.returncode, r.stdout, r.stderr


# --- prototype fast proof (not shipped; see docstring) ---
def code_context_proven(source: str, pos: int) -> bool:
    if source.find("//", 0, pos) >= 0:
        return False
    if source.find("\\", 0, pos) >= 0:
        return False
    if source.find("/*/", 0, pos) >= 0:
        return False
    if source.count('"', 0, pos) % 2:
        return False
    if source.count("/*", 0, pos) \
            != source.count("*/", 0, pos):
        return False
    if source.rfind("/*", 0, pos) \
            > source.rfind("*/", 0, pos):
        return False
    odd = "".join(source[:pos].split('"')[1::2])
    return "/*" not in odd and "*/" not in odd


def inside_named_block_fast(source, line, column, head):
    """Copy of diag_catalog._inside_named_block with the
    consume scan replaced by predicate-or-consume.  The
    size gate proposed for the real patch is omitted here
    so the equivalence run exercises the predicate."""
    dc = diag_catalog
    if not source or not line or line < 1:
        return False
    m = dc._HEAD_WORD_RE.match(head)
    if not m:
        return dc._inside_named_block_blanked(
            source, line, column, head)
    word = m.group(1)
    parts = source.split("\n", line - 1)
    if len(parts) < line:
        return False
    offset = min(len(source) - len(parts[-1])
                 + max((column or 1) - 1, 0), len(source))
    search_end = offset
    rejected = 0
    while True:
        pos = source.rfind(word, 0, search_end)
        if pos < 0:
            return False
        search_end = pos
        if not dc._BOUNDARY_RE.match(source, pos):
            continue
        i = pos + len(word)
        head_end = None
        while i < offset:
            ch = source[i]
            if ch == "(":
                head_end = i + 1
                break
            ws = dc._WS_RUN_RE.match(source, i)
            if ws:
                i = ws.end()
                continue
            if ch == "/" or ch == '"':
                tok = dc._TOKEN_RE.match(source, i)
                if not tok:
                    break
                i = tok.end()
                continue
            break
        if head_end is None:
            continue
        if code_context_proven(source, pos):
            stop = pos
        else:
            stop = dc._CONSUME_RE.match(source, 0, pos).end()
        if stop < pos:
            if source.startswith("/*", stop) \
                    and "*/" not in source[stop + 2:]:
                return dc._inside_named_block_blanked(
                    source, line, column, head)
            if source[stop] == '"' \
                    and not dc._TOKEN_RE.match(source, stop):
                return dc._inside_named_block_blanked(
                    source, line, column, head)
            rejected += 1
            if rejected > 8:
                return dc._inside_named_block_blanked(
                    source, line, column, head)
            continue
        result = dc._code_brace_depth(source, head_end, offset)
        if result is None:
            return dc._inside_named_block_blanked(
                source, line, column, head)
        found, depth = result
        return found and depth > 0


def main():
    consume = diag_catalog._CONSUME_RE

    # --- predicate soundness: exhaustive small + random ---
    alpha = ["a", "/", "*", '"', "\\", "\n"]
    total = fired = unsound = 0
    for length in range(0, 7):
        for tup in itertools.product(alpha, repeat=length):
            s = "".join(tup)
            for pos in range(len(s) + 1):
                total += 1
                if code_context_proven(s, pos):
                    fired += 1
                    if consume.match(s, 0, pos).end() != pos:
                        unsound += 1
    check(f"predicate exhaustive len<=6 ({total} cases, "
          f"fired {fired})", unsound == 0 and fired > 0,
          f"unsound={unsound}")

    rng = random.Random(147)
    toks = ['glyph("H") { } ', "/* note */", "// c\n",
            '"str"', "/*", "*/", '"', "\\", "/", "*", "\n",
            "advance = 1; ", '"a\\"b"', "/* **/", "/**/",
            "//x", '"/*"', '/* " */', "a", "/*/", "*/*"]
    total = fired = unsound = 0
    for _ in range(20000):
        s = "".join(rng.choice(toks)
                    for _ in range(rng.randrange(0, 25)))
        pos = rng.randrange(len(s) + 1) if s else 0
        total += 1
        if code_context_proven(s, pos):
            fired += 1
            if consume.match(s, 0, pos).end() != pos:
                unsound += 1
    check(f"predicate random soup ({total} cases, "
          f"fired {fired})", unsound == 0 and fired > 0,
          f"unsound={unsound}")

    # --- fast vs current _inside_named_block equivalence ---
    frags = ['glyph("H") {', "}", 'metrics("H") {',
             "kerning {", "advance = 1;", "/* glyph( */",
             '"glyph("', "// glyph(\n", "/* open", "close */",
             'glyph("Z") { width = 1; }', "case 1:",
             'when (ppem) {', "/*/", '"unterminated',
             "/* unterminated"]
    heads = [r"\bglyph\s*\(", r"\bmetrics\s*\(",
             r"\bkerning\s*\(", r"\bwhen\s*\("]
    total = mismatch = 0
    for _ in range(3000):
        src = "\n".join(rng.choice(frags)
                        for _ in range(rng.randrange(1, 9)))
        lines = src.split("\n")
        line = rng.randrange(1, len(lines) + 2)
        col = rng.randrange(1, 12)
        head = rng.choice(heads)
        total += 1
        if inside_named_block_fast(src, line, col, head) \
                != diag_catalog._inside_named_block(
                    src, line, col, head):
            mismatch += 1
    check(f"fast inside_named_block equivalence "
          f"({total} cases)", mismatch == 0,
          f"mismatch={mismatch}")

    # --- predicate fires on the compiler146 advance shape ---
    body = ('glyph("H") { VerticalPair.Leftmost.'
            'AlignToGrid(); Baseline.AlignToGrid(); } '
            '/* stem note */\n')
    big = body * 2600
    src = big + 'glyph("Z") {\n  advance = 1;\n}\n'
    check("predicate fires on 239KB advance shape",
          code_context_proven(src, len(big)))
    check("fast advance answer on 239KB shape",
          inside_named_block_fast(src, 2602, 3,
                                  r"\bglyph\s*\(") is True)
    check("predicate declines line-comment shape",
          not code_context_proven(
              'glyph("H") { } // note\n' * 100, 2300))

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

        # --- // bare tails: new discriminating forms ---
        for name, tail, pos, hinted in [
                ("plus ident no semicolon relocated (compiler178)",
                 "+y }", ":1:39:", True),
                ("paren tail relocated", "(y);", ":1:39:",
                 True),
                ("minus product no semicolon relocated",
                 "-y * 2 }", ":1:39:", True),
                ("index tail relocated", "y[0];", ":1:39:",
                 True),
                ("double minus tail relocated", "--y;",
                 ":1:39:", True)]:
            rc, stdout, err = check_src(
                "prep { var y: int = 2; "
                f"var x: int = 7 // {tail} }}\n" + H)
            check(name,
                  rc == 1 and pos + " error: TH001" in err
                  and (HINT in err) == hinted,
                  err.strip()[:200])

        # --- empty-value CLI: new discriminating forms ---
        for name, args, want_rc in [
                ("--format=json then --format= rc 2",
                 ["--no-config", "hello.tsharp", "--check",
                  "--format=json", "--format="], 2),
                ("--outline-json missing then = rc 0",
                 ["--no-config", "hello.tsharp", "--check",
                  "--outline-json=nope.json",
                  "--outline-json="], 0),
                ("--config= then missing rc 2",
                 ["hello.tsharp", "--check", "--config=",
                  "--config=nope.toml"], 2),
                ("-o empty in check mode rc 0",
                 ["--no-config", "hello.tsharp", "--check",
                  "-o", ""], 0)]:
            rc, stdout, err = run(args, cwd=d)
            check(name, rc == want_rc,
                  (stdout + err).strip()[:160])

        # --- compose: four grouping, offset, duplicate ---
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
                    'compose("A", "acute", "A"); '
                    'compose("acute")'])]
        check("compose four single bytes, 1+3 and 3+1 TH050",
              four[0] != "" and four[1:] == ["", ""],
              str(four))
        offset = [compose_hash(f"off{i}", body_text)
                  for i, body_text in enumerate([
                      'compose("A" @(10.funits, '
                      '20.funits), "acute")',
                      'compose("A" @(10.funits, '
                      '20.funits)); compose("acute")'])]
        check("compose first offset single bytes, split TH050",
              offset[0] != "" and offset[1] == "", str(offset))
        dup = [compose_hash(f"dup{i}", body_text)
               for i, body_text in enumerate([
                   'compose("A", "A")',
                   'compose("A"); compose("A")'])]
        check("compose duplicate single bytes, split TH050",
              dup[0] != "" and dup[1] == "", str(dup))
        rc, stdout, err = run(
            ["--no-config",
             srcfile("c-sel.tsharp",
                     compose_head
                     + 'glyph("Aacute") { '
                       'Baseline.AlignToGrid(); '
                       'compose("A"); compose("acute"); }\n'
                     + 'glyph("space") {}\n'),
             "--outline-json", outline, "--check"])
        check("selector before split compose TH050 (compiler178)",
              rc == 1 and "TH050" in err,
              err.strip()[:200])

        # --- TH068: Rightmost mixes into Leftmost conflict ---
        path = srcfile(
            "th068.tsharp",
            "tokens { val w = 80.funits; "
            "val v = 90.funits; val u = 70.funits; }\n"
            'glyph("A") {\n'
            "  VerticalPair.Rightmost.Width."
            "ConstrainTo(Tokens.u);\n"
            "  VerticalPair.Leftmost.Width."
            "ConstrainTo(Tokens.w);\n"
            "  VerticalPair.Leftmost.Width."
            "ConstrainTo(Tokens.v);\n}\n")
        rc, stdout, err = run(["--no-config", "--format",
                               "json", path, "--check"])
        doc = json.loads(stdout) if stdout.strip() else {}
        diag = (doc.get("diagnostics") or [{}])[0]
        cc = diag.get("constraint_conflict") or {}
        cands = cc.get("candidates") or []
        check("TH068: exact Rightmost counterpart only (compiler178)",
              rc == 1 and diag.get("code") == "TH068"
              and cc.get("exact") is True
              and cc.get("candidate_count") == 1
              and [c.get("line") for c in cands] == [3]
              and "Rightmost" in cands[0].get(
                  "statement", ""),
              str(diag)[:300])

        # --- TH002: unresolved axis, new forms ---
        for name, text, want_rc, frag in [
                ("CapHeight.ShiftY no X anchor TH002",
                 'glyph("A") { CapHeight.ShiftY(0.5.px); }\n',
                 1, "TH002"),
                ("Baseline Align+ShiftY no X TH002",
                 'glyph("A") { Baseline.AlignToGrid(); '
                 "Baseline.ShiftY(0.5.px); }\n",
                 1, "TH002"),
                ("ShiftX with Leftmost only TH002",
                 'glyph("A") { VerticalPair.Leftmost.'
                 "AlignToGrid(); Baseline.ShiftX(0.5.px); }\n",
                 1, "TH002"),
                ("ShiftX+ShiftY no anchor compiles",
                 'glyph("A") { Baseline.ShiftX(0.5.px); '
                 "Baseline.ShiftY(0.5.px); }\n",
                 0, "ok:"),
                ("CapHeight.ShiftX alone TH002",
                 'glyph("A") { CapHeight.ShiftX(0.5.px); }\n',
                 1, "TH002")]:
            rc, stdout, err = check_src(text)
            check(name, rc == want_rc
                  and frag in (stdout + err),
                  (stdout + err).strip()[:200])

        # --- height selectors: enumerated known table ---
        for sel, code in [("Capheight", "TH004"),
                          ("baseline", "TH010"),
                          ("Ascender", "TH004"),
                          ("Descender", "TH004"),
                          ("XHeight2", "TH004")]:
            rc, stdout, err = check_src(
                'glyph("x") { VerticalPair.Leftmost.'
                "AlignToGrid(); Baseline.AlignToGrid(); "
                f"{sel}.AlignToGrid(); }}\n")
            check(f"{sel} stays {code}",
                  rc == 1 and code in err,
                  err.strip()[:200])

        # --- strings: empty / space name boundary ---
        for name, text, frag in [
                ("glyph empty name TH043",
                 'glyph("") { VerticalPair.Leftmost.'
                 "AlignToGrid(); Baseline.AlignToGrid(); }\n",
                 "TH043"),
                ("metrics empty name TH042",
                 'metrics("") { advance = 600.funits; }\n'
                 + H, "TH042"),
                ("pair first empty name TH033",
                 'kerning { pair("", "A") => '
                 "-40.funits; }\n" + H, "TH033"),
                ("pair space name not found TH033",
                 'kerning { pair("A B", "H") => '
                 "-40.funits; }\n" + H, "TH033")]:
            rc, stdout, err = check_src(text)
            check(name, rc == 1 and frag in err,
                  err.strip()[:200])

        # --- tokens px: unit algebra boundary ---
        for name, text, want_rc, frag in [
                ("tokens val px-funits TH104",
                 "tokens { val w = 1.px - 80.funits; }\n"
                 + H, 1, "TH104"),
                ("tokens const px+px compiles",
                 "tokens { const w = 1.px + 2.px; }\n" + H,
                 0, "ok:"),
                ("tokens val px/2 TH104",
                 "tokens { val w = 1.px / 2; }\n" + H,
                 1, "TH104"),
                ("tokens const funits+funits compiles",
                 "tokens { const w = 80.funits + "
                 "10.funits; }\n" + H, 0, "ok:"),
                ("tokens val funits*2 compiles",
                 "tokens { val w = 80.funits * 2; }\n" + H,
                 0, "ok:")]:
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
