# compiler157 系統D報告（診断・CLI使い勝手と性能）

beta2保守モード。能動的FAIL掘りはしていない。版番号・
仕様・診断コード・受理範囲・終了コード契約・生成バイトは
変更していない。触ったのは `truesharp.py`（未知フラグ表・
enum表・`_Parser.error` のenum分岐・selector-band単位・
`_reference_counts`）、`cli_config.py`（不在設定表・
enum分岐・`_int_hint` 単位）、`outline_input.py`
（上位/項目/頂点の余分フィールド・kind語・文字列座標
単位）、新規 `test_compiler157_cli_d.py`、前弾テスト
`test_compiler156_cli_d.py` と前々弾
`test_compiler155_cli_d.py` のヒント総数ピン各2件
（1045→1125、934→1014。本弾の追加でそのままでは落ちる
ため）、本報告のみ（`diag_catalog.py`・`examples/`・
`docs/` は触っていない）。push・ZIP・統合回帰はして
いない。

## 診断・CLIヒント拡充

実測で素の文面／誤誘導を確認したもののみ追加した。
無内容なヒント（「there is no X」だけ）は追加していない。

- CLI未知フラグ80件（ヒント表1045→1125件を実測）:
  OpenTypeスクリプトタグ36件（--hluw/--hmng/--hmnp/
  --hrkt/--hung/--java/--kali/--khar/--khoj/--kits/
  --kthi/--lana/--lepc/--limb/--lina/--linb/--lisu/
  --lyci/--lydi/--mahj/--maka/--mand/--mani/--marc/
  --mend/--merc/--mero/--modi/--mroo/--mtei/--mult/
  --narb/--nbat/--nkoo/--nshu/--ogam。--modiは
  --modeと誤誘導されていた）、featureタグ16件
  （--mgrk/--ss02〜--ss10/--cv02〜--cv07）、
  CSSテキストレイアウトプロパティ13件
  （--text-decoration-line/--text-decoration-color/
  --text-decoration-style/--text-decoration-thickness/
  --text-underline-position/--text-emphasis-position/
  --text-emphasis-color/--text-emphasis-style/
  --ruby-overhang/--overflow-x/--overflow-y/--word-wrap/
  --text-align-last）、Unicodeブロックカバレッジ語10件
  （--lao/--tibetan/--myanmar/--bopomofo/--kanbun/
  --enclosed-cjk/--cjk-symbols/--halfwidth-forms/
  --fullwidth-forms/--vertical-forms）、
  カスタムバリエーション軸5件
  （--HEXP/--SERE/--SERF/--SRIF/--VROT）。各ヒントは
  代替先（スクリプトタグは選択しない／featureタグは
  有効化しない／レイアウトはレイアウトエンジンの
  仕事／カバレッジ選択なしでグリフはソースで宣言／
  軸選択なし）まで名指しする。
- enum: --profile produce-font/fresh-font/craft-font/
  compose-new-font→standalone、fix-font/tweak-font/
  adjust-font→modify、choose-font/decide-font/auto-font
  →auto、inspect/audit/inspect-font/audit-font/
  report-fontは区別を名指し。--format readable-text/
  console-text→text、single-json/indented-json→json、
  compact-json/json-arrayはそのフレーミングがない旨。
  --mode append-instructions→keep-append、
  supersede-instructions→replace、merge-instructions/
  pin/sealは両モードを名指し（preserve/retainは
  従来どおり無名）。--stab-host-time
  reject-coexistence/refuse-coexistence→forbid、
  move-host-time-aside/shift-host-time-aside→relocate、
  caution/log-onlyはlog-onlyモードがない旨
  （ignore/tolerateは従来どおり無名）。
- --selector-band: 二進データ／綴り出しデータ・レート・
  長さ・体積・質量・電気・時間・角度・周波数単位37件
  （kibibit/mebibit/gibibit/tebibit/pebibit/exbibit/
  kilobyte/megabyte/gigabyte/terabyte/petabyte/exabyte/
  kbps/mbps/gbps/nanometer/micrometer/millimeter/
  centimeter/decimeter/kilometer/picometer/milliliter/
  centiliter/deciliter/kiloliter/milligram/microgram/
  millivolt/kilovolt/milliamp/kilowatt/megawatt/
  picosecond/femtosecond/milliradian/kilohertz）は単位を
  名指し（数値は提案し返さない）、小数＋同単位
  （20.5kibibit/20.5kilobyte/20.5kilowatt等）は
  修正形を名指し。
- 設定TOML: 上記80件を両階層（不在設定表934→1014件を
  実測。HEXPは正規化キーhexpで引く。[modify] のmodiは
  modeと誤誘導されていた）、enum同上（gaspの
  append-instructions・supersede-instructions・
  merge-instructions/pin/seal含む）、引用
  selector_bandの単位・小数＋単位。
