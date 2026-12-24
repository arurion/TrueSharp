# コンパイラ compiler111 系統A 報告（2026-12-24）

残FAIL「program.assembly の内容、getBytecode/compile
戻り値の形」を是正した。実 TTFont の実体化済み
prep/fpgm について、`Program.assembly` の内容
（未知ニーモニック・構文不正・PUSH 範囲外等、
bytecode と併存する場合の乖離・不正を含む）と、
`getBytecode()`/`compile()` の戻り値・副作用が保存内容と
乖離する形（Program でない getBytecode 構築形、
getBytecode/_assemble/compile/tobytes のサブクラス・
インスタンス上書き、program/bytecode プロパティ、
assembly 走査・属性取得の上書き）を、既存コード
`TH070`（新規診断なし）で全入口
（`open_input`・`plan_bases`・`make_plan`・
`apply_modify`・`generate_payload`・
`program_from_source`）・モードによらず部分変更前に
止める。グリフ program も `_check_glyph_structure` 側で
同じ判定に寄せた（plan_bases・make_plan・apply_modify・
generate_payload。program_from_source のグリフ構造判定
なしは既存境界として残FAIL）。判定では対象の
getBytecode/compile を呼ばないため、任意コード実行・
副作用・呼ぶたびに変わる戻り値の問題は判定自体では
生じない。assembly の内容は素の Program の複製で
組み立てて検証し、対象自体は変更しない。上書きのない
サブクラス、空 Program、assembly 列形、array('b')
bytecode、bytecode と一致する assembly
（getAssembly(preserve=True) 生成形を含む）、対応クラス
実体の冗長 data、stub 形、lazy 未実体化、対象限定入口
（extract_outline・cap_height_ref・glyph_point_count）の
既存受理は維持する。正常入力バイトは不変、誤拒否は
追加していない。GA・凍結・完了宣言ではない。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示を
維持）。仕様変更履歴111・統合回帰・ZIP・pushは統合担当が
直列実施する。仕様・STATUS・統合報告・kit系・ga-leanには
触れていない。serif系TH067緩和はユーザー裁定が必要なため
触れていない。受け入れ31件は分母分離のため統合報告側で
単独実行する。

## 候補比較と選定理由

- 判定で getBytecode/compile を1回呼んで戻り値の型・内容を
  確かめる案は、任意コード実行と副作用（保存内容の確定・
  program 自体の書き換え）を判定で起こし、状態依存の
  戻り値では次回（走査・保存）の一致も証明できないため
  採らなかった。compiler110 が残FAILとした理由そのもの
  である。
- 代わりに、fontTools そのものの振る舞い（上書きなし）で
  あることだけを呼ばずに確かめる境界とした。戻り値が
  たまたま正しい上書き・構築形も止まるが、実在フォントは
  対応クラス＋Program(array('B')) の形しか現れず
  （下記実測）、誤拒否なしに閉じられる。compiler110 が
  生保持・compile 構築形・汎用サブクラスを止めた境界と
  同じ考え方である。
- assembly の内容は、保存時と同じ組み立てを素の Program の
  複製で行うことで、対象へ副作用なく検証できる。
  bytecode と併存する assembly は、従来は冗長欄として
  問わなかったが、内容が乖離・不正な形はどちらが正か
  定まらず保存で黙って落ちるため、一致する場合だけを
  受理する形へ寄せた。getAssembly(preserve=True) 生成形は
  システムフォントの prep/fpgm 全3,386件で再組み立てが
  bytecode と完全一致することを実測した。
  getAssembly(preserve=False) の PUSH 統合形は符号化が
  bytecode と異なる場合があり、その形は乖離として止める
  （意味が同じでも、どちらの符号化が正かは定まらない）。

## 実測（是正前）

- 3グリフ合成フォント（`.notdef`・H・A）の構築形で
  測った。assembly のみの未知ニーモニック・構文不正・
  引数ビット不正・PUSHB/PUSHW 範囲外・INSTR999・小文字・
  数値のみ・NPUSHB 300要素は、plan_bases・make_plan・
  apply_modify・generate_payload で未捕捉
  KeyError/tt_instructions_error/AssertionError/
  AttributeError、program_from_source では受理
  （保存時未捕捉例外）となった。モード
  keep/replace/keep-append でも同様だった。
