# compiler161 系統D報告（診断・CLI使い勝手と性能）

beta2保守モード。能動的FAIL掘りはしていない。版番号・
仕様・診断コード・受理範囲・終了コード契約・生成バイトは
変更していない。触ったのは `truesharp.py`（未知フラグ表・
enum表・`_Parser.error` のenum分岐・selector-band単位・
`_reference_counts`）、`cli_config.py`（不在設定表・
enum分岐・`_int_hint` 単位）、`outline_input.py`
（上位/項目/頂点の余分フィールド・kind語・文字列座標
単位）、新規 `test_compiler161_cli_d.py`、前弾までの
テスト `test_compiler160_cli_d.py`・
`test_compiler159_cli_d.py`・`test_compiler158_cli_d.py`・
`test_compiler157_cli_d.py`・`test_compiler156_cli_d.py`・
`test_compiler155_cli_d.py` のヒント総数ピン
（1365→1445、1254→1334、enumは158・159・160のみ
274→301。本弾の追加でそのままでは落ちるためで、期待緩和では
ない）、本報告のみ（`diag_catalog.py`・`examples/`・
`docs/` は触っていない）。push・ZIP・統合回帰は
していない。

## 診断・CLIヒント拡充

実測で素の文面を確認したもののみ追加した。無内容な
ヒント（「there is no X」だけ）は追加していない。
CLI未知フラグ候補80件は編集前に全件を実CLIで確認し、
全件が素の `unrecognized arguments` だった（誤った
did-you-mean はなかった）。enum候補は編集前にCLI・
設定の両方で確認し、既に正しい案内が出ていた
compose-font/check-font/examine-font（profile）、
merge-instructions/combine-instructions（mode）、
displace-host-time（did-you-mean 'relocate'）、
warn-only（stab）は除外して差し替え、残りは全件が
素の選択肢列挙だった。単位36件は整数形・小数形とも
素の文面だった（設定 `_int_hint` でも空、輪郭の
文字列座標でも素文面）。

- CLI未知フラグ80件（ヒント表1365→1445件を実測）:
  OpenTypeスクリプトタグ11件（--bng2/--diac/--gujr2/
  --han2/--lao2/--mcre/--mly2/--mro2/--nko2/--shrd/
  --vai2）、featureタグ16件（--cv46〜--cv61）、
  CSS/SVGテキストプロパティ7件（--font-variant-math/
  --text-anchor/--dominant-baseline/
  --alignment-baseline/--baseline-shift/
  --glyph-orientation-horizontal/
  --glyph-orientation-vertical）、
  Unicodeブロックカバレッジ語46件
  （--linear-b-syllabary/--linear-b-ideograms/
  --aegean-numbers/--ancient-greek-numbers/
  --ancient-symbols/--phaistos-disc/--lycian/--lydian/
  --carian/--old-south-arabian/--old-north-arabian/
  --manichaean/--old-turkic/--old-hungarian/
  --hanifi-rohingya/--rumi-numeral-symbols/--yezidi/
  --arabic-extended-b/--devanagari-extended-a/
  --znamenny-musical-notation/--cypro-minoan/
  --old-uyghur/--tangut/--tangut-components/
  --khitan-small-script/--nushu/
  --shorthand-format-controls/--znamenny/
  --musical-symbols/--ancient-greek-musical-notation/
  --byzantine-musical-symbols/--counting-rod-numerals/
  --mathematical-alphanumeric-symbols/--mahjong-tiles/
  --domino-tiles/--playing-cards/
  --enclosed-alphanumeric-supplement/
  --enclosed-ideographic-supplement/
  --miscellaneous-symbols-and-pictographs/
  --transport-and-map-symbols/--alchemical-symbols/
  --geometric-shapes-extended/--supplemental-arrows-c/
  --supplemental-symbols-and-pictographs/
  --chess-symbols/
  --symbols-and-pictographs-extended-a）。
  各ヒントは代替先（スクリプトタグは選択しない／
  featureタグは有効化しない／レイアウトはレイアウト
  エンジンの仕事／カバレッジ選択なしでグリフは
  ソースで宣言）まで名指しする。
- enum（enum表274→301件を実測）: --profile
  construct-font/fashion-font/devise-font→standalone、
  touch-up-existing/fix-existing/revamp-existing
  →modify、deduce-profile/guess-profile/
  sniff-profile→auto、evaluate-font/rate-font/
  grade-font/judge-fontは区別を名指し。--format
  summary-diagnostics/report-diagnostics/
  display-diagnostics→text、summary-json/result-json/
  output-json→json、line-delimited-json/batched-json/
  paginated-jsonはそのフレーミングがない旨。--mode
  append-new-instructions/insert-new-instructions/
  add-extra-instructions→keep-append、
  replace-all-instructions/swap-all-instructions/
  clear-and-replace→replace、meld-instructions/
  join-instructions/knit-instructions/
  weave-instructionsは両モードを名指し（preserve/
  retainは従来どおり無名）。--stab-host-time
  prevent-host-time/prohibit-host-time/
  veto-host-time→forbid、transfer-host-time/
  carry-host-time/haul-host-time→relocate、
  log-host-time/alert-only/notify-onlyはlog-only
  モードがない旨（ignore/tolerateは従来どおり無名）。
