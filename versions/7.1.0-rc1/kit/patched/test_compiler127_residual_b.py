#!/usr/bin/env python3
"""compiler127 系統B: UNINTEGRATED「型検査完全性」の
安全側クローズ＋明文化。

完全性証明は捨て、型証明不能な構文・WS[]等が黙って
素通りせず診断で安全停止するか、既知制限として仕様・
診断に明文化されている状態に閉じる (Gemini方向性
2026-12-25、reports/gemini-direction-2026-12-25.md)。

実測 (是正前、通常利用者入力の代表形のみ。敵対的
オブジェクト探索はしない):
- 値文脈の素通りは1族だけ残っていた: 正当な幾何
  メンバー連鎖に括弧を付けた後の添字
  val x = (vp).Outer[0]; / ((vp).Outer)[0]; /
  (hb).Top[0]; / var x: int = (vp).Outer[0]; /
  (vp).Outer[0] + 1 等が診断なしで受理され、別名宣言
  のみと同一バイトで生成されていた (compiler126残FAIL)。
  ((vp).Outer)() の呼出も同様。括弧なし vp.Outer[0];
  と定数文脈 (tape長等) は既に TH066、(e)[0] も TH066。
  根は2つ: _infer の幾何メンバー連鎖が正当なハンドル型
  を返した後に続く '[' を消費しておらず、また
  _geo_alias_chain_head が全体を包む括弧しか剥がさない
  ため ((vp).Outer) を別名連鎖と認めなかった。
- 代表形スイープ (一次式33形×後置8形、文脈6種×型
  不一致12形) では、上記以外に素通りは無かった。
- WS[]/RS[]: 既知の禁止スロットは TH116、スロット
  未知 (MPPEM由来等) は glyph/prep/fpgm とも生成時
  ガード付きで受理 (禁止着地 no-op・範囲外 RS[] は 0、
  仕様5.5.1節)。黙った素通りではない。

是正: kit/patched/fullpath.py のみ、新規診断コードなし。
- 正当な幾何メンバー連鎖後の添字継続を TH066 (3.3節)
  とし後置連鎖全体を消費する。不適合メンバーは従来
  どおり TH014 が先行する。
- _geo_alias_chain_head は連鎖中のグループ化括弧を
  全て透明とし、((vp).Outer)[0] を TH066、
  ((vp).Outer)() を TH065、値文脈の
  ((vp).Outer).AlignToGrid() を void値使用 TH104 と
  する。直接セレクタ ((VerticalPair.Leftmost.Outer))[0]
  の TH004、Contour/raw_pt 形は不変。
- UNINTEGRATED から型検査項目を除去し、証明できない
  部分は TYPE_CHECKING_LIMITATIONS と仕様3.9節・
  5.7.6.4節の既知制限として明記した (網羅性未証明、
  直接API注釈なし素通りは strict_types オプトイン、
  raw/型証明不能 WS[] の単位型は追跡しない)。
正常入力の生成バイトは不変。GA・凍結・完了宣言では
ない。失敗は FAIL 明示・非0終了。
"""
from __future__ import annotations

import hashlib
import os
import sys

_BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _BASE)
import fullpath  # noqa: E402

RESULTS: list[tuple[str, bool, str]] = []
ALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
         'HorizontalBar.Middle.AlignToGrid(); ')
TOK = 'tokens { val W = 800.funits; const C = 5; } '
FN = ('fpgm { fn f() -> int { return 3; } fn fv() { } '
      'fn g(a: int) -> int { return a; } } ')
DECL = ('val vp = VerticalPair.Leftmost; '
        'val hb = HorizontalBar.Middle; '
        'val e: EdgeRef = VerticalPair.Leftmost.Outer; '
        'val t: TokenRef = Tokens.W; tape<int,3> arr; '
        'var xi: int = 1; ')


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def expect(name, src, codes):
    r = fullpath.compile_source(src)
    fatal = [c for c in codes if not c.startswith('TH2')]
    ok = r.codes == codes and bool(r.font_bytes) == (not fatal)
    check(name, ok, f"({r.codes} want={codes})")
    return r


def glyph(body):
    return TOK + FN + f'glyph("A") {{ {ALIGN}{DECL}{body} }}'


# --- 素通り族: 括弧付き幾何メンバー連鎖後の添字/呼出 ---
for expr in ('(vp).Outer[0]', '(vp).Inner[0]', '(hb).Top[0]',
             '(hb).Bottom[1]', '((vp).Outer)[0]',
             '(((vp).Outer))[0]', '(vp).Outer[0].Foo',
             '(vp).Outer[0]()'):
    expect(f'val {expr}', glyph(f'val x = {expr};'), ['TH066'])
    expect(f'compute {expr}',
           glyph(f'compute {{ val x = {expr}; }}'), ['TH066'])
