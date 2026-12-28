# compiler166 系統D報告（診断・CLI使い勝手と性能）

beta2保守モード。能動的FAIL掘りはしていない。版番号・
仕様・診断コード・受理範囲・終了コード契約・生成バイトは
変更していない。触ったのは `truesharp.py`（未知フラグ表・
enum表・`_Parser.error` のenum分岐・selector-band単位・
`_glyph_name_suggestions` の `facts()`／`score()`／候補
走査）、`cli_config.py`（不在設定表・enum分岐・
`_int_hint` 単位）、`outline_input.py`（上位/項目/頂点の
余分フィールド・kind語・文字列座標単位）、新規
`test_compiler166_cli_d.py`、前弾までのテスト
`test_compiler165_cli_d.py`〜`test_compiler155_cli_d.py`
のヒント総数ピン（1765→1845、不在設定1654→1734、enumは
158〜165のみ409→436。本弾の追加でそのままでは落ちるためで、
期待緩和ではない）、本報告のみ（`diag_catalog.py`・
`examples/`・`docs/` は触っていない）。push・ZIP・統合
回帰はしていない。

## 診断・CLIヒント拡充

実測で素の文面を確認したもののみ追加した。無内容な
ヒント（「there is no X」だけ）は追加していない。
CLI未知フラグ候補85件は編集前に実CLIで確認し、
--he-il は --help、--ti-et は --quiet への誤った
did-you-mean だったため除外して80件に絞り、残り80件は
全件が素の `unrecognized arguments` で、設定・輪郭でも
素の文面だった。enum候補は編集前にCLI・設定の両方で
確認し、既に正しい案内が出ていたもの（virgin-font・
pristine-font・rework-existing・inspect-font・
examine-font・audit-font・review-font・tree-json・
object-json・list-json・array-json・keep-then-append・
supersede-instructions・merge-instructions・
combine-instructions・unify-instructions・
blend-instructions・veto-host-time・disallow-host-time・
prevent-host-time・shift-host-time・displace-host-time・
transfer-host-time・data-json・save-and-append等）は
除外して差し替え、残りは全件が素の選択肢列挙だった
（gaspでも素の文面）。単位36件は整数形・小数形とも
CLI・設定・輪郭の3か所で素の文面だった。輪郭
フィールドは上位・項目・頂点とも素の文面だった。

- CLI未知フラグ80件（ヒント表1765→1845件を実測）:
  ロケールコード語80件
  （--en-us/--en-gb/--ja-jp/--ko-kr/--zh-cn/--zh-tw/
  --ar-eg/--ar-sa/--ur-pk/--fa-ir/--hi-in/--bn-in/
  --ta-in/--te-in/--kn-in/--ml-in/--gu-in/--pa-in/
  --mr-in/--my-mm/--km-kh/--th-th/--vi-vn/--id-id/
  --ms-my/--es-es/--es-mx/--it-it/--pt-pt/--pt-br/
  --nl-nl/--ru-ru/--uk-ua/--bg-bg/--sr-rs/--hr-hr/
  --sl-si/--cs-cz/--sk-sk/--hu-hu/--tr-tr/--am-et/
  --so-so/--ha-ng/--yo-ng/--ig-ng/--sw-ke/--zu-za/
  --xh-za/--af-za/--eu-es/--ca-es/--gl-es/--cy-gb/
  --ga-ie/--is-is/--et-ee/--lv-lv/--lt-lt/--fi-fi/
  --sv-se/--da-dk/--nb-no/--nn-no/--fo-fo/--mt-mt/
  --sq-al/--kk-kz/--ky-kg/--tg-tj/--uz-uz/--tk-tm/
  --az-az/--tt-ru/--fil-ph/--el-gr/--pl-pl/--ro-ro/
  --de-de/--fr-fr）。
  各ヒントは代替先（ロケール選択なしでグリフはソースで
  宣言）まで名指しする。
- enum（enum表409→436件を実測）: --profile
  initial-font/newborn-font/seed-font→standalone、
  overhaul-existing/retool-existing/renovate-existing
  →modify、inferred-mode/deduced-mode/detected-mode
  →auto、look-font/watch-font/observe-font/preview-font
  は区別を名指し。--format paragraph-report/
  document-report/story-report→text、nested-json/
  field-json/schema-json→json、sequence-json/
  frame-json/segment-jsonはそのフレーミングがない旨。
  --mode append-and-preserve/preserve-then-append/
  guard-and-append→keep-append、
  swap-out-instructions/exchange-instructions/
  eject-instructions→replace、
  link-instructions/connect-instructions/
  attach-instructions/bind-instructionsは両モードを
  名指し（preserve/retainは従来どおり無名）。
  --stab-host-time deny-host-time/decline-host-time/
  shun-host-time→forbid、convey-host-time/
  deliver-host-time/dispatch-host-time→relocate、
  track-host-time/observe-host-time/watch-host-timeは
  log-onlyモードがない旨（ignore/tolerateは従来どおり
  無名）。
