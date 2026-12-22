# コンパイラ第八十一弾（compiler83）系統A 報告（2026-12-23）

残FAIL縮小。生 `glyf` が読めない構築形での `loca`
中間ずれ・末尾整合の安全側でない既存受理を是正した。
系統A担当は報告作成前にエラー終了したため、本報告は
統合担当が `modify/test_compiler83_k05a.py` 冒頭
docstring と実測（下記テスト・関連回帰）に基づいて
作成した。実装 `modify/modify_proto.py` の是正と
テストは作成済みだった。GA・凍結・完了宣言ではない。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示を
維持）。rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
と beta1 成果物ZIP SHA-256
`db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
の不変を統合時に照合した（どちらも上書きしていない）。
仕様変更履歴83・STATUS・生成器・ZIP・pushは統合担当が
直列実施する。serif系TH067緩和はユーザー裁定が必要な
ため触れていない。受け入れ31件は分母分離のため
統合報告側で単独実行する。

## 発見（是正前の実測、テスト冒頭docstringによる）

- compiler81・82 は生 `glyf` が読める形（ファイル・
  reader の残る直接 TTFont）の `loca` 両端・区間中間
  ずれを閉じたが、reader の無い構築形（直接 TTFont
  から reader を外した形、テーブルを新しい TTFont へ
  写した形、一から組んだ形）は残FAILだった。
- 実態3グリフ（`loca`=[0,40,66,92]）で中間ずれ
  [0,66,66,92]・[0,40,40,92]・中間値±4・末尾切断
  [0,40,66,66] は全入口を素通りし、保存時に `loca`
  が実態へ黙って正規化された（reader が残る形では
  `TH070` のため reader の有無で結果が変わっていた）。
- 候補のうち実体化済み `post` の `numGlyphs` 欄不整合
  は大きい側が実体化で情報自体が失われ正常形と区別
  できず、Unicode `cmap` を持たない形は `modify_file`
  の既存受理（保持）と `modify_source` の未捕捉例外が
  混在し編集範囲（`modify_proto` のみ）では入口別に
  閉じられないため、構築形 `loca` を選んだ。

## 是正内容

- 構築形でも実体化済み `glyf` グリフの compile 長
  （recalcBBoxes=False）が定まる範囲で、宣言区間が
  compile 長より短い形（グリフデータが区間へ収まら
  ない中間ずれ・末尾切断）を既存コード `TH070`
  （新規診断なし）で止める。判定は `_check_num_glyphs`
  内で全入口（`open_input`・`make_plan`・
  `apply_modify`・`plan_bases`・`generate_payload`・
  `program_from_source`）共通に行い、`make_plan` 後
  破壊・`make_plan` 迂回でも部分変更前に止める。
- 区間が compile 長より長い形はグリフ間ゼロ
  パディングとして正当であり既存受理のままである
  （展開済み実フォントでは元の4B整列等で区間が
  compile 長より長い形が通常。末尾過長・輪郭数0
  ヘッダ相当区間・padding 設定と異なるパディング
  配分も含む）。複合グリフ、余分な `glyf` 辞書項目、
  tuple・array形、lazy正常入力も維持する。
- `apply_modify` は構築形に限り適用後に `loca` を
  保存時の実態へ同期するため適用後の再計画・再適用も
  維持し、保存バイトは不変である。正常入力バイト
  不変。旧期待追随は無し（関連回帰で本変更に起因する
  旧テストの期待変更は不要だった）。

## テスト（統合担当の実測）

- 新規 `modify/test_compiler83_k05a.py` 54/54 PASS
  （分母は本スイート54件のみ）。構築形の中間ずれ
  隣接値寄せ2形・中間値±4・末尾切断、展開済み構築形
  の中間ずれ・末尾切断、写した TTFont、他入口
  （`plan_bases`・`generate_payload`・
  `program_from_source`）、`make_plan` 後破壊と迂回の
  `apply_modify` `TH070`（テーブル集合不変付き）、
  既存受理の維持（末尾過長・パディング相当区間・
  輪郭数0ヘッダ相当区間・padding 0/1/2/4・複合
  グリフ・FontBuilder直接・正常・展開済み正常・
  生データ内ゼロパディング・末尾空グリフ・
  tuple/array形・余分な辞書項目）、適用後の `loca`
  同期と再計画・再適用、lazy不実体化と正常受理、
  reader残存形の compiler82 境界維持、stub残FAIL
  境界4形、実フォント5件（DejaVuSans 6,253・
  DejaVuSansMono 3,377・NotoSans-BoldItalic 3,327・
  LiberationSerif 2,602・Sazanami 13,584グリフ）の
  正常・不実体化、LiberationSerif展開済み構築形の
  受理、分類不変ハッシュ2件を含む。
- 関連回帰18スイートを4並列実行し全て exit 0:
  `modify/test_compiler73_k05a.py` 148/148、
  74a 150/150、75a 94/94、76a 102/102、77a 95/95、
  78a 79/79、79a 51/51、80a 104/104、81a 64/64、
  82a 54/54、k05_modify_api 110/110、
  k05_modify_types 49/49、test_modify 74/74、
  integration 23/23、integration2 39/39、
  integration3 31/31、integration4 38/38、
  integration5 75/75（分母は各スイート単独、合算
  しない）。

## 仕様・文書

- 仕様変更履歴83に、構築形 `loca` 区間の `TH070`
  境界（宣言区間が実体化済み `glyf` グリフの
  compile 長より短い形）と、区間が長い形の既存受理、
  適用後の `loca` 同期、下記残FAILの境界を統合担当が
  明記した。

## 変更ファイル

- `modify/modify_proto.py`
- `modify/test_compiler83_k05a.py`（新規）
- `reports/compiler83-residual-a.md`（本報告）

## 残FAIL

- パディング配分の範囲内で境界をずらした形、グリフ順・
  compile 長が証明できない構築形（stub・順未導出・
  compile 不能グリフ）、輪郭数−2以下（var複合等）の
  消費長、区間が偶然有効な別グリフとして読める形、
  実体化済み `post` での `numGlyphs` 欄不整合、
  Unicode `cmap` を持たない形、必須テーブル内容の
  構造不正全般の残り、後方ジャンプ越し保持状態、
  上界証明不能な動的添字/点番号、非単点 FDEF ID、
  CVT 規範の本文明記、注釈なし素通り（意図的維持）、
  UNINTEGRATED 3件。
- GA・凍結・完了宣言なし。rc64凍結版は不変。