- bytecode と併存する assembly は、乖離した正常形
  （bytecode=`b'\x00'`・assembly=`['SVTCA[1]']`）・
  不正形（`['NOPE']`）・非文字列要素・文字列形のいずれも
  全入口受理され、保存は bytecode 側だけが残り
  assembly は黙って落ちた。
- getBytecode 構築形（Program でない形）は、戻り値
  bytes/bytearray は全入口受理、str/int は未捕捉
  TypeError、list/array は全入口受理・保存時未捕捉
  TypeError、None は入口により受理と未捕捉例外に分かれ、
  例外を投げる形は未捕捉例外、呼ぶたびに変わる形は
  全入口受理して走査内容と保存内容が乖離した。
- Program サブクラスの getBytecode 上書き（bytecode と
  別内容・str 戻り値）、インスタンス影、_assemble 上書き、
  テーブルサブクラスの compile 上書き（別内容・str・例外・
  状態依存・program 書き換え）、compile インスタンス影、
  bytecode array の tobytes 上書き、assembly list
  サブクラスの状態依存イテレーション、program/bytecode
  プロパティ上書きはいずれも全入口受理され、保存内容が
  走査内容と乖離するか保存時未捕捉例外となった。
- グリフ program も、bytecode と乖離する assembly・
  getBytecode 構築形・状態依存/別内容の getBytecode
  上書きが plan_bases・make_plan・apply_modify・
  generate_payload で受理され保存内容と乖離した
  （assembly のみの不正内容は従来も TH070、
  program_from_source は受理する既存境界）。
- 既存受理として維持した形: 対応クラス＋正常
  program（assembly のみ正常・bytecode のみ・両者一致）、
  prep/fpgm 相互配置、上書きのない対応クラス/Program/
  array/list サブクラス、空 Program、assembly
  list/tuple/空、array('b') bytecode、一致 assembly と
  冗長 data の併存、getAssembly(preserve=True) 生成形、
  stub 形、lazy 未実体化、対象限定入口の対象外テーブル
  不正。
- システムフォント1,849ファイル（TTC 4件は読込対象外、
  残り1,845件）の prep/fpgm を実体化したところ、
  prep 1,693件・fpgm 1,693件は全て対応クラス＋
  `Program`（bytecode `array('B')`、assembly なし）で、
  getAssembly(preserve=True) の再組み立ては全3,386件で
  bytecode と完全一致した。

## 是正内容

- `modify/modify_proto.py` に `_validate_program` を追加し、
  `_check_program_table`（prep/fpgm）と
  `_check_glyph_structure` 内のグリフ program 判定を
  同じ境界に寄せた。判定は既に全入口に配線済みであり、
  実体化・走査で未捕捉例外になる前に行われる。実体
  None 等の既存文面・優先順は変えていない。モードに
  よらず止める。判定では対象の getBytecode/compile を
  呼ばず、assembly のみの正常形でも判定で bytecode の
  キャッシュは作らない（テストで確認）。
- 正常入力バイトは不変である（合成正常入力の
  `modify_source` 出力ハッシュ
  `673015a6643118e7…`、DejaVuSans Modify Align の
  出力ハッシュ `a44655de8212…` は compiler83〜110
  と一致）。システムフォント1,849ファイル（TTC 4件は
  読込対象外、残り1,845件）を全テーブル実体化して
  本判定と `plan_bases` に通し、compiler110 の実測と
  全件一致した（本判定受理1,845件、`plan_bases` 受理
  1,844件＋TH070 1件（NotoColorEmoji）。誤拒否の追加
  なし・未捕捉例外の追加なし）。
- 旧期待追随は是正対象そのものの2件のみ
  （`modify/test_compiler110_residual_a.py` の
  getBytecode 構築形受理と、bytecode と乖離する冗長
  assembly 受理を TH070 期待へ変更し、一致 assembly の
  受理を1件追加。同スイートは162件から163件）。
  期待緩和はない。

## テスト

