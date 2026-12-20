#!/usr/bin/env python3
"""compiler39: K05 残FAIL縮小 (系統A)。

Modify グリフ Phase 3 末尾の RestoreDefaultGS 欠落を是正した。

仕様5.3節3項(ii) は、当該グリフの Phase 3 に直接 `asm` が
1つ以上含まれる場合、Phase 3 完了直後 (Phase 4 開始直前) に
完全 Graphics State 復元列 RestoreDefaultGS (42バイト、現在
深度 d_cur に対し +1 ピーク、BytecodeLen/TH111 と
MaxExprStackDepth/TH102 算入) を自動挿入しなければならない
とする。Standalone (fullpath) は従来から出していたが、
Modify ソース経路は出していなかった (compiler38 で実測・
残FAILとして記録)。実測 (是正前): glyph replace の
ROFF+Align は 43バイトで GS_INIT 0回 (末尾 `7a 00 01 30 31`)、
keep-append でも追加部先頭の初期化列1回のみで、asm が変えた
loop/ZP/丸め/delta_base 等が when (Phase 4)・IP (Phase 5)・
IUP (Phase 6)・stab (Phase 7) へ漏れていた。解析側
(fullpath) は Phase 3 出口復元を前提に when/stab を恒等遷移
として扱っていたため、生成だけが前提と食い違う安全側でない
受理だった。

是正: GlyphProgram に asm_restore フラグ (既定 False) を追加し、
ソース経路が Phase 3 直接 asm のあるグリフへ立て、生成段が
Phase 3 断片末尾 (Phase 5 IP・when extra・IUP・stab より前)
へ GS_INIT を挿入する。直接 Program API の raw グリフと直接
Payload の命令列は出力指定そのものなので復元を足さず従来
バイトのまま (compiler38 の raw 関数/prep 裁定と同形。明示
asm_restore=True の場合のみ挿入する)。関数内 asm のみの
グリフ・asm 無しグリフは仕様どおり挿入しない (関数出口復元
で完結する)。[PreserveNativeOutlines] の SCANCTRL 再発行は
Modify 生成が同列自体を出さないため対象外である。

生成バイト変化は、Modify ソース経路で Phase 3 直接 asm を
含む対象グリフへの復元列42バイト挿入のみ。分類不変形
(Standalone 単独SHP1、Modify asm無し when、関数内 asm のみ、
直接 API raw) はハッシュ一致で固定する。compiler38 の
Modify 既定SHP1 ハッシュピンは直接 asm グリフのため本是正で
変わり、理由コメント付きで追随した。

残FAIL (本テストでは固定しない): 入口依存の単独 raw、
入口未証明経路の単独ブロック、SROUND下/同点ODD・EVEN、
ROUND/NROUND由来個数、非exact MUL/DIV、証明不能推移呼出
may合流、到達不能入れ子ブロック入口証明、動的点番号
Zone0計上、型証明不能WS[]、保持上限超過。tz_* と注釈なし
素通りは現裁定どおり FAIL 維持。
失敗は FAIL 明示・非0終了。
"""
from __future__ import annotations

import hashlib
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "kit" / "patched"))
import fullpath  # noqa: E402
import generate as gen  # noqa: E402
import modify_proto as mp  # noqa: E402
import source as srcmod  # noqa: E402
from fontTools.ttLib import TTFont  # noqa: E402

RESULTS: list[tuple[str, bool, str]] = []
ALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
         'HorizontalBar.Middle.AlignToGrid();')
MALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
          'Baseline.AlignToGrid();')
DEJAVU = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
ROFF = 'unsafe(AllowStackGlitch) { asm { ROFF[]; } }'
SHP1 = ('unsafe(AllowStackGlitch) { asm { PUSHB[0] 0; '
        'SHP[1]; } }')
ODD = ('unsafe(AllowStackGlitch) { asm { PUSHB[0] 100; ODD[]; '
       'PUSHB[0] 1; ADD[]; SLOOP[]; PUSHB[0] 0; SHP[1]; } }')
WHEN = ('when (ppem) { in 9..12 => '
        'Baseline.ShiftY(0.5.px); }')
STAB = ('stab { interval = 10.frames; select = All; '
        'stepping = Discrete; }')
