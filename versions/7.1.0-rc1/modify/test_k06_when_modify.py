#!/usr/bin/env python3
"""K06 Modify when 正規形テスト (仕様5.4(5))。

- EdgeRef 多頂点: 帯域内 DELTAP は最大127 (arg, pt) ペアバッチ、
  昇格/帯域外 SHPIX は計画 s_tmp への事前格納 + 最大254頂点
  SLOOP バッチ。単頂点は従来形。
- s_tmp は storage_plan の計画 shift スロットを使い、計画が
  無ければ TH073 (逐次割当・既存スロット踏みをしない)。
  純帯域内 DELTAP / 単頂点 / ゼロ変位はスロットを確保しない。
- ソース経路の when は1アクション=1 when_pts 点集合opで
  渡り (K06 round7、束ね推定廃止)、警告
  (TH203/TH206/TH237) は操作ごとに多重度を保持してコード順に
  並ぶ (検証段伝播分との二重計上なし)。直接APIの単頂点
  when 列は束ねられず各々1操作である。

失敗は FAIL 明示・非0終了。GA/完了宣言はしない。
"""
from __future__ import annotations

import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "kit" / "patched"))
import generate as gen
import modify_proto as mp
import source as srcmod
import stackpeak as sp
import vtlib

RESULTS = []
DEJAVU = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BASE_OPS = [("align", ("stem", "Leftmost")), ("align", ("edge", "Baseline"))]
BASELINE_PTS = [6, 7, 10, 11]     # DejaVu H の Baseline 構成頂点


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def decode(code):
    """when 断片の最小スタックシミュレーション。
    (peak, events, 残余スタック) を返す。"""
    stack, peak, events, i = [], 0, [], 0

    def push(v):
        nonlocal peak
        stack.append(v)
        peak = max(peak, len(stack))

    while i < len(code):
        b = code[i]
        i += 1
        if 0xB0 <= b <= 0xB7:                    # PUSHB
            for _ in range(b - 0xB0 + 1):
                push(code[i])
                i += 1
        elif 0xB8 <= b <= 0xBF:                  # PUSHW
            for _ in range(b - 0xB8 + 1):
                push(int.from_bytes(code[i:i + 2], "big", signed=True))
                i += 2
        elif b in (0x5D, 0x71, 0x72):            # DELTAP1..3
            k = stack.pop()
            pairs = [(stack[-2 * (j + 1)], stack[-2 * j - 1])
                     for j in range(k)]
            del stack[-2 * k:]
            events.append(("DELTAP", b, pairs))
        elif b == 0x17:                          # SLOOP
            events.append(("SLOOP", stack.pop()))
        elif b == 0x38:                          # SHPIX
            disp = stack.pop()
            loops = [e[1] for e in events if e[0] == "SLOOP"]
            cnt = loops[-1] if loops and events[-1][0] != "SHPIX" else 1
            pts = stack[-cnt:]
            del stack[-cnt:]
            events.append(("SHPIX", list(pts), disp))
        elif b == 0x42:                          # WS
            val = stack.pop()
            events.append(("WS", stack.pop(), val))
        elif b == 0x43:                          # RS
            slot = stack.pop()
            push(("RS", slot))
            events.append(("RS", slot))
        elif b in (0x60, 0x61, 0x62):            # ADD/SUB/MUL
            y, x = stack.pop(), stack.pop()
            push({0x60: x + y, 0x61: x - y, 0x62: x * y}[b])
        elif b == 0x4B:                          # MPPEM
            push(("MPPEM",))
            events.append(("MPPEM",))
        elif b in (0x51, 0x53, 0x5A, 0x5B):      # LTEQ/GTEQ/AND/OR
            stack.pop()
            stack.pop()
            push(("cond",))
            events.append(("op", b))
        elif b in (0x00, 0x01, 0x58, 0x59):      # SVTCA/IF/EIF
            if b == 0x58:
                stack.pop()
            events.append(("op", b))
        else:
            raise AssertionError(f"想定外 opcode {b:#x}")
    return peak, events, stack


# --- 正規形バイトコード (単体) ------------------------------------------------

