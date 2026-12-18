#!/usr/bin/env python3
"""TrueSharp rc64 acceptance harness (I06-I08, D02, D04 skeleton).

Honesty rule: unimplemented / blocked cases are reported as FAIL with a
reason, never as PASS or silently skipped. Results use three categories
(stage3 re-audit, reports/stage3-acceptance-audit.md): PASS,
PASS（参照モデル範囲） for reference-model-only confirmation, and FAIL.
T07/T08/H03-H06/H08 were PASS（参照モデル範囲） while they ran on
reference checkers / hand-written bytecode. They now run as
TrueSharp source through the single entry compile_source
(test_i06_i07_single_entry.py, reports/i06-i07.md) with generated
bytecode executed on both FreeType builds, so they count as PASS.
That is a statement about these 31 cases, not GA/freeze readiness:
P0 reference-scope items (A01/A05/D03/E03/E06/I06/I07 ledger) and
their residuals remain as recorded in the ledger.
Exit code is non-zero if any case FAILs. This harness passing is not a
GA / freeze declaration. Results: ../results/acceptance.{json,md}.

Usage: acceptance.py [--only PREFIX] [--python PATH]
FreeType binaries ftrun/ftrun2121 must exist in ../patched/ (see README).
"""
import argparse, json, os, pathlib, subprocess, sys, time

KIT = pathlib.Path(__file__).resolve().parent.parent
PATCHED = KIT / "patched"
MODIFY = KIT.parent / "modify"
RESULTS = KIT / "results"
VENV_PY = pathlib.Path.home() / "workspace/projects/truesharp/audit-rc64-pre6/repro/venv/bin/python"

def run_py(py, code=None, args=None, timeout=300):
    cmd = [str(py)] + (["-c", code] if code else args)
    r = subprocess.run(cmd, cwd=PATCHED, capture_output=True, text=True, timeout=timeout)
    return r.returncode, (r.stdout + r.stderr).strip()

# --- implemented checks -------------------------------------------------
def check_no_abspath(py):
    hits = [str(p) for p in PATCHED.glob("*.py") if "/home/claude" in p.read_text()]
    return (not hits, f"files with /home/claude: {hits or 'none'}")

def check_exit_code(py):
    rc, out = run_py(py, args=["geo_test.py", "0", "0"])
    return (rc != 0, f"empty geo run exit={rc} (must be non-zero)")

def check_call_gen(py):
    code = """
import tsdrive
def cc(x):
    if isinstance(x,tuple): return (1 if x and x[0]=='call' else 0)+sum(cc(i) for i in x[1:])
    if isinstance(x,list): return sum(cc(i) for i in x)
    return 0
tot=wp=tp=0
for sd in range(10):
    progs,gl,peaks,fpgm=tsdrive.drive(sd,20)
    for main,v in progs:
        c=cc(main); tot+=c; tp+=1; wp+=c>0
print(f'programs={tp} call_nodes={tot} programs_with_call={wp}')
assert tot>0 and wp>0
"""
    rc, out = run_py(py, code=code)
    return (rc == 0, out.splitlines()[-1] if out else f"exit={rc}")

def check_call_exec(py):
    code = """
import tsdrive, vtlib
from tsfuzz import build_font, NOAUTO
bad=tot=0
for sd in range(3):
    progs,gl,peaks,fpgm=tsdrive.drive(sd,20); ng=len(gl)
    with vtlib.temp_ttf('t_call-') as _path:
        build_font(_path,gl[0],npts=40,ng=ng,fpgm=fpgm,maxfdefs=80,maxstack=256,
                   maxstorage=20000,gprogs={i+1:gl[i] for i in range(ng)})
        for b in ('ftrun','ftrun2121'):
            vtlib.FTRUN='./'+b
            r,_=vtlib.run(_path,ppem=16,interp=35,flags=NOAUTO|0x80,gids=list(range(1,ng+1)))
            tot+=ng; bad+=sum(1 for (m,v),d in zip(progs,r) if d['err'] or d['pts'][0][0]!=v)
print(f'executions={tot} mismatches_or_errors={bad}')
assert bad==0 and tot>0
"""
    rc, out = run_py(py, code=code)
    return (rc == 0, out.splitlines()[-1] if out else f"exit={rc}")

