#!/usr/bin/env python3
"""compiler8: UNINTEGRATED 3件への実質前進の固定テスト。

1) Modify 直接 API: Program(strict_types=True) オプトインで型注釈
   必須化 (無注釈単位不一致の素通りは strict 時に限り閉じる。
   既定は従来どおり素通り = 残FAIL を明示固定)。
2) stab select=All: 偶奇生成を長除算からビット減算列へ替えた
   推定係数 (軸 3650->2700、振幅0/巨大 2450->1520) と完走境界
   (Discrete 184、Continuous k=10 r=5 で 68、k=1e9+7 r=k/3 で 19)
   の推定側境界。実測対応は test_k06_round2/round3/round7。
   実行命令数は依然 O(P) で上限超えは切り捨て (残FAIL)。
3) Modify 表合成: compile_entry_unified が両プロファイルの入口
   結果型を EntryResult へ統一 (合成コード自体は modify/ のまま、
   直接 Program API は入口を迂回する = 残FAIL)。

失敗は FAIL 明示・非0終了。GA/凍結/完了宣言はしない。
"""
from __future__ import annotations

import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "kit" / "patched"))
import fullpath                       # noqa: E402
import generate as gen                # noqa: E402
import modify_proto as mp             # noqa: E402
import source as srcmod               # noqa: E402

DEJAVU = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT = mp.open_input(DEJAVU)
OPS = [("align", ("stem", "Leftmost")), ("align", ("edge", "Baseline"))]
RESULTS: list[tuple[str, bool, str]] = []


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def base(**kw) -> gen.Program:
    p = gen.Program(glyphs=[gen.GlyphProgram(0x48, ops=list(OPS))],
                    cvt=[200])
    for k, v in kw.items():
        setattr(p, k, v)
    return p


def expect_ok(name: str, prog):
    try:
        g = gen.generate_payload(FONT, mp.ModifyConfig(), prog)
    except Exception as e:  # noqa: BLE001
        check(name, False, f"(例外 {type(e).__name__}: {e})")
        return None
    check(name, True, f"(warnings={g.warnings})")
    return g


def expect_error(name: str, code: str, prog) -> None:
    try:
        gen.generate_payload(FONT, mp.ModifyConfig(), prog)
    except mp.ModifyError as e:
        check(name, e.code == code, f"({e.code}: {e.message})")
    except Exception as e:  # noqa: BLE001
        check(name, False, f"(想定外例外 {type(e).__name__}: {e})")
    else:
        check(name, False, "(エラーにならなかった)")


