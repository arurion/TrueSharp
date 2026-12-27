# compiler137 系統A 実使用検証（beta2保守モード）

能動的FAIL掘りはせず（K08感度・敵対的オブジェクト探索なし）、
必須用途3つをcompiler130〜136とは別の実フォント・実例で端から
端まで通し、踏んだ摩擦のうち診断表示に直結するものを直した。
編集は `diag_catalog.py` と新規 `test_compiler137_realuse_a.py`
および本報告のみ（`truesharp.py`・`cli_config.py`・
`outline_input.py`・`examples/`・`docs/` は触っていない。
作業中に他系統がそれらを更新していた）。版番号は上げていない。
GA・凍結・完了宣言ではない。push・ZIP・統合報告更新は
していない。

compiler130〜136との差分: 130はDejaVu Sans/Serif・fib+Collatz、
131はLiberation Serif / Noto Sans・バブルソート・n/x/zero、
132はLiberation Sans Bold / FreeSans・Rule 110・m/u/k、
133はDejaVu Sans Mono / Liberation Sans Italic / FreeMono Bold・
ライフゲーム・a/t/s・M+w、134はLiberation Mono Bold Italic /
Liberation Serif Italic / Noto Serif Regular・Brainfuck・
b/d/p/q・S+2、135はDejaVu Serif Bold /
Liberation Sans Bold Italic / FreeSans Bold Oblique・
ラングトンのアリ・e/g/r・Z+7、136はLiberation Mono Italic /
DejaVu Sans Mono Bold Oblique / FreeSerif Bold Italic・
2カウンタ機械・@/%/&・W+4。本系統はLiberation Serif Bold
Italic / cmr10（Computer Modern）/ DejaVu Sans Bold、
アーベル砂山（sandpile）、`$`/`?`/`#`、ß+æのModifyである。

## 必須用途3つの実測（単発の壁時計）

### 1. チューリング完全で遊ぶ: アーベル砂山 64粒

9×9格子（tape要素81個）の中央に64粒を置き、4粒以上のセルが
上下左右へ崩れる安定化を繰り返した。Python側の独立
シミュレーションと一致し、6巡目（変化なしの確認巡を含む）で
安定、中央0・最大2・合計64。結果をグリフ `R`
（Liberation Serif Bold Italicから `--outline-font` で輪郭借用、
2輪郭）のcomputeで `ShiftX(cast<px>(centre % 3))`（=0px）の
変位に変えた。

- 成功、約0.42秒、出力5,200バイト、SHA-256
  `01241d4a12dd94e89c872fb1c3ebb7ee7fb4dfe914306b69a3a692a40032bfb3`
- 読み戻し: glyphOrder `[.notdef, R, space]`、R命令120バイト、
  fpgm 3,520バイト、prep 512バイト
- 途中の摩擦: 最初に輪郭借用を試したNoto Serif Display Boldは
  UPEM 1000≠2048でTH070拒否されたが、具体策が「2048固定・
  換算しない・Modifyを使う」を既に明示していたためそのまま
  書体を替えて通せた（修正不要の好例）。一方、結果確認の
  自然な書き方（`println`・`console.log`・`assert`）や
  `not true`、`foreach`、指数表記等は無言だった（下記）。

### 2. ヒンティングを楽にする: `$` / `?` / `#`

cmr10輪郭で `$`（3輪郭Extremes＋ppem帯9..12/13..20の
ShiftX）、`?`（2輪郭Extremes）、`#`（トークン
`stem=90.funits` を `Width.ConstrainTo` ＋2輪郭Extremes）を
1ソースに書いた。

- 成功、約0.68秒、出力1,812バイト、SHA-256
  `2c108a600933df59d1f3c68a5f49da44767f6c2042555d9e8bad2144493eccb8`
- 読み戻し: cvt `[90]`、`$` 命令82バイト、`?` 18バイト、
  `#` 55バイト
- 途中の摩擦: `Dot`・`TopEdge`・`StemWidth`・`Bounds` の
  ような部位セレクタ推測は、汎用具体策がraw_ptへ誘導して
  いた。`ShiftLeft()` は「もしかして `Shift`」と向きを落とす
  綴り推測、`ConstrainTo(stem)` の裸トークンは無言だった
  （下記）。

### 3. 既存フォントを改造する: DejaVu Sans Bold ß+æ

DejaVu Sans Bold（UPEM 2048、6,196グリフ）の `ß`
（post名 `germandbls`、1輪郭）と `æ`（post名 `ae`、3輪郭）へ
keep-appendで追加した。

- 成功、約4.5秒、出力702,308バイト、SHA-256
  `432da9104ac35c456b3b23877dbf4efee47a3bdc7975cc5525f3f5ac02a83bc3`
- 読み戻し: germandbls命令106→161バイト、ae 204→271バイト、
  グリフ数6,196不変、fpgm 172バイト不変
