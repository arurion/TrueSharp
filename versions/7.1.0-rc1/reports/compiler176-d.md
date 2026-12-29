# 第百七十四弾（compiler176）系統D報告

beta2保守モード「より良くなる方向」。能動的FAIL掘りは
していない。版番号は7.1.0-beta2のまま。
GA・凍結・完了・性能保証の宣言ではない。
統合（回帰全体・ZIP・push）はしていない。
`diag_catalog.py`／examples／docs は編集していない
（並行系統との競合回避のため、編集は `truesharp.py`／
`cli_config.py`／`outline_input.py` のヒント表・
正規表現・局所関数と新規テスト・本報告に限定）。

## 診断・CLI使い勝手

CLI・設定・輪郭JSONの未知指定への具体ヒントを拡充した。
追加したものは全て、編集前に実測で素の文面
（CLIは `unrecognized arguments`／素の invalid choice／
素の selector-band 文面、設定は素の allowed 一覧／素の
must-be-one-of、輪郭JSONは素の TH070）を確認したもののみ。

- 未知フラグ80件追加（暗号資産ティッカーの続き
  `--yneth --ynlsde --pufeth --ebtc --solvbtc --gearbox
  --gear --ageur --lista --venus --xvs --alpaca --bifi
  --aura --fpis --temple --ohm --klima --torn --railgun
  --rail --aztec --penumbra --namada --nam --aleo --zen
  --rvn --dgb --vtc --grs --nmc --ppc --xpm --ftc --rdd
  --sys --strax --ark --xrd --kda --erg --core --fuse
  --glmr --movr --astr --aca --kar --bnc --khala --ogn
  --clv --para --ztg --intr --kint --air --lfnt
  --phoenix --openbook --srm --step --cope --fida --shdw
  --honey --natix --wxm --slc --gst --media --prtcl
  --morpho --moonwell --well --seamless --seam --extra
  --alb`）でヒント表2565→2645件。
  既に候補提示が出ていた `--rose --met --mobile --ooe
  --forest --orca --mnde --mew --goat --fil --eos --lpt`
  と、頂点レベルで既にペン／幾何ヒントが出ていた
  `--angle` は実測で除外した
  （`--rose`→`--verbose`、`--orca`→`--format` 等）。
  いずれも「通貨選択はない」と案内する。
- 設定の不在表2454→2534件（上記80語、両レベル共通の
  `_absent_setting_hint` 経由）。
- enum表679→706件（27件: rooting/leafing/flowering-
  font→standalone、recarve/reengrave/rechisel-
  existing→modify、prophesied/augured/expected-mode→
  auto、herald/tribune/courier-report→text、casked/
  kegged/barrelled-json→json、append-and-nail/append-
  and-clip/append-and-hook→keep-append、mop/vacuum/
  launder-instructions→replace、repel/repudiate/
  ostracize-host-time→forbid、sleigh/pram/buggy-host-
  time→relocate）。不在案内も追加（embrace/caress/
  stroke/pet-font、tacklebox/shoebox/hatbox-json、
  embroider/quilt/macrame/applique-instructions、safe/
  locker/drawer-host-time）。設定側も同じ語を案内し、
  gasp でも適用箇所は案内する。候補提示が出ていた
  germinating-font、refashion/rework/revamp/reshape/
  retool/refit/overhaul/recondition/renovate/
  rejuvenate/repair/mend-existing、divined/presumed/
  supposed-mode、journal/ledger/digest/almanac/yearbook-
  report、boxed/bagged/sacked-json、append-and-bolt/
  append-and-weld/append-and-clamp、sweep-instructions、
  rebuff/shun/exile-host-time、sled/cart-host-time と、
  既にヒントが出ていた satchel/knapsack/rucksack/
  backpack/briefcase/suitcase/toolbox/lunchbox/parcel/
  package/crate/hamper/basket/bucket-json、knit/sew/
  stitch/weave-instructions は実測で除外した。
  preserve/retain 系と stab の ignore/tolerate は
  従来どおり名指ししない。
- selector-band／設定 selector_band／輪郭JSON文字列座標
  の通貨単位36件（bezant nomisma tetarteron trachy
  miliarense nummus semis triens sextans uncia
  antoninianus argenteus croeseid denier gros blanc
  liard maille obole ryal merk bodle plack bawbee
  turner fiorino ducato soldo denaro quattrino baiocco
  paolo giulio testone real doblon）と、小数＋
  単位（20.5bezant 等）への案内。既にヒントが出ていた
  follis quadrans groschen tola tael sen rin は実測で
  除外した。
- 輪郭JSON: 上記80フィールドをトップレベル・項目・
  頂点の各レベルで案内し、kind語12件（yneth ynlsde
  pufeth ebtc solvbtc gearbox gear ageur lista venus
  xvs alpaca）を type フィールド・配列頂点・onCurve
  文字列値の3箇所で案内する。
