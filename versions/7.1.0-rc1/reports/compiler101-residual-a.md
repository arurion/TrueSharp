# コンパイラ compiler101 系統A 報告（2026-12-23）

残FAIL「hhea/vhea 自体の欠落・メトリクステーブル対の
片方欠落を一部の既存入口で受理する形」を是正した。
hhea/hmtx 両方あり・vhea/vmtx 両方ありまたは両方なし
だけが正常形であり、hhea 欠落・hmtx 欠落・hhea/hmtx
両方欠落・vhea のみ・vmtx のみは全入口
（`open_input`・`plan_bases`・`make_plan`・
`apply_modify`、`modify_file` は `open_input` 経由、
`generate_payload`・`program_from_source`）で既存
コード `TH070`（新規診断なし）で部分変更前に止める。
正常入力バイトは不変、誤拒否は追加していない。
GA・凍結・完了宣言ではない。UNINTEGRATED 3件ほか
既知残FAILは未解消（FAIL表示を維持）。仕様変更履歴
101・統合回帰・ZIP・pushは統合担当が直列実施する。
仕様・STATUS・統合報告・kit系・ga-leanには触れて
いない。serif系TH067緩和はユーザー裁定が必要なため
触れていない。受け入れ31件は分母分離のため統合
報告側で単独実行する。

## 候補比較と選定理由

- 前弾 compiler100 の残FAIL筆頭であり、実測で安全側
  でない既存受理（入口単体の受理と、保存時の必須
  テーブル・対を欠いた壊れた出力）が確認できたため
  そのまま選んだ。仕様（modify-profile 5.7.1節）は
  Modify 入力に必須テーブル `head`・`maxp`・`hhea`・
  `hmtx`・`cmap`・`post` を要求しており、欠落受理の
  明示はない。欠けた側の内容（宣言値・metrics）は
  残った側・他のテーブルから一意に定まらず修復
  できないため、compiler64/65 と同じ文面・同じ
  `TH070` で止めるのが境界として一貫する。
- 両方とも無い `vhea`/`vmtx` は垂直メトリクスなしの
  正常形であり既存受理を維持した（システムフォント
  1,845件中1,842件）。`extract_outline`・
  `cap_height_ref` の対象限定受理も維持した。
- 判定本体は compiler64/65 が `_repair_metrics_count`
  冒頭に持っていた対検査を `_check_metrics_table_pairs`
  へ共通化したもので、文面・コードは同一である。
  `_check_hhea_table` 自体へは入れず直後に置いたため、
  欄判定の stub 境界（compiler100）と既存構造診断の
  優先順は変えていない。

## 実測（是正前）

- 3グリフ合成フォントの構築形・reader 残存形・lazy
  形で、hhea 欠落・hmtx 欠落・hhea/hmtx 両方欠落は
  `plan_bases`・`program_from_source` を受理した
  （`make_plan`・`apply_modify`・`generate_payload` は
  必須テーブル検査、`open_input`・`modify_file` は
  必須テーブル検査で TH070）。vhea のみ・vmtx のみは
  `plan_bases`・`make_plan`・`generate_payload`・
  `program_from_source` を受理した（`apply_modify`・
  `open_input`・`modify_file` は compiler64 の対検査で
  TH070）。hhea 欠落＋vhea/vmtx 両方、hmtx 欠落＋
  vhea のみの組み合わせも同形だった。hhea/vhea が
  None の形は compiler100 で全入口 TH070 済みだった。
- 受理形を保存すると、必須テーブル hhea/hmtx を欠いた
  出力、宣言の指す vmtx の無い出力、宣言元の無い
  vmtx を持つ出力が黙って生成された（黙った正規化・
  壊れた出力。未捕捉例外は無かった）。metrics 指定
  ソースで hmtx 欠落の形は `program_from_source` が
  TH073（metrics 適用不能）で止めていた。
- 正常形（vhea/vmtx 両方なし・両方あり）は全入口
  受理・保存可だった。

## 是正内容

- `modify/modify_proto.py` に `_check_metrics_table_pairs`
  を新設した。hhea/hmtx 両方なしは「必須テーブル
  hhea/hmtx が両方ともなく構造として読めない」、対の
  片方欠落は「{present} テーブルはあるが対の
  {missing} テーブルがなく構造として読めない」で、
  いずれも既存 `TH070` である（compiler64/65 と同一
  文面）。`_repair_metrics_count` 冒頭の対検査は本関数
  呼び出しへ置換した（挙動不変）。
- 判定は全入口で `_check_hhea_table` の直後に行い、
  既存構造診断（metrics 余分項目・hhea/vhea 欄不正等）
  が先に立つ優先順は変えない。`open_input`・
  `make_plan`・`apply_modify` では必須テーブル検査が
  先に立つため hhea/hmtx 欠落の文面は従来どおりで
  あり、vhea/vmtx 片方欠落は従来の
  `_repair_metrics_count` 位置より前倒しになる
  （どちらも TH070）。`generate_payload` の hhea/hmtx
  欠落は従来 `make_plan` の必須テーブル文面だったのが
  対文面になる（TH070 同一）。metrics 指定ソースで
  hmtx 欠落が従来 TH073 だった形も必須テーブル欠落
  として TH070 が先に立つ（compiler65 の Payload
  metrics と同方向の強化）。
