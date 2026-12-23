# コンパイラ第八十七弾（compiler89）系統A 報告（2026-12-23）

残FAIL「直接 Payload 経路の実体化済み `post` 欄・形式別
内容不整合」を是正した。compiler87・88 でソース・生成経路
（`program_from_source`・`generate_payload`・
`extract_outline`・`cap_height_ref`）は reader に残る生
`post` 判定で止まるようになったが、直接 Payload 経路
（`plan_bases`・`make_plan`・`apply_modify`）はその判定を
通らず受理していた。本弾は判定本体を modify_proto 側へ移し
全入口で同一境界にした。いずれも既存コード `TH070`
（新規診断なし、文面も既存と同一）。正常入力バイトは不変、
誤拒否は追加していない。GA・凍結・完了宣言ではない。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示を維持）。
仕様変更履歴89・統合回帰・ZIP・pushは統合担当が直列実施
する。仕様・STATUS・統合報告・生成器・ZIP・kit/fullpath系
（系統B）には触れていない。serif系TH067緩和はユーザー
裁定が必要なため触れていない。受け入れ31件は分母分離の
ため統合報告側で単独実行する。

## 実測（是正前）

- 3グリフ合成フォントで `post` 実体化済み・reader 残存形の
  形式2.0 `numGlyphs=4`、形式2.0 末尾余分1B・未使用
  追加名、形式1.0・3.0 長さ33B、形式4.0 長さ違い
  （4件分）は、未実体化では既存 `TH070` だが
  `plan_bases`・`make_plan`・`apply_modify`
  （make_plan 迂回、正常 Plan 流用）を全て受理し、保存まで
  通ってグリフ順3件のまま黙って正規化された。
- 対照として、小さい側の形式2.0 `numGlyphs=2`、追加名
  切断・空名・標準名重なりは実体化済み属性側の既存判定で
  `TH070`、正常な形式1.0/2.0/3.0/4.0・追加名AB・索引
  重複は既存受理、reader が無い構築形と実体化後に
  `formatType` を変えた形も既存受理だった。WOFF の直接
  入口は従来から loca 生判定等で `TH070` であり、本判定の
  対象ではない（抽出・CapHeight の受理は維持）。

## 是正内容

- `modify/generate.py` の `_check_post_num_glyphs_raw` の
  判定本体を `modify/modify_proto.py` の
  `_check_post_raw_reader` へ移し、generate 側は
  `GenerateError` へ寄せる委譲だけにした（判定・文面は
  compiler87・88 と同一）。判定は固定ヘッダ長32B未満、
  不正 `formatType`（1.0・2.0・3.0・4.0 以外）、形式1.0・
  3.0 の固定長32Bと形式1.0 の `maxp.numGlyphs` 258件上限、
  形式2.0 の `numGlyphs` 欄（切断・`maxp` との不一致）・
  名前索引列切断・追加名の厳密解析（切断・空・標準名
  重なり）・末尾余分バイト、形式4.0 の長さである。
- 呼び出し箇所は `open_input`・`plan_bases`・`make_plan`・
  `apply_modify` の `_check_post_content` 直後（部分変更前。
  `modify_file` は `open_input` 経由）で、ソース・生成経路の
  既存呼び出しと合わせて全入口が同一境界になった。
  `post` は実体化せず reader 位置も戻す。
- reader が無い構築形、実体化後に `formatType` 自体を
  変えた形（形式変換の編集と区別できない）、WOFF 等の
  flavor 形、生 `post` が読めない形は証明できないため
  判定しない（残FAIL、既存受理維持）。
- 正常入力バイトは不変である（合成正常入力の
  `modify_source` 出力ハッシュ `673015a6643118e7…`、
  DejaVuSans Modify Align の出力ハッシュ
  `a44655de8212…` は compiler83〜88 と一致）。
  システムの glyf フォント1,844件を `post` 実体化済み・
  reader 残存形で本判定に通し、誤拒否0件だった
  （glyf/post を欠く1件は対象外）。