def check_gpos_determinism(py):
    code = """
import random, gpos_test
outs=[]
for trial in range(2):
    random.seed(20261217); pd={}
    for _ in range(300):
        pd[(random.randint(1,60),random.randint(1,60))]=random.choice([-1000,-50,-1,1,25,300,32767,-32768])
    outs.append(gpos_test.run('small random',60,pd))
print('runs:',outs)
assert outs[0]==outs[1] and outs[0][0]==0 and outs[0][1]==0 and outs[0][2]>0
"""
    rc, out = run_py(py, code=code)
    return (rc == 0, out.splitlines()[-1] if out else f"exit={rc}")

def check_geo(py):
    rc, out = run_py(py, args=["geo_test.py", "0", "4"])
    cov = [l for l in out.splitlines() if "compared axis coords" in l]
    return (rc == 0 and bool(cov), f"exit={rc}; " + (cov[0] if cov else out[-200:]))

def check_pipe(py):
    rc, out = run_py(py, args=["pipe_check.py"])
    return (rc == 0, f"exit={rc}; " + out.replace("\n", " | "))


# --- Modify Profile prototype (I08) --------------------------------------
# Run modify/test_modify.py once and map its named checks onto M01-M10.
# Stage 3: gasp replace, a real 1000-UPEM font (NotoSans-Regular),
# XY_SCALE/2x2 synthetic composites, HarfBuzz (audit venv uharfbuzz)
# and OTS (kit/tools/ots-build ots-sanitize 9.2.0), and fvar input
# diagnosis are verified by named checks in the prototype test.
# XY_SCALE/2x2 and fvar use synthetic fonts (no such real font at hand);
# that limitation is stated in the check names, not hidden.
_modify_cache = None

def _modify_results(py):
    global _modify_cache
    if _modify_cache is not None:
        return _modify_cache
    # test_modify.py's recorded environment is the system python3
    # (fontTools 4.46.0); the kit venv python is for the patched kit.
    mpy = "/usr/bin/python3" if pathlib.Path("/usr/bin/python3").exists() else py
    r = subprocess.run([mpy, "test_modify.py"], cwd=MODIFY,
                       capture_output=True, text=True, timeout=300)
    checks = {}
    for line in (r.stdout + r.stderr).splitlines():
        for status in ("PASS", "FAIL"):
            if line.startswith(status + ": "):
                name = line[len(status) + 2:].split(" (")[0].strip()
                checks[name] = (status == "PASS", line.strip())
    summary = [l for l in r.stdout.splitlines() if " PASS, " in l]
    _modify_cache = (r.returncode, checks, summary[-1] if summary else "no summary")
    return _modify_cache

def modify_case(required, forced_fail=None):
    def fn(py):
        rc, checks, summary = _modify_results(py)
        missing = [n for n in required if n not in checks]
        failed = [n for n in required if n in checks and not checks[n][0]]
        ok = rc == 0 and not missing and not failed and forced_fail is None
        detail = f"modify/test_modify.py {summary}; required {len(required)-len(missing)-len(failed)}/{len(required)} PASS"
        if missing:
            detail += f"; missing={missing}"
        if failed:
            detail += f"; failed={failed}"
        if forced_fail:
            detail += f"; FAIL({forced_fail})"
        return (ok, detail)
    return fn

def check_stage2(cid):
    def fn(py):
        rc, out = run_py(py, args=["stage2_cases.py", cid])
        return (rc == 0, out.splitlines()[-1] if out else f"exit={rc}")
    return fn

def check_single(cid):
    # I06/I07: single-entry source cases (compile_source + FT).
    def fn(py):
        rc, out = run_py(py, args=["test_i06_i07_single_entry.py", cid])
        return (rc == 0, out.splitlines()[-2] if len(out.splitlines()) > 1
                else out)
    return fn

def check_stage4(cid):
    # Stage 4: source-driven reference checker (stage4_cases.py) fixing
    # the stage-3 re-audit defects for T07/H04/H05/H08.
    def fn(py):
        rc, out = run_py(py, args=["stage4_cases.py", cid])
        return (rc == 0, out.splitlines()[-1] if out else f"exit={rc}")
    return fn