- 輪郭JSON: 上位・項目でスクリプトタグ/featureタグ/
  CSS（camelCase）/カバレッジ（camelCase）/軸（両
  ケース）85件、頂点で同85件（余分フィールド集合と
  名指し候補タプルの両方へ追加。片方だけでは
  StopIterationになることをテストで確認して直した）、
  kind語12件（hluw/ogam/mgrk/ss02/hexp/sere/
  enclosedcjk/halfwidthforms/textdecorationline/
  overflowx/tibetan/kanbun。type欄・配列頂点・
  onCurve文字列値の3か所）、文字列座標の単位・
  小数＋単位。コードはTH070のまま。
- 素文面のまま残したもの（既存ピン）: --bogus、
  --format yaml、--mode preserve、--stab-host-time
  ignore/tolerate、--selector-band inf/twenty、
  設定・輪郭のbogus。既に正しく提案されていた
  --format json-document/json-object/pretty-json、
  --mode keep-and-append/replace-instructions、
  --format xml/csvは追加していない。

## 性能（結果不変、実測のみ・保証宣言ではない）

- `_reference_counts`（truesharp.py）: 貼り付け可能
  対象リストは件数（`pasteable_glyph_count`）だけが
  報告されるのに、従来は集合和をソートしてから
  `len()` を取っていた。ソートをやめ集合和の大きさを
  直接数えるようにした（集合和そのものと件数は不変。
  gid／対象は生成側・設定側ともint）。等価性は旧
  アルゴリズム対出荷形でランダム500件（カテゴリの型の
  奇形 list/tuple/set/str/dict/None/欠落含む、挿入順序
  含む、対象リストの重複・降順含む）と参照2588件の
  大きいケース1件で不一致0。
  実測（旧→新、μs/回、中央値／最小値、交互測定
  25回×50回、小さいケースのみ2000回、process_time。
  参照2588件、対象[1,2]）:
  - カテゴリ2件・除去可能半分・gid相異なる:
    1387.9/1334.1 → 1356.2/1327.7
  - カテゴリ2件・除去可能全件・gid相異なる:
    1395.3/1379.4 → 1379.3/1360.2
  - カテゴリ2件・除去可能なし:
    1263.7/1238.1 → 1268.9/1240.7
  - カテゴリ1件・除去可能半分:
    883.8/872.7 → 861.8/854.0
  - カテゴリ0件・除去可能半分:
    736.2/726.8 → 719.8/712.8
  - カテゴリ3件・除去可能半分:
    1576.7/1533.0 → 1551.2/1514.3
  - 全て異なるカテゴリ列・除去可能半分:
    2251.7/2220.4 → 2235.0/2203.0
  - gidが20種循環・除去可能半分:
    1272.0/1269.4 → 1279.3/1273.5
  - 参照10件・除去可能半分: 7.4/7.2 → 7.0/6.9
  除去可能で相異なるgidが多いケースでは中央値・
  最小値とも改善した（全件で中央値約16μs/回）。
  除去可能なものがないケースとgidの重複が多い
  ケースでは、ソート対象が小さい／無いため改善は
  なく、中央値で約5〜7μs（0.5%前後）の税として
  測れた（測定ノイズの範囲も含む。正直に記録する）。
- 戻した／不採用の形（正直に記録）:
  - `_reference_counts` の除去可能gid収集と
    グリフ件数を本体ループへ畳む形は、リスト内包・
    生成子走査を畳んだ分より分岐の税が大きく、
    全ケースで悪化したため不採用。
  - `_print_reference_listing` のカテゴリ結合
    （`",".join`）を列キーでキャッシュする形は、
    短い列の結合よりタプルキー生成・ハッシュが高く、
    全ケースで大幅に悪化したため不採用。

## テスト

- 新規 `test_compiler157_cli_d.py` 単独実行 **94/94 PASS**
  （正常入力3件の生成バイトは編集前SHA-256と一致を固定。
  hello 9d264320…、standalone-H ef754e1d…、
  modify hint-H a44655de…）。
- 既存関連を単独実行し全PASS:
  test_cli 60/60、test_outline_cli 38/38、
  compiler156_cli_d 96/96、155 90/90、154 84/84、
  153 75/75、152 79/79、151 90/90、150 392/392、
  149 245/245、148 164/164、147 100/100、146 80/80、
  145 69/69、144 70/70、143 61/61、142 80/80、
  141 67/67、140 82/82、139 80/80、138 58/58、
  137 68/68、136 43/43、135 31/31、134 32/32、
  133 42/42、132 26/26、131 51/51。
- 統合回帰・受け入れは系統Dで実行していない
  （統合側の担当）。