- 旧期待追随は `modify/test_compiler84_k05a.py` の候補境界
  4件（形式2.0 `numGlyphs=4`・`99`・`4+追加名`、形式4.0
  索引2件の「受理（残FAIL境界）」）を `TH070` へ更新した
  のみで、計上強化方向であり期待緩和ではない
  （実体化済み属性が正常形と一致する点の確認は維持）。

## テスト

- 新規 `modify/test_compiler89_residual_a.py` 73/73 PASS
  （分母は本スイート73件のみ）。実体化済み欄・内容不整合
  8形×直接3入口 `TH070`、apply_modify 拒否時のテーブル
  集合・グリフ順不変、未実体化8形の make_plan `TH070`
  対照、generate/program 同一境界、生判定の不実体化・
  reader位置不変、構築形・`formatType` 変更・WOFF の
  残FAIL境界受理、正常6形×直接3入口、ファイル入口
  `modify_file` `TH070` と出力なし、実フォント5件
  （DejaVuSans・DejaVuSansMono・NotoSans-BoldItalic・
  LiberationSerif・Sazanami）の実体化済み post 生判定・
  plan_bases 受理、出力バイト不変2件を含む。
- 関連回帰29スイートを実行し全て全件PASS:
  `modify/test_compiler72_k05.py` 66/66、73a 148/148、
  74a 150/150、75a 94/94、76a 102/102、77a 95/95、
  78a 79/79、79a 51/51、80a 104/104、81a 64/64、
  82a 54/54、83a 54/54、84a 48/48（旧期待追随後）、
  85a 61/61、86a 73/73、87a 87/87、88a 96/96、
  88b 44/44、compiler2_replace 42/42、
  compiler25_dsig 37/37、k05_modify_api 110/110、
  k05_modify_types 49/49、k06_modify 56/56、
  test_modify 74/74、integration 23/23、
  integration2 39/39、integration3 31/31、
  integration4 38/38、integration5 75/75
  （分母は各スイート単独、合算しない）。

## 仕様・文書（統合担当への明記）

- 仕様変更履歴89に、reader が残る生 `post` の欄・形式別
  内容不整合の境界が直接 Payload 経路
  （`plan_bases`・`make_plan`・`apply_modify`、
  `modify_file` は `open_input` 経由）にも及ぶことを
  明記すること。固定ヘッダ長・`formatType`・形式1.0/3.0
  固定長と形式1.0 の258件上限・形式2.0 の `numGlyphs` 欄と
  名前索引列・追加名・末尾余分・形式4.0 長さが不整合な形を、
  実体化の有無によらず全入口で既存コード `TH070`
  （新規診断なし）とする。構築形・`formatType` 変更形・
  WOFF 抽出/CapHeight・正常入力バイト不変も併記すること。
- 旧期待追随は test_compiler84 の候補境界4件のみで
  計上強化方向であることも併記すること。

## 変更ファイル

- `modify/modify_proto.py`
- `modify/generate.py`（判定本体の委譲化のみ）
- `modify/test_compiler84_k05a.py`（旧境界期待4件の追随）
- `modify/test_compiler89_residual_a.py`（新規）
- `reports/compiler89-residual-a.md`（本報告）

## 残FAIL

- reader が無い構築形の実体化済み `post` での欄・内容
  不整合（正常形と区別できない形）、実体化後に
  `formatType` 自体を変えた形、WOFF 等 flavor 形の内容
  不整合、パディング配分の範囲内で境界をずらした形、
  区間が偶然有効な別グリフとして読める形、必須テーブル
  内容の構造不正全般の残り、後方ジャンプ越し保持状態、
  上界証明不能な動的添字/点番号、非単点 FDEF ID、
  CVT 規範の本文明記、注釈なし素通り（意図的維持）、
  UNINTEGRATED 3件。
- GA・凍結・完了宣言なし。rc64凍結版は不変。
