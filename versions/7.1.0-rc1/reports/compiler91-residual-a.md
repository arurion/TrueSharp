# コンパイラ第八十九弾（compiler91）系統A 報告（2026-12-23）

残FAIL「WOFF 等 flavor 形の内容不整合」のうち、直接
TTFont の容器宣言（`flavor`・`flavorData`・`sfntVersion`）
不整合を是正した。ファイル経路（`open_input`）は従来から
WOFF/WOFF2・TTC・CFF（OTTO）・未知 sfnt を `TH070` と
していたが、直接 TTFont では容器宣言を検証しておらず、
構築形・読込後に宣言だけ書き換えた形が全入口を素通りして
非対応容器の出力・壊れた出力・未捕捉例外・黙った正規化に
至っていた。本弾は `_check_container_declaration` を
新設し、`open_input`・`plan_bases`・`make_plan`・
`apply_modify`（`modify_file` は `open_input` 経由）・
`generate_payload`・`program_from_source` の全入口冒頭で
既存コード `TH070`（新規診断なし）で部分変更前に止める。
正常入力バイトは不変、誤拒否は追加していない。
GA・凍結・完了宣言ではない。UNINTEGRATED 3件ほか既知
残FAILは未解消（FAIL表示を維持）。仕様変更履歴91・
統合回帰・ZIP・pushは統合担当が直列実施する。仕様・
STATUS・統合報告・kit系には触れていない。serif系TH067
緩和はユーザー裁定が必要なため触れていない。受け入れ
31件は分母分離のため統合報告側で単独実行する。

## 実測（是正前）

- 3グリフ合成フォントを全テーブル実体化した構築形
  （reader 無し）と読込後に宣言だけ書き換えた形
  （reader 残存）で、`flavor='woff'`／`'woff2'` は
  `plan_bases`・`make_plan`・`apply_modify`・
  `generate_payload`・`program_from_source` の全入口を
  受理し、保存すると非対応容器 WOFF/WOFF2
  （先頭 `wOFF`／`wOF2`）の出力が黙って生成された。
- `flavor='xyz'`・`1`・`True` は全入口を受理し保存時に
  未捕捉 `AssertionError` となり、`flavor=''`・`False` は
  黙って通常容器へ正規化された。`flavor=None` でも
  `flavorData` が残る形（WOFF 読込後に `flavor` だけ
  消した形を含む）はメタデータ等が保存時に黙って落ちた。
- `sfntVersion='OTTO'` は glyf テーブルを持つまま CFF
  容器として出力され再入力で `TH070` になる壊れた出力と
  なり、`'ttcf'`・`'XXXX'`・`None`・属性欠落は全入口を
  受理し保存時に未捕捉例外となった。
- 実 WOFF/WOFF2 ファイルを読んで実体化した形は従来も
  loca 生判定の `TH070` で止まっていたが、診断が容器で
  なく loca の不整合を指していた。是正後は容器の診断
  （`WOFF/WOFF2 は非対応`、ファイル経路と同文面）で
  止まる。
- 対照として、通常容器（`flavor`・`flavorData` とも
  `None`、`sfntVersion` が対応値
  `\x00\x01\x00\x00`・`true`・`typ1`）は従来どおり
  全入口で受理される。輪郭抽出・CapHeight 参照
  （`extract_outline`・`cap_height_ref`）の WOFF 読込形
  受理は既存境界として維持する。

## 是正内容

- `modify/modify_proto.py` に
  `_check_container_declaration` を新設した。
  `flavor='woff'`／`'woff2'` は `WOFF/WOFF2 は非対応`、
  `sfntVersion='ttcf'` は `TTC (フォントコレクション)
  は非対応`、`'OTTO'` は `CFF 輪郭 (OTTO) は非対応`
  （いずれも `open_input` と同文面）、それ以外の
  `flavor` 非 `None`・`flavorData` 残存・
  `sfntVersion` 対応値以外・3属性の欠落は容器宣言が
  読めない形として、いずれも既存 `TH070` とする。
  容器への変換・メタデータの破棄・`sfntVersion` の
  書き換えで継続はしない。
