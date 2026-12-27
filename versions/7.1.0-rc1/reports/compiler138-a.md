# compiler138 系統A 実使用検証（beta2保守モード）

能動的FAIL掘りはせず（K08感度・敵対的オブジェクト探索なし）、
必須用途3つをcompiler130〜137とは別の実フォント・実例で端から
端まで通し、踏んだ摩擦のうち診断表示に直結するものを直した。
編集は `diag_catalog.py` と新規 `test_compiler138_realuse_a.py`
および本報告のみ（`truesharp.py`・`cli_config.py`・
`outline_input.py`・`examples/`・`docs/` は触っていない。
`diag_catalog.py` の `//` 具体策が文字列内・コメント内でも
出る件は系統B担当のため触っていない）。版番号は上げていない
（7.1.0-beta2のまま）。GA・凍結・完了宣言ではない。
push・ZIP・統合報告更新はしていない。

compiler130〜137との差分: 130はDejaVu Sans/Serif・fib+Collatz、
131はLiberation Serif / Noto Sans・バブルソート・n/x/zero、
132はLiberation Sans Bold / FreeSans・Rule 110・m/u/k、
133はDejaVu Sans Mono / Liberation Sans Italic / FreeMono Bold・
ライフゲーム・a/t/s・M+w、134はLiberation Mono Bold Italic /
Liberation Serif Italic / Noto Serif Regular・Brainfuck・
b/d/p/q・S+2、135はDejaVu Serif Bold /
Liberation Sans Bold Italic / FreeSans Bold Oblique・
ラングトンのアリ・e/g/r・Z+7、136はLiberation Mono Italic /
DejaVu Sans Mono Bold Oblique / FreeSerif Bold Italic・
2カウンタ機械・@/%/&・W+4、137はLiberation Serif Bold Italic /
cmr10 / DejaVu Sans Bold・アーベル砂山・`$`/`?`/`#`・ß+æ。
本系統はcmmi10 / OpenSymbol / DejaVu Sans Mono Oblique、
3状態ビジービーバー風機械、α/β/π、ø+£のModifyである。

## 必須用途3つの実測（単発の壁時計）

### 1. チューリング完全で遊ぶ: 3状態ビジービーバー風機械

41セルtape上で状態A/B/C/haltの機械を回した。Python側の独立
シミュレーションと一致し、13ステップで停止、1は6個。
結果をグリフ `x`（cmmi10から `--outline-font` で輪郭借用、
1輪郭）のcomputeで `ShiftX(cast<px>(ones % 3))`（=0px）の
変位に変えた（最適性・チャンピオンであることは主張しない）。

- 成功、約0.38秒、出力4,768バイト、SHA-256
  `9ae957627d41cee4fcd891442a081c86e5cbf0bee07e2fa1779e863c2c39c5f2`
- 読み戻し: glyphOrder `[.notdef, x, space]`、x命令149バイト、
  fpgm 3,115バイト、prep 327バイト
- 途中の摩擦: 停止・結果確認の自然な書き方（`halt;`・
  `pass;`・`nil`）や `function` / `def` / `x <- 2;` /
  `x as px` 等は無言だった（下記）。

### 2. ヒンティングを楽にする: α / β / π

OpenSymbol輪郭で `α`（2輪郭Extremes＋ppem帯9..11/12..18の
ShiftX）、`β`（トークン `stem=110.funits` を
`Width.ConstrainTo` ＋1輪郭Extremes）、`π`（2輪郭Extremes）を
1ソースに書いた。

- 成功、約0.6秒、出力1,652バイト、SHA-256
  `742f8dbb70e314f829daa66f08532e283249370c2ebd241d7ac43aceb835b70c`
- 読み戻し: cvt `[110]`、glyphOrder
  `[.notdef, uni03B1, uni03B2, uni03C0, space]`
- 途中の摩擦: 最初ppem帯を8..11と書くとTH206警告が出たが、
  具体策が帯域9〜56を既に明示していたため9..11へ直して
  警告なしで通せた（修正不要の好例）。`glyph("alpha")` も
  post名で解決した。一方 `Crossbar`・`Curve`・`Tail` は
  raw_ptへ誘導され、`TranslateX()`・`Link()`・`SetWidth()`・
  `Width = Tokens.stem`・when内 `case` 帯・`in [9..11]` は
  無言か誤誘導だった（下記）。

### 3. 既存フォントを改造する: DejaVu Sans Mono Oblique ø+£

DejaVu Sans Mono Oblique（UPEM 2048、2,710グリフ）の `ø`
（post名 `oslash`、3輪郭）と `£`（post名 `sterling`、1輪郭）へ
keep-appendで追加した。

- 成功、約2.2秒、出力249,976バイト、SHA-256
  `4a427e92c6419dd2bbe761ca845526fbf77073cba5b69ca897c3bb7e2786e605`
- 読み戻し: oslash命令109→176バイト、sterling 129→184バイト、
  グリフ数2,710不変、fpgm 139バイト不変
