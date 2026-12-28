# compiler160 系統D報告（診断・CLI使い勝手と性能）

beta2保守モード。能動的FAIL掘りはしていない。版番号・
仕様・診断コード・受理範囲・終了コード契約・生成バイトは
変更していない。触ったのは `truesharp.py`（未知フラグ表・
enum表・`_Parser.error` のenum分岐・selector-band単位・
`_reference_counts`）、`cli_config.py`（不在設定表・
enum分岐・`_int_hint` 単位）、`outline_input.py`
（上位/項目/頂点の余分フィールド・kind語・文字列座標
単位）、新規 `test_compiler160_cli_d.py`、前弾テスト
`test_compiler159_cli_d.py`・前々弾
`test_compiler158_cli_d.py`・`test_compiler157_cli_d.py`・
`test_compiler156_cli_d.py`・`test_compiler155_cli_d.py` の
ヒント総数ピン（1285→1365、1174→1254、enumは158・159のみ
247→274。本弾の追加でそのままでは落ちるためで、期待緩和では
ない）、本報告のみ（`diag_catalog.py`・`examples/`・
`docs/` は触っていない）。push・ZIP・統合回帰は
していない。

## 診断・CLIヒント拡充

実測で素の文面（または誤った提案）を確認したもののみ
追加した。無内容なヒント（「there is no X」だけ）は
追加していない。CLI未知フラグ候補80件は編集前に全件を
実CLIで確認し、78件が素の `unrecognized arguments`、
--mro は誤った did-you-mean --mode、--ol-chiki は誤った
did-you-mean --no-check だった（ヒント表が優先され、
正しい不在案内に置き換わる）。enum候補は編集前に
CLI・設定の両方で確認し、既に正しい案内が出ていた
inspect/inspect-font/audit/audit-font/verify-font
（profile）、protect/guard（mode）、設定側で
did-you-mean 'json' が出ていた data-json/line-json
（format）は除外して差し替え、残りは全件が素の
選択肢列挙だった。単位36件は整数形・小数形とも
素の文面だった（設定 `_int_hint` でも空、輪郭の
文字列座標でも素文面）。

- CLI未知フラグ80件（ヒント表1285→1365件を実測）:
  OpenTypeスクリプトタグ18件（--aran/--cyrs/--dolo/
  --mro/--nko/--phlv/--qaac/--qaai/--rohg/--shui/--soyo/
  --tagl/--takr/--toto/--ugar/--vai/--zmth/--zsym）、
  featureタグ20件（--hngl/--pkna/--smpl/--vrtr/
  --cv30〜--cv45）、CSSテキストレイアウトプロパティ4件
  （--hyphenate-limit-zone/--hyphenate-limit-lines/
  --hyphenate-limit-last/--font-size-adjust）、
  Unicodeブロックカバレッジ語38件（--samaritan/
  --mandaic/--syriac/--thaana/--tagalog/
  --cypriot-syllabary/--old-italic/--gothic/--deseret/
  --avestan/--inscriptional-pahlavi/
  --inscriptional-parthian/--javanese/--kaithi/--lepcha/
  --ol-chiki/--rejang/--saurashtra/--sundanese/
  --tai-tham/--tai-viet/--batak/--brahmi/--chakma/
  --meroitic-cursive/--meroitic-hieroglyphs/--miao/
  --sharada/--sora-sompeng/--bamum/--bassa-vah/
  --caucasian-albanian/--duployan/--elbasan/--grantha/
  --pahaw-hmong/--pau-cin-hau/--psalter-pahlavi）。
  各ヒントは代替先（スクリプトタグは選択しない／
  featureタグは有効化しない／レイアウトはレイアウト
  エンジンの仕事／カバレッジ選択なしでグリフは
  ソースで宣言）まで名指しする。
- enum（enum表247→274件を実測）: --profile
  assemble-fresh-font/fabricate-font/originate-font
  →standalone、refurbish-existing/overhaul-font/
  rework-existing→modify、resolve-profile/
  determine-profile/infer-profile→auto、verify/
  scrutinize/scrutinize-font/appraise/appraise-font/
  assessは区別を名指し。--format
  narrative-diagnostics/prose-diagnostics/
  written-diagnostics→text、payload-json/record-json/
  document-json→json、json-per-line/streamed-json/
  chunked-jsonはそのフレーミングがない旨。--mode
  add-fresh-instructions/insert-fresh/
  append-fresh-instructions→keep-append、
  overwrite-all-instructions/substitute-everything/
  displace-instructions→replace、unify-instructions/
  fuse-instructions/amalgamate-instructions/
  blend-instructionsは両モードを名指し（preserve/
  retainは従来どおり無名）。--stab-host-time
  exclude-host-time/disallow-host-time/bar-host-time
  →forbid、defer-host-time/postpone-host-time/
  reschedule-host-time→relocate、observe-only/
  watch-only/monitor-coexistenceはlog-onlyモードが
  ない旨（ignore/tolerateは従来どおり無名）。