- 途中の摩擦: 先に試したIPAゴシック（あ・永）はpost形式2.0の
  追加名 `.null` が標準名と重なるためTH070拒否されたが、
  具体策が理由と代替（post名を直したコピーか別フォント）を
  既に明示していた（修正不要の好例）。一方 `glyph("ß")`＋
  `glyph("germandbls")`、`glyph("æ")`＋`glyph("ae")` の
  TH040は同一コードポイントであることが無言で、`glyph("ss")`
  も汎用だった（下記）。

## 踏んだ摩擦と修正（全て diag_catalog.py）

意味論のバグは踏まなかった。修正は全て診断表示で、
生成意味論・診断コード・終了コードは不変。

1. **誤誘導の是正（最重要）**:
   - `Dot` / `TopEdge` 等の `*Edge` / `StemWidth` /
     `Outline` / `Glyph` / `Bounds` / `BoundingBox` がTH004で
     raw_ptへ誘導されていた。ドットは独立輪郭、辺は
     Extremes、ステム幅はVerticalPair.Widthであることを明記。
   - `ShiftLeft()` が「もしかして `Shift`」と向きを落として
     推測されていた。`ShiftX(-0.5.px)` の符号で向きを表す
     形を明記（`MoveX` / `Nudge` / `ShiftUp` 等も同じ）。
   - `not true` は診断位置が次のトークンにずれ、既存の
     and/or/not具体策が出ていなかった。直前トークンも見る
     ようにした。
2. **他言語の癖・第6弾（TH001）**: `elsif` / `unless`、
   `foreach`、例外（try/catch/throw）、`import` / `include`、
   アクセス修飾子、ラムダ式、指数表記 `1e3`、8進 `0o17`、
   `.5.px`、`Array<...>` / `Vec<...>` のtape推測、文字列補間
   `${...}`、`$`始まりの名前、スプレッド・可変長引数 `...`
   （136で未対応と報告した分）、所属 `in`・`is` 演算子、
   Go式の戻り値型 `fn f() int`、`when (size)` にそれぞれ
   正しい形の具体策を追加。
3. **組み込み関数推測（TH057/TH010）**: `println` / `printf`
   等の出力、`assert`、`sqrt` / `pow` / `clamp` 等の数学関数、
   `exit` / `panic`、`Anchor(...)`、`console.log`、`Point[n]`
   に具体策を追加。`ConstrainTo(stem)` の裸トークン参照も
   tokens内だけでなくグリフ内でも `Tokens.stem` を名指し
   するようにした。
4. **セレクタ・メソッド（TH014）**: `Contour[0].Points[0]`、
   `Extremes.Left.X`、`Pin()` / `Lock()` / `SnapToPixel()` /
   `RoundToPixel()` / `AlignToGridX()` に代替を明記。
5. **グリフ名・重複（TH040/TH071）**: TH040の同一コード
   ポイント名指しを数字（`4`/`four`）から一般のpost名へ拡張
   （`ß`/`germandbls` U+00DF、`æ`/`ae` U+00E6、
   `§`/`section` U+00A7等、よくあるpost名のみ。未知の組は
   推測せず汎用のまま）。`glyph("ss")` は解決先
   `glyph("ß")` / `glyph("germandbls")` まで提示。

## 正常入力の生成バイト不変（修正前後SHA-256比較）

| ケース | バイト数 | SHA-256（前後同一） |
|---|---:|---|
| examples/hello.tsharp | 968 | `9d2643200f39f2b7…` |
| examples/compute.trs | 1,172 | `44429d537b01aa67…` |
| examples/turing-sieve.trs | 9,180 | `b066db33e566e705…` |
| 本系統 sandpile（Liberation Serif Bold Italic R） | 5,200 | `01241d4a12dd94e8…` |
| 本系統 $/?/#（cmr10） | 1,812 | `2c108a600933df59…` |
| 本系統 Modify DejaVu Sans Bold ß+æ | 702,308 | `432da9104ac35c45…` |

6件全て修正前後でSHA-256一致（本系統3件は修正前に生成した
出力との比較、他3件は既知ハッシュとの比較。新規テスト内で
再生成して照合している）。

## テスト

- 新規 `test_compiler137_realuse_a.py`: **61/61 PASS**
  （必須用途3つの端から端まで＋上記診断修正＋正常入力
  ハッシュ。壁時計約46秒）
- 既存 `test_cli.py`: 60/60 PASS
- 既存 `test_compiler136_realuse_a.py`: 60/60 PASS
- 統合回帰全体は統合担当の範囲（本系統では未実行）。

## 残課題・報告のみ（編集範囲外）

- 例外・ラムダ・foreach・中央/部位セレクタ等の言語拡張自体は
  仕様判断のため未実施。本系統では「無いことと代替」を診断で
  示すまで。
- UPEM 1000書体のStandalone輪郭借用と、post名 `.null` を持つ
  IPAゴシックのModifyは、いずれも具体策付きで拒否される
  現行仕様のまま（換算・正規化は意味論側の判断のため未実施）。
- TH040のpost名対応表はよくある名前だけに絞った。表に無い
  post名と文字の組は汎用診断のままである。
- 残FAIL・既知制限はLIMITATIONS.mdのとおり不変。
  型検査網羅性未証明、K08義務矛盾不在未証明、Lean未完等を
  本系統の実使用で解消したとは主張しない。
