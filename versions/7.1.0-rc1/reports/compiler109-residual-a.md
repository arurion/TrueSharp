# コンパイラ compiler109 系統A 報告（2026-12-24）

残FAIL「必須テーブル内容の構造不正全般の残り」のうち、
compiler103 が止めた実体 None の次に残っていた、None で
ないがテーブルとして読めない実体を是正した。実 TTFont の
実体化済みテーブルについて、タグキー（4文字の ASCII
文字列でない形）と実体の形（`DefaultTable` サブクラスでも
`compile` を持つ構築形でもない形、`DefaultTable` そのもの
で保持バイト列 `data` が欠落・バイト列でない形）を、既存
コード `TH070`（新規診断なし）で全入口
（`open_input`・`plan_bases`・`make_plan`・
`apply_modify`・`generate_payload`・
`program_from_source`）で部分変更前に止める。未知タグの
正当な保持形（`DefaultTable`＋バイト列 `data`）、
`DefaultTable` サブクラス、`compile` でバイト列になる
構築形、`GlyphOrder` 疑似テーブル項目、stub 形（辞書形と
TTFont でない tables 形）、lazy 未実体化、対象限定入口
（`extract_outline`・`cap_height_ref`・
`glyph_point_count`）の既存受理は維持する。実体 None の
既存文面・優先順は変えていない。正常入力バイトは不変、
誤拒否は追加していない。GA・凍結・完了宣言ではない。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示を
維持）。仕様変更履歴109・統合回帰・ZIP・pushは統合担当が
直列実施する。仕様・STATUS・統合報告・kit系・ga-leanには
触れていない。serif系TH067緩和はユーザー裁定が必要なため
触れていない。受け入れ31件は分母分離のため統合報告側で
単独実行する。

## 候補比較と選定理由

- 候補例の未知版 `OS/2` の生バイト保持は、将来版の
  欄構成を現行の意味論で閉じると保持出力を壊し得る、
  意味が定まる保持形であるため既存受理を維持し
  残FAILとして残した（compiler99・102〜108 の
  境界どおり）。
- テーブルとして読めない実体は、実在フォントでは
  起こり得ない形である（システムフォント1,845件の
  実体化済みテーブルは全て `DefaultTable` サブクラスで
  あることを実測した）。未知タグの正当な保持形は
  `DefaultTable`＋バイト列 `data` として区別でき、
  `compile` を持つ構築形は保存でバイト列になる既存
  受理として残せるため、誤拒否なしに閉じられる。
  `name` 実体の int/list 等が空テーブルとして素通り
  していた形も同じ境界で止まる。`prep`・`fpgm`・
  `cvt` の内容（`program`・`values` の形）は今回の
  対象にしておらず残FAILとして残す。

## 実測（是正前）

- 3グリフ合成フォント（`.notdef`・H・A）の構築形・
  reader 残存形・lazy 形で測った。GSUB・GPOS・GDEF・
  FFTM・STAT・BASE・hdmx・未知タグ等の実体が
  str/int/list/dict/object/bytes/bool の形と、name
  実体が int/list/dict/object/bytes/bool の形は全入口を
  受理し、保存時に未捕捉 AttributeError となった
  （name の str だけは `format` メソッドにより既に
  TH070、head・cmap 等の必須テーブル実体の同形も既に
  TH070 だった）。
- `prep`・`fpgm` の同形は `program_from_source` を
  受理し他入口で未捕捉 AttributeError、`cvt` の同形は
  `program_from_source`・`apply_modify` を受理し他入口で
  未捕捉 AttributeError/TypeError、`DSIG` の同形は
  `plan_bases`・`program_from_source` を受理し他入口で
  未捕捉 AttributeError となった。
- `DefaultTable` そのもので保持バイト列 `data` が欠落・
  None・str/int/list の形（任意タグ・GSUB・FFTM・STAT・
  hdmx）は全入口を受理し、保存時に未捕捉
  AttributeError/TypeError となった。タグキーが int・
  3文字・5文字・非ASCIIの形も全入口を受理し、保存時に
  未捕捉例外となった。
- 既存受理として維持した形: 未知タグの
  `DefaultTable`＋バイト列/bytearray `data`（保存・
  再読込で同内容）、`DefaultTable` サブクラス、
  `compile` でバイト列/bytearray を返す構築形（保存・
  再読込で同内容）、制御文字タグの保持形、
  `GlyphOrder` 疑似テーブル項目（None のみ既存 TH070）、
  stub 形、lazy 未実体化、対象限定入口の対象外テーブル
  実体不正。

## 是正内容

- `modify/modify_proto.py` の `_check_table_entities`
  を拡張した。実 TTFont の場合だけ、実体化済み項目の
  タグキーと実体の形を判定する（stub 形は実体 None の
  既存境界のみ）。判定は既に全入口に配線済みであり、
  実体化・DSIG 判定で置き換わる・未捕捉例外になる前に
  行われる。実体 None の既存文面・優先順（必須実体
  None が先、必須・個別判定済みテーブルの None は
  そちらの文面）は不変である。
