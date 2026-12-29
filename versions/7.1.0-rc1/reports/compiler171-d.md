# 第百六十九弾（compiler171）系統D報告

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

- 未知フラグ80件追加（通貨コード
  `--aed --afn --ang --aoa --ars --awg --azn --bam
  --bbd --bdt --bgn --bhd --bif --bnd --bob --bsd
  --btn --bwp --byn --bzd --cdf --clf --cop --crc
  --cup --cve --czk --djf --dkk --dop --dzd --etb
  --fjd --fkp --ghs --gip --gnf --gtq --gyd --htg
  --huf --idr --ils --iqd --irr --isk --kes --kgs
  --khr --kmf --kpw --kwd --kyd --kzt --lak --lkr
  --lrd --lsl --lyd --mga --mmk --mnt --mru --mur
  --mvr --mwk --myr --mzn --nad --ngn --nio --npr
  --omr --pab --pen --pgk --pkr --pln --pyg --qar`）
  でヒント表2165→2245件。実オプションのargparse略記
  になる `--all` と、既に候補提示が出ていた
  `--amd --bmd --clp --egp --ern --gmd --hnl --jmd
  --jod --lbp --mad --mdl --mkd --mop --php --ron
  --shp --ves` は実測で除外した。通貨コードは
  「通貨選択はない」と案内する。
- 設定の不在表2054→2134件（上記80語、両レベル共通の
  `_absent_setting_hint` 経由）。
- enum表544→571件（27件: inaugurating/debuting/
  unveiling-font→standalone、recalibrate/realign/
  readjust-existing→modify、postulated/theorized/
  speculated-mode→auto、almanac/yearbook/scrapbook-
  report→text、bundled/encased/crated-json→json、
  append-and-secure/append-and-anchor/append-and-
  tether→keep-append、dislodge/uproot/expunge-
  instructions→replace、quell/subdue/squelch-host-
  time→forbid、tow/heave/portage-host-time→
  relocate）。不在案内も追加（eyeball/admire/spot/
  sight-font、basket/bucket/suitcase-json、glue/
  tape/sew/paste-instructions、journal/chronicle/
  diary-host-time）。設定側も同じ語を案内し、gasp
  でも適用箇所は案内する。preserve/retain 系と
  stab の ignore/tolerate は従来どおり名指ししない。
- selector-band／設定 selector_band／輪郭JSON文字列座標
  の通貨単位36件（francs zlotys forints leva lei
  kunas tolars lati krooni denari soms manats riels
  kyats takas rupees pesos soles guaranis lempiras
  cordobas balboas dongs bahts ringgits rupiahs
  dollars euros yuans wons cents pennies hryvnias
  rials riyals quetzales）と、小数＋単位
  （20.5francs 等）への案内。
- 輪郭JSON: 上記80フィールドをトップレベル・項目・
  頂点の各レベルで案内し、kind語12件（aed afn ang
  aoa ars awg azn bam bbd bdt bgn bhd）を type
  フィールド・配列頂点・onCurve 文字列値の3箇所で
  案内する。
- 受理範囲・診断コード・終了コード・生成バイトは不変。
  正常入力3件（hello／standalone-H／modify hint-H）の
  生成バイトは編集前SHA-256と一致をテストで固定。
  無関係な指定（--bogus、--format yaml、--mode preserve、
  --stab-host-time ignore/tolerate、--selector-band
  inf/twenty、設定・輪郭の bogus）は素の文面のまま。

## 性能（結果不変）

`cli_config._int_hint` の文字列経路を有界キャッシュ
（`functools.lru_cache(maxsize=512)`、内側の
`_int_hint_cached`、本体は `_int_hint_uncached`）で
メモ化した。純粋関数であり、同じ引用綴りは整数設定や
読み込みをまたいで繰り返され、単位の選択肢正規表現が
重い部分だった。非文字列値はキャッシュに触れず従来の
計算のまま返し、任意のユーザー値で無制限に育たない
よう上限付きにした。

等価性: 編集前の `cli_config.py` の保存コピーとの照合
610ケース（単位・接頭辞・区切り・分数等の文字列600＋
非文字列10、各2回呼び出しでキャッシュ経路も含む）で
不一致0。新単位72ケース（36単位×整数・小数）も
キャッシュ経路と `_int_hint_uncached` で不一致0。
合計682ケース不一致0。

実測（中央値、同一プロセス内で旧／新を交互に測定。
並行作業で数値の揺れが大きいため、2巡分を併記する）:

- 繰り返しの単位値（20kobos）:
  193.0→0.22ms/2000回、2巡目 85.2→0.21ms/2000回。
- 繰り返しの未知値（bogusvalue）:
  88.5→0.22ms/2000回、2巡目 93.0→0.21ms/2000回。
- 繰り返しの小数＋単位（20.5kobos）:
  203.3→0.23ms/2000回、2巡目 187.7→0.24ms/2000回。
- 改善なしケース: 毎回新しい一意値（<n>kobos）は
  84.3→83.4ms/2000回、2巡目 84.0→80.2ms/2000回で
  ほぼ改善なし（キャッシュに当たらない分）。非文字列
  （20.5）は0.30→0.44ms/2000回、2巡目
  0.31→0.44ms/2000回でわずかに遅い（分岐の分）。
  性能保証の宣言ではない。

## テスト

- 新規 `test_compiler171_cli_d.py` 139/139 PASS。
- 前弾テスト155〜170のヒント総数ピンを追随
  （2165→2245、2054→2134、544→571）。
  スポット確認として `test_compiler170_cli_d.py`
  141/141 PASS、`test_compiler155_cli_d.py` 90/90 PASS。
  回帰全体は統合側の担当のため実行していない。

## 変更ファイル

- `truesharp.py`: 未知フラグ表・enum表・`_Parser.error`
  のenum不在分岐・selector-band単位正規表現（2箇所）。
- `cli_config.py`: 不在設定表・enum分岐・selector_band
  単位正規表現（2箇所）・`_int_hint` メモ化。
- `outline_input.py`: 輪郭フィールド集合（トップ・項目・
  頂点＋頂点内側タプル）・kind語集合（3箇所）・文字列
  座標単位正規表現（2箇所）。
- `test_compiler171_cli_d.py`（新規）、
  `test_compiler155_cli_d.py`〜`test_compiler170_cli_d.py`
  （件数ピンのみ）、`reports/compiler171-d.md`（本報告）。

## 残課題

- 通貨コードの残り（候補提示が出るもの・未追加のもの）
  や単位の複数形など、素文面のままの未知指定はまだある。
- 統合回帰全体・受け入れ・draft ZIP・push・統合報告
  更新・スナップショットはコーディネータの担当。
