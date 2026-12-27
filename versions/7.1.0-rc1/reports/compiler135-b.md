# compiler135 系統B（前弾申し送り処理）

beta2保守モード。能動的FAIL掘りはせず、compiler134統合報告と
系統A・B・Dの申し送りのうち、(1) 効いていない指定の警告の
残りで意図的無警告でないもの、(2) TH068競合対象の表示層での
名指しを処理し、(3) 複数compose文のTH050は仕様判断か慎重に
判定して材料整理に留め、(4) TH002再分類・高さセレクタ追加・
文字列リテラル等は仕様判断のため決めなかった。診断コード・
意味論・終了コード・生成バイトは変えていない。版番号は
上げていない（7.1.0-beta2のまま）。GA・凍結・完了宣言では
ない。push・ZIP・統合報告更新・統合回帰はしていない。
beta2成果物・rc64凍結ZIPには触れていない。

編集は `truesharp.py`（必要な最小限）、新規
`test_compiler135_handoff_b.py` と本報告のみ。
`diag_catalog.py`・`docs/`・`examples/` は触っていない
（文書同期は下記申し送り）。作業中、他系統も
`diag_catalog.py` 等を編集中だったため、本系統の変更は
該当箇所へ局所的に入れた。統合時の競合確認は統合担当の
範囲である。

## 1. 効いていない指定の警告の残り

compiler134で警告対象になったStandalone下のModify専用
CLIフラグと、Modify側auto-remove無効形を除き、CLI指定が
効かない組み合わせを棚卸しした。意図的な無警告
（既存固定・共有設定・条件未発生・否定形の意図充足）と
判定したものは変えず、残りの3形を警告するようにした。
いずれもCLIで指定した場合だけであり、設定由来の同組み
合わせは共有設定として無警告を維持する（compiler133/134
の原則）。警告はテキストではstderr、JSONでは `warnings`、
`--quiet` でも抑止しない。終了コード・生成バイト不変。

- **`--quiet` × JSON形式**: quietが抑止するのはテキスト
  成功サマリだけで、JSONサマリは常に出るため、CLIの
  `-q`／`--quiet` はJSON形式では完全に無効だった
  （実測: hello `--format json -q` はexit 0・警告なしで
  JSON全体が出ていた）。実効形式がJSON（CLI・設定の
  どちら由来でも）でCLI quietが真なら警告する。
  設定由来 `quiet = true` ＋CLI `--format json` は無警告、
  `--no-quiet` も無警告、テキスト形式のquietは従来どおり
  無言で成功サマリを抑止する。
- **`--check` × `--list-references`**: 一覧表示自体が
  出力を書かず終了コード（参照あり1・なし0）を決める
  ため、CLIの `--check` は追加の効果が無かった
  （実測: hint-H＋DejaVu Sansで両指定はexit 0・無警告）。
  警告する。設定由来 `check = true` ＋CLI
  `--list-references` は無警告。なお `--check`／
  `--list-references` 下の `-o` 無視は既存固定
  （test_compiler125）の意図的無警告として維持した。
- **`--mode` × `[modify.components]` 全上書き**:
  `--mode` はfpgm／prep／cvt／glyph_instrの既定を決める
  だけで、gaspは `--mode` に従わない（既定keep）。
  componentsで4件すべて上書きされていると、通常は設定に
  勝つCLIの `--mode` が何も動かせなかった（実測:
  全keep系components＋`--mode replace` はexit 0・無警告・
  752,812バイトで、`--mode` なしとバイト同一）。上書き
  値（`fpgm=keep, prep=keep, cvt=keep,
  glyph_instr=keep-append` 等）を名指しして警告する。
  部分上書き（残りは `--mode` が効く）と、設定由来
  `mode` ＋全上書きは無警告。

意図的無警告として維持し、テストで固定したもの:
`-o` の `--check` 下無視、`--verbose` 成功時無言
（内部エラー時の条件付き）、Modify下
`--no-auto-remove-referencing-glyphs`（除去しない意図が
充足される／設定のオプトインを切る形）、
`--stab-host-time`・`--allow-checksum-mismatch`・
`--selector-band` の条件未発生（stabなし・チェック
サム一致・帯域対象なしでは当然何も起きない）、
`auto` 下の `[modify]` 設定、設定由来auto_removeの
keep-append下無効（compiler134のとおり）。繰り返し
指定の後勝ち（argparse標準）と、設定内部で完結する
死んだ組み合わせ（`quiet`＋`format = "json"` 両方設定、
`mode`＋全components両方設定）も、共有設定の原則で
無警告のまま材料として残す。

棚卸しで見つけた非対称1件は材料整理に留めた: 設定由来
`outline_json` ＋Modify実行は使用法エラーexit 2になる
（CLIの `--outline-json` と同じ扱い）。`auto` 下の
`[modify]` 設定が共有設定として無警告で捨てられるのと
違い、Standalone用輪郭設定を持つ共有設定ではModify
実行が止まる。受理へ変える（警告して捨てる）のは
終了コード契約の変更であり、文書（cli-referenceの
「輪郭入力とModifyの組み合わせ」は使用法エラー）にも
出所の区別が無いため、本系統では決めていない。

