# コンパイラ compiler95 系統A 報告（2026-12-23）

残FAIL「必須テーブル内容の構造不正全般の残り」の候補を
実測比較し、グリフ順に無い余分な metrics 辞書項目
（hmtx/vmtx）そのものを是正した。compiler67/68 以来
「保存時に無視される既存境界」として受理のままだったが、
実測で metrics 実体が黙って消える安全側でない既存受理と
確認できたためである（compiler93 の余分な glyf 辞書項目
と同形）。`_check_materialized_metrics` に余分項目判定を
加え、余分項目だけを `_check_metrics_extra_items` として
判定の呼び出しが無かった入口にも置き、全入口
（`open_input`・`plan_bases`・`make_plan`・
`apply_modify`、`modify_file` は `open_input` 経由、
`generate_payload`・`program_from_source`）で既存コード
`TH070`（新規診断なし）で部分変更前に止める。正常入力
バイトは不変、誤拒否は追加していない。GA・凍結・完了
宣言ではない。UNINTEGRATED 3件ほか既知残FAILは未解消
（FAIL表示を維持）。仕様変更履歴95・統合回帰・ZIP・push
は統合担当が直列実施する。仕様・STATUS・統合報告・
kit系・ga-leanには触れていない。serif系TH067緩和は
ユーザー裁定が必要なため触れていない。受け入れ31件は
分母分離のため統合報告側で単独実行する。

## 候補比較と選定理由

- 再導出名一致の形式3.0変更形、宣言を消し切った WOFF
  由来形・`sfntVersion` を対応値へ書き換えた形、生
  `post` の欄・内容そのものが落ちた構築形は、正常形と
  区別できず名前・内容も保持されるため、閉じれば誤拒否
  になる（compiler91・94 の既存結論どおり選んでいない）。
- 予約フラグビット・scale 0・特異な2x2・OVERLAP
  両立て等は意味が定まり保持される形であり、x スケール
  0（実在3件）・USE_MY_METRICS 複数（DejaVu に実在2件）
  のように実フォントにもあるため、閉じれば保持を壊す
  （compiler87・88 の既存境界）。
- metrics の余分項目だけが、黙って消える形として証明
  でき、正常形と区別でき、実フォントに実在しない
  （下記全件確認）ため、閉じられる最重クラスとして
  選んだ。

## 実測（是正前）

- 3グリフ合成フォント（H・A で輪郭が異なる形）を
  全テーブル実体化した構築形と reader 残存形で、別値の
  余分 metrics `EXTRA` を `hmtx.metrics` へ足した形は
  `plan_bases`・`make_plan`・`apply_modify`・
  `generate_payload`・`program_from_source` の全入口を
  受理し、保存・再読込で `EXTRA` が黙って消えた
  （`maxp.numGlyphs`・グリフ順は3のまま、診断なし。
  advance 60,000 の余分項目でも `hhea.advanceWidthMax`
  へは反映されず消えた）。`vmtx` 側も同形だった。
- 値が `None`・範囲外（65536, -99999）、非文字列キー
  （整数・`None`）、空名キーの余分項目も同様に全入口を
  素通りし保存時に落ちた。
- 対照として、順内グリフの metrics 欠落・値不正は
  `make_plan`・`apply_modify`・`generate_payload`
  （後段 `make_plan` 経由）で既存 `TH070` だったが、
  `plan_bases`・`program_from_source` には判定の呼び
  出し自体が無く受理していた。ただし欠落・値不正は
  Payload/source metrics の補完・上書きで一意に定まる
  形がある（実測でも補完受理が既存機能）ため、それらの
  入口では従来境界のままとし、補完では定まらない余分
  項目だけを全入口で同一境界にした。

## 是正内容

- `modify/modify_proto.py` の `_check_materialized_metrics`
  （compiler67/68）に、実体化済み hmtx/vmtx の辞書キーが
  証明済みグリフ順の集合に含まれることの判定を加えた。
  余分項目をグリフ順へ繰り入れる修復は numGlyphs・
  post・loca・glyf 等のどれをどう変えるか一意に定まら
  ず、黙って落とせば metrics 実体が消えるため、欠落・
  値不正と同形に既存 `TH070`（新規診断なし）で部分変更
  前に止める。Payload metrics の順内補完・上書きでも
  余分項目は免除しない。診断優先順は順内グリフの
  欠落・値不正の既存診断の後である。
- 余分項目だけの判定を `_check_metrics_extra_items` と
  して切り出し、判定の呼び出しが無かった `plan_bases`・
  `generate_payload` 冒頭（`modify/generate.py`）・
  `program_from_source`（`modify/source.py`）にも置いた。
  欠落・値不正は補完対象になり得るためそれらの入口では
  判定せず、`make_plan`・`apply_modify`・`open_input` の
  `_check_materialized_metrics` が補完分を除いて判定
  する既存境界を維持する。
- 未実体化の lazy 入力（展開時に辞書はグリフ順から
  作られ余分項目は生じない。本判定で hmtx を実体化
  しない）、辞書キーの並び替え（集合は同一）、list 形・
  境界値の metrics、Payload metrics が順内欠落を補う形、
  グリフ順が証明できない stub 形（既存 `TH070` 判定へ
  委譲）、`extract_outline`・`cap_height_ref` の対象
  限定受理は維持する。
