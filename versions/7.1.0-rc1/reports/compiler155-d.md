# compiler155 系統D報告（診断・CLI使い勝手と性能）

beta2保守モード。能動的FAIL掘りはしていない。版番号・
仕様・診断コード・受理範囲・終了コード契約・生成バイトは
変更していない。触ったのは `truesharp.py`（未知フラグ表・
enum表・`_Parser.error` のenum分岐・selector-band単位）、
`cli_config.py`（不在設定表・enum分岐・`_int_hint` 単位）、
`outline_input.py`（上位/項目/頂点の余分フィールド・kind語・
文字列座標単位・`prepare_outline`）、新規
`test_compiler155_cli_d.py`、本報告のみ（`diag_catalog.py`・
`examples/`・`docs/` は触っていない。系統Aの診断表示とは
競合しない範囲に絞った）。push・ZIP・統合回帰はしていない。

## 診断・CLIヒント拡充

実測で素の文面／誤誘導を確認したもののみ追加した。
無内容なヒント（「there is no X」だけ）は追加していない。

- CLI未知フラグ80件（ヒント表885→965件を実測）:
  OpenTypeスクリプトタグ31件（--latn/--cyrl/--grek/
  --arab/--hebr/--hani/--hira/--hang/--deva/--beng/
  --taml/--telu/--knda/--mlym/--gujr/--guru/--armn/
  --geor/--cher/--ethi/--laoo/--khmr/--mymr/--sinh/
  --orya/--mong/--tibt/--yiii/--bopo/--zyyy/--zinh。
  --cherは--check、--oryaは--format、--mongは--configと
  誤誘導されていた）、残りのfeatureタグ22件（--abvm/
  --blwm/--cswh/--curs/--dtls/--flac/--half/--isol/
  --medi/--fina/--med2/--fin2/--fin3/--rclt/--rlig/
  --rtla/--rtlm/--ssty/--stch/--titl/--trad/--rvrn）、
  CSSテキストレイアウトプロパティ12件（--text-indent/
  --text-overflow/--white-space/--text-decoration/
  --text-shadow/--text-justify/--text-orientation/
  --unicode-bidi/--initial-letter/--hanging-punctuation/
  --text-spacing-trim/--overflow）、Unicodeブロック
  カバレッジ語10件（--basic-latin/--latin-1/
  --latin-extended/--general-punctuation/
  --currency-symbols/--mathematical-operators/--arrows/
  --dingbats/--emoticons/--pictographs）、カスタム
  バリエーション軸5件（--SOFT/--WONK/--CASL/--CRSV/
  --MONO）。各ヒントは代替先（スクリプトタグは選択
  しない／featureタグは有効化しない／レイアウトは
  レイアウトエンジンの仕事／カバレッジ選択なしで
  グリフはソースで宣言／軸選択なし）まで名指しする。
- enum: --profile hinting-font→modify、automatic-font/
  detect-font/guess-font→auto、render/rasterize/subset/
  instantiate/compose-fontは区別を名指し。--format
  streamは診断形式でない旨、debug/trace/info/warn/
  error/fatalはログレベル語である旨。--mode
  overwrite-instructions→replace、keep-all/
  append-existing→keep-append、prependは両モードを
  名指し（preserve/retainは従来どおり無名）。
  --stab-host-time prohibit/disallow/prevent/
  forbid-coexistence→forbid、shift-host-time/
  move-host-time→relocate、yield/deferは両モードを
  名指し（ignore/tolerateは従来どおり無名）。
- --selector-band: 大きいデータ量（zb/yb/zib/yib/
  tbit/pbit）、比率・長さ・容量・温度・電気単位
  （ppb/ppt/nm/um/angstrom/micron/gal/pint/quart/
  celsius/kelvin/volt/amp/watt/joule/newton/pascal/
  hertz/cps/wpm/rev）は単位を名指し（数値は提案し
  返さない）、小数＋同単位（20.5zb/20.5ppb/20.5nm等）
  は修正形を名指し。
- 設定TOML: 上記80件を両階層（不在設定表774→854件を
  実測。SOFTは正規化キーsoftで引く。cherはcheck、
  oryaはformatと誤誘導されていた）、enum同上（gaspの
  prepend・overwrite-instructions・append-existing
  含む。keep-allは従来どおり編集距離でkeep-append/
  keepを提案）、引用selector_bandの単位・小数＋単位。
