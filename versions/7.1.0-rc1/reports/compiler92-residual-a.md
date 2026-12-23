# コンパイラ第九十弾（compiler92）系統A 報告（2026-12-23）

残FAIL「余分な glyf 辞書項目」周辺のうち、glyf テーブル
自身の `glyphOrder` 一時属性不整合を是正した。
compiler78 は `font.glyphOrder` キャッシュと
`post.glyphOrder` 一時属性、compiler79 は逆引き
キャッシュの陳腐化を閉じたが、glyf 側の属性は未判定
だった。fontTools は glyf 展開時にこの属性を証明済み
グリフ順と同一に置き、保存時はこの属性の順に glyf
辞書を引いて輪郭を書く（属性が無ければ証明済み順で
補う）。本弾は `_check_glyf_glyph_order` を新設し、
`open_input`・`plan_bases`・`make_plan`・`apply_modify`
（`modify_file` は `open_input` 経由）・
`generate_payload`・`program_from_source` の全入口で
既存の構造診断の後・実態超過 `TH063` より前に、既存
コード `TH070`（新規診断なし）で部分変更前に止める。
正常入力バイトは不変、誤拒否は追加していない。
GA・凍結・完了宣言ではない。UNINTEGRATED 3件ほか既知
残FAILは未解消（FAIL表示を維持）。仕様変更履歴92・
統合回帰・ZIP・pushは統合担当が直列実施する。仕様・
STATUS・統合報告・kit系・ga-leanには触れていない。
serif系TH067緩和はユーザー裁定が必要なため触れて
いない。受け入れ31件は分母分離のため統合報告側で
単独実行する。

## 実測（是正前）

- 3グリフ合成フォント（H・A で輪郭が異なる形）を
  全テーブル実体化した構築形と reader 残存形で、
  `glyf.glyphOrder` を入替えた形・重複名にした形は
  `plan_bases`・`make_plan`・`apply_modify`・
  `generate_payload`・`program_from_source` の全入口を
  受理し、保存・再読込で輪郭が別グリフのものへ黙って
  化けた（入替え形は A の xMax が 800 から 924 へ、
  重複名形は A の輪郭が H のものへ化けた）。
- 切断した形（2件）は末尾グリフ A が落ちた壊れた出力
  となり、再入力で loca 長不整合の `TH070` になった。
  辞書に無い名（`['X','Y','Z']`）・余分な名・文字列は
  保存時に未捕捉 `KeyError`、`None` は未捕捉
  `TypeError` となった。
- 対照として、属性が無い形（保存時に証明済み順で
  補われる）、証明済み順と一致する tuple 形、
  `setGlyphOrder` で順を変えた形（fontTools が glyf
  側も同期する）、未実体化の lazy 入力、グリフ順に
  無い余分な glyf 辞書項目は従来どおり受理され出力は
  定まる。輪郭抽出・CapHeight 参照（`extract_outline`・
  `cap_height_ref`）の対象限定受理も既存境界として
  維持する。

## 是正内容

- `modify/modify_proto.py` に `_check_glyf_glyph_order`
  を新設した。実体化済み glyf テーブルに `glyphOrder`
  属性が存在する場合、それがグリフ名の列（list・tuple）
  で証明済みグリフ順と完全一致することを要求し、
  列でない形・入替え・重複・切断・余分な名・辞書に
  無い名はいずれも既存 `TH070` とする（診断には最初に
  食い違う gid と名、または件数差を示す）。属性の
  書換え・補完で継続はしない。
- 判定は全入口で既存の構造診断（輪郭数-2以下等）の
  後・実態超過 `TH063` より前に行い、`make_plan` 後に
  壊された形や `make_plan` を経ない直接 `apply_modify`
  でも部分変更前に止める。未実体化の lazy 入力では
  glyf を実体化せず（展開時に証明済み順と同一に
  置かれる）、グリフ順が証明できない stub 形は順導出
  失敗の原因である既存 `TH070` 判定へ委ねる。
  `extract_outline`・`cap_height_ref` では呼ばず、
  対象限定の既存受理を維持する。グリフ順に無い余分な
  glyf 辞書項目そのものは保存時に落ちる既存境界として
  残FAILに維持する。
