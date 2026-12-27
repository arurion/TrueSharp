# compiler147 系統A 実使用検証（第百四十五弾・保守モード）

beta2保守モード。能動的FAIL掘り（K08感度・敵対的
オブジェクト上書き）は行っていない。必須3用途を
compiler130〜146とは別の実例で実行した。意味論バグは
踏まず、修正は全て `diag_catalog.py` の診断表示・
具体策のみ（意味論・受理範囲・診断コード・終了コード
不変）。版番号は上げていない。GA宣言なし。

## 実使用3用途

1. チューリング完全で遊ぶ: マンデルブロ集合の発散回数
   （固定小数点スケール1000、上限32回。c=(0,0)／
   (0.5,0.5)／(-1.6,0.1)／(1,1) で発散回数32／5／6／2を、
   切り捨て除算の独立Pythonシミュレーションで照合）。
   輪郭は Liberation Serif Bold の M を借用し、発散回数で
   変位。
2. ヒンティングを楽にする: Noto Sans Symbols2 Regular
   （UPEM 1000、2,674グリフ、fpgmなし）の
   ♙ ♘ ♖ ♗（輪郭2/5/7/8、命令は当初空）。♙ にステム
   トークン 90.funits（VerticalPair.Leftmost.Width。
   Contour[1] の左辺 AlignToGrid 併記は TH068 競合となる
   ため外した）、♘ に ppem帯（9..13 / 14..24）。
   Modify keep-append で4駒の命令が 80/193/91/97バイトに
   なることを実測した。
3. 既存フォント改造: FreeSans（UPEM 1000、8,536グリフ）の
   ☀（sun_black_rays、命令49→104バイト）と
   ☆（uni2606、143→204バイト）を keep-append。
   グリフ数と fpgm長（613バイト）は不変であることを
   実測した。

正常入力の生成バイトは編集前ベースラインとSHA-256一致:

- マンデルブロ: `6189fc7ccb59baa97c3666a2a47cfccab4769887318e3e78b7f0809870473cce`
- チェス駒: `fe838fde5125cba14cdc945b183abcd71b50eaa8c3dfd2fb1d983035441c3e2f`
- Modify: `4fd7780830992e51ff94e1eaccaaf1e6a2c1af65aada77072722aa9599b12688`

## 踏んだ摩擦と修正（diag_catalog.py のみ）

- TH001: `complex z = 0;` / `prep { Complex z; }` が素
  だった。複素数型は無く実部・虚部は固定小数点 int の組
  である旨を案内。`var z: complex`（TH051）も同様に案内。
- TH029: `float x = 0.5;` がリテラル位置で「.pxを付けよ」
  と誤案内していた（`var x: float` 形は説明済み）。
  float型自体が無い旨を案内するよう判定を拡張。
- TH057: `mandelbrot(0, 0)` / `escape_time(0, 0)` /
  `escapeTime(0, 0)` / `iterate(0, 0)` が素だった。
  反復は while、発散判定は x*x+y*y である旨を案内。
- TH059: `data.real` / `data.imag` / `data.magnitude` /
  `data.escape` が素だった。複素数は int の組、大きさは
  x*x+y*y、発散回数は反復回数の変数である旨を案内。
- TH004: `King`/`Queen`/`Rook`/`Bishop`/`Knight`/`Pawn`/
  `Crown`/`Base` と `Sun`/`Ray`/`Star`/`Cloud`/
  `Umbrella`/`Snowman` が raw_pt 案内へ落ちていた。
  チェスの駒は冠・台座も含め輪郭の集まり（台座の太さは
  VerticalPair.Leftmost.Width）、太陽・雲・星等は独立した
  輪郭である旨を案内。
- TH071: `white-chess-pawn`/`chess-pawn`/`white-knight`/
  `black-chess-knight`/`chess-knight`/`white-rook`/
  `black-sun-with-rays`/`sun`/`white-star`/`black-star`/
  `cloud`/`umbrella`/`snowman`/`white-chess-king` の
  別名解決を追加。post名 `uni2659`/`uni2658` と
  `sun_black_rays`/`uni2606` がそのまま解決することは
  実測済み（FreeSans では `uni2600` は解決されず
  `sun_black_rays` が正名）。

## テスト

- 新規 `test_compiler147_realuse_a.py`: **55/55 PASS**
  （実フォント3件、マンデルブロ独立照合、実使用3用途と
  バイト不変、post名の解決、診断40件）。
- 回帰確認: `test_compiler146_realuse_a.py` 49/49 PASS、
  `test_compiler145_realuse_a.py` 51/51 PASS、
  `test_compiler144_realuse_a.py` 45/45 PASS。

## 残り・申し送り

- 実バグ（意味論）は踏んでいない。仕様判断・受理範囲
  変更が要る申し送りは新たに発生していない。
- 未検証: 生成フォントの実ラスタライザ描画、
  マンデルブロの prep バイトコードを実インタプリタで
  実行した結果（独立Pythonシミュレーションとの照合と
  生成バイト不変まで）。
- 編集は `diag_catalog.py`（自分の追加箇所のみ）、
  新規テスト、本報告のみ。他系統ファイルには触って
  いない。統合回帰全体・ZIP・pushは統合担当に委ねる。