- 輪郭JSON: 上位・項目でスクリプトタグ/featureタグ/
  CSS（camelCase）/カバレッジ（camelCase）/軸（両
  ケース）85件、頂点で同85件、kind語12件（latn/cher/
  abvm/rlig/soft/wonk/arrows/dingbats/emoticons/
  overflow/textindent/whitespace。type欄・配列頂点・
  onCurve文字列値の3か所）、文字列座標の単位・小数＋
  単位。コードはTH070のまま。
- 素文面のまま残したもの（既存ピン）: --bogus、
  --format yaml、--mode preserve、--stab-host-time
  ignore/tolerate、--selector-band inf/twenty、
  設定・輪郭のbogus。

## 性能（結果不変、実測のみ・保証宣言ではない）

- 輪郭 `prepare_outline`: 欠落グリフ名（missing_glyphs）
  を、複合グリフ確認で既に行っている宣言走査の中で
  集めるようにした（従来はその後で宣言を再走査して
  再導出していた。余分項目の除去は未宣言名だけを
  落とすので、除去前の収集でも結果は同一。TH072の
  送出順序も不変）。あわせて余分項目の有無を、Cの
  部分集合判定（`contours.keys() <= declared_names`）
  で先に確かめ、余分がない通常ケースでは生成子走査＋
  ソート（[]の再導出）を省いた。余分があるケースでは
  部分集合判定の分だけ余計に走査する。等価性は旧
  アルゴリズム対出荷形でランダム300件（宣言・輪郭
  項目・余分項目・.notdefの組合せ）と複合グリフ
  4件（TH072含む）で不一致0。
  実測（旧→新、μs/回、中央値／最小値、交互測定25回、
  process_time。宣言と輪郭の突合せ部分のみで、ファイル
  読込みは含まない）:
  - 宣言100・余分なし: 14.41/14.09 → 11.22/10.96
  - 宣言100・余分2件: 22.52/22.12 → 22.53/22.22
  - 宣言100・半分欠落: 14.40/14.23 → 12.74/12.58
  - 宣言1000・余分なし: 131.52/130.36 → 104.32/103.33
  - 宣言1000・余分2件: 214.90/213.28 → 220.77/218.83
  - 宣言1000・半分欠落: 148.83/146.85 → 133.98/132.56
  - 宣言10000・余分なし: 1763.02/1750.06 →
    1482.84/1471.46
  - 宣言10000・余分2件: 3447.10/3421.91 →
    3556.46/3536.41
  - 宣言10000・半分欠落: 3189.98/3104.69 →
    2955.88/2877.25
  余分なし・欠落ありでは全ケースで中央値・最小値とも
  改善（宣言10000で約280μs/回）。余分があるケースは
  宣言100で中立、1000/10000で約3%の税が残る
  （部分集合判定＋従来走査の二重走査との交換）。
- 戻した／不採用の形（正直に記録）:
  - `_reference_counts`（truesharp.py）の3走査融合は、
    リスト内包＋生成子sumのC側ループがPythonループ
    より速く、参照2588件で中央値が悪化したため不採用。
    カテゴリ集計のCounter化も、参照ごとのupdate呼び
    出しで大幅に悪化し不採用。
  - `_fast_contour` の型判定をキー判定より前に置く形、
    範囲判定を型判定より前に置く形、`1 if on else 0`
    を `int(on)` に替える形は、いずれも一貫した勝ちが
    測れず（int(on)は明確に悪化）不採用。
  - 複数輪郭グリフの全輪郭高速経路（一般ループの
    簿記省略）は、小さい輪郭で約0.05μs/グリフの
    改善にとどまり、大きい輪郭では中立〜ノイズ範囲
    だったため、今回は採用しなかった。

## テスト

- 新規 `test_compiler155_cli_d.py` 単独実行 **90/90 PASS**
  （正常入力3件の生成バイトは編集前SHA-256と一致を固定。
  hello 9d264320…、standalone-H ef754e1d…、
  modify hint-H a44655de…）。
- 既存関連を単独実行し全PASS:
  test_cli 60/60、test_outline_cli 38/38、
  compiler154_cli_d 84/84、153 75/75、152 79/79、
  151 90/90、150 392/392、149 245/245、148 164/164、
  147 100/100、146 80/80、145 69/69、144 70/70、
  143 61/61、142 80/80、141 67/67、140 82/82、
  139 80/80、138 58/58、137 68/68、136 43/43、
  135 31/31、134 32/32、133 42/42、132 26/26、
  131 51/51。
- 統合回帰・受け入れは系統Dでは実行していない
  （統合側の担当）。
