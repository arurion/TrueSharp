# 第百六十八弾（compiler170）系統D報告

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

- 未知フラグ80件追加（残りの言語コード61件
  `--aa --ab --ak --av --ay --da --dv --eo --fa --ff
  --fy --gv --ha --hi --ho --hy --hz --ia --ig --ii
  --ik --iu --jv --ka --kj --kk --kl --ks --ku --kv
  --lg --ln --lo --mi --nb --nd --nn --nv --ny --oc
  --oj --or --os --pi --rm --rn --sq --sw --ta --te
  --ti --ts --ty --ur --vo --wa --wo --xh --yi --yo
  --zu` ＋主要通貨コード19件
  `--usd --eur --jpy --gbp --aud --cad --chf --cny
  --hkd --nzd --sek --krw --sgd --nok --mxn --inr
  --rub --brl --zar`）でヒント表2085→2165件。
  実オプションのargparse略記・曖昧接頭辞になる
  `--ch --co --fo --he --li --no --qu --se --st --ve`
  と、既に候補提示が出ていた `--ce --el --ie` は
  実測で除外した。言語コードは「言語選択はない」、
  通貨コードは「通貨選択はない」と案内する。
- 設定の不在表1974→2054件（上記80語、両レベル共通の
  `_absent_setting_hint` 経由）。
- enum表517→544件（27件: establishing/instituting/
  commencing-font→standalone、retrofit/recondition/
  repurpose-existing→modify、guessed/estimating/
  approximating-mode→auto、annals/digest/ledger-
  report→text、wrapped/packaged/sleeved-json→json、
  append-and-grip/grip-then-append/append-and-
  clutch→keep-append、exile/deport/remove-
  instructions→replace、crush/squash/smother-
  host-time→forbid、wheel/roll/trundle-host-time→
  relocate）。不在案内も追加（peep/ogle/gape/leer-
  font、pouch/duffel/rucksack-json、buckle/staple/
  screw/nail-instructions、recount/examine/peruse-
  host-time）。設定側も同じ語を案内し、gasp でも
  適用箇所は案内する。preserve/retain 系と stab の
  ignore/tolerate は従来どおり名指ししない。
- selector-band／設定 selector_band／輪郭JSON文字列座標
  の通貨単位36件（chhertum iraimbilanja avo avos
  qirsh millieme chon kopeyka grosze agorot qindarka
  dena lepta lepton fening stotinki centavos centimos
  centimes paisas satangs fillers lipe pare tetrebi
  qapiks lumas dirams pyas fens jeons kopiykas
  chetrums centesimos halalas kobos）と、小数＋単位
  （20.5chhertum 等）への案内。
- 輪郭JSON: 上記80フィールドをトップレベル・項目・
  頂点の各レベルで案内し、kind語12件（aa ab ak av
  ay da dv eo fa ff fy gv）を type フィールド・配列
  頂点・onCurve 文字列値の3箇所で案内する。
- 受理範囲・診断コード・終了コード・生成バイトは不変。
  正常入力3件（hello／standalone-H／modify hint-H）の
  生成バイトは編集前SHA-256と一致をテストで固定。
  無関係な指定（--bogus、--format yaml、--mode preserve、
  --stab-host-time ignore/tolerate、--selector-band
  inf/twenty、設定・輪郭の bogus）は素の文面のまま。

## 性能（結果不変）

`cli_config._choice_hint` を有界キャッシュ
（`functools.lru_cache(maxsize=512)`、内側の
`_choice_hint_cached`）でメモ化した。純粋関数であり、
選択肢タプルはテーブルや読み込みをまたいで繰り返され、
編集距離（difflib）フォールバックが重い部分だった。
非文字列値はキャッシュに触れず素の文面のまま返し、
任意のユーザー値で無制限に育たないよう上限付きにした。

等価性: 旧アルゴリズムとの照合633ケース
（近似・大文字・区切り・接頭辞の値600＋非文字列6＋
list形式の選択肢27、各2回呼び出しでキャッシュ経路も
含む）で不一致0。

実測（中央値、同一プロセス内で旧／新を交互に測定。
並行作業で数値の揺れが大きいため、2巡分を併記する）:

- 繰り返しの未知値（bogusvalue、選択肢3件）:
  184.9→0.42ms/2000回、2巡目 187.6→0.44ms/2000回。
- 繰り返しの近似値（standalon、接頭辞経路）:
  3.84→0.41ms/2000回、2巡目 10.88→0.42ms/2000回。
- 改善なしケース: 毎回新しい一意値は
  108.0→110.0ms/2000回、2巡目 175.3→174.9ms/2000回
  で改善なし（キャッシュに当たらない分）。非文字列は
  0.23→0.21ms/2000回、2巡目 0.22→0.22ms/2000回で
  ほぼ不変。性能保証の宣言ではない。

## テスト

- 新規 `test_compiler170_cli_d.py` 141/141 PASS。
- 前弾テスト155〜169のヒント総数ピンを追随
  （2085→2165、1974→2054、517→544）。
  スポット確認として `test_compiler169_cli_d.py`
  141/141 PASS、`test_compiler155_cli_d.py` 90/90 PASS。
  回帰全体は統合側の担当のため実行していない。
