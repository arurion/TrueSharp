# compiler162 系統D報告（診断・CLI使い勝手と性能）

beta2保守モード。能動的FAIL掘りはしていない。版番号・
仕様・診断コード・受理範囲・終了コード契約・生成バイトは
変更していない。触ったのは `truesharp.py`（未知フラグ表・
enum表・`_Parser.error` のenum分岐・selector-band単位・
`_outline_note_lines`）、`cli_config.py`（不在設定表・
enum分岐・`_int_hint` 単位）、`outline_input.py`
（上位/項目/頂点の余分フィールド・kind語・文字列座標
単位）、新規 `test_compiler162_cli_d.py`、前弾までの
テスト `test_compiler161_cli_d.py`・
`test_compiler160_cli_d.py`・`test_compiler159_cli_d.py`・
`test_compiler158_cli_d.py`・`test_compiler157_cli_d.py`・
`test_compiler156_cli_d.py`・`test_compiler155_cli_d.py` の
ヒント総数ピン（1445→1525、1334→1414、enumは158・159・
160・161のみ301→328。本弾の追加でそのままでは落ちるため
で、期待緩和ではない）、本報告のみ（`diag_catalog.py`・
`examples/`・`docs/` は触っていない）。push・ZIP・統合
回帰はしていない。

## 診断・CLIヒント拡充

実測で素の文面を確認したもののみ追加した。無内容な
ヒント（「there is no X」だけ）は追加していない。
CLI未知フラグ候補80件は編集前に全件を実CLIで確認し、
全件が素の `unrecognized arguments` だった（誤った
did-you-mean はなかった）。enum候補は編集前にCLI・
設定の両方で確認し、既に正しい案内が出ていた
keep-and-append（CLI・設定ともdid-you-mean
'keep-append'）、preserve-and-append（設定で
did-you-mean 'keep-append'）、drop-and-replace（設定で
did-you-mean 'replace'）は除外して差し替え、残りは
全件が素の選択肢列挙だった。単位36件は整数形・小数形
とも素の文面だった（設定 `_int_hint` でも空、輪郭の
文字列座標でも素文面）。

- CLI未知フラグ80件（ヒント表1445→1525件を実測）:
  OpenTypeスクリプトタグ2件（--latf/--latg）、
  featureタグ16件（--cv62〜--cv77）、
  Unicodeブロックカバレッジ語62件
  （--latin-1-supplement/--latin-extended-a/
  --latin-extended-b/--ipa-extensions/
  --spacing-modifier-letters/
  --combining-diacritical-marks/--greek-and-coptic/
  --cyrillic-supplement/--arabic-supplement/
  --syriac-supplement/--arabic-extended-a/
  --hangul-jamo/--ethiopic-supplement/
  --canadian-aboriginal-syllabics/--new-tai-lue/
  --combining-diacritical-marks-extended/
  --cyrillic-extended-b/--georgian-extended/
  --sundanese-supplement/--vedic-extensions/
  --phonetic-extensions/
  --phonetic-extensions-supplement/
  --combining-diacritical-marks-supplement/
  --latin-extended-additional/--greek-extended/
  --superscripts-and-subscripts/
  --combining-diacritical-marks-for-symbols/
  --optical-character-recognition/
  --miscellaneous-mathematical-symbols-a/
  --supplemental-arrows-a/--supplemental-arrows-b/
  --miscellaneous-mathematical-symbols-b/
  --supplemental-mathematical-operators/
  --miscellaneous-symbols-and-arrows/
  --latin-extended-c/--georgian-supplement/
  --ethiopic-extended/--cyrillic-extended-a/
  --supplemental-punctuation/
  --cjk-radicals-supplement/--kangxi-radicals/
  --ideographic-description-characters/
  --cjk-symbols-and-punctuation/
  --hangul-compatibility-jamo/--bopomofo-extended/
  --cjk-strokes/--katakana-phonetic-extensions/
  --enclosed-cjk-letters-and-months/
  --cjk-compatibility/
  --cjk-unified-ideographs-extension-a/
  --yijing-hexagram-symbols/--cjk-unified-ideographs/
  --yi-syllables/--yi-radicals/--modifier-tone-letters/
  --latin-extended-d/--common-indic-number-forms/
  --devanagari-extended/--kayah-li/
  --hangul-jamo-extended-a/--myanmar-extended-b/
  --myanmar-extended-a）。
  各ヒントは代替先（スクリプトタグは選択しない／
  featureタグは有効化しない／カバレッジ選択なしで
  グリフはソースで宣言）まで名指しする。
- enum（enum表301→328件を実測）: --profile
  synthesize-new-font/draft-font/prototype-font
  →standalone、polish-existing/refine-existing/
  improve-existing→modify、determine-mode/infer-mode/
  guess-mode→auto、analyse-font/test-font/score-font/
  rank-fontは区別を名指し。--format
  textual-diagnostics/prose-report/narrative-report
  →text、machine-readable-json/structured-output/
  json-report→json、incremental-json/framed-json/
  enveloped-jsonはそのフレーミングがない旨。--mode
  retain-and-append/add-to-existing/
  insert-into-existing→keep-append、
  discard-and-replace/substitute-existing/
  swap-existing→replace、merge-all-instructions/
  combine-all-instructions/unite-instructions/
  coalesce-instructionsは両モードを名指し（preserve/
  retainは従来どおり無名）。--stab-host-time
  ban-host-time/block-host-time/stop-host-time
  →forbid、offset-host-time/reposition-host-time/
  sidestep-host-time→relocate、warn-host-time/
  report-host-time/record-host-timeはlog-onlyモードが
  ない旨（ignore/tolerateは従来どおり無名）。
