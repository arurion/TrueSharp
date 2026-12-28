# compiler164 系統D報告（診断・CLI使い勝手と性能）

beta2保守モード。能動的FAIL掘りはしていない。版番号・
仕様・診断コード・受理範囲・終了コード契約・生成バイトは
変更していない。触ったのは `truesharp.py`（未知フラグ表・
enum表・`_Parser.error` のenum分岐・selector-band単位・
`_glyph_name_suggestions` の `normalized()`）、
`cli_config.py`（不在設定表・enum分岐・`_int_hint` 単位）、
`outline_input.py`（上位/項目/頂点の余分フィールド・kind語・
文字列座標単位）、新規 `test_compiler164_cli_d.py`、前弾までの
テスト `test_compiler163_cli_d.py`〜`test_compiler155_cli_d.py`
のヒント総数ピン（1605→1685、不在設定1494→1574、enumは
158〜163のみ355→382。本弾の追加でそのままでは落ちるためで、
期待緩和ではない）、本報告のみ（`diag_catalog.py`・
`examples/`・`docs/` は触っていない）。push・ZIP・統合
回帰はしていない。

## 診断・CLIヒント拡充

実測で素の文面を確認したもののみ追加した。無内容な
ヒント（「there is no X」だけ）は追加していない。
CLI未知フラグ候補80件は編集前に全件を実CLIで確認し、
全件が素の `unrecognized arguments` だった。enum候補は
編集前にCLI・設定の両方で確認し、既に正しい案内が出て
いたもの（keep-plus-append・retain-plus-append・
preserve-plus-append は設定側で did-you-mean
'keep-append'、json-form・line-json は設定側で
did-you-mean 'json'、inspect/examine/review/appraise/
audit/check/verify/validate/scrutinize-font、
chunked/batched/streamed/streaming-json、
blend/fuse/unify/weave/meld/merge/combine-instructions、
log-host-time 等）は除外して差し替え、残りは全件が素の
選択肢列挙だった。単位36件は整数形・小数形ともCLI・
設定・輪郭の3か所で素の文面だった。輪郭フィールドは
上位・項目・頂点とも素の文面だったが、項目レベルの
`tags` だけは既にグリフメタデータの具体ヒントが出て
いたため、その文面は不変のままテストで固定した
（上位・頂点の `tags` は今回新たに名指し）。

- CLI未知フラグ80件（ヒント表1605→1685件を実測）:
  OpenTypeスクリプトタグ8件（--gara/--gukh/--krai/
  --onao/--sunw/--todr/--tutg/--sidt）、
  Unicodeブロックカバレッジ語72件
  （--bhaiksuki/--marchen/--khmer-symbols/
  --ethiopic-extended-a/--meetei-mayek-extensions/
  --cjk-unified-ideographs-extension-b〜-i/
  --cjk-compatibility-ideographs-supplement/--tags/
  --variation-selectors-supplement/
  --supplementary-private-use-area-a/
  --supplementary-private-use-area-b/
  --symbols-for-legacy-computing/
  --symbols-for-legacy-computing-supplement/
  --ornamental-dingbats/--nag-mundari/--kirat-rai/
  --gurung-khema/--ol-onal/--sunuwar/--todhri/--garay/
  --tulu-tigalari/--egyptian-hieroglyphs-format-controls/
  --kana-supplement/--kana-extended-a/--kana-extended-b/
  --small-kana-extension/--cyrillic-extended-c/
  --arabic-mathematical-alphabetic-symbols/--wancho/
  --mende-kikakui/--adlam/--chorasmian/--signwriting/
  --latin-extended-h/--cyrillic-extended-d/
  --arabic-extended-d/--devanagari-extended-b/
  --myanmar-extended-d/
  --cjk-unified-ideographs-extension-j/
  --tangut-supplement/--nushu-supplement/
  --miscellaneous-symbols-supplement/
  --geometric-shapes-supplement/--supplemental-arrows-d/
  --miscellaneous-mathematical-symbols-c/
  --combining-diacritical-marks-extended-b/
  --canadian-aboriginal-syllabics-extended-b/
  --runic-supplement/--ogham-supplement/
  --tifinagh-supplement/--coptic-supplement/
  --glagolitic-supplement/--cuneiform-supplement/
  --egyptian-hieroglyphs-supplement/--linear-a-supplement/
  --braille-patterns-supplement/
  --musical-symbols-supplement/--chess-supplement/
  --hiragana-extended/--katakana-extended/
  --bopomofo-extended-b/--yi-syllables-supplement/
  --vai-extended/--cham-extended）。
  各ヒントは代替先（スクリプトタグは選択しない／
  カバレッジ選択なしでグリフはソースで宣言）まで
  名指しする。
