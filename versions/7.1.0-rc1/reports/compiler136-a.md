# compiler136 系統A 実使用検証（beta2保守モード）

能動的FAIL掘りはせず（K08感度・敵対的オブジェクト探索なし）、
必須用途3つをcompiler130〜135とは別の実フォント・実例で端から
端まで通し、踏んだ摩擦のうち診断表示に直結するものを直した。
編集は `diag_catalog.py` と新規 `test_compiler136_realuse_a.py`
および本報告のみ（`truesharp.py`・`cli_config.py`・
`outline_input.py`・`examples/`・`docs/` は触っていない。
作業中に他系統がそれらを更新していた）。版番号は上げていない。
GA・凍結・完了宣言ではない。push・ZIP・統合報告更新は
していない。

compiler130〜135との差分: 130はDejaVu Sans/Serif・fib+Collatz、
131はLiberation Serif / Noto Sans・バブルソート・n/x/zero、
132はLiberation Sans Bold / FreeSans・Rule 110・m/u/k、
133はDejaVu Sans Mono / Liberation Sans Italic / FreeMono Bold・
ライフゲーム・a/t/s・M+w、134はLiberation Mono Bold Italic /
Liberation Serif Italic / Noto Serif Regular・Brainfuck・
b/d/p/q・S+2、135はDejaVu Serif Bold /
Liberation Sans Bold Italic / FreeSans Bold Oblique・
ラングトンのアリ・e/g/r・Z+7。本系統はLiberation Mono Italic /
DejaVu Sans Mono Bold Oblique / FreeSerif Bold Italic、
2カウンタ（Minsky）機械の乗算、`@`/`%`/`&`、W+4のModifyである。

## 必須用途3つの実測（単発の壁時計）

### 1. チューリング完全で遊ぶ: 2カウンタ機械で12×9

tape要素4つをカウンタとし、外側カウンタを減らしながら
内側カウンタを結果と退避へ移し、退避から復元する繰り返しで
12×9=108を計算した。最終カウンタ [0, 9, 108, 0] で、
Python側の独立シミュレーションと一致。結果をグリフ `Q`
（Liberation Mono Italicから `--outline-font` で輪郭借用、
2輪郭）のcomputeで `ShiftX(cast<px>(result % 5))`（=3px）の
変位に変えた。

- 成功、約0.50秒、出力4,448バイト、SHA-256
  `61c0583a248e7ef85196c61273ee8dfea8576459e86cd4564836f04ac91bb71f`
- 読み戻し: glyphOrder `[.notdef, Q, space]`、Q命令120バイト、
  fpgm 2,989バイト、prep 268バイト
- 途中の摩擦: カウンタを進める自然な書き方（前置 `++x`、
  `c.push(1)`）がTH027「副作用のない式文」で削除を勧められ、
  `7 // 2` は行コメント化して次行で無言TH001だった。
  ラベル/goto・参照引数・波括弧省略等も無言だった（下記）。

### 2. ヒンティングを楽にする: `@` / `%` / `&`

DejaVu Sans Mono Bold Oblique輪郭で `@`（2輪郭Extremes＋
ppem帯9..12/13..20のShiftX）、`%`（5輪郭Extremes）、
`&`（トークン `stem=280.funits` を `Width.ConstrainTo` ＋
2輪郭Extremes）を1ソースに書いた。

- 成功、約0.49秒、出力1,652バイト、SHA-256
  `ddf7a7753c6409ca622141bfaae2fd34b048efcc3717d0f7deb2bfddef3597f2`
- 読み戻し: cvt `[280]`、`@` 命令74バイト、`%` 42バイト、
  `&` 43バイト
- 途中の摩擦: 最初は `@` にVerticalPair＋Baseline系で書き
  TH002で停止したが、具体策が輪郭ごとの両軸を既に説明して
  いたためそのまま直せた（修正不要の好例）。一方 `Center`
  セレクタ推測は「もしかして `Contour`」、`AlignLeft()` は
  「もしかして `Left`」と誤誘導だった（下記）。

### 3. 既存フォントを改造する: FreeSerif Bold Italic W+4

FreeSerif Bold Italic（UPEM 1000、3,998グリフ）の `W` と
`4`（post名 `four`、2輪郭）へkeep-appendで追加した。
`W` は尖った下端（y=-18）がBaseline帯域（±10）に入らず
最初TH004だったが、実測付き診断（帯域・最寄り辺・
`--selector-band 18` の代替）が既に出ていたため、
`Contour[0].Extremes.Bottom` / `.Top` へ切り替えて通した
（修正不要の好例）。

- 成功、約3.7秒、出力842,268バイト、SHA-256
  `c9dd5de4d11627a809e4f1cc9ddb4d2278a0479b8029328487ccbb21b3b79e63`
- 読み戻し: W命令170→243バイト、four 147→208バイト、
  グリフ数3,998不変、fpgm 613バイト不変

## 踏んだ摩擦と修正（全て diag_catalog.py）

