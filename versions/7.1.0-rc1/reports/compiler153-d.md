# compiler153 系統D報告（診断・CLI使い勝手と性能）

beta2保守モード。能動的FAIL掘りはしていない。版番号・
仕様・診断コード・受理範囲・終了コード契約・生成バイトは
変更していない。触ったのは `truesharp.py`（selector-band
値・未知フラグ表・enum表・`_Parser.error` のenum分岐）、
`cli_config.py`（enum分岐・`_int_hint`・不在設定表）、
`outline_input.py`（頂点詳細・文字列座標・上位/項目の
余分フィールド・kind語・`_fast_contour`）、新規
`test_compiler153_cli_d.py`、本報告のみ（`diag_catalog.py`・
`examples/`・`docs/` は触っていない。系統Aの診断表示とは
競合しない範囲に絞った）。push・ZIP・統合回帰はしていない。

## 診断・CLIヒント拡充

実測で素の文面／誤誘導を確認したもののみ追加した。
無内容なヒント（「there is no X」だけ）は追加していない。

- CLI未知フラグ77件（ヒント表728→805件）:
  OpenType featureタグ30件（--liga/--dlig/--clig/
  --hlig/--smcp/--c2sc/--onum/--lnum/--tnum/--pnum/
  --salt/--ss01/--cv01/--zero/--ordn/--sups/--subs/
  --sinf/--numr/--dnom/--calt/--locl/--ccmp/--mark/
  --mkmk/--vert/--vrt2/--fwid/--hwid/--palt。
  --cligは--configと誤誘導されていた）、
  CSSフォントプロパティ20件（--font-feature-settings/
  --font-variation-settings/--font-optical-sizing/
  --font-kerning/--font-variantと-ligatures/-numeric/
  -caps/-position/-east-asian形/--font-stretch/
  --font-weight/--font-style/--font-display/
  --font-synthesis/--font-language-override/
  --font-palette/--letter-spacing/--word-spacing/
  --text-transform）、バリエーション軸6件（--wght/
  --wdth/--opsz/--slnt/--ital/--GRAD）、スクリプト名
  21件（--greek/--cyrillic/--arabic/--hebrew/
  --devanagari/--thai/--hangul/--kana/--han/--latin/
  --armenian/--georgian/--ethiopic/--cherokee/
  --bengali/--tamil/--telugu/--kannada/--malayalam/
  --gujarati/--gurmukhi。--cherokeeは--checkと
  誤誘導されていた）。各ヒントは代替先（featureタグは
  有効化しない／レイアウトはレイアウトエンジンの仕事／
  軸選択なし・グリフはソースで宣言）まで名指しする。
- enum: --profile author/design/draw→standalone
  （authorはautoと誤誘導されていた）、update/upgrade→
  modify、fix/repairは区別を名指し。--format
  ttf/otf/woff/woff2/font/binaryは診断形式と
  常にTrueTypeバイトである旨、detailed/summary/full/
  short/long/errors/warningsは冗長度フラグを名指し。
  --mode insert/add/update/patch/editは両モードを
  名指し（preserve/retainは従来どおり無名）。
  --stab-host-time accept/separate/shareは両モードを
  名指し（ignore/tolerateは従来どおり無名）。
- --selector-band: 論理viewport/container単位
  （vb/vi/cqb）、ルート相対単位（rcap/rch/rex/ric）、
  2進データ量（kib/mib/gib/tib）は単位を名指し
  （数値は提案し返さない）、小数＋viewport/物理単位
  （20.5vh等）、括弧付き数値（(20)/[20]）、引用符付き
  数値（'20'）は修正形を名指し。
- 設定TOML: 上記77件を両階層（不在設定表617→694件。
  cherokeeは上位でcheckと誤誘導されていた。GRADは
  正規化キーgradで引く）、enum同上（gaspのinsert等
  含む）、引用selector_bandの単位・小数＋単位・
  括弧・引用符。