- 正常入力バイトは不変である（合成正常入力の
  `modify_source` 出力ハッシュ
  `673015a6643118e7…`、DejaVuSans Modify Align の
  出力ハッシュ `a44655de8212…` は compiler83〜108
  と一致）。システムフォント1,849ファイル（TTC 4件は
  読込対象外、残り1,845件）を全テーブル実体化して
  本判定と `plan_bases` に通し、是正前後で全件の結果が
  一致した（本判定受理1,845件、`plan_bases` 受理
  1,844件＋TH070 1件。誤拒否の追加なし・未捕捉例外の
  追加なし）。
- 旧期待追随はない。既存テストに本判定で落ちる
  受理期待は無かった（関連回帰全て PASS）。

## テスト

- 新規 `modify/test_compiler109_residual_a.py`
  174/174 PASS（分母は本スイート174件のみ）。
  正常形全入口5件、代表13タグ（GSUB・GPOS・GDEF・
  FFTM・STAT・BASE・hdmx・XYZW・prep・fpgm・cvt・
  DSIG・name）の実体=str 全入口65件、GSUB・name の
  実体型変種16件、reader 残存形9件＋復活なし9件、
  lazy 形4件、`DefaultTable` data 欠落・型不正
  5形×全入口25件＋GSUB・FFTM 2件、タグキー不正6件、
  優先順・既存文面6件、部分変更なし2件、正当な
  保持形・既存受理（未知タグ保持・サブクラス・
  compile 構築形・GlyphOrder・stub・lazy・対象限定
  入口・open_input）19件、実フォント5件＋
  NotoColorEmoji の TH070 維持、出力バイト不変2件を
  含む。
- 関連回帰は下記のとおり実行し全て PASS（分母は
  各スイート単独、合算しない。75スイート全 exit 0、
  UNINTEGRATED の FAIL 表示は維持）:
  `modify/test_compiler89_residual_a.py` 73/73、
  90残A 93/93、91残A 81/81、92残A 68/68、93残A
  77/77、94残A 109/109、95残A 71/71、96残A
  110/110、97残A 123/123、98残A 153/153、99残A
  206/206、100残A 286/286、101残A 90/90、102残A
  113/113、103残A 111/111、104残A 92/92、105残A
  90/90、106残A 62/62、107残A 209/209、108残A
  111/111、109残A 174/174（本スイート）、
  k05_modify_api 110/110、test_modify 74/74、
  integration 23/23、integration2 39/39、
  integration3 31/31、integration4 38/38、
  integration5 75/75、k06_modify 56/56、
  round8_fullpath_modify_entry 27/27、
  compiler25_dsig 37/37、compiler9_save_perf
  34/34、compiler62_k05 31/31、63 30/30、64
  31/31、65 25/25、66 41/41、67 40/40、68 75/75、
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

- 仕様変更履歴109に、実 TTFont の実体化済みテーブル
  についてタグキー（4文字の ASCII 文字列でない形）と
  テーブルとして読めない実体（`DefaultTable`
  サブクラスでも `compile` を持つ構築形でもない形、
  `DefaultTable` そのもので保持バイト列 `data` が
  欠落・バイト列でない形。name 実体の int/list 等を
  含む）が既存コード `TH070`（新規診断なし）で全入口
  で止まることを明記すること。従来は全入口の黙った
  受理（保存時未捕捉例外）か入口により未捕捉例外と
  受理に分かれていたこと、未知タグの正当な保持形・
  サブクラス・compile 構築形・GlyphOrder 疑似項目・
  stub 形・lazy 未実体化・対象限定入口・実体 None の
  既存文面と優先順の既存受理、正常入力バイト不変、
  旧期待追随なしも併記すること。

## 変更ファイル

- `modify/modify_proto.py`（`_check_table_entities`
  の拡張）
- `modify/test_compiler109_residual_a.py`（新規）
- `reports/compiler109-residual-a.md`（本報告）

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
  定まる保持形、`prep`・`fpgm` の `program` と
  `cvt` の `values` の形、`compile` を持つ構築形の
  戻り値の形、内容欄が欠けた `DefaultTable`
  サブクラス実体の内容）、導出グリフ順長と
  `maxp.numGlyphs` の不一致自体（全入口側は既に
  TH070。対象限定入口では分母をグリフ順長とした）、
  後方ジャンプ越し保持状態、上界証明不能な動的
  添字/点番号、非単点 FDEF ID、CVT 規範の本文明記、
  注釈なし素通り（意図的維持）、UNINTEGRATED 3件。
- GA・凍結・完了宣言なし。rc64凍結版は不変。
