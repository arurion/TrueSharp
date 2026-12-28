# compiler156 系統D報告（診断・CLI使い勝手と性能）

beta2保守モード。能動的FAIL掘りはしていない。版番号・
仕様・診断コード・受理範囲・終了コード契約・生成バイトは
変更していない。触ったのは `truesharp.py`（未知フラグ表・
enum表・`_Parser.error` のenum分岐・selector-band単位・
`_reference_counts`）、`cli_config.py`（不在設定表・
enum分岐・`_int_hint` 単位）、`outline_input.py`
（上位/項目/頂点の余分フィールド・kind語・文字列座標
単位）、新規 `test_compiler156_cli_d.py`、前弾テスト
`test_compiler155_cli_d.py` のヒント総数ピン2件
（965→1045、854→934。本弾の追加でそのままでは落ちる
ため）、本報告のみ（`diag_catalog.py`・`examples/`・
`docs/` は触っていない）。push・ZIP・統合回帰はして
いない。

## 診断・CLIヒント拡充

実測で素の文面／誤誘導を確認したもののみ追加した。
無内容なヒント（「there is no X」だけ）は追加していない。

- CLI未知フラグ80件（ヒント表965→1045件を実測）:
  OpenTypeスクリプトタグ36件（--adlm/--aghb/--ahom/
  --armi/--avst/--bali/--bamu/--bass/--batk/--bhks/
  --brah/--brai/--bugi/--buhd/--cakm/--cans/--cari/
  --cham/--chrs/--copt/--cpmn/--cprt/--diak/--dogr/
  --dsrt/--dupl/--egyp/--elba/--elym/--glag/--gong/
  --gonm/--goth/--gran/--hano/--hatr。--gongは
  --configと誤誘導されていた）、featureタグ16件
  （--c2pc/--falt/--hkna/--lfbd/--ltra/--ltrm/--mset/
  --opbd/--ornm/--pcap/--rkrf/--rtbd/--ruby/--swsh/
  --tnam/--vkna。--falt/--ornmは--formatと誤誘導
  されていた）、CSSテキストレイアウトプロパティ13件
  （--line-clamp/--text-wrap/--text-wrap-mode/
  --text-wrap-style/--text-size-adjust/
  --text-autospace/--text-box/--text-box-trim/
  --text-box-edge/--text-emphasis/--ruby-align/
  --text-spacing/--text-underline-offset）、
  Unicodeブロックカバレッジ語10件
  （--letterlike-symbols/--number-forms/
  --miscellaneous-symbols/--miscellaneous-technical/
  --control-pictures/--enclosed-alphanumerics/
  --box-drawing/--block-elements/--geometric-shapes/
  --braille-patterns）、カスタムバリエーション軸5件
  （--FILL/--ROND/--BNCE/--INFM/--SPAC）。各ヒントは
  代替先（スクリプトタグは選択しない／featureタグは
  有効化しない／レイアウトはレイアウトエンジンの
  仕事／カバレッジ選択なしでグリフはソースで宣言／
  軸選択なし）まで名指しする。
- enum: --profile author-font/design-font/draw-font/
  build-new-font/make-new-font→standalone、
  update-font/upgrade-font/retouch-font/revise-font/
  hint-existing-font→modify、infer-font/smart-font
  →auto、proof/preview/validate/check-fontは区別を
  名指し。--format human-text/diagnostic-text→text、
  machine-json/diagnostic-json→json、stream-jsonは
  1オブジェクトでない旨、preview/proofは診断形式で
  ない旨。--mode append-to-font→keep-append、
  substitute-instructions/overwrite-mode→replace、
  lock/freezeは両モードを名指し（preserve/retainは
  従来どおり無名）。--stab-host-time
  ban-coexistence/block-coexistence/
  prohibit-coexistence→forbid、displace-host-time/
  evict-host-time→relocate、alert/notify/warn-onlyは
  warn-onlyモードがない旨（ignore/tolerateは従来
  どおり無名）。
- --selector-band: 綴り・追加のデータ/比率/長さ/面積/
  容量/温度/電気/質量/時間/角度単位35件（ebit/zbit/
  ybit/permille/bps/fermi/parsec/lightyear/furlong/
  league/thou/acre/hectare/liter/fahrenheit/rankine/
  ohm/farad/tesla/lumen/lux/candela/tonne/fortnight/
  decade/radian/degree/kilogram/pound/ounce/
  microsecond/nanosecond/arcminute/arcsecond/
  steradian）は単位を名指し（数値は提案し返さない）、
  小数＋同単位（20.5ebit/20.5fermi/20.5ohm等）は
  修正形を名指し。
- 設定TOML: 上記80件を両階層（不在設定表854→934件を
  実測。FILLは正規化キーfillで引く。falt/ornmは
  formatと誤誘導されていた）、enum同上（gaspの
  append-to-font・substitute-instructions・
  overwrite-mode・lock/freeze含む）、引用
  selector_bandの単位・小数＋単位。