- 途中の摩擦: `glyph("pound")`・`glyph("GBP")`・
  `glyph("o-slash")`・`glyph("Greek_alpha")` は解決先が
  無言だった（下記）。

## 踏んだ摩擦と修正（全て diag_catalog.py）

意味論のバグは踏まなかった。修正は全て診断表示で、
生成意味論・診断コード・終了コードは不変。

1. **誤誘導の是正（最重要）**:
   - when (ppem) 内の `case 9..11 =>` が「switch/caseは
     ありません。if/else ifで」と案内されていた。when内では
     `in 9..11 =>` の帯形を案内するようにした。
   - `if (...) then { ... }` が「本体には波括弧が要ります」
     と、既にある波括弧を無いものとして案内していた。
     `then` 自体が無いことを案内するようにした。
   - `Crossbar` / `HorizontalStem` / `Curve` / `Tail` 等の
     部位セレクタ推測がraw_ptへ誘導されていた。横棒は
     HorizontalBar.Middle、その他はContour[i].Extremesで
     あることを明記。`SetWidth()` の「もしかして Width」
     （動詞落ち）も `.Width.ConstrainTo` へ直した。
   - `x <- 2;` は比較式として読まれ「副作用のない式文は
     削除」と案内されていた。`<-` 代入が無いことを明記。
2. **他言語の癖・第7弾（TH001）**: `function` / `def`、
   戻り値型を名前の前に書く形（`void step()` / `int step()`）、
   `global` / `local`、`yield`、`async`、`end`、単数形
   `token` 宣言、`<>`、`===` / `!==`、`as` キャスト・
   C形式キャスト・`cast(px, x)`、when帯の角括弧
   `in [9..11]` にそれぞれ正しい形の具体策を追加。
   診断位置が演算子・括弧の後ろにずれる形（`<>` の `>`、
   `(px)` の `px`、`cast(` の括弧）も拾う。
3. **未定義名（TH010/TH059）**: `halt` / `pass`（break・
   フラグで止める形）、`nil` / `undefined`、`StemPair` 等の
   型名をセレクタとして使う形、`x.toPx()` 等の変換メソッド
   に具体策を追加。
4. **セレクタ・メソッド（TH014/TH008）**: `TranslateX/Y`・
   `OffsetX/Y`・`MoveTo`（ShiftX/Yと符号）、`Link` / `Tie` /
   `AnchorTo`（InterpolateBetween / AlignToGrid）、
   `SetWidth` / `ConstrainWidth` 等、`.Width = Tokens.stem`
   代入（ConstrainTo形）に代替を明記。
5. **グリフ名（TH071）**: `pound` / `GBP`（£/sterling）、
   `o-slash` / `slash-o`（ø/oslash）、`Greek_alpha` 等
   （α/alpha等）へ解決先まで提示。表に無い別名は推測せず
   汎用のまま。

## 正常入力の生成バイト不変（修正前後SHA-256比較）

| ケース | バイト数 | SHA-256（前後同一） |
|---|---:|---|
| examples/hello.tsharp | 968 | `9d2643200f39f2b7…` |
| examples/compute.trs | 1,172 | `44429d537b01aa67…` |
| examples/turing-sieve.trs | 9,180 | `b066db33e566e705…` |
| 本系統 beaver（cmmi10 x） | 4,768 | `9ae957627d41cee4…` |
| 本系統 α/β/π（OpenSymbol） | 1,652 | `742f8dbb70e314f8…` |
| 本系統 Modify DejaVu Sans Mono Oblique ø+£ | 249,976 | `4a427e92c6419dd2…` |

6件全て修正前後でSHA-256一致（本系統3件は修正前に生成した
出力との比較、他3件は既知ハッシュとの比較。新規テスト内で
再生成して照合している）。

## テスト

- 新規 `test_compiler138_realuse_a.py`: **57/57 PASS**
  （必須用途3つの端から端まで＋上記診断修正＋正常入力
  ハッシュ。壁時計約26〜33秒）
- 既存 `test_compiler137_realuse_a.py`: 61/61 PASS
- 既存 `test_cli.py`: 60/60 PASS（単独実行。137と並行実行した
  1回はexit 2だったが、単独再実行で60/60を確認）
- 統合回帰全体は統合担当の範囲（本系統では未実行）。

## 残課題・報告のみ（編集範囲外）

- 例外・ラムダ・halt文・部位セレクタ等の言語拡張自体は
  仕様判断のため未実施。本系統では「無いことと代替」を診断で
  示すまで。
- TH071の別名対応表はよくある名前だけに絞った。表に無い
  別名は汎用診断のままである。
- `diag_catalog.py` の `//` 具体策が文字列内・コメント内でも
  出る件は系統B担当として触っていない。
- 残FAIL・既知制限はLIMITATIONS.mdのとおり不変。
  型検査網羅性未証明、K08義務矛盾不在未証明、Lean未完等を
  本系統の実使用で解消したとは主張しない。