- --selector-band: 長さ・体積・エネルギー・粘度・
  磁気・放射線・輝度・電力・質量・面積・時間単位36件
  （fathom/chain/rod/cubit/barrel/bushel/peck/
  tablespoon/teaspoon/hogshead/erg/dyne/poise/stokes/
  gauss/maxwell/oersted/curie/roentgen/stilb/lambert/
  horsepower/therm/carat/grain/dram/scruple/slug/
  quintal/barn/dunam/rood/lustrum/millennium/century/
  shake）は単位を名指し（数値は提案し返さない）、
  小数＋同単位（20.5fathom/20.5erg/20.5shake等）は
  修正形を名指し。
- 設定TOML: 上記80件を両階層（不在設定表1334→1414件を
  実測）、enum同上（gaspのretain-and-append・
  discard-and-replace・merge-all-instructions・
  coalesce-instructions含む）、引用selector_bandの
  単位・小数＋単位。
- 輪郭JSON: 上位・項目でスクリプトタグ/featureタグ/
  カバレッジ（camelCase）80件、頂点で同80件
  （余分フィールド集合と名指し候補タプルの両方へ
  追加）、kind語12件（latf/latg/cv62/
  latin1supplement/ipaextensions/greekandcoptic/
  hanguljamo/cjkstrokes/yisyllables/kayahli/
  myanmarextendeda/devanagariextended。type欄・
  配列頂点・onCurve文字列値の3か所）、文字列座標の
  単位・小数＋単位。コードはTH070のまま。
- 素文面のまま残したもの（既存ピン）: --bogus、
  --format yaml、--mode preserve、--stab-host-time
  ignore/tolerate、--selector-band inf/twenty、
  設定・輪郭のbogus。

## 性能（結果不変、実測のみ・保証宣言ではない）

- `_outline_note_lines`（truesharp.py）: 候補
  （glyph_name_suggestions）は先頭10件だけ表示される
  のに、従来は全候補のペア文字列を整形してから
  10件に切っていた。表示する10件だけ整形し、残り
  件数は候補リスト自体の長さから数えるようにした。
  表示ペア・残り件数・注記行は不変。
  等価性は旧アルゴリズム対出荷形でランダム500件
  （ignored/missing/候補の各リスト、空名・重複名・
  カンマや引用符を含む名前、候補0/1/9/10/11/30件
  含む）と境界・大きいケース8件（outlineなし、
  空outline、ignored/missingのみ、候補ちょうど10件／
  11件、空名候補11件、候補2588件、ignored/missing
  各2588件＋候補2588件）で注記行全体を比較し
  不一致0。
  実測（旧→新、μs/回、中央値／最小値、交互測定
  15回×200回（候補100件は2000回、11/10件は5000回、
  1件は10000回、空は20000回）、process_time）:
  - 候補2588件: 390.8/388.2 → 2.9/2.8
  - 候補2588件＋ignored/missing各2588件:
    394.0/387.0 → 6.4/6.3
  - 候補100件: 17.4/16.8 → 2.9/2.7
  - 候補11件: 2.9/2.9 → 2.8/2.7
  - 候補10件: 2.6/2.5 → 2.5/2.5
  - 候補1件: 0.9/0.9 → 0.9/0.9
  - ignored/missing各1件（候補は計算）:
    38.4/37.0 → 38.0/37.3
  - 空: 2.7/2.6 → 2.6/2.6
  候補が10件を超えるケースでは中央値・最小値とも
  大きく改善した（候補2588件で中央値約388μs/回）。
  候補10件以下・空のケースでは改善はなく、差は
  中央値で最大約0.1μs（測定ノイズの範囲。正直に
  記録する）。試して採用しなかった形として、
  `_field_detail` の不変量巻き上げ、
  `_check_counts` のzip転置＋min/max、
  `_caret_line` のCounter化、`_references_hint` の
  kind束縛、`_print_reference_listing` の単一
  カテゴリjoin回避、`_glyphs_snippet` の整列済み
  判定、`_reference_counts` のdict.get化はいずれも
  実測で遅いか微差だったため採用していない。

## テスト

- 新規 `test_compiler162_cli_d.py` 単独実行 **103/103 PASS**
  （正常入力3件の生成バイトは編集前SHA-256と一致を固定。
  hello 9d264320…、standalone-H ef754e1d…、
  modify hint-H a44655de…）。
- 既存関連を単独実行し全PASS:
  test_cli 60/60、test_outline_cli 38/38、
  compiler161_cli_d 105/105、160 92/92、159 90/90、
  158 91/91、157 94/94、156 96/96、155 90/90、
  154 84/84、153 75/75、152 79/79、151 90/90。
- 統合回帰・受け入れは系統Dで実行していない
  （統合側の担当）。