- 受理範囲・診断コード・終了コード・生成バイトは不変。
  正常入力3件（hello／standalone-H／modify hint-H）の
  生成バイトは編集前SHA-256と一致をテストで固定。
  無関係な指定（--bogus、--rose/--orca の候補提示、
  --format yaml、--mode preserve、--stab-host-time
  ignore/tolerate、--selector-band inf/twenty、設定・
  輪郭の bogus）は素の文面のまま。

## 性能（結果不変）

`truesharp._glyph_name_suggestions` を、両側とも
256件以下・各128文字以下の文字列名リスト／タプルで
合計16384文字以下の場合に限り有界キャッシュ
（`functools.lru_cache(maxsize=512)`、内側の
`_glyph_name_suggestions_cached` が名前タプルの組を
鍵にし、本体は `_glyph_name_suggestions_uncached`）
でメモ化した。純粋関数であり、同じ ignored／missing
の組はJSON要約・テキスト注記・同じ輪郭の再読み込みを
またいで繰り返され、候補ペア走査と difflib の ratio
が重い部分だった。キャッシュには不変の三つ組
（ignored／missing／match）だけを保持し、呼び出し
ごとに新しい dict を組み立て直すので、返した提案を
呼び出し側が書き換えても後の呼び出しは汚れない。
それ以外の形（ジェネレータ等の反復可能体、257件以上、
129文字以上の名前、非文字列）はキャッシュに触れず
従来の計算のまま返し、任意のユーザー名で無制限に
育たないよう上限付きにした。

等価性: 編集前の `_glyph_name_suggestions` の保存
結果との照合392ケース（生成した名前リスト380＋
空・重複・数字違い・120×120・300×300・長名等12、
各2回呼び出しでキャッシュ経路も含む）で不一致0。
新ティッカー名160ケースもキャッシュ経路と
`_glyph_name_suggestions_uncached` で不一致0。
合計552ケース不一致0。返値の書き換えが後の呼び出し
に影響しないこともテストで固定した。

実測（中央値、同一プロセス内で旧／新を交互に測定。
並行作業で数値の揺れが大きいため、2巡分を併記する）:

- 繰り返しの32×32名前リスト（類似綴り30組＋
  case/separator 2組）:
  604.68→0.38ms/20回、2巡目 502.64→0.39ms/20回。
- 繰り返しの小さいリスト（spcae／space）:
  76.84→1.40ms/500回、2巡目 19.73→1.26ms/500回
  （旧側の揺れが大きい）。
- 改善なし・悪化ケース: 毎回新しい一意な8×8リスト
  は115.97→120.25ms/200回でむしろ遅い
  （キャッシュに当たらず、鍵構築と追い出しの分が
  乗る）。上限超えの300×300リストは
  16.55→76.57ms/20回、2巡目 21.90→15.13ms/20回で、
  素の計算のままのため本来は同等のはずだが、測定値
  の揺れが大きく結論は出ない。129文字超の長名も
  91.31→87.95ms/200回、2巡目 83.66→84.86ms/200回で
  ほぼ同等（素の計算のまま）。空リストは
  5.65→3.54ms/2000回、2巡目 5.07→3.91ms/2000回。
  性能保証の宣言ではない。

## テスト

- 新規 `test_compiler176_cli_d.py` 144/144 PASS。
- 編集範囲の限定により、旧テストのヒント総数ピンは
  追随していない。統合時に追随が必要な箇所:
  `test_compiler155_cli_d.py`〜`test_compiler175_cli_d.py`
  （21ファイル）のヒント表2565→2645と不在表
  2454→2534、および `test_compiler158_cli_d.py`〜
  `test_compiler175_cli_d.py`（18ファイル）の enum表
  679→706（155〜157には enum総数ピンはない）。
  回帰全体は統合側の担当のため実行していない。

## 変更ファイル

- `truesharp.py`: 未知フラグ表・enum表・`_Parser.error`
  のenum不在分岐・selector-band単位正規表現（2箇所）・
  `_glyph_name_suggestions` メモ化
  （本体を `_glyph_name_suggestions_uncached` に改名）。
- `cli_config.py`: 不在設定表・enum分岐・selector_band
  単位正規表現（2箇所）。
- `outline_input.py`: 輪郭フィールド集合（トップ・項目・
  頂点＋頂点内側タプル）・kind語集合（3箇所）・文字列
  座標単位正規表現（2箇所）。
- `test_compiler176_cli_d.py`（新規）、
  `reports/compiler176-d.md`（本報告）。

## 残課題

- 暗号資産ティッカーの残り（候補提示が出るもの・
  未追加のもの）や単位の単複など、素文面のままの
  未知指定はまだある。
- 旧テストの件数ピン追随、統合回帰全体・受け入れ・
  draft ZIP・push・統合報告更新・スナップショットは
  コーディネータの担当。
