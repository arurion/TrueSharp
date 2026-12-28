# compiler152 系統D報告（診断・CLI使い勝手と性能）

beta2保守モード。能動的FAIL掘りはしていない。版番号・
仕様・診断コード・受理範囲・終了コード契約・生成バイトは
変更していない。触ったのは `truesharp.py`、`cli_config.py`、
`outline_input.py`、新規 `test_compiler152_cli_d.py`、本報告
のみ（`diag_catalog.py` は触っていない）。push・ZIP・統合
回帰はしていない。

## 診断・CLIヒント拡充

実測で素の文面／誤誘導を確認したもののみ追加した。
無内容なヒント（「there is no X」だけ）は追加していない。

- CLI未知フラグ56件（ヒント表672→728件）:
  レンダリング系（--gamma/--contrast/--lcd/
  --subpixel-rendering/--grayscale-rendering/
  --cleartype-rendering/--font-smoothing/--text-rendering/
  --stem-darkening/--embolden/--hinting-level。
  --emboldenは--modeと誤誘導されていた）、
  fontTools subset系（--desubroutinize/--retain-gids/
  --legacy-cmap/--symbol-cmap/--unicode-cmap/--name-ids/
  --name-legacy/--name-languages/--layout-scripts/
  --notdef-glyph/--notdef-outline/--recommended-glyphs/
  --no-layout-closure/--passthrough-tables/--drop-tables/
  --cmap-format/--post-format/--recalc-bounds/
  --recalc-timestamp/--no-recalc-timestamp。
  --cmap-format/--post-formatは--formatと誤誘導）、
  メタデータ・メトリクス系（--head-flags/--mac-style/
  --fs-selection/--italic-angle/--underline-position/
  --underline-thickness/--strikeout-position/
  --strikeout-size/--typo-metrics/--use-typo-metrics/
  --win-metrics/--average-width/--avg-width/
  --kerning-pairs/--kerning-table/--gpos-kerning/
  --kern-feature/--frac。--fracは--formatと誤誘導）、
  featureファイル系（--feature-file/--fea/--fea-file/
  --features-file/--glyph-classes/--lookups/
  --mark-classes）。各ヒントは代替先（ラスタライザの
  仕事／subsetなし・[[modify.glyphs]]／metrics()／
  入力でない旨）まで名指しする。
- enum: --profile synthesized/fresh/scratch/blank/empty
  →standalone（表109→114件）、convert/transform/rebuild/
  regenerate/recompile/makeは区別を名指し。
  --format json5/jsonc（jsonと誤誘導されていた）は
  strict JSONを名指し、sarif/junit/tapと
  csv/tsv/html/markdown/md/xml/toml/iniは2形式を名指し。
  --mode discard/wipe/purge/scrubは両モードを名指し
  （preserve/retainは従来どおり無名）。
- --selector-band: 論理viewport/container単位
  （cqmin/cqmax/svb/svi/dvb/dvi/lvb/lvi）、permil/ppm、
  印刷単位（pica/cicero/didot/twip/emu）、upem/
  units-per-emは単位を名指し（数値は提案し返さない。
  units-per-emの単位抽出がemになっていた点も修正）、
  font-units/design-unitsはfunitの別名なので数値を提案、
  小数＋単位（20.5px）・末尾小数点（5.）・記号単位
  （20‰等）・チルダ範囲（20~30）・空白区切り（1 000）・
  位置違いカンマ（1,00、数値は提案し返さない）。
- 設定TOML: 上記56件を両階層（不在設定表561→617件）、
  enum同上（gaspのdiscard/wipe/purge/scrub含む）、
  引用selector_bandの単位（compiler151のcontainer/
  綴り・データ量・個数名詞単位がここでは無ヒントだった
  分も含め）・font-units/design-units・小数＋単位・
  末尾小数点・記号・チルダ・空白区切り・位置違いカンマ。
