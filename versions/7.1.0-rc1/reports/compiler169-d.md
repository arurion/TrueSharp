# 第百六十七弾（compiler169）系統D報告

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

- 未知フラグ80件追加（残りの国コード語＋予約・旧コード
  `--aq --bi --bj --bl --bn --bq --bv --cd --cf --ci --cv
  --cx --eh --fj --fm --gf --gm --gn --gp --gq --gs --gw
  --hm --id --io --ki --km --kp --lr --ly --mf --mg --mh
  --mq --ms --mu --mv --mw --nc --nf --nr --nu --pf --pg
  --pm --pn --pw --re --rw --sb --sc --sh --sl --ss --tf
  --tg --tk --tl --to --tv --vu --wf --ws --yt --za --uk
  --eu --su --tp --yu --cs --dd --fx --an --zr --bu --hv
  --rh --nt --pc`）でヒント表2005→2085件。
  実オプションのargparse略記・曖昧接頭辞になる
  `--al --au --ch --co --fo --in --li --mo --no --pr
  --se --st --ve` と、既に候補提示が出ていた
  `--cc --ck --ec --ie --me` は実測で除外した。
- 設定の不在表1894→1974件（上記80語、両レベル共通の
  `_absent_setting_hint` 経由）。
- enum表490→517件（27件: founding/originating/nascent-
  font→standalone、refashion/reshape/reconfigure-
  existing→modify、reckoned/deemed/judged-mode→auto、
  bulletin/gazette/newsletter-report→text、sheathed/
  cased/boxed-json→json、append-and-carry/carry-then-
  append/escort-and-append→keep-append、unseat/dethrone/
  depose-instructions→replace、quash/stifle/muzzle-
  host-time→forbid、cart/tote/lug-host-time→relocate）。
  不在案内も追加（glimpse/blink/wink/gawk-font、
  satchel/valise/hamper-json、clasp/latch/hook/pin-
  instructions、survey/census/inventory-host-time）。
  設定側も同じ語を案内し、gasp でも適用箇所は案内する。
  preserve/retain 系と stab の ignore/tolerate は
  従来どおり名指ししない。
- selector-band／設定 selector_band／輪郭JSON文字列座標
  の通貨単位36件（grosz pesewa tambala ngwee thebe
  lisente butut khoums millime kurus qapik luma tiyn
  tiyin diram pul pya att hao xu fen jiao jeon mongo
  kopiyka chetrum centesimo ban halala fils baisa kobo
  senti santim penni santims）と、小数＋単位
  （20.5grosz 等）への案内。
- 輪郭JSON: 上記80フィールドをトップレベル・項目・
  頂点の各レベルで案内し、kind語12件（aq bi bj bl bn
  bq bv cd cf ci cv cx）を type フィールド・配列頂点・
  onCurve 文字列値の3箇所で案内する。なお `id` は項目
  レベルでは従来から glyph metadata の案内が出ていた
  ため、その文面のまま（テストで明記）。
- 受理範囲・診断コード・終了コード・生成バイトは不変。
  正常入力3件（hello／standalone-H／modify hint-H）の
  生成バイトは編集前SHA-256と一致をテストで固定。
  無関係な指定（--bogus、--format yaml、--mode preserve、
  --stab-host-time ignore/tolerate、--selector-band
  inf/twenty、設定・輪郭の bogus）は素の文面のまま。

## 性能（結果不変）

`cli_config._normalized_key` を有界キャッシュ
（`functools.lru_cache(maxsize=512)`）でメモ化した。
純粋関数であり、`_unknown` が未知キーエラーのたびに
許可名すべてを再正規化していた（許可名はテーブルや
読み込みをまたいで繰り返される）。任意のユーザーキーで
無制限に育たないよう上限付きにした。

等価性: 旧アルゴリズムとの照合615ケース
（ランダムな camelCase／大文字／区切り／数字／空白
キー600＋境界15、各2回呼び出しでキャッシュ経路も
含む）で不一致0。`_unknown` の文面も参照正規化で
組み立てた文面と200ケースで不一致0。

実測（中央値、同一プロセス内で旧／新を交互に測定。
並行作業で数値の揺れが大きいため、2巡目の値を主とし
正直に併記する）:

- 未知キーエラー（許可20名、boguskey）:
  428.6→379.1ms/2000回、2巡目 304.6→205.9ms/2000回。
- 正規化のみ（許可20名×2000回）: 99.9→3.2ms。
- 改善なしケース: alias 経路（正規化を経ない未知キー）
  は15.5→15.5ms/2000回で改善なし。毎回新しい一意キー
  2000件×20回は101.9→120.8msとむしろ遅い
  （キャッシュに当たらない分）。性能保証の宣言ではない。

## テスト

- 新規 `test_compiler169_cli_d.py` 141/141 PASS。
- 前弾テスト155〜168のヒント総数ピンを追随
  （2005→2085、1894→1974、490→517）。
  スポット確認として `test_compiler168_cli_d.py`
  140/140 PASS、`test_compiler155_cli_d.py` 90/90 PASS。
  回帰全体は統合側の担当のため実行していない。