def test_canonical_fragments():
    pts = list(range(300))
    # DELTAP: 300頂点 x 48ppem、帯域ごとに最大127ペア
    code, warn, used = gen.when_code_pts(pts, 0, [(9, 56)], 32, s_tmp=7)
    peak, events, stack = decode(code)
    deltap = [e for e in events if e[0] == "DELTAP"]
    pairs = [p for e in deltap for p in e[2]]
    want = set()
    for ppem in range(9, 57):
        band = 0 if ppem <= 24 else 1 if ppem <= 40 else 2
        want |= {(((ppem - (9 + 16 * band)) << 4) | 11, pt) for pt in pts}
    check("DELTAP 127ペアバッチ",
          peak == 255 and not stack and not warn and not used
          and all(len(e[2]) <= 127 for e in deltap)
          and len(pairs) == 300 * 48 and set(pairs) == want
          and [e[1] for e in deltap] == sorted(e[1] for e in deltap),
          f"(batches={len(deltap)} peak={peak})")
    r = sp.analyze_stack_peak(code)
    check("DELTAP バッチ stackpeak 残余なし",
          r.peak == 255 and r.regions[0].exit_depth == (0, 0)
          and not r.warnings, f"({r.peak} {r.regions[0].exit_depth})")

    # 昇格 SHPIX: s_tmp 事前格納1回 + 254/46 バッチ、RS 読み出し
    code, warn, used = gen.when_code_pts(pts, 0, [(9, 56)], 36, s_tmp=7)
    peak, events, stack = decode(code)
    shpix = [e for e in events if e[0] == "SHPIX"]
    check("昇格SHPIX s_tmp+254バッチ",
          peak == 255 and not stack and warn == ["TH237"] and used
          and [e for e in events if e[0] == "WS"] == [("WS", 7, 36)]
          and events.index(("WS", 7, 36)) < events.index(shpix[0])
          and [len(e[1]) for e in shpix] == [254, 46]
          and [pt for e in shpix for pt in e[1]] == pts
          and all(e[2] == ("RS", 7) for e in shpix),
          f"(batches={[len(e[1]) for e in shpix]} peak={peak})")

    # 帯域外分割: 帯域内 DELTAP 残留 + 帯域外だけ条件付き SHPIX
    code, warn, used = gen.when_code_pts(pts, 1, [(8, 60)], 32, s_tmp=7)
    peak, events, stack = decode(code)
    check("帯域外分割 DELTAP+SHPIX",
          peak == 255 and not stack and warn == ["TH206"] and used
          and len([p for e in events if e[0] == "DELTAP"
                   for p in e[2]]) == 300 * 48
          and [len(e[1]) for e in events if e[0] == "SHPIX"] == [254, 46]
          and [e for e in events if e[0] == "WS"] == [("WS", 7, 32)]
          and ("op", 0x58) in events,
          f"(peak={peak} warn={warn})")

    # 全域昇格は無条件 (MPPEM/IF なし)、TH206+TH237 コード順
    code, warn, used = gen.when_code_pts(
        [1, 2], 0, [(1, 65535)], 36, s_tmp=7)
    _peak, events, stack = decode(code)
    check("全域昇格は無条件+警告順序",
          not stack and warn == ["TH206", "TH237"] and used
          and not [e for e in events if e[0] == "MPPEM"]
          and ("op", 0x58) not in events,
          f"(warn={warn} events={events})")

    # 複数区間の帯域外条件は OR 結合
    code, warn, _used = gen.when_code_pts(
        [1, 2], 0, [(1, 8), (57, 100)], 32, s_tmp=7)
    _peak, events, stack = decode(code)
    check("複数帯域外区間はOR条件",
          not stack and warn == ["TH206"]
          and ("op", 0x5B) in events
          and len([e for e in events if e[0] == "SHPIX"]) == 1,
          f"(warn={warn})")

    # 単頂点は従来形: s_tmp/SLOOP なし、警告は操作ごとに1回
    code, warn, used = gen.when_code_pts(
        [3], 0, [(1, 8), (57, 100)], 36)
    _peak, events, stack = decode(code)
    check("単頂点は従来形",
          not stack and warn == ["TH206", "TH237"] and not used
          and not [e for e in events
                    if e[0] in ("WS", "RS", "SLOOP")]
          and [e for e in events if e[0] == "SHPIX"]
          == [("SHPIX", [3], 36)] * 2,
          f"(warn={warn})")

    # ゼロ変位・空区間は命令も s_tmp も要らない
    check("ゼロ変位多頂点は無命令",
          gen.when_code_pts(pts, 0, [(8, 60)], 0) == (b"", [], False))
    check("空区間はTH235",
          gen.when_code_pts(pts, 0, [(20, 10)], 32)
          == (b"", ["TH235"], False))

    # 計画スロットが無い多頂点 SHPIX は TH073 (逐次割当しない)
    for label, intervals, disp in ((("帯域外", [(8, 60)], 32)),
                                   ("昇格", [(9, 56)], 36)):
        try:
            gen.when_code_pts(pts, 0, intervals, disp)
        except mp.ModifyError as e:
            check(f"s_tmp計画なし{label}はTH073", e.code == "TH073",
                  f"({e.code})")
        else:
            check(f"s_tmp計画なし{label}はTH073", False, "(エラーなし)")


# --- 計画スロット・警告多重度 (直接 API) ---------------------------------------

