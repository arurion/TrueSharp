#!/usr/bin/env python3
"""compiler110 系統A: prep/fpgm program と cvt values の形。

残FAIL「必須テーブル内容の構造不正全般の残り」のうち
「prep・fpgm の program と cvt の values の形」を是正した。
実測 (是正前、3グリフ合成フォントの構築形・reader 残存形・
lazy 形): program 欠落・None・str/bytes/int/list/object の形と
Program.bytecode が bytes/str/list/None・多バイト要素 array の
形、assembly が文字列・非文字列要素の形は plan_bases・
make_plan・apply_modify・generate_payload で未捕捉
AttributeError/TypeError、program_from_source では受理
(保存時未捕捉例外) と入口で分かれた。cvt values 欠落・None
の形は入口により未捕捉例外か受理、list/str/bytes/tuple/dict
の形は全入口受理・保存時未捕捉例外、array('H'/'b'/'i'/'d'
等) の形は要素が黙って再解釈され件数・符号・値が化けたまま
保存された (array('i',[1,2]) が [0,1,0,2]、
array('H',[40000]) が [-25536] 等)。prep/fpgm/cvt 実体が
DefaultTable 生保持・compile 構築形・汎用サブクラスの形は
入口により未捕捉例外か受理に分かれ、program/values と
data/compile 戻り値が別内容でも全入口受理して保存は後者に
なる乖離もあった。未知版 OS/2 の生バイト保持等、意味が
定まる保持形は今回の対象にしていない (残FAILとして維持)。

是正は _check_table_entities を拡張し (既存コード TH070、
新規診断なし)、実 TTFont の実体化済み prep/fpgm/cvt について
実体クラスと program/values の形を全入口で判定することで
ある。実在フォントの prep/fpgm/cvt は全て対応テーブル
クラス＋Program(array('B') bytecode)/array('h') values で
あるため (システムフォント1,845件中 prep/fpgm 各1,693件・
cvt 1,695件で実測)、これらと prep/fpgm 相互配置・対応
クラス/Program/array のサブクラス・空 Program・assembly
列形・array('b') bytecode・対応クラス実体の冗長 data・
stub 形・lazy 未実体化・extract_outline・cap_height_ref・
glyph_point_count の対象限定受理は維持する。assembly の
内容 (未知ニーモニック等)・getBytecode/compile 戻り値の形は
compiler111 で TH070 とした (本スイートの旧期待2件は
是正対象そのものとして追随)。実体 None 等の既存文面・優先順は変えない。
正常入力の生成バイトは不変 (合成入力 673015a6643118e7…、
DejaVuSans Modify Align a44655de8212… は compiler83〜109
と一致)。システムフォントの誤拒否0確認は報告参照。
失敗は FAIL 明示・非0終了。GA・凍結・完了宣言ではない。
"""
from __future__ import annotations

import hashlib
import sys
import tempfile
from array import array
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "kit" / "patched"))
import fullfont  # noqa: E402
import generate as gen  # noqa: E402
import modify_proto as mp  # noqa: E402
import source as srcmod  # noqa: E402
from fontTools.ttLib import TTFont  # noqa: E402
from fontTools.ttLib.tables.DefaultTable import DefaultTable  # noqa: E402
from fontTools.ttLib.tables._c_v_t import table__c_v_t  # noqa: E402
from fontTools.ttLib.tables._f_p_g_m import table__f_p_g_m  # noqa: E402
from fontTools.ttLib.tables._p_r_e_p import table__p_r_e_p  # noqa: E402
from fontTools.ttLib.tables.ttProgram import Program  # noqa: E402

RESULTS: list[tuple[str, bool, str]] = []
MALIGN = ('VerticalPair.Leftmost.AlignToGrid(); '
          'Baseline.AlignToGrid();')
