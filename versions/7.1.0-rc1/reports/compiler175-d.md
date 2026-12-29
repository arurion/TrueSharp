# 第百七十三弾（compiler175）系統D報告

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
  `--slerf --myro --samo --wen --sloth --michi --bome
  --billy --mini --aixbt --vvaifu --alch --cookie
  --eliza --sekoia --nos --geod --dimo --peaq --degen
  --lisk --puffer --rseth --swell --sweth --karak
  --babylon --bbn --lombard --lbtc --solv --orderly
  --bluefin --perp --gns --kwenta --synthetix
  --rabbitx --ssv --diva --obol --swise --mpl
  --centrifuge --goldfinch --gfi --truefi --tru
  --polytrade --hifi --propy --landshare --clearpool
  --cpool --pixels --pixel --bigtime --xpla --wemix
  --myria --uos --ghst --pyr --sidus --atlas --polis
  --aurory --aury --genopets --gene --walken --wlkn
  --sweat --looks --x2y2 --sudoswap --sudo --bend
  --nftfi --paraspace`）でヒント表2485→2565件。
  既に候補提示が出ていた `--zora --kelp --rio --ron
  --moxie --mog --rats --fractal --nodle --joe --qi
  --everrise` と、既にヒントが出ていた `--gala --sand
  --mana --bitmap --threshold --atom --dot --avax
  --cake --cfg` は実測で除外した
  （`--zora`→`--format`、`--kelp`→`--help` 等）。
  いずれも「通貨選択はない」と案内する。
- 設定の不在表2374→2454件（上記80語、両レベル共通の
  `_absent_setting_hint` 経由）。
- enum表652→679件（27件: hatching/budding/
  blossoming-font→standalone、recast/remake/rebuild-
  existing→modify、predicted/forecast/foretold-mode→
  auto、broadsheet/tabloid/notebook-report→text、
  tubbed/potted/vatted-json→json、append-and-glue/
  append-and-paste/append-and-screw→keep-append、
  rinse/sponge/hose-instructions→replace、boycott/
  spurn/snub-host-time→forbid、dolly/trolley/wagon-
  host-time→relocate）。不在案内も追加（cuddle/
  snuggle/nuzzle/smooch-font、daypack/portmanteau/
  carryall-json、plait/crochet/darn/hem-instructions、
  vault/cabinet/strongbox-host-time）。設定側も同じ語を
  案内し、gasp でも適用箇所は案内する。候補提示が
  出ていた remodel/refurbish-existing、projected/
  anticipated-mode、leaflet/pamphlet/flyer/gazette/
  bulletin-report、crated-json、append-and-rivet、
  flush-instructions、veto/banish/outlaw-host-time は
  実測で除外した。preserve/retain 系と stab の
  ignore/tolerate は従来どおり名指ししない。
- selector-band／設定 selector_band／輪郭JSON文字列座標
  の通貨単位36件（tremissis sceat daric siglos
  cistophorus victoriatus quinarius semissis siliqua
  miliaresion histamenon aspron basilicon stavraton
  tornese gigliato carlino augustalis genovino
  zecchino scudo doppia pistole napoleon marengo
  vreneli krugerrand britannia libertad onza condor
  talents shekels staters drachmas gerahs）と、小数＋
  単位（20.5tremissis 等）への案内。
- 輪郭JSON: 上記80フィールドをトップレベル・項目・
  頂点の各レベルで案内し、kind語12件（slerf myro samo
  wen sloth michi bome billy mini aixbt vvaifu alch）
  を type フィールド・配列頂点・onCurve 文字列値の
  3箇所で案内する。
- 受理範囲・診断コード・終了コード・生成バイトは不変。
  正常入力3件（hello／standalone-H／modify hint-H）の
  生成バイトは編集前SHA-256と一致をテストで固定。
  無関係な指定（--bogus、--zora/--kelp の候補提示、
  --format yaml、--mode preserve、--stab-host-time
  ignore/tolerate、--selector-band inf/twenty、設定・
  輪郭の bogus）は素の文面のまま。

## 性能（結果不変）

