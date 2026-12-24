#!/usr/bin/env python3
"""compiler126 residual C (CLI/Modify): huge config gid.

compiler125 left one residual: a [[modify.glyphs]] gid written
in hex/octal/binary can parse yet exceed Python's int-string
conversion limit.  Standalone it is inert and accepted, but in
Modify the range check's TH071 message (gid={gid!r}) raised
ValueError before the diagnostic existed -- internal error
exit 3 in text mode, and in JSON mode an uncaught traceback
(exit 1) when the summary's config_glyphs echo hit the same
limit in json.dumps.  The JSON summary also crashed that way
when an earlier diagnostic (corrupt input font TH070, source
diagnostic) was being reported.

The fix stays in the CLI layer: an unrenderable gid is echoed
in config_glyphs as the same "<int with N bits>" placeholder
cli_config uses in config error messages, and the ValueError
from formatting the Modify message is reported as the existing
TH071 out-of-range diagnostic (exit 1), exactly like an
ordinary out-of-range gid.  Mapping at report time, rather
than capping the gid in the config layer or pre-checking it
before compiling, keeps standalone acceptance, the TH071
diagnostic class, and diagnostic precedence (TH070/source
diagnostics and earlier glyph entries still come first).
Ordinary gids, summaries, and output bytes are unchanged.
Not a GA/freeze/completion declaration.
"""
from __future__ import annotations
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
DEJAVU = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
HELLO_TEXT = (ROOT / "examples" / "hello.tsharp").read_text()
HINT_H_TEXT = (ROOT / "examples" / "hint-H.tsharp").read_text()
RESULTS = []
HUGE_HEX = "0x" + "f" * 5000          # 20000 bits, unrenderable
PLACEHOLDER = "<int with 20000 bits>"
DETAIL = f"gid={PLACEHOLDER} が範囲外"


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def run(args, cwd=None):
    r = subprocess.run(CLI + args, capture_output=True, text=True,
                       cwd=cwd)
    return r.returncode, r.stdout, r.stderr


def json_doc(out):
    try:
        return json.loads(out)
    except Exception:
        return None


