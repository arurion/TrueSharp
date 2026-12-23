# コンパイラ第九十三弾（compiler93）系統A 報告（2026-12-23）

残FAIL「余分な glyf 辞書項目そのもの」（glyphOrder に
無い余分な glyf 辞書項目が素通りする形）を是正した。
compiler75 以来「保存時に無視される既存境界」として
受理のままだったが、実測でグリフ実体が黙って消える
安全側でない既存受理と確認できたため、代替クラスの
選定は行っていない。`_check_glyf_glyph_order`
（compiler92）に余分項目判定を加え、全入口で既存
コード `TH070`（新規診断なし）で部分変更前に止める。
正常入力バイトは不変、誤拒否は追加していない。
GA・凍結・完了宣言ではない。UNINTEGRATED 3件ほか既知
残FAILは未解消（FAIL表示を維持）。仕様変更履歴93・
統合回帰・ZIP・pushは統合担当が直列実施する。仕様・
STATUS・統合報告・kit系・ga-leanには触れていない。
serif系TH067緩和はユーザー裁定が必要なため触れて
いない。受け入れ31件は分母分離のため統合報告側で
単独実行する。

## 実測（是正前）

- 3グリフ合成フォント（H・A で輪郭が異なる形）を
  全テーブル実体化した構築形と reader 残存形で、別輪郭
  （A を平行移動した複写）の余分グリフ `EXTRA` を
  `glyf.glyphs` 辞書へ足した形は `plan_bases`・
  `make_plan`・`apply_modify`・`generate_payload`・
  `program_from_source` の全入口を受理し、保存・再読込
  で `EXTRA` が黙って消えた（`maxp.numGlyphs`・
  グリフ順は3のまま、診断なし）。
- 値が `None`・輪郭数-2の余分項目、非文字列キー
  （整数・`None`）、空名キー、`glyf.glyphOrder` 属性が
  無い形の余分項目も同様に全入口を素通りし保存時に
  落ちた。
- 対照として、cmap が余分項目を参照する形は全入口で
  既存 `TH070` で止まっており、複合コンポーネントが
  参照する形も `program_from_source` 以外は既存
  `TH070` だった（参照先がグリフ順に無いため。
  `program_from_source` の複合参照形も本判定で同一
  境界になる）。参照の無い余分グリフ実体そのものは
  全入口で無言で失われていた。余分項目を
  グリフ順へ繰り入れる修復は `numGlyphs`・`post`・
  `loca`・metrics 等のどれをどう変えるか一意に定まら
  ないため、補完・繰り入れで継続はしない。
- 輪郭抽出・CapHeight 参照（`extract_outline`・
  `cap_height_ref`）の対象限定受理、metrics の余分
  項目（compiler67/68 の既存境界）は既存境界として
  維持する。

## 是正内容

- `modify/modify_proto.py` の `_check_glyf_glyph_order`
  に、実体化済み glyf テーブルの辞書キーが証明済み
  グリフ順の集合に含まれることの判定を加えた。
  グリフ順に無いキーがあれば件数と先頭キーを示して
  既存 `TH070` とする。`glyf.glyphOrder` 属性の有無に
  よらず判定し（属性が無い正常形は辞書キーが順と
  一致すれば受理）、属性不整合の既存診断が余分項目
  より先に立つ。
- 判定は従来どおり全入口（`open_input`・`plan_bases`・
  `make_plan`・`apply_modify`、`modify_file` は
  `open_input` 経由、`generate_payload`・
  `program_from_source`）で既存の構造診断（輪郭数-2
  以下・グリフ欠落等）の後・実態超過 `TH063` より前に
  行い、`make_plan` 後に壊された形や `make_plan` を
  経ない直接 `apply_modify` でも部分変更前に止める。
  未実体化の lazy 入力では glyf を実体化しない（展開時
  に辞書はグリフ順から作られ余分項目は生じない）。
  グリフ順が証明できない stub 形、`glyphs` 属性が
  無い・辞書でない形は順導出失敗・欠落・辞書形の
  既存 `TH070` 判定へ委ねる。`extract_outline`・
  `cap_height_ref` では呼ばず、対象限定の既存受理を
  維持する。辞書キーの並び替え（集合は同一）は受理
  のままである。
- 正常入力バイトは不変である（合成正常入力の
  `modify_source` 出力ハッシュ `673015a6643118e7…`、
  DejaVuSans Modify Align の出力ハッシュ
  `a44655de8212…` は compiler83〜92 と一致）。
  システムフォント1,849ファイル（glyf 持ち1,844件・
  glyf 無し1件・TTC 4件は読込対象外）で glyf を
  実体化して本判定に通し、glyf フォント1,844件・
  全1,830,636グリフは全件 glyf 辞書キーがグリフ順と
  一致して誤拒否0件だった。
