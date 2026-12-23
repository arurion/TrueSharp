# コンパイラ compiler110 系統A 報告（2026-12-24）

残FAIL「必須テーブル内容の構造不正全般の残り」のうち、
compiler109 が残した `prep`・`fpgm` の `program` と `cvt` の
`values` の形を是正した。実 TTFont の実体化済み
prep/fpgm/cvt について、実体クラス（prep/fpgm は
`table__p_r_e_p`/`table__f_p_g_m`、cvt は `table__c_v_t`。
サブクラスと prep/fpgm 相互配置を含む）と内容の形
（`program` 欠落・命令列でない形、`Program.bytecode` が
1バイト要素 array でない形、`Program.assembly` が文字列の
列でない形、`values` 欠落・`array('h')` でない形）を、既存
コード `TH070`（新規診断なし）で全入口
（`open_input`・`plan_bases`・`make_plan`・
`apply_modify`・`generate_payload`・
`program_from_source`）で部分変更前に止める。対応クラス
実体の冗長 `data`、bytecode がある場合の冗長 `assembly`、
空 `Program`、assembly 列形、`array('b')` bytecode、
`getBytecode` を持つ構築形、stub 形、lazy 未実体化、
対象限定入口（`extract_outline`・`cap_height_ref`・
`glyph_point_count`）の既存受理は維持する。実体 None 等の
既存文面・優先順は変えていない。正常入力バイトは不変、
誤拒否は追加していない。GA・凍結・完了宣言ではない。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示を
維持）。仕様変更履歴110・統合回帰・ZIP・pushは統合担当が
直列実施する。仕様・STATUS・統合報告・kit系・ga-leanには
触れていない。serif系TH067緩和はユーザー裁定が必要なため
触れていない。受け入れ31件は分母分離のため統合報告側で
単独実行する。

## 候補比較と選定理由

- 候補例の未知版 `OS/2` の生バイト保持は、将来版の
  欄構成を現行の意味論で閉じると保持出力を壊し得る、
  意味が定まる保持形であるため既存受理を維持し
  残FAILとして残した（compiler99・102〜109 の
  境界どおり）。
- `compile` 構築形の戻り値の形は、判定で `compile` を
  呼ぶ副作用（保存内容の確定・任意コード実行）を
  避けるため compiler109 と同様に残FAILとして残した。
  `program.assembly` の内容（未知ニーモニック等）と
  `getBytecode` 戻り値の形も同じ理由で残す。
- prep/fpgm/cvt は保持専用でなく、入口が
  `program`/`values` を走査し保存がそこから
  再コンパイルするため、生保持・compile 構築形・汎用
  サブクラスでは走査内容と保存内容が乖離し得る。
  実在フォントでは対応クラス＋`Program(array('B'))`/
  `array('h')` の形しか現れないため（下記実測）、
  誤拒否なしに閉じられる。

## 実測（是正前）

- 3グリフ合成フォント（`.notdef`・H・A）の構築形・
  reader 残存形・lazy 形で測った。`program` 欠落・
  None・str/bytes/int/list/object の形と
  `Program.bytecode` が bytes/str/list/None・
  `array('H'/'h'/'i')` の形、`assembly` が文字列・
  非文字列要素の形は、plan_bases・make_plan・
  apply_modify・generate_payload で未捕捉
  AttributeError/TypeError、program_from_source では
  受理（保存時未捕捉例外）となった。モード
  keep/replace/keep-append でも入口により受理と
  未捕捉例外に分かれた（replace の plan_bases・
  apply_modify は bad prep を受理）。
- `cvt values` 欠落・None の形は入口により未捕捉
  例外か受理、list/str/bytes/tuple/dict の形は全入口
  受理・保存時未捕捉例外、`array('H'/'b'/'i'/'d')`
  の形は全入口受理し要素が黙って再解釈された
  （`array('i',[1,2])` が保存・再読込で `[0,1,0,2]`、
  `array('H',[40000])` が `[-25536]`、
  `array('b',[1,2])` が `[258]`、
  `array('d',[1.5])` が `[16376,0,0,0]`）。
- prep/fpgm/cvt 実体が `DefaultTable` 生保持・
  compile 構築形・汎用サブクラスの形は入口により
  未捕捉例外か受理に分かれ、汎用サブクラス・compile
  構築形で `program`/`values` と `data`/compile
  戻り値が別内容（prep program=`b'\x00'`・
  data=`b'\x01'` 等）でも全入口受理して保存は後者に
  なる乖離があった。cvt へ prep クラス実体
  （`values` 付き）を置く形も全入口受理・保存時
  未捕捉例外だった。
- 既存受理として維持した形: 対応クラス＋正常
  `program`/`values`（保存・再読込で同内容）、
  prep/fpgm 相互配置、対応クラス/`Program`/array の
  サブクラス、空 `Program`、assembly list/tuple/空、
  `array('b')` bytecode、bytecode 正常時の冗長
  assembly・対応クラス実体の冗長 data、
  `getBytecode` 構築形（バイト列を返す形）、stub 形、
  lazy 未実体化、対象限定入口の対象外テーブル不正。
- システムフォント1,849ファイル（TTC 4件は読込
  対象外、残り1,845件）の prep/fpgm/cvt を実体化した
  ところ、prep 1,693件・fpgm 1,693件は全て対応
  クラス＋`Program`（bytecode `array('B')`、assembly
  なし）、cvt 1,695件は全て `table__c_v_t`＋
  `array('h')` で、欠落は prep/fpgm 各152件・
  cvt 150件だった。

