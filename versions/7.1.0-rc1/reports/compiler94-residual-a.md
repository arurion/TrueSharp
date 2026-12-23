# コンパイラ第九十四弾（compiler94）系統A 報告（2026-12-23）

残FAIL「post 形式3.0 の内部名不整合／形式3.0 への
変更形」のうち、内部名が cmap からの再導出名と食い違う
形を是正した。候補のうち生 `post` の欄・内容が落ちた
構築形と、宣言を消し切った WOFF 由来形・`sfntVersion`
書き換え形は正常な構築形と区別できず、閉じれば誤拒否に
なるため選んでいない。形式3.0 はグリフ名を持たず保存・
再読込で Unicode cmap の最小コードから名前が再導出
されるため、内部名が再導出名と食い違う形はグリフ名が
黙って化ける安全側でない既存受理だった。
`_check_post_content` に再導出名との整合判定を加え、
全入口で既存コード `TH070`（新規診断なし）で部分変更
前に止める。正常入力バイトは不変、誤拒否は追加して
いない。GA・凍結・完了宣言ではない。UNINTEGRATED 3件
ほか既知残FAILは未解消（FAIL表示を維持）。仕様変更
履歴94・統合回帰・ZIP・pushは統合担当が直列実施する。
仕様・STATUS・統合報告・kit系・ga-leanには触れて
いない。serif系TH067緩和はユーザー裁定が必要なため
触れていない。受け入れ31件は分母分離のため統合報告側で
単独実行する。

## 実測（是正前）

- 3グリフ合成フォント（H・A で輪郭が異なる形）を
  全テーブル実体化した構築形と reader 残存の形式変更形
  で、内部名を一貫して改名した `foo`・H/A 入替え・
  `.notdef` 以外の gid0 名・256文字名・latin-1 外名・
  `A.swash`・`uni0048` は `plan_bases`・`make_plan`・
  `apply_modify`・`generate_payload`・
  `program_from_source` の全入口を受理し、保存・再読込
  で再導出名（H・A・`.notdef` 等）へ黙って化けた
  （診断なし）。
- cmap 側だけを変えた形も同様で、Alpha（U+0391）のみ
  対応する H は `Alpha` へ、Unicode 対応を消した
  カスタム名は `glyph00001` へ、symbol cmap
  （platform 3, encoding 0、U+F048 等）の H は
  `uniF048` へ化けた。Mac cmap のみ・空 cmap の H/A も
  `glyphNNNNN` へ化ける形で全入口を素通りした。
- 生形式3.0 ファイルへ手で置いた不整合キャッシュ
  （`['.notdef', 'foo', 'bar']`）と、cmap 未実体化で
  順だけ256文字名にした形（compiler78 の既存受理）も
  受理され、保存・再読込で H/A へ化けた。
- 対照として、再導出名と一致する内部名（H/A、Alpha
  一致、対応なし `glyph00001`、`uniE001`、`u1F600`、
  同名後方の `A.alt1`、gid0 へのコード併記、形式14
  UVS・Mac サブテーブル併記）は保存・再読込で保持
  される既存受理であり、順未導出の一時状態
  （`post.glyphOrder=None`）も再導出名そのものになる。
  再導出名と一致する内部名の形式3.0 への変更形は正規の
  形式3.0 と区別できず名前も保持されるため、残FAIL
  ではなく既存受理として維持する。

## 是正内容

- `modify/modify_proto.py` の `_check_post_content` に、
  証明済みグリフ順（キャッシュ、無ければ
  `post.glyphOrder` 一時属性、生形式3.0 では手で置かれた
  キャッシュ）が cmap からの再導出名列と一致することの
  判定を加えた。再導出は fontTools の
  `_getGlyphNamesFromCmap` と同一規則（Unicode cmap の
  最小コードから AGL 名・`uniXXXX`・`uXXXXX`、対応なし
  は `glyphNNNNN`、gid0 は `.notdef`、同名の後方は
  `.alt` 連番。gid0 への対応は cmap 展開で捨てられる
  ため寄与せず、形式14 UVS も寄与しない）で証明する。
  食い違う場合は gid・内部名・再導出名を示して既存
  `TH070` とする。
- cmap は実体化せず、生 cmap（lazy・DefaultTable・
  未展開サブテーブルは形式0・2・4・6・12・13・14 の
  生バイト列）・実体化済み辞書の各形から gid ごとの
  最小コードだけを集める。判定は従来どおり全入口
  （`open_input`・`plan_bases`・`make_plan`・
  `apply_modify`、`modify_file` は `open_input` 経由、
  `generate_payload`・`program_from_source`）で
  `make_plan` 後に壊された形や `make_plan` を経ない
  直接 `apply_modify` でも部分変更前に行う。順が未導出
  の正常な一時状態（`post.glyphOrder=None`・生形式3.0
  でキャッシュ無し）は判定せず、グリフ順の形・件数が
  証明できない形は glyphOrder 検査へ、cmap の形・
  参照先が証明できない形は compiler80 の cmap 検査へ
  委ねて既存診断を先に立てる。`extract_outline`・
  `cap_height_ref` では呼ばず、対象限定の既存受理を
  維持する。