def unimplemented(reason):
    return lambda py: (False, f"FAIL(unimplemented): {reason}")

# --- registry: (id, use, title, fn) --------------------------------------
CASES = [
    # kit hygiene I01-I05
    ("K01", "kit", "I02 絶対パス除去", check_no_abspath),
    ("K02", "kit", "I01 空結果で非0終了", check_exit_code),
    ("K03", "kit", "I03 GPOS決定性(seed先行)", check_gpos_determinism),
    ("K04", "kit", "I05 ジオメトリ比較範囲表示", check_geo),
    ("K05", "kit", "Phase2 pipe ppem8-64", check_pipe),
    # use 1: Turing-complete play (I06, D02, D04)
    ("T01", "turing", "D02/I04 関数呼出生成(到達可能)", check_call_gen),
    ("T02", "turing", "D02 呼出含む実機照合", check_call_exec),
    ("T03", "turing", "カウンタ/入れ子ループ/tape", check_stage2("T03")),
    ("T04", "turing", "素数判定/列挙", check_stage2("T04")),
    ("T05", "turing", "状態遷移(Rule110等)", check_stage2("T05")),
    ("T06", "turing", "D04 計算結果でグリフ変形観測", check_stage2("T06")),
    ("T07", "turing", "資源上限診断(Storage/呼出深度/命令数)", check_single("T07")),
    ("T08", "turing", "再帰TH019診断", check_single("T08")),
    # use 2: hinting (I07)
    ("H01", "hinting", "直線ステム/Phase2 ppem8-64", check_pipe),
    ("H02", "hinting", "直線輪郭ジオメトリfuzz(比較範囲付き)", check_geo),
    ("H03", "hinting", "曲線輪郭の極値合わせ", check_single("H03")),
    ("H04", "hinting", "微傾斜ステム抽出/しきい値外診断", check_single("H04")),
    ("H05", "hinting", "複合構造保持+幾何操作TH032", check_single("H05")),
    ("H06", "hinting", "when ppem帯域/DELTAP-SHPIX分割", check_single("H06")),
    ("H07", "hinting", "IUP未拘束点", check_stage2("H07")),
    ("H08", "hinting", "DoF不足/競合/曖昧抽出診断", check_single("H08")),
    # use 3: modify existing fonts (I08)
    ("M01", "modify", "無変更保持(unitsPerEm/保持テーブル生バイト/cmap/GPOS)", modify_case([
        "B04 unitsPerEm保持", "B04/B14 name バイト保持", "B04/B14 OS/2 バイト保持",
        "B04/B14 hhea バイト保持", "B04/B14 cmap バイト保持", "B04/B14 GPOS バイト保持",
        "B04/B14 GSUB バイト保持", "B04/B14 GDEF バイト保持", "B04/B14 kern バイト保持"])),
    ("M02", "modify", "Replaceモード(gasp含む)", modify_case([
        "B08 孤立参照ReplaceはTH073", "B08 Replace成功",
        "B08 gasp replace", "B08 gasp既定keep保持",
        "B08 gasp内容未指定はTH073"])),
    ("M03", "modify", "Keep+Append/オフセット配置", modify_case([
        "B10 BaseCVT", "B10 BaseStorage", "B10 BaseFDEF", "B09 cvt追加",
        "B10 maxStorage", "B10 maxFunctionDefs", "B11 prepにGS初期化",
        "B11 グリフ命令にGS初期化"])),
    ("M04", "modify", "非2048 UPEM cast/帯域", modify_case([
        "B06 cast 2048帰着", "B06 cast 1000UPEM", "B06 帯域", "B06 非2048計画",
        "B06 実在1000UPEM入力", "B06 実在1000UPEM保持・計画",
        "I08 FreeType受理(1000UPEM)"])),
    ("M05", "modify", "Phantom Points非混入", modify_case(["B07 実頂点数"])),
    ("M06", "modify", "複合フラグSCALE/XY_SCALE/2x2保持", modify_case([
        "B05 複合グリフ存在", "B05 複合フラグ保持",
        "B05 SCALE変換保持(合成)", "B05 SCALE生フラグ保持",
        "B05 XY_SCALE保持(合成)", "B05 2x2保持(合成)"])),
    ("M07", "modify", "maxp/チェックサム/loca再計算+OTS/HB/FT受理", modify_case([
        "B10 maxStorage", "B10 maxFunctionDefs", "B13 チェックサム",
        "B13 チェックサム(replace)", "B13 head.modified保持",
        "I08 FreeType受理(append)", "I08 FreeType受理(replace)",
        "I08 HarfBuzz整形一致(append)", "I08 OTS受理(append)"])),
    ("M08", "modify", "非対応形式(CFF/TTC/可変)診断", modify_case([
        "B01 OTTOはTH070", "B01 ttcfはTH070", "B01 wOF2はTH070",
        "B01 fvarはTH070"])),
    ("M09", "modify", "失敗時元ファイル不変", modify_case([
        "B15 入力不変(append)", "B15 入力不変(replace失敗)", "B15 部分出力なし",
        "B15 同一パスはTH073", "B15 入力不変(最終)"])),
    ("M10", "modify", "Storage[0]/stab共存診断", modify_case([
        "B12 stab共存不可はTH073", "B12 stab relocate"])),
]

