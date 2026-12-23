# コンパイラ第八十五弾（compiler87）系統A 報告（2026-12-23）

残FAIL「実体化済み `post` での `numGlyphs` 欄不整合」と
「グリフ順が証明できない実体化済み形の輪郭数」のうち、
ソース・生成経路で区別できる形を是正した。`post` を
先に実体化しても reader が残る形では生 `post` の宣言長・
先頭34Bが読めるため、実体化の有無で結果が変わる形として
既存コード `TH070`（新規診断なし）で止める。輪郭数は、
ソース・生成経路が必ず導出するグリフ順で全グリフを
判定し、輪郭数-2以下（var複合・未定義）と導出順の
グリフ欠落を同じく `TH070` とする。reader が無い構築形と
実体化後に `formatType` 自体を変えた形は正常形・形式変換の
編集と区別できないため無理に止めず、残FAILとして明記する。
正常入力バイトは不変、誤拒否は追加していない。GA・凍結・
完了宣言ではない。UNINTEGRATED 3件ほか既知残FAILは
未解消（FAIL表示を維持）。仕様変更履歴87・統合回帰・ZIP・
pushは統合担当が直列実施する。`modify/modify_proto.py`
（系統B）・仕様・STATUS・統合報告・ZIP・ga-lean配下には
触れていない。serif系TH067緩和はユーザー裁定が必要なため
触れていない。受け入れ31件は分母分離のため統合報告側で
単独実行する。

## 実測（是正前）

- `post` 形式2.0 の `numGlyphs` が大きい側（4・99）と
  形式4.0 の長さ違い（索引2件・4件）は、未実体化では
  既存 `TH070` だが、`post` を先に実体化すると
  `program_from_source`・`generate_payload`（空・幾何ops
  とも）・`extract_outline`・`cap_height_ref` が受理した。
  実体化で欄・余分索引の情報は落ちるが、reader が残る
  形では生宣言がまだ読める。形式2.0 の小さい側（2）は
  program/generate では既存 `post.mapping` 判定で
  `TH070` だったが、extract/cap は受理した。欄自体の
  切断（長さ32・33B）は実体化自体が未捕捉例外となり、
  extract/cap も未捕捉例外だった。
- 形式3.0 で font/glyf のグリフ順を消し
  `post.glyphOrder=None`（形式3.0 の正常な一時状態）と
  した順未証明形では、輪郭数-2の H で
  `program_from_source`（宣言あり・空ソースとも）が
  未捕捉 `NotImplementedError`、未展開 `data` 先頭-2では
  未捕捉 `AttributeError`/`IndexError`、-3の A・属性だけ
  -2の H では受理となった。`extract_outline`・
  `cap_height_ref` も対象グリフの-2で未捕捉例外だった。
  `generate_payload` は計画段の再判定で既に `TH070` に
  なっていた。導出順の H を辞書から消し余分項目で件数を
  合わせた形も extract/cap は未捕捉 `KeyError` だった。
- 対照として、reader が無い構築形の大きい側・形式4.0
  長さ違い、実体化後に `formatType` を3.0へ変えた形は
  正常形・形式変換の編集と区別できず、止めれば誤拒否に
  なる。余分な glyf 辞書項目の輪郭数-2、正常な順未証明形
  は既存受理である。

## 是正内容

- `modify/generate.py` に `_check_post_num_glyphs_raw` を
  追加し、`generate_payload`・`extract_outline`・
  `cap_height_ref` と、`modify/source.py` の
  `program_from_source`（`modify_source`・
  `modify_generated` はこの経由）で判定する。reader の
  生 `post` 先頭34Bと宣言長だけを読み（`post` は
  実体化せず、reader 位置は戻す）、形式2.0 の
  `numGlyphs` 欄（切断含む）と形式4.0 の長さが
  `maxp.numGlyphs` と一致しない形を、compiler75 と
  同一文面の既存コード `TH070` とする。WOFF 等の
  flavor 形は reader の生バイトが圧縮形のため判定せず、
  抽出・CapHeight の既存受理を維持する。
- 同じく `_check_derived_glyph_contours` を追加し、
  `generate_payload`・`program_from_source` で導出後の
  グリフ順の全グリフについて、未展開 `data` 先頭と
  `numberOfContours` 属性のどちらかが-2以下である形と、
  導出順のグリフが辞書に無い形を `TH070` とする
  （compiler84・75 と同形・同文面）。`extract_outline`・
  `cap_height_ref` は対象グリフだけを同じ判定で止め、
  非対象グリフの-2以下では従来どおり受理する。
  余分な辞書項目、空・輪郭数0・単純・複合（-1）は
  既存受理のままである。