expect('var int注釈 (vp).Outer[0]',
       glyph('var x: int = (vp).Outer[0];'), ['TH066'])
expect('EdgeRef注釈は括弧なしと同形 TH104',
       glyph('val x: EdgeRef = (vp).Outer[0];'), ['TH104'])
expect('算術内 (vp).Outer[0] + 1',
       glyph('val x = (vp).Outer[0] + 1;'), ['TH066'])
expect('比較内 (vp).Outer[0] == ..',
       glyph('val x = (vp).Outer[0] == (vp).Outer[0];'),
       ['TH066'])
expect('cast内', glyph('xi = cast<int>((vp).Outer[0]);'),
       ['TH066'])
expect('引数内', glyph('val x = g((vp).Outer[0]);'), ['TH066'])
expect('if内', glyph('if (true) { val x = (vp).Outer[0]; }'),
       ['TH066'])
expect('((vp).Outer)() 呼出', glyph('val x = ((vp).Outer)();'),
       ['TH065'])
expect('値文脈 ((vp).Outer).AlignToGrid()',
       glyph('val x = ((vp).Outer).AlignToGrid();'), ['TH104'])
expect('tape長 (vp).Outer[0]',
       glyph('tape<int, (vp).Outer[0]> u;'), ['TH066'])
expect('tape長 ((vp).Outer)[0]',
       glyph('tape<int, ((vp).Outer)[0]> u;'), ['TH066'])
expect('tape長 ((vp).Outer)()',
       glyph('tape<int, ((vp).Outer)()> u;'), ['TH065'])
# 優先順位・既存診断は不変
expect('未知名前添字は TH010 先行',
       glyph('val x = (vp).Outer[zz];'), ['TH010'])
expect('不適合メンバーは TH014 先行',
       glyph('val x = (vp).Width[0];'), ['TH014'])
expect('直接セレクタは TH004 維持',
       glyph('val x = ((VerticalPair.Leftmost.Outer))[0];'),
       ['TH004'])
expect('文形は TH027 維持', glyph('(vp).Outer[0];'), ['TH027'])
expect('正当な別名束縛は受理',
       glyph('val x: EdgeRef = (vp).Outer;'), [])
expect('正当な幾何メソッド文は受理',
       glyph('((vp).Outer).AlignToGrid();'), [])

# --- 代表形スイープ: 受理は正当形のみ ---
PRIMS = ['xi', '(xi)', '1', '1.px', 'true', 'ppem',
         'Tokens.W', 'Tokens.C', 'arr[0]', 'arr.length',
         'f()', 'fv()', 'cast<int>(1)', 'vp', '(vp)', 'e',
         '(e)', 't', '(t)', 'vp.Outer', '(vp).Outer',
         '(vp.Outer)', 'vp.Width', '(vp).Width', 'Baseline',
         '(Baseline)', 'VerticalPair.Leftmost',
         'VerticalPair.Leftmost.Outer', 'Contour[0]',
         'Contour[0].Extremes.Top', 'raw_pt(0)', 'arr', 'f',
         'Tokens', 'VerticalPair']
POSTS = ['[0]', '()', '.Foo', '.length', '[0].Foo', '[0]()',
         '.Foo[0]', '()[0]']
accepted = []
for prim in PRIMS:
    for post in POSTS:
        r = fullpath.compile_source(
            glyph(f'val x = {prim}{post};'))
        if not r.codes:
            accepted.append(prim + post)
check('一次式×後置スイープ受理は正当形のみ',
      accepted == ['arr[0]', 'arr.length', 'f()'],
      f'({accepted})')

# --- 文脈×型不一致スイープ: 全て診断 ---
CTXS = {
    'glyph': lambda b: glyph(b),
    'compute': lambda b: glyph(f'compute {{ {b} }}'),
    'prep': lambda b: TOK + f'prep {{ {b} }} '
    f'glyph("A") {{ {ALIGN} }}',
    'fpgm-used': lambda b: TOK + f'fpgm {{ fn h() {{ {b} }} }} '
    f'glyph("A") {{ {ALIGN}compute {{ h(); }} }}',
    'fpgm-unused': lambda b: TOK
    + f'fpgm {{ fn h() {{ {b} }} }} glyph("A") {{ {ALIGN} }}',
    'top': lambda b: TOK + b + f' glyph("A") {{ {ALIGN} }}',
}
BODIES = ['var x: px = 1;', 'var x: int = 1.px;',
          'var x = 1.px + 1;', 'var x = true + 1;',
          'var x = 1[0];', 'var x = 1();', 'var x = 1.Foo;',
          'var x = Tokens.ZZ;', 'var x = zz;',
          'var x: int = true;', 'var x = cast<px>(true);',
          'var x = cast<Foo>(1);']
