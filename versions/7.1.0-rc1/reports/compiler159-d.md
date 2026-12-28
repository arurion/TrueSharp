# compiler159 系統D報告（診断・CLI使い勝手と性能）

beta2保守モード。能動的FAIL掘りはしていない。版番号・
仕様・診断コード・受理範囲・終了コード契約・生成バイトは
変更していない。触ったのは `truesharp.py`（未知フラグ表・
enum表・`_Parser.error` のenum分岐・selector-band単位・
`_print_reference_listing`）、`cli_config.py`（不在設定表・
enum分岐・`_int_hint` 単位）、`outline_input.py`
（上位/項目/頂点の余分フィールド・kind語・文字列座標
単位）、新規 `test_compiler159_cli_d.py`、前弾テスト
`test_compiler158_cli_d.py`・前々弾
`test_compiler157_cli_d.py`・`test_compiler156_cli_d.py`・
`test_compiler155_cli_d.py` のヒント総数ピン
（1205→1285、1094→1174、enumは158のみ221→247。
本弾の追加でそのままでは落ちるためで、期待緩和では
ない）、本報告のみ（`diag_catalog.py`・`examples/`・
`docs/` は触っていない）。push・ZIP・統合回帰は
していない。

## 診断・CLIヒント拡充

実測で素の文面を確認したもののみ追加した。無内容な
ヒント（「there is no X」だけ）は追加していない。
CLI未知フラグ候補80件は編集前に全件を実CLIで確認し、
全件が素の `unrecognized arguments` だった。enum候補は
--mode replace-all が既に正しい did-you-mean 'replace'
を出していたため除外し（overwrite-everything に
差し替え）、残りは全件が素の選択肢列挙だった。単位36件は
整数形・小数形とも素の文面だった（設定 `_int_hint` でも
空、輪郭の文字列座標でも素文面）。

- CLI未知フラグ80件（ヒント表1205→1285件を実測）:
  OpenTypeスクリプトタグ18件（--vith/--wara/--wcho/
  --xpeo/--xsux/--zanb/--zzzz/--olck/--tglg/--vaii/
  --byzm/--dev2/--mym2/--syre/--syrj/--syrn/--kawi/
  --nagm）、featureタグ19件（--ss19/--ss20/
  --cv16〜--cv29/--cfar/--psts/--rjmo）、
  CSSテキストレイアウトプロパティ11件
  （--text-kashida-space/--font-variant-emoji/
  --font-width/--text-decoration-skip/
  --text-decoration-skip-ink/--text-justify-trim/
  --font-synthesis-weight/--font-synthesis-style/
  --font-synthesis-small-caps/
  --font-synthesis-position/
  --hyphenate-limit-chars）、Unicodeブロック
  カバレッジ語32件（--canadian-syllabics/--ogham/
  --hanunoo/--buhid/--tagbanwa/--khmer/--limbu/
  --tai-le/--linear-b/--ugaritic/--shavian/--osmanya/
  --cypriot/--braille/--buginese/--coptic/
  --glagolitic/--tifinagh/--syloti-nagari/
  --old-persian/--kharoshthi/--balinese/--cuneiform/
  --phoenician/--phags-pa/--linear-a/
  --egyptian-hieroglyphs/--anatolian-hieroglyphs/
  --imperial-aramaic/--palmyrene/--nabataean/
  --hatran）。各ヒントは代替先（スクリプトタグは
  選択しない／featureタグは有効化しない／
  レイアウトはレイアウトエンジンの仕事／
  カバレッジ選択なしでグリフはソースで宣言）まで
  名指しする。
- enum（enum表221→247件を実測）: --profile
  make-fresh-font/build-fresh-font/compose-fresh-font
  →standalone、mend-existing/repair-existing/
  restore-font→modify、select-profile/pick-profile/
  decide-profile/detect-profile→auto、review/
  review-font/diagnose/diagnose-font/validate-font/
  check-onlyは区別を名指し。--format
  plain-diagnostics/console-diagnostics/
  terminal-diagnostics→text、structured-diagnostics/
  object-json→json、newline-json/json-stream/
  streaming-jsonはそのフレーミングがない旨。--mode
  add-new-instructions/insert-all/append-everything
  →keep-append、overwrite-everything/substitute-all
  →replace、merge-all/consolidate-instructions/
  shield/safeguardは両モードを名指し（preserve/
  retainは従来どおり無名）。--stab-host-time
  exclude-coexistence/disallow-coexistence/
  reject-host-time→forbid、push-host-time/
  slide-host-time/pull-host-time→relocate、
  trace-only/report-only/log-coexistenceは
  log-onlyモードがない旨（ignore/tolerateは
  従来どおり無名）。
