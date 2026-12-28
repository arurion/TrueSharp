# compiler154 系統D報告（診断・CLI使い勝手と性能）

beta2保守モード。能動的FAIL掘りはしていない。版番号・
仕様・診断コード・受理範囲・終了コード契約・生成バイトは
変更していない。触ったのは `truesharp.py`（未知フラグ表・
enum表・`_Parser.error` のenum分岐・selector-band単位）、
`cli_config.py`（不在設定表・enum分岐・`_int_hint` 単位）、
`outline_input.py`（上位/項目/頂点の余分フィールド・kind語・
文字列座標単位・`_fast_contour`）、新規
`test_compiler154_cli_d.py`、本報告のみ（`diag_catalog.py`・
`examples/`・`docs/` は触っていない。系統Aの診断表示とは
競合しない範囲に絞った）。push・ZIP・統合回帰はしていない。

## 診断・CLIヒント拡充

実測で素の文面／誤誘導を確認したもののみ追加した。
無内容なヒント（「there is no X」だけ）は追加していない。

- CLI未知フラグ80件（ヒント表805→885件）:
  残りのOpenType featureタグ45件（--aalt/--abvf/--abvs/
  --afrc/--akhn/--blwf/--blws/--case/--chws/--cjct/
  --cpct/--cpsp/--dist/--drcs/--expt/--haln/--halt/
  --hist/--hojo/--jalt/--jp04/--jp78/--jp83/--jp90/
  --ljmo/--nalt/--nlck/--nukt/--pref/--pres/--pstf/
  --pwid/--qwid/--rand/--rphf/--tjmo/--twid/--unic/
  --valt/--vatu/--vchw/--vhal/--vjmo/--vkrn/--vpal）、
  パラメトリック軸8件（--XTRA/--XOPQ/--YOPQ/--YTLC/
  --YTUC/--YTAS/--YTDE/--YTFI）、言語コード10件
  （--en/--ja/--zh/--ko/--de/--fr/--es/--it/--pt/--ru。
  --deは--mode、--itは--quietと誤誘導されていた）、
  カバレッジ語7件（--hiragana/--katakana/--kanji/--cjk/
  --digits/--letters/--punctuation）、CSSテキスト
  レイアウトプロパティ10件（--direction/--writing-mode/
  --hyphens/--tab-size/--text-align/--vertical-align/
  --overflow-wrap/--word-break/--line-break/
  --ruby-position）。各ヒントは代替先（featureタグは
  有効化しない／軸選択なし／言語・スクリプト・
  カバレッジ選択なしでグリフはソースで宣言／
  レイアウトはレイアウトエンジンの仕事）まで名指しする。
- enum: --profile authoring/designing/drawing→
  standalone、update-existing/upgrade-existing/retouch/
  revise→modify、compose/typeset/layout/shapeは区別を
  名指し。--format log/report/table/tree/graphは診断形式
  でない旨、color/colour/ansi/unicode/utf8/asciiは
  平文である旨。--mode substitute→replace、
  swap/exchange/inject/embed/splice/graft/layer/stackは
  両モードを名指し（preserve/retainは従来どおり無名）。
  --stab-host-time displace/evict/bump/nudge/move-time/
  shift-time/allow-host-time/coexist-ok→relocate
  （ignore/tolerateは従来どおり無名）。
- --selector-band: 大きいデータ量（pb/eb/pib/eib/
  kbit/mbit/gbit）、角度・組版単位（gon/arcmin/arcsec/
  agate/ligne/en）は単位を名指し（数値は提案し返さない）、
  小数＋コンテナ/ルート相対/データ/角度/時間単位
  （20.5cqb/20.5rcap/20.5kib/20.5deg等）は修正形を
  名指し。
- 設定TOML: 上記80件を両階層（不在設定表694→774件。
  XTRAは正規化キーxtraで引く）、enum同上（gaspの
  substitute・swap等含む。authoring/layoutはauto、
  spliceはreplaceと誤誘導されていた）、引用
  selector_bandの単位・小数＋単位。
- 輪郭JSON: 上位・項目でfeatureタグ/軸（両ケース）/
  言語/カバレッジ/CSS（camelCase）88件、頂点で同88件
  （項目のdirectionは既存のdirection/origin/phantom
  ヒントが優先）、kind語12件（aalt/halt/jp78/xtra/ytuc/
  hiragana/kanji/cjk/digits/punctuation/direction/
  hyphens。type欄・配列頂点・onCurve文字列値の3か所）、
  文字列座標の単位・小数＋単位。コードはTH070のまま。