def rect(p: int):
    pts = []
    per = p // 4
    for i in range(per):
        pts.append((100 + 400 * i // per, 0, 1))
    for i in range(per):
        pts.append((500, 700 * i // per, 1))
    for i in range(per):
        pts.append((500 - 400 * i // per, 700, 1))
    for i in range(per):
        pts.append((100, 700 - 700 * i // per, 1))
    return [pts]


def main() -> int:
    # --- 1) strict_types ---
    unannotated = [("decl", "a", ("lit", 100)),
                   ("decl", "b", ("bin", "+", ("var", "a"),
                                  ("lit", 10)))]
    expect_ok("残FAIL(意図的受理): 既定では無注釈不一致が素通り",
              base(prep_stmts=list(unannotated)))
    expect_error("strict: 無注釈不一致は TH104", "TH104",
                 base(strict_types=True,
                      prep_stmts=list(unannotated)))
    annotated = [("decl", "a", ("lit", 64, "px"), "px"),
                 ("decl", "b", ("bin", "+", ("var", "a"),
                                ("lit", 0)), "px")]
    g_strict = expect_ok("strict: 全注釈整合 (lit 0 無注釈可)",
                         base(strict_types=True,
                              prep_stmts=list(annotated)))
    g_plain = expect_ok("対照: 同一 Program 既定でも受理",
                        base(prep_stmts=list(annotated)))
    check("strict 有無で生成 payload 同一",
          g_strict is not None and g_plain is not None
          and g_strict.payload.fpgm == g_plain.payload.fpgm
          and g_strict.payload.prep == g_plain.payload.prep
          and g_strict.payload.glyph_instr
          == g_plain.payload.glyph_instr)
    expect_error("strict: 全注釈でも単位不一致は TH104", "TH104",
                 base(strict_types=True, prep_stmts=[
                     ("decl", "a", ("lit", 64, "px"), "px"),
                     ("decl", "b", ("bin", "+", ("var", "a"),
                                    ("lit", 10, "funits")), "px")]))
    for name, kw in [
            ("decl 注釈欠落",
             dict(prep_stmts=[("decl", "a", ("lit", 64, "px"))])),
            ("非ゼロ lit 注釈欠落",
             dict(prep_stmts=[("decl", "a", ("lit", 64), "px")])),
            ("tape 要素型欠落",
             dict(prep_stmts=[("tape", "t", 2)])),
            ("top_tapes 要素型欠落", dict(top_tapes=[("tt", 2)])),
            ("関数 param/return 型欠落",
             dict(functions={"f": {"params": ["x"],
                                   "body": [("return",
                                             ("var", "x"))]}})),
            ("cast2 入力型欠落",
             dict(prep_stmts=[
                 ("decl", "a", ("lit", 64, "px"), "px"),
                 ("decl", "f", ("cast2", "funits", ("var", "a")),
                  "funits")])),
            ("raw 文", dict(prep_stmts=[("raw", b"\x00")]))]:
        expect_error(f"strict: {name}は TH104", "TH104",
                     base(strict_types=True, **kw))
    expect_ok("strict: tape/top_tapes/関数/cast2 全注釈は受理",
              base(strict_types=True,
                   top_tapes=[("tt", 2, "funits")],
                   functions={"f": {"params": ["x"],
                                    "body": [("return",
                                              ("var", "x"))],
                                    "param_types": ["px"],
                                    "return_type": "px"}},
                   prep_stmts=[("tape", "t", 2, "px"),
                               ("decl", "a", ("lit", 64, "px"), "px"),
                               ("decl", "fv",
                                ("cast2", "funits", ("var", "a"),
                                 "px"), "funits")]))
    expect_ok("既定: raw 文は従来どおり受理",
              base(prep_stmts=[("raw", b"\x00")]))
    expect_error("strict_types 非 bool は TH073", "TH073",
                 base(strict_types=1))
    main_src = (
        'tokens { val W = 240.funits; const C = 3.px; } '
        'fpgm { fn addpx(p: px) -> px { return p + 1.px; } '
        'fn touch(x: int) { var y: int = x + 1; } } '
        'tape<funits, 2> tt; '
        'prep { var g: px = 2.px; var a = 100.funits; '
        'var c = Tokens.C; var b: bool = g == 0; tape<px, 4> gt; '
        'gt[0] = g; tt[0] = a; touch(1); } '
        'glyph("H") { VerticalPair.Leftmost.Width.'
        'ConstrainTo(Tokens.W); Baseline.AlignToGrid(); '
        'compute { var x: px = addpx(g); '
        'var f: funits = cast<funits>(x); var e = a; '
        'tape<funits, 2> lt; lt[0] = f; var n: int = gt.length; '
        'for (var i: int = 0; i < 2; i = i + 1) '
        '{ x = x + gt[0]; } } Baseline.ShiftY(1.px); }')
    prog = srcmod.program_from_source(FONT, main_src,
                                      mp.ModifyConfig())
    prog.strict_types = True
    expect_ok("strict: ソース経路 Program は必須形を満たす", prog)

    # --- 2) stab 推定係数・境界 (実測対応は k06 round2/3/7) ---
    e = fullpath.stab_all_estimate
    cap = fullpath.STAB_ALL_INS_CAP
    check("推定: Discrete 184<=上限<188",
          e(184, "Discrete", 10, 32) <= cap
          < e(188, "Discrete", 10, 32),
          f"(184={e(184, 'Discrete', 10, 32)} "
          f"188={e(188, 'Discrete', 10, 32)})")
    check("推定: Continuous k=10 64<=上限<68 (68 は1点早い警告)",
          e(64, "Continuous", 10, 32) <= cap
          < e(68, "Continuous", 10, 32))
    check("推定: 振幅0 324<=上限<328",
          e(324, "Discrete", 10, 0) <= cap
          < e(328, "Discrete", 10, 0))
    check("推定: k=1e9+7 19<=上限<20",
          e(19, "Continuous", 1000000007, 32) <= cap
          < e(20, "Continuous", 1000000007, 32))
    check("推定: Modify と fullpath 同値",
          all(gen.stab_all_estimate(p, s, k, a) == e(p, s, k, a)
              for p in (16, 100, 184)
              for s in ("Discrete", "Continuous")
              for k in (1, 10, 33554432, 1000000007)
              for a in (0, 32, 2147483647)))

    # --- 3) compile_entry_unified ---
    align = ('glyph("A") { VerticalPair.Leftmost.AlignToGrid(); '
             'HorizontalBar.Middle.AlignToGrid(); }')
    r = fullpath.compile_entry_unified(align)
    check("unified standalone 成功",
          r.profile == "standalone" and r.ok and r.codes == []
          and r.warnings == [] and len(r.font_bytes) > 0
          and isinstance(r.raw, fullpath.Result)
          and r.output_path is None,
          f"(font={len(r.font_bytes)}B)")
    r_bad = fullpath.compile_entry_unified(
        'glyph("A") { VerticalPair.Leftmost.AlignToGrid(); }')
    check("unified standalone 失敗は例外でなく ok=False",
          not r_bad.ok and r_bad.codes == ["TH002"]
          and r_bad.font_bytes == b"",
          f"(codes={r_bad.codes})")
    stab_src = ('unsafe(AllowCorruptor) glyph("A") { '
                'VerticalPair.Leftmost.AlignToGrid(); '
                'HorizontalBar.Middle.AlignToGrid(); '
                'stab { interval = 10.frames; stepping = Discrete; '
                'select = All; displacement { default = 0.5.px; } '
                '} }')
    r_warn = fullpath.compile_entry_unified(
        stab_src, contours={"A": rect(188)})
    check("unified standalone TH238 警告を warnings へ",
          "TH238" in r_warn.warnings,
          f"(ok={r_warn.ok} codes={r_warn.codes} "
          f"warn={r_warn.warnings})")
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        inp = tmp / "in.ttf"
        shutil.copy(DEJAVU, inp)
        out_u, out_e = tmp / "u.ttf", tmp / "e.ttf"
        align_h = ('glyph("H") { VerticalPair.Leftmost.'
                   'AlignToGrid(); Baseline.AlignToGrid(); }')
        m = fullpath.compile_entry_unified(
            align_h, profile="modify", input_path=inp,
            output_path=out_u)
        g = fullpath.compile_entry(align_h, profile="modify",
                                   input_path=inp,
                                   output_path=out_e)
        check("unified modify 成功・出力は compile_entry と同一",
              m.profile == "modify" and m.ok and m.codes == []
              and m.output_path == out_u
              and isinstance(m.raw, gen.Generated)
              and out_u.read_bytes() == out_e.read_bytes()
              and m.warnings == list(g.warnings),
              f"(warn={m.warnings} size={out_u.stat().st_size})")
        try:
            fullpath.compile_entry_unified(
                'glyph("H") { VerticalPair.Leftmost.AlignToGrid(); }',
                profile="modify", input_path=inp,
                output_path=tmp / "bad.ttf")
            check("unified modify 失敗は TH 例外のまま", False,
                  "(例外にならなかった)")
        except mp.ModifyError as ex:
            check("unified modify 失敗は TH 例外のまま",
                  ex.code == "TH002", f"({ex.code})")
    for name, kw in [("未知 profile", dict(profile="bogus")),
                     ("modify 入出力欠落", dict(profile="modify")),
                     ("standalone input 指定", dict(input_path="a"))]:
        try:
            fullpath.compile_entry_unified(align, **kw)
            check(f"unified 引数規律 {name}", False,
                  "(ValueError にならなかった)")
        except ValueError:
            check(f"unified 引数規律 {name}", True)

    # --- UNINTEGRATED は3件のまま、文面だけ実態へ追随 ---
    check("UNINTEGRATED 3件維持 (表示消しなし)",
          len(fullpath.UNINTEGRATED) == 3
          and "strict_types" in fullpath.UNINTEGRATED[0]
          and "P<=184" in fullpath.UNINTEGRATED[1]
          and "compile_entry_unified" in fullpath.UNINTEGRATED[2]
          and "not merged" in fullpath.UNINTEGRATED[2])
    for item in fullpath.UNINTEGRATED:
        print(f"FAIL unintegrated: {item}")

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