- --selector-band: 貨幣・質量・長さ単位36件
  （guilder/peseta/lira/tetradrachm/aureus/sestertius/
  quadrans/dupondius/follis/hyperpyron/asper/akce/
  piastre/sequin/doubloon/escudo/ruble/kopek/groschen/
  kreuzer/heller/pfennig/farthing/guinea/shilling/
  sovereign/mithqal/dirham/dinar/qirat/ratl/farsakh/
  klafter/toise/vara/legua）は単位を名指し（数値は
  提案し返さない）、小数＋同単位（20.5guilder/
  20.5sovereign/20.5legua等）は修正形を名指し。
- 設定TOML: 上記80件を両階層（不在設定表
  1654→1734件を実測）、enum同上（gaspの
  append-and-preserve・swap-out-instructions・
  link-instructions含む）、引用selector_bandの
  単位・小数＋単位。
- 輪郭JSON: 上位・項目でロケールコード80件、頂点で
  同80件（余分フィールド集合と名指し候補タプルの
  両方へ追加）、kind語12件（en-us/ja-jp/ko-kr/zh-cn/
  ar-eg/hi-in/bn-in/ta-in/th-th/vi-vn/id-id/fr-fr。
  type欄・配列頂点・onCurve文字列値の3か所）、文字列
  座標の単位・小数＋単位。コードはTH070のまま。
- 素文面のまま残したもの（既存ピン）: --bogus、
  --format yaml、--mode preserve、--stab-host-time
  ignore/tolerate、--selector-band inf/twenty、
  設定・輪郭のbogus。

## 性能（結果不変、実測のみ・保証宣言ではない）

- `_glyph_name_suggestions` のペア走査
  （truesharp.py）: `facts()` のカウントを
  (items, counter) の入れ子で持ち、ペアごとに
  `len(items)` と `min()` 2回と長さの和を読み直して
  いたのを、itemsタプル・counter・異なる文字数を
  factsタプルへ平坦に載せ、`score()` で短い方の
  長さと合計を1回だけ読む形にした。あわせて候補
  走査はmissing側factsを名前辞書引きではなく
  候補インデックスで引き、extra側factsを内側
  ループの外へ出した。カウント・境界比較・スコア・
  閾値・提案は不変である。
  等価性は旧アルゴリズム対出荷形でランダム500件
  （ignored/missingの各リスト、空名・区切り文字のみの
  名前・重複名・数字・非ASCII数字・区切り文字・
  casefoldで伸びる名前（ß/ﬁ/İ/Straße等）・繰り返し
  文字・非ASCII名含む）と境界・大きいケース30件
  （空、片側空、完全一致、case/区切り文字のみの差、
  数字のみの差、非ASCII数字のみの差、上付き数字の
  差、両側の同点、短い名前、区切り文字のみ対空、
  ß対ss・ﬁ対fi・Straße対strasse・İ対i̇、
  大リストガードの両側）で提案全体を比較し不一致0
  （合計530ケース）。
  実測（旧→新、μs/回、中央値／最小値、旧実装を
  同一プロセスで再構成して交互測定15回、timeit）:
  - 類似名100×100:
    18341.3/15324.7 → 15857.1/12898.5
  - 非類似名100×100:
    14939.3/14021.4 → 11279.7/10878.9
  - 数字入り100×100:
    74967.6/53104.9 → 69060.5/49186.0
  - 小さい10×10: 318.9/310.3 → 285.1/279.6
  - 大リスト5000×5000（factsを通らない経路）:
    7046.8/4419.3 → 7169.2/4286.3
    （中央値は悪化・最小値は改善で、改善なしと
    正直に記録する）
  - 空: 2.06/1.98 → 2.07/1.99（同上、改善なし）
  ペア走査が主コストのケースでは中央値・最小値とも
  改善した。大リスト・空のケースでは改善はない。

## テスト

- 新規 `test_compiler166_cli_d.py` 単独実行
  **140/140 PASS**（正常入力3件の生成バイトは
  編集前SHA-256と一致を固定。hello 9d264320…、
  standalone-H ef754e1d…、modify hint-H a44655de…）。
- 既存関連を単独実行し全PASS:
  test_cli 60/60、test_outline_cli 38/38、
  compiler165_cli_d 140/140、164 140/140、163 140/140、
  162 103/103、161 105/105、160 92/92、159 90/90、
  158 91/91、157 94/94、156 96/96、155 90/90。
- 統合回帰・受け入れは系統Dで実行していない
  （統合側の担当）。