GLYPH_SRC = f'glyph("A") {{ {MALIGN} }}'
DEJAVU = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
DEJAVU_MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
NOTO_MONO = '/usr/share/fonts/truetype/noto/NotoMono-Regular.ttf'
NOTO_EMOJI = '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
LIBERATION_SERIF = ('/usr/share/fonts/truetype/liberation/'
                    'LiberationSerif-Regular.ttf')
SAZANAMI = (Path(__file__).resolve().parents[4]
            / 'projects/github-review/OpenSyobonAction'
            / 'res/sazanami-gothic.ttf')
RECT_H = [[(100, 0), (100, 1400), (900, 1400), (900, 0)]]
RECT_A = [[(200, 0), (200, 700), (800, 700), (800, 0)]]


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def build_base(path):
    fullfont.make(path, [('H', 0x48, RECT_H), ('A', 0x41, RECT_A)],
                  [1000, 1000], lsbs=[100, 200])


def expect_th070(label, fn, *needles):
    try:
        fn()
        check(label, False, '(受理された)')
    except (gen.GenerateError, mp.ModifyError) as e:
        check(label, e.code == mp.TH070
              and all(n in e.message for n in needles),
              f"({e.code}: {e.message})")
    except Exception as e:  # 未捕捉例外は FAIL として明示
        check(label, False, f'(未捕捉 {type(e).__name__}: {e})')


def make_font(td, mutate=lambda f: None, form='constructed'):
    base = str(Path(td) / 'base.ttf')
    build_base(base)
    if form == 'lazy':
        font = TTFont(base, lazy=True, recalcBBoxes=False)
    else:
        font = TTFont(base, recalcBBoxes=False)
        _order = font.getGlyphOrder()
        for tag in list(font.keys()):
            _table = font[tag]
        if form == 'constructed':
            font.reader = None
    mutate(font)
    return font


def prog_table(tag, program='missing'):
    table = table__p_r_e_p() if tag == 'prep' else table__f_p_g_m()
    if program != 'missing':
        table.program = program
    return table


def cvt_table(values='missing'):
    table = table__c_v_t()
    if values != 'missing':
        table.values = values
    return table


def bytecode_prog(bytecode):
    program = Program()
    program.bytecode = bytecode
    return program


def assembly_prog(assembly):
    program = Program()
    program.assembly = assembly
    return program


def set_entity(tag, value):
    return lambda f: f.tables.__setitem__(tag, value)


class FakeProg:
    """getBytecode でバイト列になる構築形 (既存受理)。"""

    def getBytecode(self):
        return b'\x00'


class DuckTable:
    """compile でバイト列になる構築形 (prep/cvt では乖離)。"""

    def __init__(self, data):
        self.data = data

    def compile(self, font):
        return self.data


class GenericSub(DefaultTable):
    pass


