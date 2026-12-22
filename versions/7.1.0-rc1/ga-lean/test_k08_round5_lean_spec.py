#!/usr/bin/env python3
"""K08 round 5: TH069 spec reflection + generated-table integration.

Checks (reports/round5-lean-spec.md):
- spec 5.3 / 5.7.1.3 / 7.1.1 / 5.7.8 reflect the zero-contour
  direct-Payload TH069 rule implemented in
  modify/modify_proto.py `_check_zero_contour_glyph_instr`
  (Replace empty admitted, Keep+Append empty is TH069 via the
  42-byte GS init, Keep is TH073, composites exempt, TH069
  before TH111/TH073/TH113), zero-contour exclusion from
  maxSizeOfInstructions; round6 adjudicated the prep-inclusion
  contradiction (5.2 vs 5.7.8) in favour of 5.2 (prep/fpgm
  excluded) and made input zero-contour embedded instructions
  preserved (malformed embedding is TH070);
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

# --- spec 5.7.8: maxSize adjudication (round6) ------------------
check("5.7.8 generated zero-contour excluded, preserved embedded counted",
      "True# 生成・直接 Payload 命令は"
      "保存されず算入してはならない (MUST NOT)" in spec
      and "入力に埋め込まれ保持される既存命令列は保存されるグリフ命令列"
          "として算入する" in spec)
check("5.7.8 prep/fpgm excluded per 5.2 (contradiction adjudicated)",
      "全グリフ命令列の最大長"
      "（5.2節の式と同一であり、`prep`・`fpgm` は算入しない）" in spec
      and "仕様内で矛盾している" not in spec)
check("changelog 7.1.0-rc1 item 5 records TH069 + prep adjudication",
      "  5. 輪郭数0グリフへの直接 Payload 命令の `TH069` 明記"
      in spec
      and "5.2節を規範として裁定し" in spec)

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
# Header window widened in round 7 (disclosure paragraph).
head = main[:40000]  # widened compiler57 (header grew)  # widened compiler51 (header grew; still-NOT phrase at 27870)  # widened compiler47  # widened round 12, compiler21/27/28/36/40/45 (header grew)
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
# Snapshot 849 -> 862 in round 6 (theorem +4 / def +9:
# subject/condition/code-less candidate layer in the generated
# semantic table; reports/round6-k08.md), 862 -> 871 in
# round 7 (theorem +3 / def +6: generic/surface candidate
# layer; reports/round7-k08.md) and 871 -> 883 in round 9
# (theorem +4 / def +7 / structure +1: ambiguous-form layer
# ambClausesS/ambCandidatePairs; reports/round9-k08.md)
# 883 -> 894 in round 10 (theorem +4 / def +7: weak/
# rare ambiguous channels; reports/round10-k08.md) and
# 894 -> 905 in round 11 (theorem +3 / def +8: surface-
# overflow signal subset; reports/round11-k08.md) and
# 905 -> 920 in compiler21 (def +3: adjudicated mask +
# two chunk helpers; theorem +12: chunk decide proofs +
# append lemmas; reports/compiler21-k08.md) and
# 920 -> 927 in compiler23 (theorem +3 / def +4:
# gated-surface slice predicates, pair lists and
# non-vacuity; reports/compiler23-k08.md) and
# 927 -> 938 in compiler24 (theorem +6 / def +5:
# gated shared-backtick slice predicate, live lists,
# chunked pair-list proof and non-vacuity; the two
# synthetic witnesses are private defs and not counted
# by the anchored ^def count; reports/compiler24-k08.md)
# and 938 -> 946 in compiler26 (theorem +5 / def +3:
# gated coded-surface df 2..5 slice predicate, chunked
# pair-list proof and non-vacuity; reports/
# compiler26-k08.md) and 946 -> 961 in compiler27
# (theorem +9 / def +6: gated band-surface df 6..8
# slice predicates, chunked pair-list proofs and
# non-vacuity, main and ambiguous; reports/
# compiler27-k08.md) and 961 -> 977 in compiler28
# (theorem +9 / def +7: gated band2-surface df 9..11
# slice; reports/compiler28-k08.md) and 977 -> 993 in
# compiler29 (theorem +9 / def +7: gated band3-surface
# df 12..16 slice; reports/compiler29-k08.md) and
# 993 -> 1009 in compiler30 (theorem +9 / def +7:
# gated band4-surface df 17..18 slice;
# reports/compiler30-k08.md) and 1009 -> 1025 in
# compiler31 (theorem +9 / def +7: gated band5-surface
# df 19..38 slice; reports/compiler31-k08.md) and
# 1025 -> 1041 in compiler32 (theorem +9 / def +7:
# gated band6-surface df 39..54 both-backticked
# sub-tier; reports/compiler32-k08.md) and
# 1041 -> 1050 in compiler33 (theorem +6 / def +3:
# gated band6 token-less-surface df 39..54 remainder,
# main only; reports/compiler33-k08.md) and
# 1050 -> 1073 in compiler34 (theorem +16 / def +7:
# gated band7-surface df > 54 both-backticked
# sub-tier, chunk target 100; reports/
# compiler34-k08.md) and 1073 -> 1085 in compiler35
# (theorem +9 / def +3: gated band7 must-token-less
# surface df > 54 sub-tier, main only, chunk target
# 100; reports/compiler35-k08.md) and 1085 -> 1096
# in compiler36 (theorem +8 / def +3: gated band7
# coded-must-only surface df > 54 sub-tier, main
# only, chunk target 100; reports/compiler36-k08.md)
# and 1096 -> 1108 in compiler37 (theorem +9 / def +3:
# gated band7 mustNot-coded surface df > 54 remainder,
# main only, chunk target 100, completing the band
# tier; reports/compiler37-k08.md) and 1108 -> 1129
# in compiler38 (theorem +14 / def +7: gated
# eligible-df 0..1 layer, main 721 / amb 99, chunk
# target 100, bounded dictionary + row field,
# completing the gated category;
# reports/compiler38-k08.md) and 1129 -> 1141
# in compiler39 (theorem +7 / def +4 / structure +1:
# thEmit-sharing category main 28 / amb 0, chunk
# target 10, plus marked-segment ambiguous-form
# inventory 23 segments;
# reports/compiler39-k08.md) and 1141 -> 1183
# in compiler40 (theorem +30 / def +12:
# share-nothing near tier main 194 / amb 53 plus
# same-line tier main 87 / amb 23 Lean enumeration,
# chunk target 25; reports/compiler40-k08.md) and
# 1183 -> 1214 in compiler41 (theorem +25 / def +6:
# share-nothing distance 3..6 tier main 307 / amb 87,
# chunk target 25; reports/compiler41-k08.md) and
# 1214 -> 1245 in compiler42 (theorem +25 / def +6:
# share-nothing distance 7..20 tier main 318 / amb 79,
# chunk target 25; reports/compiler42-k08.md) and
# 1245 -> 1276 in compiler43 (theorem +25 / def +6:
# share-nothing distance 21..34 tier main 320 / amb 86,
# chunk target 25; reports/compiler43-k08.md) and
# 1276 -> 1306 in compiler44 (theorem +24 / def +6:
# share-nothing distance 35..60 tier main 334 / amb 74,
# chunk target 25; reports/compiler44-k08.md) and
# 1306 -> 1331 in compiler45 (theorem +19 / def +6:
# share-nothing distance >= 61 tier main 253 / amb 12,
# chunk target 25, exhausting the same-section
# category; reports/compiler45-k08.md) and 1331 ->
# 1364 in compiler46 (theorem +27 / def +6:
# share-nothing different-section distance 1..20 tier
# main 386 / amb 74, chunk target 25;
# reports/compiler46-k08.md) and 1364 -> 1396 in
# compiler47 (theorem +26 / def +6:
# share-nothing different-section distance 21..34 tier
# main 363 / amb 86, chunk target 25;
# reports/compiler47-k08.md) and 1396 -> 1429 in
# compiler48 (theorem +27 / def +6:
# share-nothing different-section distance 35..44 tier
# main 350 / amb 114, chunk target 25;
# reports/compiler48-k08.md) and 1429 -> 1462 in
# compiler49 (theorem +27 / def +6:
# share-nothing different-section distance 45..54 tier
# main 377 / amb 108, chunk target 25;
# reports/compiler49-k08.md) and 1462 -> 1495 in
# compiler50 (theorem +27 / def +6:
# share-nothing different-section distance 55..63 tier
# main 356 / amb 114, chunk target 25;
# reports/compiler50-k08.md) and 1495 -> 1528 in
# compiler51 (theorem +27 / def +6:
# share-nothing different-section distance 64..71 tier
# main 378 / amb 98, chunk target 25;
# reports/compiler51-k08.md) and 1528 -> 1559 in
# compiler52 (theorem +25 / def +6:
# share-nothing different-section distance 72..79 tier
# main 349 / amb 90, chunk target 25;
# reports/compiler52-k08.md) and 1559 -> 1591 in
# compiler53 (theorem +26 / def +6:
# share-nothing different-section distance 80..86 tier
# main 336 / amb 113, chunk target 25;
# reports/compiler53-k08.md) and 1591 -> 1625 in
# compiler54 (theorem +28 / def +6:
# share-nothing different-section distance 87..95 tier
# main 317 / amb 139, chunk target 25;
# reports/compiler54-k08.md) and 1625 -> 1657 in
# compiler55 (theorem +26 / def +6:
# share-nothing different-section distance 96..104 tier
# main 362 / amb 115, chunk target 25;
# reports/compiler55-k08.md) and 1657 -> 1691 in
# compiler56 (theorem +28 / def +6:
# share-nothing different-section distance 105..112 tier
# main 364 / amb 116, chunk target 25;
# reports/compiler56-k08.md) and 1691 -> 1725 in
# compiler57 (theorem +28 / def +6:
# share-nothing different-section distance 113..121 tier
# main 373 / amb 94, chunk target 25;
# reports/compiler57-k08.md) and 1725 -> 1758 in
# compiler58 (theorem +27 / def +6:
# share-nothing different-section distance 122..130 tier
# main 357 / amb 103, chunk target 25;
# reports/compiler58-k08.md) and 1758 -> 1791 in
# compiler59 (theorem +27 / def +6:
# share-nothing different-section distance 131..139 tier
# main 369 / amb 113, chunk target 25;
# reports/compiler59-k08.md) and 1791 -> 1823 in
# compiler62 (theorem +26 / def +6:
# share-nothing different-section distance 140..151 tier
# main 376 / amb 83, chunk target 25;
# reports/compiler62-k08.md) and 1823 -> 1857 in
# compiler63 (theorem +28 / def +6:
# share-nothing different-section distance 152..161 tier
# main 346 / amb 118, chunk target 25;
# reports/compiler63-k08.md) and 1857 -> 1891 in
# compiler64 (theorem +28 / def +6:
# share-nothing different-section distance 162..169 tier
# main 326 / amb 124, chunk target 25;
# reports/compiler64-k08.md) and 1891 -> 1924 in
# compiler65 (theorem +27 / def +6:
# share-nothing different-section distance 170..176 tier
# main 370 / amb 102, chunk target 25;
# reports/compiler65-k08.md) and 1924 -> 1959 in
# compiler66 (theorem +29 / def +6:
# share-nothing different-section distance 177..183 tier
# main 417 / amb 80, chunk target 25;
# reports/compiler66-k08.md) and 1959 -> 1995 in
# compiler67 (theorem +30 / def +6:
# share-nothing different-section distance 184..191 tier
# main 386 / amb 104, chunk target 25;
# reports/compiler67-k08.md) and 1995 -> 2028 in
# compiler68 (theorem +27 / def +6:
# share-nothing different-section distance 192..201 tier
# main 370 / amb 113, chunk target 25;
# reports/compiler68-k08.md) and 2028 -> 2061 in
# compiler69 (theorem +27 / def +6:
# share-nothing different-section distance 202..210 tier
# main 415 / amb 73, chunk target 25;
# reports/compiler69-k08.md) and 2061 -> 2093 in
# compiler70 (theorem +26 / def +6:
# share-nothing different-section distance 211..219 tier
# main 369 / amb 99, chunk target 25;
# reports/compiler70-k08.md) and 2093 -> 2126 in
# compiler71 (theorem +27 / def +6:
# share-nothing different-section distance 220..230 tier
# main 386 / amb 84, chunk target 25;
# reports/compiler71-k08.md) and 2126 -> 2160 in
# compiler72 (theorem +28 / def +6:
# share-nothing different-section distance 231..239 tier
# main 398 / amb 98, chunk target 25;
# reports/compiler72-k08.md) and 2160 -> 2294 in
# compiler73 (theorem +110 / def +24:
# share-nothing different-section distance 240..248 /
# 249..258 / 259..268 / 269..278 tiers main
# 382/380/364/353, amb 102/120/109/101, chunk
# target 25; reports/compiler73-k08.md) and 2294 -> 2425 in
# compiler74 (theorem +107 / def +24:
# share-nothing different-section distance 279..287 /
# 288..296 / 297..305 / 306..314 tiers main
# 350/415/342/301, amb 123/141/95/90, chunk
# target 25; reports/compiler74-k08.md) and 2425 -> 2564 in
# compiler75 (theorem +115 / def +24:
# share-nothing different-section distance 315..323 /
# 324..332 / 333..341 / 342..350 tiers main
# 357/371/341/525, amb 93/103/98/144, chunk
# target 25; reports/compiler75-k08.md) and 2564 -> 2713 in
# compiler76 (theorem +125 / def +24:
# share-nothing different-section distance 351..359 /
# 360..368 / 369..377 / 378..386 tiers main
# 510/435/356/381, amb 204/146/104/104, chunk
# target 25; reports/compiler76-k08.md) and 2713 -> 2831 in
# compiler77 (theorem +94 / def +24:
# share-nothing different-section distance 387..395 /
# 396..404 / 405..413 / 414..422 tiers main
# 309/271/355/289, amb 96/96/89/73, chunk
# target 25; reports/compiler77-k08.md) and 2831 -> 2973 in
# compiler78 (theorem +118 / def +24:
# share-nothing different-section distance 423..434 /
# 435..446 / 447..458 / 459..470 tiers main
# 349/368/453/490, amb 96/133/106/96, chunk
# target 25; reports/compiler78-k08.md).
check("header declaration snapshot 1940/934/54/44/1 = 2973 matches",
      decl == {"theorem": 1940, "def": 934, "inductive": 54,
               "structure": 44, "abbrev": 1}
      and "1940/934/54/44/1 = 2973" in head, str(decl))
check("main lean no anchored sorry/axiom",
      not re.search(r"^(sorry|axiom)\b", main, re.M))

# --- candidates unchanged, TH069 not a candidate ----------------
# Round 9: lexicon promotion grew the candidate set from
# the adjudicated 10 codes to 16 (new 9/19/32/41/64/104,
# adjudicated in test_k08_round4_semantic.py); TH069 still
# absent.
check("candidate set adjudicated 17 codes (compiler25 DSIG TH070 added 70), TH069 absent",
      "candidateThs = [19, 25, 74, 67, 68, 64, 9, 113, 112, "
      "111, 32, 41, 104, 4, 203, 116, 70]" in sem
      and "[4, 9, 19, 25, 32, 41, 64, 67, 68, 74, 104, 111, 112, 113,"
      in head
      and "69" not in sem.split("candidateThs_eq")[1]
      .split("]")[0].replace(" ", "").split(","))

print(f"RESULT: {count - len(fails)}/{count} PASS, {len(fails)} FAIL"
      " (TH069 spec reflection + generated-table integration only;"
      " absence-of-contradiction remains"
      " unproven; no GA/freeze declaration)")
sys.exit(1 if fails else 0)