- 正常入力バイトは不変である（合成正常入力の
  `modify_source` 出力ハッシュ `673015a6643118e7…`、
  DejaVuSans Modify Align の出力ハッシュ
  `a44655de8212…` は compiler83〜91 と一致）。
  システムフォント1,849ファイル（glyf 持ち1,844件・
  glyf 無し1件・TTC 4件は読込対象外）で glyf を
  実体化して本判定に通し、glyf フォント1,844件は
  全件 `glyf.glyphOrder` が証明済み順と一致して
  誤拒否0件だった。
- 旧期待追随は無い（既存テストの glyf.glyphOrder
  不整合形は順未証明形で輪郭数-2の診断優先を固定した
  もので、本判定を構造診断の後に置くことで診断文面・
  優先順とも不変。余分な glyf 辞書項目の受理期待も
  維持）。

## テスト

- 新規 `modify/test_compiler92_residual_a.py` 68/68 PASS
  （分母は本スイート68件のみ）。不整合10形×直接3入口
  `TH070`、apply_modify 拒否時のテーブル集合・グリフ順・
  属性不変、reader 残存形、generate/program 同一境界
  3形×2入口、輪郭数-2診断の優先、正常5形×直接3入口、
  lazy 未実体化・stub 一致/不一致/順未証明委譲、
  extract/cap 既存受理、実フォント5件（DejaVuSans・
  DejaVuSansMono・NotoSans-BoldItalic・LiberationSerif・
  Sazanami）の本判定・plan_bases 受理、出力バイト不変
  2件を含む。
- 関連回帰13スイートを実行し全て PASS:
  `modify/test_compiler75_k05a.py` 94/94、78a 79/79、
  79a 51/51、87a 87/87、88a 96/96、89残A 73/73、
  90残A 93/93、91残A 81/81、k05_modify_api 110/110、
  test_modify 74/74、integration 23/23、
  integration3 31/31、compiler25_dsig 37/37
  （分母は各スイート単独、合算しない）。

## 仕様・文書（統合担当への明記）

- 仕様変更履歴92に、実体化済み glyf テーブルの
  `glyphOrder` 一時属性が存在して証明済みグリフ順と
  完全一致しない形（入替え・重複名・切断・余分な名・
  辞書に無い名・列でない形）が全入口で既存コード
  `TH070`（新規診断なし）になることを明記すること。
  属性が無い形・一致する tuple 形・`setGlyphOrder`
  同期形・未実体化 lazy 入力・余分な glyf 辞書項目・
  `extract_outline`・`cap_height_ref` の既存受理、
  構造診断の優先、正常入力バイト不変も併記すること。
- 旧期待追随が無いことも併記すること。

## 変更ファイル

- `modify/modify_proto.py`
- `modify/generate.py`・`modify/source.py`
  （入口への判定追加）
- `modify/test_compiler92_residual_a.py`（新規）
- `reports/compiler92-residual-a.md`（本報告）

## 残FAIL

- グリフ順に無い余分な glyf 辞書項目そのもの（保存時に
  黙って落ちる既存境界）、宣言を消し切った WOFF 由来形・
  `sfntVersion` を対応値へ書き換えた形、生 `post` の
  欄・内容そのものが落ちた構築形、形式3.0 への変更形と
  形式3.0 の内部名不整合、予約フラグビット・scale 0・
  特異な 2x2・OVERLAP 両立て等の意味が定まる保持形、
  パディング配分の範囲内で境界をずらした形、区間が
  偶然有効な別グリフとして読める形、必須テーブル内容の
  構造不正全般の残り、後方ジャンプ越し保持状態、上界
  証明不能な動的添字/点番号、非単点 FDEF ID、CVT 規範の
  本文明記、注釈なし素通り（意図的維持）、
  UNINTEGRATED 3件。
- GA・凍結・完了宣言なし。rc64凍結版は不変。
