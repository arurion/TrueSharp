#!/usr/bin/env python3
"""CLI (truesharp.py) tests: exit codes, diagnostics, standalone/modify,
real-font practical verification. FAIL is explicit, exit non-zero.
Counts here are this suite only; do not add to acceptance headline.
Not a GA/freeze/completion declaration."""
from __future__ import annotations
import json, struct, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
DEJAVU = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
NOTO = Path("/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf")
LIBERATION = Path("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf")
RESULTS = []

def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")

def run(args, stdin=None):
    r = subprocess.run(CLI + args, input=stdin, capture_output=True, text=True)
    return r.returncode, r.stdout, r.stderr

def checksum_ok(path):
    data = Path(path).read_bytes()
    data += b"\0" * ((4 - len(data) % 4) % 4)
    total = 0
    for i in range(0, len(data), 4):
        total = (total + struct.unpack(">I", data[i:i+4])[0]) & 0xFFFFFFFF
    return total == 0xB1B0AFBA

def main():
    rc, out, _ = run(["--help"])
    check("help exit0 + exit codes documented",
          rc == 0 and "exit codes" in out and "--input-font" in out)
    rc, out, _ = run(["--version"])
    check("version unfrozen draft", rc == 0 and "unfrozen" in out, out.strip())

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        # standalone
        out_ttf = tmp / "hello.ttf"
        rc, out, err = run([str(ROOT/"examples/hello.ts"), "-o", str(out_ttf)])
        check("standalone hello", rc == 0 and out_ttf.is_file()
              and out_ttf.read_bytes()[:4] == b"\x00\x01\x00\x00", out.strip())
        check("standalone checksum", checksum_ok(out_ttf))
        # stdin + json
        rc, out, err = run(["-", "-o", str(tmp/"stdin.ttf"), "--format", "json"],
                           stdin='glyph("A") { VerticalPair.Leftmost.AlignToGrid();'
                                 ' HorizontalBar.Middle.AlignToGrid(); }')
        try:
            doc = json.loads(out)
        except Exception:
            doc = {}
        check("stdin + json summary", rc == 0 and doc.get("ok") is True
              and doc.get("profile") == "standalone", out.strip()[:120])
        # diagnostic: exit1, position, caret, no output file
        bad = tmp / "bad.ts"; bad.write_text('glyph("A") { var x: int = 1.px; }\n')
        rc, out, err = run([str(bad), "-o", str(tmp/"bad.ttf")])
        check("diagnostic exit1 TH104 pos caret no-output",
              rc == 1 and "TH104" in err and ":1:" in err and "^" in err
              and not (tmp/"bad.ttf").exists(), err.strip().splitlines()[0] if err else "")
        # usage / IO: exit2
        rc, _, _ = run([str(tmp/"missing.ts")])
        check("missing source exit2", rc == 2)
        rc, _, _ = run([str(ROOT/"examples/hello.ts"), "--profile", "modify"])
        check("modify without input-font exit2", rc == 2)
        # --check writes nothing (standalone default output name)
        src_copy = tmp / "c.ts"; src_copy.write_text((ROOT/"examples/hello.ts").read_text())
        rc, out, _ = run([str(src_copy), "--check"])
        check("check writes no file", rc == 0 and not (tmp/"c.ttf").exists(), out.strip())

        # real fonts (missing font = FAIL, never silent skip)
        for label, font in (("DejaVuSans UPEM2048", DEJAVU),
                            ("NotoSans UPEM1000", NOTO),
                            ("LiberationSans", LIBERATION)):
            check(f"real font present {label}", font.is_file(), str(font))
            if not font.is_file():
                continue
            out_f = tmp / f"{font.stem}-hinted.ttf"
            rc, out, err = run([str(ROOT/"examples/hint-H.ts"),
                                "--input-font", str(font), "-o", str(out_f)])
            ok = rc == 0 and out_f.is_file()
            check(f"modify {label}", ok, (out+err).strip()[:160])
            if not ok:
                continue
            check(f"modify {label} checksum", checksum_ok(out_f))
            from fontTools.ttLib import TTFont
            fin, fout = TTFont(str(font)), TTFont(str(out_f))
            check(f"modify {label} UPEM/glyph-order preserved",
                  fin["head"].unitsPerEm == fout["head"].unitsPerEm
                  and fin.getGlyphOrder() == fout.getGlyphOrder())
            check(f"modify {label} cmap preserved",
                  fin.getBestCmap() == fout.getBestCmap())
        # replace mode + compute example + check on DejaVu
        rc, out, err = run([str(ROOT/"examples/compute.ts"),
                            "--input-font", str(DEJAVU),
                            "-o", str(tmp/"compute.ttf")])
        check("modify compute keep-append", rc == 0, (out+err).strip()[:160])
        # replace with only some glyphs targeted is refused (TH073):
        # retained instructions may hold stale fpgm/cvt references.
        rc, out, err = run([str(ROOT/"examples/hint-H.ts"),
                            "--input-font", str(DEJAVU),
                            "-o", str(tmp/"replace.ttf"), "--mode", "replace"])
        check("modify replace partial-glyph refused TH073",
              rc == 1 and "TH073" in err, err.strip()[:160])
        rc, out, err = run([str(ROOT/"examples/hint-H.ts"),
                            "--input-font", str(DEJAVU), "--check"])
        check("modify --check", rc == 0 and "check only" in out, out.strip())
        # input font never overwritten
        rc, _, err = run([str(ROOT/"examples/hint-H.ts"),
                          "--input-font", str(DEJAVU), "-o", str(DEJAVU)])
        check("output==input-font refused exit2", rc == 2, err.strip()[:120])
        # unsupported / non-font input: diagnostic exit1, no crash
        notfont = tmp / "not.ttf"; notfont.write_bytes(b"not a font at all")
        rc, out, err = run([str(ROOT/"examples/hint-H.ts"),
                            "--input-font", str(notfont),
                            "-o", str(tmp/"x.ttf")])
        check("non-font input exit1 TH-diagnostic",
              rc == 1 and "TH" in err, err.strip()[:160])
        # OTS acceptance of DejaVu output if binary present (else FAIL)
        ots = ROOT / "kit/tools/ots-build/build/ots-sanitize"
        check("ots-sanitize present", ots.is_file(), str(ots))
        if ots.is_file():
            r = subprocess.run([str(ots), str(tmp/"DejaVuSans-hinted.ttf"),
                                str(tmp/"ots.ttf")],
                               capture_output=True, text=True)
            check("OTS accepts modify output", r.returncode == 0,
                  (r.stdout+r.stderr).strip()[:160])

    passed = sum(1 for _, ok in RESULTS if ok)
    print(f"test_cli: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1

if __name__ == "__main__":
    raise SystemExit(main())