- 正常入力バイトは不変である（合成正常入力の
  `modify_source` 出力ハッシュ `673015a6643118e7…`、
  DejaVuSans Modify Align の出力ハッシュ
  `a44655de8212…` は compiler83〜93 と一致）。
  システムフォント1,849ファイル（glyf 持ち1,844件・
  形式2.0 が1,843件・形式3.0 が1件 NotoMono-Regular
  897グリフ・glyf 無し1件・TTC 4件は読込対象外）を
  実体化済み `post`・グリフ順導出済みで本判定に通し、
  誤拒否0件だった（形式3.0 の1件は `plan_bases` も
  受理）。実フォントの形式3.0 はほかに Sazanami
  （13,584グリフ）でも本判定・`plan_bases` 受理を
  確認した。
- 旧期待追随は閉じる対象そのもののみ:
  `test_compiler78_k05a.py` の形式3.0 256文字内部名の
  受理期待1件を `TH070` 期待へ追随し、関係する
  docstring の既存境界記述に compiler94 の注記を
  加えた（`test_compiler90_residual_a.py` は docstring
  のみで、形式3.0 H/A 一致の受理期待は不変）。
  期待緩和ではない。

## テスト

- 新規 `modify/test_compiler94_residual_a.py` 109/109
  PASS（分母は本スイート109件のみ）。内部名不整合
  15形×直接3入口 `TH070`、apply_modify 拒否時の
  テーブル集合・グリフ順不変、reader 残存形式変更形、
  cmap 未実体化の256文字名、generate/program 同一境界
  3形×2入口、生形式3.0 のキャッシュ無し・一致・不整合
  （本判定で未実体化のまま）・ファイル入口保持、
  cmap 参照先欠落・glyphOrder 重複の診断優先、stub
  2件、extract/cap 既存受理、正常11形×直接3入口
  （Alpha 一致・最小コード併記・対応なし
  `glyph00001`・`uniE001`・`u1F600`・`A.alt1`・
  gid0 コード・UVS・Mac 併記・一時属性列一致含む）、
  一時属性 None の再導出保持、実フォント6件
  （DejaVuSans・DejaVuSansMono・NotoSans-BoldItalic・
  NotoMono・LiberationSerif・Sazanami）の本判定・
  plan_bases 受理、出力バイト不変2件を含む。
- 関連回帰20スイートを実行し全て PASS（分母は各
  スイート単独、合算しない）:
  `modify/test_compiler72_k05.py` 66/66、75a 94/94、
  76a 102/102、77a 95/95、78a 79/79、79a 51/51、
  80a 104/104、87a 87/87、88a 96/96、89残A 73/73、
  90残A 93/93、91残A 81/81、92残A 68/68、93残A
  77/77、94残A 109/109（本スイート）、k05_modify_api
  110/110、test_modify 74/74、integration 23/23、
  integration3 31/31、compiler25_dsig 37/37。

## 仕様・文書（統合担当への明記）

- 仕様変更履歴94に、post 形式3.0 の内部名が Unicode
  cmap の最小コードから再導出される名列（AGL 名・
  `uniXXXX`・`uXXXXX`、対応なしは `glyphNNNNN`、gid0
  は `.notdef`、同名の後方は `.alt` 連番）と食い違う
  構築形・形式変更形・生形式3.0 へ手で置いた
  キャッシュ形が全入口で既存コード `TH070`（新規診断
  なし）になることを明記すること。再導出名と一致する
  内部名（形式3.0 への変更形を含む）・順未導出の
  一時状態・gid0 へのコード併記・形式14 UVS／Mac
  サブテーブル併記の既存受理、cmap・glyphOrder 構造
  診断の優先、`extract_outline`・`cap_height_ref` の
  既存受理、正常入力バイト不変も併記すること。
- 旧期待追随が上記の形式3.0 256文字内部名受理1件のみ
  であることも併記すること。

## 変更ファイル

- `modify/modify_proto.py`
- `modify/generate.py`・`modify/source.py`
  （入口コメントの追随のみ。判定は `modify_proto`
  側で共通）
- `modify/test_compiler94_residual_a.py`（新規）
- `modify/test_compiler78_k05a.py`・
  `modify/test_compiler90_residual_a.py`
  （旧期待追随は閉じる対象そのもののみ。90 は
  docstring のみ）
- `reports/compiler94-residual-a.md`（本報告）

## 残FAIL

- 再導出名と一致する内部名の形式3.0 への変更形
  （正規の形式3.0 と区別できず名前も保持される既存
  受理）、宣言を消し切った WOFF 由来形・
  `sfntVersion` を対応値へ書き換えた形、生 `post` の
  欄・内容そのものが落ちた構築形、metrics の余分項目
  （既存境界）、予約フラグビット・scale 0・特異な
  2x2・OVERLAP 両立て等の意味が定まる保持形、
  パディング配分の範囲内で境界をずらした形、区間が
  偶然有効な別グリフとして読める形、必須テーブル内容
  の構造不正全般の残り、後方ジャンプ越し保持状態、
  上界証明不能な動的添字/点番号、非単点 FDEF ID、
  CVT 規範の本文明記、注釈なし素通り（意図的維持）、
  UNINTEGRATED 3件。
- GA・凍結・完了宣言なし。rc64凍結版は不変。
