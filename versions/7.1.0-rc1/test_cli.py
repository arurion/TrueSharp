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

def run(args, stdin=None, cwd=None):
    r = subprocess.run(CLI + args, input=stdin, capture_output=True,
                       text=True, cwd=cwd)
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
          rc == 0 and "exit codes" in out and "--input-font" in out
          and "--config" in out and "--no-config" in out)

    # diagnostic catalog: spec 7.1 table == embedded names == hints,
    # mechanically (94 codes; TH114 reserved, range endpoints excluded)
    import re as _re
    sys.path.insert(0, str(ROOT))
    import cli_config, diag_catalog
    spec = ROOT / "spec/truesharp-spec-7.1.0.md"
    rows = _re.findall(r"^\| \*\*`(TH\d{3})`\*\* \| ([A-Za-z0-9]+) \| (.*?) \|$",
                       spec.read_text(encoding="utf-8"), _re.M)
    spec_codes = {c for c, _, _ in rows}
    msgs = diag_catalog.load_messages(spec)
    check("diag catalog covers all 94 spec codes (message+hint)",
          len(rows) == 94 and spec_codes == set(diag_catalog.ENTRIES)
          and spec_codes == set(msgs) and "TH114" not in spec_codes
          and all(msgs[c] and diag_catalog.ENTRIES[c][1] for c in spec_codes)
          and all(diag_catalog.ENTRIES[c][0] == n for c, n, _ in rows),
          f"spec={len(rows)} entries={len(diag_catalog.ENTRIES)} "
          f"missing={sorted(spec_codes - set(msgs))}")
    # tomllib absent (Python < 3.11): explicit error, not a crash
    try:
        cli_config.load(ROOT / "examples/truesharp.toml.example",
                        _tomllib=None)
        toml_msg = ""
    except cli_config.ConfigError as e:
        toml_msg = str(e)
    check("config without tomllib -> explicit 3.11+/--no-config error",
          "3.11" in toml_msg and "--no-config" in toml_msg, toml_msg)
    rc, out, _ = run(["--version"])
    check("version 7.1.0 formal declared 2026-12-30 glyf/CLI scope", rc == 0 and "TrueSharp 7.1.0" in out and "formal completion declared 2026-12-30" in out and "scope limited to current glyf/CLI" in out and "RC2" not in out and "not yet declared" not in out, out.strip())

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        # standalone
        out_ttf = tmp / "hello.ttf"
        rc, out, err = run([str(ROOT/"examples/hello.tsharp"), "-o", str(out_ttf)])
        check("standalone hello", rc == 0 and out_ttf.is_file()
              and out_ttf.read_bytes()[:4] == b"\x00\x01\x00\x00", out.strip())
        check("standalone checksum", checksum_ok(out_ttf))
        # extensions: .tsharp (long) and .trs (short) are the same
        # language; identical source must give byte-identical output
        hello_src_text = (ROOT/"examples/hello.tsharp").read_text()
        ext_outs = []
        for ext in ("tsharp", "trs"):
            src_e = tmp / f"prog.{ext}"; src_e.write_text(hello_src_text)
            out_e = tmp / f"prog-{ext}.ttf"
            rc_e, _, err_e = run([str(src_e), "-o", str(out_e)])
            ext_outs.append(out_e.read_bytes() if out_e.is_file() else b"")
            check(f"extension .{ext} accepted", rc_e == 0 and bool(ext_outs[-1]),
                  err_e.strip()[:120])
        check("extension .tsharp == .trs byte-identical",
              ext_outs[0] == ext_outs[1] == out_ttf.read_bytes())
        rc, out, _ = run(["--help"])
        check("help documents .tsharp/.trs",
              rc == 0 and ".tsharp" in out and ".trs" in out)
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
        bad = tmp / "bad.tsharp"; bad.write_text('glyph("A") { var x: int = 1.px; }\n')
        rc, out, err = run([str(bad), "-o", str(tmp/"bad.ttf")])
        check("diagnostic exit1 TH104 pos caret no-output",
              rc == 1 and "TH104" in err and ":1:" in err and "^" in err
              and not (tmp/"bad.ttf").exists(), err.strip().splitlines()[0] if err else "")
        check("diagnostic text has message body + hint",
              "説明:" in err and "型・次元" in err and "修正提案:" in err,
              err.strip().splitlines()[-1] if err else "")
        rc, out, err = run([str(bad), "--no-config", "--format", "json"],
                           cwd=tmp)
        try:
            diag = json.loads(out)["diagnostics"][0]
        except Exception:
            diag = {}
        check("diagnostic json message+hint",
              rc == 1 and diag.get("code") == "TH104"
              and diag.get("message") and diag.get("hint"), str(diag)[:160])
        # usage / IO: exit2
        rc, _, _ = run([str(tmp/"missing.trs")])
        check("missing source exit2", rc == 2)
        rc, _, _ = run([str(ROOT/"examples/hello.tsharp"), "--profile", "modify"])
        check("modify without input-font exit2", rc == 2)
        # --check writes nothing (standalone default output name)
        src_copy = tmp / "c.trs"; src_copy.write_text((ROOT/"examples/hello.tsharp").read_text())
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
            rc, out, err = run([str(ROOT/"examples/hint-H.tsharp"),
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
        rc, out, err = run([str(ROOT/"examples/compute.trs"),
                            "--input-font", str(DEJAVU),
                            "-o", str(tmp/"compute.ttf")])
        check("modify compute keep-append", rc == 0, (out+err).strip()[:160])
        # replace with only some glyphs targeted is refused (TH073):
        # retained instructions may hold stale fpgm/cvt references.
        rc, out, err = run([str(ROOT/"examples/hint-H.tsharp"),
                            "--input-font", str(DEJAVU),
                            "-o", str(tmp/"replace.ttf"), "--mode", "replace"])
        check("modify replace partial-glyph refused TH073",
              rc == 1 and "TH073" in err, err.strip()[:160])
        rc, out, err = run([str(ROOT/"examples/hint-H.tsharp"),
                            "--input-font", str(DEJAVU), "--check"])
        check("modify --check", rc == 0 and "check only" in out, out.strip())
        # input font never overwritten
        rc, _, err = run([str(ROOT/"examples/hint-H.tsharp"),
                          "--input-font", str(DEJAVU), "-o", str(DEJAVU)])
        check("output==input-font refused exit2", rc == 2, err.strip()[:120])
        # unsupported / non-font input: diagnostic exit1, no crash
        notfont = tmp / "not.ttf"; notfont.write_bytes(b"not a font at all")
        rc, out, err = run([str(ROOT/"examples/hint-H.tsharp"),
                            "--input-font", str(notfont),
                            "-o", str(tmp/"x.ttf")])
        check("non-font input exit1 TH-diagnostic",
              rc == 1 and "TH" in err, err.strip()[:160])
        # --- config file (truesharp.toml) ---
        hello_src = (ROOT/"examples/hello.tsharp").read_text()
        proj = tmp/"proj"; proj.mkdir()
        (proj/"hello.tsharp").write_text(hello_src)
        (proj/"truesharp.toml").write_text(
            'format = "json"\noutput = "cfg.ttf"\n')
        rc, out, err = run(["hello.tsharp"], cwd=proj)
        try:
            doc = json.loads(out)
        except Exception:
            doc = {}
        check("config discovery (cwd) + output/format from config",
              rc == 0 and (proj/"cfg.ttf").is_file()
              and doc.get("config", "").endswith("truesharp.toml"),
              (out+err).strip()[:160])
        rc, out, err = run(["hello.tsharp", "-o", "cli.ttf",
                            "--format", "text"], cwd=proj)
        check("CLI overrides config output/format",
              rc == 0 and (proj/"cli.ttf").is_file()
              and out.startswith("ok:"), (out+err).strip()[:120])
        # discovery upward from source dir; relative output resolves
        # against the config dir, not cwd or the source dir
        proj2 = tmp/"proj2"; (proj2/"sub").mkdir(parents=True)
        (proj2/"sub/hello.tsharp").write_text(hello_src)
        (proj2/"truesharp.toml").write_text('output = "out.ttf"\n')
        rc, out, err = run([str(proj2/"sub/hello.tsharp")], cwd=tmp)
        check("config discovery (source dir upward) + relative output",
              rc == 0 and (proj2/"out.ttf").is_file()
              and not (proj2/"sub/out.ttf").exists(),
              (out+err).strip()[:160])
        # check=true from config writes nothing
        (proj2/"truesharp.toml").write_text(
            'check = true\noutput = "never.ttf"\n')
        rc, out, err = run([str(proj2/"sub/hello.tsharp")], cwd=tmp)
        check("config check=true", rc == 0 and "check only" in out
              and not (proj2/"never.ttf").exists(), out.strip())
        # invalid configs: exit2 with the offending key named
        bad_configs = [
            ("unknown top key", 'mod = "replace"\n', "mod"),
            ("modify key at top level", 'mode = "replace"\n', "[modify]"),
            ("unknown modify key", '[modify]\nmod = "replace"\n', "modify.mod"),
            ("type: selector_band str",
             '[modify]\nselector_band = "wide"\n', "selector_band"),
            ("type: selector_band bool",
             '[modify]\nselector_band = true\n', "selector_band"),
            ("type: quiet str", 'quiet = "yes"\n', "quiet"),
            ("enum: mode", '[modify]\nmode = "append"\n', "mode"),
            ("enum: gasp component",
             '[modify.components]\ngasp = "keep-append"\n', "gasp"),
            # compiler4: [[modify.glyphs]] is supported; a bad
            # entry shape is still an explicit config error.
            ("glyphs bad entry",
             '[[modify.glyphs]]\nunicode = "A"\n', "glyphs"),
            ("TOML syntax", 'format = \n', "invalid TOML"),
        ]
        for label, text, needle in bad_configs:
            cfgf = tmp/"bad.toml"; cfgf.write_text(text)
            rc, out, err = run([str(proj/"hello.tsharp"), "--config",
                                str(cfgf)], cwd=tmp)
            check(f"config invalid exit2: {label}",
                  rc == 2 and needle in err, err.strip()[:160])
        rc, _, err = run([str(proj/"hello.tsharp"), "--config",
                          str(tmp/"nope.toml")], cwd=tmp)
        check("config --config missing exit2", rc == 2, err.strip()[:120])
        rc, _, err = run([str(proj/"hello.tsharp"), "--config", "x.toml",
                          "--no-config"], cwd=tmp)
        check("config --config+--no-config exit2", rc == 2, err.strip()[:120])
        # --no-config ignores a broken discovered config
        (proj/"truesharp.toml").write_text('bogus = 1\n')
        rc, out, err = run(["hello.tsharp", "--no-config", "-o", "nc.ttf"],
                           cwd=proj)
        check("--no-config ignores discovered config",
              rc == 0 and (proj/"nc.ttf").is_file(), (out+err).strip()[:120])
        # [modify] input is inert under explicit standalone
        (proj/"truesharp.toml").write_text(
            f'[modify]\ninput = "{DEJAVU}"\n')
        rc, out, err = run(["hello.tsharp", "--profile", "standalone",
                            "-o", "sa.ttf"], cwd=proj)
        check("config [modify] inert under standalone",
              rc == 0 and (proj/"sa.ttf").is_file(), (out+err).strip()[:120])
        # modify entirely from config; mode=replace -> TH073 json
        # message/hint/detail, then CLI --mode overrides to success
        hint_src = (ROOT/"examples/hint-H.tsharp").read_text()
        (proj/"hint-H.tsharp").write_text(hint_src)
        (proj/"truesharp.toml").write_text(
            'format = "json"\n[modify]\n'
            f'input = "{DEJAVU}"\noutput = "hinted.ttf"\n'
            'mode = "replace"\n[modify.components]\ngasp = "keep"\n')
        rc, out, err = run(["hint-H.tsharp"], cwd=proj)
        try:
            doc = json.loads(out); diag = doc["diagnostics"][0]
        except Exception:
            doc, diag = {}, {}
        check("config modify replace TH073 json message/hint/detail",
              rc == 1 and diag.get("code") == "TH073"
              and diag.get("message") and diag.get("hint")
              and diag.get("detail")
              and doc.get("profile") == "modify", str(diag)[:200])
        rc, out, err = run(["hint-H.tsharp", "--mode", "keep-append"],
                           cwd=proj)
        try:
            doc = json.loads(out)
        except Exception:
            doc = {}
        check("config modify input/output/components + CLI mode override",
              rc == 0 and (proj/"hinted.ttf").is_file()
              and doc.get("mode") == "keep-append"
              and doc.get("components") == {"gasp": "keep"},
              (out+err).strip()[:200])

        # outline input via config reaches the standalone route
        (proj/"truesharp.toml").write_text(
            'outline_json = "missing-outline.json"\n')
        rc, out, err = run(["hello.tsharp", "-o", "ol.ttf"], cwd=proj)
        check("config outline_json wired (missing -> exit2)",
              rc == 2 and "outline input not found" in err,
              err.strip()[:160])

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