REPLACE = {'glyph_instr': 'replace', 'prep': 'replace'}


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def modify(src, modes=None, **cfg_kw):
    cfg = mp.ModifyConfig(components=modes or {}, **cfg_kw)
    with tempfile.TemporaryDirectory() as td:
        out = str(Path(td) / 'out.ttf')
        try:
            srcmod.modify_source(DEJAVU, out, cfg, src)
        except Exception as e:  # noqa: BLE001
            return False, f'{type(e).__name__}: {e}', None
        return True, '', TTFont(out)


def glyph_bc(font, name='H'):
    return font['glyf'][name].program.getBytecode()


def main() -> int:
    # --- 棚卸し: Standalone は従来から Phase 3 末尾復元あり ---
    r = fullpath.compile_source(
        f'glyph("A") {{ {ROFF} {WHEN} {ALIGN} }}')
    bc = r.bytecode.get('A', b'')
    check("Standalone: Phase3末尾復元あり (従来)",
          r.codes == [] and bc.count(mp.GS_INIT) == 1
          and bc.index(b'\x7a') < bc.index(mp.GS_INIT)
          < bc.rindex(b'\x30\x31'),
          f"({r.codes}, len={len(bc)})")
    r = fullpath.compile_source(
        f'glyph("A") {{ {WHEN} {ALIGN} }}')
    bc = r.bytecode.get('A', b'')
    check("Standalone: asm無しは復元なし",
          r.codes == [] and bc.count(mp.GS_INIT) == 0,
          f"({r.codes}, len={len(bc)})")

    # --- Modify ソース: replace / keep-append とも復元挿入 ---
    # 是正前 replace は 43バイト・GS_INIT 0回だった。
    ok, detail, font = modify(
        f'glyph("H") {{ {ROFF} {MALIGN} }}', REPLACE)
    bc = glyph_bc(font) if ok else b''
    check("Modify replace: Phase3末尾復元",
          ok and len(bc) == 85 and bc.count(mp.GS_INIT) == 1
          and bc.index(b'\x7a') + 1 == bc.index(mp.GS_INIT)
          and bc.endswith(mp.GS_INIT + b'\x00\x01\x30\x31'),
          f"({detail}, len={len(bc)})")
    # 是正前 keep-append は先頭初期化列のみ (GS_INIT 1回・129B)。
    ok, detail, font = modify(f'glyph("H") {{ {ROFF} {MALIGN} }}')
    bc = glyph_bc(font) if ok else b''
    check("Modify keep-append: 先頭初期化+Phase3末尾復元",
          ok and len(bc) == 171 and bc.count(mp.GS_INIT) == 2
          and bc.index(b'\x7a') + 1 == bc.rindex(mp.GS_INIT),
          f"({detail}, len={len(bc)})")

    # when (Phase 4) より前に復元する (delta_base 等の漏れ防止)。
    for name, modes, want_gs in [('replace', REPLACE, 1),
                                 ('keep-append', {}, 2)]:
        ok, detail, font = modify(
            f'glyph("H") {{ {ROFF} {WHEN} {MALIGN} }}', modes)
        bc = glyph_bc(font) if ok else b''
        gs = bc.rindex(mp.GS_INIT) if bc else -1
        check(f"Modify {name}: 復元はwhenより前",
              ok and bc.count(mp.GS_INIT) == want_gs
              and bc.index(b'\x7a') < gs
              and bc[gs + 42:gs + 45] == b'\x00\x01\x00',
              f"({detail}, len={len(bc)})")

    # IP (Phase 5) より前に復元する。
    ok, detail, font = modify(
        'unsafe(RawPoints) glyph("H") { ' + ROFF + ' ' + MALIGN
        + ' raw_pt(3).InterpolateBetween(raw_pt(0), '
          'raw_pt(1)); }', REPLACE)
    bc = glyph_bc(font) if ok else b''
    check("Modify replace: 復元はIPより前",
          ok and bc.count(mp.GS_INIT) == 1
          and bc.index(mp.GS_INIT) + 42 < bc.index(b'\x39'),
          f"({detail}, len={len(bc)})")

    # stab (Phase 7、IUP 後) より前に復元する。
    ok, detail, font = modify(
        f'unsafe(AllowCorruptor) glyph("H") '
        f'{{ {ROFF} {STAB} {MALIGN} }}',
        stab_host_time='relocate')
    bc = glyph_bc(font) if ok else b''
    check("Modify keep-append: 復元はIUP/stabより前",
          ok and bc.count(mp.GS_INIT) == 2
          and bc.index(b'\x7a') + 1 == bc.rindex(mp.GS_INIT)
          < bc.index(b'\x30\x31', bc.rindex(mp.GS_INIT)),
          f"({detail}, len={len(bc)})")

    # 複数 asm ブロックでも復元は Phase 3 末尾に1回だけ。
    ok, detail, font = modify(
        f'glyph("H") {{ {ROFF} {ROFF} {MALIGN} }}', REPLACE)
    bc = glyph_bc(font) if ok else b''
    check("Modify replace: 複数asmでも復元1回",
          ok and bc.count(mp.GS_INIT) == 1,
          f"({detail}, len={len(bc)})")
    # 条件付き asm でも無条件に Phase 3 末尾で復元する。
    ok, detail, font = modify(
        'glyph("H") { compute { var a: int = 1; '
        f'if (a == 1) {{ {ROFF} }} }} {MALIGN} }}', REPLACE)
    bc = glyph_bc(font) if ok else b''
    check("Modify replace: 条件付きasmでも復元",
          ok and bc.count(mp.GS_INIT) == 1
          and bc.index(b'\x7a') < bc.index(mp.GS_INIT),
          f"({detail}, len={len(bc)})")
    # 空 asm でも直接 asm として復元する (Standalone と同形)。
    ok, detail, font = modify(
        'unsafe(IgnoreDof) glyph("H") '
        '{ unsafe(AllowStackGlitch) { asm { } } }', REPLACE)
    bc = glyph_bc(font) if ok else b''
    check("Modify replace: 空asmでも復元",
          ok and len(bc) == 49 and bc.count(mp.GS_INIT) == 1,
          f"({detail}, len={len(bc)})")

    # --- 仕様が要求しない経路には挿入しない ---
    # 関数内 asm のみ: 関数入口/出口復元で完結し、グリフ側は
    # keep-append 先頭初期化列のみ (分類・バイト不変)。
    ok, detail, font = modify(
        f'fpgm {{ fn f() -> int {{ {ROFF} return 1; }} }} '
        f'glyph("H") {{ compute {{ var y: int = f(); }} '
        f'{MALIGN} }}')
    bc = glyph_bc(font) if ok else b''
    got = hashlib.sha256(bc).hexdigest()
    check("Modify: 関数内asmのみはグリフ復元なし・不変",
          ok and len(bc) == 134 and bc.count(mp.GS_INIT) == 1
          and got.startswith('d290b1c7f15cc546'),
          f"({detail}, {got[:12]}…)")
    # asm 無し when: 先頭初期化列のみ (バイト不変)。
    ok, detail, font = modify(f'glyph("H") {{ {WHEN} {MALIGN} }}')
    bc = glyph_bc(font) if ok else b''
    got = hashlib.sha256(bc).hexdigest()
    check("Modify: asm無しwhenは復元なし・不変",
          ok and len(bc) == 196 and bc.count(mp.GS_INIT) == 1
          and got.startswith('789f270e28f9ad93'),
          f"({detail}, {got[:12]}…)")
    # prep 内 asm のみ: prep 末尾復元 (compiler38) で完結し、
    # グリフ側へは挿入しない。
    ok, detail, font = modify(
        f'prep {{ {ROFF} }} glyph("H") {{ {MALIGN} }}')
    bc = glyph_bc(font) if ok else b''
    prep = font['prep'].program.getBytecode() if ok else b''
    check("Modify: prep内asmのみはグリフ復元なし",
          ok and bc.count(mp.GS_INIT) == 1
          and prep.count(mp.GS_INIT) >= 1,
          f"({detail}, glyph GSx{bc.count(mp.GS_INIT)})")
    # glyph keep は対象命令と競合して TH073 (生成自体が無い)。
    ok, detail, _font = modify(
        f'glyph("H") {{ {ROFF} {MALIGN} }}',
        {'glyph_instr': 'keep'})
    check("Modify glyph keep: TH073維持",
          not ok and 'TH073' in detail, f"({detail})")

    # --- 分類維持: TH115 形は TH115 のまま、受理形は受理 ---
    for name, src, modes, want_ok in [
            ('ROFF後ODDリーク',
             f'glyph("H") {{ {ROFF} {ODD} {MALIGN} }}', {}, False),
            ('単独ODD受理',
             f'glyph("H") {{ {ODD} {MALIGN} }}', {}, True),
            ('prepKeep_glyphReplace_SHP1',
             f'glyph("H") {{ {SHP1} {MALIGN} }}',
             {'prep': 'keep', 'glyph_instr': 'replace'}, False)]:
        ok, detail, _font = modify(src, modes)
        check(f"分類維持: {name}",
              ok == want_ok and (want_ok or 'TH115' in detail),
              f"({detail})")

    # --- 直接 Program API / 直接 Payload: 従来バイトのまま ---
    font_in = mp.open_input(DEJAVU)
    gp = gen.GlyphProgram(unicode_cp=0x48,
                          scalar_stmts=[('raw', b'\x7a')],
                          ignore_dof=True)
    g = gen.generate_payload(font_in, mp.ModifyConfig(),
                             gen.Program(glyphs=[gp]))
    bc = list(g.payload.glyph_instr.values())[0]
    got = hashlib.sha256(bc).hexdigest()
    check("直接API raw: 復元なし・従来バイト不変",
          bc == bytes.fromhex('0000017a00013031')
          and got.startswith('df1c00881cb509ed'),
          f"({got[:12]}…)")
    # 明示 asm_restore=True の場合のみ挿入する。
    gp = gen.GlyphProgram(unicode_cp=0x48,
                          scalar_stmts=[('raw', b'\x7a')],
                          ignore_dof=True, asm_restore=True)
    g = gen.generate_payload(font_in, mp.ModifyConfig(),
                             gen.Program(glyphs=[gp]))
    bc = list(g.payload.glyph_instr.values())[0]
    check("直接API asm_restore明示: 復元挿入",
          len(bc) == 50 and bc.count(mp.GS_INIT) == 1
          and bc.index(b'\x7a') + 1 == bc.index(mp.GS_INIT),
          f"(len={len(bc)})")
    # フラグ単独 (scalar 無し) でも空操作対象に落とさず出す。
    gp = gen.GlyphProgram(unicode_cp=0x48, ignore_dof=True,
                          asm_restore=True)
    g = gen.generate_payload(font_in, mp.ModifyConfig(),
                             gen.Program(glyphs=[gp]))
    bc = list(g.payload.glyph_instr.values())[0]
    check("直接API asm_restore単独: 復元列生成",
          len(bc) == 49 and bc.count(mp.GS_INIT) == 1,
          f"(len={len(bc)})")
    # 不正なフラグ型は TH073。
    gp = gen.GlyphProgram(unicode_cp=0x48, ignore_dof=True,
                          asm_restore=1)
    try:
        gen.generate_payload(font_in, mp.ModifyConfig(),
                             gen.Program(glyphs=[gp]))
        detail = '受理された'
    except Exception as e:  # noqa: BLE001
        detail = str(e)
    check("直接API asm_restore非bool: TH073",
          'TH073' in detail, f"({detail})")
    # 直接 Payload の命令列は指定そのまま (復元を足さない)。
    gid_h = font_in.getGlyphOrder().index('H')
    with tempfile.TemporaryDirectory() as td:
        out = str(Path(td) / 'out.ttf')
        mp.modify_file(DEJAVU, out,
                       mp.ModifyConfig(components=REPLACE),
                       mp.Payload(glyph_instr={gid_h: b'\x7a\x30\x31'}))
        bc = glyph_bc(TTFont(out))
    check("直接Payload: 指定バイト不変",
          bc == b'\x7a\x30\x31', f"(len={len(bc)})")

    # --- peak / 資源算定への算入 ---
    # 残余深度1の raw の後では復元列が +1 ピークになる。
    for flag, want_ok in [(False, True), (True, False)]:
        gp = gen.GlyphProgram(
            unicode_cp=0x48,
            scalar_stmts=[('raw', b'\xb0\x01')],
            ignore_dof=True, asm_restore=flag)
        try:
            g = gen.generate_payload(
                font_in, mp.ModifyConfig(),
                gen.Program(glyphs=[gp], max_stack=1))
            ok, detail = True, f"peak={g.static_stack_peak}"
        except Exception as e:  # noqa: BLE001
            ok, detail = False, str(e)
        check(f"peak算入: asm_restore={flag} max_stack=1",
              ok == want_ok and (want_ok or 'TH073' in detail),
              f"({detail})")
    gp = gen.GlyphProgram(unicode_cp=0x48,
                          scalar_stmts=[('raw', b'\xb0\x01')],
                          ignore_dof=True, asm_restore=True)
    g = gen.generate_payload(font_in, mp.ModifyConfig(),
                             gen.Program(glyphs=[gp], max_stack=2))
    check("peak算入: 残余1+復元で静的ピーク2",
          g.static_stack_peak == 2 and g.payload.max_stack == 2,
          f"(peak={g.static_stack_peak})")

    # 命令長: 復元42バイト込みで TH111 境界ちょうどは受理、
    # 1バイト超は TH111 (geo 列7バイト + raw + 復元42)。
    for n, want in [(65486, ''), (65487, 'TH111')]:
        gp = gen.GlyphProgram(
            unicode_cp=0x48,
            scalar_stmts=[('raw', b'\x01' * n)],
            ignore_dof=True, asm_restore=True)
        try:
            g = gen.generate_payload(
                font_in, mp.ModifyConfig(components=REPLACE),
                gen.Program(glyphs=[gp]))
            bc = list(g.payload.glyph_instr.values())[0]
            detail = f"len={len(bc)}"
            ok = len(bc) == 65535
        except Exception as e:  # noqa: BLE001
            detail, ok = str(e), want in str(e)
        check(f"長さ算入 replace raw={n}", ok, f"({detail})")
    # keep-append: 既存 + 先頭初期化42 + 追加部 (復元込み) で
    # TH113 境界ちょうどは受理、1バイト超は TH113。
    existing = len(font_in['glyf']['H'].program.getBytecode())
    fit = 65535 - existing - 42 - 49  # raw 長 (geo7+復元42=49)
    for n, want in [(fit, ''), (fit + 1, 'TH113')]:
        gp = gen.GlyphProgram(
            unicode_cp=0x48,
            scalar_stmts=[('raw', b'\x01' * n)],
            ignore_dof=True, asm_restore=True)
        try:
            gen.generate_payload(font_in, mp.ModifyConfig(),
                                 gen.Program(glyphs=[gp]))
            detail, ok = '受理', want == ''
        except Exception as e:  # noqa: BLE001
            detail, ok = str(e), want in str(e)
        check(f"長さ算入 keep-append raw={n}", ok, f"({detail})")
    # maxSizeOfInstructions へ復元込み長さが反映される。
    with tempfile.TemporaryDirectory() as td:
        out = str(Path(td) / 'out.ttf')
        gp = gen.GlyphProgram(
            unicode_cp=0x48,
            scalar_stmts=[('raw', b'\x01' * 1000)],
            ignore_dof=True, asm_restore=True)
        gen.modify_generated(
            DEJAVU, out, mp.ModifyConfig(components=REPLACE),
            gen.Program(glyphs=[gp]))
        font = TTFont(out)
        bc = glyph_bc(font)
        check("maxSize算入: 復元込み命令長",
              len(bc) == 1049
              and font['maxp'].maxSizeOfInstructions == 1049,
              f"(len={len(bc)}, "
              f"maxSize={font['maxp'].maxSizeOfInstructions})")

    # --- 分類不変形のハッシュ一致 (Standalone) ---
    r = fullpath.compile_source(f'glyph("A") {{ {SHP1} {ALIGN} }}')
    got = hashlib.sha256(r.font_bytes or b'').hexdigest()
    check("font_bytes: Standalone単独SHP1不変",
          r.codes == [] and got.startswith('a3b67c187929913b'),
          f"({r.codes}, {got[:12]}…)")
    # Modify 既定SHP1 は直接 asm グリフのため復元挿入で変わる
    # (是正そのもの。compiler38 ピン 14576c5a… から追随)。
    ok, detail, font = modify(f'glyph("H") {{ {SHP1} {MALIGN} }}')
    bc = glyph_bc(font) if ok else b''
    got = hashlib.sha256(bc).hexdigest()
    check("Modify既定SHP1: 復元挿入後の命令列",
          ok and len(bc) == 173 and bc.count(mp.GS_INIT) == 2
          and got.startswith('36355e63d8f19f02'),
          f"({detail}, {got[:12]}…)")

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