- 素文面のまま残したもの（既存ピン）: --bogus、
  --format yaml、--mode preserve、--stab-host-time
  ignore/tolerate、--selector-band inf/twenty、
  設定・輪郭のbogus。

## 性能（結果不変、実測のみ・保証宣言ではない）

- 輪郭 `_fast_contour`: 先頭頂点を1回だけ束縛して
  非正規順ディスパッチで再利用し（従来は `contour[0]`
  をさらに3回索引）、先頭頂点の欄順判定を
  `sorted(order)` のリスト比較から5つの非正規順
  タプルへのメンバーシップ判定へ替えた。非正規順で
  ない文字列順（正規順・重複・別欄）は従来どおり
  None、非文字列キーは従来のsorted判定そのものを
  残すので、そのTypeErrorまで不変。skip判定が失敗
  した経路では先頭頂点を再索引するので、異常な
  先頭頂点でもディスパッチは同じオブジェクトを見て
  同じく落ちる。等価性は旧アルゴリズム対出荷形で
  ランダム1200件（異常エントリ・欄数違い・list頂点・
  文字列頂点・非文字列キー含む、例外型まで比較）と
  空/dict/文字列/tuple輪郭の決定ケースで不一致0。
  実測（旧→新、μs/輪郭、中央値／最小値、交互測定21回、
  process_time）:
  - 正規順 x/y/onCurve、頂点4: 1.40/1.36 → 1.38/1.35
  - 正規順、頂点20: 5.37/5.24 → 5.35/5.22
  - 正規順、頂点100: 24.91/24.78 → 24.90/24.72
  - y/x/onCurve順、頂点4: 2.50/2.46 → 1.99/1.98
  - y/x/onCurve順、頂点20: 6.60/6.45 → 6.18/6.07
  - y/x/onCurve順、頂点100: 26.56/26.22 → 26.08/25.59
  - x/onCurve/y順、頂点4: 2.56/2.55 → 2.07/2.04
  - x/onCurve/y順、頂点20: 6.74/6.66 → 6.14/6.02
  - x/onCurve/y順、頂点100: 26.53/26.28 → 25.82/25.63
  - y/onCurve/x順、頂点4: 2.57/2.54 → 2.11/2.08
  - y/onCurve/x順、頂点20: 6.69/6.57 → 6.17/6.03
  - y/onCurve/x順、頂点100: 26.68/26.18 → 26.16/25.68
  - onCurve/x/y順、頂点4: 2.54/2.50 → 2.11/2.08
  - onCurve/x/y順、頂点20: 6.68/6.51 → 6.19/6.08
  - onCurve/x/y順、頂点100: 26.51/26.19 → 26.17/25.83
  - onCurve/y/x順、頂点4: 2.58/2.56 → 2.15/2.13
  - onCurve/y/x順、頂点20: 6.70/6.63 → 6.21/6.12
  - onCurve/y/x順、頂点100: 26.55/26.23 → 26.39/25.70
  非正規順は全ケースで中央値・最小値とも改善
  （頂点4/20で約0.4〜0.6μs/輪郭）、正規順は
  ほぼ中立〜微改善で税は測れなかった。
- 戻した／不採用の形（正直に記録）:
  - キーの同一性比較（先頭頂点のキーオブジェクトと
    `is` で比べる）とキー3つ組のタプル比較は、
    正規順で一貫した勝ちが測れず不採用
    （タプル比較は頂点20で中央値5.23→5.74μsと悪化）。
  - 先頭頂点の事前束縛（`first = None` を先に置く形）
    は正規順に小さな税が測れたため、失敗経路でのみ
    再索引する形にした。失敗時に `first = None` と
    する形は異常な先頭頂点で例外がNoneへ変わる
    （等価性破れ）ため不採用。

## テスト

- 新規 `test_compiler154_cli_d.py` 単独実行 **84/84 PASS**
  （正常入力3件の生成バイトは編集前SHA-256と一致を固定。
  hello 9d264320…、standalone-H ef754e1d…、
  modify hint-H a44655de…）。
- 既存関連を単独実行し全PASS:
  test_cli 60/60、test_outline_cli 38/38、
  compiler153_cli_d 75/75、152 79/79、151 90/90、
  150 392/392、149 245/245、148 164/164、147 100/100、
  146 80/80、145 69/69、144 70/70、143 61/61、
  142 80/80、141 67/67、140 82/82、139 80/80、
  138 58/58、137 68/68、136 43/43、135 31/31、
  134 32/32、133 42/42、132 26/26、131 51/51。
- 統合回帰・受け入れは系統Dでは実行していない
  （統合側の担当）。
