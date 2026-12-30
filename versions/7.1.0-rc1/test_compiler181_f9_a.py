#!/usr/bin/env python3
"""compiler181 system A: F9 document freeze + examples cross-check.

Mechanical checks only:
- spec renamed to spec/truesharp-spec-7.1.0.md, header fixed as the
  formal 7.1.0 specification at RC1, diagnostic contract surface
  frozen (wording / composite-error priority / position detail /
  CLI abbreviations outside the freeze), changelog compiler181
  entry including the compiler180 post additional-name boundary.
- user docs state "7.1.0 RC2（正式版候補）。正式完成宣言は
  本人の承認待ちであり、宣言ではない" and the best-effort
  maintenance policy; no completion/GA declaration wording;
  beta2 historical records kept.
- RC version decision recorded in formal-completion-decisions.md.
- examples: every .tsharp/.trs (and outline .json /
  truesharp.toml.example) agrees mechanically across examples/,
  docs/examples.md (index + section heading + first documented
  command), examples/README.md, setup.py EXAMPLES and
  MANIFEST.in; tutorial example references resolve; each example
  generates warning-free via its first documented command
  (--check is turned into -o so generation itself is exercised;
  outputs go to a temp dir).

Counts here are this suite only.  Not a formal-completion/GA
declaration; declaration, tag and GitHub Release await the
owner's approval.
"""
from __future__ import annotations

import re
import shlex
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
fails: list[str] = []
count = 0


def check(cond: bool, label: str) -> None:
    global count
    count += 1
    if not cond:
        fails.append(label)
        print("FAIL", label)


def read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


STATE = ("7.1.0 RC2（正式版候補）。正式完成宣言は本人の"
         "承認待ちであり、宣言ではない")
MAINT = ("完成後の保守はベストエフォートであり、不具合修正"
         "中心です。次期版の約束はありません。")
OLD_SPEC = "truesharp-spec-7.1.0-rc1-draft.md"
NEW_SPEC = "truesharp-spec-7.1.0.md"

# --- 1. spec rename + header freeze ---------------------------------
check((ROOT / "spec" / NEW_SPEC).is_file(), "spec renamed file exists")
check(not (ROOT / "spec" / OLD_SPEC).exists(), "old draft spec absent")
spec = read(f"spec/{NEW_SPEC}")
head = "\n".join(spec.splitlines()[:10])
for phrase in [
    "正式版仕様として固定",
    "RC1時点",
    "7.1.0rc2",
    "7.1.0 RC2（正式版候補）",
    "正式完成宣言は本人の承認待ちであり、宣言ではない",
    "GA宣言でもない",
    "診断コードIDの意味",
    "終了コード",
    "単一エラー時の発火条件",
    "CLI正式名と値分類",
    "受理範囲と生成意味論",
    "診断文言",
    "複合エラー時の優先順位",
    "診断位置の細部",
    "CLI略記は凍結外",
    "単一 `glyf`／CLI／Standalone UPEM 2048",
    "新機能は追加しない",
]:
    check(f"spec header states {phrase}", phrase in head)
check("spec has no self-reference as draft", "本ドラフト" not in spec)
check("spec has no old draft filename", OLD_SPEC not in spec)
check("spec changelog compiler181 entry",
      "**7.1.0**（compiler181、RC1時点の文書凍結）" in spec)
check("spec changelog post boundary follow-up",
      "`post` 形式2.0の追加名が標準名と同名" in spec
      and "名前保存的変換" in spec
      and "glyphOrder 検査が別途 `TH070`" in spec)
check("spec changelog no new language clause / bytes unchanged",
      "言語条項の新規変更はない" in spec
      and "正常入力の生成バイトは不変" in spec)
check("spec changelog tag/release not done",
      "タグ・GitHub Release は本弾では行わない" in spec)

# --- 2. spec references updated (reports/STATUS/ga-lean excluded) ---
for rel in ["truesharp.py", "setup.py", "MANIFEST.in", "README.md",
            "LIMITATIONS.md", "docs/tutorial.md",
            "docs/cli-reference.md", "test_cli.py",
            "test_compiler9_sdist.py"]:
    text = read(rel)
    check(f"{rel} references new spec", NEW_SPEC in text)
    check(f"{rel} has no old spec reference", OLD_SPEC not in text)

# --- 3. user docs final sync ----------------------------------------
DOCS = ["README.md", "docs/tutorial.md", "docs/faq.md",
        "LIMITATIONS.md", "docs/release-notes.md",
        "docs/compatibility.md", "docs/cli-reference.md",
        "docs/examples.md", "examples/README.md"]
FORBIDDEN = ["正式完成しました", "正式完成を宣言します",
             "GAを宣言します", "GA です", "完全版です"]
for rel in DOCS:
    text = read(rel)
    flat = re.sub(r"\s+", "", text)
    check(f"{rel} states RC1 status",
          re.sub(r"\s+", "", STATE) in flat)
    check(f"{rel} states maintenance policy",
          re.sub(r"\s+", "", MAINT) in flat)
    for phrase in FORBIDDEN:
        check(f"{rel} no declaration wording {phrase}",
              phrase not in text)
check("README title is RC1",
      read("README.md").startswith("# TrueSharp 7.1.0 RC2（正式版候補）"))
check("LIMITATIONS is scope/guarantee document",
      read("LIMITATIONS.md").startswith(
          "# TrueSharp 対応範囲と保証範囲（LIMITATIONS）"))
