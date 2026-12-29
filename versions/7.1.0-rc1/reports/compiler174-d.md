# 第百七十二弾（compiler174）系統D報告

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
  `--popcat --fartcoin --brett --manta --ethfi --ena
  --ondo --pendle --jto --ray --drift --kmno --zeta
  --kas --tao --virtual --ai16z --griffain --zerebro
  --swarms --arc --trump --melania --libra --vine
  --jelly --spx --giga --fwog --sigma --mochi --neiro
  --turbo --ponke --tremp --maga --wojak --chad --bera
  --sonic --eclipse --fuel --scroll --linea --zk --strk
  --blast --taiko --metis --gno --fxs --eigen --ezeth
  --hype --aevo --vrtx --meteora --marginfi --solend
  --lifinity --sharky --mkr --weth --wsteth --cbeth
  --reth --sfrxeth --ankr --beth --stmatic --maticx
  --xai --beam --ilv --ket --memecoin --spx6900
  --retardio --kekius --maximus`）でヒント表2405→2485件。
  既に候補提示が出ていた `--orca --mnde --boden --mon
  --fil --eos --prime` は実測で除外した
  （`--orca`→`--format`、`--mnde`→`--mode` 等）。
  いずれも「通貨選択はない」と案内する。
- 設定の不在表2294→2374件（上記80語、両レベル共通の
  `_absent_setting_hint` 経由）。
- enum表625→652件（27件: incubating/germinating/
  sprouting-font→standalone、reforge/rehammer/
  resculpt-existing→modify、foreseen/envisaged/
  envisioned-mode→auto、handbill/poster/placard-
  report→text、jarred/bottled/canned-json→json、
  append-and-pin/append-and-tape/append-and-staple→
  keep-append、wipe/scour/scrub-instructions→replace、
  nix/kibosh/blackball-host-time→forbid、toboggan/
  wheelbarrow/handcart-host-time→relocate）。不在案内も
  追加（kiss/hug/pat/tickle-font、wallet/purse/clutch-
  json、lace/knot/loop/zip-instructions、album/folio/
  binder-host-time）。設定側も同じ語を案内し、gasp でも
  適用箇所は案内する。preserve/retain 系と stab の
  ignore/tolerate は従来どおり名指ししない。
- selector-band／設定 selector_band／輪郭JSON文字列座標
  の通貨単位36件（obols drachmae tetradrachms denarii
  sestertii aurei solidi tremisses sceattas groat
  halfpenny crown noble teston millibit microbit finney
  lovelace stroop planck solana cardano ripple drop mote
  shannon szabo angel quadrantes dupondii folles
  hyperpyra aspers akces mithqals qirats）と、小数＋単位
  （20.5obols 等）への案内。
- 輪郭JSON: 上記80フィールドをトップレベル・項目・
  頂点の各レベルで案内し、kind語12件（popcat fartcoin
  brett manta ethfi ena ondo pendle jto ray drift kmno）
  を type フィールド・配列頂点・onCurve 文字列値の
  3箇所で案内する。
- 受理範囲・診断コード・終了コード・生成バイトは不変。
  正常入力3件（hello／standalone-H／modify hint-H）の
  生成バイトは編集前SHA-256と一致をテストで固定。
  無関係な指定（--bogus、--orca/--mnde の候補提示、
  --format yaml、--mode preserve、--stab-host-time
  ignore/tolerate、--selector-band inf/twenty、設定・
  輪郭の bogus）は素の文面のまま。

## 性能（結果不変）

`outline_input._field_detail` の文字列集合経路を有界
キャッシュ（`functools.lru_cache(maxsize=512)`、内側の
`_field_detail_cached` が frozenset の組を鍵にし、本体は
`_field_detail_uncached`）でメモ化した。純粋関数であり、
同じフィールド集合は頂点・グリフ項目・読み込みをまたいで
繰り返され、編集距離のフォールバックが重い部分だった。
非文字列を含む集合はキャッシュに触れず従来の計算のまま
返し、任意のユーザーフィールドで無制限に育たないよう
上限付きにした。

等価性: 編集前の `_field_detail` の保存コピーとの照合
606ケース（生成した got/required 集合600＋非文字列等6、
各2回呼び出しでキャッシュ経路も含む）で不一致0。
新フィールド80ケースもキャッシュ経路と
`_field_detail_uncached` で不一致0。合計686ケース
不一致0。

実測（中央値、同一プロセス内で旧／新を交互に測定。
並行作業で数値の揺れが大きいため、2巡分を併記する）:

- 繰り返しの頂点＋未知フィールド（bogus）:
  18.45→2.54ms/2000回、2巡目 18.39→2.47ms/2000回。
- 繰り返しのトップ＋未知フィールド（popcat）:
  20.57→2.28ms/2000回、2巡目 20.49→2.21ms/2000回。
- 繰り返しの近似綴り（on_curve）:
  7.19→2.30ms/2000回、2巡目 22.60→2.35ms/2000回。
- 改善なし・悪化ケース: 完全一致の集合は
  1.15→2.30ms/2000回、2巡目 1.21→9.97ms/2000回で
  むしろ遅い（編集距離に進まず、キャッシュ参照の分が
  乗る。2巡目は並行作業の揺れも大きい）。毎回新しい
  一意な集合（bogus<n>）は20.30→24.18ms/2000回、
  2巡目 106.84→203.05ms/2000回でむしろ遅い
  （キャッシュに当たらず追い出しも起きる分）。
  非文字列を含む集合も6.17→7.46ms/2000回、2巡目
  13.96→24.67ms/2000回で遅い（分岐の分）。
  性能保証の宣言ではない。

## テスト

- 新規 `test_compiler174_cli_d.py` 142/142 PASS。
- 編集範囲の限定により、前弾テスト155〜173のヒント
  総数ピン（2405／2294／625）は追随していない。
  統合時に2485／2374／652への追随が必要。
  回帰全体は統合側の担当のため実行していない。

## 変更ファイル

- `truesharp.py`: 未知フラグ表・enum表・`_Parser.error`
  のenum不在分岐・selector-band単位正規表現（2箇所）。
- `cli_config.py`: 不在設定表・enum分岐・selector_band
  単位正規表現（2箇所）。
- `outline_input.py`: 輪郭フィールド集合（トップ・項目・
  頂点＋頂点内側タプル）・kind語集合（3箇所）・文字列
  座標単位正規表現（2箇所）・`_field_detail` メモ化
  （`functools` import追加）。
- `test_compiler174_cli_d.py`（新規）、
  `reports/compiler174-d.md`（本報告）。

## 残課題

- 暗号資産ティッカーの残り（候補提示が出るもの・
  未追加のもの）や単位の単複など、素文面のままの
  未知指定はまだある。
- 前弾テストの件数ピン追随、統合回帰全体・受け入れ・
  draft ZIP・push・統合報告更新・スナップショットは
  コーディネータの担当。
