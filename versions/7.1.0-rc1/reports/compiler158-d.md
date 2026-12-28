# compiler158 系統D報告（診断・CLI使い勝手と性能）

beta2保守モード。能動的FAIL掘りはしていない。版番号・
仕様・診断コード・受理範囲・終了コード契約・生成バイトは
変更していない。触ったのは `truesharp.py`（未知フラグ表・
enum表・`_Parser.error` のenum分岐・selector-band単位・
`_references_hint`）、`cli_config.py`（不在設定表・
enum分岐・`_int_hint` 単位）、`outline_input.py`
（上位/項目/頂点の余分フィールド・kind語・文字列座標
単位）、新規 `test_compiler158_cli_d.py`、前弾テスト
`test_compiler157_cli_d.py`・前々弾
`test_compiler156_cli_d.py`・`test_compiler155_cli_d.py`
のヒント総数ピン各2件（1125→1205、1014→1094。本弾の
追加でそのままでは落ちるため）、本報告のみ
（`diag_catalog.py`・`examples/`・`docs/` は触って
いない）。push・ZIP・統合回帰はしていない。

## 診断・CLIヒント拡充

実測で素の文面／誤誘導を確認したもののみ追加した。
無内容なヒント（「there is no X」だけ）は追加していない。
CLI未知フラグ候補80件は編集前に全件を実CLIで確認し、
77件が素の `unrecognized arguments`、--osma と --sora が
--format、--phlp が --help へ誤誘導されていた。enum候補は
--compose-font が既に区別を名指ししていたため除外し、
残りは全件が素の選択肢列挙だった。単位36件は整数形・
小数形とも素の文面だった（設定 `_int_hint` でも空）。

- CLI未知フラグ80件（ヒント表1125→1205件を実測）:
  OpenTypeスクリプトタグ36件（--geok/--newa/--olch/
  --orkh/--osge/--osma/--palm/--pauc/--perm/--phag/
  --phlp/--phnx/--plrd/--prti/--rjng/--runr/--samr/
  --sarb/--saur/--sgnw/--shaw/--sind/--sora/--sund/
  --sylo/--syrc/--tagb/--tale/--talu/--tang/--tavt/
  --tfng/--thaa/--tirh/--tnsa/--ugaa）、featureタグ
  16件（--ss11〜--ss18/--cv08〜--cv15）、
  CSSテキストレイアウトプロパティ11件
  （--text-underline/--text-emphasis-skip/
  --text-emphasis-skip-ink/--overflow-anchor/
  --overflow-block/--overflow-inline/
  --hyphenate-character/--white-space-collapse/
  --text-combine-upright/--ruby-merge/
  --font-variant-alternates）、Unicodeブロック
  カバレッジ語10件（--mongolian/--sinhala/--oriya/
  --cjk-unified/--combining-diacritical/
  --superscripts/--subscripts/--small-form-variants/
  --arabic-presentation/--runic）、カスタム
  バリエーション軸7件（--EDPT/--EHLT/--XROT/--YROT/
  --ZROT/--BLED/--SCAN）。各ヒントは代替先
  （スクリプトタグは選択しない／featureタグは
  有効化しない／レイアウトはレイアウトエンジンの
  仕事／カバレッジ選択なしでグリフはソースで宣言／
  軸選択なし）まで名指しする。
- enum（enum表192→221件を実測）: --profile
  craft-new-font/produce-new-font/create-fresh-font
  →standalone、fix-existing-font/tweak-existing/
  adjust-existing/repair-font/mend-font→modify、
  pick-font/select-font/choose-profile/auto-select/
  auto-pick→auto、examine/examine-font/analyze/
  analyze-font/report/verify-fontは区別を名指し。
  --format readable-diagnostics/human-diagnostics/
  text-diagnostics→text、json-diagnostics/
  single-object→json、minified-json/array-json/
  json-listはそのフレーミングがない旨。--mode
  add-instructions/insert-instructions/append-all
  →keep-append、swap-instructions/discard-existing
  →replace、combine-instructions/consolidate/guard/
  protectは両モードを名指し（preserve/retainは
  従来どおり無名）。--stab-host-time
  bar-coexistence/veto-coexistence/
  prevent-coexistence→forbid、bump-host-time/
  nudge-host-time/yield-host-time→relocate、
  note-only/record-only/flag-onlyはlog-onlyモードが
  ない旨（ignore/tolerateは従来どおり無名）。