def main():
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        src = td / "hint.tsharp"
        src.write_text(HINT_H_TEXT)
        cfg = td / "c.toml"
        out = td / "out.ttf"

        def modify(extra=(), source=src):
            return run([str(source), "--config", str(cfg),
                        "--input-font", DEJAVU, "-o", str(out),
                        *extra], cwd=td)

        def check_text_th071(name, detail=DETAIL):
            rc, stdout, err = modify()
            check(name,
                  rc == 1 and stdout == ""
                  and f"error: TH071 GlyphMappingNotFound: {detail}"
                  in err
                  and "Traceback" not in err
                  and "internal error" not in err,
                  f"rc={rc} err={err.strip()[:120]!r}")

        def check_json_th071(name, extra=(), config_glyphs=None,
                             detail=DETAIL):
            rc, stdout, err = modify(("--format", "json", *extra))
            doc = json_doc(stdout) or {}
            diags = doc.get("diagnostics") or []
            check(name,
                  rc == 1 and err == "" and doc.get("ok") is False
                  and len(diags) == 1
                  and diags[0].get("code") == "TH071"
                  and diags[0].get("detail") == detail
                  and doc.get("config_glyphs") == config_glyphs,
                  f"rc={rc} diags={diags} "
                  f"config_glyphs={doc.get('config_glyphs')} "
                  f"err={err.strip()[:80]!r}")

        # --- the residual itself: text exit 3 / JSON traceback
        # before, existing TH071 exit 1 now.
        cfg.write_text(f"[[modify.glyphs]]\ngid = {HUGE_HEX}\n")
        check_text_th071("huge hex gid text TH071")
        check_json_th071("huge hex gid CLI json TH071",
                         config_glyphs=[{"gid": PLACEHOLDER}])
        rc, stdout, err = run(
            [str(src), "--config", str(cfg), "--input-font", DEJAVU,
             "--format", "json", "--check"], cwd=td)
        doc = json_doc(stdout) or {}
        check("huge hex gid json --check TH071",
              rc == 1 and err == ""
              and [d.get("code") for d in doc.get("diagnostics", [])]
              == ["TH071"]
              and doc.get("config_glyphs") == [{"gid": PLACEHOLDER}],
              f"rc={rc} err={err.strip()[:80]!r}")
        rc, stdout, err = modify(("--verbose",))
        check("huge hex gid --verbose still TH071, no traceback",
              rc == 1 and stdout == "" and DETAIL in err
              and "Traceback" not in err, f"rc={rc}")
        rc, stdout, err = run(
            [str(src), "--config", str(cfg), "--input-font", DEJAVU,
             "--list-references"], cwd=td)
        check("huge hex gid --list-references TH071",
              rc == 1 and stdout == "" and DETAIL in err
              and "Traceback" not in err, f"rc={rc}")

        # declared format = "json" shapes it without a CLI flag
        cfg.write_text('format = "json"\n[[modify.glyphs]]\n'
                       f"gid = {HUGE_HEX}\n")
        rc, stdout, err = modify()
        doc = json_doc(stdout) or {}
        check("huge hex gid declared-json TH071",
              rc == 1 and err == ""
              and [d.get("code") for d in doc.get("diagnostics", [])]
              == ["TH071"]
              and doc.get("config_glyphs") == [{"gid": PLACEHOLDER}],
              f"rc={rc} err={err.strip()[:80]!r}")

        # octal/binary spellings of an unrenderable gid
        cfg.write_text("[[modify.glyphs]]\ngid = 0b" + "1" * 20000
                       + "\n")
        check_text_th071("huge binary gid text TH071")
        cfg.write_text("[[modify.glyphs]]\ngid = 0o" + "7" * 6667
                       + "\n")
        check_text_th071("huge octal gid text TH071",
                         detail="gid=<int with 20001 bits> が範囲外")

        # combined entries: gid is checked first, same TH071
        for label, entry in [
                ("name+gid", f'name = "H"\ngid = {HUGE_HEX}\n'),
                ("unicode+gid", f"unicode = 72\ngid = {HUGE_HEX}\n")]:
            cfg.write_text("[[modify.glyphs]]\n" + entry)
            check_text_th071(f"huge gid combined {label} TH071")

        # later entry huge: earlier valid entry resolves first,
        # summary echoes it unchanged beside the placeholder
        cfg.write_text('[[modify.glyphs]]\nname = "H"\n'
                       f"[[modify.glyphs]]\ngid = {HUGE_HEX}\n")
        check_json_th071(
            "huge gid second entry json TH071",
            config_glyphs=[{"name": "H"}, {"gid": PLACEHOLDER}])

        # earlier ordinary out-of-range entry keeps precedence;
        # the huge entry only reaches the summary echo
        cfg.write_text("[[modify.glyphs]]\ngid = 99999\n"
                       f"[[modify.glyphs]]\ngid = {HUGE_HEX}\n")
        check_json_th071(
            "ordinary gid before huge keeps TH071 precedence",
            config_glyphs=[{"gid": 99999}, {"gid": PLACEHOLDER}],
            detail="gid=99999 が範囲外")

        # --- diagnostic precedence over the huge gid, JSON
        # summary included (was: traceback in json.dumps)
        cfg.write_text('format = "json"\n[[modify.glyphs]]\n'
                       f"gid = {HUGE_HEX}\n")
        corrupt = td / "corrupt.ttf"
        corrupt.write_bytes(b"not a font at all........")
        rc, stdout, err = run(
            [str(src), "--config", str(cfg), "--input-font",
             str(corrupt), "-o", str(out)], cwd=td)
        doc = json_doc(stdout) or {}
        check("corrupt input TH070 precedes huge gid (json)",
              rc == 1 and err == ""
              and [d.get("code") for d in doc.get("diagnostics", [])]
              == ["TH070"]
              and doc.get("config_glyphs") == [{"gid": PLACEHOLDER}],
              f"rc={rc} err={err.strip()[:80]!r}")
        bad = td / "bad.tsharp"
        bad.write_text('glyph("H") { Bogus(); }\n')
        rc, stdout, err = run(
            [str(bad), "--config", str(cfg), "--input-font", DEJAVU,
             "-o", str(out)], cwd=td)
        doc = json_doc(stdout) or {}
        check("source diagnostic precedes huge gid (json)",
              rc == 1 and err == ""
              and [d.get("code") for d in doc.get("diagnostics", [])]
              == ["TH057"]
              and doc.get("config_glyphs") == [{"gid": PLACEHOLDER}],
              f"rc={rc} err={err.strip()[:80]!r}")
        rc, stdout, err = run(
            [str(src), "--config", str(cfg), "--input-font",
             str(td / "missing.ttf"), "-o", str(out)], cwd=td)
        doc = json_doc(stdout) or {}
        check("missing input font stays usage exit 2 (json)",
              rc == 2 and err == "" and doc.get("ok") is False
              and "input font not found" in (doc.get("error") or ""),
              f"rc={rc} err={err.strip()[:80]!r}")

        # Modify entirely from config ([modify] input), no CLI
        # --input-font: same TH071 shape
        cfg.write_text('format = "json"\n[modify]\n'
                       f'input = "{DEJAVU}"\n'
                       f"[[modify.glyphs]]\ngid = {HUGE_HEX}\n")
        rc, stdout, err = run([str(src), "--config", str(cfg),
                               "-o", str(out)], cwd=td)
        doc = json_doc(stdout) or {}
        check("huge gid config-input modify json TH071",
              rc == 1 and err == "" and doc.get("profile") == "modify"
              and [d.get("code") for d in doc.get("diagnostics", [])]
              == ["TH071"]
              and doc.get("config_glyphs") == [{"gid": PLACEHOLDER}],
              f"rc={rc} err={err.strip()[:80]!r}")

        # --- unchanged neighbours
        # standalone: the inert entry is still accepted
        hello = td / "hello.tsharp"
        hello.write_text(HELLO_TEXT)
        cfg.write_text(f"[[modify.glyphs]]\ngid = {HUGE_HEX}\n")
        rc, stdout, err = run([str(hello), "--config", str(cfg),
                               "--check"], cwd=td)
        check("standalone acceptance kept: huge gid",
              rc == 0 and "check only" in stdout and err == "",
              f"rc={rc} err={err.strip()[:80]!r}")
        # renderable-but-huge gid: full decimal detail and int
        # echo, byte-for-byte as before (12000 bits < limit)
        cfg.write_text("[[modify.glyphs]]\ngid = 0x" + "f" * 3000
                       + "\n")
        rc, stdout, err = modify(("--format", "json"))
        doc = json_doc(stdout) or {}
        diags = doc.get("diagnostics") or []
        check("renderable huge gid unchanged TH071 + int echo",
              rc == 1 and err == "" and len(diags) == 1
              and diags[0].get("code") == "TH071"
              and diags[0].get("detail")
              == f"gid={(1 << 12000) - 1} が範囲外"
              and doc.get("config_glyphs")
              == [{"gid": (1 << 12000) - 1}],
              f"rc={rc} err={err.strip()[:80]!r}")
        # ordinary out-of-range gid: exact existing shape
        cfg.write_text("[[modify.glyphs]]\ngid = 99999\n")
        check_json_th071("ordinary gid 99999 unchanged",
                         config_glyphs=[{"gid": 99999}],
                         detail="gid=99999 が範囲外")
        # huge selector_band in Modify: still accepted
        cfg.write_text(f"[modify]\nselector_band = {HUGE_HEX}\n")
        rc, stdout, err = modify(("--format", "json"))
        doc = json_doc(stdout) or {}
        check("huge selector_band modify acceptance kept",
              rc == 0 and err == "" and doc.get("ok") is True,
              f"rc={rc} err={err.strip()[:80]!r}")
        # normal Modify success: summary echo unchanged
        cfg.write_text('[[modify.glyphs]]\nname = "H"\n'
                       "unicode = 72\n")
        rc, stdout, err = modify(("--format", "json"))
        doc = json_doc(stdout) or {}
        check("normal modify success + config_glyphs echo",
              rc == 0 and err == "" and doc.get("ok") is True
              and doc.get("config_glyphs")
              == [{"unicode": 72, "name": "H"}]
              and doc.get("target_gids") == [43],
              f"rc={rc} err={err.strip()[:80]!r}")
        # normal standalone bytes unchanged
        out1 = td / "a.ttf"
        rc, stdout, err = run([str(hello), "--no-config", "-o",
                               str(out1)], cwd=td)
        check("normal standalone byte-identical",
              rc == 0 and err == ""
              and hashlib.sha256(out1.read_bytes()).hexdigest()
              == "9d2643200f39f2b7356ff70b84173395e4befa2e69bff87"
                 "dfb8edf9a2f4a2004")

    failed = [n for n, ok in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)}/{len(RESULTS)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