- 新規 `modify/test_compiler111_residual_a.py`
  160/160 PASS（分母は本スイート160件のみ）。
  正常形全入口5件、assembly 未知 prep/fpgm 全入口10件＋
  内容変種8件、bytecode+乖離 assembly 全入口5件＋変種4件、
  getBytecode 構築形 bytes/str 全入口20件（判定で呼ばない
  確認含む）＋変種12件、getBytecode/_assemble 上書き
  全入口5件＋呼ばない確認1件＋変種3件、compile 上書き
  全入口5件＋呼ばない確認1件＋変種4件、tobytes/走査/
  プロパティ/属性取得/辞書差し替え上書き8件、reader 残存形12件（復活なし確認含む）＋
  lazy 2件、モード別6件、優先順・部分変更
  なし・判定副作用なし4件、グリフ program 4入口12件＋
  上書き1件＋program_from_source 既存境界1件＋正常2件、
  正当な形・既存受理（保存再読込・サブクラス・Program 形・
  一致 assembly・preserve=False 乖離・stub・lazy・
  対象限定入口・open_input）21件、実フォント5件＋
  NotoColorEmoji の TH070 維持、出力バイト不変2件を含む。
- 関連回帰は下記のとおり実行し全て PASS（分母は
  各スイート単独、合算しない。UNINTEGRATED の FAIL 表示は
  維持）:
  `modify/test_compiler89_residual_a.py` 73/73、
  90残A 93/93、91残A 81/81、92残A 68/68、93残A
  77/77、94残A 109/109、95残A 71/71、96残A
  110/110、97残A 123/123、98残A 153/153、99残A
  206/206、100残A 286/286、101残A 90/90、102残A
  113/113、103残A 111/111、104残A 92/92、105残A
  90/90、106残A 62/62、107残A 209/209、108残A
  111/111、109残A 174/174、110残A 163/163、
  111残A 160/160（本スイート）、k05_modify_api
  110/110、test_modify 74/74、integration 23/23、
  integration2 39/39、integration3 31/31、
  integration4 38/38、integration5 75/75、
  compiler25_dsig 37/37、compiler9_save_perf 34/34、
  round8_fullpath_modify_entry 27/27、k06_modify
  56/56、round4_glyph_instr_splice 31/31、
  compiler62_k05 31/31、63 30/30、64 31/31、
  65 25/25、66 41/41、67 40/40、68 75/75、
  69 56/56、70 68/68、71 69/69、72 66/66、
  73_k05a 148/148、73_k05b 54/54、74_k05a
  150/150、74_k05b 57/57、75_k05a 94/94、75_k05b
  45/45、76_k05a 102/102、76_k05b 49/49、77_k05a
  95/95、77_k05b 60/60、78_k05a 79/79、78_k05b
  81/81、79_k05a 51/51、79_k05b 68/68、80_k05a
  104/104、80_k05b 60/60、81_k05a 64/64、81_k05b
  65/65、82_k05a 54/54、82_k05b 78/78、83_k05a
  54/54、83_k05b 50/50、84_k05a 48/48、84_k05b
  36/36、85_k05a 61/61、85_k05b 35/35、86_k05a
  73/73、86_k05b 43/43、87_k05a 87/87、87_k05b
  64/64、88_k05a 96/96、88_k05b 44/44
  （78スイート全 exit 0）。

## 仕様・文書（統合担当への明記）

- 仕様変更履歴111に、実 TTFont の実体化済み prep/fpgm に
  ついて、`Program.assembly` の内容（未知ニーモニック・
  構文不正・PUSH 範囲外等、bytecode と併存する場合の
  乖離・不正を含む）と、`getBytecode()`/`compile()` の
  戻り値・副作用が保存内容と乖離する形（Program でない
  getBytecode 構築形、getBytecode/_assemble/compile/
  tobytes のサブクラス・インスタンス上書き、
  program/bytecode プロパティ、assembly 走査・属性取得の
  上書き）が既存コード `TH070`（新規診断なし）で全入口・
  モードによらず止まること、グリフ program も
  plan_bases・make_plan・apply_modify・generate_payload で
  同じ判定になることを明記すること。従来は入口により
  未捕捉例外と受理に分かれ、bytecode と併存する assembly は
  保存で黙って落ち、状態依存・別内容の戻り値は走査内容と
  保存内容が乖離したこと、判定では対象の
  getBytecode/compile を呼ばず assembly は複製で組み立てて
  検証すること、上書きのないサブクラス・空 Program・
  assembly 列形・array('b') bytecode・bytecode と一致する
  assembly（getAssembly(preserve=True) 生成形）・冗長
  data・stub 形・lazy 未実体化・対象限定入口・実体 None 等の
  既存文面と優先順の既存受理、getAssembly(preserve=False) の
  符号化が異なる形は乖離として止まること、prep/fpgm 以外の
  保持テーブルの compile 上書き/構築形・グリフ実体の
  compile 上書き・program_from_source のグリフ program が
  残FAILであること、正常入力バイト不変、旧期待追随は
  是正対象そのもの2件のみであることも併記すること。

