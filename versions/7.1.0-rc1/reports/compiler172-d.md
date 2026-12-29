# 第百七十弾（compiler172）系統D報告

beta2保守モード「より良くなる方向」。能動的FAIL掘りは
していない。版番号は7.1.0-beta2のまま。
GA・凍結・完了・性能保証の宣言ではない。
統合（回帰全体・ZIP・push）はしていない。
`diag_catalog.py` は編集していない（並行系統との競合回避
のため、編集は `truesharp.py`／`cli_config.py`／
`outline_input.py` のヒント表・正規表現・局所関数と
テストのピン追随に限定）。

## 診断・CLI使い勝手

CLI・設定・輪郭JSONの未知指定への具体ヒントを拡充した。
追加したものは全て、編集前に実測で素の文面
（CLIは `unrecognized arguments`／素の invalid choice／
素の selector-band 文面、設定は素の allowed 一覧／素の
must-be-one-of、輪郭JSONは素の TH070）を確認したもののみ。

- 未知フラグ80件追加（残りの通貨コード38件
  `--rsd --rwf --sar --sbd --scr --sdg --sle --sll
  --sos --srd --ssp --stn --syp --szl --thb --tjs
  --tmt --tnd --top --try --ttd --twd --tzs --uah
  --ugx --uyu --uzs --vnd --vuv --wst --xaf --xcd
  --xof --xpf --yer --zmw --zwg --zwl` ＋暗号資産
  ティッカー42件
  `--btc --eth --xrp --ada --doge --dot --matic
  --ltc --bch --xlm --algo --vet --sol --trx --etc
  --xmr --comp --aave --atom --neo --xtz --cake
  --uni --link --avax --near --ftm --sand --mana
  --gala --ape --shib --cro --hbar --theta --kcs
  --okb --leo --qnt --icp --grt --snx`）
  でヒント表2245→2325件。実オプションのargparse略記
  になる `--all` と、既に候補提示が出ていた
  `--amd --bmd --clp --egp --ern --fil --eos --gmd
  --hnl --jmd --jod --lbp --mad --mdl --mkd --mop
  --one --php --ron --shp --ves` は実測で除外した
  （`--fil`→`--profile`、`--eos`→`--verbose`、
  `--one`→`--mode` 等）。いずれも「通貨選択はない」
  と案内する。
- 設定の不在表2134→2214件（上記80語、両レベル共通の
  `_absent_setting_hint` 経由）。
- enum表571→598件（27件: kickstarting/introducing/
  premiering-font→standalone、spruce/groom/tune-up-
  existing→modify、extrapolated/projected/anticipated-
  mode→auto、pamphlet/leaflet/flyer-report→text、
  sealed/shrink-wrapped/vacuum-sealed-json→json、
  append-and-lock/append-and-bolt/append-and-rivet→
  keep-append、vacate/flush/sweep-instructions→
  replace、foil/stymie/baffle-host-time→forbid、
  hoist/winch/crane-host-time→relocate）。不在案内も
  追加（listen/hear/smell/taste-font、lunchbox/
  toolbox/briefcase-json、solder/caulk/grout/cement-
  instructions、logbook/catalogue/index-host-time）。
  設定側も同じ語を案内し、gasp でも適用箇所は案内
  する。preserve/retain 系と stab の ignore/tolerate
  は従来どおり名指ししない。
- selector-band／設定 selector_band／輪郭JSON文字列座標
  の通貨単位36件（marks kroner kronor leke denars
  kips laris tugriks ngultrums afghanis somonis drams
  bitcoins satoshis ethers gwei wei lamports
  dogecoins litecoins dinars dirhams shillings pounds
  rubles kopecks guilders pesetas liras florins ducats
  thalers escudos doubloons sequins piastres）と、
  小数＋単位（20.5marks 等）への案内。
- 輪郭JSON: 上記80フィールドをトップレベル・項目・
  頂点の各レベルで案内し、kind語12件（rsd rwf sar
  sbd scr sdg sle sll sos srd ssp stn）を type
  フィールド・配列頂点・onCurve 文字列値の3箇所で
  案内する。