silent = []
for cname, mk in CTXS.items():
    for body in BODIES:
        r = fullpath.compile_source(mk(body))
        if not r.codes:
            silent.append((cname, body))
check('文脈6種×型不一致12形に素通りなし', not silent,
      f'({silent})')

# --- WS[]/RS[]: 既知禁止 TH116、未知はガード付き受理 ---
expect('既知 WS[] スロット0',
       glyph('unsafe(AllowStackGlitch) { asm { PUSHB[0] 0; '
             'PUSHB[0] 0; WS[]; } }'), ['TH116'])
for name, src in (
        ('未知 WS[] glyph',
         glyph('unsafe(AllowStackGlitch) { asm { MPPEM[]; '
               'PUSHB[0] 0; WS[]; } }')),
        ('未知 RS[] glyph',
         glyph('unsafe(AllowStackGlitch) { asm { MPPEM[]; '
               'RS[]; POP[]; } }')),
        ('未知 WS[] prep',
         TOK + 'prep { var g: int = 1; '
         'unsafe(AllowStackGlitch) { asm { MPPEM[]; '
         'PUSHB[0] 0; WS[]; } } } '
         f'glyph("A") {{ {ALIGN} }}'),
        ('未知 WS[] fpgm',
         TOK + 'fpgm { fn h() { unsafe(AllowStackGlitch) '
         '{ asm { MPPEM[]; PUSHB[0] 0; WS[]; } } } } '
         f'glyph("A") {{ {ALIGN}compute {{ h(); }} }}')):
    expect(name + ' はガード付き受理', src, [])

# --- クローズの明文化 ---
check('UNINTEGRATED に型検査項目なし',
      not any('type checking' in u
              for u in fullpath.UNINTEGRATED),
      f'({len(fullpath.UNINTEGRATED)} items remain)')
lim = ' '.join(fullpath.TYPE_CHECKING_LIMITATIONS)
check('既知制限に strict_types / TH116 / 未証明を明記',
      'strict_types' in lim and 'TH116' in lim
      and 'not proven' in lim)
spec = open(os.path.join(
    _BASE, '..', '..', 'spec',
    'truesharp-spec-7.1.0-rc1-draft.md'),
    encoding='utf-8').read()
check('仕様3.9節と5.7.6.4既知制限',
      '<h3>3.9 型検査の保証範囲と既知制限' in spec
      and '**既知制限（保証範囲外、3.9節）**' in spec)

# --- 正常入力バイト不変 (是正前実測ハッシュ) ---
for name, src, want in (
        ('align', TOK + f'glyph("A") {{ {ALIGN} }}',
         '7387261af72cc611'),
        ('alias', glyph('val x: EdgeRef = (vp).Outer; '
                        'x.AlignToGrid();'),
         '9b3a8ed731fa8d87'),
        # asm 経路は是正前実測と同一フィクスチャで照合
        ('dyn WS guard',
         'tokens { val W = 800.funits; } '
         f'glyph("A") {{ {ALIGN}'
         'val vp = VerticalPair.Leftmost; '
         'val e: EdgeRef = VerticalPair.Leftmost.Outer; '
         'tape<int,3> arr; var xi: int = 1; '
         'unsafe(AllowStackGlitch) { asm { PUSHB[0] 1; '
         'PUSHB[0] 1; ADD[]; PUSHB[0] 0; WS[]; } } }',
         'c19304236a98d9c4'),
        ('dyn RS guard',
         'tokens { val W = 800.funits; } '
         f'glyph("A") {{ {ALIGN}'
         'val vp = VerticalPair.Leftmost; '
         'val e: EdgeRef = VerticalPair.Leftmost.Outer; '
         'tape<int,3> arr; var xi: int = 1; '
         'unsafe(AllowStackGlitch) { asm { PUSHB[0] 1; '
         'PUSHB[0] 1; ADD[]; RS[]; POP[]; } } }',
         '9da57995043e3493'),
        ('scalar', glyph('compute { xi = arr[0] + 1; }'),
         '3df3ec65e03c8ab1')):
    r = fullpath.compile_source(src)
    got = hashlib.sha256(r.font_bytes or b'').hexdigest()[:16]
    check(f'バイト不変 {name}',
          r.codes == [] and got == want, f'({got})')

passed = sum(1 for _, ok, _ in RESULTS if ok)
print(f'{passed}/{len(RESULTS)} PASS')
for u in fullpath.UNINTEGRATED:
    print(f'FAIL: UNINTEGRATED: {u}')
sys.exit(0 if passed == len(RESULTS) else 1)