- --selector-band: データ・レート・質量・電力・時間・
  周波数・体積・エネルギー・圧力・物質量・電気・
  速度単位36件（nibble/baud/ybps/qbps/rbps/gigagram/
  picowatt/nanowatt/terawatt/kilosecond/megasecond/
  gigasecond/femtohertz/femtoliter/gallon/stone/
  calorie/kilocalorie/kilojoule/kilopascal/mole/
  microfarad/nanofarad/picofarad/henry/millihenry/
  weber/siemens/becquerel/sievert/katal/ampere/
  decibel/diopter/kph/knot）は単位を名指し（数値は
  提案し返さない）、小数＋同単位（20.5nibble/
  20.5knot/20.5ampere等）は修正形を名指し。
- 設定TOML: 上記80件を両階層（不在設定表1254→1334件を
  実測）、enum同上（gaspのappend-new-instructions・
  replace-all-instructions・meld-instructions/
  weave-instructions含む）、引用selector_bandの
  単位・小数＋単位。
- 輪郭JSON: 上位・項目でスクリプトタグ/featureタグ/
  CSS（camelCase）/カバレッジ（camelCase）80件、
  頂点で同80件（余分フィールド集合と名指し候補
  タプルの両方へ追加）、kind語12件（bng2/vai2/cv46/
  fontvariantmath/textanchor/linearbsyllabary/
  musicalsymbols/chesssymbols/tangut/nushu/lycian/
  znamenny。type欄・配列頂点・onCurve文字列値の
  3か所）、文字列座標の単位・小数＋単位。コードは
  TH070のまま。
- 素文面のまま残したもの（既存ピン）: --bogus、
  --format yaml、--mode preserve、--stab-host-time
  ignore/tolerate、--selector-band inf/twenty、
  設定・輪郭のbogus。

## 性能（結果不変、実測のみ・保証宣言ではない）

- `_reference_counts`（truesharp.py）: グリフ件数は
  カテゴリ走査の後にジェネレータsumで参照列をもう
  1回走査して数えていた。カテゴリ走査の中で数える
  ようにした。全カウント・カテゴリ挿入順は不変。
  除去可能gidも同じ走査で集める形も試したが、
  除去可能が多いケースでリスト内包表記より遅く
  測れた（単一カテゴリ・除去可能半分で中央値
  約766μs/回対旧約740μs/回）ため、除去可能gidは
  リスト内包表記のまま残した。
  等価性は旧アルゴリズム対出荷形でランダム500件
  （重複カテゴリ、tuple/setカテゴリ、重複・降順gid
  含む）と境界・大きいケース6件（空、除去可能1件、
  除去可能なし＋対象2588件、カテゴリなし・gid重複で
  和集合10件、単一カテゴリ2588件、複数カテゴリ
  2588件）でカウント全体とカテゴリ順を比較し
  不一致0。
  実測（旧→新、μs/回、中央値／最小値、交互測定
  15回×200回、小さいケースのみ20000回、
  process_time）:
  - 参照2588件・除去可能半分・単一カテゴリ:
    736.7/718.5 → 715.2/692.9
  - 参照2588件・除去可能全件・複数カテゴリ:
    1368.8/1332.3 → 1331.9/1301.3
  - 参照2588件・除去可能なし・対象2588件:
    624.3/605.7 → 598.2/584.2
  - 参照2588件・カテゴリなし・gid重複で和集合10件:
    625.4/586.5 → 592.7/571.9
  - 参照10件・除去可能半分: 4.3/4.2 → 3.7/3.6
  - 除去可能1件: 1.4/1.3 → 1.1/1.0
  - 空: 0.7/0.7 → 0.4/0.4
  全ケースで中央値・最小値とも改善した（大きい
  ケースで中央値約22〜37μs/回）。改善なしのケースは
  なかった（試した除去可能gid統合形の悪化は上記の
  とおり正直に記録する）。

## テスト

- 新規 `test_compiler161_cli_d.py` 単独実行 **105/105 PASS**
  （正常入力3件の生成バイトは編集前SHA-256と一致を固定。
  hello 9d264320…、standalone-H ef754e1d…、
  modify hint-H a44655de…）。
- 既存関連を単独実行し全PASS:
  test_cli 60/60、test_outline_cli 38/38、
  compiler160_cli_d 92/92、159 90/90、158 91/91、
  157 94/94、156 96/96、155 90/90、154 84/84、
  153 75/75、152 79/79、151 90/90。
- 統合回帰・受け入れは系統Dで実行していない
  （統合側の担当）。
