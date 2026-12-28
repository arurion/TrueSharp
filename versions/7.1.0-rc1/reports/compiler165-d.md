# compiler165 系統D報告（診断・CLI使い勝手と性能）

beta2保守モード。能動的FAIL掘りはしていない。版番号・
仕様・診断コード・受理範囲・終了コード契約・生成バイトは
変更していない。触ったのは `truesharp.py`（未知フラグ表・
enum表・`_Parser.error` のenum分岐・selector-band単位・
`_glyph_name_suggestions` の `facts()`）、
`cli_config.py`（不在設定表・enum分岐・`_int_hint` 単位）、
`outline_input.py`（上位/項目/頂点の余分フィールド・kind語・
文字列座標単位）、新規 `test_compiler165_cli_d.py`、前弾までの
テスト `test_compiler164_cli_d.py`〜`test_compiler155_cli_d.py`
のヒント総数ピン（1685→1765、不在設定1574→1654、enumは
158〜164のみ382→409。本弾の追加でそのままでは落ちるためで、
期待緩和ではない）、本報告のみ（`diag_catalog.py`・
`examples/`・`docs/` は触っていない）。push・ZIP・統合
回帰はしていない。

## 診断・CLIヒント拡充

実測で素の文面を確認したもののみ追加した。無内容な
ヒント（「there is no X」だけ）は追加していない。
CLI未知フラグ候補は編集前に実CLIで確認し、既に
did-you-mean が出ていたもの（--tel/--nep/--sin/--fil/
--deu/--fra/--pol/--ron/--ell/--heb/--mkd/--bel は
--help/--version/--profile/--mode/--format 等への
誤誘導、--che は --check の一意な省略として受理）は
除外して差し替え、残り80件は全件が素の
`unrecognized arguments` で、設定・輪郭でも素の文面
だった。enum候補は編集前にCLI・設定の両方で確認し、
既に正しい案内が出ていたもの（fresh-font・
patch/tweak/adjust-existing・infer-mode・
survey/assess/evaluate/analyze-font・
readable/textual/prose-report・structured-json/report・
line-delimited-json・json-lines・newline-json・
stream-json・keep/retain-then-append・
swap-and-replace・consolidate/coalesce-instructions・
ban/bar/block/move-host-time・record/report-host-time
等）は除外して差し替え、残りは全件が素の選択肢列挙
だった（gaspでも素の文面）。単位36件は整数形・
小数形ともCLI・設定・輪郭の3か所で素の文面だった。
輪郭フィールドは上位・項目・頂点とも素の文面だった。

- CLI未知フラグ80件（ヒント表1685→1765件を実測）:
  言語コード語80件
  （--jpn/--kor/--zho/--ara/--urd/--fas/--hin/--ben/
  --tam/--kan/--mal/--guj/--pan/--ori/--asm/--mar/
  --mya/--khm/--tha/--vie/--ind/--msa/--spa/--ita/
  --por/--nld/--rus/--ukr/--bul/--srp/--hrv/--slv/
  --ces/--slk/--hun/--tur/--yid/--amh/--tir/--som/
  --hau/--yor/--ibo/--swa/--zul/--xho/--afr/--eus/
  --cat/--glg/--cym/--gle/--isl/--est/--lav/--lit/
  --fin/--swe/--dan/--nor/--fao/--mlt/--sqi/--kaz/
  --kir/--tgk/--uzb/--tuk/--aze/--tat/--bak/--ava/
  --lez/--dar/--inh/--kbd/--ady/--abk/--oss/--tgl）。
  各ヒントは代替先（言語選択なしでグリフはソースで
  宣言）まで名指しする。
- enum（enum表382→409件を実測）: --profile
  blank-font/scratch-font/empty-font→standalone、
  alter-existing/transform-existing/adapt-existing
  →modify、automatic-mode/default-mode/chosen-mode
  →auto、peek-font/glance-font/browse-font/view-font
  は区別を名指し。--format plain-text-report/
  written-report/verbal-report→text、parseable-json/
  coded-json/serialized-report→json、chunk-json/
  batch-json/packet-jsonはそのフレーミングがない旨。
  --mode append-preserving/append-without-removing/
  add-without-deleting→keep-append、
  overwrite-and-replace/
  overwrite-existing-instructions/
  substitute-new-instructions→replace、
  reconcile-instructions/integrate-instructions/
  intertwine-instructions/braid-instructionsは
  両モードを名指し（preserve/retainは従来どおり無名）。
  --stab-host-time enjoin-host-time/
  restrain-host-time/suppress-host-time→forbid、
  rehome-host-time/resettle-host-time/
  transplant-host-time→relocate、catalog-host-time/
  register-host-time/document-host-timeはlog-only
  モードがない旨（ignore/tolerateは従来どおり無名）。