# beta2 historical records are not rewritten away
notes = read("docs/release-notes.md")
check("release-notes keeps beta2 declaration record",
      "7.1.0-beta2（実用完成ベータ／" in notes
      and "保守移行点）を宣言" in notes)
check("release-notes RC1 migration note for compose",
      "同一グリフ内の複数 `compose` 文" in notes
      and "`TH050`" in notes)
check("README keeps beta2 history",
      "前版 7.1.0-beta2" in read("README.md"))
check("LIMITATIONS keeps known restrictions (not erased)",
      "既知の素通り" in read("LIMITATIONS.md")
      and "義務矛盾の不在は**未証明**" in read("LIMITATIONS.md")
      and "性能保証はありません" in read("LIMITATIONS.md"))

# --- 4. RC version decision record ----------------------------------
decisions = read("docs/formal-completion-decisions.md")
for phrase in ["RC版番号（決定: 7.1.0rc1",
               "7.1.0 RC1（正式版候補）",
               "7.1.0b2 < 7.1.0rc1 < 7.1.0",
               "旧作業名",
               "タグは打たない、GitHub Release は作らない",
               "本人の承認待ち",
               "次期版の約束はない"]:
    check(f"decisions record {phrase}", phrase in decisions)

# --- 5. examples mechanical cross-check -----------------------------
examples_dir = ROOT / "examples"
sources = sorted(p.name for p in examples_dir.iterdir()
                 if p.suffix in (".tsharp", ".trs"))
others = sorted(p.name for p in examples_dir.iterdir()
                if p.suffix == ".json"
                or p.name == "truesharp.toml.example")
all_examples = sources + others
check("example sources present", len(sources) >= 50)
examples_doc = read("docs/examples.md")
examples_readme = read("examples/README.md")
setup = read("setup.py")
manifest = read("MANIFEST.in")
for name in all_examples:
    check(f"docs/examples.md indexes {name}",
          f"](../examples/{name})" in examples_doc)
    check(f"examples/README.md lists {name}",
          f"`{name}`" in examples_readme)
    check(f"setup.py EXAMPLES lists {name}", f'"{name}"' in setup)
    check(f"MANIFEST.in lists {name}",
          f"examples/{name}" in manifest)
# no documented example file is missing from disk
for name in sorted(set(re.findall(
        r"\]\(\.\./examples/([A-Za-z0-9_.\-]+)\)", examples_doc))):
    check(f"documented example exists {name}",
          (examples_dir / name).is_file())
tutorial = read("docs/tutorial.md")
for name in sorted(set(re.findall(
        r"examples/([A-Za-z0-9_.\-]+\.(?:tsharp|trs|json))",
        tutorial))):
    check(f"tutorial example reference resolves {name}",
          (examples_dir / name).is_file())

# section heading + first documented command per source
sections = re.split(r"(?m)^## ", examples_doc)[1:]
first_cmd: dict[str, str] = {}
for section in sections:
    heading = section.splitlines()[0] if section else ""
    m = re.search(r"([A-Za-z0-9_.\-]+\.(?:tsharp|trs))", heading)
    if not m:
        continue
    block = re.search(r"```sh\n(.*?)```", section, re.S)
    if not block:
        continue
    cmd_lines = []
    for line in block.group(1).splitlines():
        stripped = line.strip()
        if not cmd_lines and (not stripped
                              or stripped.startswith("#")):
            continue
        cmd_lines.append(stripped.rstrip("\\").strip())
        if not line.rstrip().endswith("\\"):
            break
    if cmd_lines:
        first_cmd[m.group(1)] = " ".join(cmd_lines)
for name in sources:
    check(f"docs/examples.md section+command for {name}",
          name in first_cmd
          and f"examples/{name}" in first_cmd.get(name, ""))

# generate every example warning-free via its documented command
generated = 0
with tempfile.TemporaryDirectory() as tmp:
    for name in sources:
        cmd = first_cmd.get(name, "")
        if not cmd:
            check(f"generate {name}", False)
            continue
        argv = shlex.split(cmd)
        assert argv[:2] == ["python3", "truesharp.py"], (name, argv)
        argv = [sys.executable, str(ROOT / "truesharp.py")] + argv[2:]
        argv = [str(ROOT / a) if a.startswith("examples/") else a
                for a in argv]
        out = str(Path(tmp) / (Path(name).stem + ".ttf"))
        if "-o" in argv:
            argv[argv.index("-o") + 1] = out
        elif "--check" in argv:
            argv[argv.index("--check"):argv.index("--check") + 1] = \
                ["-o", out]
        else:
            argv += ["-o", out]
        proc = subprocess.run(argv, cwd=tmp, capture_output=True,
                              text=True, timeout=180)
        output = proc.stdout + proc.stderr
        ok = (proc.returncode == 0
              and "warning" not in output.lower()
              and not re.search(r"\bTH2\d\d\b", output)
              and Path(out).is_file() and Path(out).stat().st_size > 0)
        if ok:
            generated += 1
        check(f"generate warning-free {name}", ok)
        if not ok:
            print(f"  rc={proc.returncode} out={output.strip()[:300]}")
check("all examples generated", generated == len(sources))
print(f"examples: {len(sources)} sources, {len(others)} outline/config, "
      f"{generated} generated warning-free")
print(f"{count - len(fails)}/{count} PASS")
sys.exit(1 if fails else 0)
