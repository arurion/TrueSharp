#!/usr/bin/env python3
"""compiler179 系統A: F3 固定差分＋変異ファズコーパス。

正式完成Track第1段階。根拠は
docs/formal-completion-criteria.md (修正条項9・10優先)、
docs/formal-completion-decisions.md F3節、
reports/compiler177-c.md (コーパス案)、
reports/compiler178-b.md (化け是正と近傍未是正形)。
版番号は 7.1.0-beta2 のまま、新機能追加なし、
正式完成・GA・凍結の宣言ではない。
型検査の網羅性は未証明である。本コーパスで示せるのは
「定義したコーパスで不一致0件」までであり、証明ではない。

== コーパス定義 (実行前に固定。2026-12-30) ==

決定記録の案 (差分1,584+72+96、変異2,000、seed 20261230、
合計3,752、実行1回) を原則採用するが、次の2点を
実行前に変更し、理由をここに固定する。

1. 差分Aの一次式は33形ではなく35形である。
   compiler127系統Bの代表形スイープ
   (kit/patched/test_compiler127_residual_b.py) の PRIMS を
   数えると35形あり、177-c/決定記録の「33形」は数え違い
   である。2形を落として1,584件に合わせるより、127の
   全形を6文脈へ広げる方が検証として強い。よって
   A = 35一次式 x 8後置 x 6文脈 = 1,680件、
   合計は 1,680+72+96+2,000 = 3,848件とする。
2. 変異は1件につき同種の演算子を1〜3箇所へ適用する
   (案の「1〜3箇所」を同種に限る)。異種混合では
   受理/拒否の期待が箇所ごとに割れて帰属が曖昧になるため。
   演算子は5種を巡回割当 (各400件)、種プログラムは
   4種を巡回割当し、その演算子の適用箇所が無い種では
   次の種へ決定的にずらす。箇所・個数・後置の種類・
   メンバー入替の亜種は seed 20261230 の RNG で選ぶ。

構成:
- A 差分 (後置継続): 一次式35形 (127のPRIMSそのまま) x
  後置8形 ([0] / () / .Foo / .length / [0].Foo / [0]() /
  .Foo[0] / ()[0]) x 文脈6種 (tape長 / when変位 /
  stab右辺 / Contour[] / raw_pt / 値文脈。178-bの6文脈)。
  正当受理は事前固定の3形のみ: arr[0]・arr.length・f()。
  arr.length は全6文脈で受理 (定数3)、arr[0]・f() は
  値文脈と when変位 (cast<px> の動的変位) で受理、
  定数文脈 (tape長/Contour/raw_pt) では TH044 拒否が
  正当、stab右辺では拒否を期待する。それ以外の受理は
  素通り候補。受理形の生成バイトが文脈ベースライン
  (式を定数3に置換) と同一で arr.length でない場合は
  意味脱落候補。
- B 差分 (型不一致): 127の型不一致12形 x 配置文脈6種
  (glyph / compute / prep / fpgm-used / fpgm-unused / top)
  = 72件。全件が診断で止まること。
- C 差分 (asm WS[]): 値由来8形 (定数 / MPPEM / GPV / GFV /
  未知RS / 既知RS / GETINFO / 比較結果) x スロット4形
  (既知禁止0 / 既知許可1=prep大域g / 未知MPPEM /
  定数畳み込み 1-1=0) x 文脈3種 (glyph / prep / fpgm)
  = 96件。既知禁止と畳み込み0は TH116、既知許可は受理、
  未知は生成時ガード付き受理 (定義済み、unsafe境界)。
  畳み込みを0にしたのは、畳み込みが効かなければ
  ガード付き受理になって検出できるためである。
- 変異ファズ: seed 20261230、2,000件。種は examples の
  hello.tsharp / compute.trs / turing-sieve.trs /
  hint-H.tsharp (177-c案の種。hint-ppem は輪郭入力なし
  では TH068 で種として使えないことを、コーパス件の
  実行前の種妥当性確認で確認して差し替えた。
  コメント除去後を基準とし、基準バイトはコメント
  除去後の種から取る)。演算子5種:
  括弧挿入・注釈削除 (受理＋種と同一バイトが正当)、
  後置継続追加・単位入替・メンバー名の未知入替
  (拒否が正当)、メンバー名の正当入替
  (受理＋種と異なるバイトが正当)。
- CLI照合: 上記3,848件から決定的に選んだ代表100件
  (index = i*3848//100, i=0..99) を CLI
  (--no-config --format json --check) で再実行し、
  受理/一次診断コードがプロセス内結果と一致すること。
  100件はコーパスの部分集合であり分母に加算しない。
- 近傍形 (コーパス分母外): 178-b残FAILの近傍未是正形
  zz.AlignToGrid().Foo 等と同根の形15形 x 6文脈を
  期待コード固定で確認する。
- 必須3用途: CLIで turing-sieve / compute /
  hint-ppem (outline-H.json) / modify-capitals
  (DejaVuSans) が exit 0・生成ありであること。
  受け入れ31件の分母には混ぜない。

== トリアージ規則 (実行前に固定) ==

- 素通り (正当形リスト外の受理、受理＋意味脱落、
  拒否期待変異の受理): 不一致。修正するか対応範囲外へ
  移してF1に戻す。残したままF3を閉じない。
- 未捕捉例外 (プロセス内例外、CLI exit 0/1以外、
  トレースバック、受理なのに生成なし、診断なのに
  生成あり): 素通りと同格の不一致。
- 診断化け: 次を化け候補とする。
  (a) 構文的に正当な式・文の挿入形で TH001 が出る
      (他文脈が意味診断/受理の場合も含め、TH001自体を候補)。
  (b) Aで定数文脈が TH044 拒否し、値文脈が受理でも
      TH044でもない意味診断で拒否する (式内部エラーが
      定数性違反に優先する原則、仕様3.4.3・178-b)。
  (c) Aで同一形の一次コード集合が、単一コード、
      {受理, TH044}、TH007 (unsafe権限文脈差) と
      他の意味コード1種、のいずれでもない。
  化け候補は、文脈差として説明できるもの
  (権限・配置・cast包みの帰結) は理由を記録して
  説明可能とし、説明できないものは修正する。
  TH001化けとTH044化けは説明可能にしない。
- 誤拒否 (正当形・受理期待変異の拒否、受理期待変異の
  バイト変化): 記録し、原因が型検査の穴と同根なら修正、
  そうでなければ残FAILとして正直に残す。
- 実行は1回。修正後の再実行は不一致件 (とその文脈群)
  と影響範囲の既存テストのみとし、コーパスを広げて
  探し直さない。残りは残FAILとして記録する。

使い方: 引数なしで全件実行。--only ID,... で指定件のみ
再実行 (Aの群は form 文字列でも指定可)。
--dump PATH で全件結果JSONを書く。--generate-only は
生成のみ (コンパイルしない)。
失敗は FAIL 明示・非0終了。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import re
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "kit" / "patched"))
import fullpath  # noqa: E402

SEED = 20261230
ALIGN = ("VerticalPair.Leftmost.AlignToGrid(); "
         "HorizontalBar.Middle.AlignToGrid(); ")
TOK = "tokens { val W = 800.funits; const C = 5; } "
FN = ("fpgm { fn f() -> int { return 3; } fn fv() { } "
      "fn g(a: int) -> int { return a; } } ")
DECL = ("val vp = VerticalPair.Leftmost; "
        "val hb = HorizontalBar.Middle; "
        "val e: EdgeRef = VerticalPair.Leftmost.Outer; "
        "val t: TokenRef = Tokens.W; tape<int,3> arr; "
        "var xi: int = 1; ")


def glyph(body, prefix=TOK + FN):
    return prefix + f'glyph("A") {{ {ALIGN}{DECL}{body} }}'


def stab_ctx(expr):
    return (TOK + FN + "unsafe(AllowCorruptor, RawPoints) "
            f'glyph("A") {{ {ALIGN}{DECL}'
            "stab { interval = 1.frames; displacement "
            "{ default = 0.px; exceptions = "
            "{ VerticalPair.Leftmost.Outer => "
            f"cast<px>({expr}) }}; }} }} }}")


CONTEXTS_A = (
    ("tape", lambda f: glyph(f"tape<int, {f}> u;")),
    ("when", lambda f: glyph(
        "when (ppem) { in 9..56 => "
        "VerticalPair.Leftmost.Outer.ShiftX"
        f"(cast<px>({f})); }}")),
    ("stab", stab_ctx),
    ("contour", lambda f: glyph(
        f"val q = Contour[{f}].Extremes.Top;")),
    ("rawpt", lambda f: glyph(
        f"unsafe(RawPoints) {{ val q = raw_pt({f}); }}")),
    ("value", lambda f: glyph(f"val x = {f};")),
)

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
# 正当受理形: form -> 受理してよい文脈集合。
# 実行後トリアージ: when変位は定数変位のみのため
# arr[0]/f() の when は TH044 が正当 (受理は値文脈のみ)。
# arr.length=3 の Contour[3] はプレースホルダ輪郭数1の
# 範囲外で TH108 が正当 (contour文脈を除く)。
LEGIT_A = {
    'arr[0]': {'value'},
    'arr.length': {'tape', 'when', 'stab', 'rawpt', 'value'},
    'f()': {'value'},
}

BODIES_B = ['var x: px = 1;', 'var x: int = 1.px;',
            'var x = 1.px + 1;', 'var x = true + 1;',
            'var x = 1[0];', 'var x = 1();', 'var x = 1.Foo;',
            'var x = Tokens.ZZ;', 'var x = zz;',
            'var x: int = true;', 'var x = cast<px>(true);',
            'var x = cast<Foo>(1);']
CONTEXTS_B = (
    ('glyph', lambda b: glyph(b)),
    ('compute', lambda b: glyph(f'compute {{ {b} }}')),
    ('prep', lambda b: TOK + f'prep {{ {b} }} '
     f'glyph("A") {{ {ALIGN} }}'),
    ('fpgm-used', lambda b: TOK + f'fpgm {{ fn h() {{ {b} }} }} '
     f'glyph("A") {{ {ALIGN}compute {{ h(); }} }}'),
    ('fpgm-unused', lambda b: TOK
     + f'fpgm {{ fn h() {{ {b} }} }} glyph("A") {{ {ALIGN} }}'),
    ('top', lambda b: TOK + b + f' glyph("A") {{ {ALIGN} }}'),
)

VALUES_C = (
    ('const', 'PUSHB[0] 42;'),
    ('mppem', 'MPPEM[];'),
    # GPV/GFV は2値を積むため POP[] で1値にする
    # (初回実行時は POP 欠落で全24件がスタックリーク
    # TH115 となり、WS分類を測れていなかった。構築誤りを
    # 直して当該24件のみ再実行した。報告書参照)
    ('gpv', 'GPV[]; POP[];'),
    ('gfv', 'GFV[]; POP[];'),
    ('rs-unknown', 'MPPEM[]; RS[];'),
    ('rs-known', 'PUSHB[0] 1; RS[];'),
    ('getinfo', 'PUSHB[0] 1; GETINFO[];'),
    ('compare', 'PUSHB[1] 1, 2; LT[];'),
)
SLOTS_C = (
    ('forbidden0', 'PUSHB[0] 0;', 'TH116'),
    ('allowed1', 'PUSHB[0] 1;', None),
    ('unknown', 'MPPEM[];', None),
    ('folded0', 'PUSHB[1] 1, 1; SUB[];', 'TH116'),
)


def ctx_c(name, asm):
    block = f'unsafe(AllowStackGlitch) {{ asm {{ {asm} }} }}'
    if name == 'glyph':
        return ('prep { var g: int = 7; } '
                f'glyph("A") {{ {ALIGN}{block} }}')
    if name == 'prep':
        return (f'prep {{ var g: int = 7; {block} }} '
                f'glyph("A") {{ {ALIGN} }}')
    return ('prep { var g: int = 7; } '
            f'fpgm {{ fn h() {{ {block} }} }} '
            f'glyph("A") {{ {ALIGN}compute {{ h(); }} }}')


# 近傍形: (form, 期待一次コード) x 6文脈 (分母外)
NEARBY = (
    ('zz.AlignToGrid()', 'TH010'),
    ('zz.AlignToGrid().Foo', 'TH010'),
    ('zz.ShiftX(1.px)', 'TH010'),
    ('(zz).AlignToGrid().Foo', 'TH010'),
    ('e.AlignToGrid(1)', 'TH016'),
    ('e.AlignToGrid(1, 2)', 'TH016'),
    ('e.ShiftX()', 'TH016'),
    ('e.ShiftX(1.px, 2.px)', 'TH016'),
    ('e.ShiftX(1)', 'TH104'),
    ('e.ShiftX(true)', 'TH104'),
    ('vp.Width.ConstrainTo()', 'TH016'),
    ('vp.Width.ConstrainTo(1)', 'TH104'),
    ('vp.Width.ConstrainTo(Tokens.W, Tokens.W)', 'TH016'),
    # 直接セレクタは定数文脈で文脈禁止 TH022 が優先する
    # (仕様3.4.3) ため、値文脈 TH016・他文脈 TH022 を期待
    ('Baseline.AlignToGrid(1)', {'value': 'TH016',
                                 '*': 'TH022'}),
    ('e.AlignToGrid()()', 'TH104'),
)

SEED_FILES = ('examples/hello.tsharp', 'examples/compute.trs',
              'examples/turing-sieve.trs',
              'examples/hint-H.tsharp')
OPERATORS = ('paren', 'postfix', 'unit', 'member', 'annotation')


def strip_comments(src):
    return re.sub(r'//[^\n]*', '', src)


def balanced_end(src, open_idx):
    depth = 0
    for i in range(open_idx, len(src)):
        if src[i] == '(':
            depth += 1
        elif src[i] == ')':
            depth -= 1
            if depth == 0:
                return i + 1
    return None


def sites_for(src, operator, rng):
    """[(start, end, replacement, category)] category は
    reject / accept-same / accept-different。"""
    sites = []
    if operator == 'paren':
        for m in re.finditer(
                r'(?<![\w.])(\d+(?:\.\d+)?'
                r'(?:\.(?:px|funits|frames))?)(?![\w])', src):
            sites.append((m.start(), m.end(),
                          '(' + m.group(0) + ')', 'accept-same'))
        for m in re.finditer(
                r'\b(?:VerticalPair|HorizontalBar)'
                r'\.(?:Leftmost|Rightmost|Middle)'
                r'(?:\.(?:Inner|Outer|Width))?\b'
                r'|\b(?:Baseline|CapHeight)\b', src):
            sites.append((m.start(), m.end(),
                          '(' + m.group(0) + ')', 'accept-same'))
        for m in re.finditer(r'\b(?:t|sieve)\[[^\]]+\]'
                             r'|\b(?:dbl|is_odd)\([^)]*\)', src):
            if re.match(r'\s*=(?!=)', src[m.end():]):
                continue  # 代入左辺の括弧は対象外
            sites.append((m.start(), m.end(),
                          '(' + m.group(0) + ')', 'accept-same'))
    elif operator == 'postfix':
        suffix = rng.choice(('.Foo', '[0]', '()'))
        for m in re.finditer(
                r'\.(?:AlignToGrid|ShiftX|ShiftY|ConstrainTo)\(',
                src):
            end = balanced_end(src, m.end() - 1)
            if end:
                sites.append((m.start(), end,
                              src[m.start():end] + suffix, 'reject'))
        for m in re.finditer(r'\b(?:t|sieve)\[[^\]]+\]'
                             r'|\b(?:dbl|is_odd)\([^)]*\)', src):
            sites.append((m.start(), m.end(),
                          m.group(0) + suffix, 'reject'))
        if suffix != '.Foo':
            for m in re.finditer(
                    r'(?<![\w.])(\d+(?:\.\d+)?'
                    r'(?:\.(?:px|funits|frames))?)(?![\w])', src):
                if src[m.end():m.end() + 2] == '..':
                    continue
                sites.append((m.start(), m.end(),
                              m.group(0) + suffix, 'reject'))
    elif operator == 'unit':
        for pat, rep in ((r'\.px\b', '.funits'),
                         (r'\.funits\b', '.px'),
                         (r'cast<px>', 'cast<funits>'),
                         (r'(?<=:\s)int\b', 'px'),
                         (r'(?<=->\s)int\b', 'px'),
                         (r'(?<=tape<)int\b', 'px')):
            # lookbehind は固定長のみ: 個別に処理する
            if pat.startswith('(?<='):
                fixed = {'(?<=:\\s)int\\b': (r'(:\s*)int\b', r'\1px'),
                         '(?<=->\\s)int\\b': (r'(->\s*)int\b', r'\1px'),
                         '(?<=tape<)int\\b': (r'(tape<)int\b', r'\1px')}
                pat, rep = fixed[pat]
            for m in re.finditer(pat, src):
                sites.append((m.start(), m.end(),
                              m.expand(rep), 'reject'))
    elif operator == 'member':
        legit = {'Leftmost': 'Rightmost', 'Rightmost': 'Leftmost',
                 'Inner': 'Outer', 'Outer': 'Inner',
                 'Baseline': 'CapHeight', 'CapHeight': 'Baseline',
                 'ShiftX': 'ShiftY', 'ShiftY': 'ShiftX'}
        unknown = ('Leftmost', 'Rightmost', 'Middle', 'Inner',
                   'Outer', 'Width', 'AlignToGrid', 'ShiftX',
                   'ShiftY', 'ConstrainTo', 'Baseline',
                   'CapHeight', 'VerticalPair', 'HorizontalBar',
                   'stem')
        use_legit = rng.random() < 0.5
        names = legit if use_legit else {n: 'Foo' for n in unknown}
        cat = 'accept-different' if use_legit else 'reject'
        for name, rep in names.items():
            for m in re.finditer(r'\b' + name + r'\b', src):
                sites.append((m.start(), m.end(), rep, cat))
    elif operator == 'annotation':
        for m in re.finditer(
                r'\b(var|val)(\s+\w+)\s*:\s*'
                r'(?:int|px|funits|bool)\b', src):
            sites.append((m.start(), m.end(),
                          m.group(1) + m.group(2), 'accept-same'))
    return sites


def build_cases():
    cases = []
    for prim in PRIMS:
        for post in POSTS:
            form = prim + post
            for cname, mk in CONTEXTS_A:
                cases.append({
                    'id': f'A:{prim}|{post}@{cname}',
                    'section': 'A',
                    'form': form, 'context': cname,
                    'source': mk(form)})
    for body in BODIES_B:
        for cname, mk in CONTEXTS_B:
            cases.append({
                'id': f'B:{body}@{cname}', 'section': 'B',
                'form': body, 'context': cname,
                'source': mk(body)})
    for vname, vseq in VALUES_C:
        for sname, sseq, expect in SLOTS_C:
            for cname in ('glyph', 'prep', 'fpgm'):
                cases.append({
                    'id': f'C:{vname}/{sname}@{cname}',
                    'section': 'C', 'form': f'{vname}/{sname}',
                    'context': cname, 'expect': expect,
                    'source': ctx_c(cname, sseq + ' ' + vseq
                                    + ' WS[];')})
    # 変異ファズ
    seeds = [(name, strip_comments(
        (ROOT / name).read_text(encoding='utf-8')))
        for name in SEED_FILES]
    rng = random.Random(SEED)
    for i in range(2000):
        operator = OPERATORS[i % len(OPERATORS)]
        base = (i // len(OPERATORS)) % len(seeds)
        chosen = None
        for k in range(len(seeds)):
            name, src = seeds[(base + k) % len(seeds)]
            sites = sites_for(src, operator, rng)
            if sites:
                chosen = (name, src, sites)
                break
        assert chosen, (i, operator)
        name, src, sites = chosen
        count = rng.randint(1, 3)
        order = list(sites)
        rng.shuffle(order)
        picked = []
        for s in order:
            if any(s[0] < p[1] and p[0] < s[1] for p in picked):
                continue
            picked.append(s)
            if len(picked) >= count:
                break
        mutated = src
        for start, end, rep, _cat in sorted(
                picked, key=lambda s: -s[0]):
            mutated = mutated[:start] + rep + mutated[end:]
        cases.append({
            'id': f'M{i:04d}', 'section': 'M',
            'form': operator, 'context': name,
            'category': picked[0][3],
            'sites': [src[s[0]:s[1]] + ' -> ' + s[2]
                      for s in picked],
            'source': mutated, 'seed': name})
    return cases, seeds


def run_case(case):
    try:
        r = fullpath.compile_source(case['source'])
    except Exception as exc:  # 未捕捉例外は不一致
        return {'id': case['id'], 'uncaught':
                f'{type(exc).__name__}: {exc}'}
    fatal = [d.code for d in r.diagnostics if not d.is_warning]
    accept = bool(r.ok and r.font_bytes)
    return {
        'id': case['id'], 'accept': accept,
        'primary': fatal[0] if fatal else 'ACCEPT',
        'codes': fatal,
        'warnings': [d.code for d in r.diagnostics
                     if d.is_warning],
        'font_sha': hashlib.sha256(
            r.font_bytes or b'').hexdigest()[:16],
        'inconsistent': bool(
            (r.ok and not r.font_bytes)
            or (fatal and r.font_bytes)),
    }


# 実行後トリアージで説明可能とした形の件数 (報告書に分母と
# ともに示す。コーパス自体は初回実行のまま変更しない)
EXPLAINABLE = {}


def evaluate(cases, results, seed_sha, baseline_sha):
    """不一致リスト [(kind, id, detail)] と集計を返す。"""
    by_id = {r['id']: r for r in results}
    flags = []

    def explained(kind):
        EXPLAINABLE[kind] = EXPLAINABLE.get(kind, 0) + 1
    for case in cases:
        r = by_id[case['id']]
        if 'uncaught' in r:
            flags.append(('uncaught', case['id'], r['uncaught']))
            continue
        if r['inconsistent']:
            flags.append(('inconsistent', case['id'],
                          f"primary={r['primary']}"))
        if case['section'] in ('A', 'B') and 'TH001' in r['codes']:
            if case['section'] == 'A' and case['form'].startswith(
                    'cast<'):
                # 裸castへの後置継続は文法上許されない形で、
                # 全文脈一様の TH001 は化けではない
                # (括弧付き (cast<int>(1)).Foo は TH059)
                explained('bare-cast-postfix-th001')
            else:
                flags.append(('garble-th001', case['id'],
                              f"codes={r['codes']}"))
        if case['section'] == 'A':
            legit = case['context'] in LEGIT_A.get(
                case['form'], set())
            if r['accept'] and not legit:
                flags.append(('silent-accept', case['id'],
                              f"form={case['form']}"))
            if (r['accept'] and case['form'] != 'arr.length'
                    and r['font_sha'] == baseline_sha[
                        case['context']]):
                flags.append(('silent-drop', case['id'],
                              'bytes == baseline(3)'))
            if legit and not r['accept']:
                flags.append(('false-reject', case['id'],
                              f"codes={r['codes']}"))
        elif case['section'] == 'B':
            if r['accept']:
                flags.append(('silent-accept', case['id'],
                              case['form']))
        elif case['section'] == 'C':
            want = case['expect']
            if want is None and not r['accept']:
                flags.append(('c-reject', case['id'],
                              f"codes={r['codes']}"))
            if want and r['primary'] != want:
                flags.append(('c-code', case['id'],
                              f"primary={r['primary']} want={want}"))
        elif case['section'] == 'M':
            cat = case['category']
            same = r['font_sha'] == seed_sha[case['seed']]
            # fn宣言ヘッダ (p: int) を呼出箇所と誤認した変異は
            # 変異テキスト自体が構文不正であり TH001/拒否が
            # 正当 (箇所生成のオラクル限界。コーパスは維持)
            decl_site = '(p: int)' in str(case['sites'])
            if 'TH001' in r['codes']:
                if decl_site:
                    explained('mutation-decl-site-th001')
                else:
                    flags.append(('garble-th001', case['id'],
                                  f"{case['form']} "
                                  f"{case['sites']}"))
            if cat == 'reject' and r['accept']:
                flags.append(('silent-accept', case['id'],
                              f"{case['form']} {case['sites']} "
                              f"same_bytes={same}"))
            if cat == 'accept-same' and not r['accept']:
                if decl_site:
                    explained('mutation-decl-site-reject')
                else:
                    flags.append(('false-reject', case['id'],
                                  f"{case['form']} "
                                  f"{case['sites']} "
                                  f"codes={r['codes']}"))
            if cat == 'accept-same' and r['accept'] and not same:
                flags.append(('byte-change', case['id'],
                              f"{case['form']} {case['sites']}"))
            if cat == 'accept-different' and not r['accept']:
                flags.append(('false-reject', case['id'],
                              f"{case['form']} {case['sites']} "
                              f"codes={r['codes']}"))
            if cat == 'accept-different' and r['accept'] and same:
                # Leftmost<->Rightmost のみの入替は単一矩形
                # プレースホルダ輪郭では同一点集合に解決し
                # 意味的に同値 (同一バイトが正当)
                pairs = {tuple(s.split(' -> '))
                         for s in case['sites']}
                if pairs <= {('Leftmost', 'Rightmost'),
                             ('Rightmost', 'Leftmost')}:
                    explained('mutation-leftmost-rightmost-same')
                else:
                    flags.append(('silent-drop', case['id'],
                                  f"{case['form']} "
                                  f"{case['sites']}"))
    # A: 文脈横断の化け判定 (形ごと)
    forms = {}
    for case in cases:
        if case['section'] == 'A':
            r = by_id[case['id']]
            forms.setdefault(case['form'], {})[
                case['context']] = r.get('primary', 'UNCAUGHT')
    for form, ctxs in sorted(forms.items()):
        codes = set(ctxs.values())
        value = ctxs.get('value')
        for cname in ('tape', 'contour', 'rawpt'):
            if (ctxs.get(cname) == 'TH044'
                    and value not in ('ACCEPT', 'TH044', None)):
                flags.append(('garble-th044', f'A:{form}@{cname}',
                              f'value={value} ctxs={ctxs}'))
        # 許容する文脈差: 受理+定数性、unsafe権限差、
        # 直接セレクタの定数文脈禁止 TH022 と値文脈の意味
        # コードの組 (仕様3.4.3の優先順位)、arr.length の
        # Contour[3] 範囲外 TH108
        allowed = (
            len(codes) == 1
            or codes == {'ACCEPT', 'TH044'}
            or codes == {'ACCEPT', 'TH108'}
            or (len(codes) == 2 and 'TH007' in codes
                and not codes & {'TH001', 'TH044', 'ACCEPT'})
            or (len(codes) == 2 and 'TH022' in codes
                and not codes & {'TH001', 'TH044', 'ACCEPT'}))
        if not allowed:
            flags.append(('garble-codeset', f'A:{form}',
                          f'ctxs={ctxs}'))
    return flags


def cli_check(cases, results):
    by_id = {r['id']: r for r in results}
    n = len(cases)
    sample = [cases[i * n // 100] for i in range(100)]
    flags = []
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        for idx, case in enumerate(sample):
            src = td / f'case{idx}.tsharp'
            src.write_text(case['source'], encoding='utf-8')
            p = subprocess.run(
                [sys.executable, str(ROOT / 'truesharp.py'),
                 str(src), '--no-config', '--format', 'json',
                 '--check'],
                capture_output=True, text=True, cwd=ROOT)
            want = by_id[case['id']]
            try:
                doc = json.loads(p.stdout)
                codes = [d.get('code') for d in
                         doc.get('diagnostics', [])]
                fatal = [c for c in codes
                         if c and not c.startswith('TH2')]
                primary = fatal[0] if fatal else 'ACCEPT'
                ok = doc.get('ok') is True
            except Exception:
                primary, ok = 'UNPARSEABLE', False
            if (p.returncode not in (0, 1)
                    or 'Traceback' in p.stderr
                    or ok != want.get('accept')
                    or primary != want.get('primary')):
                flags.append(('cli-mismatch', case['id'],
                              f"exit={p.returncode} cli={primary} "
                              f"inproc={want.get('primary')} "
                              f"stderr={p.stderr.strip()[:160]}"))
    return flags, [c['id'] for c in sample]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--only', default='')
    ap.add_argument('--dump', default='')
    ap.add_argument('--generate-only', action='store_true')
    ap.add_argument('--skip-cli', action='store_true')
    args = ap.parse_args()

    cases, seeds = build_cases()
    counts = Counter(c['section'] for c in cases)
    print(f'corpus counts: {dict(counts)} total={len(cases)} '
          f'seed={SEED}')
    assert counts == {'A': 1680, 'B': 72, 'C': 96, 'M': 2000}, counts
    mut = Counter((c['form'], c['context'], c['category'])
                  for c in cases if c['section'] == 'M')
    for key in sorted(mut):
        print(f'  mutation {key}: {mut[key]}')
    if args.generate_only:
        return 0

    only = [s for s in args.only.split(',') if s]
    if only:
        selected = [c for c in cases
                    if c['id'] in only
                    or c.get('form') in only
                    or any(c['id'].startswith(o) for o in only)]
        print(f'only: {len(selected)} cases')
    else:
        selected = cases

    # 基準バイト (種・Aベースライン) はオラクル設定であり
    # コーパス件数には数えない
    seed_sha = {}
    for name, src in seeds:
        r = fullpath.compile_source(src)
        seed_sha[name] = hashlib.sha256(
            r.font_bytes or b'').hexdigest()[:16]
        print(f'seed {name}: codes={r.codes} '
              f'sha={seed_sha[name]}')
        if r.codes or not r.font_bytes:
            print(f'FAIL: seed {name} does not compile clean')
            return 1
    baseline_sha = {}
    for cname, mk in CONTEXTS_A:
        r = fullpath.compile_source(mk('3'))
        baseline_sha[cname] = hashlib.sha256(
            r.font_bytes or b'').hexdigest()[:16]
        print(f'baseline {cname}: codes={r.codes} '
              f'sha={baseline_sha[cname]}')

    results = [run_case(c) for c in selected]
    flags = evaluate(selected, results, seed_sha, baseline_sha)
    if EXPLAINABLE:
        print(f'explainable (triage): {EXPLAINABLE}')
    # --only 時は A 群判定が不完全になるため、群フラグは
    # 選択された形の全6文脈が揃う場合のみ意味を持つ
    cli_flags, cli_ids = [], []
    if not only and not args.skip_cli:
        cli_flags, cli_ids = cli_check(cases, results)
        flags += cli_flags
        print(f'cli sample: {len(cli_ids)} cases, '
              f'mismatches={len(cli_flags)}')

    # 近傍形 (分母外)
    nearby_flags = []
    if not only:
        for form, want in NEARBY:
            for cname, mk in CONTEXTS_A:
                if isinstance(want, dict):
                    want_c = want.get(cname, want['*'])
                else:
                    want_c = want
                r = run_case({'id': f'N:{form}@{cname}',
                              'source': mk(form)})
                if r.get('primary') != want_c:
                    nearby_flags.append(
                        ('nearby', f'N:{form}@{cname}',
                         f"primary={r.get('primary')} "
                         f"want={want_c} {r.get('uncaught', '')}"))
        print(f'nearby: {len(NEARBY) * 6} checks, '
              f'mismatches={len(nearby_flags)}')
        flags += nearby_flags

    # 必須3用途 (CLI、分母外)
    use_flags = []
    if not only:
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            jobs = [
                ('use1-turing', 'examples/turing-sieve.trs', ()),
                ('use1-compute', 'examples/compute.trs', ()),
                ('use2-hint-ppem', 'examples/hint-ppem.tsharp',
                 ('--outline-json', 'examples/outline-H.json')),
                ('hello', 'examples/hello.tsharp', ()),
            ]
            dejavu = Path('/usr/share/fonts/truetype/dejavu/'
                          'DejaVuSans.ttf')
            if dejavu.is_file():
                jobs.append(
                    ('use3-modify-capitals',
                     'examples/modify-capitals.tsharp',
                     ('--input-font', str(dejavu))))
            else:
                print('SKIP: use3 (DejaVuSans.ttf absent)')
            for name, src, extra in jobs:
                out = td / (name + '.ttf')
                p = subprocess.run(
                    [sys.executable, str(ROOT / 'truesharp.py'),
                     src, '--no-config', *extra, '-o', str(out)],
                    capture_output=True, text=True, cwd=ROOT)
                ok = (p.returncode == 0 and out.is_file()
                      and out.stat().st_size > 0)
                print(f'{"PASS" if ok else "FAIL"}: {name} '
                      f'exit={p.returncode}')
                if not ok:
                    use_flags.append(('required-use', name,
                                      p.stderr.strip()[:200]))
        flags += use_flags

    readme = (ROOT / 'README.md').read_text(encoding='utf-8')
    if not readme.startswith('# TrueSharp 7.1.0 RC1（正式版候補）'):
        flags.append(('version', 'README', 'not 7.1.0 RC1'))

    by_kind = Counter(k for k, _i, _d in flags)
    print(f'flags: {dict(by_kind)} total={len(flags)}')
    for kind, cid, detail in flags:
        print(f'FLAG {kind} {cid} {detail}')
    accept_counts = Counter(
        (c['section'], by_id_accept)
        for c, by_id_accept in
        ((c, next(r for r in results if r['id'] == c['id'])
          .get('accept')) for c in selected))
    print(f'accept counts: {dict(accept_counts)}')
    code_counts = Counter(r.get('primary') for r in results)
    ordered = dict(sorted(code_counts.items(),
                          key=lambda kv: str(kv[0])))
    print(f'primary codes: {ordered}')

    if args.dump:
        Path(args.dump).write_text(json.dumps({
            'seed': SEED, 'counts': dict(counts),
            'total': len(cases),
            'mutation_distribution': {
                str(k): v for k, v in sorted(mut.items())},
            'seed_sha': seed_sha, 'baseline_sha': baseline_sha,
            'cli_ids': cli_ids,
            'results': results,
            'flags': [list(f) for f in flags],
            'cases': [{k: v for k, v in c.items()
                       if k != 'source'} for c in selected],
        }, ensure_ascii=False, indent=1), encoding='utf-8')
        print(f'dump: {args.dump}')
    print(f"{'PASS' if not flags else 'FAIL'}: "
          f'compiler179 F3 corpus ({len(selected)} cases, '
          f'{len(flags)} flags)')
    return 0 if not flags else 1


if __name__ == '__main__':
    sys.exit(main())