def generate(tmp, name, ops):
    src = tmp / "in.ttf"
    if not src.exists():
        shutil.copy(DEJAVU, src)
    return gen.modify_generated(
        src, tmp / f"{name}.ttf", mp.ModifyConfig(),
        gen.Program(glyphs=[gen.GlyphProgram(0x48, ops=ops)]))


def test_plan_and_warnings(tmp):
    # 帯域外 EdgeRef: 計画 shift スロットを確保・使用し計画範囲内
    g = generate(tmp, "edge-out",
                 BASE_OPS + [("when_edge", "Baseline", [(8, 20)], 32)])
    slot = g.storage_plan.shift_slots.get(0)
    check("帯域外EdgeRefは計画s_tmp使用",
          slot is not None and slot in g.used_slots
          and g.storage_plan.base_storage <= slot
          < g.storage_plan.total_storage
          and g.warnings == ["TH206"] and g.payload.new_storage >= 1,
          f"(slot={slot} used={sorted(g.used_slots)} "
          f"range=[{g.storage_plan.base_storage},"
          f"{g.storage_plan.total_storage}) warn={g.warnings})")

    # when_pts 点集合 (ソース経路形式、K06 round7) は
    # when_edge と同一生成
    g2 = generate(tmp, "pts-out", BASE_OPS + [
        ("when_pts", BASELINE_PTS, 1, [(8, 20)], 32)])
    check("when_ptsはEdgeRefと同一生成",
          g2.payload.glyph_instr == g.payload.glyph_instr
          and g2.warnings == g.warnings
          and g2.storage_plan.shift_slots == g.storage_plan.shift_slots,
          f"(warn={g2.warnings} shift={g2.storage_plan.shift_slots})")

    # 純帯域内 DELTAP はスロット確保なし、ピークは127ペア換算
    g = generate(tmp, "edge-in",
                 BASE_OPS + [("when_edge", "Baseline", [(9, 56)], 32)])
    check("帯域内EdgeRefはs_tmp確保なし",
          g.storage_plan.shift_slots == {} and g.warnings == []
          and g.static_stack_peak == 129,   # 4頂点x16ppem=64ペア
          f"(shift={g.storage_plan.shift_slots} "
          f"peak={g.static_stack_peak})")

    # 昇格 EdgeRef はスロット確保、単頂点昇格は確保なし
    g = generate(tmp, "edge-promoted",
                 BASE_OPS + [("when_edge", "Baseline", [(9, 56)], 36)])
    check("昇格EdgeRefは計画s_tmp使用",
          0 in g.storage_plan.shift_slots
          and g.storage_plan.shift_slots[0] in g.used_slots
          and g.warnings == ["TH237"],
          f"(shift={g.storage_plan.shift_slots} warn={g.warnings})")
    g = generate(tmp, "single-promoted",
                 BASE_OPS + [("when", 0, 0, [(9, 56)], 36)])
    check("単頂点昇格はs_tmp確保なし",
          g.storage_plan.shift_slots == {} and g.warnings == ["TH237"],
          f"(shift={g.storage_plan.shift_slots} warn={g.warnings})")

    # shift_pts と when は同一計画スロットを共用する
    g = generate(tmp, "share-slot", BASE_OPS + [
        ("shift_pts", [0, 1], 0, 32),
        ("when_edge", "Baseline", [(9, 56)], 36)])
    check("shiftとwhenはs_tmp共用",
          len(g.storage_plan.shift_slots) == 1
          and g.storage_plan.shift_slots[0] in g.used_slots
          and g.payload.new_storage == 1,
          f"(shift={g.storage_plan.shift_slots} "
          f"new_storage={g.payload.new_storage})")

    # 警告多重度: 操作ごとに保持、コード順安定
    g = generate(tmp, "warn-out-x2", BASE_OPS + [
        ("when_edge", "Baseline", [(8, 20)], 32)] * 2)
    check("TH206多重度保持 (x2)",
          g.warnings == ["TH203", "TH206", "TH206"],
          f"({g.warnings})")
    g = generate(tmp, "warn-in-x3", BASE_OPS + [
        ("when_edge", "Baseline", [(9, 20)], 32)] * 3)
    check("TH203多重度保持 (x2)",
          g.warnings == ["TH203", "TH203"], f"({g.warnings})")
    # K06 round7: 点集合は when_pts 1操作で明示する。繰り返しは
    # 2操作として警告多重度を保つ (旧: 点展開列の束ね推定)。
    g = generate(tmp, "warn-pts-x2", BASE_OPS + [
        ("when_pts", BASELINE_PTS, 1, [(8, 20)], 32)] * 2)
    check("when_pts繰り返しも操作ごと警告",
          g.warnings == ["TH203", "TH206", "TH206"],
          f"({g.warnings})")
    # 別々の単頂点 when は同条件・連続でも束ねられない:
    # 各操作が TH206 を出し、s_tmp も確保しない (単頂点形)。
    g = generate(tmp, "warn-singles-not-bundled", BASE_OPS + [
        ("when", pt, 1, [(8, 20)], 32) for pt in BASELINE_PTS])
    check("単頂点列は束ねない (警告x4・s_tmpなし)",
          g.warnings == ["TH206"] * 4
          and g.storage_plan.shift_slots == {},
          f"({g.warnings} shift={g.storage_plan.shift_slots})")
    g = generate(tmp, "warn-single-x2", BASE_OPS + [
        ("when", 0, 0, 8, 20, 32), ("when", 0, 0, 8, 20, 32)])
    check("単頂点も警告多重度保持",
          g.warnings == ["TH203", "TH206", "TH206"],
          f"({g.warnings})")