- 判定は `open_input`・`plan_bases`・`make_plan`・
  `apply_modify`・`generate_payload`・
  `program_from_source` の全入口冒頭で行い、
  `make_plan` 後に書き換えられた形や `make_plan` を
  経ない直接 `apply_modify` でも部分変更前に止める。
  `extract_outline`・`cap_height_ref` では呼ばず、WOFF
  読込形の既存受理を維持する。`flavor` と
  `flavorData` の両方を消した WOFF 由来形や
  `sfntVersion` を対応値へ書き換えた形は通常容器の
  構築形と区別できないため残FAILとする。
- 正常入力バイトは不変である（合成正常入力の
  `modify_source` 出力ハッシュ `673015a6643118e7…`、
  DejaVuSans Modify Align の出力ハッシュ
  `a44655de8212…` は compiler83〜90 と一致）。
  システムフォント1,849ファイル（glyf 持ち1,844件・
  glyf 無し1件・TTC 4件は読込対象外）を lazy で本判定に
  通し、glyf フォント1,844件は全件 `flavor`・
  `flavorData` とも `None`・`sfntVersion` 対応値で
  誤拒否0件だった。
- 旧期待追随は無い（既存テストの WOFF 形は
  `extract_outline`・`cap_height_ref`・生 post 判定単体・
  保存ヘルパ単体の既存境界であり、本判定の対象外）。

## テスト

- 新規 `modify/test_compiler91_residual_a.py` 81/81 PASS
  （分母は本スイート81件のみ）。容器宣言不整合15形×
  直接3入口 `TH070`、apply_modify 拒否時のテーブル集合・
  グリフ順・flavor 不変、reader 残存書き換え形、
  実 WOFF 読込・実体化形×直接3入口と WOFF2 読込形、
  generate/program 同一境界4形×2入口、正常3形×直接
  3入口、stub 通常容器、WOFF extract/cap 既存受理、
  WOFF ファイル modify_file `TH070`・出力なし、実フォント
  5件（DejaVuSans・DejaVuSansMono・NotoSans-BoldItalic・
  LiberationSerif・Sazanami）の本判定・plan_bases 受理、
  出力バイト不変2件を含む。
- 関連回帰12スイートを実行し全て exit 0:
  `modify/test_compiler72_k05.py` 66/66、76a 102/102、
  87a 87/87、88a 96/96、89残A 73/73、90残A 93/93、
  compiler9_save_perf 34/34、k05_modify_api 110/110、
  test_modify 74/74、integration 23/23、
  integration3 31/31、compiler25_dsig 37/37
  （分母は各スイート単独、合算しない）。

## 仕様・文書（統合担当への明記）

- 仕様変更履歴91に、直接 TTFont の容器宣言不整合
  （`flavor='woff'`／`'woff2'`、`flavor` の他値・
  空文字列・非文字列、`flavor=None` での `flavorData`
  残存、`sfntVersion='OTTO'`／`'ttcf'`／対応値以外・
  欠落）が全入口で既存コード `TH070`（新規診断なし、
  WOFF/WOFF2・TTC・OTTO はファイル経路と同文面）に
  なることを明記すること。通常容器
  （`sfntVersion` の `true`・`typ1` 含む）の既存受理、
  `extract_outline`・`cap_height_ref` の WOFF 既存受理、
  宣言を消し切った形の残FAIL、正常入力バイト不変も
  併記すること。
- 旧期待追随が無いことも併記すること。

## 変更ファイル

- `modify/modify_proto.py`
- `modify/generate.py`・`modify/source.py`
  （入口への判定追加と残FAIL境界コメントの追随）
- `modify/test_compiler91_residual_a.py`（新規）
- `reports/compiler91-residual-a.md`（本報告）

## 残FAIL

- `flavor` と `flavorData` の両方を消した WOFF 由来形・
  `sfntVersion` を対応値へ書き換えた形（通常容器の
  構築形と区別できない形）、生 `post` の欄・内容そのものが
  落ちた構築形、形式3.0 への変更形と形式3.0 の内部名
  不整合、余分な glyf 辞書項目、予約フラグビット・
  scale 0・特異な 2x2・OVERLAP 両立て等の意味が定まる
  保持形、パディング配分の範囲内で境界をずらした形、
  区間が偶然有効な別グリフとして読める形、必須テーブル
  内容の構造不正全般の残り、後方ジャンプ越し保持状態、
  上界証明不能な動的添字/点番号、非単点 FDEF ID、
  CVT 規範の本文明記、注釈なし素通り（意図的維持）、
  UNINTEGRATED 3件。
- GA・凍結・完了宣言なし。rc64凍結版は不変。