意味論のバグは踏まなかった。修正は全て診断表示で、
生成意味論・診断コード・終了コードは不変。

1. **誤誘導の是正（最重要）**:
   - 前置 `++x` と `c.push(1)` / `append` / `fill` /
     `.increment()` がTH027で「副作用のない式文は削除」
     と言われていた。TH027に具体策を追加（`x += 1;`、
     tapeは固定長で要素代入）。
   - `Center` が「もしかして `Contour`」、`AlignLeft()` が
     「もしかして `Left`」、`Hint()` が「もしかして
     `Height`」と綴り推測されていた。中央セレクタ・
     Align系メソッド推測に正しい代替を明記。
   - `x?.z` / `x ?? 1` が三項演算子と診断されていた。
     `?.` / `??` 専用の具体策に分離。
   - `7 // 2` / `x //= 2` は `//` が行コメントのため
     次行で無言TH001だった。ソース内の形から
     「`//` は行コメント、除算は `/`」を出す。
   - `LeftSideBearing` / `AdvanceWidth` がraw_ptへ
     誘導されていた。metrics宣言であることを明記。
2. **他言語の癖・第5弾（TH001）**: ラベル・`goto`・
   ラベル付きbreak、`loop` / `until` / `match`、参照引数
   `ref`、仮引数の既定値、名前付き引数、if/while/elseの
   波括弧省略、連鎖代入、条件式内の複合代入、カンマ演算子、
   変数の複数宣言、辞書リテラル、`:=`、範囲式 `0..3` に
   それぞれ正しい形の具体策を追加。宣言行のセミコロン欠落
   （直前行が `)` 終わりでない形）も名指しできるようにした。
3. **セレクタ・輪郭（TH004/TH014/TH108/TH001）**:
   `Extremes.Center` / `VerticalPair.Middle` /
   `HorizontalBar.Center`、`Contour.All`、`Contour[0..4]`、
   負の `Contour[-1]`（末尾指定不可）に代替を明記。
4. **配置・宣言形（TH001）**: glyph内の `advance = ...`、
   metrics内の `width`、glyph内の `kerning`、when帯の
   `in 9..=12`、tokens内のval欠落・型注釈に正しい形を明記
   （ブロック内判定は `_inside_named_block` を追加）。
5. **グリフ名・重複（TH071/TH040/TH018/TH021）**:
   `uni0057` / `U+0057` は解決先 `glyph("W")` まで復号して
   提示、`W.alt` は代替名が解決されないことを明記。
   `glyph("4")`＋`glyph("four")` は同一コードポイント
   U+0034であることを名指し。関数オーバーロード不可を明記。
   戻り値型あり関数の裸 `return;` は、従来パターンが
   `fn 名(...) {` 前提で具体策自体が出ていなかったのを修正。

## 正常入力の生成バイト不変（修正前後SHA-256比較）

| ケース | バイト数 | SHA-256（前後同一） |
|---|---:|---|
| examples/hello.tsharp | 968 | `9d2643200f39f2b7…` |
| examples/compute.trs | 1,172 | `44429d537b01aa67…` |
| examples/turing-sieve.trs | 9,180 | `b066db33e566e705…` |
| 本系統 minsky（Liberation Mono Italic Q） | 4,448 | `61c0583a248e7ef8…` |
| 本系統 @/%/&（DejaVu Sans Mono Bold Oblique） | 1,652 | `ddf7a7753c6409ca…` |
| 本系統 Modify FreeSerif Bold Italic W+4 | 842,268 | `c9dd5de4d11627a8…` |

6件全て修正前後でSHA-256一致（本系統3件は修正前に生成した
出力との比較、他3件は既知ハッシュとの比較。新規テスト内で
再生成して照合している。他系統の `truesharp.py` 更新後にも
新規テストで再照合し一致を確認）。

## テスト

- 新規 `test_compiler136_realuse_a.py`: **60/60 PASS**
  （必須用途3つの端から端まで＋上記診断修正＋正常入力
  ハッシュ。壁時計約30秒）
- 既存 `test_cli.py`: 60/60 PASS
- 既存 `test_compiler135_realuse_a.py`: 45/45 PASS
- 統合回帰全体は統合担当の範囲（本系統では未実行）。

## 残課題・報告のみ（編集範囲外）

- ラベル・参照引数・中央セレクタ・全輪郭一括指定等の
  言語拡張自体は仕様判断のため未実施。本系統では
  「無いことと代替」を診断で示すまで。
- `//` 床除算の診断位置自体（次行）は意味論側の問題で
  未修正。具体策で原因は名指しできるようになった。
- 可変長引数・スプレッド・文字列補間・`$` 変数名は
  今回の実使用の流れでは踏まなかったため未対応（無言TH001
  のまま）。
- 残FAIL・既知制限はLIMITATIONS.mdのとおり不変。
  型検査網羅性未証明、K08義務矛盾不在未証明、Lean未完等を
  本系統の実使用で解消したとは主張しない。