- 正常入力バイトは不変である（合成正常入力の
  `modify_source` 出力ハッシュ `673015a6643118e7…`、
  DejaVuSans Modify Align の出力ハッシュ
  `a44655de8212…` は compiler83〜86 と一致）。
  システムの glyf フォント1,844件を `post` 実体化済み・
  reader残存形で本判定に通し、誤拒否0件だった
  （glyf/post を欠く1件は対象外）。
- 旧期待追随は無い（既存テストの期待変更なし。
  compiler84 の候補境界は直接 Payload 経路
  `make_plan` の受理であり、本弾の範囲外として不変）。

## テスト

- 新規 `modify/test_compiler87_k05a.py` 87/87 PASS
  （分母は本スイート87件のみ）。実体化済み post
  4形×5入口 `TH070`、小さい側・欄切断の extract/cap、
  生判定の不実体化・reader位置不変、構築形・
  formatType 変更の残FAIL境界受理、正常な実体化済み
  post 2形×5入口受理、順未証明形の H 輪郭数-2
  5入口・空ソース・glyf 一時属性3形、A 輪郭数-3の
  全グリフ判定と extract/cap 対象限定受理、data/attr
  形、H 欠落+余分項目5入口、余分項目-2・正常な
  順未証明形の受理、ファイル入口 `modify_source`
  `TH070` と出力なし、WOFF 抽出・CapHeight 受理、
  実フォント5件（DejaVuSans・DejaVuSansMono・
  NotoSans-BoldItalic・LiberationSerif・Sazanami）の
  実体化済み post・輪郭数正常・CapHeight 受理、
  出力バイト不変2件を含む。
- 関連回帰は下記のとおり（分母は各スイート単独、
  合算しない）。

- 関連回帰21スイートを実行し全て全件PASS:
  `modify/test_compiler75_k05a.py` 94/94、76a 102/102、
  77a 95/95、78a 79/79、79a 51/51、80a 104/104、
  81a 64/64、82a 54/54、83a 54/54、84a 48/48、
  85a 61/61、86a 73/73、compiler2_replace 42/42、
  k05_modify_api 110/110、k05_modify_types 49/49、
  test_modify 74/74、integration 23/23、
  integration2 39/39、integration3 31/31、
  integration4 38/38、integration5 75/75（分母は各
  スイート単独、合算しない）。

## 仕様・文書（統合担当への明記）

- 仕様変更履歴87に、実体化済み `post` の `numGlyphs`
  欄不整合とグリフ順が証明できない実体化済み形の
  輪郭数の境界を明記すること。reader が残る形では
  生 `post` 形式2.0 の `numGlyphs` 欄（切断含む）と
  形式4.0 の長さが `maxp.numGlyphs` と一致しない形を、
  ソース・生成経路（`program_from_source`・
  `generate_payload`・`extract_outline`・
  `cap_height_ref`）で既存コード `TH070`（新規診断
  なし）とする。輪郭数-2以下と導出順のグリフ欠落は
  導出後のグリフ順で全グリフを判定して `TH070` とし、
  抽出・CapHeight は対象グリフだけを判定する。余分な
  glyf 辞書項目、空・輪郭数0・単純・複合（-1）、
  WOFF 抽出・CapHeight、正常入力バイト不変も併記する
  こと。
- reader が無い構築形の実体化済み `post` での
  `numGlyphs` 欄不整合（大きい側・形式4.0 長さ違い）と、
  実体化後に `formatType` 自体を変えた形は、正常形・
  形式変換の編集と区別できないため残FAILとして維持
  すること。直接 Payload 経路（`make_plan`・
  `apply_modify`・`plan_bases`）の実体化済み `post`
  欄不整合は modify_proto 系の範囲であり、本弾では
  閉じていないことも明記すること（順未証明形の輪郭数は
  計画段の再判定で既に `TH070` である）。

## 変更ファイル

- `modify/source.py`
- `modify/generate.py`
- `modify/test_compiler87_k05a.py`（新規）
- `reports/compiler87-residual-a.md`（本報告）

## 残FAIL

- reader が無い構築形の実体化済み `post` での
  `numGlyphs` 欄不整合（正常形と区別できない形）、
  実体化後に `formatType` 自体を変えた形、直接 Payload
  経路の実体化済み `post` 欄不整合（modify_proto 系）、
  パディング配分の範囲内で境界をずらした形、区間が
  偶然有効な別グリフとして読める形、必須テーブル内容の
  構造不正全般の残り、後方ジャンプ越し保持状態、上界
  証明不能な動的添字/点番号、非単点 FDEF ID、CVT 規範の
  本文明記、注釈なし素通り（意図的維持）、
  UNINTEGRATED 3件。
- GA・凍結・完了宣言なし。rc64凍結版は不変。