- --selector-band: 長さ・体積・質量・面積・貨幣単位
  36件（shaku/ken/jo/ri/rin/go/sho/to/koku/monme/
  cun/chi/zhang/jin/liang/mu/qing/angula/hasta/
  yojana/kos/gaz/bigha/katha/wa/sen/yot/rai/ngan/
  mina/drachma/denarius/solidus/ducat/florin/
  thaler）は単位を名指し（数値は提案し返さない）、
  小数＋同単位（20.5shaku/20.5koku/20.5thaler等）は
  修正形を名指し。
- 設定TOML: 上記80件を両階層（不在設定表
  1574→1654件を実測）、enum同上（gaspの
  append-preserving・overwrite-and-replace・
  reconcile-instructions含む）、引用selector_bandの
  単位・小数＋単位。
- 輪郭JSON: 上位・項目で言語コード80件、頂点で
  同80件（余分フィールド集合と名指し候補タプルの
  両方へ追加）、kind語12件（jpn/kor/zho/ara/hin/
  ben/tam/kan/mal/tha/vie/ind。type欄・配列頂点・
  onCurve文字列値の3か所）、文字列座標の単位・
  小数＋単位。コードはTH070のまま。
- 素文面のまま残したもの（既存ピン）: --bogus、
  --format yaml、--mode preserve、--stab-host-time
  ignore/tolerate、--selector-band inf/twenty、
  設定・輪郭のbogus。

## 性能（結果不変、実測のみ・保証宣言ではない）

- `_glyph_name_suggestions` の `facts()`
  （truesharp.py）: 数字の有無を名前全体の
  `any(ch.isdigit() ...)` で見て、数字除去形を毎回
  `re.sub` で作っていたのを、文字数カウントの
  異なる文字集合から数字の有無を読み、数字のない
  名前（通常のグリフ名）は名前自体を除去形として
  `re.sub` を省く形にした。数字のある名前は従来
  どおり `re.sub` を通る。除去形・数字フラグ・
  スコア・閾値・提案は不変（非ASCII数字・
  `isdigit` だが `\d` に一致しない上付き数字含む）。
  等価性は旧アルゴリズム対出荷形でランダム500件
  （ignored/missingの各リスト、空名・区切り文字のみの
  名前・重複名・数字・非ASCII数字・区切り文字・
  casefoldで伸びる名前（ß/ﬁ/İ/Straße等）・繰り返し
  文字・非ASCII名含む）と境界・大きいケース30件
  （空、片側空、完全一致、case/区切り文字のみの差、
  数字のみの差、非ASCII数字のみの差、上付き数字の
  差、両側の同点、短い名前、区切り文字のみ対空、
  ß対ss・ﬁ対fi・Straße対strasse・İ対i̇、
  大リストガードの両側）で提案全体を比較し不一致0
  （合計530ケース）。
  実測（旧→新、μs/回、中央値／最小値、旧実装を
  同一プロセスで再構成して交互測定15回、timeit）:
  - 名前100×100（数字入り）:
    20492.4/19667.3 → 20042.2/19570.5
  - 小さい10×10: 344.3/338.1 → 348.2/339.6
    （差は測定ノイズの範囲。改善なしと正直に記録する）
  - 大リスト5000×5000（factsを通らない経路）:
    4288.2/4254.0 → 4326.5/4239.0（同上、改善なし）
  - 空: 2.2/2.1 → 2.1/2.0（同上、改善なし）
  `facts()` 単体（μs/名前、中央値／最小値、
  交互測定15回×3000回）:
  - 混在14名: 4.784/4.608 → 4.018/3.332
  - 数字なし12名: 4.917/4.109 → 3.402/3.236
  - 数字入り4名: 5.889/3.683 → 5.913/3.760
    （数字のある名前では `re.sub` を通るため改善は
    ない。正直に記録する）
  数字なし・混在では中央値・最小値とも改善し、
  ペア走査が主コストの100×100でも中央値・最小値
  とも小幅に改善した。小さい・大きい・空の
  ケースと数字入り単体では改善はない。

## テスト

- 新規 `test_compiler165_cli_d.py` 単独実行
  **140/140 PASS**（正常入力3件の生成バイトは
  編集前SHA-256と一致を固定。hello 9d264320…、
  standalone-H ef754e1d…、modify hint-H a44655de…）。
- 既存関連を単独実行し全PASS:
  test_cli 60/60、test_outline_cli 38/38、
  compiler164_cli_d 140/140、163 140/140、162 103/103、
  161 105/105、160 92/92、159 90/90、158 91/91、
  157 94/94、156 96/96、155 90/90。
- 統合回帰・受け入れは系統Dで実行していない
  （統合側の担当）。