# --- re-audit classification (stage3 + stage5 reports) ---
# Underlying reference checks may run green, but these do not yet
# demonstrate the acceptance criterion, so they count as FAIL.
AUDIT_FAIL = {}
# Valid reference-model confirmation, but not acceptance-level PASS.
AUDIT_REF = {}
# Same underlying run as a kit case; annotated so counts are not inflated.
DUPLICATE_OF = {"H01": "K05と同一実績の再掲", "H02": "K04と同一実績の再掲"}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    ap.add_argument("--python", default=str(VENV_PY) if VENV_PY.exists() else sys.executable)
    a = ap.parse_args()
    rows = []
    for cid, use, title, fn in CASES:
        if a.only and not cid.startswith(a.only):
            continue
        t0 = time.time()
        try:
            ok, detail = fn(a.python)
        except Exception as e:  # failure is failure
            ok, detail = False, f"FAIL(exception): {type(e).__name__}: {e}"
        if not ok:
            status = "FAIL"
        elif cid in AUDIT_FAIL:
            status = "FAIL"
            detail += f"; FAIL(再監査): {AUDIT_FAIL[cid]}"
        elif cid in AUDIT_REF:
            status = "PASS（参照モデル範囲）"
            detail += f"; 参照モデル範囲: {AUDIT_REF[cid]}"
        else:
            status = "PASS"
        if cid in DUPLICATE_OF:
            detail += f"; 注: {DUPLICATE_OF[cid]}"
        rows.append({"id": cid, "use": use, "title": title,
                     "status": status, "detail": detail,
                     "sec": round(time.time() - t0, 2)})
        print(f"{rows[-1]['status']} {cid} {title}: {detail}")
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "acceptance.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2))
    n_pass = sum(r['status'] == 'PASS' for r in rows)
    n_ref = sum(r['status'] == 'PASS（参照モデル範囲）' for r in rows)
    n_fail = sum(r['status'] == 'FAIL' for r in rows)
    md = ["# 受け入れテスト結果", "",
          f"- PASS: {n_pass} / PASS（参照モデル範囲）: {n_ref} / FAIL: {n_fail} / 全{len(rows)}件",
          "- 未実装・未対応・受け入れ条件を実証できていないものはFAILとして記録する(成功に見せない)。",
          "- PASS（参照モデル範囲）は参照モデル確認であり、受け入れPASSとは分けて数える"
          "(reports/stage3-acceptance-audit.md、reports/stage5-reaudit.md)。",
          "- 本結果はGA・凍結可能の宣言ではない。", "",
          "| ID | 用途 | ケース | 結果 | 詳細 |", "|---|---|---|---|---|"]
    md += [f"| {r['id']} | {r['use']} | {r['title']} | {r['status']} | {r['detail']} |" for r in rows]
    (RESULTS / "acceptance.md").write_text("\n".join(md) + "\n")
    print(f"\nPASS {n_pass} / PASS（参照モデル範囲） {n_ref} / FAIL {n_fail} / 全{len(rows)}件")
    sys.exit(1 if any(r["status"] == "FAIL" for r in rows) or not rows else 0)

if __name__ == "__main__":
    main()