- 対の有無は実体化・生バイト列の可読性によらず証明
  でき、lazy テーブルは実体化しない。両方とも無い
  vhea/vmtx、両方ある形、numberOfHMetrics/
  numberOfVMetrics の uint16 範囲内の宣言不正
  （compiler62 の修復）、`extract_outline`・
  `cap_height_ref` の対象限定受理は維持する。
- 正常入力バイトは不変である（合成正常入力の
  `modify_source` 出力ハッシュ `673015a6643118e7…`、
  DejaVuSans Modify Align の出力ハッシュ
  `a44655de8212…` は compiler83〜100 と一致）。
  システムフォント1,849ファイル（TTC 4件は読込対象外、
  残り1,845件は全件 hhea/hmtx 両方あり、vhea/vmtx は
  両方あり3件・両方なし1,842件）を lazy で本判定に
  通し、誤拒否0件だった（判定で対テーブルは実体化
  しない）。
- 旧期待追随はない。既存テストに本判定で落ちる受理
  期待は無かった（関連回帰全て PASS）。

## テスト

- 新規 `modify/test_compiler101_residual_a.py` 90/90
  PASS（分母は本スイート90件のみ）。対欠落7形×直接
  5入口 TH070（入口別の文面確認含む）、apply_modify
  拒否時のテーブル集合・グリフ順不変、reader 残存形
  2形×2入口、lazy 形2形×3入口、ファイル入口5形の
  open_input、modify_file 出力なし、metrics 指定
  ソースの TH070 前倒し、metrics 診断・hhea 欄診断の
  優先、正常3形×直接5入口（v 両方なし・両方あり・
  宣言修復）、modify_file 保持、lazy 未実体化、stub
  5件、extract/cap 既存受理、実フォント5件
  （DejaVuSans・LiberationSerif・DejaVuSansMono・
  NotoMono・Sazanami）の本判定・plan_bases 受理、
  出力バイト不変2件を含む。
- 関連回帰は下記のとおり実行し全て PASS（分母は各
  スイート単独、合算しない）:
  `modify/test_compiler89_residual_a.py` 73/73、
  90残A 93/93、91残A 81/81、92残A 68/68、93残A
  77/77、94残A 109/109、95残A 71/71、96残A 110/110、
  97残A 123/123、98残A 153/153、99残A 206/206、
  100残A 286/286、101残A 90/90（本スイート）、
  k05_modify_api 110/110、test_modify 74/74、
  integration 23/23、integration3 31/31、
  integration4 38/38、round8_fullpath 27/27、
  compiler25_dsig 37/37、compiler9_save_perf 34/34、
  compiler49_k05 26/26、compiler57_k05 30/30、
  compiler62_k05 31/31、compiler63_k05 30/30、
  compiler64_k05 31/31、compiler65_k05 25/25、
  compiler66_k05 41/41、compiler67_k05 40/40、
  compiler68_k05 75/75、compiler69_k05 56/56、
  compiler70_k05 68/68、compiler71_k05 69/69、
  compiler72_k05 66/66、compiler73_k05a 148/148、
  compiler74_k05a 150/150、compiler75_k05a 94/94、
  compiler76_k05a 102/102、compiler77_k05a 95/95、
  compiler78_k05a 79/79（40スイート全 exit 0）。

## 仕様・文書（統合担当への明記）

- 仕様変更履歴101に、メトリクステーブル対の欠落
  （hhea 欠落・hmtx 欠落・hhea/hmtx 両方欠落・
  vhea のみ・vmtx のみ）が全入口（open_input・
  plan_bases・make_plan・apply_modify、
  generate_payload・program_from_source）で既存
  コード `TH070`（新規診断なし）になることを明記
  すること。従来は hhea/hmtx 欠落を plan_bases・
  program_from_source が、vhea/vmtx 片方欠落を
  plan_bases・make_plan・generate_payload・
  program_from_source が受理していたこと、metrics
  指定ソースで hmtx 欠落が TH073 から TH070 前倒しに
  なること、両方とも無い vhea/vmtx・両方ある形・
  宣言修復・lazy 未実体化・extract_outline・
  cap_height_ref の既存受理、既存構造診断の優先、
  正常入力バイト不変、旧期待追随なしも併記すること。

## 変更ファイル

- `modify/modify_proto.py`
- `modify/generate.py`・`modify/source.py`
  （入口への判定追加のみ。判定は `modify_proto`
  側で共通）
- `modify/test_compiler101_residual_a.py`（新規）
- `reports/compiler101-residual-a.md`（本報告）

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
  偶然有効な別グリフとして読める形、予約欄非ゼロ・
  caret 0/0 等の意味が定まる保持形）、後方ジャンプ
  越し保持状態、上界証明不能な動的添字/点番号、
  非単点 FDEF ID、CVT 規範の本文明記、注釈なし
  素通り（意図的維持）、UNINTEGRATED 3件。
- GA・凍結・完了宣言なし。rc64凍結版は不変。