- 受理範囲・診断コード・終了コード・生成バイトは不変。
  正常入力3件（hello／standalone-H／modify hint-H）の
  生成バイトは編集前SHA-256と一致をテストで固定。
  無関係な指定（--bogus、--fil/--eos の候補提示、
  --format yaml、--mode preserve、--stab-host-time
  ignore/tolerate、--selector-band inf/twenty、設定・
  輪郭の bogus）は素の文面のまま。

## 性能（結果不変）

`cli_config._unicode_hint` の文字列経路を有界キャッシュ
（`functools.lru_cache(maxsize=512)`、内側の
`_unicode_hint_cached`、本体は `_unicode_hint_uncached`）
でメモ化した。純粋関数であり、同じ引用綴りはグリフ
項目や読み込みをまたいで繰り返され、正規表現が重い
部分だった。非文字列値はキャッシュに触れず従来の
計算のまま返し、任意のユーザー値で無制限に育たない
よう上限付きにした。

等価性: 編集前の `cli_config.py` の保存コピーとの照合
612ケース（uni/U+/実体参照・グリフ名・単位・接頭辞・
区切り・分数等の文字列600＋非文字列12、各2回呼び出し
でキャッシュ経路も含む）で不一致0。新単位72ケース
（36単位×整数・小数）もキャッシュ経路と
`_unicode_hint_uncached` で不一致0。合計684ケース
不一致0。

実測（中央値、同一プロセス内で旧／新を交互に測定。
並行作業で数値の揺れが大きいため、2巡分を併記する）:

- 繰り返しのグリフ名（glyphname）:
  10.06→0.29ms/2000回、2巡目 10.24→0.29ms/2000回。
- 繰り返しの実体参照（&#65;）:
  16.34→0.33ms/2000回、2巡目 79.04→0.43ms/2000回。
- 繰り返しの単位フォールバック（20kobos）:
  16.29→0.30ms/2000回、2巡目 24.31→0.30ms/2000回。
- 繰り返しの未知値（bogusvalue）:
  22.07→0.30ms/2000回、2巡目 18.31→0.29ms/2000回。
- 改善なし・悪化ケース: 毎回新しい一意値
  （glyph<n>）は5.98→8.55ms/2000回、2巡目
  3.95→8.75ms/2000回でむしろ遅い（キャッシュに
  当たらず追い出しも起きる分）。非文字列（65）は
  0.25→0.47ms/2000回、2巡目 0.24→0.42ms/2000回で
  わずかに遅い（分岐の分）。性能保証の宣言ではない。

## テスト

- 新規 `test_compiler172_cli_d.py` 141/141 PASS。
- 前弾テスト155〜171のヒント総数ピンを追随
  （2245→2325、2134→2214、571→598）。
  スポット確認として `test_compiler171_cli_d.py`
  139/139 PASS、`test_compiler155_cli_d.py` 90/90 PASS。
  回帰全体は統合側の担当のため実行していない。

## 変更ファイル

- `truesharp.py`: 未知フラグ表・enum表・`_Parser.error`
  のenum不在分岐・selector-band単位正規表現（2箇所）。
- `cli_config.py`: 不在設定表・enum分岐・selector_band
  単位正規表現（2箇所）・`_unicode_hint` メモ化。
- `outline_input.py`: 輪郭フィールド集合（トップ・項目・
  頂点＋頂点内側タプル）・kind語集合（3箇所）・文字列
  座標単位正規表現（2箇所）。
- `test_compiler172_cli_d.py`（新規）、
  `test_compiler155_cli_d.py`〜`test_compiler171_cli_d.py`
  （件数ピンのみ）、`reports/compiler172-d.md`（本報告）。

## 残課題

- 暗号資産ティッカーの残り（候補提示が出るもの・
  未追加のもの）や単位の複数形など、素文面のままの
  未知指定はまだある。
- 統合回帰全体・受け入れ・draft ZIP・push・統合報告
  更新・スナップショットはコーディネータの担当。