- 輪郭JSON: 上位・項目でfeatureタグ/CSS（camelCase）/
  軸/スクリプト78件（grad含む）、頂点で同78件、
  kind語13件（liga/smcp/onum/wght/wdth/opsz/greek/
  cyrillic/arabic/layout/css/variation/variable。
  type欄・配列頂点・onCurve文字列値の3か所）、
  文字列座標の単位・小数＋単位・括弧・引用符。
  コードはTH070のまま。
- 素文面のまま残したもの（既存ピン）: --bogus、
  --format yaml、--mode preserve、--stab-host-time
  ignore/tolerate、--selector-band inf/twenty、
  設定・輪郭のbogus。

## 性能（結果不変、実測のみ・保証宣言ではない）

- 輪郭 `_fast_contour`: skip-canonical判定の
  type/len/isinstanceガード（compiler152）を外した。
  2つのキーアクセスが成功して「先頭欄がxでない」か
  「2番目の欄がonCurve」を示す場合、正規順スキャンは
  先頭頂点の形（非_Obj・欄数違い・listエントリ）に
  よらず必ず落として結果が短くなるため、省略しても
  結果は変わらない。アクセスが失敗した場合は旧経路の
  まま。等価性は旧アルゴリズム対出荷形でランダム
  1200件（異常エントリ・欄数違い・list頂点・文字列
  頂点含む、例外型まで比較）不一致0。
  実測（旧→新、μs/輪郭、中央値／最小値、交互測定31回）:
  - 正規順 x/y/onCurve、頂点4: 1.56/1.48 → 1.35/1.26
  - 正規順、頂点20: 5.73/5.46 → 5.33/5.16
  - 正規順、頂点100: 25.68/24.98 → 25.00/24.67
  - x/onCurve/y順、頂点4: 3.94/2.66 → 3.82/2.44
  - x/onCurve/y順、頂点20: 11.98/6.61 → 6.72/6.43
  - x/onCurve/y順、頂点100: 26.80/26.30 → 27.14/26.36
  - y/x/onCurve順、頂点20: 6.77/6.54 → 7.68/6.32
  - y/x/onCurve順、頂点100: 26.87/26.45 → 26.67/26.12
  - onCurve/x/y順、頂点20: 6.77/6.57 → 6.57/6.29
  - onCurve/x/y順、頂点100: 27.08/26.32 → 27.41/25.98
  正規順は中央値・最小値とも改善し、compiler152で
  残っていた正規順への税は消えた。非正規順は最小値で
  改善、中央値は測定ノイズの範囲で上下した
  （x/onCurve/y順・頂点100の中央値+0.34μs等）。
- 戻した／不採用の形（正直に記録）:
  - `_Obj` のデフォルト引数束縛、範囲検査の
    単一比較化（x+32768<65536）、型検査とキー比較の
    順序入替えは、測定を繰り返しても一貫した勝ちが
    測れず不採用。
  - --stab-host-time tolerateへのヒントはcompiler150/
    152の素文面ピン（ignoreと対）と衝突するため
    触っていない。accept/separate/shareのみ追加した。

## テスト

- 新規 `test_compiler153_cli_d.py` 単独実行 **75/75 PASS**
  （正常入力3件の生成バイトは編集前SHA-256と一致を固定。
  hello 9d264320…、standalone-H ef754e1d…、
  modify hint-H a44655de…）。
- 既存関連を単独実行し全PASS:
  test_cli 60/60、test_outline_cli 38/38、
  compiler152_cli_d 79/79、151 90/90、150 392/392、
  149 245/245、148 164/164、147 100/100、146 80/80、
  145 69/69、144 70/70、143 61/61、142 80/80、
  141 67/67、140 82/82、139 80/80、138 58/58、
  137 68/68、136 43/43、135 31/31、134 32/32、
  133 42/42、132 26/26、131 51/51。
- 統合回帰・受け入れは系統Dでは実行していない
  （統合側の担当）。
