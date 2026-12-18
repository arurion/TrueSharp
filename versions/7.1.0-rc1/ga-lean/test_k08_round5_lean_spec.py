#!/usr/bin/env python3
"""K08 round 5: TH069 spec reflection + generated-table integration.

Checks (reports/round5-lean-spec.md):
- spec 5.3 / 5.7.1.3 / 7.1.1 / 5.7.8 reflect the zero-contour
  direct-Payload TH069 rule implemented in
  modify/modify_proto.py `_check_zero_contour_glyph_instr`
  (Replace empty admitted, Keep+Append empty is TH069 via the
  42-byte GS init, Keep is TH073, composites exempt, TH069
  before TH111/TH073/TH113), zero-contour exclusion from
  maxSizeOfInstructions, and the prep-inclusion contradiction
  (5.2 vs 5.7.8) recorded as undecided FAIL, not silently fixed;
- changelog 7.4 / 7.1.0-rc1 item 5 records the change;
- the generated NormativeLaw71 / NormativeSemantic71 tables are
  embedded verbatim in the main Lean file between GENERATED
  markers (sync_generated_into_main.py --check), the main header
  discloses hand-edit prohibition + regeneration procedure,
  candidate-generation-plus-adjudication (not a proof of absence
  of contradiction), the old NormativeLaw as a historical table,
  and the anchored declaration snapshot;
- deontic-conflict candidate set is still the adjudicated
  10 codes (TH069 did not become a candidate).

This test does not run Lean and declares no GA/freeze/completion.
Exit code is non-zero if any check fails.
"""
import hashlib
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
SPEC = os.path.join(ROOT, "spec", "truesharp-spec-7.1.0-rc1-draft.md")
MAIN = os.path.join(HERE, "truesharp-7.1.0-rc1-lean4-all-draft.lean")
NORM = os.path.join(HERE, "truesharp-7.1.0-rc1-normative71-draft.lean")
SEM = os.path.join(HERE, "truesharp-7.1.0-rc1-semantic71-draft.lean")

fails = []
count = 0


def check(name, ok, detail=""):
    global count
    count += 1
    print(f"{'PASS' if ok else 'FAIL'} {name}"
          + (f" -- {detail}" if detail else ""))
    if not ok:
        fails.append(name)


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


spec = read(SPEC)
main = read(MAIN)
norm = read(NORM)
sem = read(SEM)
spec_sha = hashlib.sha256(spec.encode("utf-8")).hexdigest()

# --- spec 5.3: direct Payload TH069 rule -----------------------
check("5.3 direct Payload TH069 MUST, length-independent",
      "Modify Profile の直接 Payload 経路でも同じであり" in spec
      and "実効追加長が正の命令列を指定した場合は、長さによらず "
          "`TH069` を送出しなければならない (MUST)" in spec)
check("5.3 TH073 substitution prohibited as separate sentence",
      "`TH073` へ潰してはならない (MUST NOT)。" in spec)
check("5.3 Replace empty admitted / Keep+Append GS42 / Keep TH073",
      "空列は `BytecodeLen_g = 0` そのもので副作用がないため受理する"
      in spec
      and "Graphics State 初期化列42バイトを含む長さ" in spec
      and "指定命令列が空でも初期化列分が消えるため `TH069`" in spec
      and "Keep では命令列は適用されないため本項の対象とせず、"
          "対象指定との競合として `TH073` とする" in spec)
check("5.3 composite exempt + phase order TH069 before TH111/TH073",
      "複合グリフは直接 Payload 経路でも対象外であり" in spec
      and "`TH069` は型検査・静的意味解析フェーズの診断として、"
          "資源算定（`TH111` 等）およびプロファイル検証"
          "（`TH073`／`TH113`）より先に判定する" in spec)

# --- spec 5.7.1.3 / 7.1.1 ---------------------------------------
check("5.7.1.3 TH069 row + profile code list includes TH069",
      "| `TH069` | EmptyGlyphSideEffectDisallowed | 輪郭数0の"
      "単純グリフへの命令列指定で実効追加長が正" in spec
      and "本プロファイルでは `TH069`、`TH070`、`TH071`、`TH072`、"
          "`TH073`、`TH113` を使う" in spec)