# --- ソース経路 (検証段警告との二重計上なし) -----------------------------------

def test_source_path(tmp):
    def run(name, body):
        text = ('glyph("H") { VerticalPair.Leftmost.AlignToGrid(); '
                f'Baseline.AlignToGrid(); {body} }}')
        return srcmod.modify_source(
            DEJAVU, tmp / f"{name}.ttf", mp.ModifyConfig(), text)

    g = run("src-out-x2",
            'when (ppem) { in 8..20 => Baseline.ShiftY(0.5.px); } '
            'when (ppem) { in 8..20 => Baseline.ShiftY(0.5.px); }')
    check("ソース2ブロック警告多重度 (二重計上なし)",
          g.warnings == ["TH203", "TH206", "TH206"]
          and 0 in g.storage_plan.shift_slots,
          f"(warn={g.warnings} shift={g.storage_plan.shift_slots})")
    g = run("src-in-x3",
            'when (ppem) { in 9..20 => Baseline.ShiftY(0.5.px); } ' * 3)
    check("ソースTH203多重度",
          g.warnings == ["TH203", "TH203"]
          and g.storage_plan.shift_slots == {},
          f"(warn={g.warnings})")
    g = run("src-promoted",
            'when (ppem) { in 9..56 => Baseline.ShiftY(0.5625.px); }')
    check("ソース昇格EdgeRefは計画s_tmp",
          g.warnings == ["TH237"]
          and g.storage_plan.shift_slots.get(0) in g.used_slots,
          f"(warn={g.warnings} shift={g.storage_plan.shift_slots})")


# --- 実機照合 -------------------------------------------------------------------

def run_gid(path, gid, ppem, binary="ftrun"):
    vtlib.FTRUN = str(Path(__file__).parent.parent
                      / "kit" / "patched" / binary)
    r, _ = vtlib.run(str(path), ppem=ppem, interp=35,
                     flags=vtlib.NOAUTO | 0x80, gids=(gid,))
    return r[0]


def test_freetype(tmp):
    base = generate(tmp, "ft-base", BASE_OPS)
    gid = base.glyph_gids[0x48]
    cases = (
        # (名前, ops, ppem, 期待dy) 帯域外 ppem8 は SHPIX 経路
        ("帯域外SHPIX", [("when_edge", "Baseline", [(8, 20)], 32)],
         8, 32),
        ("帯域内DELTAP", [("when_edge", "Baseline", [(8, 20)], 32)],
         16, 32),
        ("区間外無変位", [("when_edge", "Baseline", [(8, 20)], 32)],
         21, 0),
        ("昇格SHPIX", [("when_edge", "Baseline", [(9, 56)], 36)],
         16, 36),
    )
    for name, ops, ppem, want in cases:
        out = tmp / f"ft-{name}.ttf"
        g = gen.modify_generated(
            tmp / "in.ttf", out, mp.ModifyConfig(),
            gen.Program(glyphs=[gen.GlyphProgram(
                0x48, ops=BASE_OPS + ops)]))
        for binary in ("ftrun", "ftrun2121"):
            d0 = run_gid(tmp / "ft-base.ttf", gid, ppem, binary)
            d1 = run_gid(out, gid, ppem, binary)
            dys = [d1["pts"][pt][1] - d0["pts"][pt][1]
                   for pt in BASELINE_PTS]
            check(f"FreeType {name} {binary} ppem{ppem}",
                  d1["err"] == 0
                  and all(abs(dy - want) <= 8 for dy in dys),
                  f"(err={d1['err']} dys={dys} want~{want} "
                  f"warn={g.warnings})")


def main():
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        for name, fn in (
                ("test_canonical_fragments", test_canonical_fragments),
                ("test_plan_and_warnings",
                 lambda: test_plan_and_warnings(tmp)),
                ("test_source_path", lambda: test_source_path(tmp)),
                ("test_freetype", lambda: test_freetype(tmp))):
            try:
                fn()
            except Exception as e:  # noqa: BLE001
                check(name, False, f"(例外 {type(e).__name__}: {e})")
    passed = sum(1 for _n, ok in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