## 2. TH068競合対象の名指し（表示層の候補列挙）

compiler134系統Aの申し送り「TH068は競合した頂点・軸・
相手の拘束を名指ししない」について、表示層
（`truesharp.py`）で可能な範囲を処理した。診断位置は
競合の一方（後の静的拘束文、または
InterpolateBetween文）を指すが、診断はコード＋位置
のみで、相手・頂点・軸はCLIへ届かない。正確な名指し
には検査側の拘束記録（頂点・軸・種別・相手位置）が
要り、それは中核側の変更である（下記材料）。

表示層では、位置なしTH004の帯域候補列挙と同じ
「候補と明示する」形で、同一グリフ内の他の静的拘束文
（グリフ直下／unsafe連鎖内のAlignToGrid／
ConstrainTo／InterpolateBetween）のうち、レシーバの
軸手がかり（VerticalPair／Left／Right＝X、
HorizontalBar／Baseline／CapHeight／Top／Bottom＝Y、
raw_pt＝両軸、1段別名は解決）が診断文と重なるものを
行番号と文面で列挙する注記を付けた。Standalone・
Modify両経路、テキストは先頭10件＋件数、JSONは
`diagnostics[].constraint_conflict`
（`glyph`／`statement_line`／`candidate_count`／
`candidates[]`）に全件と `cli_note` の同文が入る。

- 実測例: `VerticalPair.Leftmost.Width.ConstrainTo
  (Tokens.w);` ＋ `VerticalPair.Leftmost.Inner.
  AlignToGrid();` ＋ `Baseline.AlignToGrid();` では
  候補は3行目のWidth文だけ（BaselineはY軸のため
  除外）。別名形 `val stem = VerticalPair.Leftmost;`
  でも `stem.Width...` を候補に挙げる。
  InterpolateBetween競合ではraw_pt拘束文3件を列挙。
  候補12件ではテキスト10件＋他2件、JSONは全12件。
- 他の静的拘束文が無い場合は、同一文内の構成頂点
  重なり・退化した補間としてその文自体を見直すよう
  明記する（相手探しをさせない）。
- 軸手がかりで候補が空になるのに他の静的拘束文が
  ある場合は、読み違えた手がかりで相手を隠さない
  よう無条件に列挙へ戻す。診断位置が静的拘束文を
  指さない形では何も付けない（推測しない）。
- 候補列挙であり相手の断定ではないことを注記文面に
  明記した。診断コード・終了コード（1）・生成
  バイトは不変で、正常入力には注記も
  `constraint_conflict` も出ない。

正確な名指しの材料: 検査側は拘束ごとに
（頂点、軸、種別mdap/mdap0/mdrp/mirp、トークン、
位置、操作番号）を記録して競合位置を決めているが、
診断へは位置しか渡らない。中核で直すなら、競合した
組（頂点・軸・両文の位置と種別、同一操作内の重なり
か補間退化か）を診断詳細としてStandaloneとModify
（`ソース診断 TH068 (pos=N)` へ潰れる経路）の両方へ
通し、`diag_catalog.py` のTH068具体策も合わせて
更新することになる。本系統の編集範囲外のため
実施していない。

## 3. 複数compose文のTH050（判定と材料整理）

慎重に判定した結論: **仕様判断ではない。仕様の明文に
対する現行実装の未診断であり、実バグ／既知制限の
類である。ただし正しい修正は中核側であり、本系統の
編集範囲（`truesharp.py` 最小限）では安全に入れ
られないため、決めずに材料整理と現行挙動の固定に
留めた。**

- 仕様の明文: 4.2節「単一グリフ内における2回以上の
  `compose` 文の記述は `TH050`」、5.5.6節「単一の
  グリフ宣言内に複数の `compose` 文を記述することは
  できず、違反時は `TH050`」、7.1節のTH050定義にも
  「同一グリフ `compose`」の重複が含まれる。例・FAQも
  「compose文は1グリフに1つ」と案内している。
- 現行実測（未診断で受理・統合される）:
  Standaloneで `compose("A"); compose("acute" @(...));`
  と分割した形はexit 0・警告なしで、1文形と
  バイト同一（1,112バイト、SHA-256 `f42ba1e7…`、
  成分はA@(0,0)＋acute@(400,1550)）。Modifyでも
  DejaVu Sans `Aacute` の成分列を2文に分割した形が
  exit 0で受理される（752,728バイト）。
- 優先順位も現行は仕様と食い違う: 分割compose＋幾何
  セレクタは現行TH032だが、仕様5.5.6節は名前解決
  フェーズのTH050がTH032に優先すると明記する。
  分割compose＋未宣言成分は現行TH028（TH050と同
  フェーズのため、直す際は位置順等の確定が要る）。
  循環TH026に対してもTH050優先が明記されている。