- --selector-band: 綴り出しデータ／レート・長さ・
  体積・質量・電気・時間・周波数単位36件
  （zettabyte/yottabyte/ronnabyte/quettabyte/zettabit/
  yottabit/ronnabit/quettabit/ebps/zbps/exameter/
  zettameter/yottameter/decameter/hectometer/exaliter/
  zettaliter/yottaliter/exagram/zettagram/yottagram/
  exavolt/zettavolt/yottavolt/femtoamp/attoamp/gigaamp/
  teraamp/gigaohm/teraohm/exasecond/zettasecond/
  yottasecond/exahertz/zettahertz/yottahertz）は単位を
  名指し（数値は提案し返さない）、小数＋同単位
  （20.5zettabyte/20.5ebps/20.5exahertz等）は
  修正形を名指し。
- 設定TOML: 上記80件を両階層（不在設定表1174→1254件を
  実測）、enum同上（gaspのadd-fresh-instructions・
  overwrite-all-instructions・unify-instructions/
  blend-instructions含む）、引用selector_bandの
  単位・小数＋単位。
- 輪郭JSON: 上位・項目でスクリプトタグ/featureタグ/
  CSS（camelCase）/カバレッジ（camelCase）80件、
  頂点で同80件（余分フィールド集合と名指し候補
  タプルの両方へ追加）、kind語12件（aran/zsym/cv30/
  hngl/vrtr/hyphenatelimitzone/fontsizeadjust/
  samaritan/cypriotsyllabary/olditalic/
  inscriptionalpahlavi/psalterpahlavi。type欄・
  配列頂点・onCurve文字列値の3か所）、文字列座標の
  単位・小数＋単位。コードはTH070のまま。
- 素文面のまま残したもの（既存ピン）: --bogus、
  --format yaml、--mode preserve、--stab-host-time
  ignore/tolerate、--selector-band inf/twenty、
  設定・輪郭のbogus。

## 性能（結果不変、実測のみ・保証宣言ではない）

- `_reference_counts`（truesharp.py）: カテゴリ列は
  生成側ではリストで、通常形は空か単一カテゴリであり、
  そのソート済み重複除去は自身と同一だが、従来は
  重複除去キャッシュ経路で作ってから走査していた。
  空／単一カテゴリのリスト（tupleも同様）は直接数え、
  複数カテゴリは従来どおりキャッシュ経由とした。
  あわせて貼り付け可能リストの和集合を、2つの集合と
  その和から、1つの集合への in-place update にした。
  カテゴリ挿入順・全カウントは不変。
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
    909.0/888.9 → 735.9/704.7
  - 参照2588件・除去可能全件・複数カテゴリ:
    1504.9/1432.0 → 1470.8/1368.5
  - 参照2588件・除去可能なし・対象2588件:
    832.4/756.9 → 608.6/595.9
  - 参照2588件・カテゴリなし・gid重複で和集合10件:
    781.4/739.9 → 590.7/566.6
  - 参照10件・除去可能半分: 4.9/4.8 → 4.4/4.3
  - 除去可能1件: 1.5/1.5 → 1.3/1.3
  - 空: 0.7/0.7 → 0.7/0.7
  大きいケースでは中央値・最小値とも改善した
  （単一カテゴリ半分で中央値約173μs/回、除去可能
  なしで約224μs/回、カテゴリなしで約191μs/回、
  複数カテゴリでも約34μs/回）。空ケースでは
  改善はなかった（測定分解能の範囲。正直に記録する）。

## テスト

- 新規 `test_compiler160_cli_d.py` 単独実行 **92/92 PASS**
  （正常入力3件の生成バイトは編集前SHA-256と一致を固定。
  hello 9d264320…、standalone-H ef754e1d…、
  modify hint-H a44655de…）。
- 既存関連を単独実行し全PASS:
  test_cli 60/60、test_outline_cli 38/38、
  compiler159_cli_d 90/90、158 91/91、157 94/94、
  156 96/96、155 90/90、154 84/84、153 75/75、
  152 79/79、151 90/90、150 392/392、149 245/245、
  148 164/164、147 100/100、146 80/80、145 69/69、
  144 70/70、143 61/61、142 80/80、141 67/67、
  140 82/82、139 80/80、138 58/58、137 68/68、
  136 43/43、135 31/31、134 32/32、133 42/42、
  132 26/26、131 51/51。
- 統合回帰・受け入れは系統Dで実行していない
  （統合側の担当）。
