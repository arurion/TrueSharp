# コンパイラ compiler100 系統A 報告（2026-12-23）

残FAIL「hhea 他欄の実体化形不正」を、対称な `vhea` を
含めて是正した。`hhea` 版数は 1.0（`0x00010000`）のみ、
`vhea` 版数は 1.0 と 1.1（`0x00011000`、システム
フォントの `vhea` 3件中2件が 1.1）、`metricDataFormat`
は現行形式を表す 0 のみである。実体化済み形の各欄の
型・欄幅・欠落と、生形式の長さ・版数・
`metricDataFormat` 不正は全入口を素通りし、保存時に
未捕捉例外・黙った正規化・壊れた出力となっていた。
`_check_hhea_table` を新設し、全入口
（`open_input`・`plan_bases`・`make_plan`・
`apply_modify`、`modify_file` は `open_input` 経由、
`generate_payload`・`program_from_source`）で OS/2
判定の後に既存コード `TH070`（新規診断なし）で
部分変更前に止める。正常入力バイトは不変、誤拒否は
追加していない。GA・凍結・完了宣言ではない。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示を
維持）。仕様変更履歴100・統合回帰・ZIP・pushは統合
担当が直列実施する。仕様・STATUS・統合報告・kit系・
ga-leanには触れていない。serif系TH067緩和はユーザー
裁定が必要なため触れていない。受け入れ31件は分母
分離のため統合報告側で単独実行する。

## 候補比較と選定理由

- `hhea` は固定長36Bで欄構成が自己完結して判定でき、
  実体化形は保存時に未捕捉例外・黙った正規化
  （bool→1、tableVersion の int 1・float 1.0・bool→
  1.0、集計欄の実態修復への紛れ込み）になる形が
  実測で確認できたため、閉じられる範囲として選んだ。
  `vhea` は同じ36B構成・同じ保存経路（`_repair_
  metrics_count` も対で扱う）であり、`hhea` だけを
  閉じると同形の残FAILが残るため対称に含めた。
  `vhea` 版数 1.1 は実フォント形のため受理する。
- `tableVersion`・`metricDataFormat` は欄構成・
  メトリクス形式を決める欄であり、固定値でない生形式
  も現行形式として他欄（宣言位置・集計欄）を解釈する
  前提が成り立たないため、生・実体化の両形式で同じ
  境界とした（head/maxp 版数・glyphDataFormat の
  compiler70・71 と同形）。実体化状態で結果が変わる
  形を残さないためである。
- 予約欄の非ゼロ値、caret 傾き（0/0 含む）、
  ascent/descent/lineGap の符号等の設計値は、バイト
  保持で内容が定まる保持形のため既存受理を維持した
  （予約ビット受理の OS/2・head と同形）。
- `numberOfHMetrics`/`numberOfVMetrics` の uint16
  範囲内の宣言不正（0・グリフ数超過）は compiler62
  の生長からの修復受理を維持し、型不正・欠落・
  uint16 範囲外だけを止めた。bool は hmtx 生形式では
  宣言1として解釈が変わり、float・文字列・欠落は
  保存時に未捕捉例外、実体化済み hmtx では再計算で
  黙って上書きされるためである。
- `hhea`/`vhea` 自体の欠落は本判定では止めない
  （必須テーブル・対の検査は既存入口の担当であり、
  `plan_bases`・`program_from_source` の既存受理を
  変えない）。

## 実測（是正前）

- 3グリフ合成フォントを全テーブル実体化した構築形では、
  `hhea` の tableVersion 0・2.0版（不正版のまま出力）・
  int 1・float 1.0・bool（1.0 へ化けた）・文字列・
  欠落、ascent/descent/lineGap・集計4欄・caret 3欄・
  予約4欄の int16/uint16 範囲外・bool（1 へ化けた）・
  float・文字列・欠落、metricDataFormat の 1・-1
  （そのまま出力）・40000・bool・float・欠落、
  numberOfHMetrics の 70000・-1・bool・float・文字列・
  欠落、テーブル None、DefaultTable の data 欠落・
  文字列・35B/37B/0B（壊れた長さのまま出力）が
  `plan_bases`・`make_plan`・`apply_modify`・
  `generate_payload`・`program_from_source` の全入口を
  受理し、保存時に未捕捉例外（struct.error・
  TypeError・KeyError・AttributeError）か黙った正規化
  となった。集計欄の一部（advanceWidthMax=-1/True/
  1000.0、minLeftSideBearing=40000 等）は compiler57
  の実態修復に紛れて値が書き換わり、metrics 明示時は
  再計算で上書きされていた。hhea 実体化・hmtx 生形式
  では numberOfHMetrics=True が宣言1として解釈され
  集計欄まで変わり、float・文字列・欠落は保存時に
  未捕捉例外となった。`vhea` も同形だった
  （版数1.1 の正常形は受理・保存可）。
