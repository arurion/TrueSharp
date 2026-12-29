# 第百七十一弾（compiler173）系統D報告

beta2保守モード「より良くなる方向」。能動的FAIL掘りは
していない。版番号は7.1.0-beta2のまま。
GA・凍結・完了・性能保証の宣言ではない。
統合（回帰全体・ZIP・push）はしていない。
`diag_catalog.py` は編集していない（並行系統との競合回避
のため、編集は `truesharp.py`／`cli_config.py`／
`outline_input.py` のヒント表・正規表現・局所関数と
新規テスト・本報告に限定）。

## 診断・CLI使い勝手

CLI・設定・輪郭JSONの未知指定への具体ヒントを拡充した。
追加したものは全て、編集前に実測で素の文面
（CLIは `unrecognized arguments`／素の invalid choice／
素の selector-band 文面、設定は素の allowed 一覧／素の
must-be-one-of、輪郭JSONは素の TH070）を確認したもののみ。

- 未知フラグ80件追加（暗号資産ティッカーの続き
  `--bnb --usdt --usdc --dai --busd --wbtc --steth
  --ton --sui --apt --arb --op --inj --sei --tia --jup
  --pyth --wld --pepe --floki --bonk --wif --rndr --fet
  --agix --ocean --gmx --dydx --ldo --rpl --crv --cvx
  --bal --sushi --yfi --zrx --bat --enj --chz --hot
  --zil --icx --ont --qtum --waves --dash --zec --dcr
  --ksm --mina --flow --egld --klay --kaia --hnt --stx
  --imx --axs --gmt --blur --lrc --omg --knc --ren --uma
  --storj --audio --tfuel --iota --miota --nano --xno
  --ban --iost --harmony --celo --kava --scrt --secret
  --osmo`）でヒント表2325→2405件。既に候補提示が
  出ていた `--slp --lpt --rose --eosio --zora --mog
  --mew --goat --moodeng` は実測で除外した
  （`--slp`→`--help`、`--rose`→`--verbose` 等）。
  いずれも「通貨選択はない」と案内する。
- 設定の不在表2214→2294件（上記80語、両レベル共通の
  `_absent_setting_hint` 経由）。
- enum表598→625件（27件: birthing/spawning/minting-
  font→standalone、refit/revive/reanimate-existing→
  modify、derived/divined/intuited-mode→auto、
  booklet/brochure/circular-report→text、cartoned/
  bagged/sacked-json→json、append-and-seal/append-
  and-weld/append-and-clamp→keep-append、purge/raze/
  demolish-instructions→replace、rebuff/repulse/ward-
  host-time→forbid、barge/raft/sled-host-time→
  relocate）。不在案内も追加（touch/grip/sniff/lick-
  font、backpack/knapsack/haversack-json、clamp/seal/
  braze/wax-instructions、annals/memoir/scrapbook-
  host-time）。設定側も同じ語を案内し、gasp でも
  適用箇所は案内する。preserve/retain 系と stab の
  ignore/tolerate は従来どおり名指ししない。
- selector-band／設定 selector_band／輪郭JSON文字列座標
  の通貨単位36件（groats farthings halfpennies
  sovereigns guineas crowns nobles testons kreuzers
  hellers pfennigs batzen millibits microbits finneys
  lovelaces stroops plancks solanas cardanos ripples
  algos drops motes shannons szabos gweis satoshi
  bitcoin ether litecoin dogecoin kopeck angels
  ducatoons moidores）と、小数＋単位（20.5groats 等）
  への案内。
- 輪郭JSON: 上記80フィールドをトップレベル・項目・
  頂点の各レベルで案内し、kind語12件（bnb usdt usdc
  dai busd wbtc steth ton sui apt arb op）を type
  フィールド・配列頂点・onCurve 文字列値の3箇所で
  案内する。
- 受理範囲・診断コード・終了コード・生成バイトは不変。
  正常入力3件（hello／standalone-H／modify hint-H）の
  生成バイトは編集前SHA-256と一致をテストで固定。
  無関係な指定（--bogus、--slp/--rose の候補提示、
  --format yaml、--mode preserve、--stab-host-time
  ignore/tolerate、--selector-band inf/twenty、設定・
  輪郭の bogus）は素の文面のまま。

## 性能（結果不変）

`truesharp._selector_band` の文字列経路を有界キャッシュ
（`functools.lru_cache(maxsize=512)`、内側の
`_selector_band_cached` が値またはエラーメッセージを
保持し、本体は `_selector_band_uncached`、例外は毎回
新しい `ArgumentTypeError` で投げ直す）でメモ化した。
純粋関数であり、同じ帯綴りは解析をまたいで繰り返され、
単位選択肢の正規表現が重い部分だった。非文字列値は
キャッシュに触れず従来の計算のまま返し、任意の
ユーザー値で無制限に育たないよう上限付きにした。

等価性: 編集前の `_selector_band` の保存コピーとの照合
605ケース（整数・none系・単位・接頭辞・区切り・分数等
の文字列600＋非文字列5、各2回呼び出しでキャッシュ
経路も含む）で不一致0。新単位72ケース
（36単位×整数・小数）もキャッシュ経路と
`_selector_band_uncached` で不一致0。合計677ケース
不一致0。

実測（中央値、同一プロセス内で旧／新を交互に測定。
並行作業で数値の揺れが大きいため、2巡分を併記する）:

- 繰り返しの単位フォールバック（20kobos）:
  395.60→3.39ms/2000回、2巡目 302.98→10.63ms/2000回。
- 繰り返しの未知値（bogusvalue）:
  519.84→3.44ms/2000回、2巡目 183.89→0.94ms/2000回。
- 繰り返しの小数＋単位（20.5marks）:
  401.51→3.60ms/2000回、2巡目 599.68→0.92ms/2000回。
- 繰り返しの正常値（20）:
  0.35→0.26ms/2000回、2巡目 0.34→0.26ms/2000回。
- 改善なし・悪化ケース: 毎回新しい一意値
  （bogus<n>）は387.40→279.48ms/2000回、2巡目
  92.90→91.36ms/2000回で巡により差が大きく、
  一意な単位（20unit<n>）は127.24→178.20ms/2000回、
  2巡目 197.37→187.99ms/2000回でむしろ遅い巡も
  ある（キャッシュに当たらず追い出しも起きる分）。
  性能保証の宣言ではない。

## テスト

- 新規 `test_compiler173_cli_d.py` 141/141 PASS。
- 編集範囲の限定により、前弾テスト155〜172のヒント
  総数ピン（2325／2214／598）は追随していない。
  統合時に2405／2294／625への追随が必要。
  回帰全体は統合側の担当のため実行していない。

## 変更ファイル

- `truesharp.py`: 未知フラグ表・enum表・`_Parser.error`
  のenum不在分岐・selector-band単位正規表現（2箇所）・
  `_selector_band` メモ化（`functools` import追加）。
- `cli_config.py`: 不在設定表・enum分岐・selector_band
  単位正規表現（2箇所）。
- `outline_input.py`: 輪郭フィールド集合（トップ・項目・
  頂点＋頂点内側タプル）・kind語集合（3箇所）・文字列
  座標単位正規表現（2箇所）。
- `test_compiler173_cli_d.py`（新規）、
  `reports/compiler173-d.md`（本報告）。

## 残課題

- 暗号資産ティッカーの残り（候補提示が出るもの・
  未追加のもの）や単位の複数形など、素文面のままの
  未知指定はまだある。
- 前弾テストの件数ピン追随、統合回帰全体・受け入れ・
  draft ZIP・push・統合報告更新・スナップショットは
  コーディネータの担当。