- --selector-band: 二進データ／レート・長さ・体積・
  質量・電気・時間・周波数単位36件
  （zebibyte/yobibyte/exbibyte/pebibyte/tebibyte/
  gibibyte/mebibyte/kibibyte/tbps/pbps/zeptometer/
  yoctometer/terameter/petameter/hectoliter/
  decaliter/zeptoliter/yoctoliter/hectogram/
  decagram/femtogram/attogram/gigavolt/teravolt/
  picoamp/kiloamp/megaamp/kiloohm/megaohm/milliohm/
  attosecond/zeptosecond/terahertz/petahertz/
  nanohertz/picohertz）は単位を名指し（数値は
  提案し返さない）、小数＋同単位
  （20.5zebibyte/20.5tbps/20.5terahertz等）は
  修正形を名指し。
- 設定TOML: 上記80件を両階層（不在設定表1094→1174件を
  実測）、enum同上（gaspのadd-new-instructions・
  overwrite-everything・merge-all/shield含む）、引用
  selector_bandの単位・小数＋単位。
- 輪郭JSON: 上位・項目でスクリプトタグ/featureタグ/
  CSS（camelCase）/カバレッジ（camelCase）80件、
  頂点で同80件（余分フィールド集合と名指し候補
  タプルの両方へ追加）、kind語12件（vith/nagm/ss19/
  cv16/cfar/rjmo/textkashidaspace/fontvariantemoji/
  canadiansyllabics/linearb/ogham/braille。type欄・
  配列頂点・onCurve文字列値の3か所）、文字列座標の
  単位・小数＋単位。コードはTH070のまま。
- 素文面のまま残したもの（既存ピン）: --bogus、
  --format yaml、--mode preserve、--stab-host-time
  ignore/tolerate、--selector-band inf/twenty、
  設定・輪郭のbogus。既に正しい提案が出ていた
  --mode replace-allは追加していない。

## 性能（結果不変、実測のみ・保証宣言ではない）

- `_print_reference_listing`（truesharp.py）:
  貼り付け可能な対象リストのスニペットを
  `splitlines()` で数千行に割って本文へ extend し、
  最後の join で組み直していた。スニペットを本文の
  1要素として append し、総行数カウントには
  スニペット内の改行数を足すようにした（結合後の
  出力テキスト・総行数は不変。空スニペットは
  append しない）。
  等価性は旧アルゴリズム対出荷形でランダム500件
  （重複・降順gid、カテゴリ・理由の有無、対象の
  重複・降順含む）と境界・大きいケース5件（空、
  除去可能1件、除去可能なし＋対象2588件、除去可能
  全件・gid重複で和集合10件、参照2588件）で
  印刷テキスト全体を比較し不一致0。
  実測（旧→新、μs/回、中央値／最小値、交互測定
  15回×20回、小さいケースのみ2000回、
  process_time、出力はStringIOへ）:
  - 参照2588件・除去可能半分・対象[1,2]:
    2379.0/2316.1 → 2280.4/2203.8
  - 参照2588件・除去可能全件・対象[1,2]:
    2834.4/2739.2 → 2589.9/2507.8
  - 参照2588件・除去可能なし・対象2588件:
    1928.2/1874.9 → 1927.9/1875.9
  - 参照2588件・除去可能全件・gid重複で和集合10件:
    1785.7/1761.3 → 1803.4/1754.1
  - 参照10件・除去可能半分: 23.9/15.8 → 20.5/15.3
  - 除去可能1件: 6.8/6.7 → 6.8/6.7
  - 空: 4.2/3.6 → 4.1/3.7
  スニペットが大きいケースでは中央値・最小値とも
  改善した（除去可能全件で中央値約245μs/回、
  半分で約99μs/回）。スニペットが無い／小さい
  ケース（除去可能なし、gid重複で和集合10件、
  1件、空）では改善はなく、中央値で最大
  約18μs（約1%、gid重複ケース。最小値では
  約7μs速い）の差として測れた（測定ノイズの
  範囲も含む。正直に記録する）。

## テスト

- 新規 `test_compiler159_cli_d.py` 単独実行 **90/90 PASS**
  （正常入力3件の生成バイトは編集前SHA-256と一致を固定。
  hello 9d264320…、standalone-H ef754e1d…、
  modify hint-H a44655de…）。
- 既存関連を単独実行し全PASS:
  test_cli 60/60、test_outline_cli 38/38、
  compiler158_cli_d 91/91、157 94/94、156 96/96、
  155 90/90、154 84/84、153 75/75、152 79/79、
  151 90/90、150 392/392、149 245/245、148 164/164、
  147 100/100、146 80/80、145 69/69、144 70/70、
  143 61/61、142 80/80、141 67/67、140 82/82、
  139 80/80、138 58/58、137 68/68、136 43/43、
  135 31/31、134 32/32、133 42/42、132 26/26、
  131 51/51。
- 統合回帰・受け入れは系統Dで実行していない
  （統合側の担当）。
