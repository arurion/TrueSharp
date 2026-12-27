#!/usr/bin/env python3
"""compiler136 system B: handoff processing (beta2 maintenance).

The compiler135 handoffs this pins (no diagnostic code,
semantics, exit-code, or generated-byte change anywhere):

- ignored_glyphs / missing_glyphs correspondence: an ignored
  outline item and a missing declared glyph that are mutual
  unique best matches (case/separator-only difference, or
  similar spelling) are paired as a rename suggestion, in
  text (a further note line) and JSON
  (outline.glyph_name_suggestions, present only when a pair
  is suggested).  Ties, unrelated names, and names differing
  only in digits suggest nothing.  Nothing is renamed.
- TH068 exact counterpart naming still needs the checker's
  constraint records (core work); the compiler135 candidate
  note remains a labelled candidate list, not an assertion.
- Multiple compose statements still await the core TH050
  fix; current acceptance is pinned, no CLI shim is added.
- TH002 reclassification, height selectors, and string /
  character literals remain specification decisions, not
  made here; current classification is pinned.

Normal-input bytes are pinned to the pre-change SHA-256.
Counts here are this suite only; do not add to acceptance
headline.  Not a GA/freeze/completion declaration.
"""
from __future__ import annotations
import hashlib
import importlib.util
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
DEJAVU = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def run(args):
    r = subprocess.run(CLI + args, capture_output=True, text=True,
                       cwd=ROOT)
    return r.returncode, r.stdout, r.stderr