def main() -> int:
    with tempfile.TemporaryDirectory() as td:
        plan = mp.make_plan(make_font(td),
                            mp.ModifyConfig(), mp.Payload())
    entries = (
        ('plan_bases',
         lambda font: mp.plan_bases(font, mp.ModifyConfig(),
                                    False)),
        ('make_plan',
         lambda font: mp.make_plan(font, mp.ModifyConfig(),
                                   mp.Payload())),
        ('apply_modify 迂回',
         lambda font: mp.apply_modify(font, mp.ModifyConfig(),
                                      mp.Payload(), plan)),
        ('generate_payload',
         lambda font: gen.generate_payload(
             font, mp.ModifyConfig(), gen.Program())),
        ('program_from_source',
         lambda font: srcmod.program_from_source(
             font, GLYPH_SRC)),
    )

    def proper(font):
        p = Program()
        p.fromBytecode(b'\x00')
        font.tables['prep'] = prog_table('prep', p)
        p = Program()
        p.fromBytecode(b'\x00')
        font.tables['fpgm'] = prog_table('fpgm', p)
        font.tables['cvt '] = cvt_table(array('h', [1, -2]))

    # --- 正常形 (prep/fpgm/cvt 付き) は全入口で受理する ---
    for entry_label, entry in entries:
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, proper)
            try:
                entry(font)
                accepted = True
            except Exception:
                accepted = False
            check(f'正常形 prep/fpgm/cvt -> {entry_label} 受理',
                  accepted)

    # --- program 欠落・None・str は prep/fpgm 全入口で TH070 ---
    # (是正前は4入口未捕捉例外・program_from_source 受理)
    for tag in ('prep', 'fpgm'):
        for label, program, needle in (
                ('欠落', 'missing', 'program がなく'),
                ('None', None, 'program が命令列でなく'),
                ('str', 'abc', 'program が命令列でなく')):
            for entry_label, entry in entries:
                with tempfile.TemporaryDirectory() as td:
                    font = make_font(
                        td, set_entity(tag, prog_table(tag, program)))
                    expect_th070(
                        f'{tag}.program={label} -> '
                        f'{entry_label} TH070',
                        lambda font=font, entry=entry: entry(font),
                        f'テーブル {tag} の', needle)
    # program の型の変種 (prep)。
    for label, program in (('bytes', b'\x00'), ('int', 123),
                           ('list', [0]), ('dict', {}),
                           ('object', object()), ('bool', True)):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(
                td, set_entity('prep', prog_table('prep', program)))
            expect_th070(
                f'prep.program={label} -> make_plan TH070',
                lambda font=font: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                'テーブル prep の program が命令列でなく')
    # Program 内部形の不正。
    for label, program, needle in (
            ('bytecode=bytes', bytecode_prog(b'\x00'),
             'program.bytecode がバイト列でなく'),
            ('bytecode=str', bytecode_prog('ab'),
             'program.bytecode がバイト列でなく'),
            ('bytecode=list', bytecode_prog([0, 1]),
             'program.bytecode がバイト列でなく'),
            ('bytecode=None', bytecode_prog(None),
             'program.bytecode がバイト列でなく'),
            ('bytecode=array H', bytecode_prog(array('H', [1])),
             'program.bytecode がバイト列でなく'),
            ('bytecode=array i', bytecode_prog(array('i', [1])),
             'program.bytecode がバイト列でなく'),
            ('assembly=str', assembly_prog('SVTCA[0]'),
             'program.assembly が文字列の列でなく'),
            ('assembly=list int', assembly_prog([123]),
             'program.assembly が文字列の列でなく'),
            ('assembly=dict', assembly_prog({}),
             'program.assembly が文字列の列でなく')):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(
                td, set_entity('prep', prog_table('prep', program)))
            expect_th070(
                f'prep.program {label} -> make_plan TH070',
                lambda font=font: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                'テーブル prep の', needle)
    with tempfile.TemporaryDirectory() as td:
        program = Program()
        program.fromBytecode(b'\x00')
        program.getBytecode = None
        font = make_font(
            td, set_entity('prep', prog_table('prep', program)))
        expect_th070(
            'prep.program getBytecode=None -> make_plan TH070',
            lambda: mp.make_plan(font, mp.ModifyConfig(),
                                 mp.Payload()),
            'テーブル prep の program が命令列でなく')

    # --- cvt values 欠落・list・array i は全入口で TH070 ---
    # (是正前は欠落が入口で分かれ、list は全入口受理・
    # 保存時未捕捉例外、array i は黙って再解釈された)
    for label, values, needle in (
            ('欠落', 'missing', 'values がなく'),
            ('list', [1, 2], 'values が int16 配列でなく'),
            ('array i', array('i', [1, 2]),
             'values が int16 配列でなく')):
        for entry_label, entry in entries:
            with tempfile.TemporaryDirectory() as td:
                font = make_font(
                    td, set_entity('cvt ', cvt_table(values)))
                expect_th070(
                    f'cvt.values={label} -> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    'テーブル cvt の', needle)
    # values の型の変種。
    for label, values in (
            ('None', None), ('str', 'ab'), ('bytes', b'\x00\x01'),
            ('int', 3), ('tuple', (1, 2)), ('dict', {0: 1}),
            ('object', object()), ('bool', True),
            ('array H', array('H', [40000])),
            ('array b', array('b', [1, 2])),
            ('array d', array('d', [1.5]))):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(
                td, set_entity('cvt ', cvt_table(values)))
            expect_th070(
                f'cvt.values={label} -> make_plan TH070',
                lambda font=font: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                'テーブル cvt の values が int16 配列でなく')

    # --- 実体クラス不正 (生保持・compile 構築形・汎用
    # サブクラス) は全入口で TH070 ---
    # (是正前は入口により未捕捉例外か受理、program/values と
    # data/compile 戻り値の乖離も全入口受理された)
    def raw_table(tag, data):
        table = DefaultTable(tag)
        table.data = data
        return table

    def generic_prep():
        table = GenericSub('prep')
        p = Program()
        p.fromBytecode(b'\x00')
        table.program = p
        table.data = b'\x01'    # 走査内容と保存内容が乖離
        return table

    def generic_cvt():
        table = GenericSub('cvt ')
        table.values = array('h', [1])
        table.data = b'\x00\x02'    # 走査内容と保存内容が乖離
        return table

    for label, tag, table, needle in (
            ('prep DefaultTable生保持', 'prep',
             raw_table('prep', b'\x00\x01'),
             'prep/fpgm テーブルでなく'),
            ('cvt DefaultTable生保持', 'cvt ',
             raw_table('cvt ', b'\x00\x01'),
             'cvt テーブルでなく'),
            ('prep 汎用サブクラス乖離', 'prep', generic_prep(),
             'prep/fpgm テーブルでなく'),
            ('cvt 汎用サブクラス乖離', 'cvt ', generic_cvt(),
             'cvt テーブルでなく')):
        for entry_label, entry in entries:
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, set_entity(tag, table))
                expect_th070(
                    f'{label} -> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    needle)
    for label, tag, table, needle in (
            ('fpgm DefaultTable生保持', 'fpgm',
             raw_table('fpgm', b'\x00'),
             'prep/fpgm テーブルでなく'),
            ('prep compile構築形', 'prep', DuckTable(b'\x00'),
             'prep/fpgm テーブルでなく'),
            ('fpgm compile構築形', 'fpgm', DuckTable(b'\x00'),
             'prep/fpgm テーブルでなく'),
            ('cvt compile構築形', 'cvt ', DuckTable(b'\x00\x01'),
             'cvt テーブルでなく')):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, set_entity(tag, table))
            expect_th070(
                f'{label} -> make_plan TH070',
                lambda font=font: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                needle)
    with tempfile.TemporaryDirectory() as td:
        table = table__p_r_e_p()
        table.values = array('h', [1])
        font = make_font(td, set_entity('cvt ', table))
        expect_th070(
            'cvt prepクラス実体 -> make_plan TH070',
            lambda: mp.make_plan(font, mp.ModifyConfig(),
                                 mp.Payload()),
            'cvt テーブルでなく')

    # reader 残存形・lazy 形も同一境界 (生バイト列から
    # 復活させない)。
    for label, tag, table in (
            ('prep.program=str', 'prep', prog_table('prep', 'x')),
            ('cvt.values=list', 'cvt ', cvt_table([1]))):
        for entry_label, entry in (entries[0], entries[1],
                                   entries[4]):
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, set_entity(tag, table),
                                 form='reader')
                expect_th070(
                    f'{label} reader残存 -> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    '構造として読めない')
                check(f'{label} reader残存 -> '
                      f'{entry_label} 拒否で復活なし',
                      font.tables[tag] is table)
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, set_entity(tag, table),
                             form='lazy')
            expect_th070(
                f'{label} lazy -> make_plan TH070',
                lambda font=font: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                '構造として読めない')

    # モードによらず止める (replace でも構造不正入力)。
    for mode in ('keep', 'replace', 'keep-append'):
        cfg = mp.ModifyConfig(components={
            'prep': mode, 'fpgm': mode, 'cvt': mode,
            'glyph_instr': mode})
        with tempfile.TemporaryDirectory() as td:
            font = make_font(
                td, set_entity('prep', prog_table('prep', 'x')))
            expect_th070(
                f'prep.program=str mode={mode} -> make_plan TH070',
                lambda font=font, cfg=cfg: mp.make_plan(
                    font, cfg, mp.Payload()),
                'program が命令列でなく')
        with tempfile.TemporaryDirectory() as td:
            font = make_font(
                td, set_entity('cvt ', cvt_table([1])))
            expect_th070(
                f'cvt.values=list mode={mode} -> make_plan TH070',
                lambda font=font, cfg=cfg: mp.make_plan(
                    font, cfg, mp.Payload()),
                'values が int16 配列でなく')

    # --- 優先順・既存文面は維持する ---
    with tempfile.TemporaryDirectory() as td:
        def mutate(font):
            font.tables['prep'] = prog_table('prep', 'x')
            font.tables['hmtx'] = None
        font = make_font(td, mutate)
        expect_th070('prep.program=str+hmtx実体None -> make_plan は'
                     '必須文面',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     '必須テーブル hmtx の実体が None')
    for tag in ('prep', 'fpgm', 'cvt '):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, set_entity(tag, None))
            expect_th070(
                f'{tag}実体None -> make_plan は既存文面 (維持)',
                lambda font=font: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                f'テーブル {tag} の実体が None')
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, set_entity('prep', 'x'))
        expect_th070('prep実体=str -> make_plan は既存文面 (維持)',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     'テーブル prep の実体がテーブルでなく')
    # apply_modify は部分変更前に止まり集合・順を変えない。
    with tempfile.TemporaryDirectory() as td:
        table = prog_table('prep', 'x')
        font = make_font(td, set_entity('prep', table))
        before_keys = set(font.keys())
        before_order = list(font.getGlyphOrder())
        expect_th070('prep.program=str -> apply_modify TH070 '
                     '(部分変更なし確認用)',
                     lambda: mp.apply_modify(
                         font, mp.ModifyConfig(), mp.Payload(), plan),
                     'program が命令列でなく')
        check('apply_modify 拒否でテーブル集合・グリフ順不変',
              set(font.keys()) == before_keys
              and list(font.getGlyphOrder()) == before_order
              and font.tables['prep'] is table)

    # --- 正当な形・既存受理は維持する ---
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, proper)
        mp.apply_modify(font, mp.ModifyConfig(), mp.Payload(),
                        mp.make_plan(font, mp.ModifyConfig(),
                                     mp.Payload()))
        out = str(Path(td) / 'out.ttf')
        font.save(out)
        reloaded = TTFont(out)
        check('正常形 prep/fpgm/cvt -> 保存・再読込で保持',
              reloaded['prep'].program.getBytecode() == b'\x00'
              and reloaded['fpgm'].program.getBytecode() == b'\x00'
              and list(reloaded['cvt '].values) == [1, -2])
    # prep/fpgm 相互配置・対応クラスサブクラス。
    for label, tag, table in (
            ('prep fpgmクラス実体', 'prep',
             prog_table('fpgm', bytecode_prog(array('B', [0])))),
            ('fpgm prepクラス実体', 'fpgm',
             prog_table('prep', bytecode_prog(array('B', [0]))))):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, set_entity(tag, table))
            check(f'{label} -> make_plan 受理 (既存境界)',
                  mp.make_plan(font, mp.ModifyConfig(),
                               mp.Payload()) is not None)
    sub_prep = type('table__p_r_e_p_sub', (table__p_r_e_p,), {})
    with tempfile.TemporaryDirectory() as td:
        table = object.__new__(sub_prep)
        table.tableTag = 'prep'
        table.program = bytecode_prog(array('B', [0]))
        font = make_font(td, set_entity('prep', table))
        check('prep 対応クラスサブクラス -> make_plan 受理',
              mp.make_plan(font, mp.ModifyConfig(),
                           mp.Payload()) is not None)
    # Program 形の既存受理。
    sub_prog = type('SubProg', (Program,), {})
    program = sub_prog()
    program.fromBytecode(b'\x00')

    class ArrB(array):
        pass

    class ArrH(array):
        pass

    for label, program in (
            ('Programサブクラス', program),
            ('空Program', Program()),
            ('assembly list', assembly_prog(['SVTCA[0]'])),
            ('assembly tuple', assembly_prog(('SVTCA[0]',))),
            ('assembly空list', assembly_prog([])),
            ('bytecode array b',
             bytecode_prog(array('b', [0, -1]))),
            ('bytecode array Bサブクラス',
             bytecode_prog(ArrB('B', [0])))):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(
                td, set_entity('prep', prog_table('prep', program)))
            check(f'prep.program {label} -> make_plan 受理',
                  mp.make_plan(font, mp.ModifyConfig(),
                               mp.Payload()) is not None)
    # compiler111 追随: getBytecode 構築形と、bytecode と
    # 乖離する冗長 assembly は TH070 (是正対象そのもの)。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td, set_entity('prep', prog_table('prep', FakeProg())))
        expect_th070('prep.program getBytecode構築形 -> '
                     'make_plan TH070 (compiler111)',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     'テーブル prep の program が命令列でなく')
    with tempfile.TemporaryDirectory() as td:
        program = bytecode_prog(array('B', [0]))
        program.assembly = ['NOPE']    # bytecode と乖離する冗長欄
        table = prog_table('prep', program)
        table.data = b'\x01'    # 対応クラスでは読まれない冗長欄
        font = make_font(td, set_entity('prep', table))
        expect_th070('prep bytecode正常+乖離assembly -> '
                     'make_plan TH070 (compiler111)',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     'program.assembly が命令列として読めない')
    with tempfile.TemporaryDirectory() as td:
        program = bytecode_prog(array('B', [0]))
        program.assembly = ['SVTCA[0]']    # bytecode と一致
        table = prog_table('prep', program)
        table.data = b'\x01'    # 対応クラスでは読まれない冗長欄
        font = make_font(td, set_entity('prep', table))
        check('prep bytecode正常+一致assembly/冗長data -> '
              'make_plan 受理 (既存境界)',
              mp.make_plan(font, mp.ModifyConfig(),
                           mp.Payload()) is not None)
    for label, values in (
            ('array h', array('h', [1, -2])),
            ('array h空', array('h', [])),
            ('array hサブクラス', ArrH('h', [1]))):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(
                td, set_entity('cvt ', cvt_table(values)))
            check(f'cvt.values {label} -> make_plan 受理',
                  mp.make_plan(font, mp.ModifyConfig(),
                               mp.Payload()) is not None)
    with tempfile.TemporaryDirectory() as td:
        table = cvt_table(array('h', [1]))
        table.data = b'\x00\x02'    # 対応クラスでは冗長欄
        font = make_font(td, set_entity('cvt ', table))
        check('cvt values正常+冗長data -> make_plan 受理 '
              '(既存境界)',
              mp.make_plan(font, mp.ModifyConfig(),
                           mp.Payload()) is not None)
    # stub 形は実体 None の既存境界だけを維持する。
    check('stub 辞書形 prep値None -> 本判定受理 (維持)',
          mp._check_table_entities({'prep': None}) is None)
    check('stub tables形 prep実体object -> 本判定受理 (維持)',
          mp._check_table_entities(SimpleNamespace(
              tables={'prep': object()})) is None)
    expect_th070('stub tables形 prep実体None -> 本判定 TH070 (維持)',
                 lambda: mp._check_table_entities(SimpleNamespace(
                     tables={'prep': None})),
                 'テーブル prep の実体が None')
    # lazy 未実体化は本判定で実体化しない。
    if Path(DEJAVU).is_file():
        font = TTFont(DEJAVU, lazy=True, recalcBBoxes=False)
        _order = font.getGlyphOrder()
        mp._check_table_entities(font)
        check('lazy 未実体化 -> 本判定受理・prep/fpgm/cvt未実体化',
              'prep' not in font.tables
              and 'fpgm' not in font.tables
              and 'cvt ' not in font.tables)
        check('正常形 -> open_input 受理',
              mp.open_input(DEJAVU) is not None)
    # 対象限定入口は対象外テーブルの program 不正を受理する。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td, set_entity('prep', prog_table('prep', 'x')))
        check('prep.program=str -> extract 受理 (既存境界)',
              gen.extract_outline(font, 1)[0] == RECT_H)
        check('prep.program=str -> cap_height_ref 受理 (既存境界)',
              gen.cap_height_ref(font) == 1400)
        check('prep.program=str -> glyph_point_count 受理 '
              '(既存境界)',
              mp.glyph_point_count(font, 1) == 4)

    # --- 実フォント (誤拒否なし) ---
    for label, path in (('DejaVuSans', DEJAVU),
                        ('LiberationSerif', LIBERATION_SERIF),
                        ('DejaVuSansMono', DEJAVU_MONO),
                        ('NotoMono', NOTO_MONO),
                        ('Sazanami', str(SAZANAMI))):
        if not Path(path).is_file():
            check(f'{label} 本判定 (ファイル無しのため対象外)',
                  True)
            continue
        font = TTFont(path, lazy=True, recalcBBoxes=False)
        _order = font.getGlyphOrder()
        for tag in list(font.keys()):
            if tag != 'GlyphOrder':
                _table = font[tag]
        mp._check_table_entities(font)
        check(f'{label} 全テーブル実体化・本判定・plan_bases 受理',
              mp.plan_bases(font, mp.ModifyConfig(), False)
              is not None,
              f"(numGlyphs={font['maxp'].numGlyphs})")
    if Path(NOTO_EMOJI).is_file():
        expect_th070('NotoColorEmoji (glyf無し) -> open_input TH070',
                     lambda: mp.open_input(NOTO_EMOJI),
                     '必須テーブル glyf がない')

    # --- 生成バイト不変 (正常入力) ---
    with tempfile.TemporaryDirectory() as td:
        base = str(Path(td) / 'base.ttf')
        fullfont.make(base, [('H', 0x48, RECT_H),
                             ('A', 0x41, RECT_H)],
                      [1000, 1000], lsbs=[100, 100])
        out = str(Path(td) / 'out.ttf')
        srcmod.modify_source(base, out, mp.ModifyConfig(),
                             GLYPH_SRC)
        digest = hashlib.sha256(
            Path(out).read_bytes()).hexdigest()
        check('合成正常入力 modify_source 出力バイト不変',
              digest.startswith('673015a6643118e7'),
              f'({digest[:16]}…)')
    if Path(DEJAVU).is_file():
        with tempfile.TemporaryDirectory() as td:
            out = str(Path(td) / 'out.ttf')
            srcmod.modify_source(
                DEJAVU, out, mp.ModifyConfig(),
                f'glyph("H") {{ {MALIGN} }}')
            digest = hashlib.sha256(
                Path(out).read_bytes()).hexdigest()
            check('DejaVuSans Modify Align 出力バイト不変',
                  digest.startswith('a44655de8212'),
                  f'({digest[:12]}…)')

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"== {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == '__main__':
    raise SystemExit(main())
