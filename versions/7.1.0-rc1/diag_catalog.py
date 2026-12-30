#!/usr/bin/env python3
"""Diagnostic message catalog for the TrueSharp 7.1.0-rc1 CLI.

Message bodies are extracted at runtime from the spec draft's
section 7.1 registry tables (code / name / Japanese description),
so the CLI text cannot silently drift from the spec draft in this
workspace.  Fix suggestions (hints) are authored here, one per
registered code; test_cli.py mechanically checks that the spec
table, the embedded name table below, and the hints all cover
exactly the same code set (94 codes at the time of writing).

TH114 is reserved/unregistered in the spec and must not be emitted;
range endpoints such as TH099/TH100/TH199/TH200/TH299 are not codes.
Codes outside the catalog describe as empty name/message/hint and
the CLI still prints code + position (no crash, no invented text).

This is not a GA / freeze / completion declaration.
"""
from __future__ import annotations

import re
from pathlib import Path

# code -> (name, hint).  Names mirror spec section 7.1; they are
# embedded so name+hint still show if the spec draft is absent
# (message body then degrades to empty, which the CLI omits).
ENTRIES: dict[str, tuple[str, str]] = {
    "TH001": ("SyntaxError", "指摘位置前後の括弧・セミコロン・属性/列挙値の綴りを確認し、仕様の文法に合わせてください。"),
    "TH002": ("UnresolvedDoF", "対象軸に拘束アンカーを追加するか、セレクタ/軸指定を実輪郭のある要素へ変えてください。"),
    "TH004": ("UndefinedSelector", "セレクタ名の綴りと、そのトポロジー要素がグリフ内に存在するか確認してください（存在しない要素は指定できません）。"),
    "TH005": ("UndefinedToken", "tokens内の名前の綴り・宣言順を確認し、後方参照や循環参照を解消してください。"),
    "TH007": ("UnsafeRawPointsRequired", "unsafe(RawPoints) glyph(\"...\") { raw_pt(n)... } の形でグリフ宣言の前に付けるか、glyph 内の unsafe(RawPoints) { ... } ブロックで囲むか、通常セレクタで書き換えてください。"),
    "TH008": ("InvalidLValue", "左辺は代入可能な変数/tape要素にしてください（tape.length等は読み取り専用です）。"),
    "TH009": ("ReassignmentToVal", "valは不変です。再代入が必要ならvarで宣言し直してください。"),
    "TH010": ("UndefinedVariable", "名前の綴りと宣言スコープを確認し、未宣言なら使用前に宣言してください。"),
    "TH011": ("DuplicateIdentifier", "同名宣言を改名・削除するか、保護識別子でない名前へ変えてください。"),
    "TH012": ("UnknownUnsafeFlag", "unsafeフラグ名を有効なフラグ（IgnoreDof/RawPoints/AllowStackGlitch/AllowCorruptor）へ直してください。"),
    "TH013": ("BreakContinueOutsideLoop", "break/continueはループ内へ移すか、条件分岐で書き換えてください。"),
    "TH014": ("InapplicableSelectorMethod", "セレクタ型に合うメソッド/軸へ変えるか、対象セレクタの型を確認してください。"),
    "TH015": ("ReturnOutsideFunction", "returnはfnブロック内でのみ使えます。関数外の処理は文の流れで書いてください。"),
    "TH016": ("ArgumentCountMismatch", "関数シグネチャに合わせて引数の個数を増減してください。"),
    "TH017": ("ReturnTypeMismatch", "return式を戻り値型に合わせるか、関数の戻り値型宣言を直してください。"),
    "TH018": ("DuplicateFunction", "同名関数のどちらかを改名するか、重複宣言を削除してください。"),
    "TH019": ("RecursionDisallowed", "再帰をループ（while/for）へ書き換えてください（再帰呼び出しは禁止です）。"),
    "TH020": ("MissingReturn", "全ての制御パス末尾にreturnを追加するか、値を返さない関数なら戻り値型の宣言（-> 型）自体を省略してください（void型はありません）。"),
    "TH021": ("InvalidReturnValue", "戻り値型を省略した関数では値を返さず、値を返す関数では fn 名(...) -> 型 と戻り値型を宣言してreturnに値を付けてください（void型はありません）。"),
    "TH022": ("GeometricOpInPrepDisallowed", "幾何操作はglyphブロック内へ移してください（prep/fpgm/トップレベルでは使えません）。"),
    "TH023": ("RelationalTypeMismatch", "比較する両辺の単位型を揃えるか、castで変換してから比較してください。boolは等値比較のみです。"),
    "TH024": ("UnaryTypeMismatch", "その型に使える単項演算子へ変えるか、被演算子の型を変換してください。"),
    "TH025": ("IndexOutOfBounds", "インデックスを0以上N未満の定数に直すか、tape長を増やしてください。"),
    "TH026": ("CircularComposition", "composeの参照関係から循環を取り除き、依存を一方向にしてください。"),
    "TH027": ("InvalidExpressionStatement", "副作用のない式文は削除するか、代入・関数呼び出しなど効果のある文にしてください。"),
    "TH028": ("ComponentGlyphNotFound", "コンポーネント名の綴りを確認し、宣言済みグリフ（Modifyでは入力フォント内グリフ）を指定してください。"),
    "TH029": ("InvalidFloatLiteral", "小数には.pxサフィックスを付けるか、整数リテラルに直してください。"),
    "TH030": ("InvalidAttributeArg", "Render属性のパラメータ名・型を仕様どおりに直し、重複指定を除いてください。"),
    "TH031": ("InvalidTapeLength", "tape長は1以上65534以下の整数にしてください。"),
    "TH032": ("GeometricSelectorsInCompositeDisallowed", "複合グリフ内ではセレクタ/raw_pt/when/stabを直接使わず、コンポーネント側で指定してください。"),
    "TH033": ("KerningGlyphNotFound", "kerningのグリフ名の綴りと、宣言/入力フォント内の存在を確認してください。"),
    "TH034": ("UnterminatedComment", "/* に対応する */ を追加してコメントを閉じてください。"),
    "TH036": ("ConstTokenInCvtContext", "CVTを要求する箇所にはconstでないトークン（CVT登録される宣言）を使ってください。"),
    "TH038": ("InvalidZeroComparison", "単位型との比較はリテラル0とのみ可能です。0と比較するか、両辺を同じ単位型に揃えてください。"),
    "TH039": ("DuplicateRenderAttribute", "[Render(...)]はトップレベルに1回だけ宣言し、内容を統合してください。"),
    "TH040": ("DuplicateUnicodeMapping", "同じコードポイントへの割当を1グリフに絞るか、別のコードポイントへ変えてください。"),
    "TH041": ("DynamicComponentOffsetDisallowed", "composeオフセットは定数式にしてください（動的変数は使えません）。"),
    "TH042": ("MetricsGlyphNotFound", "metricsのグリフ名の綴りと、宣言/入力フォント内の存在を確認してください。"),
    "TH043": ("InvalidGlyphNameLength", "グリフ名を1〜63バイト（post正規化後）のASCII名にしてください。"),
    "TH044": ("ConstantExpressionRequired", "その箇所は定数式専用です。リテラル/定数宣言で置き換えてください。"),
    "TH045": ("InvalidTapeDeclarationScope", "tape宣言を許容スコープ（トップレベル/グリフ直下等）へ移してください。"),
    "TH046": ("InvalidStabPlacement", "stabは単一グリフ直下に1つだけ配置してください（compute/制御構文内は不可）。"),
    "TH047": ("UnsafeCorruptorRequired", "unsafe(AllowCorruptor) glyph(\"...\") { stab { ... } } の形でグリフ宣言の前に付けるか、glyph 内の unsafe(AllowCorruptor) { stab { ... } } ブロックで囲んでください。"),
    "TH048": ("UnsafeStackGlitchRequired", "unsafe(AllowStackGlitch) { asm { ... } } の形でブロックで囲むか、グリフ宣言の前に unsafe(AllowStackGlitch) を付けてください。"),
    "TH049": ("IntegerOverflow", "値を32ビット符号付き（26.6含む）範囲内に収めるようリテラル/定数式を直してください。"),
    "TH050": ("DuplicateDeclaration", "重複した宣言・属性・ペア・プロパティのどちらかを削除/統合してください。"),
    "TH051": ("UnknownType", "型名の綴りを確認し、仕様にある型（int/px/funits/bool等）を指定してください。"),
    "TH052": ("InvalidStabInterval", "stab intervalは正の値（0より大きいframes）にしてください。"),
    "TH053": ("MissingRequiredProperty", "必須プロパティ（interval等）をstabブロックへ追加してください。"),
    "TH054": ("NonStorableType", "幾何ハンドル型はvarに格納できません。val/直接使用に書き換えてください。"),
    "TH055": ("UnconstrainedReferencePoint", "InterpolateBetweenの基準点を先に拘束するか、共通拘束軸のある基準点を選んでください。"),
    "TH056": ("StaticGeometricOpInComputeDisallowed", "静的幾何操作/whenはglyph直下へ移してください（compute/制御構文内では不可。変位Shift系は可）。"),
    "TH057": ("UndefinedFunction", "関数名の綴りと宣言を確認し、未宣言ならfpgm内に定義してください。"),
    "TH058": ("FunctionAsValueDisallowed", "関数は呼び出し形 fn(...) で使うか、値が必要なら結果を変数へ代入してください。"),
    "TH059": ("UndefinedMember", "その型に存在するメンバー名へ直すか、対象の型を確認してください。"),
    "TH060": ("UninitializedGlobalReference", "prepでは初期化完了後のグローバルだけを参照するよう順序/参照先を直してください。"),
    "TH061": ("InvalidShiftAmount", "シフト量は0〜31の定数にしてください。"),
    "TH062": ("InterpolationConflict", "補間対象点と同一軸の動的変位を取り除くか、軸/対象点を変えて競合を解消してください。"),
    "TH063": ("BinaryFieldOverflow", "対象フィールドの16/32ビット範囲に収まるよう値・要素数を減らしてください。"),
    "TH064": ("CircularInterpolation", "InterpolateBetweenの依存関係から循環を取り除いてください。"),
    "TH065": ("NotCallable", "呼び出せるのは関数だけです。対象が変数なら関数名へ直すか呼び出しをやめてください。"),
    "TH066": ("NotIndexable", "インデックスアクセスはtape/Contourにのみ使えます。対象の型を確認してください。"),
    "TH067": ("AmbiguousSelectorExtraction", "セレクタ候補が一意になるよう、より具体的なセレクタ指定に絞ってください。"),
    "TH068": ("ConstraintConflict", "同一頂点・同一軸への異なる静的拘束を取り除き、拘束を一本化してください。"),
    "TH069": ("EmptyGlyphSideEffectDisallowed", "輪郭数0グリフ内のcompute/asm/when/stab/幾何操作を取り除くか、輪郭のあるグリフへ移してください。"),
    "TH070": ("UnsupportedFontProfile", "入力フォント形式・必須テーブル・unitsPerEmを確認し、対応するTrueTypeフォントを指定してください。"),
    "TH071": ("GlyphMappingNotFound", "対象グリフの指定（名前/コードポイント/GID）と入力フォント内の存在を確認してください。"),
    "TH072": ("AmbiguousGlyphMapping", "対象グリフ指定を一意に定まるよう、指定方法間の不一致・重複を解消してください。"),
    "TH073": ("ModifyProfileConflict", "Modifyのモード/オプション競合を解消してください（replace時の孤立参照、Storage[0]/stab共存、asm絶対参照など。詳細メッセージ参照）。"),
    "TH074": ("StaticPpemOutOfRange", "PPEM前提を1〜65535の範囲に収めるか、castの前提条件を見直してください。"),
    "TH075": ("ExtractionWorkLimitExceeded", "輪郭を単純化・分割するか、Contour[i].Extremes または unsafe(RawPoints) の raw_pt(...) による明示指定へ切り替えてください（対応フォント形式でも複雑なグリフで出ます。フォント形式の非対応ではありません）。"),
    "TH101": ("StorageOverflow", "Storage使用量（tape/var等）を減らすか分割し、総量65535以内に収めてください。"),
    "TH102": ("StackDepthExceeded", "式のネスト/ループ内スタック使用を減らし、中間結果を変数へ退避してください。"),
    "TH103": ("InvalidTapeElementType", "tape要素型をサポートされるスカラ型（int/px/funits/bool等）にしてください。"),
    "TH104": ("TypeMismatch", "左辺/注釈/引数の型・単位に合わせて式を直すか、castで明示変換してください。"),
    "TH105": ("CvtOverflow", "CVT登録数を減らすか共有し、65535以内に収めてください。"),
    "TH106": ("DivisionByZero", "除数を0以外にし、最小値÷-1の形も避けてください（定数式を確認）。"),
    "TH107": ("BooleanConditionRequired", "条件式はboolにしてください（比較演算・論理演算で真偽値化する等）。"),
    "TH108": ("ContourIndexOutOfBounds", "Contourインデックスをグリフの輪郭数範囲内の定数に直してください。"),
    "TH109": ("TwilightPointOverflow", "トワイライトゾーン同時確保数を減らし、65535以内に収めてください。"),
    "TH110": ("FunctionDefOverflow", "関数定義数を減らす/統合し、65535以内に収めてください。"),
    "TH111": ("BytecodeOverflow", "バイトコード長を減らす（処理の関数化・簡略化）か分割し、65535バイト以内に収めてください。"),
    "TH112": ("CallStackOverflow", "関数呼出ネストを浅くし、32段以内に収めてください（ヘルパ経由も含む）。"),
    "TH113": ("ModifyOffsetOverflow", "既存フォント側の使用量と合算で65535を超えています。追加量を減らすか、空きの多い入力フォントを使ってください。"),
    "TH115": ("StackMergeMismatch", "asm/分岐の全パスでスタック深度が一致するよう、push/popの釣り合いを直してください。"),
    "TH116": ("StorageWriteViolation", "asmのWS[]/RS[]は割当済みスロット範囲内・所有領域内だけにしてください（予約スロット0等は不可）。"),
    "TH201": ("MetricOverlap", "metrics（lsb/rsb/advance）を形状が重ならない値へ調整してください。"),
    "TH202": ("InconsistentRsb", "宣言rsbを輪郭から計算される幾何RSBに合わせるか、宣言を削除してください。"),
    "TH203": ("OverConstrained", "重複するwhen変位/stab例外を整理してください（結果は仕様どおり一意ですが意図と違う可能性があります）。"),
    "TH206": ("DeltaBandExceeded", "delta適用帯域（PPEM 9〜56）外でも問題ないか確認し、必要ならwhenで分岐してください。"),
    "TH235": ("DeadWhenArm", "実行されないwhenアームを削除するか、区間が先行アームと重ならないよう直してください。"),
    "TH237": ("DeltaValuePromotedToShpix", "変位をDELTAPで表せる刻みに合わせるか、SHPIX昇格を許容してください（警告のみ、出力は生成されます）。"),
    "TH238": ("StabAllInstructionCapRisk", "頂点数を減らすかselect=RandomSinglePointへ切り替えてください（警告のみで出力は生成されますが、FreeTypeでは途中打ち切り／err=139の恐れがあります。stab All断片単独の推定であり、無警告でも合算・誤差帯・上限不明により上限を超え得ます）。"),
    "TH239": ("InstructionCapRiskAggregate", "実行単位（prep/fpgm/グリフ）ごとの合算推定がFreeType総命令数上限を超えています。対象グリフの処理・ループ反復・保持する既存命令を減らしてください（警告のみで出力は生成され終了コードは変わりませんが、FreeTypeでは途中打ち切り／err=139の恐れがあります。無警告でも誤差帯と上限不明により上限を超え得ます）。"),
}

_ROW = re.compile(
    r"^\| \*\*`(TH\d{3})`\*\* \| ([A-Za-z][A-Za-z0-9]*) \| (.*?) \|$",
    re.MULTILINE)


def _clean(text: str) -> str:
    """Spec-table markdown/LaTeX -> plain CLI text (wording unchanged)."""
    text = text.replace("`", "").replace("$", "")
    text = text.replace(r"\le", "≤").replace(r"\text{.frames}", ".frames")
    return text.strip()


def load_messages(spec_path: Path) -> dict[str, str]:
    """code -> Japanese description, from spec section 7.1 tables."""
    try:
        text = spec_path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return {}
    return {code: _clean(desc) for code, _name, desc in _ROW.findall(text)}


def load_spec_names(spec_path: Path) -> dict[str, str]:
    """code -> name as written in the spec tables (for drift checks)."""
    try:
        text = spec_path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return {}
    return {code: name for code, name, _desc in _ROW.findall(text)}


class Catalog:
    """Merged view: embedded name/hint + spec-extracted message."""

    def __init__(self, spec_path: Path):
        self.messages = load_messages(spec_path)

    def describe(self, code: str) -> dict:
        name, hint = ENTRIES.get(code, ("", ""))
        return {"name": name,
                "message": self.messages.get(code, ""),
                "hint": hint}


# --- contextual hints (compiler4) -------------------------------------------
# The per-code hint above is static.  contextual_hint() adds a
# source-specific next step when the offending line makes one
# determinable (did-you-mean for selector/member/type/flag names,
# concrete alternatives for TH004/TH067/TH032/TH073/TH071).
# It returns None when nothing specific can be said; it never
# invents a diagnosis beyond the code already reported.

import difflib as _difflib

_SELECTOR_HEADS = ["VerticalPair", "HorizontalBar", "Baseline",
                   "CapHeight", "Contour", "Tokens"]
_SELECTOR_MEMBERS = ["Leftmost", "Rightmost", "Middle", "Top",
                     "Bottom", "Left", "Right", "Inner", "Outer",
                     "Extremes", "Width", "Height",
                     "AlignToGrid", "ConstrainTo", "Shift", "ShiftX",
                     "ShiftY", "Touch", "InterpolateBetween"]
_TYPE_NAMES = ["int", "px", "funits", "bool", "frames", "void",
               "PointRef", "EdgeRef", "StemPair", "VerticalStemPair",
               "HorizontalStemPair", "Selector", "TokenRef"]
_UNSAFE_FLAGS = ["IgnoreDof", "RawPoints", "AllowStackGlitch",
                 "AllowCorruptor"]
# Spec 2.5.1 reserved words: using one as a declared name is a
# lexical TH001 at the name, which reads as a generic syntax error
# unless the hint names the actual cause (compiler130 real-use).
_RESERVED_WORDS = frozenset(
    "advance asm bool break cast compose compute const continue "
    "default displacement else exceptions false fn for fpgm frames "
    "funits glyph if in inject_bytecode_glitch int interval "
    "kerning lsb metrics pair ppem prep px return rsb select "
    "stab stepping tape tokens true unsafe val var when while"
    .split())


def _close(word: str, candidates: list[str]) -> str | None:
    hits = _difflib.get_close_matches(word, candidates, n=1, cutoff=0.6)
    return hits[0] if hits and hits[0] != word else None


def _word_at(text: str, column: int | None) -> str | None:
    """Identifier starting at the 1-based diagnostic column."""
    if not column or column < 1 or column > len(text):
        return None
    m = re.match(r"[A-Za-z_][A-Za-z0-9_]*", text[column - 1:])
    return m.group(0) if m else None


def _declared_names(source: str) -> dict[str, list[str]]:
    """Names the source itself declares, by kind (compiler131).

    A typo'd variable/function/token (TH010/TH057/TH005) used to
    get only the generic "check the spelling" hint even when the
    intended declaration was a few lines away in the same source.
    Candidates come from the user's own declarations only, with
    comments and string literals stripped so a name mentioned in
    prose is never suggested as if it were declared.
    """
    src = re.sub(r"//[^\n]*|/\*.*?\*/|\"(?:[^\"\\]|\\.)*\"", " ",
                 source or "", flags=re.DOTALL)
    tokens: list[str] = []
    for block in re.findall(r"\btokens\s*\{(.*?)\}", src, re.DOTALL):
        tokens += re.findall(r"\b(?:val|const)\s+([A-Za-z_]\w*)", block)
    fns: list[str] = []
    params: list[str] = []
    for name, plist in re.findall(
            r"\bfn\s+([A-Za-z_]\w*)\s*\(([^)]*)\)", src):
        fns.append(name)
        params += [p.split(":")[0].strip() for p in plist.split(",")
                   if re.fullmatch(r"\s*[A-Za-z_]\w*\s*(?::.*)?", p)]
    variables = re.findall(r"\b(?:var|val)\s+([A-Za-z_]\w*)", src)
    variables += re.findall(r"\btape\s*<[^>]*>\s+([A-Za-z_]\w*)", src)
    variables += params
    # Token vals are also matched as variables above; that is
    # harmless for TH010 (they are visible names), and TH005 uses
    # the tokens-only list.
    return {"tokens": tokens, "fns": fns, "variables": variables}


def _declared_glyphs(source: str) -> list[str]:
    """Glyph names the source itself declares (compiler132)."""
    src = re.sub(r"//[^\n]*|/\*.*?\*/", " ", source or "",
                 flags=re.DOTALL)
    return re.findall(r'\bglyph\(\s*"([^"]*)"\s*\)', src)


def _glyph_at_position(source: str, line: int | None,
                       column: int | None) -> str | None:
    """Glyph declaration enclosing a diagnostic position.

    The TH002 hint used to take the last glyph("...") on or
    before the diagnostic *line*, ignoring the column, so a
    one-line source such as
    ``glyph("p") { ... } glyph("space") {}`` named ``space``
    (the last declaration on the line / in the source) instead
    of the unanchored ``p``, and a trailing comment mentioning
    glyph("space") did the same (compiler134 integration, from
    the compiler134 examples handoff).  Resolve by character
    offset instead: the last declaration starting at or before
    the diagnostic position, with comments blanked in place so
    offsets stay valid.  An empty glyph reports at its own
    declaration start, which the at-or-before rule still names.
    Without a column the position cannot separate declarations
    sharing a line, so name a glyph only when exactly one
    declaration precedes the line end; otherwise stay silent
    rather than name the wrong glyph.
    """
    if not source or not line or line < 1:
        return None
    blanked = re.sub(
        r"//[^\n]*|/\*.*?\*/",
        lambda m: re.sub(r"[^\n]", " ", m.group(0)),
        source, flags=re.DOTALL)
    decls = [(m.start(), m.group(1)) for m in
             re.finditer(r'\bglyph\(\s*"([^"]*)"\s*\)', blanked)]
    if not decls:
        return None
    lines = source.split("\n")
    if line > len(lines):
        return None
    line_start = sum(len(ln) + 1 for ln in lines[:line - 1])
    if column is None:
        upto = [name for start, name in decls
                if start < line_start + len(lines[line - 1])]
        return upto[0] if len(upto) == 1 else None
    offset = line_start + max(column - 1, 0)
    name = None
    for start, decl_name in decls:
        if start > offset:
            break
        name = decl_name
    return name


# compiler151: run-based forms (same tokens/match ends as the
# old lazy/char forms; exhaustive + random equivalence in
# test_compiler151_handoff_b.py).  Star-dense blocks are
# somewhat slower; measurements in reports/compiler151.md.
_TOKEN_RE = re.compile(
    r"//[^\n]*|/\*[^*]*\*+(?:[^/*][^*]*\*+)*/"
    r"|\"[^\"\\]*(?:\\.[^\"\\]*)*\"", re.DOTALL)
# Partitions a prefix into code runs and whole comment/string
# tokens exactly as the blanking scan in
# _inside_named_block_blanked does: a code run stops at the
# next ``/`` or ``"``, a line comment must include its newline,
# and a block comment / string must close.  The match therefore
# reaches a position iff that position is in code, and otherwise
# stops at the start of the token containing it (compiler144:
# this replaces blanking the whole source character by
# character, which cost tens of ms on a large commented source
# for the TH001 advance/width/kerning/case hints).
# compiler150: the block-comment and string alternatives use
# the run-based forms ``/\*[^*]*\*+(?:[^/*][^*]*\*+)*/`` and
# ``"[^"\\]*(?:\\.[^"\\]*)*"`` instead of ``/\*.*?\*/`` and
# ``"(?:[^"\\]|\\.)*"``.  Each matches exactly the same
# tokens (a block comment up to its first ``*/``; a string
# whose escapes consume the following character), so the
# match end is unchanged for every input, start and endpos
# (checked exhaustively and on random soup in
# test_compiler150_handoff_b.py); the run-based forms scan
# long block comments / strings in C-speed runs instead of
# character by character.  Star-dense block comments are
# somewhat slower than the old form; that trade-off and the
# measurements are recorded in reports/compiler150-b.md.
# compiler151 applied the same run-based forms to _TOKEN_RE,
# _PARTITION_RE and _BRACE_SCAN_RE after exhaustive
# equivalence checks (test_compiler151_handoff_b.py).
_CONSUME_RE = re.compile(
    r"(?:[^/\"]+|//[^\n]*\n|/\*[^*]*\*+(?:[^/*][^*]*\*+)*/"
    r"|\"[^\"\\]*(?:\\.[^\"\\]*)*\"|/(?![/*]))*", re.DOTALL)
_WS_RUN_RE = re.compile(r"\s+")
_BOUNDARY_RE = re.compile(r"\b")
_WHEN_HEAD_RE = re.compile(r"\bwhen\s*\(")
_BRACE_SCAN_RE = re.compile(
    r"//[^\n]*"
    r"|/\*[^*]*\*+(?:[^/*][^*]*\*+)*/"
    r"|/\*[^*]*(?:\*+[^/*][^*]*)*\**"
    r"(?:(?=\n\Z)|(?<=[^\n])\Z)"
    r"|\"[^\"\\]*(?:\\.[^\"\\]*)*(?:\"|\Z)"
    r"|[{}]", re.DOTALL)
_HEAD_WORD_RE = re.compile(r"^\\b([A-Za-z_][A-Za-z0-9_]*)\\s\*\\\($")


def _inside_named_block_blanked(source: str, line: int | None,
                                column: int | None,
                                head: str) -> bool:
    """Original whole-source blanking form of
    _inside_named_block, kept as the fallback for shapes the
    fast path does not prove equivalent (an unterminated block
    comment or string, whose contents the blanking scan leaves
    visible, or many head-shaped words inside comments)."""
    if not source or not line or line < 1:
        return False
    blanked = re.sub(
        r"//[^\n]*|/\*.*?\*/|\"(?:[^\"\\]|\\.)*\"",
        lambda m: re.sub(r"[^\n]", " ", m.group(0)),
        source, flags=re.DOTALL)
    lines = source.split("\n")
    if line > len(lines):
        return False
    offset = sum(len(ln) + 1 for ln in lines[:line - 1]) \
        + max((column or 1) - 1, 0)
    last = None
    for m in re.finditer(head, blanked[:offset]):
        last = m
    if last is None:
        return False
    brace = blanked.find("{", last.end(), offset)
    if brace < 0:
        return False
    depth = 0
    for ch in blanked[brace:offset]:
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
    return depth > 0


def _code_brace_depth(source: str, start: int, offset: int):
    """``(found, depth)`` of code braces in
    ``source[start:offset]``, or None to fall back.  The caller
    guarantees code state at ``start``; braces before the first
    ``{`` are ignored, as in the blanked form.  Comment/string
    tokens are skipped whole (a token crossing ``offset`` is
    blanked up to ``offset`` in the original), while an
    unterminated token is rescanned from inside, mirroring the
    blanking scan."""
    if offset - start > 8192:
        # Long segment: the token/brace scan's truncated-token
        # alternatives would skip the contents of an
        # unterminated block/string that blanking leaves
        # visible, so use it only when no such token starts
        # before offset.  The consume scan stops at one, or at
        # a line comment running to EOF (which the scan
        # handles), or reaches the end of the source.
        # compiler149: the code-context proof of
        # _code_context_proven (defined below), applied to
        # the segment as a standalone string, may replace
        # that consume scan: it fires only when the scan
        # would reach the segment end, so no unterminated
        # token starts inside.  The one context the segment
        # alone cannot see is a trailing ``/`` whose next
        # character is ``*``: in the full source that slash
        # may start an unterminated block comment, where the
        # consume scan stops and this function falls back,
        # so that shape keeps the consume scan.  When the
        # proof does not fire the consume scan decides, as
        # before, so the result is unchanged either way.
        segment = source[start:offset]
        if not (_code_context_proven(segment, len(segment))
                and not (segment.endswith("/")
                         and source[offset:offset + 1] == "*")):
            stop = _CONSUME_RE.match(source, start).end()
            if stop < offset \
                    and not source.startswith("//", stop):
                return None
        found = False
        depth = 0
        for m in _BRACE_SCAN_RE.finditer(source, start, offset):
            tok = m.group(0)
            if tok == "{":
                found = True
                depth += 1
            elif tok == "}":
                if found:
                    depth -= 1
        return found, depth
    found = False
    depth = 0
    i = start
    while i < offset:
        ch = source[i]
        if ch == "{":
            found = True
            depth += 1
            i += 1
        elif ch == "}":
            if found:
                depth -= 1
            i += 1
        elif ch == "/" or ch == '"':
            m = _TOKEN_RE.match(source, i)
            i = min(m.end(), offset) if m else i + 1
        else:
            i += 1
    return found, depth


def _code_context_proven(source: str, pos: int,
                         _blocker_state: list | None = None) -> bool:
    """True only when C-speed scans of ``source[:pos]`` prove
    the consume scan would reach ``pos`` (the position is in
    code).  False means "not proved"; the caller then lets
    the consume scan decide, so the result is unchanged
    either way (compiler148, prototyped and equivalence-
    checked in compiler147 B: exhaustive over
    {a, /, *, ", backslash, newline} to length 7 at every
    position plus random token soup, no unsound firing).

    The proof needs all of: no backslash, no ``//`` and no
    ``/*/`` (the overlapping ``/*`` + ``*/`` sharing a
    character, which counts alone would call balanced but
    is really an unterminated block) in the prefix; an even
    number of quotes; ``/*`` and ``*/`` counts equal with
    the last ``*/`` after the last ``/*``; and no ``/*`` or
    ``*/`` inside the odd quote-split segments (the naive
    string interiors).  ``_blocker_state`` optionally caches
    the first blocker (start, end, searched-up-to) across
    the decreasing candidate positions of one
    _inside_named_block call: a blocker ending at or before
    ``pos`` is in the prefix, and no blocker can start
    before the first one, so a ``pos`` at or before its
    start is blocker-free; the ambiguous overlap zone
    rescans."""
    blocker_free = False
    if _blocker_state:
        first, end, up_to = _blocker_state
        if first >= 0:
            if end <= pos:
                return False
            blocker_free = pos <= first
        else:
            blocker_free = pos <= up_to
    if not blocker_free:
        found = [i for i in (source.find("//", 0, pos),
                             source.find("\\", 0, pos),
                             source.find("/*/", 0, pos)) if i >= 0]
        if _blocker_state is not None and (
                not _blocker_state or pos > _blocker_state[2]):
            if found:
                first = min(found)
                if source.startswith("/*/", first):
                    end = first + 3
                elif source.startswith("//", first):
                    end = first + 2
                else:
                    end = first + 1
                _blocker_state[:] = [first, end, pos]
            else:
                _blocker_state[:] = [-1, -1, pos]
        if found:
            return False
    parts = source[:pos].split('"')
    if len(parts) % 2 == 0:
        return False
    if source.count("/*", 0, pos) != source.count("*/", 0, pos):
        return False
    if source.rfind("/*", 0, pos) > source.rfind("*/", 0, pos):
        return False
    odd = "".join(parts[1::2])
    return "/*" not in odd and "*/" not in odd


def _inside_named_block(source: str, line: int | None,
                        column: int | None, head: str) -> bool:
    """True when the position sits inside a ``head ... { }`` block.

    Used to tell ``advance = ...`` inside a glyph (metrics belong
    in their own block) from the same line inside metrics, and
    ``kerning { ... }`` nested in a glyph from the top-level form
    (compiler136 real-use).  Strings/comments are blanked in place
    so offsets stay valid; brace depth from the last head before
    the position decides.

    compiler144: the last head is found by scanning backwards
    for the head word instead of blanking the whole source.
    A candidate counts only when the word boundary and the
    ``\\s*\\(`` tail match in the blanked text (whitespace and
    whole comment/string tokens, blanked to spaces, may sit
    between the word and the parenthesis) and the consume scan
    proves the candidate is in code.  Shapes that are not
    proved equivalent fall back to the blanking form, so the
    result is unchanged (verified against the previous
    implementation on generated sources during development).
    compiler148: for a large prefix the code-context proof
    of _code_context_proven may replace that consume scan;
    it only ever skips a scan whose outcome it proves.
    """
    if not source or not line or line < 1:
        return False
    m = _HEAD_WORD_RE.match(head)
    if not m:
        return _inside_named_block_blanked(source, line, column,
                                           head)
    word = m.group(1)
    parts = source.split("\n", line - 1)
    if len(parts) < line:
        return False
    offset = min(len(source) - len(parts[-1])
                 + max((column or 1) - 1, 0), len(source))
    search_end = offset
    rejected = 0
    blocker_state: list = []
    while True:
        pos = source.rfind(word, 0, search_end)
        if pos < 0:
            return False
        search_end = pos
        if not _BOUNDARY_RE.match(source, pos):
            continue
        i = pos + len(word)
        head_end = None
        while i < offset:
            ch = source[i]
            if ch == "(":
                head_end = i + 1
                break
            ws = _WS_RUN_RE.match(source, i)
            if ws:
                i = ws.end()
                continue
            if ch == "/" or ch == '"':
                tok = _TOKEN_RE.match(source, i)
                if not tok:
                    break
                i = tok.end()
                continue
            break
        if head_end is None:
            continue
        # compiler148: on a large prefix, first try the
        # C-speed proof that the candidate is in code; only
        # when it does not fire does the consume scan (the
        # residual cost on a large block-commented source)
        # decide.  Small prefixes keep the plain scan.
        if pos > 8192 and _code_context_proven(
                source, pos, blocker_state):
            stop = pos
        else:
            stop = _CONSUME_RE.match(source, 0, pos).end()
        if stop < pos:
            # The candidate sits inside the token at stop,
            # unless that token is unterminated in the whole
            # source, in which case blanking leaves its
            # contents visible and only the original form
            # decides.
            if source.startswith("/*", stop) \
                    and "*/" not in source[stop + 2:]:
                return _inside_named_block_blanked(
                    source, line, column, head)
            if source[stop] == '"' \
                    and not _TOKEN_RE.match(source, stop):
                return _inside_named_block_blanked(
                    source, line, column, head)
            rejected += 1
            if rejected > 8:
                return _inside_named_block_blanked(
                    source, line, column, head)
            continue
        result = _code_brace_depth(source, head_end, offset)
        if result is None:
            return _inside_named_block_blanked(source, line,
                                               column, head)
        found, depth = result
        return found and depth > 0


_BLOCK_SCAN_RE = re.compile(r"//|/\*|\"")
_STRING_SCAN_RE = re.compile(
    r'"(?:[^"\\\n]|\\[^\n])*\\?(?:"|$)', re.MULTILINE)
# Partitions a prefix into code runs and whole comment/string
# tokens with the per-line string rule of _block_segments (a
# string ends at its line end, unlike _CONSUME_RE): the match
# reaches a position iff that position is not inside a token,
# and otherwise stops at the token's start.  A stop at ``/*``
# therefore means the position is inside a block comment
# (compiler145: one such C-speed match replaces the Python
# token loop of _block_segments, which cost several ms per
# TH001 display on a large block-commented source).
_PARTITION_RE = re.compile(
    r"(?:[^/\"]+|//[^\n]*\n"
    r"|/\*[^*]*\*+(?:[^/*][^*]*\*+)*/"
    r"|\"[^\"\\\n]*(?:\\[^\n][^\"\\\n]*)*\\?(?:\"|\n)"
    r"|/(?![/*]))*", re.DOTALL)
# splitlines() also breaks on these; the partition scan and
# the line offsets below assume "\n" is the only boundary, so
# sources containing them keep the _block_segments path.
_EXOTIC_LINE_CHARS = "\r\v\f\x1c\x1d\x1e\x85\u2028\u2029"


def _mask_one_line(raw_line: str, in_block: bool):
    """Mask one line exactly as the original whole-source
    mask did: strings/block comments become spaces (columns
    preserved), scanning stops at the first code-context
    ``//``.  Returns ``(masked, comment_col, has_string,
    in_block_at_end)``."""
    chars = []
    found = None
    string = False
    i = 0
    while i < len(raw_line):
        if in_block:
            if raw_line.startswith("*/", i):
                in_block = False
                chars.append("  ")
                i += 2
            else:
                chars.append(" ")
                i += 1
        elif raw_line.startswith("/*", i):
            in_block = True
            chars.append("  ")
            i += 2
        elif raw_line.startswith("//", i):
            found = i + 1
            break
        elif raw_line[i] == '"':
            string = True
            chars.append(" ")
            i += 1
            while i < len(raw_line) \
                    and raw_line[i] != '"':
                if raw_line[i] == "\\" \
                        and i + 1 < len(raw_line):
                    chars.append("  ")
                    i += 2
                else:
                    chars.append(" ")
                    i += 1
            if i < len(raw_line):
                chars.append(" ")
                i += 1
        else:
            chars.append(raw_line[i])
            i += 1
    return "".join(chars), found, string, in_block


def _line_scan(raw_line: str, in_block: bool):
    """``(has_code_or_string, in_block_at_end)`` for one line,
    where has_code_or_string is the original whole-source
    mask's ``masked.strip() or has_string``.  Fast paths cover
    blank / line-comment / plain-code lines and lines wholly
    inside a block comment; anything involving a quote or a
    block delimiter falls back to the exact one-line mask."""
    if in_block:
        if "*/" not in raw_line:
            return False, True
    else:
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("//"):
            return False, False
        if '"' not in raw_line and "/*" not in raw_line:
            return bool(
                raw_line.split("//", 1)[0].strip()), False
    masked, _found, string, end_block = _mask_one_line(
        raw_line, in_block)
    return bool(masked.strip() or string), end_block


def _block_segments(prefix_lines: list[str]):
    """Block-comment state changes in the lines before the
    reported line, as ``(offset, in_block_after)`` pairs in
    the reconstructed ``"\\n"``-joined prefix text.

    Masking a single line needs the block state at its start,
    which in principle depends on every earlier line.  The
    state only changes at code-context ``/*`` / ``*/``, so a
    token scan that skips line comments and strings (and, in
    block context, everything up to ``*/``) reproduces the
    per-line mask's state exactly without masking each line.
    Sources with no ``/*`` before the reported line -- the
    common case -- skip the scan entirely.
    """
    if not prefix_lines:
        return []
    text = "\n".join(prefix_lines)
    if "/*" not in text:
        return []
    segments = []
    pos = 0
    in_block = False
    while pos < len(text):
        if in_block:
            end = text.find("*/", pos)
            if end < 0:
                break
            pos = end + 2
            in_block = False
            segments.append((pos, False))
            continue
        m = _BLOCK_SCAN_RE.search(text, pos)
        if m is None:
            break
        tok = m.group(0)
        if tok == "//":
            nl = text.find("\n", m.end())
            pos = len(text) if nl < 0 else nl + 1
        elif tok == "/*":
            pos = m.end()
            in_block = True
            segments.append((pos, True))
        else:
            pos = _STRING_SCAN_RE.match(text, m.start()).end()
    return segments


def floor_div_comment_position(source: str, line: int | None,
                               column: int | None):
    """Cause ``(line, column, text)`` of a ``//`` lookalike.

    ``7 // 2`` / ``x //= 2`` is a line comment here, so the
    rest of the line (including ``;`` / ``}``) is swallowed.
    The parser then reports TH001 either at the first token
    of a following line or, at end of file, at the last code
    token before the ``//``.  Return the ``//`` position
    only when that shape is unambiguous; the caller keeps
    the parser's reported position separately.  This is the
    single conservative criterion shared by the contextual
    hint below and the CLI display layer (compiler137
    position relocation, compiler138 hint narrowing): a
    ``//`` inside a string or block comment, a
    semicolon-terminated trailing comment, intervening code
    lines, and a mid-line error after a continuation all
    return None, so neither the hint nor the relocated
    position fires for an unrelated error.

    compiler178 F2: the comment tail's shape no longer
    decides.  When the code before the ``//`` is unfinished
    (the candidate/report guards below) the rest of the line
    being commented out is the cause whatever the tail
    looks like -- an operator tail (``7 // +y;``,
    ``7 // y+=z;``) relocates exactly like ``7 // y;``,
    and a prose tail after an unfinished expression
    (``7 // TODO``) is still factually a swallowed line
    remainder.  What still returns None is a completed
    statement before the ``//`` (semicolon-terminated
    trailing comment, block opener/closer), a ``//`` inside
    a string or block comment, intervening code lines, and
    a mid-line error after a continuation.  The EOF form
    additionally requires no code after the candidate line
    and the reported column on the single last code token
    before the ``//`` (preceded by an operator / ``=`` /
    ``;`` / ``return`` or itself a closing bracket).

    compiler143: only the reported line, the nearest
    preceding code line, and (for the EOF form) lines after
    the reported line up to the first code line are masked;
    the original masked every line of the source character
    by character, which dominated TH001 display on large
    ``//``-commented sources (compiler142 D handoff).  The
    criterion and every return value are unchanged: block
    state at a line start comes from _block_segments, and
    per-line code presence from _line_scan, both exact
    reproductions of the whole-source mask.

    compiler145: the state queries below (the reported line
    and the nearest preceding code line, usually its
    neighbour) no longer build every block segment of the
    prefix.  One _PARTITION_RE match to a line start decides
    its state, neighbouring lines are derived through the
    exact one-line transition (_line_scan end state, or its
    unique preimage when walking up), and shapes that would
    need repeated whole-prefix matches -- or exotic line
    boundaries -- fall back to _block_segments.  Results are
    unchanged (verified against the previous implementation
    on generated sources during development).

    compiler146: before the partition match, the exact
    one-line transitions are composed backwards from the
    queried line (capped); a constant composed function --
    a balanced block-comment line gives one immediately --
    decides the state without scanning the whole prefix,
    and reaching line 1 fixes the input state.  Past the
    cap the partition/segment paths above decide, so every
    result is unchanged.
    """
    try:
        if not source or not line or line < 1 \
                or not column or column < 1:
            return None
        lines = source.splitlines()
        if line > len(lines):
            return None
        # Lazy block-state oracle.  ``starts``/``segments``
        # are built only when a query actually needs them.
        state_cache: dict[int, bool] = {}
        starts: list[int] = []
        segments = None
        seg_offsets: list[int] = []
        partition_scans = 0
        has_block_start = "/*" in source
        partition_ok = None  # exotic check is lazy (146)

        def build_starts() -> None:
            if starts:
                return
            offset = 0
            for ln in lines[:line]:
                starts.append(offset)
                offset += len(ln) + 1

        def state_at(line_no: int) -> bool:
            """Block-comment state at the start of a line at
            or before the reported line."""
            nonlocal segments, seg_offsets, partition_scans
            nonlocal partition_ok
            if line_no <= 1:
                return False
            if line_no in state_cache:
                return state_cache[line_no]
            result = None
            if line_no - 1 in state_cache:
                # End state of the previous line.
                result = _line_scan(
                    lines[line_no - 2],
                    state_cache[line_no - 1])[1]
            elif line_no + 1 in state_cache:
                # Unique preimage of the next line's start
                # state through this line's transition, when
                # the transition distinguishes its inputs.
                end_known = state_cache[line_no + 1]
                end_false = _line_scan(
                    lines[line_no - 1], False)[1]
                end_true = _line_scan(
                    lines[line_no - 1], True)[1]
                if end_false != end_true:
                    result = end_true == end_known
            if result is None and state_cache:
                # Chain forward from the nearest known line
                # below (the preceding-code search may have
                # skipped non-code lines above it).
                below = [k for k in state_cache
                         if k < line_no]
                if below:
                    start = max(below)
                    if line_no - start <= 128:
                        result = state_cache[start]
                        for i in range(start, line_no):
                            result = _line_scan(
                                lines[i - 1], result)[1]
            if result is None and not has_block_start:
                result = False
            if result is None:
                # compiler146: compose the exact one-line
                # transitions (_line_scan end state for both
                # inputs) backwards from the queried line.
                # The composed function maps the unknown
                # state at an earlier line start to the
                # queried state; once it is constant the
                # answer no longer depends on anything
                # above, and reaching line 1 fixes the
                # input to False.  A balanced block-comment
                # line (the common large-source shape)
                # settles this in one or two lines, where
                # the partition match below scanned the
                # whole prefix.  The walk is capped; past
                # the cap the previous partition/segment
                # paths decide, so the result is unchanged.
                f_false, f_true = False, True
                chars = 0
                i = line_no
                while i > 1 and line_no - i < 512 \
                        and chars <= 65536:
                    ln = lines[i - 2]
                    chars += len(ln) + 1
                    i -= 1
                    if "/*" not in ln and "*/" not in ln:
                        continue  # identity transition
                    t_false = _line_scan(ln, False)[1]
                    t_true = _line_scan(ln, True)[1]
                    f_false, f_true = (
                        f_true if t_false else f_false,
                        f_true if t_true else f_false)
                    if f_false == f_true:
                        result = f_false
                        break
                if result is None and i <= 1:
                    result = f_false
            if result is None and partition_scans < 2:
                if partition_ok is None:
                    partition_ok = not any(
                        c in source
                        for c in _EXOTIC_LINE_CHARS)
            if result is None and partition_ok \
                    and partition_scans < 2:
                pos = sum(map(len, lines[:line_no - 1])) \
                    + line_no - 1
                if source.find("/*", 0, pos) < 0:
                    result = False
                else:
                    partition_scans += 1
                    stop = _PARTITION_RE.match(
                        source, 0, pos).end()
                    result = stop < pos and \
                        source.startswith("/*", stop)
            if result is None:
                if segments is None:
                    segments = _block_segments(
                        lines[:line - 1])
                    seg_offsets = [
                        off for off, _state in segments]
                    if segments:
                        build_starts()
                if not segments:
                    result = False
                else:
                    from bisect import bisect_right
                    idx = bisect_right(
                        seg_offsets, starts[line_no - 1])
                    result = segments[idx - 1][1] \
                        if idx else False
            state_cache[line_no] = result
            return result

        def candidate(masked: str, c_col):
            """``//`` column if it follows an expression-like
            token, else None."""
            if c_col is None:
                return None
            before = masked[:c_col - 1].rstrip()
            if not before or not (before[-1].isalnum()
                                  or before[-1] in "_])"):
                return None
            return c_col

        # Following-line report: TH001 at the first
        # non-whitespace character of its line, and the
        # nearest preceding code line carries the ``//``.
        if line > 1 and not lines[line - 1][:column - 1].strip():
            prev = None
            for cand in range(line - 1, 0, -1):
                # A line with no code under either block
                # state is not the preceding code line
                # whatever its state is; skipping it without
                # resolving the state keeps the partition
                # scan for the line that decides the search.
                if not _line_scan(lines[cand - 1], False)[0] \
                        and not _line_scan(
                            lines[cand - 1], True)[0]:
                    continue
                if _line_scan(lines[cand - 1],
                              state_at(cand))[0]:
                    prev = cand
                    break
            if prev is not None:
                masked, found, _string, _end = _mask_one_line(
                    lines[prev - 1], state_at(prev))
                c_col = candidate(masked, found)
                if c_col is not None:
                    # compiler178 F2: tail shape does not
                    # decide; unfinished-before-// is enough.
                    return prev, c_col, lines[prev - 1]
        # EOF report: the candidate is the reported line
        # itself, with no code after it.
        masked, found, _string, end_block = _mask_one_line(
            lines[line - 1], state_at(line))
        c_col = candidate(masked, found)
        if c_col is None or column >= c_col:
            return None
        state = end_block
        for i in range(line, len(lines)):
            has_code, state = _line_scan(lines[i], state)
            if has_code:
                return None
        token = masked[column - 1:c_col - 1].strip()
        if not re.fullmatch(
                r"[A-Za-z_]\w*|\d+(?:\.\d+)?"
                r"(?:\.[A-Za-z]+)?|[)\]]", token):
            return None
        if token not in (")", "]"):
            before = masked[:column - 1].rstrip()
            if not before or not (
                    before[-1] in "=+-*/%(<[,;{"
                    or re.search(r"\breturn$", before)):
                return None
        # compiler178 F2: EOF tail shape does not decide
        # either; the unfinished-token guards above are the
        # whole criterion.
        return line, c_col, lines[line - 1]
    except Exception:
        return None



# compiler173 handoff (system B): display-friction families
# measured bare (209) or misguided/incomplete (19) before this
# addition -- 228 cases in 13 families.  Hint text only: no
# diagnostic code, position, exit code, acceptance or generated
# bytes change (verified before/after on all 228 cases; hello
# generated bytes SHA-256 unchanged).  Each family is gated on
# its code plus the exact written shape (selector dot, type
# position, method call, block brace, keyword + name, glyph /
# metrics assignment, digit.unit, selector chain, unsafe flag,
# const declaration + use site) so plain variables and other
# contexts of the same name keep their existing hints.
_C173_HEIGHT = frozenset(
    "ascenders descenders xLINE ascLINE sAscender sDescender "
    "capHt3 meanLine3 typoAscent sCap baselines capHeights "
    "xHeights sBaseline xHeight3 baseline3 ascLine3 AscLines "
    "BASELINES CapLINE CAPline BASEHT3".split())
_C173_TYPE = frozenset(
    "timestamp date time datetime uuid guid url uri regex "
    "pattern range slice span position percentage rational "
    "money currency point".split())
_C173_METHFIX = frozenset(
    "SecureTo FuseTo LatchTo FixAt BraceTo RivetTo ScrewTo "
    "NailTo StapleTo HookTo TetherTo YokeTo CoupleTo SpliceTo "
    "GraftTo StitchTo SewTo KnitTo WeaveTo HitchTo BuckleTo "
    "BoltTo".split())
_C173_METHDEF = frozenset(
    "Fold Crease Dent Deform Morph Crinkle Wrinkle Pucker "
    "Gather Pleat Drape Sag Droop Lean Pivot Swing Sway Rock "
    "Roll Spin Whirl Crush Invert Contract Widen".split())
_C173_BLOCK = frozenset(
    "designspace palettes colors slants opticalSizes grades "
    "fontFamilies typefaces subfamilies namedInstances "
    "variableFonts colorFonts bitmapStrikes designSpaces "
    "axisMappings sourceFonts interpolations".split())
_C173_FPGMKW = frozenset(
    "partial destructor extension noexcept future promise "
    "actor requires concept protocol mixin aspect advice"
    .split())
_C173_PREPKW = frozenset(
    "immutable scope deferred computed stored observed "
    "published binding environment persistent ephemeral "
    "cached memoized derived reactive observable".split())
_C173_GLYPHITEM = frozenset(
    "tracking leading smallCaps swash stylistic ornament "
    "numeral figure tabular proportional monospace condensed "
    "expanded italic bold contrast weight".split())
_C173_METRICS = frozenset(
    "emWidth setWidth characterWidth hBearing inkWidth "
    "inkHeight emHeight setHeight characterHeight emAdvance"
    .split())
_C173_UNIT = frozenset(
    "rem pc cm mm percent deg rad s ms hz cell dot point"
    .split())
_C173_SELMEMBER = (
    "HorizontalBar.Leftmost", "HorizontalBar.Rightmost",
    "Baseline.Top", "Baseline.Bottom", "Baseline.Left",
    "Baseline.Right", "Baseline.Center", "Baseline.Middle",
    "Baseline.Inner", "Baseline.Outer", "CapHeight.Top",
    "CapHeight.Bottom", "CapHeight.Left", "CapHeight.Center",
    "HorizontalBar.Inner", "HorizontalBar.Outer",
    "VerticalPair.Top", "VerticalPair.Bottom",
    "VerticalPair.Inner", "VerticalPair.Outer",
    "VerticalPair.Leftmost.Center",
    "VerticalPair.Rightmost.Center",
    "HorizontalBar.Middle.Center", "HorizontalBar.Middle.Left",
    "HorizontalBar.Middle.Right", "Contour[0].Extremes.Inner",
    "Contour[0].Extremes.Outer", "Contour[0].Center")
_C173_UNSAFE = frozenset(
    "Force Unchecked AllowOverflow SkipChecks Unsafe "
    "Permissive Strict Lenient".split())


def _compiler173_handoff_hint(code, text, column, source,
                              line):
    word = _word_at(text, column)
    at = text[column - 1:] if column else ""
    before = text[:column - 1] if column else ""
    if code in ("TH010", "TH004") and word in _C173_HEIGHT \
            and re.match(word + r"\s*\.", at):
        return (f"`{word}` セレクタはありません。名前のある"
                "水平線は Baseline と CapHeight だけです。"
                "その高さは Contour[i].Extremes.Top / "
                ".Bottom で拘束してください。")
    if code == "TH051" and word in _C173_TYPE:
        return (f"`{word}` 型はありません。値は int / bool / "
                "px / funits / frames のいずれかで宣言して"
                "ください（文字列・日時・識別子型は"
                "ありません）。")
    if code == "TH014":
        for chain in _C173_SELMEMBER:
            if chain + "." in text:
                return (f"`{chain}` はありません。セレクタの"
                        "メンバーは VerticalPair.Leftmost / "
                        ".Rightmost、HorizontalBar.Middle、"
                        "Contour[i].Extremes.Left / .Right / "
                        ".Top / .Bottom で、Baseline / "
                        "CapHeight はそのまま使います。")
        m = re.search(r"\.([A-Za-z_]\w*)\s*\(", text)
        if m and m.group(1) in _C173_METHFIX:
            return (f"`{m.group(1)}()` メソッドはありません。"
                    "固定・接続のメソッドはなく、位置は "
                    "Baseline / CapHeight / "
                    "Contour[i].Extremes.* の拘束で"
                    "決まります。")
        if m and m.group(1) in _C173_METHDEF:
            return (f"`{m.group(1)}()` メソッドはありません。"
                    "グリフ全体の変形はなく、変位は軸ごとに "
                    "ShiftX(...) / ShiftY(...) で書いて"
                    "ください。")
    if code == "TH012" and word in _C173_UNSAFE \
            and "unsafe" in before:
        return (f"unsafe フラグ `{word}` は未知です。有効な"
                "フラグは IgnoreDof / RawPoints / "
                "AllowStackGlitch / AllowCorruptor だけです"
                "（包括的な無効化フラグはありません）。")
    if code == "TH059":
        m = re.search(r"\d\.([A-Za-z_]\w*)\b", text)
        if m and m.group(1) in _C173_UNIT:
            return (f"単位サフィックス `.{m.group(1)}` は"
                    "ありません。フォント単位は `.funits`"
                    "（例: 180.funits）、ピクセルは `.px`"
                    "（例: 0.5.px）、フレーム数は "
                    "`.frames` です。")
    if code == "TH010" and word in _C173_GLYPHITEM \
            and column and re.match(
                r"\s*=(?!=)", text[column - 1 + len(word):]) \
            and _inside_named_block(source, line, column,
                                    r"\bglyph\s*\("):
        return (f"`{word}` という変数は宣言されていません。"
                "書体スタイル・レイアウト特性の項目はなく、"
                "グリフは glyph(\"名前\") の名前と輪郭拘束"
                "だけで宣言します（寸法は metrics(\"名前\")、"
                "字間は kerning で書いてください）。")
    if code == "TH001":
        if word in _C173_BLOCK and not before.strip() \
                and re.match(word + r"\s*\{", at):
            return (f"`{word}` ブロックはありません。可変"
                    "フォント・カラーフォント・デザイン空間"
                    "の宣言はなく、単一スタイルで生成"
                    "されます。宣言は prep / fpgm / tokens / "
                    "glyph / metrics(\"名前\") / kerning を"
                    "トップレベルに書いてください。")
        if word in _C173_FPGMKW and re.match(
                word + r"\s+[A-Za-z_]\w*\s*\(", at) \
                and _inside_named_block(source, line, column,
                                        r"\bfpgm\b"):
            return (f"`{word}` はありません。関数は fpgm 内に "
                    "fn 名前(...) -> 型 { ... } と定義して"
                    "ください（修飾子・型定義・非同期の形は"
                    "ありません）。")
        m = re.search(r"\b([A-Za-z_]\w*)$", before.rstrip())
        if m and m.group(1) in _C173_PREPKW and re.match(
                r"[A-Za-z_]\w*\s*:", at) \
                and _inside_named_block(source, line, column,
                                        r"\bprep\b"):
            return (f"`{m.group(1)}` はありません。修飾子は"
                    "なく、変数は `var x: int = ...;` / "
                    "`val x: int = ...;` と書いてください。")
        if word in _C173_METRICS and column and re.match(
                r"\s*=(?!=)", text[column - 1 + len(word):]) \
                and _inside_named_block(source, line, column,
                                        r"\bmetrics\s*\("):
            return (f"metricsに `{word}` の項目はありません。"
                    "項目は advance / lsb / rsb だけです"
                    "（送り幅は advance、サイドベアリングは "
                    "lsb / rsb です）。")
    if code == "TH104" and source:
        consts = {}
        for name, value in re.findall(
                r"\bconst\s+([A-Za-z_]\w*)\s*=\s*([^;]*);",
                source):
            value = value.strip()
            if value.endswith(".px"):
                consts[name] = "px"
            elif value.endswith(".frames"):
                consts[name] = "frames"
            elif value.endswith(".funits"):
                consts[name] = "funits"
            elif value in ("true", "false"):
                consts[name] = "bool"
            elif re.fullmatch(r"-?\d+", value):
                consts[name] = "int"
        m = re.search(r"\b(advance|lsb|rsb)\s*=\s*"
                      r"Tokens\.([A-Za-z_]\w*)\s*;", text)
        if m and consts.get(m.group(2)) in ("int", "bool"):
            example = "600" if m.group(1) == "advance" \
                else "40"
            return (f"metrics の {m.group(1)} は funits 型"
                    f"です。{consts[m.group(2)]} の const は"
                    f"渡せないため、直接 {example}.funits と"
                    "書くか tokens の val（funits）を参照"
                    "してください。")
        m = re.search(r"pair\(.*=>\s*Tokens\.([A-Za-z_]\w*)"
                      r"\s*;", text)
        if m and consts.get(m.group(1)) in ("int", "bool"):
            return ("カーニング量は funits 型です。"
                    f"{consts[m.group(1)]} の const は渡せ"
                    "ないため、直接 -40.funits と書くか "
                    "tokens の val（funits）を参照して"
                    "ください。")
        m = re.search(r"compose\(.*@\(\s*([^,]*?)\s*,\s*"
                      r"([^)]*?)\s*\)", text)
        if m:
            for index, arg in enumerate(m.groups()):
                ref = re.fullmatch(
                    r"Tokens\.([A-Za-z_]\w*)", arg)
                if not ref:
                    continue
                kind = consts.get(ref.group(1))
                # px / frames in the x offset already guide;
                # the y offset and int / bool in either
                # offset were bare.
                if kind in ("int", "bool") or (
                        kind in ("px", "frames")
                        and index == 1):
                    return ("compose のオフセットは funits 型"
                            f"です。{kind} の const は渡せ"
                            "ないため、@(10.funits, "
                            "0.funits) のように書いて"
                            "ください。")
        m = re.search(r"tape<[^,>]+,\s*Tokens\.([A-Za-z_]\w*)"
                      r"\s*>", text)
        if m and consts.get(m.group(1)) in (
                "px", "frames", "bool", "funits"):
            return ("tape の長さは int の定数式です。"
                    f"{consts[m.group(1)]} の const は渡せ"
                    "ないため、tape<int, 4> のように整数"
                    "リテラルか int の const で書いて"
                    "ください。")
    return None


# compiler174 handoff (system B): display-friction families
# measured bare (228) or did-you-mean only (35) before this
# addition -- 263 cases in 13 families.  Hint text only: no
# diagnostic code, position, exit code, acceptance or generated
# bytes change (verified before/after on all 263 cases; hello
# generated bytes SHA-256 unchanged).  Each family is gated on
# its code plus the exact written shape (selector dot, type
# position, method call, block brace, keyword + name, glyph /
# metrics assignment, digit.unit, selector chain, unsafe flag,
# wrapped const expression + use site) so plain variables and
# other contexts of the same name keep their existing hints.
_C174_B_HEIGHT = frozenset(
    "ascenderLine baselineLine meanline ascHeight descHeight "
    "os2CapHeight sxHeight sCapHeight capheight xheight "
    "baseline_ capHeight_ ascenderHeight2 xHeightLine2 "
    "stemHeight2 capBase xBase sAsc sDesc sCapHt sXHt "
    "ascender2 descender2 Baseline2 CapHeight2".split())
_C174_B_TYPE = frozenset(
    "int64 int16 int8 uint64 uint32 uint16 uint8 float16 "
    "decimal128 imaginary dateTime timeSpan period amount "
    "price instant bool8 char16 wchar point2 vec2 vec3 box"
    .split())
_C174_B_METHFIX = frozenset(
    "StrapTo BandTo RopeTo WireTo CordTo BeltTo HarnessTo "
    "YokeAt ClaspTo SecureAt PinAt AttachAt BindAt LockAt "
    "TieAt ChainTo StringTo".split())
_C174_B_METHDEF = frozenset(
    "Puff Swell Jagged Flare Rough Wobble Undulate Coil "
    "Spiral Knot Braid Tangle Unravel Fray Shred Rip Tear "
    "Slice Chop Dice".split())
_C174_B_BLOCK = frozenset(
    "deltas deltaExceptions ppemRanges sizeRanges weightAxes "
    "widthAxes slantAxes gradeAxes fontAxes axisDefinitions "
    "masterFonts instanceFonts namedMasters designAxes "
    "variationAxes colorPalettes bitmapSizes strikeSizes "
    "glyphClasses anchorClasses featureFiles kerningClasses "
    "markClasses ligatureCarets".split())
_C174_B_FPGMKW = frozenset(
    "fileprivate closed data value record companion unit "
    "program library assembly manifest resource embedded"
    .split())
_C174_B_PREPKW = frozenset(
    "alias drop send pin box arc rc cell lock mutex semaphore "
    "channel thread task spawn join cancel timeout retry"
    .split())
_C174_B_GLYPHITEM = frozenset(
    "contourCount curveCount anchorCount componentCount "
    "bearingLeft bearingRight sideBearingLeft glyphWidth "
    "glyphHeight inkBox emBox capHeight baseline "
    "underlineThickness".split())
_C174_B_METRICS = frozenset(
    "leftOrigin rightOrigin spaceWidth wordSpace leftSpace "
    "rightSpace topSpace bottomSpace innerSpace outerSpace "
    "glyphAdvance characterAdvance setAdvance inkAdvance "
    "bearingWidth bearingHeight".split())
_C174_B_UNIT = frozenset(
    "kg khz mhz fps pica twips dip rpx upx vw vh vmin vmax "
    "inch foot yard mile gram liter second minute hour degree "
    "radian grad turn".split())
_C174_B_SELMEMBER = (
    "Contour[0].Left", "Contour[0].Right", "Contour[0].Top",
    "Contour[0].Bottom", "VerticalPair.Leftmost.Top",
    "VerticalPair.Leftmost.Bottom",
    "VerticalPair.Rightmost.Top",
    "VerticalPair.Rightmost.Bottom",
    "HorizontalBar.Middle.Top.Left",
    "Contour[0].Extremes.Left.Top",
    "Contour[0].Extremes.Top.Left", "Baseline.Leftmost",
    "CapHeight.Rightmost")
_C174_B_UNSAFE = frozenset(
    "Bypass Override Relax AllowAll DisableChecks NoChecks "
    "UnsafeAll Expert Advanced IgnoreAll SkipAll ForceAll "
    "RawAccess DirectAccess FullAccess Unrestricted Permitted "
    "Authorized Trusted Verified".split())


def _compiler174_handoff_b_hint(code, text, column, source,
                                line):
    word = _word_at(text, column)
    at = text[column - 1:] if column else ""
    before = text[:column - 1] if column else ""
    if code in ("TH010", "TH004") and word in _C174_B_HEIGHT \
            and re.match(word + r"\s*\.", at):
        return (f"`{word}` セレクタはありません。名前のある"
                "水平線は Baseline と CapHeight だけです。"
                "その高さは Contour[i].Extremes.Top / "
                ".Bottom で拘束してください。")
    if code == "TH051" and word in _C174_B_TYPE:
        return (f"`{word}` 型はありません。値は int / bool / "
                "px / funits / frames のいずれかで宣言して"
                "ください（固定幅整数・浮動小数・日時・"
                "ベクトル型はありません）。")
    if code == "TH014":
        for chain in _C174_B_SELMEMBER:
            if chain + "." in text:
                return (f"`{chain}` はありません。セレクタの"
                        "メンバーは VerticalPair.Leftmost / "
                        ".Rightmost、HorizontalBar.Middle、"
                        "Contour[i].Extremes.Left / .Right / "
                        ".Top / .Bottom で、Baseline / "
                        "CapHeight はそのまま使います。")
        m = re.search(r"\.([A-Za-z_]\w*)\s*\(", text)
        if m and m.group(1) in _C174_B_METHFIX:
            return (f"`{m.group(1)}()` メソッドはありません。"
                    "固定・接続のメソッドはなく、位置は "
                    "Baseline / CapHeight / "
                    "Contour[i].Extremes.* の拘束で"
                    "決まります。")
        if m and m.group(1) in _C174_B_METHDEF:
            return (f"`{m.group(1)}()` メソッドはありません。"
                    "グリフ全体の変形はなく、変位は軸ごとに "
                    "ShiftX(...) / ShiftY(...) で書いて"
                    "ください。")
    if code == "TH012" and word in _C174_B_UNSAFE \
            and "unsafe" in before:
        return (f"unsafe フラグ `{word}` は未知です。有効な"
                "フラグは IgnoreDof / RawPoints / "
                "AllowStackGlitch / AllowCorruptor だけです"
                "（包括的な無効化フラグはありません）。")
    if code == "TH059":
        m = re.search(r"\d\.([A-Za-z_]\w*)\b", text)
        if m and m.group(1) in _C174_B_UNIT:
            return (f"単位サフィックス `.{m.group(1)}` は"
                    "ありません。フォント単位は `.funits`"
                    "（例: 180.funits）、ピクセルは `.px`"
                    "（例: 0.5.px）、フレーム数は "
                    "`.frames` です。")
    if code == "TH010" and word in _C174_B_GLYPHITEM \
            and column and re.match(
                r"\s*=(?!=)", text[column - 1 + len(word):]) \
            and _inside_named_block(source, line, column,
                                    r"\bglyph\s*\("):
        return (f"`{word}` という変数は宣言されていません。"
                "グリフ内の項目はなく、グリフは "
                "glyph(\"名前\") の名前と輪郭拘束だけで"
                "宣言します（寸法は metrics(\"名前\")、"
                "字間は kerning で書いてください）。")
    if code == "TH001":
        if word in _C174_B_BLOCK and not before.strip() \
                and re.match(word + r"\s*\{", at):
            return (f"`{word}` ブロックはありません。可変"
                    "フォント・カラーフォント・デザイン空間"
                    "の宣言はなく、単一スタイルで生成"
                    "されます。宣言は prep / fpgm / tokens / "
                    "glyph / metrics(\"名前\") / kerning を"
                    "トップレベルに書いてください。")
        if word in _C174_B_FPGMKW and re.match(
                word + r"\s+[A-Za-z_]\w*\s*\(", at) \
                and _inside_named_block(source, line, column,
                                        r"\bfpgm\b"):
            return (f"`{word}` はありません。関数は fpgm 内に "
                    "fn 名前(...) -> 型 { ... } と定義して"
                    "ください（修飾子・型定義・非同期の形は"
                    "ありません）。")
        m = re.search(r"\b([A-Za-z_]\w*)$", before.rstrip())
        if m and m.group(1) in _C174_B_PREPKW and re.match(
                r"[A-Za-z_]\w*\s*:", at) \
                and _inside_named_block(source, line, column,
                                        r"\bprep\b"):
            return (f"`{m.group(1)}` はありません。修飾子は"
                    "なく、変数は `var x: int = ...;` / "
                    "`val x: int = ...;` と書いてください。")
        if word in _C174_B_METRICS and column and re.match(
                r"\s*=(?!=)", text[column - 1 + len(word):]) \
                and _inside_named_block(source, line, column,
                                        r"\bmetrics\s*\("):
            return (f"metricsに `{word}` の項目はありません。"
                    "項目は advance / lsb / rsb だけです"
                    "（送り幅は advance、サイドベアリングは "
                    "lsb / rsb です）。")
    if code == "TH104" and source:
        # Wrapped const expressions (-Tokens.a / (Tokens.a) /
        # Tokens.a + Tokens.a) in funits sites were bare while
        # the plain Tokens.a form already guided.
        consts = {}
        for name, value in re.findall(
                r"\bconst\s+([A-Za-z_]\w*)\s*=\s*([^;]*);",
                source):
            value = value.strip()
            if value.endswith(".px"):
                consts[name] = "px"
            elif value.endswith(".frames"):
                consts[name] = "frames"
            elif value.endswith(".funits"):
                consts[name] = "funits"
            elif value in ("true", "false"):
                consts[name] = "bool"
            elif re.fullmatch(r"-?\d+", value):
                consts[name] = "int"

        def wrapped_kind(expr):
            expr = expr.strip()
            m = re.fullmatch(
                r"(-|\()?\s*Tokens\.([A-Za-z_]\w*)"
                r"(\s*\+\s*Tokens\.[A-Za-z_]\w*)?\s*\)?",
                expr)
            if not m or not (m.group(1) or m.group(3)):
                return None
            kind = consts.get(m.group(2))
            return kind if kind in ("px", "frames", "int",
                                    "bool") else None

        m = re.search(r"\b(advance|lsb|rsb)\s*=\s*([^;]*);",
                      text)
        if m:
            kind = wrapped_kind(m.group(2))
            if kind:
                example = "600" if m.group(1) == "advance" \
                    else "40"
                return (f"metrics の {m.group(1)} は funits 型"
                        f"です。{kind} の const は渡せない"
                        f"ため、直接 {example}.funits と"
                        "書くか tokens の val（funits）を"
                        "参照してください。")
        m = re.search(r"pair\(.*=>\s*([^;]*);", text)
        if m:
            kind = wrapped_kind(m.group(1))
            if kind:
                return ("カーニング量は funits 型です。"
                        f"{kind} の const は渡せないため、"
                        "直接 -40.funits と書くか tokens の "
                        "val（funits）を参照してください。")
        m = re.search(r"compose\(.*@\(\s*([^,]*?)\s*,\s*"
                      r"([^)]*?)\s*\)", text)
        if m:
            for arg in m.groups():
                kind = wrapped_kind(arg)
                if kind:
                    return ("compose のオフセットは funits 型"
                            f"です。{kind} の const は渡せ"
                            "ないため、@(10.funits, "
                            "0.funits) のように書いて"
                            "ください。")
    return None


# compiler175 handoff (system B): display-friction families
# measured bare (280), did-you-mean only (16) or misguiding
# generic raw_pt hint (3: BASE_LINE2 / Cap_Line / X_Line,
# replaced) before this addition -- 299 cases in 15 families.
# Hint text only: no diagnostic code, position, exit code,
# acceptance or generated bytes change (verified before/after
# on all 299 cases; hello generated bytes SHA-256 unchanged).
# Each family is gated on its code plus the exact written shape
# (selector dot, type position, method call, block brace,
# keyword + name, glyph / metrics assignment, digit.unit,
# selector chain, unsafe flag, wrapped const expression + use
# site, when condition head, tape element assignment) so plain
# variables and other contexts of the same name keep their
# existing hints.
_C175_B_HEIGHT = frozenset(
    "stemLine sXHeight xHeightTop capHeightTop baselineTop "
    "baselineBottom apexLine capheightLine meanLine2 "
    "ascenderBase descenderTop overLine underLine footLine "
    "headLine ascender2Line asc_ht cap_ht x_ht base_ht "
    "winAscentLine capAscender xDescender meanAscender "
    "os2TypoAscender os2WinAscent hheaLineGap winLineGap sX "
    "capAsc xAsc meanAsc BaseLine BASE_LINE2 Cap_Line X_Line"
    .split())
_C175_B_TYPE = frozenset(
    "ulong ushort int128 uint128 bigInt bool32 float128 "
    "decimal64 char8 wchar_t ssize_t imag quat mat2 vec4 view "
    "ref ptr label tag flag mask qword nibble crumb".split())
_C175_B_METHFIX = frozenset(
    "LashTo TapeTo LoopTo GripTo ClingTo ClampAt HookAt "
    "LashAt HitchAt CinchTo TrussTo BraidTo TwineTo CordAt "
    "RopeAt ChainAt WireAt BandAt".split())
_C175_B_METHDEF = frozenset(
    "Quiver Shake Tremble Melt Drip Smudge Dimple Groove "
    "Scallop Notch Flute Jiggle Wiggle Flicker Pulse Throb "
    "Beat Twirl Bounce Spring".split())
_C175_B_BLOCK = frozenset(
    "cmapTable glyfTable hheaTable maxpTable postTable "
    "kernTable gposTable gsubTable layoutFeatures "
    "openTypeFeatures variableAxes designSpace bitmapFonts "
    "outlineFonts hintingRules gaspTable vmtxTable hmtxTable "
    "statTable fvarTable".split())
_C175_B_FPGMKW = frozenset(
    "lazy immutable union out inout scoped consteval "
    "constinit thread_local noinline naked interrupt "
    "initializer finalizer".split())
_C175_B_PREPKW = frozenset(
    "queue pool stream socket handle region arena slab "
    "segment page entry owner restrict signed unsigned fiber "
    "coroutine iterator cursor reader".split())
_C175_B_GLYPHITEM = frozenset(
    "shapeCount layerCount masterCount instanceCount axisCount "
    "featureCount ruleCount hintCount stemCount zoneCount "
    "bearingTop bearingBottom sideBearingTop inkWidth emWidth "
    "bboxWidth originX originY".split())
_C175_B_METRICS = frozenset(
    "originLeft originRight spaceLeft spaceRight padLeft "
    "padRight marginLeft marginRight insetLeft insetRight "
    "gapLeft gapRight sideSpace leftPad rightPad topPad "
    "bottomPad leftMargin".split())
_C175_B_UNIT = frozenset(
    "meter metre kilometer angstrom micron nanometer parsec "
    "calorie joule watt volt ampere ohm hertz kelvin celsius "
    "fahrenheit mole candela lux lumen pascal newton bar psi "
    "rpm bpm".split())
_C175_B_SELMEMBER = (
    "Contour[0].Middle", "CapHeight.Outer",
    "VerticalPair.Leftmost.Extremes",
    "HorizontalBar.Middle.Extremes", "CapHeight.Middle",
    "Contour[1].Middle", "Contour[0].Extremes.Top.Middle",
    "CapHeight.Inner", "VerticalPair.Rightmost.Extremes",
    "HorizontalBar.Middle.Leftmost",
    "HorizontalBar.Middle.Rightmost", "Contour[0].Leftmost",
    "Contour[0].Rightmost", "CapHeight.Right")
_C175_B_UNSAFE = frozenset(
    "FreeAccess OpenAccess GodMode AdminMode RootAccess "
    "SuperUser Elevated Privileged UncheckedAll BypassChecks "
    "SkipValidation NoValidation IgnoreChecks "
    "DisableValidation ForceMode RawMode DirectMode "
    "FullControl TotalAccess AbsoluteAccess".split())
_C175_B_TAPE = frozenset(
    [("px", "80.funits"), ("bool", "8"), ("int", "true"),
     ("funits", "8"), ("funits", "true"), ("px", "true")])


def _compiler175_handoff_b_hint(code, text, column, source,
                                line):
    word = _word_at(text, column)
    at = text[column - 1:] if column else ""
    before = text[:column - 1] if column else ""
    if code in ("TH010", "TH004") and word in _C175_B_HEIGHT \
            and re.match(word + r"\s*\.", at):
        return (f"`{word}` セレクタはありません。名前のある"
                "水平線は Baseline と CapHeight だけです。"
                "その高さは Contour[i].Extremes.Top / "
                ".Bottom で拘束してください。")
    if code == "TH051" and word in _C175_B_TYPE:
        return (f"`{word}` 型はありません。値は int / bool / "
                "px / funits / frames のいずれかで宣言して"
                "ください（固定幅整数・浮動小数・行列・"
                "参照型はありません）。")
    if code == "TH014":
        for chain in _C175_B_SELMEMBER:
            if chain + "." in text:
                return (f"`{chain}` はありません。セレクタの"
                        "メンバーは VerticalPair.Leftmost / "
                        ".Rightmost、HorizontalBar.Middle、"
                        "Contour[i].Extremes.Left / .Right / "
                        ".Top / .Bottom で、Baseline / "
                        "CapHeight はそのまま使います。")
        m = re.search(r"\.([A-Za-z_]\w*)\s*\(", text)
        if m and m.group(1) in _C175_B_METHFIX:
            return (f"`{m.group(1)}()` メソッドはありません。"
                    "固定・接続のメソッドはなく、位置は "
                    "Baseline / CapHeight / "
                    "Contour[i].Extremes.* の拘束で"
                    "決まります。")
        if m and m.group(1) in _C175_B_METHDEF:
            return (f"`{m.group(1)}()` メソッドはありません。"
                    "グリフ全体の変形はなく、変位は軸ごとに "
                    "ShiftX(...) / ShiftY(...) で書いて"
                    "ください。")
    if code == "TH012" and word in _C175_B_UNSAFE \
            and "unsafe" in before:
        return (f"unsafe フラグ `{word}` は未知です。有効な"
                "フラグは IgnoreDof / RawPoints / "
                "AllowStackGlitch / AllowCorruptor だけです"
                "（包括的な無効化フラグはありません）。")
    if code == "TH059":
        m = re.search(r"\d\.([A-Za-z_]\w*)\b", text)
        if m and m.group(1) in _C175_B_UNIT:
            return (f"単位サフィックス `.{m.group(1)}` は"
                    "ありません。フォント単位は `.funits`"
                    "（例: 180.funits）、ピクセルは `.px`"
                    "（例: 0.5.px）、フレーム数は "
                    "`.frames` です。")
    if code == "TH010" and word in _C175_B_GLYPHITEM \
            and column and re.match(
                r"\s*=(?!=)", text[column - 1 + len(word):]) \
            and _inside_named_block(source, line, column,
                                    r"\bglyph\s*\("):
        return (f"`{word}` という変数は宣言されていません。"
                "グリフ内の項目はなく、グリフは "
                "glyph(\"名前\") の名前と輪郭拘束だけで"
                "宣言します（寸法は metrics(\"名前\")、"
                "字間は kerning で書いてください）。")
    if code == "TH001":
        if word in _C175_B_BLOCK and not before.strip() \
                and re.match(word + r"\s*\{", at):
            return (f"`{word}` ブロックはありません。"
                    "OpenType テーブル・可変フォントの宣言は"
                    "なく、単一スタイルで生成されます。宣言は "
                    "prep / fpgm / tokens / glyph / "
                    "metrics(\"名前\") / kerning を"
                    "トップレベルに書いてください。")
        if word in _C175_B_FPGMKW and re.match(
                word + r"\s+[A-Za-z_]\w*\s*\(", at) \
                and _inside_named_block(source, line, column,
                                        r"\bfpgm\b"):
            return (f"`{word}` はありません。関数は fpgm 内に "
                    "fn 名前(...) -> 型 { ... } と定義して"
                    "ください（修飾子・型定義・非同期の形は"
                    "ありません）。")
        m = re.search(r"\b([A-Za-z_]\w*)$", before.rstrip())
        if m and m.group(1) in _C175_B_PREPKW and re.match(
                r"[A-Za-z_]\w*\s*:", at) \
                and _inside_named_block(source, line, column,
                                        r"\bprep\b"):
            return (f"`{m.group(1)}` はありません。修飾子は"
                    "なく、変数は `var x: int = ...;` / "
                    "`val x: int = ...;` と書いてください。")
        if word in _C175_B_METRICS and column and re.match(
                r"\s*=(?!=)", text[column - 1 + len(word):]) \
                and _inside_named_block(source, line, column,
                                        r"\bmetrics\s*\("):
            return (f"metricsに `{word}` の項目はありません。"
                    "項目は advance / lsb / rsb だけです"
                    "（送り幅は advance、サイドベアリングは "
                    "lsb / rsb です）。")
        if re.search(r"\bwhen\s*\(\s*$", before) \
                and "//" not in at:
            return ("when の条件は ppem の帯だけです"
                    "（when (ppem) { in 9..12 => ...; }）。"
                    "px / int / bool の条件式は書けません。"
                    "下限・上限を帯で明示してください。")
    if code == "TH104":
        m = re.search(
            r"tape<([A-Za-z_]\w*),\s*\d+>\s*"
            r"([A-Za-z_]\w*)\s*;\s*\2\s*\[[^\]]*\]"
            r"\s*=\s*([^;]*);", text)
        if m and (m.group(1),
                  m.group(3).strip()) in _C175_B_TAPE:
            return (f"tape<{m.group(1)}> の要素は "
                    f"{m.group(1)} 型です。要素の型と合う"
                    "リテラル（int は整数、bool は "
                    "true / false、px は 0.5.px、funits は "
                    "80.funits）で書いてください。")
    if code in ("TH104", "TH024") and source:
        # Wrapped const expressions (+Tokens.a / ((Tokens.a)) /
        # -(Tokens.a) / cast<int>(Tokens.a)) in funits sites
        # were bare while the plain / -Tokens.a / (Tokens.a)
        # forms already guided (bool + / -(...) is TH024).
        consts = {}
        for name, value in re.findall(
                r"\bconst\s+([A-Za-z_]\w*)\s*=\s*([^;]*);",
                source):
            value = value.strip()
            if value.endswith(".px"):
                consts[name] = "px"
            elif value.endswith(".frames"):
                consts[name] = "frames"
            elif value.endswith(".funits"):
                consts[name] = "funits"
            elif value in ("true", "false"):
                consts[name] = "bool"
            elif re.fullmatch(r"-?\d+", value):
                consts[name] = "int"

        def wrapped_kind(expr):
            expr = expr.strip()
            m = re.fullmatch(
                r"(?:\+|\(\(|-\(|cast<int>\()\s*"
                r"Tokens\.([A-Za-z_]\w*)\s*\)?\)?",
                expr)
            if not m:
                return None
            kind = consts.get(m.group(1))
            return kind if kind in ("px", "frames", "int",
                                    "bool") else None

        m = re.search(r"\b(advance|lsb|rsb)\s*=\s*([^;]*);",
                      text)
        if m:
            kind = wrapped_kind(m.group(2))
            if kind:
                example = "600" if m.group(1) == "advance" \
                    else "40"
                return (f"metrics の {m.group(1)} は funits 型"
                        f"です。{kind} の const は渡せない"
                        f"ため、直接 {example}.funits と"
                        "書くか tokens の val（funits）を"
                        "参照してください。")
        m = re.search(r"pair\(.*=>\s*([^;]*);", text)
        if m:
            kind = wrapped_kind(m.group(1))
            if kind:
                return ("カーニング量は funits 型です。"
                        f"{kind} の const は渡せないため、"
                        "直接 -40.funits と書くか tokens の "
                        "val（funits）を参照してください。")
        m = re.search(r"compose\(.*@\(\s*([^,]*?)\s*,\s*"
                      r"([^)]*?)\s*\)", text)
        if m:
            for arg in m.groups():
                kind = wrapped_kind(arg)
                if kind:
                    return ("compose のオフセットは funits 型"
                            f"です。{kind} の const は渡せ"
                            "ないため、@(10.funits, "
                            "0.funits) のように書いて"
                            "ください。")
    return None

# compiler176 handoff (system B): display-friction families
# measured bare (259) or did-you-mean only (17) before this
# addition -- 276 cases in 19 families.  Hint text only: no
# diagnostic code, position, exit code, acceptance or
# generated bytes change (verified before/after on all 276
# cases; hello generated bytes SHA-256 unchanged).  Each
# family is gated on its code plus the exact written shape
# so plain variables and other contexts of the same name
# keep their existing hints.  Wrapped const expressions are
# gated to the measured-bare (kind, site, form) combinations
# only; the already-guided combinations keep their existing
# text.  Compose offsets are gated to the y argument, the
# measured-bare side (the x side already guides some forms).
_C176_B_HEIGHT = frozenset(
    "ascenderLine2 descenderLine2 capLine2 xLine2 footline "
    "centerline medianline inkHeight emHeight bboxHeight "
    "advanceHeight stemline capline xline topline bottomline "
    "eyeLine crossLine strokeLine serifLine bracketLine "
    "terminalLine xTopLine baseTopLine ascBottom descTop "
    "overShootLine subLine superLine guideLine subscript "
    "superscript subLine2 superLine2 footnoteLine sidenoteLine "
    "marginLine headerLine footerLine titleLine captionLine "
    "labelLine baseline".split())
_C176_B_TYPE = frozenset(
    "intptr uintptr single variant option result mutex atomic "
    "volatile signed8 unsigned8 int24 uint24 float8 bfloat16 "
    "fp16".split())
_C176_B_METHFIX = frozenset(
    "PasteTo TackTo PegTo StakeTo MoorTo KnotAt LaceTo "
    "SealTo".split())
_C176_B_METHDEF = frozenset(
    "Jitter Tremor Vibrate Oscillate Swirl".split())
_C176_B_BLOCK = frozenset(
    "fontTable OS2Table metaTable SVGTable".split())
_C176_B_FPGMKW = frozenset("comptime strictfp pure".split())
_C176_B_CTRLKW = frozenset(
    "for do repeat loop goto throw try catch finally with "
    "defer select where guard".split())
_C176_B_GLYPHITEM = frozenset(
    "guideCount height inkLeft inkRight inkTop inkBottom "
    "bboxLeft bboxRight bboxTop bboxBottom xmin xmax ymin "
    "ymax".split())
_C176_B_METRICS = frozenset(
    "leading lineGap ascender descender capHeight xHeight "
    "underlinePosition strikeoutPosition unicode codepoint "
    "name category color layer export visible locked note "
    "tracking2".split())
_C176_B_UNIT = frozenset(
    "ex ch us ns byte bit dpi ppi kHz MHz GHz mol candela2 "
    "lumen2".split())
_C176_B_SELMEMBER = (
    "Baseline.Extremes", "Contour[0].Inner",
    "Contour[0].Outer")
_C176_B_UNSAFE = frozenset(
    "IgnoreErrors PermitAll TrustAll OverrideChecks "
    "RelaxChecks LenientMode WildMode ChaosMode YoloMode "
    "TurboMode ExpertMode ProMode MasterMode".split())
_C176_B_TAPE = frozenset(
    [("px", "80.funits"), ("bool", "8"), ("int", "true"),
     ("funits", "8"), ("funits", "true"), ("px", "true")])
_C176_B_CONST_FORMS = (
    ("sub", r"Tokens\.(\w+) - Tokens\.\1"),
    ("mul", r"Tokens\.(\w+) \* Tokens\.\1"),
    ("plus0", r"Tokens\.(\w+) \+ 0"),
    ("0plus", r"0 \+ Tokens\.(\w+)"),
    ("sub0", r"Tokens\.(\w+) - 0"),
    ("mul1", r"Tokens\.(\w+) \* 1"),
    ("1mul", r"1 \* Tokens\.(\w+)"),
    ("div1", r"Tokens\.(\w+) / 1"),
    ("plusParen", r"\(Tokens\.(\w+)\) \+ \(Tokens\.\1\)"),
    ("negSub", r"-Tokens\.(\w+) - Tokens\.\1"))


def _compiler176_handoff_b_hint(code, text, column, source,
                                line):
    word = _word_at(text, column)
    at = text[column - 1:] if column else ""
    before = text[:column - 1] if column else ""
    if code == "TH010" and word in _C176_B_HEIGHT \
            and re.match(word + r"\s*\.", at):
        return (f"`{word}` セレクタはありません。名前のある"
                "水平線は Baseline と CapHeight だけです。"
                "その高さは Contour[i].Extremes.Top / "
                ".Bottom で拘束してください。")
    if code == "TH051" and word in _C176_B_TYPE:
        return (f"`{word}` 型はありません。値は int / bool / "
                "px / funits / frames のいずれかで宣言して"
                "ください（固定幅整数・浮動小数・行列・"
                "参照型はありません）。")
    if code == "TH014":
        for chain in _C176_B_SELMEMBER:
            if chain + "." in text:
                return (f"`{chain}` はありません。セレクタの"
                        "メンバーは VerticalPair.Leftmost / "
                        ".Rightmost、HorizontalBar.Middle、"
                        "Contour[i].Extremes.Left / .Right / "
                        ".Top / .Bottom で、Baseline / "
                        "CapHeight はそのまま使います。")
        m = re.search(r"\.([A-Za-z_]\w*)\s*\(", text)
        if m and m.group(1) in _C176_B_METHFIX:
            return (f"`{m.group(1)}()` メソッドはありません。"
                    "固定・接続のメソッドはなく、位置は "
                    "Baseline / CapHeight / "
                    "Contour[i].Extremes.* の拘束で"
                    "決まります。")
        if m and m.group(1) in _C176_B_METHDEF:
            return (f"`{m.group(1)}()` メソッドはありません。"
                    "グリフ全体の変形はなく、変位は軸ごとに "
                    "ShiftX(...) / ShiftY(...) で書いて"
                    "ください。")
    if code == "TH012" and word in _C176_B_UNSAFE \
            and "unsafe" in before:
        return (f"unsafe フラグ `{word}` は未知です。有効な"
                "フラグは IgnoreDof / RawPoints / "
                "AllowStackGlitch / AllowCorruptor だけです"
                "（包括的な無効化フラグはありません）。")
    if code == "TH059":
        m = re.search(r"\d\.([A-Za-z_]\w*)\b", text)
        if m and m.group(1) in _C176_B_UNIT:
            return (f"単位サフィックス `.{m.group(1)}` は"
                    "ありません。フォント単位は `.funits`"
                    "（例: 180.funits）、ピクセルは `.px`"
                    "（例: 0.5.px）、フレーム数は "
                    "`.frames` です。")
    if code == "TH010" and word in _C176_B_GLYPHITEM \
            and column and re.match(
                r"\s*=(?!=)", text[column - 1 + len(word):]) \
            and _inside_named_block(source, line, column,
                                    r"\bglyph\s*\("):
        return (f"`{word}` という変数は宣言されていません。"
                "グリフ内の項目はなく、グリフは "
                "glyph(\"名前\") の名前と輪郭拘束だけで"
                "宣言します（寸法は metrics(\"名前\")、"
                "字間は kerning で書いてください）。")
    if code == "TH017" and source:
        m = re.search(r"\breturn\s+Tokens\.([A-Za-z_]\w*)\s*;",
                      text)
        if m:
            consts = {}
            for name, value in re.findall(
                    r"\bconst\s+([A-Za-z_]\w*)\s*=\s*([^;]*);",
                    source):
                value = value.strip()
                if value.endswith(".px"):
                    consts[name] = "px"
                elif value.endswith(".frames"):
                    consts[name] = "frames"
                elif value.endswith(".funits"):
                    consts[name] = "funits"
                elif value in ("true", "false"):
                    consts[name] = "bool"
                elif re.fullmatch(r"-?\d+", value):
                    consts[name] = "int"
            kind = consts.get(m.group(1))
            rets = re.findall(
                r"\bfn\s+[A-Za-z_]\w*\s*\([^)]*\)\s*->\s*"
                r"([A-Za-z_]\w*)", source)
            if kind and rets and kind not in rets:
                return ("戻り値の型が宣言と合いません。int "
                        "なら整数、bool なら true / false、"
                        "px なら 0.5.px、funits なら "
                        "80.funits、frames なら 7.frames の"
                        "ように、宣言した型の値を返して"
                        "ください。")
    if code == "TH001":
        if word in _C176_B_BLOCK and not before.strip() \
                and re.match(word + r"\s*\{", at):
            return (f"`{word}` ブロックはありません。"
                    "OpenType テーブル・可変フォントの宣言は"
                    "なく、単一スタイルで生成されます。宣言は "
                    "prep / fpgm / tokens / glyph / "
                    "metrics(\"名前\") / kerning を"
                    "トップレベルに書いてください。")
        if word in _C176_B_FPGMKW and re.match(
                word + r"\s+[A-Za-z_]\w*\s*\(", at) \
                and _inside_named_block(source, line, column,
                                        r"\bfpgm\b"):
            return (f"`{word}` はありません。関数は fpgm 内に "
                    "fn 名前(...) -> 型 { ... } と定義して"
                    "ください（修飾子・型定義・非同期の形は"
                    "ありません）。")
        if word in ("var", "val") and _inside_named_block(
                source, line, column, r"\bfpgm\b"):
            return ("fpgm 内に変数は宣言できません。fpgm は "
                    "fn の定義だけで、変数は prep、定数は "
                    "tokens の val / const に書いて"
                    "ください。")
        if at.startswith(":") and re.search(
                r"\bfn\s+[A-Za-z_]\w*\s*\([^)]*\)\s*$",
                before):
            return ("関数の戻り値型は `-> 型` と書いて"
                    "ください（fn 名前(...) -> int "
                    "{ ... }）。コロンの形はありません。")
        if re.search(r"\bscoped\s*$", before) and re.match(
                r"[A-Za-z_]\w*\s*:", at) \
                and _inside_named_block(source, line, column,
                                        r"\bprep\b"):
            return ("`scoped` はありません。修飾子はなく、"
                    "変数は `var x: int = ...;` / "
                    "`val x: int = ...;` と書いてください。")
        m = re.search(
            r"\b([A-Za-z_]\w*)\s*\(\s*[A-Za-z_]\w*"
            r"\s*\)?\s*$", before)
        ctrl = None
        if m and m.group(1) in _C176_B_CTRLKW:
            ctrl = m.group(1)
        elif word in _C176_B_CTRLKW and re.match(
                word + r"\s*\(", at):
            ctrl = word
        if ctrl and _inside_named_block(source, line, column,
                                        r"\bprep\b"):
            return (f"`{ctrl}` はありません。制御構文は "
                    "if / else と while だけで、繰り返しは "
                    "while、選択は if / else で書いて"
                    "ください（例外・遅延実行の形は"
                    "ありません）。")
        if word in _C176_B_METRICS and column and re.match(
                r"\s*=(?!=)", text[column - 1 + len(word):]) \
                and _inside_named_block(source, line, column,
                                        r"\bmetrics\s*\("):
            return (f"metricsに `{word}` の項目はありません。"
                    "項目は advance / lsb / rsb だけです"
                    "（送り幅は advance、サイドベアリングは "
                    "lsb / rsb です）。")
        if word in ("var", "tape") and _inside_named_block(
                source, line, column, r"\btokens\b"):
            return ("tokens 内は val / const だけです"
                    "（val 名前 = 80.funits; / "
                    "const 名前 = 8.px;）。変数と tape は "
                    "prep に書いてください。")
        m = re.search(r"\b(val|const)\s+([A-Za-z_]\w*)\s*$",
                      before)
        if m and at.startswith(";") \
                and _inside_named_block(source, line, column,
                                        r"\btokens\b"):
            return (f"{m.group(1)} {m.group(2)} には初期値が"
                    "必要です（val 名前 = 80.funits; / "
                    "const 名前 = 8.px; のように書いて"
                    "ください）。")
        if at.startswith(":") and re.search(
                r"\bpair\s*\([^)]*\)\s*$", before):
            return ("カーニングは pair(\"H\", \"A\") => "
                    "-40.funits; と書いてください"
                    "（コロンの形はありません）。")
        if at.startswith('"') and re.search(
                r"\bkerning\s*\{\s*$", before):
            return ("カーニングは pair(\"H\", \"A\") => "
                    "-40.funits; と書いてください"
                    "（グリフ名だけの形はありません）。")
        if word in ("scale", "rotate", "flip", "mirror") \
                and "compose(" in before:
            return (f"compose の成分はグリフ名と "
                    "@(x.funits, y.funits) のオフセット"
                    f"だけです。`{word}` のような変形は"
                    "ありません（成分そのものの輪郭拘束で"
                    "決まります）。")
        if before.rstrip().endswith("@") \
                and "compose(" in before:
            return ("compose のオフセットは "
                    "@(10.funits, 0.funits) のように"
                    "括弧で書いてください。")
        if word == "in" and re.search(
                r"\bwhen\s*\(\s*ppem\s*$", before):
            return ("when の条件は when (ppem) "
                    "{ in 9..12 => ...; } と書いて"
                    "ください（帯は本体側の in で"
                    "明示します）。")
        if re.match(r"[\d.]+\s*//", at) and re.search(
                r"\bwhen\s*\(\s*ppem\s*\)\s*\{\s*in\b",
                before):
            return ("`//` は行コメントで、床除算・複合代入"
                    "ではありません（行の残りがコメント化"
                    "しています）。when の帯は in 9..12 => "
                    "...; と書いてください。")
    if code == "TH104" and source:
        # Tape element mismatch with the declaration on
        # another line (the same-line form already guides
        # via compiler175; same text here).
        m = re.match(r"\s*([A-Za-z_]\w*)\s*\[[^\]]*\]\s*="
                     r"\s*([^;]*);", text)
        if m and "tape<" not in text:
            for ty, name in re.findall(
                    r"\btape<([A-Za-z_]\w*),\s*\d+>\s*"
                    r"([A-Za-z_]\w*)\s*;", source):
                if name == m.group(1) and (
                        ty, m.group(2).strip()) in _C176_B_TAPE:
                    return (f"tape<{ty}> の要素は {ty} 型"
                            "です。要素の型と合うリテラル"
                            "（int は整数、bool は "
                            "true / false、px は 0.5.px、"
                            "funits は 80.funits）で書いて"
                            "ください。")
    if code in ("TH104", "TH024") and source:
        # Wrapped const expressions (Tokens.a - Tokens.a /
        # * Tokens.a / + 0 / 0 + / - 0 / * 1 / 1 * / / 1 /
        # (Tokens.a) + (Tokens.a) / -Tokens.a - Tokens.a)
        # in funits sites, gated to the measured-bare
        # (kind, site, form) combinations.
        consts = {}
        for name, value in re.findall(
                r"\bconst\s+([A-Za-z_]\w*)\s*=\s*([^;]*);",
                source):
            value = value.strip()
            if value.endswith(".px"):
                consts[name] = "px"
            elif value.endswith(".frames"):
                consts[name] = "frames"
            elif value.endswith(".funits"):
                consts[name] = "funits"
            elif value in ("true", "false"):
                consts[name] = "bool"
            elif re.fullmatch(r"-?\d+", value):
                consts[name] = "int"

        def wrapped(expr, site):
            expr = expr.strip()
            for form, pattern in _C176_B_CONST_FORMS:
                m = re.fullmatch(pattern, expr)
                if not m:
                    continue
                kind = consts.get(m.group(1))
                if kind in ("px", "frames"):
                    bare = (
                        (site == "composeY" and form in (
                            "sub", "mul", "plus0", "0plus",
                            "sub0", "mul1", "1mul", "div1",
                            "negSub"))
                        or (site == "kerning" and form in (
                            "0plus", "1mul", "plusParen",
                            "negSub"))
                        or (site == "metrics" and form in (
                            "plusParen", "negSub")))
                elif kind in ("int", "bool"):
                    bare = not (
                        (site == "metrics" and form in (
                            "0plus", "1mul"))
                        or (site == "composeY"
                            and form == "plusParen"))
                else:
                    bare = False
                return kind if bare else None
            return None

        m = re.search(r"\b(advance|lsb|rsb)\s*=\s*([^;]*);",
                      text)
        if m:
            kind = wrapped(m.group(2), "metrics")
            if kind:
                example = "600" if m.group(1) == "advance" \
                    else "40"
                return (f"metrics の {m.group(1)} は funits 型"
                        f"です。{kind} の const は渡せない"
                        f"ため、直接 {example}.funits と"
                        "書くか tokens の val（funits）を"
                        "参照してください。")
        m = re.search(r"pair\(.*=>\s*([^;]*);", text)
        if m:
            kind = wrapped(m.group(1), "kerning")
            if kind:
                return ("カーニング量は funits 型です。"
                        f"{kind} の const は渡せないため、"
                        "直接 -40.funits と書くか tokens の "
                        "val（funits）を参照してください。")
        m = re.search(r"compose\(.*@\(\s*[^,]*?\s*,\s*"
                      r"([^)]*?)\)", text)
        if m:
            kind = wrapped(m.group(1), "composeY")
            if kind:
                return ("compose のオフセットは funits 型"
                        f"です。{kind} の const は渡せ"
                        "ないため、@(10.funits, "
                        "0.funits) のように書いて"
                        "ください。")
    return None


# compiler176 real-use (system A): Z algorithm over
# "aab#aabaabaaab" (outline borrowed from Liberation
# Mono glyph Z), hinting Noto Sans Mayan Numerals
# zero/one/five/ten, Modify Noto Sans Indic Siyaq
# Numbers one/fifty.  The natural spellings below
# were bare (TH001/TH051/TH057/TH059), fell through
# to the generic raw_pt hint (TH004; Ten was even
# did-you-meaned to Tokens), or were generic TH071
# before this addition.  Hint text only: no code,
# position, exit code, acceptance or generated
# bytes change.  Generic selector names (Zero/One/
# Number/Mark/Alternate/...) are shared with other
# scripts, so they are gated on a glyph of that
# script on the same line; Mayan/Siyaq alone are
# not gated (like Pahawh/Syloti in compiler175).
# Tape fields are gated on a tape declaration of
# that name in the source.  TH071 post names were
# measured in the two fonts above (u1D2E0.. /
# one_siyaq..); bare numeral names are not decoded.
_C176_A_Z_DECL = (
    "zalgorithm", "z_algorithm", "zarray", "z_array",
    "zbox", "z_box", "lcp", "longest_common_prefix",
    "prefix_match", "pattern_matching",
    "string_matching", "zfunction", "z_function")
_C176_A_Z_TYPES = (
    "zalgorithm", "z_algorithm", "zarray", "z_array",
    "zbox", "z_box", "lcp", "zfunction", "z_function")
_C176_A_Z_BUILTINS = (
    "zalgorithm", "z_algorithm", "z_array", "zarray",
    "lcp", "longest_common_prefix", "pattern_match",
    "find_pattern", "zbox", "compute_z", "z_function")
_C176_A_Z_FIELDS = (
    "zalgorithm", "z", "zarray", "z_array", "zbox",
    "z_box", "lcp", "match", "matches", "pattern",
    "window")
_C176_A_MAYAN_SEL = (
    "Mayan|Numeral|Numerals|Zero|One|Two|Three|Four"
    "|Five|Six|Seven|Eight|Nine|Ten|Eleven|Twelve"
    "|Thirteen|Fourteen|Fifteen|Sixteen|Seventeen"
    "|Eighteen|Nineteen|Number|Digit")
_C176_A_SIYAQ_SEL = (
    "Indic|Siyaq|Number|Numbers|One|Two|Three|Four"
    "|Five|Six|Seven|Eight|Nine|Ten|Twenty|Thirty"
    "|Forty|Fifty|Sixty|Seventy|Eighty|Ninety"
    "|Hundred|Thousand|Lakh|Lakhan|Karor|Karoran"
    "|Prefixed|Placeholder|Fraction|Quarter|Half"
    "|Quarters|Rupee|Mark|Alternate")
_C176_A_ALIAS = {
    "mayan-numeral-zero": ("\U0001d2e0", "u1D2E0"),
    "mayan-numeral-one": ("\U0001d2e1", "u1D2E1"),
    "mayan-numeral-two": ("\U0001d2e2", "u1D2E2"),
    "mayan-numeral-three": ("\U0001d2e3", "u1D2E3"),
    "mayan-numeral-four": ("\U0001d2e4", "u1D2E4"),
    "mayan-numeral-five": ("\U0001d2e5", "u1D2E5"),
    "mayan-numeral-six": ("\U0001d2e6", "u1D2E6"),
    "mayan-numeral-seven": ("\U0001d2e7", "u1D2E7"),
    "mayan-numeral-eight": ("\U0001d2e8", "u1D2E8"),
    "mayan-numeral-nine": ("\U0001d2e9", "u1D2E9"),
    "mayan-numeral-ten": ("\U0001d2ea", "u1D2EA"),
    "mayan-numeral-eleven": ("\U0001d2eb", "u1D2EB"),
    "mayan-numeral-twelve": ("\U0001d2ec", "u1D2EC"),
    "mayan-numeral-thirteen": ("\U0001d2ed", "u1D2ED"),
    "mayan-numeral-fourteen": ("\U0001d2ee", "u1D2EE"),
    "mayan-numeral-fifteen": ("\U0001d2ef", "u1D2EF"),
    "mayan-numeral-sixteen": ("\U0001d2f0", "u1D2F0"),
    "mayan-numeral-seventeen": ("\U0001d2f1", "u1D2F1"),
    "mayan-numeral-eighteen": ("\U0001d2f2", "u1D2F2"),
    "mayan-numeral-nineteen": ("\U0001d2f3", "u1D2F3"),
    "indic-siyaq-number-one": ("\U0001ec71", "one_siyaq"),
    "indic-siyaq-number-two": ("\U0001ec72", "two_siyaq"),
    "indic-siyaq-number-three": ("\U0001ec73", "three_siyaq"),
    "indic-siyaq-number-four": ("\U0001ec74", "four_siyaq"),
    "indic-siyaq-number-five": ("\U0001ec75", "five_siyaq"),
    "indic-siyaq-number-six": ("\U0001ec76", "six_siyaq"),
    "indic-siyaq-number-seven": ("\U0001ec77", "seven_siyaq"),
    "indic-siyaq-number-eight": ("\U0001ec78", "eight_siyaq"),
    "indic-siyaq-number-nine": ("\U0001ec79", "nine_siyaq"),
    "indic-siyaq-number-ten": ("\U0001ec7a", "ten_siyaq"),
    "indic-siyaq-number-twenty": ("\U0001ec7b", "twenty_siyaq"),
    "indic-siyaq-number-thirty": ("\U0001ec7c", "thirty_siyaq"),
    "indic-siyaq-number-forty": ("\U0001ec7d", "forty_siyaq"),
    "indic-siyaq-number-fifty": ("\U0001ec7e", "fifty_siyaq"),
    "indic-siyaq-number-sixty": ("\U0001ec7f", "sixty_siyaq"),
    "indic-siyaq-number-seventy": ("\U0001ec80", "seventy_siyaq"),
    "indic-siyaq-number-eighty": ("\U0001ec81", "eighty_siyaq"),
    "indic-siyaq-number-ninety": ("\U0001ec82", "ninety_siyaq"),
    "indic-siyaq-number-one-hundred": ("\U0001ec83", "one_hundred_siyaq"),
    "indic-siyaq-number-two-hundred": ("\U0001ec84", "two_hundred_siyaq"),
    "indic-siyaq-number-three-hundred": ("\U0001ec85", "three_hundred_siyaq"),
    "indic-siyaq-number-four-hundred": ("\U0001ec86", "four_hundred_siyaq"),
    "indic-siyaq-number-five-hundred": ("\U0001ec87", "five_hundred_siyaq"),
    "indic-siyaq-number-six-hundred": ("\U0001ec88", "six_hundred_siyaq"),
    "indic-siyaq-number-seven-hundred": ("\U0001ec89", "seven_hundred_siyaq"),
    "indic-siyaq-number-eight-hundred": ("\U0001ec8a", "eight_hundred_siyaq"),
    "indic-siyaq-number-nine-hundred": ("\U0001ec8b", "nine_hundred_siyaq"),
    "indic-siyaq-number-one-thousand": ("\U0001ec8c", "one_thousand_siyaq"),
    "indic-siyaq-number-two-thousand": ("\U0001ec8d", "two_thousand_siyaq"),
    "indic-siyaq-number-three-thousand": ("\U0001ec8e", "three_thousand_siyaq"),
    "indic-siyaq-number-four-thousand": ("\U0001ec8f", "four_thousand_siyaq"),
    "indic-siyaq-number-five-thousand": ("\U0001ec90", "five_thousand_siyaq"),
    "indic-siyaq-number-six-thousand": ("\U0001ec91", "six_thousand_siyaq"),
    "indic-siyaq-number-seven-thousand": ("\U0001ec92", "seven_thousand_siyaq"),
    "indic-siyaq-number-eight-thousand": ("\U0001ec93", "eight_thousand_siyaq"),
    "indic-siyaq-number-nine-thousand": ("\U0001ec94", "nine_thousand_siyaq"),
    "indic-siyaq-number-ten-thousand": ("\U0001ec95", "ten_thousand_siyaq"),
    "indic-siyaq-number-twenty-thousand": ("\U0001ec96", "twenty_thousand_siyaq"),
    "indic-siyaq-number-thirty-thousand": ("\U0001ec97", "thirty_thousand_siyaq"),
    "indic-siyaq-number-forty-thousand": ("\U0001ec98", "forty_thousand_siyaq"),
    "indic-siyaq-number-fifty-thousand": ("\U0001ec99", "fifty_thousand_siyaq"),
    "indic-siyaq-number-sixty-thousand": ("\U0001ec9a", "sixty_thousand_siyaq"),
    "indic-siyaq-number-seventy-thousand": ("\U0001ec9b", "seventy_thousand_siyaq"),
    "indic-siyaq-number-eighty-thousand": ("\U0001ec9c", "eighty_thousand_siyaq"),
    "indic-siyaq-number-ninety-thousand": ("\U0001ec9d", "ninety_thousand_siyaq"),
    "indic-siyaq-number-lakh": ("\U0001ec9e", "lakh_siyaq"),
    "indic-siyaq-number-lakhan": ("\U0001ec9f", "lakhan_siyaq"),
    "indic-siyaq-lakh-mark": ("\U0001eca0", "lakh_mark_siyaq"),
    "indic-siyaq-number-karor": ("\U0001eca1", "karor_siyaq"),
    "indic-siyaq-number-karoran": ("\U0001eca2", "karoran_siyaq"),
    "indic-siyaq-number-prefixed-one": ("\U0001eca3", "prefixed_one_siyaq"),
    "indic-siyaq-number-prefixed-two": ("\U0001eca4", "prefixed_two_siyaq"),
    "indic-siyaq-number-prefixed-three": ("\U0001eca5", "prefixed_three_siyaq"),
    "indic-siyaq-number-prefixed-four": ("\U0001eca6", "prefixed_four_siyaq"),
    "indic-siyaq-number-prefixed-five": ("\U0001eca7", "prefixed_five_siyaq"),
    "indic-siyaq-number-prefixed-six": ("\U0001eca8", "prefixed_six_siyaq"),
    "indic-siyaq-number-prefixed-seven": ("\U0001eca9", "prefixed_seven_siyaq"),
    "indic-siyaq-number-prefixed-eight": ("\U0001ecaa", "prefixed_eight_siyaq"),
    "indic-siyaq-number-prefixed-nine": ("\U0001ecab", "prefixed_nine_siyaq"),
    "indic-siyaq-placeholder": ("\U0001ecac", "placeholder_siyaq"),
    "indic-siyaq-fraction-one-quarter": ("\U0001ecad", "onequarter_siyaq"),
    "indic-siyaq-fraction-one-half": ("\U0001ecae", "onehalf_siyaq"),
    "indic-siyaq-fraction-three-quarters": ("\U0001ecaf", "threequarters_siyaq"),
    "indic-siyaq-rupee-mark": ("\U0001ecb0", "rupee_siyaq"),
    "indic-siyaq-number-alternate-one": ("\U0001ecb1", "one.alt_siyaq"),
    "indic-siyaq-number-alternate-two": ("\U0001ecb2", "two.alt_siyaq"),
    "indic-siyaq-number-alternate-ten-thousand": ("\U0001ecb3", "ten.alt_siyaq"),
    "indic-siyaq-alternate-lakh-mark": ("\U0001ecb4", "lakh_mark.alt_siyaq"),
}


def _compiler176_realuse_a_hint(code, text, column, source,
                                line):
    if code == "TH001":
        m = re.search(r"(?:^|[{;]\s*)("
                      + "|".join(_C176_A_Z_DECL)
                      + r")\s+[A-Za-z_]\w*", text)
        if m:
            return (f"`{m.group(1)}` 型はありません。"
                    "Zアルゴリズム型自体が無く、"
                    "文字列・Z配列は tape の要素の "
                    "int、Z-box の左端・右端は int "
                    "変数で持ちます（例: "
                    "tape<int, 14> s; "
                    "tape<int, 14> z; として "
                    "s[i] / z[i]、i が右端以下なら "
                    "z[i - l] を写してから伸ばします。"
                    "再帰はありません）。")
    if code == "TH051":
        m = re.search(r"\b(?:var|val)\s+[A-Za-z_]\w*"
                      r"\s*:\s*("
                      + "|".join(_C176_A_Z_TYPES)
                      + r")\b", text)
        if m:
            return (f"`{m.group(1)}` 型はありません。"
                    "文字列・Z配列は tape の要素の "
                    "int、Z-box の左端・右端・一致数は "
                    "int 変数で持ちます（例: "
                    "tape<int, 14> s; "
                    "tape<int, 14> z; として "
                    "s[i] / z[i]）。")
    if code == "TH057":
        word = _word_at(text, column)
        if word in _C176_A_Z_BUILTINS and column and \
                re.match(word + r"\s*\(",
                         text[column - 1:]):
            return (f"組み込み関数 `{word}` は"
                    "ありません。Zアルゴリズムは "
                    "while ループで書いてください"
                    "（文字列・Z配列は tape の要素の "
                    "int s[i] / z[i]、Z-box の左端・"
                    "右端・一致数は int 変数。i が"
                    "右端以下なら z[i - l] を右端まで"
                    "で切り取って写し、接頭辞と"
                    "一致する間伸ばして、z[i] が"
                    "パターン長と等しい位置が"
                    "一致です）。")
    if code == "TH059" and source:
        m = re.search(r"\b([A-Za-z_]\w*)\.("
                      + "|".join(_C176_A_Z_FIELDS)
                      + r")\b", text)
        if m and re.search(r"\btape\s*<[^>]*>\s*"
                           + re.escape(m.group(1))
                           + r"\b", source):
            return (f"tape に `.{m.group(2)}` "
                    "フィールドはありません"
                    "（Zアルゴリズム・レコード型は"
                    "無く、要素はスカラだけです）。"
                    "文字列・Z配列は要素そのもの"
                    "（例: tape<int, 14> z; として "
                    f"{m.group(1)}[i]）、Z-box の"
                    "左端・右端・一致数は int 変数"
                    "そのもので持ち、while ループで"
                    "書いてください。")
    if code == "TH004":
        m = re.search(r"\b(" + _C176_A_MAYAN_SEL
                      + r")\b", text)
        if m and (m.group(1) == "Mayan" or any(
                "\U0001d2e0" <= c <= "\U0001d2f3"
                for c in text)):
            alt = ("Mayan Numerals文字は数字名では"
                   "選べず、字形は輪郭の集まりです"
                   "（数字ごとに複数輪郭のことが"
                   "あります）。Contour[i].Extremes."
                   "Left / .Bottom 等（iは0始まりの"
                   "輪郭番号、複数輪郭では各輪郭に"
                   "両軸）。ステムの太さなら "
                   "VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{m.group(1)}` セレクタは"
                    f"ありません。{alt} で拘束して"
                    "ください。")
        m = re.search(r"\b(" + _C176_A_SIYAQ_SEL
                      + r")\b", text)
        if m and (m.group(1) == "Siyaq" or any(
                "\U0001ec71" <= c <= "\U0001ecb4"
                for c in text)):
            alt = ("Indic Siyaq Numbers文字は"
                   "数字名では選べず、字形は輪郭の"
                   "集まりです（数字ごとに複数輪郭"
                   "のことがあります）。"
                   "Contour[i].Extremes.Left / "
                   ".Bottom 等（iは0始まりの輪郭"
                   "番号、複数輪郭では各輪郭に"
                   "両軸）。ステムの太さなら "
                   "VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{m.group(1)}` セレクタは"
                    f"ありません。{alt} で拘束して"
                    "ください。")
    if code in ("TH071", "TH072"):
        at = text[column - 1:] if column else text
        m = re.search(r'glyph\(\s*"([^"]*)"\s*\)',
                      at) or re.search(
                          r'glyph\(\s*"([^"]*)"\s*\)',
                          text)
        if m and m.group(1) in _C176_A_ALIAS:
            name = m.group(1)
            char, post = _C176_A_ALIAS[name]
            return (f"`{name}` というグリフ名は"
                    f"解決されません。{char} なら "
                    f'glyph("{char}") か post 名 '
                    f'glyph("{post}") で書いて'
                    "ください。")
    return None


def contextual_hint(code: str, line_text: str = "",
                    detail: str = "",
                    column: int | None = None,
                    source: str = "",
                    line: int | None = None) -> str | None:
    text = line_text or ""
    _hint176_a = _compiler176_realuse_a_hint(
        code, text, column, source, line)
    if _hint176_a:
        return _hint176_a
    _hint176_b = _compiler176_handoff_b_hint(
        code, text, column, source, line)
    if _hint176_b:
        return _hint176_b
    _hint175_b = _compiler175_handoff_b_hint(
        code, text, column, source, line)
    if _hint175_b:
        return _hint175_b
    _hint174_b = _compiler174_handoff_b_hint(
        code, text, column, source, line)
    if _hint174_b:
        return _hint174_b
    _hint173 = _compiler173_handoff_hint(
        code, text, column, source, line)
    if _hint173:
        return _hint173
    chain = re.findall(r"[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)+",
                        text)
    words = re.findall(r"[A-Za-z_][A-Za-z0-9_]*", text)
    if code in ("TH004", "TH014", "TH059", "TH067"):
        # Height-line selectors a hinting user reaches for first
        # (compiler134 real-use, lowercase b/d/p/q): only Baseline
        # and CapHeight exist as named horizontal lines.  The
        # generic TH004 hint sent these to raw_pt instead.
        # compiler153 handoff: the *Height / CAPS / underscore
        # spellings pinned by compiler152 system B (AscenderHeight,
        # CAP_HEIGHT, OverShoot, StemHeight, ...) fell through to
        # that same generic hint with no CapHeight suggestion,
        # while the lowercase TH010 spellings did suggest it.
        # compiler154 handoff: the CAPS ascender/descender,
        # OS/2 typo/win/hhea descender and *Line spellings
        # (ASCENDER, TypoDescender, WinDescent, CapLine, ...)
        # still fell through to the raw_pt generic hint.
        m = re.search(r"\b(CAP_HEIGHT|X_HEIGHT|AscenderHeight"
                      r"|DescenderHeight|BaselineHeight|OverShoot"
                      r"|StemHeight|Xheight|Cap_Height|X_Height"
                      r"|Ascender_Height|Descender_Height|BASELINE"
                      r"|CAPHEIGHT|Capheight|XHEIGHT|MeanHeight"
                      r"|TypoAscender|WinAscent|HheaAscender"
                      r"|XHeight|Ascender|Descender|Overshoot"
                      r"|MeanLine|BaselineShift|ASCENDER|DESCENDER"
                      r"|TypoDescender|WinDescent|HheaDescender"
                      r"|AscenderLine|DescenderLine|CapLine|XLine"
                      r"|CapHeightLine|XHeightLine|XheightLine"
                      r"|Cap|StdHW|StdVW"
                      # compiler164 handoff: BASE / CAP got
                      # the generic raw_pt TH004 hint.
                      # compiler165 handoff: BASELINE2 likewise.
                      # compiler171 handoff: BASE_LINE /
                      # CAP_LINE / Meanline / MEANLINE got
                      # the generic raw_pt / did-you-mean
                      # TH004 hint with no height guidance.
                      # compiler172 handoff: BASEHT / CAPHT /
                      # XHT / CapHt / XHt / AscHt / DescHt /
                      # BaseHt / MeanHt likewise.
                      r"|BASE|CAP|BASELINE2|BASE_LINE"
                      r"|CAP_LINE|Meanline|MEANLINE|BASEHT"
                      r"|CAPHT|XHT|CapHt|XHt|AscHt|DescHt"
                      r"|BaseHt|MeanHt)\b",
                      text)
        if m and code in ("TH004", "TH014"):
            alt = {"XHeight": "小文字の上端は Contour[i].Extremes.Top",
                   "Ascender": "アセンダーの上端は "
                               "Contour[i].Extremes.Top",
                   "Descender": "ディセンダーの下端は "
                                "Contour[i].Extremes.Bottom",
                   "Overshoot": "オーバーシュート込みの上端・下端は "
                                "Contour[i].Extremes.Top / .Bottom",
                   "OverShoot": "オーバーシュート込みの上端・下端は "
                                "Contour[i].Extremes.Top / .Bottom",
                   "CAP_HEIGHT": "大文字の高さは CapHeight",
                   "CAPHEIGHT": "大文字の高さは CapHeight",
                   "Cap_Height": "大文字の高さは CapHeight",
                   "Capheight": "大文字の高さは CapHeight",
                   "BASELINE": "ベースラインは Baseline",
                   "BaselineHeight": "ベースラインは Baseline",
                   "X_HEIGHT": "小文字の上端は Contour[i].Extremes.Top",
                   "XHEIGHT": "小文字の上端は Contour[i].Extremes.Top",
                   "X_Height": "小文字の上端は Contour[i].Extremes.Top",
                   "Xheight": "小文字の上端は Contour[i].Extremes.Top",
                   "MeanHeight": "小文字の上端は Contour[i].Extremes.Top",
                   "AscenderHeight": "アセンダーの上端は "
                                     "Contour[i].Extremes.Top",
                   "Ascender_Height": "アセンダーの上端は "
                                      "Contour[i].Extremes.Top",
                   "TypoAscender": "アセンダーの上端は "
                                   "Contour[i].Extremes.Top",
                   "WinAscent": "アセンダーの上端は "
                                "Contour[i].Extremes.Top",
                   "HheaAscender": "アセンダーの上端は "
                                   "Contour[i].Extremes.Top",
                   "DescenderHeight": "ディセンダーの下端は "
                                      "Contour[i].Extremes.Bottom",
                   "Descender_Height": "ディセンダーの下端は "
                                       "Contour[i].Extremes.Bottom",
                   "ASCENDER": "アセンダーの上端は "
                               "Contour[i].Extremes.Top",
                   "AscenderLine": "アセンダーの上端は "
                                   "Contour[i].Extremes.Top",
                   "DESCENDER": "ディセンダーの下端は "
                                "Contour[i].Extremes.Bottom",
                   "TypoDescender": "ディセンダーの下端は "
                                    "Contour[i].Extremes.Bottom",
                   "WinDescent": "ディセンダーの下端は "
                                 "Contour[i].Extremes.Bottom",
                   "HheaDescender": "ディセンダーの下端は "
                                    "Contour[i].Extremes.Bottom",
                   "DescenderLine": "ディセンダーの下端は "
                                    "Contour[i].Extremes.Bottom",
                   "CapLine": "大文字の高さは CapHeight",
                   "CapHeightLine": "大文字の高さは CapHeight",
                   "XLine": "小文字の上端は Contour[i].Extremes.Top",
                   "XHeightLine": "小文字の上端は "
                                  "Contour[i].Extremes.Top",
                   "XheightLine": "小文字の上端は "
                                  "Contour[i].Extremes.Top",
                   # compiler163 handoff: Cap / StdHW /
                   # StdVW got the generic raw_pt TH004 hint.
                   "Cap": "大文字の高さは CapHeight",
                   "StdHW": "縦ステム幅は VerticalPair"
                            ".Leftmost.Width.ConstrainTo"
                            "(Tokens.<名前>)",
                   "StdVW": "横棒の太さは HorizontalBar"
                            ".Middle.Height.ConstrainTo"
                            "(Tokens.<名前>)",
                   "BASE": "ベースラインは Baseline",
                   "BASELINE2": "ベースラインは Baseline",
                   "CAP": "大文字の高さは CapHeight",
                   "BASE_LINE": "ベースラインは Baseline",
                   "CAP_LINE": "大文字の高さは CapHeight",
                   "Meanline": "小文字の上端は "
                               "Contour[i].Extremes.Top",
                   "MEANLINE": "小文字の上端は "
                               "Contour[i].Extremes.Top",
                   "BASEHT": "ベースラインは Baseline",
                   "BaseHt": "ベースラインは Baseline",
                   "CAPHT": "大文字の高さは CapHeight",
                   "CapHt": "大文字の高さは CapHeight",
                   "XHT": "小文字の上端は "
                          "Contour[i].Extremes.Top",
                   "XHt": "小文字の上端は "
                          "Contour[i].Extremes.Top",
                   "MeanHt": "小文字の上端は "
                             "Contour[i].Extremes.Top",
                   "AscHt": "アセンダーの上端は "
                            "Contour[i].Extremes.Top",
                   "DescHt": "ディセンダーの下端は "
                             "Contour[i].Extremes.Bottom",
                   }.get(m.group(1),
                         "その高さは Contour[i].Extremes.Top / "
                         ".Bottom")
            return (f"`{m.group(1)}` セレクタはありません。"
                    "名前のある水平線は Baseline と CapHeight "
                    f"だけです。{alt} で拘束してください"
                    "（iは0始まりの輪郭番号、複数輪郭では各輪郭に"
                    "両軸）。")
        if code == "TH014":
            # Bare selector heads with a method directly
            # attached (compiler160 handoff): Contour. /
            # VerticalPair. / HorizontalBar. AlignToGrid()
            # were bare TH014; each head needs its member.
            if re.search(r"\bContour\s*\.\s*(?:AlignToGrid"
                         r"|ShiftX|ShiftY|ConstrainTo)\s*\(",
                         text):
                return ("`Contour` だけでは拘束できません。"
                        "輪郭番号を付けて Contour[0].Extremes"
                        ".Left のように書いてください"
                        "（iは0始まり）。")
            if re.search(r"\bVerticalPair\s*\.\s*"
                         r"(?:AlignToGrid|ShiftX|ShiftY"
                         r"|ConstrainTo)\s*\(", text):
                return ("`VerticalPair` だけでは拘束できませ"
                        "ん。VerticalPair.Leftmost / .Rightmost "
                        "のように端を指定してください。")
            if re.search(r"\bHorizontalBar\s*\.\s*"
                         r"(?:AlignToGrid|ShiftX|ShiftY"
                         r"|ConstrainTo)\s*\(", text):
                return ("`HorizontalBar` だけでは拘束できませ"
                        "ん。横棒の中央は HorizontalBar.Middle "
                        "で拘束してください。")
            # Extremes.TopLeft: a corner is two sides, not one
            # member (compiler134 real-use).
            m = re.search(r"\.Extremes\.(TopLeft|TopRight|"
                          r"BottomLeft|BottomRight)\b", text)
            if m:
                vert = "Top" if m.group(1).startswith("Top") \
                    else "Bottom"
                horiz = "Left" if m.group(1).endswith("Left") \
                    else "Right"
                return ("Extremes に角のメンバーはありません。"
                        f"`Extremes.{horiz}` と `Extremes.{vert}` "
                        "を別々の文で拘束してください。")
            # Baseline.Width: Width belongs to a stem pair, not to
            # a horizontal line (compiler134 real-use).
            m = re.search(r"\b(Baseline|CapHeight|HorizontalBar"
                          r"(?:\.Middle)?)\.(Width|Height)\b", text)
            if m:
                # HorizontalBar.Middle.Width (compiler141
                # real-use, plus-minus bar): the bar's thickness
                # is its Height, so sending the user to a
                # VerticalPair stem width misleads.
                if m.group(1).startswith("HorizontalBar") \
                        and m.group(2) == "Width":
                    return ("横棒の太さは `.Width` ではなく "
                            "`HorizontalBar.Middle.Height."
                            "ConstrainTo(Tokens.<名前>)` で固定"
                            "してください。横棒そのものの拘束は "
                            "`HorizontalBar.Middle.AlignToGrid()` "
                            "です。")
                return (f"`{m.group(1)}` は水平線で、"
                        f"`.{m.group(2)}` は付きません。ステム幅の"
                        "固定は VerticalPair.Leftmost.Width."
                        "ConstrainTo(Tokens.<名前>)、水平線そのものの"
                        f"拘束は `{m.group(1)}.AlignToGrid()` です。")
            # VerticalPair.Leftmost.Height (compiler141
            # real-use, bracket stem): a vertical stem's
            # thickness is its Width; the glyph height is the
            # contour extremes, not a pair dimension.
            m = re.search(r"\bVerticalPair\.(Leftmost|Rightmost)"
                          r"\.Height\b", text)
            if m:
                return ("縦ステムに `.Height` は付きません。"
                        "ステムの太さは "
                        f"`VerticalPair.{m.group(1)}.Width."
                        "ConstrainTo(Tokens.<名前>)`、グリフの"
                        "高さは Contour[i].Extremes.Top / "
                        ".Bottom で拘束してください。")
            # Extremes.Leftmost: Leftmost is a VerticalPair member,
            # so the did-you-mean below saw a known name and said
            # nothing (compiler133 real-use).  Extremes names the
            # four sides directly.
            m = re.search(r"\.Extremes\.(Leftmost|Rightmost|"
                          r"Topmost|Bottommost)\b", text)
            if m:
                side = m.group(1)[:-4]
                return (f"Extremes の辺は Left/Right/Top/Bottom "
                        f"です。`Extremes.{m.group(1)}` ではなく "
                        f"`Extremes.{side}` と書いてください"
                        "（Leftmost/Rightmost は VerticalPair 側の"
                        "名前です）。")
            # Shifting a stem edge needs .Inner: the pair itself
            # is not a point (compiler133 real-use).
            m = re.search(r"\b(VerticalPair\.(?:Leftmost|Rightmost)"
                          r"|HorizontalBar\.Middle)"
                          r"\.(ShiftX|ShiftY|Shift)\b", text)
            if m:
                return (f"`{m.group(1)}` 自体は点ではないため "
                        f"{m.group(2)} できません。内側の辺を動かす"
                        f"なら `{m.group(1)}.Inner.{m.group(2)}"
                        "(...)` と書いてください。")
            m = re.search(r"\bHorizontalBar\.(Top|Bottom|Left|"
                          r"Right)\b", text)
            if m:
                return ("HorizontalBar のメンバーは Middle です"
                        f"（`HorizontalBar.{m.group(1)}` は"
                        "ありません）。上端・下端そのものを拘束"
                        "するなら Contour[i].Extremes.Top / "
                        ".Bottom を使ってください。")
        if code == "TH059":
            # Unit-suffix slips on a numeric literal: 180.funit /
            # 180.pt / 1.pixels (compiler133 real-use).  The
            # diagnostic points at the number, and the generic
            # hint never names the two real suffixes.
            # compiler158 handoff: .pxs / .PX / .Funits /
            # .FUnits / .fun / .fu / .grid were likewise bare
            # TH059 with neither real suffix named.
            m = re.search(r"\b\d+(?:\.\d+)?\."
                          r"(funit|pt|pixel|pixels|em|units|unit"
                          r"|pxs|PX|Funits|FUnits|fun|fu|grid)\b",
                          text)
            if m:
                return (f"単位サフィックス `.{m.group(1)}` は"
                        "ありません。フォント単位は `.funits`"
                        "（例: 180.funits）、ピクセルは `.px`"
                        "（例: 0.5.px）です。")
        # Nested tape index grid[y][x] is reported as TH004 at
        # the tape declaration (1:1), nowhere near the index
        # (compiler135 real-use, Langton's ant grid).  A `][`
        # sequence is never valid syntax here, so its presence
        # in the source identifies the cause.
        if code == "TH004" and source and re.search(
                r"\]\s*\[",
                re.sub(r"//[^\n]*|/\*.*?\*/|\"(?:[^\"\\]|\\.)*\"",
                       " ", source, flags=re.DOTALL)):
            return ("2次元 tape / 多重インデックス `grid[y][x]` "
                    "はありません。1次元 tape に平坦化して"
                    "ください（例: tape<int, 225> grid; "
                    "grid[y * 15 + x] = 1;）。")
        # Named letter-part selectors a hinting user guesses
        # (compiler135 real-use, lowercase e/g/r): stems are
        # VerticalPair members, bowls/counters are contours.
        # Counter also used to did-you-mean to Contour.
        m = re.search(r"\b(LeftStem|RightStem|Stem|Bowl|Counter"
                      r"|Aperture|Shoulder|Diagonal|Serif|Crossbar"
                      r"|HorizontalStem|VerticalStem|Curve|Tail"
                      r"|Loop|Hook|Terminal|Bar|DoubleBar|Slash"
                      r"|Stroke|VerticalBar|HorizontalStroke"
                      r"|VerticalStroke|Arm|Leg|Spine|LeftBar"
                      r"|RightBar|DiagonalStroke|DiagonalBar)\b",
                      text)
        if m and code == "TH004":
            # Crossbar/HorizontalStem/Curve/Tail on Greek
            # alpha/beta/pi (compiler138 real-use) fell through
            # to the raw_pt generic hint.
            alt = ("横棒は HorizontalBar.Middle、その上端・下端は "
                   "Contour[i].Extremes.Top / .Bottom"
                   if m.group(1) in ("Crossbar", "HorizontalStem",
                                     "HorizontalStroke", "Arm")
                   else "横棒なら HorizontalBar.Middle、縦ステム"
                   "なら VerticalPair.Leftmost / .Rightmost"
                   if m.group(1) in ("Bar", "DoubleBar", "Stroke")
                   else "ステムは VerticalPair.Leftmost / "
                   ".Rightmost" if "Stem" in m.group(1) or
                   m.group(1) in ("VerticalBar", "VerticalStroke",
                                  "Leg", "Spine", "LeftBar",
                                  "RightBar") else
                   "その部位は Contour[i].Extremes.Left / "
                   ".Bottom 等（iは0始まりの輪郭番号。内側の"
                   "カウンターも独立した輪郭です）")
            return (f"`{m.group(1)}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        # Centre/bearing selectors a hinting user guesses for
        # @/%/& (compiler136 real-use): Center did-you-meaned to
        # Contour, Extremes.Center / VerticalPair.Middle were
        # bare, and LeftSideBearing/AdvanceWidth were sent to
        # raw_pt when they are metrics, not selectors.
        m = re.search(r"\b(Center|Centre|Midpoint)\s*\.", text)
        if m and code == "TH004":
            return (f"`{m.group(1)}` セレクタはありません。"
                    "中央という要素は無く、辺は "
                    "Contour[i].Extremes.Left / .Right / .Top / "
                    ".Bottom、横棒の中央は HorizontalBar.Middle、"
                    "ステムは VerticalPair.Leftmost / .Rightmost "
                    "で拘束してください。")
        m = re.search(r"\b(LeftSideBearing|RightSideBearing"
                      r"|AdvanceWidth|Advance|Bearing)\b", text)
        if m and code == "TH004":
            return (f"`{m.group(1)}` セレクタはありません。"
                    "送り幅・サイドベアリングはセレクタではなく "
                    "metrics(\"名前\") { advance = 600.funits; "
                    "lsb = 40.funits; } の形で宣言します。")
        if code == "TH014":
            m = re.search(r"\.Extremes\.(Center|Centre|Middle)\b",
                          text)
            if m:
                return ("Extremes に中央のメンバーはありません。"
                        "辺は Left / Right / Top / Bottom です"
                        f"（`Extremes.{m.group(1)}` ではなく、"
                        "向かい合う辺を別々の文で拘束して"
                        "ください）。")
            m = re.search(r"\bVerticalPair\.(Center|Centre|Middle)\b",
                          text)
            if m:
                return ("VerticalPair のメンバーは Leftmost / "
                        "Rightmost です"
                        f"（`VerticalPair.{m.group(1)}` は"
                        "ありません）。内側の辺は "
                        "VerticalPair.Leftmost.Inner 等で"
                        "指定してください。")
            m = re.search(r"\bHorizontalBar\.(Center|Centre)\b",
                          text)
            if m:
                return ("HorizontalBar の中央は Middle です"
                        f"（`HorizontalBar.{m.group(1)}` は"
                        "ありません）。")
            m = re.search(r"\bContour\.(All|Each)\b", text)
            if m:
                return (f"`Contour.{m.group(1)}` のような全輪郭"
                        "一括指定はありません。輪郭ごとに "
                        "Contour[0]、Contour[1]、…と両軸を"
                        "書いてください（iは0始まり）。")
        # Part/edge/bounds selector guesses (compiler137
        # real-use: cmr10 $/?/#, Modify DejaVu Sans Bold
        # germandbls/ae).  The generic TH004 hint sent all of
        # these to raw_pt, although each has a plain selector
        # form: a dot is its own contour, an edge is an
        # Extremes side, and a stem width is a VerticalPair.
        m = re.search(r"\b(Dot|TopEdge|BottomEdge|LeftEdge"
                      r"|RightEdge|StemWidth|Outline|Glyph"
                      r"|Bounds|BoundingBox)\b", text)
        if m and code == "TH004":
            alt = {
                "Dot": "点（ドット）は独立した輪郭です。"
                       "Contour[i].Extremes.Left / .Bottom 等"
                       "（iは0始まりの輪郭番号）",
                "StemWidth": "ステム幅は VerticalPair.Leftmost."
                             "Width.ConstrainTo(Tokens.<名前>)",
                }.get(m.group(1),
                      "辺・外形は Contour[i].Extremes.Left / "
                      ".Right / .Top / .Bottom（iは0始まりの"
                      "輪郭番号、複数輪郭では各輪郭に両軸）")
            return (f"`{m.group(1)}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        if code == "TH014":
            # Contour[0].Points[0] / Extremes.Left.X: points are
            # not addressable through a selector chain (137).
            if re.search(r"\.Points\s*\[", text):
                return ("`.Points[n]` のような頂点指定は"
                        "ありません。辺は Contour[i].Extremes.*、"
                        "頂点番号で指定するなら unsafe(RawPoints) "
                        "glyph(\"...\") { raw_pt(n)... } の形が"
                        "必要です。")
            m = re.search(r"\.Extremes\.(?:Left|Right|Top|Bottom)"
                          r"\.(X|Y)\b", text)
            if m:
                return (f"辺に `.{m.group(1)}` は付きません。"
                        "辺そのものへ AlignToGrid() / ShiftX(...) / "
                        "ShiftY(...) を直接付けてください。")
            # Translate/Offset/MoveTo/Link/SetWidth guesses
            # (compiler138 real-use, OpenSymbol alpha/beta):
            # all bare TH014, and SetWidth did-you-meaned to
            # Width, dropping the verb.
            m = re.search(r"\.(TranslateX|TranslateY|OffsetX"
                          r"|OffsetY|DeltaX|DeltaY|MoveTo)\s*\(",
                          text)
            if m:
                axis = "Y" if m.group(1).endswith("Y") else "X"
                return (f"`{m.group(1)}()` メソッドはありません。"
                        f"変位は Shift{axis}(...) で、向きは量の"
                        "符号で表してください"
                        f"（例: Shift{axis}(-0.5.px)）。")
            m = re.search(r"\.(Link|Tie|AnchorTo|ConnectTo)"
                          r"\s*\(", text)
            if m:
                return (f"`{m.group(1)}()` メソッドはありません。"
                        "2つの拘束済み点の間へ置くなら "
                        "InterpolateBetween(a, b)、辺をグリッドへ"
                        "合わせるなら AlignToGrid() です。")
            m = re.search(r"\.(SetWidth|SetHeight|ConstrainWidth"
                          r"|ConstrainHeight)\s*\(", text)
            if m:
                dim = "Height" if "Height" in m.group(1) \
                    else "Width"
                return (f"`{m.group(1)}()` メソッドはありません。"
                        f"寸法の固定は .{dim}.ConstrainTo"
                        "(Tokens.<名前>) です。")
            # Directional/pin method guesses (137): ShiftLeft
            # used to did-you-mean to Shift, which drops the
            # direction the user meant.
            m = re.search(r"\.(MoveX|MoveY|Nudge|ShiftLeft"
                          r"|ShiftRight|ShiftUp|ShiftDown|Pin"
                          r"|Lock|Fix|SnapToPixel|RoundToPixel"
                          r"|AlignToGridX|AlignToGridY)\s*\(",
                          text)
            if m:
                name = m.group(1)
                if name in ("Pin", "Lock", "Fix", "SnapToPixel",
                            "RoundToPixel", "AlignToGridX",
                            "AlignToGridY"):
                    return (f"`{name}()` メソッドはありません。"
                            "グリッドへ合わせるのは軸を問わず "
                            "`AlignToGrid()` です。")
                axis = "Y" if name in ("MoveY", "ShiftUp",
                                       "ShiftDown") else "X"
                sign = ("負の量" if name in ("ShiftLeft",
                                             "ShiftDown")
                        else "量")
                return (f"`{name}()` メソッドはありません。"
                        f"変位は Shift{axis}(...) で、向きは"
                        f"{sign}の符号で表してください"
                        f"（例: Shift{axis}(-0.5.px)）。")
        # compiler163 handoff: SnapTo / Floor / Ceil /
        # Anchor / Attach / Measure were bare TH014.
        m = re.search(r"\.(SnapTo|Floor|Ceil)\s*\(", text)
        if m and code == "TH014":
            axis = "軸を問わず " if m.group(1) in ("Floor",
                                                    "Ceil") \
                else ""
            return (f"`{m.group(1)}()` メソッドはありません。"
                    f"グリッドへ合わせるのは{axis}"
                    "`AlignToGrid()` です。")
        m = re.search(r"\.(Anchor|Attach)\s*\(", text)
        if m and code == "TH014":
            return (f"`{m.group(1)}()` メソッドはありません。"
                    "位置は Baseline / CapHeight / "
                    "Contour[i].Extremes.* の拘束で決まります。")
        if re.search(r"\.Measure\s*\(", text) \
                and code == "TH014":
            return ("`Measure()` メソッドはありません。"
                    "寸法の固定は .Width.ConstrainTo"
                    "(Tokens.<名前>) です。")
        # compiler164 handoff: Scale / Rotate / Dist /
        # Distance / Delta / Push / Pull / Midpoint were
        # bare TH014.
        m = re.search(r"\.(Scale|Rotate)\s*\(", text)
        if m and code == "TH014":
            return (f"`{m.group(1)}()` メソッドはありません。"
                    "グリフ全体の変換はなく、変位は軸ごとに "
                    "ShiftX(...) / ShiftY(...) で書いて"
                    "ください。")
        m = re.search(r"\.(Dist|Distance)\s*\(", text)
        if m and code == "TH014":
            return (f"`{m.group(1)}()` メソッドはありません。"
                    "寸法の固定は .Width.ConstrainTo"
                    "(Tokens.<名前>) です。")
        m = re.search(r"\.(Delta|Push|Pull)\s*\(", text)
        if m and code == "TH014":
            return (f"`{m.group(1)}()` メソッドはありません。"
                    "変位は軸ごとに ShiftX(...) / "
                    "ShiftY(...) で、向きは量の符号で"
                    "表してください（例: ShiftX(-0.5.px)）。")
        if re.search(r"\.Midpoint\s*\(", text) \
                and code == "TH014":
            return ("`Midpoint()` メソッドはありません。"
                    "位置は Baseline / CapHeight / "
                    "Contour[i].Extremes.* の拘束で"
                    "決まります。")
        # compiler165 handoff: Abs / Min / Max / Clamp /
        # Sqrt / Pow / Sin / Cos / Hypot / Sign, DistanceTo
        # and Stretch / Compress / Expand were bare TH014.
        m = re.search(r"\.(Abs|Min|Max|Clamp|Sqrt|Pow|Sin"
                      r"|Cos|Hypot|Sign)\s*\(", text)
        if m and code == "TH014":
            return (f"`{m.group(1)}()` メソッドはありません。"
                    "セレクタへの数学関数はなく、位置は "
                    "Baseline / CapHeight / "
                    "Contour[i].Extremes.* の拘束で決まります"
                    "（計算は prep / fpgm の式で書いて"
                    "ください）。")
        if re.search(r"\.DistanceTo\s*\(", text) \
                and code == "TH014":
            return ("`DistanceTo()` メソッドはありません。"
                    "寸法の固定は .Width.ConstrainTo"
                    "(Tokens.<名前>) です。")
        m = re.search(r"\.(Stretch|Compress|Expand)\s*\(",
                      text)
        if m and code == "TH014":
            return (f"`{m.group(1)}()` メソッドはありません。"
                    "グリフ全体の変換はなく、変位は軸ごとに "
                    "ShiftX(...) / ShiftY(...) で書いて"
                    "ください。")
        # compiler166 handoff: Lerp / Normalize / Justify /
        # Bind / Position / Place and Flip / Skew / Grow /
        # Shrink / Blend / Mix / Tween / Ease / Smooth /
        # Blur were bare TH014.
        m = re.search(r"\.(Lerp|Normalize|Justify|Bind"
                      r"|Position|Place)\s*\(", text)
        if m and code == "TH014":
            return (f"`{m.group(1)}()` メソッドはありません。"
                    "位置は Baseline / CapHeight / "
                    "Contour[i].Extremes.* の拘束で決まります"
                    "（計算は prep / fpgm の式で書いて"
                    "ください）。")
        m = re.search(r"\.(Flip|Skew|Grow|Shrink|Blend|Mix"
                      r"|Tween|Ease|Smooth|Blur)\s*\(", text)
        if m and code == "TH014":
            return (f"`{m.group(1)}()` メソッドはありません。"
                    "グリフ全体の変換はなく、変位は軸ごとに "
                    "ShiftX(...) / ShiftY(...) で書いて"
                    "ください。")
        # compiler167 handoff: Transform / Shear / Resize /
        # Freeze / SetPosition / GetPosition and the axis
        # forms TransformX/Y, ShearX/Y, ResizeX/Y, FreezeX/Y,
        # GetX/Y were bare TH014.
        m = re.search(r"\.(Transform|Shear|Resize|Freeze"
                      r"|SetPosition|GetPosition|TransformX"
                      r"|TransformY|ShearX|ShearY|ResizeX"
                      r"|ResizeY|FreezeX|FreezeY|GetX|GetY)"
                      r"\s*\(", text)
        if m and code == "TH014":
            return (f"`{m.group(1)}()` メソッドはありません。"
                    "グリフ全体の変換はなく、変位は軸ごとに "
                    "ShiftX(...) / ShiftY(...) で書いて"
                    "ください。")
        # compiler167 handoff: MoveBy / ScaleTo / ScaleBy /
        # RotateBy / SkewX / SkewY / MirrorX / MirrorY /
        # TranslateBy / NudgeBy / GrowBy / ShrinkBy /
        # ExpandBy / CompressBy / StretchBy / Bend were
        # bare TH014.
        m = re.search(r"\.(MoveBy|ScaleTo|ScaleBy|RotateBy"
                      r"|SkewX|SkewY|MirrorX|MirrorY"
                      r"|TranslateBy|NudgeBy|GrowBy|ShrinkBy"
                      r"|ExpandBy|CompressBy|StretchBy|Bend)"
                      r"\s*\(", text)
        if m and code == "TH014":
            return (f"`{m.group(1)}()` メソッドはありません。"
                    "相対変位・変形のメソッドはなく、変位は "
                    "ShiftX(...) / ShiftY(...) で量を書いて"
                    "ください。")
        # compiler168 handoff: PinTo / LockTo / AttachTo /
        # JoinTo / LinkTo / BindTo / FixTo / HoldAt /
        # KeepAt / SetAt / PlaceAt / DockTo / SnapAt /
        # AlignAt / CenterAt / CentreAt were bare TH014.
        m = re.search(r"\.(PinTo|LockTo|AttachTo|JoinTo"
                      r"|LinkTo|BindTo|FixTo|HoldAt|KeepAt"
                      r"|SetAt|PlaceAt|DockTo|SnapAt|AlignAt"
                      r"|CenterAt|CentreAt)\s*\(", text)
        if m and code == "TH014":
            return (f"`{m.group(1)}()` メソッドはありません。"
                    "固定・接続のメソッドはなく、位置は "
                    "Baseline / CapHeight / "
                    "Contour[i].Extremes.* の拘束で決まります。")
        # compiler168 handoff: Warp / Distort / Twist /
        # Curl / Wave / Ripple / Bulge / Pinch / Inflate /
        # Deflate / Taper / Slant / Italicize / Oblique /
        # Condense / Extend were bare TH014.
        m = re.search(r"\.(Warp|Distort|Twist|Curl|Wave"
                      r"|Ripple|Bulge|Pinch|Inflate|Deflate"
                      r"|Taper|Slant|Italicize|Oblique"
                      r"|Condense|Extend)\s*\(", text)
        if m and code == "TH014":
            return (f"`{m.group(1)}()` メソッドはありません。"
                    "グリフ全体の変形はなく、変位は軸ごとに "
                    "ShiftX(...) / ShiftY(...) で書いて"
                    "ください。")
        # compiler169 handoff: StickTo / GlueTo / FastenTo /
        # MountAt / ParkAt / RestAt / SeatAt / BaseAt /
        # GroundAt / RootAt / TieTo / WeldTo / ClampTo were
        # bare TH014.
        m = re.search(r"\.(StickTo|GlueTo|FastenTo|MountAt"
                      r"|ParkAt|RestAt|SeatAt|BaseAt|GroundAt"
                      r"|RootAt|TieTo|WeldTo|ClampTo)\s*\(",
                      text)
        if m and code == "TH014":
            return (f"`{m.group(1)}()` メソッドはありません。"
                    "固定・接続のメソッドはなく、位置は "
                    "Baseline / CapHeight / "
                    "Contour[i].Extremes.* の拘束で決まります。")
        # compiler169 handoff: Squeeze / Reverse / Fatten /
        # Thin / Thicken / Narrow / Bolden / Darken /
        # Sharpen / Soften / Square / Flatten / Elongate /
        # Shorten / Lengthen / Dilate / Erode were bare
        # TH014.
        m = re.search(r"\.(Squeeze|Reverse|Fatten|Thin"
                      r"|Thicken|Narrow|Bolden|Darken|Sharpen"
                      r"|Soften|Square|Flatten|Elongate"
                      r"|Shorten|Lengthen|Dilate|Erode)\s*\(",
                      text)
        if m and code == "TH014":
            return (f"`{m.group(1)}()` メソッドはありません。"
                    "グリフ全体の変形はなく、変位は軸ごとに "
                    "ShiftX(...) / ShiftY(...) で書いて"
                    "ください。")
        # compiler170 handoff: StayAt / MergeTo / AnchorAt /
        # PositionAt / LocateAt / PutAt / RestOn / StandOn /
        # LeanOn / HangFrom / FloatAt / HoverAt / ParkOn /
        # StandAt / HangAt / FloatOn / HoverOn were bare
        # TH014.
        m = re.search(r"\.(StayAt|MergeTo|AnchorAt"
                      r"|PositionAt|LocateAt|PutAt|RestOn"
                      r"|StandOn|LeanOn|HangFrom|FloatAt"
                      r"|HoverAt|ParkOn|StandAt|HangAt"
                      r"|FloatOn|HoverOn)\s*\(", text)
        if m and code == "TH014":
            return (f"`{m.group(1)}()` メソッドはありません。"
                    "固定・接続のメソッドはなく、位置は "
                    "Baseline / CapHeight / "
                    "Contour[i].Extremes.* の拘束で決まります。")
        # compiler170 handoff: Rescale / Tilt / ScaleX /
        # ScaleY / RotateX / RotateY / Italic / Bold /
        # Shadow / Embolden / Unbold / Glow were bare
        # TH014.
        m = re.search(r"\.(Rescale|Tilt|ScaleX|ScaleY"
                      r"|RotateX|RotateY|Italic|Bold|Shadow"
                      r"|Embolden|Unbold|Glow)\s*\(", text)
        if m and code == "TH014":
            return (f"`{m.group(1)}()` メソッドはありません。"
                    "グリフ全体の変形はなく、変位は軸ごとに "
                    "ShiftX(...) / ShiftY(...) で書いて"
                    "ください。")
        # compiler171 handoff: MatchTo / FollowTo / TrackTo /
        # SlideTo / NudgeTo / PushTo / PullTo / DragTo /
        # DropAt / LieOn / PerchOn / BalanceOn / CenterOn /
        # CentreOn were bare TH014.
        m = re.search(r"\.(MatchTo|FollowTo|TrackTo"
                      r"|SlideTo|NudgeTo|PushTo|PullTo|DragTo"
                      r"|DropAt|LieOn|PerchOn|BalanceOn"
                      r"|CenterOn|CentreOn)\s*\(", text)
        if m and code == "TH014":
            return (f"`{m.group(1)}()` メソッドはありません。"
                    "固定・接続のメソッドはなく、位置は "
                    "Baseline / CapHeight / "
                    "Contour[i].Extremes.* の拘束で決まります。")
        # compiler171 handoff: Squash / Enlarge / Reduce /
        # Magnify / Stroke / Fill / Clip / Mask were bare
        # TH014.
        m = re.search(r"\.(Squash|Enlarge|Reduce|Magnify"
                      r"|Stroke|Fill|Clip|Mask)\s*\(", text)
        if m and code == "TH014":
            return (f"`{m.group(1)}()` メソッドはありません。"
                    "グリフ全体の変形・描画はなく、変位は"
                    "軸ごとに ShiftX(...) / ShiftY(...) で"
                    "書いてください。")
        # compiler172 handoff: StayOn / PerchAt / NestOn /
        # RoostOn / SquatOn / KneelOn / LingerOn / DwellOn /
        # AbideOn / ResideOn / SettleOn / AnchorOn / MoorAt /
        # BerthAt / LodgeAt / CampAt were bare TH014, and
        # SitOn / CrouchOn did-you-meaned to Shift / Touch.
        m = re.search(r"\.(StayOn|PerchAt|NestOn|RoostOn"
                      r"|SquatOn|KneelOn|LingerOn|DwellOn"
                      r"|AbideOn|ResideOn|SettleOn|AnchorOn"
                      r"|MoorAt|BerthAt|LodgeAt|CampAt|SitOn"
                      r"|CrouchOn)\s*\(", text)
        if m and code == "TH014":
            return (f"`{m.group(1)}()` メソッドはありません。"
                    "固定・接続のメソッドはなく、位置は "
                    "Baseline / CapHeight / "
                    "Contour[i].Extremes.* の拘束で決まります。")
        # compiler172 handoff: Bevel / Chamfer / Fillet /
        # Emboss / Deboss / Engrave / Etch / Carve / Sculpt /
        # Mold / Cast / Stamp / Press / Drill / Bore / Lathe
        # were bare TH014, and Punch / Mill did-you-meaned
        # to Touch / Middle.
        m = re.search(r"\.(Bevel|Chamfer|Fillet|Emboss"
                      r"|Deboss|Engrave|Etch|Carve|Sculpt"
                      r"|Mold|Cast|Stamp|Press|Drill|Bore"
                      r"|Lathe|Punch|Mill)\s*\(", text)
        if m and code == "TH014":
            return (f"`{m.group(1)}()` メソッドはありません。"
                    "グリフ全体の変形・描画はなく、変位は"
                    "軸ごとに ShiftX(...) / ShiftY(...) で"
                    "書いてください。")
        # Snap/Align/Round method guesses (compiler135): the
        # did-you-mean used to blame the valid Extremes.Left
        # and suggest Leftmost, because Left was missing from
        # _SELECTOR_MEMBERS.  AlignLeft/Hint/CenterOnGrid are
        # the same family (compiler136: AlignLeft suggested
        # Left, Hint suggested Height).
        m = re.search(r"\.(MoveToGrid|SnapToGrid|RoundToGrid|Snap|Align"
                      r"|Round|AlignLeft|AlignRight|AlignTop"
                      r"|AlignBottom|AlignX|AlignY|CenterOnGrid"
                      r"|Hint|SnapX|SnapY|GridAlign)\s*\(", text)
        if m and code in ("TH014", "TH059"):
            return (f"`{m.group(1)}()` メソッドはありません。"
                    "グリッドへ合わせるのは `AlignToGrid()` "
                    "です。")
        # Bare Translate/Move/Offset/Set (compiler158
        # handoff): the axis-suffixed forms already guide to
        # ShiftX/ShiftY, but the bare forms were bare TH014.
        m = re.search(r"\.(Translate|Move|Offset|Set)\s*\(",
                      text)
        if m and code == "TH014":
            if m.group(1) == "Set":
                # .Width.Set()/.Height.Set() keep their
                # specific guidance (compiler139) instead of
                # the bare-Set() text above.
                dim = re.search(r"\.(Width|Height)\.Set\s*\(",
                                text)
                if dim:
                    return (f"`.{dim.group(1)}.Set()` は"
                            "ありません。寸法の固定は "
                            f".{dim.group(1)}.ConstrainTo"
                            "(Tokens.<名前>) です。")
                return ("`Set()` メソッドはありません。"
                        "グリッドへ合わせるのは "
                        "`AlignToGrid()`、変位は "
                        "ShiftX(...) / ShiftY(...)、寸法の"
                        "固定は .Width.ConstrainTo"
                        "(Tokens.<名前>) です。")
            return (f"`{m.group(1)}()` メソッドはありません。"
                    "変位は軸ごとに ShiftX(...) / "
                    "ShiftY(...) で、向きは量の符号で"
                    "表してください（例: ShiftX(-0.5.px)）。")
        if code == "TH014":
            # Currency-glyph method guesses (compiler139
            # real-use, Liberation Mono Bold yen/euro/cent):
            # GridFit was bare, Constrain did-you-meaned to
            # ConstrainTo without the .Width it hangs off, and
            # Contour.length (counting cent's contours) was
            # bare although there is no count query at all.
            m = re.search(r"\.(GridFit|FitToGrid)\s*\(", text)
            if m:
                return (f"`{m.group(1)}()` メソッドはありません。"
                        "グリッドへ合わせるのは `AlignToGrid()` "
                        "です。")
            m = re.search(r"\.(Constrain|FixWidth|SetStem|FixStem)"
                          r"\s*\(", text)
            if m:
                return (f"`{m.group(1)}()` メソッドはありません。"
                        "寸法の固定は .Width.ConstrainTo"
                        "(Tokens.<名前>) です。")
            m = re.search(r"\.(Width|Height)\.(Set|Fix)\s*\(",
                          text)
            if m:
                return (f"`.{m.group(1)}.{m.group(2)}()` は"
                        "ありません。寸法の固定は "
                        f".{m.group(1)}.ConstrainTo"
                        "(Tokens.<名前>) です。")
            m = re.search(r"\bContour\.(length|count|size)\b",
                          text)
            if m:
                return ("輪郭数を数える指定はありません。"
                        "輪郭ごとに Contour[0]、Contour[1]、…と"
                        "両軸を書いてください（iは0始まり。"
                        "輪郭数はフォント側の輪郭で決まります）。")
        # Quote/bar selector and symmetry method guesses
        # (compiler140 real-use, Liberation Serif Bold
        # guillemets/bar): Chevron/Pipe/Quote fell through to
        # the raw_pt generic hint, Mirror/FlipX/SameAs/
        # AlignWith and Contour[i].Width were bare TH014, and
        # MatchWidth did-you-meaned to Width, dropping the
        # verb.  A chevron is its own contour; there is no
        # mirror/copy constraint between contours.
        m = re.search(r"\b(Chevron|DoubleChevron|Guillemet"
                      r"|Quote|LeftQuote|RightQuote|AngleBracket"
                      r"|Pipe|VerticalLine)\b", text)
        if m and code == "TH004":
            alt = ("縦棒のステムは VerticalPair.Leftmost / "
                   ".Rightmost" if m.group(1) in
                   ("Pipe", "VerticalLine") else
                   "山括弧・引用符の各部は独立した輪郭です。"
                   "Contour[i].Extremes.Left / .Bottom 等"
                   "（iは0始まりの輪郭番号、複数輪郭では"
                   "各輪郭に両軸）")
            return (f"`{m.group(1)}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        # Bracket / degree / plus-minus part selectors and
        # HorizontalPair (compiler141 real-use: Liberation
        # Mono Regular brackets, FreeSerif Italic degree /
        # plus-minus).  All fell through to the raw_pt generic
        # hint; HorizontalPair only did-you-meaned to
        # HorizontalBar, which is wrong for .Top/.Bottom.
        m = re.search(r"\bHorizontalPair\.(Middle|Top|Bottom"
                      r"|Left|Right)\b", text)
        if m and code == "TH004":
            if m.group(1) == "Middle":
                return ("`HorizontalPair` セレクタはありません。"
                        "横棒の中央は `HorizontalBar.Middle` "
                        "です（太さは .Height.ConstrainTo"
                        "(Tokens.<名前>)）。")
            return ("`HorizontalPair` セレクタはありません。"
                    "横棒は HorizontalBar.Middle だけです。"
                    f"上端・下端は Contour[i].Extremes."
                    f"{'Top' if m.group(1) == 'Top' else 'Bottom'}"
                    " 等で輪郭ごとに拘束してください。")
        m = re.search(r"\b(Paren|Parenthesis|Bracket|Brace"
                      r"|LeftParen|RightParen|OpeningParen"
                      r"|ClosingParen|BracketStem|TopTerminal"
                      r"|BottomTerminal|Ring|Circle|DegreeRing"
                      r"|Superscript|Plus|Minus|PlusSign"
                      r"|MinusSign|TopBar|BottomBar|MiddleBar"
                      r"|Cross|PlusMinus)\b", text)
        if m and code == "TH004":
            name = m.group(1)
            if name in ("Ring", "Circle", "DegreeRing",
                        "Superscript"):
                alt = ("度記号の輪は外側・内側とも独立した"
                       "輪郭です。Contour[i].Extremes.Left / "
                       ".Bottom 等（iは0始まりの輪郭番号、"
                       "複数輪郭では各輪郭に両軸）")
            elif name in ("Plus", "Minus", "PlusSign",
                          "MinusSign", "TopBar", "BottomBar",
                          "MiddleBar", "Cross", "PlusMinus"):
                alt = ("横棒は HorizontalBar.Middle（太さは "
                       ".Height.ConstrainTo(Tokens.<名前>)）、"
                       "縦棒・上下の横棒など各部は独立した"
                       "輪郭として Contour[i].Extremes.Left / "
                       ".Bottom 等")
            else:
                alt = ("括弧の各部は独立した輪郭です。"
                       "Contour[i].Extremes.Left / .Bottom 等"
                       "（iは0始まりの輪郭番号）。縦ステムの"
                       "太さなら VerticalPair.Leftmost.Width."
                       "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        # @/#/~ and copyright/registered part selectors
        # (compiler142 real-use: Liberation Sans Regular
        # @/#/+/~, Modify Noto Sans Bold copyright/registered).
        # All fell through to the raw_pt generic hint, and
        # Copyright did-you-meaned to CapHeight.
        m = re.search(r"\b(AtSign|At|Hash|NumberSign|Pound"
                      r"|Tilde|Wave|Squiggle|HashBar|SlantedBar"
                      r"|Copyright|Registered|OuterRing"
                      r"|InnerContour|OuterContour|InnerLetter"
                      r"|LetterC|LetterR|EnclosingCircle"
                      r"|CircledLetter)\b", text)
        if m and code == "TH004":
            name = m.group(1)
            if name in ("Hash", "NumberSign", "Pound",
                        "HashBar", "SlantedBar"):
                alt = ("縦棒の太さは VerticalPair.Leftmost."
                       "Width.ConstrainTo(Tokens.<名前>)、"
                       "横棒は HorizontalBar.Middle、各部は"
                       "独立した輪郭として Contour[i]."
                       "Extremes.Left / .Bottom 等")
            elif name in ("Copyright", "Registered",
                          "OuterRing", "InnerContour",
                          "OuterContour", "InnerLetter",
                          "LetterC", "LetterR",
                          "EnclosingCircle", "CircledLetter"):
                alt = ("外側の円も内側の文字も独立した輪郭"
                       "です。Contour[i].Extremes.Left / "
                       ".Bottom 等（iは0始まりの輪郭番号、"
                       "複数輪郭では各輪郭に両軸）")
            else:
                alt = ("その記号の各部は独立した輪郭です。"
                       "Contour[i].Extremes.Left / .Bottom 等"
                       "（iは0始まりの輪郭番号、複数輪郭では"
                       "各輪郭に両軸）")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        # Math-relation / infinity / radical / multiply part
        # selectors (compiler143 real-use: DejaVu Sans Mono
        # Bold lessequal/greaterequal/notequal/infinity,
        # Modify Noto Sans Mono radical/multiply).  All fell
        # through to the raw_pt generic hint.
        m = re.search(r"\b(LessEqual|GreaterEqual|NotEqual"
                      r"|LessThanOrEqualTo"
                      r"|GreaterThanOrEqualTo|EqualSign"
                      r"|Infinity|Lemniscate|FigureEight"
                      r"|Angle|Diagonal|Radical|SquareRoot"
                      r"|RootSign|Times|Multiply"
                      r"|MultiplicationSign)\b", text)
        if m and code == "TH004":
            name = m.group(1)
            if name in ("LessEqual", "GreaterEqual",
                        "LessThanOrEqualTo",
                        "GreaterThanOrEqualTo", "Angle",
                        "Diagonal"):
                alt = ("不等号の山形も下の横棒も独立した"
                       "輪郭です。Contour[i].Extremes.Left / "
                       ".Bottom 等（iは0始まりの輪郭番号、"
                       "複数輪郭では各輪郭に両軸）。ステムの"
                       "太さなら VerticalPair.Leftmost.Width."
                       "ConstrainTo(Tokens.<名前>)")
            elif name in ("NotEqual", "EqualSign"):
                alt = ("等号の横棒も斜線も独立した輪郭"
                       "です。Contour[i].Extremes.Left / "
                       ".Bottom 等（iは0始まりの輪郭番号、"
                       "複数輪郭では各輪郭に両軸）")
            elif name in ("Infinity", "Lemniscate",
                          "FigureEight"):
                alt = ("無限大の左右の輪も内側のカウンター"
                       "も独立した輪郭です。Contour[i]."
                       "Extremes.Left / .Bottom 等（iは"
                       "0始まりの輪郭番号、複数輪郭では各"
                       "輪郭に両軸）")
            elif name in ("Radical", "SquareRoot",
                          "RootSign"):
                alt = ("根号の各部は独立した輪郭です。"
                       "Contour[i].Extremes.Left / .Bottom 等"
                       "（iは0始まりの輪郭番号）")
            else:
                alt = ("乗算記号の斜線は独立した輪郭です。"
                       "Contour[i].Extremes.Left / .Bottom 等"
                       "（iは0始まりの輪郭番号）")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        # Arrow / bullet / ellipsis part selectors
        # (compiler144 real-use: DejaVu Sans arrows,
        # Modify DejaVu Serif bullet/ellipsis).  All fell
        # through to the raw_pt generic hint.
        m = re.search(r"\b(Arrow|Arrowhead|Head|Shaft|Tip"
                      r"|Point|Barb|Bullet|Ellipsis|Dots)\b",
                      text)
        if m and code == "TH004":
            name = m.group(1)
            if name in ("Bullet",):
                alt = ("箇条書きの点は独立した輪郭です。"
                       "Contour[i].Extremes.Left / .Bottom 等"
                       "（iは0始まりの輪郭番号）")
            elif name in ("Ellipsis", "Dots"):
                alt = ("省略記号の各点は独立した輪郭です。"
                       "Contour[i].Extremes.Left / .Bottom 等"
                       "（iは0始まりの輪郭番号、複数輪郭では"
                       "各輪郭に両軸）")
            else:
                alt = ("矢印の軸も矢じりも1つの輪郭です。"
                       "Contour[i].Extremes.Left / .Bottom 等"
                       "（iは0始まりの輪郭番号）。軸の太さなら"
                       "横向きは HorizontalBar.Middle.Height."
                       "ConstrainTo(Tokens.<名前>)、縦向きは "
                       "VerticalPair.Leftmost.Width."
                       "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        # Music part selectors (compiler145 real-use: IPA P
        # Gothic quarter/eighth/beamed notes, Modify
        # Noto Sans Symbols flat/natural).  All fell through
        # to the raw_pt generic hint; a note head, stem, flag
        # and beam are one contour, and an accidental is its
        # own contours.
        m = re.search(r"\b(NoteHead|Notehead|Flag|Beam|Note"
                      r"|Accidental|Flat|Natural|Sharp|Clef)\b",
                      text)
        if m and code == "TH004":
            name = m.group(1)
            if name == "Flag" and ("⚑" in text or "⚐" in text):
                return ("`Flag` セレクタはありません。"
                        "旗は竿も布も輪郭の集まりです。"
                        "Contour[i].Extremes.Left / .Bottom 等"
                        "（iは0始まりの輪郭番号、複数輪郭では"
                        "各輪郭に両軸）で拘束してください。"
                        "竿の太さなら VerticalPair.Leftmost."
                        "Width.ConstrainTo(Tokens.<名前>) です。")
            if name in ("Accidental", "Flat", "Natural",
                        "Sharp"):
                alt = ("変化記号は独立した輪郭です。"
                       "Contour[i].Extremes.Left / .Bottom 等"
                       "（iは0始まりの輪郭番号、複数輪郭では"
                       "各輪郭に両軸）")
            elif name == "Clef":
                alt = ("音部記号は独立した輪郭です。"
                       "Contour[i].Extremes.Left / .Bottom 等"
                       "（iは0始まりの輪郭番号）")
            else:
                alt = ("音符の頭も符幹も旗・連桁も輪郭の一部"
                       "です。Contour[i].Extremes.Left / "
                       ".Bottom 等（iは0始まりの輪郭番号）。"
                       "符幹の太さなら VerticalPair.Leftmost."
                       "Width.ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        # Card-suit / math-symbol part selectors (compiler146
        # real-use: Modify Noto Sans Symbols2 suits, Modify
        # Noto Sans Math universal/summation).  All fell
        # through to the raw_pt generic hint; a suit (stem
        # and lobes included) and a quantifier/summation sign
        # are plain contours.
        m = re.search(r"\b(Spade|Heart|Diamond|Club|Suit"
                      r"|Lobe|Universal|ForAll|Quantifier"
                      r"|Summation|Sigma)\b", text)
        if m and code == "TH004":
            name = m.group(1)
            if name in ("Spade", "Heart", "Diamond", "Club",
                        "Suit", "Lobe"):
                alt = ("トランプのスートは茎・丸みも含めて"
                       "1つの輪郭です。Contour[i].Extremes."
                       "Left / .Bottom 等（iは0始まりの輪郭"
                       "番号）。茎の太さなら VerticalPair."
                       "Leftmost.Width.ConstrainTo"
                       "(Tokens.<名前>)")
            elif name == "Sigma":
                alt = ("∑ はギリシャ文字 Σ とは別のグリフで、"
                       "1つの輪郭です。Contour[i].Extremes."
                       "Left / .Bottom 等（iは0始まりの輪郭"
                       "番号）")
            else:
                alt = ("量化子・総和記号は独立した輪郭です。"
                       "Contour[i].Extremes.Left / .Bottom 等"
                       "（iは0始まりの輪郭番号、複数輪郭では"
                       "各輪郭に両軸）")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        # Chess-piece / weather-symbol part selectors
        # (compiler147 real-use: Modify Noto Sans Symbols2
        # chess pieces, Modify FreeSans sun/star).  All fell
        # through to the raw_pt generic hint; a chess piece
        # (crown and base included) and a sun/cloud/star are
        # plain contours, often several per glyph.
        m = re.search(r"\b(King|Queen|Rook|Bishop|Knight"
                      r"|Pawn|Crown|Base|Sun|Ray|Star|Cloud"
                      r"|Umbrella|Snowman)\b", text)
        if m and code == "TH004":
            name = m.group(1)
            if name in ("King", "Queen", "Rook", "Bishop",
                        "Knight", "Pawn", "Crown", "Base"):
                alt = ("チェスの駒は冠・台座も含めて輪郭の"
                       "集まりです（駒ごとに複数輪郭）。"
                       "Contour[i].Extremes.Left / .Bottom 等"
                       "（iは0始まりの輪郭番号、複数輪郭では"
                       "各輪郭に両軸）。台座の太さなら "
                       "VerticalPair.Leftmost.Width."
                       "ConstrainTo(Tokens.<名前>)")
            else:
                alt = ("太陽・雲・傘・雪だるま・星は独立した"
                       "輪郭です（光線や雪の玉も輪郭の一部、"
                       "複数輪郭のことがあります）。"
                       "Contour[i].Extremes.Left / .Bottom 等"
                       "（iは0始まりの輪郭番号、複数輪郭では"
                       "各輪郭に両軸）")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        # Zodiac / flag part selectors (compiler148 real-use:
        # DejaVu Sans zodiac signs, Modify FreeSerif flags).
        # All fell through to the raw_pt generic hint; a zodiac
        # sign (horns/claws included) and a flag (pole included)
        # are plain contours.  Flag on a flag glyph is handled
        # here too, before the music-note block below would
        # explain it as a note flag.
        m = re.search(r"\b(Aries|Taurus|Gemini|Cancer|Leo|Virgo"
                      r"|Libra|Scorpio|Sagittarius|Capricorn"
                      r"|Aquarius|Pisces|Horn|Horns|Claw|Claws"
                      r"|Zodiac|Pole|Flagpole|Banner|Pennant)\b",
                      text)
        if m and code == "TH004":
            name = m.group(1)
            if name in ("Pole", "Flagpole", "Banner", "Pennant"):
                alt = ("旗は竿も布も輪郭の集まりです。"
                       "Contour[i].Extremes.Left / .Bottom 等"
                       "（iは0始まりの輪郭番号、複数輪郭では"
                       "各輪郭に両軸）。竿の太さなら "
                       "VerticalPair.Leftmost.Width."
                       "ConstrainTo(Tokens.<名前>)")
            else:
                alt = ("黄道十二宮の記号は角・はさみも含めて"
                       "輪郭の集まりです（記号ごとに複数輪郭の"
                       "ことがあります）。Contour[i].Extremes."
                       "Left / .Bottom 等（iは0始まりの輪郭"
                       "番号、複数輪郭では各輪郭に両軸）")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        # Dice-face / Georgian-letter part selectors
        # (compiler149 real-use: Modify Noto Sans Symbols2
        # dice faces, Modify Noto Sans Georgian ani/bani).
        # All fell through to the raw_pt generic hint (Corner
        # did-you-meaned to Contour); a die face is an outer
        # contour plus one contour per pip, and a Georgian
        # letter is plain contours.  Generic part names
        # (Face/Border/...) are gated on a dice glyph on the
        # same line, like Flag above.
        m = re.search(r"\b(Die|Dice|Pip|Pips|Face|Border"
                      r"|Frame|Corner|Rounded)\b", text)
        if m and code == "TH004" and (
                m.group(1) in ("Die", "Dice", "Pip", "Pips")
                or any(c in text for c in "⚀⚁⚂⚃⚄⚅")):
            name = m.group(1)
            alt = ("サイコロの面は外枠も目（ピップ）も輪郭の"
                   "集まりです（面ごとに輪郭数が変わります。"
                   "目は1個ずつ独立した輪郭です）。"
                   "Contour[i].Extremes.Left / .Bottom 等"
                   "（iは0始まりの輪郭番号、複数輪郭では"
                   "各輪郭に両軸）。外枠の太さなら "
                   "VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        m = re.search(r"\b(Ani|Bani|Gani|Doni|Eni|Vini"
                      r"|Zeni|Tani|Ini|Kani|Mkhedruli"
                      r"|Asomtavruli|Nuskhuri|Georgian)\b",
                      text)
        if m and code == "TH004":
            name = m.group(1)
            alt = ("ジョージア文字はムヘドルリ等の書体名や"
                   "文字名では選べず、字形は輪郭の集まりです"
                   "（文字ごとに複数輪郭のことがあります）。"
                   "Contour[i].Extremes.Left / .Bottom 等"
                   "（iは0始まりの輪郭番号、複数輪郭では"
                   "各輪郭に両軸）。ステムの太さなら "
                   "VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        # Runic / Armenian / Glagolitic letter selectors
        # (compiler150 real-use: Modify Noto Sans Runic
        # fehu/v/uruz/yr, Modify Noto Sans Armenian
        # small ayb/ben).  All fell through to the raw_pt
        # generic hint; a rune's stave and branches and an
        # Armenian/Glagolitic letter are plain contours.
        # Generic part names (Staff/Branch/...) are gated
        # on a runic glyph on the same line, like Face
        # above.
        m = re.search(r"\b(Fehu|Feoh|Uruz|Thurisaz|Ansuz"
                      r"|Raidho|Kenaz|Rune|Staff|Stave"
                      r"|Branch|Twig)\b", text)
        # Rune joined the gated names in compiler153: on a
        # Gothic glyph line it is the Gothic block below
        # that should answer, not the runic one.
        if m and code == "TH004" and (
                m.group(1) not in ("Staff", "Stave",
                                   "Branch", "Twig", "Rune")
                or any("\u16a0" <= c <= "\u16ff"
                       for c in text)):
            name = m.group(1)
            alt = ("ルーン文字は主幹（ステイヴ）も枝も輪郭の"
                   "集まりです（文字ごとに輪郭数が変わり"
                   "ます）。Contour[i].Extremes.Left / "
                   ".Bottom 等（iは0始まりの輪郭番号、"
                   "複数輪郭では各輪郭に両軸）。主幹の"
                   "太さなら VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        m = re.search(r"\b(Ayb|Ben|Gim|Armenian|Azu|Buky"
                      r"|Vede|Glagolitic)\b", text)
        if m and code == "TH004":
            name = m.group(1)
            if name in ("Azu", "Buky", "Vede",
                        "Glagolitic"):
                alt = ("グラゴル文字は文字名では選べず、"
                       "字形は輪郭の集まりです（文字ごとに"
                       "複数輪郭のことがあります）。"
                       "Contour[i].Extremes.Left / .Bottom "
                       "等（iは0始まりの輪郭番号、複数輪郭"
                       "では各輪郭に両軸）。ステムの太さ"
                       "なら VerticalPair.Leftmost.Width."
                       "ConstrainTo(Tokens.<名前>)")
            else:
                alt = ("アルメニア文字は文字名では選べず、"
                       "字形は輪郭の集まりです（文字ごとに"
                       "複数輪郭のことがあります）。"
                       "Contour[i].Extremes.Left / .Bottom "
                       "等（iは0始まりの輪郭番号、複数輪郭"
                       "では各輪郭に両軸）。ステムの太さ"
                       "なら VerticalPair.Leftmost.Width."
                       "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        # Ogham / Coptic letter selectors (compiler151
        # real-use: Modify Noto Sans Ogham beith/luis/fearn/
        # sail, Modify Noto Sans Coptic small alfa/vida).
        # All fell through to the raw_pt generic hint; an
        # ogham letter is strokes on a stem line and a
        # Coptic letter is plain contours.  Generic part
        # names (Notch/Feather, Gamma) are gated on a glyph
        # of that script on the same line, like Staff above.
        m = re.search(r"\b(Beith|Luis|Fearn|Sail|Nion"
                      r"|Ogham|Notch|Feather)\b", text)
        if m and code == "TH004" and (
                m.group(1) not in ("Notch", "Feather")
                or any("\u1680" <= c <= "\u169f"
                       for c in text)):
            name = m.group(1)
            alt = ("オガム文字は主幹も刻み（ストローク）も"
                   "輪郭の集まりです（文字ごとに刻みの数が"
                   "変わります）。Contour[i].Extremes.Left / "
                   ".Bottom 等（iは0始まりの輪郭番号、"
                   "複数輪郭では各輪郭に両軸）。主幹の"
                   "太さなら VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        m = re.search(r"\b(Alfa|Vida|Dalda|Shai|Coptic"
                      r"|Gamma)\b", text)
        if m and code == "TH004" and (
                m.group(1) != "Gamma"
                or any("\u2c80" <= c <= "\u2cff"
                       for c in text)):
            name = m.group(1)
            alt = ("コプト文字は文字名では選べず、字形は"
                   "輪郭の集まりです（文字ごとに複数輪郭の"
                   "ことがあります）。Contour[i].Extremes."
                   "Left / .Bottom 等（iは0始まりの輪郭番号、"
                   "複数輪郭では各輪郭に両軸）。ステムの"
                   "太さなら VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        # Phoenician / Tifinagh letter selectors
        # (compiler152 real-use: Modify Noto Sans
        # Phoenician alf/bet/gaml/delt, Modify Noto Sans
        # Tifinagh ya/yab).  All fell through to the
        # raw_pt generic hint (Circle/Dot already explain
        # themselves).  Generic part names (Bet/Ox/House/
        # Camel/Door, Ya/Triangle/Amazigh) are gated on a
        # glyph of that script on the same line, like
        # Notch/Feather above; Bet is also a Hebrew letter
        # name, so it is not claimed ungated.
        m = re.search(r"\b(Alf|Bet|Gaml|Delt|Phoenician"
                      r"|Ox|House|Camel|Door)\b", text)
        if m and code == "TH004" and (
                m.group(1) in ("Alf", "Gaml", "Delt",
                               "Phoenician")
                or any("\U00010900" <= c <= "\U0001091f"
                       for c in text)):
            name = m.group(1)
            alt = ("フェニキア文字は文字名では選べず、"
                   "字形は輪郭の集まりです（文字ごとに"
                   "複数輪郭のことがあります）。"
                   "Contour[i].Extremes.Left / .Bottom "
                   "等（iは0始まりの輪郭番号、複数輪郭"
                   "では各輪郭に両軸）。ステムの太さ"
                   "なら VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        m = re.search(r"\b(Ya|Yab|Yag|Yad|Yaz|Tifinagh"
                      r"|Triangle|Amazigh)\b", text)
        if m and code == "TH004" and (
                m.group(1) in ("Yab", "Yag", "Yad", "Yaz",
                               "Tifinagh")
                or any("\u2d30" <= c <= "\u2d7f"
                       for c in text)):
            name = m.group(1)
            alt = ("ティフィナグ文字は文字名では選べず、"
                   "字形は輪郭の集まりです（円・点・線も"
                   "独立した輪郭のことがあります）。"
                   "Contour[i].Extremes.Left / .Bottom "
                   "等（iは0始まりの輪郭番号、複数輪郭"
                   "では各輪郭に両軸）。ステムの太さ"
                   "なら VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        # Gothic / Lycian / Cherokee letter selectors
        # (compiler153 real-use: hinting Noto Sans Lycian
        # a/e/b/bh, Modify Noto Sans Cherokee a/e; Gothic
        # names probed alongside).  All fell through to the
        # raw_pt generic hint (Stem/Stroke already explain
        # themselves).  Generic names (Rune, Bh, Ga/Ka/A/E)
        # are gated on a glyph of that script on the same
        # line, like Bet/Ya above.
        m = re.search(r"\b(Ahsa|Bairkan|Giba|Dags|Gothic"
                      r"|Rune)\b", text)
        if m and code == "TH004" and (
                m.group(1) != "Rune"
                or any("\U00010330" <= c <= "\U0001034f"
                       for c in text)):
            name = m.group(1)
            alt = ("ゴート文字は文字名では選べず、字形は"
                   "輪郭の集まりです（文字ごとに複数輪郭の"
                   "ことがあります）。Contour[i].Extremes."
                   "Left / .Bottom 等（iは0始まりの輪郭番号、"
                   "複数輪郭では各輪郭に両軸）。ステムの"
                   "太さなら VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        m = re.search(r"\b(Lycian|Bh)\b", text)
        if m and code == "TH004" and (
                m.group(1) == "Lycian"
                or any("\U00010280" <= c <= "\U0001029f"
                       for c in text)):
            name = m.group(1)
            alt = ("リュキア文字は文字名では選べず、字形は"
                   "輪郭の集まりです（文字ごとに複数輪郭の"
                   "ことがあります）。Contour[i].Extremes."
                   "Left / .Bottom 等（iは0始まりの輪郭番号、"
                   "複数輪郭では各輪郭に両軸）。ステムの"
                   "太さなら VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        # Carian / Cypriot letter selectors (compiler154
        # real-use: hinting Noto Sans Carian a/p2/d/l,
        # Modify Noto Sans Cypriot a/e).  All fell through
        # to the raw_pt generic hint, and Syllable on a
        # Cypriot line was claimed by the Cherokee branch
        # below.  Generic names (A/D/L/P2, A/E/Pa/Ta) are
        # gated on a glyph of that script on the same line.
        m = re.search(r"\b(Carian|A|D|L|P2)\b", text)
        if m and code == "TH004" and (
                m.group(1) == "Carian"
                or any("\U000102a0" <= c <= "\U000102df"
                       for c in text)):
            name = m.group(1)
            alt = ("カリア文字は文字名では選べず、字形は"
                   "輪郭の集まりです（文字ごとに複数輪郭の"
                   "ことがあります）。Contour[i].Extremes."
                   "Left / .Bottom 等（iは0始まりの輪郭番号、"
                   "複数輪郭では各輪郭に両軸）。ステムの"
                   "太さなら VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        m = re.search(r"\b(Cypriot|Syllable|A|E|Pa|Ta)\b",
                      text)
        if m and code == "TH004" and (
                m.group(1) == "Cypriot"
                or any("\U00010800" <= c <= "\U0001083f"
                       for c in text)):
            name = m.group(1)
            alt = ("キプロス音節文字は音節名では選べず、"
                   "字形は輪郭の集まりです（文字ごとに"
                   "複数輪郭のことがあります）。"
                   "Contour[i].Extremes.Left / .Bottom "
                   "等（iは0始まりの輪郭番号、複数輪郭"
                   "では各輪郭に両軸）。ステムの太さ"
                   "なら VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        # Lydian / Old Italic letter selectors
        # (compiler155 real-use: hinting Noto Sans Lydian
        # a/b/g/d, Modify Noto Sans Old Italic a/be).
        # All fell through to the raw_pt generic hint.
        # Generic names (A/B/G/D, Italic, BE/KE/.../YE,
        # Numeral) are gated on a glyph of that script on
        # the same line, like Carian/Cypriot above; EN is
        # a letter name in both scripts, so the glyph
        # range decides.
        m = re.search(r"\b(Lydian|SS|TT|AN|EN|LY|NN"
                      r"|Triangular|A|B|G|D|E|V|I|K|L|M|N|O|R|T|U|Q|S|C)\b", text)
        if m and code == "TH004" and (
                m.group(1) == "Lydian"
                or any("\U00010920" <= c <= "\U0001093f"
                       for c in text)):
            name = m.group(1)
            alt = ("リュディア文字は文字名では選べず、"
                   "字形は輪郭の集まりです（文字ごとに"
                   "複数輪郭のことがあります）。"
                   "Contour[i].Extremes.Left / .Bottom "
                   "等（iは0始まりの輪郭番号、複数輪郭"
                   "では各輪郭に両軸）。ステムの太さ"
                   "なら VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        m = re.search(r"\b(OldItalic|Italic|BE|KE|DE|VE"
                      r"|ZE|HE|THE|KA|EL|EM|EN|ESH|PE|SHE"
                      r"|KU|ER|ES|TE|EKS|PHE|KHE|EF|ERS"
                      r"|CHE|II|UU|ESS|YE|Numeral|A|E|I|O|U)\b",
                      text)
        if m and code == "TH004" and (
                m.group(1) == "OldItalic"
                or any("\U00010300" <= c <= "\U0001032f"
                       for c in text)):
            name = m.group(1)
            alt = ("古イタリック文字は文字名では選べず、"
                   "字形は輪郭の集まりです（文字ごとに"
                   "複数輪郭のことがあります）。"
                   "Contour[i].Extremes.Left / .Bottom "
                   "等（iは0始まりの輪郭番号、複数輪郭"
                   "では各輪郭に両軸）。ステムの太さ"
                   "なら VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        # Ugaritic / Imperial Aramaic letter selectors
        # (compiler156 real-use: hinting Noto Sans
        # Ugaritic alpa/beta/gamla/ho, Modify Noto Sans
        # Imperial Aramaic aleph/beth).  All fell through
        # to the raw_pt generic hint.  Generic names
        # (Beta/Delta/Zeta/Tet, He/Pe/Mem/Nun/Shin, ...)
        # are gated on a glyph of that script on the same
        # line, like Lydian/Old Italic above; Shin/Mem/Nun
        # are letter names in both scripts, so the glyph
        # range decides.
        m = re.search(r"\b(Ugaritic|Alpa|Beta|Gamla|Kha"
                      r"|Delta|Ho|Wo|Zeta|Hota|Tet|Yod|Kaf"
                      r"|Shin|Lamda|Mem|Dhal|Nun|Zu|Samka"
                      r"|Ain|Pu|Sade|Qopa|Rasha|Ras|Thanna"
                      r"|Ghain|To|I|U|Ssu|WordDivider)\b",
                      text)
        if m and code == "TH004" and (
                m.group(1) == "Ugaritic"
                or any("\U00010380" <= c <= "\U0001039f"
                       for c in text)):
            name = m.group(1)
            alt = ("ウガリット文字は文字名では選べず、"
                   "字形は輪郭の集まりです（文字ごとに"
                   "複数輪郭のことがあります）。"
                   "Contour[i].Extremes.Left / .Bottom "
                   "等（iは0始まりの輪郭番号、複数輪郭"
                   "では各輪郭に両軸）。ステムの太さ"
                   "なら VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        m = re.search(r"\b(ImperialAramaic|Aramaic|Aleph"
                      r"|Beth|Gimel|Daleth|He|Waw|Zayin"
                      r"|Heth|Teth|Yodh|Kaph|Lamedh|Mem|Nun"
                      r"|Samekh|Ayin|Pe|Sadhe|Qoph|Resh|Shin"
                      r"|Taw|SectionSign|NumberSign"
                      r"|NumberOne|NumberTen)\b", text)
        if m and code == "TH004" and (
                m.group(1) in ("ImperialAramaic",
                               "Aramaic")
                or any("\U00010840" <= c <= "\U0001085f"
                       for c in text)):
            name = m.group(1)
            alt = ("帝国アラム文字は文字名では選べず、"
                   "字形は輪郭の集まりです（文字ごとに"
                   "複数輪郭のことがあります）。"
                   "Contour[i].Extremes.Left / .Bottom "
                   "等（iは0始まりの輪郭番号、複数輪郭"
                   "では各輪郭に両軸）。ステムの太さ"
                   "なら VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        # Palmyrene / Nabataean letter selectors
        # (compiler157 real-use: hinting Noto Sans
        # Palmyrene aleph/beth/gimel/resh, Modify Noto
        # Sans Nabataean final-aleph/aleph).  All fell
        # through to the raw_pt generic hint.  Generic
        # names (Aleph/Beth/He/Pe/Mem/Nun/Shin, ...) are
        # shared with Imperial Aramaic/Ugaritic/Hebrew,
        # so they are gated on a glyph of that script on
        # the same line, like the blocks above.
        m = re.search(r"\b(Palmyrene|Aleph|Beth|Gimel"
                      r"|Daleth|He|Waw|Zayin|Heth|Teth|Yodh"
                      r"|Kaph|Lamedh|Mem|FinalNun|Nun|Samekh"
                      r"|Ayin|Pe|Sadhe|Qoph|Resh|Shin|Taw"
                      r"|LeftPointingFleuron"
                      r"|RightPointingFleuron|Fleuron"
                      r"|NumberOne|NumberTwo|NumberThree"
                      r"|NumberFour|NumberFive|NumberTen"
                      r"|NumberTwenty)\b", text)
        if m and code == "TH004" and (
                m.group(1) == "Palmyrene"
                or any("\U00010860" <= c <= "\U0001087f"
                       for c in text)):
            name = m.group(1)
            alt = ("パルミラ文字は文字名では選べず、"
                   "字形は輪郭の集まりです（文字ごとに"
                   "複数輪郭のことがあります）。"
                   "Contour[i].Extremes.Left / .Bottom "
                   "等（iは0始まりの輪郭番号、複数輪郭"
                   "では各輪郭に両軸）。ステムの太さ"
                   "なら VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        m = re.search(r"\b(Nabataean|FinalAleph|Aleph"
                      r"|FinalBeth|Beth|Gimel|Daleth"
                      r"|FinalHe|He|Waw|Zayin|Heth|Teth"
                      r"|FinalYodh|Yodh|FinalKaph|Kaph"
                      r"|FinalLamedh|Lamedh|FinalMem|Mem"
                      r"|FinalNun|Nun|Samekh|Ayin|Pe|Sadhe"
                      r"|Qoph|Resh|FinalShin|Shin|Taw"
                      r"|NumberOne|NumberTwo|NumberThree"
                      r"|CruciformNumberFour|NumberFour"
                      r"|NumberFive|NumberTen|NumberTwenty"
                      r"|NumberOneHundred|NumberHundred)\b",
                      text)
        if m and code == "TH004" and (
                m.group(1) == "Nabataean"
                or any("\U00010880" <= c <= "\U000108af"
                       for c in text)):
            name = m.group(1)
            alt = ("ナバテア文字は文字名では選べず、"
                   "字形は輪郭の集まりです（文字ごとに"
                   "複数輪郭のことがあります）。"
                   "Contour[i].Extremes.Left / .Bottom "
                   "等（iは0始まりの輪郭番号、複数輪郭"
                   "では各輪郭に両軸）。ステムの太さ"
                   "なら VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        # Hatran / Mandaic letter selectors
        # (compiler158 real-use: hinting Noto Sans
        # Hatran aleph/beth/gimel/shin, Modify Noto
        # Sans Mandaic halqa/ab).  All fell through
        # to the raw_pt generic hint.  Generic names
        # (Aleph/Beth/He/Pe/Mem/Nun/Shin, Ain) are
        # shared with Imperial Aramaic/Palmyrene/
        # Nabataean/Ugaritic/Hebrew, so they are
        # gated on a glyph of that script on the
        # same line, like the blocks above.
        m = re.search(r"\b(Hatran|Aleph|Beth|Gimel"
                      r"|DalethResh|He|Waw|Zayn|Heth|Teth"
                      r"|Yodh|Kaph|Lamedh|Mem|Nun|Samekh"
                      r"|Ayn|Pe|Sadhe|Qoph|Shin|Taw"
                      r"|NumberOne|NumberFive|NumberTen"
                      r"|NumberTwenty|NumberOneHundred"
                      r"|NumberHundred)\b", text)
        if m and code == "TH004" and (
                m.group(1) == "Hatran"
                or any("\U000108e0" <= c <= "\U000108ff"
                       for c in text)):
            name = m.group(1)
            alt = ("ハトラ文字は文字名では選べず、"
                   "字形は輪郭の集まりです（文字ごとに"
                   "複数輪郭のことがあります）。"
                   "Contour[i].Extremes.Left / .Bottom "
                   "等（iは0始まりの輪郭番号、複数輪郭"
                   "では各輪郭に両軸）。ステムの太さ"
                   "なら VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        m = re.search(r"\b(Mandaic|Halqa|Ab|Ag|Ad|Ah"
                      r"|Ushenna|Az|It|Att|Aksa|Ak|Al|Am"
                      r"|An|As|In|Ap|Asz|Aq|Ar|Ash|At"
                      r"|Dushenna|Kad|Ain"
                      r"|AffricationMark|VocalizationMark"
                      r"|GeminationMark|Punctuation)\b",
                      text)
        if m and code == "TH004" and (
                m.group(1) == "Mandaic"
                or any("\u0840" <= c <= "\u085f"
                       for c in text)):
            name = m.group(1)
            alt = ("マンダ文字は文字名では選べず、"
                   "字形は輪郭の集まりです（文字ごとに"
                   "複数輪郭のことがあります）。"
                   "Contour[i].Extremes.Left / .Bottom "
                   "等（iは0始まりの輪郭番号、複数輪郭"
                   "では各輪郭に両軸）。ステムの太さ"
                   "なら VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        # Samaritan / Old Turkic letter selectors
        # (compiler159 real-use: hinting Noto Sans
        # Samaritan alaf/bit/gaman/dalat, Modify Noto
        # Sans Old Turkic orkhon-a/yenisei-a).  All fell
        # through to the raw_pt generic hint.  Generic
        # names (Mim/Nun/It/In) are shared with
        # Mandaic/Hebrew, so they are gated on a glyph
        # of that script on the same line, like the
        # blocks above.
        m = re.search(r"\b(Samaritan|Alaf|Bit|Gaman"
                      r"|Dalat|Iy|Baa|Zen|It|Tit|Yut|Kaaf"
                      r"|Labat|Mim|Nun|Singaat|In|Fi"
                      r"|Tsaadiy|Quf|Rish|Shan|Taaf"
                      r"|Occlusion|Dagesh|EpentheticYut"
                      r"|Nequdaa)\b", text)
        if m and code == "TH004" and (
                m.group(1) == "Samaritan"
                or any("\u0800" <= c <= "\u083f"
                       for c in text)):
            name = m.group(1)
            alt = ("サマリア文字は文字名では選べず、"
                   "字形は輪郭の集まりです（文字ごとに"
                   "複数輪郭のことがあります）。"
                   "Contour[i].Extremes.Left / .Bottom "
                   "等（iは0始まりの輪郭番号、複数輪郭"
                   "では各輪郭に両軸）。ステムの太さ"
                   "なら VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        # OrkhonA / YeniseiAe / OrkhonBash style:
        # any capitalised letter-name suffix.
        m = re.search(r"\b(OldTurkic|Turkic|Orkhon"
                      r"|Yenisei)(?:[A-Z][A-Za-z]*)?\b",
                      text)
        if m and code == "TH004" and (
                m.group(1) in ("OldTurkic", "Turkic")
                or any("\U00010c00" <= c <= "\U00010c4f"
                       for c in text)):
            name = m.group(0)
            alt = ("古代テュルク文字は文字名では選べず、"
                   "字形は輪郭の集まりです（文字ごとに"
                   "複数輪郭のことがあります）。"
                   "Contour[i].Extremes.Left / .Bottom "
                   "等（iは0始まりの輪郭番号、複数輪郭"
                   "では各輪郭に両軸）。ステムの太さ"
                   "なら VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        # Old Permic / Deseret letter selectors
        # (compiler160 real-use: hinting Noto Sans
        # Old Permic an/bur/gai/doi, Modify Noto Sans
        # Deseret long-i/long-e).  All fell through to
        # the generic hint.  Generic names (An/Ya/Ef
        # etc.) are shared with Mandaic/Tifinagh/other
        # scripts, so they are gated on a glyph of
        # that script on the same line, like the
        # blocks above.  Single-letter names (E/I/U/O,
        # H) are not decoded.
        m = re.search(r"\b(OldPermic|Permic|An|Bur|Gai"
                      r"|Doi|Zhoi|Dzhoi|Zata|Dzita|Koke"
                      r"|Lei|Menoe|Nenoe|Vooi|Peei|Rei"
                      r"|Sii|Tai|Chery|Shooi|Shchooi|Yry"
                      r"|Yeru|Oo|Ef|Ha|Tsiu|Ver|Yer|Yeri"
                      r"|Yat|Ie|Yu|Ya|Ia)\b", text)
        if m and code == "TH004" and (
                m.group(1) in ("OldPermic", "Permic")
                or any("\U00010350" <= c <= "\U0001037a"
                       for c in text)):
            name = m.group(1)
            alt = ("古代ペルミ文字は文字名では選べず、"
                   "字形は輪郭の集まりです（文字ごとに"
                   "複数輪郭のことがあります）。"
                   "Contour[i].Extremes.Left / .Bottom "
                   "等（iは0始まりの輪郭番号、複数輪郭"
                   "では各輪郭に両軸）。ステムの太さ"
                   "なら VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        m = re.search(r"\b(Deseret"
                      r"|(?:Capital|Small)?(?:Long|Short)"
                      r"(?:I|E|A|Ah|O|Oo)"
                      r"|Ay|Ow|Wu|Yee|Pee|Bee|Tee|Dee"
                      r"|Chee|Jee|Kay|Gay|Ef|Vee|Eth|Ith"
                      r"|Thee|Es|Zee|Esh|Zhee|Er|El|Em|En"
                      r"|Eng|Oi|Ew|Aitch)\b", text)
        if m and code == "TH004" and (
                m.group(1) == "Deseret"
                or any("\U00010400" <= c <= "\U0001044f"
                       for c in text)):
            name = m.group(1)
            alt = ("デセレット文字は文字名では選べず、"
                   "字形は輪郭の集まりです（大文字・"
                   "小文字とも文字ごとに複数輪郭の"
                   "ことがあります）。"
                   "Contour[i].Extremes.Left / .Bottom "
                   "等（iは0始まりの輪郭番号、複数輪郭"
                   "では各輪郭に両軸）。ステムの太さ"
                   "なら VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        # Old South Arabian / Avestan letter selectors
        # (compiler161 real-use: hinting Noto Sans Old
        # South Arabian he/lamed/heth/mem, Modify Noto
        # Sans Avestan a/ke).  All fell through to the
        # generic hint.  Generic names (He/Mem/Aleph/
        # An/Fe etc.) are shared with Imperial Aramaic/
        # Palmyrene/Nabataean/Hatran/Mandaic/Old Permic/
        # Hebrew, so they are gated on a glyph of that
        # script on the same line, like the blocks
        # above.  Single-letter names (A/E/O/I/U) are
        # not decoded.
        m = re.search(r"\b(OldSouthArabian|SouthArabian"
                      r"|He|Lamed|Lamedh|Het|Heth|Mem"
                      r"|Qof|Qoph|Waw|Shin|Resh|Beth|Taw"
                      r"|Sat|Kaph|Nun|Kheth|Sadhe|Samekh"
                      r"|Fe|Aleph|Alef|Ain|Ayn|Dhadhe"
                      r"|Gimel|Daleth|Ghayn|Teth|Zayin"
                      r"|Zayn|Dhaleth|Yeh|Yodh|Thaw|Theth"
                      r"|NumberOne|NumberFifty"
                      r"|NumericIndicator)\b", text)
        if m and code == "TH004" and (
                m.group(1) in ("OldSouthArabian",
                               "SouthArabian")
                or any("\U00010a60" <= c <= "\U00010a7f"
                       for c in text)):
            name = m.group(1)
            alt = ("古代南アラビア文字は文字名では"
                   "選べず、字形は輪郭の集まりです"
                   "（文字ごとに複数輪郭のことが"
                   "あります）。Contour[i].Extremes."
                   "Left / .Bottom 等（iは0始まりの"
                   "輪郭番号、複数輪郭では各輪郭に"
                   "両軸）。ステムの太さなら "
                   "VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        m = re.search(r"\b(Avestan|Aa|Ao|Aao|An|Aan"
                      r"|Ae|Aee|Ee|Oo|Ii|Uu|Ke|Xe|Xye"
                      r"|Xve|Ge|Gge|Ghe|Ce|Je|Te|The|De"
                      r"|Dhe|Tte|Pe|Fe|Be|Bhe|Nge|Ngye"
                      r"|Ngve|Ne|Nye|Nne|Me|Hme|Yye|Ye"
                      r"|Ve|Re|Le|Se|Ze|She|Zhe|Shye"
                      r"|Sshe|He)\b", text)
        if m and code == "TH004" and (
                m.group(1) == "Avestan"
                or any("\U00010b00" <= c <= "\U00010b3f"
                       for c in text)):
            name = m.group(1)
            alt = ("アヴェスター文字は文字名では"
                   "選べず、字形は輪郭の集まりです"
                   "（文字ごとに複数輪郭のことが"
                   "あります）。Contour[i].Extremes."
                   "Left / .Bottom 等（iは0始まりの"
                   "輪郭番号、複数輪郭では各輪郭に"
                   "両軸）。ステムの太さなら "
                   "VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        # Old North Arabian / Shavian letter selectors
        # (compiler162 real-use: hinting Noto Sans Old
        # North Arabian heh/lam/hah/meem, Modify Noto
        # Sans Shavian peep/hung).  All fell through to
        # the generic hint.  Generic names (Waw/Alef/
        # Ain/NumberOne, Nun, So/If/On/Up/Or/Are/Ear
        # etc.) are shared with other scripts or plain
        # English, so they are gated on a glyph of that
        # script on the same line, like the blocks
        # above (the Old South Arabian block above
        # still wins on its own glyph lines).
        m = re.search(r"\b(OldNorthArabian"
                      r"|NorthArabian|Heh|Lam|Hah|Meem"
                      r"|Qaf|Waw|Es2|Reh|Beh|Teh|Es1|Kaf"
                      r"|Noon|Khah|Sad|Es3|Feh|Alef|Ain"
                      r"|Dad|Geem|Dal|Ghain|Tah|Zain|Thal"
                      r"|Yeh|Theh|Zah|NumberOne|NumberTen"
                      r"|NumberTwenty)\b", text)
        if m and code == "TH004" and (
                m.group(1) in ("OldNorthArabian",
                               "NorthArabian")
                or any("\U00010a80" <= c <= "\U00010a9f"
                       for c in text)):
            name = m.group(1)
            alt = ("古代北アラビア文字は文字名では"
                   "選べず、字形は輪郭の集まりです"
                   "（文字ごとに複数輪郭のことが"
                   "あります）。Contour[i].Extremes."
                   "Left / .Bottom 等（iは0始まりの"
                   "輪郭番号、複数輪郭では各輪郭に"
                   "両軸）。ステムの太さなら "
                   "VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        m = re.search(r"\b(Shavian|Peep|Tot|Kick|Fee"
                      r"|Thigh|So|Sure|Church|Yea|Hung"
                      r"|Bib|Dead|Gag|Vow|They|Zoo"
                      r"|Measure|Judge|Woe|HaHa|Loll"
                      r"|Mime|If|Egg|Ash|Ado|On|Wool"
                      r"|Out|Ah|Roar|Nun|Eat|Age|Ice|Up"
                      r"|Oak|Ooze|Oil|Awe|Are|Or|Air|Err"
                      r"|Array|Ear|Ian|Yew)\b", text)
        if m and code == "TH004" and (
                m.group(1) == "Shavian"
                or any("\U00010450" <= c <= "\U0001047f"
                       for c in text)):
            name = m.group(1)
            alt = ("Shavian文字は文字名では選べず、"
                   "字形は輪郭の集まりです（文字ごと"
                   "に複数輪郭のことがあります）。"
                   "Contour[i].Extremes.Left / "
                   ".Bottom 等（iは0始まりの輪郭番号、"
                   "複数輪郭では各輪郭に両軸）。"
                   "ステムの太さなら "
                   "VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        # Elymaic / Elbasan letter selectors
        # (compiler163 real-use: hinting Noto Sans
        # Elymaic aleph/beth/gimel/daleth, Modify Noto
        # Sans Elbasan a/be).  All fell through to the
        # generic hint.  Generic names (He/Waw/Mem/Nun/
        # Ayin/Pe/Shin, Be/Ce/De/Fe/Ge/Je/Ke/Le/Me/Ne/
        # Pe/Re/Se/Te/The/Ve/Xe/Ze/He and the single
        # letters A/E/I/O/U/Y) are shared with other
        # scripts or plain English, so they are gated
        # on a glyph of that script on the same line,
        # like the blocks above (earlier script blocks
        # still win on their own glyph lines).
        m = re.search(r"\b(Elymaic|Aleph|Beth|Gimel"
                      r"|Daleth|He|Waw|Zayin|Heth|Teth"
                      r"|Yodh|Kaph|Lamedh|Mem|Nun|Samekh"
                      r"|Ayin|Pe|Sadhe|Qoph|Resh|Shin"
                      r"|Taw|Ligature)\b", text)
        if m and code == "TH004" and (
                m.group(1) == "Elymaic"
                or any("\U00010fe0" <= c <= "\U00010ff6"
                       for c in text)):
            name = m.group(1)
            alt = ("Elymaic文字は文字名では選べず、"
                   "字形は輪郭の集まりです（文字ごと"
                   "に複数輪郭のことがあります）。"
                   "Contour[i].Extremes.Left / "
                   ".Bottom 等（iは0始まりの輪郭番号、"
                   "複数輪郭では各輪郭に両軸）。"
                   "ステムの太さなら "
                   "VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        m = re.search(r"\b(Elbasan|Ghamma|Che|Nde|Dhe"
                      r"|Gje|Lle|Nje|Rre|She|The|Zhe"
                      r"|Ghe|Khe|Be|Ce|De|Ei|Fe|Ge|He"
                      r"|Je|Ke|Le|Me|Ne|Na|Pe|Qe|Re|Se"
                      r"|Te|Ve|Xe|Ze|A|E|I|O|U|Y)\b",
                      text)
        if m and code == "TH004" and (
                m.group(1) == "Elbasan"
                or any("\U00010500" <= c <= "\U00010527"
                       for c in text)):
            name = m.group(1)
            alt = ("Elbasan文字は文字名では選べず、"
                   "字形は輪郭の集まりです（文字ごと"
                   "に複数輪郭のことがあります）。"
                   "Contour[i].Extremes.Left / "
                   ".Bottom 等（iは0始まりの輪郭番号、"
                   "複数輪郭では各輪郭に両軸）。"
                   "ステムの太さなら "
                   "VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        # Bassa Vah / Buhid letter selectors
        # (compiler164 real-use: hinting Noto Sans
        # Bassa Vah enni/ka/dhii/hwah, Modify Noto
        # Sans Buhid a/i).  All fell through to the
        # generic hint.  Generic names (Ka/Se/Fa/Wa/
        # Ba/Pa/A/O/U/E/I and Ka/Ga/Ta/Da/Na/Pa/Ba/
        # Ma/Ya/Ra/La/Wa/Sa/Ha/A/I/U) are shared with
        # other scripts or plain English, so they are
        # gated on a glyph of that script on the same
        # line, like the blocks above (earlier script
        # blocks still win on their own glyph lines).
        m = re.search(r"\b(BassaVah|HighLowTone"
                      r"|LowMidTone|HighTone|LowTone"
                      r"|MidTone|FullStop|Wadda|Enni"
                      r"|Dhii|Kpah|Hwah|Yein|Mbe|Yie"
                      r"|Gah|Gbu|Uwu|Ka|Se|Fa|Jo|Wa|Zo"
                      r"|Do|Ce|To|Ba|Vu|Pa|Oo|Ee|A|O|U"
                      r"|E|I)\b", text)
        if m and code == "TH004" and (
                m.group(1) == "BassaVah"
                or any("\U00016ad0" <= c <= "\U00016af5"
                       for c in text)):
            name = m.group(1)
            alt = ("Bassa Vah文字は文字名では選べず、"
                   "字形は輪郭の集まりです（文字ごと"
                   "に複数輪郭のことがあります）。"
                   "Contour[i].Extremes.Left / "
                   ".Bottom 等（iは0始まりの輪郭番号、"
                   "複数輪郭では各輪郭に両軸）。"
                   "ステムの太さなら "
                   "VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        m = re.search(r"\b(Buhid|VowelSign|Nga|Ka|Ga"
                      r"|Ta|Da|Na|Pa|Ba|Ma|Ya|Ra|La|Wa"
                      r"|Sa|Ha|A|I|U)\b", text)
        if m and code == "TH004" and (
                m.group(1) == "Buhid"
                or any("\u1740" <= c <= "\u1754"
                       for c in text)):
            name = m.group(1)
            alt = ("Buhid文字は文字名では選べず、"
                   "字形は輪郭の集まりです（文字ごと"
                   "に複数輪郭のことがあります）。"
                   "Contour[i].Extremes.Left / "
                   ".Bottom 等（iは0始まりの輪郭番号、"
                   "複数輪郭では各輪郭に両軸）。"
                   "ステムの太さなら "
                   "VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        # Hanunoo / Osmanya letter selectors
        # (compiler165 real-use: hinting Noto Sans
        # Hanunoo a/i/u/ka, Modify Noto Sans Osmanya
        # alef/ja).  All fell through to the generic
        # hint.  Generic names (Ka/Ga/Ta/Da/Na/Pa/Ba/
        # Ma/Ya/Ra/La/Wa/Sa/Ha/A/I/U/VowelSign and
        # Ba/Ta/Ja/Xa/Ra/Sa/Ga/Fa/Ha/Ya/Waw/Aa/Ee/Oo/
        # A/E/I/O/U) are shared with other scripts or
        # plain English, so they are gated on a glyph
        # of that script on the same line, like the
        # blocks above (earlier script blocks still
        # win on their own glyph lines).
        m = re.search(r"\b(Hanunoo|Pamudpod|VowelSign"
                      r"|Nga|Ka|Ga|Ta|Da|Na|Pa|Ba|Ma"
                      r"|Ya|Ra|La|Wa|Sa|Ha|A|I|U)\b", text)
        if m and code == "TH004" and (
                m.group(1) == "Hanunoo"
                or any("\u1720" <= c <= "\u1736"
                       for c in text)):
            name = m.group(1)
            alt = ("Hanunoo文字は文字名では選べず、"
                   "字形は輪郭の集まりです（文字ごと"
                   "に複数輪郭のことがあります）。"
                   "Contour[i].Extremes.Left / "
                   ".Bottom 等（iは0始まりの輪郭番号、"
                   "複数輪郭では各輪郭に両軸）。"
                   "ステムの太さなら "
                   "VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        m = re.search(r"\b(Osmanya|Alef|Shiin|Deel"
                      r"|Cayn|Qaaf|Kaaf|Laan|Miin|Nuun"
                      r"|Kha|Dha|Waw|Ba|Ta|Ja|Xa|Ra|Sa"
                      r"|Ga|Fa|Ha|Ya|Aa|Ee|Oo|A|E|I|O"
                      r"|U)\b", text)
        if m and code == "TH004" and (
                m.group(1) == "Osmanya"
                or any("\U00010480" <= c <= "\U000104a9"
                       for c in text)):
            name = m.group(1)
            alt = ("Osmanya文字は文字名では選べず、"
                   "字形は輪郭の集まりです（文字ごと"
                   "に複数輪郭のことがあります）。"
                   "Contour[i].Extremes.Left / "
                   ".Bottom 等（iは0始まりの輪郭番号、"
                   "複数輪郭では各輪郭に両軸）。"
                   "ステムの太さなら "
                   "VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        # Tagalog / Tai Le letter selectors
        # (compiler166 real-use: hinting Noto Sans
        # Tagalog a/ba/u/ka, Modify Noto Sans Tai Le
        # ka/xa).  All fell through to the generic
        # hint.  Generic names are shared with other
        # scripts or plain English, so they are gated
        # on a glyph of that script on the same line,
        # like the blocks above (earlier script blocks
        # still win on their own glyph lines).
        m = re.search(r"\b(Tagalog|Virama|VowelSign"
                      r"|Nga|Ka|Ga|Ta|Da|Na|Pa|Ba|Ma"
                      r"|Ya|Ra|La|Wa|Sa|Ha|A|I|U)\b", text)
        if m and code == "TH004" and (
                m.group(1) == "Tagalog"
                or any("\u1700" <= c <= "\u1714"
                       for c in text)):
            name = m.group(1)
            alt = ("Tagalog文字は文字名では選べず、"
                   "字形は輪郭の集まりです（文字ごと"
                   "に複数輪郭のことがあります）。"
                   "Contour[i].Extremes.Left / "
                   ".Bottom 等（iは0始まりの輪郭番号、"
                   "複数輪郭では各輪郭に両軸）。"
                   "ステムの太さなら "
                   "VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        m = re.search(r"\b(TaiLe|Tsha|Tsa|Tha|Pha|Kha"
                      r"|Qa|Tone|Aue|Tai|Le|Nga|Ka|Xa|Sa"
                      r"|Ya|Ta|La|Pa|Ma|Fa|Va|Ha|Na|Ee|Eh"
                      r"|Oo|Ue|Ai|A|I|U|O|E)\b", text)
        if m and code == "TH004" and (
                m.group(1) == "TaiLe"
                or any("\u1950" <= c <= "\u1974"
                       for c in text)):
            name = m.group(1)
            alt = ("Tai Le文字は文字名では選べず、"
                   "字形は輪郭の集まりです（文字ごと"
                   "に複数輪郭のことがあります）。"
                   "Contour[i].Extremes.Left / "
                   ".Bottom 等（iは0始まりの輪郭番号、"
                   "複数輪郭では各輪郭に両軸）。"
                   "ステムの太さなら "
                   "VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        # Tagbanwa / Tai Viet letter selectors
        # (compiler167 real-use: hinting Noto Sans
        # Tagbanwa a/ba/u/ka, Modify Noto Sans Tai Viet
        # low ko/high ko).  All fell through to the
        # generic hint (Tone on a Tai Viet line even
        # did-you-meaned to Tokens).  Generic names are
        # shared with other scripts or plain English, so
        # they are gated on a glyph of that script on
        # the same line, like the blocks above (earlier
        # script blocks still win on their own lines).
        m = re.search(r"\b(Tagbanwa|VowelSign|Nga|Ka|Ga"
                      r"|Ta|Da|Na|Pa|Ba|Ma|Ya|La|Wa|Sa"
                      r"|A|I|U)\b", text)
        if m and code == "TH004" and (
                m.group(1) == "Tagbanwa"
                or any("\u1760" <= c <= "\u1773"
                       for c in text)):
            name = m.group(1)
            alt = ("Tagbanwa文字は文字名では選べず、"
                   "字形は輪郭の集まりです（文字ごと"
                   "に複数輪郭のことがあります）。"
                   "Contour[i].Extremes.Left / "
                   ".Bottom 等（iは0始まりの輪郭番号、"
                   "複数輪郭では各輪郭に両軸）。"
                   "ステムの太さなら "
                   "VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        m = re.search(r"\b(TaiViet|MaiEk|Khho|Kho|Ngo"
                      r"|Cho|Nyo|Tho|Pho|Tone|Tai|Viet"
                      r"|Ko|Go|Co|So|Do|To|No|Bo|Po|Fo"
                      r"|Mo|Yo|Ro|Lo|Vo|Ho)\b", text)
        if m and code == "TH004" and (
                m.group(1) == "TaiViet"
                or any("\uaa80" <= c <= "\uaac2"
                       for c in text)):
            name = m.group(1)
            alt = ("Tai Viet文字は文字名では選べず、"
                   "字形は輪郭の集まりです（文字ごと"
                   "に複数輪郭のことがあります）。"
                   "Contour[i].Extremes.Left / "
                   ".Bottom 等（iは0始まりの輪郭番号、"
                   "複数輪郭では各輪郭に両軸）。"
                   "ステムの太さなら "
                   "VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        # Rejang / Vai letter selectors (compiler168
        # real-use: hinting Noto Sans Rejang ka/na/ga/ta,
        # Modify Noto Sans Vai hee/wee).  All fell
        # through to the generic hint, and Syllable on a
        # Vai line even got the Cherokee guidance below
        # (that block claims Syllable unconditionally),
        # so the Vai block sits before it.  Generic
        # names are shared with other scripts or plain
        # English, so they are gated on a glyph of that
        # script on the same line, like the blocks above
        # (earlier script blocks still win on their own
        # glyph lines; Syllable with no Vai glyph on the
        # line keeps the Cherokee guidance).
        m = re.search(r"\b(Rejang|VowelSign|Virama"
                      r"|SectionMark|Ngga|Nyja|Nga|Nya"
                      r"|Mba|Nda|Ka|Ga|Ta|Da|Na|Pa|Ba|Ma"
                      r"|Ca|Ja|Sa|Ra|La|Ya|Wa|Ha|A)\b",
                      text)
        if m and code == "TH004" and (
                m.group(1) == "Rejang"
                or any("\ua930" <= c <= "\ua95f"
                       for c in text)):
            name = m.group(1)
            alt = ("Rejang文字は文字名では選べず、"
                   "字形は輪郭の集まりです（文字ごと"
                   "に複数輪郭のことがあります）。"
                   "Contour[i].Extremes.Left / "
                   ".Bottom 等（iは0始まりの輪郭番号、"
                   "複数輪郭では各輪郭に両軸）。"
                   "ステムの太さなら "
                   "VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        m = re.search(r"\b(Vai|Syllable|Nggee|Dhhee"
                      r"|Mgbee|Mbee|Kpee|Gbee|Bhee|Thee"
                      r"|Dhee|Ndee|Shee|Zhee|Njee|Nyee"
                      r"|Een|Hee|Wee|Pee|Bee|Fee|Vee|Tee"
                      r"|Lee|Ree|Dee|See|Zee|Cee|Jee|Yee"
                      r"|Kee|Gee|Mee|Nee|Ee)\b", text)
        if m and code == "TH004" and (
                m.group(1) == "Vai"
                or any("\ua500" <= c <= "\ua62b"
                       for c in text)):
            name = m.group(1)
            alt = ("Vai文字は音節名では選べず、"
                   "字形は輪郭の集まりです（文字ごと"
                   "に複数輪郭のことがあります）。"
                   "Contour[i].Extremes.Left / "
                   ".Bottom 等（iは0始まりの輪郭番号、"
                   "複数輪郭では各輪郭に両軸）。"
                   "ステムの太さなら "
                   "VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        # Batak / Ol Chiki letter selectors (compiler169
        # real-use: hinting Noto Sans Batak a/ha/pa/ba,
        # Modify Noto Sans Ol Chiki la/ag).  All fell
        # through to the generic hint.  Generic names are
        # shared with other scripts or plain English, so
        # they are gated on a glyph of that script on the
        # same line, like the blocks above.
        m = re.search(r"\b(Batak|Simalungun|Mandailing"
                      r"|Pakpak|Northern|Southern|Karo"
                      r"|VowelSign|ConsonantSign|Pangolat"
                      r"|Panongonan|Bindu|Tompi|Nga|Nya"
                      r"|Nda|Mba|Ha|Ba|Pa|Na|Wa|Ga|Ja|Da"
                      r"|Ra|Ma|Ta|Sa|Ya|La|Ca|A|I|U)\b",
                      text)
        if m and code == "TH004" and (
                m.group(1) == "Batak"
                or any("\u1bc0" <= c <= "\u1bff"
                       for c in text)):
            name = m.group(1)
            alt = ("Batak文字は文字名では選べず、"
                   "字形は輪郭の集まりです（文字ごと"
                   "に複数輪郭のことがあります）。"
                   "Contour[i].Extremes.Left / "
                   ".Bottom 等（iは0始まりの輪郭番号、"
                   "複数輪郭では各輪郭に両軸）。"
                   "ステムの太さなら "
                   "VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        m = re.search(r"\b(OlChiki|Ttuddaag|Ttuddag"
                      r"|Mucaad|Phaarkaa|Relaa|Ahad|Digit"
                      r"|Zero|One|Two|Three|Four|Five|Six"
                      r"|Seven|Eight|Nine|Laa|Aak|Aaj|Aam"
                      r"|Aaw|Ang|Edd|Err|Ott|Unn|Iny|At"
                      r"|Ag|Al|Li|Is|Ih|Ir|Lu|Uc|Ud|Uy|Le"
                      r"|Ep|En|Lo|Ob|Ov|Oh|La|Ol|Chiki)\b",
                      text)
        if m and code == "TH004" and (
                m.group(1) == "OlChiki"
                or any("\u1c50" <= c <= "\u1c7f"
                       for c in text)):
            name = m.group(1)
            alt = ("Ol Chiki文字は文字名では選べず、"
                   "字形は輪郭の集まりです（文字ごと"
                   "に複数輪郭のことがあります）。"
                   "Contour[i].Extremes.Left / "
                   ".Bottom 等（iは0始まりの輪郭番号、"
                   "複数輪郭では各輪郭に両軸）。"
                   "ステムの太さなら "
                   "VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        # Brahmi / Osage letter selectors (compiler170
        # real-use: hinting Noto Sans Brahmi a/ha/e/ba,
        # Modify Noto Sans Osage capital a/ha).  All fell
        # through to the generic hint (Capital even
        # did-you-meaned to CapHeight).  Generic names
        # are shared with other scripts, so they are
        # gated on a glyph of that script on the same
        # line, like the blocks above.
        m = re.search(r"\b(Brahmi|Candrabindu|Anusvara"
                      r"|Visarga|Jihvamuliya|Upadhmaniya"
                      r"|Vocalic|Bhattiprolu|Virama|Danda"
                      r"|Punctuation|Lotus|Number|Digit"
                      r"|Kha|Gha|Nga|Cha|Jha|Nya|Ttha"
                      r"|Ddha|Tta|Dda|Nna|Tha|Dha"
                      r"|Pha|Bha|Lla|Ssa|Sha|Ka|Ga|Ca|Ja"
                      r"|Ta|Da|Na|Pa|Ba|Ma|Ya|Ra|La|Va"
                      r"|Sa|Ha|Aa|Ii|Uu|Ai|Au)\b",
                      text)
        if m and code == "TH004" and (
                m.group(1) == "Brahmi"
                or any("\U00011000" <= c <= "\U0001107f"
                       for c in text)):
            name = m.group(1)
            alt = ("Brahmi文字は文字名では選べず、"
                   "字形は輪郭の集まりです（文字ごと"
                   "に複数輪郭のことがあります）。"
                   "Contour[i].Extremes.Left / "
                   ".Bottom 等（iは0始まりの輪郭番号、"
                   "複数輪郭では各輪郭に両軸）。"
                   "ステムの太さなら "
                   "VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        m = re.search(r"\b(Osage|Capital|Small|Ehcha"
                      r"|Ehka|Ehpa|Ehta|Ehtsa|Tsha|Bra"
                      r"|Cha|Hya|Kya|Tsa|Dha|Kha|Gha"
                      r"|Zha|Ain|Ein|Oin|Ai|Ah|Ha|Ka"
                      r"|La|Ma|Na|Pa|Sa|Sha|Ta|Wa|Za)\b",
                      text)
        if m and code == "TH004" and (
                m.group(1) == "Osage"
                or any("\U000104b0" <= c <= "\U000104ff"
                       for c in text)):
            name = m.group(1)
            alt = ("Osage文字は文字名では選べず、"
                   "字形は輪郭の集まりです（文字ごと"
                   "に複数輪郭のことがあります）。"
                   "Contour[i].Extremes.Left / "
                   ".Bottom 等（iは0始まりの輪郭番号、"
                   "複数輪郭では各輪郭に両軸）。"
                   "ステムの太さなら "
                   "VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        # Lepcha / Bamum letter selectors (compiler171
        # real-use: hinting Noto Sans Lepcha ka/ta/kha/na,
        # Modify Noto Sans Bamum a/ka).  All fell through
        # to the generic hint.  Generic names are shared
        # with other scripts, so they are gated on a glyph
        # of that script on the same line, like above.
        m = re.search(r"\b(Lepcha|Subjoined|Punctuation"
                      r"|Consonant|Vowel|Digit|Sign|Nukta"
                      r"|Kang|Ran|Tsha|Tsa|Kla|Kha|Gla|Nga"
                      r"|Cha|Nya|Tha|Pla|Pha|Fla|Bla"
                      r"|Mla|Dza|Hla|Sha|Tta|Ttha|Dda"
                      r"|Ka|Ga|Ca|Ja|Ta|Da|Na|Pa|Fa|Ba"
                      r"|Ma|Ya|Ra|La|Ha|Va|Sa|Wa|Aa|Oo"
                      r"|Uu|A)\b",
                      text)
        if m and code == "TH004" and (
                m.group(1) == "Lepcha"
                or any("\u1c00" <= c <= "\u1c4f"
                       for c in text)):
            name = m.group(1)
            alt = ("Lepcha文字は文字名では選べず、"
                   "字形は輪郭の集まりです（文字ごと"
                   "に複数輪郭のことがあります）。"
                   "Contour[i].Extremes.Left / "
                   ".Bottom 等（iは0始まりの輪郭番号、"
                   "複数輪郭では各輪郭に両軸）。"
                   "ステムの太さなら "
                   "VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        m = re.search(r"\b(Bamum|Koqndon|Tukwentis"
                      r"|Njaemli|Ngkwaen|Leeee|Meeee"
                      r"|Faamae|Koghom|Sheux|Seux|Njuae"
                      r"|Njaem|Kovuu|Samba|Nsha|Keux"
                      r"|Peux|Njee|Ntee|Reux|Puae|Mbaa"
                      r"|Ntuu|Ndaa|Ngga|Riee|Taa"
                      r"|Suu|Shii|Kyee|Ket|Nuae|Yoq|Shu"
                      r"|Yuq|Pue|Wue|Pee|Fee|Rae|Ken"
                      r"|Sho|Fom|Loq|Mben|Ren|Men|Tet"
                      r"|Kpa|Ten|Ree|Tae|Nyi|Rii|Ku|Ee"
                      r"|Ka|La|Pa|Mu|Si|Nu|Ya|Ru|Lu|Mi"
                      r"|Ni|Nga|Fu|Wa|Na|Li|Pi|Ko|Ma"
                      r"|Ti|Ki|Mo|U|O|I|M|A)\b",
                      text)
        if m and code == "TH004" and (
                m.group(1) == "Bamum"
                or any("\ua6a0" <= c <= "\ua6ff"
                       for c in text)):
            name = m.group(1)
            alt = ("Bamum文字は文字名では選べず、"
                   "字形は輪郭の集まりです（文字ごと"
                   "に複数輪郭のことがあります）。"
                   "Contour[i].Extremes.Left / "
                   ".Bottom 等（iは0始まりの輪郭番号、"
                   "複数輪郭では各輪郭に両軸）。"
                   "ステムの太さなら "
                   "VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        # Warang Citi / Chakma letter selectors
        # (compiler172 real-use: hinting Noto Sans Warang
        # Citi NGAA/A/WI/YU, Modify Noto Sans Chakma
        # AA/KAA).  All fell through to the generic
        # raw_pt hint (Capital did-you-meaned to
        # CapHeight).  Generic names are shared with
        # other scripts (Ngaa is both Warang Citi and
        # Chakma), so they are gated on a glyph of that
        # script on the same line, like above.
        m = re.search(r"\b(Warang|Citi|Capital|Small"
                      r"|Digit|Number|Ngaa|Hiyo|Holo"
                      r"|Horr|Ssuu|Viyo|Eny|Yuj|Enn"
                      r"|Odd|Tte|Nung|Ang|Har|Sii"
                      r"|Wi|Yu|Ya|Yo|Ii|Uu|Ga|Ko|Uc"
                      r"|Da|At|Am|Bu|Pu|A|E|O)\b",
                      text)
        if m and code == "TH004" and (
                m.group(1) in ("Warang", "Citi")
                or any("\U000118a0" <= c <= "\U000118ff"
                       for c in text)):
            name = m.group(1)
            alt = ("Warang Citi文字は文字名では選べず、"
                   "字形は輪郭の集まりです（文字ごと"
                   "に複数輪郭のことがあります）。"
                   "Contour[i].Extremes.Left / "
                   ".Bottom 等（iは0始まりの輪郭番号、"
                   "複数輪郭では各輪郭に両軸）。"
                   "ステムの太さなら "
                   "VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        m = re.search(r"\b(Chakma|Candrabindu|Anusvara"
                      r"|Visarga|Maayyaa|Virama|Danda"
                      r"|Vowel|Sign|Digit|Khaa|Ghaa"
                      r"|Ngaa|Chaa|Jhaa|Nyaa|Tthaa"
                      r"|Ddhaa|Ttaa|Ddaa|Nnaa|Thaa"
                      r"|Dhaa|Phaa|Bhaa|Yyaa|Lhaa"
                      r"|Kaa|Gaa|Caa|Jaa|Taa|Daa|Naa"
                      r"|Paa|Baa|Maa|Yaa|Raa|Laa|Waa"
                      r"|Saa|Haa|Vaa|Aa|Ii|Uu|A|E|U|I)\b",
                      text)
        if m and code == "TH004" and (
                m.group(1) == "Chakma"
                or any("\U00011100" <= c <= "\U0001114f"
                       for c in text)):
            name = m.group(1)
            alt = ("Chakma文字は文字名では選べず、"
                   "字形は輪郭の集まりです（文字ごと"
                   "に複数輪郭のことがあります）。"
                   "Contour[i].Extremes.Left / "
                   ".Bottom 等（iは0始まりの輪郭番号、"
                   "複数輪郭では各輪郭に両軸）。"
                   "ステムの太さなら "
                   "VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        # Miao / Hanifi Rohingya letter selectors
        # (compiler173 real-use: hinting Noto Sans Miao
        # PA/BA/YI PA/MA, Modify Noto Sans Hanifi
        # Rohingya MA / digit zero).  All fell through
        # to the generic raw_pt hint (Tone did-you-meaned
        # to Tokens).  Generic names are shared with
        # other scripts (Pa/Ba/Ma/Ta are both Miao and
        # Hanifi Rohingya), so they are gated on a glyph
        # of that script on the same line, like above.
        m = re.search(r"\b(Miao|Letter|Sign|Vowel|Tone"
                      r"|Archaic|Reformed|Aspiration"
                      r"|Nasalization|Consonant|Modifier"
                      r"|Voicing|Rounded|Right|Top|Above"
                      r"|Below|Bar|Nnha|Tlhya|Dlhya|Tlha"
                      r"|Dlha|Lhya|Ghha|Tssa|Dzza|Nyha"
                      r"|Tsha|Dzha|Zsha|Zzsa|Zzsya|Zzya"
                      r"|Pla|Mha|Vfa|Tta|Dda|Nha|Nna|Lya"
                      r"|Lha|Qga|Nga|Ngha|Gha|Ssa|Zha|Tsa"
                      r"|Dza|Zsa|Zza|Hha|Bri|Syi|Dzyi|Tse"
                      r"|Rte|Ahh|Ang|Oey|Ian|Iang|Uan"
                      r"|Uang|Uei|Ung|Uog|Yui|Oer|Iong"
                      r"|Pa|Ba|Yi|Ma|Fa|Va|Ta|Da|Na|La"
                      r"|Ka|Ga|Qa|Ha|Xa|Sha|Sa|Za|Wa|Ah"
                      r"|Te|Aa|An|Oo|Wo|En|Eng|Ia|Io|Ie"
                      r"|Ii|Iu|Ing|Ua|Uu|Ae|Aee|Err|Er"
                      r"|Ai|Ei|Au|Ou|Og|Vw|Ig|Ea|Ui"
                      r"|A|O|E|I|U|W|Y|N)\b",
                      text)
        if m and code == "TH004" and (
                m.group(1) == "Miao"
                or any("\U00016f00" <= c <= "\U00016f9f"
                       for c in text)):
            name = m.group(1)
            alt = ("Miao文字は文字名では選べず、"
                   "字形は輪郭の集まりです（文字ごと"
                   "に複数輪郭のことがあります）。"
                   "Contour[i].Extremes.Left / "
                   ".Bottom 等（iは0始まりの輪郭番号、"
                   "複数輪郭では各輪郭に両軸）。"
                   "ステムの太さなら "
                   "VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        m = re.search(r"\b(Hanifi|Rohingya|Letter|Vowel"
                      r"|Mark|Sign|Digit|Kinna|Khonna"
                      r"|Sakin|Harbahay|Tahala|Tana"
                      r"|Tassi|Zero|One|Two|Three|Four"
                      r"|Five|Six|Seven|Eight|Nine"
                      r"|Tta|Kha|Dda|Rra|Sha|Nga|Nya"
                      r"|Ba|Pa|Ta|Ja|Ca|Ha|Fa|Da|Ra|Za"
                      r"|Sa|Ka|Ga|La|Ma|Na|Wa|Ya|Va"
                      r"|A|I|U|E|O)\b",
                      text)
        if m and code == "TH004" and (
                m.group(1) in ("Hanifi", "Rohingya")
                or any("\U00010d00" <= c <= "\U00010d8f"
                       for c in text)):
            name = m.group(1)
            alt = ("Hanifi Rohingya文字は文字名では"
                   "選べず、字形は輪郭の集まりです"
                   "（文字ごとに複数輪郭のことが"
                   "あります）。Contour[i].Extremes."
                   "Left / .Bottom 等（iは0始まりの"
                   "輪郭番号、複数輪郭では各輪郭に"
                   "両軸）。ステムの太さなら "
                   "VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        # Wancho / Adlam letter selectors (compiler174
        # real-use, system A: hinting Noto Sans Wancho
        # AA/A/CA/GA, Modify Noto Sans Adlam ALIF/BA).
        # All fell through to the generic raw_pt hint
        # (Tone did-you-meaned to Tokens, Capital to
        # CapHeight).  Generic names are shared with
        # other scripts (Pa/Ba/Aa/Capital), so they are
        # gated on a glyph of that script on the same
        # line, like above.
        _C174_A_WANCHO = (
            "Wancho|Letter|Tone|Digit|Sign|Ngun|Tupni"
            "|Tup|Koini|Koi|Llha|Pha|Tha|Sha|Kha|Nga"
            "|Tsa|Tra|Ong|Aang|Ang|Ing|Aan|Nya|Uen"
            "|Yih|Zero|One|Two|Three|Four|Five|Six"
            "|Seven|Eight|Nine|Aa|Au|On|En|Ba|Ca|Da"
            "|Ga|Ya|La|Na|Pa|Ta|Fa|Sa|Ja|Za|Wa|Va"
            "|Ka|Ra|Ma|Ha|A|O|E|I|U")
        m = re.search(r"\b(" + _C174_A_WANCHO + r")\b",
                      text)
        if m and code == "TH004" and (
                m.group(1) == "Wancho"
                or any("\U0001e2c0" <= c <= "\U0001e2ff"
                       for c in text)):
            name = m.group(1)
            alt = ("Wancho文字は文字名では選べず、"
                   "字形は輪郭の集まりです（文字ごと"
                   "に複数輪郭のことがあります）。"
                   "Contour[i].Extremes.Left / "
                   ".Bottom 等（iは0始まりの輪郭番号、"
                   "複数輪郭では各輪郭に両軸）。"
                   "ステムの太さなら "
                   "VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        _C174_A_ADLAM = (
            "Adlam|Capital|Small|Letter|Digit|Initial"
            "|Exclamation|Question|Mark|Vowel"
            "|Lengthener|Gemination|Geminate"
            "|Consonant|Modifier|Hamza|Nukta"
            "|Nasalization|Sinnyiiyhe|Alif|Daali"
            "|Laam|Miim|Bhe|Dha|Yhe|Waw|Nun|Kaf"
            "|Jiim|Chi|Qaaf|Nya|Nha|Kha|Gbe|Zal"
            "|Kpo|Sha|Zero|One|Two|Three|Four|Five"
            "|Six|Seven|Eight|Nine|Ba|Pe|Ra|Fa|Ya"
            "|Ha|Ga|Tu|Va|E|I|O|U")
        m = re.search(r"\b(" + _C174_A_ADLAM + r")\b",
                      text)
        if m and code == "TH004" and (
                m.group(1) == "Adlam"
                or any("\U0001e900" <= c <= "\U0001e95f"
                       for c in text)):
            name = m.group(1)
            alt = ("Adlam文字は文字名では選べず、"
                   "字形は輪郭の集まりです（文字ごと"
                   "に複数輪郭のことがあります）。"
                   "Contour[i].Extremes.Left / "
                   ".Bottom 等（iは0始まりの輪郭番号、"
                   "複数輪郭では各輪郭に両軸）。"
                   "ステムの太さなら "
                   "VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        # Pahawh Hmong / Syloti Nagri letter selectors
        # (compiler175 real-use, system A: hinting
        # Noto Sans Pahawh Hmong vowel KEEB / consonant
        # VAU / consonant HAU / digit zero, Modify
        # Noto Sans Syloti Nagri letter A / O).  All
        # fell through to the generic raw_pt hint.
        # Generic names are shared with other scripts
        # (Letter/Vowel/Sign/Digit/Mark/A/Ko/Tau), so
        # they are gated on a glyph of that script on
        # the same line, like above; Hmong alone is
        # gated too (other Hmong scripts exist).
        _C175_A_PAHAWH = (
            "Pahawh|Hmong|Vowel|Consonant|Mark|Sign"
            "|Digit|Number|Clan|Keeb|Keev|Kib|Kiv"
            "|Kaub|Kauv|Kub|Kuv|Keb|Kev|Kaib|Kaiv"
            "|Koob|Koov|Kawb|Kawv|Kuab|Kuav|Kob|Kov"
            "|Kiab|Kiav|Kab|Kav|Kwb|Kwv|Kaab|Kaav"
            "|Vau|Ntsau|Lau|Hau|Nlau|Rau|Nkau|Qhau"
            "|Yau|Hlau|Mau|Chau|Nchau|Hnau|Plhau"
            "|Nthau|Nau|Au|Xau|Cau|Cim|Tub|So|Kes"
            "|Khav|Suam|Hom|Taum|Vos|Thom|Tshab"
            "|Ceeb|Cheem|Thiab|Feem|Xyeem|Ntxiv|Rho"
            "|Tov|Faib|Seev|Meej|Suab|Nrua|Ib|Yam"
            "|Xaus|Tsov|Rog|Zero|One|Two|Three|Four"
            "|Five|Six|Seven|Eight|Nine|Tens"
            "|Hundreds|Ten|Thousands|Millions|Hundred"
            "|Billions|Trillions|Lub|Xyoo|Hli|Third"
            "|Stage|Zwj|Thaj|Hnub|Nqig|Xiab|Ntuj|Av"
            "|Txheej|Ceev|Tseeb|Tau|Los|Mus|Hais|Lus"
            "|Ntog|Cuam|Tshooj|Txwv|Chwv|Pub|Dawb"
            "|Nres|Tos|Tsheej|Yeeg|Lis|Lauj|Xyooj"
            "|Koo|Hawj|Muas|Thoj|Tsab|Phab|Khab|Ham"
            "|Vaj|Faj|Yaj|Tswb|Kwm|Vwj")
        m = re.search(r"\b(" + _C175_A_PAHAWH + r")\b",
                      text)
        if m and code == "TH004" and (
                m.group(1) == "Pahawh"
                or any("\U00016b00" <= c <= "\U00016b8f"
                       for c in text)):
            name = m.group(1)
            alt = ("Pahawh Hmong文字は文字名では"
                   "選べず、字形は輪郭の集まりです"
                   "（文字ごとに複数輪郭のことが"
                   "あります）。Contour[i].Extremes."
                   "Left / .Bottom 等（iは0始まりの"
                   "輪郭番号、複数輪郭では各輪郭に"
                   "両軸）。ステムの太さなら "
                   "VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        _C175_A_SYLOTI = (
            "Syloti|Nagri|Letter|Sign|Vowel|Poetry"
            "|Mark|Alternate|Hasanta|Dvisvara"
            "|Anusvara|Kho|Gho|Cho|Jho|Ttho|Ddho"
            "|Tto|Ddo|Tho|Dho|Pho|Bho|Rro|Ko|Go|Co"
            "|Jo|To|Do|No|Po|Bo|Mo|Ro|Lo|So|Ho|Oo"
            "|A|I|U|E|O")
        m = re.search(r"\b(" + _C175_A_SYLOTI + r")\b",
                      text)
        if m and code == "TH004" and (
                m.group(1) == "Syloti"
                or any("\ua800" <= c <= "\ua82c"
                       for c in text)):
            name = m.group(1)
            alt = ("Syloti Nagri文字は文字名では"
                   "選べず、字形は輪郭の集まりです"
                   "（文字ごとに複数輪郭のことが"
                   "あります）。Contour[i].Extremes."
                   "Left / .Bottom 等（iは0始まりの"
                   "輪郭番号、複数輪郭では各輪郭に"
                   "両軸）。ステムの太さなら "
                   "VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        m = re.search(r"\b(Cherokee|Syllabary|Syllable"
                      r"|Ga|Ka|A|E)\b", text)
        if m and code == "TH004" and (
                m.group(1) in ("Cherokee", "Syllabary",
                               "Syllable")
                or any("\u13a0" <= c <= "\u13ff"
                       or "\uab70" <= c <= "\uabbf"
                       for c in text)):
            name = m.group(1)
            alt = ("チェロキー文字は音節名では選べず、"
                   "字形は輪郭の集まりです（文字ごとに"
                   "複数輪郭のことがあります）。"
                   "Contour[i].Extremes.Left / .Bottom "
                   "等（iは0始まりの輪郭番号、複数輪郭"
                   "では各輪郭に両軸）。ステムの太さ"
                   "なら VerticalPair.Leftmost.Width."
                   "ConstrainTo(Tokens.<名前>)")
            return (f"`{name}` セレクタはありません。"
                    f"{alt} で拘束してください。")
        if code == "TH014":
            # Centring methods guessed for @ (compiler142):
            # all bare TH014, although there is no centring
            # constraint at all.
            m = re.search(r"\.(CenterHorizontally"
                          r"|CenterVertically|CenterInAdvance"
                          r"|AlignCenter|Center)\s*\(", text)
            if m:
                return (f"`{m.group(1)}()` メソッドは"
                        "ありません。中央へ寄せる拘束は無く、"
                        "向かい合う辺を Contour[i].Extremes."
                        "Left / .Right 等で個別に拘束し、"
                        "必要なら ShiftX(...) / ShiftY(...) "
                        "で変位してください（送り幅は "
                        "metrics の advance です）。")
            # Pair/symmetry methods between the two brackets
            # (compiler141): PairWith/EqualHeight etc. were
            # bare or did-you-meaned to Width/Height.
            m = re.search(r"\.(PairWith|MatchPair|SymmetricTo"
                          r"|MirrorOf|BalanceWith|EqualHeight"
                          r"|SameHeightAs|AlignTopWith"
                          r"|AlignBottomWith)\s*\(", text)
            if m:
                return (f"`{m.group(1)}()` メソッドは"
                        "ありません。対のグリフ・輪郭同士を"
                        "同寸・対称に拘束する指定は無く、各"
                        "グリフを Contour[i].Extremes.Top / "
                        ".Bottom 等で個別に拘束し、寸法は"
                        "同じ Tokens.<名前> と when (ppem) の"
                        "帯で揃えてください。")
            m = re.search(r"\.(Mirror|FlipX|FlipY|Reflect"
                          r"|SameAs|AlignWith|CopyFrom)\s*\(",
                          text)
            if m:
                return (f"`{m.group(1)}()` メソッドは"
                        "ありません。輪郭同士を鏡像・複写・"
                        "同位置に拘束する指定は無く、各輪郭を"
                        " Contour[i].Extremes.Left / .Bottom 等で"
                        "個別に拘束してください。")
            m = re.search(r"\.(MatchWidth|MatchHeight"
                          r"|CopyWidth)\s*\(", text)
            if m:
                dim = "Height" if "Height" in m.group(1) \
                    else "Width"
                return (f"`{m.group(1)}()` メソッドは"
                        "ありません。寸法の固定は "
                        f".{dim}.ConstrainTo(Tokens.<名前>) "
                        "です（相手グリフ・輪郭の寸法へ合わせる"
                        "指定はありません）。")
            m = re.search(r"\bContour\[\d+\]\.(Width|Height)\b"
                          r"|\.Extremes\.(Width|Height)\b",
                          text)
            if m:
                dim = m.group(1) or m.group(2)
                return (f"輪郭・辺に `.{dim}` は付きません。"
                        "ステム寸法の固定は "
                        "VerticalPair.Leftmost.Width."
                        "ConstrainTo(Tokens.<名前>)、辺の拘束は "
                        "Contour[i].Extremes.Left / .Bottom 等"
                        "です。")
        if code == "TH059" and source:
            # Tape aggregate guesses (compiler140 Josephus:
            # counting survivors): alive.sum()/count(1)/any()
            # were did-you-meaned to the Baseline selector by
            # the chain loop below, although alive is a tape
            # declared in the same source.
            m = re.search(r"\b([A-Za-z_]\w*)\."
                          r"(sum|count|any|all|min|max|size"
                          r"|capacity|len|indexOf|find|contains"
                          r"|startsWith|endsWith|slice|reverse"
                          r"|sort_by|sortBy|sort|fill|copy|push|pop"
                          r"|join|has|includes|add|weight|value"
                          r"|cost|price|append|enqueue|dequeue"
                          r"|shift|empty|front|back|peek"
                          r"|isEmpty|is_empty|parent|rank|root"
                          r"|leader|representative|src|dst|from|to"
                          r"|distance|char_at|charAt|substring"
                          r"|real|imag|magnitude|escape"
                          r"|iterations|row|column|diagonal"
                          r"|solutions|solution|board"
                          r"|bias|weights|epoch|epochs|error"
                          r"|errors|loss|accuracy|output"
                          r"|input|activation"
                          r"|left|right|children|child|leaf"
                          r"|code|codes|depth|frequency|freq"
                          r"|symbol"
                          r"|crc|checksum|polynomial|digest"
                          r"|register|remainder|table|byte"
                          r"|octet|poly|init|seed"
                          r"|ciphertext|plaintext|modulus"
                          r"|exponent|key|prime|public"
                          r"|private|cipher|message"
                          r"|state|random|deck|card|draw"
                          r"|shuffle|next|rng"
                          r"|pivot|stack|sorted|swap|top"
                          r"|heap|sift|extract"
                          r"|merge|aux|buffer|run|mid"
                          r"|left_half|right_half|merged"
                          r"|bucket|buckets|counts|digit"
                          r"|pass|radix|histogram"
                          r"|dist|path|vertex|edge"
                          r"|matrix|graph|prev"
                          r"|primes|is_prime|composite|marked"
                          r"|largest|sieve|multiples"
                          r"|pixels|pixel|kernel|width|height"
                          r"|rows|cols|channels|stride"
                          r"|convolution|sobel|blurred"
                          r"|grayscale"
                          r"|bytes|chars|text|encoded"
                          r"|decoded|alphabet|padding"
                          r"|sextets|base64|ascii"
                          r"|runs|symbols|packed"
                          r"|compressed|runlength|repeats"
                          r"|pairs|run_count"
                          r"|encoded_length"
                          r"|varint|leb128|encoded_bytes"
                          r"|byte_count|continuation"
                          r"|payload|zigzag|octets"
                          r"|chunks"
                          r"|utf8_bytes|byte_length"
                          r"|codepoints|codepoint|unicode"
                          r"|surrogate|encoding|scalar"
                          r"|utf8|lead|trailing"
                          r"|parity_bits|data_bits"
                          r"|parity|syndrome|codeword"
                          r"|hamming|ecc|corrected"
                          r"|topological_order|topo_order"
                          r"|indegree|dependencies"
                          r"|prerequisites|vertices|visited"
                          r"|order|queue|dag"
                          r"|lis|subsequence|tails"
                          r"|predecessor|pred|dp|best"
                          r"|max_flow|flow|residual"
                          r"|source|sink|bottleneck"
                          r"|distances|negative_cycle"
                          r"|shortest_path|relax"
                          r"|viterbi|emission|transition"
                          r"|observation|observations"
                          r"|backpointer|backpointers"
                          r"|state_sequence|trellis"
                          r"|log_probability|states"
                          r"|astar|heuristic|open_list"
                          r"|closed_list|g_score|f_score"
                          r"|came_from|expanded"
                          r"|manacher|palindrome|radius"
                          r"|radii|center|centre|d1|d2"
                          r"|longest|start|fenwick|bit"
                          r"|prefix_sum|prefix|lowbit"
                          r"|range_sum"
                          r"|total|find_kth|kth"
                          r"|minimax|alpha|beta|best_move"
                          r"|bestmove|score|winner|turn"
                          r"|player|opponent|moves"
                          r"|legal_moves|game_over|nodes"
                          r"|tarjan|scc|lowlink|low|disc"
                          r"|discovery|index|onstack"
                          r"|on_stack|component|components"
                          r"|comp|kosaraju|condensation)"
                          r"(?![A-Za-z0-9_])\s*(\([^)]*\))?",
                          text)
            if m and re.search(r"\btape\s*<[^>]*>\s+"
                               + re.escape(m.group(1)) + r"\b",
                               source):
                name, meth = m.group(1), m.group(2)
                if meth in ("size", "capacity", "len") or \
                        (meth == "count" and
                         (m.group(3) or "").strip() in
                         ("", "()")):
                    return (f"tape `{name}` の長さは "
                            f"`{name}.length` で読めます"
                            f"（`.{meth}` はありません）。")
                # Search / slice / stack guesses (compiler141
                # KMP over a tape): contains/endsWith/pop
                # did-you-meaned to ConstrainTo/Width/Top.
                # has/includes/add are the visited-set
                # spellings from a Dijkstra scan (compiler142):
                # has/includes were bare TH059.
                # Record-field guesses (compiler143 knapsack
                # items): data.weight did-you-meaned to the
                # Height selector, data.value was bare.
                # Union-find / edge record fields from a
                # Kruskal scan (compiler145): parent/rank/
                # root/src/dst/from/to were all bare TH059.
                if meth in ("parent", "rank", "root",
                            "leader", "representative",
                            "src", "dst", "from", "to"):
                    return (f"tape に `.{meth}` フィールドは"
                            "ありません（構造体・レコード型は"
                            "無く、要素はスカラだけです）。"
                            "親配列は要素そのもの"
                            f"（{name}[x]）、辺は (始点, 終点, "
                            "重み) の3つ組を平坦化して"
                            f"ください（例: {name}[20 + e * 3] / "
                            f"{name}[21 + e * 3] / "
                            f"{name}[22 + e * 3]）。")
                # Edit-distance DP fields / string accessors
                # (compiler146 Levenshtein over a tape):
                # data.distance/char_at/charAt/substring were
                # all bare TH059.  There is no string type;
                # codes and DP cells are tape elements.
                if meth == "distance":
                    return (f"tape に `.{meth}` フィールドは"
                            "ありません（構造体・レコード型は"
                            "無く、要素はスカラだけです）。"
                            "編集距離のような DP 表の値は要素"
                            "そのものです（1次元へ平坦化して"
                            f"例: {name}[i * 8 + j]）。")
                if meth in ("char_at", "charAt", "substring"):
                    return (f"tape に文字列操作 `.{meth}()` "
                            "はありません（文字列型自体が"
                            "無く、1文字は int のコードです）。"
                            "文字コード列は tape の区画へ数値で"
                            f"置き、要素を直接読んでください"
                            f"（例: {name}[100 + i]、部分列は"
                            "開始位置と長さの添字計算）。")
                # Complex-number fields from a Mandelbrot
                # scan (compiler147): data.real/imag/
                # magnitude/escape were all bare TH059.
                # There is no complex/float type; a point is
                # a pair of fixed-point ints.
                if meth in ("real", "imag", "magnitude",
                            "escape", "iterations"):
                    return (f"tape に `.{meth}` フィールドは"
                            "ありません（複素数型は無く、要素は"
                            "スカラだけです）。複素数は固定小数点"
                            "の int の組で持ちます（例: 実部 "
                            f"{name}[2 * p]、虚部 "
                            f"{name}[2 * p + 1]、大きさの判定は "
                            "x * x + y * y、発散回数は反復回数の"
                            "変数そのもの）。")
                # Board fields from an N-queens scan
                # (compiler148): col.row/column/diagonal/
                # solutions were all bare TH059.  There is no
                # board/record type; a placement is one tape
                # element per row.
                if meth in ("row", "column", "diagonal",
                            "solutions", "solution", "board"):
                    return (f"tape に `.{meth}` フィールドは"
                            "ありません（盤面・構造体型は無く、"
                            "要素はスカラだけです）。配置は行"
                            "ごとの列番号を要素に持ちます（例: "
                            f"{name}[row] がその行の列、対角の"
                            "衝突は列の差の絶対値と行の差の"
                            "比較、解の個数は数えた変数"
                            "そのもの）。")
                # Perceptron fields from a training scan
                # (compiler149): w.bias/weights/epoch/error/
                # loss etc. were bare TH059 (weights and
                # epoch did-you-meaned to Height/Touch).
                # There is no model/record type; weights and
                # bias are tape elements, epoch/error counts
                # are plain variables.
                if meth in ("bias", "weights", "epoch",
                            "epochs", "error", "errors",
                            "loss", "accuracy", "output",
                            "input", "activation"):
                    return (f"tape に `.{meth}` フィールドは"
                            "ありません（モデル・構造体型は"
                            "無く、要素はスカラだけです）。"
                            "重みとバイアスは要素そのもの"
                            f"（例: {name}[0] / {name}[1] / "
                            f"バイアス {name}[2]、入力・出力は"
                            "別の tape の区画）、"
                            "エポック数・誤差数・損失は"
                            "数えた変数そのものです。")
                # Huffman-tree fields from a coding scan
                # (compiler150): node.left/right/depth were
                # did-you-meaned to Left/Right/Width, the
                # rest were bare TH059.  There is no tree/
                # record type; a node is a tape index and
                # weight/parent/children are elements of
                # separate tapes.
                if meth in ("left", "right", "children",
                            "child", "leaf", "code", "codes",
                            "depth", "frequency", "freq",
                            "symbol"):
                    return (f"tape に `.{meth}` フィールドは"
                            "ありません（木・符号表・構造体型は"
                            "無く、要素はスカラだけです）。"
                            "節点は tape の添字そのもので、"
                            "重み・親・左右の子は別の tape の"
                            f"要素（例: weight[{name}] / "
                            f"parent[{name}] / left[{name}] / "
                            f"right[{name}]）、深さ・符号長は"
                            "親を辿って数えた変数、符号は"
                            "その経路の左右を 0/1 で tape の"
                            "区画へ置いてください。")
                # PRNG / shuffle fields from an xorshift
                # scan (compiler153): stats.state/.random/
                # .deck/.card/.draw/.shuffle/.next/.rng were
                # all bare TH059, and .seed was explained
                # only as a CRC initial value.  There is no
                # RNG/deck/record type; the state is an int
                # variable, the deck is tape elements, and
                # the next value is an fpgm fn.
                if meth in ("seed", "state", "random",
                            "deck", "card", "draw",
                            "shuffle", "next", "rng"):
                    return (f"tape に `.{meth}` フィールドは"
                            "ありません（乱数生成器・山札・"
                            "レコード型は無く、要素はスカラ"
                            "だけです）。種・状態は int 変数"
                            "そのもの（例: var s: int = "
                            "44257;）、次の値は fpgm 内 fn"
                            "（例: s = next16(s);）、山札・"
                            "カードは tape の要素"
                            f"（例: {name}[i]）で持ち、"
                            "シャッフルは Fisher-Yates の"
                            "交換ループで書いてください。")
                # CRC register fields from a checksum scan
                # (compiler151): data.crc/.checksum/.poly/
                # .table etc. were all bare TH059.  There is
                # no CRC/record type; the remainder register
                # is an int variable, the polynomial and
                # initial value are int constants, a lookup
                # table is a tape region, and a byte is an
                # int code element.
                if meth in ("crc", "checksum", "polynomial",
                            "digest", "register",
                            "remainder", "table", "byte",
                            "octet", "poly", "init"):
                    return (f"tape に `.{meth}` フィールドは"
                            "ありません（CRC・レジスタ型は"
                            "無く、要素はスカラだけです）。"
                            "剰余レジスタは int 変数そのもの"
                            "（例: var crc: int = 65535;）、"
                            "生成多項式・初期値は int 定数"
                            "（例: 4129 / 65535）、入力"
                            "バイトは要素の int コード"
                            f"（{name}[i]）、参照表は別の "
                            "tape の区画へ while ループで"
                            "生成してください。")
                # RSA fields from a toy-RSA scan
                # (compiler152): stats.ciphertext/
                # .plaintext/.modulus/.exponent/.key etc.
                # were all bare TH059.  There is no RSA/
                # key/record type; primes, modulus,
                # exponents and the two texts are int
                # variables or tape elements, and modular
                # exponentiation is an fpgm fn.
                if meth in ("ciphertext", "plaintext",
                            "modulus", "exponent", "key",
                            "prime", "public", "private",
                            "cipher", "message"):
                    return (f"tape に `.{meth}` フィールドは"
                            "ありません（RSA・鍵・レコード型は"
                            "無く、要素はスカラだけです）。"
                            "平文・暗号文・法・指数・鍵は int "
                            "変数そのものか要素"
                            f"（例: {name}[0] が暗号文、"
                            f"{name}[1] が復号結果）、"
                            "冪剰余は fpgm 内 fn の二乗・"
                            "乗算ループで計算してください。")
                # Quicksort fields from an explicit-stack
                # scan (compiler154): a.pivot/.stack/.sorted/
                # .swap were bare TH059 and a.top was
                # did-you-meaned to the Top selector.  The
                # array and the pending-range stack are tape
                # elements; pivot/top are int variables /
                # the element under the stack pointer.
                if meth in ("pivot", "stack", "sorted",
                            "swap", "top"):
                    return (f"tape に `.{meth}` フィールドは"
                            "ありません（配列・スタック・"
                            "レコード型は無く、要素はスカラ"
                            "だけです）。対象列と未処理区間の"
                            "スタックは tape の要素、ピボットは"
                            " int 変数そのもの、スタック先端は"
                            f"添字変数の下の要素（例: {name}[sp"
                            " - 1]、区間なら lo / hi の2要素）で"
                            "持ち、交換は一時変数経由、並べ替え"
                            "済みかは走査ループで確かめて"
                            "ください。")
                # Heapsort fields from a max-heap scan
                # (compiler155): a.heap/.extract were bare
                # TH059 and a.sift was did-you-meaned to
                # the Shift selector method (.root/.child/
                # .parent/.max/.min already explain
                # themselves).  The heap is the tape
                # itself; root/children are index
                # arithmetic, sift-down is a while loop.
                if meth in ("heap", "sift", "extract"):
                    return (f"tape に `.{meth}` フィールドは"
                            "ありません（ヒープ・レコード型は"
                            "無く、要素はスカラだけです）。"
                            "ヒープは tape の要素そのもので、"
                            f"根は {name}[0]、添字 i の子は "
                            f"{name}[2 * i + 1] / "
                            f"{name}[2 * i + 2]、親は "
                            f"{name}[(i - 1) / 2] です。"
                            "sift-down は大きい方の子と"
                            "比較して一時変数で交換する "
                            "while ループ、最大値の取り出しは"
                            f" {name}[0] と末尾の交換です。")
                # Mergesort fields from a bottom-up merge
                # scan (compiler156): a.merge/.aux/.buffer/
                # .run/.mid/.left_half/.right_half/.merged
                # were all bare TH059.  The auxiliary array
                # is a second tape; run width and the
                # lo/mid/hi boundaries are int variables.
                if meth in ("merge", "aux", "buffer",
                            "run", "mid", "left_half",
                            "right_half", "merged"):
                    return (f"tape に `.{meth}` フィールドは"
                            "ありません（マージ・補助配列・"
                            "レコード型は無く、要素はスカラ"
                            "だけです）。補助配列は別の tape"
                            f"（例: tape<int, 10> tmp; として "
                            f"tmp[k] へ書き戻しは {name}[k] = "
                            "tmp[k];）、区間の幅と lo / mid / "
                            "hi の境界は int 変数そのもの、"
                            "左右の半分は添字の範囲"
                            f"（{name}[lo] .. {name}[mid - 1] "
                            f"と {name}[mid] .. {name}[hi - 1]）"
                            "で持ち、併合は小さい方を選ぶ "
                            "while ループで書いてください。")
                # Radix-sort fields from an LSD scan
                # (compiler157): a.bucket/.buckets/.counts/
                # .pass/.radix/.histogram were bare TH059
                # and a.digit was did-you-meaned to the
                # Right selector (.count/.frequency/
                # .exponent already explain themselves).
                # Buckets/counts are a second tape; digit,
                # pass and the exponent are int variables.
                if meth in ("bucket", "buckets", "counts",
                            "digit", "pass", "radix",
                            "histogram"):
                    return (f"tape に `.{meth}` フィールドは"
                            "ありません（基数・バケット・"
                            "レコード型は無く、要素はスカラ"
                            "だけです）。バケット／度数表は"
                            "別の tape（例: tape<int, 10> "
                            "cnt; として cnt[dig]）、出力先も"
                            "別の tape、桁・パス・指数は int "
                            "変数そのもの（例: var exp: int "
                            "= 1; として桁は "
                            f"({name}[i] / exp) % 10）で持ち、"
                            "数えて累積位置へ散らす "
                            "while ループで書いてください。")
                # Floyd-Warshall fields from an
                # all-pairs scan (compiler158):
                # a.dist/.path/.vertex/.edge/.matrix/
                # .graph/.prev were bare TH059
                # (.distance/.next already explain
                # themselves in edit-distance / RNG
                # contexts).  The distance matrix is
                # a flattened tape; vertices, edges
                # and the via vertex are int
                # variables / index arithmetic.
                if meth in ("dist", "path", "vertex",
                            "edge", "matrix", "graph",
                            "prev"):
                    return (f"tape に `.{meth}` フィールドは"
                            "ありません（グラフ・行列・"
                            "レコード型は無く、要素はスカラ"
                            "だけです）。距離行列は1次元へ"
                            "平坦化した tape（例: "
                            "tape<int, 25> d; として "
                            f"d[i * 5 + j]。{name} 自体が"
                            "その表です）、頂点・経由点・"
                            "辺の端点は int 変数そのもの、"
                            "経路の復元用の中継点も別の "
                            "tape の要素で持ち、全点対の"
                            "緩和は k / i / j の三重 "
                            "while ループで "
                            "d[i * 5 + k] + d[k * 5 + j] "
                            "と比較して書いてください。")
                # Sieve fields from an Eratosthenes
                # scan (compiler159): c.primes/
                # .is_prime/.composite/.marked/
                # .largest/.sieve/.multiples were
                # bare TH059 (.prime already explains
                # itself in the RSA context, .count
                # as tape length).  The composite
                # table is the tape itself; counts
                # and the largest prime are plain
                # int variables.
                if meth in ("primes", "is_prime",
                            "composite", "marked",
                            "largest", "sieve",
                            "multiples"):
                    return (f"tape に `.{meth}` フィールドは"
                            "ありません（篩・素数表・"
                            "レコード型は無く、要素はスカラ"
                            "だけです）。合成数表は要素"
                            "そのもの（例: tape<int, 101> "
                            f"c; として {name}[m] = 1; が"
                            "倍数の印、素数判定は "
                            f"{name}[i] == 0）、素数の個数・"
                            "印を付けた個数・最大の素数は"
                            "数えた int 変数そのもので"
                            "持ち、倍数の走査は "
                            "m = p * p から m += p の "
                            "while ループで書いてください。")
                # Image-convolution fields from a Sobel
                # scan (compiler160): img.pixels/.pixel/
                # .kernel/.rows/.cols/.channels/.stride/
                # .convolution/.sobel/.blurred/.grayscale
                # were bare TH059 and .width/.height
                # did-you-meaned to the Width/Height
                # selectors (.edge already explains
                # itself in the graph context).  Pixels
                # are tape elements; the kernel and the
                # output are other tapes; dimensions
                # are int constants/variables.
                if meth in ("pixels", "pixel", "kernel",
                            "width", "height", "rows",
                            "cols", "channels", "stride",
                            "convolution", "sobel",
                            "blurred", "grayscale"):
                    return (f"tape に `.{meth}` フィールドは"
                            "ありません（画像・カーネル・"
                            "レコード型は無く、要素はスカラ"
                            "だけです）。画素は要素そのもの"
                            "（例: tape<int, 25> img; として "
                            f"{name}[y * 5 + x] が輝度）、"
                            "幅・高さ・行数・列数・"
                            "チャンネル数・ストライドは "
                            "int 定数／変数、カーネルと"
                            "出力先は別の tape（例: "
                            "tape<int, 9> kern; "
                            "tape<int, 9> out;）で持ち、"
                            "畳み込みは y / x / ky / kx の"
                            "四重 while ループで "
                            "kern[ky * 3 + kx] * "
                            "img[(y + ky - 1) * 5 + "
                            "(x + kx - 1)] を累積して"
                            "書いてください。")
                # Base64 fields from an encoding scan
                # (compiler161): data.bytes/.chars/
                # .text/.encoded/.decoded/.alphabet/
                # .padding/.sextets/.base64/.ascii
                # were bare TH059 (.byte/.codes
                # already explain themselves in the
                # CRC/Huffman contexts, .length is
                # the tape length).  Input bytes,
                # sextets and output character codes
                # are tape elements; the pad count
                # is an int variable.
                if meth in ("bytes", "chars", "text",
                            "encoded", "decoded",
                            "alphabet", "padding",
                            "sextets", "base64",
                            "ascii"):
                    return (f"tape に `.{meth}` フィールドは"
                            "ありません（文字列・バイト列・"
                            "レコード型は無く、要素はスカラ"
                            "だけです）。入力バイト・"
                            "6ビット値・出力文字コードは"
                            "要素そのもの（例: "
                            "tape<int, 8> data; "
                            "tape<int, 12> sext; として "
                            f"{name}[i] がバイト値、"
                            "3バイトを (b0 << 16) | "
                            "(b1 << 8) | b2 に詰めて "
                            ">> 18 / >> 12 / >> 6 / >> 0 "
                            "と & 63 で取り出します）、"
                            "アルファベット対応は範囲分岐"
                            "（0..25 は 65 + s、26..51 は "
                            "71 + s、52..61 は s - 4、"
                            "62 は 43、63 は 47）、"
                            "パディング個数は int 変数、"
                            "長さは .length で持ちます。")
                # Run-length fields from an RLE scan
                # (compiler162): data.runs/.symbols/
                # .packed/.compressed/.runlength/
                # .repeats/.pairs/.run_count/
                # .encoded_length were bare TH059
                # (.counts already explains itself in
                # the radix context, .count as tape
                # length, .encoded/.decoded in the
                # Base64 context).  Counts and symbols
                # are separate tapes; the run count
                # is an int variable.
                if meth in ("runs", "symbols", "packed",
                            "compressed", "runlength",
                            "repeats", "pairs",
                            "run_count",
                            "encoded_length"):
                    return (f"tape に `.{meth}` フィールドは"
                            "ありません（圧縮・ラン・"
                            "レコード型は無く、要素はスカラ"
                            "だけです）。連続回数と記号は"
                            "別の tape（例: tape<int, 4> "
                            "counts; tape<int, 4> symbols; "
                            f"として counts[r] / symbols[r]、"
                            f"入力は {name}[i]）、ランの個数・"
                            "符号化後の長さは数えた int "
                            "変数そのもので持ち、同じ記号が"
                            "続く間 cnt を増やす while "
                            "ループで書いてください。")
                # Varint fields from an LEB128 scan
                # (compiler163): data.varint/.leb128/
                # .encoded_bytes/.byte_count/
                # .continuation/.payload/.zigzag/
                # .octets/.chunks were bare TH059
                # (.bytes/.encoded already explain
                # themselves in the Base64 context).
                # Values and encoded bytes are tape
                # elements; the encoded length is an
                # int variable.
                if meth in ("varint", "leb128",
                            "encoded_bytes", "byte_count",
                            "continuation", "payload",
                            "zigzag", "octets", "chunks"):
                    return (f"tape に `.{meth}` フィールドは"
                            "ありません（可変長符号化・"
                            "バイト列・レコード型は無く、"
                            "要素はスカラだけです）。"
                            "元の値・符号化バイト・復号値は"
                            "要素そのもの（例: "
                            "tape<int, 7> values; "
                            "tape<int, 13> encoded; として "
                            f"values[i] / {name}[pos]、"
                            "v & 127 を書いて v >> 7 し、"
                            "残れば継続ビット | 128 を"
                            "立てます）、符号化後の長さは"
                            "数えた int 変数そのもので"
                            "持ち、while ループで書いて"
                            "ください。")
                # UTF-8 fields from an encoding scan
                # (compiler164): data.utf8/.codepoints/
                # .codepoint/.unicode/.scalar/
                # .surrogate/.encoding/.utf8_bytes/
                # .byte_length/.lead/.trailing were
                # bare TH059 (.bytes/.encoded already
                # explain themselves in the Base64
                # context).  Code points and encoded
                # bytes are tape elements; the encoded
                # length is an int variable.
                if meth in ("utf8_bytes", "byte_length",
                            "codepoints", "codepoint",
                            "unicode", "surrogate",
                            "encoding", "scalar", "utf8",
                            "lead", "trailing"):
                    return (f"tape に `.{meth}` フィールドは"
                            "ありません（UTF-8・文字列・"
                            "バイト列・レコード型は無く、"
                            "要素はスカラだけです）。"
                            "コードポイント・符号化バイト・"
                            "復号値は要素そのもの（例: "
                            "tape<int, 5> points; "
                            "tape<int, 13> encoded; として "
                            f"points[i] / {name}[pos]、"
                            "cp の範囲で 192 | (cp >> 6) / "
                            "128 | (cp & 63) 等を書きます）、"
                            "符号化後の長さは数えた int "
                            "変数そのもので持ち、while "
                            "ループで書いてください。")
                # Hamming fields from an error-
                # correction scan (compiler165):
                # data.parity/.syndrome/.codeword/
                # .data_bits/.parity_bits/.hamming/
                # .ecc/.corrected were bare TH059
                # (.checksum/.errors already explain
                # themselves in the CRC / perceptron
                # contexts).  Bits are tape elements;
                # parity and syndrome are int vars.
                if meth in ("parity", "syndrome",
                            "codeword", "data_bits",
                            "parity_bits", "hamming",
                            "ecc", "corrected"):
                    return (f"tape に `.{meth}` フィールドは"
                            "ありません（誤り訂正符号・"
                            "ビット列・レコード型は無く、"
                            "要素はスカラだけです）。"
                            "データビット・符号語・訂正後は"
                            "要素そのもの（例: "
                            "tape<int, 4> data; "
                            "tape<int, 7> code; として "
                            f"data[i] / {name}[i]、"
                            "パリティは対象ビットの和 % 2）、"
                            "シンドロームは int 変数そのもの"
                            "で持ち、while ループで書いて"
                            "ください。")
                # Topological-sort fields from a Kahn
                # scan (compiler166): data.indegree/
                # .topo_order/.topological_order/.order/
                # .dag/.vertices/.dependencies/
                # .prerequisites/.visited/.queue were
                # bare TH059.  Edges, indegrees, order
                # and queue are tape elements; the
                # processed count is an int variable.
                if meth in ("indegree", "topo_order",
                            "topological_order", "order",
                            "dag", "vertices",
                            "dependencies",
                            "prerequisites", "visited",
                            "queue"):
                    return (f"tape に `.{meth}` フィールドは"
                            "ありません（有向グラフ・依存"
                            "関係・レコード型は無く、要素は"
                            "スカラだけです）。辺・入次数・"
                            "順序・キュー・訪問済みは要素"
                            "そのもの（例: tape<int, 18> "
                            "edges; tape<int, 7> indeg; "
                            "として辺は (始点, 終点) の"
                            "2つ組を平坦化し "
                            f"edges[e * 2] / {name}[v]、"
                            "入次数0の頂点からキューで"
                            "処理します）、処理済み数は "
                            "int 変数そのもので持ち、while "
                            "ループで書いてください。")
                # LIS fields from a longest-increasing-
                # subsequence scan (compiler167):
                # data.lis/.subsequence/.tails/
                # .predecessor/.pred/.dp/.best were bare
                # TH059 (.length is a real tape member).
                # Input, dp table, predecessors and the
                # subsequence are tape elements; the best
                # index/length are int variables.
                if meth in ("lis", "subsequence", "tails",
                            "predecessor", "pred", "dp",
                            "best"):
                    return (f"tape に `.{meth}` フィールドは"
                            "ありません（部分列・動的計画法・"
                            "レコード型は無く、要素は"
                            "スカラだけです）。入力列・dp表・"
                            "前任者・部分列・tailsは要素"
                            "そのもの（例: tape<int, 16> a; "
                            "tape<int, 16> dp; として "
                            f"a[j] < a[i] なら dp[j] + 1 と "
                            f"{name}[i] を比べ、前任者を "
                            "pred[i] = j と記録して末尾から"
                            "たどります）、最良の添字・長さは "
                            "int 変数そのもので持ち、while "
                            "ループで書いてください。")
                # Max-flow fields from an Edmonds-Karp
                # scan (compiler168): cap.flow/.residual/
                # .source/.sink/.bottleneck/.max_flow were
                # bare TH059 (.capacity already explains
                # itself as the tape-length guess and
                # .parent in the union-find context above).
                # Capacities, flows and parents are tape
                # elements; source/sink/total/bottleneck
                # are int variables.
                if meth in ("flow", "residual", "source",
                            "sink", "bottleneck",
                            "max_flow"):
                    return (f"tape に `.{meth}` フィールドは"
                            "ありません（ネットワークフロー・"
                            "レコード型は無く、要素は"
                            "スカラだけです）。容量・流量・"
                            "親は要素そのもの（例: "
                            "tape<int, 36> cap; "
                            "tape<int, 36> flow; として "
                            f"cap[u * 6 + v] - flow[u * 6 + v] "
                            f"が残余容量、{name}[i] が要素）、"
                            "始点・終点・総流量・ボトル"
                            "ネックは int 変数そのもので"
                            "持ち、while ループで書いて"
                            "ください。")
                # Bellman-Ford fields (compiler169):
                # dist.distances/.negative_cycle/
                # .shortest_path/.relax were bare TH059
                # (.dist/.distance/.weight/.predecessor
                # already explain themselves in the
                # Floyd / edit-distance / knapsack / LIS
                # contexts).  Distances and edge
                # endpoints/weights are tape elements;
                # the negative-cycle flag is an int.
                if meth in ("distances", "negative_cycle",
                            "shortest_path", "relax"):
                    return (f"tape に `.{meth}` フィールドは"
                            "ありません（最短路・"
                            "レコード型は無く、要素は"
                            "スカラだけです）。距離・辺の"
                            "始点・終点・重みは要素そのもの"
                            "（例: tape<int, 5> dist; "
                            "tape<int, 10> ew; として "
                            f"dist[eu[e]] + ew[e] と {name}[ev[e]] "
                            "を比べる緩和）、負閉路の有無・"
                            "緩和回数は int 変数そのもので"
                            "持ち、while ループで書いて"
                            "ください。")
                # Viterbi fields (compiler170):
                # dp.viterbi/.emission/.transition/
                # .observation(s)/.backpointer(s)/
                # .state_sequence/.trellis/
                # .log_probability/.states were bare
                # TH059 (.path already explains itself
                # in the Floyd context).  Scores,
                # transitions, emissions, observations
                # and backpointers are tape elements;
                # the best state/score are ints.
                if meth in ("viterbi", "emission",
                            "transition", "observation",
                            "observations", "backpointer",
                            "backpointers",
                            "state_sequence", "trellis",
                            "log_probability", "states"):
                    return (f"tape に `.{meth}` フィールドは"
                            "ありません（隠れマルコフ・"
                            "レコード型は無く、要素は"
                            "スカラだけです）。初期・遷移・"
                            "出力スコア（対数確率の整数化）・"
                            "観測列・dp表・逆ポインタ・"
                            "状態列は要素そのもの（例: "
                            "tape<int, 18> dp; "
                            "tape<int, 18> bp; として "
                            f"dp[t * 3 + cur] と {name}[t]、"
                            "前状態を bp[t * 3 + cur] に"
                            "記録して末尾からたどります）、"
                            "最良の状態・スコアは int "
                            "変数そのもので持ち、while "
                            "ループで書いてください。")
                # A* fields (compiler171): grid.astar/
                # .heuristic/.open_list/.closed_list/
                # .g_score/.f_score/.came_from/.expanded
                # were bare TH059 (.parent/.cost already
                # explain themselves in the Kruskal /
                # knapsack contexts).  Terrain cost, g
                # score, came-from and open/closed state
                # are tape elements; the heuristic is
                # computed from the index, the expanded
                # count is an int.
                if meth in ("astar", "heuristic",
                            "open_list", "closed_list",
                            "g_score", "f_score",
                            "came_from", "expanded"):
                    return (f"tape に `.{meth}` フィールドは"
                            "ありません（A*探索・"
                            "レコード型は無く、要素は"
                            "スカラだけです）。地形コスト・"
                            "gスコア・親（came-from）・"
                            "open/closed状態は要素そのもの"
                            "（例: tape<int, 35> gscore; "
                            "tape<int, 35> state; として "
                            f"gscore[v] と {name}[v]、"
                            "ヒューリスティックは添字から"
                            "マンハッタン距離で計算し、"
                            "f = g + h が最小の open 要素を"
                            "走査で選びます）、展開数は int "
                            "変数そのもので持ち、while "
                            "ループで書いてください。")
                # Manacher fields (compiler172):
                # s.manacher/.palindrome/.radius/.radii/
                # .center/.centre/.d1/.d2/.longest/.start
                # were bare TH059 (.length is real and
                # .substring already explains itself).
                # Character codes and the odd/even radii
                # are tape elements; the longest length
                # and its start are ints.
                if meth in ("manacher", "palindrome",
                            "radius", "radii", "center",
                            "centre", "d1", "d2",
                            "longest", "start"):
                    return (f"tape に `.{meth}` フィールドは"
                            "ありません（回文・レコード型は"
                            "無く、要素はスカラだけです）。"
                            "文字コード・奇数中心の半径 d1・"
                            "偶数中心の半径 d2 は要素そのもの"
                            "（例: tape<int, 12> s; "
                            "tape<int, 12> d1; として "
                            f"s[i - k] / s[i + k] と {name}[i]、"
                            "中心は添字 i、既知の右端 l / r "
                            "から鏡像の半径を流用します）、"
                            "最長回文の長さ・開始位置は int "
                            "変数そのもので持ち、while "
                            "ループで書いてください。")
                # Fenwick fields (compiler173):
                # bit.fenwick/.bit/.prefix_sum/.prefix/
                # .lowbit/.range_sum/.total/.find_kth/
                # .kth were bare TH059 (find_kth
                # did-you-meaned to Width; .length is
                # real and .size already explains
                # itself).  The array, the BIT array
                # and prefix sums are tape elements;
                # totals and the kth position are ints.
                if meth in ("fenwick", "bit",
                            "prefix_sum", "prefix",
                            "lowbit", "range_sum",
                            "total", "find_kth", "kth"):
                    return (f"tape に `.{meth}` フィールドは"
                            "ありません（Fenwick木・"
                            "レコード型は無く、要素は"
                            "スカラだけです）。元の配列・"
                            "bit配列・累積和は要素そのもの"
                            "（例: tape<int, 13> bit; "
                            "として bit[j]、1始まりの添字を "
                            "lowbit（j & (0 - j)）で進め／"
                            "戻します）、合計・区間和・"
                            "k番目の位置は int 変数そのもの"
                            "で持ち、while ループで書いて"
                            "ください。")
                # Minimax fields (compiler174, system A):
                # board.minimax/.alpha/.beta/.best_move/
                # .bestmove/.score/.turn/.player/
                # .opponent/.moves/.legal_moves/
                # .game_over/.nodes were bare TH059 and
                # .winner did-you-meaned to Inner
                # (.length is real; .value/.depth already
                # explain themselves).  The board and the
                # per-move values are tape elements; the
                # best move/value, alpha/beta and the
                # node count are ints.
                _C174_A_FIELDS = (
                    "minimax", "alpha", "beta",
                    "best_move", "bestmove", "score",
                    "winner", "turn", "player",
                    "opponent", "moves", "legal_moves",
                    "game_over", "nodes")
                if meth in _C174_A_FIELDS:
                    return (f"tape に `.{meth}` フィールドは"
                            "ありません（minimax・盤面・"
                            "レコード型は無く、要素は"
                            "スカラだけです）。盤面・勝ち筋・"
                            "手ごとの評価値は要素そのもの"
                            "（例: tape<int, 9> board; "
                            "tape<int, 9> vals; として "
                            f"board[i] と {name}[i]、"
                            "空きマスを走査して着手し、"
                            "勝敗を判定して戻します）、"
                            "最良手・評価値・alpha / beta・"
                            "探索ノード数は int 変数そのもの"
                            "で持ち、while ループで書いて"
                            "ください。")
                # Tarjan fields (compiler175, system A):
                # disc.tarjan/.scc/.lowlink/.low/.disc/
                # .discovery/.index/.onstack/.on_stack/
                # .component(s)/.comp/.kosaraju/
                # .condensation were bare TH059
                # (.stack already explains itself in
                # the quicksort context).  Adjacency,
                # discovery times, lowlinks, on-stack
                # flags, component ids and the explicit
                # DFS frames are tape elements; the
                # counter, stack pointer and component
                # count are ints.
                _C175_A_FIELDS = (
                    "tarjan", "scc", "lowlink", "low",
                    "disc", "discovery", "index",
                    "onstack", "on_stack", "component",
                    "components", "comp", "kosaraju",
                    "condensation")
                if meth in _C175_A_FIELDS:
                    return (f"tape に `.{meth}` フィールドは"
                            "ありません（Tarjan・強連結成分・"
                            "レコード型は無く、要素は"
                            "スカラだけです）。隣接リスト・"
                            "発見時刻・lowlink・スタック上"
                            "フラグ・成分番号・明示DFS"
                            "フレームは要素そのもの"
                            "（例: tape<int, 9> disc; "
                            "tape<int, 9> low; として "
                            f"disc[v] と {name}[v]、"
                            "low[v] が disc[v] と等しい"
                            "頂点でスタックから成分を"
                            "切り出します）、時刻カウンタ・"
                            "スタック先端・成分数は int "
                            "変数そのもので持ち、while "
                            "ループで書いてください。")
                if meth in ("sort_by", "sortBy"):
                    return (f"tape に `.{meth}()` はありません"
                            "（比較関数・キー関数も渡せません）。"
                            "重みのようなキーの添字を見て"
                            "for / while ループで交換して"
                            "ください（例: 辺の3つ組なら "
                            f"{name}[22 + e * 3] 同士を比較）。")
                if meth in ("weight", "value", "cost",
                            "price"):
                    return (f"tape に `.{meth}` フィールドは"
                            "ありません（構造体・レコード型は"
                            "無く、要素はスカラだけです）。"
                            "重さと価値のような組は、別の "
                            "tape か同じ tape の離れた区画に"
                            f"分けてください（例: {name}[i] と "
                            f"{name}[10 + i]）。")
                if meth == "add":
                    return (f"tape に集合の `.{meth}()` は"
                            "ありません（長さ固定です）。"
                            "訪問済み等の集合は要素の 0/1 で"
                            f"表してください（例: {name}[u] = 1; "
                            f"if ({name}[u] == 0) {{ ... }}）。")
                if meth in ("indexOf", "find", "contains",
                            "startsWith", "endsWith", "has",
                            "includes"):
                    return (f"tape に検索メソッド `.{meth}()` "
                            "はありません。for / while ループで"
                            "要素を比較してください（部分列の"
                            "検索も添字の計算で書きます。例: "
                            f"for (var i: int = 0; i < "
                            f"{name}.length; i += 1) "
                            f"{{ if ({name}[i] == 3) "
                            "{ ... } }）。")
                # Queue spellings from a BFS maze scan
                # (compiler144): append/enqueue/dequeue/
                # empty/front/back/peek were bare TH059 and
                # shift did-you-meaned to the Shift selector
                # method.
                if meth in ("append", "enqueue", "dequeue",
                            "shift", "front", "back", "peek"):
                    return (f"tape にキュー操作 `.{meth}()` "
                            "はありません（長さ固定です）。"
                            "キューは tape の区画と head / "
                            "tail 添字で管理してください"
                            f"（例: {name}[100 + tail] = v; "
                            "tail += 1; / v = "
                            f"{name}[100 + head]; head += 1;）。")
                if meth in ("empty", "isEmpty", "is_empty"):
                    return (f"tape に `.{meth}()` はありません"
                            "（長さ固定です）。キューの空判定は"
                            "添字の比較で書いてください"
                            "（例: while (head < tail) "
                            "{ ... }）。")
                if meth in ("push", "pop"):
                    return (f"tape に `.{meth}()` はありません"
                            "（長さ固定です）。スタックは添字"
                            "変数で管理してください（例: "
                            f"{name}[sp] = v; sp += 1; / "
                            f"sp -= 1; v = {name}[sp];）。")
                if meth in ("slice", "copy", "join", "reverse",
                            "sort", "fill"):
                    return (f"tape に `.{meth}()` はありません。"
                            "for ループで要素ごとに処理して"
                            "ください（部分列なら開始位置と"
                            "長さの添字計算で表します）。")
                return (f"tape に集計メソッド `.{meth}()` は"
                        "ありません。for ループで要素を回して"
                        "累積してください（例: var s: int = 0; "
                        f"for (var i: int = 0; i < {name}.length; "
                        f"i += 1) {{ s += {name}[i]; }}）。")
        for c in chain:
            parts = c.split(".")
            fix = _close(parts[0], _SELECTOR_HEADS)
            if fix:
                return (f"`{parts[0]}` は既知のセレクタではありません。"
                        f"もしかして `{fix}` ですか。")
            for part in parts[1:]:
                fix = _close(part, _SELECTOR_MEMBERS)
                if fix:
                    return (f"`{c}` の `{part}` は既知のメンバーでは"
                            f"ありません。もしかして `{fix}` ですか。")
        if code == "TH014":
            m = re.search(r"\.(Width|Height)\.(AlignToGrid|ShiftX|"
                          r"ShiftY|Shift|Touch)\b", text)
            if m:
                dim = m.group(1)
                return (f"`.{dim}` はステムの寸法で、位置の拘束・"
                        f"変位には使えません。寸法を固定するなら "
                        f".{dim}.ConstrainTo(Tokens.<名前>)、位置を"
                        f"拘束するなら `.{dim}` を外して"
                        " AlignToGrid() 等を使ってください。")
        if code == "TH004":
            return ("その要素が輪郭に無い場合は、Contour[i].Extremes.* "
                    "（iは0始まりの輪郭番号）で直接指定できます。"
                    "頂点番号で指定する場合は unsafe(RawPoints) "
                    "glyph(\"...\") { raw_pt(n)... } の形が必要です"
                    "（nは物理頂点番号で、範囲検査されません）。")
        if code == "TH067":
            return ("候補が複数あります。Contour[i].Extremes.* "
                    "（iは0始まりの輪郭番号。複数輪郭では各輪郭に"
                    "両軸）で対象を一意に絞ってください。頂点番号で"
                    "指定する場合は unsafe(RawPoints) "
                    "glyph(\"...\") { raw_pt(n)... } の形が必要です"
                    "（nは物理頂点番号で、範囲検査されません）。")
    if code == "TH043":
        # Empty glyph name (compiler161 handoff): bare TH043,
        # unlike the length wording for over-long names.
        if re.search(r'\bglyph\s*\(\s*""', text):
            return ("グリフ名が空です。文字そのものか post 名で"
                    "書いてください（例: glyph(\"H\")）。")
        # compiler163 handoff: a 64-byte glyph name was bare
        # TH043; any non-empty glyph name reaching TH043 is
        # over the length limit (post-normalised included).
        if re.search(r'\bglyph\s*\(\s*"[^"]+"', text):
            return ("グリフ名が長すぎます。1〜63バイト"
                    "（post正規化後）の名前で書いてください。")
    if code == "TH001":
        # fn select(...) / var when = ...: the declared name is a
        # reserved word, not a bracket/semicolon problem.
        m = re.search(r"\b(?:fn|var|val|tape(?:<[^>]*>)?)\s+"
                      r"([A-Za-z_][A-Za-z0-9_]*)", text)
        if m and m.group(1) in _RESERVED_WORDS:
            return (f"`{m.group(1)}` は言語の予約語で、関数・変数・"
                    "tape の名前には使えません。別名にしてください。")
        word = _word_at(text, column)
        at = text[column - 1:] if column else ""
        before = text[:column - 1] if column else ""
        # compose() with no component (compiler152 system B
        # handoff): the diagnostic lands on the closing paren
        # and the generic hint never said a component is
        # required.  The multiline form compose(\n) lands on
        # a line holding only ");", so look at the source
        # prefix when the line itself has no compose(.
        # compiler154 handoff: compose(/*x*/) and the
        # line-comment form compose(//x\n) land on the same
        # closing paren but the comment between the parens
        # broke the compose(\s*$ match, and compose(, ...)
        # lands on the leading comma; all three got only the
        # generic hint.  A trailing comma compose("H",) does
        # not match (a component precedes it) and keeps its
        # own hint.
        _empty_compose = (r"\bcompose\s*\((?:\s|/\*.*?\*/"
                          r"|//[^\n]*(?:\n|$))*$")
        # compiler157 handoff: a multi-line block comment
        # between the parens lands on a line holding only
        # "*/);", so `before` is "*/" rather than empty and
        # the prefix-only search missed it.  Joining the
        # prefix with `before` still requires nothing but
        # whitespace/comments after compose(, so a component
        # before the comment cannot match.
        if (at.startswith(")") or at.startswith(",")) and (
                re.search(_empty_compose, before, re.DOTALL)
                or (source and line and line > 1
                    and re.search(
                        _empty_compose,
                        "\n".join(
                            source.splitlines()[:line - 1])
                        + "\n" + before,
                        re.DOTALL))):
            return ("compose には成分グリフが1つ以上要ります"
                    "（例: compose(\"A\", \"acute\");。"
                    "成分なしの複合グリフは書けません）。")
        # Habits from other languages, batch 3 (compiler134
        # real-use: a Brainfuck interpreter in prep, ppem bands
        # on lowercase b/d/p/q).  Each was a bare generic TH001.
        # These keywords parse as plain identifiers, so the
        # diagnostic lands on the token after them; look behind.
        tail = before.rstrip()
        # Habits from other languages, batch 7 (compiler138
        # real-use: a 3-state busy-beaver machine in prep,
        # OpenSymbol alpha/beta/pi, Modify oslash/sterling).
        # Each was a bare generic TH001; when-case was actively
        # misdiagnosed as switch/case, and if-then as a missing
        # brace although the braces were present.
        if word == "case" and _inside_named_block(
                source, line, column, r"\bwhen\s*\("):
            return ("when (ppem) のアームに case は要りません。"
                    "`in 9..11 => ...;` の形で帯を書いて"
                    "ください。")
        if at.startswith("[") and re.search(r"\bin\s*$", before):
            return ("when (ppem) の帯に角括弧は付きません。"
                    "`in 9..11 => ...;` の形で書いてください。")
        # compiler159 handoff: func in fpgm was bare TH001,
        # unlike function/def above.
        if word in ("function", "def", "func") or re.search(
                r"\b(?:function|def|func)$", tail):
            kw = word if word in ("function", "def", "func") \
                else re.search(r"\b(function|def|func)$",
                               tail).group(1)
            return (f"`{kw}` はありません。関数は fpgm 内に "
                    "fn 名前(...) -> 型 { ... } と定義して"
                    "ください。")
        # Top-level block-name misspellings (compiler159
        # handoff): glyphs("A") / metric("H") / kern { ... }
        # / token { ... } were bare TH001 at the block name.
        # The shape guard keeps kern inside metrics (kern =)
        # and the token declaration form (token <name>,
        # handled below) on their own hints.
        if word == "glyphs" and re.match(r"glyphs\s*\(", at):
            return ("`glyphs` ブロックはありません。グリフは "
                    "glyph(\"名前\") { ... } と1字ずつ宣言して"
                    "ください。")
        if word == "metric" and re.match(r"metric\s*\(", at):
            return ("`metric` ブロックはありません。送り幅・"
                    "サイドベアリングは metrics(\"名前\") "
                    "{ advance = 600.funits; } です。")
        if word == "kern" and re.match(r"kern\s*\{", at):
            return ("`kern` ブロックはありません。カーニングは "
                    "kerning { pair(\"H\", \"A\") => "
                    "-40.funits; } です。")
        if word == "token" and re.match(r"token\s*\{", at):
            return ("`token` ブロックはありません。定数・寸法は "
                    "tokens { val 名前 = 80.funits; } です。")
        # More top-level block-name misspellings and fn
        # keyword guesses (compiler160 handoff): preps /
        # prepare / fpgms / cvts / tokenss / metricss /
        # kernings and proc / sub in fpgm were bare TH001,
        # same family as glyphs / func above.  The shape
        # guards keep plain identifiers of the same name on
        # their own hints.
        if word in ("preps", "prepare") and re.match(
                word + r"\s*\{", at):
            return (f"`{word}` ブロックはありません。初期化は "
                    "prep { ... } です。")
        if word == "fpgms" and re.match(r"fpgms\s*\{", at):
            return ("`fpgms` ブロックはありません。関数は "
                    "fpgm { fn 名前(...) -> 型 { ... } } "
                    "です。")
        if word in ("cvts", "tokenss") and re.match(
                word + r"\s*\{", at):
            return (f"`{word}` ブロックはありません。定数・"
                    "寸法は tokens { val 名前 = 80.funits; } "
                    "です。")
        if word == "metricss" and re.match(r"metricss\s*\(",
                                           at):
            return ("`metricss` ブロックはありません。送り幅・"
                    "サイドベアリングは metrics(\"名前\") "
                    "{ advance = 600.funits; } です。")
        if word == "kernings" and re.match(r"kernings\s*\{",
                                           at):
            return ("`kernings` ブロックはありません。"
                    "カーニングは kerning { pair(\"H\", \"A\") "
                    "=> -40.funits; } です。")
        if word in ("proc", "sub", "procedure", "method") and re.match(
                word + r"\s+[A-Za-z_]\w*\s*\(", at):
            return (f"`{word}` はありません。関数は fpgm 内に "
                    "fn 名前(...) -> 型 { ... } と定義して"
                    "ください。")
        # More top-level block guesses and fpgm keyword
        # guesses (compiler161 handoff): glyphs { ... } /
        # functions / constants / variables / pairs / hinting /
        # instructions / cvt / cmap / head / hhea / maxp /
        # post / gasp blocks and import / include / export in
        # fpgm were bare TH001 (procedure / method join proc /
        # sub above; glyphs("A") already guides above).  The
        # spec reserved-word table (2.5.1) and grammar have no
        # import / include / export form, so there is no
        # external-file inclusion or publication syntax.
        if word == "glyphs" and re.match(r"glyphs\s*\{", at):
            return ("`glyphs` ブロックはありません。グリフは "
                    "glyph(\"名前\") { ... } と1つずつ書いて"
                    "ください。")
        if word == "functions" and re.match(
                r"functions\s*\{", at):
            return ("`functions` ブロックはありません。関数は "
                    "fpgm { fn 名前(...) -> 型 { ... } } です。")
        if word == "constants" and re.match(
                r"constants\s*\{", at):
            return ("`constants` ブロックはありません。定数・"
                    "寸法は tokens { val 名前 = 80.funits; } "
                    "です。")
        if word == "variables" and re.match(
                r"variables\s*\{", at):
            return ("`variables` ブロックはありません。変数は "
                    "prep { var 名前: int = ...; } です。")
        if word == "pairs" and re.match(r"pairs\s*\{", at):
            return ("`pairs` ブロックはありません。カーニングは "
                    "kerning { pair(\"H\", \"A\") => "
                    "-40.funits; } です。")
        if word in ("hinting", "instructions") and re.match(
                word + r"\s*\{", at):
            return (f"`{word}` ブロックはありません。"
                    "ヒンティングは glyph 内の拘束と prep / "
                    "fpgm で書きます。")
        if word == "cvt" and re.match(r"cvt\s*\{", at):
            return ("`cvt` ブロックはありません。CVTに登録"
                    "される寸法は tokens { val 名前 = "
                    "80.funits; } です。")
        if word == "cmap" and re.match(r"cmap\s*\{", at):
            return ("`cmap` ブロックはありません。文字の割当は"
                    "グリフ名（文字そのものか post 名）で"
                    "決まります。")
        if word in ("head", "hhea", "maxp", "post", "gasp") \
                and re.match(word + r"\s*\{", at):
            extra = ("post 名はグリフ名で決まります。"
                     if word == "post" else "")
            return (f"`{word}` ブロックはありません。フォントの"
                    "テーブルを直接宣言する形はなく、生成時に"
                    f"作られます。{extra}")
        if word in ("import", "include", "export") and \
                re.match(word + r"\s+(?:[A-Za-z_]\w*\s*\(|\")",
                         at):
            return (f"`{word}` はありません。外部ファイルの"
                    "取り込み・公開の形はなく、定義は同じ"
                    "ファイルに書いてください。")
        # compiler162 handoff: top-level block guesses
        # (font/table/name/OS2/GPOS/axes/metadata etc.),
        # fpgm keyword guesses (lambda/await/subroutine/
        # macro/inline/extern/global), prep keyword guesses
        # (declare/dim/set/assign, diagnostic on the name
        # after the keyword), kerning-internal names
        # misguided to the lambda advice, and // inside a
        # glyph/compose name were bare or misguided TH001.
        if word in ("font", "table", "tables") and re.match(
                word + r"\s*\{", at):
            return (f"`{word}` ブロックはありません。グリフは "
                    "glyph(\"名前\") { ... }、寸法は tokens、"
                    "関数は fpgm とトップレベルに書いて"
                    "ください。")
        if word in ("name", "OS2", "loca", "glyf") and \
                re.match(word + r"\s*\{", at):
            return (f"`{word}` ブロックはありません。"
                    "フォントのテーブルを直接宣言する形は"
                    "なく、生成時に作られます。")
        if word in ("GPOS", "GSUB", "layout", "features",
                    "feature", "script", "language") and \
                re.match(word + r"\s*\{", at):
            return (f"`{word}` ブロックはありません。"
                    "レイアウト宣言はなく、カーニングだけが "
                    "kerning { pair(\"H\", \"A\") => "
                    "-40.funits; } から GPOS として生成"
                    "されます（GSUB は生成されません）。")
        if word in ("axes", "variation", "masters",
                    "instances") and re.match(
                word + r"\s*\{", at):
            return (f"`{word}` ブロックはありません。"
                    "可変フォントの軸・マスター宣言はなく、"
                    "単一スタイルで生成されます。")
        if word in ("anchors", "components") and re.match(
                word + r"\s*\{", at):
            return (f"`{word}` ブロックはありません。"
                    "アンカー・成分の項目はなく、位置は "
                    "glyph 内の拘束、成分は compose(...) で"
                    "書いてください。")
        if word in ("metadata", "info", "settings",
                    "options", "globals") and re.match(
                word + r"\s*\{", at):
            return (f"`{word}` ブロックはありません。"
                    "フォント情報・設定の宣言はなく、生成"
                    "条件は [Render(...)] 属性と CLI／設定"
                    "ファイルで指定します。")
        if word == "lambda" and re.match(
                r"lambda\s+[A-Za-z_]\w*\s*\(", at):
            return ("`lambda` はありません。関数は fpgm 内に "
                    "fn 名前(...) -> 型 { ... } と定義して"
                    "ください（関数を値として渡す形も"
                    "ありません）。")
        if word == "await" and re.match(
                r"await\s+[A-Za-z_]\w*\s*\(", at):
            return ("`async` / `await` はありません。処理は"
                    "同期的に順に実行されます。")
        if word in ("subroutine", "macro", "inline",
                    "extern", "global") and re.match(
                word + r"\s+[A-Za-z_]\w*\s*\(", at):
            return (f"`{word}` はありません。関数は fpgm 内に "
                    "fn 名前(...) -> 型 { ... } と定義して"
                    "ください。")
        # compiler163 handoff: more top-level block guesses
        # (CFF/COLR/SVG/sbix/hmtx/STAT/meta/classes/hints/
        # storage etc.) and fpgm keyword guesses (virtual/
        # override/abstract/final/extends/new/this/self/
        # typeof/sizeof) were bare TH001.
        if word in ("CFF", "COLR", "SVG", "sbix") and \
                re.match(word + r"\s*\{", at):
            return (f"`{word}` ブロックはありません。カラー／"
                    "CFF形式の宣言はなく、単色のTrueType輪郭で"
                    "生成されます。")
        if word in ("hmtx", "vmtx", "vhea") and re.match(
                word + r"\s*\{", at):
            return (f"`{word}` ブロックはありません。フォントの"
                    "テーブルを直接宣言する形はなく、生成時に"
                    "作られます。送り幅は metrics(\"名前\") で"
                    "宣言してください。")
        if word in ("STAT", "fvar", "gvar", "avar") and \
                re.match(word + r"\s*\{", at):
            return (f"`{word}` ブロックはありません。可変"
                    "フォントの軸・マスター宣言はなく、単一"
                    "スタイルで生成されます。")
        if word in ("meta", "nameTable", "fontInfo") and \
                re.match(word + r"\s*\{", at):
            return (f"`{word}` ブロックはありません。フォント"
                    "情報・設定の宣言はなく、生成条件は "
                    "[Render(...)] 属性と CLI／設定ファイルで"
                    "指定します。")
        if word == "unitsPerEm" and re.match(
                r"unitsPerEm\s*\{", at):
            return ("`unitsPerEm` ブロックはありません。"
                    "unitsPerEm の項目はなく、Standalone の"
                    "輪郭入力は 2048 固定です。")
        if word == "glyphOrder" and re.match(
                r"glyphOrder\s*\{", at):
            return ("`glyphOrder` ブロックはありません。"
                    "グリフの順序は glyph(\"名前\") の宣言順で"
                    "決まります。")
        if word in ("classes", "groups", "lookups", "rules",
                    "substitutions", "positioning") and \
                re.match(word + r"\s*\{", at):
            return (f"`{word}` ブロックはありません。レイアウト"
                    "宣言はなく、カーニングだけが kerning "
                    "{ pair(\"H\", \"A\") => -40.funits; } "
                    "から GPOS として生成されます。")
        if word == "hints" and re.match(r"hints\s*\{", at):
            return ("`hints` ブロックはありません。ヒンティング"
                    "は glyph 内の拘束と prep / fpgm で"
                    "書きます。")
        if word == "storage" and re.match(
                r"storage\s*\{", at):
            return ("`storage` ブロックはありません。状態は "
                    "tape の要素へ保存してください（prep で"
                    "初期化し、compute から読めます）。")
        if word in ("virtual", "override", "abstract",
                    "final") and re.match(
                word + r"\s+[A-Za-z_]\w*\s*\(", at) and \
                _inside_named_block(source, line, column,
                                    r"\bfpgm\b"):
            return (f"`{word}` はありません。修飾子を外して "
                    "fn 名前(...) -> 型 { ... } と定義して"
                    "ください。")
        if word == "extends" and re.match(
                r"extends\s+[A-Za-z_]\w*\s*\(", at) and \
                _inside_named_block(source, line, column,
                                    r"\bfpgm\b"):
            return ("`extends` はありません。継承の形はなく、"
                    "関数は fpgm 内に fn 名前(...) -> 型 "
                    "{ ... } と定義してください。")
        if word in ("new", "this", "self") and re.match(
                word + r"\s+[A-Za-z_]\w*\s*\(", at) and \
                _inside_named_block(source, line, column,
                                    r"\bfpgm\b"):
            return (f"`{word}` はありません。オブジェクトの"
                    "生成・参照の形はなく、状態は個別の var か "
                    "tape の要素で持ってください。")
        if word in ("typeof", "sizeof") and re.match(
                word + r"\s+[A-Za-z_]\w*\s*\(", at) and \
                _inside_named_block(source, line, column,
                                    r"\bfpgm\b"):
            return (f"`{word}` はありません。型は宣言時に "
                    "int / bool / px / funits で固定されます。")
        # compiler163 handoff: prep keyword guesses auto /
        # volatile / final / readonly / constant / variable
        # were bare TH001 and register was misguided to the
        # CRC declaration advice; the diagnostic lands on
        # the name after the keyword, so the name-colon
        # shape inside prep keeps `register r;` (CRC) and
        # `var x: register` (TH051) on their own hints.
        _prep_kw = re.search(
            r"\b(declare|dim|set|assign|auto|volatile|final"
            r"|readonly|constant|variable|register"
            # compiler164 handoff: define / extern / own
            # in prep were bare TH001.
            # compiler165 handoff: mutable / transient too.
            r"|define|extern|own|mutable|transient)$", tail)
        if _prep_kw and re.match(
                r"[A-Za-z_]\w*\s*:", at) and \
                _inside_named_block(source, line, column,
                                    r"\bprep\b"):
            return (f"`{_prep_kw.group(1)}` はありません。"
                    "可変なら `var x: int = ...;`、不変なら "
                    "`val x: int = ...;` と書いてください。")
        # compiler164 handoff: more top-level block guesses
        # (os2/GDEF/hdmx/DSIG/EBDT/CBDT/CPAL, HVAR/VVAR,
        # BASE/JSTF/marks/ligatures/alternates, styles/
        # sources/exports/config/copyright/license/version/
        # family/style/weight/width/units/grid, characters/
        # codepoints/encoding, compose, kerning2/metrics2/
        # tokens2/glyph2) and fpgm keyword guesses (yield/
        # routine, native/template/generic, sealed/internal/
        # friend/operator) were bare TH001.  The block shape
        # (name + brace) and the fpgm scope keep plain
        # identifiers of the same name on their own hints.
        if word in ("os2", "GDEF", "hdmx", "DSIG", "EBDT",
                    "CBDT", "CPAL") and re.match(
                word + r"\s*\{", at):
            return (f"`{word}` ブロックはありません。"
                    "フォントのテーブルを直接宣言する形は"
                    "なく、生成時に作られます。")
        if word in ("HVAR", "VVAR") and re.match(
                word + r"\s*\{", at):
            return (f"`{word}` ブロックはありません。"
                    "可変フォントの軸・バリエーション宣言は"
                    "なく、単一スタイルで生成されます。")
        if word in ("BASE", "JSTF", "marks", "ligatures",
                    "alternates") and re.match(
                word + r"\s*\{", at):
            return (f"`{word}` ブロックはありません。"
                    "レイアウト宣言はなく、カーニングだけが "
                    "kerning { pair(\"H\", \"A\") => "
                    "-40.funits; } から GPOS として生成"
                    "されます。")
        if word in ("styles", "sources", "exports", "config",
                    "copyright", "license", "version",
                    "family", "style", "weight", "width",
                    "units", "grid") and re.match(
                word + r"\s*\{", at):
            return (f"`{word}` ブロックはありません。"
                    "フォント情報・設定の宣言はなく、生成"
                    "条件は [Render(...)] 属性と CLI／設定"
                    "ファイルで指定します。")
        if word in ("characters", "codepoints", "encoding") \
                and re.match(word + r"\s*\{", at):
            return (f"`{word}` ブロックはありません。グリフは "
                    "glyph(\"名前\") で宣言し、符号位置の表は"
                    "生成時に作られます。")
        if word == "compose" and re.match(r"compose\s*\{",
                                           at):
            return ("`compose` ブロックはありません。"
                    "複合グリフは glyph(\"名前\") { "
                    "compose(\"A\", \"acute\"); } のように "
                    "glyph 内で書いてください。")
        if word in ("kerning2", "metrics2", "tokens2",
                    "glyph2") and re.match(
                word + r"\s*\{", at):
            _alt164 = {
                "kerning2": "カーニングは `kerning` "
                            "ブロック1つへ統合してください",
                "metrics2": "送り幅・サイドベアリングは "
                            "`metrics` ブロック1つへ統合して"
                            "ください",
                "tokens2": "寸法は `tokens` ブロック1つへ"
                           "統合してください",
                "glyph2": "グリフは glyph(\"名前\") "
                          "{ ... } と1つずつ書いてください",
            }[word]
            return f"`{word}` ブロックはありません。{_alt164}。"
        if word in ("yield", "routine") and re.match(
                word + r"\s+[A-Za-z_]\w*\s*\(", at) and \
                _inside_named_block(source, line, column,
                                    r"\bfpgm\b"):
            return (f"`{word}` はありません。関数は fpgm 内に "
                    "fn 名前(...) -> 型 { ... } と定義して"
                    "ください。")
        if word in ("native", "template", "generic") and \
                re.match(word + r"\s+[A-Za-z_]\w*\s*\(",
                         at) and \
                _inside_named_block(source, line, column,
                                    r"\bfpgm\b"):
            return (f"`{word}` はありません。外部関数・"
                    "テンプレート・総称の形はなく、関数は "
                    "fpgm 内に fn 名前(...) -> 型 { ... } と"
                    "定義してください。")
        if word in ("sealed", "internal", "friend",
                    "operator") and re.match(
                word + r"\s+[A-Za-z_]\w*\s*\(", at) and \
                _inside_named_block(source, line, column,
                                    r"\bfpgm\b"):
            return (f"`{word}` はありません。修飾子を外して "
                    "fn 名前(...) -> 型 { ... } と定義して"
                    "ください。")
        # compiler164 handoff: prep keyword guesses define /
        # extern / own / out / inout / integer were bare
        # TH001; the diagnostic lands on the name after the
        # keyword, as with the compiler163 prep keywords.
        _prep164 = re.search(
            r"\b(out|inout|integer)$", tail)
        if _prep164 and re.match(r"[A-Za-z_]\w*\s*:", at) \
                and _inside_named_block(
                    source, line, column, r"\bprep\b"):
            if _prep164.group(1) == "integer":
                return ("`integer` はありません。整数の型は "
                        "int です（例: var x: int = 1;）。")
            return ("参照引数はありません。関数は値を受け"
                    "取って値を返すだけです。カウンタを"
                    "進めるなら戻り値を代入し直してください。")
        # compiler165 handoff: more top-level block guesses
        # (EBSC/EBLC/MATH/VORG/LTSH/VDMX/PCLT/cvar, layers/
        # outlines, cvtTable, metric, render/attributes),
        # fpgm keyword guesses (callback/delegate/event/
        # property/getter/setter/accessor/mutator/factory,
        # get/set/init/deinit/constructor) and prep keyword
        # guesses (my/using/namespace/import/include/require,
        # move/copy/clone/borrow/shared/unique) were bare
        # TH001.  Block/fpgm shapes and the prep name-colon
        # shape keep plain identifiers on their own hints.
        if word in ("EBSC", "EBLC", "MATH", "VORG", "LTSH",
                    "VDMX", "PCLT", "cvar") and re.match(
                word + r"\s*\{", at):
            return (f"`{word}` ブロックはありません。"
                    "フォントのテーブルを直接宣言する形は"
                    "なく、生成時に作られます。")
        if word in ("layers", "outlines") and re.match(
                word + r"\s*\{", at):
            return (f"`{word}` ブロックはありません。"
                    "レイヤー・輪郭の宣言はなく、グリフは "
                    "glyph(\"名前\") で宣言し、輪郭は"
                    "輪郭JSON／入力フォントから来ます。")
        if word == "cvtTable" and re.match(r"cvtTable\s*\{",
                                           at):
            return ("`cvtTable` ブロックはありません。"
                    "CVTに登録される寸法は tokens "
                    "{ val 名前 = 80.funits; } です。")
        if word == "metric" and re.match(r"metric\s*\{", at):
            return ("`metric` ブロックはありません。送り幅は "
                    "metrics(\"名前\") { advance = "
                    "600.funits; } と書いてください。")
        if word in ("render", "attributes") and re.match(
                word + r"\s*\{", at):
            return (f"`{word}` ブロックはありません。"
                    "生成条件は [Render(...)] 属性と "
                    "CLI／設定ファイルで指定します。")
        # compiler166 handoff: more top-level block guesses
        # (prepTable / fpgmTable / metricsTable /
        # kerningTable / tokensTable / stab / programs /
        # bytecode / assembly / code / program / routines,
        # values / dimensions) were bare TH001.
        if word in ("prepTable", "fpgmTable", "metricsTable",
                    "kerningTable", "tokensTable", "stab",
                    "programs", "bytecode", "assembly",
                    "code", "program", "routines") and \
                re.match(word + r"\s*\{", at):
            return (f"`{word}` ブロックはありません。"
                    "テーブル・プログラムを直接宣言する形は"
                    "なく、prep / fpgm / tokens / "
                    "metrics(\"名前\") / kerning とトップ"
                    "レベルに書いてください。")
        if word in ("values", "dimensions") and re.match(
                word + r"\s*\{", at):
            return (f"`{word}` ブロックはありません。寸法は "
                    "tokens { val 名前 = 80.funits; }、"
                    "送り幅は metrics(\"名前\") で書いて"
                    "ください。")
        # compiler167 handoff: headTable / helpers /
        # utilities / library / imports / common / shared /
        # core / utils / tools / support / services /
        # managers / controllers / handlers / listeners as
        # top-level blocks were bare TH001.
        if word in ("headTable", "helpers", "utilities",
                    "library", "imports", "common", "shared",
                    "core", "utils", "tools", "support",
                    "services", "managers", "controllers",
                    "handlers", "listeners") and re.match(
                word + r"\s*\{", at):
            return (f"`{word}` ブロックはありません。"
                    "取り込み・補助ブロックはなく、宣言は "
                    "prep / fpgm / tokens / glyph / "
                    "metrics(\"名前\") / kerning をトップ"
                    "レベルに書いてください。")
        # compiler168 handoff: contours / points / paths /
        # segments / curves / scripts / nodes / vertices /
        # edges / stems / zones / guides / rulers / grids /
        # snapshots / variations as top-level blocks were
        # bare TH001.
        if word in ("contours", "points", "paths",
                    "segments", "curves", "scripts", "nodes",
                    "vertices", "edges", "stems", "zones",
                    "guides", "rulers", "grids", "snapshots",
                    "variations") and re.match(
                word + r"\s*\{", at):
            return (f"`{word}` ブロックはありません。"
                    "輪郭・点・ガイドの宣言はなく、グリフは "
                    "glyph(\"名前\") で宣言し、輪郭は輪郭JSON／"
                    "入力フォントから来ます。")
        # compiler169 handoff: modules / packages /
        # namespaces / scales / sizes / weights / widths /
        # families / fonts / faces / collections / sets /
        # triples / sequences / series / chains / stacks as
        # top-level blocks were bare TH001.
        if word in ("modules", "packages", "namespaces",
                    "scales", "sizes", "weights", "widths",
                    "families", "fonts", "faces",
                    "collections", "sets", "triples",
                    "sequences", "series", "chains",
                    "stacks") and re.match(
                word + r"\s*\{", at):
            return (f"`{word}` ブロックはありません。"
                    "宣言は prep / fpgm / tokens / glyph / "
                    "metrics(\"名前\") / kerning をトップ"
                    "レベルに書いてください。")
        # compiler170 handoff: records / entries /
        # composites / positions / adjustments /
        # categories / languages / systems / engines /
        # renderers / outputs / inputs / targets /
        # profiles / names / aliases / mappings /
        # bindings / procedures as top-level blocks were
        # bare TH001.
        if word in ("records", "entries", "composites",
                    "positions", "adjustments",
                    "categories", "languages", "systems",
                    "engines", "renderers", "outputs",
                    "inputs", "targets", "profiles",
                    "names", "aliases", "mappings",
                    "bindings", "procedures") and re.match(
                word + r"\s*\{", at):
            return (f"`{word}` ブロックはありません。"
                    "宣言は prep / fpgm / tokens / glyph / "
                    "metrics(\"名前\") / kerning をトップ"
                    "レベルに書いてください。")
        # compiler171 handoff: lists / maps / dicts /
        # arrays / vectors / tuples / structs / enums /
        # unions / interfaces / traits / methods /
        # properties / fields / annotations / decorators /
        # macros / templates / generics / extensions /
        # plugins / themes / assets / resources / shapes
        # as top-level blocks were bare TH001.
        if word in ("lists", "maps", "dicts", "arrays",
                    "vectors", "tuples", "structs", "enums",
                    "unions", "interfaces", "traits",
                    "methods", "properties", "fields",
                    "annotations", "decorators", "macros",
                    "templates", "generics", "extensions",
                    "plugins", "themes", "assets",
                    "resources", "shapes") and re.match(
                word + r"\s*\{", at):
            return (f"`{word}` ブロックはありません。"
                    "宣言は prep / fpgm / tokens / glyph / "
                    "metrics(\"名前\") / kerning をトップ"
                    "レベルに書いてください。")
        # compiler172 handoff: objects / singletons /
        # repositories / providers / factories / builders /
        # observers / visitors / adapters / wrappers /
        # proxies / middlewares / routers / dispatchers /
        # schedulers / executors / runners / workers /
        # tasks / jobs / queues / heaps / trees / graphs
        # as top-level blocks were bare TH001.
        if word in ("objects", "singletons",
                    "repositories", "providers",
                    "factories", "builders", "observers",
                    "visitors", "adapters", "wrappers",
                    "proxies", "middlewares", "routers",
                    "dispatchers", "schedulers",
                    "executors", "runners", "workers",
                    "tasks", "jobs", "queues", "heaps",
                    "trees", "graphs") and re.match(
                word + r"\s*\{", at):
            return (f"`{word}` ブロックはありません。"
                    "宣言は prep / fpgm / tokens / glyph / "
                    "metrics(\"名前\") / kerning をトップ"
                    "レベルに書いてください。")
        if word in ("callback", "delegate", "event",
                    "property", "getter", "setter",
                    "accessor", "mutator", "factory") and \
                re.match(word + r"\s+[A-Za-z_]\w*\s*\(",
                         at) and \
                _inside_named_block(source, line, column,
                                    r"\bfpgm\b"):
            return (f"`{word}` はありません。コールバック・"
                    "プロパティ・生成子の形はなく、関数は "
                    "fpgm 内に fn 名前(...) -> 型 { ... } と"
                    "定義してください。")
        if word in ("get", "set", "init", "deinit",
                    "constructor") and re.match(
                word + r"\s+[A-Za-z_]\w*\s*\(", at) and \
                _inside_named_block(source, line, column,
                                    r"\bfpgm\b"):
            return (f"`{word}` はありません。取得子・"
                    "初期化子の形はなく、関数は fpgm 内に "
                    "fn 名前(...) -> 型 { ... } と定義して"
                    "ください。")
        # compiler166 handoff: fpgm keyword guesses handler /
        # listener / observer / subscriber / publisher /
        # emitter / receiver / sender / worker / task /
        # thread / coroutine / iterator / comparator were
        # bare TH001.
        if word in ("handler", "listener", "observer",
                    "subscriber", "publisher", "emitter",
                    "receiver", "sender", "worker", "task",
                    "thread", "coroutine", "iterator",
                    "comparator") and re.match(
                word + r"\s+[A-Za-z_]\w*\s*\(", at) and \
                _inside_named_block(source, line, column,
                                    r"\bfpgm\b"):
            return (f"`{word}` はありません。イベント・"
                    "スレッド・生成子の形はなく、関数は "
                    "fpgm 内に fn 名前(...) -> 型 { ... } と"
                    "定義してください。")
        # compiler167 handoff: closure / signal / slot /
        # hook / middleware / spawn / dispatch / invoke /
        # apply / call / execute / trigger / notify /
        # broadcast / subscribe / unsubscribe / unregister
        # in fpgm were bare TH001.
        if word in ("closure", "signal", "slot", "hook",
                    "middleware", "spawn", "dispatch",
                    "invoke", "apply", "call", "execute",
                    "trigger", "notify", "broadcast",
                    "subscribe", "unsubscribe",
                    "unregister") and re.match(
                word + r"\s+[A-Za-z_]\w*\s*\(", at) and \
                _inside_named_block(source, line, column,
                                    r"\bfpgm\b"):
            return (f"`{word}` はありません。イベント・通知・"
                    "呼び出しの形はなく、関数は fpgm 内に "
                    "fn 名前(...) -> 型 { ... } と定義して"
                    "ください。")
        # compiler168 handoff: implements / inherit /
        # derive / defer / guard / readonly / mutable /
        # volatile / transient / constexpr / weak / strong /
        # synchronized / checked / unchecked / explicit in
        # fpgm were bare TH001.
        if word in ("implements", "inherit", "derive",
                    "defer", "guard", "readonly", "mutable",
                    "volatile", "transient", "constexpr",
                    "weak", "strong", "synchronized",
                    "checked", "unchecked", "explicit") and \
                re.match(word + r"\s+[A-Za-z_]\w*\s*\(",
                         at) and \
                _inside_named_block(source, line, column,
                                    r"\bfpgm\b"):
            return (f"`{word}` はありません。継承・修飾子の"
                    "形はなく、関数は fpgm 内に "
                    "fn 名前(...) -> 型 { ... } と定義して"
                    "ください。")
        # compiler169 handoff: typedef / where / require /
        # load / open / define / each in fpgm were bare
        # TH001.
        if word in ("typedef", "where", "require", "load",
                    "open", "define", "each") and \
                re.match(word + r"\s+[A-Za-z_]\w*\s*\(",
                         at) and \
                _inside_named_block(source, line, column,
                                    r"\bfpgm\b"):
            return (f"`{word}` はありません。型定義・取り込み"
                    "の形はなく、関数は fpgm 内に "
                    "fn 名前(...) -> 型 { ... } と定義して"
                    "ください。")
        # compiler170 handoff: action / command /
        # operation / helper / job / step / phase /
        # workflow / pipeline / stage / process /
        # reducer / mapper / sorter / visitor / builder /
        # creator in fpgm were bare TH001.
        if word in ("action", "command", "operation",
                    "helper", "job", "step", "phase",
                    "workflow", "pipeline", "stage",
                    "process", "reducer", "mapper",
                    "sorter", "visitor", "builder",
                    "creator") and \
                re.match(word + r"\s+[A-Za-z_]\w*\s*\(",
                         at) and \
                _inside_named_block(source, line, column,
                                    r"\bfpgm\b"):
            return (f"`{word}` はありません。処理の単位は"
                    "関数だけで、fpgm 内に fn 名前(...) -> "
                    "型 { ... } と定義してください。")
        # compiler171 handoff: runner / executor /
        # dispatcher / scheduler / controller / manager /
        # provider / consumer / producer / transformer /
        # converter / validator / checker / analyzer /
        # optimizer / compiler / interpreter / evaluator /
        # calculator / resolver / loader / parser / lexer
        # in fpgm were bare TH001.
        if word in ("runner", "executor", "dispatcher",
                    "scheduler", "controller", "manager",
                    "provider", "consumer", "producer",
                    "transformer", "converter",
                    "validator", "checker", "analyzer",
                    "optimizer", "compiler",
                    "interpreter", "evaluator",
                    "calculator", "resolver", "loader",
                    "parser", "lexer") and \
                re.match(word + r"\s+[A-Za-z_]\w*\s*\(",
                         at) and \
                _inside_named_block(source, line, column,
                                    r"\bfpgm\b"):
            return (f"`{word}` はありません。処理の単位は"
                    "関数だけで、fpgm 内に fn 名前(...) -> "
                    "型 { ... } と定義してください。")
        # compiler172 handoff: singleton / service /
        # repository / adapter / wrapper / proxy / router
        # in fpgm were bare TH001.
        if word in ("singleton", "service", "repository",
                    "adapter", "wrapper", "proxy",
                    "router") and \
                re.match(word + r"\s+[A-Za-z_]\w*\s*\(",
                         at) and \
                _inside_named_block(source, line, column,
                                    r"\bfpgm\b"):
            return (f"`{word}` はありません。処理の単位は"
                    "関数だけで、fpgm 内に fn 名前(...) -> "
                    "型 { ... } と定義してください。")
        _prep165 = re.search(
            r"\b(my|using|namespace|import|include|require"
            r"|move|copy|clone|borrow|shared|unique)$", tail)
        if _prep165 and re.match(r"[A-Za-z_]\w*\s*:", at) \
                and _inside_named_block(
                    source, line, column, r"\bprep\b"):
            if _prep165.group(1) in ("move", "copy", "clone",
                                      "borrow", "shared",
                                      "unique"):
                return (f"`{_prep165.group(1)}` はありません。"
                        "所有権・借用の宣言はなく、値は代入で"
                        "写ります（例: var y: int = x;）。")
            return (f"`{_prep165.group(1)}` はありません。"
                    "名前空間・取り込みの宣言はなく、変数は "
                    "`var x: int = ...;` / "
                    "`val x: int = ...;` と書いてください。")
        # compiler166 handoff: prep keyword guesses params /
        # arguments / parameters / args / kwargs / options /
        # settings / data / result / output / input / temp /
        # temporary / cache were bare TH001; the diagnostic
        # lands on the name after the keyword, so the
        # name-colon shape inside prep keeps plain variables
        # of the same name on their own hints.
        _prep166 = re.search(
            r"\b(params|arguments|parameters|args|kwargs"
            r"|options|settings|data|result|output|input"
            r"|temp|temporary|cache)$", tail)
        if _prep166 and re.match(r"[A-Za-z_]\w*\s*:", at) \
                and _inside_named_block(
                    source, line, column, r"\bprep\b"):
            return (f"`{_prep166.group(1)}` はありません。"
                    "変数は `var x: int = ...;` / "
                    "`val x: int = ...;` と書いてください。")
        # compiler167 handoff: internal / native /
        # synchronized / abstract / virtual / override /
        # sealed / partial / checked / unchecked /
        # explicit / implicit / inline / constexpr / weak /
        # strong before a prep declaration were bare TH001;
        # the name-colon shape inside prep keeps plain
        # variables of the same name on their own hints.
        _prep167 = re.search(
            r"\b(internal|native|synchronized|abstract"
            r"|virtual|override|sealed|partial|checked"
            r"|unchecked|explicit|implicit|inline"
            r"|constexpr|weak|strong)$", tail)
        if _prep167 and re.match(r"[A-Za-z_]\w*\s*:", at) \
                and _inside_named_block(
                    source, line, column, r"\bprep\b"):
            return (f"`{_prep167.group(1)}` はありません。"
                    "修飾子はなく、変数は "
                    "`var x: int = ...;` / "
                    "`val x: int = ...;` と書いてください。")
        # compiler168 handoff: await / defer / guard /
        # inherit / derive / implements / extends / throws /
        # raises / except / ensure / rescue / skip / todo /
        # unimplemented / until before a prep declaration
        # were bare TH001; the name-colon shape inside prep
        # keeps plain variables of the same name on their
        # own hints.
        _prep168 = re.search(
            r"\b(await|defer|guard|inherit|derive"
            r"|implements|extends|throws|raises|except"
            r"|ensure|rescue|skip|todo|unimplemented"
            r"|until)$", tail)
        if _prep168 and re.match(r"[A-Za-z_]\w*\s*:", at) \
                and _inside_named_block(
                    source, line, column, r"\bprep\b"):
            return (f"`{_prep168.group(1)}` はありません。"
                    "例外・継承・非同期の形はなく、変数は "
                    "`var x: int = ...;` / "
                    "`val x: int = ...;` と書いてください。")
        # compiler169 handoff: module / package / typedef /
        # enum / struct / class / interface / trait / impl /
        # where / macro / template / generic / unless /
        # elsif / lambda / closure / unsafe / export before
        # a prep declaration were bare TH001; the name-colon
        # shape inside prep keeps plain variables of the
        # same name on their own hints.
        _prep169 = re.search(
            r"\b(module|package|typedef|enum|struct|class"
            r"|interface|trait|impl|where|macro|template"
            r"|generic|unless|elsif|lambda|closure|unsafe"
            r"|export)$", tail)
        if _prep169 and re.match(r"[A-Za-z_]\w*\s*:", at) \
                and _inside_named_block(
                    source, line, column, r"\bprep\b"):
            return (f"`{_prep169.group(1)}` はありません。"
                    "型定義・取り込み・修飾子の形はなく、"
                    "変数は `var x: int = ...;` / "
                    "`val x: int = ...;` と書いてください。")
        # compiler170 handoff: friend / singleton /
        # object / record / fileprivate / switch / case /
        # begin / with / new / delete / sizeof / typeof /
        # instanceof / sync / parallel / atomic before a
        # prep declaration were bare TH001; the name-colon
        # shape inside prep keeps plain variables of the
        # same name on their own hints.
        _prep170 = re.search(
            r"\b(friend|singleton|object|record"
            r"|fileprivate|switch|case|begin|with|new"
            r"|delete|sizeof|typeof|instanceof|sync"
            r"|parallel|atomic)$", tail)
        if _prep170 and re.match(r"[A-Za-z_]\w*\s*:", at) \
                and _inside_named_block(
                    source, line, column, r"\bprep\b"):
            return (f"`{_prep170.group(1)}` はありません。"
                    "型定義・分岐・修飾子の形はなく、"
                    "変数は `var x: int = ...;` / "
                    "`val x: int = ...;` と書いてください。")
        # compiler171 handoff: delegate / event / signal /
        # slot / property / accessor / getter / setter /
        # init / deinit / constructor / destructor before
        # a prep declaration were bare TH001; the
        # name-colon shape inside prep keeps plain
        # variables of the same name on their own hints.
        _prep171 = re.search(
            r"\b(delegate|event|signal|slot|property"
            r"|accessor|getter|setter|init|deinit"
            r"|constructor|destructor)$", tail)
        if _prep171 and re.match(r"[A-Za-z_]\w*\s*:", at) \
                and _inside_named_block(
                    source, line, column, r"\bprep\b"):
            return (f"`{_prep171.group(1)}` はありません。"
                    "イベント・プロパティ・初期化子の形は"
                    "なく、変数は `var x: int = ...;` / "
                    "`val x: int = ...;` と書いてください。")
        # compiler172 handoff: lazy / owned / borrowed /
        # unowned / open / closed before a prep declaration
        # were bare TH001; the name-colon shape inside prep
        # keeps plain variables of the same name on their
        # own hints.
        _prep172 = re.search(
            r"\b(lazy|owned|borrowed|unowned|open|closed)$",
            tail)
        if _prep172 and re.match(r"[A-Za-z_]\w*\s*:", at) \
                and _inside_named_block(
                    source, line, column, r"\bprep\b"):
            return (f"`{_prep172.group(1)}` はありません。"
                    "所有権・修飾子の形はなく、変数は "
                    "`var x: int = ...;` / "
                    "`val x: int = ...;` と書いてください。")
        # compiler163 handoff: the remaining kerning-internal
        # names (pairs/kernPair/leftGlyph/rightGlyph/first/
        # second/classPair/exception/subtable/lookup/kern2/
        # Pair/PAIR/glyphPair) were misguided to the lambda
        # advice; firing stays limited to the kerning block
        # with => so a real lambda keeps its own hint.
        if word in ("kern", "pair2", "left", "pairs",
                    "kernPair", "leftGlyph", "rightGlyph",
                    "first", "second", "classPair",
                    "exception", "subtable", "lookup",
                    "kern2", "Pair", "PAIR",
                    "glyphPair",
                    # compiler164 handoff: kerning /
                    # pairValue / kernValue / leftClass /
                    # rightClass / firstGlyph / secondGlyph /
                    # glyph1 / glyph2 / adjust / adjustment /
                    # exceptions / overrides / rule / entry /
                    # record / PairPos / KernPair / KERN /
                    # Pair2 were still misguided to the
                    # lambda advice.
                    "kerning", "pairValue", "kernValue",
                    "leftClass", "rightClass", "firstGlyph",
                    "secondGlyph", "glyph1", "glyph2",
                    "adjust", "adjustment", "exceptions",
                    "overrides", "rule", "entry", "record",
                    "PairPos", "KernPair", "KERN",
                    "Pair2",
                    # compiler165 handoff: pairPos /
                    # kerningPair / right / glyphA / glyphB /
                    # value / amount / offset / spacing /
                    # override / Kern / from / to / source
                    # were still misguided to the lambda
                    # advice.
                    "pairPos", "kerningPair", "right",
                    "glyphA", "glyphB", "value", "amount",
                    "offset", "spacing", "override", "Kern",
                    "from", "to", "source",
                    # compiler166 handoff: pairKerning /
                    # delta / xAdvance / xPlacement /
                    # yPlacement / pos / positioning /
                    # distance / gap / tracking / advance /
                    # bearing / pairAmount / pairOffset /
                    # pairSpacing / kernOffset were still
                    # misguided to the lambda advice.
                    "pairKerning", "delta", "xAdvance",
                    "xPlacement", "yPlacement", "pos",
                    "positioning", "distance", "gap",
                    "tracking", "advance", "bearing",
                    "pairAmount", "pairOffset",
                    "pairSpacing", "kernOffset") and re.match(
                word + r"\s*\(", at) and "=>" in text and \
                _inside_named_block(source, line, column,
                                    r"\bkerning\b"):
            return ("kerning の項目は pair(\"H\", \"A\") => "
                    "-40.funits; の形だけです。"
                    f"`{word}` ではなく pair と書いて"
                    "ください。")
        # compiler163 handoff: // inside a metrics / kerning
        # pair name (first or second) was bare TH001; the
        # string literal after // keeps compose("H" // 2)
        # on its own path.
        _name_comment = (r'\b(?:glyph|compose|metrics|pair)'
                         r'\s*\(\s*"[^"]*"\s*//\s*"'
                         r'|\bpair\s*\(\s*"[^"]*"\s*,'
                         r'\s*"[^"]*"\s*//\s*"')
        if re.search(_name_comment, text) or (
                source and line and line > 1 and column == 1
                and re.search(
                    _name_comment,
                    source.splitlines()[line - 2])):
            return ("`//` は行コメントで、床除算・複合代入では"
                    "ありません（行の残りがコメント化して"
                    "います）。名前は1つの文字列リテラルで"
                    "書いてください。")
        # String forms (compiler161 handoff): triple-quoted,
        # literal-newline / control-character and f-string
        # forms were bare TH001.  The diagnostic lands on the
        # third quote of """, on the quote after f, and on the
        # newline / control character itself, so look behind
        # the column as well as at it.  The source scan keeps
        # an unterminated string on its own (generic) path.
        if at.startswith('"""') or (before.endswith('""')
                                    and at.startswith('"')):
            return ("三重引用符の文字列はありません。グリフ名は"
                    "二重引用符1組で書いてください"
                    "（例: glyph(\"H\")）。")
        if re.match(r'[fF]"', at) or (at.startswith('"') and
                re.search(r"(?<![A-Za-z0-9_])[fF]$", before)):
            return ("f文字列はありません。文字列リテラルは "
                    "glyph(\"...\") 等の名前指定だけに"
                    "使えます。")
        if source and line and column:
            _lines = source.split("\n")
            if line <= len(_lines):
                _off = sum(len(_ln) + 1
                           for _ln in _lines[:line - 1]) \
                    + column - 1
                _bad = False
                if _off < len(source):
                    _ch = source[_off]
                    if (_ch in "\n\r" or
                            (ord(_ch) < 32 and _ch != "\t")
                            or ord(_ch) == 127) and \
                            before.count('"') % 2 == 1:
                        _bad = True
                    elif _ch == '"':
                        _rest = source[_off + 1:_off + 4096]
                        _i = 0
                        while _i < len(_rest):
                            _c = _rest[_i]
                            if _c == "\\":
                                _i += 2
                                continue
                            if _c == '"':
                                break
                            if _c in "\n\r" or \
                                    (ord(_c) < 32
                                     and _c != "\t") or \
                                    ord(_c) == 127:
                                _bad = True
                                break
                            _i += 1
                if _bad:
                    return ("グリフ名に改行・制御文字は"
                            "使えません。文字そのものか "
                            "post 名で書いてください。")
        # BOM inside a glyph name and string concatenation
        # of a glyph / compose name (compiler160 handoff):
        # both bare TH001, unlike the escape / single-quote
        # name hints.
        if re.search(r"\b(?:glyph|compose)\s*\(\s*\"[^\"]*"
                     "\ufeff", text):
            return ("グリフ名にBOM（U+FEFF）は使えません。"
                    "BOMを取り除いて文字そのものか post 名で"
                    "書いてください。")
        if at.startswith("+") and re.search(
                r"\b(?:glyph|compose|metrics|pair)\s*\(\s*"
                r"\"[^\"]*\"\s*$",
                before):
            # compiler161 handoff: metrics / pair name
            # concatenation joins glyph / compose above.
            if re.search(r"\bmetrics\s*\(", before):
                return ("グリフ名の文字列連結はありません。"
                        "名前は1つの文字列リテラルで書いて"
                        "ください（例: metrics(\"Hx\")）。")
            if re.search(r"\bpair\s*\(", before):
                return ("グリフ名の文字列連結はありません。"
                        "名前は1つの文字列リテラルで書いて"
                        "ください（例: pair(\"Hx\", \"A\")）。")
            return ("グリフ名の文字列連結はありません。名前は"
                    "1つの文字列リテラルで書いてください"
                    "（例: glyph(\"Hx\")。composeの成分は"
                    "引数を分けて compose(\"H\", \"x\") と"
                    "書きます）。")
        if word in ("void", "int", "px", "funits", "bool") and \
                re.match(r"[A-Za-z_][A-Za-z0-9_]*\s+"
                         r"[A-Za-z_][A-Za-z0-9_]*\s*\(", at):
            return ("関数の戻り値型を名前の前に書く形は"
                    "ありません。fpgm { fn 名前(...) -> 型 "
                    "{ ... } } の形で、値を返さない関数は "
                    "-> 型 自体を省略してください"
                    "（void型はありません）。")
        if word == "async" or re.search(r"\basync$", tail):
            return ("`async` / `await` はありません。処理は"
                    "同期的に順に実行されます。")
        if re.search(r"\b(global|local)$", tail):
            kw = re.search(r"\b(global|local)$", tail).group(1)
            return (f"`{kw}` 宣言はありません。prep の "
                    "var がグローバル、ブロック内の var が"
                    "ローカルです（例: var x: int = 0;）。")
        if re.search(r"\byield$", tail):
            return ("`yield` はありません。値は tape の要素へ"
                    "書いて呼び出し側で読んでください。")
        if word == "end" or re.search(r"\bend$", tail):
            return ("`end` で閉じる形はありません。ブロックは "
                    "{ ... } で閉じてください。")
        if word == "then" or re.search(r"\bthen$", tail):
            return ("`then` はありません。if (条件) { ... } "
                    "の形で書いてください。")
        if word == "token" and re.match(
                r"token\s+[A-Za-z_]", at):
            return ("トークン宣言は tokens ブロックの中です"
                    "（例: tokens { val stem = 110.funits; }。"
                    "単数形の token 宣言はありません）。")
        if at.startswith("<>") or (at.startswith(">")
                                   and tail.endswith("<")):
            return ("不等号に `<>` はありません。`!=` を"
                    "使ってください。")
        if re.search(r"(?:==|!=)$", tail) and \
                at.startswith("=") and not at.startswith("=="):
            return ("`===` / `!==` はありません。等値比較は "
                    "`==`、不等は `!=` です。")
        if word == "as" and re.search(r"[\w\]]\s*$", before):
            return ("`as` キャストはありません。"
                    "`cast<px>(...)` のように cast<型>(式) と"
                    "書いてください。")
        m = re.match(r"\(\s*(px|int|funits|bool)\s*\)", at) \
            or (re.match(r"(px|int|funits|bool)\s*\)", at)
                if before.rstrip().endswith("(") else None)
        if m:
            return ("C形式のキャストはありません。"
                    f"`cast<{m.group(1)}>(...)` と書いて"
                    "ください。")
        if re.search(r"\bcast\s*\(\s*$", before) or \
                (at.startswith("(")
                 and re.search(r"\bcast\s*$", before)):
            return ("cast の型は山括弧で書きます"
                    "（cast<px>(式) の形です。cast(px, 式) "
                    "ではありません）。")
        # Habits from other languages, batch 8 (compiler139
        # real-use: an explicit-stack Tower of Hanoi in prep,
        # yen/euro/cent hinting, Modify section/paragraph).
        # Each was a bare generic TH001, and #define was
        # actively misdiagnosed as a #-comment.
        if re.match(r"\s*#(define|include|pragma)\b", text):
            return ("プリプロセッサ（#define / #include 等）は"
                    "ありません。定数は prep 内の val か "
                    "tokens { const 名前 = 値; }、関数は同じ"
                    "ソースの fpgm 内に定義してください。")
        if word in ("using", "namespace", "module", "package") \
                and re.search(r"(?:^|[{;]\s*)$", before):
            return (f"`{word}` はありません。ソースは単一"
                    "ファイルで、名前空間もありません。関数・"
                    "tape・グリフはそのままトップレベルに"
                    "宣言してください。")
        m = re.search(r"[};]\s*(fi|done|esac|od)$", tail)
        if m:
            return (f"`{m.group(1)}` で閉じる形はありません。"
                    "ブロックは { ... } で閉じてください。")
        if re.search(r"\btape\s*<\s*[A-Za-z_]\w*\s*>\s*"
                     r"[A-Za-z_]\w*\s*;", text):
            return ("tape 宣言には長さが要ります"
                    "（tape<int, 160> stack; の形です。"
                    "tape<int> stack; ではありません）。")
        if re.search(r"\btape\s+[A-Za-z_]\w*\s*<", text):
            return ("tape 宣言は tape<型, 長さ> 名前; の順です"
                    "（例: tape<int, 160> stack;）。")
        if re.search(r":\s*tape\s*<", text):
            return ("tape は var の型ではありません。"
                    "tape<int, 160> stack; と独立に宣言して"
                    "ください（要素は prep で添字ごとに"
                    "代入します）。")
        if word in ("int", "px", "funits", "bool") and \
                re.match(r"[A-Za-z_][A-Za-z0-9_]*\s+"
                         r"[A-Za-z_][A-Za-z0-9_]*\s*[=;]", at):
            return ("C形式の変数宣言はありません。"
                    f"`var 名前: {word} = ...;` の形で"
                    "宣言してください。")
        m = re.match(r"([A-Za-z_][A-Za-z0-9_]*)\s*:\s*"
                     r"(int|px|funits|bool)\s*=", at)
        if not m:
            # Diagnostic lands on the colon: x: int = 1;
            m2 = re.search(r"(?:^|[{;]\s*)([A-Za-z_]\w*)\s*$",
                           before)
            m3 = re.match(r":\s*(int|px|funits|bool)\s*=", at)
            if m2 and m3:
                return ("変数宣言には var / val が要ります"
                        f"（例: var {m2.group(1)}: "
                        f"{m3.group(1)} = 0;）。")
        if m and re.search(r"(?:^|[{;]\s*)$", before):
            return ("変数宣言には var / val が要ります"
                    f"（例: var {m.group(1)}: {m.group(2)}"
                    " = 0;）。")
        if at.startswith("*") and re.search(
                r"\bfn\s+[A-Za-z_]\w*\s*\([^)]*:\s*$", before):
            return ("ポインタ型・参照引数はありません。"
                    "関数は値を受け取って値を返すだけです。"
                    "配列状の状態はトップレベルの tape に置き、"
                    "添字や長さを引数で渡してください。")
        if at.startswith("[]") and re.search(
                r"\bfn\s+[A-Za-z_]\w*\s*\([^)]*:\s*"
                r"[A-Za-z_]\w*\s*$", before):
            return ("配列型の引数はありません。tape は"
                    "トップレベルに宣言して関数から直接参照し、"
                    "添字や長さだけを引数で渡してください。")
        m = re.search(r"\.cast\s*<\s*(int|px|funits|bool)\s*>",
                      text)
        if m:
            return ("メソッド形式のキャストはありません。"
                    f"`cast<{m.group(1)}>(式)` と書いて"
                    "ください。")
        m = re.search(r"\bglyph\s*\(\s*0[xX]([0-9A-Fa-f]+)",
                      text)
        if m:
            cp = int(m.group(1), 16)
            shown = (f'glyph("{chr(cp)}")'
                     if 0x20 < cp < 0x110000 else "cmap の文字")
            return ("グリフ名に数値は書けません。post 名か "
                    f"cmap の文字で書いてください"
                    f"（U+{cp:04X} なら {shown}）。")
        m = re.search(r"\bglyph\s*\(\s*U\+([0-9A-Fa-f]{4,6})",
                      text)
        if m:
            cp = int(m.group(1), 16)
            shown = (f'glyph("{chr(cp)}")'
                     if 0x20 < cp < 0x110000 else "cmap の文字")
            return ("グリフ名に U+ 表記は書けません"
                    "（引用符の中でも解決されません）。post 名か "
                    f"cmap の文字で書いてください"
                    f"（U+{cp:04X} なら {shown}）。")
        if re.search(r"\bin\s+(?:\.\.\d+|\d+\.\.)\s*=>",
                     text):
            return ("when (ppem) の帯は両端を明示します"
                    "（開いた範囲は書けません。例: "
                    "in 9..13 => ...; / in 14..56 => ...;。"
                    "9未満まで含めると TH206 警告が出ます）。")
        # when comma bands / else arm on one line and a unit
        # suffix without its dot (compiler140 real-use:
        # guillemet ppem bands, 280fu / 1px).  All were bare
        # generic TH001; the multi-line else/default arm was
        # already covered further below.
        if re.search(r"\bin\s+\d+\.\.\d+\s*,\s*\d+\.\.\d+"
                     r"\s*=>", text):
            return ("when (ppem) の帯はカンマで並べられません。"
                    "帯ごとにアームを分けてください"
                    "（例: in 9..13 => ...; in 14..24 => "
                    "...;）。")
        # when band joined with || (compiler141 bracket
        # ppem bands): bare generic TH001, unlike the comma
        # form above.
        if re.search(r"\bin\s+\d+\.\.\d+\s*\|\|", text):
            return ("when (ppem) の帯は `||` でつなげません。"
                    "同じ変位でも帯ごとにアームを分けて"
                    "ください（例: in 9..13 => ...; "
                    "in 20..24 => ...;）。")
        # Array/graph container declarations from a Dijkstra
        # distance table (compiler142): var dist: int[6];,
        # tape<int, 6, 6> adj;, tape<int[6]> adj; and a tuple
        # assignment were all bare generic TH001.
        if re.search(r":\s*(?:int|px|funits|bool)\s*\[\s*\d*\s*\]",
                     text):
            return ("配列型（int[6] 等）はありません。配列状の"
                    "状態はトップレベルに tape<int, 6> dist; "
                    "と宣言し、要素は prep で添字ごとに代入"
                    "してください。")
        if re.search(r"\btape\s*<\s*[A-Za-z_]\w*\s*,\s*\d+\s*,"
                     r"\s*\d+\s*>", text) or re.search(
                r"\btape\s*<\s*[A-Za-z_]\w*\s*\[", text):
            return ("2次元 tape はありません。1次元に平坦化"
                    "してください（例: tape<int, 36> adj; "
                    "adj[u * 6 + v] = 7;）。")
        if re.search(r"(?:^|[{;]\s*)\(\s*[A-Za-z_]\w*\s*,"
                     r"\s*[A-Za-z_]\w*\s*\)\s*=(?!=)", text):
            return ("タプル代入・分割代入はありません。"
                    "1つずつ代入してください（交換は一時変数"
                    "経由です。例: var t: int = u; u = v; "
                    "v = t;）。")
        if "when" in text and re.search(
                r"[;{]\s*(else|default)\s*=>", text):
            return ("when (ppem) に else / default アームは"
                    "ありません。帯の外では変位は付きません。"
                    "残りにも付けるなら帯を明示してください"
                    "（例: in 25..56 => ...;）。")
        m = re.match(r"\d+(?:\.\d+)?(fu|px|funits)\b", at) or \
            (re.match(r"(fu|px|funits)\b", at)
             if before.rstrip()[-1:].isdigit() else None)
        if m:
            unit = "funits" if m.group(1) in ("fu", "funits") \
                else "px"
            return (f"単位サフィックスはドット付きです"
                    f"（`.{unit}`。例: "
                    + ("280.funits" if unit == "funits"
                       else "0.5.px")
                    + "）。ドットなしの綴りはありません。")
        if word in ("switch", "case") or re.search(
                r"\b(?:switch\s*\([^)]*\)|case\s+\S+)$", tail):
            return ("`switch` / `case` はありません。if / else if "
                    "の連鎖で分岐してください。")
        if word == "do" or re.search(r"\bdo$", tail):
            return ("do-while はありません。while で書くか、"
                    "初回分をループ前に置いてください。")
        if word == "let" or re.search(r"\blet$", tail):
            return ("`let` はありません。可変なら "
                    "`var x: int = ...;`、不変なら "
                    "`val x: int = ...;` と書いてください。")
        if word == "mut" or re.search(r"\bmut$", tail):
            return ("`mut` はありません。var が可変、val が不変"
                    "です（例: var x: int = 0;）。")
        # Habits from other languages, batch 4 (compiler135
        # real-use: Langton's ant state/grid in prep, ppem
        # bands on lowercase e/g/r, Modify Z+7).  Each was a
        # bare generic TH001, and the comma cases below were
        # actively misdiagnosed as trailing commas.
        if word in ("enum", "struct", "class", "interface",
                    "trait", "impl"):
            return (f"`{word}` はありません。方向などの定数は "
                    "int の val（例: prep { val north: int = 0; "
                    "}）、状態は個別の var か tape の要素で"
                    "持ってください。")
        if word == "repeat" or re.search(r"\brepeat$", tail):
            return ("`repeat` はありません。回数ループは "
                    "for (var i: int = 0; i < N; i += 1) "
                    "{ ... } と書いてください。")
        if word == "static" or re.search(r"\bstatic$", tail):
            return ("`static` はありません。状態を持ち越すなら "
                    "tape の要素へ保存してください（prep で"
                    "初期化し、compute から読めます）。")
        if word == "const" and not text.strip().startswith(
                "const"):
            return ("prep / compute 内の定数は const ではなく "
                    "val です（例: val n: int = 3;）。const が"
                    "使えるのは tokens { const 名前 = 値; } "
                    "だけです。")
        if at.startswith("(") and before.rstrip().endswith("->"):
            return ("タプル戻り値はありません。関数の戻り値は"
                    "1つだけです。複数値は tape の要素へ書いて"
                    "呼び出し側で読んでください。")
        if at.startswith("[") and re.search(
                r"\btape\s*<[^>]*>\s+[A-Za-z_]\w*\s*$", before):
            return ("2次元 tape はありません。1次元に平坦化"
                    "してください（例: tape<int, 225> grid; "
                    "grid[y * 15 + x] = 1;）。")
        if at.startswith(",") and re.search(
                r"[A-Za-z_]\w*\s*\[[^\]]*$", before):
            return ("多次元インデックス `grid[y, x]` は"
                    "ありません。1次元 tape を平坦化して"
                    "ください（例: grid[y * 15 + x]）。")
        if at.startswith(",") and re.search(
                r"(?:^|[;{]\s*)[A-Za-z_]\w*\s*$", before):
            return ("タプル代入・分割代入はありません。"
                    "1つずつ代入してください（交換は一時変数"
                    "経由です）。")
        if re.search(r"\bfor\s*\(?\s*(?:var\s+)?[A-Za-z_]\w*"
                     r"\s+in\b", text):
            return ("for-in / 範囲ループはありません。C形式の "
                    "for (var i: int = 0; i < 3; i += 1) "
                    "{ ... } と書いてください。")
        m = re.search(r"\bwhen\s*\(\s*ppem\s*(<=|>=|<|>|==)",
                      text)
        if m:
            return ("when の条件は ppem の帯だけです"
                    "（when (ppem) { in 9..12 => ...; }）。"
                    "不等号の条件式は書けません。下限・上限を"
                    "帯で明示してください。")
        if re.search(r"\bin\s+\d+\.\.\.\d+", text):
            return ("when (ppem) の帯の範囲は `..`（ドット"
                    "2つ）です（例: in 9..12 => ...;）。"
                    "`...` ではありません。")
        if re.match(r'"?\\u[0-9A-Fa-f]{4}', at):
            # compiler178 F2: \u{...} does exist (spec
            # 2.6.2); only the \uXXXX spelling is absent.
            return ("グリフ名に \\uXXXX 形式のエスケープは"
                    "ありません。Unicode エスケープは "
                    "\\u{...}（1〜6桁の16進数）です。"
                    "post 名か文字そのものでも書けます"
                    "（例: glyph(\"Z\") / glyph(\"7\") / "
                    "glyph(\"seven\")）。")
        # compiler157 handoff: other bad escapes in a glyph
        # name (\\b \\f \\v \\a \\e \\r \\0 \\'
        # \\q \\x, in glyph/metrics/compose/pair names alike)
        # got only the generic TH001 text; enumerate the
        # accepted escapes instead of leaving the user to
        # guess which spellings exist.
        m = re.match(r"\\([^tn\"\\])", at)
        if m and re.search(
                r'\b(?:glyph|metrics|compose|pair)\s*\('
                r'[^)]*"[^"]*$', before):
            return (f"グリフ名に `\\{m.group(1)}` エスケープは"
                    "ありません。使えるエスケープは \\t・\\n・"
                    "\\\"・\\\\・\\u{...}（1〜6桁の16進数）"
                    "だけです。文字そのものか "
                    "post 名で書いてください。")
        # Habits from other languages, batch 5 (compiler136
        # real-use: a two-counter Minsky machine in prep,
        # @/%/& hinting, Modify W+4).  Each was a bare generic
        # TH001, and // floor division was reported on the
        # following line because // starts a comment.  The
        # hint used to search every preceding line's raw
        # text, so a //2 inside a string or block comment, or
        # an unrelated error after a continuation line, also
        # drew it (compiler137 handoff).  It now shares the
        # display layer's conservative shape test
        # (floor_div_comment_position), so the hint appears
        # exactly when the position is relocated to the //.
        # compiler164 handoff: // inside a Shift /
        # ConstrainTo argument, a tape index or a Render
        # attribute reports inside the argument expression
        # but got no hint.  The column must lie inside the
        # context span up to the //, which keeps
        # pair("H" // 2) and Contour[7 // 2] on their own
        # paths.
        _slash164 = None
        for _pat164 in (
                r"\.(?:ShiftX|ShiftY|Shift|ConstrainTo)"
                r"\s*\([^)]*//",
                r"\[Render\s*\([^)]*//",
                r"\b(?!Contour\b)[A-Za-z_]\w*\s*"
                r"\[[^\]]*//",
                # compiler165 handoff: // in a Contour index,
                # a tape-element assignment, an fpgm var and
                # an array-literal context got no // hint
                # (the array form was misguided to the array
                # advice).  Tape/fpgm diagnostics land before
                # the // (on the index bracket / var), so the
                # column-inside-span test below is what ties
                # them to this //; a semicolon before the //
                # (a real trailing comment) never matches.
                r"\bContour\s*\[[^\]]*//",
                r"\b[A-Za-z_]\w*\s*\[[^\]]*\]\s*="
                r"\s*[^;]*//",
                r"=\s*\[[^\];]*//"):
            _m164 = re.search(_pat164, text)
            if _m164 and column and \
                    _m164.start() < column <= _m164.end():
                _slash164 = _m164
                break
        if _slash164:
            return ("`//` は行コメントで、床除算・複合代入では"
                    "ありません（行の残りがコメント化して"
                    "います）。除算は `/`、複合代入は "
                    "`x /= 2;` と書いてください。")
        _fpgm_var165 = re.search(
            r"\bvar\s+[A-Za-z_]\w*\s*:\s*[A-Za-z_]\w*"
            r"\s*=\s*[^;]*//", text)
        if _fpgm_var165 and column and \
                _fpgm_var165.start() < column \
                <= _fpgm_var165.end() and \
                _inside_named_block(source, line, column,
                                    r"\bfpgm\b"):
            return ("`//` は行コメントで、床除算・複合代入では"
                    "ありません（行の残りがコメント化して"
                    "います）。除算は `/`、複合代入は "
                    "`x /= 2;` と書いてください。")
        # compiler166 handoff: // in a top-level bare
        # expression and a tokens-bare expression got no //
        # hint.  The bare-numeric shape at the line start (or
        # right after tokens {) with the column at or before
        # the // keeps ordinary syntax errors with a trailing
        # comment on their own hints.
        _slash166 = re.match(
            r"\s*(?:tokens\s*\{\s*)?-?\d[^;{}]*//", text)
        if _slash166 and column and \
                column <= _slash166.end() - 1:
            return ("`//` は行コメントで、床除算・複合代入では"
                    "ありません（行の残りがコメント化して"
                    "います）。除算は `/`、複合代入は "
                    "`x /= 2;` と書いてください。")
        # compiler167 handoff: // right after ppem / a
        # number in a when condition was bare TH001 (the
        # when (ppem > 7 // 2) form already guides to the
        # band shape and is not matched here).
        _when167 = re.search(
            r"\bwhen\s*\(\s*(?:ppem|-?\d+)\s*//", text)
        if _when167 and column and \
                column <= _when167.end() - 1:
            return ("`//` は行コメントで、床除算・複合代入では"
                    "ありません（行の残りがコメント化して"
                    "います）。when の条件は ppem の帯で"
                    "書いてください（例: when (ppem) "
                    "{ in 9..12 => ...; }）。")
        # compiler168 handoff: // after an assignment to a
        # non-interval stab item (host / x / ppem / size /
        # threshold / value) was bare TH001 at the stab
        # keyword; the interval form already relocates.
        _stab168 = re.search(
            r"\bstab\s*\{[^;]*=[^;]*//", text)
        if _stab168 and column and \
                _stab168.start() < column <= _stab168.end():
            return ("`//` は行コメントで、床除算・複合代入では"
                    "ありません（行の残りがコメント化して"
                    "います）。除算は `/`、複合代入は "
                    "`x /= 2;` と書いてください。")
        # compiler169 handoff: // after a non-negative
        # kerning pair value was bare TH001 at the value
        # (the negative form already relocates with a hint
        # and is not matched here).
        _kern169 = re.search(
            r"\bpair\s*\([^)]*\)\s*=>\s*\d[^;]*//",
            text)
        if _kern169 and column and \
                _kern169.start() < column <= _kern169.end():
            return ("`//` は行コメントで、床除算・複合代入では"
                    "ありません（行の残りがコメント化して"
                    "います）。除算は `/`、複合代入は "
                    "`x /= 2;` と書いてください。")
        if floor_div_comment_position(source, line, column):
            return ("`//` は行コメントで、床除算・複合代入では"
                    "ありません（行の残りがコメント化しています）。"
                    "除算は `/`、複合代入は "
                    "`x /= 2;` と書いてください。")
        # Habits from other languages, batch 6 (compiler137
        # real-use: an abelian sandpile in prep, cmr10 $/?/#,
        # Modify germandbls/ae).  Each was a bare generic
        # TH001; not/and/or also landed on the following token,
        # past the word check further below.
        m = re.search(r"\b(and|or|not)$", tail)
        if m:
            op = {"and": "&&", "or": "||", "not": "!"}[m.group(1)]
            return (f"論理演算子に `{m.group(1)}` はありません。"
                    f"`{op}` を使ってください。")
        if word in ("elsif", "unless") or re.search(
                r"\b(?:elsif|unless)\s*\([^)]*\)$", tail):
            kw = word if word in ("elsif", "unless") else \
                re.search(r"\b(elsif|unless)\b", tail).group(1)
            alt = ("`else if (...) { ... }`" if kw == "elsif"
                   else "`if (!(条件)) { ... }`")
            return f"`{kw}` はありません。{alt} と書いてください。"
        if word in ("foreach", "try", "catch", "finally",
                    "throw") or re.search(
                r"\b(?:foreach|for\s+each)\b[^;{]*$", tail) or \
                re.search(r"\b(?:try|catch|finally)$", tail):
            if "foreach" in text or "for each" in text:
                return ("foreach / for-each はありません。添字の "
                        "for (var i: int = 0; i < t.length; "
                        "i += 1) { ... t[i] ... } と書いて"
                        "ください。")
            return ("例外（try / catch / throw）はありません。"
                    "失敗しうる条件は if で先に分岐して"
                    "ください。")
        if re.match(r"\s*(?:import|include)\b", text):
            return ("import / include はありません。ソースは"
                    "単一ファイルで、関数は同じソースの fpgm "
                    "内に定義してください。")
        if word in ("public", "private", "protected") or \
                re.search(r"\b(?:public|private|protected)$",
                          tail):
            return ("アクセス修飾子（public / private 等）は"
                    "ありません。修飾子を外して宣言して"
                    "ください。")
        # Comparator lambdas from sorting Kruskal edges
        # (compiler145): data.sort((a, b) => a - b) was
        # misdiagnosed as a comma-separated declaration, and
        # sort_by(data, a => a) was bare.  Kerning pair(...)
        # => and when arms are the only real => forms.
        if (re.search(r"=\s*\([^)]*\)\s*=>", text)
                or (re.search(r"\([^()]*\)\s*=>", text)
                    and not re.search(r"\bpair\s*\(", text))
                or re.search(r"[,\(]\s*[A-Za-z_]\w*\s*=>",
                             text)):
            return ("ラムダ式はありません。関数は fpgm 内に "
                    "fn 名前(...) -> 型 { ... } と定義して"
                    "ください（関数を値として渡す形も"
                    "ありません）。")
        if re.match(r"\d[eE][+-]?\d", at):
            return ("指数表記（1e3 等）はありません。10進の"
                    "整数で書いてください（例: 1000）。")
        if re.match(r"0[oO][0-7]", at):
            return ("8進リテラル `0o...` はありません。10進か"
                    "16進（例: 0x2A）で書いてください。")
        if re.match(r"\.\d", at) and \
                before.rstrip()[-1:] in ("(", ",", "=", "+",
                                         "-", "*", "/"):
            return ("小数点から始まるリテラル（.5.px 等）は"
                    "ありません。0 を付けて 0.5.px と書いて"
                    "ください。")
        # Disjoint-set declarations from a Kruskal scan
        # (compiler145): disjoint_set<int> d; / union_find d;
        # were bare generic TH001, unlike queue<...> below.
        m = re.search(r"(?:^|[{;]\s*)(disjoint_set|union_find"
                      r"|DisjointSet|UnionFind|DSU|dsu)\b", text)
        if m:
            return (f"`{m.group(1)}` 型はありません。"
                    "素集合は親配列の tape で表してください"
                    "（例: tape<int, 7> parent; prep で "
                    "parent[i] = i; と初期化し、根は "
                    "while (parent[r] != r) { r = parent[r]; } "
                    "で辿ります）。")
        # String declarations / C arrays from a Levenshtein
        # scan (compiler146): string a = "kitten"; / str a =
        # ... and prep { int dp[7][8]; } were bare generic
        # TH001, although var a: string already explains
        # itself (TH051).
        m = re.search(r"(?:^|[{;]\s*)(string|str|String|Str)"
                      r"\s+[A-Za-z_]\w*\s*=", text)
        if m:
            return (f"`{m.group(1)}` 型はありません。"
                    "文字列型自体が無く、1文字は int の"
                    "コード（例: 'k' は 107）で、列は tape の"
                    "区画へ数値コードで代入してください"
                    "（文字列リテラルは glyph(\"...\") 等の"
                    "名前指定だけに使えます）。")
        # Complex declarations from a Mandelbrot scan
        # (compiler147): complex z = 0; / Complex z; were
        # bare generic TH001.
        m = re.search(r"(?:^|[{;]\s*)(complex|Complex)\s+"
                      r"[A-Za-z_]\w*", text)
        if m:
            return (f"`{m.group(1)}` 型はありません。"
                    "複素数型自体が無く、実部と虚部は固定"
                    "小数点の int の組で持ちます（例: "
                    "var x: int = 0; var y: int = 0; として "
                    "nx = (x * x - y * y) / 1000 + cx; "
                    "y = (2 * x * y) / 1000 + cy; x = nx;）。"
                    "点の列は tape の区画へ組で置いて"
                    "ください。")
        # Board declarations from an N-queens scan
        # (compiler148): board<int, 8> col; / Board board;
        # were bare generic TH001.
        m = re.search(r"(?:^|[{;]\s*)(board|Board|chessboard"
                      r"|Chessboard)\b", text)
        if m:
            return (f"`{m.group(1)}` 型はありません。"
                    "盤面型自体が無く、配置は行ごとの列番号を"
                    " tape の要素で持ちます（例: "
                    "tape<int, 8> col; として col[row] が"
                    "その行の列、対角の衝突は列の差の絶対値"
                    "と行の差の比較で判定します）。")
        # Perceptron / ML declarations from a training
        # scan (compiler149): neuron w; / Perceptron p; /
        # tensor/matrix/model/dataset/vector declarations
        # were bare generic TH001.
        m = re.search(r"(?:^|[{;]\s*)(neuron|Neuron"
                      r"|perceptron|Perceptron|tensor|Tensor"
                      r"|matrix|Matrix|model|Model|dataset"
                      r"|Dataset|vector|Vector)"
                      r"(?:\s*<|\s+[A-Za-z_]\w*)", text)
        if m:
            return (f"`{m.group(1)}` 型はありません。"
                    "モデル・テンソル型自体が無く、重みと"
                    "バイアスは tape の要素、学習データは"
                    "tape の区画へ平坦化して持ちます（例: "
                    "tape<int, 3> w; として w[0] / w[1] が"
                    "重み、w[2] がバイアス。学習は while "
                    "ループで誤差のある行だけ更新します）。")
        # Huffman / tree declarations from a coding scan
        # (compiler150): huffman h; / tree t; / node n; /
        # heap h; / codebook c; were bare generic TH001.
        m = re.search(r"(?:^|[{;]\s*)(huffman|Huffman"
                      r"|tree|Tree|node|Node|heap|Heap"
                      r"|codebook|frequency|leaf)"
                      r"(?:\s*<|\s+[A-Za-z_]\w*)", text)
        if m:
            return (f"`{m.group(1)}` 型はありません。"
                    "木・ヒープ・符号表型自体が無く、節点は"
                    " tape の添字、重み・親・左右の子は"
                    "別々の tape の要素で持ちます（例: "
                    "tape<int, 11> weight; tape<int, 11> "
                    "parent; として weight[node] が頻度、"
                    "parent[node] が親。最小2つの選択は"
                    "走査ループで書きます）。")
        # CRC / checksum declarations from a CRC-16 scan
        # (compiler151): crc16 c; / checksum c; /
        # polynomial p; / register r; / digest d; /
        # octet b; were bare generic TH001.
        m = re.search(r"(?:^|[{;]\s*)(crc16|crc32|crc"
                      r"|checksum|polynomial|digest"
                      r"|register|octet)"
                      r"(?:\s*<|\s+[A-Za-z_]\w*)", text)
        if m:
            return (f"`{m.group(1)}` 型はありません。"
                    "CRC・チェックサム型自体が無く、剰余"
                    "レジスタは int 変数、生成多項式と"
                    "初期値は int 定数、入力バイト列は "
                    "tape の要素で持ちます（例: "
                    "tape<int, 9> data; var crc: int = "
                    "65535; として crc = crc ^ "
                    "(data[i] << 8); の後、8回 "
                    "crc = ((crc << 1) ^ 4129) & 65535; "
                    "等と回します）。")
        # RSA / key / bigint declarations from a toy-RSA
        # scan (compiler152): rsa k; / prime p; /
        # keypair k; / bigint x; / modulus n; /
        # ciphertext c; / public_key k; etc. were bare
        # generic TH001.
        m = re.search(r"(?:^|[{;]\s*)(rsa|prime|keypair"
                      r"|bigint|bignum|modulus|ciphertext"
                      r"|plaintext|public_key|private_key"
                      r"|key)"
                      r"(?:\s*<|\s+[A-Za-z_]\w*)", text)
        if m:
            return (f"`{m.group(1)}` 型はありません。"
                    "RSA・鍵・多倍長整数型自体が無く、"
                    "素数・法・指数・平文・暗号文は int "
                    "定数／変数、冪剰余は fpgm 内 fn の"
                    "二乗・乗算ループで持ちます（例: "
                    "var n: int = 3233; var c: int = "
                    "modpow(65, 17, n); として fn 内で "
                    "result = (result * b) % mod; "
                    "b = (b * b) % mod; e = e / 2; と"
                    "回します）。int は符号付き32ビット"
                    "なので、積が収まる小さい法でだけ"
                    "書けます。")
        # PRNG / shuffle declarations from an xorshift
        # scan (compiler153): random r; / rng r; / seed s; /
        # deck d; / card c; etc. were bare generic TH001.
        m = re.search(r"(?:^|[{;]\s*)(random|rng|prng"
                      r"|seed|shuffle|deck|card|generator"
                      r"|state)"
                      r"(?:\s*<|\s+[A-Za-z_]\w*)", text)
        if m:
            return (f"`{m.group(1)}` 型はありません。"
                    "乱数生成器・山札型自体が無く、種・"
                    "状態は int 変数、次の値は fpgm 内 fn、"
                    "山札は tape の要素で持ちます（例: "
                    "tape<int, 8> deck; var s: int = "
                    "44257; として s = next16(s); の後 "
                    "j = s % (i + 1); で deck[i] と "
                    "deck[j] を交換します）。真の乱数源は"
                    "無く、同じ種からは同じ列になります。")
        # Quicksort / explicit-stack declarations from a
        # sorting scan (compiler154): sort s; / quicksort q;
        # / stack st; / pivot p; / partition part; /
        # array a; / list a; were bare generic TH001
        # (stack<...> and list<...> already explain tape).
        m = re.search(r"(?:^|[{;]\s*)(quicksort|sort"
                      r"|stack|pivot|partition|array|list)"
                      r"\s+[A-Za-z_]\w*", text)
        if m:
            return (f"`{m.group(1)}` 型はありません。"
                    "配列・スタック・ソート型自体が無く、"
                    "対象列と未処理区間（lo / hi の組）は "
                    "tape の要素、ピボットとスタックポインタは "
                    "int 変数で持ちます（例: tape<int, 10> a; "
                    "tape<int, 20> st; var sp: int = 0; "
                    "として st[sp] = lo; st[sp + 1] = hi; "
                    "sp += 2; と積み、sp -= 2; で降ろして "
                    "while (sp > 0) で回します。再帰は"
                    "ありません）。")
        # Heapsort declarations from a max-heap scan
        # (compiler155): heapsort h; / sift s; /
        # heapify h; / maxheap h; / priorityqueue q;
        # were bare generic TH001 (heap h; already
        # explains tape from the Huffman scan).
        m = re.search(r"(?:^|[{;]\s*)(heapsort|heap_sort"
                      r"|sift|siftdown|heapify|maxheap"
                      r"|minheap|priorityqueue)"
                      r"\s+[A-Za-z_]\w*", text)
        if m:
            return (f"`{m.group(1)}` 型はありません。"
                    "ヒープ・ソート型自体が無く、対象列は "
                    "tape の要素そのものです（例: "
                    "tape<int, 10> a; として根は a[0]、"
                    "添字 i の子は a[2 * i + 1] / "
                    "a[2 * i + 2]、親は a[(i - 1) / 2]。"
                    "構築は後ろの親から、取り出しは根と"
                    "末尾を交換して、どちらも sift-down の "
                    "while ループで沈めます。再帰は"
                    "ありません）。")
        # Mergesort declarations from a bottom-up merge
        # scan (compiler156): mergesort m; / merge m; /
        # auxiliary a; / buffer b; / run r; /
        # stable_sort s; / msort m; were bare generic
        # TH001 (sort s; already explains tape from the
        # quicksort scan).
        m = re.search(r"(?:^|[{;]\s*)(mergesort|merge_sort"
                      r"|msort|stable_sort|merge|auxiliary"
                      r"|buffer|run)"
                      r"\s+[A-Za-z_]\w*", text)
        if m:
            return (f"`{m.group(1)}` 型はありません。"
                    "マージ・ソート・補助配列型自体が無く、"
                    "対象列と補助配列は tape の要素、"
                    "区間の幅と lo / mid / hi の境界は "
                    "int 変数で持ちます（例: "
                    "tape<int, 10> a; tape<int, 10> tmp; "
                    "var width: int = 1; として "
                    "while (width < 10) で幅を倍にし、"
                    "左右の半分を小さい方から tmp へ"
                    "併合して書き戻します。再帰は"
                    "ありません）。")
        # Radix-sort declarations from an LSD scan
        # (compiler157): radix r; / counting c; /
        # bucket b; / digit d; / pass p; / histogram h;
        # were bare generic TH001 (frequency already
        # explains tape from the Huffman scan).
        m = re.search(r"(?:^|[{;]\s*)(radix_sort"
                      r"|counting_sort|bucket_sort|radix"
                      r"|counting|bucket|digit|pass"
                      r"|histogram)"
                      r"\s+[A-Za-z_]\w*", text)
        if m:
            return (f"`{m.group(1)}` 型はありません。"
                    "基数・バケット・度数型自体が無く、"
                    "対象列・出力先・度数表は tape の要素、"
                    "桁・パス・指数は int 変数で持ちます"
                    "（例: tape<int, 8> a; tape<int, 8> "
                    "out; tape<int, 10> cnt; var exp: int "
                    "= 1; として桁 (a[i] / exp) % 10 を"
                    "数え、累積位置へ out へ散らして"
                    "書き戻し、exp を10倍して繰り返します）。"
                    )
        # Floyd-Warshall declarations from an
        # all-pairs scan (compiler158): floyd f; /
        # warshall w; / graph g; / distance d; /
        # vertex v; / edge e; / path p; /
        # adjacency a; / relax r; were bare generic
        # TH001 (matrix already explains tape from
        # the perceptron scan).
        m = re.search(r"(?:^|[{;]\s*)(floyd_warshall"
                      r"|floyd|warshall|graph|distance"
                      r"|vertex|edge|path|adjacency"
                      r"|relax)"
                      r"\s+[A-Za-z_]\w*", text)
        if m:
            return (f"`{m.group(1)}` 型はありません。"
                    "グラフ・距離行列型自体が無く、"
                    "距離行列は1次元へ平坦化した tape "
                    "の要素、頂点・経由点・辺の端点は "
                    "int 変数で持ちます（例: "
                    "tape<int, 25> d; として "
                    "d[i * 5 + j]、辺が無い所は大きな"
                    "数 999 を入れておき、k / i / j の"
                    "三重 while ループで "
                    "d[i * 5 + k] + d[k * 5 + j] "
                    "と比較して緩和します。再帰は"
                    "ありません）。")
        # Sieve declarations from an Eratosthenes
        # scan (compiler159): sieve s; / primes p; /
        # composite c; / multiple m; / divisor d; /
        # factor f; / eratosthenes e; / bitset b; /
        # boolean_array a; were bare generic TH001
        # (prime already explains itself from the
        # RSA scan).
        m = re.search(r"(?:^|[{;]\s*)(eratosthenes"
                      r"|boolean_array|sieve|primes"
                      r"|composite|multiple|divisor"
                      r"|factor|bitset)"
                      r"\s+[A-Za-z_]\w*", text)
        if m:
            return (f"`{m.group(1)}` 型はありません。"
                    "篩・素数表・ビット集合型自体が無く、"
                    "合成数表は tape の要素の 0/1、"
                    "素数・倍数・約数は int 変数で"
                    "持ちます（例: tape<int, 101> c; "
                    "として c[m] = 1; が倍数の印、"
                    "p * p <= 100 の間、未印の p について "
                    "m = p * p から m += p で印を付け、"
                    "最後に c[i] == 0 を数えます。"
                    "再帰はありません）。")
        # Image-convolution declarations from a
        # Sobel scan (compiler160): image i; /
        # pixel p; / kernel k; / convolution c; /
        # sobel s; / grayscale g; / bitmap b; /
        # framebuffer f; / canvas c; / filter f; /
        # blur b; / sharpen s; / edge_map e; were
        # bare generic TH001.
        m = re.search(r"(?:^|[{;]\s*)(convolution"
                      r"|framebuffer|grayscale|edge_map"
                      r"|image|pixel|kernel|sobel|bitmap"
                      r"|canvas|filter|blur|sharpen)"
                      r"\s+[A-Za-z_]\w*", text)
        if m:
            return (f"`{m.group(1)}` 型はありません。"
                    "画像・カーネル・フィルタ型自体が無く、"
                    "画素は tape の要素の int（輝度）、"
                    "カーネルと出力先も別の tape、"
                    "座標・幅は int 変数で持ちます"
                    "（例: tape<int, 25> img; "
                    "tape<int, 9> kern; として "
                    "img[y * 5 + x] と "
                    "kern[ky * 3 + kx] を y / x / ky / kx "
                    "の四重 while ループで累積します。"
                    "ピクセル量なら px 型、再帰は"
                    "ありません）。")
        # Base64 declarations from an encoding scan
        # (compiler161): base64 b; / byte b; / bytes b; /
        # string s; / char c; / text t; / ascii a; /
        # alphabet a; / sextet s; / encoding e; / b64 b; /
        # codepoint c; / unicode u; were bare generic
        # TH001 (octet already explains itself from the
        # CRC scan).
        m = re.search(r"(?:^|[{;]\s*)(base64|encoding"
                      r"|alphabet|codepoint|unicode"
                      r"|sextet|ascii|bytes|byte|string"
                      r"|char|text|b64)"
                      r"\s+[A-Za-z_]\w*", text)
        if m:
            return (f"`{m.group(1)}` 型はありません。"
                    "文字列・バイト列・符号化型自体が無く、"
                    "入力バイト・6ビット値・出力文字"
                    "コードは tape の要素の int、"
                    "パディング個数は int 変数で"
                    "持ちます（例: tape<int, 8> data; "
                    "tape<int, 12> sext; として3バイトを "
                    "(b0 << 16) | (b1 << 8) | b2 に詰め、"
                    ">> 18 / >> 12 / >> 6 / >> 0 と "
                    "& 63 で6ビットずつ取り出して"
                    "範囲分岐で文字コードへ直します。"
                    "再帰はありません）。")
        # var x: pair = 0; (compiler162): pair is the
        # kerning keyword, so this is TH001, not TH051.
        if re.search(r":\s*pair\s*=", text):
            return ("`pair` 型はありません（pair は"
                    "カーニング指定の予約語です）。"
                    "圧縮・ラン・組型自体が無く、"
                    "連続回数と記号は別の tape の要素の "
                    "int（counts[r] / symbols[r]）で"
                    "持ちます。")
        # Run-length declarations from an RLE scan
        # (compiler162): rle r; / runs r; / runlength r; /
        # compress c; / compression c; / packed p; /
        # pair p; / pairs p; / symbol s; / symbols s; /
        # count c; / counts c; / repeats r; /
        # sequence s; were bare generic TH001 (run and
        # repeat already explain themselves from the
        # mergesort / loop scans).
        m = re.search(r"(?:^|[{;]\s*)(compression"
                      r"|runlength|compress|sequence"
                      r"|symbols|symbol|repeats|packed"
                      r"|counts|count|pairs|pair|runs|rle)"
                      r"\s+[A-Za-z_]\w*", text)
        if m:
            return (f"`{m.group(1)}` 型はありません。"
                    "圧縮・ラン・組・列型自体が無く、"
                    "入力記号・連続回数・出力記号は "
                    "tape の要素の int、ランの個数は "
                    "int 変数で持ちます（例: "
                    "tape<int, 10> data; "
                    "tape<int, 4> counts; "
                    "tape<int, 4> symbols; として"
                    "同じ記号が続く間 cnt を増やし、"
                    "counts[runs] = cnt; "
                    "symbols[runs] = sym; と書きます。"
                    "再帰はありません）。")
        # Varint declarations from an LEB128 scan
        # (compiler163): varint v; / leb128 v; /
        # uleb128 v; / sleb128 v; / zigzag z; /
        # continuation c; / payload p; / chunk c; /
        # encoded e; were bare generic TH001 (byte/
        # bytes/octet already explain themselves in
        # the Base64 / CRC contexts).
        m = re.search(r"(?:^|[{;]\s*)(continuation"
                      r"|uleb128|sleb128|encoded|varint"
                      r"|leb128|zigzag|payload|chunk)"
                      r"\s+[A-Za-z_]\w*", text)
        if m:
            return (f"`{m.group(1)}` 型はありません。"
                    "可変長符号化・バイト列型自体が無く、"
                    "元の値・符号化バイト・復号値は "
                    "tape の要素の int、符号化後の"
                    "長さは int 変数で持ちます（例: "
                    "tape<int, 7> values; "
                    "tape<int, 13> encoded; として "
                    "v & 127 を書き、v >> 7 が残れば "
                    "| 128 で継続ビットを立てます。"
                    "再帰はありません）。")
        # UTF-8 declarations from an encoding scan
        # (compiler164): utf8 u; / utf_8 u; /
        # code_point c; / scalar s; / surrogate s; /
        # utf16 u; / utf32 u; / rune r; / char32 c; /
        # lead_byte b; / trail_byte b; were bare
        # generic TH001 (codepoint/unicode/encoding
        # already explain themselves in the Base64
        # context).
        m = re.search(r"(?:^|[{;]\s*)(code_point"
                      r"|lead_byte|trail_byte|surrogate"
                      r"|scalar|char32|utf_8|utf16"
                      r"|utf32|utf8|rune)"
                      r"\s+[A-Za-z_]\w*", text)
        if m:
            return (f"`{m.group(1)}` 型はありません。"
                    "UTF-8・文字列・バイト列型自体が無く、"
                    "コードポイント・符号化バイト・"
                    "復号値は tape の要素の int、"
                    "符号化後の長さは int 変数で"
                    "持ちます（例: tape<int, 5> points; "
                    "tape<int, 13> encoded; として "
                    "cp < 128 / cp < 2048 / cp < 65536 "
                    "の範囲分岐で先行バイトと継続"
                    "バイト 128 | (cp & 63) を書きます。"
                    "再帰はありません）。")
        # Hamming declarations from an error-
        # correction scan (compiler165): hamming c; /
        # codeword c; / parity p; / syndrome s; /
        # ecc e; / bit b; / bits b; / data_bits d; /
        # parity_bit p; / hamming74 c; / sec c; /
        # secded c; were bare generic TH001
        # (checksum already explains itself in the
        # CRC context).
        m = re.search(r"(?:^|[{;]\s*)(hamming74"
                      r"|data_bits|parity_bit|codeword"
                      r"|hamming|syndrome|parity|secded"
                      r"|ecc|bits|bit|sec)"
                      r"\s+[A-Za-z_]\w*", text)
        if m:
            return (f"`{m.group(1)}` 型はありません。"
                    "誤り訂正符号・ビット列型自体が無く、"
                    "データビット・符号語・訂正後は "
                    "tape の要素の int、パリティ・"
                    "シンドロームは int 変数で"
                    "持ちます（例: tape<int, 4> data; "
                    "tape<int, 7> code; として "
                    "code[0] = (data[0] + data[1] + "
                    "data[3]) % 2 等、シンドロームが"
                    "指す位置を 1 - 値で反転します。"
                    "再帰はありません）。")
        # Topological-sort declarations from a Kahn
        # scan (compiler166): topological x; /
        # toposort x; / topo_sort x; / dag x; /
        # indegree x; / vertices x; / kahn x; /
        # dependency x; / dependencies x; /
        # prerequisite x; / prerequisites x; were
        # bare generic TH001 (vertex/adjacency/graph/
        # node/edge already explain themselves in the
        # graph contexts).
        m = re.search(r"(?:^|[{;]\s*)(topological"
                      r"|dependencies|prerequisites"
                      r"|dependency|prerequisite|topo_sort"
                      r"|toposort|indegree|vertices|kahn"
                      r"|dag)"
                      r"\s+[A-Za-z_]\w*", text)
        if m:
            return (f"`{m.group(1)}` 型はありません。"
                    "有向グラフ・依存関係型自体が無く、"
                    "辺・入次数・順序・キューは tape の"
                    "要素の int、頂点・処理済み数は int "
                    "変数で持ちます（例: tape<int, 18> "
                    "edges; tape<int, 7> indeg; として辺は "
                    "(始点, 終点) の2つ組を平坦化し、"
                    "入次数0の頂点からキューで処理して"
                    "終点の入次数を減らします。"
                    "再帰はありません）。")
        # LIS declarations from a longest-increasing-
        # subsequence scan (compiler167): lis x; /
        # subsequence x; / increasing x; / patience x; /
        # tails x; / predecessor x; / dp x; /
        # dynamic_programming x; / longest x; were bare
        # generic TH001 (sequence already explains
        # itself in the run-length context).
        m = re.search(r"(?:^|[{;]\s*)(dynamic_programming"
                      r"|subsequence|predecessor|increasing"
                      r"|patience|longest|tails|lis|dp)"
                      r"\s+[A-Za-z_]\w*", text)
        if m:
            return (f"`{m.group(1)}` 型はありません。"
                    "部分列・動的計画法型自体が無く、"
                    "入力列・dp表・前任者・部分列は tape の"
                    "要素の int、最良の添字・長さは int "
                    "変数で持ちます（例: tape<int, 16> a; "
                    "tape<int, 16> dp; tape<int, 16> pred; "
                    "として a[j] < a[i] かつ dp[j] + 1 > "
                    "dp[i] なら dp[i] と pred[i] = j を"
                    "更新し、前任者をたどって復元します。"
                    "再帰はありません）。")
        # Max-flow declarations from an Edmonds-Karp
        # scan (compiler168): max_flow x; / flow x; /
        # residual x; / capacity x; / network x; /
        # source x; / sink x; / augmenting_path x; /
        # edmonds_karp x; / ford_fulkerson x; /
        # min_cut x; / bottleneck x; were bare generic
        # TH001 (graph/edge/vertex already explain
        # themselves in the graph contexts).
        m = re.search(r"(?:^|[{;]\s*)(augmenting_path"
                      r"|ford_fulkerson|edmonds_karp"
                      r"|max_flow|residual|capacity"
                      r"|bottleneck|network|min_cut"
                      r"|source|sink|flow)"
                      r"\s+[A-Za-z_]\w*", text)
        if m:
            return (f"`{m.group(1)}` 型はありません。"
                    "ネットワークフロー型自体が無く、"
                    "容量・流量・親・キューは tape の"
                    "要素の int、始点・終点・総流量・"
                    "ボトルネックは int 変数で"
                    "持ちます（例: tape<int, 36> cap; "
                    "tape<int, 36> flow; として容量行列を"
                    "平坦化し、残余容量 "
                    "cap[u * 6 + v] - flow[u * 6 + v] が"
                    "正の辺を BFS でたどって増加路を"
                    "流します。再帰はありません）。")
        # Bellman-Ford declarations (compiler169):
        # bellman_ford x; / shortest_path x; /
        # negative_cycle x; / relaxation x; /
        # distances x; / edge_weight x; /
        # weighted_graph x; were bare generic TH001
        # (distance/graph/predecessor already explain
        # themselves in the Floyd / LIS contexts).
        m = re.search(r"(?:^|[{;]\s*)(bellman_ford"
                      r"|shortest_path|negative_cycle"
                      r"|relaxation|distances|edge_weight"
                      r"|weighted_graph)"
                      r"\s+[A-Za-z_]\w*", text)
        if m:
            return (f"`{m.group(1)}` 型はありません。"
                    "最短路型自体が無く、"
                    "距離・辺の始点・終点・重みは tape の"
                    "要素の int、負閉路の有無・緩和回数は "
                    "int 変数で持ちます（例: "
                    "tape<int, 5> dist; tape<int, 10> ew; "
                    "として全辺を頂点数-1回緩和し、"
                    "dist[eu[e]] + ew[e] < dist[ev[e]] "
                    "なら書き換えます。負の辺があっても"
                    "使えますが、負閉路があると最短路は"
                    "定まりません。再帰はありません）。")
        # Viterbi declarations (compiler170):
        # viterbi x; / hmm x; / hidden_markov x; /
        # markov_chain x; / emission x; /
        # transition x; / observation x; /
        # state_sequence x; / backpointer x; /
        # trellis x; were bare generic TH001.
        m = re.search(r"(?:^|[{;]\s*)(viterbi|hmm"
                      r"|hidden_markov|markov_chain"
                      r"|emission|transition|observation"
                      r"|state_sequence|backpointer"
                      r"|trellis)"
                      r"\s+[A-Za-z_]\w*", text)
        if m:
            return (f"`{m.group(1)}` 型はありません。"
                    "隠れマルコフ型自体が無く、"
                    "初期・遷移・出力スコア（対数確率"
                    "の整数化）・観測列・dp表・"
                    "逆ポインタ・状態列は tape の"
                    "要素の int、最良の状態・スコアは "
                    "int 変数で持ちます（例: "
                    "tape<int, 18> dp; tape<int, 18> bp; "
                    "として dp[t * 3 + cur] = "
                    "max(dp[(t - 1) * 3 + prev] + "
                    "trans[prev * 3 + cur]) + "
                    "emit[cur * 3 + obs[t]] とし、"
                    "前状態を記録して末尾から"
                    "たどります。再帰はありません）。")
        # A* declarations (compiler171): astar x; /
        # a_star x; / heuristic x; / open_list x; /
        # closed_list x; / priority_queue x; / grid x; /
        # pathfinding x; / manhattan x; were bare
        # generic TH001.
        m = re.search(r"(?:^|[{;]\s*)(astar|a_star"
                      r"|heuristic|open_list|closed_list"
                      r"|priority_queue|grid|pathfinding"
                      r"|manhattan)"
                      r"\s+[A-Za-z_]\w*", text)
        if m:
            return (f"`{m.group(1)}` 型はありません。"
                    "A*探索型自体が無く、"
                    "地形コスト・gスコア・親・"
                    "open/closed状態は tape の要素の "
                    "int、展開数・最良の f は int "
                    "変数で持ちます（例: "
                    "tape<int, 35> cost; "
                    "tape<int, 35> gscore; として "
                    "f = gscore[i] + マンハッタン距離"
                    "が最小の open 要素を走査で選び、"
                    "優先度付きキューは使いません。"
                    "再帰はありません）。")
        # Manacher declarations (compiler172):
        # manacher x; / palindrome x; / palindromic x; /
        # radius x; / radii x; / center x; / centre x; /
        # substring x; / d1 x; / d2 x; /
        # longest_palindrome x; were bare generic TH001
        # (string already explains itself).
        m = re.search(r"(?:^|[{;]\s*)(manacher|palindrome"
                      r"|palindromic|longest_palindrome"
                      r"|radius|radii|center|centre"
                      r"|substring|d1|d2)"
                      r"\s+[A-Za-z_]\w*", text)
        if m:
            return (f"`{m.group(1)}` 型はありません。"
                    "回文型自体が無く、文字コード・"
                    "奇数中心の半径 d1・偶数中心の半径 "
                    "d2 は tape の要素の int、中心・"
                    "最長回文の長さ・開始位置は int "
                    "変数で持ちます（例: "
                    "tape<int, 12> s; tape<int, 12> d1; "
                    "として s[i - k] と s[i + k] を比べ、"
                    "既知の右端 l / r の内側では鏡像の"
                    "半径を流用して展開します。"
                    "文字列型も再帰もありません）。")
        # Fenwick declarations (compiler173):
        # fenwick x; / binary_indexed_tree x; /
        # prefix_sum x; / lowbit x; / range_sum x; /
        # point_update x; / find_kth x; /
        # index_tree x; were bare generic TH001
        # (bit/tree already explain themselves in the
        # Hamming / Huffman contexts).
        m = re.search(r"(?:^|[{;]\s*)(fenwick"
                      r"|binary_indexed_tree|prefix_sum"
                      r"|lowbit|range_sum|point_update"
                      r"|find_kth|index_tree)"
                      r"\s+[A-Za-z_]\w*", text)
        if m:
            return (f"`{m.group(1)}` 型はありません。"
                    "Fenwick木（binary indexed tree）"
                    "型自体が無く、元の配列・部分和を"
                    "蓄える bit 配列・累積和は tape の"
                    "要素の int、合計・区間和・k番目の"
                    "位置は int 変数で持ちます（例: "
                    "tape<int, 13> bit; として1始まりの"
                    "添字 j を j += j & (0 - j) で進めて"
                    "点更新し、j -= j & (0 - j) で累積和"
                    "を集めます。再帰はありません）。")
        # Minimax declarations (compiler174, system A):
        # minimax x; / alpha_beta x; / alphabeta x; /
        # game_tree x; / tic_tac_toe x; / tictactoe x; /
        # best_move x; / negamax x; / evaluation x; /
        # maximizer x; / minimizer x; / player x; /
        # opponent x; / winner x; / move x; were bare
        # generic TH001 (board already explains itself
        # in the 8-queens context).
        _C174_A_DECL = (
            "minimax", "alpha_beta", "alphabeta",
            "game_tree", "tic_tac_toe", "tictactoe",
            "best_move", "negamax", "evaluation",
            "maximizer", "minimizer", "player",
            "opponent", "winner", "move")
        m = re.search(r"(?:^|[{;]\s*)("
                      + "|".join(_C174_A_DECL)
                      + r")\s+[A-Za-z_]\w*", text)
        if m:
            return (f"`{m.group(1)}` 型はありません。"
                    "minimax（ゲーム木探索）型自体が"
                    "無く、盤面・勝ち筋・手ごとの"
                    "評価値は tape の要素の int、"
                    "最良手・評価値・alpha / beta・"
                    "探索ノード数は int 変数で持ちます"
                    "（例: tape<int, 9> board; "
                    "tape<int, 9> vals; として空きマスを"
                    "走査し、着手して勝敗を判定し、"
                    "相手の手では最小・自分の手では"
                    "最大を取って戻します。"
                    "再帰はありません）。")
        # Tarjan declarations (compiler175, system A):
        # tarjan x; / scc x; / strongly_connected x; /
        # strongly_connected_components x; /
        # lowlink x; / discovery x; / on_stack x; /
        # onstack x; / component x; / components x; /
        # kosaraju x; / condensation x; /
        # dfs_tree x; / back_edge x; / cross_edge x;
        # were bare generic TH001.
        _C175_A_DECL = (
            "tarjan", "scc", "strongly_connected",
            "strongly_connected_components",
            "lowlink", "discovery", "on_stack",
            "onstack", "component", "components",
            "kosaraju", "condensation", "dfs_tree",
            "back_edge", "cross_edge")
        m = re.search(r"(?:^|[{;]\s*)("
                      + "|".join(_C175_A_DECL)
                      + r")\s+[A-Za-z_]\w*", text)
        if m:
            return (f"`{m.group(1)}` 型はありません。"
                    "Tarjan（強連結成分）型自体が"
                    "無く、隣接リスト・発見時刻・"
                    "lowlink・スタック上フラグ・"
                    "成分番号・明示DFSフレームは "
                    "tape の要素の int、時刻"
                    "カウンタ・スタック先端・成分数は "
                    "int 変数で持ちます（例: "
                    "tape<int, 9> disc; "
                    "tape<int, 9> low; として発見時刻を"
                    "付け、明示スタックでDFSし、"
                    "low[v] == disc[v] の頂点で"
                    "スタックから成分を切り出します。"
                    "再帰はありません）。")
        m = re.search(r"\b(int|px|funits|bool)\s+"
                      r"([A-Za-z_]\w*)\s*\[", text)
        if m:
            return (f"C 式の配列宣言 `{m.group(1)} "
                    f"{m.group(2)}[...]` はありません。"
                    "配列は tape だけです（例: tape<int, 56> "
                    "dp;。2次元表は1次元へ平坦化して "
                    "dp[i * 8 + j] と添字計算します）。")
        # Also inside prep { list<int> dist; } (compiler142
        # Dijkstra): the line does not start with the type.
        m = re.search(r"(?:^|[{;]\s*)(Array|Vec|Vector|List"
                      r"|list|array|vector|set|Set|dict|map"
                      r"|queue|deque|stack|Queue|Deque|Stack)"
                      r"\s*<", text)
        if m:
            return (f"`{m.group(1)}<...>` 型はありません。"
                    "配列型は tape だけです（例: "
                    "tape<int, 81> grid;。集合は要素の 0/1 で"
                    "表します）。要素は prep で添字ごとに"
                    "代入してください。")
        if "${" in text:
            return ("文字列補間 `${...}` はありません。"
                    "文字列型自体が無く、文字列リテラルは "
                    "glyph(\"...\") 等の名前指定だけに"
                    "使えます。")
        if at.startswith("$"):
            return ("`$` 始まりの名前はありません。変数は通常の"
                    "識別子、トークンは Tokens.<名前> で"
                    "参照してください。")
        if at.startswith("..."):
            return ("`...`（スプレッド / 可変長引数）は"
                    "ありません。引数は固定個数を宣言順に"
                    "位置で渡してください。")
        if word == "in" and "when" not in text and \
                re.search(r"[\w\]]\s*$", before):
            return ("所属演算子 `in` はありません。tape の走査は "
                    "for ループで要素と比較してください。")
        if word == "is" and re.search(r"[\w\]]\s*$", before):
            return ("`is` 演算子はありません。等値比較は `==`、"
                    "型判定はありません（型は宣言で決まります）。")
        if word in ("int", "px", "funits", "bool") and \
                re.search(r"\bfn\s+[A-Za-z_]\w*\s*\([^)]*\)\s*$",
                          before):
            return ("戻り値型は矢印で書きます"
                    f"（fn 名前(...) -> {word} {{ ... }} の形"
                    "です）。")
        if re.search(r"\bwhen\s*\(\s*(?:size|pointSize"
                     r"|ppemSize|pixels)\b", text):
            return ("when の条件は ppem だけです"
                    "（when (ppem) { in 9..12 => ...; }）。")
        if at.startswith(":="):
            return ("`:=` 宣言はありません。宣言は "
                    "`var x: int = 0;` / `val x: int = 0;`、"
                    "代入は `x = 0;` と書いてください。")
        if at.startswith(":") and re.search(
                r"[A-Za-z_]\w*\s*\(\s*[A-Za-z_]\w*\s*$", before):
            return ("名前付き引数はありません。引数は宣言順に"
                    "位置で渡してください。")
        if word == "goto" or re.search(r"\bgoto$", tail):
            return ("`goto` / ラベルはありません。繰り返しは "
                    "while / for、脱出は break、条件分岐は "
                    "if / else で書いてください。")
        if re.search(r"\bbreak$", tail):
            return ("ラベル付き break はありません。break は"
                    "最内ループだけを抜けます。外側も抜けるなら"
                    "フラグ変数を立てて外側の条件で見て"
                    "ください。")
        if at.startswith(":") and re.search(
                r"(?:^|[{;]\s*)[A-Za-z_]\w*\s*$", before) and \
                re.match(r":\s*(?:while|for|if)\b", at):
            return ("ラベルはありません。繰り返しは while / for、"
                    "脱出は break（最内ループのみ）で書いて"
                    "ください。")
        if word in ("loop", "until", "match") or re.search(
                r"\b(?:loop|until\s*\([^)]*\)|match(?:\s+\S+)?)$", tail):
            kw = word if word in ("loop", "until", "match") else \
                re.search(r"\b(loop|until|match)\b", tail).group(1)
            alt = {"loop": "無限ループは while (true) { ... }",
                   "until": "条件が真になるまで、は "
                            "while (!(条件)) { ... }",
                   "match": "分岐は if / else if の連鎖"}[kw]
            return f"`{kw}` はありません。{alt} で書いてください。"
        if word == "ref" or re.search(r"\bref$", tail):
            return ("参照引数はありません。関数は値を受け取って"
                    "値を返すだけです。カウンタを進めるなら"
                    "戻り値を代入し直すか、tape の要素を"
                    "呼び出し側で更新してください。")
        if at.startswith("=") and not at.startswith("==") and \
                re.search(r"\bfn\s+[A-Za-z_]\w*\s*\([^)]*"
                          r":\s*[A-Za-z_]\w*\s*$", before):
            return ("仮引数の既定値はありません。呼び出し側で"
                    "毎回引数を渡してください。")
        if re.search(r"\belse$", tail) and word != "if" and \
                not at.startswith("{"):
            return ("else の本体にも波括弧が要ります"
                    "（else { ... } の形です。else if は"
                    "そのまま書けます）。")
        m = re.search(r"\b(if|while|for)\s*\([^)]*\)\s*$", before)
        if m and not at.startswith("{"):
            return (f"{m.group(1)} の本体には波括弧が要ります"
                    f"（{m.group(1)} (...) {{ ... }} の形で、"
                    "1文だけでも省略できません）。")
        if at.startswith("=") and not at.startswith("==") and \
                re.search(r"(?:^|[{;]\s*)[A-Za-z_]\w*"
                          r"(?:\[[^\]]*\])?\s*=\s*[A-Za-z_]\w*"
                          r"(?:\[[^\]]*\])?\s*$", before):
            return ("連鎖代入はありません。1つずつ代入して"
                    "ください（例: b = 0; a = b;）。")
        if re.match(r"(?:\+=|-=|\*=|/=|%=|&=|\|=|\^=)", at) and \
                re.search(r"\b(?:if|while)\s*\(\s*\(?\s*"
                          r"[A-Za-z_]\w*(?:\[[^\]]*\])?\s*$",
                          before):
            return ("条件式の中では代入・複合代入はできません。"
                    "更新はループ本体か条件の手前へ移して"
                    "ください。")
        # Tuple literal for a maze coordinate (compiler144
        # BFS): var p: int = (1, 2); was misdiagnosed as a
        # comma-separated declaration.
        if at.startswith(",") and re.search(
                r"=\s*\([^()]*$", before):
            return ("タプル型・タプルリテラルはありません。"
                    "座標のような組は別々の変数か、1次元に"
                    "平坦化した添字で表してください"
                    "（例: var x: int = 1; var y: int = 2; "
                    "/ idx = y * 7 + x;）。")
        if at.startswith(",") and re.search(
                r"\b(?:var|val)\s+[A-Za-z_]\w*"
                r"(?:\s*:\s*[A-Za-z_]\w*)?"
                r"(?:\s*=\s*[^,;]*)?$", before):
            return ("変数は1宣言に1つだけです。var / val を"
                    "分けて1つずつ宣言してください。")
        if at.startswith(",") and re.search(
                r"(?:^|[{;]\s*)[A-Za-z_]\w*(?:\[[^\]]*\])?"
                r"\s*=[^=][^,;]*$", before):
            return ("カンマ演算子はありません。文を分けて"
                    "ください（例: a = 1; b = 2;）。")
        if at.startswith("{") and before.rstrip().endswith("="):
            return ("辞書・マップ・集合リテラルはありません。"
                    "対応表は tape の要素へ添字で代入して"
                    "ください（例: t[0] = 12;）。")
        if re.search(r"\bin\s+\d+\.\.=\d+", text):
            return ("when (ppem) の帯は両端含みで `..` です"
                    "（例: in 9..12 => ...;）。`..=` では"
                    "ありません。")
        if re.search(r"\bContour\[\d+\.\.", text):
            return ("Contour の範囲指定はありません。輪郭ごとに "
                    "Contour[0]、Contour[1]、…と両軸を書いて"
                    "ください（iは0始まり）。")
        if word and re.search(r"\btokens\s*\{[^}]*\b" +
                              re.escape(word) + r"\s*=", text) and \
                not re.search(r"\b(?:val|const)\s+" +
                              re.escape(word) + r"\b", text):
            return ("tokens 内の宣言には val / const が要ります"
                    "（例: tokens { val stem = 280.funits; }）。")
        if at.startswith(":") and re.search(
                r"\btokens\s*\{[^}]*\b(?:val|const)\s+"
                r"[A-Za-z_]\w*\s*$", before):
            return ("トークン宣言に型注釈は付きません"
                    "（例: tokens { val stem = 280.funits; }。"
                    "値は funits だけです）。")
        if word in ("advance", "lsb", "rsb") and \
                _inside_named_block(source, line, column,
                                    r"\bglyph\s*\("):
            return (f"`{word}` は glyph ブロック内では宣言"
                    "できません。metrics(\"名前\") { advance = "
                    "600.funits; } のように別ブロックで宣言して"
                    "ください。")
        if word == "width" and \
                _inside_named_block(source, line, column,
                                    r"\bmetrics\s*\("):
            return ("metrics の送り幅は width ではなく advance "
                    "です（例: metrics(\"名前\") { advance = "
                    "600.funits; }）。")
        # Other metrics field guesses (compiler158 handoff):
        # advanceWidth / advance_width / left / bearing /
        # lsbearing / kern / height inside metrics were bare
        # TH001 although width above already guides.
        if word in ("advanceWidth", "advance_width") and \
                _inside_named_block(source, line, column,
                                    r"\bmetrics\s*\("):
            return (f"metrics の送り幅は {word} ではなく "
                    "advance です（例: metrics(\"名前\") "
                    "{ advance = 600.funits; }）。")
        if word in ("left", "bearing", "lsbearing") and \
                _inside_named_block(source, line, column,
                                    r"\bmetrics\s*\("):
            return ("metrics のサイドベアリングは lsb / rsb "
                    "です（例: metrics(\"名前\") { advance = "
                    "600.funits; lsb = 40.funits; "
                    "rsb = 40.funits; }）。")
        if word == "kern" and \
                _inside_named_block(source, line, column,
                                    r"\bmetrics\s*\("):
            return ("カーニングは metrics 内ではなく"
                    "トップレベルの kerning ブロックに"
                    "書きます（kerning { pair(\"W\", \"A\") "
                    "=> -40.funits; }）。metrics の項目は "
                    "advance / lsb / rsb です。")
        if word == "height" and \
                _inside_named_block(source, line, column,
                                    r"\bmetrics\s*\("):
            return ("metrics に height の項目はありません。"
                    "項目は advance / lsb / rsb だけです"
                    "（高さの拘束は glyph 内の Baseline / "
                    "CapHeight / Contour[i].Extremes.Top / "
                    ".Bottom で行います）。")
        # More metrics field guesses (compiler159 handoff):
        # advanceHeight / leftSideBearing / bearingLeft /
        # rightSideBearing / sideBearing inside metrics were
        # bare TH001 although height / bearing above guide.
        if word == "advanceHeight" and \
                _inside_named_block(source, line, column,
                                    r"\bmetrics\s*\("):
            return ("metricsに `advanceHeight` の項目はあり"
                    "ません。項目は advance / lsb / rsb だけ"
                    "です（縦書きの送りは宣言できません）。")
        if word in ("leftSideBearing", "bearingLeft") and \
                _inside_named_block(source, line, column,
                                    r"\bmetrics\s*\("):
            return ("左サイドベアリングは `lsb` です"
                    "（例: lsb = 40.funits;）。")
        if word == "rightSideBearing" and \
                _inside_named_block(source, line, column,
                                    r"\bmetrics\s*\("):
            return ("右サイドベアリングは `rsb` です"
                    "（例: rsb = 40.funits;）。")
        if word == "sideBearing" and \
                _inside_named_block(source, line, column,
                                    r"\bmetrics\s*\("):
            return ("サイドベアリングは左が `lsb`、右が "
                    "`rsb` です。")
        # More metrics field guesses (compiler160 handoff):
        # leftBearing / rightBearing / tsb / bsb /
        # topSideBearing / verticalAdvance / advanceX /
        # origin / vOrigin inside metrics were bare TH001,
        # same family as advanceHeight above.
        if word == "leftBearing" and \
                _inside_named_block(source, line, column,
                                    r"\bmetrics\s*\("):
            return ("左サイドベアリングは `lsb` です"
                    "（例: lsb = 40.funits;）。")
        if word == "rightBearing" and \
                _inside_named_block(source, line, column,
                                    r"\bmetrics\s*\("):
            return ("右サイドベアリングは `rsb` です"
                    "（例: rsb = 40.funits;）。")
        if word in ("tsb", "bsb", "topSideBearing",
                    "verticalAdvance") and \
                _inside_named_block(source, line, column,
                                    r"\bmetrics\s*\("):
            return (f"metricsに `{word}` の項目はありませ"
                    "ん。項目は advance / lsb / rsb だけです"
                    "（縦書きの送り・ベアリングは宣言でき"
                    "ません）。")
        if word == "advanceX" and \
                _inside_named_block(source, line, column,
                                    r"\bmetrics\s*\("):
            return ("横の送り幅は `advance` です"
                    "（例: advance = 600.funits;）。")
        if word in ("origin", "vOrigin") and \
                _inside_named_block(source, line, column,
                                    r"\bmetrics\s*\("):
            return (f"metricsに `{word}` の項目はありませ"
                    "ん。項目は advance / lsb / rsb だけ"
                    "です。")
        # More metrics field guesses (compiler161 handoff):
        # xAdvance / yAdvance / horizontalAdvance /
        # horizontalBearing / verticalBearing / minX / maxX /
        # minY / maxY inside metrics were bare TH001, same
        # family as advanceX / origin above.
        if word in ("xAdvance", "horizontalAdvance") and \
                _inside_named_block(source, line, column,
                                    r"\bmetrics\s*\("):
            return ("横の送り幅は `advance` です"
                    "（例: advance = 600.funits;）。")
        if word == "yAdvance" and \
                _inside_named_block(source, line, column,
                                    r"\bmetrics\s*\("):
            return ("metricsに `yAdvance` の項目はありませ"
                    "ん。項目は advance / lsb / rsb だけです"
                    "（縦書きの送りは宣言できません）。")
        if word == "horizontalBearing" and \
                _inside_named_block(source, line, column,
                                    r"\bmetrics\s*\("):
            return ("サイドベアリングは左が `lsb`、右が "
                    "`rsb` です。")
        if word == "verticalBearing" and \
                _inside_named_block(source, line, column,
                                    r"\bmetrics\s*\("):
            return ("metricsに `verticalBearing` の項目は"
                    "ありません。項目は advance / lsb / rsb "
                    "だけです（縦書きのベアリングは宣言でき"
                    "ません）。")
        if word in ("minX", "maxX", "minY", "maxY") and \
                _inside_named_block(source, line, column,
                                    r"\bmetrics\s*\("):
            return (f"metricsに `{word}` の項目はありませ"
                    "ん。輪郭の辺は glyph 内で "
                    "Contour[i].Extremes.Left / .Right / "
                    ".Top / .Bottom で拘束してください。")
        # compiler162 handoff: bottomSideBearing / xOffset /
        # yOffset inside metrics were bare TH001.
        if word == "bottomSideBearing" and \
                _inside_named_block(source, line, column,
                                    r"\bmetrics\s*\("):
            return ("metricsに `bottomSideBearing` の項目は"
                    "ありません。項目は advance / lsb / rsb "
                    "だけです（縦書きの送り・ベアリングは"
                    "宣言できません）。")
        if word in ("xOffset", "yOffset") and \
                _inside_named_block(source, line, column,
                                    r"\bmetrics\s*\("):
            return (f"metricsに `{word}` の項目はありません。"
                    "項目は advance / lsb / rsb だけです"
                    "（配置オフセットは compose の @(...) "
                    "で書きます）。")
        # compiler163 handoff: originX / originY / top /
        # bottom / xMin / yMin / spacing / tracking / lsb2
        # inside metrics were bare TH001.
        if word in ("originX", "originY") and \
                _inside_named_block(source, line, column,
                                    r"\bmetrics\s*\("):
            return (f"metricsに `{word}` の項目はありません。"
                    "項目は advance / lsb / rsb だけです"
                    "（配置オフセットは compose の @(...) "
                    "で書きます）。")
        if word in ("top", "bottom", "xMin", "yMin") and \
                _inside_named_block(source, line, column,
                                    r"\bmetrics\s*\("):
            return (f"metricsに `{word}` の項目はありません。"
                    "項目は advance / lsb / rsb だけです"
                    "（輪郭の辺は glyph 内の "
                    "Contour[i].Extremes.* で拘束します）。")
        if word in ("spacing", "tracking") and \
                _inside_named_block(source, line, column,
                                    r"\bmetrics\s*\("):
            return (f"metricsに `{word}` の項目はありません。"
                    "項目は advance / lsb / rsb だけです"
                    "（字間は advance と kerning の pair で"
                    "調整します）。")
        if word == "lsb2" and _inside_named_block(
                source, line, column, r"\bmetrics\s*\("):
            return ("metricsに `lsb2` の項目はありません。"
                    "左サイドベアリングは `lsb` です"
                    "（例: lsb = 40.funits;）。")
        # compiler164 handoff: vAdvance / advanceY /
        # ligature / anchor / bboxWidth / bboxHeight / em /
        # units / scale / advance2 / lsbX / rsbX / right
        # inside metrics were bare TH001.
        if word in ("vAdvance", "advanceY") and \
                _inside_named_block(source, line, column,
                                    r"\bmetrics\s*\("):
            return (f"metricsに `{word}` の項目はありません。"
                    "項目は advance / lsb / rsb だけです"
                    "（縦書きの送り幅の宣言はありません）。")
        if word in ("ligature", "anchor") and \
                _inside_named_block(source, line, column,
                                    r"\bmetrics\s*\("):
            return (f"metricsに `{word}` の項目はありません。"
                    "項目は advance / lsb / rsb だけです"
                    "（合字・アンカーの宣言はありません。"
                    "字間は kerning の pair で調整します）。")
        if word in ("bboxWidth", "bboxHeight") and \
                _inside_named_block(source, line, column,
                                    r"\bmetrics\s*\("):
            return (f"metricsに `{word}` の項目はありません。"
                    "項目は advance / lsb / rsb だけです"
                    "（輪郭の辺は glyph 内の "
                    "Contour[i].Extremes.* で拘束します）。")
        if word in ("em", "units", "scale") and \
                _inside_named_block(source, line, column,
                                    r"\bmetrics\s*\("):
            return (f"metricsに `{word}` の項目はありません。"
                    "項目は advance / lsb / rsb だけです"
                    "（フォント全体の寸法の項目は"
                    "ありません）。")
        if word in ("advance2", "lsbX", "rsbX") and \
                _inside_named_block(source, line, column,
                                    r"\bmetrics\s*\("):
            return (f"metricsに `{word}` の項目はありません。"
                    "送り幅は `advance`、サイドベアリングは "
                    "`lsb` / `rsb` です"
                    "（例: advance = 600.funits;）。")
        if word == "right" and _inside_named_block(
                source, line, column, r"\bmetrics\s*\("):
            return ("metricsに `right` の項目はありません。"
                    "項目は advance / lsb / rsb だけです"
                    "（右サイドベアリングは `rsb` です）。")
        # compiler165 handoff: xmin / xmax / ymin / ymax /
        # adv / hAdvance / vBearing / bearingX / bearingY /
        # offsetX / offsetY / kernX / kernY / glyphWidth /
        # glyphHeight / bboxX inside metrics were bare TH001.
        if word in ("xmin", "xmax", "ymin", "ymax", "adv",
                    "hAdvance", "vBearing", "bearingX",
                    "bearingY", "offsetX", "offsetY", "kernX",
                    "kernY", "glyphWidth", "glyphHeight",
                    "bboxX") and _inside_named_block(
                source, line, column, r"\bmetrics\s*\("):
            return (f"metricsに `{word}` の項目はありません。"
                    "項目は advance / lsb / rsb だけです"
                    "（輪郭の辺は glyph 内の "
                    "Contour[i].Extremes.* で拘束し、配置"
                    "オフセットは compose の @(...)、字間は "
                    "kerning の pair で調整します）。")
        # compiler166 handoff: topBearing / bottomBearing /
        # xMax / yMax / centerX / centerY / hOrigin /
        # bearings / leftAdvance / rightAdvance /
        # topAdvance / bottomAdvance / advanceVector /
        # kerningValue / kernAmount / sidebearings inside
        # metrics were bare TH001.
        if word in ("topBearing", "bottomBearing", "xMax",
                    "yMax", "centerX", "centerY", "hOrigin",
                    "bearings", "leftAdvance", "rightAdvance",
                    "topAdvance", "bottomAdvance",
                    "advanceVector", "kerningValue",
                    "kernAmount", "sidebearings") and \
                _inside_named_block(source, line, column,
                                    r"\bmetrics\s*\("):
            return (f"metricsに `{word}` の項目はありません。"
                    "項目は advance / lsb / rsb だけです"
                    "（輪郭の辺は glyph 内の "
                    "Contour[i].Extremes.* で拘束し、配置"
                    "オフセットは compose の @(...)、字間は "
                    "kerning の pair で調整します）。")
        # compiler167 handoff: bbox / bounds / boundingBox /
        # boundingbox / BBox / Bounds / extent / extents /
        # size / dimensions / rect / rectangle / frame /
        # inset / insets / padding / margin inside metrics
        # were bare TH001.
        if word in ("bbox", "bounds", "boundingBox",
                    "boundingbox", "BBox", "Bounds",
                    "extent", "extents", "size",
                    "dimensions", "rect", "rectangle",
                    "frame", "inset", "insets", "padding",
                    "margin") and _inside_named_block(
                source, line, column, r"\bmetrics\s*\("):
            return (f"metricsに `{word}` の項目はありません。"
                    "項目は advance / lsb / rsb だけです"
                    "（輪郭の辺は glyph 内の "
                    "Contour[i].Extremes.* で拘束します）。")
        # compiler168 handoff: advanceAmount / lsbAmount /
        # rsbAmount / widthAmount / heightAmount /
        # bearingValue / kernValue / pairValue /
        # offsetValue / originValue / extentValue /
        # boundValue / sizeValue / rectValue / frameValue /
        # insetValue inside metrics were bare TH001.
        if word in ("advanceAmount", "lsbAmount",
                    "rsbAmount", "widthAmount",
                    "heightAmount", "bearingValue",
                    "kernValue", "pairValue", "offsetValue",
                    "originValue", "extentValue",
                    "boundValue", "sizeValue", "rectValue",
                    "frameValue", "insetValue") and \
                _inside_named_block(source, line, column,
                                    r"\bmetrics\s*\("):
            return (f"metricsに `{word}` の項目はありません。"
                    "項目は advance / lsb / rsb だけです"
                    "（値は 600.funits のように直接書いて"
                    "ください）。")
        # compiler169 handoff: pairAmount / offsetAmount /
        # originAmount / extentAmount / boundAmount /
        # sizeAmount / rectAmount / frameAmount /
        # insetAmount / advanceSize / lsbSize / rsbSize /
        # widthSize / heightSize / kernSize / pairSize
        # inside metrics were bare TH001.
        if word in ("pairAmount", "offsetAmount",
                    "originAmount", "extentAmount",
                    "boundAmount", "sizeAmount",
                    "rectAmount", "frameAmount",
                    "insetAmount", "advanceSize", "lsbSize",
                    "rsbSize", "widthSize", "heightSize",
                    "kernSize", "pairSize") and \
                _inside_named_block(source, line, column,
                                    r"\bmetrics\s*\("):
            return (f"metricsに `{word}` の項目はありません。"
                    "項目は advance / lsb / rsb だけです"
                    "（値は 600.funits のように直接書いて"
                    "ください）。")
        # compiler170 handoff: advanceValue / lsbValue /
        # rsbValue / widthValue / heightValue /
        # spacingValue / trackingValue / advanceOffset /
        # lsbOffset / rsbOffset / widthOffset /
        # heightOffset / spacingAmount / trackingAmount /
        # hmtx / vmtx / hhea / maxp inside metrics were
        # bare TH001.
        if word in ("advanceValue", "lsbValue",
                    "rsbValue", "widthValue",
                    "heightValue", "spacingValue",
                    "trackingValue", "advanceOffset",
                    "lsbOffset", "rsbOffset",
                    "widthOffset", "heightOffset",
                    "spacingAmount", "trackingAmount",
                    "hmtx", "vmtx", "hhea", "maxp") and \
                _inside_named_block(source, line, column,
                                    r"\bmetrics\s*\("):
            return (f"metricsに `{word}` の項目はありません。"
                    "項目は advance / lsb / rsb だけです"
                    "（値は 600.funits のように直接書いて"
                    "ください）。")
        # compiler171 handoff: widthX / heightY / centreX /
        # centreY / deltaX / deltaY inside metrics were
        # bare TH001.
        if word in ("widthX", "heightY", "centreX",
                    "centreY", "deltaX", "deltaY") and \
                _inside_named_block(source, line, column,
                                    r"\bmetrics\s*\("):
            return (f"metricsに `{word}` の項目はありません。"
                    "項目は advance / lsb / rsb だけです"
                    "（値は 600.funits のように直接書いて"
                    "ください）。")
        # compiler172 handoff: xOrigin / yOrigin /
        # verticalOrigin / vadvance / vorg / advanceZ /
        # centreZ / centerZ / deltaZ / offsetZ inside
        # metrics were bare TH001.
        if word in ("xOrigin", "yOrigin",
                    "verticalOrigin", "vadvance", "vorg",
                    "advanceZ", "centreZ", "centerZ",
                    "deltaZ", "offsetZ") and \
                _inside_named_block(source, line, column,
                                    r"\bmetrics\s*\("):
            return (f"metricsに `{word}` の項目はありません。"
                    "項目は advance / lsb / rsb だけです"
                    "（値は 600.funits のように直接書いて"
                    "ください）。")
        if word == "kerning" and \
                _inside_named_block(source, line, column,
                                    r"\bglyph\s*\("):
            return ("kerning は glyph ブロック内ではなく"
                    "トップレベルに書きます"
                    "（kerning { pair(\"W\", \"A\") => "
                    "-40.funits; }）。")
        if re.match(r"0[bB][01]", at):
            return ("2進リテラル `0b...` はありません。10進か"
                    "16進（例: 0x2A）で書いてください。")
        if at.startswith("[") and before.rstrip().endswith("="):
            return ("配列リテラルはありません。tape の要素へ "
                    "prep で1つずつ代入してください"
                    "（例: t[0] = 1; t[1] = 2;）。")
        if at.startswith(";") and re.search(
                r"\b(?:var|val)\s+[A-Za-z_]\w*\s*:\s*[A-Za-z_]\w*\s*$",
                before):
            return ("変数宣言には初期値が要ります"
                    "（例: var x: int = 0;）。")
        m = re.search(r"\bfn\s+([A-Za-z_]\w*)\s*\(([^)]*)\)\s*$",
                      before + at[:1])
        if m and m.group(2).strip() and ":" not in m.group(2):
            return ("仮引数には型注釈が要ります"
                    f"（例: fn {m.group(1)}(a: int) -> int "
                    "{ ... }）。")
        # when (ppem) arms: else/default, a single value, and
        # inequality bands are all natural first guesses.  The
        # arm line itself need not contain "when", so look at
        # whether an enclosing when block is still open above.
        stripped = text.strip()
        in_when = "when" in text
        _above_lines = None
        if not in_when and source and line and line > 1 \
                and "when" in source:
            # compiler144: the original scanned every line
            # above with a regex (the dominant TH001 cost on a
            # large source, ~5-8ms).  The last line above that
            # matches \bwhen\s*\( is the line holding the last
            # such match, so search backwards for the word
            # instead; the whitespace may not cross a newline,
            # because the original matched per line.  Brace
            # counts from that line's start over the lines
            # above are the original tail counts.  The split
            # lines are kept for the missing-semicolon check
            # below, which used to split the source again.
            _above_lines = source.splitlines()
            above_text = "\n".join(_above_lines[:line - 1])
            pos = above_text.rfind("when")
            while pos >= 0:
                m = _WHEN_HEAD_RE.match(above_text, pos)
                if m and "\n" not in above_text[pos:m.end()]:
                    line_start = above_text.rfind(
                        "\n", 0, pos) + 1
                    in_when = above_text.count("{", line_start) \
                        > above_text.count("}", line_start)
                    break
                pos = above_text.rfind("when", 0, pos)
        if in_when and re.match(r"(?:else|default)\b", stripped):
            return ("when (ppem) に else / default アームは"
                    "ありません。帯の外では変位は付きません。"
                    "残りにも付けるなら帯を明示してください"
                    "（例: in 21..56 => ...;）。")
        if in_when and re.match(r"in\s+\d+\s*=>", stripped):
            return ("when (ppem) の帯は範囲で書きます。1サイズ"
                    "だけなら `in 12..12 => ...;` の形です。")
        if in_when and re.match(r"in\s*(?:<=|>=|<|>)", stripped):
            return ("when (ppem) の帯に不等号は使えません。"
                    "下限・上限を明示してください"
                    "（例: in 9..12 => ...;。9未満まで含めると"
                    " TH206 警告が出ます）。")
        # Habits from other languages, batch 2 (compiler133
        # real-use): each was a bare generic TH001 at a position
        # that does not name the actual problem.
        # elif is reported at the "{" after its condition (it
        # parses as a call until then), so look behind the column.
        if word == "elif" or re.search(r"\belif\b", before):
            return ("`elif` はありません。`else if (...) { ... }` "
                    "と書いてください。")
        if at.startswith("#"):
            return ("`#` コメントはありません。行コメントは "
                    "`//`、ブロックコメントは `/* ... */` です。")
        if at.startswith("??"):
            return ("`??` はありません。null に当たる値は無く、"
                    "変数は必ず初期値を持ちます。番兵の判定は "
                    "if / else で書いてください。")
        if at.startswith("?."):
            return ("`?.` はありません。null に当たる値は無く、"
                    "メンバーは直接書いてください。")
        if at.startswith("?"):
            return ("三項演算子 `? :` はありません。if/else で"
                    "分岐して代入してください。")
        if re.match(r"\.\.\d", at) and \
                before.rstrip()[-1:].isdigit() and \
                "when" not in text:
            return ("範囲式は when (ppem) の帯 "
                    "（in 9..12 => ...;）だけです。数列が"
                    "要るなら for ループか tape で持って"
                    "ください。")
        if at.startswith("**") or (at.startswith("*") and
                                   before.rstrip().endswith("*")):
            return ("累乗演算子 `**` はありません。乗算を繰り返す"
                    "か、ループで累乗してください。")
        if re.match(r"\d[\d_]*_", at):
            return ("数値リテラルに `_` 区切りは使えません。"
                    "区切りなしで書いてください（例: 1000）。")
        if word == "fn" and "fpgm" not in before:
            return ("関数定義は fpgm ブロックの中だけです"
                    "（トップレベルや prep 内には書けません）。"
                    "fpgm { fn 名前(...) -> 型 { ... } } の形に"
                    "移してください。")
        if word in ("int", "px", "funits", "bool") and \
                at[len(word):].lstrip().startswith("("):
            return (f"`{word}(...)` 形式の変換はありません。"
                    f"`cast<{word}>(...)` と書いてください。")
        if re.search(r"\bglyph\s*\($", before.rstrip()) and word:
            return ("グリフ名は文字列で書きます"
                    f"（例: glyph(\"{word}\")）。")
        if re.search(r"\bglyph\s*$", before) and \
                at.startswith('"'):
            return ("グリフ宣言は glyph(\"名前\") { ... } の形"
                    "です（名前を括弧で囲んでください）。")
        if at.startswith(":") and re.search(
                r"\b(?:advance|lsb|rsb)\s*$", before):
            return ("metrics のプロパティは `advance = "
                    "1400.funits;` のように `=` で代入します"
                    "（`:` ではありません）。")
        if at.startswith("=") and not at.startswith("==") and \
                "pair(" in before:
            return ("kerning ペアは pair(\"H\", \"H\") => "
                    "-40.funits; の形です（`=` ではなく `=>`）。")
        # x == "+": the diagnostic column sits inside the string.
        m = re.match(r'(.)"', at)
        if m and before.endswith('"') and ("==" in before
                                           or "!=" in before):
            return ("文字列型・文字型はありません。1文字を"
                    "コードとして扱うなら数値で書いてください"
                    f"（\"{m.group(1)}\" は {ord(m.group(1))}）。")
        if at.startswith('"') and not re.search(
                r'\b(?:glyph|metrics|compose|pair)\s*\([^)]*$',
                before):
            # compiler178 F2: string literals are name-only
            # (spec 2.6.2, no string type is added), so every
            # non-name position -- return, argument, operand,
            # bare statement -- gets the same guidance, not
            # only assignment/comparison.  A string inside an
            # unclosed glyph/metrics/compose/pair name list is
            # a name position and keeps its own diagnostics.
            # A one-character string compared/assigned as a code
            # (Brainfuck '+' etc., compiler134): the next step is
            # its numeric code, not a name position.
            m = re.match(r'"(.)"', at)
            if m:
                return ("文字列型・文字型はありません。1文字を"
                        "コードとして扱うなら数値で書いてください"
                        f"（\"{m.group(1)}\" は "
                        f"{ord(m.group(1))}）。文字列リテラルは "
                        "glyph(\"...\") 等の名前指定だけに"
                        "使えます。")
            return ("文字列型はありません。文字列リテラルは "
                    "glyph(\"...\") / metrics(\"...\") / "
                    "pair(\"...\", \"...\") 等の名前指定だけに"
                    "使えます。プログラム等の列は tape の要素へ"
                    "数値コードで1つずつ代入してください。")
        if at.startswith(";") and before.rstrip().endswith("}"):
            return ("ブロックの閉じ括弧 `}` の後にセミコロンは"
                    "付けません（文の末尾だけに付けます）。")
        # Only a comma directly before a closer/semicolon is a
        # trailing comma; grid[y, x] and x, y = ... also stop
        # at a comma and used to get this hint (compiler135).
        if (at.startswith(",") and re.match(r",\s*[)\]};]", at)
                and before.rstrip()[-1:] not in ("(", ",", "[")) \
                or (at[:1] in ")]" and
                    before.rstrip().endswith(",")):
            return ("末尾カンマは書けません。最後の要素の後の "
                    "`,` を取り除いてください。")
        if word == "in" and re.search(r"\bfor\b", before):
            return ("for-in / 範囲ループはありません。C形式の "
                    "for (var i: int = 0; i < 3; i += 1) { ... } "
                    "と書いてください。")
        if re.search(r"\b(?:if|while)\s+$", before):
            return ("if / while の条件は括弧で囲みます"
                    "（例: if (x > 0) { ... }）。")
        # Misplaced unsafe: glyph("R") unsafe(...) / bare
        # unsafe(...) statement inside the glyph body.
        if word == "unsafe":
            return ("unsafe(...) はグリフ宣言の前 "
                    "(unsafe(RawPoints) glyph(\"...\") { ... }) か、"
                    "ブロックを囲む形 (unsafe(RawPoints) { ... }) "
                    "で書きます。glyph(\"...\") の後や、囲まずに"
                    "文の前に置く形はありません。")
        # C/Python habits with no such syntax here.
        if word in ("and", "or", "not"):
            op = {"and": "&&", "or": "||", "not": "!"}[word]
            return (f"論理演算子に `{word}` はありません。"
                    f"`{op}` を使ってください。")
        if word == "tokens" and re.search(r"\btokens\.", text):
            return ("トークン参照は大文字始まりの `Tokens.<名前>` "
                    "です（宣言側の `tokens { ... }` は小文字）。")
        # x++ is reported at the following ';' (x + +;), so the
        # operator itself is what the line shows (compiler132).
        bare = re.sub(r"//.*$|\"([^\"\\]|\\.)*\"", " ", text)
        if "++" in bare:
            return ("`++` はありません。`x += 1;` と書いて"
                    "ください。")
        if "--" in bare:
            return ("`--` はありません。`x -= 1;` と書いて"
                    "ください。")
        # when (ppem) band shape: in 9..12 => ...
        if "when" in text and re.search(
                r"\bin\s+\d+\s*-\s*\d+|\bin\s+\d+\.\.\d+\s*:|"
                r"\{\s*\d+\.\.\d+\s*=>", text):
            return ("when (ppem) の帯は `in 9..12 => ...;` の形"
                    "です（範囲は `..`、区切りは `=>`、"
                    "`in` は省略できません）。")
        # tape initializer list / top-level const.
        if re.search(r"\btape\s*<[^>]*>\s+[A-Za-z_]\w*\s*=", text):
            return ("tape に初期値リストは書けません。宣言だけ"
                    "書いて、初期値は prep で要素ごとに代入して"
                    "ください（例: prep { t[0] = 1; }）。")
        if word == "const" and text.strip().startswith("const"):
            return ("トップレベルに const 宣言はありません。"
                    "定数は tokens { const 名前 = 値; } か、"
                    "prep 内の val で宣言してください。")
        # compiler169 handoff: backtick names (glyph(`H`) /
        # metrics(`H`) / compose(`A`) / pair(`H`, ...) /
        # var `x`) were bare TH001 at the backtick.
        if at.startswith("`"):
            return ("バッククォートの名前・文字列はあり"
                    "ません。グリフ名は二重引用符で書き"
                    "（例: glyph(\"H\")）、変数名は素の"
                    "識別子で書いてください。")
        # glyph('H'): single quotes are not string syntax here.
        # But '+' in an expression is a character code the user
        # wants as a number, where "use double quotes" misleads
        # (compiler134 Brainfuck interpreter).
        at = text[column - 1:] if column else ""
        if at.startswith("'"):
            m = re.match(r"'(.)'", at)
            if m and not re.search(r"\b(?:glyph|metrics|pair)\s*\($",
                                   before.rstrip()):
                return ("文字リテラルはありません。1文字をコード"
                        "として扱うなら数値で書いてください"
                        f"（'{m.group(1)}' は "
                        f"{ord(m.group(1))}）。グリフ名は二重引用符"
                        "です（例: glyph(\"H\")）。")
            return ("文字列は単一引用符ではなく二重引用符で"
                    "書きます（例: glyph(\"H\")）。")
        # if (x = 1): assignment where a comparison was meant.
        m = re.search(r"\b(?:if|while)\s*\(([^)]*)\)", text)
        if m and re.search(r"(?<![=!<>+\-*/%&|^])=(?!=)", m.group(1)):
            return ("条件式の中の単独の `=` は代入で、比較では"
                    "ありません。等値比較は `==` です。")
        # A missing semicolon is reported at the next statement,
        # which reads as if that (correct) line were wrong.  Only
        # suggest it when the previous non-empty line ends like a
        # complete statement without its semicolon and the error
        # sits at this line's first token (compiler131 real-use).
        if source and line and line > 1 and column and \
                column == len(text) - len(text.lstrip()) + 1:
            # compiler144: the first-token test above used to
            # run after splitting the whole source; it is pure,
            # so run it first and reuse the when scan's split.
            lines = _above_lines if _above_lines is not None \
                else source.splitlines()
            if line <= len(lines):
                prev = next((ln.strip() for ln in
                             reversed(lines[:line - 1]) if ln.strip()),
                            "")
                # compiler136: the same shape after a plain
                # declaration/assignment line (var a: int = 12
                # with no semicolon) was bare, because only a
                # prev line ending in ")" was recognised.
                if (prev.endswith(")") or
                        re.search(r"(?:=|\+=|-=|\*=|/=|%=)"
                                  r"[^;]*[\w\]]$", prev)) and \
                        not prev.endswith(("{", ";")) and \
                        not re.match(r"(?:if|while|for|fn|glyph|prep|"
                                     r"fpgm|tokens|compute|when|else)\b",
                                     prev):
                    return ("直前行の末尾にセミコロン `;` が"
                            "欠けている可能性があります"
                            "（不足は次の文の先頭で報告されます）。")
    if code == "TH027":
        # Prefix ++x and tape method calls (compiler136
        # real-use: advancing a Minsky counter) were reported
        # as side-effect-free expression statements, whose
        # generic hint says to delete the statement.
        bare = re.sub(r"//.*$|\"([^\"\\]|\\.)*\"", " ", text)
        if "<-" in bare:
            return ("`<-` 代入はありません。代入は `x = 2;`、"
                    "複合代入は `x += 1;` 等と書いてください"
                    "（この行は比較式として読まれています）。")
        if "++" in bare:
            return ("`++` はありません（前置・後置とも）。"
                    "`x += 1;` と書いてください。")
        if "--" in bare:
            return ("`--` はありません（前置・後置とも）。"
                    "`x -= 1;` と書いてください。")
        m = re.search(r"\.(AlignToGrid|ShiftX|ShiftY|Shift|"
                      r"ConstrainTo|Touch)\s*;", text)
        if m:
            return (f"`{m.group(1)}` はメソッドです。削除"
                    "ではなく呼び出し形にしてください"
                    f"（例: ...{m.group(1)}(...);。"
                    "AlignToGrid / Touch は引数なし、"
                    "ShiftX 等は変位量、ConstrainTo は "
                    "Tokens.<名前> を渡します）。")
        m = re.search(r"\b([A-Za-z_]\w*)\."
                      r"(push|append|pop|insert|remove|clear|fill"
                      r"|add|discard)"
                      r"\s*\(", text)
        if m:
            return (f"tape に `{m.group(2)}()` はありません。"
                    "tape は固定長で、要素へ添字で代入します"
                    f"（例: {m.group(1)}[0] = 1;。一括で埋める"
                    "なら for ループで要素ごとに代入して"
                    "ください）。")
        # compiler164 handoff: Baseline.Width() /
        # .Height() were bare TH027.
        m = re.search(r"\.(Width|Height)\s*\(", text)
        if m:
            return (f"`{m.group(1)}()` はメソッドでは"
                    "ありません。寸法の固定は "
                    f".{m.group(1)}.ConstrainTo"
                    "(Tokens.<名前>) と書いてください。")
        m = re.search(r"\.(increment|decrement)\s*\(", text)
        if m:
            delta = "+= 1" if m.group(1) == "increment" else "-= 1"
            return (f"`{m.group(1)}()` はありません。"
                    f"`x {delta};` と書いてください。")
    if code == "TH065":
        # t.length(): length is a property, and the generic
        # hint ("rename the variable to a function") sends
        # the user the wrong way (compiler139 Hanoi stack).
        m = re.search(r"\b([A-Za-z_]\w*)\.(length|size|count)"
                      r"\s*\(", text)
        if m:
            return (f"tape の長さは `{m.group(1)}.length` "
                    "で読めます（括弧は付きません）。")
    if code == "TH008":
        # Width = Tokens.stem (compiler138, beta stem): the
        # generic hint talks about tape.length, not the
        # ConstrainTo form the user was reaching for.
        m = re.search(r"\.(Width|Height)\s*=(?!=)", text)
        if m:
            return (f"`.{m.group(1)}` へは代入できません。"
                    f"寸法の固定は .{m.group(1)}.ConstrainTo"
                    "(Tokens.<名前>) です。")
        # compiler164 handoff: ppem = 1 inside a glyph was
        # bare TH008.
        if _word_at(text, column) == "ppem" and \
                _inside_named_block(source, line, column,
                                    r"\bglyph\s*\("):
            return ("`ppem` へは代入できません。ppemの項目は"
                    "なく、寸法は tokens { val 名前 = "
                    "80.funits; } で持ってください。")
    if code == "TH019":
        # Hanoi-style recursion: the generic "use a loop"
        # hint does not say where the call frames go
        # (compiler139 explicit-stack Hanoi).
        return ("再帰呼び出しは禁止です。呼び出しフレームは "
                "tape の要素へ平坦化して明示スタックにし、"
                "while ループで回してください（例: "
                "tape<int, 160> stack; に n・from・to・aux・"
                "stage を5要素1フレームで積み、stage で"
                "再開位置を表します）。")
    if code == "TH015":
        return ("return は fn ブロック内だけです。prep の"
                "結果は tape の要素へ書いて compute から読み、"
                "グリフ側の結果は変位など観測できる形に"
                "変えてください。")
    if code == "TH018":
        m = re.search(r"\bfn\s+([A-Za-z_]\w*)\s*\(", text)
        if m:
            return (f"関数 `{m.group(1)}` のオーバーロードは"
                    "ありません（引数の個数・型が違っても同名は"
                    "重複です）。どちらかを改名してください。")
    if code == "TH108":
        # Prefer the Contour[...] at the diagnostic column:
        # a one-line glyph with a valid Contour[0] before the
        # offending Contour[1] used to be told Contour[0] was
        # out of range (compiler141 bracket hinting).
        at = text[column - 1:] if column else text
        m = re.search(r"\bContour\[\s*(-\d+)\s*\]", at) or \
            re.search(r"\bContour\[\s*(-\d+)\s*\]", text)
        if m:
            return (f"Contour の負の添字 `{m.group(1)}` は"
                    "ありません（末尾からの指定はできません）。"
                    "0始まりの輪郭番号を明示してください"
                    "（最後の輪郭は輪郭数-1です）。")
        m = re.search(r"\bContour\[\s*(\d+)\s*\]", at) or \
            re.search(r"\bContour\[\s*(\d+)\s*\]", text)
        if m:
            glyph_name = _glyph_at_position(source, line, column)
            where = f"グリフ `{glyph_name}` の" if glyph_name \
                else "そのグリフの"
            return (f"Contour[{m.group(1)}] は{where}輪郭数の"
                    "範囲外です。輪郭番号は0始まりで、"
                    "輪郭数未満の定数を明示してください。")
    if code == "TH040":
        # glyph("4") + glyph("four") in Modify (compiler136):
        # both names resolve to U+0034, which the generic hint
        # never states.
        m = re.search(r'glyph\(\s*"([^"]*)"\s*\)', text)
        # compiler137: the same twin shape beyond digits --
        # glyph("ß") + glyph("germandbls"), glyph("æ") +
        # glyph("ae"), glyph("§") + glyph("section") in
        # Modify were bare TH040.  Common post names only;
        # anything else stays generic rather than guessing.
        digits = {"zero": "0", "one": "1", "two": "2",
                  "three": "3", "four": "4", "five": "5",
                  "six": "6", "seven": "7", "eight": "8",
                  "nine": "9",
                  "germandbls": "ß", "ae": "æ", "AE": "Æ",
                  "oe": "œ", "OE": "Œ", "oslash": "ø",
                  "Oslash": "Ø", "aring": "å", "Aring": "Å",
                  "ccedilla": "ç", "Ccedilla": "Ç",
                  "ntilde": "ñ", "Ntilde": "Ñ",
                  "eacute": "é", "Eacute": "É",
                  "egrave": "è", "agrave": "à",
                  "uuml": "ü", "Uuml": "Ü", "ouml": "ö",
                  "Ouml": "Ö", "auml": "ä", "Auml": "Ä",
                  "section": "§", "paragraph": "¶",
                  "dagger": "†", "daggerdbl": "‡",
                  "copyright": "©", "registered": "®",
                  "yen": "¥", "Euro": "€", "sterling": "£",
                  "cent": "¢", "degree": "°",
                  "plusminus": "±", "multiply": "×",
                  "divide": "÷", "exclam": "!", "question": "?",
                  "dollar": "$", "numbersign": "#",
                  "percent": "%", "ampersand": "&",
                  "at": "@", "asterisk": "*", "plus": "+",
                  "space": " "}
        if m and source:
            name = m.group(1)
            char = digits.get(name, name if len(name) == 1
                              else None)
            others = [g for g in _declared_glyphs(source)
                      if g != name]
            twin = next((g for g in others
                         if digits.get(g, g if len(g) == 1
                                       else None) == char
                         and char is not None), None)
            if twin:
                return (f"`{name}` と `{twin}` は同じ"
                        f"コードポイント U+{ord(char):04X} "
                        "（文字そのものと post 名）です。"
                        "どちらか一方の宣言だけ残してください。")
    if code == "TH011":
        # compute/for/inner-block locals collide with prep
        # globals too (compiler135 real-use: prep var black,
        # then compute var black).  Name the variable and the
        # scopes involved instead of a generic scope list.
        m = re.search(r"\b(?:var|val)\s+([A-Za-z_]\w*)", text)
        if m:
            return (f"`{m.group(1)}` は既に宣言されています。"
                    "シャドーイングは全面禁止で、compute 内・"
                    "for の初期化・内側ブロックの宣言も prep の"
                    "グローバル等と同名にはできません。"
                    "どちらかを改名してください"
                    f"（例: {m.group(1)}s）。")
        # Shadowing is banned across every visible scope, including
        # a parameter vs a prep global of the same name -- the
        # natural fn f(n) + prep var n shape.  The diagnostic
        # points at the fn name, so say what actually collides.
        m = re.search(r"\bfn\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(([^)]*)\)",
                      text)
        if m:
            params = [p.split(":")[0].strip()
                      for p in m.group(2).split(",") if p.strip()]
            named = ("仮引数 " + "・".join(f"`{p}`" for p in params)
                     if params else "仮引数")
            return (f"シャドーイングは全面禁止です。関数 `{m.group(1)}`"
                    f" の{named}も、prep のグローバル変数・tape・"
                    "関数名・保護識別子と同名にはできません。"
                    "衝突しているどちらかを改名してください。")
        return ("シャドーイングは全面禁止です。prep のグローバル・"
                "関数名・仮引数・保護識別子を含む外側スコープと"
                "同名の宣言はできないため、どちらかを改名して"
                "ください。")
    if code == "TH010":
        # Python spellings and the undeclared C-style loop
        # variable (compiler133 real-use): all read as a plain
        # "undeclared variable" with no next step.
        word = _word_at(text, column)
        if word in ("True", "False"):
            return (f"真偽値は小文字の `{word.lower()}` です"
                    f"（`{word}` という変数はありません）。")
        # compiler159 handoff: the OS/2 / hhea height names
        # typoAscender / hheaAscender / sTypoAscender /
        # usWinAscent / xLine were bare TH010 with neither
        # this guidance nor a suggestion (the capitalised
        # TypoAscender / HheaAscender / XLine spellings are
        # TH004 and already guide above).
        # compiler160 handoff: the descender / line-gap
        # spellings (sTypoDescender / usWinDescent /
        # typoDescender / hheaDescender / descenderDepth /
        # typoLineGap / winAscent / winDescent /
        # overshootLine / underscorePosition) were likewise
        # bare TH010, asymmetric with the ascender side above.
        # compiler169 handoff: x-height / base-line /
        # mean-line were bare TH010 (the word at the column
        # is only the segment before the hyphen).
        _hyph169 = re.match(
            r"(x-height|base-line|mean-line)\s*\.",
            text[column - 1:]) if column else None
        if _hyph169:
            return (f"`{_hyph169.group(1)}` セレクタはあり"
                    "ません。名前のある水平線は Baseline と "
                    "CapHeight だけです。その高さは "
                    "Contour[i].Extremes.Top / .Bottom で"
                    "拘束してください。")
        if word in ("xHeight", "ascender", "descender",
                    "overshoot", "typoAscender",
                    "hheaAscender", "sTypoAscender",
                    "usWinAscent", "xLine",
                    "sTypoDescender", "usWinDescent",
                    "typoDescender", "hheaDescender",
                    "descenderDepth", "typoLineGap",
                    "winAscent", "winDescent",
                    "overshootLine", "underscorePosition",
                    # compiler161 handoff: descenderHeight /
                    # meanLine / medianLine / descenderLine /
                    # capLine / figureHeight / liningHeight /
                    # oldstyleHeight / blueZone /
                    # alignmentZone were likewise bare TH010.
                    "descenderHeight", "meanLine",
                    "medianLine", "descenderLine", "capLine",
                    "figureHeight", "liningHeight",
                    "oldstyleHeight", "blueZone",
                    "alignmentZone", "capTop",
                    # compiler163 handoff: overshootTop /
                    # cap / xTop were bare TH010.
                    "overshootTop", "cap", "xTop",
                    # compiler164 handoff: overshootBottom /
                    # mathAxis / underlinePosition /
                    # strikeoutPosition / capHt / xHt /
                    # baseHt were bare TH010.
                    "overshootBottom", "mathAxis",
                    "underlinePosition",
                    "strikeoutPosition", "capHt", "xHt",
                    "baseHt",
                    # compiler165 handoff: median / waistLine
                    # / shoulderHeight / crossbar / strikeout
                    # / axis / centerLine / midLine / smallCap
                    # / petiteCap / shoulderLine / armLine /
                    # barLine / underlineHeight /
                    # strikeoutHeight / centerHeight /
                    # smallCapLine / petiteCapLine were bare
                    # TH010.
                    "median", "waistLine", "shoulderHeight",
                    "crossbar", "strikeout", "axis",
                    "centerLine", "midLine", "smallCap",
                    "petiteCap", "shoulderLine", "armLine",
                    "barLine", "underlineHeight",
                    "strikeoutHeight", "centerHeight",
                    "smallCapLine", "petiteCapLine",
                    # compiler166 handoff: cap_height_line /
                    # shoulder / waist / crossBar /
                    # middleLine / touchLine / capLineTop /
                    # figureLine / liningFigure /
                    # oldStyleLine / superiorLine /
                    # inferiorLine / numeratorLine /
                    # denominatorLine / ideographicBaseline /
                    # mathematicalBaseline were bare TH010.
                    "cap_height_line", "shoulder", "waist",
                    "crossBar", "middleLine", "touchLine",
                    "capLineTop", "figureLine",
                    "liningFigure", "oldStyleLine",
                    "superiorLine", "inferiorLine",
                    "numeratorLine", "denominatorLine",
                    "ideographicBaseline",
                    "mathematicalBaseline",
                    # compiler167 handoff: xheightLine /
                    # centreLine / opticalLine / underShoot /
                    # undershootLine / x_height_line /
                    # descender_line / stem_height /
                    # blue_height / full_height /
                    # figure_height / lining_height /
                    # smallcap_height / optical_height /
                    # center_height / centre_height were
                    # bare TH010.
                    "xheightLine", "centreLine",
                    "opticalLine", "underShoot",
                    "undershootLine", "x_height_line",
                    "descender_line", "stem_height",
                    "blue_height", "full_height",
                    "figure_height", "lining_height",
                    "smallcap_height", "optical_height",
                    "center_height", "centre_height",
                    # compiler168 handoff: descenderBottom /
                    # ascenderTop / centreline /
                    # opticalCenter / opticalCentre /
                    # visualCenter / visualCentre /
                    # capCenter / xCenter / xLineTop /
                    # figureTop / liningTop / oldStyleTop /
                    # superiorTop / inferiorBottom /
                    # numeratorTop were bare TH010.
                    "descenderBottom", "ascenderTop",
                    "centreline", "opticalCenter",
                    "opticalCentre", "visualCenter",
                    "visualCentre", "capCenter", "xCenter",
                    "xLineTop", "figureTop", "liningTop",
                    "oldStyleTop", "superiorTop",
                    "inferiorBottom", "numeratorTop",
                    # compiler169 handoff: undershootBottom
                    # / flatTop / roundTop / pointTop /
                    # meanLineTop / midline / sittingLine /
                    # hangingLine / flatLine / roundLine /
                    # pointedTop / apexTop / vertexTop /
                    # bodyLine / emLine / enLine /
                    # liningFigureHeight / x_line /
                    # mean_height_line were bare TH010.
                    "undershootBottom", "flatTop",
                    "roundTop", "pointTop", "meanLineTop",
                    "midline", "sittingLine", "hangingLine",
                    "flatLine", "roundLine", "pointedTop",
                    "apexTop", "vertexTop", "bodyLine",
                    "emLine", "enLine",
                    "liningFigureHeight", "x_line",
                    "mean_height_line",
                    # compiler170 handoff: xBottom /
                    # meanTop / capBottom / baseTop /
                    # figureBottom / smallCapTop /
                    # textTop / textBottom / bodyTop /
                    # bodyBottom / emTop / emBottom /
                    # enTop / enBottom / baseBottom /
                    # meanBottom / flatBottom /
                    # roundBottom / digitTop /
                    # digitBottom / numeralTop /
                    # numeralBottom / barTop / barBottom
                    # were bare TH010.
                    "xBottom", "meanTop", "capBottom",
                    "baseTop", "figureBottom",
                    "smallCapTop", "textTop",
                    "textBottom", "bodyTop",
                    "bodyBottom", "emTop", "emBottom",
                    "enTop", "enBottom", "baseBottom",
                    "meanBottom", "flatBottom",
                    "roundBottom", "digitTop",
                    "digitBottom", "numeralTop",
                    "numeralBottom", "barTop",
                    "barBottom",
                    # compiler171 handoff: capTopLine /
                    # topLine / bottomLine / upperLine /
                    # lowerLine / descLine / capHtLine /
                    # xHtLine / meanHt / ascHt / descHt /
                    # figureHt / smallHt / textHt / bodyHt /
                    # emHt / enHt / digitHt / barHt /
                    # vertexLine / shoulderTop / waistTop /
                    # crossbarTop / crossbarLine /
                    # strikeLine / underlineLine /
                    # overlineLine / hangingTop /
                    # sittingTop / opticalTop /
                    # opticalBottom / visualTop /
                    # visualBottom / centerTop / centreTop /
                    # centerBottom / centreBottom / midTop /
                    # midBottom / quarterLine / thirdLine /
                    # goldenLine / capLineBottom /
                    # xLineBottom / meanLineBottom /
                    # baseLineBottom / sxheight /
                    # typoAscenderHeight / hheaAscent /
                    # xheight_line / os2Ascender /
                    # hheaDescent were bare TH010.
                    "capTopLine", "topLine", "bottomLine",
                    "upperLine", "lowerLine", "descLine",
                    "capHtLine", "xHtLine", "meanHt",
                    "ascHt", "descHt", "figureHt",
                    "smallHt", "textHt", "bodyHt", "emHt",
                    "enHt", "digitHt", "barHt",
                    "vertexLine", "shoulderTop",
                    "waistTop", "crossbarTop",
                    "crossbarLine", "strikeLine",
                    "underlineLine", "overlineLine",
                    "hangingTop", "sittingTop",
                    "opticalTop", "opticalBottom",
                    "visualTop", "visualBottom",
                    "centerTop", "centreTop",
                    "centerBottom", "centreBottom",
                    "midTop", "midBottom", "quarterLine",
                    "thirdLine", "goldenLine",
                    "capLineBottom", "xLineBottom",
                    "meanLineBottom", "baseLineBottom",
                    "sxheight", "typoAscenderHeight",
                    "hheaAscent", "xheight_line",
                    "os2Ascender", "hheaDescent",
                    # compiler172 handoff: ascTop /
                    # descBottom / typoLine / winLine /
                    # hheaLine / os2Line / sCapLine /
                    # desc_height / capht / xht / meanht /
                    # ascht / descht / digitLine /
                    # smallLine / textLine were bare
                    # TH010, and ascLine /
                    # capheight_line / baseline_line /
                    # asc_height did-you-meaned only
                    # (stemLine keeps its compiler166
                    # did-you-mean pin).
                    "ascTop", "descBottom", "typoLine",
                    "winLine", "hheaLine", "os2Line",
                    "sCapLine", "desc_height", "capht",
                    "xht", "meanht", "ascht", "descht",
                    "digitLine", "smallLine", "textLine",
                    "ascLine", "capheight_line",
                    "baseline_line", "asc_height"):
            return (f"`{word}` セレクタはありません。名前の"
                    "ある水平線は Baseline と CapHeight だけ"
                    "です。その高さは Contour[i].Extremes.Top / "
                    ".Bottom で拘束してください。")
        # compiler162 handoff: blueValues / familyBlues /
        # otherBlues / stemSnapH / stemSnapV / hStem / vStem
        # were bare TH010 (capTop joins the height list above).
        if word in ("blueValues", "familyBlues", "otherBlues",
                    "stemSnapH", "stemSnapV", "hStem", "vStem",
                    # compiler163 handoff: stemSnap / snapH /
                    # snapV / dominantStem / verticalStem
                    # were bare TH010.
                    "stemSnap", "snapH", "snapV",
                    "dominantStem", "verticalStem",
                    # compiler164 handoff: blueValue /
                    # mainStem / snapWidth / gridSnap were
                    # bare TH010.
                    "blueValue", "mainStem", "snapWidth",
                    "gridSnap"):
            return ("ブルー値／ステムスナップの宣言はあり"
                    "ません。寸法は tokens { val 名前 = "
                    "80.funits; } で持ち、拘束は Baseline / "
                    "CapHeight / Contour[i].Extremes.* で"
                    "書いてください。")
        # compiler165 handoff: stemTop / stemBottom / blueTop
        # / blueBottom / snapZone / gridLine / zoneTop /
        # zoneBottom / blueLine / snapLine were bare TH010.
        if word in ("stemTop", "stemBottom", "blueTop",
                    "blueBottom", "snapZone", "gridLine",
                    "zoneTop", "zoneBottom", "blueLine",
                    "snapLine",
                    # compiler166 handoff: blueZoneTop /
                    # stemZone / snapTop / snapBottom /
                    # gridZone / zoneLine / snapValue /
                    # hintZone / stemTopLine /
                    # stemBottomLine / blueTopLine /
                    # blueBottomLine / snapZoneTop /
                    # snapZoneBottom / gridZoneTop /
                    # blueZoneHeight were bare TH010.
                    "blueZoneTop", "stemZone", "snapTop",
                    "snapBottom", "gridZone", "zoneLine",
                    "snapValue", "hintZone", "stemTopLine",
                    "stemBottomLine", "blueTopLine",
                    "blueBottomLine", "snapZoneTop",
                    "snapZoneBottom", "gridZoneTop",
                    "blueZoneHeight"):
            return (f"`{word}` セレクタはありません。"
                    "ブルー値／ステムスナップの宣言はなく、"
                    "名前のある水平線は Baseline と CapHeight "
                    "だけです。寸法は tokens { val 名前 = "
                    "80.funits; } で持ち、拘束は Baseline / "
                    "CapHeight / Contour[i].Extremes.* で"
                    "書いてください。")
        # compiler154 handoff: the snake_case height spellings
        # got no hint at all (cap_height did-you-meaned to
        # CapHeight, x_height did not), and width /
        # advanceWidth / leftSideBearing assigned inside a
        # glyph were bare TH010 although advance/lsb/rsb
        # there already guide to the metrics block.
        if word in ("x_height", "ascender_height",
                    "descender_height", "mean_height"):
            return (f"`{word}` セレクタはありません。名前の"
                    "ある水平線は Baseline と CapHeight だけ"
                    "です。その高さは Contour[i].Extremes.Top / "
                    ".Bottom で拘束してください。")
        # compiler157 handoff: the CamelCase / CAPS / snake
        # spellings pinned by compiler156 system B
        # (AdvanceWidth, advance_width, LSB, WIDTH, Advance,
        # RSB, LeftSideBearing, Advance_Width, bearing) were
        # likewise bare TH010 inside a glyph.
        # compiler158 handoff: advance_height /
        # verticalAdvance / SideBearing / LSBearing assigned
        # inside a glyph were likewise bare TH010.
        if word in ("width", "advanceWidth", "leftSideBearing",
                    "rightSideBearing", "AdvanceWidth",
                    "advance_width", "LSB", "WIDTH", "Advance",
                    "RSB", "LeftSideBearing", "RightSideBearing",
                    "Advance_Width", "bearing",
                    "advance_height", "verticalAdvance",
                    "SideBearing", "LSBearing") and \
                _inside_named_block(source, line, column,
                                    r"\bglyph\s*\("):
            return (f"`{word}` は glyph ブロック内では宣言"
                    "できません。送り幅・サイドベアリングは "
                    "metrics(\"名前\") { advance = 600.funits; "
                    "lsb = 40.funits; } のように別ブロックで"
                    "宣言してください。")
        # unicode / codepoint assignment inside a glyph
        # (compiler158 handoff): bare TH010, although the
        # mapping comes from the glyph name itself.
        if word in ("unicode", "codepoint", "codePoint") and \
                _inside_named_block(source, line, column,
                                    r"\bglyph\s*\("):
            return (f"`{word}` への代入でコードポイントは"
                    "指定できません。割当は glyph の名前"
                    "（文字そのものか post 名）で決まります"
                    "（例: glyph(\"A\") / glyph(\"seven\")）。")
        # cmap / encoding assignment inside a glyph
        # (compiler159 handoff): bare TH010, same family as
        # unicode / codepoint above.
        if word in ("cmap", "encoding") and \
                _inside_named_block(source, line, column,
                                    r"\bglyph\s*\("):
            return (f"`{word}` という変数は宣言されていませ"
                    "ん。文字コードの割当はグリフ名（文字／"
                    "post名）で決まり、cmap／encodingの項目"
                    "はありません。")
        # More glyph-internal field guesses (compiler160
        # handoff): glyphId / gid / xMin / bbox /
        # unicodeValue / charCode / postName / component /
        # points / outline assigned inside a glyph were bare
        # TH010, same family as cmap / encoding above.
        if word in ("glyphId", "gid") and \
                _inside_named_block(source, line, column,
                                    r"\bglyph\s*\("):
            return (f"`{word}` という変数は宣言されていませ"
                    "ん。グリフIDの項目はなく、グリフは "
                    "glyph(\"名前\") の名前で識別します。")
        if word in ("xMin", "bbox") and \
                _inside_named_block(source, line, column,
                                    r"\bglyph\s*\("):
            return (f"`{word}` という変数は宣言されていませ"
                    "ん。輪郭の外接矩形の項目はなく、辺は "
                    "Contour[i].Extremes.Left / .Right / .Top / "
                    ".Bottom で拘束してください。")
        if word in ("unicodeValue", "charCode", "postName") \
                and _inside_named_block(source, line, column,
                                        r"\bglyph\s*\("):
            return (f"`{word}` という変数は宣言されていませ"
                    "ん。文字コード・post名の項目はなく、"
                    "割当はグリフ名（文字／post名）で"
                    "決まります。")
        if word == "component" and \
                _inside_named_block(source, line, column,
                                    r"\bglyph\s*\("):
            return ("`component` という変数は宣言されていま"
                    "せん。複合グリフの成分は compose(\"A\", "
                    "\"acute\"); と書いてください。")
        if word in ("points", "outline") and \
                _inside_named_block(source, line, column,
                                    r"\bglyph\s*\("):
            return (f"`{word}` という変数は宣言されていませ"
                    "ん。輪郭そのものの項目はなく、輪郭は"
                    "輪郭JSON／入力フォントから来て、拘束は "
                    "Contour[i].Extremes.* で書きます。")
        # More glyph-internal field guesses (compiler161
        # handoff): name / components / anchors / anchor /
        # composite / simple / hinted / unitsPerEm assigned
        # inside a glyph were bare TH010, same family as
        # points / outline above (codePoint joins unicode /
        # codepoint above).
        if word == "name" and \
                _inside_named_block(source, line, column,
                                    r"\bglyph\s*\("):
            return ("`name` という変数は宣言されていません。"
                    "グリフ名の項目はなく、名前は "
                    "glyph(\"名前\") で決まります。")
        if word == "components" and \
                _inside_named_block(source, line, column,
                                    r"\bglyph\s*\("):
            return ("`components` という変数は宣言されて"
                    "いません。複合グリフの成分は "
                    "compose(\"A\", \"acute\"); と書いて"
                    "ください。")
        if word in ("anchors", "anchor") and \
                _inside_named_block(source, line, column,
                                    r"\bglyph\s*\("):
            return (f"`{word}` という変数は宣言されていませ"
                    "ん。アンカーの項目はなく、位置は "
                    "Baseline / CapHeight / "
                    "Contour[i].Extremes.* の拘束で決まります。")
        if word in ("composite", "simple") and \
                _inside_named_block(source, line, column,
                                    r"\bglyph\s*\("):
            return (f"`{word}` という変数は宣言されていませ"
                    "ん。複合かどうかを指定する項目はなく、"
                    "compose(...) を書いたグリフが複合グリフに"
                    "なります。")
        if word == "hinted" and \
                _inside_named_block(source, line, column,
                                    r"\bglyph\s*\("):
            return ("`hinted` という変数は宣言されていませ"
                    "ん。ヒンティングの有無を指定する項目は"
                    "なく、拘束を書いたグリフに命令が付きます。")
        if word == "unitsPerEm" and \
                _inside_named_block(source, line, column,
                                    r"\bglyph\s*\("):
            return ("`unitsPerEm` という変数は宣言されて"
                    "いません。unitsPerEm の項目はなく、"
                    "Standalone の輪郭入力は 2048 固定です。")
        # compiler162 handoff: more glyph-internal field
        # guesses (boundingBox / yMin / xMax / yMax /
        # onCurve / offCurve / phantom / sideBearing /
        # ligature / mark / origin / stemWidth / counter /
        # serif) were bare TH010.
        if word in ("boundingBox", "yMin", "xMax", "yMax") \
                and _inside_named_block(
                    source, line, column, r"\bglyph\s*\("):
            return (f"`{word}` という変数は宣言されていませ"
                    "ん。輪郭の外接矩形の項目はなく、辺は "
                    "Contour[i].Extremes.Left / .Right / .Top / "
                    ".Bottom で拘束してください。")
        if word in ("onCurve", "offCurve") and \
                _inside_named_block(source, line, column,
                                    r"\bglyph\s*\("):
            return (f"`{word}` という変数は宣言されていませ"
                    "ん。輪郭の点は輪郭JSON／入力フォント"
                    "から来て、拘束は "
                    "Contour[i].Extremes.* で書きます。")
        if word == "phantom" and _inside_named_block(
                source, line, column, r"\bglyph\s*\("):
            return ("`phantom` という変数は宣言されていませ"
                    "ん。ファントムポイントの項目はなく、"
                    "送り幅・ベアリングは metrics(\"名前\") "
                    "で宣言してください。")
        if word == "sideBearing" and _inside_named_block(
                source, line, column, r"\bglyph\s*\("):
            return ("`sideBearing` は glyph ブロック内では"
                    "宣言できません。送り幅・サイド"
                    "ベアリングは metrics(\"名前\") { advance "
                    "= 600.funits; lsb = 40.funits; } の"
                    "ように別ブロックで宣言してください。")
        if word in ("ligature", "mark") and \
                _inside_named_block(source, line, column,
                                    r"\bglyph\s*\("):
            return (f"`{word}` という変数は宣言されていませ"
                    "ん。合字・マーク配置の宣言はなく、"
                    "複合グリフは compose(\"A\", \"acute\"); "
                    "と書いてください。")
        if word == "origin" and _inside_named_block(
                source, line, column, r"\bglyph\s*\("):
            return ("`origin` という変数は宣言されていませ"
                    "ん。原点の項目はなく、位置は Baseline / "
                    "VerticalPair.Leftmost 等の拘束で"
                    "決まります。")
        if word == "stemWidth" and _inside_named_block(
                source, line, column, r"\bglyph\s*\("):
            return ("`stemWidth` という変数は宣言されていま"
                    "せん。ステム幅は VerticalPair.Leftmost."
                    "Width.ConstrainTo(Tokens.名前); で拘束"
                    "してください。")
        if word in ("counter", "serif") and \
                _inside_named_block(source, line, column,
                                    r"\bglyph\s*\("):
            return (f"`{word}` という変数は宣言されていませ"
                    "ん。その部位は Contour[i].Extremes.Left / "
                    ".Bottom 等で拘束してください。")
        # compiler163 handoff: more glyph-internal field
        # guesses (leftBearing/rightBearing/topBearing/
        # bottomBearing/tsb/bsb, depth/lineGap/emSize,
        # italicAngle/underline, hint/instructions/cvt,
        # index) were bare TH010.
        if word in ("leftBearing", "rightBearing",
                    "topBearing", "bottomBearing", "tsb",
                    "bsb") and _inside_named_block(
                source, line, column, r"\bglyph\s*\("):
            return (f"`{word}` は glyph ブロック内では宣言"
                    "できません。送り幅・サイドベアリングは "
                    "metrics(\"名前\") { advance = 600.funits; "
                    "lsb = 40.funits; } のように別ブロックで"
                    "宣言してください。")
        if word in ("depth", "lineGap", "emSize") and \
                _inside_named_block(source, line, column,
                                    r"\bglyph\s*\("):
            return (f"`{word}` という変数は宣言されていませ"
                    "ん。フォント全体の寸法の項目はなく、寸法は "
                    "tokens { val 名前 = 80.funits; } で持ち、"
                    "拘束は Baseline / CapHeight / "
                    "Contour[i].Extremes.* で書いてください。")
        if word in ("italicAngle", "underline") and \
                _inside_named_block(source, line, column,
                                    r"\bglyph\s*\("):
            return (f"`{word}` という変数は宣言されていませ"
                    "ん。書体の傾き・下線の項目はなく、生成時に"
                    "固定値で作られます。")
        if word in ("hint", "instructions", "cvt") and \
                _inside_named_block(source, line, column,
                                    r"\bglyph\s*\("):
            return (f"`{word}` という変数は宣言されていませ"
                    "ん。ヒンティングは glyph 内の拘束と prep / "
                    "fpgm で書き、CVTに登録される寸法は tokens "
                    "{ val 名前 = 80.funits; } です。")
        if word == "index" and _inside_named_block(
                source, line, column, r"\bglyph\s*\("):
            return ("`index` という変数は宣言されていません。"
                    "グリフID・番号の項目はなく、グリフは "
                    "glyph(\"名前\") の名前で識別します。")
        # compiler164 handoff: more glyph-internal field
        # guesses (bounds/order/category/script/language/
        # export/visible/locked/color/layer/master/
        # instance/style/family/version/copyright/license,
        # units/upm/grid, scale/rotation/transform/matrix/
        # offset/center, left/right/top/bottom) were bare
        # TH010.
        if word in ("bounds", "order", "category", "script",
                    "language", "export", "visible",
                    "locked", "color", "layer", "master",
                    "instance", "style", "family", "version",
                    "copyright", "license") and \
                _inside_named_block(source, line, column,
                                    r"\bglyph\s*\("):
            return (f"`{word}` という変数は宣言されていませ"
                    "ん。グリフのメタ情報・分類・色・"
                    "レイヤーの項目はなく、グリフは "
                    "glyph(\"名前\") の名前と輪郭拘束だけで"
                    "宣言します。")
        if word in ("units", "upm", "grid") and \
                _inside_named_block(source, line, column,
                                    r"\bglyph\s*\("):
            return (f"`{word}` という変数は宣言されていませ"
                    "ん。フォント全体の寸法の項目はなく、"
                    "寸法は tokens { val 名前 = 80.funits; } "
                    "で持ち、拘束は Baseline / CapHeight / "
                    "Contour[i].Extremes.* で書いてください。")
        if word in ("scale", "rotation", "transform",
                    "matrix", "offset", "center") and \
                _inside_named_block(source, line, column,
                                    r"\bglyph\s*\("):
            return (f"`{word}` という変数は宣言されていませ"
                    "ん。グリフ全体の変換の項目はなく、配置は "
                    "compose の @(...)、変位は ShiftX / "
                    "ShiftY で書いてください。")
        if word in ("left", "right", "top", "bottom") and \
                _inside_named_block(source, line, column,
                                    r"\bglyph\s*\("):
            _side164 = word.capitalize()
            return (f"`{word}` という変数は宣言されていませ"
                    "ん。輪郭の辺は Contour[i].Extremes."
                    f"{_side164} で拘束してください"
                    "（辺は Left / Right / Top / Bottom）。")
        # compiler165 handoff: glyphName / id / stem / point
        # / reference / path / fill / stroke / opacity /
        # hidden / selected / note / comment / tag / group /
        # variant / alternate / caret assigned inside a glyph
        # were bare TH010.  The assignment shape keeps a bare
        # token reference such as ConstrainTo(stem) on its
        # Tokens.<name> hint below.
        if word in ("glyphName", "id", "stem", "point",
                    "reference", "path", "fill", "stroke",
                    "opacity", "hidden", "selected", "note",
                    "comment", "tag", "group", "variant",
                    "alternate", "caret") and column and \
                re.match(r"\s*=(?!=)",
                         text[column - 1 + len(word):]) and \
                _inside_named_block(source, line, column,
                                    r"\bglyph\s*\("):
            return (f"`{word}` という変数は宣言されていませ"
                    "ん。グリフの名前・識別子・描画・表示状態"
                    "の項目はなく、グリフは glyph(\"名前\") の"
                    "名前と輪郭拘束だけで宣言します（成分は "
                    "compose(...)、寸法は metrics(\"名前\") で"
                    "書いてください）。")
        # compiler166 handoff: sortOrder / className /
        # sortIndex / glyphClass / glyphCategory /
        # glyphGroup / glyphTag / glyphNote / glyphColor /
        # glyphLayer / displayName / unicodeName /
        # productionName / friendlyName / altName / alias
        # assigned inside a glyph were bare TH010.  The
        # assignment shape keeps bare references on their
        # own hints.
        if word in ("sortOrder", "className", "sortIndex",
                    "glyphClass", "glyphCategory",
                    "glyphGroup", "glyphTag", "glyphNote",
                    "glyphColor", "glyphLayer", "displayName",
                    "unicodeName", "productionName",
                    "friendlyName", "altName", "alias") and \
                column and re.match(
                    r"\s*=(?!=)",
                    text[column - 1 + len(word):]) and \
                _inside_named_block(source, line, column,
                                    r"\bglyph\s*\("):
            return (f"`{word}` という変数は宣言されていませ"
                    "ん。グリフの順序・分類・名前・表示の"
                    "項目はなく、グリフは glyph(\"名前\") の"
                    "名前と輪郭拘束だけで宣言します（成分は "
                    "compose(...)、寸法は metrics(\"名前\") で"
                    "書いてください）。")
        # compiler167 handoff: feature / features /
        # featureTag / featureName / scriptTag /
        # languageTag / lookup / lookupName / anchorName /
        # anchorClass / markClass / baseClass /
        # ligatureClass / componentName / componentIndex /
        # pointIndex assigned inside a glyph were bare
        # TH010.  The assignment shape keeps bare
        # references on their own hints.
        if word in ("feature", "features", "featureTag",
                    "featureName", "scriptTag",
                    "languageTag", "lookup", "lookupName",
                    "anchorName", "anchorClass",
                    "markClass", "baseClass",
                    "ligatureClass", "componentName",
                    "componentIndex", "pointIndex") and \
                column and re.match(
                    r"\s*=(?!=)",
                    text[column - 1 + len(word):]) and \
                _inside_named_block(source, line, column,
                                    r"\bglyph\s*\("):
            return (f"`{word}` という変数は宣言されていませ"
                    "ん。グリフの機能・スクリプト・"
                    "ルックアップの項目はなく、グリフは "
                    "glyph(\"名前\") の名前と輪郭拘束だけで"
                    "宣言します（成分は compose(...)、寸法は "
                    "metrics(\"名前\") で書いてください）。")
        # compiler167 handoff: pointCount / segmentCount /
        # pathCount / nodeCount / vertexCount / edgeCount /
        # pointTotal / nodeTotal / segmentTotal / pathTotal /
        # vertexTotal / edgeTotal / componentTotal /
        # anchorTotal / lookupTotal / featureTotal assigned
        # inside a glyph were bare TH010.
        if word in ("pointCount", "segmentCount",
                    "pathCount", "nodeCount", "vertexCount",
                    "edgeCount", "pointTotal", "nodeTotal",
                    "segmentTotal", "pathTotal",
                    "vertexTotal", "edgeTotal",
                    "componentTotal", "anchorTotal",
                    "lookupTotal", "featureTotal") and \
                column and re.match(
                    r"\s*=(?!=)",
                    text[column - 1 + len(word):]) and \
                _inside_named_block(source, line, column,
                                    r"\bglyph\s*\("):
            return (f"`{word}` という変数は宣言されていませ"
                    "ん。グリフの個数・添字の項目はなく、"
                    "輪郭は Contour[i]（iは0始まり）で"
                    "拘束してください。")
        # compiler168 handoff: glyphIndex / glyphOrder /
        # sortKey / direction / bidiClass / combiningClass /
        # decomposition / mirrored / unicodeBlock /
        # unicodeCategory / generalCategory /
        # eastAsianWidth / lineBreak / wordBreak /
        # graphemeBreak / sentenceBreak assigned inside a
        # glyph were bare TH010.
        if word in ("glyphIndex", "glyphOrder", "sortKey",
                    "direction", "bidiClass",
                    "combiningClass", "decomposition",
                    "mirrored", "unicodeBlock",
                    "unicodeCategory", "generalCategory",
                    "eastAsianWidth", "lineBreak",
                    "wordBreak", "graphemeBreak",
                    "sentenceBreak") and \
                column and re.match(
                    r"\s*=(?!=)",
                    text[column - 1 + len(word):]) and \
                _inside_named_block(source, line, column,
                                    r"\bglyph\s*\("):
            return (f"`{word}` という変数は宣言されていませ"
                    "ん。Unicode特性・順序の項目はなく、"
                    "割当はグリフ名（文字／post名）で"
                    "決まります。")
        # compiler169 handoff: character / charName /
        # lookupIndex / classIndex / anchorIndex /
        # layerIndex / charIndex / characterIndex /
        # unicodeIndex / codepointIndex / glyphID / charId /
        # unicodeId / displayOrder / renderOrder /
        # paintOrder assigned inside a glyph were bare
        # TH010.
        if word in ("character", "charName", "lookupIndex",
                    "classIndex", "anchorIndex",
                    "layerIndex", "charIndex",
                    "characterIndex", "unicodeIndex",
                    "codepointIndex", "glyphID", "charId",
                    "unicodeId", "displayOrder",
                    "renderOrder", "paintOrder") and \
                column and re.match(
                    r"\s*=(?!=)",
                    text[column - 1 + len(word):]) and \
                _inside_named_block(source, line, column,
                                    r"\bglyph\s*\("):
            return (f"`{word}` という変数は宣言されていませ"
                    "ん。Unicode特性・順序の項目はなく、"
                    "割当はグリフ名（文字／post名）で"
                    "決まります。")
        # compiler170 handoff: mirror / normalization /
        # charClass / cmapIndex / nameIndex / orderIndex /
        # layers / canonicalClass / bidiType /
        # joiningType / graphemeCluster / uppercase /
        # lowercase / titlecase / block / plane / age /
        # tags / flag / flags / state / status assigned
        # inside a glyph were bare TH010.
        if word in ("mirror", "normalization",
                    "charClass", "cmapIndex",
                    "nameIndex", "orderIndex", "layers",
                    "canonicalClass", "bidiType",
                    "joiningType", "graphemeCluster",
                    "uppercase", "lowercase",
                    "titlecase", "block", "plane", "age",
                    "tags", "flag", "flags", "state",
                    "status") and \
                column and re.match(
                    r"\s*=(?!=)",
                    text[column - 1 + len(word):]) and \
                _inside_named_block(source, line, column,
                                    r"\bglyph\s*\("):
            return (f"`{word}` という変数は宣言されていませ"
                    "ん。Unicode特性・順序・状態の項目は"
                    "なく、割当はグリフ名（文字／post名）で"
                    "決まります。")
        # compiler171 handoff: bidi / joining / substitute /
        # mkmk / cursive / attachment / componentClass /
        # compatibility / canonical / equivalence /
        # composition / exclusion / fullComposition /
        # caseMapping / titleMapping / upperMapping /
        # lowerMapping / specialCasing / numeric / digit /
        # decimal / fraction / radix assigned inside a
        # glyph were bare TH010, and caseFolding / kern
        # did-you-meaned to Baseline / Tokens.
        if word in ("bidi", "joining", "substitute", "mkmk",
                    "cursive", "attachment",
                    "componentClass", "compatibility",
                    "canonical", "equivalence",
                    "composition", "exclusion",
                    "fullComposition", "caseMapping",
                    "titleMapping", "upperMapping",
                    "lowerMapping", "specialCasing",
                    "numeric", "digit", "decimal",
                    "fraction", "radix", "caseFolding",
                    "kern") and \
                column and re.match(
                    r"\s*=(?!=)",
                    text[column - 1 + len(word):]) and \
                _inside_named_block(source, line, column,
                                    r"\bglyph\s*\("):
            return (f"`{word}` という変数は宣言されていませ"
                    "ん。Unicode特性・レイアウト・数値の"
                    "項目はなく、割当はグリフ名（文字／"
                    "post名）で決まります。")
        # compiler172 handoff: orientation / flipped /
        # justification / hyphenation / grapheme / cluster /
        # shaping / harfbuzz / opentype / truetype /
        # hinting / bytecode / instruction / delta and the
        # plural ligatures / marks / carets / scripts /
        # languages / directions / orientations / rotations /
        # scales / translations / transforms / colors /
        # stems / bars / serifs / terminals / apertures /
        # counters / bowls / arches / shoulders assigned
        # inside a glyph were bare TH010, and vertical /
        # horizontal / upem did-you-meaned only.
        if word in ("orientation", "flipped",
                    "justification", "hyphenation",
                    "grapheme", "cluster", "shaping",
                    "harfbuzz", "opentype", "truetype",
                    "hinting", "bytecode", "instruction",
                    "delta", "vertical", "horizontal",
                    "upem", "ligatures", "marks",
                    "carets", "scripts", "languages",
                    "directions", "orientations",
                    "rotations", "scales",
                    "translations", "transforms",
                    "colors", "stems", "bars", "serifs",
                    "terminals", "apertures", "counters",
                    "bowls", "arches", "shoulders") and \
                column and re.match(
                    r"\s*=(?!=)",
                    text[column - 1 + len(word):]) and \
                _inside_named_block(source, line, column,
                                    r"\bglyph\s*\("):
            return (f"`{word}` という変数は宣言されていませ"
                    "ん。Unicode特性・レイアウト・数値の"
                    "項目はなく、割当はグリフ名（文字／"
                    "post名）で決まります。")
        # Infinity / INT_MAX sentinel and bare Inner/Outer
        # (compiler142 Dijkstra distance table, copyright
        # ring): all bare TH010.
        if word in ("inf", "Infinity", "INF", "INT_MAX",
                    "MAX_INT"):
            return (f"`{word}` 定数はありません。無限大も"
                    "ありません。距離の初期値のような番兵は、"
                    "実在の値より十分大きい通常の整数で"
                    "表してください（例: 999。加算で溢れない"
                    "範囲にしてください）。")
        # Math.max/min in a knapsack DP transition
        # (compiler143): bare TH010, although max/min as
        # plain functions already explain themselves.
        if word == "Math" and column and re.match(
                r"Math\.([A-Za-z_]\w*)", text[column - 1:]):
            meth = re.match(r"Math\.([A-Za-z_]\w*)",
                            text[column - 1:]).group(1)
            return (f"`Math.{meth}` はありません（名前空間は"
                    "無く、組み込み関数もありません）。"
                    "大きい方・小さい方は if/else で選び、"
                    "必要な計算は fpgm 内に fn として定義"
                    "してください。")
        if word in ("Inner", "Outer"):
            return (f"`{word}` セレクタはありません。内側・"
                    "外側も独立した輪郭です。Contour[i]."
                    "Extremes.Left / .Bottom 等（iは0始まりの"
                    "輪郭番号）で拘束してください（Inner は "
                    "VerticalPair.Leftmost.Inner のように"
                    "ステムの内側の辺に付く名前です）。")
        # Bare Middle selector (compiler159 handoff): bare
        # TH010, although Center. (TH004) already guides to
        # HorizontalBar.Middle.  The dot guard keeps a plain
        # undeclared variable named Middle on the generic /
        # did-you-mean path, and HorizontalBar.Middle /
        # VerticalPair.Middle / Extremes.Middle never reach
        # TH010 here.
        if word == "Middle" and column and re.match(
                r"Middle\s*\.", text[column - 1:]):
            return ("`Middle` セレクタはありません。横棒の"
                    "中央は HorizontalBar.Middle で拘束して"
                    "ください。")
        # Bare side / stem / dimension selectors (compiler160
        # handoff): Left / Right / Top / Bottom / Leftmost /
        # Rightmost / Width / Extremes with a method dot were
        # bare TH010, same family as Middle above.  The dot
        # guard keeps plain undeclared variables of the same
        # name on the generic / did-you-mean path.
        if word in ("Left", "Right", "Top", "Bottom") and \
                column and re.match(
                    word + r"\s*\.", text[column - 1:]):
            side = {"Left": "左辺", "Right": "右辺",
                    "Top": "上辺", "Bottom": "下辺"}[word]
            return (f"`{word}` セレクタはありません。輪郭の"
                    f"{side}は Contour[i].Extremes.{word} で"
                    "拘束してください。")
        if word in ("Leftmost", "Rightmost") and column and \
                re.match(word + r"\s*\.", text[column - 1:]):
            end = "左端" if word == "Leftmost" else "右端"
            return (f"`{word}` セレクタはありません。縦画の"
                    f"{end}は VerticalPair.{word} で拘束して"
                    "ください。")
        if word == "Width" and column and re.match(
                r"Width\s*\.", text[column - 1:]):
            return ("`Width` セレクタはありません。幅は "
                    "VerticalPair.Leftmost.Width.ConstrainTo"
                    "(Tokens.名前) で拘束してください。")
        if word == "Extremes" and column and re.match(
                r"Extremes\s*\.", text[column - 1:]):
            return ("`Extremes` セレクタはありません。輪郭の"
                    "辺は Contour[i].Extremes.Left / .Right / "
                    ".Top / .Bottom で拘束してください。")
        if word in ("halt", "pass"):
            return (f"`{word}` 文はありません。ループを止める"
                    "なら break、条件で止めるならフラグ変数を"
                    "立てて while の条件で見てください。")
        if word in ("nil", "undefined"):
            return ("nil / undefined に当たる値はなく、変数は"
                    "必ず初期値を持ちます。番兵が要るなら 0 や "
                    "-1 など通常の値で表してください。")
        if word in ("StemPair", "VerticalStemPair",
                    "HorizontalStemPair", "PointRef", "EdgeRef",
                    "Selector", "TokenRef"):
            return (f"`{word}` は型の名前で、セレクタとして"
                    "直接は使えません。ステムは "
                    "VerticalPair.Leftmost / .Rightmost、横棒は "
                    "HorizontalBar.Middle、辺は "
                    "Contour[i].Extremes.* で指定してください。")
        if word in ("token", "Token") and column and re.match(
                r"(?:token|Token)\.[A-Za-z_]",
                text[column - 1:]):
            return ("トークン参照は大文字始まりの複数形 "
                    "`Tokens.<名前>` です（宣言側の "
                    "tokens { ... } は小文字）。")
        if word == "length" and re.search(
                r"\blength\s*\(", text):
            return ("`length(...)` はありません。tape の長さは "
                    "`t.length` で読めます。")
        if word in ("AlignToGrid", "ShiftX", "ShiftY",
                    "ConstrainTo", "InterpolateBetween",
                    "Touch"):
            return (f"`{word}()` はセレクタのメソッドで、"
                    "単独では呼べません。対象を付けてください"
                    "（例: Contour[0].Extremes.Left."
                    "AlignToGrid();）。")
        if word in ("None", "null"):
            return ("null / None に当たる値はなく、変数は必ず"
                    "初期値を持ちます。番兵が要るなら 0 や -1 "
                    "など通常の値で表してください。")
        # console.log / Point[n] guesses (compiler137
        # real-use: checking a sandpile result, addressing a
        # $ point).  Both were bare TH010.
        if word == "console":
            return ("`console.log` のような出力手段は"
                    "ありません。結果はグリフの変位など観測"
                    "できる形に変えてください。")
        if word == "Point" and re.search(r"\bPoint\s*\[", text):
            return ("`Point[n]` のような頂点指定はありません。"
                    "辺は Contour[i].Extremes.*、頂点番号で"
                    "指定するなら unsafe(RawPoints) "
                    "glyph(\"...\") { raw_pt(n)... } の形が"
                    "必要です。")
        # A token referenced bare (val half = stem / 2 inside
        # tokens, compiler135; ConstrainTo(stem) in a glyph,
        # compiler137) is not a variable; the reference form
        # is Tokens.stem in both places.
        if word and source and word in \
                _declared_names(source)["tokens"]:
            return (f"トークン `{word}` の参照は裸の名前では"
                    f"なく `Tokens.{word}` です（tokens 内の"
                    "派生トークンでも同じです。例: "
                    f"val half = Tokens.{word} / 2;）。")
        if word and re.search(r"\bfor\s*\(\s*" + re.escape(word) +
                              r"\s*=", text):
            return (f"for のループ変数 `{word}` は宣言が要ります。"
                    f"for (var {word}: int = 0; {word} < N; "
                    f"{word} += 1) の形で宣言してください。")
    if code == "TH057":
        # Assumed builtins (compiler133 real-use).
        word = _word_at(text, column)
        if word == "len":
            return ("`len(...)` はありません。tape の長さは "
                    "`t.length` で読めます。")
        if word in ("min", "max", "abs", "print"):
            return (f"組み込み関数 `{word}` はありません。"
                    + ("出力手段自体が無いため、結果はグリフの"
                       "変位など観測できる形に変えてください。"
                       if word == "print" else
                       "fpgm 内に fn として定義してください"
                       "（if/else で書けます）。"))
        # More assumed builtins (compiler137 real-use:
        # verifying a sandpile total, addressing a $ anchor).
        # println/assert/sqrt/pow/clamp/exit/Anchor were all
        # bare TH057, unlike print/min/abs above.
        if word in ("println", "printf", "debug", "trace",
                    "dump"):
            return (f"組み込み関数 `{word}` はありません。"
                    "出力手段自体が無いため、結果はグリフの"
                    "変位など観測できる形に変えてください。")
        if word == "assert":
            return ("`assert` はありません。条件は if で分岐し、"
                    "結果はグリフの変位など観測できる形に"
                    "変えてください。")
        if word in ("sqrt", "pow", "clamp", "floor", "ceil",
                    "round", "log", "exp", "sin", "cos"):
            return (f"組み込み関数 `{word}` はありません。"
                    "必要な計算は fpgm 内に fn として定義して"
                    "ください（累乗は乗算の繰り返し、平方根は"
                    "整数ループで書けます）。")
        if word in ("exit", "panic", "abort"):
            return (f"`{word}` はありません。早期終了は"
                    "フラグ変数を立てて while の条件で見て"
                    "ください。")
        if word in ("sign", "gcd", "lcm"):
            return (f"組み込み関数 `{word}` はありません。"
                    "fpgm 内に fn として定義してください"
                    "（if/else と while で書けます）。")
        if word == "swap":
            return ("`swap(...)` はありません（参照引数が"
                    "無いため）。一時変数経由で交換して"
                    "ください（例: var t: int = a; a = b; "
                    "b = t;）。")
        m = re.fullmatch(r"to_(px|int|funits)", word or "")
        if m:
            return (f"`{word}(...)` 変換はありません。"
                    f"`cast<{m.group(1)}>(...)` と書いて"
                    "ください。")
        if word in ("sum", "count"):
            return (f"組み込み関数 `{word}` はありません。"
                    "tape の集計は for ループで要素を回して"
                    "累積してください（例: var s: int = 0; "
                    "for (var i: int = 0; i < t.length; "
                    "i += 1) { s += t[i]; }）。")
        if word == "mod":
            return ("`mod(...)` はありません。剰余は `%` "
                    "演算子です（例: idx % 41）。")
        # Character-code / string-search builtins assumed
        # while writing a KMP scan over a tape (compiler141):
        # all bare TH057.  There is no char/string type, so
        # codes are plain ints and search is a loop.
        if word in ("ord", "chr", "codepoint", "ascii"):
            return (f"組み込み関数 `{word}` はありません。"
                    "文字型・文字列型は無く、1文字は int の"
                    "コードで直接書きます（例: 'A' は 65）。"
                    "列は tape の要素へ数値コードで代入して"
                    "ください。")
        if word in ("search", "find", "index", "substring"):
            return (f"組み込み関数 `{word}` はありません。"
                    "tape の検索・部分列は for / while ループ"
                    "と添字計算で書いてください（部分列は"
                    "開始位置と長さで表します）。")
        if word == "strlen":
            return ("`strlen(...)` はありません。tape の長さは "
                    "`t.length` で読めます。")
        # Priority-queue / argmin spellings from a Dijkstra
        # scan (compiler142): all bare TH057.
        if word in ("argmin", "argmax"):
            return (f"組み込み関数 `{word}` はありません。"
                    "for ループで要素を回し、最小値とその"
                    "添字を変数に保持してください。")
        if word in ("priority_queue", "heapq", "heappush",
                    "heappop"):
            return (f"`{word}` はありません。優先度付き"
                    "キューは無く、最短距離のような選択は"
                    "for ループで未確定要素を走査して最小を"
                    "選んでください（集合は tape 要素の 0/1 "
                    "で表します）。")
        # range(...) for a DP table scan (compiler143):
        # bare TH057.
        if word in ("range", "xrange", "enumerate", "zip"):
            return (f"組み込み関数 `{word}` はありません。"
                    "走査は添字の for ループで書いてください"
                    "（例: for (var i: int = 0; i < 5; "
                    "i += 1) { ... }）。")
        # Sorting / union-find builtins assumed while writing
        # Kruskal (compiler145): sort/sorted/union/mst were
        # all bare TH057.
        if word in ("sort", "sorted"):
            return (f"組み込み関数 `{word}` はありません。"
                    "tape の並べ替えは for / while ループで"
                    "要素を比較して交換してください（辺の"
                    "3つ組なら重みの添字同士を比較します）。")
        if word in ("union", "kruskal", "prim", "mst"):
            return (f"組み込み関数 `{word}` はありません。"
                    "素集合は親配列の tape で表し、根は "
                    "while (parent[r] != r) { r = parent[r]; } "
                    "で辿って、併合は parent[ru] = rv; と"
                    "書いてください。")
        # Edit-distance builtins assumed while writing a
        # Levenshtein DP (compiler146): all bare TH057.
        if word in ("levenshtein", "edit_distance",
                    "editDistance"):
            return (f"組み込み関数 `{word}` はありません。"
                    "編集距離は DP 表を1次元 tape へ平坦化"
                    "して書いてください（文字列は文字コード"
                    "列の区画、遷移は削除・挿入・置換の"
                    "3候補を if で比べます）。")
        # Fractal-iteration builtins assumed while writing
        # a Mandelbrot scan (compiler147): all bare TH057.
        if word in ("mandelbrot", "escape_time",
                    "escapeTime", "iterate"):
            return (f"組み込み関数 `{word}` はありません。"
                    "反復は while ループで書いてください"
                    "（複素数は固定小数点の int の組、例: "
                    "nx = (x * x - y * y) / 1000 + cx; "
                    "y = (2 * x * y) / 1000 + cy; x = nx; "
                    "発散判定は x * x + y * y > 4000000）。")
        # Backtracking-search builtins assumed while writing
        # an N-queens scan (compiler148): all bare TH057.
        # Recursion is unavailable, so the search is an
        # explicit row index moved up and down in a while loop.
        if word in ("queens", "n_queens", "nQueens", "solve",
                    "backtrack", "place", "is_safe", "isSafe",
                    "conflicts"):
            return (f"組み込み関数 `{word}` はありません。"
                    "探索は while ループで書いてください"
                    "（再帰は無く、行添字を進退させます。"
                    "配置は tape<int, 8> col; の col[row]、"
                    "衝突判定は同じ列か、列の差の絶対値が"
                    "行の差と等しいかです）。")
        # Perceptron builtins assumed while writing a
        # training loop (compiler149): all bare TH057.
        # There is no float type, so activations are a
        # threshold comparison or a fixed-point fn, and
        # training/prediction are explicit loops.
        if word in ("sigmoid", "relu", "tanh", "activate",
                    "activation", "step"):
            return (f"組み込み関数 `{word}` はありません。"
                    "活性化は閾値比較で書いてください"
                    "（例: var p: int = 0; if (s > 0) "
                    "{ p = 1; }。滑らかな関数は固定小数点 "
                    "int の fn として定義します）。")
        if word in ("train", "fit", "learn",
                    "update_weights", "perceptron",
                    "neuron"):
            return (f"組み込み関数 `{word}` はありません。"
                    "学習は while ループで書いてください"
                    "（重みとバイアスは tape の要素、"
                    "誤差のある行だけ w[i] += d * x[i]; "
                    "と更新し、誤差0で止めます）。")
        if word in ("predict", "classify", "dot"):
            return (f"組み込み関数 `{word}` はありません。"
                    "推論は重み付き和と閾値比較で書いて"
                    "ください（例: var s: int = w[0] * x1 "
                    "+ w[1] * x2 + w[2]; var p: int = 0; "
                    "if (s > 0) { p = 1; }）。")
        # Huffman-coding builtins assumed while writing a
        # merge loop (compiler150): all bare TH057.  There
        # is no tree/heap type, so construction is a scan
        # for the two smallest active nodes and encoding
        # is the parent chain read as 0/1.
        if word in ("huffman", "build_tree", "merge",
                    "prefix_code"):
            return (f"組み込み関数 `{word}` はありません。"
                    "木の構築は while ループで書いて"
                    "ください（有効な節点を走査して最小"
                    "2つを選び、新しい節点の重み・親・"
                    "左右の子を tape の要素へ書いて"
                    "併合を繰り返します）。")
        if word in ("encode", "decode", "compress",
                    "decompress"):
            return (f"組み込み関数 `{word}` はありません。"
                    "符号化は葉から親を辿る経路の左右を"
                    " 0/1 として tape の区画へ置き、復号は"
                    "ビットを読みながら左右の子の添字を"
                    "辿って書いてください（符号長は"
                    "辿った段数そのものです）。")
        if word in ("frequency", "code_length"):
            return (f"組み込み関数 `{word}` はありません。"
                    "頻度は重み tape の要素そのもの、"
                    "符号長は葉から根まで親を辿って数えた"
                    "段数です（走査ループで数えて"
                    "ください）。")
        # CRC / bitwise builtins assumed while writing a
        # CRC-16 loop (compiler151): all bare TH057.
        # Bitwise work is operators, and the checksum is
        # an explicit byte/bit double loop over a tape.
        if word in ("crc16", "crc32", "crc", "checksum",
                    "digest", "hash"):
            return (f"組み込み関数 `{word}` はありません。"
                    "CRC は while ループで書いてください"
                    "（剰余レジスタは int 変数、入力"
                    "バイトは tape の要素。例: "
                    "crc = crc ^ (data[i] << 8); の後、"
                    "最上位ビットを見て 8回 "
                    "crc = ((crc << 1) ^ 4129) & 65535; "
                    "等と回します）。")
        if word in ("xor", "shift_left", "shift_right",
                    "shl", "shr"):
            op = {"xor": "^", "shift_left": "<<",
                  "shl": "<<", "shift_right": ">>",
                  "shr": ">>"}[word]
            return (f"組み込み関数 `{word}` はありません。"
                    f"ビット演算は演算子 `{op}` で書いて"
                    "ください（例: crc ^ (data[i] << 8) / "
                    "(crc << 1) & 65535。右シフトは算術"
                    "シフトなので、符号なしのつもりなら "
                    "& 65535 等でマスクしてください）。")
        if word in ("rotate_left", "rotate_right",
                    "rotl", "rotr"):
            return (f"組み込み関数 `{word}` はありません。"
                    "ローテートはシフトとマスクの組合せで"
                    "書いてください（16ビット左回転なら "
                    "((x << n) | (x >> (16 - n))) & 65535。"
                    "右シフトは算術シフトなので、先に "
                    "x & 65535 としておきます）。")
        if word in ("polynomial", "crc_table",
                    "make_table"):
            return (f"組み込み関数 `{word}` はありません。"
                    "生成多項式は int 定数そのもの"
                    "（例: 4129）、参照表は tape の区画へ "
                    "while ループで生成して要素を引いて"
                    "ください。")
        # RSA builtins assumed while writing a toy-RSA
        # modpow fn (compiler152): all bare TH057 (pow
        # and gcd already explain themselves).  Modular
        # exponentiation is a square-and-multiply loop in
        # an fpgm fn; the same fn encrypts and decrypts.
        if word in ("rsa", "encrypt", "decrypt",
                    "modpow", "powmod"):
            return (f"組み込み関数 `{word}` はありません。"
                    "冪剰余は fpgm 内 fn として定義して"
                    "ください（例: fn modpow(base: int, "
                    "exp: int, mod: int) -> int { ... "
                    "while (e > 0) { if ((e % 2) == 1) "
                    "{ result = (result * b) % mod; } "
                    "b = (b * b) % mod; e = e / 2; } "
                    "... }。暗号化は公開指数、復号は秘密"
                    "指数で同じ fn を呼びます）。")
        if word in ("mod_inverse", "inverse_mod"):
            return (f"組み込み関数 `{word}` はありません。"
                    "法逆元は拡張ユークリッド互除法を "
                    "while ループで書いてください"
                    "（剰余と係数を int 変数で持ち、"
                    "最後に % mod で正へ寄せます）。")
        if word in ("keygen", "generate_key", "is_prime",
                    "prime"):
            return (f"組み込み関数 `{word}` はありません。"
                    "鍵生成・素数判定は無く、素数・法・"
                    "指数は int 定数で置いてください"
                    "（素数判定が要るなら試し割り、"
                    "d * d <= n の while ループで"
                    "書きます）。")
        # PRNG / shuffle builtins assumed while writing an
        # xorshift + Fisher-Yates loop (compiler153): all
        # bare TH057.  There is no random source; the state
        # is an int and the step is an fpgm fn.
        if word in ("random", "rand", "randint",
                    "next_random", "xorshift"):
            return (f"組み込み関数 `{word}` はありません。"
                    "真の乱数源は無く、疑似乱数は fpgm 内 "
                    "fn で書いてください（例: fn "
                    "next16(state: int) -> int { var x: "
                    "int = state; x = (x ^ ((x << 7) & "
                    "65535)) & 65535; x = x ^ (x >> 9); "
                    "... } として s = next16(s); と状態を"
                    "進め、範囲は s % n で寄せます。種が"
                    "同じなら列も同じです）。")
        if word in ("srand", "seed"):
            return (f"組み込み関数 `{word}` はありません。"
                    "種は int 変数の初期値そのものです"
                    "（例: var s: int = 44257;。0 は "
                    "xorshift では 0 のまま進まないので"
                    "非ゼロの種を使ってください）。")
        if word in ("shuffle", "choice", "sample", "draw",
                    "deal"):
            return (f"組み込み関数 `{word}` はありません。"
                    "シャッフル・抽選は Fisher-Yates の"
                    "交換ループで書いてください（山札は "
                    "tape の要素、状態は int 変数。例: "
                    "i = 7; while (i > 0) { s = "
                    "next16(s); j = s % (i + 1); "
                    "deck[i] と deck[j] を一時変数で交換; "
                    "i = i - 1; }）。")
        # Quicksort builtins assumed while writing an
        # explicit-stack partition loop (compiler154):
        # quicksort/partition/compare/push/pop/reverse were
        # bare TH057 (sort/swap already explain themselves).
        if word in ("quicksort", "partition", "compare"):
            return (f"組み込み関数 `{word}` はありません。"
                    "分割は while ループで書いてください"
                    "（ピボットは int 変数、比較は < / <= "
                    "演算子、交換は一時変数経由。未処理区間は "
                    "tape の要素へ lo / hi の組で積み、再帰の"
                    "代わりに while (sp > 0) で降ろします）。")
        if word in ("push", "pop"):
            return (f"組み込み関数 `{word}` はありません。"
                    "スタックは tape と添字変数で書いて"
                    "ください（例: st[sp] = v; sp += 1; / "
                    "sp -= 1; v = st[sp];。区間なら lo / hi "
                    "の2要素を積み降ろしします）。")
        if word == "reverse":
            return ("組み込み関数 `reverse` はありません。"
                    "逆順は両端の添字を寄せながら一時変数で"
                    "交換する while ループで書いてください"
                    "（例: i = 0; j = a.length - 1; "
                    "while (i < j) { ... i += 1; j -= 1; }）。")
        # Heapsort builtins assumed while writing a
        # max-heap sift-down loop (compiler155):
        # heapsort/heapify/sift/extract_max/make_heap/
        # push_heap/pop_heap/sort_heap were bare TH057
        # (priority_queue/heappush/heappop already
        # explain themselves).
        if word in ("heapsort", "heapify", "make_heap",
                    "sort_heap"):
            return (f"組み込み関数 `{word}` はありません。"
                    "ヒープ構築・並べ替えは while ループで"
                    "書いてください（対象列は tape の要素、"
                    "根は a[0]、添字 i の子は "
                    "a[2 * i + 1] / a[2 * i + 2]。後ろの"
                    "親から順に sift-down し、根と末尾を"
                    "交換して範囲を縮めます）。")
        if word in ("sift", "sift_down", "siftdown"):
            return (f"組み込み関数 `{word}` はありません。"
                    "sift-down は while ループで書いて"
                    "ください（大きい方の子と比べて、"
                    "小さければ一時変数で交換して子へ"
                    "降り、そうでなければ止めます。"
                    "再帰はありません）。")
        if word in ("extract_max", "extractmax",
                    "push_heap", "pop_heap"):
            return (f"組み込み関数 `{word}` はありません。"
                    "最大値の取り出し・追加は tape の要素と"
                    "添字変数で書いてください（取り出しは "
                    "a[0] と末尾の交換の後 sift-down、"
                    "追加は末尾へ置いて親 a[(i - 1) / 2] "
                    "と比べながら浮かせます）。")
        # Mergesort builtins assumed while writing a
        # bottom-up merge loop (compiler156):
        # mergesort/merge_sort/msort/stable_sort/split/
        # divide were bare TH057 (merge already explains
        # itself as Huffman tree construction).
        if word in ("mergesort", "merge_sort", "msort",
                    "stable_sort"):
            return (f"組み込み関数 `{word}` はありません。"
                    "併合・並べ替えは while ループで"
                    "書いてください（対象列と補助配列は "
                    "tape の要素、区間の幅は int 変数。"
                    "幅を倍にしながら左右の半分を"
                    "小さい方から補助 tape へ併合して"
                    "書き戻します。再帰はありません）。")
        if word in ("split", "divide"):
            return (f"組み込み関数 `{word}` はありません。"
                    "分割は添字計算で書いてください"
                    "（mid = lo + width; のように境界を "
                    "int 変数で持ち、左右の半分は "
                    "a[lo] .. a[mid - 1] と "
                    "a[mid] .. a[hi - 1] の範囲です。"
                    "部分列の複写は補助 tape への "
                    "while ループで書きます）。")
        # Radix-sort builtins assumed while writing an
        # LSD loop (compiler157): radix_sort/
        # counting_sort/bucket_sort/radix/bucket/
        # digit_of were bare TH057 (count already
        # explains itself as tape aggregation).
        if word in ("radix_sort", "counting_sort",
                    "bucket_sort", "radix", "bucket"):
            return (f"組み込み関数 `{word}` はありません。"
                    "桁ごとの並べ替えは while ループで"
                    "書いてください（対象列・出力先・"
                    "度数表は tape の要素、桁・パス・"
                    "指数は int 変数。桁を数えて累積位置"
                    "へ散らし、書き戻して指数を10倍して"
                    "繰り返します）。")
        if word == "digit_of":
            return ("組み込み関数 `digit_of` はありません。"
                    "桁は整数演算で取り出してください"
                    "（例: (a[i] / exp) % 10。exp は "
                    "1 / 10 / 100 と10倍していく int "
                    "変数です）。")
        # Floyd-Warshall builtins assumed while
        # writing an all-pairs loop (compiler158):
        # floyd_warshall/shortest_path/all_pairs/
        # relax/distance were bare TH057.
        if word in ("floyd_warshall", "shortest_path",
                    "all_pairs", "relax", "distance"):
            return (f"組み込み関数 `{word}` はありません。"
                    "全点対最短路・緩和は三重 while "
                    "ループで書いてください（距離行列は"
                    "1次元へ平坦化した tape の要素 "
                    "d[i * 5 + j]、頂点・経由点は int "
                    "変数。経由点 k を外側にして "
                    "d[i * 5 + k] + d[k * 5 + j] が"
                    "小さいときだけ書き換えます）。")
        # Sieve builtins assumed while writing an
        # Eratosthenes loop (compiler159): sieve/
        # primes/eratosthenes/next_prime/
        # prime_count/is_composite/mark_multiples
        # were bare TH057 (is_prime already
        # explains itself from the RSA scan).
        if word in ("sieve", "primes", "eratosthenes",
                    "next_prime", "prime_count",
                    "is_composite", "mark_multiples"):
            return (f"組み込み関数 `{word}` はありません。"
                    "篩は while ループで書いてください"
                    "（合成数表は tape の要素の 0/1 "
                    "c[m] = 1;、素数・倍数は int 変数。"
                    "p * p <= 100 の間、未印の p の倍数を "
                    "m = p * p から m += p で印付けし、"
                    "素数の個数・最大値は c[i] == 0 を"
                    "数えて持ちます）。")
        # Image-convolution builtins assumed while
        # writing a Sobel loop (compiler160):
        # convolve/convolution/sobel/blur/sharpen/
        # grayscale/edge_detect/filter_image were
        # bare TH057 (clamp/abs already explain
        # themselves as generic fn definitions).
        if word in ("convolve", "convolution",
                    "sobel", "blur", "sharpen",
                    "grayscale", "edge_detect",
                    "filter_image"):
            return (f"組み込み関数 `{word}` はありません。"
                    "畳み込みは while ループで書いて"
                    "ください（画素は tape の要素の "
                    "int img[y * 5 + x]、カーネルと"
                    "出力先は別の tape kern[ky * 3 + kx] / "
                    "out[...]、座標は int 変数。内側の"
                    "画素ごとに近傍3x3を累積し、"
                    "ぼかし・鮮鋭化もカーネルの重みを"
                    "変えるだけです）。")
        # Base64 builtins assumed while writing an
        # encoding loop (compiler161): base64_encode/
        # encode_base64/b64encode/base64_decode/
        # decode_base64/b64decode/to_base64/
        # from_base64 were bare TH057 (encode/decode
        # already explain themselves in the Huffman
        # context, ord/chr as int character codes).
        if word in ("base64_encode", "encode_base64",
                    "b64encode", "base64_decode",
                    "decode_base64", "b64decode",
                    "to_base64", "from_base64"):
            return (f"組み込み関数 `{word}` はありません。"
                    "Base64符号化は while ループで書いて"
                    "ください（入力バイト・6ビット値・"
                    "出力文字コードは tape の要素の int "
                    "data[i] / sext[j] / codes[j]、"
                    "パディング個数は int 変数。3バイトを "
                    "(b0 << 16) | (b1 << 8) | b2 に詰めて "
                    ">> 18 / >> 12 / >> 6 / >> 0 と "
                    "& 63 で取り出し、範囲分岐で"
                    "文字コードへ直します）。")
        # Run-length builtins assumed while writing an
        # RLE loop (compiler162): rle_encode/encode_rle/
        # run_length_encode/compress_rle/rle_decode/
        # decode_rle/run_length_decode/decompress_rle/
        # pack_runs/unpack_runs were bare TH057
        # (encode/decode already explain themselves in
        # the Huffman context).
        if word in ("rle_encode", "encode_rle",
                    "run_length_encode", "compress_rle",
                    "rle_decode", "decode_rle",
                    "run_length_decode",
                    "decompress_rle", "pack_runs",
                    "unpack_runs"):
            return (f"組み込み関数 `{word}` はありません。"
                    "ランレングス符号化は while ループで"
                    "書いてください（入力記号・連続回数・"
                    "出力記号は tape の要素の int "
                    "data[i] / counts[r] / symbols[r]、"
                    "ランの個数は int 変数。同じ記号が"
                    "続く間 cnt を増やして組を記録し、"
                    "復号は counts[r] 回 symbols[r] を"
                    "書き戻します）。")
        # Varint builtins assumed while writing an
        # LEB128 loop (compiler163): encode_varint/
        # decode_varint/varint_encode/varint_decode/
        # leb128_encode/encode_leb128/decode_leb128/
        # write_varint/read_varint/zigzag_encode/
        # zigzag_decode/encode_uleb128 were bare
        # TH057 (encode/decode already explain
        # themselves in the Huffman context).
        if word in ("encode_varint", "decode_varint",
                    "varint_encode", "varint_decode",
                    "leb128_encode", "encode_leb128",
                    "decode_leb128", "write_varint",
                    "read_varint", "zigzag_encode",
                    "zigzag_decode", "encode_uleb128"):
            return (f"組み込み関数 `{word}` はありません。"
                    "LEB128可変長符号化は while ループで"
                    "書いてください（元の値・符号化"
                    "バイト・復号値は tape の要素の int "
                    "values[i] / encoded[pos] / "
                    "decoded[out]、符号化後の長さは "
                    "int 変数。v & 127 を書いて "
                    "v >> 7 し、残れば継続ビット "
                    "| 128 を立て、復号は "
                    "(byte & 127) * mult を積みます）。")
        # UTF-8 builtins assumed while writing an
        # encoding loop (compiler164): encode_utf8/
        # decode_utf8/utf8_encode/utf8_decode/
        # to_utf8/from_utf8/encode_codepoint/
        # decode_codepoint/codepoint_of/char_from/
        # utf8_length/lead_byte were bare TH057
        # (encode/decode already explain themselves
        # in the Huffman context, ord/chr as int
        # character codes).
        if word in ("encode_utf8", "decode_utf8",
                    "utf8_encode", "utf8_decode",
                    "to_utf8", "from_utf8",
                    "encode_codepoint",
                    "decode_codepoint",
                    "codepoint_of", "char_from",
                    "utf8_length", "lead_byte"):
            return (f"組み込み関数 `{word}` はありません。"
                    "UTF-8符号化は while ループで"
                    "書いてください（コードポイント・"
                    "符号化バイト・復号値は tape の"
                    "要素の int points[i] / "
                    "encoded[pos] / decoded[out]、"
                    "符号化後の長さは int 変数。"
                    "cp < 128 / cp < 2048 / cp < 65536 "
                    "の範囲分岐で 192 | (cp >> 6) / "
                    "224 | (cp >> 12) / 240 | (cp >> 18) "
                    "と継続バイト 128 | (cp & 63) を"
                    "書き、復号は先行バイトの範囲で"
                    "継続バイトを積みます）。")
        # Hamming builtins assumed while writing an
        # error-correction loop (compiler165):
        # hamming_encode/hamming_decode/
        # encode_hamming/parity_bit/syndrome_of/
        # correct_error/error_correct/ecc_encode/
        # popcount/parity_of/check_parity/flip_bit
        # were bare TH057.
        if word in ("hamming_encode", "hamming_decode",
                    "encode_hamming", "parity_bit",
                    "syndrome_of", "correct_error",
                    "error_correct", "ecc_encode",
                    "popcount", "parity_of",
                    "check_parity", "flip_bit"):
            return (f"組み込み関数 `{word}` はありません。"
                    "Hamming符号化・誤り訂正は while "
                    "ループで書いてください"
                    "（データビット・符号語・訂正後は "
                    "tape の要素の int data[i] / "
                    "code[i] / received[i]、パリティ・"
                    "シンドロームは int 変数。パリティは"
                    "対象ビットの和 % 2、シンドローム "
                    "s1 + s2 * 2 + s3 * 4 が誤り位置を"
                    "指し、その要素を 1 - 値で反転"
                    "します）。")
        # Topological-sort builtins assumed while
        # writing a Kahn loop (compiler166):
        # topological_sort/toposort/topo_sort/
        # kahn_sort/sort_topological/indegree_of/
        # is_dag/has_cycle/find_cycle/
        # dependency_order/topo_order were bare TH057.
        if word in ("topological_sort", "toposort",
                    "topo_sort", "kahn_sort",
                    "sort_topological", "indegree_of",
                    "is_dag", "has_cycle", "find_cycle",
                    "dependency_order", "topo_order"):
            return (f"組み込み関数 `{word}` はありません。"
                    "トポロジカルソートは while ループで"
                    "書いてください（辺・入次数・順序・"
                    "キューは tape の要素の int "
                    "edges[e * 2] / indeg[v] / order[i]、"
                    "頂点・処理済み数は int 変数。"
                    "入次数0の頂点をキューへ入れ、"
                    "取り出した頂点の終点の入次数を"
                    "減らして0になったら追加します。"
                    "処理済み数が頂点数に届かなければ"
                    "閉路があります）。")
        # LIS builtins assumed while writing a
        # longest-increasing-subsequence loop
        # (compiler167): lis/
        # longest_increasing_subsequence/lis_length/
        # patience_sort/subsequence_length/
        # increasing_subsequence were bare TH057.
        if word in ("lis",
                    "longest_increasing_subsequence",
                    "lis_length", "patience_sort",
                    "subsequence_length",
                    "increasing_subsequence"):
            return (f"組み込み関数 `{word}` はありません。"
                    "最長増加部分列は while ループで"
                    "書いてください（入力列・dp表・"
                    "前任者・部分列は tape の要素の int "
                    "a[i] / dp[i] / pred[i]、最良の添字・"
                    "長さは int 変数。a[j] < a[i] かつ "
                    "dp[j] + 1 > dp[i] なら dp[i] と "
                    "pred[i] = j を更新し、前任者を"
                    "たどって復元します）。")
        # Max-flow builtins assumed while writing an
        # Edmonds-Karp loop (compiler168): max_flow/
        # edmonds_karp/ford_fulkerson/augment/min_cut/
        # bfs were bare TH057.
        if word in ("max_flow", "edmonds_karp",
                    "ford_fulkerson", "augment",
                    "min_cut", "bfs"):
            return (f"組み込み関数 `{word}` はありません。"
                    "最大フローは while ループで"
                    "書いてください（容量・流量・親・"
                    "キューは tape の要素の int "
                    "cap[u * 6 + v] / flow[u * 6 + v] / "
                    "parent[v]、始点・終点・総流量・"
                    "ボトルネックは int 変数。残余容量 "
                    "cap[u * 6 + v] - flow[u * 6 + v] が"
                    "正の辺だけを BFS でたどり、増加路の"
                    "最小残余容量だけ流量と逆向き流量を"
                    "更新します）。")
        # Bellman-Ford builtins assumed while writing a
        # relaxation loop (compiler169): bellman_ford/
        # relax_edges/negative_cycle/dijkstra were bare
        # TH057 (shortest_path/relax already explain
        # themselves in the Floyd context).
        if word in ("bellman_ford", "relax_edges",
                    "negative_cycle", "dijkstra"):
            return (f"組み込み関数 `{word}` はありません。"
                    "最短路は while ループで"
                    "書いてください（距離・辺の始点・"
                    "終点・重みは tape の要素の int "
                    "dist[v] / eu[e] / ev[e] / ew[e]、"
                    "負閉路の有無・緩和回数は int 変数。"
                    "全辺を頂点数-1回緩和し、もう1回"
                    "緩和できれば負閉路があります。"
                    "負の辺があるとき Dijkstra 法は"
                    "使えません）。")
        # Viterbi builtins assumed while writing a
        # decoding loop (compiler170): viterbi/
        # forward_backward/baum_welch/
        # most_likely_path were bare TH057 (decode
        # already explains itself in the Huffman
        # context).
        if word in ("viterbi", "forward_backward",
                    "baum_welch", "most_likely_path"):
            return (f"組み込み関数 `{word}` はありません。"
                    "Viterbi復号は while ループで"
                    "書いてください（初期・遷移・出力"
                    "スコア・観測列・dp表・逆ポインタ"
                    "は tape の要素の int dp[t * 3 + cur]"
                    " / bp[t * 3 + cur]、最良の状態・"
                    "スコアは int 変数。各時刻・状態で"
                    "前状態の最大を取り、末尾から"
                    "逆ポインタをたどって状態列を"
                    "復元します。確率の積は対数スコア"
                    "の和に整数化してください）。")
        # A* builtins assumed while writing a grid
        # search (compiler171): astar/a_star/heuristic/
        # manhattan/find_path were bare TH057
        # (shortest_path already explains itself in the
        # Floyd context).
        if word in ("astar", "a_star", "heuristic",
                    "manhattan", "find_path"):
            return (f"組み込み関数 `{word}` はありません。"
                    "A*探索は while ループで"
                    "書いてください（地形コスト・"
                    "gスコア・親・open/closed状態は "
                    "tape の要素の int gscore[v] / "
                    "state[v]、展開数は int 変数。"
                    "ヒューリスティックは添字から"
                    "マンハッタン距離で計算し、"
                    "f = g + h が最小の open 要素を"
                    "走査で選んで展開します）。")
        # Manacher builtins assumed while writing a
        # radius loop (compiler172): manacher/
        # palindrome/is_palindrome/longest_palindrome/
        # palindromic_radius/radius/
        # expand_around_center/center_expand were bare
        # TH057.
        if word in ("manacher", "palindrome",
                    "is_palindrome", "longest_palindrome",
                    "palindromic_radius", "radius",
                    "expand_around_center",
                    "center_expand"):
            return (f"組み込み関数 `{word}` はありません。"
                    "Manacher法は while ループで"
                    "書いてください（文字コード・"
                    "奇数中心の半径 d1・偶数中心の半径 "
                    "d2 は tape の要素の int s[i] / "
                    "d1[i] / d2[i]、中心・最長回文の"
                    "長さ・開始位置は int 変数。"
                    "既知の右端 l / r の内側では鏡像の"
                    "半径を流用し、s[i - k] と "
                    "s[i + k] を比べて展開します）。")
        # Fenwick builtins assumed while writing a
        # BIT loop (compiler173): fenwick/prefix_sum/
        # range_sum/point_update/lowbit/find_kth/add/
        # update/query were bare TH057 (sum already
        # explains itself).
        if word in ("fenwick", "prefix_sum",
                    "range_sum", "point_update",
                    "lowbit", "find_kth", "add",
                    "update", "query"):
            return (f"組み込み関数 `{word}` はありません。"
                    "Fenwick木は while ループで"
                    "書いてください（元の配列・bit配列・"
                    "累積和は tape の要素の int bit[j]、"
                    "合計・区間和・k番目の位置は int "
                    "変数。点更新は1始まりの添字を "
                    "j += j & (0 - j) で進め、累積和は "
                    "j -= j & (0 - j) で戻して集め、"
                    "区間和は累積和の差、k番目は2の冪の "
                    "step を半分にしながら "
                    "bit[idx + step] と比べます）。")
        # Minimax builtins assumed while writing a
        # game-tree search (compiler174, system A):
        # minimax/alpha_beta/negamax/best_move/
        # evaluate/winner/game_over/legal_moves/
        # make_move/undo_move/tic_tac_toe were bare
        # TH057.
        _C174_A_BUILTINS = (
            "minimax", "alpha_beta", "negamax",
            "best_move", "evaluate", "winner",
            "game_over", "legal_moves", "make_move",
            "undo_move", "tic_tac_toe")
        if word in _C174_A_BUILTINS:
            return (f"組み込み関数 `{word}` はありません。"
                    "minimax探索は while ループで"
                    "書いてください（盤面・勝ち筋・"
                    "手ごとの評価値は tape の要素の "
                    "int board[i] / vals[i]、最良手・"
                    "評価値・探索ノード数は int 変数。"
                    "空きマスを走査して着手し、勝敗を"
                    "判定したら戻し、相手の手では"
                    "最小・自分の手では最大を取ります。"
                    "alpha-beta枝刈りも alpha / beta の "
                    "int 変数で同じ形です）。")
        # Tarjan builtins assumed while writing an
        # SCC search (compiler175, system A): tarjan/
        # scc/strongly_connected_components/kosaraju/
        # lowlink/dfs/strongconnect/find_scc/
        # components were bare TH057.
        _C175_A_BUILTINS = (
            "tarjan", "scc",
            "strongly_connected_components",
            "kosaraju", "lowlink", "dfs",
            "strongconnect", "find_scc",
            "components")
        if word in _C175_A_BUILTINS:
            return (f"組み込み関数 `{word}` はありません。"
                    "Tarjan法は while ループで"
                    "書いてください（隣接リスト・"
                    "発見時刻・lowlink・スタック上"
                    "フラグ・成分番号・明示DFS"
                    "フレームは tape の要素の int "
                    "disc[v] / low[v]、時刻カウンタ・"
                    "スタック先端・成分数は int 変数。"
                    "明示スタックでDFSし、辺先が"
                    "未発見なら降り、スタック上なら "
                    "low を発見時刻で下げ、"
                    "low[v] == disc[v] で成分を"
                    "切り出します。Kosaraju法も"
                    "帰りがけ順と逆辺の走査で"
                    "同じ形です）。")
        if word == "Anchor":
            return ("`Anchor(...)` セレクタはありません。辺は "
                    "Contour[i].Extremes.Left / .Bottom 等"
                    "（iは0始まりの輪郭番号）で拘束して"
                    "ください。")
    if code in ("TH005", "TH010", "TH057") and source:
        # Did-you-mean against the source's own declarations.
        # TH010/TH057 point at the offending name; TH005 points
        # at the enclosing statement, so its name comes from the
        # Tokens.<name> chain on the line (compiler131 real-use:
        # cuont/doubleit/Tokens.stme all had the intended
        # declaration in the same source and got no candidate).
        declared = _declared_names(source)
        if code == "TH005":
            candidates = declared["tokens"]
            names = re.findall(r"\bTokens\.([A-Za-z_]\w*)", text)
            offending = next((n for n in names
                              if n not in candidates), None)
            kind = "トークン"
        elif code == "TH057":
            candidates = declared["fns"]
            offending = _word_at(text, column)
            kind = "関数"
        else:
            candidates = declared["variables"]
            offending = _word_at(text, column)
            kind = "変数"
        if offending and offending not in _RESERVED_WORDS:
            fix = _close(offending, candidates)
            if not fix and code == "TH010":
                fix = _close(offending, _SELECTOR_HEADS +
                             ["ppem", "raw_pt"])
            if fix:
                return (f"`{offending}` という{kind}は宣言されて"
                        f"いません。もしかして `{fix}` ですか。")
    if code == "TH051":
        # Only the word at the diagnostic column: scanning the
        # whole line suggested `px` for the variable name `x` in
        # `var x: integr` instead of `int` for `integr`.
        w = _word_at(text, column)
        if w == "void":
            return ("`void` 型はありません。値を返さない関数は"
                    "戻り値型の宣言（-> 型）自体を省略し、値を"
                    "返す関数は `-> int` のように実在の型を"
                    "書いてください。")
        # Types from other languages (compiler135 real-use:
        # direction/state variables for Langton's ant).  uint
        # used to did-you-mean to int with no word that the
        # signedness/width choice does not exist.
        if w in ("char", "string", "str"):
            return (f"`{w}` 型はありません。1文字は int の"
                    "コード（例: 65）で持ち、文字列リテラルは "
                    "glyph(\"...\") 等の名前指定だけに使えます。")
        if w in ("uint", "unsigned", "long", "short", "byte",
                 "u8", "u16", "u32", "i32", "i64",
                 # compiler163 handoff: i8 / i16 / sbyte /
                 # usize were bare TH051.
                 "i8", "i16", "sbyte", "usize",
                 # compiler164 handoff: u64 was bare TH051.
                 "u64",
                 # compiler165 handoff: isize / u128 / i128 /
                 # size_t / ptrdiff_t / intptr_t / uintptr_t
                 # were bare TH051.
                 "isize", "u128", "i128", "size_t",
                 "ptrdiff_t", "intptr_t", "uintptr_t",
                 # compiler166 handoff: signed / signedInt /
                 # unsignedInt / ubyte were bare TH051.
                 "signed", "signedInt", "unsignedInt",
                 "ubyte"):
            return (f"`{w}` 型はありません。整数は符号付き"
                    "32ビットの int だけです。")
        if w in ("dsu", "disjoint_set", "union_find",
                 "DisjointSet", "UnionFind"):
            return (f"`{w}` 型はありません。素集合は親配列の "
                    "tape で表してください（例: "
                    "tape<int, 7> parent;）。")
        # compiler163 handoff: any / object / PX / float64 /
        # f64 / f16 / half were bare TH051.
        # compiler164 handoff: never / unknown / num /
        # angle / pt / rem / Px / INT were bare TH051.
        # compiler166 handoff: rect / offset / table /
        # record / tuple / map / set / dict / hash /
        # reference were bare TH051.
        if w in ("any", "object", "never", "unknown",
                 "rect", "offset", "table", "record",
                 "tuple", "map", "set", "dict", "hash",
                 "reference"):
            return (f"`{w}` 型はありません。値は int / bool / "
                    "px / funits のいずれかで宣言してください。")
        # compiler167 handoff: color / colour / colourType /
        # colorType / palette / gradient / opacity / alpha /
        # channel / rgb / rgba / hsl / brightness /
        # contrast / saturation / hue / shade were bare
        # TH051.
        if w in ("color", "colour", "colourType",
                 "colorType", "palette", "gradient",
                 "opacity", "alpha", "channel", "rgb",
                 "rgba", "hsl", "brightness", "contrast",
                 "saturation", "hue", "shade"):
            return (f"`{w}` 型はありません。色の型はなく、"
                    "値は int / bool / px / funits の"
                    "いずれかで宣言してください。")
        # compiler167 handoff: dynamic / variantType /
        # generic / template / parameterised / nullable /
        # optional / maybe / either / resultType / future /
        # promise / taskType / threadType / handle /
        # referenceType / valueType were bare TH051.
        if w in ("dynamic", "variantType", "generic",
                 "template", "parameterised", "nullable",
                 "optional", "maybe", "either",
                 "resultType", "future", "promise",
                 "taskType", "threadType", "handle",
                 "referenceType", "valueType"):
            return (f"`{w}` 型はありません。値は int / bool / "
                    "px / funits のいずれかで宣言して"
                    "ください。")
        # compiler168 handoff: glyphType / outlineType /
        # contourType / anchorType / componentType /
        # layerType / segmentType / curveType / lineType /
        # fontType / tableType / recordType / tupleType /
        # arrayType / listType / setType were bare TH051.
        if w in ("glyphType", "outlineType", "contourType",
                 "anchorType", "componentType", "layerType",
                 "segmentType", "curveType", "lineType",
                 "fontType", "tableType", "recordType",
                 "tupleType", "arrayType", "listType",
                 "setType"):
            return (f"`{w}` 型はありません。値は int / bool / "
                    "px / funits のいずれかで宣言して"
                    "ください。")
        # compiler169 handoff: metricType / metricsType /
        # kernType / kerningType / stemType / zoneType /
        # guideType / hintType / pointType / nodeType /
        # edgeType / pathType / unitType / numberType /
        # stringType / axisType were bare TH051.
        if w in ("metricType", "metricsType", "kernType",
                 "kerningType", "stemType", "zoneType",
                 "guideType", "hintType", "pointType",
                 "nodeType", "edgeType", "pathType",
                 "unitType", "numberType", "stringType",
                 "axisType"):
            return (f"`{w}` 型はありません。値は int / bool / "
                    "px / funits のいずれかで宣言して"
                    "ください。")
        # compiler170 handoff: renderType / hintingType /
        # compositeType / advanceType / bearingType /
        # spacingType / gridType / snapType / deltaType /
        # ppemType / cvtType / storageType /
        # functionType / glyphNameType / unicodeType /
        # lengthType were bare TH051.
        if w in ("renderType", "hintingType",
                 "compositeType", "advanceType",
                 "bearingType", "spacingType",
                 "gridType", "snapType", "deltaType",
                 "ppemType", "cvtType", "storageType",
                 "functionType", "glyphNameType",
                 "unicodeType", "lengthType"):
            return (f"`{w}` 型はありません。値は int / bool / "
                    "px / funits のいずれかで宣言して"
                    "ください。")
        # compiler171 handoff: barType / pairType /
        # tokenType / pixelType / sizeType / scaleType /
        # offsetType / positionType / coordinateType /
        # directionType / modeType / styleType /
        # weightType / widthType / heightType / nameType /
        # charType / indexType / countType / ratioType /
        # angleType / shapeType were bare TH051.
        if w in ("barType", "pairType", "tokenType",
                 "pixelType", "sizeType", "scaleType",
                 "offsetType", "positionType",
                 "coordinateType", "directionType",
                 "modeType", "styleType", "weightType",
                 "widthType", "heightType", "nameType",
                 "charType", "indexType", "countType",
                 "ratioType", "angleType", "shapeType"):
            return (f"`{w}` 型はありません。値は int / bool / "
                    "px / funits のいずれかで宣言して"
                    "ください。")
        # compiler172 handoff: duration / index and the
        # capitalised Int32 / Float64 / String / Boolean /
        # Integer / Number / Real / Decimal / Char / Byte /
        # Short / Long / UInt / Float / Double / Int64 /
        # Int16 / Float32 were bare TH051.
        if w in ("duration", "index", "Int32", "Float64",
                 "String", "Boolean", "Integer", "Number",
                 "Real", "Decimal", "Char", "Byte",
                 "Short", "Long", "UInt", "Float",
                 "Double", "Int64", "Int16", "Float32"):
            return (f"`{w}` 型はありません。値は int / bool / "
                    "px / funits のいずれかで宣言して"
                    "ください。")
        if w in ("PX", "Px"):
            return (f"`{w}` 型はありません。変位の型は"
                    "小文字の px です。")
        if w == "INT":
            return ("`INT` 型はありません。整数の型は"
                    "小文字の int です。")
        # compiler165 handoff: ratio / fraction /
        # fixed16_16 / degrees / radian / quaternion /
        # FUNITS were bare TH051.
        if w in ("ratio", "fraction"):
            return (f"`{w}` 型はありません。割合は int の"
                    "固定小数点か px の変位量で書いて"
                    "ください。")
        if w == "fixed16_16":
            return ("`fixed16_16` 型はありません。計算は int"
                    "（固定小数点として使う）、変位は px、"
                    "フォント単位は funits で書いてください。")
        if w in ("degrees", "radian"):
            return (f"`{w}` 型はありません。角度の型はなく、"
                    "計算は int、変位は px、フォント単位は "
                    "funits で書いてください。")
        if w == "quaternion":
            return ("`quaternion` 型はありません。値は int / "
                    "bool / px / funits のいずれかで宣言して"
                    "ください。")
        if w == "FUNITS":
            return ("`FUNITS` 型はありません。フォント単位の"
                    "型は小文字の funits です。")
        if w == "num":
            return ("`num` 型はありません。計算は int、"
                    "変位は px、フォント単位は funits で"
                    "書いてください。")
        if w in ("angle", "pt", "rem"):
            return (f"`{w}` 型はありません。角度・ポイント・"
                    "相対単位の型はなく、計算は int、変位は "
                    "px、フォント単位は funits で書いて"
                    "ください。")
        if w in ("float", "double", "real", "float64", "f64",
                 "f16", "half"):
            return (f"`{w}` 型はありません。計算は int"
                    "（固定小数点として使う）、変位は px、"
                    "フォント単位は funits で書いてください。")
        # pixel / F26Dot6 / number type guesses (compiler158
        # handoff): bare TH051 with no real type named.
        if w in ("pixel", "pixels", "F26Dot6"):
            return (f"`{w}` 型はありません。ピクセル量は "
                    "px 型です（例: var d: px = 0.5.px;）。")
        if w == "number":
            return ("`number` 型はありません。計算は int、"
                    "変位は px、フォント単位は funits で"
                    "書いてください。")
        # em type guess (compiler159 handoff): bare TH051,
        # although int32 / units already did-you-mean.
        if w == "em":
            return ("`em` 型はありません。フォント単位は "
                    "funits、変位は px、計算は int で書いて"
                    "ください。")
        # More type guesses (compiler160 handoff): length /
        # decimal / fixed / F2Dot14 / float32 / word / text /
        # auto were bare TH051, same family as em above.
        if w == "length":
            return ("`length` 型はありません。フォント単位は "
                    "funits、変位は px、計算は int で書いて"
                    "ください。")
        if w in ("decimal", "fixed", "F2Dot14", "float32"):
            return (f"`{w}` 型はありません。浮動小数・固定"
                    "小数型はなく、計算は int、フォント単位は "
                    "funits、変位は px で書いてください。")
        if w == "word":
            return ("`word` 型はありません。整数は int で"
                    "書いてください。")
        if w == "text":
            return ("`text` 型はありません。文字列型はなく、"
                    "文字列リテラルは glyph(\"...\") 等の"
                    "名前指定だけに使えます。")
        if w == "auto":
            return ("`auto` 型はありません。型を書くか、"
                    "型注釈自体を省略してください"
                    "（例: var x = 1;）。")
        # More type guesses (compiler161 handoff): size /
        # dimension / coordinate / FWord / UFWord / scalar
        # were bare TH051, same family as length / auto above.
        if w in ("size", "dimension"):
            return (f"`{w}` 型はありません。寸法はフォント"
                    "単位なら funits、変位は px、計算は int "
                    "で書いてください。")
        if w == "coordinate":
            return ("`coordinate` 型はありません。座標型は"
                    "なく、軸ごとに int / funits / px で書いて"
                    "ください。")
        if w in ("FWord", "UFWord"):
            return (f"`{w}` 型はありません。フォント単位は "
                    "funits で書いてください。")
        if w == "scalar":
            return ("`scalar` 型はありません。計算は int、"
                    "フォント単位は funits、変位は px で書いて"
                    "ください。")
        if w in ("complex", "Complex"):
            return (f"`{w}` 型はありません。複素数は実部と"
                    "虚部を固定小数点の int の組で持ちます"
                    "（例: var x: int = 0; var y: int = 0;）。")
        if w in ("board", "Board", "chessboard",
                 "Chessboard", "queens", "Queens"):
            return (f"`{w}` 型はありません。盤面は行ごとの"
                    "列番号を tape の要素で持ちます（例: "
                    "tape<int, 8> col; として col[row]）。")
        if w in ("neuron", "Neuron", "perceptron",
                 "Perceptron", "tensor", "Tensor",
                 "matrix", "Matrix", "model", "Model",
                 "dataset", "Dataset", "vector", "Vector",
                 "weights", "Weights"):
            return (f"`{w}` 型はありません。重みとバイアスは"
                    " tape の要素で持ちます（例: "
                    "tape<int, 3> w; として w[2] が"
                    "バイアス、学習データは tape の区画へ"
                    "平坦化）。")
        if w in ("tree", "Tree", "node", "Node", "heap",
                 "Heap", "codebook", "frequency",
                 "huffman", "Huffman", "leaf"):
            return (f"`{w}` 型はありません。節点は tape の"
                    "添字、重み・親・左右の子は別々の "
                    "tape の要素で持ちます（例: "
                    "tape<int, 11> weight; として "
                    "weight[node] が頻度）。")
        if w in ("crc16", "crc32", "crc", "checksum",
                 "polynomial", "digest", "register",
                 "octet"):
            return (f"`{w}` 型はありません。剰余レジスタは "
                    "int 変数、生成多項式と初期値は int "
                    "定数、入力バイトは tape の要素の int "
                    "コードで持ちます（例: var crc: int = "
                    "65535;）。")
        if w in ("rsa", "prime", "keypair", "bigint",
                 "bignum", "modulus", "ciphertext",
                 "plaintext", "public_key", "private_key",
                 "key"):
            return (f"`{w}` 型はありません。素数・法・"
                    "指数・鍵・平文・暗号文は int 定数／"
                    "変数で持ちます（例: var n: int = "
                    "3233;）。多倍長整数型は無く int は"
                    "符号付き32ビットです。")
        if w in ("random", "rng", "prng", "seed",
                 "shuffle", "deck", "card", "generator",
                 "state"):
            return (f"`{w}` 型はありません。種・状態は "
                    "int 変数、山札は tape の要素で持ち、"
                    "次の値は fpgm 内 fn で計算します"
                    "（例: var s: int = 44257; "
                    "tape<int, 8> deck;）。真の乱数源は"
                    "ありません。")
        if w in ("quicksort", "sort", "stack", "pivot",
                 "partition", "array", "list"):
            return (f"`{w}` 型はありません。対象列と"
                    "未処理区間のスタックは tape の要素、"
                    "ピボットとスタックポインタは int 変数で"
                    "持ちます（例: tape<int, 10> a; "
                    "tape<int, 20> st; var sp: int = 0;）。"
                    "再帰はありません。")
        if w in ("heapsort", "heap_sort", "sift",
                 "siftdown", "heapify", "maxheap",
                 "minheap", "priorityqueue"):
            return (f"`{w}` 型はありません。対象列は tape "
                    "の要素そのもの、根・子・親は添字計算"
                    "（a[0] / a[2 * i + 1] / "
                    "a[2 * i + 2] / a[(i - 1) / 2]）、"
                    "現在の節点と範囲の末尾は int 変数で"
                    "持ちます（例: tape<int, 10> a; "
                    "var root: int = 0;）。再帰は"
                    "ありません。")
        if w in ("mergesort", "merge_sort", "msort",
                 "stable_sort", "merge", "auxiliary",
                 "buffer", "run"):
            return (f"`{w}` 型はありません。対象列と"
                    "補助配列は tape の要素、区間の幅と "
                    "lo / mid / hi の境界は int 変数で"
                    "持ちます（例: tape<int, 10> a; "
                    "tape<int, 10> tmp; "
                    "var width: int = 1;）。再帰は"
                    "ありません。")
        if w in ("radix", "radix_sort", "counting",
                 "counting_sort", "bucket", "bucket_sort",
                 "digit", "pass", "histogram"):
            return (f"`{w}` 型はありません。対象列・"
                    "出力先・度数表は tape の要素、桁・"
                    "パス・指数は int 変数で持ちます（例: "
                    "tape<int, 8> a; tape<int, 10> cnt; "
                    "var exp: int = 1;）。")
        if w in ("floyd", "floyd_warshall", "warshall",
                 "graph", "distance", "vertex", "edge",
                 "path", "adjacency", "relax"):
            return (f"`{w}` 型はありません。距離行列は"
                    "1次元へ平坦化した tape の要素、"
                    "頂点・経由点・辺の端点は int 変数で"
                    "持ちます（例: tape<int, 25> d; "
                    "として d[i * 5 + j]）。")
        # Sieve types (compiler159): var x: sieve /
        # composite / bitset etc. were bare TH051.
        if w in ("sieve", "primes", "composite",
                 "multiple", "divisor", "factor",
                 "eratosthenes", "bitset",
                 "boolean_array"):
            return (f"`{w}` 型はありません。合成数表は "
                    "tape の要素の 0/1、素数・倍数・"
                    "約数は int 変数で持ちます（例: "
                    "tape<int, 101> c; として "
                    "c[m] = 1; が倍数の印）。")
        # Image-convolution types (compiler160):
        # var x: image / kernel / convolution /
        # sobel / grayscale / bitmap / filter etc.
        # were bare TH051 (pixel already explains
        # itself as the px quantity).
        if w in ("image", "kernel", "convolution",
                 "sobel", "grayscale", "bitmap",
                 "filter", "canvas", "framebuffer",
                 "blur", "sharpen", "edge_map"):
            return (f"`{w}` 型はありません。画素は "
                    "tape の要素の int（輝度）、"
                    "カーネルと出力先も別の tape、"
                    "座標・幅は int 変数で持ちます"
                    "（例: tape<int, 25> img; として "
                    "img[y * 5 + x]）。")
        # Base64 types (compiler161): var x: base64 /
        # bytes / ascii / alphabet / sextet / encoding /
        # b64 / codepoint / unicode were bare TH051
        # (byte/string/char/text already explain
        # themselves above).
        if w in ("base64", "bytes", "ascii", "alphabet",
                 "sextet", "encoding", "b64",
                 "codepoint", "unicode"):
            return (f"`{w}` 型はありません。入力バイト・"
                    "6ビット値・出力文字コードは tape の"
                    "要素の int、パディング個数は int "
                    "変数で持ちます（例: "
                    "tape<int, 8> data; として data[i]）。"
                    "文字列リテラルは glyph(\"...\") 等の"
                    "名前指定だけに使えます。")
        # Run-length types (compiler162): var x: rle /
        # runs / runlength / compress / compression /
        # packed / pair / pairs / symbol / symbols /
        # count / counts / repeats / sequence / repeat
        # were bare TH051 (run already explains itself
        # in the mergesort context above, repeat as a
        # declaration; pair is a keyword and never
        # reaches TH051).
        if w in ("rle", "runs", "runlength", "compress",
                 "compression", "packed",
                 "pairs", "symbol", "symbols", "count",
                 "counts", "repeats", "sequence",
                 "repeat"):
            return (f"`{w}` 型はありません。入力記号・"
                    "連続回数・出力記号は tape の要素の "
                    "int、ランの個数は int 変数で"
                    "持ちます（例: tape<int, 10> data; "
                    "tape<int, 4> counts; として "
                    "counts[r]）。")
        # Varint types (compiler163): var x: varint /
        # leb128 / uleb128 / sleb128 / zigzag /
        # continuation / payload / chunk / encoded
        # were bare TH051 (varint did-you-meaned to
        # int; byte/bytes already explain themselves
        # in the Base64 context above).
        if w in ("varint", "leb128", "uleb128",
                 "sleb128", "zigzag", "continuation",
                 "payload", "chunk", "encoded"):
            return (f"`{w}` 型はありません。元の値・"
                    "符号化バイト・復号値は tape の要素の "
                    "int、符号化後の長さは int 変数で"
                    "持ちます（例: tape<int, 13> "
                    "encoded; として encoded[pos]）。")
        # UTF-8 types (compiler164): var x: utf8 /
        # utf_8 / utf16 / utf32 / code_point /
        # surrogate / rune / char32 / lead_byte /
        # trail_byte were bare TH051 (codepoint/
        # unicode/encoding already explain themselves
        # in the Base64 context above, scalar as a
        # plain int quantity).
        if w in ("utf8", "utf_8", "utf16", "utf32",
                 "code_point", "surrogate", "rune",
                 "char32", "lead_byte", "trail_byte"):
            return (f"`{w}` 型はありません。"
                    "コードポイント・符号化バイト・"
                    "復号値は tape の要素の int、"
                    "符号化後の長さは int 変数で"
                    "持ちます（例: tape<int, 13> "
                    "encoded; として encoded[pos]）。"
                    "文字列リテラルは glyph(\"...\") 等の"
                    "名前指定だけに使えます。")
        # Hamming types (compiler165): var x: hamming /
        # codeword / parity / syndrome / ecc /
        # data_bits / parity_bit were bare TH051, and
        # bit/bits did-you-meaned to int/funits
        # (checksum already explains itself in the
        # CRC context above).
        if w in ("hamming", "codeword", "parity",
                 "syndrome", "ecc", "bit", "bits",
                 "data_bits", "parity_bit"):
            return (f"`{w}` 型はありません。"
                    "データビット・符号語・訂正後は "
                    "tape の要素の int、パリティ・"
                    "シンドロームは int 変数で"
                    "持ちます（例: tape<int, 7> code; "
                    "として code[i]）。")
        # Topological-sort types (compiler166):
        # var x: topological / toposort / topo_sort /
        # dag / indegree / vertices / dependency /
        # dependencies / prerequisite /
        # prerequisites / kahn were bare TH051
        # (vertex/adjacency already explain
        # themselves in the graph context above).
        if w in ("topological", "toposort", "topo_sort",
                 "dag", "indegree", "vertices",
                 "dependency", "dependencies",
                 "prerequisite", "prerequisites",
                 "kahn"):
            return (f"`{w}` 型はありません。"
                    "辺・入次数・順序・キューは tape の"
                    "要素の int、頂点・処理済み数は int "
                    "変数で持ちます（例: tape<int, 7> "
                    "indeg; として indeg[v]）。")
        # LIS types (compiler167): var x: lis /
        # subsequence / patience / tails / predecessor
        # were bare TH051.
        if w in ("lis", "subsequence", "patience",
                 "tails", "predecessor"):
            return (f"`{w}` 型はありません。"
                    "入力列・dp表・前任者・部分列は tape の"
                    "要素の int、最良の添字・長さは int "
                    "変数で持ちます（例: tape<int, 16> "
                    "dp; として dp[i]）。")
        # Max-flow types (compiler168): var x: max_flow /
        # flow / residual / capacity / source / sink
        # were bare TH051.
        if w in ("max_flow", "flow", "residual",
                 "capacity", "source", "sink"):
            return (f"`{w}` 型はありません。"
                    "容量・流量・親・キューは tape の"
                    "要素の int、始点・終点・総流量・"
                    "ボトルネックは int 変数で"
                    "持ちます（例: tape<int, 36> cap; "
                    "として cap[u * 6 + v]）。")
        # Bellman-Ford types (compiler169): var x:
        # bellman_ford / shortest_path / negative_cycle /
        # weight were bare TH051 (distance/edge already
        # explain themselves in the Floyd context).
        if w in ("bellman_ford", "shortest_path",
                 "negative_cycle", "weight"):
            return (f"`{w}` 型はありません。"
                    "距離・辺の端点・重みは tape の"
                    "要素の int、負閉路の有無は int "
                    "変数で持ちます（例: tape<int, 5> "
                    "dist; として dist[v]）。")
        # Viterbi types (compiler170): var x:
        # viterbi / hmm / emission / transition /
        # observation / probability /
        # log_probability were bare TH051 (state
        # already explains itself in the shuffle
        # context).
        if w in ("viterbi", "hmm", "emission",
                 "transition", "observation",
                 "probability", "log_probability"):
            return (f"`{w}` 型はありません。"
                    "初期・遷移・出力スコア（対数確率"
                    "の整数化）・観測列・dp表・"
                    "逆ポインタは tape の要素の int、"
                    "最良の状態・スコアは int 変数で"
                    "持ちます（例: tape<int, 18> dp; "
                    "として dp[t * 3 + cur]）。")
        # A* types (compiler171): var x: astar /
        # heuristic / open_list / closed_list / grid /
        # cost were bare TH051 (node already explains
        # itself in the Huffman context).
        if w in ("astar", "heuristic", "open_list",
                 "closed_list", "grid", "cost"):
            return (f"`{w}` 型はありません。"
                    "地形コスト・gスコア・親・"
                    "open/closed状態は tape の要素の "
                    "int、展開数は int 変数で"
                    "持ちます（例: tape<int, 35> "
                    "gscore; として gscore[v]）。")
        # Manacher types (compiler172): var x:
        # manacher / palindrome / radius / radii /
        # center / substring were bare TH051 (string /
        # char already explain themselves).
        if w in ("manacher", "palindrome", "radius",
                 "radii", "center", "substring"):
            return (f"`{w}` 型はありません。"
                    "文字コード・奇数中心の半径 d1・"
                    "偶数中心の半径 d2 は tape の"
                    "要素の int、中心・最長回文の"
                    "長さ・開始位置は int 変数で"
                    "持ちます（例: tape<int, 12> d1; "
                    "として d1[i]）。")
        # Fenwick types (compiler173): var x:
        # fenwick / prefix_sum / lowbit / range_sum
        # were bare TH051 (bit/tree already explain
        # themselves in the Hamming / Huffman
        # contexts).
        if w in ("fenwick", "prefix_sum", "lowbit",
                 "range_sum"):
            return (f"`{w}` 型はありません。"
                    "元の配列・bit配列・累積和は tape の"
                    "要素の int、合計・区間和・k番目の"
                    "位置は int 変数で持ちます（例: "
                    "tape<int, 13> bit; として bit[j]）。")
        # Minimax types (compiler174, system A): var x:
        # minimax / alpha_beta / best_move / negamax /
        # evaluation / game_tree were bare TH051
        # (board already explains itself in the
        # 8-queens context).
        _C174_A_TYPES = (
            "minimax", "alpha_beta", "best_move",
            "negamax", "evaluation", "game_tree")
        if w in _C174_A_TYPES:
            return (f"`{w}` 型はありません。"
                    "盤面・勝ち筋・手ごとの評価値は "
                    "tape の要素の int、最良手・"
                    "評価値・alpha / beta・探索"
                    "ノード数は int 変数で持ちます"
                    "（例: tape<int, 9> board; "
                    "tape<int, 9> vals; として "
                    "board[i] / vals[i]）。")
        # Tarjan types (compiler175, system A): var x:
        # tarjan / scc / lowlink / component /
        # kosaraju / discovery_time / on_stack were
        # bare TH051.
        _C175_A_TYPES = (
            "tarjan", "scc", "lowlink", "component",
            "kosaraju", "discovery_time", "on_stack")
        if w in _C175_A_TYPES:
            return (f"`{w}` 型はありません。"
                    "隣接リスト・発見時刻・lowlink・"
                    "スタック上フラグ・成分番号・"
                    "明示DFSフレームは tape の要素の "
                    "int、時刻カウンタ・スタック"
                    "先端・成分数は int 変数で"
                    "持ちます（例: tape<int, 9> disc; "
                    "tape<int, 9> low; として "
                    "disc[v] / low[v]）。")
        # compiler162 handoff: F2DOT14 / Fixed / Tag / dword /
        # percent / f32 were bare TH051.
        if w in ("F2DOT14", "Fixed"):
            return (f"`{w}` 型はありません。計算は int"
                    "（固定小数点として使う）、フォント単位は "
                    "funits、変位は px で書いてください。")
        if w == "Tag":
            return ("`Tag` 型はありません。1文字は int の"
                    "コードで持ち、名前は glyph(\"...\") 等の"
                    "文字列リテラルで書いてください。")
        if w == "dword":
            return ("`dword` 型はありません。整数は符号付き"
                    "32ビットの int だけです。")
        if w == "percent":
            return ("`percent` 型はありません。割合は int の"
                    "固定小数点か px の変位量で書いて"
                    "ください。")
        if w == "f32":
            return ("`f32` 型はありません。計算は int"
                    "（固定小数点として使う）、変位は px、"
                    "フォント単位は funits で書いてください。")
        if w and w not in _TYPE_NAMES:
            fix = _close(w, _TYPE_NAMES)
            if fix:
                return f"`{w}` は既知の型ではありません。もしかして `{fix}` ですか。"
    if code == "TH012":
        w = _word_at(text, column)
        if w and w not in _UNSAFE_FLAGS:
            fix = _close(w, _UNSAFE_FLAGS)
            if fix:
                return (f"unsafe フラグ `{w}` は未知です。"
                        f"もしかして `{fix}` ですか。")
    if code == "TH066":
        # dp[i][c] two-dimensional indexing (compiler143
        # knapsack DP table): bare TH066, although the
        # comma form dp[i, c] already explains flattening.
        if re.search(r"\]\s*\[", text):
            return ("2次元インデックス `dp[i][c]` は"
                    "ありません。1次元 tape を平坦化して"
                    "ください（例: tape<int, 66> dp; "
                    "dp[i * 11 + c]。11 は列数です）。")
    if code == "TH059":
        m = re.search(r"\.(toPx|toInt|toFunits|toString|"
                      r"toFloat)\s*\(", text)
        if m:
            target = {"toPx": "px", "toInt": "int",
                      "toFunits": "funits"}.get(m.group(1))
            if target:
                return (f"`.{m.group(1)}()` 変換はありません。"
                        f"`cast<{target}>(...)` と書いて"
                        "ください。")
            return (f"`.{m.group(1)}()` はありません。"
                    "文字列型自体が無く、数値はそのまま"
                    "計算に使ってください。")
        # tape length member guesses (compiler135 real-use:
        # counting black cells on the ant grid).
        m = re.search(r"\b([A-Za-z_]\w*)\."
                      r"(size|count|capacity|len)\b", text)
        if m and source and re.search(
                r"\btape\s*<[^>]*>\s+" + re.escape(m.group(1))
                + r"\b", source):
            return (f"tape `{m.group(1)}` の長さは "
                    f"`{m.group(1)}.length` で読めます"
                    f"（`.{m.group(2)}` はありません）。")
    if code == "TH023":
        # Chained comparison 0 <= idx < 41 (compiler140
        # Josephus wrap check): reported as a unit-type
        # mismatch, although no units are involved.
        if re.search(r"(?:<=|>=|<|>)\s*[A-Za-z_]\w*\s*"
                     r"(?:<=|>=|<|>)", text):
            return ("比較の連鎖（0 <= idx < 41 の形）は"
                    "ありません。`0 <= idx && idx < 41` の"
                    "ように && でつないでください。")
        # compiler170 handoff: frames compared with px /
        # funits / bool got the px/funits hint, which
        # never mentions frames (misguiding).
        if re.search(r"\.frames\b", text):
            return ("比較の両辺の型が合いません。frames は "
                    "frames 同士（例: 7.frames == 7.frames、"
                    "0 との比較も可）で比べてください。"
                    "px / funits / bool とは比べられません。")
        # compiler169 handoff: unit/bool comparisons
        # (px == funits / px != funits / px < funits /
        # funits == px / bool == int / funits > px /
        # px >= funits / bool != int / int < bool /
        # px == true) were bare TH023.
        if re.search(r"\.px\b|\.funits\b|\btrue\b"
                     r"|\bfalse\b", text):
            return ("比較の両辺の型が合いません。px 同士・"
                    "funits 同士・int 同士・bool 同士で"
                    "比べてください（単位の変換は "
                    "cast<funits>(...) / cast<px>(...) で"
                    "明示します）。")
    if code == "TH038":
        # compiler170 handoff: frames == nonzero int
        # (both orders) were bare TH038.
        if re.search(r"\.frames\b", text):
            return ("frames と比べられる素の整数は 0 だけ"
                    "です。0 以外と比べるなら両辺を frames "
                    "に揃えてください"
                    "（例: 7.frames == 7.frames）。")
        # compiler169 handoff: int == px / int == funits /
        # px == 1 / funits == 1 were bare TH038.
        if re.search(r"\.px\b|\.funits\b", text):
            return ("単位型と比べられる素の整数は 0 だけ"
                    "です。0 以外と比べるなら両辺を同じ"
                    "単位型に揃えてください"
                    "（例: 8.px == 2.px、"
                    "80.funits == 40.funits）。")
    if code == "TH026":
        # compiler169 handoff: self compose, mutual compose
        # and a 3-cycle were bare TH026.
        m = re.search(r"\bcompose\s*\(\s*\"([^\"]*)\"",
                      text)
        if m:
            return (f"compose(\"{m.group(1)}\") が循環して"
                    "います。成分グリフは自分自身や、"
                    "辿ると自分へ戻るグリフにはできません。"
                    "循環のどこか1か所を外し、依存を"
                    "一方向にしてください。")
    if code == "TH024":
        # !cell to flip an int cell (compiler135 real-use):
        # ! is bool-only, the flip is arithmetic.
        if re.search(r"!(?!=)", text):
            return ("`!` は bool 専用で、int の反転には"
                    "使えません。0/1 の反転は `1 - x` か "
                    "`x ^= 1;` で書いてください。")
    if code == "TH103":
        # tape<tape<...>> grid (compiler135 real-use).
        if re.search(r"\btape\s*<\s*tape\s*<", text):
            return ("tape の要素型に tape は使えません。"
                    "2次元は1次元に平坦化してください"
                    "（例: tape<int, 225> grid; "
                    "grid[y * 15 + x]）。")
        m = re.search(r"\btape\s*<\s*([A-Za-z_]\w*)", text)
        if m:
            return (f"tape の要素型 `{m.group(1)}` は使え"
                    "ません。要素型は int / px / funits / "
                    "bool 等のスカラ型だけです。")
    if code == "TH020":
        m = re.search(r"\bfn\s+([A-Za-z_]\w*)\s*\(", text)
        if m:
            return (f"関数 `{m.group(1)}` に return しない"
                    "制御パスがあります（if の中だけで return "
                    "している形が典型です）。else 側や関数末尾"
                    "にも return を追加してください。")
    if code == "TH016":
        # Selector methods have fixed arity and no overloads:
        # AlignToGrid(1.px) / ShiftX(a, b) read as a generic
        # count mismatch (compiler134 real-use).
        m = re.search(r"\.(AlignToGrid|Touch)\s*\(\s*[^)\s]",
                      text)
        if m:
            return (f"`{m.group(1)}()` は引数を取りません。"
                    "量を指定して動かすなら ShiftX(0.5.px) / "
                    "ShiftY(0.5.px) を別文で使ってください。")
        # compiler163 handoff: Baseline.Shift() was bare
        # TH016.  Shift(amount) itself is valid, so only
        # the empty-argument form gets this hint.
        if re.search(r"\.Shift\s*\(\s*\)", text):
            return ("`Shift()` には変位量が1つ要ります"
                    "（例: Shift(0.5.px)）。軸を明示するなら "
                    "ShiftX(...) / ShiftY(...) で、向きは量の"
                    "符号で表してください。")
        m = re.search(r"\.(ShiftX|ShiftY|Shift)\s*\(([^)]*)\)",
                      text)
        if m and "," in m.group(2):
            return (f"`{m.group(1)}` の引数は変位量1つだけ"
                    "です（例: ShiftX(0.5.px)）。XとYの両方は "
                    "ShiftX と ShiftY を別文で書いてください。")
    if code == "TH025" and source:
        # Name the tape and its length: t[4] against
        # tape<int, 4> t used to leave the user counting the
        # declaration themselves (compiler134 real-use).
        m = re.search(r"\b([A-Za-z_]\w*)\s*\[\s*(-?\d+)\s*\]",
                      text)
        if m:
            decl = re.search(r"\btape\s*<[^,>]+,\s*(\d+)\s*>\s+"
                             + re.escape(m.group(1)) + r"\b",
                             source)
            if decl:
                n = int(decl.group(1))
                if int(m.group(2)) < 0:
                    return (f"tape `{m.group(1)}` の添字は "
                            f"0..{n - 1} で、負の添字"
                            "（末尾から数える指定）は"
                            "ありません。最後の要素は "
                            f"`{m.group(1)}[{m.group(1)}.length"
                            " - 1]` と書いてください。")
                return (f"tape `{m.group(1)}` の長さは {n} で、"
                        f"添字は 0..{n - 1} です"
                        f"（{m.group(2)} は範囲外）。長くするなら"
                        f" tape<型, {n}> の {n} を増やして"
                        "ください。")
    if code == "TH029":
        # var x: float = 1.5 is reported at the literal, and
        # "add .px" misleads: there is no float type at all
        # (compiler134 real-use).
        m = re.search(r":\s*(float|double|real)\b", text) \
            or re.search(r"\b(float|double|real)\s+"
                         r"[A-Za-z_]\w*\s*=", text)
        if m:
            return (f"`{m.group(1)}` 型はありません。計算は "
                    "int（固定小数点として使う）、変位は px、"
                    "フォント単位は funits で書いてください"
                    "（例: var x: px = 1.5.px;）。")
    if code == "TH063":
        m = re.search(r"\b(advance|lsb|rsb)\s*=\s*(-\d+)",
                      text)
        if m and m.group(1) == "advance":
            return ("metrics の advance は負にできません"
                    "（0以上の funits です。例: "
                    "advance = 1400.funits;）。左へ寄せたい"
                    "場合は lsb の調整を検討してください。")
    if code == "TH068":
        # The b/d/p/q shape that led here: Width.ConstrainTo on
        # the stem plus Extremes.Left.AlignToGrid on the same
        # stem edge are two different static constraints on one
        # vertex/axis (compiler134, Liberation Serif Italic b).
        return ("同じ頂点・同じ軸に異なる静的拘束が重なって"
                "います。よくある形は、ステムの "
                "Width.ConstrainTo(Tokens.…) と同じ辺への "
                "Extremes.Left / AlignToGrid の併記です。"
                "どちらか一方を外してください（同じ拘束の"
                "重複そのものは競合しません）。複合グリフの"
                "構成頂点が重なっている場合も同じ診断に"
                "なります。")
    if code == "TH016" and source:
        # add2(1) against fn add2(a, b): the generic hint made
        # the user recount both sides (compiler132).
        call = _word_at(text, column)
        decl = re.search(r"\bfn\s+" + re.escape(call or "") +
                         r"\s*\(([^)]*)\)", source) if call else None
        m = re.search(re.escape(call or "") + r"\s*\(([^()]*)\)",
                      text[column - 1:]) if call and column else None
        if decl and m:
            want = len([x for x in decl.group(1).split(",")
                        if x.strip()])
            got = len([x for x in m.group(1).split(",")
                       if x.strip()])
            if want != got:
                return (f"`{call}` は引数{want}個の関数ですが、"
                        f"この呼び出しは{got}個です。宣言"
                        f"（fn {call}({decl.group(1).strip()}))に"
                        "合わせてください。")
    if code == "TH021":
        # The old pattern required "fn name(...) {" so a bare
        # return in fn f() -> int { return; } got no hint at
        # all (compiler136 real-use).
        m = re.search(r"\bfn\s+([A-Za-z_]\w*)\s*\([^)]*\)"
                      r"\s*(->\s*[A-Za-z_]\w*)?\s*\{", text)
        if m and m.group(2):
            return (f"関数 `{m.group(1)}` は戻り値型 "
                    f"`{m.group(2)[2:].strip()}` を宣言している"
                    "ため、return には値が要ります"
                    "（return 式; の形です）。値を返さないなら"
                    "戻り値型の宣言自体を省略してください"
                    "（void型はありません）。")
        if m:
            return (f"関数 `{m.group(1)}` は戻り値型が省略されて"
                    "いるため値を返せません。返すなら "
                    f"fn {m.group(1)}(...) -> int のように戻り値型"
                    "を宣言してください（void型はありません）。")
    if code == "TH028":
        # compose("HH") with glyph("H") declared got no
        # candidate and no concrete hint, unlike TH033
        # (compiler152 system B handoff).  The diagnostic
        # lands on the compose word; scan the balanced
        # argument list from there (offsets @(x, y) nest
        # parentheses) so multiline and later components
        # are seen too.
        names = []
        if source and line and column:
            lines = source.split("\n")
            if line <= len(lines):
                offset = sum(len(ln) + 1
                             for ln in lines[:line - 1]) \
                    + max(column - 1, 0)
                seg = source[offset:offset + 4096]
                m = re.match(r"compose\s*\(", seg)
                if m:
                    depth = 0
                    in_str = False
                    esc = False
                    for i in range(m.end() - 1, len(seg)):
                        ch = seg[i]
                        if in_str:
                            if esc:
                                esc = False
                            elif ch == "\\":
                                esc = True
                            elif ch == '"':
                                in_str = False
                        elif ch == '"':
                            in_str = True
                        elif ch == "(":
                            depth += 1
                        elif ch == ")":
                            depth -= 1
                            if depth == 0:
                                names = re.findall(
                                    r'"((?:[^"\\]|\\.)*)"',
                                    seg[m.end():i])
                                break
        if not names:
            names = re.findall(r'"([^"]*)"', text)
        declared = _declared_glyphs(source) if source else []
        if "" in names:
            # compiler162 handoff: empty compose name was
            # worded as not-found, not as empty.
            return ("グリフ名が空です。文字そのものか post 名で"
                    "書いてください（例: compose(\"H\")）。")
        for name in names:
            if name not in declared:
                # compiler154 handoff: a case-only difference
                # (compose("h") with glyph("H") declared) is
                # invisible to _close (ratio 0 for one letter)
                # and got no candidate, although glyph names
                # are case-sensitive.
                fix = _close(name, declared) or next(
                    (d for d in declared
                     if d.lower() == name.lower()), None)
                if fix:
                    extra = ("名前の前後の空白は取り除かれず"
                             "別名として扱われます。"
                             if name != name.strip() else "")
                    if fix.lower() == name.lower() \
                            and fix != name:
                        extra += ("グリフ名の大文字・小文字は"
                                  "区別されます。")
                    return (f"成分グリフ `{name}` は宣言されて"
                            f"いません。もしかして `{fix}` "
                            "ですか。" + extra)
        missing = [n for n in names if n not in declared]
        if missing:
            listed = "・".join(f"`{n}`" for n in missing)
            extra = ("名前の前後の空白は取り除かれず別名と"
                     "して扱われます。"
                     if any(n != n.strip() for n in missing)
                     else "")
            return (f"成分グリフ {listed} がフォント内に"
                    "ありません。compose の名前は、同じ"
                    "ソースで glyph(\"...\") 宣言したグリフ"
                    "（Modify では入力フォント内グリフ）で"
                    "なければなりません。宣言を追加するか"
                    "綴りを確認してください。" + extra)
        return ("compose の名前は、同じソースで "
                "glyph(\"...\") 宣言したグリフ（Modify では"
                "入力フォント内グリフ）でなければなりません。"
                "宣言を追加するか綴りを確認してください。")
    if code in ("TH033", "TH042") and source:
        # metrics("Hh") / pair("H", "Hh") with glyph("H") declared
        # in the same source got no candidate (compiler132).
        declared = _declared_glyphs(source)
        names = re.findall(r'"([^"]*)"', text)
        # compiler154 handoff: TH042 reports at 1:1, so when
        # the first line is a glyph declaration the line text
        # holds that glyph's (declared) name and no candidate
        # or concrete hint appeared, although the offending
        # metrics("...") name is in the source.  Fall back to
        # the source's metrics names when the line yields no
        # undeclared name.  A case-only difference (metrics
        # ("h") vs glyph("H")) also gets a candidate now,
        # as in TH028 above.
        if code == "TH042" and not any(
                n not in declared for n in names):
            names = re.findall(r'\bmetrics\(\s*"([^"]*)"',
                               source)
        if "" in names:
            # compiler162 handoff: empty metrics/kerning name
            # was worded as not-found, not as empty.
            _ex = ('metrics("H")' if code == "TH042"
                   else 'pair("H", "A")')
            return ("グリフ名が空です。文字そのものか post 名で"
                    f"書いてください（例: {_ex}）。")
        for name in names:
            if name not in declared:
                # compiler157 handoff: metrics("hh") against
                # glyph("H") got no candidate although "HH" /
                # "Hh" / "hH" did, because the case-sensitive
                # close-match sees no shared letter.  A name
                # that is one declared single letter repeated
                # in lower case is the same typo shape.
                fix = _close(name, declared) or next(
                    (d for d in declared
                     if d.lower() == name.lower()
                     or (len(d) == 1 and len(name) > 1
                         and name == d.lower() * len(name))),
                    None)
                if fix:
                    extra = ("グリフ名の大文字・小文字は"
                             "区別されます。"
                             if fix.lower() == name.lower()
                             and fix != name else "")
                    return (f"グリフ `{name}` は宣言されていません。"
                            f"もしかして `{fix}` ですか。"
                            + extra)
        # pair("Z", "7") before/without glyph declarations
        # (compiler135 real-use, Modify Z+7): kerning names
        # must be declared glyphs (or input-font glyphs in
        # Modify), which the generic hint never stated.
        missing = [n for n in names if n not in declared]
        if missing:
            listed = "・".join(f"`{n}`" for n in missing)
            return (f"{listed} は宣言済みグリフにありません。"
                    "kerning / metrics の名前は、同じソースで "
                    "glyph(\"...\") 宣言したグリフ（Modify "
                    "では入力フォント内グリフ）でなければ"
                    "なりません。宣言を追加するか綴りを確認"
                    "してください。")
    if code == "TH032":
        return ("複合グリフ自体ではなく、コンポーネント側の単純"
                "グリフを対象に宣言してください。")
    if code == "TH050":
        # compiler178 F2: a second compose statement in one
        # glyph (diagnostic lands on the compose word) is
        # merged into one statement, component order and
        # offsets kept; generated bytes are unchanged.
        if _word_at(text, column) == "compose":
            return ("同一グリフ内の compose 文は1つだけです。"
                    "成分を順序とオフセットを保ったまま1つの "
                    "compose(\"A\", \"acute\" @(400.funits, "
                    "1550.funits)); へ統合してください"
                    "（統合しても生成バイトは変わりません）。")
        m = re.search(r'glyph\(\s*"([^"]*)"\s*\)', text)
        if m:
            return (f"グリフ `{m.group(1)}` の宣言が重複して"
                    "います。1つの glyph ブロックへ統合して"
                    "ください（同名グリフを分けて書く形は"
                    "ありません）。")
        # compiler163 handoff: duplicate metrics / kerning /
        # tokens / prep / fpgm blocks were bare TH050.  The
        # column-at-block-head guard keeps duplicate pairs /
        # compose on their own paths.
        m = re.match(r"\s*(metrics|kerning|tokens|prep|fpgm)"
                     r"\b", text)
        if m and column and not text[:column - 1].strip():
            return (f"`{m.group(1)}` ブロックの宣言が重複して"
                    "います。1つのブロックへ統合してください"
                    "（同名ブロックを分けて書く形はありません）。")
        # compiler164 handoff: a duplicate metrics item /
        # kerning pair was bare TH050; the diagnostic lands
        # on the second item / pair, so the word at the
        # column inside the block keeps duplicate blocks
        # (above) on their own hint.
        _dup164 = _word_at(text, column)
        if _dup164 in ("advance", "lsb", "rsb") and \
                _inside_named_block(source, line, column,
                                    r"\bmetrics\s*\("):
            return (f"metrics の `{_dup164}` 項目の宣言が"
                    "重複しています。1つに統合してください"
                    "（同じ項目を分けて書く形はありません）。")
        if _dup164 == "pair" and _inside_named_block(
                source, line, column, r"\bkerning\b"):
            return ("kerning の pair の宣言が重複しています。"
                    "1つに統合してください（同じ pair を"
                    "分けて書く形はありません）。")
    if code == "TH107":
        m = re.search(r"\b(?:if|while)\s*\(\s*([A-Za-z_]\w*)\s*\)",
                      text)
        if m:
            return (f"条件は bool でなければならず、`{m.group(1)}`"
                    " の真偽判定はありません。比較で書いて"
                    f"ください（例: if ({m.group(1)} != 0)）。")
        # if (data[0]) / while (i % 2): only the bare-name
        # form above was explained (compiler141 KMP scan).
        m = re.search(r"\b(?:if|while)\s*\(\s*([^()]+?)\s*\)"
                      r"\s*\{", text)
        if m and not re.search(r"==|!=|<=|>=|<|>|&&|\|\||"
                               r"\btrue\b|\bfalse\b",
                               m.group(1)):
            expr = m.group(1).strip()
            return (f"条件は bool でなければならず、`{expr}`"
                    " の真偽判定はありません。比較で書いて"
                    f"ください（例: if ({expr} != 0)）。")
    if code == "TH002":
        # Name the glyph: the diagnostic position is wherever
        # the glyph block ends (a statement, a when arm, the
        # closing brace), so in a multi-glyph source the user
        # had to count blocks to learn which glyph failed
        # (compiler133 real-use, Liberation Sans Italic "a").
        glyph_name = _glyph_at_position(source, line, column)
        prefix = (f"グリフ `{glyph_name}` で未拘束の軸が"
                  "残っています。" if glyph_name else
                  "未拘束の軸が残っています。")
        # Per-contour, not per-glyph: zero/o/eight already had
        # VerticalPair (X) + Baseline (Y) and still failed,
        # because the inner counter contour had no anchor of its
        # own and the curved outer contour's overshoot sits
        # outside the Baseline band (compiler131 real-use on
        # Liberation Serif).  The old hint only said "add the
        # missing axis", which the user had already done.
        return (prefix + "X軸・Y軸の両方に"
                "アンカーが要り、複数輪郭のグリフでは輪郭ごとに"
                "両軸が必要です（Baseline/CapHeight/HorizontalBar "
                "はY軸、VerticalPair はX軸の拘束）。0・o・8 の"
                "ような曲線字形や内側のカウンター輪郭では、"
                "Contour[i].Extremes.Left と "
                "Contour[i].Extremes.Bottom を各輪郭へ付ける形が"
                "確実です。意図的に未拘束でよい場合は "
                "unsafe(IgnoreDof) glyph(\"...\") { ... } の形で"
                "グリフ宣言の前に付けて明示してください。")
    if code == "TH073" and detail:
        if "孤立" in detail or "参照" in detail:
            return ("replace で孤立する参照が残っています。"
                    "--list-references で参照グリフ全件と "
                    "[[modify.glyphs]] へ貼れる対象リストを"
                    "出力して命令除去を明示するか、"
                    "--auto-remove-referencing-glyphs で自動除去を"
                    "明示オプトインするか、keep-append に"
                    "戻してください。")
        if "対象リスト" in detail:
            return ("[[modify.glyphs]] へ宣言グリフを追加するか、"
                    "対象リスト自体を外してください。")
    if code == "TH070" and "CFF" in detail:
        return ("CFF 輪郭（多くの .otf）は変換せず拒否します。"
                "glyf 輪郭を持つ単体 TrueType フォント（.ttf）を"
                "入力してください。拡張子が .ttf でも中身が CFF "
                "のことがあります。")
    if code == "TH070" and "TTC" in detail:
        return ("フォントコレクションはそのままでは使えません。"
                "対象フェイスを単体 TrueType フォント（.ttf）へ"
                "取り出してから入力してください。")
    if code == "TH070" and "WOFF" in detail:
        return ("Web フォント容器はそのままでは使えません。"
                "元の単体 TrueType フォント（.ttf）を"
                "入力してください。")
    if code == "TH070" and "DSIG" in detail:
        return ("署名付きフォントはそのまま改造できません。"
                "DSIG を除去した未署名コピーを入力し、必要なら"
                "出力後に再署名してください。署名数0のダミー "
                "DSIG はそのまま使えます。")
    if code == "TH070" and "unitsPerEm" in detail:
        return ("Standalone の輪郭入力は unitsPerEm 2048 固定で、"
                "黙って換算しません。座標を2048基準へ換算した"
                "輪郭を与えるか、そのフォント自体をヒントする"
                "なら --input-font の Modify を使ってください。")
    if code == "TH070" and "outline JSON is malformed" in detail:
        return ("輪郭 JSON の構文自体が壊れています。末尾の"
                "カンマ・引用符・括弧の対応を確認してください"
                "（スキーマは examples/outline-H.json 参照）。")
    if code == "TH070" and "post 形式" in detail:
        return ("入力フォントの post 名が保存時に黙って"
                "正規化される形のため、そのままでは改造"
                "できません。post 名を直したコピーを入力するか、"
                "別のフォントを使ってください。")
    if code in ("TH071", "TH072"):
        # A glyph("...") declaration on the offending line is the
        # missing target; pointing at [[modify.glyphs]] config
        # (the old hint) sends source-declared users to the wrong
        # place (compiler130 real-use).
        # Prefer the declaration at/after the diagnostic column:
        # several glyphs on one line must not name the first one.
        at = text[column - 1:] if column else text
        m = re.search(r'glyph\(\s*"([^"]*)"\s*\)', at) or \
            re.search(r'glyph\(\s*"([^"]*)"\s*\)', text)
        if m:
            name = m.group(1)
            # uni0057 / U+0057 / W.alt spellings from other
            # font tools (compiler136 real-use, Modify W+4):
            # decode the codepoint form to the glyph spelling
            # that does resolve.
            uni = re.fullmatch(r"(?:uni|U\+)([0-9A-Fa-f]{4,6})",
                               name)
            if uni:
                cp = int(uni.group(1), 16)
                shown = (f"glyph(\"{chr(cp)}\")" if
                         0x21 <= cp <= 0x7E else "cmap の文字")
                return (f"`{name}` 形式のグリフ名は解決され"
                        "ません。post 名か cmap の文字で書いて"
                        f"ください（U+{cp:04X} なら {shown}）。")
            # Digraph guesses for ligature letters
            # (compiler137 Modify: glyph("ss") for ß was
            # generic).  Name the spellings that resolve.
            digraph = {"ss": ("ß", "germandbls"),
                       "oe": ("œ", "oe"), "th": ("þ", "thorn")}
            if name in digraph and name != digraph[name][1]:
                char, post = digraph[name]
                return (f"`{name}` というグリフ名は解決され"
                        f"ません。{char} なら glyph(\"{char}\") "
                        f"か post 名 glyph(\"{post}\") で書いて"
                        "ください。")
            # Currency/Greek alias guesses (compiler138
            # Modify oslash/sterling, OpenSymbol alpha):
            # pound/GBP/o-slash/Greek_alpha were generic.
            alias = {"pound": ("£", "sterling"),
                     "GBP": ("£", "sterling"),
                     "o-slash": ("ø", "oslash"),
                     "slash-o": ("ø", "oslash"),
                     "Greek_alpha": ("α", "alpha"),
                     "Greek_beta": ("β", "beta"),
                     "Greek_pi": ("π", "pi"),
                     "Greek_lambda": ("λ", "lambda"),
                     "Greek_gamma": ("γ", "gamma"),
                     "Yen": ("¥", "yen"),
                     "YenSign": ("¥", "yen"),
                     "yen-sign": ("¥", "yen"),
                     "euro": ("€", "Euro"),
                     "EUR": ("€", "Euro"),
                     "EuroSign": ("€", "Euro"),
                     "euro-sign": ("€", "Euro"),
                     "cents": ("¢", "cent"),
                     "cent-sign": ("¢", "cent"),
                     "section-sign": ("§", "section"),
                     "Section": ("§", "section"),
                     "sect": ("§", "section"),
                     "pilcrow": ("¶", "paragraph"),
                     "paragraph-sign": ("¶", "paragraph"),
                     "Paragraph": ("¶", "paragraph"),
                     "para": ("¶", "paragraph"),
                     "<<": ("«", "guillemotleft"),
                     ">>": ("»", "guillemotright"),
                     "left-guillemet": ("«", "guillemotleft"),
                     "right-guillemet": ("»", "guillemotright"),
                     "guillemetleft": ("«", "guillemotleft"),
                     "guillemetright": ("»", "guillemotright"),
                     "guillemot-left": ("«", "guillemotleft"),
                     "guillemot-right": ("»", "guillemotright"),
                     "pipe": ("|", "bar"),
                     "vertical-bar": ("|", "bar"),
                     "double-dagger": ("‡", "daggerdbl"),
                     "dagger-double": ("‡", "daggerdbl"),
                     "ddagger": ("‡", "daggerdbl"),
                     # Bracket / degree / plus-minus guesses
                     # (compiler141 real-use).
                     "left-paren": ("(", "parenleft"),
                     "open-paren": ("(", "parenleft"),
                     "lparen": ("(", "parenleft"),
                     "paren-left": ("(", "parenleft"),
                     "right-paren": (")", "parenright"),
                     "close-paren": (")", "parenright"),
                     "rparen": (")", "parenright"),
                     "paren-right": (")", "parenright"),
                     "left-bracket": ("[", "bracketleft"),
                     "open-bracket": ("[", "bracketleft"),
                     "lbracket": ("[", "bracketleft"),
                     "bracket-left": ("[", "bracketleft"),
                     "right-bracket": ("]", "bracketright"),
                     "close-bracket": ("]", "bracketright"),
                     "rbracket": ("]", "bracketright"),
                     "bracket-right": ("]", "bracketright"),
                     "left-brace": ("{", "braceleft"),
                     "open-brace": ("{", "braceleft"),
                     "right-brace": ("}", "braceright"),
                     "close-brace": ("}", "braceright"),
                     "degree-sign": ("°", "degree"),
                     "deg": ("°", "degree"),
                     "plus-minus": ("±", "plusminus"),
                     "pm": ("±", "plusminus"),
                     "plusminus-sign": ("±", "plusminus"),
                     # @/#/+/~ and copyright/registered/
                     # trademark guesses (compiler142).
                     "at-sign": ("@", "at"),
                     "at_sign": ("@", "at"),
                     "atsign": ("@", "at"),
                     "hash": ("#", "numbersign"),
                     "number-sign": ("#", "numbersign"),
                     "numbersign-sign": ("#", "numbersign"),
                     "plus-sign": ("+", "plus"),
                     "tilde-sign": ("~", "asciitilde"),
                     "copyright-sign": ("©", "copyright"),
                     "copy": ("©", "copyright"),
                     "(c)": ("©", "copyright"),
                     "circled-c": ("©", "copyright"),
                     "registered-sign": ("®", "registered"),
                     "reg": ("®", "registered"),
                     "(r)": ("®", "registered"),
                     "circled-r": ("®", "registered"),
                     "trade-mark": ("™", "trademark"),
                     "trademark-sign": ("™", "trademark"),
                     "(tm)": ("™", "trademark"),
                     "tm": ("™", "trademark"),
                     # Math-relation / infinity / radical /
                     # multiply guesses (compiler143).
                     "less-equal": ("≤", "lessequal"),
                     "less-than-or-equal": ("≤", "lessequal"),
                     "leq": ("≤", "lessequal"),
                     "le": ("≤", "lessequal"),
                     "<=": ("≤", "lessequal"),
                     "greater-equal": ("≥", "greaterequal"),
                     "greater-than-or-equal":
                         ("≥", "greaterequal"),
                     "geq": ("≥", "greaterequal"),
                     "ge": ("≥", "greaterequal"),
                     ">=": ("≥", "greaterequal"),
                     "not-equal": ("≠", "notequal"),
                     "neq": ("≠", "notequal"),
                     "ne": ("≠", "notequal"),
                     "!=": ("≠", "notequal"),
                     "inf": ("∞", "infinity"),
                     "infinity-sign": ("∞", "infinity"),
                     "sqrt": ("√", "radical"),
                     "root": ("√", "radical"),
                     "radical-sign": ("√", "radical"),
                     "square-root": ("√", "radical"),
                     "times": ("×", "multiply"),
                     "multiply-sign": ("×", "multiply"),
                     "multiplication-sign":
                         ("×", "multiply"),
                     # Arrow / bullet / ellipsis guesses
                     # (compiler144).  middle-dot is the
                     # middot, not the bullet.
                     "left-arrow": ("←", "arrowleft"),
                     "arrow-left": ("←", "arrowleft"),
                     "leftarrow": ("←", "arrowleft"),
                     "<-": ("←", "arrowleft"),
                     "right-arrow": ("→", "arrowright"),
                     "arrow-right": ("→", "arrowright"),
                     "rightarrow": ("→", "arrowright"),
                     "->": ("→", "arrowright"),
                     "up-arrow": ("↑", "arrowup"),
                     "arrow-up": ("↑", "arrowup"),
                     "uparrow": ("↑", "arrowup"),
                     "down-arrow": ("↓", "arrowdown"),
                     "arrow-down": ("↓", "arrowdown"),
                     "downarrow": ("↓", "arrowdown"),
                     "bullet-point": ("•", "bullet"),
                     "middle-dot": ("·", "middot"),
                     "three-dots": ("…", "ellipsis"),
                     "horizontal-ellipsis":
                         ("…", "ellipsis"),
                     "dots": ("…", "ellipsis"),
                     # Music note / accidental guesses
                     # (compiler145).  uni2669 etc. resolve
                     # as post names in the fonts probed.
                     "quarter-note": ("♩", "uni2669"),
                     "quarter_note": ("♩", "uni2669"),
                     "eighth-note": ("♪", "musicalnote"),
                     "musical-note": ("♪", "musicalnote"),
                     "music-note": ("♪", "musicalnote"),
                     "beamed-eighth-notes":
                         ("♫", "musicalnotedbl"),
                     "beamed-sixteenth-notes":
                         ("♬", "uni266C"),
                     "flat-sign": ("♭", "uni266D"),
                     "accidental-flat": ("♭", "uni266D"),
                     "natural-sign": ("♮", "uni266E"),
                     "accidental-natural": ("♮", "uni266E"),
                     "sharp-sign": ("♯", "uni266F"),
                     "accidental-sharp": ("♯", "uni266F"),
                     # Card-suit / math-symbol guesses
                     # (compiler146).  spade/heart/diamond/
                     # club and universal/summation/
                     # existential resolve as post names in
                     # the fonts probed.
                     "black-spade-suit": ("♠", "spade"),
                     "spade-suit": ("♠", "spade"),
                     "black-heart-suit": ("♥", "heart"),
                     "heart-suit": ("♥", "heart"),
                     "black-diamond-suit": ("♦", "diamond"),
                     "black-club-suit": ("♣", "club"),
                     "for-all": ("∀", "universal"),
                     "universal-quantifier":
                         ("∀", "universal"),
                     "summation-sign": ("∑", "summation"),
                     "n-ary-summation": ("∑", "summation"),
                     "exists": ("∃", "existential"),
                     "existential-quantifier":
                         ("∃", "existential"),
                     "there-exists": ("∃", "existential"),
                     # Chess-piece / weather-symbol guesses
                     # (compiler147).  uni2659 etc. resolve
                     # as post names in Noto Sans Symbols2,
                     # sun_black_rays/uni2606 in FreeSans.
                     "white-chess-king": ("♔", "uni2654"),
                     "white-chess-queen": ("♕", "uni2655"),
                     "white-chess-rook": ("♖", "uni2656"),
                     "white-rook": ("♖", "uni2656"),
                     "white-chess-bishop": ("♗", "uni2657"),
                     "white-chess-knight": ("♘", "uni2658"),
                     "white-knight": ("♘", "uni2658"),
                     "chess-knight": ("♘", "uni2658"),
                     "white-chess-pawn": ("♙", "uni2659"),
                     "chess-pawn": ("♙", "uni2659"),
                     "black-chess-king": ("♚", "uni265A"),
                     "black-chess-queen": ("♛", "uni265B"),
                     "black-chess-rook": ("♜", "uni265C"),
                     "black-chess-bishop": ("♝", "uni265D"),
                     "black-chess-knight": ("♞", "uni265E"),
                     "black-chess-pawn": ("♟", "uni265F"),
                     "black-sun-with-rays":
                         ("☀", "sun_black_rays"),
                     "sun": ("☀", "sun_black_rays"),
                     "cloud": ("☁", "uni2601"),
                     "umbrella": ("☂", "uni2602"),
                     "snowman": ("☃", "uni2603"),
                     "black-star": ("★", "uni2605"),
                     "white-star": ("☆", "uni2606"),
                     # Zodiac / flag guesses (compiler148).
                     # uni2648 etc. resolve as post names in
                     # DejaVu Sans, flagblack/flagwhite in
                     # FreeSerif.
                     "aries": ("♈", "uni2648"),
                     "taurus": ("♉", "uni2649"),
                     "gemini": ("♊", "uni264A"),
                     "cancer": ("♋", "uni264B"),
                     "leo": ("♌", "uni264C"),
                     "virgo": ("♍", "uni264D"),
                     "libra": ("♎", "uni264E"),
                     "scorpio": ("♏", "uni264F"),
                     "sagittarius": ("♐", "uni2650"),
                     "capricorn": ("♑", "uni2651"),
                     "aquarius": ("♒", "uni2652"),
                     "pisces": ("♓", "uni2653"),
                     "zodiac-aries": ("♈", "uni2648"),
                     "zodiac-taurus": ("♉", "uni2649"),
                     "zodiac-gemini": ("♊", "uni264A"),
                     "zodiac-cancer": ("♋", "uni264B"),
                     "black-flag": ("⚑", "flagblack"),
                     "flag-black": ("⚑", "flagblack"),
                     "flag": ("⚑", "flagblack"),
                     "white-flag": ("⚐", "flagwhite"),
                     "flag-white": ("⚐", "flagwhite"),
                     # Dice-face / Georgian-letter guesses
                     # (compiler149).  uni2680 etc. resolve
                     # as post names in Noto Sans Symbols2
                     # (FreeSans uses die_1 etc. instead),
                     # uni10D0 etc. in Noto Sans Georgian.
                     "die-1": ("⚀", "uni2680"),
                     "die-2": ("⚁", "uni2681"),
                     "die-3": ("⚂", "uni2682"),
                     "die-4": ("⚃", "uni2683"),
                     "die-5": ("⚄", "uni2684"),
                     "die-6": ("⚅", "uni2685"),
                     "dice-1": ("⚀", "uni2680"),
                     "dice-2": ("⚁", "uni2681"),
                     "dice-3": ("⚂", "uni2682"),
                     "dice-4": ("⚃", "uni2683"),
                     "dice-5": ("⚄", "uni2684"),
                     "dice-6": ("⚅", "uni2685"),
                     "die-one": ("⚀", "uni2680"),
                     "die-face-1": ("⚀", "uni2680"),
                     "dice-face-1": ("⚀", "uni2680"),
                     "face-1": ("⚀", "uni2680"),
                     "die_1": ("⚀", "uni2680"),
                     "ani": ("ა", "uni10D0"),
                     "bani": ("ბ", "uni10D1"),
                     "gani": ("გ", "uni10D2"),
                     "doni": ("დ", "uni10D3"),
                     "eni": ("ე", "uni10D4"),
                     "vini": ("ვ", "uni10D5"),
                     "zeni": ("ზ", "uni10D6"),
                     "tani": ("თ", "uni10D7"),
                     "ini": ("ი", "uni10D8"),
                     "kani": ("კ", "uni10D9"),
                     "georgian-ani": ("ა", "uni10D0"),
                     "mkhedruli-ani": ("ა", "uni10D0"),
                     "georgian-a": ("ა", "uni10D0"),
                     # Runic / Armenian / Glagolitic letter
                     # guesses (compiler150).  uni16A0 etc.
                     # resolve as post names in Noto Sans
                     # Runic, uni0531/uni0561 etc. in Noto
                     # Sans Armenian, uni2C00 etc. in Noto
                     # Sans Glagolitic.
                     "fehu": ("ᚠ", "uni16A0"),
                     "feoh": ("ᚠ", "uni16A0"),
                     "uruz": ("ᚢ", "uni16A2"),
                     "thurisaz": ("ᚦ", "uni16A6"),
                     "ansuz": ("ᚨ", "uni16A8"),
                     "rune-fehu": ("ᚠ", "uni16A0"),
                     "runic-fehu": ("ᚠ", "uni16A0"),
                     "ayb": ("Ա", "uni0531"),
                     "ben": ("Բ", "uni0532"),
                     "gim": ("Գ", "uni0533"),
                     "small-ayb": ("ա", "uni0561"),
                     "small-ben": ("բ", "uni0562"),
                     "small-gim": ("գ", "uni0563"),
                     "armenian-ayb": ("Ա", "uni0531"),
                     "armenian-small-ayb": ("ա", "uni0561"),
                     "azu": ("Ⰰ", "uni2C00"),
                     "buky": ("Ⰱ", "uni2C01"),
                     "vede": ("Ⰲ", "uni2C02"),
                     "glagolitic-azu": ("Ⰰ", "uni2C00"),
                     # Ogham / Coptic letter guesses
                     # (compiler151).  uni1681 etc. resolve
                     # as post names in Noto Sans Ogham,
                     # uni2C80/uni2C81 etc. in Noto Sans
                     # Coptic.
                     "beith": ("ᚁ", "uni1681"),
                     "luis": ("ᚂ", "uni1682"),
                     "fearn": ("ᚃ", "uni1683"),
                     "sail": ("ᚄ", "uni1684"),
                     "nion": ("ᚅ", "uni1685"),
                     "ogham-beith": ("ᚁ", "uni1681"),
                     "alfa": ("Ⲁ", "uni2C80"),
                     "small-alfa": ("ⲁ", "uni2C81"),
                     "coptic-alfa": ("Ⲁ", "uni2C80"),
                     "coptic-small-alfa": ("ⲁ", "uni2C81"),
                     "vida": ("Ⲃ", "uni2C82"),
                     "small-vida": ("ⲃ", "uni2C83"),
                     "coptic-vida": ("Ⲃ", "uni2C82"),
                     "dalda": ("Ⲇ", "uni2C86"),
                     "small-dalda": ("ⲇ", "uni2C87"),
                     # Phoenician / Tifinagh letter
                     # guesses (compiler152).  u10900
                     # etc. resolve as post names in
                     # Noto Sans Phoenician, uni2D30 etc.
                     # in Noto Sans Tifinagh.  Bare "bet"
                     # is left out (also a Hebrew letter
                     # name); phoenician-bet is decoded.
                     "alf": ("\U00010900", "u10900"),
                     "gaml": ("\U00010902", "u10902"),
                     "delt": ("\U00010903", "u10903"),
                     "phoenician-alf": ("\U00010900",
                                        "u10900"),
                     "phoenician-bet": ("\U00010901",
                                        "u10901"),
                     "phoenician-gaml": ("\U00010902",
                                         "u10902"),
                     "phoenician-delt": ("\U00010903",
                                         "u10903"),
                     "ya": ("ⴰ", "uni2D30"),
                     "yab": ("ⴱ", "uni2D31"),
                     "yag": ("ⴳ", "uni2D33"),
                     "yad": ("ⴷ", "uni2D37"),
                     "yaz": ("ⵣ", "uni2D63"),
                     "tifinagh-ya": ("ⴰ", "uni2D30"),
                     "tifinagh-yaz": ("ⵣ", "uni2D63"),
                     # Gothic / Lycian / Cherokee letter
                     # guesses (compiler153).  u10330 etc.
                     # resolve as post names in Noto Sans
                     # Gothic, u10280 etc. in Noto Sans
                     # Lycian, uni13A0 etc. in Noto Sans
                     # Cherokee.  Bare "ga"/"ka" are left
                     # out (also kana romanisation and
                     # other scripts' syllable names).
                     "ahsa": ("\U00010330", "u10330"),
                     "bairkan": ("\U00010331", "u10331"),
                     "giba": ("\U00010332", "u10332"),
                     "dags": ("\U00010333", "u10333"),
                     "gothic-ahsa": ("\U00010330",
                                     "u10330"),
                     "lycian-a": ("\U00010280", "u10280"),
                     "lycian-e": ("\U00010281", "u10281"),
                     "lycian-b": ("\U00010282", "u10282"),
                     "lycian-bh": ("\U00010283", "u10283"),
                     "lycian-g": ("\U00010284", "u10284"),
                     "cherokee-a": ("Ꭰ", "uni13A0"),
                     "cherokee-e": ("Ꭱ", "uni13A1"),
                     "cherokee-i": ("Ꭲ", "uni13A2"),
                     "cherokee-o": ("Ꭳ", "uni13A3"),
                     "syllable-a": ("Ꭰ", "uni13A0"),
                     # Carian / Cypriot letter guesses
                     # (compiler154).  u102A0 etc. resolve
                     # as post names in Noto Sans Carian,
                     # u10800 etc. in Noto Sans Cypriot.
                     # Bare "a"/"pa"/"ta" are left out
                     # (also other scripts' names).
                     "carian-a": ("\U000102a0", "u102A0"),
                     "carian-p2": ("\U000102a1", "u102A1"),
                     "carian-d": ("\U000102a2", "u102A2"),
                     "carian-l": ("\U000102a3", "u102A3"),
                     "cypriot-a": ("\U00010800", "u10800"),
                     "cypriot-e": ("\U00010801", "u10801"),
                     "cypriot-i": ("\U00010802", "u10802"),
                     "cypriot-o": ("\U00010803", "u10803"),
                     "cypriot-pa": ("\U0001081e", "u1081E"),
                     "cypriot-ta": ("\U0001082d", "u1082D"),
                     "syllable-pa": ("\U0001081e",
                                     "u1081E"),
                     # Lydian / Old Italic letter
                     # guesses (compiler155).  u10920
                     # etc. resolve as post names in
                     # Noto Sans Lydian, u10300 etc. in
                     # Noto Sans Old Italic.  Bare
                     # "italic-a" is left out (italic is
                     # also a style name).
                     "lydian-a": ("\U00010920", "u10920"),
                     "lydian-b": ("\U00010921", "u10921"),
                     "lydian-g": ("\U00010922", "u10922"),
                     "lydian-d": ("\U00010923", "u10923"),
                     "lydian-ss": ("\U0001092e",
                                   "u1092E"),
                     "lydian-tt": ("\U00010934",
                                   "u10934"),
                     "lydian-an": ("\U00010935",
                                   "u10935"),
                     "lydian-en": ("\U00010936",
                                   "u10936"),
                     "lydian-ly": ("\U00010937",
                                   "u10937"),
                     "lydian-nn": ("\U00010938",
                                   "u10938"),
                     "lydian-triangular-mark":
                         ("\U0001093f", "u1093F"),
                     "old-italic-a": ("\U00010300",
                                      "u10300"),
                     "old-italic-be": ("\U00010301",
                                       "u10301"),
                     "old-italic-ke": ("\U00010302",
                                       "u10302"),
                     "old-italic-de": ("\U00010303",
                                       "u10303"),
                     "old-italic-the": ("\U00010308",
                                        "u10308"),
                     "old-italic-ye": ("\U0001032d",
                                       "u1032D"),
                     "old-italic-numeral-one":
                         ("\U00010320", "u10320"),
                     "old-italic-numeral-five":
                         ("\U00010321", "u10321"),
                     "old-italic-numeral-ten":
                         ("\U00010322", "u10322"),
                     "old-italic-numeral-fifty":
                         ("\U00010323", "u10323"),
                     "olditalic-a": ("\U00010300",
                                     "u10300"),
                     # Ugaritic / Imperial Aramaic letter
                     # guesses (compiler156).  u10380 etc.
                     # resolve as post names in Noto Sans
                     # Ugaritic, u10840 etc. in Noto Sans
                     # Imperial Aramaic.  Bare "aleph"
                     # already resolves as a post name in
                     # IPA P Gothic and bare "beth" is
                     # also a Hebrew letter name, so
                     # neither is decoded here.
                     "ugaritic-alpa": ("\U00010380",
                                       "u10380"),
                     "ugaritic-beta": ("\U00010381",
                                       "u10381"),
                     "ugaritic-gamla": ("\U00010382",
                                        "u10382"),
                     "ugaritic-kha": ("\U00010383",
                                      "u10383"),
                     "ugaritic-delta": ("\U00010384",
                                        "u10384"),
                     "ugaritic-ho": ("\U00010385",
                                     "u10385"),
                     "ugaritic-wo": ("\U00010386",
                                     "u10386"),
                     "ugaritic-zeta": ("\U00010387",
                                       "u10387"),
                     "ugaritic-hota": ("\U00010388",
                                       "u10388"),
                     "ugaritic-tet": ("\U00010389",
                                      "u10389"),
                     "ugaritic-yod": ("\U0001038a",
                                      "u1038A"),
                     "ugaritic-kaf": ("\U0001038b",
                                      "u1038B"),
                     "ugaritic-shin": ("\U0001038c",
                                       "u1038C"),
                     "ugaritic-lamda": ("\U0001038d",
                                        "u1038D"),
                     "ugaritic-mem": ("\U0001038e",
                                      "u1038E"),
                     "ugaritic-dhal": ("\U0001038f",
                                       "u1038F"),
                     "ugaritic-nun": ("\U00010390",
                                      "u10390"),
                     "ugaritic-zu": ("\U00010391",
                                     "u10391"),
                     "ugaritic-samka": ("\U00010392",
                                        "u10392"),
                     "ugaritic-ain": ("\U00010393",
                                      "u10393"),
                     "ugaritic-pu": ("\U00010394",
                                     "u10394"),
                     "ugaritic-sade": ("\U00010395",
                                       "u10395"),
                     "ugaritic-qopa": ("\U00010396",
                                       "u10396"),
                     "ugaritic-rasha": ("\U00010397",
                                        "u10397"),
                     "ugaritic-thanna": ("\U00010398",
                                         "u10398"),
                     "ugaritic-ghain": ("\U00010399",
                                        "u10399"),
                     "ugaritic-to": ("\U0001039a",
                                     "u1039A"),
                     "ugaritic-i": ("\U0001039b",
                                    "u1039B"),
                     "ugaritic-u": ("\U0001039c",
                                    "u1039C"),
                     "ugaritic-ssu": ("\U0001039d",
                                      "u1039D"),
                     "ugaritic-word-divider":
                         ("\U0001039f", "u1039F"),
                     "ugaritic-letter-alpa":
                         ("\U00010380", "u10380"),
                     "alpa": ("\U00010380", "u10380"),
                     "gamla": ("\U00010382", "u10382"),
                     "qopa": ("\U00010396", "u10396"),
                     "thanna": ("\U00010398", "u10398"),
                     "imperial-aramaic-aleph":
                         ("\U00010840", "u10840"),
                     "imperial-aramaic-beth":
                         ("\U00010841", "u10841"),
                     "imperial-aramaic-gimel":
                         ("\U00010842", "u10842"),
                     "imperial-aramaic-daleth":
                         ("\U00010843", "u10843"),
                     "imperial-aramaic-he":
                         ("\U00010844", "u10844"),
                     "imperial-aramaic-waw":
                         ("\U00010845", "u10845"),
                     "imperial-aramaic-zayin":
                         ("\U00010846", "u10846"),
                     "imperial-aramaic-heth":
                         ("\U00010847", "u10847"),
                     "imperial-aramaic-teth":
                         ("\U00010848", "u10848"),
                     "imperial-aramaic-yodh":
                         ("\U00010849", "u10849"),
                     "imperial-aramaic-kaph":
                         ("\U0001084a", "u1084A"),
                     "imperial-aramaic-lamedh":
                         ("\U0001084b", "u1084B"),
                     "imperial-aramaic-mem":
                         ("\U0001084c", "u1084C"),
                     "imperial-aramaic-nun":
                         ("\U0001084d", "u1084D"),
                     "imperial-aramaic-samekh":
                         ("\U0001084e", "u1084E"),
                     "imperial-aramaic-ayin":
                         ("\U0001084f", "u1084F"),
                     "imperial-aramaic-pe":
                         ("\U00010850", "u10850"),
                     "imperial-aramaic-sadhe":
                         ("\U00010851", "u10851"),
                     "imperial-aramaic-qoph":
                         ("\U00010852", "u10852"),
                     "imperial-aramaic-resh":
                         ("\U00010853", "u10853"),
                     "imperial-aramaic-shin":
                         ("\U00010854", "u10854"),
                     "imperial-aramaic-taw":
                         ("\U00010855", "u10855"),
                     "imperial-aramaic-section-sign":
                         ("\U00010857", "u10857"),
                     "imperial-aramaic-number-one":
                         ("\U00010858", "u10858"),
                     "imperial-aramaic-number-ten":
                         ("\U0001085b", "u1085B"),
                     "aramaic-aleph": ("\U00010840",
                                       "u10840"),
                     "aramaic-beth": ("\U00010841",
                                      "u10841"),
                     "aramaic-taw": ("\U00010855",
                                     "u10855"),
                     # Palmyrene / Nabataean letter
                     # guesses (compiler157).  u10860
                     # etc. resolve as post names in
                     # Noto Sans Palmyrene, u10880 etc.
                     # in Noto Sans Nabataean.  Bare
                     # letter names are shared with
                     # Imperial Aramaic/Hebrew, so only
                     # the script-prefixed forms are
                     # decoded here.
                     "palmyrene-aleph":
                         ("\U00010860", "u10860"),
                     "palmyrene-beth":
                         ("\U00010861", "u10861"),
                     "palmyrene-gimel":
                         ("\U00010862", "u10862"),
                     "palmyrene-daleth":
                         ("\U00010863", "u10863"),
                     "palmyrene-he":
                         ("\U00010864", "u10864"),
                     "palmyrene-waw":
                         ("\U00010865", "u10865"),
                     "palmyrene-zayin":
                         ("\U00010866", "u10866"),
                     "palmyrene-heth":
                         ("\U00010867", "u10867"),
                     "palmyrene-teth":
                         ("\U00010868", "u10868"),
                     "palmyrene-yodh":
                         ("\U00010869", "u10869"),
                     "palmyrene-kaph":
                         ("\U0001086a", "u1086A"),
                     "palmyrene-lamedh":
                         ("\U0001086b", "u1086B"),
                     "palmyrene-mem":
                         ("\U0001086c", "u1086C"),
                     "palmyrene-final-nun":
                         ("\U0001086d", "u1086D"),
                     "palmyrene-nun":
                         ("\U0001086e", "u1086E"),
                     "palmyrene-samekh":
                         ("\U0001086f", "u1086F"),
                     "palmyrene-ayin":
                         ("\U00010870", "u10870"),
                     "palmyrene-pe":
                         ("\U00010871", "u10871"),
                     "palmyrene-sadhe":
                         ("\U00010872", "u10872"),
                     "palmyrene-qoph":
                         ("\U00010873", "u10873"),
                     "palmyrene-resh":
                         ("\U00010874", "u10874"),
                     "palmyrene-shin":
                         ("\U00010875", "u10875"),
                     "palmyrene-taw":
                         ("\U00010876", "u10876"),
                     "palmyrene-left-pointing-fleuron":
                         ("\U00010877", "u10877"),
                     "palmyrene-right-pointing-fleuron":
                         ("\U00010878", "u10878"),
                     "palmyrene-number-one":
                         ("\U00010879", "u10879"),
                     "palmyrene-number-two":
                         ("\U0001087a", "u1087A"),
                     "palmyrene-number-three":
                         ("\U0001087b", "u1087B"),
                     "palmyrene-number-four":
                         ("\U0001087c", "u1087C"),
                     "palmyrene-number-five":
                         ("\U0001087d", "u1087D"),
                     "palmyrene-number-ten":
                         ("\U0001087e", "u1087E"),
                     "palmyrene-number-twenty":
                         ("\U0001087f", "u1087F"),
                     "nabataean-final-aleph":
                         ("\U00010880", "u10880"),
                     "nabataean-aleph":
                         ("\U00010881", "u10881"),
                     "nabataean-final-beth":
                         ("\U00010882", "u10882"),
                     "nabataean-beth":
                         ("\U00010883", "u10883"),
                     "nabataean-gimel":
                         ("\U00010884", "u10884"),
                     "nabataean-daleth":
                         ("\U00010885", "u10885"),
                     "nabataean-final-he":
                         ("\U00010886", "u10886"),
                     "nabataean-he":
                         ("\U00010887", "u10887"),
                     "nabataean-waw":
                         ("\U00010888", "u10888"),
                     "nabataean-zayin":
                         ("\U00010889", "u10889"),
                     "nabataean-heth":
                         ("\U0001088a", "u1088A"),
                     "nabataean-teth":
                         ("\U0001088b", "u1088B"),
                     "nabataean-final-yodh":
                         ("\U0001088c", "u1088C"),
                     "nabataean-yodh":
                         ("\U0001088d", "u1088D"),
                     "nabataean-final-kaph":
                         ("\U0001088e", "u1088E"),
                     "nabataean-kaph":
                         ("\U0001088f", "u1088F"),
                     "nabataean-final-lamedh":
                         ("\U00010890", "u10890"),
                     "nabataean-lamedh":
                         ("\U00010891", "u10891"),
                     "nabataean-final-mem":
                         ("\U00010892", "u10892"),
                     "nabataean-mem":
                         ("\U00010893", "u10893"),
                     "nabataean-final-nun":
                         ("\U00010894", "u10894"),
                     "nabataean-nun":
                         ("\U00010895", "u10895"),
                     "nabataean-samekh":
                         ("\U00010896", "u10896"),
                     "nabataean-ayin":
                         ("\U00010897", "u10897"),
                     "nabataean-pe":
                         ("\U00010898", "u10898"),
                     "nabataean-sadhe":
                         ("\U00010899", "u10899"),
                     "nabataean-qoph":
                         ("\U0001089a", "u1089A"),
                     "nabataean-resh":
                         ("\U0001089b", "u1089B"),
                     "nabataean-final-shin":
                         ("\U0001089c", "u1089C"),
                     "nabataean-shin":
                         ("\U0001089d", "u1089D"),
                     "nabataean-taw":
                         ("\U0001089e", "u1089E"),
                     "nabataean-number-one":
                         ("\U000108a7", "u108A7"),
                     "nabataean-number-two":
                         ("\U000108a8", "u108A8"),
                     "nabataean-number-three":
                         ("\U000108a9", "u108A9"),
                     "nabataean-number-four":
                         ("\U000108aa", "u108AA"),
                     "nabataean-cruciform-number-four":
                         ("\U000108ab", "u108AB"),
                     "nabataean-number-five":
                         ("\U000108ac", "u108AC"),
                     "nabataean-number-ten":
                         ("\U000108ad", "u108AD"),
                     "nabataean-number-twenty":
                         ("\U000108ae", "u108AE"),
                     "nabataean-number-one-hundred":
                         ("\U000108af", "u108AF"),
                     "nabataean-number-hundred":
                         ("\U000108af", "u108AF"),
                     # Hatran / Mandaic letter
                     # guesses (compiler158).
                     # u108E0 etc. resolve as post
                     # names in Noto Sans Hatran,
                     # uni0840 etc. in Noto Sans
                     # Mandaic.  Bare letter names
                     # are shared with Imperial
                     # Aramaic/Hebrew, so only the
                     # script-prefixed forms are
                     # decoded here.
                     "hatran-aleph":
                         ("\U000108e0", "u108E0"),
                     "hatran-beth":
                         ("\U000108e1", "u108E1"),
                     "hatran-gimel":
                         ("\U000108e2", "u108E2"),
                     "hatran-daleth-resh":
                         ("\U000108e3", "u108E3"),
                     "hatran-he":
                         ("\U000108e4", "u108E4"),
                     "hatran-waw":
                         ("\U000108e5", "u108E5"),
                     "hatran-zayn":
                         ("\U000108e6", "u108E6"),
                     "hatran-heth":
                         ("\U000108e7", "u108E7"),
                     "hatran-teth":
                         ("\U000108e8", "u108E8"),
                     "hatran-yodh":
                         ("\U000108e9", "u108E9"),
                     "hatran-kaph":
                         ("\U000108ea", "u108EA"),
                     "hatran-lamedh":
                         ("\U000108eb", "u108EB"),
                     "hatran-mem":
                         ("\U000108ec", "u108EC"),
                     "hatran-nun":
                         ("\U000108ed", "u108ED"),
                     "hatran-samekh":
                         ("\U000108ee", "u108EE"),
                     "hatran-ayn":
                         ("\U000108ef", "u108EF"),
                     "hatran-pe":
                         ("\U000108f0", "u108F0"),
                     "hatran-sadhe":
                         ("\U000108f1", "u108F1"),
                     "hatran-qoph":
                         ("\U000108f2", "u108F2"),
                     "hatran-shin":
                         ("\U000108f4", "u108F4"),
                     "hatran-taw":
                         ("\U000108f5", "u108F5"),
                     "hatran-number-one":
                         ("\U000108fb", "u108FB"),
                     "hatran-number-five":
                         ("\U000108fc", "u108FC"),
                     "hatran-number-ten":
                         ("\U000108fd", "u108FD"),
                     "hatran-number-twenty":
                         ("\U000108fe", "u108FE"),
                     "hatran-number-one-hundred":
                         ("\U000108ff", "u108FF"),
                     "hatran-number-hundred":
                         ("\U000108ff", "u108FF"),
                     "mandaic-halqa":
                         ("\u0840", "uni0840"),
                     "mandaic-ab":
                         ("\u0841", "uni0841"),
                     "mandaic-ag":
                         ("\u0842", "uni0842"),
                     "mandaic-ad":
                         ("\u0843", "uni0843"),
                     "mandaic-ah":
                         ("\u0844", "uni0844"),
                     "mandaic-ushenna":
                         ("\u0845", "uni0845"),
                     "mandaic-az":
                         ("\u0846", "uni0846"),
                     "mandaic-it":
                         ("\u0847", "uni0847"),
                     "mandaic-att":
                         ("\u0848", "uni0848"),
                     "mandaic-aksa":
                         ("\u0849", "uni0849"),
                     "mandaic-ak":
                         ("\u084a", "uni084A"),
                     "mandaic-al":
                         ("\u084b", "uni084B"),
                     "mandaic-am":
                         ("\u084c", "uni084C"),
                     "mandaic-an":
                         ("\u084d", "uni084D"),
                     "mandaic-as":
                         ("\u084e", "uni084E"),
                     "mandaic-in":
                         ("\u084f", "uni084F"),
                     "mandaic-ap":
                         ("\u0850", "uni0850"),
                     "mandaic-asz":
                         ("\u0851", "uni0851"),
                     "mandaic-aq":
                         ("\u0852", "uni0852"),
                     "mandaic-ar":
                         ("\u0853", "uni0853"),
                     "mandaic-ash":
                         ("\u0854", "uni0854"),
                     "mandaic-at":
                         ("\u0855", "uni0855"),
                     "mandaic-dushenna":
                         ("\u0856", "uni0856"),
                     "mandaic-kad":
                         ("\u0857", "uni0857"),
                     "mandaic-ain":
                         ("\u0858", "uni0858"),
                     "mandaic-affrication-mark":
                         ("\u0859", "uni0859"),
                     "mandaic-vocalization-mark":
                         ("\u085a", "uni085A"),
                     "mandaic-gemination-mark":
                         ("\u085b", "uni085B"),
                     "mandaic-punctuation":
                         ("\u085e", "uni085E"),
                     # Samaritan / Old Turkic letter
                     # guesses (compiler159).
                     # uni0800 etc. resolve as post
                     # names in Noto Sans Samaritan,
                     # u10C00 etc. in Noto Sans Old
                     # Turkic.  Bare letter names
                     # are shared with Mandaic/Hebrew
                     # or are plain words (bit/in/it),
                     # so only the script-prefixed
                     # forms are decoded here.
                     "samaritan-alaf":
                         ("\u0800", "uni0800"),
                     "samaritan-bit":
                         ("\u0801", "uni0801"),
                     "samaritan-gaman":
                         ("\u0802", "uni0802"),
                     "samaritan-dalat":
                         ("\u0803", "uni0803"),
                     "samaritan-iy":
                         ("\u0804", "uni0804"),
                     "samaritan-baa":
                         ("\u0805", "uni0805"),
                     "samaritan-zen":
                         ("\u0806", "uni0806"),
                     "samaritan-it":
                         ("\u0807", "uni0807"),
                     "samaritan-tit":
                         ("\u0808", "uni0808"),
                     "samaritan-yut":
                         ("\u0809", "uni0809"),
                     "samaritan-kaaf":
                         ("\u080a", "uni080A"),
                     "samaritan-labat":
                         ("\u080b", "uni080B"),
                     "samaritan-mim":
                         ("\u080c", "uni080C"),
                     "samaritan-nun":
                         ("\u080d", "uni080D"),
                     "samaritan-singaat":
                         ("\u080e", "uni080E"),
                     "samaritan-in":
                         ("\u080f", "uni080F"),
                     "samaritan-fi":
                         ("\u0810", "uni0810"),
                     "samaritan-tsaadiy":
                         ("\u0811", "uni0811"),
                     "samaritan-quf":
                         ("\u0812", "uni0812"),
                     "samaritan-rish":
                         ("\u0813", "uni0813"),
                     "samaritan-shan":
                         ("\u0814", "uni0814"),
                     "samaritan-taaf":
                         ("\u0815", "uni0815"),
                     "samaritan-mark-in":
                         ("\u0816", "uni0816"),
                     "samaritan-mark-in-alaf":
                         ("\u0817", "uni0817"),
                     "samaritan-mark-occlusion":
                         ("\u0818", "uni0818"),
                     "samaritan-mark-dagesh":
                         ("\u0819", "uni0819"),
                     "old-turkic-orkhon-a":
                         ("\U00010c00", "u10C00"),
                     "old-turkic-yenisei-a":
                         ("\U00010c01", "u10C01"),
                     "old-turkic-yenisei-ae":
                         ("\U00010c02", "u10C02"),
                     "old-turkic-orkhon-i":
                         ("\U00010c03", "u10C03"),
                     "old-turkic-yenisei-i":
                         ("\U00010c04", "u10C04"),
                     "old-turkic-yenisei-e":
                         ("\U00010c05", "u10C05"),
                     "old-turkic-orkhon-o":
                         ("\U00010c06", "u10C06"),
                     "old-turkic-orkhon-oe":
                         ("\U00010c07", "u10C07"),
                     "old-turkic-yenisei-oe":
                         ("\U00010c08", "u10C08"),
                     "old-turkic-orkhon-ab":
                         ("\U00010c09", "u10C09"),
                     "old-turkic-yenisei-ab":
                         ("\U00010c0a", "u10C0A"),
                     "old-turkic-orkhon-aeb":
                         ("\U00010c0b", "u10C0B"),
                     "old-turkic-yenisei-aeb":
                         ("\U00010c0c", "u10C0C"),
                     "old-turkic-orkhon-ag":
                         ("\U00010c0d", "u10C0D"),
                     "old-turkic-yenisei-ag":
                         ("\U00010c0e", "u10C0E"),
                     "old-turkic-orkhon-aeg":
                         ("\U00010c0f", "u10C0F"),
                     "old-turkic-yenisei-aeg":
                         ("\U00010c10", "u10C10"),
                     "old-turkic-orkhon-ad":
                         ("\U00010c11", "u10C11"),
                     "old-turkic-yenisei-ad":
                         ("\U00010c12", "u10C12"),
                     "old-turkic-orkhon-aed":
                         ("\U00010c13", "u10C13"),
                     "old-turkic-orkhon-ez":
                         ("\U00010c14", "u10C14"),
                     "old-turkic-yenisei-ez":
                         ("\U00010c15", "u10C15"),
                     "old-turkic-orkhon-ay":
                         ("\U00010c16", "u10C16"),
                     "old-turkic-yenisei-ay":
                         ("\U00010c17", "u10C17"),
                     "old-turkic-orkhon-aey":
                         ("\U00010c18", "u10C18"),
                     "old-turkic-yenisei-aey":
                         ("\U00010c19", "u10C19"),
                     "old-turkic-orkhon-aek":
                         ("\U00010c1a", "u10C1A"),
                     "old-turkic-yenisei-aek":
                         ("\U00010c1b", "u10C1B"),
                     "old-turkic-orkhon-oek":
                         ("\U00010c1c", "u10C1C"),
                     "old-turkic-yenisei-oek":
                         ("\U00010c1d", "u10C1D"),
                     "old-turkic-orkhon-al":
                         ("\U00010c1e", "u10C1E"),
                     "old-turkic-yenisei-al":
                         ("\U00010c1f", "u10C1F"),
                     "old-turkic-orkhon-ael":
                         ("\U00010c20", "u10C20"),
                     "old-turkic-orkhon-elt":
                         ("\U00010c21", "u10C21"),
                     "old-turkic-orkhon-em":
                         ("\U00010c22", "u10C22"),
                     "old-turkic-orkhon-an":
                         ("\U00010c23", "u10C23"),
                     "old-turkic-orkhon-aen":
                         ("\U00010c24", "u10C24"),
                     "old-turkic-yenisei-aen":
                         ("\U00010c25", "u10C25"),
                     "old-turkic-orkhon-ent":
                         ("\U00010c26", "u10C26"),
                     "old-turkic-yenisei-ent":
                         ("\U00010c27", "u10C27"),
                     "old-turkic-orkhon-enc":
                         ("\U00010c28", "u10C28"),
                     "old-turkic-yenisei-enc":
                         ("\U00010c29", "u10C29"),
                     "old-turkic-orkhon-eny":
                         ("\U00010c2a", "u10C2A"),
                     "old-turkic-yenisei-eny":
                         ("\U00010c2b", "u10C2B"),
                     "old-turkic-yenisei-ang":
                         ("\U00010c2c", "u10C2C"),
                     "old-turkic-orkhon-eng":
                         ("\U00010c2d", "u10C2D"),
                     "old-turkic-yenisei-aeng":
                         ("\U00010c2e", "u10C2E"),
                     "old-turkic-orkhon-ep":
                         ("\U00010c2f", "u10C2F"),
                     "old-turkic-orkhon-op":
                         ("\U00010c30", "u10C30"),
                     "old-turkic-orkhon-ic":
                         ("\U00010c31", "u10C31"),
                     "old-turkic-orkhon-ec":
                         ("\U00010c32", "u10C32"),
                     "old-turkic-yenisei-ec":
                         ("\U00010c33", "u10C33"),
                     "old-turkic-orkhon-aq":
                         ("\U00010c34", "u10C34"),
                     "old-turkic-yenisei-aq":
                         ("\U00010c35", "u10C35"),
                     "old-turkic-orkhon-iq":
                         ("\U00010c36", "u10C36"),
                     "old-turkic-yenisei-iq":
                         ("\U00010c37", "u10C37"),
                     "old-turkic-orkhon-oq":
                         ("\U00010c38", "u10C38"),
                     "old-turkic-yenisei-oq":
                         ("\U00010c39", "u10C39"),
                     "old-turkic-orkhon-ar":
                         ("\U00010c3a", "u10C3A"),
                     "old-turkic-yenisei-ar":
                         ("\U00010c3b", "u10C3B"),
                     "old-turkic-orkhon-aer":
                         ("\U00010c3c", "u10C3C"),
                     "old-turkic-orkhon-as":
                         ("\U00010c3d", "u10C3D"),
                     "old-turkic-orkhon-aes":
                         ("\U00010c3e", "u10C3E"),
                     "old-turkic-orkhon-ash":
                         ("\U00010c3f", "u10C3F"),
                     "old-turkic-yenisei-ash":
                         ("\U00010c40", "u10C40"),
                     "old-turkic-orkhon-esh":
                         ("\U00010c41", "u10C41"),
                     "old-turkic-yenisei-esh":
                         ("\U00010c42", "u10C42"),
                     "old-turkic-orkhon-at":
                         ("\U00010c43", "u10C43"),
                     "old-turkic-yenisei-at":
                         ("\U00010c44", "u10C44"),
                     "old-turkic-orkhon-aet":
                         ("\U00010c45", "u10C45"),
                     "old-turkic-yenisei-aet":
                         ("\U00010c46", "u10C46"),
                     "old-turkic-orkhon-ot":
                         ("\U00010c47", "u10C47"),
                     "old-turkic-orkhon-bash":
                         ("\U00010c48", "u10C48"),
                     # Old Permic / Deseret letter
                     # guesses (compiler160).
                     # u10350 etc. resolve as post
                     # names in Noto Sans Old Permic,
                     # uni10400 etc. in Noto Sans
                     # Deseret.  Bare letter names
                     # are shared with other scripts
                     # or plain words, and a bare
                     # deseret-long-i would be
                     # ambiguous between capital and
                     # small, so only the fully
                     # prefixed forms are decoded.
                     "old-permic-an":
                         ("\U00010350", "u10350"),
                     "old-permic-bur":
                         ("\U00010351", "u10351"),
                     "old-permic-gai":
                         ("\U00010352", "u10352"),
                     "old-permic-doi":
                         ("\U00010353", "u10353"),
                     "old-permic-e":
                         ("\U00010354", "u10354"),
                     "old-permic-zhoi":
                         ("\U00010355", "u10355"),
                     "old-permic-dzhoi":
                         ("\U00010356", "u10356"),
                     "old-permic-zata":
                         ("\U00010357", "u10357"),
                     "old-permic-dzita":
                         ("\U00010358", "u10358"),
                     "old-permic-i":
                         ("\U00010359", "u10359"),
                     "old-permic-koke":
                         ("\U0001035a", "u1035A"),
                     "old-permic-lei":
                         ("\U0001035b", "u1035B"),
                     "old-permic-menoe":
                         ("\U0001035c", "u1035C"),
                     "old-permic-nenoe":
                         ("\U0001035d", "u1035D"),
                     "old-permic-vooi":
                         ("\U0001035e", "u1035E"),
                     "old-permic-peei":
                         ("\U0001035f", "u1035F"),
                     "old-permic-rei":
                         ("\U00010360", "u10360"),
                     "old-permic-sii":
                         ("\U00010361", "u10361"),
                     "old-permic-tai":
                         ("\U00010362", "u10362"),
                     "old-permic-u":
                         ("\U00010363", "u10363"),
                     "old-permic-chery":
                         ("\U00010364", "u10364"),
                     "old-permic-shooi":
                         ("\U00010365", "u10365"),
                     "old-permic-shchooi":
                         ("\U00010366", "u10366"),
                     "old-permic-yry":
                         ("\U00010367", "u10367"),
                     "old-permic-yeru":
                         ("\U00010368", "u10368"),
                     "old-permic-o":
                         ("\U00010369", "u10369"),
                     "old-permic-oo":
                         ("\U0001036a", "u1036A"),
                     "old-permic-ef":
                         ("\U0001036b", "u1036B"),
                     "old-permic-ha":
                         ("\U0001036c", "u1036C"),
                     "old-permic-tsiu":
                         ("\U0001036d", "u1036D"),
                     "old-permic-ver":
                         ("\U0001036e", "u1036E"),
                     "old-permic-yer":
                         ("\U0001036f", "u1036F"),
                     "old-permic-yeri":
                         ("\U00010370", "u10370"),
                     "old-permic-yat":
                         ("\U00010371", "u10371"),
                     "old-permic-ie":
                         ("\U00010372", "u10372"),
                     "old-permic-yu":
                         ("\U00010373", "u10373"),
                     "old-permic-ya":
                         ("\U00010374", "u10374"),
                     "old-permic-ia":
                         ("\U00010375", "u10375"),
                     "old-permic-combining-an":
                         ("\U00010376", "u10376"),
                     "old-permic-combining-doi":
                         ("\U00010377", "u10377"),
                     "old-permic-combining-zata":
                         ("\U00010378", "u10378"),
                     "old-permic-combining-nenoe":
                         ("\U00010379", "u10379"),
                     "old-permic-combining-sii":
                         ("\U0001037a", "u1037A"),
                     "deseret-capital-long-i":
                         ("\U00010400", "uni10400"),
                     "deseret-capital-long-e":
                         ("\U00010401", "uni10401"),
                     "deseret-capital-long-a":
                         ("\U00010402", "uni10402"),
                     "deseret-capital-long-ah":
                         ("\U00010403", "uni10403"),
                     "deseret-capital-long-o":
                         ("\U00010404", "uni10404"),
                     "deseret-capital-long-oo":
                         ("\U00010405", "uni10405"),
                     "deseret-capital-short-i":
                         ("\U00010406", "uni10406"),
                     "deseret-capital-short-e":
                         ("\U00010407", "uni10407"),
                     "deseret-capital-short-a":
                         ("\U00010408", "uni10408"),
                     "deseret-capital-short-ah":
                         ("\U00010409", "uni10409"),
                     "deseret-capital-short-o":
                         ("\U0001040a", "uni1040A"),
                     "deseret-capital-short-oo":
                         ("\U0001040b", "uni1040B"),
                     "deseret-capital-ay":
                         ("\U0001040c", "uni1040C"),
                     "deseret-capital-ow":
                         ("\U0001040d", "uni1040D"),
                     "deseret-capital-wu":
                         ("\U0001040e", "uni1040E"),
                     "deseret-capital-yee":
                         ("\U0001040f", "uni1040F"),
                     "deseret-capital-h":
                         ("\U00010410", "uni10410"),
                     "deseret-capital-pee":
                         ("\U00010411", "uni10411"),
                     "deseret-capital-bee":
                         ("\U00010412", "uni10412"),
                     "deseret-capital-tee":
                         ("\U00010413", "uni10413"),
                     "deseret-capital-dee":
                         ("\U00010414", "uni10414"),
                     "deseret-capital-chee":
                         ("\U00010415", "uni10415"),
                     "deseret-capital-jee":
                         ("\U00010416", "uni10416"),
                     "deseret-capital-kay":
                         ("\U00010417", "uni10417"),
                     "deseret-capital-gay":
                         ("\U00010418", "uni10418"),
                     "deseret-capital-ef":
                         ("\U00010419", "uni10419"),
                     "deseret-capital-vee":
                         ("\U0001041a", "uni1041A"),
                     "deseret-capital-eth":
                         ("\U0001041b", "uni1041B"),
                     "deseret-capital-thee":
                         ("\U0001041c", "uni1041C"),
                     "deseret-capital-es":
                         ("\U0001041d", "uni1041D"),
                     "deseret-capital-zee":
                         ("\U0001041e", "uni1041E"),
                     "deseret-capital-esh":
                         ("\U0001041f", "uni1041F"),
                     "deseret-capital-zhee":
                         ("\U00010420", "uni10420"),
                     "deseret-capital-er":
                         ("\U00010421", "uni10421"),
                     "deseret-capital-el":
                         ("\U00010422", "uni10422"),
                     "deseret-capital-em":
                         ("\U00010423", "uni10423"),
                     "deseret-capital-en":
                         ("\U00010424", "uni10424"),
                     "deseret-capital-eng":
                         ("\U00010425", "uni10425"),
                     "deseret-capital-oi":
                         ("\U00010426", "uni10426"),
                     "deseret-capital-ew":
                         ("\U00010427", "uni10427"),
                     "deseret-small-long-i":
                         ("\U00010428", "uni10428"),
                     "deseret-small-long-e":
                         ("\U00010429", "uni10429"),
                     "deseret-small-long-a":
                         ("\U0001042a", "uni1042A"),
                     "deseret-small-long-ah":
                         ("\U0001042b", "uni1042B"),
                     "deseret-small-long-o":
                         ("\U0001042c", "uni1042C"),
                     "deseret-small-long-oo":
                         ("\U0001042d", "uni1042D"),
                     "deseret-small-short-i":
                         ("\U0001042e", "uni1042E"),
                     "deseret-small-short-e":
                         ("\U0001042f", "uni1042F"),
                     "deseret-small-short-a":
                         ("\U00010430", "uni10430"),
                     "deseret-small-short-ah":
                         ("\U00010431", "uni10431"),
                     "deseret-small-short-o":
                         ("\U00010432", "uni10432"),
                     "deseret-small-short-oo":
                         ("\U00010433", "uni10433"),
                     "deseret-small-ay":
                         ("\U00010434", "uni10434"),
                     "deseret-small-ow":
                         ("\U00010435", "uni10435"),
                     "deseret-small-wu":
                         ("\U00010436", "uni10436"),
                     "deseret-small-yee":
                         ("\U00010437", "uni10437"),
                     "deseret-small-h":
                         ("\U00010438", "uni10438"),
                     "deseret-small-pee":
                         ("\U00010439", "uni10439"),
                     "deseret-small-bee":
                         ("\U0001043a", "uni1043A"),
                     "deseret-small-tee":
                         ("\U0001043b", "uni1043B"),
                     "deseret-small-dee":
                         ("\U0001043c", "uni1043C"),
                     "deseret-small-chee":
                         ("\U0001043d", "uni1043D"),
                     "deseret-small-jee":
                         ("\U0001043e", "uni1043E"),
                     "deseret-small-kay":
                         ("\U0001043f", "uni1043F"),
                     "deseret-small-gay":
                         ("\U00010440", "uni10440"),
                     "deseret-small-ef":
                         ("\U00010441", "uni10441"),
                     "deseret-small-vee":
                         ("\U00010442", "uni10442"),
                     "deseret-small-eth":
                         ("\U00010443", "uni10443"),
                     "deseret-small-thee":
                         ("\U00010444", "uni10444"),
                     "deseret-small-es":
                         ("\U00010445", "uni10445"),
                     "deseret-small-zee":
                         ("\U00010446", "uni10446"),
                     "deseret-small-esh":
                         ("\U00010447", "uni10447"),
                     "deseret-small-zhee":
                         ("\U00010448", "uni10448"),
                     "deseret-small-er":
                         ("\U00010449", "uni10449"),
                     "deseret-small-el":
                         ("\U0001044a", "uni1044A"),
                     "deseret-small-em":
                         ("\U0001044b", "uni1044B"),
                     "deseret-small-en":
                         ("\U0001044c", "uni1044C"),
                     "deseret-small-eng":
                         ("\U0001044d", "uni1044D"),
                     "deseret-small-oi":
                         ("\U0001044e", "uni1044E"),
                     "deseret-small-ew":
                         ("\U0001044f", "uni1044F"),
                     # Old South Arabian / Avestan
                     # letter guesses (compiler161).
                     # He/Lamed/etc. resolve as post
                     # names in Noto Sans Old South
                     # Arabian, u10B00 etc. in Noto
                     # Sans Avestan.  Bare letter
                     # names are shared with other
                     # scripts or plain words, so
                     # only the fully prefixed forms
                     # are decoded.
                     "old-south-arabian-he":
                         ("\U00010a60", "He"),
                     "old-south-arabian-lamedh":
                         ("\U00010a61", "Lamed"),
                     "old-south-arabian-heth":
                         ("\U00010a62", "Het"),
                     "old-south-arabian-mem":
                         ("\U00010a63", "Mem"),
                     "old-south-arabian-qoph":
                         ("\U00010a64", "Qof"),
                     "old-south-arabian-waw":
                         ("\U00010a65", "Waw"),
                     "old-south-arabian-shin":
                         ("\U00010a66", "Shin"),
                     "old-south-arabian-resh":
                         ("\U00010a67", "Resh"),
                     "old-south-arabian-beth":
                         ("\U00010a68", "Beth"),
                     "old-south-arabian-taw":
                         ("\U00010a69", "Taw"),
                     "old-south-arabian-sat":
                         ("\U00010a6a", "Sat"),
                     "old-south-arabian-kaph":
                         ("\U00010a6b", "Kaph"),
                     "old-south-arabian-nun":
                         ("\U00010a6c", "Nun"),
                     "old-south-arabian-kheth":
                         ("\U00010a6d", "Kheth"),
                     "old-south-arabian-sadhe":
                         ("\U00010a6e", "Sadhe"),
                     "old-south-arabian-samekh":
                         ("\U00010a6f", "Samekh"),
                     "old-south-arabian-fe":
                         ("\U00010a70", "Fe"),
                     "old-south-arabian-alef":
                         ("\U00010a71", "Aleph"),
                     "old-south-arabian-ayn":
                         ("\U00010a72", "Ain"),
                     "old-south-arabian-dhadhe":
                         ("\U00010a73", "Dhadhe"),
                     "old-south-arabian-gimel":
                         ("\U00010a74", "Gimel"),
                     "old-south-arabian-daleth":
                         ("\U00010a75", "Daleth"),
                     "old-south-arabian-ghayn":
                         ("\U00010a76", "Ghayn"),
                     "old-south-arabian-teth":
                         ("\U00010a77", "Teth"),
                     "old-south-arabian-zayn":
                         ("\U00010a78", "Zayin"),
                     "old-south-arabian-dhaleth":
                         ("\U00010a79", "Dhaleth"),
                     "old-south-arabian-yodh":
                         ("\U00010a7a", "Yeh"),
                     "old-south-arabian-thaw":
                         ("\U00010a7b", "Thaw"),
                     "old-south-arabian-theth":
                         ("\U00010a7c", "Theth"),
                     "old-south-arabian-number-one":
                         ("\U00010a7d", "NumberOne"),
                     "old-south-arabian-number-fifty":
                         ("\U00010a7e", "Number"),
                     "old-south-arabian-numeric-indicator":
                         ("\U00010a7f", "NumberMarker"),
                     "avestan-a":
                         ("\U00010b00", "u10B00"),
                     "avestan-aa":
                         ("\U00010b01", "u10B01"),
                     "avestan-ao":
                         ("\U00010b02", "u10B02"),
                     "avestan-aao":
                         ("\U00010b03", "u10B03"),
                     "avestan-an":
                         ("\U00010b04", "u10B04"),
                     "avestan-aan":
                         ("\U00010b05", "u10B05"),
                     "avestan-ae":
                         ("\U00010b06", "u10B06"),
                     "avestan-aee":
                         ("\U00010b07", "u10B07"),
                     "avestan-e":
                         ("\U00010b08", "u10B08"),
                     "avestan-ee":
                         ("\U00010b09", "u10B09"),
                     "avestan-o":
                         ("\U00010b0a", "u10B0A"),
                     "avestan-oo":
                         ("\U00010b0b", "u10B0B"),
                     "avestan-i":
                         ("\U00010b0c", "u10B0C"),
                     "avestan-ii":
                         ("\U00010b0d", "u10B0D"),
                     "avestan-u":
                         ("\U00010b0e", "u10B0E"),
                     "avestan-uu":
                         ("\U00010b0f", "u10B0F"),
                     "avestan-ke":
                         ("\U00010b10", "u10B10"),
                     "avestan-xe":
                         ("\U00010b11", "u10B11"),
                     "avestan-xye":
                         ("\U00010b12", "u10B12"),
                     "avestan-xve":
                         ("\U00010b13", "u10B13"),
                     "avestan-ge":
                         ("\U00010b14", "u10B14"),
                     "avestan-gge":
                         ("\U00010b15", "u10B15"),
                     "avestan-ghe":
                         ("\U00010b16", "u10B16"),
                     "avestan-ce":
                         ("\U00010b17", "u10B17"),
                     "avestan-je":
                         ("\U00010b18", "u10B18"),
                     "avestan-te":
                         ("\U00010b19", "u10B19"),
                     "avestan-the":
                         ("\U00010b1a", "u10B1A"),
                     "avestan-de":
                         ("\U00010b1b", "u10B1B"),
                     "avestan-dhe":
                         ("\U00010b1c", "u10B1C"),
                     "avestan-tte":
                         ("\U00010b1d", "u10B1D"),
                     "avestan-pe":
                         ("\U00010b1e", "u10B1E"),
                     "avestan-fe":
                         ("\U00010b1f", "u10B1F"),
                     "avestan-be":
                         ("\U00010b20", "u10B20"),
                     "avestan-bhe":
                         ("\U00010b21", "u10B21"),
                     "avestan-nge":
                         ("\U00010b22", "u10B22"),
                     "avestan-ngye":
                         ("\U00010b23", "u10B23"),
                     "avestan-ngve":
                         ("\U00010b24", "u10B24"),
                     "avestan-ne":
                         ("\U00010b25", "u10B25"),
                     "avestan-nye":
                         ("\U00010b26", "u10B26"),
                     "avestan-nne":
                         ("\U00010b27", "u10B27"),
                     "avestan-me":
                         ("\U00010b28", "u10B28"),
                     "avestan-hme":
                         ("\U00010b29", "u10B29"),
                     "avestan-yye":
                         ("\U00010b2a", "u10B2A"),
                     "avestan-ye":
                         ("\U00010b2b", "u10B2B"),
                     "avestan-ve":
                         ("\U00010b2c", "u10B2C"),
                     "avestan-re":
                         ("\U00010b2d", "u10B2D"),
                     "avestan-le":
                         ("\U00010b2e", "u10B2E"),
                     "avestan-se":
                         ("\U00010b2f", "u10B2F"),
                     "avestan-ze":
                         ("\U00010b30", "u10B30"),
                     "avestan-she":
                         ("\U00010b31", "u10B31"),
                     "avestan-zhe":
                         ("\U00010b32", "u10B32"),
                     "avestan-shye":
                         ("\U00010b33", "u10B33"),
                     "avestan-sshe":
                         ("\U00010b34", "u10B34"),
                     "avestan-he":
                         ("\U00010b35", "u10B35"),
                     "old-north-arabian-heh":
                         ("\U00010a80", "u10A80"),
                     "old-north-arabian-lam":
                         ("\U00010a81", "u10A81"),
                     "old-north-arabian-hah":
                         ("\U00010a82", "u10A82"),
                     "old-north-arabian-meem":
                         ("\U00010a83", "u10A83"),
                     "old-north-arabian-qaf":
                         ("\U00010a84", "u10A84"),
                     "old-north-arabian-waw":
                         ("\U00010a85", "u10A85"),
                     "old-north-arabian-es-2":
                         ("\U00010a86", "u10A86"),
                     "old-north-arabian-reh":
                         ("\U00010a87", "u10A87"),
                     "old-north-arabian-beh":
                         ("\U00010a88", "u10A88"),
                     "old-north-arabian-teh":
                         ("\U00010a89", "u10A89"),
                     "old-north-arabian-es-1":
                         ("\U00010a8a", "u10A8A"),
                     "old-north-arabian-kaf":
                         ("\U00010a8b", "u10A8B"),
                     "old-north-arabian-noon":
                         ("\U00010a8c", "u10A8C"),
                     "old-north-arabian-khah":
                         ("\U00010a8d", "u10A8D"),
                     "old-north-arabian-sad":
                         ("\U00010a8e", "u10A8E"),
                     "old-north-arabian-es-3":
                         ("\U00010a8f", "u10A8F"),
                     "old-north-arabian-feh":
                         ("\U00010a90", "u10A90"),
                     "old-north-arabian-alef":
                         ("\U00010a91", "u10A91"),
                     "old-north-arabian-ain":
                         ("\U00010a92", "u10A92"),
                     "old-north-arabian-dad":
                         ("\U00010a93", "u10A93"),
                     "old-north-arabian-geem":
                         ("\U00010a94", "u10A94"),
                     "old-north-arabian-dal":
                         ("\U00010a95", "u10A95"),
                     "old-north-arabian-ghain":
                         ("\U00010a96", "u10A96"),
                     "old-north-arabian-tah":
                         ("\U00010a97", "u10A97"),
                     "old-north-arabian-zain":
                         ("\U00010a98", "u10A98"),
                     "old-north-arabian-thal":
                         ("\U00010a99", "u10A99"),
                     "old-north-arabian-yeh":
                         ("\U00010a9a", "u10A9A"),
                     "old-north-arabian-theh":
                         ("\U00010a9b", "u10A9B"),
                     "old-north-arabian-zah":
                         ("\U00010a9c", "u10A9C"),
                     "old-north-arabian-number-one":
                         ("\U00010a9d", "u10A9D"),
                     "old-north-arabian-number-ten":
                         ("\U00010a9e", "u10A9E"),
                     "old-north-arabian-number-twenty":
                         ("\U00010a9f", "u10A9F"),
                     "shavian-peep":
                         ("\U00010450", "u10450"),
                     "shavian-tot":
                         ("\U00010451", "u10451"),
                     "shavian-kick":
                         ("\U00010452", "u10452"),
                     "shavian-fee":
                         ("\U00010453", "u10453"),
                     "shavian-thigh":
                         ("\U00010454", "u10454"),
                     "shavian-so":
                         ("\U00010455", "u10455"),
                     "shavian-sure":
                         ("\U00010456", "u10456"),
                     "shavian-church":
                         ("\U00010457", "u10457"),
                     "shavian-yea":
                         ("\U00010458", "u10458"),
                     "shavian-hung":
                         ("\U00010459", "u10459"),
                     "shavian-bib":
                         ("\U0001045a", "u1045A"),
                     "shavian-dead":
                         ("\U0001045b", "u1045B"),
                     "shavian-gag":
                         ("\U0001045c", "u1045C"),
                     "shavian-vow":
                         ("\U0001045d", "u1045D"),
                     "shavian-they":
                         ("\U0001045e", "u1045E"),
                     "shavian-zoo":
                         ("\U0001045f", "u1045F"),
                     "shavian-measure":
                         ("\U00010460", "u10460"),
                     "shavian-judge":
                         ("\U00010461", "u10461"),
                     "shavian-woe":
                         ("\U00010462", "u10462"),
                     "shavian-ha-ha":
                         ("\U00010463", "u10463"),
                     "shavian-loll":
                         ("\U00010464", "u10464"),
                     "shavian-mime":
                         ("\U00010465", "u10465"),
                     "shavian-if":
                         ("\U00010466", "u10466"),
                     "shavian-egg":
                         ("\U00010467", "u10467"),
                     "shavian-ash":
                         ("\U00010468", "u10468"),
                     "shavian-ado":
                         ("\U00010469", "u10469"),
                     "shavian-on":
                         ("\U0001046a", "u1046A"),
                     "shavian-wool":
                         ("\U0001046b", "u1046B"),
                     "shavian-out":
                         ("\U0001046c", "u1046C"),
                     "shavian-ah":
                         ("\U0001046d", "u1046D"),
                     "shavian-roar":
                         ("\U0001046e", "u1046E"),
                     "shavian-nun":
                         ("\U0001046f", "u1046F"),
                     "shavian-eat":
                         ("\U00010470", "u10470"),
                     "shavian-age":
                         ("\U00010471", "u10471"),
                     "shavian-ice":
                         ("\U00010472", "u10472"),
                     "shavian-up":
                         ("\U00010473", "u10473"),
                     "shavian-oak":
                         ("\U00010474", "u10474"),
                     "shavian-ooze":
                         ("\U00010475", "u10475"),
                     "shavian-oil":
                         ("\U00010476", "u10476"),
                     "shavian-awe":
                         ("\U00010477", "u10477"),
                     "shavian-are":
                         ("\U00010478", "u10478"),
                     "shavian-or":
                         ("\U00010479", "u10479"),
                     "shavian-air":
                         ("\U0001047a", "u1047A"),
                     "shavian-err":
                         ("\U0001047b", "u1047B"),
                     "shavian-array":
                         ("\U0001047c", "u1047C"),
                     "shavian-ear":
                         ("\U0001047d", "u1047D"),
                     "shavian-ian":
                         ("\U0001047e", "u1047E"),
                     "shavian-yew":
                         ("\U0001047f", "u1047F"),
                     "elymaic-aleph":
                         ("\U00010fe0", "u10FE0"),
                     "elymaic-beth":
                         ("\U00010fe1", "u10FE1"),
                     "elymaic-gimel":
                         ("\U00010fe2", "u10FE2"),
                     "elymaic-daleth":
                         ("\U00010fe3", "u10FE3"),
                     "elymaic-he":
                         ("\U00010fe4", "u10FE4"),
                     "elymaic-waw":
                         ("\U00010fe5", "u10FE5"),
                     "elymaic-zayin":
                         ("\U00010fe6", "u10FE6"),
                     "elymaic-heth":
                         ("\U00010fe7", "u10FE7"),
                     "elymaic-teth":
                         ("\U00010fe8", "u10FE8"),
                     "elymaic-yodh":
                         ("\U00010fe9", "u10FE9"),
                     "elymaic-kaph":
                         ("\U00010fea", "u10FEA"),
                     "elymaic-lamedh":
                         ("\U00010feb", "u10FEB"),
                     "elymaic-mem":
                         ("\U00010fec", "u10FEC"),
                     "elymaic-nun":
                         ("\U00010fed", "u10FED"),
                     "elymaic-samekh":
                         ("\U00010fee", "u10FEE"),
                     "elymaic-ayin":
                         ("\U00010fef", "u10FEF"),
                     "elymaic-pe":
                         ("\U00010ff0", "u10FF0"),
                     "elymaic-sadhe":
                         ("\U00010ff1", "u10FF1"),
                     "elymaic-qoph":
                         ("\U00010ff2", "u10FF2"),
                     "elymaic-resh":
                         ("\U00010ff3", "u10FF3"),
                     "elymaic-shin":
                         ("\U00010ff4", "u10FF4"),
                     "elymaic-taw":
                         ("\U00010ff5", "u10FF5"),
                     "elymaic-ligature-zayin-yodh":
                         ("\U00010ff6", "u10FF6"),
                     "elbasan-a":
                         ("\U00010500", "u10500"),
                     "elbasan-be":
                         ("\U00010501", "u10501"),
                     "elbasan-ce":
                         ("\U00010502", "u10502"),
                     "elbasan-che":
                         ("\U00010503", "u10503"),
                     "elbasan-de":
                         ("\U00010504", "u10504"),
                     "elbasan-nde":
                         ("\U00010505", "u10505"),
                     "elbasan-dhe":
                         ("\U00010506", "u10506"),
                     "elbasan-ei":
                         ("\U00010507", "u10507"),
                     "elbasan-e":
                         ("\U00010508", "u10508"),
                     "elbasan-fe":
                         ("\U00010509", "u10509"),
                     "elbasan-ge":
                         ("\U0001050a", "u1050A"),
                     "elbasan-gje":
                         ("\U0001050b", "u1050B"),
                     "elbasan-he":
                         ("\U0001050c", "u1050C"),
                     "elbasan-i":
                         ("\U0001050d", "u1050D"),
                     "elbasan-je":
                         ("\U0001050e", "u1050E"),
                     "elbasan-ke":
                         ("\U0001050f", "u1050F"),
                     "elbasan-le":
                         ("\U00010510", "u10510"),
                     "elbasan-lle":
                         ("\U00010511", "u10511"),
                     "elbasan-me":
                         ("\U00010512", "u10512"),
                     "elbasan-ne":
                         ("\U00010513", "u10513"),
                     "elbasan-na":
                         ("\U00010514", "u10514"),
                     "elbasan-nje":
                         ("\U00010515", "u10515"),
                     "elbasan-o":
                         ("\U00010516", "u10516"),
                     "elbasan-pe":
                         ("\U00010517", "u10517"),
                     "elbasan-qe":
                         ("\U00010518", "u10518"),
                     "elbasan-re":
                         ("\U00010519", "u10519"),
                     "elbasan-rre":
                         ("\U0001051a", "u1051A"),
                     "elbasan-se":
                         ("\U0001051b", "u1051B"),
                     "elbasan-she":
                         ("\U0001051c", "u1051C"),
                     "elbasan-te":
                         ("\U0001051d", "u1051D"),
                     "elbasan-the":
                         ("\U0001051e", "u1051E"),
                     "elbasan-u":
                         ("\U0001051f", "u1051F"),
                     "elbasan-ve":
                         ("\U00010520", "u10520"),
                     "elbasan-xe":
                         ("\U00010521", "u10521"),
                     "elbasan-y":
                         ("\U00010522", "u10522"),
                     "elbasan-ze":
                         ("\U00010523", "u10523"),
                     "elbasan-zhe":
                         ("\U00010524", "u10524"),
                     "elbasan-ghe":
                         ("\U00010525", "u10525"),
                     "elbasan-ghamma":
                         ("\U00010526", "u10526"),
                     "elbasan-khe":
                         ("\U00010527", "u10527"),
                     "bassa-vah-enni":
                         ("\U00016ad0", "u16AD0"),
                     "bassa-vah-ka":
                         ("\U00016ad1", "u16AD1"),
                     "bassa-vah-se":
                         ("\U00016ad2", "u16AD2"),
                     "bassa-vah-fa":
                         ("\U00016ad3", "u16AD3"),
                     "bassa-vah-mbe":
                         ("\U00016ad4", "u16AD4"),
                     "bassa-vah-yie":
                         ("\U00016ad5", "u16AD5"),
                     "bassa-vah-gah":
                         ("\U00016ad6", "u16AD6"),
                     "bassa-vah-dhii":
                         ("\U00016ad7", "u16AD7"),
                     "bassa-vah-kpah":
                         ("\U00016ad8", "u16AD8"),
                     "bassa-vah-jo":
                         ("\U00016ad9", "u16AD9"),
                     "bassa-vah-hwah":
                         ("\U00016ada", "u16ADA"),
                     "bassa-vah-wa":
                         ("\U00016adb", "u16ADB"),
                     "bassa-vah-zo":
                         ("\U00016adc", "u16ADC"),
                     "bassa-vah-gbu":
                         ("\U00016add", "u16ADD"),
                     "bassa-vah-do":
                         ("\U00016ade", "u16ADE"),
                     "bassa-vah-ce":
                         ("\U00016adf", "u16ADF"),
                     "bassa-vah-uwu":
                         ("\U00016ae0", "u16AE0"),
                     "bassa-vah-to":
                         ("\U00016ae1", "u16AE1"),
                     "bassa-vah-ba":
                         ("\U00016ae2", "u16AE2"),
                     "bassa-vah-vu":
                         ("\U00016ae3", "u16AE3"),
                     "bassa-vah-yein":
                         ("\U00016ae4", "u16AE4"),
                     "bassa-vah-pa":
                         ("\U00016ae5", "u16AE5"),
                     "bassa-vah-wadda":
                         ("\U00016ae6", "u16AE6"),
                     "bassa-vah-a":
                         ("\U00016ae7", "u16AE7"),
                     "bassa-vah-o":
                         ("\U00016ae8", "u16AE8"),
                     "bassa-vah-oo":
                         ("\U00016ae9", "u16AE9"),
                     "bassa-vah-u":
                         ("\U00016aea", "u16AEA"),
                     "bassa-vah-ee":
                         ("\U00016aeb", "u16AEB"),
                     "bassa-vah-e":
                         ("\U00016aec", "u16AEC"),
                     "bassa-vah-i":
                         ("\U00016aed", "u16AED"),
                     "bassa-vah-combining-high-tone":
                         ("\U00016af0", "u16AF0"),
                     "bassa-vah-combining-low-tone":
                         ("\U00016af1", "u16AF1"),
                     "bassa-vah-combining-mid-tone":
                         ("\U00016af2", "u16AF2"),
                     "bassa-vah-combining-low-mid-tone":
                         ("\U00016af3", "u16AF3"),
                     "bassa-vah-combining-high-low-tone":
                         ("\U00016af4", "u16AF4"),
                     "bassa-vah-full-stop":
                         ("\U00016af5", "u16AF5"),
                     "buhid-a":
                         ("\u1740", "uni1740"),
                     "buhid-i":
                         ("\u1741", "uni1741"),
                     "buhid-u":
                         ("\u1742", "uni1742"),
                     "buhid-ka":
                         ("\u1743", "uni1743"),
                     "buhid-ga":
                         ("\u1744", "uni1744"),
                     "buhid-nga":
                         ("\u1745", "uni1745"),
                     "buhid-ta":
                         ("\u1746", "uni1746"),
                     "buhid-da":
                         ("\u1747", "uni1747"),
                     "buhid-na":
                         ("\u1748", "uni1748"),
                     "buhid-pa":
                         ("\u1749", "uni1749"),
                     "buhid-ba":
                         ("\u174a", "uni174A"),
                     "buhid-ma":
                         ("\u174b", "uni174B"),
                     "buhid-ya":
                         ("\u174c", "uni174C"),
                     "buhid-ra":
                         ("\u174d", "uni174D"),
                     "buhid-la":
                         ("\u174e", "uni174E"),
                     "buhid-wa":
                         ("\u174f", "uni174F"),
                     "buhid-sa":
                         ("\u1750", "uni1750"),
                     "buhid-ha":
                         ("\u1751", "uni1751"),
                     "buhid-vowel-sign-i":
                         ("\u1752", "uni1752"),
                     "buhid-vowel-sign-u":
                         ("\u1753", "uni1753"),
                     "hanunoo-a":
                         ("\u1720", "uni1720"),
                     "hanunoo-i":
                         ("\u1721", "uni1721"),
                     "hanunoo-u":
                         ("\u1722", "uni1722"),
                     "hanunoo-ka":
                         ("\u1723", "uni1723"),
                     "hanunoo-ga":
                         ("\u1724", "uni1724"),
                     "hanunoo-nga":
                         ("\u1725", "uni1725"),
                     "hanunoo-ta":
                         ("\u1726", "uni1726"),
                     "hanunoo-da":
                         ("\u1727", "uni1727"),
                     "hanunoo-na":
                         ("\u1728", "uni1728"),
                     "hanunoo-pa":
                         ("\u1729", "uni1729"),
                     "hanunoo-ba":
                         ("\u172a", "uni172A"),
                     "hanunoo-ma":
                         ("\u172b", "uni172B"),
                     "hanunoo-ya":
                         ("\u172c", "uni172C"),
                     "hanunoo-ra":
                         ("\u172d", "uni172D"),
                     "hanunoo-la":
                         ("\u172e", "uni172E"),
                     "hanunoo-wa":
                         ("\u172f", "uni172F"),
                     "hanunoo-sa":
                         ("\u1730", "uni1730"),
                     "hanunoo-ha":
                         ("\u1731", "uni1731"),
                     "hanunoo-vowel-sign-i":
                         ("\u1732", "uni1732"),
                     "hanunoo-vowel-sign-u":
                         ("\u1733", "uni1733"),
                     "hanunoo-sign-pamudpod":
                         ("\u1734", "uni1734"),
                     "osmanya-alef":
                         ("\U00010480", "u10480"),
                     "osmanya-ba":
                         ("\U00010481", "u10481"),
                     "osmanya-ta":
                         ("\U00010482", "u10482"),
                     "osmanya-ja":
                         ("\U00010483", "u10483"),
                     "osmanya-xa":
                         ("\U00010484", "u10484"),
                     "osmanya-kha":
                         ("\U00010485", "u10485"),
                     "osmanya-deel":
                         ("\U00010486", "u10486"),
                     "osmanya-ra":
                         ("\U00010487", "u10487"),
                     "osmanya-sa":
                         ("\U00010488", "u10488"),
                     "osmanya-shiin":
                         ("\U00010489", "u10489"),
                     "osmanya-dha":
                         ("\U0001048a", "u1048A"),
                     "osmanya-cayn":
                         ("\U0001048b", "u1048B"),
                     "osmanya-ga":
                         ("\U0001048c", "u1048C"),
                     "osmanya-fa":
                         ("\U0001048d", "u1048D"),
                     "osmanya-qaaf":
                         ("\U0001048e", "u1048E"),
                     "osmanya-kaaf":
                         ("\U0001048f", "u1048F"),
                     "osmanya-laan":
                         ("\U00010490", "u10490"),
                     "osmanya-miin":
                         ("\U00010491", "u10491"),
                     "osmanya-nuun":
                         ("\U00010492", "u10492"),
                     "osmanya-waw":
                         ("\U00010493", "u10493"),
                     "osmanya-ha":
                         ("\U00010494", "u10494"),
                     "osmanya-ya":
                         ("\U00010495", "u10495"),
                     "osmanya-a":
                         ("\U00010496", "u10496"),
                     "osmanya-e":
                         ("\U00010497", "u10497"),
                     "osmanya-i":
                         ("\U00010498", "u10498"),
                     "osmanya-o":
                         ("\U00010499", "u10499"),
                     "osmanya-u":
                         ("\U0001049a", "u1049A"),
                     "osmanya-aa":
                         ("\U0001049b", "u1049B"),
                     "osmanya-ee":
                         ("\U0001049c", "u1049C"),
                     "osmanya-oo":
                         ("\U0001049d", "u1049D"),
                     "osmanya-digit-zero":
                         ("\U000104a0", "u104A0"),
                     "osmanya-digit-one":
                         ("\U000104a1", "u104A1"),
                     "osmanya-digit-two":
                         ("\U000104a2", "u104A2"),
                     "osmanya-digit-three":
                         ("\U000104a3", "u104A3"),
                     "osmanya-digit-four":
                         ("\U000104a4", "u104A4"),
                     "osmanya-digit-five":
                         ("\U000104a5", "u104A5"),
                     "osmanya-digit-six":
                         ("\U000104a6", "u104A6"),
                     "osmanya-digit-seven":
                         ("\U000104a7", "u104A7"),
                     "osmanya-digit-eight":
                         ("\U000104a8", "u104A8"),
                     "osmanya-digit-nine":
                         ("\U000104a9", "u104A9"),
                     "tagalog-a":
                         ("\u1700", "uni1700"),
                     "tagalog-i":
                         ("\u1701", "uni1701"),
                     "tagalog-u":
                         ("\u1702", "uni1702"),
                     "tagalog-ka":
                         ("\u1703", "uni1703"),
                     "tagalog-ga":
                         ("\u1704", "uni1704"),
                     "tagalog-nga":
                         ("\u1705", "uni1705"),
                     "tagalog-ta":
                         ("\u1706", "uni1706"),
                     "tagalog-da":
                         ("\u1707", "uni1707"),
                     "tagalog-na":
                         ("\u1708", "uni1708"),
                     "tagalog-pa":
                         ("\u1709", "uni1709"),
                     "tagalog-ba":
                         ("\u170a", "uni170A"),
                     "tagalog-ma":
                         ("\u170b", "uni170B"),
                     "tagalog-ya":
                         ("\u170c", "uni170C"),
                     "tagalog-ra":
                         ("\u170d", "uni170D"),
                     "tagalog-la":
                         ("\u170e", "uni170E"),
                     "tagalog-wa":
                         ("\u170f", "uni170F"),
                     "tagalog-sa":
                         ("\u1710", "uni1710"),
                     "tagalog-ha":
                         ("\u1711", "uni1711"),
                     "tagalog-vowel-sign-i":
                         ("\u1712", "uni1712"),
                     "tagalog-vowel-sign-u":
                         ("\u1713", "uni1713"),
                     "tagalog-sign-virama":
                         ("\u1714", "uni1714"),
                     "tai-le-ka":
                         ("\u1950", "uni1950"),
                     "tai-le-xa":
                         ("\u1951", "uni1951"),
                     "tai-le-nga":
                         ("\u1952", "uni1952"),
                     "tai-le-tsa":
                         ("\u1953", "uni1953"),
                     "tai-le-sa":
                         ("\u1954", "uni1954"),
                     "tai-le-ya":
                         ("\u1955", "uni1955"),
                     "tai-le-ta":
                         ("\u1956", "uni1956"),
                     "tai-le-tha":
                         ("\u1957", "uni1957"),
                     "tai-le-la":
                         ("\u1958", "uni1958"),
                     "tai-le-pa":
                         ("\u1959", "uni1959"),
                     "tai-le-pha":
                         ("\u195a", "uni195A"),
                     "tai-le-ma":
                         ("\u195b", "uni195B"),
                     "tai-le-fa":
                         ("\u195c", "uni195C"),
                     "tai-le-va":
                         ("\u195d", "uni195D"),
                     "tai-le-ha":
                         ("\u195e", "uni195E"),
                     "tai-le-qa":
                         ("\u195f", "uni195F"),
                     "tai-le-kha":
                         ("\u1960", "uni1960"),
                     "tai-le-tsha":
                         ("\u1961", "uni1961"),
                     "tai-le-na":
                         ("\u1962", "uni1962"),
                     "tai-le-a":
                         ("\u1963", "uni1963"),
                     "tai-le-i":
                         ("\u1964", "uni1964"),
                     "tai-le-ee":
                         ("\u1965", "uni1965"),
                     "tai-le-eh":
                         ("\u1966", "uni1966"),
                     "tai-le-u":
                         ("\u1967", "uni1967"),
                     "tai-le-oo":
                         ("\u1968", "uni1968"),
                     "tai-le-o":
                         ("\u1969", "uni1969"),
                     "tai-le-ue":
                         ("\u196a", "uni196A"),
                     "tai-le-e":
                         ("\u196b", "uni196B"),
                     "tai-le-aue":
                         ("\u196c", "uni196C"),
                     "tai-le-ai":
                         ("\u196d", "uni196D"),
                     "tai-le-tone-2":
                         ("\u1970", "uni1970"),
                     "tai-le-tone-3":
                         ("\u1971", "uni1971"),
                     "tai-le-tone-4":
                         ("\u1972", "uni1972"),
                     "tai-le-tone-5":
                         ("\u1973", "uni1973"),
                     "tai-le-tone-6":
                         ("\u1974", "uni1974"),
                     "tagbanwa-a":
                         ("\u1760", "uni1760"),
                     "tagbanwa-i":
                         ("\u1761", "uni1761"),
                     "tagbanwa-u":
                         ("\u1762", "uni1762"),
                     "tagbanwa-ka":
                         ("\u1763", "uni1763"),
                     "tagbanwa-ga":
                         ("\u1764", "uni1764"),
                     "tagbanwa-nga":
                         ("\u1765", "uni1765"),
                     "tagbanwa-ta":
                         ("\u1766", "uni1766"),
                     "tagbanwa-da":
                         ("\u1767", "uni1767"),
                     "tagbanwa-na":
                         ("\u1768", "uni1768"),
                     "tagbanwa-pa":
                         ("\u1769", "uni1769"),
                     "tagbanwa-ba":
                         ("\u176a", "uni176A"),
                     "tagbanwa-ma":
                         ("\u176b", "uni176B"),
                     "tagbanwa-ya":
                         ("\u176c", "uni176C"),
                     "tagbanwa-la":
                         ("\u176e", "uni176E"),
                     "tagbanwa-wa":
                         ("\u176f", "uni176F"),
                     "tagbanwa-sa":
                         ("\u1770", "uni1770"),
                     "tagbanwa-vowel-sign-i":
                         ("\u1772", "uni1772"),
                     "tagbanwa-vowel-sign-u":
                         ("\u1773", "uni1773"),
                     "tai-viet-low-ko":
                         ("\uaa80", "uniAA80"),
                     "tai-viet-high-ko":
                         ("\uaa81", "uniAA81"),
                     "tai-viet-low-kho":
                         ("\uaa82", "uniAA82"),
                     "tai-viet-high-kho":
                         ("\uaa83", "uniAA83"),
                     "tai-viet-low-khho":
                         ("\uaa84", "uniAA84"),
                     "tai-viet-high-khho":
                         ("\uaa85", "uniAA85"),
                     "tai-viet-low-go":
                         ("\uaa86", "uniAA86"),
                     "tai-viet-high-go":
                         ("\uaa87", "uniAA87"),
                     "tai-viet-low-ngo":
                         ("\uaa88", "uniAA88"),
                     "tai-viet-high-ngo":
                         ("\uaa89", "uniAA89"),
                     "tai-viet-low-co":
                         ("\uaa8a", "uniAA8A"),
                     "tai-viet-high-co":
                         ("\uaa8b", "uniAA8B"),
                     "tai-viet-low-cho":
                         ("\uaa8c", "uniAA8C"),
                     "tai-viet-high-cho":
                         ("\uaa8d", "uniAA8D"),
                     "tai-viet-low-so":
                         ("\uaa8e", "uniAA8E"),
                     "tai-viet-high-so":
                         ("\uaa8f", "uniAA8F"),
                     "tai-viet-low-nyo":
                         ("\uaa90", "uniAA90"),
                     "tai-viet-high-nyo":
                         ("\uaa91", "uniAA91"),
                     "tai-viet-low-do":
                         ("\uaa92", "uniAA92"),
                     "tai-viet-high-do":
                         ("\uaa93", "uniAA93"),
                     "tai-viet-low-to":
                         ("\uaa94", "uniAA94"),
                     "tai-viet-high-to":
                         ("\uaa95", "uniAA95"),
                     "tai-viet-low-tho":
                         ("\uaa96", "uniAA96"),
                     "tai-viet-high-tho":
                         ("\uaa97", "uniAA97"),
                     "tai-viet-low-no":
                         ("\uaa98", "uniAA98"),
                     "tai-viet-high-no":
                         ("\uaa99", "uniAA99"),
                     "tai-viet-low-bo":
                         ("\uaa9a", "uniAA9A"),
                     "tai-viet-high-bo":
                         ("\uaa9b", "uniAA9B"),
                     "tai-viet-low-po":
                         ("\uaa9c", "uniAA9C"),
                     "tai-viet-high-po":
                         ("\uaa9d", "uniAA9D"),
                     "tai-viet-low-pho":
                         ("\uaa9e", "uniAA9E"),
                     "tai-viet-high-pho":
                         ("\uaa9f", "uniAA9F"),
                     "tai-viet-low-fo":
                         ("\uaaa0", "uniAAA0"),
                     "tai-viet-high-fo":
                         ("\uaaa1", "uniAAA1"),
                     "tai-viet-low-mo":
                         ("\uaaa2", "uniAAA2"),
                     "tai-viet-high-mo":
                         ("\uaaa3", "uniAAA3"),
                     "tai-viet-low-yo":
                         ("\uaaa4", "uniAAA4"),
                     "tai-viet-high-yo":
                         ("\uaaa5", "uniAAA5"),
                     "tai-viet-low-ro":
                         ("\uaaa6", "uniAAA6"),
                     "tai-viet-high-ro":
                         ("\uaaa7", "uniAAA7"),
                     "tai-viet-low-lo":
                         ("\uaaa8", "uniAAA8"),
                     "tai-viet-high-lo":
                         ("\uaaa9", "uniAAA9"),
                     "tai-viet-low-vo":
                         ("\uaaaa", "uniAAAA"),
                     "tai-viet-high-vo":
                         ("\uaaab", "uniAAAB"),
                     "tai-viet-low-ho":
                         ("\uaaac", "uniAAAC"),
                     "tai-viet-high-ho":
                         ("\uaaad", "uniAAAD"),
                     "tai-viet-low-o":
                         ("\uaaae", "uniAAAE"),
                     "tai-viet-high-o":
                         ("\uaaaf", "uniAAAF"),
                     "rejang-ka":
                         ("\ua930", "uniA930"),
                     "rejang-ga":
                         ("\ua931", "uniA931"),
                     "rejang-nga":
                         ("\ua932", "uniA932"),
                     "rejang-ta":
                         ("\ua933", "uniA933"),
                     "rejang-da":
                         ("\ua934", "uniA934"),
                     "rejang-na":
                         ("\ua935", "uniA935"),
                     "rejang-pa":
                         ("\ua936", "uniA936"),
                     "rejang-ba":
                         ("\ua937", "uniA937"),
                     "rejang-ma":
                         ("\ua938", "uniA938"),
                     "rejang-ca":
                         ("\ua939", "uniA939"),
                     "rejang-ja":
                         ("\ua93a", "uniA93A"),
                     "rejang-nya":
                         ("\ua93b", "uniA93B"),
                     "rejang-sa":
                         ("\ua93c", "uniA93C"),
                     "rejang-ra":
                         ("\ua93d", "uniA93D"),
                     "rejang-la":
                         ("\ua93e", "uniA93E"),
                     "rejang-ya":
                         ("\ua93f", "uniA93F"),
                     "rejang-wa":
                         ("\ua940", "uniA940"),
                     "rejang-ha":
                         ("\ua941", "uniA941"),
                     "rejang-mba":
                         ("\ua942", "uniA942"),
                     "rejang-ngga":
                         ("\ua943", "uniA943"),
                     "rejang-nda":
                         ("\ua944", "uniA944"),
                     "rejang-nyja":
                         ("\ua945", "uniA945"),
                     "rejang-a":
                         ("\ua946", "uniA946"),
                     "rejang-vowel-sign-i":
                         ("\ua947", "uniA947"),
                     "rejang-vowel-sign-u":
                         ("\ua948", "uniA948"),
                     "rejang-vowel-sign-e":
                         ("\ua949", "uniA949"),
                     "rejang-vowel-sign-ai":
                         ("\ua94a", "uniA94A"),
                     "rejang-vowel-sign-o":
                         ("\ua94b", "uniA94B"),
                     "rejang-vowel-sign-au":
                         ("\ua94c", "uniA94C"),
                     "rejang-vowel-sign-eu":
                         ("\ua94d", "uniA94D"),
                     "rejang-vowel-sign-ea":
                         ("\ua94e", "uniA94E"),
                     "rejang-consonant-sign-ng":
                         ("\ua94f", "uniA94F"),
                     "rejang-consonant-sign-n":
                         ("\ua950", "uniA950"),
                     "rejang-consonant-sign-r":
                         ("\ua951", "uniA951"),
                     "rejang-consonant-sign-h":
                         ("\ua952", "uniA952"),
                     "rejang-virama":
                         ("\ua953", "uniA953"),
                     "rejang-section-mark":
                         ("\ua95f", "uniA95F"),
                     "vai-ee":
                         ("\ua500", "uA500"),
                     "vai-syllable-ee":
                         ("\ua500", "uA500"),
                     "vai-een":
                         ("\ua501", "uA501"),
                     "vai-syllable-een":
                         ("\ua501", "uA501"),
                     "vai-hee":
                         ("\ua502", "uA502"),
                     "vai-syllable-hee":
                         ("\ua502", "uA502"),
                     "vai-wee":
                         ("\ua503", "uA503"),
                     "vai-syllable-wee":
                         ("\ua503", "uA503"),
                     "vai-ween":
                         ("\ua504", "uA504"),
                     "vai-syllable-ween":
                         ("\ua504", "uA504"),
                     "vai-pee":
                         ("\ua505", "uA505"),
                     "vai-syllable-pee":
                         ("\ua505", "uA505"),
                     "vai-bhee":
                         ("\ua506", "uA506"),
                     "vai-syllable-bhee":
                         ("\ua506", "uA506"),
                     "vai-bee":
                         ("\ua507", "uA507"),
                     "vai-syllable-bee":
                         ("\ua507", "uA507"),
                     "vai-mbee":
                         ("\ua508", "uA508"),
                     "vai-syllable-mbee":
                         ("\ua508", "uA508"),
                     "vai-kpee":
                         ("\ua509", "uA509"),
                     "vai-syllable-kpee":
                         ("\ua509", "uA509"),
                     "vai-mgbee":
                         ("\ua50a", "uA50A"),
                     "vai-syllable-mgbee":
                         ("\ua50a", "uA50A"),
                     "vai-gbee":
                         ("\ua50b", "uA50B"),
                     "vai-syllable-gbee":
                         ("\ua50b", "uA50B"),
                     "vai-fee":
                         ("\ua50c", "uA50C"),
                     "vai-syllable-fee":
                         ("\ua50c", "uA50C"),
                     "vai-vee":
                         ("\ua50d", "uA50D"),
                     "vai-syllable-vee":
                         ("\ua50d", "uA50D"),
                     "vai-tee":
                         ("\ua50e", "uA50E"),
                     "vai-syllable-tee":
                         ("\ua50e", "uA50E"),
                     "vai-thee":
                         ("\ua50f", "uA50F"),
                     "vai-syllable-thee":
                         ("\ua50f", "uA50F"),
                     "vai-dhee":
                         ("\ua510", "uA510"),
                     "vai-syllable-dhee":
                         ("\ua510", "uA510"),
                     "vai-dhhee":
                         ("\ua511", "uA511"),
                     "vai-syllable-dhhee":
                         ("\ua511", "uA511"),
                     "vai-lee":
                         ("\ua512", "uA512"),
                     "vai-syllable-lee":
                         ("\ua512", "uA512"),
                     "vai-ree":
                         ("\ua513", "uA513"),
                     "vai-syllable-ree":
                         ("\ua513", "uA513"),
                     "vai-dee":
                         ("\ua514", "uA514"),
                     "vai-syllable-dee":
                         ("\ua514", "uA514"),
                     "vai-ndee":
                         ("\ua515", "uA515"),
                     "vai-syllable-ndee":
                         ("\ua515", "uA515"),
                     "vai-see":
                         ("\ua516", "uA516"),
                     "vai-syllable-see":
                         ("\ua516", "uA516"),
                     "vai-shee":
                         ("\ua517", "uA517"),
                     "vai-syllable-shee":
                         ("\ua517", "uA517"),
                     "vai-zee":
                         ("\ua518", "uA518"),
                     "vai-syllable-zee":
                         ("\ua518", "uA518"),
                     "vai-zhee":
                         ("\ua519", "uA519"),
                     "vai-syllable-zhee":
                         ("\ua519", "uA519"),
                     "vai-cee":
                         ("\ua51a", "uA51A"),
                     "vai-syllable-cee":
                         ("\ua51a", "uA51A"),
                     "vai-jee":
                         ("\ua51b", "uA51B"),
                     "vai-syllable-jee":
                         ("\ua51b", "uA51B"),
                     "vai-njee":
                         ("\ua51c", "uA51C"),
                     "vai-syllable-njee":
                         ("\ua51c", "uA51C"),
                     "vai-yee":
                         ("\ua51d", "uA51D"),
                     "vai-syllable-yee":
                         ("\ua51d", "uA51D"),
                     "vai-kee":
                         ("\ua51e", "uA51E"),
                     "vai-syllable-kee":
                         ("\ua51e", "uA51E"),
                     "vai-nggee":
                         ("\ua51f", "uA51F"),
                     "vai-syllable-nggee":
                         ("\ua51f", "uA51F"),
                     "vai-gee":
                         ("\ua520", "uA520"),
                     "vai-syllable-gee":
                         ("\ua520", "uA520"),
                     "vai-mee":
                         ("\ua521", "uA521"),
                     "vai-syllable-mee":
                         ("\ua521", "uA521"),
                     "vai-nee":
                         ("\ua522", "uA522"),
                     "vai-syllable-nee":
                         ("\ua522", "uA522"),
                     "vai-nyee":
                         ("\ua523", "uA523"),
                     "vai-syllable-nyee":
                         ("\ua523", "uA523"),
                     "batak-a":
                         ("\u1bc0", "uni1BC0"),
                     "batak-simalungun-a":
                         ("\u1bc1", "uni1BC1"),
                     "batak-ha":
                         ("\u1bc2", "uni1BC2"),
                     "batak-simalungun-ha":
                         ("\u1bc3", "uni1BC3"),
                     "batak-mandailing-ha":
                         ("\u1bc4", "uni1BC4"),
                     "batak-ba":
                         ("\u1bc5", "uni1BC5"),
                     "batak-karo-ba":
                         ("\u1bc6", "uni1BC6"),
                     "batak-pa":
                         ("\u1bc7", "uni1BC7"),
                     "batak-simalungun-pa":
                         ("\u1bc8", "uni1BC8"),
                     "batak-na":
                         ("\u1bc9", "uni1BC9"),
                     "batak-mandailing-na":
                         ("\u1bca", "uni1BCA"),
                     "batak-wa":
                         ("\u1bcb", "uni1BCB"),
                     "batak-simalungun-wa":
                         ("\u1bcc", "uni1BCC"),
                     "batak-pakpak-wa":
                         ("\u1bcd", "uni1BCD"),
                     "batak-ga":
                         ("\u1bce", "uni1BCE"),
                     "batak-simalungun-ga":
                         ("\u1bcf", "uni1BCF"),
                     "batak-ja":
                         ("\u1bd0", "uni1BD0"),
                     "batak-da":
                         ("\u1bd1", "uni1BD1"),
                     "batak-ra":
                         ("\u1bd2", "uni1BD2"),
                     "batak-simalungun-ra":
                         ("\u1bd3", "uni1BD3"),
                     "batak-ma":
                         ("\u1bd4", "uni1BD4"),
                     "batak-simalungun-ma":
                         ("\u1bd5", "uni1BD5"),
                     "batak-southern-ta":
                         ("\u1bd6", "uni1BD6"),
                     "batak-northern-ta":
                         ("\u1bd7", "uni1BD7"),
                     "batak-sa":
                         ("\u1bd8", "uni1BD8"),
                     "batak-simalungun-sa":
                         ("\u1bd9", "uni1BD9"),
                     "batak-mandailing-sa":
                         ("\u1bda", "uni1BDA"),
                     "batak-ya":
                         ("\u1bdb", "uni1BDB"),
                     "batak-simalungun-ya":
                         ("\u1bdc", "uni1BDC"),
                     "batak-nga":
                         ("\u1bdd", "uni1BDD"),
                     "batak-la":
                         ("\u1bde", "uni1BDE"),
                     "batak-simalungun-la":
                         ("\u1bdf", "uni1BDF"),
                     "batak-nya":
                         ("\u1be0", "uni1BE0"),
                     "batak-ca":
                         ("\u1be1", "uni1BE1"),
                     "batak-nda":
                         ("\u1be2", "uni1BE2"),
                     "batak-mba":
                         ("\u1be3", "uni1BE3"),
                     "batak-i":
                         ("\u1be4", "uni1BE4"),
                     "batak-u":
                         ("\u1be5", "uni1BE5"),
                     "batak-sign-tompi":
                         ("\u1be6", "uni1BE6"),
                     "batak-vowel-sign-e":
                         ("\u1be7", "uni1BE7"),
                     "batak-vowel-sign-pakpak-e":
                         ("\u1be8", "uni1BE8"),
                     "batak-vowel-sign-ee":
                         ("\u1be9", "uni1BE9"),
                     "batak-vowel-sign-i":
                         ("\u1bea", "uni1BEA"),
                     "batak-vowel-sign-karo-i":
                         ("\u1beb", "uni1BEB"),
                     "batak-vowel-sign-o":
                         ("\u1bec", "uni1BEC"),
                     "batak-vowel-sign-karo-o":
                         ("\u1bed", "uni1BED"),
                     "batak-vowel-sign-u":
                         ("\u1bee", "uni1BEE"),
                     "batak-vowel-sign-u-for-simalungun-sa":
                         ("\u1bef", "uni1BEF"),
                     "batak-consonant-sign-ng":
                         ("\u1bf0", "uni1BF0"),
                     "batak-consonant-sign-h":
                         ("\u1bf1", "uni1BF1"),
                     "batak-pangolat":
                         ("\u1bf2", "uni1BF2"),
                     "batak-panongonan":
                         ("\u1bf3", "uni1BF3"),
                     "batak-symbol-bindu-na-metek":
                         ("\u1bfc", "uni1BFC"),
                     "batak-symbol-bindu-pinarboras":
                         ("\u1bfd", "uni1BFD"),
                     "batak-symbol-bindu-judul":
                         ("\u1bfe", "uni1BFE"),
                     "batak-symbol-bindu-pangolat":
                         ("\u1bff", "uni1BFF"),
                     "ol-chiki-digit-zero":
                         ("\u1c50", "uni1C50"),
                     "ol-chiki-digit-one":
                         ("\u1c51", "uni1C51"),
                     "ol-chiki-digit-two":
                         ("\u1c52", "uni1C52"),
                     "ol-chiki-digit-three":
                         ("\u1c53", "uni1C53"),
                     "ol-chiki-digit-four":
                         ("\u1c54", "uni1C54"),
                     "ol-chiki-digit-five":
                         ("\u1c55", "uni1C55"),
                     "ol-chiki-digit-six":
                         ("\u1c56", "uni1C56"),
                     "ol-chiki-digit-seven":
                         ("\u1c57", "uni1C57"),
                     "ol-chiki-digit-eight":
                         ("\u1c58", "uni1C58"),
                     "ol-chiki-digit-nine":
                         ("\u1c59", "uni1C59"),
                     "ol-chiki-la":
                         ("\u1c5a", "uni1C5A"),
                     "ol-chiki-at":
                         ("\u1c5b", "uni1C5B"),
                     "ol-chiki-ag":
                         ("\u1c5c", "uni1C5C"),
                     "ol-chiki-ang":
                         ("\u1c5d", "uni1C5D"),
                     "ol-chiki-al":
                         ("\u1c5e", "uni1C5E"),
                     "ol-chiki-laa":
                         ("\u1c5f", "uni1C5F"),
                     "ol-chiki-aak":
                         ("\u1c60", "uni1C60"),
                     "ol-chiki-aaj":
                         ("\u1c61", "uni1C61"),
                     "ol-chiki-aam":
                         ("\u1c62", "uni1C62"),
                     "ol-chiki-aaw":
                         ("\u1c63", "uni1C63"),
                     "ol-chiki-li":
                         ("\u1c64", "uni1C64"),
                     "ol-chiki-is":
                         ("\u1c65", "uni1C65"),
                     "ol-chiki-ih":
                         ("\u1c66", "uni1C66"),
                     "ol-chiki-iny":
                         ("\u1c67", "uni1C67"),
                     "ol-chiki-ir":
                         ("\u1c68", "uni1C68"),
                     "ol-chiki-lu":
                         ("\u1c69", "uni1C69"),
                     "ol-chiki-uc":
                         ("\u1c6a", "uni1C6A"),
                     "ol-chiki-ud":
                         ("\u1c6b", "uni1C6B"),
                     "ol-chiki-unn":
                         ("\u1c6c", "uni1C6C"),
                     "ol-chiki-uy":
                         ("\u1c6d", "uni1C6D"),
                     "ol-chiki-le":
                         ("\u1c6e", "uni1C6E"),
                     "ol-chiki-ep":
                         ("\u1c6f", "uni1C6F"),
                     "ol-chiki-edd":
                         ("\u1c70", "uni1C70"),
                     "ol-chiki-en":
                         ("\u1c71", "uni1C71"),
                     "ol-chiki-err":
                         ("\u1c72", "uni1C72"),
                     "ol-chiki-lo":
                         ("\u1c73", "uni1C73"),
                     "ol-chiki-ott":
                         ("\u1c74", "uni1C74"),
                     "ol-chiki-ob":
                         ("\u1c75", "uni1C75"),
                     "ol-chiki-ov":
                         ("\u1c76", "uni1C76"),
                     "ol-chiki-oh":
                         ("\u1c77", "uni1C77"),
                     "ol-chiki-mu-ttuddag":
                         ("\u1c78", "uni1C78"),
                     "ol-chiki-gaahlaa-ttuddaag":
                         ("\u1c79", "uni1C79"),
                     "ol-chiki-mu-gaahlaa-ttuddaag":
                         ("\u1c7a", "uni1C7A"),
                     "ol-chiki-relaa":
                         ("\u1c7b", "uni1C7B"),
                     "ol-chiki-phaarkaa":
                         ("\u1c7c", "uni1C7C"),
                     "ol-chiki-ahad":
                         ("\u1c7d", "uni1C7D"),
                     "ol-chiki-punctuation-mucaad":
                         ("\u1c7e", "uni1C7E"),
                     "ol-chiki-punctuation-double-mucaad":
                         ("\u1c7f", "uni1C7F"),
                     "brahmi-candrabindu":
                         ("\U00011000", "candrabindu"),
                     "brahmi-anusvara":
                         ("\U00011001", "anusvara"),
                     "brahmi-visarga":
                         ("\U00011002", "visarga"),
                     "brahmi-jihvamuliya":
                         ("\U00011003", "u11003"),
                     "brahmi-upadhmaniya":
                         ("\U00011004", "u11004"),
                     "brahmi-a":
                         ("\U00011005", "brm_A"),
                     "brahmi-aa":
                         ("\U00011006", "brm_AA"),
                     "brahmi-i":
                         ("\U00011007", "brm_I"),
                     "brahmi-ii":
                         ("\U00011008", "brm_II"),
                     "brahmi-u":
                         ("\U00011009", "brm_U"),
                     "brahmi-uu":
                         ("\U0001100a", "brm_UU"),
                     "brahmi-vocalic-r":
                         ("\U0001100b", "brm_R"),
                     "brahmi-vocalic-rr":
                         ("\U0001100c", "brm_RR"),
                     "brahmi-vocalic-l":
                         ("\U0001100d", "brm_L"),
                     "brahmi-vocalic-ll":
                         ("\U0001100e", "brm_LL"),
                     "brahmi-e":
                         ("\U0001100f", "brm_E"),
                     "brahmi-ai":
                         ("\U00011010", "brm_AI"),
                     "brahmi-o":
                         ("\U00011011", "brm_O"),
                     "brahmi-au":
                         ("\U00011012", "brm_AU"),
                     "brahmi-ka":
                         ("\U00011013", "brm_KA"),
                     "brahmi-kha":
                         ("\U00011014", "brm_KHA"),
                     "brahmi-ga":
                         ("\U00011015", "brm_GA"),
                     "brahmi-gha":
                         ("\U00011016", "brm_GHA"),
                     "brahmi-nga":
                         ("\U00011017", "brm_NGA"),
                     "brahmi-ca":
                         ("\U00011018", "brm_CA"),
                     "brahmi-cha":
                         ("\U00011019", "brm_CHA"),
                     "brahmi-ja":
                         ("\U0001101a", "brm_JA"),
                     "brahmi-jha":
                         ("\U0001101b", "brm_JHA"),
                     "brahmi-nya":
                         ("\U0001101c", "brm_NYA"),
                     "brahmi-tta":
                         ("\U0001101d", "brm_TTA"),
                     "brahmi-ttha":
                         ("\U0001101e", "brm_TTHA"),
                     "brahmi-dda":
                         ("\U0001101f", "brm_DDA"),
                     "brahmi-ddha":
                         ("\U00011020", "brm_DDHA"),
                     "brahmi-nna":
                         ("\U00011021", "brm_NNA"),
                     "brahmi-ta":
                         ("\U00011022", "brm_TA"),
                     "brahmi-tha":
                         ("\U00011023", "brm_THA"),
                     "brahmi-da":
                         ("\U00011024", "brm_DA"),
                     "brahmi-dha":
                         ("\U00011025", "brm_DHA"),
                     "brahmi-na":
                         ("\U00011026", "brm_NA"),
                     "brahmi-pa":
                         ("\U00011027", "brm_PA"),
                     "brahmi-pha":
                         ("\U00011028", "brm_PHA"),
                     "brahmi-ba":
                         ("\U00011029", "brm_BA"),
                     "brahmi-bha":
                         ("\U0001102a", "brm_BHA"),
                     "brahmi-ma":
                         ("\U0001102b", "brm_MA"),
                     "brahmi-ya":
                         ("\U0001102c", "brm_YA"),
                     "brahmi-ra":
                         ("\U0001102d", "brm_RA"),
                     "brahmi-la":
                         ("\U0001102e", "brm_LA"),
                     "brahmi-va":
                         ("\U0001102f", "brm_VA"),
                     "brahmi-sha":
                         ("\U00011030", "brm_SHA"),
                     "brahmi-ssa":
                         ("\U00011031", "brm_SSA"),
                     "brahmi-sa":
                         ("\U00011032", "SA"),
                     "brahmi-ha":
                         ("\U00011033", "brm_HA"),
                     "brahmi-lla":
                         ("\U00011034", "brm_LLA"),
                     "brahmi-vowel-sign-aa":
                         ("\U00011038", "brm_vowelAA"),
                     "brahmi-vowel-sign-i":
                         ("\U0001103a", "brm_vowelI"),
                     "brahmi-vowel-sign-ii":
                         ("\U0001103b", "brm_vowelII"),
                     "brahmi-vowel-sign-u":
                         ("\U0001103c", "brm_vowelU"),
                     "brahmi-vowel-sign-uu":
                         ("\U0001103d", "brm_vowelUU"),
                     "brahmi-vowel-sign-vocalic-r":
                         ("\U0001103e", "brm_VOCALIC_R"),
                     "brahmi-vowel-sign-e":
                         ("\U00011042", "brm_vowelEE"),
                     "brahmi-vowel-sign-ai":
                         ("\U00011043", "brm_vowelAI"),
                     "brahmi-vowel-sign-o":
                         ("\U00011044", "brm_vowelOO"),
                     "brahmi-vowel-sign-au":
                         ("\U00011045", "brm_vowelAU"),
                     "brahmi-virama":
                         ("\U00011046", "brm_virama"),
                     "brahmi-danda":
                         ("\U00011047", "brm_danda"),
                     "brahmi-double-danda":
                         ("\U00011048", "brm_doubledanda"),
                     "brahmi-digit-zero":
                         ("\U00011066", "brm_digit0"),
                     "brahmi-digit-one":
                         ("\U00011067", "brm_digit1"),
                     "brahmi-digit-two":
                         ("\U00011068", "brm_digit2"),
                     "brahmi-digit-three":
                         ("\U00011069", "brm_digit3"),
                     "brahmi-digit-four":
                         ("\U0001106a", "brm_digit4"),
                     "brahmi-digit-five":
                         ("\U0001106b", "brm_digit5"),
                     "brahmi-digit-six":
                         ("\U0001106c", "brm_digit6"),
                     "brahmi-digit-seven":
                         ("\U0001106d", "brm_digit7"),
                     "brahmi-digit-eight":
                         ("\U0001106e", "brm_digit8"),
                     "brahmi-digit-nine":
                         ("\U0001106f", "brm_digit9"),
                     "osage-capital-a":
                         ("\U000104b0", "u104B0"),
                     "osage-capital-ai":
                         ("\U000104b1", "u104B1"),
                     "osage-capital-ain":
                         ("\U000104b2", "u104B2"),
                     "osage-capital-ah":
                         ("\U000104b3", "u104B3"),
                     "osage-capital-bra":
                         ("\U000104b4", "u104B4"),
                     "osage-capital-cha":
                         ("\U000104b5", "u104B5"),
                     "osage-capital-ehcha":
                         ("\U000104b6", "u104B6"),
                     "osage-capital-e":
                         ("\U000104b7", "u104B7"),
                     "osage-capital-ein":
                         ("\U000104b8", "u104B8"),
                     "osage-capital-ha":
                         ("\U000104b9", "u104B9"),
                     "osage-capital-hya":
                         ("\U000104ba", "u104BA"),
                     "osage-capital-i":
                         ("\U000104bb", "u104BB"),
                     "osage-capital-ka":
                         ("\U000104bc", "u104BC"),
                     "osage-capital-ehka":
                         ("\U000104bd", "u104BD"),
                     "osage-capital-kya":
                         ("\U000104be", "u104BE"),
                     "osage-capital-la":
                         ("\U000104bf", "u104BF"),
                     "osage-capital-ma":
                         ("\U000104c0", "u104C0"),
                     "osage-capital-na":
                         ("\U000104c1", "u104C1"),
                     "osage-capital-o":
                         ("\U000104c2", "u104C2"),
                     "osage-capital-oin":
                         ("\U000104c3", "u104C3"),
                     "osage-capital-pa":
                         ("\U000104c4", "u104C4"),
                     "osage-capital-ehpa":
                         ("\U000104c5", "u104C5"),
                     "osage-capital-sa":
                         ("\U000104c6", "u104C6"),
                     "osage-capital-sha":
                         ("\U000104c7", "u104C7"),
                     "osage-capital-ta":
                         ("\U000104c8", "u104C8"),
                     "osage-capital-ehta":
                         ("\U000104c9", "u104C9"),
                     "osage-capital-tsa":
                         ("\U000104ca", "u104CA"),
                     "osage-capital-ehtsa":
                         ("\U000104cb", "u104CB"),
                     "osage-capital-tsha":
                         ("\U000104cc", "u104CC"),
                     "osage-capital-dha":
                         ("\U000104cd", "u104CD"),
                     "osage-capital-u":
                         ("\U000104ce", "u104CE"),
                     "osage-capital-wa":
                         ("\U000104cf", "u104CF"),
                     "osage-capital-kha":
                         ("\U000104d0", "u104D0"),
                     "osage-capital-gha":
                         ("\U000104d1", "u104D1"),
                     "osage-capital-za":
                         ("\U000104d2", "u104D2"),
                     "osage-capital-zha":
                         ("\U000104d3", "u104D3"),
                     "osage-small-a":
                         ("\U000104d8", "u104D8"),
                     "osage-small-ai":
                         ("\U000104d9", "u104D9"),
                     "osage-small-ain":
                         ("\U000104da", "u104DA"),
                     "osage-small-ah":
                         ("\U000104db", "u104DB"),
                     "osage-small-bra":
                         ("\U000104dc", "u104DC"),
                     "osage-small-cha":
                         ("\U000104dd", "u104DD"),
                     "osage-small-ehcha":
                         ("\U000104de", "u104DE"),
                     "osage-small-e":
                         ("\U000104df", "u104DF"),
                     "osage-small-ein":
                         ("\U000104e0", "u104E0"),
                     "osage-small-ha":
                         ("\U000104e1", "u104E1"),
                     "osage-small-hya":
                         ("\U000104e2", "u104E2"),
                     "osage-small-i":
                         ("\U000104e3", "u104E3"),
                     "osage-small-ka":
                         ("\U000104e4", "u104E4"),
                     "osage-small-ehka":
                         ("\U000104e5", "u104E5"),
                     "osage-small-kya":
                         ("\U000104e6", "u104E6"),
                     "osage-small-la":
                         ("\U000104e7", "u104E7"),
                     "osage-small-ma":
                         ("\U000104e8", "u104E8"),
                     "osage-small-na":
                         ("\U000104e9", "u104E9"),
                     "osage-small-o":
                         ("\U000104ea", "u104EA"),
                     "osage-small-oin":
                         ("\U000104eb", "u104EB"),
                     "osage-small-pa":
                         ("\U000104ec", "u104EC"),
                     "osage-small-ehpa":
                         ("\U000104ed", "u104ED"),
                     "osage-small-sa":
                         ("\U000104ee", "u104EE"),
                     "osage-small-sha":
                         ("\U000104ef", "u104EF"),
                     "osage-small-ta":
                         ("\U000104f0", "u104F0"),
                     "osage-small-ehta":
                         ("\U000104f1", "u104F1"),
                     "osage-small-tsa":
                         ("\U000104f2", "u104F2"),
                     "osage-small-ehtsa":
                         ("\U000104f3", "u104F3"),
                     "osage-small-tsha":
                         ("\U000104f4", "u104F4"),
                     "osage-small-dha":
                         ("\U000104f5", "u104F5"),
                     "osage-small-u":
                         ("\U000104f6", "u104F6"),
                     "osage-small-wa":
                         ("\U000104f7", "u104F7"),
                     "osage-small-kha":
                         ("\U000104f8", "u104F8"),
                     "osage-small-gha":
                         ("\U000104f9", "u104F9"),
                     "osage-small-za":
                         ("\U000104fa", "u104FA"),
                     "osage-small-zha":
                         ("\U000104fb", "u104FB"),
                     # Lepcha / Bamum glyph-name aliases
                     # (compiler171 real-use: hinting
                     # Noto Sans Lepcha, Modify Noto
                     # Sans Bamum; post names uni1C00 /
                     # uniA6A0 etc. in those fonts).
                     "lepcha-ka":
                         ("\u1c00", "uni1C00"),
                     "lepcha-kla":
                         ("\u1c01", "uni1C01"),
                     "lepcha-kha":
                         ("\u1c02", "uni1C02"),
                     "lepcha-ga":
                         ("\u1c03", "uni1C03"),
                     "lepcha-gla":
                         ("\u1c04", "uni1C04"),
                     "lepcha-nga":
                         ("\u1c05", "uni1C05"),
                     "lepcha-ca":
                         ("\u1c06", "uni1C06"),
                     "lepcha-cha":
                         ("\u1c07", "uni1C07"),
                     "lepcha-ja":
                         ("\u1c08", "uni1C08"),
                     "lepcha-nya":
                         ("\u1c09", "uni1C09"),
                     "lepcha-ta":
                         ("\u1c0a", "uni1C0A"),
                     "lepcha-tha":
                         ("\u1c0b", "uni1C0B"),
                     "lepcha-da":
                         ("\u1c0c", "uni1C0C"),
                     "lepcha-na":
                         ("\u1c0d", "uni1C0D"),
                     "lepcha-pa":
                         ("\u1c0e", "uni1C0E"),
                     "lepcha-pla":
                         ("\u1c0f", "uni1C0F"),
                     "lepcha-pha":
                         ("\u1c10", "uni1C10"),
                     "lepcha-fa":
                         ("\u1c11", "uni1C11"),
                     "lepcha-fla":
                         ("\u1c12", "uni1C12"),
                     "lepcha-ba":
                         ("\u1c13", "uni1C13"),
                     "lepcha-bla":
                         ("\u1c14", "uni1C14"),
                     "lepcha-ma":
                         ("\u1c15", "uni1C15"),
                     "lepcha-mla":
                         ("\u1c16", "uni1C16"),
                     "lepcha-tsa":
                         ("\u1c17", "uni1C17"),
                     "lepcha-tsha":
                         ("\u1c18", "uni1C18"),
                     "lepcha-dza":
                         ("\u1c19", "uni1C19"),
                     "lepcha-ya":
                         ("\u1c1a", "uni1C1A"),
                     "lepcha-ra":
                         ("\u1c1b", "uni1C1B"),
                     "lepcha-la":
                         ("\u1c1c", "uni1C1C"),
                     "lepcha-ha":
                         ("\u1c1d", "uni1C1D"),
                     "lepcha-hla":
                         ("\u1c1e", "uni1C1E"),
                     "lepcha-va":
                         ("\u1c1f", "uni1C1F"),
                     "lepcha-sa":
                         ("\u1c20", "uni1C20"),
                     "lepcha-sha":
                         ("\u1c21", "uni1C21"),
                     "lepcha-wa":
                         ("\u1c22", "uni1C22"),
                     "lepcha-a":
                         ("\u1c23", "uni1C23"),
                     "lepcha-subjoined-ya":
                         ("\u1c24", "uni1C24"),
                     "lepcha-subjoined-ra":
                         ("\u1c25", "uni1C25"),
                     "lepcha-vowel-sign-aa":
                         ("\u1c26", "uni1C26"),
                     "lepcha-vowel-sign-i":
                         ("\u1c27", "uni1C27"),
                     "lepcha-vowel-sign-o":
                         ("\u1c28", "uni1C28"),
                     "lepcha-vowel-sign-oo":
                         ("\u1c29", "uni1C29"),
                     "lepcha-vowel-sign-u":
                         ("\u1c2a", "uni1C2A"),
                     "lepcha-vowel-sign-uu":
                         ("\u1c2b", "uni1C2B"),
                     "lepcha-vowel-sign-e":
                         ("\u1c2c", "uni1C2C"),
                     "lepcha-consonant-sign-k":
                         ("\u1c2d", "uni1C2D"),
                     "lepcha-consonant-sign-m":
                         ("\u1c2e", "uni1C2E"),
                     "lepcha-consonant-sign-l":
                         ("\u1c2f", "uni1C2F"),
                     "lepcha-consonant-sign-n":
                         ("\u1c30", "uni1C30"),
                     "lepcha-consonant-sign-p":
                         ("\u1c31", "uni1C31"),
                     "lepcha-consonant-sign-r":
                         ("\u1c32", "uni1C32"),
                     "lepcha-consonant-sign-t":
                         ("\u1c33", "uni1C33"),
                     "lepcha-consonant-sign-nyin-do":
                         ("\u1c34", "uni1C34"),
                     "lepcha-consonant-sign-kang":
                         ("\u1c35", "uni1C35"),
                     "lepcha-sign-ran":
                         ("\u1c36", "uni1C36"),
                     "lepcha-sign-nukta":
                         ("\u1c37", "uni1C37"),
                     "lepcha-punctuation-ta-rol":
                         ("\u1c3b", "uni1C3B"),
                     "lepcha-punctuation-nyet-thyoom-ta-rol":
                         ("\u1c3c", "uni1C3C"),
                     "lepcha-punctuation-cer-wa":
                         ("\u1c3d", "uni1C3D"),
                     "lepcha-punctuation-tshook-cer-wa":
                         ("\u1c3e", "uni1C3E"),
                     "lepcha-punctuation-tshook":
                         ("\u1c3f", "uni1C3F"),
                     "lepcha-digit-zero":
                         ("\u1c40", "uni1C40"),
                     "lepcha-digit-one":
                         ("\u1c41", "uni1C41"),
                     "lepcha-digit-two":
                         ("\u1c42", "uni1C42"),
                     "lepcha-digit-three":
                         ("\u1c43", "uni1C43"),
                     "lepcha-digit-four":
                         ("\u1c44", "uni1C44"),
                     "lepcha-digit-five":
                         ("\u1c45", "uni1C45"),
                     "lepcha-digit-six":
                         ("\u1c46", "uni1C46"),
                     "lepcha-digit-seven":
                         ("\u1c47", "uni1C47"),
                     "lepcha-digit-eight":
                         ("\u1c48", "uni1C48"),
                     "lepcha-digit-nine":
                         ("\u1c49", "uni1C49"),
                     "lepcha-tta":
                         ("\u1c4d", "uni1C4D"),
                     "lepcha-ttha":
                         ("\u1c4e", "uni1C4E"),
                     "lepcha-dda":
                         ("\u1c4f", "uni1C4F"),
                     "bamum-a":
                         ("\ua6a0", "uniA6A0"),
                     "bamum-ka":
                         ("\ua6a1", "uniA6A1"),
                     "bamum-u":
                         ("\ua6a2", "uniA6A2"),
                     "bamum-ku":
                         ("\ua6a3", "uniA6A3"),
                     "bamum-ee":
                         ("\ua6a4", "uniA6A4"),
                     "bamum-ree":
                         ("\ua6a5", "uniA6A5"),
                     "bamum-tae":
                         ("\ua6a6", "uniA6A6"),
                     "bamum-o":
                         ("\ua6a7", "uniA6A7"),
                     "bamum-nyi":
                         ("\ua6a8", "uniA6A8"),
                     "bamum-i":
                         ("\ua6a9", "uniA6A9"),
                     "bamum-la":
                         ("\ua6aa", "uniA6AA"),
                     "bamum-pa":
                         ("\ua6ab", "uniA6AB"),
                     "bamum-rii":
                         ("\ua6ac", "uniA6AC"),
                     "bamum-riee":
                         ("\ua6ad", "uniA6AD"),
                     "bamum-leeee":
                         ("\ua6ae", "uniA6AE"),
                     "bamum-meeee":
                         ("\ua6af", "uniA6AF"),
                     "bamum-taa":
                         ("\ua6b0", "uniA6B0"),
                     "bamum-ndaa":
                         ("\ua6b1", "uniA6B1"),
                     "bamum-njaem":
                         ("\ua6b2", "uniA6B2"),
                     "bamum-m":
                         ("\ua6b3", "uniA6B3"),
                     "bamum-suu":
                         ("\ua6b4", "uniA6B4"),
                     "bamum-mu":
                         ("\ua6b5", "uniA6B5"),
                     "bamum-shii":
                         ("\ua6b6", "uniA6B6"),
                     "bamum-si":
                         ("\ua6b7", "uniA6B7"),
                     "bamum-sheux":
                         ("\ua6b8", "uniA6B8"),
                     "bamum-seux":
                         ("\ua6b9", "uniA6B9"),
                     "bamum-kyee":
                         ("\ua6ba", "uniA6BA"),
                     "bamum-ket":
                         ("\ua6bb", "uniA6BB"),
                     "bamum-nuae":
                         ("\ua6bc", "uniA6BC"),
                     "bamum-nu":
                         ("\ua6bd", "uniA6BD"),
                     "bamum-njuae":
                         ("\ua6be", "uniA6BE"),
                     "bamum-yoq":
                         ("\ua6bf", "uniA6BF"),
                     "bamum-shu":
                         ("\ua6c0", "uniA6C0"),
                     "bamum-yuq":
                         ("\ua6c1", "uniA6C1"),
                     "bamum-ya":
                         ("\ua6c2", "uniA6C2"),
                     "bamum-nsha":
                         ("\ua6c3", "uniA6C3"),
                     "bamum-keux":
                         ("\ua6c4", "uniA6C4"),
                     "bamum-peux":
                         ("\ua6c5", "uniA6C5"),
                     "bamum-njee":
                         ("\ua6c6", "uniA6C6"),
                     "bamum-ntee":
                         ("\ua6c7", "uniA6C7"),
                     "bamum-pue":
                         ("\ua6c8", "uniA6C8"),
                     "bamum-wue":
                         ("\ua6c9", "uniA6C9"),
                     "bamum-pee":
                         ("\ua6ca", "uniA6CA"),
                     "bamum-fee":
                         ("\ua6cb", "uniA6CB"),
                     "bamum-ru":
                         ("\ua6cc", "uniA6CC"),
                     "bamum-lu":
                         ("\ua6cd", "uniA6CD"),
                     "bamum-mi":
                         ("\ua6ce", "uniA6CE"),
                     "bamum-ni":
                         ("\ua6cf", "uniA6CF"),
                     "bamum-reux":
                         ("\ua6d0", "uniA6D0"),
                     "bamum-rae":
                         ("\ua6d1", "uniA6D1"),
                     "bamum-ken":
                         ("\ua6d2", "uniA6D2"),
                     "bamum-ngkwaen":
                         ("\ua6d3", "uniA6D3"),
                     "bamum-ngga":
                         ("\ua6d4", "uniA6D4"),
                     "bamum-nga":
                         ("\ua6d5", "uniA6D5"),
                     "bamum-sho":
                         ("\ua6d6", "uniA6D6"),
                     "bamum-puae":
                         ("\ua6d7", "uniA6D7"),
                     "bamum-fu":
                         ("\ua6d8", "uniA6D8"),
                     "bamum-fom":
                         ("\ua6d9", "uniA6D9"),
                     "bamum-wa":
                         ("\ua6da", "uniA6DA"),
                     "bamum-na":
                         ("\ua6db", "uniA6DB"),
                     "bamum-li":
                         ("\ua6dc", "uniA6DC"),
                     "bamum-pi":
                         ("\ua6dd", "uniA6DD"),
                     "bamum-loq":
                         ("\ua6de", "uniA6DE"),
                     "bamum-ko":
                         ("\ua6df", "uniA6DF"),
                     "bamum-mben":
                         ("\ua6e0", "uniA6E0"),
                     "bamum-ren":
                         ("\ua6e1", "uniA6E1"),
                     "bamum-men":
                         ("\ua6e2", "uniA6E2"),
                     "bamum-ma":
                         ("\ua6e3", "uniA6E3"),
                     "bamum-ti":
                         ("\ua6e4", "uniA6E4"),
                     "bamum-ki":
                         ("\ua6e5", "uniA6E5"),
                     "bamum-mo":
                         ("\ua6e6", "uniA6E6"),
                     "bamum-mbaa":
                         ("\ua6e7", "uniA6E7"),
                     "bamum-tet":
                         ("\ua6e8", "uniA6E8"),
                     "bamum-kpa":
                         ("\ua6e9", "uniA6E9"),
                     "bamum-ten":
                         ("\ua6ea", "uniA6EA"),
                     "bamum-ntuu":
                         ("\ua6eb", "uniA6EB"),
                     "bamum-samba":
                         ("\ua6ec", "uniA6EC"),
                     "bamum-faamae":
                         ("\ua6ed", "uniA6ED"),
                     "bamum-kovuu":
                         ("\ua6ee", "uniA6EE"),
                     "bamum-koghom":
                         ("\ua6ef", "uniA6EF"),
                     "bamum-combining-mark-koqndon":
                         ("\ua6f0", "uniA6F0"),
                     "bamum-combining-mark-tukwentis":
                         ("\ua6f1", "uniA6F1"),
                     "bamum-njaemli":
                         ("\ua6f2", "uniA6F2"),
                     "bamum-full-stop":
                         ("\ua6f3", "uniA6F3"),
                     "bamum-colon":
                         ("\ua6f4", "uniA6F4"),
                     "bamum-comma":
                         ("\ua6f5", "uniA6F5"),
                     "bamum-semicolon":
                         ("\ua6f6", "uniA6F6"),
                     "bamum-question-mark":
                         ("\ua6f7", "uniA6F7"),
                     # Warang Citi / Chakma
                     # glyph-name aliases
                     # (compiler172 real-use:
                     # hinting Noto Sans Warang
                     # Citi, Modify Noto Sans
                     # Chakma; post names
                     # NGAA_wara / aa_chakma
                     # etc. in those fonts).
                     "warang-citi-capital-ngaa":
                         ("\U000118a0", "NGAA_wara"),
                     "warang-citi-capital-a":
                         ("\U000118a1", "A_wara"),
                     "warang-citi-capital-wi":
                         ("\U000118a2", "WI_wara"),
                     "warang-citi-capital-yu":
                         ("\U000118a3", "YU_wara"),
                     "warang-citi-capital-ya":
                         ("\U000118a4", "YA_wara"),
                     "warang-citi-capital-yo":
                         ("\U000118a5", "YO_wara"),
                     "warang-citi-capital-ii":
                         ("\U000118a6", "II_wara"),
                     "warang-citi-capital-uu":
                         ("\U000118a7", "UU_wara"),
                     "warang-citi-capital-e":
                         ("\U000118a8", "E_wara"),
                     "warang-citi-capital-o":
                         ("\U000118a9", "O_wara"),
                     "warang-citi-capital-ang":
                         ("\U000118aa", "ANG_wara"),
                     "warang-citi-capital-ga":
                         ("\U000118ab", "GA_wara"),
                     "warang-citi-capital-ko":
                         ("\U000118ac", "KO_wara"),
                     "warang-citi-capital-eny":
                         ("\U000118ad", "ENY_wara"),
                     "warang-citi-capital-yuj":
                         ("\U000118ae", "YUJ_wara"),
                     "warang-citi-capital-uc":
                         ("\U000118af", "UC_wara"),
                     "warang-citi-capital-enn":
                         ("\U000118b0", "ENN_wara"),
                     "warang-citi-capital-odd":
                         ("\U000118b1", "ODD_wara"),
                     "warang-citi-capital-tte":
                         ("\U000118b2", "TTE_wara"),
                     "warang-citi-capital-nung":
                         ("\U000118b3", "NUNG_wara"),
                     "warang-citi-capital-da":
                         ("\U000118b4", "DA_wara"),
                     "warang-citi-capital-at":
                         ("\U000118b5", "AT_wara"),
                     "warang-citi-capital-am":
                         ("\U000118b6", "AM_wara"),
                     "warang-citi-capital-bu":
                         ("\U000118b7", "BU_wara"),
                     "warang-citi-capital-pu":
                         ("\U000118b8", "PU_wara"),
                     "warang-citi-capital-hiyo":
                         ("\U000118b9", "HIYO_wara"),
                     "warang-citi-capital-holo":
                         ("\U000118ba", "HOLO_wara"),
                     "warang-citi-capital-horr":
                         ("\U000118bb", "HORR_wara"),
                     "warang-citi-capital-har":
                         ("\U000118bc", "HAR_wara"),
                     "warang-citi-capital-ssuu":
                         ("\U000118bd", "SSUU_wara"),
                     "warang-citi-capital-sii":
                         ("\U000118be", "SII_wara"),
                     "warang-citi-capital-viyo":
                         ("\U000118bf", "VIYO_wara"),
                     "warang-citi-small-ngaa":
                         ("\U000118c0", "ngaa_wara"),
                     "warang-citi-small-a":
                         ("\U000118c1", "a_wara"),
                     "warang-citi-small-wi":
                         ("\U000118c2", "wi_wara"),
                     "warang-citi-small-yu":
                         ("\U000118c3", "yu_wara"),
                     "warang-citi-small-ya":
                         ("\U000118c4", "ya_wara"),
                     "warang-citi-small-yo":
                         ("\U000118c5", "yo_wara"),
                     "warang-citi-small-ii":
                         ("\U000118c6", "ii_wara"),
                     "warang-citi-small-uu":
                         ("\U000118c7", "uu_wara"),
                     "warang-citi-small-e":
                         ("\U000118c8", "e_wara"),
                     "warang-citi-small-o":
                         ("\U000118c9", "o_wara"),
                     "warang-citi-small-ang":
                         ("\U000118ca", "ang_wara"),
                     "warang-citi-small-ga":
                         ("\U000118cb", "ga_wara"),
                     "warang-citi-small-ko":
                         ("\U000118cc", "ko_wara"),
                     "warang-citi-small-eny":
                         ("\U000118cd", "eny_wara"),
                     "warang-citi-small-yuj":
                         ("\U000118ce", "yuj_wara"),
                     "warang-citi-small-uc":
                         ("\U000118cf", "uc_wara"),
                     "warang-citi-small-enn":
                         ("\U000118d0", "enn_wara"),
                     "warang-citi-small-odd":
                         ("\U000118d1", "odd_wara"),
                     "warang-citi-small-tte":
                         ("\U000118d2", "tte_wara"),
                     "warang-citi-small-nung":
                         ("\U000118d3", "nung_wara"),
                     "warang-citi-small-da":
                         ("\U000118d4", "da_wara"),
                     "warang-citi-small-at":
                         ("\U000118d5", "at_wara"),
                     "warang-citi-small-am":
                         ("\U000118d6", "am_wara"),
                     "warang-citi-small-bu":
                         ("\U000118d7", "bu_wara"),
                     "warang-citi-small-pu":
                         ("\U000118d8", "pu_wara"),
                     "warang-citi-small-hiyo":
                         ("\U000118d9", "hiyo_wara"),
                     "warang-citi-small-holo":
                         ("\U000118da", "holo_wara"),
                     "warang-citi-small-horr":
                         ("\U000118db", "horr_wara"),
                     "warang-citi-small-har":
                         ("\U000118dc", "har_wara"),
                     "warang-citi-small-ssuu":
                         ("\U000118dd", "ssuu_wara"),
                     "warang-citi-small-sii":
                         ("\U000118de", "sii_wara"),
                     "warang-citi-small-viyo":
                         ("\U000118df", "viyo_wara"),
                     "warang-citi-digit-zero":
                         ("\U000118e0", "zero_wara"),
                     "warang-citi-digit-one":
                         ("\U000118e1", "one_wara"),
                     "warang-citi-digit-two":
                         ("\U000118e2", "two_wara"),
                     "warang-citi-digit-three":
                         ("\U000118e3", "three_wara"),
                     "warang-citi-digit-four":
                         ("\U000118e4", "four_wara"),
                     "warang-citi-digit-five":
                         ("\U000118e5", "five_wara"),
                     "warang-citi-digit-six":
                         ("\U000118e6", "six_wara"),
                     "warang-citi-digit-seven":
                         ("\U000118e7", "seven_wara"),
                     "warang-citi-digit-eight":
                         ("\U000118e8", "eight_wara"),
                     "warang-citi-digit-nine":
                         ("\U000118e9", "nine_wara"),
                     "warang-citi-number-ten":
                         ("\U000118ea", "ten_wara"),
                     "warang-citi-number-twenty":
                         ("\U000118eb", "twenty_wara"),
                     "warang-citi-number-thirty":
                         ("\U000118ec", "thirty_wara"),
                     "warang-citi-number-forty":
                         ("\U000118ed", "forty_wara"),
                     "warang-citi-number-fifty":
                         ("\U000118ee", "fifty_wara"),
                     "warang-citi-number-sixty":
                         ("\U000118ef", "sixty_wara"),
                     "warang-citi-number-seventy":
                         ("\U000118f0", "seventy_wara"),
                     "warang-citi-number-eighty":
                         ("\U000118f1", "eighty_wara"),
                     "warang-citi-number-ninety":
                         ("\U000118f2", "ninety_wara"),
                     "chakma-sign-candrabindu":
                         ("\U00011100", "candrabindu_chakma"),
                     "chakma-sign-anusvara":
                         ("\U00011101", "anusvara_chakma"),
                     "chakma-sign-visarga":
                         ("\U00011102", "visarga_chakma"),
                     "chakma-aa":
                         ("\U00011103", "aa_chakma"),
                     "chakma-i":
                         ("\U00011104", "i_chakma"),
                     "chakma-u":
                         ("\U00011105", "u_chakma"),
                     "chakma-e":
                         ("\U00011106", "e_chakma"),
                     "chakma-kaa":
                         ("\U00011107", "kaa_chakma"),
                     "chakma-khaa":
                         ("\U00011108", "khaa_chakma"),
                     "chakma-gaa":
                         ("\U00011109", "gaa_chakma"),
                     "chakma-ghaa":
                         ("\U0001110a", "ghaa_chakma"),
                     "chakma-ngaa":
                         ("\U0001110b", "ngaa_chakma"),
                     "chakma-caa":
                         ("\U0001110c", "caa_chakma"),
                     "chakma-chaa":
                         ("\U0001110d", "chaa_chakma"),
                     "chakma-jaa":
                         ("\U0001110e", "jaa_chakma"),
                     "chakma-jhaa":
                         ("\U0001110f", "jhaa_chakma"),
                     "chakma-nyaa":
                         ("\U00011110", "nyaa_chakma"),
                     "chakma-ttaa":
                         ("\U00011111", "ttaa_chakma"),
                     "chakma-tthaa":
                         ("\U00011112", "tthaa_chakma"),
                     "chakma-ddaa":
                         ("\U00011113", "ddaa_chakma"),
                     "chakma-ddhaa":
                         ("\U00011114", "ddhaa_chakma"),
                     "chakma-nnaa":
                         ("\U00011115", "nnaa_chakma"),
                     "chakma-taa":
                         ("\U00011116", "taa_chakma"),
                     "chakma-thaa":
                         ("\U00011117", "thaa_chakma"),
                     "chakma-daa":
                         ("\U00011118", "daa_chakma"),
                     "chakma-dhaa":
                         ("\U00011119", "dhaa_chakma"),
                     "chakma-naa":
                         ("\U0001111a", "naa_chakma"),
                     "chakma-paa":
                         ("\U0001111b", "paa_chakma"),
                     "chakma-phaa":
                         ("\U0001111c", "phaa_chakma"),
                     "chakma-baa":
                         ("\U0001111d", "baa_chakma"),
                     "chakma-bhaa":
                         ("\U0001111e", "bhaa_chakma"),
                     "chakma-maa":
                         ("\U0001111f", "maa_chakma"),
                     "chakma-yyaa":
                         ("\U00011120", "yyaa_chakma"),
                     "chakma-yaa":
                         ("\U00011121", "yaa_chakma"),
                     "chakma-raa":
                         ("\U00011122", "raa_chakma"),
                     "chakma-laa":
                         ("\U00011123", "laa_chakma"),
                     "chakma-waa":
                         ("\U00011124", "waa_chakma"),
                     "chakma-saa":
                         ("\U00011125", "saa_chakma"),
                     "chakma-haa":
                         ("\U00011126", "haa_chakma"),
                     "chakma-vowel-sign-a":
                         ("\U00011127", "aMatra_chakma"),
                     "chakma-vowel-sign-i":
                         ("\U00011128", "iMatra_chakma"),
                     "chakma-vowel-sign-ii":
                         ("\U00011129", "iiMatra_chakma"),
                     "chakma-vowel-sign-u":
                         ("\U0001112a", "uMatra_chakma"),
                     "chakma-vowel-sign-uu":
                         ("\U0001112b", "uuMatra_chakma"),
                     "chakma-vowel-sign-e":
                         ("\U0001112c", "eMatra_chakma"),
                     "chakma-vowel-sign-ai":
                         ("\U0001112d", "aiMatra_chakma"),
                     "chakma-vowel-sign-o":
                         ("\U0001112e", "oMatra_chakma"),
                     "chakma-vowel-sign-au":
                         ("\U0001112f", "auMatra_chakma"),
                     "chakma-vowel-sign-oi":
                         ("\U00011130", "oiMatra_chakma"),
                     "chakma-o-mark":
                         ("\U00011131", "oMark_chakma"),
                     "chakma-au-mark":
                         ("\U00011132", "auMark_chakma"),
                     "chakma-virama":
                         ("\U00011133", "virama_chakma"),
                     "chakma-maayyaa":
                         ("\U00011134", "maayyaa_chakma"),
                     "chakma-digit-zero":
                         ("\U00011136", "zero_chakma"),
                     "chakma-digit-one":
                         ("\U00011137", "one_chakma"),
                     "chakma-digit-two":
                         ("\U00011138", "two_chakma"),
                     "chakma-digit-three":
                         ("\U00011139", "three_chakma"),
                     "chakma-digit-four":
                         ("\U0001113a", "four_chakma"),
                     "chakma-digit-five":
                         ("\U0001113b", "five_chakma"),
                     "chakma-digit-six":
                         ("\U0001113c", "six_chakma"),
                     "chakma-digit-seven":
                         ("\U0001113d", "seven_chakma"),
                     "chakma-digit-eight":
                         ("\U0001113e", "eight_chakma"),
                     "chakma-digit-nine":
                         ("\U0001113f", "nine_chakma"),
                     "chakma-section-mark":
                         ("\U00011140", "section_chakma"),
                     "chakma-danda":
                         ("\U00011141", "danda_chakma"),
                     "chakma-double-danda":
                         ("\U00011142", "doubledanda_chakma"),
                     "chakma-question-mark":
                         ("\U00011143", "question_chakma"),
                     "chakma-lhaa":
                         ("\U00011144", "lhaa_chakma"),
                     "chakma-vowel-sign-aa":
                         ("\U00011145", "aaMatra_chakma"),
                     "chakma-vowel-sign-ei":
                         ("\U00011146", "eiMatra_chakma"),
                     # Miao / Hanifi Rohingya
                     # (compiler173 real-use:
                     # hinting Noto Sans Miao,
                     # Modify Noto Sans Hanifi
                     # Rohingya; post names
                     # u16F00 / ma-rohg measured
                     # in those fonts).
                     "miao-letter-pa":
                         ("\U00016f00", "u16F00"),
                     "miao-letter-ba":
                         ("\U00016f01", "u16F01"),
                     "miao-letter-yi-pa":
                         ("\U00016f02", "u16F02"),
                     "miao-letter-pla":
                         ("\U00016f03", "u16F03"),
                     "miao-letter-ma":
                         ("\U00016f04", "u16F04"),
                     "miao-letter-mha":
                         ("\U00016f05", "u16F05"),
                     "miao-letter-archaic-ma":
                         ("\U00016f06", "u16F06"),
                     "miao-letter-fa":
                         ("\U00016f07", "u16F07"),
                     "miao-letter-va":
                         ("\U00016f08", "u16F08"),
                     "miao-letter-vfa":
                         ("\U00016f09", "u16F09"),
                     "miao-letter-ta":
                         ("\U00016f0a", "u16F0A"),
                     "miao-letter-da":
                         ("\U00016f0b", "u16F0B"),
                     "miao-letter-yi-tta":
                         ("\U00016f0c", "u16F0C"),
                     "miao-letter-yi-ta":
                         ("\U00016f0d", "u16F0D"),
                     "miao-letter-tta":
                         ("\U00016f0e", "u16F0E"),
                     "miao-letter-dda":
                         ("\U00016f0f", "u16F0F"),
                     "miao-letter-na":
                         ("\U00016f10", "u16F10"),
                     "miao-letter-nha":
                         ("\U00016f11", "u16F11"),
                     "miao-letter-yi-nna":
                         ("\U00016f12", "u16F12"),
                     "miao-letter-archaic-na":
                         ("\U00016f13", "u16F13"),
                     "miao-letter-nna":
                         ("\U00016f14", "u16F14"),
                     "miao-letter-nnha":
                         ("\U00016f15", "u16F15"),
                     "miao-letter-la":
                         ("\U00016f16", "u16F16"),
                     "miao-letter-lya":
                         ("\U00016f17", "u16F17"),
                     "miao-letter-lha":
                         ("\U00016f18", "u16F18"),
                     "miao-letter-lhya":
                         ("\U00016f19", "u16F19"),
                     "miao-letter-tlha":
                         ("\U00016f1a", "u16F1A"),
                     "miao-letter-dlha":
                         ("\U00016f1b", "u16F1B"),
                     "miao-letter-tlhya":
                         ("\U00016f1c", "u16F1C"),
                     "miao-letter-dlhya":
                         ("\U00016f1d", "u16F1D"),
                     "miao-letter-ka":
                         ("\U00016f1e", "u16F1E"),
                     "miao-letter-ga":
                         ("\U00016f1f", "u16F1F"),
                     "miao-letter-yi-ka":
                         ("\U00016f20", "u16F20"),
                     "miao-letter-qa":
                         ("\U00016f21", "u16F21"),
                     "miao-letter-qga":
                         ("\U00016f22", "u16F22"),
                     "miao-letter-nga":
                         ("\U00016f23", "u16F23"),
                     "miao-letter-ngha":
                         ("\U00016f24", "u16F24"),
                     "miao-letter-archaic-nga":
                         ("\U00016f25", "u16F25"),
                     "miao-letter-ha":
                         ("\U00016f26", "u16F26"),
                     "miao-letter-xa":
                         ("\U00016f27", "u16F27"),
                     "miao-letter-gha":
                         ("\U00016f28", "u16F28"),
                     "miao-letter-ghha":
                         ("\U00016f29", "u16F29"),
                     "miao-letter-tssa":
                         ("\U00016f2a", "u16F2A"),
                     "miao-letter-dzza":
                         ("\U00016f2b", "u16F2B"),
                     "miao-letter-nya":
                         ("\U00016f2c", "u16F2C"),
                     "miao-letter-nyha":
                         ("\U00016f2d", "u16F2D"),
                     "miao-letter-tsha":
                         ("\U00016f2e", "u16F2E"),
                     "miao-letter-dzha":
                         ("\U00016f2f", "u16F2F"),
                     "miao-letter-yi-tsha":
                         ("\U00016f30", "u16F30"),
                     "miao-letter-yi-dzha":
                         ("\U00016f31", "u16F31"),
                     "miao-letter-reformed-tsha":
                         ("\U00016f32", "u16F32"),
                     "miao-letter-sha":
                         ("\U00016f33", "u16F33"),
                     "miao-letter-ssa":
                         ("\U00016f34", "u16F34"),
                     "miao-letter-zha":
                         ("\U00016f35", "u16F35"),
                     "miao-letter-zsha":
                         ("\U00016f36", "u16F36"),
                     "miao-letter-tsa":
                         ("\U00016f37", "u16F37"),
                     "miao-letter-dza":
                         ("\U00016f38", "u16F38"),
                     "miao-letter-yi-tsa":
                         ("\U00016f39", "u16F39"),
                     "miao-letter-sa":
                         ("\U00016f3a", "u16F3A"),
                     "miao-letter-za":
                         ("\U00016f3b", "u16F3B"),
                     "miao-letter-zsa":
                         ("\U00016f3c", "u16F3C"),
                     "miao-letter-zza":
                         ("\U00016f3d", "u16F3D"),
                     "miao-letter-zzsa":
                         ("\U00016f3e", "u16F3E"),
                     "miao-letter-archaic-zza":
                         ("\U00016f3f", "u16F3F"),
                     "miao-letter-zzya":
                         ("\U00016f40", "u16F40"),
                     "miao-letter-zzsya":
                         ("\U00016f41", "u16F41"),
                     "miao-letter-wa":
                         ("\U00016f42", "u16F42"),
                     "miao-letter-ah":
                         ("\U00016f43", "u16F43"),
                     "miao-letter-hha":
                         ("\U00016f44", "u16F44"),
                     "miao-letter-bri":
                         ("\U00016f45", "u16F45"),
                     "miao-letter-syi":
                         ("\U00016f46", "u16F46"),
                     "miao-letter-dzyi":
                         ("\U00016f47", "u16F47"),
                     "miao-letter-te":
                         ("\U00016f48", "u16F48"),
                     "miao-letter-tse":
                         ("\U00016f49", "u16F49"),
                     "miao-letter-rte":
                         ("\U00016f4a", "u16F4A"),
                     "miao-sign-consonant-modifier-bar":
                         ("\U00016f4f", "u16F4F"),
                     "miao-letter-nasalization":
                         ("\U00016f50", "u16F50"),
                     "miao-sign-aspiration":
                         ("\U00016f51", "u16F51"),
                     "miao-sign-reformed-voicing":
                         ("\U00016f52", "u16F52"),
                     "miao-sign-reformed-aspiration":
                         ("\U00016f53", "u16F53"),
                     "miao-vowel-sign-a":
                         ("\U00016f54", "u16F54"),
                     "miao-vowel-sign-aa":
                         ("\U00016f55", "u16F55"),
                     "miao-vowel-sign-ahh":
                         ("\U00016f56", "u16F56"),
                     "miao-vowel-sign-an":
                         ("\U00016f57", "u16F57"),
                     "miao-vowel-sign-ang":
                         ("\U00016f58", "u16F58"),
                     "miao-vowel-sign-o":
                         ("\U00016f59", "u16F59"),
                     "miao-vowel-sign-oo":
                         ("\U00016f5a", "u16F5A"),
                     "miao-vowel-sign-wo":
                         ("\U00016f5b", "u16F5B"),
                     "miao-vowel-sign-w":
                         ("\U00016f5c", "u16F5C"),
                     "miao-vowel-sign-e":
                         ("\U00016f5d", "u16F5D"),
                     "miao-vowel-sign-en":
                         ("\U00016f5e", "u16F5E"),
                     "miao-vowel-sign-eng":
                         ("\U00016f5f", "u16F5F"),
                     "miao-vowel-sign-oey":
                         ("\U00016f60", "u16F60"),
                     "miao-vowel-sign-i":
                         ("\U00016f61", "u16F61"),
                     "miao-vowel-sign-ia":
                         ("\U00016f62", "u16F62"),
                     "miao-vowel-sign-ian":
                         ("\U00016f63", "u16F63"),
                     "miao-vowel-sign-iang":
                         ("\U00016f64", "u16F64"),
                     "miao-vowel-sign-io":
                         ("\U00016f65", "u16F65"),
                     "miao-vowel-sign-ie":
                         ("\U00016f66", "u16F66"),
                     "miao-vowel-sign-ii":
                         ("\U00016f67", "u16F67"),
                     "miao-vowel-sign-iu":
                         ("\U00016f68", "u16F68"),
                     "miao-vowel-sign-ing":
                         ("\U00016f69", "u16F69"),
                     "miao-vowel-sign-u":
                         ("\U00016f6a", "u16F6A"),
                     "miao-vowel-sign-ua":
                         ("\U00016f6b", "u16F6B"),
                     "miao-vowel-sign-uan":
                         ("\U00016f6c", "u16F6C"),
                     "miao-vowel-sign-uang":
                         ("\U00016f6d", "u16F6D"),
                     "miao-vowel-sign-uu":
                         ("\U00016f6e", "u16F6E"),
                     "miao-vowel-sign-uei":
                         ("\U00016f6f", "u16F6F"),
                     "miao-vowel-sign-ung":
                         ("\U00016f70", "u16F70"),
                     "miao-vowel-sign-y":
                         ("\U00016f71", "u16F71"),
                     "miao-vowel-sign-yi":
                         ("\U00016f72", "u16F72"),
                     "miao-vowel-sign-ae":
                         ("\U00016f73", "u16F73"),
                     "miao-vowel-sign-aee":
                         ("\U00016f74", "u16F74"),
                     "miao-vowel-sign-err":
                         ("\U00016f75", "u16F75"),
                     "miao-vowel-sign-rounded-err":
                         ("\U00016f76", "u16F76"),
                     "miao-vowel-sign-er":
                         ("\U00016f77", "u16F77"),
                     "miao-vowel-sign-rounded-er":
                         ("\U00016f78", "u16F78"),
                     "miao-vowel-sign-ai":
                         ("\U00016f79", "u16F79"),
                     "miao-vowel-sign-ei":
                         ("\U00016f7a", "u16F7A"),
                     "miao-vowel-sign-au":
                         ("\U00016f7b", "u16F7B"),
                     "miao-vowel-sign-ou":
                         ("\U00016f7c", "u16F7C"),
                     "miao-vowel-sign-n":
                         ("\U00016f7d", "u16F7D"),
                     "miao-vowel-sign-ng":
                         ("\U00016f7e", "u16F7E"),
                     "miao-vowel-sign-uog":
                         ("\U00016f7f", "u16F7F"),
                     "miao-vowel-sign-yui":
                         ("\U00016f80", "u16F80"),
                     "miao-vowel-sign-og":
                         ("\U00016f81", "u16F81"),
                     "miao-vowel-sign-oer":
                         ("\U00016f82", "u16F82"),
                     "miao-vowel-sign-vw":
                         ("\U00016f83", "u16F83"),
                     "miao-vowel-sign-ig":
                         ("\U00016f84", "u16F84"),
                     "miao-vowel-sign-ea":
                         ("\U00016f85", "u16F85"),
                     "miao-vowel-sign-iong":
                         ("\U00016f86", "u16F86"),
                     "miao-vowel-sign-ui":
                         ("\U00016f87", "u16F87"),
                     "miao-tone-right":
                         ("\U00016f8f", "u16F8F"),
                     "miao-tone-top-right":
                         ("\U00016f90", "u16F90"),
                     "miao-tone-above":
                         ("\U00016f91", "u16F91"),
                     "miao-tone-below":
                         ("\U00016f92", "u16F92"),
                     "miao-letter-tone-2":
                         ("\U00016f93", "u16F93"),
                     "miao-letter-tone-3":
                         ("\U00016f94", "u16F94"),
                     "miao-letter-tone-4":
                         ("\U00016f95", "u16F95"),
                     "miao-letter-tone-5":
                         ("\U00016f96", "u16F96"),
                     "miao-letter-tone-6":
                         ("\U00016f97", "u16F97"),
                     "miao-letter-tone-7":
                         ("\U00016f98", "u16F98"),
                     "miao-letter-tone-8":
                         ("\U00016f99", "u16F99"),
                     "miao-letter-reformed-tone-1":
                         ("\U00016f9a", "u16F9A"),
                     "miao-letter-reformed-tone-2":
                         ("\U00016f9b", "u16F9B"),
                     "miao-letter-reformed-tone-4":
                         ("\U00016f9c", "u16F9C"),
                     "miao-letter-reformed-tone-5":
                         ("\U00016f9d", "u16F9D"),
                     "miao-letter-reformed-tone-6":
                         ("\U00016f9e", "u16F9E"),
                     "miao-letter-reformed-tone-8":
                         ("\U00016f9f", "u16F9F"),
                     "hanifi-rohingya-letter-a":
                         ("\U00010d00", "a-rohg"),
                     "hanifi-rohingya-letter-ba":
                         ("\U00010d01", "ba-rohg"),
                     "hanifi-rohingya-letter-pa":
                         ("\U00010d02", "pa-rohg"),
                     "hanifi-rohingya-letter-ta":
                         ("\U00010d03", "ta-rohg"),
                     "hanifi-rohingya-letter-tta":
                         ("\U00010d04", "tta-rohg"),
                     "hanifi-rohingya-letter-ja":
                         ("\U00010d05", "ja-rohg"),
                     "hanifi-rohingya-letter-ca":
                         ("\U00010d06", "ca-rohg"),
                     "hanifi-rohingya-letter-ha":
                         ("\U00010d07", "ha-rohg"),
                     "hanifi-rohingya-letter-kha":
                         ("\U00010d08", "kha-rohg"),
                     "hanifi-rohingya-letter-fa":
                         ("\U00010d09", "fa-rohg"),
                     "hanifi-rohingya-letter-da":
                         ("\U00010d0a", "da-rohg"),
                     "hanifi-rohingya-letter-dda":
                         ("\U00010d0b", "dda-rohg"),
                     "hanifi-rohingya-letter-ra":
                         ("\U00010d0c", "ra-rohg"),
                     "hanifi-rohingya-letter-rra":
                         ("\U00010d0d", "rra-rohg"),
                     "hanifi-rohingya-letter-za":
                         ("\U00010d0e", "za-rohg"),
                     "hanifi-rohingya-letter-sa":
                         ("\U00010d0f", "sa-rohg"),
                     "hanifi-rohingya-letter-sha":
                         ("\U00010d10", "sha-rohg"),
                     "hanifi-rohingya-letter-ka":
                         ("\U00010d11", "ka-rohg"),
                     "hanifi-rohingya-letter-ga":
                         ("\U00010d12", "ga-rohg"),
                     "hanifi-rohingya-letter-la":
                         ("\U00010d13", "la-rohg"),
                     "hanifi-rohingya-letter-ma":
                         ("\U00010d14", "ma-rohg"),
                     "hanifi-rohingya-letter-na":
                         ("\U00010d15", "na-rohg"),
                     "hanifi-rohingya-letter-wa":
                         ("\U00010d16", "wa-rohg"),
                     "hanifi-rohingya-letter-kinna-wa":
                         ("\U00010d17", "kinnawa-rohg"),
                     "hanifi-rohingya-letter-ya":
                         ("\U00010d18", "ya-rohg"),
                     "hanifi-rohingya-letter-kinna-ya":
                         ("\U00010d19", "kinnaya-rohg"),
                     "hanifi-rohingya-letter-nga":
                         ("\U00010d1a", "nga-rohg"),
                     "hanifi-rohingya-letter-nya":
                         ("\U00010d1b", "nya-rohg"),
                     "hanifi-rohingya-letter-va":
                         ("\U00010d1c", "va-rohg"),
                     "hanifi-rohingya-vowel-a":
                         ("\U00010d1d", "avowel-rohg"),
                     "hanifi-rohingya-vowel-i":
                         ("\U00010d1e", "ivowel-rohg"),
                     "hanifi-rohingya-vowel-u":
                         ("\U00010d1f", "uvowel-rohg"),
                     "hanifi-rohingya-vowel-e":
                         ("\U00010d20", "evowel-rohg"),
                     "hanifi-rohingya-vowel-o":
                         ("\U00010d21", "ovowel-rohg"),
                     "hanifi-rohingya-mark-sakin":
                         ("\U00010d22", "sakin-rohg"),
                     "hanifi-rohingya-mark-na-khonna":
                         ("\U00010d23", "nakhonna-rohg"),
                     "hanifi-rohingya-sign-harbahay":
                         ("\U00010d24", "harbahay-rohg"),
                     "hanifi-rohingya-sign-tahala":
                         ("\U00010d25", "tahala-rohg"),
                     "hanifi-rohingya-sign-tana":
                         ("\U00010d26", "tana-rohg"),
                     "hanifi-rohingya-sign-tassi":
                         ("\U00010d27", "tassi-rohg"),
                     "hanifi-rohingya-digit-zero":
                         ("\U00010d30", "zero-rohg"),
                     "hanifi-rohingya-digit-one":
                         ("\U00010d31", "one-rohg"),
                     "hanifi-rohingya-digit-two":
                         ("\U00010d32", "two-rohg"),
                     "hanifi-rohingya-digit-three":
                         ("\U00010d33", "three-rohg"),
                     "hanifi-rohingya-digit-four":
                         ("\U00010d34", "four-rohg"),
                     "hanifi-rohingya-digit-five":
                         ("\U00010d35", "five-rohg"),
                     "hanifi-rohingya-digit-six":
                         ("\U00010d36", "six-rohg"),
                     "hanifi-rohingya-digit-seven":
                         ("\U00010d37", "seven-rohg"),
                     "hanifi-rohingya-digit-eight":
                         ("\U00010d38", "eight-rohg"),
                     "hanifi-rohingya-digit-nine":
                         ("\U00010d39", "nine-rohg"),
                     # Wancho / Adlam (compiler174
                     # real-use, system A: hinting
                     # Noto Sans Wancho, Modify
                     # Noto Sans Adlam; post names
                     # aa-wcho / u1E900 measured
                     # in those fonts).
                     "wancho-letter-aa":
                         ("\U0001e2c0", "aa-wcho"),
                     "wancho-letter-a":
                         ("\U0001e2c1", "a-wcho"),
                     "wancho-letter-ba":
                         ("\U0001e2c2", "ba-wcho"),
                     "wancho-letter-ca":
                         ("\U0001e2c3", "ca-wcho"),
                     "wancho-letter-da":
                         ("\U0001e2c4", "da-wcho"),
                     "wancho-letter-ga":
                         ("\U0001e2c5", "ga-wcho"),
                     "wancho-letter-ya":
                         ("\U0001e2c6", "ya-wcho"),
                     "wancho-letter-pha":
                         ("\U0001e2c7", "pha-wcho"),
                     "wancho-letter-la":
                         ("\U0001e2c8", "la-wcho"),
                     "wancho-letter-na":
                         ("\U0001e2c9", "na-wcho"),
                     "wancho-letter-pa":
                         ("\U0001e2ca", "pa-wcho"),
                     "wancho-letter-ta":
                         ("\U0001e2cb", "ta-wcho"),
                     "wancho-letter-tha":
                         ("\U0001e2cc", "tha-wcho"),
                     "wancho-letter-fa":
                         ("\U0001e2cd", "fa-wcho"),
                     "wancho-letter-sa":
                         ("\U0001e2ce", "sa-wcho"),
                     "wancho-letter-sha":
                         ("\U0001e2cf", "sha-wcho"),
                     "wancho-letter-ja":
                         ("\U0001e2d0", "ja-wcho"),
                     "wancho-letter-za":
                         ("\U0001e2d1", "za-wcho"),
                     "wancho-letter-wa":
                         ("\U0001e2d2", "wa-wcho"),
                     "wancho-letter-va":
                         ("\U0001e2d3", "va-wcho"),
                     "wancho-letter-ka":
                         ("\U0001e2d4", "ka-wcho"),
                     "wancho-letter-o":
                         ("\U0001e2d5", "o-wcho"),
                     "wancho-letter-au":
                         ("\U0001e2d6", "au-wcho"),
                     "wancho-letter-ra":
                         ("\U0001e2d7", "ra-wcho"),
                     "wancho-letter-ma":
                         ("\U0001e2d8", "ma-wcho"),
                     "wancho-letter-kha":
                         ("\U0001e2d9", "kha-wcho"),
                     "wancho-letter-ha":
                         ("\U0001e2da", "ha-wcho"),
                     "wancho-letter-e":
                         ("\U0001e2db", "e-wcho"),
                     "wancho-letter-i":
                         ("\U0001e2dc", "i-wcho"),
                     "wancho-letter-nga":
                         ("\U0001e2dd", "nga-wcho"),
                     "wancho-letter-u":
                         ("\U0001e2de", "u-wcho"),
                     "wancho-letter-llha":
                         ("\U0001e2df", "llha-wcho"),
                     "wancho-letter-tsa":
                         ("\U0001e2e0", "tsa-wcho"),
                     "wancho-letter-tra":
                         ("\U0001e2e1", "tra-wcho"),
                     "wancho-letter-ong":
                         ("\U0001e2e2", "ong-wcho"),
                     "wancho-letter-aang":
                         ("\U0001e2e3", "aang-wcho"),
                     "wancho-letter-ang":
                         ("\U0001e2e4", "ang-wcho"),
                     "wancho-letter-ing":
                         ("\U0001e2e5", "ing-wcho"),
                     "wancho-letter-on":
                         ("\U0001e2e6", "on-wcho"),
                     "wancho-letter-en":
                         ("\U0001e2e7", "en-wcho"),
                     "wancho-letter-aan":
                         ("\U0001e2e8", "aan-wcho"),
                     "wancho-letter-nya":
                         ("\U0001e2e9", "nya-wcho"),
                     "wancho-letter-uen":
                         ("\U0001e2ea", "uen-wcho"),
                     "wancho-letter-yih":
                         ("\U0001e2eb", "yih-wcho"),
                     "wancho-tone-tup":
                         ("\U0001e2ec", "tup-wcho"),
                     "wancho-tone-tupni":
                         ("\U0001e2ed", "tupni-wcho"),
                     "wancho-tone-koi":
                         ("\U0001e2ee", "koi-wcho"),
                     "wancho-tone-koini":
                         ("\U0001e2ef", "koini-wcho"),
                     "wancho-digit-zero":
                         ("\U0001e2f0", "zero-wcho"),
                     "wancho-digit-one":
                         ("\U0001e2f1", "one-wcho"),
                     "wancho-digit-two":
                         ("\U0001e2f2", "two-wcho"),
                     "wancho-digit-three":
                         ("\U0001e2f3", "three-wcho"),
                     "wancho-digit-four":
                         ("\U0001e2f4", "four-wcho"),
                     "wancho-digit-five":
                         ("\U0001e2f5", "five-wcho"),
                     "wancho-digit-six":
                         ("\U0001e2f6", "six-wcho"),
                     "wancho-digit-seven":
                         ("\U0001e2f7", "seven-wcho"),
                     "wancho-digit-eight":
                         ("\U0001e2f8", "eight-wcho"),
                     "wancho-digit-nine":
                         ("\U0001e2f9", "nine-wcho"),
                     "wancho-ngun-sign":
                         ("\U0001e2ff", "ngunSign-wcho"),
                     "adlam-capital-letter-alif":
                         ("\U0001e900", "u1E900"),
                     "adlam-capital-letter-daali":
                         ("\U0001e901", "u1E901"),
                     "adlam-capital-letter-laam":
                         ("\U0001e902", "u1E902"),
                     "adlam-capital-letter-miim":
                         ("\U0001e903", "u1E903"),
                     "adlam-capital-letter-ba":
                         ("\U0001e904", "u1E904"),
                     "adlam-capital-letter-sinnyiiyhe":
                         ("\U0001e905", "u1E905"),
                     "adlam-capital-letter-pe":
                         ("\U0001e906", "u1E906"),
                     "adlam-capital-letter-bhe":
                         ("\U0001e907", "u1E907"),
                     "adlam-capital-letter-ra":
                         ("\U0001e908", "u1E908"),
                     "adlam-capital-letter-e":
                         ("\U0001e909", "u1E909"),
                     "adlam-capital-letter-fa":
                         ("\U0001e90a", "u1E90A"),
                     "adlam-capital-letter-i":
                         ("\U0001e90b", "u1E90B"),
                     "adlam-capital-letter-o":
                         ("\U0001e90c", "u1E90C"),
                     "adlam-capital-letter-dha":
                         ("\U0001e90d", "u1E90D"),
                     "adlam-capital-letter-yhe":
                         ("\U0001e90e", "u1E90E"),
                     "adlam-capital-letter-waw":
                         ("\U0001e90f", "u1E90F"),
                     "adlam-capital-letter-nun":
                         ("\U0001e910", "u1E910"),
                     "adlam-capital-letter-kaf":
                         ("\U0001e911", "u1E911"),
                     "adlam-capital-letter-ya":
                         ("\U0001e912", "u1E912"),
                     "adlam-capital-letter-u":
                         ("\U0001e913", "u1E913"),
                     "adlam-capital-letter-jiim":
                         ("\U0001e914", "u1E914"),
                     "adlam-capital-letter-chi":
                         ("\U0001e915", "u1E915"),
                     "adlam-capital-letter-ha":
                         ("\U0001e916", "u1E916"),
                     "adlam-capital-letter-qaaf":
                         ("\U0001e917", "u1E917"),
                     "adlam-capital-letter-ga":
                         ("\U0001e918", "u1E918"),
                     "adlam-capital-letter-nya":
                         ("\U0001e919", "u1E919"),
                     "adlam-capital-letter-tu":
                         ("\U0001e91a", "u1E91A"),
                     "adlam-capital-letter-nha":
                         ("\U0001e91b", "u1E91B"),
                     "adlam-capital-letter-va":
                         ("\U0001e91c", "u1E91C"),
                     "adlam-capital-letter-kha":
                         ("\U0001e91d", "u1E91D"),
                     "adlam-capital-letter-gbe":
                         ("\U0001e91e", "u1E91E"),
                     "adlam-capital-letter-zal":
                         ("\U0001e91f", "u1E91F"),
                     "adlam-capital-letter-kpo":
                         ("\U0001e920", "u1E920"),
                     "adlam-capital-letter-sha":
                         ("\U0001e921", "u1E921"),
                     "adlam-small-letter-alif":
                         ("\U0001e922", "u1E922"),
                     "adlam-small-letter-daali":
                         ("\U0001e923", "u1E923"),
                     "adlam-small-letter-laam":
                         ("\U0001e924", "u1E924"),
                     "adlam-small-letter-miim":
                         ("\U0001e925", "u1E925"),
                     "adlam-small-letter-ba":
                         ("\U0001e926", "u1E926"),
                     "adlam-small-letter-sinnyiiyhe":
                         ("\U0001e927", "u1E927"),
                     "adlam-small-letter-pe":
                         ("\U0001e928", "u1E928"),
                     "adlam-small-letter-bhe":
                         ("\U0001e929", "u1E929"),
                     "adlam-small-letter-ra":
                         ("\U0001e92a", "u1E92A"),
                     "adlam-small-letter-e":
                         ("\U0001e92b", "u1E92B"),
                     "adlam-small-letter-fa":
                         ("\U0001e92c", "u1E92C"),
                     "adlam-small-letter-i":
                         ("\U0001e92d", "u1E92D"),
                     "adlam-small-letter-o":
                         ("\U0001e92e", "u1E92E"),
                     "adlam-small-letter-dha":
                         ("\U0001e92f", "u1E92F"),
                     "adlam-small-letter-yhe":
                         ("\U0001e930", "u1E930"),
                     "adlam-small-letter-waw":
                         ("\U0001e931", "u1E931"),
                     "adlam-small-letter-nun":
                         ("\U0001e932", "u1E932"),
                     "adlam-small-letter-kaf":
                         ("\U0001e933", "u1E933"),
                     "adlam-small-letter-ya":
                         ("\U0001e934", "u1E934"),
                     "adlam-small-letter-u":
                         ("\U0001e935", "u1E935"),
                     "adlam-small-letter-jiim":
                         ("\U0001e936", "u1E936"),
                     "adlam-small-letter-chi":
                         ("\U0001e937", "u1E937"),
                     "adlam-small-letter-ha":
                         ("\U0001e938", "u1E938"),
                     "adlam-small-letter-qaaf":
                         ("\U0001e939", "u1E939"),
                     "adlam-small-letter-ga":
                         ("\U0001e93a", "u1E93A"),
                     "adlam-small-letter-nya":
                         ("\U0001e93b", "u1E93B"),
                     "adlam-small-letter-tu":
                         ("\U0001e93c", "u1E93C"),
                     "adlam-small-letter-nha":
                         ("\U0001e93d", "u1E93D"),
                     "adlam-small-letter-va":
                         ("\U0001e93e", "u1E93E"),
                     "adlam-small-letter-kha":
                         ("\U0001e93f", "u1E93F"),
                     "adlam-small-letter-gbe":
                         ("\U0001e940", "u1E940"),
                     "adlam-small-letter-zal":
                         ("\U0001e941", "u1E941"),
                     "adlam-small-letter-kpo":
                         ("\U0001e942", "u1E942"),
                     "adlam-small-letter-sha":
                         ("\U0001e943", "u1E943"),
                     "adlam-alif-lengthener":
                         ("\U0001e944", "u1E944"),
                     "adlam-vowel-lengthener":
                         ("\U0001e945", "u1E945"),
                     "adlam-gemination-mark":
                         ("\U0001e946", "u1E946"),
                     "adlam-hamza":
                         ("\U0001e947", "u1E947"),
                     "adlam-consonant-modifier":
                         ("\U0001e948", "u1E948"),
                     "adlam-geminate-consonant-modifier":
                         ("\U0001e949", "u1E949"),
                     "adlam-nukta":
                         ("\U0001e94a", "u1E94A"),
                     "adlam-nasalization-mark":
                         ("\U0001e94b", "apostropheadlam"),
                     "adlam-digit-zero":
                         ("\U0001e950", "u1E950"),
                     "adlam-digit-one":
                         ("\U0001e951", "u1E951"),
                     "adlam-digit-two":
                         ("\U0001e952", "u1E952"),
                     "adlam-digit-three":
                         ("\U0001e953", "u1E953"),
                     "adlam-digit-four":
                         ("\U0001e954", "u1E954"),
                     "adlam-digit-five":
                         ("\U0001e955", "u1E955"),
                     "adlam-digit-six":
                         ("\U0001e956", "u1E956"),
                     "adlam-digit-seven":
                         ("\U0001e957", "u1E957"),
                     "adlam-digit-eight":
                         ("\U0001e958", "u1E958"),
                     "adlam-digit-nine":
                         ("\U0001e959", "u1E959"),
                     "adlam-initial-exclamation-mark":
                         ("\U0001e95e", "u1E95E"),
                     "adlam-initial-question-mark":
                         ("\U0001e95f", "u1E95F"),
                     # Pahawh Hmong / Syloti Nagri
                     # (compiler175 real-use, system A:
                     # hinting Noto Sans Pahawh Hmong,
                     # Modify Noto Sans Syloti Nagri;
                     # post names u16B00 / uniA800
                     # measured in those fonts).
                     "pahawh-hmong-vowel-keeb":
                         ("\U00016b00", "u16B00"),
                     "pahawh-hmong-vowel-keev":
                         ("\U00016b01", "u16B01"),
                     "pahawh-hmong-vowel-kib":
                         ("\U00016b02", "u16B02"),
                     "pahawh-hmong-vowel-kiv":
                         ("\U00016b03", "u16B03"),
                     "pahawh-hmong-vowel-kaub":
                         ("\U00016b04", "u16B04"),
                     "pahawh-hmong-vowel-kauv":
                         ("\U00016b05", "u16B05"),
                     "pahawh-hmong-vowel-kub":
                         ("\U00016b06", "u16B06"),
                     "pahawh-hmong-vowel-kuv":
                         ("\U00016b07", "u16B07"),
                     "pahawh-hmong-vowel-keb":
                         ("\U00016b08", "u16B08"),
                     "pahawh-hmong-vowel-kev":
                         ("\U00016b09", "u16B09"),
                     "pahawh-hmong-vowel-kaib":
                         ("\U00016b0a", "u16B0A"),
                     "pahawh-hmong-vowel-kaiv":
                         ("\U00016b0b", "u16B0B"),
                     "pahawh-hmong-vowel-koob":
                         ("\U00016b0c", "u16B0C"),
                     "pahawh-hmong-vowel-koov":
                         ("\U00016b0d", "u16B0D"),
                     "pahawh-hmong-vowel-kawb":
                         ("\U00016b0e", "u16B0E"),
                     "pahawh-hmong-vowel-kawv":
                         ("\U00016b0f", "u16B0F"),
                     "pahawh-hmong-vowel-kuab":
                         ("\U00016b10", "u16B10"),
                     "pahawh-hmong-vowel-kuav":
                         ("\U00016b11", "u16B11"),
                     "pahawh-hmong-vowel-kob":
                         ("\U00016b12", "u16B12"),
                     "pahawh-hmong-vowel-kov":
                         ("\U00016b13", "u16B13"),
                     "pahawh-hmong-vowel-kiab":
                         ("\U00016b14", "u16B14"),
                     "pahawh-hmong-vowel-kiav":
                         ("\U00016b15", "u16B15"),
                     "pahawh-hmong-vowel-kab":
                         ("\U00016b16", "u16B16"),
                     "pahawh-hmong-vowel-kav":
                         ("\U00016b17", "u16B17"),
                     "pahawh-hmong-vowel-kwb":
                         ("\U00016b18", "u16B18"),
                     "pahawh-hmong-vowel-kwv":
                         ("\U00016b19", "u16B19"),
                     "pahawh-hmong-vowel-kaab":
                         ("\U00016b1a", "u16B1A"),
                     "pahawh-hmong-vowel-kaav":
                         ("\U00016b1b", "u16B1B"),
                     "pahawh-hmong-consonant-vau":
                         ("\U00016b1c", "u16B1C"),
                     "pahawh-hmong-consonant-ntsau":
                         ("\U00016b1d", "u16B1D"),
                     "pahawh-hmong-consonant-lau":
                         ("\U00016b1e", "u16B1E"),
                     "pahawh-hmong-consonant-hau":
                         ("\U00016b1f", "u16B1F"),
                     "pahawh-hmong-consonant-nlau":
                         ("\U00016b20", "u16B20"),
                     "pahawh-hmong-consonant-rau":
                         ("\U00016b21", "u16B21"),
                     "pahawh-hmong-consonant-nkau":
                         ("\U00016b22", "u16B22"),
                     "pahawh-hmong-consonant-qhau":
                         ("\U00016b23", "u16B23"),
                     "pahawh-hmong-consonant-yau":
                         ("\U00016b24", "u16B24"),
                     "pahawh-hmong-consonant-hlau":
                         ("\U00016b25", "u16B25"),
                     "pahawh-hmong-consonant-mau":
                         ("\U00016b26", "u16B26"),
                     "pahawh-hmong-consonant-chau":
                         ("\U00016b27", "u16B27"),
                     "pahawh-hmong-consonant-nchau":
                         ("\U00016b28", "u16B28"),
                     "pahawh-hmong-consonant-hnau":
                         ("\U00016b29", "u16B29"),
                     "pahawh-hmong-consonant-plhau":
                         ("\U00016b2a", "u16B2A"),
                     "pahawh-hmong-consonant-nthau":
                         ("\U00016b2b", "u16B2B"),
                     "pahawh-hmong-consonant-nau":
                         ("\U00016b2c", "u16B2C"),
                     "pahawh-hmong-consonant-au":
                         ("\U00016b2d", "u16B2D"),
                     "pahawh-hmong-consonant-xau":
                         ("\U00016b2e", "u16B2E"),
                     "pahawh-hmong-consonant-cau":
                         ("\U00016b2f", "u16B2F"),
                     "pahawh-hmong-mark-cim-tub":
                         ("\U00016b30", "u16B30"),
                     "pahawh-hmong-mark-cim-so":
                         ("\U00016b31", "u16B31"),
                     "pahawh-hmong-mark-cim-kes":
                         ("\U00016b32", "u16B32"),
                     "pahawh-hmong-mark-cim-khav":
                         ("\U00016b33", "u16B33"),
                     "pahawh-hmong-mark-cim-suam":
                         ("\U00016b34", "u16B34"),
                     "pahawh-hmong-mark-cim-hom":
                         ("\U00016b35", "u16B35"),
                     "pahawh-hmong-mark-cim-taum":
                         ("\U00016b36", "u16B36"),
                     "pahawh-hmong-sign-vos-thom":
                         ("\U00016b37", "u16B37"),
                     "pahawh-hmong-sign-vos-tshab-ceeb":
                         ("\U00016b38", "u16B38"),
                     "pahawh-hmong-sign-cim-cheem":
                         ("\U00016b39", "u16B39"),
                     "pahawh-hmong-sign-vos-thiab":
                         ("\U00016b3a", "u16B3A"),
                     "pahawh-hmong-sign-vos-feem":
                         ("\U00016b3b", "u16B3B"),
                     "pahawh-hmong-sign-xyeem-ntxiv":
                         ("\U00016b3c", "u16B3C"),
                     "pahawh-hmong-sign-xyeem-rho":
                         ("\U00016b3d", "u16B3D"),
                     "pahawh-hmong-sign-xyeem-tov":
                         ("\U00016b3e", "u16B3E"),
                     "pahawh-hmong-sign-xyeem-faib":
                         ("\U00016b3f", "u16B3F"),
                     "pahawh-hmong-sign-vos-seev":
                         ("\U00016b40", "u16B40"),
                     "pahawh-hmong-sign-meej-suab":
                         ("\U00016b41", "u16B41"),
                     "pahawh-hmong-sign-vos-nrua":
                         ("\U00016b42", "u16B42"),
                     "pahawh-hmong-sign-ib-yam":
                         ("\U00016b43", "u16B43"),
                     "pahawh-hmong-sign-xaus":
                         ("\U00016b44", "u16B44"),
                     "pahawh-hmong-sign-cim-tsov-rog":
                         ("\U00016b45", "u16B45"),
                     "pahawh-hmong-digit-zero":
                         ("\U00016b50", "u16B50"),
                     "pahawh-hmong-digit-one":
                         ("\U00016b51", "u16B51"),
                     "pahawh-hmong-digit-two":
                         ("\U00016b52", "u16B52"),
                     "pahawh-hmong-digit-three":
                         ("\U00016b53", "u16B53"),
                     "pahawh-hmong-digit-four":
                         ("\U00016b54", "u16B54"),
                     "pahawh-hmong-digit-five":
                         ("\U00016b55", "u16B55"),
                     "pahawh-hmong-digit-six":
                         ("\U00016b56", "u16B56"),
                     "pahawh-hmong-digit-seven":
                         ("\U00016b57", "u16B57"),
                     "pahawh-hmong-digit-eight":
                         ("\U00016b58", "u16B58"),
                     "pahawh-hmong-digit-nine":
                         ("\U00016b59", "u16B59"),
                     "pahawh-hmong-number-tens":
                         ("\U00016b5b", "u16B5B"),
                     "pahawh-hmong-number-hundreds":
                         ("\U00016b5c", "u16B5C"),
                     "pahawh-hmong-number-ten-thousands":
                         ("\U00016b5d", "u16B5D"),
                     "pahawh-hmong-number-millions":
                         ("\U00016b5e", "u16B5E"),
                     "pahawh-hmong-number-hundred-millions":
                         ("\U00016b5f", "u16B5F"),
                     "pahawh-hmong-number-ten-billions":
                         ("\U00016b60", "u16B60"),
                     "pahawh-hmong-number-trillions":
                         ("\U00016b61", "u16B61"),
                     "pahawh-hmong-sign-vos-lub":
                         ("\U00016b63", "u16B63"),
                     "pahawh-hmong-sign-xyoo":
                         ("\U00016b64", "u16B64"),
                     "pahawh-hmong-sign-hli":
                         ("\U00016b65", "u16B65"),
                     "pahawh-hmong-sign-third-stage-hli":
                         ("\U00016b66", "u16B66"),
                     "pahawh-hmong-sign-zwj-thaj":
                         ("\U00016b67", "u16B67"),
                     "pahawh-hmong-sign-hnub":
                         ("\U00016b68", "u16B68"),
                     "pahawh-hmong-sign-nqig":
                         ("\U00016b69", "u16B69"),
                     "pahawh-hmong-sign-xiab":
                         ("\U00016b6a", "u16B6A"),
                     "pahawh-hmong-sign-ntuj":
                         ("\U00016b6b", "u16B6B"),
                     "pahawh-hmong-sign-av":
                         ("\U00016b6c", "u16B6C"),
                     "pahawh-hmong-sign-txheej-ceev":
                         ("\U00016b6d", "u16B6D"),
                     "pahawh-hmong-sign-meej-tseeb":
                         ("\U00016b6e", "u16B6E"),
                     "pahawh-hmong-sign-tau":
                         ("\U00016b6f", "u16B6F"),
                     "pahawh-hmong-sign-los":
                         ("\U00016b70", "u16B70"),
                     "pahawh-hmong-sign-mus":
                         ("\U00016b71", "u16B71"),
                     "pahawh-hmong-sign-cim-hais-lus-ntog-ntog":
                         ("\U00016b72", "u16B72"),
                     "pahawh-hmong-sign-cim-cuam-tshooj":
                         ("\U00016b73", "u16B73"),
                     "pahawh-hmong-sign-cim-txwv":
                         ("\U00016b74", "u16B74"),
                     "pahawh-hmong-sign-cim-txwv-chwv":
                         ("\U00016b75", "u16B75"),
                     "pahawh-hmong-sign-cim-pub-dawb":
                         ("\U00016b76", "u16B76"),
                     "pahawh-hmong-sign-cim-nres-tos":
                         ("\U00016b77", "u16B77"),
                     "pahawh-hmong-clan-sign-tsheej":
                         ("\U00016b7d", "u16B7D"),
                     "pahawh-hmong-clan-sign-yeeg":
                         ("\U00016b7e", "u16B7E"),
                     "pahawh-hmong-clan-sign-lis":
                         ("\U00016b7f", "u16B7F"),
                     "pahawh-hmong-clan-sign-lauj":
                         ("\U00016b80", "u16B80"),
                     "pahawh-hmong-clan-sign-xyooj":
                         ("\U00016b81", "u16B81"),
                     "pahawh-hmong-clan-sign-koo":
                         ("\U00016b82", "u16B82"),
                     "pahawh-hmong-clan-sign-hawj":
                         ("\U00016b83", "u16B83"),
                     "pahawh-hmong-clan-sign-muas":
                         ("\U00016b84", "u16B84"),
                     "pahawh-hmong-clan-sign-thoj":
                         ("\U00016b85", "u16B85"),
                     "pahawh-hmong-clan-sign-tsab":
                         ("\U00016b86", "u16B86"),
                     "pahawh-hmong-clan-sign-phab":
                         ("\U00016b87", "u16B87"),
                     "pahawh-hmong-clan-sign-khab":
                         ("\U00016b88", "u16B88"),
                     "pahawh-hmong-clan-sign-ham":
                         ("\U00016b89", "u16B89"),
                     "pahawh-hmong-clan-sign-vaj":
                         ("\U00016b8a", "u16B8A"),
                     "pahawh-hmong-clan-sign-faj":
                         ("\U00016b8b", "u16B8B"),
                     "pahawh-hmong-clan-sign-yaj":
                         ("\U00016b8c", "u16B8C"),
                     "pahawh-hmong-clan-sign-tswb":
                         ("\U00016b8d", "u16B8D"),
                     "pahawh-hmong-clan-sign-kwm":
                         ("\U00016b8e", "u16B8E"),
                     "pahawh-hmong-clan-sign-vwj":
                         ("\U00016b8f", "u16B8F"),
                     "syloti-nagri-letter-a":
                         ("\ua800", "uniA800"),
                     "syloti-nagri-letter-i":
                         ("\ua801", "uniA801"),
                     "syloti-nagri-sign-dvisvara":
                         ("\ua802", "uniA802"),
                     "syloti-nagri-letter-u":
                         ("\ua803", "uniA803"),
                     "syloti-nagri-letter-e":
                         ("\ua804", "uniA804"),
                     "syloti-nagri-letter-o":
                         ("\ua805", "uniA805"),
                     "syloti-nagri-sign-hasanta":
                         ("\ua806", "uniA806"),
                     "syloti-nagri-letter-ko":
                         ("\ua807", "uniA807"),
                     "syloti-nagri-letter-kho":
                         ("\ua808", "uniA808"),
                     "syloti-nagri-letter-go":
                         ("\ua809", "uniA809"),
                     "syloti-nagri-letter-gho":
                         ("\ua80a", "uniA80A"),
                     "syloti-nagri-sign-anusvara":
                         ("\ua80b", "uniA80B"),
                     "syloti-nagri-letter-co":
                         ("\ua80c", "uniA80C"),
                     "syloti-nagri-letter-cho":
                         ("\ua80d", "uniA80D"),
                     "syloti-nagri-letter-jo":
                         ("\ua80e", "uniA80E"),
                     "syloti-nagri-letter-jho":
                         ("\ua80f", "uniA80F"),
                     "syloti-nagri-letter-tto":
                         ("\ua810", "uniA810"),
                     "syloti-nagri-letter-ttho":
                         ("\ua811", "uniA811"),
                     "syloti-nagri-letter-ddo":
                         ("\ua812", "uniA812"),
                     "syloti-nagri-letter-ddho":
                         ("\ua813", "uniA813"),
                     "syloti-nagri-letter-to":
                         ("\ua814", "uniA814"),
                     "syloti-nagri-letter-tho":
                         ("\ua815", "uniA815"),
                     "syloti-nagri-letter-do":
                         ("\ua816", "uniA816"),
                     "syloti-nagri-letter-dho":
                         ("\ua817", "uniA817"),
                     "syloti-nagri-letter-no":
                         ("\ua818", "uniA818"),
                     "syloti-nagri-letter-po":
                         ("\ua819", "uniA819"),
                     "syloti-nagri-letter-pho":
                         ("\ua81a", "uniA81A"),
                     "syloti-nagri-letter-bo":
                         ("\ua81b", "uniA81B"),
                     "syloti-nagri-letter-bho":
                         ("\ua81c", "uniA81C"),
                     "syloti-nagri-letter-mo":
                         ("\ua81d", "uniA81D"),
                     "syloti-nagri-letter-ro":
                         ("\ua81e", "uniA81E"),
                     "syloti-nagri-letter-lo":
                         ("\ua81f", "uniA81F"),
                     "syloti-nagri-letter-rro":
                         ("\ua820", "uniA820"),
                     "syloti-nagri-letter-so":
                         ("\ua821", "uniA821"),
                     "syloti-nagri-letter-ho":
                         ("\ua822", "uniA822"),
                     "syloti-nagri-vowel-sign-a":
                         ("\ua823", "uniA823"),
                     "syloti-nagri-vowel-sign-i":
                         ("\ua824", "uniA824"),
                     "syloti-nagri-vowel-sign-u":
                         ("\ua825", "uniA825"),
                     "syloti-nagri-vowel-sign-e":
                         ("\ua826", "uniA826"),
                     "syloti-nagri-vowel-sign-oo":
                         ("\ua827", "uniA827"),
                     "syloti-nagri-poetry-mark-1":
                         ("\ua828", "uniA828"),
                     "syloti-nagri-poetry-mark-2":
                         ("\ua829", "uniA829"),
                     "syloti-nagri-poetry-mark-3":
                         ("\ua82a", "uniA82A"),
                     "syloti-nagri-poetry-mark-4":
                         ("\ua82b", "uniA82B"),
                     "syloti-nagri-sign-alternate-hasanta":
                         ("\ua82c", "uniA82C")}
            if name in ("()", "[]", "{}"):
                return (f"`{name}` のような対のグリフ名は"
                        "ありません。開きと閉じを別々の "
                        f"glyph(\"{name[0]}\") / "
                        f"glyph(\"{name[1]}\") で宣言して"
                        "ください。")
            if name in alias:
                char, post = alias[name]
                return (f"`{name}` というグリフ名は解決され"
                        f"ません。{char} なら glyph(\"{char}\") "
                        f"か post 名 glyph(\"{post}\") で書いて"
                        "ください。")
            if "." in name or name.endswith("-alt"):
                base = re.split(r"[.]|-alt$", name)[0]
                return (f"`{name}` のような代替名（.alt 等）は"
                        "自動解決されません。入力フォント内の "
                        "post 名か cmap の文字で書いてください"
                        f"（基本形なら glyph(\"{base}\")）。")
            extra = ("名前の前後に空白が入っています。"
                     "空白は取り除かれず別名として扱われます。"
                     if name != name.strip() else "")
            return (f"宣言グリフ `{name}` が入力フォント"
                    "（Modify）または輪郭入力（Standalone）に"
                    "ありません。" + extra +
                    "post 名か cmap の文字で実在する"
                    "グリフを指定してください。")
        if detail:
            return ("[[modify.glyphs]] の unicode/name/gid 指定が"
                    "入力フォントと一致するか確認してください"
                    "（併記時は全指定が同一 gid 必須）。")
    if code == "TH044":
        # compiler162 handoff: tokens val cast<funits>(px)
        # was bare TH044.
        if re.search(r"\bval\s+[A-Za-z_]\w*\s*=\s*"
                     r"cast\s*<\s*funits\s*>\s*\([^;]*\.px\b",
                     text):
            return ("tokens の val は CVTに登録される funits "
                    "値だけです。px からの cast は置けない"
                    "ため、260.funits のように直接書いて"
                    "ください。")
        # compiler170 handoff: const cast<px>(funits) /
        # const cast<funits>(px) / val cast<px>(funits)
        # were bare TH044 (val cast<funits>(px) above
        # already guides).
        _cast170 = re.search(
            r"\b(val|const)\s+[A-Za-z_]\w*\s*=\s*"
            r"cast\s*<\s*(px|funits)\s*>\s*\([^;]*"
            r"\.(px|funits)\b", text)
        # compiler171 handoff: val cast<funits>(Tokens.a)
        # with a px const a was bare TH044 (the literal
        # form above already guides).
        _cast171 = re.search(
            r"\bval\s+[A-Za-z_]\w*\s*=\s*cast\s*<\s*"
            r"funits\s*>\s*\(\s*Tokens\."
            r"([A-Za-z_]\w*)", text)
        if _cast171 and source and re.search(
                r"\bconst\s+" + re.escape(_cast171.group(1))
                + r"\s*=\s*[^;]*\.px\b", source):
            return ("tokens の val は CVTに登録される funits "
                    "値だけです。px の const からの cast は"
                    "置けないため、260.funits のように直接"
                    "書いてください。")
        if _cast170 and _cast170.group(2) != _cast170.group(3):
            return ("tokens の val / const では px と funits "
                    "の間の cast は定数式に置けません。"
                    "val なら 260.funits のように funits "
                    "で直接書き、px の定数は cast せず "
                    "8.px のように const へ書いてください。")
    if code == "TH036":
        # compiler162 handoff: const px Width.ConstrainTo was
        # bare TH036.
        _m = re.search(r"\.Width\.ConstrainTo\s*\(\s*"
                       r"Tokens\.([A-Za-z_]\w*)", text)
        if _m and source and re.search(
                r"\bconst\s+" + re.escape(_m.group(1))
                + r"\s*=\s*[^;]*\.px\b", source):
            return ("Width.ConstrainTo には CVTに登録される "
                    "tokens の val（funits）が要ります。px の "
                    "const は渡せないため、val で宣言し直して"
                    "ください。")
        # compiler170 handoff: Height.ConstrainTo with a
        # px const, and Width/Height.ConstrainTo with a
        # funits / int / bool const, were bare TH036
        # (Width with a px const above already guides).
        _m170 = re.search(
            r"\.(Width|Height)\.ConstrainTo\s*\(\s*"
            r"Tokens\.([A-Za-z_]\w*)", text)
        if _m170 and source and re.search(
                r"\bconst\s+" + re.escape(_m170.group(2))
                + r"\s*=", source):
            return (f"{_m170.group(1)}.ConstrainTo には "
                    "CVTに登録される tokens の val"
                    "（funits）が要ります。const は渡せ"
                    "ないため、val で宣言し直してください"
                    "（例: tokens { val stem = "
                    "80.funits; }）。")
    if code == "TH017":
        # compiler171 handoff: return 7.frames for an
        # int/px/funits/bool function was bare TH017, and
        # return px/int/funits/bool for a frames function
        # got the generic hint below, which never named
        # frames (or funits).
        if re.search(r"\breturn\s+-?\d+(?:\.\d+)?"
                     r"\.frames\s*;", text):
            return ("戻り値の型が宣言と合いません。frames は "
                    "7.frames のようなフレーム数だけで、"
                    "int / bool / px / funits の戻り値には"
                    "できません。宣言した型の値を返して"
                    "ください。")
        # compiler165 handoff: return true/false for an
        # int/px function, return 1 for a bool function and
        # return 0.5.px for an int function were bare TH017.
        if re.search(r"\breturn\s+(?:true|false|-?\d+"
                     r"(?:\.\d+)?(?:\.px|\.funits)?)\s*;",
                     text):
            return ("戻り値の型が宣言と合いません。int なら"
                    "整数、bool なら true / false、px なら "
                    "0.5.px、funits なら 80.funits、frames "
                    "なら 7.frames のように、宣言した型の"
                    "値を返してください。")
    if code == "TH104":
        # compiler171 handoff: frames argument / tape
        # element / assignment / arithmetic / cast type
        # mismatches were bare TH104, and the px-involving
        # forms got the generic px-literal hint, which
        # never mentions frames (misguiding).  The
        # .frames / cast<frames> in the line, or the
        # declared frames parameter / tape / variable in
        # the source, ties each shape to this hint;
        # matching types never reach TH104.
        _frames171 = (
            "型が合いません。frames は 7.frames のような"
            "フレーム数だけで、int / bool / px / funits "
            "とは代入・演算し合えません。型とリテラルの"
            "単位を揃えてください。")
        if re.search(r"\.frames\b|cast\s*<\s*frames\s*>",
                     text) and not re.search(
                # A plain declaration with a .frames
                # literal keeps the compiler170
                # declaration wording below.
                r"\b(?:var|val)\s+[A-Za-z_]\w*\s*:\s*"
                r"(?:int|frames|px|funits|bool)\s*=\s*"
                r"-?\d+(?:\.\d+)?\.frames\s*;", text):
            return _frames171
        if source:
            for _call171 in re.finditer(
                    r"\b([A-Za-z_]\w*)\s*\(\s*"
                    r"(?:true|false|-?\d+(?:\.\d+)?"
                    r"(?:\.px|\.funits)?)\s*\)", text):
                if re.search(
                        r"\bfn\s+"
                        + re.escape(_call171.group(1))
                        + r"\s*\([^)]*:\s*frames\b",
                        source):
                    return _frames171
            for _tape171 in re.finditer(
                    r"\b([A-Za-z_]\w*)\s*\[[^\]]*\]"
                    r"\s*\+?=\s*(?:true|false|-?\d+"
                    r"(?:\.\d+)?(?:\.px|\.funits)?)"
                    r"\s*;", text):
                if re.search(
                        r"\btape\s*<\s*frames\s*,[^>]*>"
                        r"\s+" + re.escape(_tape171.group(1))
                        + r"\b", source):
                    return _frames171
            for _assign171 in re.finditer(
                    r"(?<![\w.])([A-Za-z_]\w*)\s*\+?=\s*"
                    r"(?:true|false|-?\d+(?:\.\d+)?"
                    r"(?:\.px|\.funits)?)\s*;", text):
                if re.search(
                        r"\b(?:var|val)\s+"
                        + re.escape(_assign171.group(1))
                        + r"\s*:\s*frames\b", source):
                    return _frames171
        # compiler170 handoff: bool assigned to a px
        # variable and px assigned to a bool variable
        # got the generic px-literal hint (the px is in
        # the declaration, not the assigned value;
        # misguiding), int/funits plain assignments and
        # frames declaration mismatches were bare TH104.
        # The declared type in the source ties each shape
        # to this hint; matching types never reach TH104.
        for _assign170 in re.finditer(
                r"(?<![\w.])([A-Za-z_]\w*)\s*=\s*"
                r"(true|false|-?\d+(?:\.\d+)?"
                r"(?:\.px|\.funits)?)\s*;", text):
            if not source:
                break
            _decl170 = re.search(
                r"\b(?:var|val)\s+"
                + re.escape(_assign170.group(1))
                + r"\s*:\s*(px|bool|funits|int)\b",
                source)
            if not _decl170:
                continue
            _dt, _val = _decl170.group(1), _assign170.group(2)
            if _dt == "px" and _val in ("true", "false"):
                return ("代入の型が合いません。px には "
                        "0.5.px のような変位量を代入して"
                        "ください（真偽値で持つなら bool "
                        "で宣言してください）。")
            if _dt == "bool" and _val.endswith(".px"):
                return ("代入の型が合いません。bool には "
                        "true / false を代入してください"
                        "（変位量で持つなら px で宣言して"
                        "ください）。")
            if _dt == "funits" and re.fullmatch(
                    r"-?\d+", _val):
                return ("代入の型が合いません。funits には "
                        "80.funits のように単位を付けて"
                        "代入してください（数値で持つなら "
                        "int で宣言してください）。")
            if _dt == "int" and _val.endswith(".funits"):
                return ("代入の型が合いません。int には整数を"
                        "代入してください（フォント単位で"
                        "持つなら funits で宣言するか、"
                        "cast<int>(...) で変換してください）。")
        _decl170 = re.search(
            r"\b(?:var|val)\s+[A-Za-z_]\w*\s*:\s*"
            r"(int|frames|px|funits)\s*=\s*"
            r"(true|false|-?\d+(?:\.\d+)?"
            r"(?:\.px|\.funits|\.frames)?)\s*;", text)
        if _decl170:
            _dt, _val = _decl170.group(1), _decl170.group(2)
            _vt = ("bool" if _val in ("true", "false")
                   else "px" if _val.endswith(".px")
                   else "funits" if _val.endswith(".funits")
                   else "frames" if _val.endswith(".frames")
                   else "int")
            if _dt != _vt and "frames" in (_dt, _vt):
                return ("宣言の型が合いません。frames は "
                        "7.frames のようなフレーム数だけ"
                        "で、int / bool / px / funits とは"
                        "代入し合えません。型とリテラルの"
                        "単位を揃えてください。")
        # compiler165 handoff: f(true) for an int parameter
        # and metrics advance = true/false, rsb = false were
        # bare TH104 (lsb was already guided below).
        _call165 = re.search(
            r"\b([A-Za-z_]\w*)\s*\(\s*(?:true|false)\s*\)",
            text)
        if _call165 and source and re.search(
                r"\bfn\s+" + re.escape(_call165.group(1))
                + r"\s*\([^)]*:\s*int\b", source):
            return ("引数の型が合いません。int の引数には整数を"
                    "渡してください（真偽値で持つなら仮引数を "
                    "bool で宣言してください）。")
        # compiler166 handoff: f(false) for a px parameter,
        # f(true) for a funits parameter, f(1) for a bool
        # parameter, and plain assignments x = true (int x)
        # / x = 1 (bool x) were bare TH104.  The declared
        # parameter / variable type in the source is what
        # ties each shape to this hint.
        for _call166 in re.finditer(
                r"\b([A-Za-z_]\w*)\s*\(\s*"
                r"(true|false|-?\d+)\s*\)", text):
            if not source:
                break
            _fn166 = re.search(
                r"\bfn\s+" + re.escape(_call166.group(1))
                + r"\s*\([^)]*:\s*(px|funits|bool)\b",
                source)
            if _fn166 and ((_fn166.group(1) in ("px", "funits")
                            and _call166.group(2)
                            in ("true", "false"))
                           or (_fn166.group(1) == "bool"
                               and _call166.group(2)
                               not in ("true", "false"))):
                return ("引数の型が合いません。px の引数には "
                        "0.5.px、funits の引数には "
                        "80.funits、bool の引数には "
                        "true / false を渡してください。")
        # compiler167 handoff: f(1) for a px / funits
        # parameter and f(80.funits) for an int parameter
        # were bare TH104.  The declared parameter type in
        # the source ties each shape to this hint; matching
        # argument types never reach TH104 here.
        for _call167 in re.finditer(
                r"\b([A-Za-z_]\w*)\s*\(\s*"
                r"(-?\d+(?:\.\d+)?(?:\.funits)?)\s*\)",
                text):
            if not source:
                break
            _fn167 = re.search(
                r"\bfn\s+" + re.escape(_call167.group(1))
                + r"\s*\([^)]*:\s*(px|funits|int)\b",
                source)
            if _fn167 and ((_fn167.group(1) in ("px", "funits")
                            and ".funits"
                            not in _call167.group(2))
                           or (_fn167.group(1) == "int"
                               and ".funits"
                               in _call167.group(2))):
                return ("引数の型が合いません。px の引数には "
                        "0.5.px、funits の引数には "
                        "80.funits、int の引数には整数を"
                        "渡してください。")
        # compiler168 handoff: f(80.funits) / f(0.funits) /
        # f(-80.funits) for a bool parameter and a plain
        # assignment x = 80.funits (bool x) were bare
        # TH104; the declared bool type in the source ties
        # each shape to this hint.
        for _call168 in re.finditer(
                r"\b([A-Za-z_]\w*)\s*\(\s*"
                r"-?\d+(?:\.\d+)?\.funits\s*\)", text):
            if not source:
                break
            if re.search(
                    r"\bfn\s+" + re.escape(_call168.group(1))
                    + r"\s*\([^)]*:\s*bool\b", source):
                return ("引数の型が合いません。bool の引数"
                        "には true / false を渡して"
                        "ください（数値で持つなら仮引数を "
                        "int / funits で宣言してください）。")
        for _assign168 in re.finditer(
                r"(?<![\w.])([A-Za-z_]\w*)\s*=\s*"
                r"-?\d+(?:\.\d+)?\.funits\s*;", text):
            if not source:
                break
            if re.search(
                    r"\b(?:var|val)\s+"
                    + re.escape(_assign168.group(1))
                    + r"\s*:\s*bool\b", source):
                return ("代入の型が合いません。bool には "
                        "true / false を代入してください"
                        "（数値で持つなら int / funits で"
                        "宣言してください）。")
        # compiler169 handoff: x = true / x = false for a
        # funits x were bare TH104 (the declaration form
        # already guides).
        for _assign169 in re.finditer(
                r"(?<![\w.])([A-Za-z_]\w*)\s*=\s*"
                r"(?:true|false)\s*;", text):
            if not source:
                break
            if re.search(
                    r"\b(?:var|val)\s+"
                    + re.escape(_assign169.group(1))
                    + r"\s*:\s*funits\b", source):
                return ("代入の型が合いません。funits には "
                        "80.funits のようなフォント単位を"
                        "代入してください（真偽値で持つなら "
                        "bool で宣言してください）。")
        for _assign166 in re.finditer(
                r"(?<![\w.])([A-Za-z_]\w*)\s*=\s*"
                r"(true|false|-?\d+)\s*;", text):
            if not source:
                break
            _decl166 = re.search(
                r"\b(?:var|val)\s+"
                + re.escape(_assign166.group(1))
                + r"\s*:\s*(int|bool)\b", source)
            if _decl166 and (
                    (_decl166.group(1) == "int"
                     and _assign166.group(2)
                     in ("true", "false"))
                    or (_decl166.group(1) == "bool"
                        and _assign166.group(2)
                        not in ("true", "false"))):
                return ("代入の型が合いません。int には整数、"
                        "bool には true / false を代入して"
                        "ください（数値で持つなら int で宣言"
                        "してください）。")
        if re.search(r"\badvance\s*=\s*(?:true|false)\s*;",
                     text):
            return ("metrics の advance は funits 型です。"
                    "600.funits のように書いてください。")
        if re.search(r"\brsb\s*=\s*(?:true|false)\s*;",
                     text):
            return ("metrics の rsb は funits 型です。"
                    "40.funits のように書いてください。")
        # compiler162 handoff: const px in metrics advance /
        # lsb, var px = funits and var bool = 1 were bare
        # TH104.
        _m = re.search(r"\b(advance|lsb)\s*=\s*"
                       r"Tokens\.([A-Za-z_]\w*)", text)
        if _m and source and re.search(
                r"\bconst\s+" + re.escape(_m.group(2))
                + r"\s*=\s*[^;]*\.px\b", source):
            return (f"metrics の {_m.group(1)} は funits 型"
                    "です。px の const は渡せないため、直接 "
                    "600.funits と書くか tokens の val"
                    "（funits）を参照してください。")
        if re.search(r"\b(?:var|val)\s+[A-Za-z_]\w*\s*:\s*"
                     r"px\s*=\s*[^;]*\.funits\b", text):
            return ("px 型の変数に funits は代入できません。"
                    "変位量は 0.5.px のように px で書くか、"
                    "cast<px>(...) で明示変換してください。")
        # compiler163 handoff: var x: int = true, var x:
        # int = 80.funits and a bare-int compose offset
        # were bare TH104.
        if re.search(r"\b(?:var|val)\s+[A-Za-z_]\w*\s*:\s*"
                     r"int\s*=\s*(?:true|false)\s*;", text):
            return ("int 型に bool は代入できません。真偽値で"
                    "持つなら bool、数値で持つなら 1 / 0 の "
                    "int で宣言してください。")
        if re.search(r"\b(?:var|val)\s+[A-Za-z_]\w*\s*:\s*"
                     r"int\s*=\s*-?\d+(?:\.\d+)?\.funits"
                     r"\s*;", text):
            return ("int 型に funits は代入できません。フォント"
                    "単位で持つなら funits 型、数値で持つなら "
                    "cast<int>(...) で明示変換してください。")
        if re.search(r"\bcompose\s*\([^)]*@\(\s*-?\d"
                     r"(?:\.\d+)?\s*[,)]"
                     r"|\bcompose\s*\([^)]*@\([^)]*,\s*-?\d"
                     r"(?:\.\d+)?\s*\)", text):
            return ("compose のオフセットは funits 型です。"
                    "@(10.funits, 0.funits) のように "
                    "`.funits` を付けてください。")
        # compiler164 handoff: bool at px / funits /
        # metrics lsb / kerning value / compose offset use
        # sites was bare TH104.
        if re.search(r"\b(?:var|val)\s+[A-Za-z_]\w*\s*:\s*"
                     r"px\s*=\s*(?:true|false)\s*;", text):
            return ("px 型に bool は代入できません。変位量は "
                    "0.5.px のように px で書いてください。")
        if re.search(r"\b(?:var|val)\s+[A-Za-z_]\w*\s*:\s*"
                     r"funits\s*=\s*(?:true|false)\s*;",
                     text):
            return ("funits 型に bool は代入できません。"
                    "フォント単位は 80.funits のように"
                    "書いてください。")
        if re.search(r"\blsb\s*=\s*(?:true|false)\s*;",
                     text):
            return ("metrics の lsb は funits 型です。"
                    "40.funits のように書いてください。")
        if re.search(r"\bpair\s*\([^)]*\)\s*=>\s*"
                     r"(?:true|false)\s*;", text):
            return ("kerning の値は funits 型です。"
                    "-40.funits のように書いてください。")
        if re.search(r"\bcompose\s*\([^)]*@\(\s*"
                     r"(?:true|false)\s*[,)]"
                     r"|\bcompose\s*\([^)]*@\([^)]*,\s*"
                     r"(?:true|false)\s*\)", text):
            return ("compose のオフセットは funits 型です。"
                    "@(10.funits, 0.funits) のように "
                    "`.funits` を付けてください。")
        if re.search(r"\b(?:var|val)\s+[A-Za-z_]\w*\s*:\s*"
                     r"bool\s*=\s*-?\d", text):
            return ("bool 型には true / false だけが代入でき"
                    "ます。数値で持つなら int で宣言して"
                    "ください。")
        # Const px passed where funits is required
        # (compiler161 handoff): kerning value and compose
        # offset via a px const were bare TH104, unlike the
        # direct .px literal forms.  The source scan confirms
        # the referenced const really holds a px value, so an
        # int const keeps its own path.
        _m = re.search(r"\bpair\s*\([^)]*\)\s*=>\s*"
                       r"Tokens\.([A-Za-z_]\w*)", text)
        if _m and source and re.search(
                r"\bconst\s+" + re.escape(_m.group(1))
                + r"\s*=\s*[^;]*\.px\b", source):
            return ("カーニング量は funits 型です。px の "
                    "const は渡せないため、直接 -40.funits と"
                    "書くか tokens の val（funits）を参照して"
                    "ください。")
        _m = re.search(r"\bcompose\s*\([^)]*@\(\s*"
                       r"Tokens\.([A-Za-z_]\w*)", text)
        if _m and source and re.search(
                r"\bconst\s+" + re.escape(_m.group(1))
                + r"\s*=\s*[^;]*\.px\b", source):
            return ("compose のオフセットは funits 型です。"
                    "px の const は渡せないため、"
                    "@(10.funits, 0.funits) のように書いて"
                    "ください。")
        # compiler172 handoff: a px const in metrics rsb
        # (advance / lsb above already guide) and a frames
        # const in metrics advance / lsb / rsb, a kerning
        # value or a compose offset were bare TH104; the
        # source scan confirms the referenced const really
        # holds a px / frames value.
        _m = re.search(r"\brsb\s*=\s*"
                       r"Tokens\.([A-Za-z_]\w*)", text)
        if _m and source and re.search(
                r"\bconst\s+" + re.escape(_m.group(1))
                + r"\s*=\s*[^;]*\.px\b", source):
            return ("metrics の rsb は funits 型です。px の "
                    "const は渡せないため、直接 40.funits と"
                    "書くか tokens の val（funits）を参照して"
                    "ください。")
        _m = re.search(r"\b(advance|lsb|rsb)\s*=\s*"
                       r"Tokens\.([A-Za-z_]\w*)", text)
        if _m and source and re.search(
                r"\bconst\s+" + re.escape(_m.group(2))
                + r"\s*=\s*[^;]*\.frames\b", source):
            return (f"metrics の {_m.group(1)} は funits 型"
                    "です。frames の const は渡せないため、"
                    "直接 600.funits と書くか tokens の val"
                    "（funits）を参照してください。")
        _m = re.search(r"\bpair\s*\([^)]*\)\s*=>\s*"
                       r"Tokens\.([A-Za-z_]\w*)", text)
        if _m and source and re.search(
                r"\bconst\s+" + re.escape(_m.group(1))
                + r"\s*=\s*[^;]*\.frames\b", source):
            return ("カーニング量は funits 型です。frames の "
                    "const は渡せないため、直接 -40.funits と"
                    "書くか tokens の val（funits）を参照して"
                    "ください。")
        _m = re.search(r"\bcompose\s*\([^)]*@\(\s*"
                       r"Tokens\.([A-Za-z_]\w*)", text)
        if _m and source and re.search(
                r"\bconst\s+" + re.escape(_m.group(1))
                + r"\s*=\s*[^;]*\.frames\b", source):
            return ("compose のオフセットは funits 型です。"
                    "frames の const は渡せないため、"
                    "@(10.funits, 0.funits) のように書いて"
                    "ください。")
        # bool counted into an int (compiler141 KMP match
        # counting): f += (data[i] == 1) / var f: int =
        # (a == b) got only the generic cast hint, and no
        # cast fixes bool -> int.
        if re.search(r"(?:\+=|-=)\s*\(?[^;]*(?:==|!=|<=|>=)"
                     r"|:\s*int\s*=\s*\(?[^;]*(?:==|!=|<=|>=|"
                     r"&&|\|\|)", text):
            return ("bool は int へ代入・加算できません"
                    "（cast でも変換できません）。条件分岐で"
                    "数えてください（例: if (data[i] == 1) "
                    "{ found += 1; }）。")
        # ConstrainTo(Token.stem): singular/capitalised
        # namespace, reported as a type mismatch at the glyph
        # (compiler139 yen stem).
        m = re.search(r"\b(?:Token|token)\.([A-Za-z_]\w*)",
                      text)
        if m and "ConstrainTo" in text:
            return ("トークン参照は大文字始まりの複数形 "
                    f"`Tokens.{m.group(1)}` です（宣言側の "
                    "tokens { ... } は小文字）。")
        # kerning pair value is funits: pair(...) => -40 got
        # the generic "cast it" hint (compiler139 yen/euro).
        m = re.search(r"\bpair\s*\([^)]*\)\s*=>\s*"
                      r"(-?\d+)\s*;", text)
        if m:
            return ("kerning の値は funits 型です。"
                    f"`pair(\"¥\", \"€\") => {m.group(1)}"
                    ".funits;` のように `.funits` を付けて"
                    "ください。")
        # tokens val with a boolean result (compiler152
        # system B handoff): val a = 1.funits == 1.funits
        # contains ".funits", so the check below skipped it
        # and no concrete hint appeared; the multiline form
        # (val on its own line inside tokens) was missed for
        # the same reason.  Read the declaration statement
        # from the source at the diagnostic position (the
        # declared name, just after val) instead of the
        # single line.  const is not barred (const bool/px
        # compile), so val only.
        _val_m = re.search(r"\bval\s+$", text[:column - 1]) \
            if column else None
        if source and line and column and _val_m \
                and "tokens" in source \
                and _inside_named_block(source, line, column,
                                        r"\btokens\b"):
            lines = source.split("\n")
            if line <= len(lines):
                offset = sum(len(ln) + 1
                             for ln in lines[:line - 1]) \
                    + _val_m.start()
                m = re.match(r"val\s+([A-Za-z_]\w*)\s*=\s*"
                             r"([^;]*);",
                             source[offset:offset + 4096],
                             re.DOTALL)
                if m:
                    expr = re.sub(r"cast\s*<[^>]*>", "cast",
                                  m.group(2))
                    # cast<funits>(true) keeps its non-bool
                    # hint (compiler153 pin): blank the cast
                    # argument before the bool scan below.
                    expr = re.sub(r"cast\([^()]*\)", "cast",
                                  expr)
                    # compiler154 handoff: a bare bool literal
                    # (val a = true / !false / (true)) has no
                    # comparison operator, so it fell to the
                    # funits-only hint below, which never says
                    # bool itself is the problem or where a
                    # bool constant belongs.
                    if re.search(r"==|!=|<=|>=|&&|\|\||"
                                 r"(?<![<])<(?![<=])|"
                                 r"(?<![>])>(?![>=])|"
                                 r"\b(?:true|false)\b", expr):
                        return ("tokens の val に置けるのは "
                                "funits の値だけで、比較・論理"
                                "演算の結果（bool）は置けません"
                                "（CVTに登録されます）。真偽値の"
                                "定数は tokens { const 名前 = "
                                "式; } として Tokens.名前 で参照"
                                "するか、prep 内の val で宣言"
                                "してください。")
                    if ".funits" not in m.group(2):
                        # compiler178 F2: val is the CVT
                        # registration (funits only); a px
                        # constant belongs in const, which
                        # the old wording denied.
                        return ("tokens の val（CVT登録）に置ける"
                                "のは funits の値だけです"
                                "（例: tokens { val stem = "
                                "260.funits; }）。px の定数は "
                                "tokens { const 名前 = 8.px; } "
                                "のように const に置けます"
                                "（int / bool / frames の定数も "
                                "const です）。")
        # tokens val holds CVT (funits) values only: a
        # px/int/bool val used to get the generic cast hint,
        # which cannot fix it (compiler134 real-use).  const
        # is not barred (compiler178 F2), so val only.
        m = re.search(r"\btokens\s*\{[^}]*\bval\s+"
                      r"([A-Za-z_]\w*)\s*=\s*([^;]*);", text)
        if m and ".funits" not in m.group(2):
            return ("tokens の val（CVT登録）に置けるのは "
                    "funits の値だけです（例: "
                    "tokens { val stem = 260.funits; }）。"
                    "px の定数は tokens { const 名前 = "
                    "8.px; } のように const に置けます"
                    "（int / bool / frames の定数も "
                    "const です）。")
        # metrics advance/lsb/rsb are funits: a bare number or a
        # .px literal used to get no hint, or the misleading
        # generic "cast it" one (compiler133 real-use).
        m = re.search(r"\b(advance|lsb|rsb)\s*=\s*([^;]*)", text)
        if m and re.match(r"\s*-?\d", m.group(2)) and \
                ".funits" not in m.group(2):
            return (f"metrics の {m.group(1)} は funits 型です。"
                    f"`{m.group(1)} = 1400.funits;` のように"
                    " `.funits` を付けてください"
                    "（素の整数や .px では渡せません）。")
        # var x: px = 1 / var x: funits = 180: the annotation
        # already says the unit, the literal just lacks it.
        m = re.search(r"\b(?:var|val)\s+[A-Za-z_]\w*\s*:\s*"
                      r"(px|funits)\s*=\s*(-?\d+(?:\.\d+)?)\s*;",
                      text)
        if m:
            return (f"{m.group(1)} 型へは素の数値を代入できません。"
                    f"リテラルに単位を付けてください"
                    f"（例: {m.group(2)}.{m.group(1)}）。"
                    "int の式なら cast<" + m.group(1) +
                    ">(...) で変換してください。")
        # ConstrainTo(Tokens.stem / 2): only a bare token
        # reference is accepted; derive a token first
        # (compiler135 real-use, halving the stem for r).
        m = re.search(r"\.ConstrainTo\s*\(\s*Tokens\.(\w+)\s*"
                      r"[-+*/%]", text)
        if m:
            return ("ConstrainTo に渡せるのはトークン参照"
                    "そのものだけで、演算式は渡せません。"
                    "派生トークンを宣言してください"
                    f"（例: tokens {{ val half = "
                    f"Tokens.{m.group(1)} / 2; }} として "
                    "ConstrainTo(Tokens.half)）。")
        m = re.search(r"\.ConstrainTo\s*\(\s*([^)]*)\)", text)
        if m and not m.group(1).strip().startswith("Tokens."):
            return ("ConstrainTo には数値リテラルを直接渡せません。"
                    "tokens { val stem = 180.funits; } のように"
                    "トークンを宣言して "
                    "ConstrainTo(Tokens.stem) と渡してください。")
        m = re.search(r"\.(ShiftX|ShiftY|Shift)\s*\(\s*([^)]*)\)",
                      text)
        if m and ".px" not in m.group(2) and \
                "cast<px>" not in m.group(2):
            return (f"{m.group(1)} の変位量は px 型です。"
                    "リテラルなら `1.px` / `0.5.px`、int の式なら "
                    "cast<px>(...) で変換してください。")
    if code == "TH104" and ".px" in text:
        return ("px リテラルが混ざっています。cast<int>(...) / "
                "cast<funits>(...) で明示変換するか、左辺を px 型に"
                "してください。")
    return None