## 是正内容

- `modify/modify_proto.py` の `_check_table_entities`
  を拡張し、prep/fpgm/cvt 専用の
  `_check_program_table`・`_check_cvt_table` を追加
  した。判定は既に全入口に配線済みであり、実体化・
  走査で未捕捉例外になる前に行われる。実体 None・
  テーブルでない実体の既存文面・優先順（必須実体
  None が先）は不変である。モードによらず止める。
- 正常入力バイトは不変である（合成正常入力の
  `modify_source` 出力ハッシュ
  `673015a6643118e7…`、DejaVuSans Modify Align の
  出力ハッシュ `a44655de8212…` は compiler83〜109
  と一致）。システムフォント1,849ファイル（TTC 4件は
  読込対象外、残り1,845件）を全テーブル実体化して
  本判定と `plan_bases` に通し、compiler109 の
  実測と全件一致した（本判定受理1,845件、
  `plan_bases` 受理1,844件＋TH070 1件
  （NotoColorEmoji）。誤拒否の追加なし・未捕捉例外の
  追加なし）。
- 旧期待追随はない。既存テストに本判定で落ちる
  受理期待は無かった（関連回帰全て PASS）。

## テスト

- 新規 `modify/test_compiler110_residual_a.py`
  162/162 PASS（分母は本スイート162件のみ）。
  正常形（prep/fpgm/cvt 付き）全入口5件、
  prep/fpgm program 欠落・None・str 全入口30件、
  program 型変種6件、Program 内部形不正10件、
  cvt values 欠落・list・array i 全入口15件、
  values 型変種11件、実体クラス不正（生保持・
  汎用サブクラス乖離）全入口20件＋compile 構築形等
  5件、reader 残存形6件＋復活なし6件、lazy 形2件、
  モード別6件、優先順・既存文面5件、部分変更なし
  2件、正当な形・既存受理（保存再読込・相互配置・
  サブクラス・Program 形・values 形・冗長欄・stub・
  lazy・対象限定入口・open_input）25件、実フォント
  5件＋NotoColorEmoji の TH070 維持、出力バイト
  不変2件を含む。
- 関連回帰は下記のとおり実行し全て PASS（分母は
  各スイート単独、合算しない。76スイート全 exit 0、
  UNINTEGRATED の FAIL 表示は維持）:
  `modify/test_compiler89_residual_a.py` 73/73、
  90残A 93/93、91残A 81/81、92残A 68/68、93残A
  77/77、94残A 109/109、95残A 71/71、96残A
  110/110、97残A 123/123、98残A 153/153、99残A
  206/206、100残A 286/286、101残A 90/90、102残A
  113/113、103残A 111/111、104残A 92/92、105残A
  90/90、106残A 62/62、107残A 209/209、108残A
  111/111、109残A 174/174、110残A 162/162
  （本スイート）、k05_modify_api 110/110、
  test_modify・integration・integration2・
  integration4・integration5・compiler25_dsig・
  compiler9_save_perf・round8_fullpath_modify_entry
  は exit 0（UNINTEGRATED 表示維持）、
  integration3 31/31、k06_modify 56/56、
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
  64/64、88_k05a 96/96、88_k05b 44/44。

## 仕様・文書（統合担当への明記）

- 仕様変更履歴110に、実 TTFont の実体化済み
  prep/fpgm/cvt について実体クラス（prep/fpgm は
  対応プログラムテーブルクラス、cvt は対応クラス。
  サブクラス・prep/fpgm 相互配置を含む）と
  `program`/`values` の形（program 欠落・命令列で
  ない形、Program.bytecode が1バイト要素 array で
  ない形、Program.assembly が文字列の列でない形、
  values 欠落・`array('h')` でない形。生保持・
  compile 構築形・汎用サブクラスの乖離形を含む）が
  既存コード `TH070`（新規診断なし）で全入口・
  モードによらず止まることを明記すること。従来は
  入口により未捕捉例外と受理に分かれ、cvt の
  array 型違いは黙って再解釈され、program/values と
  保存内容の乖離も受理されていたこと、対応クラス
  実体の冗長 data・冗長 assembly・空 Program・
  assembly 列形・`array('b')` bytecode・
  getBytecode 構築形・stub 形・lazy 未実体化・
  対象限定入口・実体 None 等の既存文面と優先順の
  既存受理、assembly の内容・getBytecode/compile
  戻り値の形が残FAILであること、正常入力バイト
  不変、旧期待追随なしも併記すること。

## 変更ファイル

- `modify/modify_proto.py`（`_check_table_entities`
  の拡張、`_check_program_table`・`_check_cvt_table`
  追加）
- `modify/test_compiler110_residual_a.py`（新規）
- `reports/compiler110-residual-a.md`（本報告）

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
  定まる保持形、`program.assembly` の内容
  （未知ニーモニック等）、`getBytecode`/`compile`
  を持つ構築形の戻り値の形、prep/fpgm/cvt 以外で
  内容欄が欠けた `DefaultTable` サブクラス実体の
  内容）、導出グリフ順長と `maxp.numGlyphs` の
  不一致自体（全入口側は既に TH070。対象限定
  入口では分母をグリフ順長とした）、後方ジャンプ
  越し保持状態、上界証明不能な動的添字/点番号、
  非単点 FDEF ID、CVT 規範の本文明記、注釈なし
  素通り（意図的維持）、UNINTEGRATED 3件。
- GA・凍結・完了宣言なし。rc64凍結版は不変。