- CLI層で塞がない理由: 事前検査でTH050を出すと
  他診断とのフェーズ優先をCLIが近似することになり、
  成功後だけ差し替えるとModifyは既に出力を書いた後
  で、直接APIとの受理差も生じる。どちらも中核の
  名前解決フェーズで直すのが正しく、CLIの継ぎ当ては
  優先順位の誤りを別の形で固定してしまう。
- 修正時の影響: 現在受理されている分割compose
  プログラムはTH050・exit 1になる（仕様適合化による
  破壊的変更）。1文形の生成バイト・診断は不変のはず
  で、本系統のテストが分割／1文のバイト同一と現行
  優先（TH032／TH028）を固定しているため、修正差分
  はそのまま測れる。LIMITATIONS／STATUSの残制限
  記載は中核修正まで残すのが妥当と考える（統合判断）。

## 4. 仕様判断のため決めていないもの（材料のみ）

- TH002の2形（Baseline.ShiftX単独・Standalone space
  compute）の再分類と診断位置: compiler134系統Bの
  材料整理のとおり未決定。現行分類（ShiftX単独は
  TH002）を新規テストで固定した。
- XHeight／Ascender／Descender／Overshoot等の高さ
  セレクタ追加: 未実施。現行はTH004で、代替
  （Contour[i].Extremes.Top/.Bottom等）の診断誘導は
  compiler134系統Aのとおり。現行TH004を固定した。
- 文字列・文字リテラル、tokensへのpx値: 未実施。
  `'+'` は現行TH001で数値43への誘導が出ることを
  固定した。
- 明示 `.notdef` の保持形、AGL表の完全一致等、
  compiler134統合報告の残制限は不変である。

## 契約の維持・正常入力バイト不変

- 終了コード契約不変: 新規警告は0（診断・使用法
  エラーと併出する場合はその終了コード）、TH068は1、
  分割composeの現行受理は0のまま。
- 診断コード不変（新規コードなし。警告はTHコードを
  持たないCLI警告、TH068候補は既存診断への注記と
  JSON詳細欄の追加）。
- 正常入力の生成バイトは修正前後でSHA-256一致:
  hello `9d264320…`（968バイト）、standalone-H
  `ef754e1d…`（1,012バイト）、DejaVuSans Modify
  hint-H `a44655de…`（752,812バイト）。警告が出る
  実行（全components＋`--mode replace`）でも
  `--mode` なしとバイト同一。
- stderr／JSONが増えるのは上記の警告・TH068注記
  のみで、該当条件のときだけ出る。正常時の形状は
  不変（`warnings`／`constraint_conflict` 自体が
  出ない）。

## テスト

- 新規 `test_compiler135_handoff_b.py`: **35/35 PASS**
  （quiet×JSONの警告と設定由来・否定形・テキストの
  無警告、警告共存、意図的無警告の固定、TH068候補
  のテキスト／別名JSON／補間／単独文／12件上限／
  Modify、分割composeの現行受理・バイト同一・現行
  優先、TH002／XHeight／文字リテラルの現行固定、
  正常入力ハッシュ3件、check×list-references、
  mode全上書きと部分上書き・設定由来の区別）。
- 関連既存スイート全てPASS: test_compiler134_handoff_b
  43/43、test_compiler134_cli_d 32/32、test_cli 60/60、
  test_compiler133_cli_d 42/42。統合回帰全体は統合
  担当の範囲（本系統では未実行）。

## 残課題・申し送り

- 文書同期（本系統は `docs/` 不触のため申し送り）:
  `docs/cli-reference.md`／`docs/faq.md` へ、新規
  警告3形（quiet×JSON、check×list-references、
  mode×全components上書き）と、TH068注記・JSON
  `constraint_conflict` 欄の記載が要る。あわせて
  `diag_catalog.py` のTH068具体策が候補注記の存在に
  触れるかは診断表示系統の判断。
- 複数compose文のTH050は上記材料のとおり中核
  （名前解決フェーズ）の修正待ち。仕様判断では
  ないが、受理中プログラムを止める変更のため、
  実施時期は統合・本人の判断。
- TH068の正確な競合対象（頂点・軸・相手文）名指しは
  上記材料のとおり中核の診断詳細拡張待ち。本系統の
  候補列挙はその代替であり、断定ではない。
- TH002再分類・高さセレクタ・文字列リテラル・
  tokens px値は仕様判断待ち（未決定・未変更）。
- 設定由来 `outline_json` ＋Modifyのexit 2と共有
  設定の非対称、設定内部で完結する死んだ組み合わせ
  の無警告は、上記材料のとおり判断待ち。
- 仕様変更履歴への追記要否は統合判断（言語条項・
  診断コード・生成意味論は不変、CLI警告と診断提示
  の拡張のみ）。