check("7.1.1 TH069 row includes direct Payload condition",
      "Modify Profile 直接 Payload で輪郭数0の単純グリフへの"
      "実効追加長が正の命令列を指定" in spec
      and "Keep の対象指定は `TH073`、複合グリフは対象外" in spec)

# --- spec 5.7.8: zero-contour exclusion + prep contradiction ----
check("5.7.8 zero-contour instructions excluded from maxSize",
      "輪郭数0グリフの命令列は `glyf` へ保存されないため"
      "算入してはならない (MUST NOT)" in spec)
check("5.7.8 prep inclusion contradiction recorded undecided FAIL",
      "5.2節が `prep` および `fpgm` のバイトコード長を" in spec
      and "仕様内で矛盾している" in spec
      and "どちらを規範とするかは未決定であり、本ドラフトでは"
          "この矛盾を解消していない（FAIL" in spec
      and "現行 Modify 実装は本項に従って `prep` を算入する"
      in spec)
check("changelog 7.1.0-rc1 item 5 records TH069 + prep FAIL",
      "  5. 輪郭数0グリフへの直接 Payload 命令の `TH069` 明記"
      in spec
      and "未決定の FAIL として明記し解消していない" in spec)

# --- generated tables current + embedded verbatim ---------------
check("generated tables embed current spec SHA-256",
      spec_sha in norm and spec_sha in sem, spec_sha)
for name, generated in (("normative71", norm), ("semantic71", sem)):
    m = re.findall(
        re.escape(f"/- ===== BEGIN GENERATED: {name} "
                  "(do not hand-edit) ===== -/")
        + r"\n(.*?)" + re.escape(f"/- ===== END GENERATED: {name} ===== -/"),
        main, re.S)
    check(f"embedded {name} region == generated file verbatim",
          len(m) == 1 and m[0] == generated,
          f"regions={len(m)}")
o = subprocess.run(
    [sys.executable, os.path.join(HERE, "sync_generated_into_main.py"),
     "--check"], capture_output=True, text=True)
check("sync_generated_into_main.py --check PASS",
      o.returncode == 0, o.stdout.strip().splitlines()[-1]
      if o.stdout.strip() else o.stderr.strip()[:160])

# --- main header disclosures (integration premises a-d) ---------
head = main[:4000]
check("header: generated regions hand-edit prohibition + procedure",
      "Do NOT hand-edit those regions" in head
      and "extract_normative71.py" in head
      and "extract_semantic71.py" in head
      and "sync_generated_into_main.py" in head)
check("header: semantic layer is candidate+adjudication, not proof",
      "candidate generation + human adjudication" in head
      and "NOT a proof of absence of contradiction" in head)
check("header+banner: old NormativeLaw retained as historical",
      "retained as a historical" in head
      and "NormativeLaw.lean (HISTORICAL TABLE)" in main
      and "namespace NormativeLaw\n" in main
      and "theorem normative_law_master_audit" in main
      and "theorem prose_deontic_no_contradiction" in main)
check("header: still not full re-extraction / not one-to-one",
      "still NOT a full re-extraction" in head
      and "not a one-to-one" in head)
decl = {kw: len(re.findall(rf"^{kw}\b", main, re.M))
        for kw in ("theorem", "def", "inductive", "structure",
                   "abbrev")}
check("header declaration snapshot 277/475/54/42/1 = 849 matches",
      decl == {"theorem": 277, "def": 475, "inductive": 54,
               "structure": 42, "abbrev": 1}
      and "277/475/54/42/1 = 849" in head, str(decl))
check("main lean no anchored sorry/axiom",
      not re.search(r"^(sorry|axiom)\b", main, re.M))

# --- candidates unchanged, TH069 not a candidate ----------------
check("candidate set still adjudicated 10 codes, TH069 absent",
      "candidateThs = [25, 74, 67, 68, 113, 112, 111, 4, 203, 116]"
      in sem
      and "[4, 25, 67, 68, 74, 111, 112, 113, 116, 203]" in head)

print(f"RESULT: {count - len(fails)}/{count} PASS, {len(fails)} FAIL"
      " (TH069 spec reflection + generated-table integration only;"
      " prep contradiction and absence-of-contradiction remain"
      " FAIL/unproven; no GA/freeze declaration)")
sys.exit(1 if fails else 0)