`outline_input._vertex_detail` を、x/y/onCurve の
ちょうど3フィールドで値が素のスカラー
（str/int/float/bool/None の正確な型、短い文字列、
小さい整数）の頂点に限り有界キャッシュ
（`functools.lru_cache(maxsize=512)`、内側の
`_vertex_detail_cached` が型と値の組を鍵にし、本体は
`_vertex_detail_uncached`）でメモ化した。純粋関数で
あり、同じ誤った頂点（単位付き文字列座標、kind語の
onCurve）はグリフ・輪郭・読み込みをまたいで繰り返
され、単位の正規表現と kind語の走査が重い部分だった。
鍵に型を含めるので 1／True／1.0 は区別され、float は
repr で鍵にするので -0.0 と 0.0 も区別される。それ
以外の形（余分なフィールド、リスト値、サブクラス、
長い文字列、大きい整数）はキャッシュに触れず従来の
計算のまま返し、任意のユーザー頂点で無制限に育た
ないよう上限付きにした。

等価性: 編集前の `_vertex_detail` の保存コピーとの
照合618ケース（生成したスカラー頂点600＋型区別・
形の違い等18、各2回呼び出しでキャッシュ経路も含む）
で不一致0。新フィールド／kind語160ケースも
キャッシュ経路と `_vertex_detail_uncached` で不一致0。
合計778ケース不一致0。

実測（中央値、同一プロセス内で旧／新を交互に測定。
並行作業で数値の揺れが大きいため、2巡分を併記する）:

- 繰り返しの文字列単位座標（x="20obols"）:
  29.58→2.76ms/2000回、2巡目 77.91→2.78ms/2000回。
- 繰り返しの kind語 onCurve（"popcat"）:
  10.80→2.88ms/2000回、2巡目 10.65→2.93ms/2000回。
- 改善なし・悪化ケース: 正常な頂点は
  1.57→2.72ms/2000回、2巡目 1.51→2.69ms/2000回で
  むしろ遅い（重い経路に進まず、鍵構築とキャッシュ
  参照の分が乗る）。毎回新しい一意な文字列座標
  （"<i>obols"）は63.68→63.10ms/2000回、2巡目
  28.26→85.83ms/2000回で、2巡目はむしろ遅い
  （キャッシュに当たらず追い出しも起きる分。旧側の
  揺れも大きい）。余分なフィールドのある頂点は
  99.56→104.16ms/2000回、2巡目 219.56→211.50ms/
  2000回でほぼ同等（素の計算のまま。揺れが大きい）。
  リスト座標も3.31→3.64ms/2000回、2巡目
  2.36→3.45ms/2000回で遅い（分岐の分）。
  性能保証の宣言ではない。

## テスト

- 新規 `test_compiler175_cli_d.py` 142/142 PASS。
- 編集範囲の限定により、旧テストのヒント総数ピンは
  追随していない。統合時に追随が必要な箇所:
  `test_compiler155_cli_d.py`〜`test_compiler174_cli_d.py`
  （20ファイル）のヒント表2485→2565と不在表
  2374→2454、および `test_compiler158_cli_d.py`〜
  `test_compiler174_cli_d.py`（17ファイル）の enum表
  652→679（155〜157には enum総数ピンはない）。
  回帰全体は統合側の担当のため実行していない。

## 変更ファイル

- `truesharp.py`: 未知フラグ表・enum表・`_Parser.error`
  のenum不在分岐・selector-band単位正規表現（2箇所）。
- `cli_config.py`: 不在設定表・enum分岐・selector_band
  単位正規表現（2箇所）。
- `outline_input.py`: 輪郭フィールド集合（トップ・項目・
  頂点＋頂点内側タプル）・kind語集合（3箇所）・文字列
  座標単位正規表現（2箇所）・`_vertex_detail` メモ化
  （本体を `_vertex_detail_uncached` に改名）。
- `test_compiler175_cli_d.py`（新規）、
  `reports/compiler175-d.md`（本報告）。

## 残課題

- 暗号資産ティッカーの残り（候補提示が出るもの・
  未追加のもの）や単位の単複など、素文面のままの
  未知指定はまだある。
- 旧テストの件数ピン追随、統合回帰全体・受け入れ・
  draft ZIP・push・統合報告更新・スナップショットは
  コーディネータの担当。