- 輪郭JSON: 上位・項目でスクリプトタグ/featureタグ/
  CSS（camelCase）/カバレッジ（camelCase）/軸（両
  ケース）85件、頂点で同85件（項目のfillは従来の
  presentation-fieldsヒントを維持）、kind語12件
  （adlm/gong/falt/rkrf/ruby/rond/bnce/boxdrawing/
  braillepatterns/lineclamp/textwrap/textspacing。
  type欄・配列頂点・onCurve文字列値の3か所）、
  文字列座標の単位・小数＋単位。コードはTH070のまま。
- 素文面のまま残したもの（既存ピン）: --bogus、
  --format yaml、--mode preserve、--stab-host-time
  ignore/tolerate、--selector-band inf/twenty、
  設定・輪郭のbogus。

## 性能（結果不変、実測のみ・保証宣言ではない）

- `_reference_counts`（truesharp.py）: 複数カテゴリ
  列のソート済み重複除去を、列そのものをキーに
  キャッシュするようにした（従来は孤立参照チャンク
  ごとに `sorted(set(cats))` を再導出していた。
  カテゴリ語は fpgm/cvt/storage/fdef/unprovable の
  数語で、同じ列が数千チャンクに繰り返し現れる。
  キャッシュ値は従来の導出結果そのものなので件数・
  カテゴリ挿入順序とも不変。キャッシュは128列で
  打ち切って破棄し、全て異なる列の入力では以降
  従来の導出に戻る）。等価性は旧アルゴリズム対
  出荷形でランダム500件（カテゴリの型の奇形
  list/tuple/set/str/dict/None/欠落含む、挿入順序
  含む）とキャッシュ上限超え1件で不一致0。
  実測（旧→新、μs/回、中央値／最小値、交互測定
  25回×50回、process_time。参照2588件、対象
  [1,2]）:
  - カテゴリ2件・昇順: 1947.7/1918.0 → 1359.6/1339.3
  - カテゴリ2件・降順: 2006.1/1928.8 → 1390.2/1339.5
  - カテゴリ2件・重複: 1689.9/1643.7 → 1200.3/1160.5
  - カテゴリ1件: 911.6/894.4 → 913.9/890.0
  - カテゴリ0件: 754.6/741.1 → 745.4/731.1
  - カテゴリ3件: 2251.7/2177.9 → 1597.3/1563.1
  - カテゴリ2件・tuple: 2029.5/1967.4 → 1305.2/1278.7
  - 80種の列が循環: 2434.0/2361.3 → 1701.7/1678.5
  - 全て異なる3件列: 2826.8/2710.8 → 2898.1/2741.4
  - 全て異なる2件列: 2202.4/2172.9 → 2240.9/2210.5
  繰り返しのあるケースでは中央値・最小値とも改善
  （2件昇順で約588μs/回）。1件・0件は中立。
  全て異なる列では上限128列分のタプルキー生成が
  税として残り、中央値で約2%悪化する（生成側の
  カテゴリ語彙では起こらない形だが、正直に記録
  する）。
- 戻した／不採用の形（正直に記録）:
  - カテゴリ2件だけを直接数える形は、2件ケースで
    さらに速かった（中央値約975μs）が、1件・0件・
    3件・tupleで約8〜16%の税が残ったため不採用。
    キャッシュ形はその税なしに大半の改善を取る。
  - 上限なしキャッシュは、全て異なる列でタプル
    キーの生成・保持が積み上がり大幅に悪化した
    ため不採用（上限128＋破棄に変更）。
  - `_fast_contour` のキー判定をタプル比較にする形、
    範囲判定をビット演算にする形、索引アクセスに
    する形は、小さい輪郭でしか勝てず大きい輪郭で
    悪化したため不採用。

## テスト

- 新規 `test_compiler156_cli_d.py` 単独実行 **96/96 PASS**
  （正常入力3件の生成バイトは編集前SHA-256と一致を固定。
  hello 9d264320…、standalone-H ef754e1d…、
  modify hint-H a44655de…）。
- 既存関連を単独実行し全PASS:
  test_cli 60/60、test_outline_cli 38/38、
  compiler155_cli_d 90/90、154 84/84、153 75/75、
  152 79/79、151 90/90、150 392/392、149 245/245、
  148 164/164、147 100/100、146 80/80、145 69/69、
  144 70/70、143 61/61、142 80/80、141 67/67、
  140 82/82、139 80/80、138 58/58、137 68/68、
  136 43/43、135 31/31、134 32/32、133 42/42、
  132 26/26、131 51/51。
- 統合回帰・受け入れは系統Dで実行していない
  （統合側の担当）。