- enum（enum表355→382件を実測）: --profile
  untouched-font/raw-font/unmodified-font→standalone、
  revise-existing/retouch-existing/amend-existing
  →modify、elect-mode/select-mode/decide-mode→auto、
  probe-font/scan-font/study-font/peruse-fontは区別を
  名指し。--format plain-report/human-report/
  human-readable-report→text、computer-readable-json/
  encoded-report/machine-readable-report→json、
  paged-json/entry-json/ndjson-jsonはそのフレーミングが
  ない旨。--mode add-and-keep/append-keeping/
  hold-and-append→keep-append、erase-and-replace/
  remove-and-replace/delete-and-replace→replace、
  harmonize-instructions/synthesize-instructions/
  interweave-instructions/entwine-instructionsは
  両モードを名指し（preserve/retainは従来どおり無名）。
  --stab-host-time proscribe-host-time/
  interdict-host-time/embargo-host-time→forbid、
  deport-host-time/exile-host-time/banish-host-time
  →relocate、flag-host-time/mark-host-time/
  annotate-host-timeはlog-onlyモードがない旨
  （ignore/tolerateは従来どおり無名）。
- --selector-band: 長さ・体積・質量・面積・時間単位
  36件（parasang/schoenus/stadion/orgyia/daktylos/
  amphora/metretes/choinix/cotyla/cyathus/sextarius/
  congius/modius/artaba/ephah/seah/omer/kor/lethek/
  talent/shekel/gerah/bekah/pim/obol/stater/aroura/
  iugerum/actus/clima/indiction/olympiad/saeculum/
  aeon/yuga/kalpa）は単位を名指し（数値は提案し
  返さない）、小数＋同単位（20.5parasang/
  20.5amphora/20.5kalpa等）は修正形を名指し。
- 設定TOML: 上記80件を両階層（不在設定表
  1494→1574件を実測）、enum同上（gaspのadd-and-keep・
  erase-and-replace・harmonize-instructions含む）、
  引用selector_bandの単位・小数＋単位。
- 輪郭JSON: 上位・項目でスクリプトタグ/カバレッジ
  （camelCase）80件、頂点で同80件（余分フィールド
  集合と名指し候補タプルの両方へ追加。項目の `tags`
  は既存のメタデータヒントが優先し不変）、kind語
  13件（gara/gukh/krai/onao/sunw/todr/tutg/sidt/
  bhaiksuki/marchen/khmersymbols/wancho/adlam。
  type欄・配列頂点・onCurve文字列値の3か所）、
  文字列座標の単位・小数＋単位。コードはTH070のまま。
- 素文面のまま残したもの（既存ピン）: --bogus、
  --format yaml、--mode preserve、--stab-host-time
  ignore/tolerate、--selector-band inf/twenty、
  設定・輪郭のbogus。

## 性能（結果不変、実測のみ・保証宣言ではない）

- `_glyph_name_suggestions` の `normalized()`
  （truesharp.py）: `[-_. ]` の削除を毎回 `re.sub` で
  行っていたのを、`str.translate` の削除表に替え、
  区切り文字を含まない名前（通常のグリフ名）は
  それも省いて `casefold()` だけにした。削除される
  文字集合は同一で、正規化形・スコア・閾値・提案は
  不変。
  等価性は旧アルゴリズム対出荷形でランダム500件
  （ignored/missingの各リスト、空名・区切り文字のみの
  名前・重複名・数字・区切り文字・casefoldで伸びる
  名前（ß/ﬁ/İ/Straße等）・繰り返し文字・非ASCII名
  含む）と境界・大きいケース28件（空、片側空、
  完全一致、case/区切り文字のみの差、数字のみの差、
  両側の同点、短い名前、区切り文字のみ対空、
  ß対ss・ﬁ対fi・Straße対strasse・İ対i̇、
  大リストガードの両側）で提案全体を比較し不一致0
  （合計528ケース）。
  実測（旧→新、μs/回、中央値／最小値、旧実装を
  同一プロセスで再構成して交互測定15回、
  process_timeではなくtimeit）:
  - 大リスト5000×5000（正規化が主コスト）:
    9402.4/9241.3 → 4269.0/4230.1
  - 名前100×100: 15067.8/14748.3 → 14816.3/14557.6
  - 区切り文字入り100×100:
    13428.9/13122.5 → 13156.4/12990.7
  - 小さい10×10: 1524.8/1516.2 → 1492.4/1483.1
  - 空: 1.9/1.9 → 2.0/2.0（差は測定ノイズの範囲。
    正直に記録する）
  `normalized()` 単体（μs/名前、中央値／最小値、
  交互測定15回×3000回）:
  - 混在14名: 0.782/0.769 → 0.336/0.330
  - 区切り文字入り: 1.041/1.020 → 0.899/0.888
  - 区切り文字なし: 0.639/0.617 → 0.147/0.141
  大リストでは中央値で約5.1ms/回改善し、ペア走査が
  主コストのケースでも中央値・最小値とも小幅に
  改善した。空ケースでは改善はない。

## テスト

- 新規 `test_compiler164_cli_d.py` 単独実行
  **140/140 PASS**（正常入力3件の生成バイトは
  編集前SHA-256と一致を固定。hello 9d264320…、
  standalone-H ef754e1d…、modify hint-H a44655de…）。
- 既存関連を単独実行し全PASS:
  test_cli 60/60、test_outline_cli 38/38、
  compiler163_cli_d 140/140、162 103/103、161 105/105、
  160 92/92、159 90/90、158 91/91、157 94/94、
  156 96/96、155 90/90。
- 統合回帰・受け入れは系統Dで実行していない
  （統合側の担当）。