- 旧期待追随は閉じる対象そのもののみ:
  `test_compiler75_k05a.py`・`test_compiler83_k05a.py`・
  `test_compiler84_k05a.py` の余分項目受理各1件、
  `test_compiler87_k05a.py` の順未証明余分項目受理
  2件、`test_compiler92_residual_a.py` の余分項目受理
  3件（直接3入口）を `TH070` 期待へ追随し、関係する
  docstring の既存境界記述に compiler93 の注記を
  加えた（`test_compiler87_k05b.py` は docstring のみ）。
  metrics 余分項目の受理期待は変更していない。
  期待緩和ではない。

## テスト

- 新規 `modify/test_compiler93_residual_a.py` 77/77 PASS
  （分母は本スイート77件のみ）。余分項目10形×直接
  3入口 `TH070`、apply_modify 拒否時のテーブル集合・
  グリフ順・辞書キー不変、reader 残存形、generate/
  program 同一境界3形×2入口、輪郭数-2・glyf.glyphOrder
  不整合・グリフ欠落・cmap 参照の診断優先、複合参照
  形の program 同一境界、正常6形×直接3入口
  （metrics 余分項目・辞書キー並び替え含む）、lazy
  未実体化、stub 余分/一致/委譲3形、extract/cap
  既存受理、実フォント5件（DejaVuSans・
  DejaVuSansMono・NotoSans-BoldItalic・LiberationSerif・
  Sazanami）の本判定・plan_bases 受理、出力バイト不変
  2件を含む。
- 関連回帰20スイートを実行し全て PASS（分母は各
  スイート単独、合算しない）:
  `modify/test_compiler67_k05.py` 40/40、68 75/75、
  75a 94/94、78a 79/79、79a 51/51、83a 54/54、
  84a 48/48、87a 87/87、87b 64/64、88a 96/96、
  89残A 73/73、90残A 93/93、91残A 81/81、
  92残A 68/68、93残A 77/77（本スイート、複合・cmap
  参照2件追加後に単独再実行）、k05_modify_api
  110/110、test_modify 74/74、integration 23/23、
  integration3 31/31、compiler25_dsig 37/37。

## 仕様・文書（統合担当への明記）

- 仕様変更履歴93に、グリフ順に無い余分な glyf 辞書
  項目（別輪郭・値 None・輪郭数-2・非文字列キー・
  空名キー・`glyf.glyphOrder` 属性無しの形を含む）が
  全入口で既存コード `TH070`（新規診断なし）になる
  ことを明記すること。未実体化 lazy 入力・辞書キー
  並び替え・metrics 余分項目・`extract_outline`・
  `cap_height_ref` の既存受理、構造診断の優先、正常
  入力バイト不変も併記すること。
- 旧期待追随が上記の余分項目受理8件のみであることも
  併記すること。

## 変更ファイル

- `modify/modify_proto.py`
- `modify/generate.py`・`modify/source.py`
  （入口コメント・docstring の追随のみ。判定は
  `modify_proto` 側で共通）
- `modify/test_compiler93_residual_a.py`（新規）
- `modify/test_compiler75_k05a.py`・
  `modify/test_compiler83_k05a.py`・
  `modify/test_compiler84_k05a.py`・
  `modify/test_compiler87_k05a.py`・
  `modify/test_compiler87_k05b.py`・
  `modify/test_compiler92_residual_a.py`
  （旧期待追随は閉じる対象そのもののみ）
- `reports/compiler93-residual-a.md`（本報告）

## 残FAIL

- 宣言を消し切った WOFF 由来形・`sfntVersion` を
  対応値へ書き換えた形、生 `post` の欄・内容そのもの
  が落ちた構築形、形式3.0 への変更形と形式3.0 の
  内部名不整合、metrics の余分項目（既存境界）、
  予約フラグビット・scale 0・特異な 2x2・OVERLAP
  両立て等の意味が定まる保持形、パディング配分の
  範囲内で境界をずらした形、区間が偶然有効な別
  グリフとして読める形、必須テーブル内容の構造不正
  全般の残り、後方ジャンプ越し保持状態、上界証明
  不能な動的添字/点番号、非単点 FDEF ID、CVT 規範の
  本文明記、注釈なし素通り（意図的維持）、
  UNINTEGRATED 3件。
- GA・凍結・完了宣言なし。rc64凍結版は不変。
