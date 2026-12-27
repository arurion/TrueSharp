# compiler146 系統A 実使用検証（第百四十四弾・保守モード）

beta2保守モード。能動的FAIL掘り（K08感度・敵対的
オブジェクト上書き）は行っていない。必須3用途を
compiler130〜145とは別の実例で実行した。意味論バグは
踏まず、修正は全て `diag_catalog.py` の診断表示・
具体策のみ（意味論・受理範囲・診断コード・終了コード
不変）。版番号は上げていない。GA宣言なし。

## 実使用3用途

1. チューリング完全で遊ぶ: Levenshtein編集距離
   kitten→sitting（DP表を7×8で1本のtapeへ平坦化し、
   文字列は文字コード列の区画。距離3・dp[3][3]=1・
   dp[6][4]=3を独立Python DPで照合）。輪郭は
   DejaVu Sans Bold の E を借用し、距離で変位。
   この書体は compiler137 で Modify 対象として登場済み
   で、システム上の UPEM 2048 書体は compiler130〜145
   で何らかの役割で一巡しているため、新規なのは
   実例とグリフである（正直に明記する）。
2. ヒンティングを楽にする: Noto Sans Symbols2 Regular
   （UPEM 1000、2,674グリフ、fpgmなし）の
   ♠ ♥ ♦ ♣（各1輪郭、命令は当初空）。♠ にステム
   トークン 120.funits（VerticalPair.Leftmost.Width）、
   ♦ に ppem帯（9..13 / 14..24）。Modify keep-append
   で4スート全てに命令が入ることを実測した。
3. 既存フォント改造: Noto Sans Math Regular
   （UPEM 1000、2,655グリフ）の ∀（universal、
   命令45→106バイト）と ∑（summation、55→110バイト）
   を keep-append。グリフ数と fpgm長（3,596バイト）は
   不変であることを実測した。

正常入力の生成バイトは編集前ベースラインとSHA-256一致:

- Levenshtein: `e37a81233a93c22e1ad034ca703e4ee083f14b61929df400ad3c8cbf77eaba41`
- スート: `9bc4ae402c27218358c2e1328aaaedd529e62910687d60e496a73d77b5f611cc`
- Modify: `cf8d09240cdce42ab65abb844bb881b2d87a0673b0c237a50464db9c9320b443`

なお通貨記号のヒンティングは compiler139 で既出のため
避け、Noto Sans Display / Noto Serif Display は
UPEM 1000 で Standalone 輪郭入力に使えないこと
（TH070、具体策付きで拒否）を実測して題材を変えた。

## 踏んだ摩擦と修正（diag_catalog.py のみ）

- TH001: `string a = "kitten";` / `str a = ...` と
  C式配列 `int dp[7][8];` が素だった
  （`var a: string` は TH051 で説明済み）。文字列型は
  無く文字コード列を tape 区画へ置く旨、配列は tape
  だけである旨を案内。
- TH057: `levenshtein(1, 2)` / `edit_distance(1, 2)` /
  `editDistance(1, 2)` が素だった。DP表の平坦化と
  3候補の if 比較である旨を案内。
- TH059: `data.distance` / `data.char_at(0)` /
  `data.charAt(0)` / `data.substring(0, 2)` が素だった。
  距離は DP 表の要素そのもの、文字列操作は無く
  コード列の区画である旨を案内。
- TH004: `Spade`/`Heart`/`Diamond`/`Club`/`Suit`/
  `Lobe` と `Universal`/`ForAll`/`Quantifier`/
  `Summation`/`Sigma` が raw_pt 案内へ落ちていた。
  スートは茎・丸みも含め1輪郭（茎の太さは
  VerticalPair.Leftmost.Width）、量化子・総和記号は
  独立した輪郭、∑ は Σ と別グリフである旨を案内。
- TH071: `black-spade-suit`/`spade-suit`/
  `black-heart-suit`/`heart-suit`/`black-diamond-suit`/
  `black-club-suit`/`for-all`/`universal-quantifier`/
  `summation-sign`/`n-ary-summation`/`exists`/
  `existential-quantifier`/`there-exists` の別名解決を
  追加。post名 `spade`/`heart`/`diamond`/`club` と
  `universal`/`summation`/`existential` がそのまま
  解決することは実測済み。

## テスト

- 新規 `test_compiler146_realuse_a.py`: **49/49 PASS**
  （実フォント3件、Levenshtein独立照合、実使用3用途と
  バイト不変、post名の解決、診断34件）。
  初回実行時は他系統の編集中に `truesharp.py` が
  一時的に構文エラーとなり48/49だったが、再実行で
  49/49を確認した。
- 回帰確認: `test_compiler145_realuse_a.py` 51/51 PASS、
  `test_compiler144_realuse_a.py` 45/45 PASS、
  `test_compiler143_realuse_a.py` 42/42 PASS。

## 残り・申し送り

- 実バグ（意味論）は踏んでいない。仕様判断・受理範囲
  変更が要る申し送りは新たに発生していない。
- 未検証: 生成フォントの実ラスタライザ描画、
  Levenshteinの prep バイトコードを実インタプリタで
  実行した結果（独立Python DPとの照合と生成バイト
  不変まで）。
- 編集は `diag_catalog.py`（自分の追加箇所のみ）、
  新規テスト、本報告のみ。他系統ファイルには触って
  いない。統合回帰全体・ZIP・pushは統合担当に委ねる。