- 生形式では、長さ35B/37B/0B は `open_input`・
  `apply_modify` のみ compiler63 で TH070 となり、
  `plan_bases`・`make_plan`・`generate_payload`・
  `program_from_source` では素通りした。版数0・2.0版・
  metricDataFormat 非ゼロは全入口でバイト保持のまま
  出力され再読込もできた。予約欄非ゼロ・caret 0/0・
  ascent 負値・numberOfHMetrics 0/99（修復）は内容が
  定まる形だった。

## 是正内容

- `modify/modify_proto.py` に `_check_hhea_table` を
  新設した。実体化済み形では、tableVersion が
  hhea は `0x00010000`、vhea は `0x00010000`・
  `0x00011000` の整数（bool 除く）であること、
  ascent/descent/lineGap・集計欄（advanceWidthMax/
  advanceHeightMax は uint16、他は int16）・caret
  3欄・予約4欄（hhea は reserved0〜3、vhea は
  reserved1〜4）が存在し欄幅に収まる整数（bool 除く）
  であること、metricDataFormat が整数 0 であること、
  numberOfHMetrics/numberOfVMetrics が存在し uint16
  に収まる整数（bool 除く）であることを要求する。
  欠けた欄は一意に定まらず、落とせばメトリクス
  見出し実体が消えるため既存 `TH070` とする。
- 未実体化の lazy 入力は hhea/vhea を実体化せず生
  バイト列だけを見る。生判定は長さ36B・版数・
  metricDataFormat（offset 32）だけであり、他の生欄は
  欄幅内として読める形のみのため判定しない。
  DefaultTable の生バイト列保持形も同じ生判定に通す
  （hhea/vhea クラスへ data 属性を置いた形は生保持に
  ならないため実体化形として判定する。data の無い
  DefaultTable は保持実体が無いため止める）。
- 判定は全入口で OS/2 判定の後に行い、既存構造診断
  （metrics 余分項目等）が先に立つ優先順は変えない。
  `make_plan` 後に壊された形や `make_plan` を経ない
  直接 `apply_modify` でも部分変更前に止める。
  hhea/vhea 自体の欠落、予約欄の非ゼロ値、caret
  傾き・ascent/descent/lineGap の符号等の設計値、
  集計欄の実態を包含しない宣言（compiler57 の実態
  修復）、numberOfHMetrics/numberOfVMetrics の
  uint16 範囲内の宣言不正（compiler62 の修復）、
  vhea 版数 1.1、`extract_outline`・`cap_height_ref`
  の対象限定受理は維持する。
- 正常入力バイトは不変である（合成正常入力の
  `modify_source` 出力ハッシュ `673015a6643118e7…`、
  DejaVuSans Modify Align の出力ハッシュ
  `a44655de8212…` は compiler83〜99 と一致）。
  システムフォント1,849ファイル（TTC 4件は読込対象外、
  残り1,845件は全件 hhea 36B・tableVersion 1.0・
  metricDataFormat 0・予約欄全ゼロ、vhea は3件で
  36B・版数1.0 が1件/1.1 が2件・metricDataFormat 0）
  を lazy で本判定に通し、誤拒否0件だった（判定で
  hhea/vhea は実体化しない）。
- 旧期待追随は `modify/test_compiler63_k05.py` の1件
  のみで強化方向である。生 hhea 20B の直接 TTFont は
  従来 `make_plan` を受理し `apply_modify` で TH070
  だったが、本弾で `make_plan` でも TH070 となった
  ため、同テストを make_plan 拒否の確認追加と正常形
  plan による apply_modify 境界確認へ追随させた
  （理由は同テスト内に明記。期待緩和ではない）。
  他の既存テストに hhea/vhea 構造不正の受理期待は
  無かった。

## テスト

- 新規 `modify/test_compiler100_residual_a.py` 286/286
  PASS（分母は本スイート286件のみ）。実体化済み
  hhea 不正52形×直接3入口 TH070、vhea 不正14形×
  直接3入口 TH070、apply_modify 拒否時のテーブル
  集合・グリフ順・欄不変、reader 残存形、generate/
  program 同一境界4形×2入口、生不正10形の
  open_input、modify_file 出力なし、生不正3形×
  直接・生成4入口、正常13形×直接3入口（予約欄
  非ゼロ・caret・符号・境界値・宣言修復・vhea
  1.0/1.1 含む）、生正常6形の open_input 受理、
  modify_file バイト保持、lazy 未実体化、stub 5件、
  extract/cap 既存受理、metrics 診断優先、実フォント
  5件（DejaVuSans・LiberationSerif・DejaVuSansMono・
  NotoMono・Sazanami）の本判定・plan_bases 受理、
  出力バイト不変2件を含む。