- 正常入力バイトは不変である（合成正常入力の
  `modify_source` 出力ハッシュ `673015a6643118e7…`、
  DejaVuSans Modify Align の出力ハッシュ
  `a44655de8212…` は compiler83〜94 と一致）。
  システムフォント1,849ファイル（glyf 持ち1,844件・
  vmtx 持ち2件・glyf 無し1件・TTC 4件は読込対象外）を
  実体化済み hmtx/vmtx・グリフ順導出済みで本判定
  （`_check_materialized_metrics` と
  `_check_metrics_extra_items` の両方）に通し、全件
  辞書キーがグリフ順と一致し誤拒否0件だった。
- 旧期待追随は閉じる対象そのもののみ:
  `test_compiler67_k05.py` の余分項目 ZZZ 受理1件と
  `test_compiler68_k05.py` の余分項目 ZZZ=None 受理1件を
  `TH070` 期待へ追随し、`test_compiler93_residual_a.py`
  の正常形「metrics 余分項目（既存境界）」3入口分は
  正常形「metrics 辞書キー並び替え（集合同一）」へ置き
  換えた（分母不変。余分項目の閉鎖自体は新規スイートと
  67・68 で検証）。関係する docstring の既存境界記述に
  compiler95 の注記を加えた。期待緩和ではない。

## テスト

- 新規 `modify/test_compiler95_residual_a.py` 71/71
  PASS（分母は本スイート71件のみ）。余分項目9形
  （hmtx 別値・値 None・値範囲外・整数キー・None キー・
  空名キー・余分2件・vmtx・両方）×直接3入口 `TH070`、
  apply_modify 拒否時のテーブル集合・グリフ順・辞書
  キー不変、reader 残存形、Payload metrics 上書きでも
  免除なし、generate/program 同一境界3形×2入口、欠落の
  補助入口既存境界2件、欠落・値不正の診断優先2件、
  正常5形×直接3入口（並び替え・list 形・境界値・
  vmtx 一致含む）、Payload 補完受理、lazy 未実体化、
  stub 3件、extract/cap 既存受理、実フォント6件
  （DejaVuSans・DejaVuSansMono・NotoSans-BoldItalic・
  NotoMono・LiberationSerif・Sazanami）の本判定・
  plan_bases 受理、出力バイト不変2件を含む。
- 関連回帰23スイートを実行し全て PASS（分母は各
  スイート単独、合算しない）:
  `modify/test_compiler62_k05.py` 31/31、63 29/29、
  64 31/31、65 25/25、66 41/41、67 40/40、68 75/75、
  72 66/66、75a 94/94、78a 79/79、80a 104/104、
  89残A 73/73、90残A 93/93、91残A 81/81、92残A
  68/68、93残A 77/77、94残A 109/109、95残A 71/71
  （本スイート）、k05_modify_api 110/110、test_modify
  74/74、integration 23/23、integration3 31/31、
  compiler25_dsig 37/37。

## 仕様・文書（統合担当への明記）

- 仕様変更履歴95に、グリフ順に無い余分な hmtx/vmtx
  metrics 辞書項目（値が None・範囲外、非文字列キー・
  空名キーを含む）が全入口（open_input・plan_bases・
  make_plan・apply_modify、generate_payload・
  program_from_source）で既存コード `TH070`（新規診断
  なし）になることを明記すること。Payload metrics の
  順内補完・上書きでも免除しないこと、欠落・値不正は
  補完対象のため補助入口（plan_bases・
  program_from_source・generate_payload 冒頭）では従来
  境界のままで make_plan 側で判定すること、辞書キーの
  並び替え・lazy 未実体化・extract_outline・
  cap_height_ref の既存受理、順内欠落・値不正の診断
  優先、正常入力バイト不変も併記すること。
- 旧期待追随が上記の余分項目受理（67・68 各1件、93 の
  正常形置換3入口分）のみであることも併記すること。

## 変更ファイル

- `modify/modify_proto.py`
- `modify/generate.py`・`modify/source.py`
  （余分項目判定の呼び出し追加のみ。判定は
  `modify_proto` 側で共通）
- `modify/test_compiler95_residual_a.py`（新規）
- `modify/test_compiler67_k05.py`・
  `modify/test_compiler68_k05.py`・
  `modify/test_compiler93_residual_a.py`
  （旧期待追随は閉じる対象そのもののみ）
- `reports/compiler95-residual-a.md`（本報告）

## 残FAIL

- 再導出名と一致する内部名の形式3.0への変更形
  （正規の形式3.0と区別できず名前も保持される既存
  受理）、宣言を消し切った WOFF 由来形・
  `sfntVersion` を対応値へ書き換えた形、生 `post` の
  欄・内容そのものが落ちた構築形、予約フラグビット・
  scale 0・特異な2x2・OVERLAP 両立て等の意味が定まる
  保持形、パディング配分の範囲内で境界をずらした形、
  区間が偶然有効な別グリフとして読める形、必須
  テーブル内容の構造不正全般の残り、後方ジャンプ越し
  保持状態、上界証明不能な動的添字/点番号、非単点
  FDEF ID、CVT 規範の本文明記、注釈なし素通り
  （意図的維持）、UNINTEGRATED 3件。
- GA・凍結・完了宣言なし。rc64凍結版は不変。
