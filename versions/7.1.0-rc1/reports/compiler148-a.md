# compiler148 系統A 実使用検証（第百四十六弾・保守モード）

beta2保守モード。能動的FAIL掘り（K08感度・敵対的
オブジェクト上書き）は行っていない。必須3用途を
compiler130〜147とは別の実例で実行した。意味論バグは
踏まず、修正は全て `diag_catalog.py` の診断表示・
具体策のみ（意味論・受理範囲・診断コード・終了コード
不変）。版番号は上げていない。GA宣言なし。

## 実使用3用途

1. チューリング完全で遊ぶ: 8-queens を反復バックトラック
   （再帰なし、行添字の進退で探索。解92個、最初の解の
   列 [0,4,7,5,2,6,1,3] を独立した再帰Python
   シミュレーションで照合）。輪郭は DejaVu Serif Bold
   の Q（2輪郭）を借用し、最初の解の列で変位。
   生成グリフは .notdef/Q/space、Q の命令114バイト。
2. ヒンティングを楽にする: DejaVu Sans（UPEM 2048、
   6,253グリフ）の ♈ ♉ ♊ ♋（輪郭1/2/2/4、命令は
   当初空）。♉ にステムトークン 180.funits
   （VerticalPair.Leftmost.Width。CVTは255→256件で
   末尾が180）、♈ に ppem帯（9..13 / 14..24）。
   Modify keep-append で4記号の命令が 169/80/61/73
   バイトになることを実測した。
3. 既存フォント改造: FreeSerif（UPEM 1000、13,477
   グリフ）の ⚑（flagblack、命令61→116バイト）と
   ⚐（flagwhite、115→176バイト）を keep-append。
   グリフ数と fpgm長（613バイト）は不変であることを
   実測した。

正常入力の生成バイトは編集前ベースラインとSHA-256一致:

- 8-queens: `5a01956a45ad8d560d2322ce5e9665d65de90c49568d235e78d4f08cd68d6221`
- 黄道十二宮: `5845e2c6592659e671ebdb7072ddd41630ddcbcacddd0ecea17286f4831ea3cf`
- Modify: `c53fc7e11776ddbdedbfc551910e7e15cefe2259ede9ed2c8daf461b937e9582`

## 踏んだ摩擦と修正（diag_catalog.py のみ）

- TH001: `board<int, 8> col;` / `prep { Board board; }`
  が素だった。盤面型は無く配置は行ごとの列番号を tape
  要素で持つ旨を案内。`var b: board` / `var q: queens`
  （TH051）も同様に案内。
- TH057: `queens(8)` / `n_queens(8)` / `solve(8)` /
  `backtrack(0)` / `place(0, 0)` / `is_safe(0, 0)` /
  `conflicts(0, 0)` が素だった。探索は再帰なしの
  while ループ、衝突判定は同じ列か列差の絶対値と行差の
  比較である旨を案内。
- TH059: `col.row` / `col.column` / `col.diagonal` /
  `col.solutions` が素だった。配置は `col[row]`、
  解の個数は数えた変数そのものである旨を案内。
- TH004: `Aries`/`Taurus`/`Gemini`/`Cancer`/`Horn`/
  `Claw`/`Zodiac` と `Pole`/`Flagpole`/`Banner`/
  `Pennant` が raw_pt 案内へ落ちていた。黄道十二宮の
  記号は角・はさみも含め輪郭の集まり、旗は竿も布も
  輪郭の集まり（竿の太さは
  VerticalPair.Leftmost.Width）である旨を案内。
  `Flag` は ⚑ グリフ上でも音符の旗として説明されて
  いたため、旗グリフ上では旗として案内するよう分けた
  （音符グリフ上の従来案内は不変で、compiler145 の
  テストで確認済み）。
- TH071: `aries`/`taurus`/`gemini`/`cancer`/
  `zodiac-aries`/`black-flag`/`white-flag`/`flag`/
  `flag-black`/`flag-white` の別名解決を追加（黄道
  十二宮12件と旗の別名）。post名 `uni2648`/`uni2649`
  （DejaVu Sans）と `flagblack`/`flagwhite`
  （FreeSerif）がそのまま解決することは実測済み。

## テスト

- 新規 `test_compiler148_realuse_a.py`: **52/52 PASS**
  （実フォント3件、8-queens独立照合、実使用3用途と
  バイト不変、post名の解決、診断38件）。
- 回帰確認: `test_compiler147_realuse_a.py` 55/55 PASS、
  `test_compiler146_realuse_a.py` 49/49 PASS、
  `test_compiler145_realuse_a.py` 51/51 PASS。

## 残り・申し送り

- 実バグ（意味論）は踏んでいない。仕様判断・受理範囲
  変更が要る申し送りは新たに発生していない。
- 未検証: 生成フォントの実ラスタライザ描画、
  8-queens の prep バイトコードを実インタプリタで
  実行した結果（独立Pythonシミュレーションとの照合と
  生成バイト不変まで）。TH071 の黄道十二宮 post名は
  DejaVu Sans、旗 post名は FreeSerif で実測した形で、
  他フォントでは post名が異なることがある。
- 編集は `diag_catalog.py`（自分の追加箇所のみ）、
  新規テスト、本報告のみ。他系統ファイルには触って
  いない。統合回帰全体・ZIP・pushは統合担当に委ねる。