def load_cli_module():
    spec = importlib.util.spec_from_file_location(
        "truesharp_cli_136", ROOT / "truesharp.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    standalone = str(ROOT / "examples" / "standalone-H.tsharp")
    outline_h = json.loads(
        (ROOT / "examples" / "outline-H.json").read_text(
            encoding="utf-8"))

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def src(name, text):
            p = tmp / name
            p.write_text(text, encoding="utf-8")
            return str(p)

        def outline(name, glyphs):
            doc = json.loads(json.dumps(outline_h))
            doc["glyphs"] = glyphs
            p = tmp / name
            p.write_text(json.dumps(doc), encoding="utf-8")
            return str(p)

        h_item = outline_h["glyphs"]["H"]
        blank = {"contours": []}

        # --- spcae -> space: text and JSON suggestion ---
        typo = outline("typo.json",
                       {"H": h_item, "spcae": blank})
        rc, stdout, err = run(
            ["--no-config", standalone, "--outline-json", typo,
             "--check"])
        check("text rename suggestion on TH071, exit 1",
              rc == 1 and "TH071" in err
              and "ignored outline item(s) for undeclared "
                  "glyph(s): spcae" in err
              and "declared glyph(s) with no outline item: "
                  "space" in err
              and "note: possible rename(s): "
                  "'spcae' -> 'space'" in err
              and "suggestion only, nothing was renamed" in err,
              err.strip()[-360:])
        rc, stdout, err = run(
            ["--no-config", "--format", "json", standalone,
             "--outline-json", typo, "--check"])
        doc = json.loads(stdout) if stdout.strip() else {}
        outline_doc = doc.get("outline") or {}
        check("JSON glyph_name_suggestions pairs spcae/space",
              rc == 1
              and (doc.get("diagnostics") or [{}])[0].get(
                  "code") == "TH071"
              and outline_doc.get("ignored_glyphs") == ["spcae"]
              and outline_doc.get("missing_glyphs") == ["space"]
              and outline_doc.get("glyph_name_suggestions") == [
                  {"ignored_glyph": "spcae",
                   "missing_glyph": "space",
                   "match": "similar-spelling"}],
              str(outline_doc)[:280])
        rc, stdout, err = run(
            ["--no-config", "-q", standalone,
             "--outline-json", typo, "--check"])
        check("error suggestion note survives --quiet",
              rc == 1 and "'spcae' -> 'space'" in err,
              err.strip()[-240:])

        # --- case-only difference is its own match kind ---
        case = outline("case.json",
                       {"H": h_item, "Space": blank})
        rc, stdout, err = run(
            ["--no-config", "--format", "json", standalone,
             "--outline-json", case, "--check"])
        doc = json.loads(stdout) if stdout.strip() else {}
        check("Space -> space is case-or-separator-only",
              rc == 1
              and (doc.get("outline") or {}).get(
                  "glyph_name_suggestions") == [
                  {"ignored_glyph": "Space",
                   "missing_glyph": "space",
                   "match": "case-or-separator-only"}],
              str(doc.get("outline"))[:280])

        # --- no suggestion: unrelated, digit-only, tied ---
        unrelated = outline("unrelated.json",
                            {"H": h_item, "foo": blank})
        rc, stdout, err = run(
            ["--no-config", "--format", "json", standalone,
             "--outline-json", unrelated, "--check"])
        doc = json.loads(stdout) if stdout.strip() else {}
        check("unrelated ignored/missing suggest nothing",
              rc == 1
              and "glyph_name_suggestions" not in
                  (doc.get("outline") or {}),
              str(doc.get("outline"))[:240])
        rc, stdout, err = run(
            ["--no-config", standalone, "--outline-json",
             unrelated, "--check"])
        check("unrelated text gains no rename line",
              rc == 1 and "possible rename" not in err,
              err.strip()[-240:])
        uni_src = src("uni.tsharp", 'glyph("uni0042") {}\n')
        uni = outline("uni.json", {"uni0041": blank})
        rc, stdout, err = run(
            ["--no-config", "--format", "json", uni_src,
             "--outline-json", uni, "--check"])
        doc = json.loads(stdout) if stdout.strip() else {}
        check("digit-only difference uni0041/uni0042 unsuggested",
              rc == 1
              and (doc.get("outline") or {}).get(
                  "ignored_glyphs") == ["uni0041"]
              and (doc.get("outline") or {}).get(
                  "missing_glyphs") == ["uni0042"]
              and "glyph_name_suggestions" not in
                  (doc.get("outline") or {}),
              str(doc.get("outline"))[:240])
        tied = outline("tied.json",
                       {"H": h_item, "spac": blank,
                        "pace": blank})
        rc, stdout, err = run(
            ["--no-config", "--format", "json", standalone,
             "--outline-json", tied, "--check"])
        doc = json.loads(stdout) if stdout.strip() else {}
        check("tied extras spac/pace for space suggest neither",
              rc == 1
              and "glyph_name_suggestions" not in
                  (doc.get("outline") or {}),
              str(doc.get("outline"))[:240])

        # --- several pairs at once ---
        multi_src = src(
            "multi.tsharp",
            'glyph("H") { VerticalPair.Leftmost.AlignToGrid();'
            " Baseline.AlignToGrid(); }\n"
            'glyph("space") {}\nglyph("period") {}\n')
        multi = outline("multi.json",
                        {"H": h_item, "spcae": blank,
                         "peroid": blank})
        rc, stdout, err = run(
            ["--no-config", "--format", "json", multi_src,
             "--outline-json", multi, "--check"])
        doc = json.loads(stdout) if stdout.strip() else {}
        suggestions = (doc.get("outline") or {}).get(
            "glyph_name_suggestions") or []
        check("two pairs suggested in ignored order",
              rc == 1 and suggestions == [
                  {"ignored_glyph": "peroid",
                   "missing_glyph": "period",
                   "match": "similar-spelling"},
                  {"ignored_glyph": "spcae",
                   "missing_glyph": "space",
                   "match": "similar-spelling"}],
              str(suggestions)[:280])
        rc, stdout, err = run(
            ["--no-config", multi_src, "--outline-json", multi,
             "--check"])
        check("text lists both rename pairs",
              rc == 1
              and "'peroid' -> 'period'" in err
              and "'spcae' -> 'space'" in err,
              err.strip()[-300:])

        # --- one-sided lists: success / missing-only unchanged ---
        extra = outline(
            "extra.json",
            {"H": h_item, "space": blank, "spcae": blank})
        out = tmp / "extra.ttf"
        rc, stdout, err = run(
            ["--no-config", "--format", "json", standalone,
             "--outline-json", extra, "-o", str(out)])
        doc = json.loads(stdout) if stdout.strip() else {}
        check("ignored-only success: no suggestion, bytes pinned",
              rc == 0 and err == ""
              and (doc.get("outline") or {}).get(
                  "ignored_glyphs") == ["spcae"]
              and "glyph_name_suggestions" not in
                  (doc.get("outline") or {})
              and out.exists()
              and hashlib.sha256(
                  out.read_bytes()).hexdigest().startswith(
                      "ef754e1d799e2955"),
              str(doc.get("outline"))[:240])
        missing_only = outline("missing.json", {"H": h_item})
        rc, stdout, err = run(
            ["--no-config", standalone, "--outline-json",
             missing_only, "--check"])
        check("missing-only TH071 gains no rename line",
              rc == 1 and "TH071" in err
              and "possible rename" not in err,
              err.strip()[-240:])

        # --- helper-level caps and ambiguity (display only) ---
        cli = load_cli_module()
        pairs = cli._glyph_name_suggestions(
            ["spac"], ["space", "spacy"])
        check("one extra tied between two missing unsuggested",
              pairs == [], str(pairs))
        many_ignored = [f"extra{i}" for i in range(200)] + \
            ["Space", "spcae"]
        many_missing = [f"miss{i}" for i in range(200)] + \
            ["space"]
        pairs = cli._glyph_name_suggestions(
            many_ignored, many_missing)
        check("large lists keep case-only pair, skip spelling",
              pairs == [{"ignored_glyph": "Space",
                         "missing_glyph": "space",
                         "match": "case-or-separator-only"}],
              str(pairs)[:200])
        summary = {"outline": {
            "ignored_glyphs": [f"a{i}" for i in range(12)],
            "missing_glyphs": [f"b{i}" for i in range(12)],
            "glyph_name_suggestions": [
                {"ignored_glyph": f"a{i}",
                 "missing_glyph": f"b{i}",
                 "match": "similar-spelling"}
                for i in range(12)]}}
        lines = cli._outline_note_lines(summary)
        check("text rename pairs capped at ten with remainder",
              any("and 2 more" in line
                  and "outline.glyph_name_suggestions" in line
                  for line in lines),
              " | ".join(lines)[:300])

        # --- specification decisions not made: current pins ---
        shiftx = src("shiftx.tsharp",
                     'glyph("A") {\n'
                     "  VerticalPair.Leftmost.AlignToGrid();\n"
                     "  Baseline.ShiftX(0.5.px);\n"
                     "}\n")
        rc, stdout, err = run(["--no-config", shiftx, "--check"])
        check("Baseline.ShiftX alone stays TH002",
              rc == 1 and "TH002" in err, err.strip()[:200])
        xheight = src("xheight.tsharp",
                      'glyph("x") {\n'
                      "  VerticalPair.Leftmost.AlignToGrid();\n"
                      "  XHeight.AlignToGrid();\n"
                      "}\n")
        rc, stdout, err = run(["--no-config", xheight, "--check"])
        check("XHeight selector stays TH004 (not added)",
              rc == 1 and "TH004" in err, err.strip()[:200])
        char = src("char.tsharp",
                   'glyph("A") {\n'
                   "  VerticalPair.Leftmost.AlignToGrid();\n"
                   "  HorizontalBar.Middle.AlignToGrid();\n"
                   "  compute { val c = '+'; }\n"
                   "}\n")
        rc, stdout, err = run(["--no-config", char, "--check"])
        check("character literal stays TH001 with code hint",
              rc == 1 and "TH001" in err and "43" in err,
              err.strip()[:240])

        # --- TH068 candidate note stays a candidate list ---
        th068 = src("th068.tsharp",
                    "tokens { val w = 80.funits; }\n"
                    'glyph("A") {\n'
                    "  VerticalPair.Leftmost.Width."
                    "ConstrainTo(Tokens.w);\n"
                    "  VerticalPair.Leftmost.Inner."
                    "AlignToGrid();\n"
                    "}\n")
        rc, stdout, err = run(["--no-config", th068, "--check"])
        check("TH068 note remains candidate, not assertion",
              rc == 1 and "TH068" in err
              and "競合し得る候補" in err
              and "断定ではありません" in err,
              err.strip()[-300:])

        # --- multiple compose: current acceptance pinned ---
        compose_head = (
            'glyph("A") { Contour[0].Extremes.Left.'
            "AlignToGrid(); Contour[0].Extremes.Bottom."
            "AlignToGrid(); Contour[1].Extremes.Left."
            "AlignToGrid(); Contour[1].Extremes.Bottom."
            "AlignToGrid(); }\n"
            'glyph("acute") { Contour[0].Extremes.Left.'
            "AlignToGrid(); Contour[0].Extremes.Bottom."
            "AlignToGrid(); }\n")
        split = src("compose-split.tsharp", compose_head +
                    'glyph("Aacute") { compose("A"); '
                    'compose("acute" @(400.funits, '
                    "1550.funits)); }\n"
                    'glyph("space") {}\n')
        out = tmp / "compose-split.ttf"
        rc, stdout, err = run(
            ["--no-config", split, "--outline-json",
             str(ROOT / "examples" / "outline-compose.json"),
             "-o", str(out)])
        check("split compose still accepted, bytes pinned",
              rc == 0 and err == "" and out.exists()
              and hashlib.sha256(
                  out.read_bytes()).hexdigest().startswith(
                      "f42ba1e79a56674b"),
              (stdout + err).strip()[:200])

        # --- normal-input bytes pinned ---
        hello = str(ROOT / "examples" / "hello.tsharp")
        out = tmp / "hello.ttf"
        rc, stdout, err = run(
            ["--no-config", "--format", "json", hello,
             "-o", str(out)])
        doc = json.loads(stdout) if stdout.strip() else {}
        check("hello bytes pinned, no outline/suggestion fields",
              rc == 0 and err == "" and out.exists()
              and "outline" not in doc
              and "warnings" not in doc
              and hashlib.sha256(
                  out.read_bytes()).hexdigest().startswith(
                      "9d2643200f39f2b7"),
              stdout.strip()[:200])
        if DEJAVU.is_file():
            out = tmp / "hint-h.ttf"
            rc, stdout, err = run(
                ["--no-config",
                 str(ROOT / "examples" / "hint-H.tsharp"),
                 "--input-font", str(DEJAVU), "-o", str(out)])
            check("hint-H Modify bytes pinned, no warning",
                  rc == 0 and err == "" and out.exists()
                  and hashlib.sha256(
                      out.read_bytes()).hexdigest().startswith(
                          "a44655de8212ebc8"),
                  (stdout + err).strip()[:200])

    passed = sum(1 for _name, ok in RESULTS if ok)
    print(f"{passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