## 変更ファイル

- `modify/modify_proto.py`（`_validate_program` 追加、
  `_check_program_table` の拡張、グリフ program 判定の
  同一境界化、`_check_table_entities` の説明追記）
- `modify/test_compiler111_residual_a.py`（新規）
- `modify/test_compiler110_residual_a.py`（旧期待追随2件＋
  一致 assembly 受理1件追加）
- `reports/compiler111-residual-a.md`（本報告）

## 残FAIL

- 必須テーブル内容の構造不正全般の残り（未知版
  `OS/2` の生バイト保持、実体化前に落ちた末尾
  バイト、実体化前に落ちた format 1 langTag の
  ように実体化形と区別できない形、再導出名と
  一致する内部名の形式3.0への変更形（正規の
  形式3.0と区別できず名前も保持される既存受理）、
  宣言を消し切った WOFF 由来形・`sfntVersion` を
  対応値へ書き換えた形、生 `post` の欄・内容
  そのものが落ちた構築形、予約フラグビット・
  scale 0・特異な2x2・OVERLAP 両立て等の意味が
  定まる保持形、パディング配分の範囲内で境界を
  ずらした形、区間が偶然有効な別グリフとして
  読める形、予約欄非ゼロ・caret 0/0 等の意味が
  定まる保持形、prep/fpgm 以外の保持テーブルの
  compile 上書き/構築形の戻り値の形、グリフ実体の
  compile 上書き、program_from_source における
  グリフ program の乖離形（グリフ構造判定なしの
  既存境界）、判定材料自体（font.tables・グリフ実体等）の
  属性取得を偽る形、prep/fpgm/cvt 以外で内容欄が欠けた
  `DefaultTable` サブクラス実体の内容）、導出グリフ順長と
  `maxp.numGlyphs` の不一致自体（全入口側は既に TH070。
  対象限定入口では分母をグリフ順長とした）、後方ジャンプ
  越し保持状態、上界証明不能な動的添字/点番号、
  非単点 FDEF ID、CVT 規範の本文明記、注釈なし
  素通り（意図的維持）、UNINTEGRATED 3件。
- GA・凍結・完了宣言なし。rc64凍結版は不変。

## 仕様変更履歴111 追記文案

実 TTFont の実体化済み prep/fpgm について、
`Program.assembly` の内容（未知ニーモニック・構文不正・
PUSH 範囲外等、bytecode と併存する場合の乖離・不正を
含む）と、`getBytecode()`/`compile()` の戻り値・副作用が
保存内容と乖離する形（Program でない getBytecode
構築形、getBytecode/_assemble/compile/tobytes の
サブクラス・インスタンス上書き、program/bytecode
プロパティ、assembly 走査・属性取得・辞書差し替えの
上書き）が、既存コード `TH070`（新規診断なし）で全入口・
モードによらず部分変更前に止まる。グリフ program も
plan_bases・make_plan・apply_modify・generate_payload で
同じ判定になる。従来は入口により未捕捉例外と受理に
分かれ、bytecode と併存する assembly は保存で黙って
落ち、状態依存・別内容の戻り値は走査内容と保存内容が
乖離していた。判定では対象の getBytecode/compile を
呼ばず、assembly は素の Program の複製で組み立てて
検証する。上書きのないサブクラス・空 Program・
assembly 列形・array('b') bytecode・bytecode と一致する
assembly（getAssembly(preserve=True) 生成形）・冗長
data・stub 形・lazy 未実体化・対象限定入口・実体 None 等の
既存文面と優先順の既存受理は維持し、
getAssembly(preserve=False) の符号化が異なる形は乖離と
して止まる。prep/fpgm 以外の保持テーブルの compile
上書き/構築形・グリフ実体の compile 上書き・
program_from_source のグリフ program は残FAILである。
正常入力バイトは不変、旧期待追随は是正対象そのもの
2件のみ。