- 輪郭JSON: 上位・項目でメタデータ8件／表・subset・
  feature30件／メトリクス5件／レンダリング11件、
  頂点で同カテゴリ41件、kind語8件（rendering/raster/
  subset/cmap/lookup/metrics/feature-file/kerning-pair、
  type欄と配列頂点の両方）、文字列座標の単位（上記と
  同じ。font-units/design-units以外は数値を提案し返さ
  ない）。コードはTH070のまま。
- 素文面のまま残したもの（既存ピン）: --bogus、
  --format yaml、--mode preserve、--stab-host-time
  keep/ignore、--selector-band inf/twenty、設定・輪郭の
  bogus。

## 性能（結果不変、実測のみ・保証宣言ではない）

- 輪郭 `_fast_contour`: x/onCurve/y順でも正規順スキャンを
  省略した（2番目の欄がonCurveでyでないため、正規順
  スキャンは先頭頂点を必ず落とし結果は常に短い。
  compiler151は非x先頭の順だけ省略していた）。2番目の
  欄へのアクセスはtryで守り、異常な先頭頂点は旧経路の
  まま。等価性は旧アルゴリズム対出荷形でランダム900件
  （異常エントリ含む、例外型まで比較）不一致0。
  実測（旧→新、μs/輪郭、中央値／最小値、交互測定25回）:
  - x/onCurve/y順、頂点4: 3.29/3.25 → 2.76/2.71
  - x/onCurve/y順、頂点20: 9.48/9.31 → 7.22/7.08
  - x/onCurve/y順、頂点100: 39.62/39.23 → 28.47/28.19
  - 正規順 x/y/onCurve、頂点4: 1.50/1.47 → 1.55/1.53
  - 正規順、頂点20: 5.83/5.73 → 5.96/5.80
  - 正規順、頂点100: 26.95/26.44 → 27.04/26.58
  正規順には2番目の欄を見る分の小さな税が残る
  （頂点4で中央値+0.05μs、頂点100で+0.09μs）。
  x/onCurve/y順の節約（頂点20で-2.26μs、100で-11.15μs）
  との交換であり、正規順だけの入力では僅かに遅くなる。
- 戻した／不採用の形（正直に記録）:
  - onCurve変換の `on + 0`、型検査の
    `type(x) is type(y) is int` 連鎖、キー3つ組比較は
    明確な勝ちが測れず不採用。
  - 先頭順で全順を振り分ける形（dispatch）は正規順で
    負けた（頂点20中央値6.13→6.88μs）ため不採用。
  - isinstance/lenで2番目の欄を守る形は正規順の税が
    大きく（頂点4中央値1.50→1.69μs）、try版に替えた。
  - --stab-host-time ignore/tolerateへのヒントは
    compiler150の素文面ピン（ignore）と衝突したため
    外した（期待緩和なし）。tolerateも対で外した。
  - --selector-band infはcompiler144の素文面ピンのため
    触っていない。

## テスト

- 新規 `test_compiler152_cli_d.py` 単独実行 **79/79 PASS**
  （正常入力3件の生成バイトは編集前SHA-256と一致を固定。
  hello 9d264320…、standalone-H ef754e1d…、
  modify hint-H a44655de…）。
- 既存関連を単独実行し全PASS:
  test_cli 60/60、test_outline_cli 38/38、
  compiler151_cli_d 90/90、150 392/392、149 245/245、
  148 164/164、147 100/100、146 80/80、145 69/69、
  144 70/70、143 61/61、142 80/80、141 67/67、
  140 82/82、139 80/80、138 58/58、137 68/68、
  136 43/43、135 31/31、134 32/32、133 42/42、
  132 26/26、131 51/51。
  （150はignoreヒント追加時に391/392となり、ヒント側を
  外して392/392に復旧した。）
- 統合回帰・受け入れは系統Dでは実行していない
  （統合側の担当）。