- 関連回帰は下記のとおり実行し全て PASS（分母は各
  スイート単独、合算しない）:
  `modify/test_compiler89_residual_a.py` 73/73、
  90残A 93/93、91残A 81/81、92残A 68/68、93残A
  77/77、94残A 109/109、95残A 71/71、96残A 110/110、
  97残A 123/123、98残A 153/153、99残A 206/206、
  100残A 286/286（本スイート）、k05_modify_api
  110/110、test_modify 74/74、integration 23/23、
  integration3 31/31、integration4 38/38、
  round8_fullpath 27/27、compiler25_dsig 37/37、
  compiler9_save_perf 34/34、compiler49_k05 26/26、
  compiler57_k05 30/30、compiler62_k05 31/31、
  compiler63_k05 30/30（旧期待追随後）、
  compiler64_k05 31/31、compiler65_k05 25/25、
  compiler67_k05 40/40、compiler68_k05 75/75、
  compiler66_k05 41/41、compiler69_k05 56/56、
  compiler70_k05 68/68、compiler71_k05 69/69、
  compiler72_k05 66/66、compiler73_k05a 148/148、
  compiler74_k05a 150/150、compiler75_k05a 94/94、
  compiler76_k05a 102/102、compiler77_k05a 95/95、
  compiler78_k05a 79/79（39スイート全 exit 0）。

## 仕様・文書（統合担当への明記）

- 仕様変更履歴100に、`hhea`/`vhea` テーブルの構造
  不正（実体化済み tableVersion の欠落・hhea の
  1.0 以外/vhea の 1.0・1.1 以外・int 1・float・
  bool・文字列、各欄の欄幅範囲外・bool/float/文字列・
  欠落、metricDataFormat の非ゼロ・型不正・欠落、
  numberOfHMetrics/numberOfVMetrics の型不正・欠落・
  uint16 範囲外、テーブル None・DefaultTable の
  data 欠落/型不正/36Bでない保持形、生形式の長さ
  36Bでない形・版数不正・metricDataFormat 非ゼロ）が
  全入口（open_input・plan_bases・make_plan・
  apply_modify、generate_payload・
  program_from_source）で既存コード `TH070`（新規
  診断なし）になることを明記すること。hhea/vhea
  自体の欠落、予約欄の非ゼロ値、caret 傾き・
  ascent/descent/lineGap の符号等の設計値、集計欄の
  実態を包含しない宣言、numberOfHMetrics/
  numberOfVMetrics の uint16 範囲内の宣言不正、
  vhea 版数 1.1、lazy 未実体化・extract_outline・
  cap_height_ref の既存受理、既存構造診断の優先、
  正常入力バイト不変も併記すること。
- 旧期待追随が compiler63 の1件のみで強化方向
  （生 hhea 長不正が make_plan でも TH070）である
  ことも併記すること。

## 変更ファイル

- `modify/modify_proto.py`
- `modify/generate.py`・`modify/source.py`
  （入口への判定追加のみ。判定は `modify_proto`
  側で共通）
- `modify/test_compiler100_residual_a.py`（新規）
- `modify/test_compiler63_k05.py`（旧期待追随・
  強化方向のみ）
- `reports/compiler100-residual-a.md`（本報告）

## 残FAIL

- 必須テーブル内容の構造不正全般の残り（未知版
  `OS/2` の生バイト保持、実体化前に落ちた末尾
  バイト、実体化前に落ちた format 1 langTag のように
  実体化形と区別できない形、再導出名と一致する
  内部名の形式3.0への変更形（正規の形式3.0と
  区別できず名前も保持される既存受理）、宣言を
  消し切った WOFF 由来形・`sfntVersion` を対応値へ
  書き換えた形、生 `post` の欄・内容そのものが
  落ちた構築形、予約フラグビット・scale 0・特異な
  2x2・OVERLAP 両立て等の意味が定まる保持形、
  パディング配分の範囲内で境界をずらした形、区間が
  偶然有効な別グリフとして読める形、hhea/vhea
  自体の欠落・メトリクステーブル対の片方欠落を
  `plan_bases`・`program_from_source` 等の既存入口で
  受理する形、予約欄非ゼロ・caret 0/0 等の意味が
  定まる保持形）、後方ジャンプ越し保持状態、上界
  証明不能な動的添字/点番号、非単点 FDEF ID、CVT
  規範の本文明記、注釈なし素通り（意図的維持）、
  UNINTEGRATED 3件。
- GA・凍結・完了宣言なし。rc64凍結版は不変。
