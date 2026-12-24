#!/usr/bin/env python3
"""compiler111 系統A: program.assembly の内容と
getBytecode/compile 戻り値の形。

compiler110 残FAIL「program.assembly の内容、
getBytecode/compile 戻り値の形」を是正した。実測 (是正前、
3グリフ合成フォントの構築形): assembly のみの未知
ニーモニック・構文不正・PUSH 範囲外・INSTR999 等は
plan_bases・make_plan・apply_modify・generate_payload で
未捕捉 KeyError/tt_instructions_error/AssertionError/
AttributeError、program_from_source では受理 (保存時
未捕捉例外) となった。bytecode と併存する assembly は
乖離・不正・文字列でない形でも全入口受理され、保存は
bytecode 側だけが残り assembly は黙って落ちた。
getBytecode 構築形 (Program でない形) は戻り値が
str/list/int/None/array の形で未捕捉例外・黙った再解釈・
保存時例外に分かれ、状態依存・例外・bytecode と別内容を
返す getBytecode/_assemble/compile/tobytes 上書き
(サブクラス・インスタンス影)、program/bytecode
プロパティ、assembly list の状態依存走査も全入口受理され
走査内容と保存内容が乖離した。グリフ program も
bytecode と乖離する assembly・状態依存/別内容の
getBytecode が受理された (assembly のみの不正内容は
従来も TH070、program_from_source のグリフ構造判定なしは
既存境界として残る)。

是正は、判定で対象の getBytecode/compile を呼ばず
(任意コード実行・副作用・呼ぶたびに変わる戻り値を避ける)、
fontTools そのものの振る舞い (上書きなし) であることだけを
確かめ、assembly の内容は素の Program の複製で組み立てて
検証し、bytecode と併存する場合は一致を要求することである
(既存コード TH070、新規診断なし)。上書きのない
サブクラス・空 Program・assembly 列形・array('b')
bytecode・bytecode と一致する assembly
(getAssembly(preserve=True) 生成形を含む)・対応クラス
実体の冗長 data・stub 形・lazy 未実体化・対象限定入口の
既存受理は維持する。getAssembly(preserve=False) の
PUSH 統合形は符号化が bytecode と異なる場合は乖離として
止める。prep/fpgm 以外の保持テーブルの compile
上書き/構築形、グリフ実体の compile 上書きは残FAIL。
正常入力の生成バイトは不変 (合成入力 673015a6643118e7…、
DejaVuSans Modify Align a44655de8212… は compiler83〜110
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


def prog_table(tag, program):
    table = table__p_r_e_p() if tag == 'prep' else table__f_p_g_m()
    table.program = program
    return table


def asm_prog(assembly):
    program = Program()
    program.assembly = assembly
    return program


def bc_prog(bytecode, assembly=None):
    program = Program()
    program.bytecode = array('B', bytecode)
    if assembly is not None:
        program.assembly = assembly
    return program


def set_entity(tag, value):
    return lambda f: f.tables.__setitem__(tag, value)


class DuckProg:
    """getBytecode 構築形。判定で呼ばれてはならない。"""

    def __init__(self, value=b'\x00'):
        self.value = value
        self.calls = 0

    def getBytecode(self):
        self.calls += 1
        if isinstance(self.value, Exception):
            raise self.value
        return self.value


def sub_table(cls, program, tag='prep'):
    table = object.__new__(cls)
    table.tableTag = tag
    table.program = program
    return table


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

    def accepted(label, mutate):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, mutate)
            try:
                mp.make_plan(font, mp.ModifyConfig(), mp.Payload())
                ok = True
            except Exception:
                ok = False
            check(label, ok)

    # --- 正常形は全入口で受理する ---
    def proper(font):
        font.tables['prep'] = prog_table('prep', asm_prog(
            ['SVTCA[0]']))
        font.tables['fpgm'] = prog_table(
            'fpgm', bc_prog([0], ['SVTCA[0]']))
    for entry_label, entry in entries:
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, proper)
            try:
                entry(font)
                ok = True
            except Exception:
                ok = False
            check(f'正常形 assembly/一致assembly -> '
                  f'{entry_label} 受理', ok)

    # --- assembly のみの不正内容は全入口で TH070 ---
    # (是正前は4入口未捕捉例外・program_from_source 受理)
    for tag in ('prep', 'fpgm'):
        for entry_label, entry in entries:
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, set_entity(
                    tag, prog_table(tag, asm_prog(['NOPE[ ]']))))
                expect_th070(
                    f'{tag}.assembly 未知 -> {entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    f'テーブル {tag} の',
                    'program.assembly が命令列として読めない')
    for label, assembly in (
            ('構文不正', ['@@@']),
            ('引数ビット不正', ['SVTCA[012]']),
            ('PUSHB範囲外', ['PUSHB[ ]', '999']),
            ('PUSHW範囲外', ['PUSHW[ ]', '40000']),
            ('INSTR999', ['INSTR999[ ]']),
            ('小文字', ['svtca[0]']),
            ('数値のみ', ['123']),
            ('NPUSHB 300要素',
             ['NPUSHB[ ]'] + [str(i % 256) for i in range(300)])):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, set_entity(
                'prep', prog_table('prep', asm_prog(assembly))))
            expect_th070(
                f'prep.assembly {label} -> make_plan TH070',
                lambda font=font: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                'program.assembly が命令列として読めない')

    # --- bytecode と併存する assembly の乖離・不正 ---
    # (是正前は全入口受理・保存で assembly が黙って落ちた)
    for entry_label, entry in entries:
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, set_entity('prep', prog_table(
                'prep', bc_prog([0], ['SVTCA[1]']))))
            expect_th070(
                f'prep bytecode+乖離assembly -> '
                f'{entry_label} TH070',
                lambda font=font, entry=entry: entry(font),
                'program.assembly と bytecode が一致せず')
    for label, program, needle in (
            ('不正assembly', bc_prog([0], ['NOPE']),
             'program.assembly が命令列として読めない'),
            ('非文字列assembly', bc_prog([0], [123]),
             'program.assembly が文字列の列でなく'),
            ('文字列assembly', bc_prog([0], 'SVTCA[0]'),
             'program.assembly が文字列の列でなく'),
            ('空bytecode+assembly', bc_prog([], ['SVTCA[0]']),
             'program.assembly と bytecode が一致せず')):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, set_entity(
                'prep', prog_table('prep', program)))
            expect_th070(
                f'prep {label} -> make_plan TH070',
                lambda font=font: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                needle)

    # --- getBytecode 構築形 (Program でない形) ---
    # (是正前は戻り値の形で未捕捉例外・再解釈・保存時例外)
    for label, value in (('bytes', b'\x00'), ('str', 'ab')):
        for entry_label, entry in entries:
            duck = DuckProg(value)
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, set_entity(
                    'prep', prog_table('prep', duck)))
                expect_th070(
                    f'prep getBytecode構築形 {label} -> '
                    f'{entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    'program が命令列でなく')
                check(f'prep getBytecode構築形 {label} -> '
                      f'{entry_label} 判定で呼ばない',
                      duck.calls == 0)
    for label, value in (
            ('list', [0, 1]), ('int', 3), ('None', None),
            ('array', array('B', [0])),
            ('bytearray', bytearray(b'\x00')),
            ('例外', RuntimeError('boom'))):
        duck = DuckProg(value)
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, set_entity(
                'prep', prog_table('prep', duck)))
            expect_th070(
                f'prep getBytecode構築形 {label} -> '
                'make_plan TH070',
                lambda font=font: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                'program が命令列でなく')
            check(f'prep getBytecode構築形 {label} -> '
                  '判定で呼ばない', duck.calls == 0)

    # --- getBytecode/_assemble 上書き ---
    class ProgOverride(Program):
        def __init__(self):
            self.calls = 0

        def getBytecode(self):
            self.calls += 1
            return b'\x01'    # bytecode と別内容

    class ProgAsmOverride(Program):
        def _assemble(self):
            self.bytecode = array('B', [1])

    override = ProgOverride()
    override.bytecode = array('B', [0])
    for entry_label, entry in entries:
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, set_entity(
                'prep', prog_table('prep', override)))
            expect_th070(
                f'prep Program.getBytecode上書き -> '
                f'{entry_label} TH070',
                lambda font=font, entry=entry: entry(font),
                'program.getBytecode が上書きされており')
    check('prep Program.getBytecode上書き -> 判定で呼ばない',
          override.calls == 0)
    shadow = bc_prog([0])
    shadow.getBytecode = lambda: b'\x01'
    none_shadow = bc_prog([0])
    none_shadow.getBytecode = None
    asm_override = ProgAsmOverride()
    asm_override.assembly = ['SVTCA[0]']
    for label, program, needle in (
            ('インスタンス影', shadow,
             'program.getBytecode が上書きされており'),
            ('インスタンス影None', none_shadow,
             'program が命令列でなく'),
            ('_assemble上書き', asm_override,
             'program._assemble が上書きされており')):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, set_entity(
                'prep', prog_table('prep', program)))
            expect_th070(
                f'prep Program {label} -> make_plan TH070',
                lambda font=font: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                needle)

    # --- compile 上書き (サブクラス・インスタンス影) ---
    class table__p_r_e_p_ov(table__p_r_e_p):
        def compile(self, font):
            self.calls = getattr(self, 'calls', 0) + 1
            return b'\x01'    # program と別内容

    class table__p_r_e_p_bad(table__p_r_e_p):
        def compile(self, font):
            return 'ab'

    class table__p_r_e_p_raise(table__p_r_e_p):
        def compile(self, font):
            raise RuntimeError('boom')

    class table__f_p_g_m_ov(table__f_p_g_m):
        def compile(self, font):
            return b'\x01'

    compile_table = sub_table(table__p_r_e_p_ov, bc_prog([0]))
    for entry_label, entry in entries:
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, set_entity('prep', compile_table))
            expect_th070(
                f'prep compile上書き -> {entry_label} TH070',
                lambda font=font, entry=entry: entry(font),
                'テーブル prep の compile が上書きされており')
    check('prep compile上書き -> 判定で呼ばない',
          getattr(compile_table, 'calls', 0) == 0)
    compile_shadow = prog_table('prep', bc_prog([0]))
    compile_shadow.compile = lambda font: b'\x01'
    for label, tag, table in (
            ('compile戻り値str', 'prep',
             sub_table(table__p_r_e_p_bad, bc_prog([0]))),
            ('compile例外', 'prep',
             sub_table(table__p_r_e_p_raise, bc_prog([0]))),
            ('compileインスタンス影', 'prep', compile_shadow),
            ('fpgm compile上書き', 'fpgm',
             sub_table(table__f_p_g_m_ov, bc_prog([0]),
                       tag='fpgm'))):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, set_entity(tag, table))
            expect_th070(
                f'{label} -> make_plan TH070',
                lambda font=font: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                f'テーブル {tag} の compile が上書きされており')

    # --- tobytes/走査/プロパティ/属性取得の上書き ---
    class ArrOverride(array):
        def tobytes(self):
            return b'\x01'

    class EvilList(list):
        def __init__(self):
            super().__init__(['SVTCA[0]'])
            self.n = 0

        def __iter__(self):
            self.n += 1
            return iter(['SVTCA[0]'] if self.n % 2
                        else ['SVTCA[1]'])

    class table__p_r_e_p_prop(table__p_r_e_p):
        @property
        def program(self):
            self._n = getattr(self, '_n', 0) + 1
            return bc_prog([self._n % 2])

        @program.setter
        def program(self, value):
            pass

    class ProgBytecodeProp(Program):
        @property
        def bytecode(self):
            self._n = getattr(self, '_n', 0) + 1
            return array('B', [self._n % 2])

        @bytecode.setter
        def bytecode(self, value):
            pass

    class ProgGetAttr(Program):
        def __getattribute__(self, name):
            return object.__getattribute__(self, name)

    class table__p_r_e_p_getattr(table__p_r_e_p):
        def __getattribute__(self, name):
            return object.__getattribute__(self, name)

    class EvilDict(dict):
        pass

    evil_dict_prog = bc_prog([0])
    evil_dict_prog.__dict__ = EvilDict(evil_dict_prog.__dict__)
    evil_dict_table = prog_table('prep', bc_prog([0]))
    evil_dict_table.__dict__ = EvilDict(evil_dict_table.__dict__)
    arr_prog = Program()
    arr_prog.bytecode = ArrOverride('B', [0])
    getattr_prog = ProgGetAttr()
    getattr_prog.bytecode = array('B', [0])
    for label, table, needle in (
            ('bytecode.tobytes上書き',
             prog_table('prep', arr_prog),
             'program.bytecode.tobytes が上書きされており'),
            ('assembly走査上書き',
             prog_table('prep', asm_prog(EvilList())),
             'program.assembly の走査が上書きされており'),
            ('programプロパティ',
             sub_table(table__p_r_e_p_prop, bc_prog([0])),
             'テーブル prep の program が上書きされており'),
            ('bytecodeプロパティ',
             prog_table('prep', ProgBytecodeProp()),
             'program.bytecode が上書きされており'),
            ('Program属性取得上書き',
             prog_table('prep', getattr_prog),
             'program の属性取得が上書きされており'),
            ('テーブル属性取得上書き',
             sub_table(table__p_r_e_p_getattr, bc_prog([0])),
             'テーブル prep の属性取得が上書きされており'),
            ('Program辞書差し替え',
             prog_table('prep', evil_dict_prog),
             'program が命令列でなく'),
            ('テーブル辞書差し替え', evil_dict_table,
             'テーブル prep の program がなく')):
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, set_entity('prep', table))
            expect_th070(
                f'prep {label} -> make_plan TH070',
                lambda font=font: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                needle)

    # reader 残存形・lazy 形も同一境界。
    for label, table, needle in (
            ('assembly未知',
             prog_table('prep', asm_prog(['NOPE[ ]'])),
             'program.assembly が命令列として読めない'),
            ('compile上書き',
             sub_table(table__p_r_e_p_ov, bc_prog([0])),
             'compile が上書きされており')):
        for entry_label, entry in (entries[0], entries[1],
                                   entries[4]):
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, set_entity('prep', table),
                                 form='reader')
                expect_th070(
                    f'prep {label} reader残存 -> '
                    f'{entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    needle)
                check(f'prep {label} reader残存 -> '
                      f'{entry_label} 拒否で復活なし',
                      font.tables['prep'] is table)
        with tempfile.TemporaryDirectory() as td:
            font = make_font(td, set_entity('prep', table),
                             form='lazy')
            expect_th070(
                f'prep {label} lazy -> make_plan TH070',
                lambda font=font: mp.make_plan(
                    font, mp.ModifyConfig(), mp.Payload()),
                needle)

    # モードによらず止める (replace でも構造不正入力)。
    for mode in ('keep', 'replace', 'keep-append'):
        cfg = mp.ModifyConfig(components={
            'prep': mode, 'fpgm': mode, 'cvt': mode,
            'glyph_instr': mode})
        for label, table in (
                ('assembly未知',
                 prog_table('prep', asm_prog(['NOPE[ ]']))),
                ('compile上書き',
                 sub_table(table__p_r_e_p_ov, bc_prog([0])))):
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, set_entity('prep', table))
                expect_th070(
                    f'prep {label} mode={mode} -> make_plan TH070',
                    lambda font=font, cfg=cfg: mp.make_plan(
                        font, cfg, mp.Payload()),
                    'program.assembly が命令列として読めない'
                    if label == 'assembly未知'
                    else 'compile が上書きされており')

    # 優先順・部分変更なし・判定の副作用なし。
    with tempfile.TemporaryDirectory() as td:
        def mutate(font):
            font.tables['prep'] = prog_table(
                'prep', asm_prog(['NOPE[ ]']))
            font.tables['hmtx'] = None
        font = make_font(td, mutate)
        expect_th070('prep.assembly未知+hmtx実体None -> '
                     'make_plan は必須文面',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     '必須テーブル hmtx の実体が None')
    with tempfile.TemporaryDirectory() as td:
        table = prog_table('prep', asm_prog(['NOPE[ ]']))
        font = make_font(td, set_entity('prep', table))
        before_keys = set(font.keys())
        before_order = list(font.getGlyphOrder())
        expect_th070('prep.assembly未知 -> apply_modify TH070 '
                     '(部分変更なし確認用)',
                     lambda: mp.apply_modify(
                         font, mp.ModifyConfig(), mp.Payload(), plan),
                     'program.assembly が命令列として読めない')
        check('apply_modify 拒否でテーブル集合・グリフ順不変',
              set(font.keys()) == before_keys
              and list(font.getGlyphOrder()) == before_order
              and font.tables['prep'] is table)
    with tempfile.TemporaryDirectory() as td:
        program = asm_prog(['SVTCA[0]'])
        font = make_font(td, set_entity(
            'prep', prog_table('prep', program)))
        mp._check_table_entities(font)
        check('assemblyのみ正常 -> 本判定で bytecode を作らない',
              'bytecode' not in program.__dict__)

    # --- グリフ program も同じ境界 (4入口) ---
    def set_glyph_prog(program):
        return lambda f: setattr(f['glyf']['H'], 'program', program)

    glyph_entries = entries[:4]
    for label, program, needle in (
            ('bytecode+乖離assembly',
             bc_prog([0], ['SVTCA[1]']),
             'program.assembly と bytecode が一致せず'),
            ('assembly未知', asm_prog(['NOPE[ ]']),
             'program.assembly が命令列として読めない'),
            ('getBytecode構築形', DuckProg(b'\x00'),
             'program が命令列でなく')):
        for entry_label, entry in glyph_entries:
            with tempfile.TemporaryDirectory() as td:
                font = make_font(td, set_glyph_prog(program))
                expect_th070(
                    f'グリフH program {label} -> '
                    f'{entry_label} TH070',
                    lambda font=font, entry=entry: entry(font),
                    "グリフ 'H'", needle)
    glyph_override = ProgOverride()
    glyph_override.bytecode = array('B', [0])
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, set_glyph_prog(glyph_override))
        expect_th070('グリフH program getBytecode上書き -> '
                     'make_plan TH070',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     'program.getBytecode が上書きされており')
    # program_from_source のグリフ構造判定なしは既存境界。
    with tempfile.TemporaryDirectory() as td:
        font = make_font(
            td, set_glyph_prog(bc_prog([0], ['SVTCA[1]'])))
        check('グリフH bytecode+乖離assembly -> '
              'program_from_source 受理 (既存境界・残FAIL)',
              srcmod.program_from_source(font, GLYPH_SRC)
              is not None)
    accepted('グリフH assembly正常 -> make_plan 受理',
             set_glyph_prog(asm_prog(['SVTCA[0]'])))
    accepted('グリフH bytecode+一致assembly -> make_plan 受理',
             set_glyph_prog(bc_prog([0], ['SVTCA[0]'])))

    # --- 正当な形・既存受理は維持する ---
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, proper)
        mp.apply_modify(font, mp.ModifyConfig(), mp.Payload(),
                        mp.make_plan(font, mp.ModifyConfig(),
                                     mp.Payload()))
        out = str(Path(td) / 'out.ttf')
        font.save(out)
        reloaded = TTFont(out)
        check('正常形 assembly/一致assembly -> 保存・再読込で保持',
              reloaded['prep'].program.getBytecode() == b'\x00'
              and reloaded['fpgm'].program.getBytecode() == b'\x00')
    sub_prog = type('SubProg', (Program,), {})
    program = sub_prog()
    program.fromBytecode(b'\x00')

    class PlainList(list):
        pass

    class table__p_r_e_p_plain(table__p_r_e_p):
        pass

    generated = Program()
    generated.fromBytecode(bytes([0xB0, 1, 0xB1, 2, 3, 0x40, 1, 9]))
    generated.getAssembly(preserve=True)
    for label, table in (
            ('Programサブクラス上書きなし',
             prog_table('prep', program)),
            ('空Program', prog_table('prep', Program())),
            ('assembly list', prog_table(
                'prep', asm_prog(['SVTCA[0]']))),
            ('assembly tuple', prog_table(
                'prep', asm_prog(('SVTCA[0]',)))),
            ('assembly空list', prog_table('prep', asm_prog([]))),
            ('assembly listサブクラス上書きなし', prog_table(
                'prep', asm_prog(PlainList(['SVTCA[0]'])))),
            ('bytecode+一致assembly', prog_table(
                'prep', bc_prog([0], ['SVTCA[0]']))),
            ('getAssembly preserve=True生成形',
             prog_table('prep', generated)),
            ('テーブルサブクラス上書きなし',
             sub_table(table__p_r_e_p_plain, bc_prog([0]))),
            ('prep fpgmクラス実体',
             prog_table('fpgm', asm_prog(['SVTCA[0]'])))):
        accepted(f'prep {label} -> make_plan 受理',
                 set_entity('prep', table))
    with tempfile.TemporaryDirectory() as td:
        program = Program()
        program.bytecode = array('b', [0, -1])
        program.assembly = ['SVTCA[0]', 'INSTR255[ ]']
        font = make_font(td, set_entity(
            'prep', prog_table('prep', program)))
        check('prep bytecode array b+一致assembly -> make_plan 受理',
              mp.make_plan(font, mp.ModifyConfig(),
                           mp.Payload()) is not None)
    with tempfile.TemporaryDirectory() as td:
        table = prog_table('prep', bc_prog([0], ['SVTCA[0]']))
        table.data = b'\x01'    # 対応クラスでは読まれない冗長欄
        font = make_font(td, set_entity('prep', table))
        check('prep 一致assembly+冗長data -> make_plan 受理 '
              '(既存境界)',
              mp.make_plan(font, mp.ModifyConfig(),
                           mp.Payload()) is not None)
    # getAssembly(preserve=False) の PUSH 統合で符号化が
    # 変わる形は、bytecode と乖離する assembly として止める。
    with tempfile.TemporaryDirectory() as td:
        program = Program()
        program.fromBytecode(bytes([0x40, 2, 9, 8, 0x00]))
        program.getAssembly(preserve=False)
        font = make_font(td, set_entity(
            'prep', prog_table('prep', program)))
        expect_th070('prep getAssembly preserve=False乖離形 -> '
                     'make_plan TH070',
                     lambda: mp.make_plan(
                         font, mp.ModifyConfig(), mp.Payload()),
                     'program.assembly と bytecode が一致せず')
    # stub 形・lazy 未実体化・対象限定入口は既存境界。
    check('stub 辞書形 prep値None -> 本判定受理 (維持)',
          mp._check_table_entities({'prep': None}) is None)
    check('stub tables形 prep実体object -> 本判定受理 (維持)',
          mp._check_table_entities(SimpleNamespace(
              tables={'prep': object()})) is None)
    if Path(DEJAVU).is_file():
        font = TTFont(DEJAVU, lazy=True, recalcBBoxes=False)
        _order = font.getGlyphOrder()
        mp._check_table_entities(font)
        check('lazy 未実体化 -> 本判定受理・prep/fpgm未実体化',
              'prep' not in font.tables
              and 'fpgm' not in font.tables)
        check('正常形 -> open_input 受理',
              mp.open_input(DEJAVU) is not None)
    with tempfile.TemporaryDirectory() as td:
        font = make_font(td, set_entity(
            'prep', prog_table('prep', asm_prog(['NOPE[ ]']))))
        check('prep.assembly未知 -> extract 受理 (既存境界)',
              gen.extract_outline(font, 1)[0] == RECT_H)
        check('prep.assembly未知 -> cap_height_ref 受理 (既存境界)',
              gen.cap_height_ref(font) == 1400)
        check('prep.assembly未知 -> glyph_point_count 受理 '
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