- --selector-band: 二進データ／綴り出しデータ・長さ・
  体積・質量・電気・時間・周波数単位36件
  （zebibit/yobibit/kilobit/megabit/gigabit/terabit/
  petabit/exabit/femtometer/attometer/megameter/
  gigameter/microliter/nanoliter/picoliter/megaliter/
  nanogram/picogram/megagram/centigram/decigram/
  nanovolt/microvolt/megavolt/microamp/nanoamp/
  milliwatt/microwatt/gigawatt/millisecond/
  centisecond/decisecond/megahertz/gigahertz/
  millihertz/microhertz）は単位を名指し（数値は
  提案し返さない）、小数＋同単位
  （20.5zebibit/20.5kilobit/20.5gigahertz等）は
  修正形を名指し。
- 設定TOML: 上記80件を両階層（不在設定表1014→1094件を
  実測。EDPTは正規化キーedptで引く）、enum同上
  （gaspのadd-instructions・swap-instructions・
  combine-instructions/guard含む）、引用
  selector_bandの単位・小数＋単位。
- 輪郭JSON: 上位・項目でスクリプトタグ/featureタグ/
  CSS（camelCase）/カバレッジ（camelCase）/軸（両
  ケース）87件、頂点で同87件（余分フィールド集合と
  名指し候補タプルの両方へ追加）、kind語12件
  （geok/ugaa/ss11/cv08/edpt/xrot/cjkunified/
  smallformvariants/textunderline/overflowanchor/
  mongolian/runic。type欄・配列頂点・onCurve文字列値
  の3か所）、文字列座標の単位・小数＋単位。
  コードはTH070のまま。
- 素文面のまま残したもの（既存ピン）: --bogus、
  --format yaml、--mode preserve、--stab-host-time
  ignore/tolerate、--selector-band inf/twenty、
  設定・輪郭のbogus。既に区別が名指しされていた
  --profile compose-fontは追加していない。

## 性能（結果不変、実測のみ・保証宣言ではない）

- `_references_hint`（truesharp.py）: 貼り付け可能な
  対象リストのスニペットは20件以下のときだけ表示
  されるのに、従来は除去可能gidと対象の和集合を
  無条件にソートしてから件数を判定していた
  （除去可能なものが無くても和集合を構築していた）。
  和集合を先に数え、20件以下のときだけソートし、
  除去可能なものが無ければ構築自体をしないように
  した（集合・件数・ソート済みスニペット・文面は
  不変。gid／対象は生成側・設定側ともint）。
  等価性は旧アルゴリズム対出荷形でランダム500件
  （重複・降順gid、対象の重複・降順、20件境界を
  またぐ和集合含む）と境界・大きいケース4件
  （和集合ちょうど20件／21件、除去可能なし＋対象
  2588件、参照2588件）で不一致0。
  実測（旧→新、μs/回、中央値／最小値、交互測定
  25回×100回、小さいケースのみ2000回、
  process_time。参照2588件、対象[1,2]）:
  - 除去可能半分・gid相異なる:
    370.5/356.2 → 342.2/328.2
  - 除去可能全件・gid相異なる:
    358.7/342.1 → 307.2/293.0
  - 除去可能なし・対象[1,2]:
    334.7/327.8 → 335.2/325.2
  - 除去可能なし・対象2588件:
    425.6/411.9 → 336.1/326.7
  - 除去可能全件・gid重複で和集合10件:
    277.1/274.0 → 277.0/271.9
  - 和集合ちょうど20件: 8.6/8.5 → 8.4/8.3
  - 和集合21件: 4.6/4.5 → 3.6/3.6
  - 参照10件・除去可能半分: 5.4/5.3 → 5.3/5.2
  - 空: 1.2/1.2 → 0.6/0.6
  和集合が大きくソートが無駄になるケースでは
  中央値・最小値とも改善した（除去可能全件で
  中央値約52μs/回、除去可能なし＋対象2588件で
  約90μs/回）。和集合が小さいケース（重複で
  10件、除去可能なし＋対象2件）ではソート対象が
  小さい／無いため改善はなく、中央値で最大
  約0.5μs（0.2%未満）の差として測れた
  （測定ノイズの範囲も含む。正直に記録する）。
  小さいケースでの税は測れなかった。

## テスト

- 新規 `test_compiler158_cli_d.py` 単独実行 **91/91 PASS**
  （正常入力3件の生成バイトは編集前SHA-256と一致を固定。
  hello 9d264320…、standalone-H ef754e1d…、
  modify hint-H a44655de…）。
- 既存関連を単独実行し全PASS:
  test_cli 60/60、test_outline_cli 38/38、
  compiler157_cli_d 94/94、156 96/96、155 90/90、
  154 84/84、153 75/75、152 79/79、151 90/90、
  150 392/392、149 245/245、148 164/164、147 100/100、
  146 80/80、145 69/69、144 70/70、143 61/61、
  142 80/80、141 67/67、140 82/82、139 80/80、
  138 58/58、137 68/68、136 43/43、135 31/31、
  134 32/32、133 42/42、132 26/26、131 51/51。
- 統合回帰・受け入れは系統Dで実行していない
  （統合側の担当）。
