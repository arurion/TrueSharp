#!/usr/bin/env python3
"""compiler180 Track B (F8): compatibility / environment claim pins.

Pins the metadata upper bounds in pyproject.toml and the
invariants of docs/compatibility.md and reports/compiler180-b.md
so the claimed environment range cannot silently drift wider
than the measured combinations.  Network-free; counts are this
suite only and are not added to the acceptance denominator or
to the per-combination clean-environment denominators (10 each,
reported separately in reports/compiler180-b.md).
Not a GA/freeze/completion declaration.
"""
import os
import re

ROOT = os.path.dirname(os.path.abspath(__file__))

PASS = FAIL = 0


def check(name, cond, detail=''):
    global PASS, FAIL
    if cond:
        PASS += 1
    else:
        FAIL += 1
        print(f'FAIL {name} {detail}')


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding='utf-8') as fh:
        return fh.read()


def vtup(s):
    return tuple(int(x) for x in s.split('.'))


def spec_allows(spec, version):
    """Evaluate a comma specifier of >= / < clauses only."""
    v = vtup(version)
    for clause in spec.split(','):
        clause = clause.strip()
        m = re.fullmatch(r'(>=|<)([0-9]+(?:\.[0-9]+)*)', clause)
        if not m:
            return None
        bound = vtup(m.group(2))
        n = max(len(v), len(bound))
        vv = v + (0,) * (n - len(v))
        bb = bound + (0,) * (n - len(bound))
        if m.group(1) == '>=' and not vv >= bb:
            return False
        if m.group(1) == '<' and not vv < bb:
            return False
    return True


# --- pyproject metadata bounds ---------------------------------------
pyproject = read('pyproject.toml')

m = re.search(r'^version = "([^"]+)"', pyproject, re.M)
check('version 7.1.0 since compiler183', bool(m) and m.group(1) == '7.1.0',
      m.group(1) if m else 'missing')

m = re.search(r'^requires-python = "([^"]+)"', pyproject, re.M)
req_py = m.group(1) if m else ''
check('requires-python exact bound', req_py == '>=3.10,<3.14', req_py)
for ver, want in [('3.9.9', False), ('3.10.0', True), ('3.10.22', True),
                  ('3.11.18', True), ('3.12.3', True), ('3.13.18', True),
                  ('3.14.0', False), ('4.0.0', False)]:
    check(f'requires-python allows {ver} == {want}',
          spec_allows(req_py, ver) is want)

m = re.search(r'"fonttools([^"]*)"', pyproject)
ft_spec = m.group(1) if m else ''
check('fonttools exact bound', ft_spec == '>=4.46,<4.70', ft_spec)
for ver, want in [('4.45.9', False), ('4.46.0', True), ('4.65.0', True),
                  ('4.69.1', True), ('4.70.0', False), ('5.0.0', False)]:
    check(f'fonttools allows {ver} == {want}',
          spec_allows(ft_spec, ver) is want)

check('tomli condition kept for Python 3.10',
      '"tomli>=2.0; python_version < \\"3.11\\""' in pyproject)

# --- compatibility document invariants -------------------------------
doc = read('docs', 'compatibility.md')
for needle in [
        '**状態: TrueSharp 7.1.0（正式版、2026-12-30宣言）。**',
        'beta 期間中と RC 期間中は互換性を保証していませんでした。',
        '互換性の約束は宣言時点（2026-12-30）から効きます。',
        '正式版 `7.1.0`',
        'ソース言語',
        'CLI',
        '設定ファイル',
        '診断コード ID（`THxxx`、RC2 時点で全94コード）',
        '単一エラー時の発火条件',
        '生成意味論',
        'バイト同一性は保証しません',
        '診断コード ID は再利用しません',
        # not frozen (decision-record granularity)
        '文言',
        '複合エラー時の診断の優先順位',
        '前方一致略記',
        '契約は正式名だけです',
        # environment claim
        'Python**: 3.10〜3.13',
        '3.10.22／3.11.18／3.12.3／3.13.18',
        '3.14 以降は主張外です',
        '実測点 4.46.0／4.65.0／4.69.1',
        '4.46 未満と 4.70 以降は主張外です',
        '検証組合せは次の 6 件に限定',
        '全組合せは\n  主張しません',
        '`requires-python = ">=3.10,<3.14"`',
        '`fonttools>=4.46,<4.70`',
        '`tomli>=2.0; python_version < "3.11"`',
        '範囲内のすべての版・すべての組合せを実測したという\n主張ではありません',
        # deprecation procedure
        '非推奨化手順',
        '警告期間',
        '廃止はメジャー版（`8.0.0` 以降）でのみ',
        'リリースノートに列挙します',
        '移行方法',
        # maintenance
        '完成後の保守はベストエフォート',
        '次期版の約束はありません',
]:
    check(f'compatibility.md states {needle[:40]!r}', needle in doc)

for row in ['| 3.10.22 | 4.46.0 | 10/10 |',
            '| 3.10.22 | 4.65.0 | 10/10 |',
            '| 3.11.18 | 4.69.1 | 10/10 |',
            '| 3.12.3 | 4.46.0 | 10/10 |',
            '| 3.12.3 | 4.69.1 | 10/10 |',
            '| 3.13.18 | 4.69.1 | 10/10 |']:
    check(f'compatibility.md measured row {row}', row in doc)

# no wider claim sneaks in
for bad in ['3.14 以降も対応', '全組合せで実測済み',
            'すべての組合せを実測済み',
            '互換性を保証します', 'PyPI に公開しています']:
    check(f'compatibility.md does not claim {bad!r}', bad not in doc)

# --- measurement report invariants -----------------------------------
report = read('reports', 'compiler180-b.md')
for needle in [
        'ad31b97d5a9734028d4e903ca1bc51e175a8d35b',  # measured commit
        '3.13.18',
        '主張へ追加',
        '9d2643200f39f2b7356ff70b84173395e4befa2e69bff87dfb8edf9a2f4a2004',
        '44429d537b01aa67527b3bd0291d19c9f88fd4595f292c53f6cd723e42e75c75',
        'a44655de8212ebc828373a292d1b7892f679649248b79b774a2f53856833b55c',
        'Requires-Python: <3.14,>=3.10',
        'Requires-Dist: fonttools<4.70,>=4.46',
]:
    check(f'compiler180-b.md records {needle[:40]!r}', needle in report)
check('report keeps per-combination denominators (6 x 10/10)',
      report.count('10/10') >= 6)

print(f'== {PASS}/{PASS + FAIL} PASS')
raise SystemExit(0 if FAIL == 0 else 1)
