# compiler150 系統A 実使用検証（第百四十八弾・保守モード）

beta2保守モード。能動的FAIL掘り（K08感度・敵対的
オブジェクト上書き）は行っていない。必須3用途を
compiler130〜149とは別の実例で実行した。意味論バグは
踏まず、修正は全て `diag_catalog.py` の診断表示・
具体策のみ（意味論・受理範囲・診断コード・終了コード
不変）。版番号は上げていない。GA宣言なし。

## 実使用3用途

1. チューリング完全で遊ぶ: ハフマン符号化（6記号、
   頻度 5/9/12/13/16/45。節点は tape の添字、重み・
   左右の子・親・有効フラグは別々の tape。併合
   5+9・12+13・14+16・25+30・45+55、符号長
   [4,4,3,3,3,1]、重み付き経路長 224、7記号の
   メッセージは 19 ビットを独立Python（heapq）
   シミュレーションで照合）。輪郭は eufm10
   （Euler Fraktur）の H（1輪郭）を借用し、併合
   回数で変位。生成グリフは .notdef/H/space、
   H の命令106バイト。
2. ヒンティングを楽にする: Noto Sans Runic Regular
   （UPEM 1000、94グリフ、fpgmなし）の
   ᚠ ᚡ ᚢ ᚣ（輪郭1/2/1/2、命令は当初空）。ᚠ にステム
   トークン 80.funits（VerticalPair.Leftmost.Width。
   Contour[0] の左辺 AlignToGrid 併記は TH068 競合と
   なるため外した）、ᚡ に ppem帯（9..13 / 14..24）。
   Modify keep-append で4文字の命令が 80/175/55/61
   バイト、CVTは無し→[80] になることを実測した。
3. 既存フォント改造: Noto Sans Armenian Regular
   （UPEM 1000、107グリフ）の ա（uni0561、命令
   93→148バイト）と բ（uni0562、116→171バイト）を
   keep-append。グリフ数と fpgm長（3,596バイト）は
   不変であることを実測した。

正常入力の生成バイトは編集前ベースラインとSHA-256一致:

- ハフマン: `851647af5fa61b8564504a49157545871c1be836826a9b53c042f5b567ba1a8a`
- ルーン文字: `33e15bbf01f2aa1f19e132fad7cd36cb0701de5cb5385ab95dd1f788ea68880e`
- Modify: `ebf67ce3a714a6d36cf48b424f9b05c210f0165fcb6e1e76366302a5d7105bdb`

## 踏んだ摩擦と修正（diag_catalog.py のみ）

- TH001: `huffman h;` / `prep { tree t; }` /
  node・heap・codebook・frequency・leaf 宣言が素
  だった。木・ヒープ・符号表型は無く節点は tape の
  添字、重み・親・左右の子は別 tape の要素である旨を
  案内。`var x: tree` / `node` / `codebook`
  （TH051）も同様に案内。
- TH057: `huffman(1)` / `build_tree(1)` / `merge(1)` /
  `encode(1)` / `decode(1)` / `compress(1)` /
  `frequency(1)`（decompress・code_length・
  prefix_code も）が素だった。構築は最小2つを走査で
  選ぶ併合ループ、符号化は親を辿る経路の左右を
  0/1 で置く形、頻度は重み要素・符号長は辿った段数
  である旨を案内。
- TH059: `node.left` / `node.right` / `node.depth`
  （Left・Right・Width へ誤誘導）/ `node.children` /
  `node.frequency`（child・leaf・code・codes・freq・
  symbol も素）が対象。節点は添字そのもの、重み・親・
  左右の子は別 tape の要素、深さ・符号長は数えた
  変数である旨を案内。
- TH004: `Fehu`/`Uruz`/`Thurisaz`/`Ansuz`/`Rune`/
  `Staff`/`Stave`/`Branch`/`Twig` が raw_pt 案内へ
  落ちていた。ルーン文字は主幹も枝も輪郭の集まり
  （主幹の太さは VerticalPair.Leftmost.Width）で
  ある旨を案内。Staff/Stave/Branch/Twig のような
  一般名はルーン文字グリフ上でのみ案内する。
  `Ayb`/`Ben`/`Gim`/`Armenian` と
  `Azu`/`Buky`/`Vede`/`Glagolitic` も raw_pt 案内へ
  落ちていた。アルメニア／グラゴル文字は文字名では
  選べず字形は輪郭の集まりである旨を案内。
- TH071: `fehu`/`feoh`/`uruz`/`thurisaz`/`ansuz`/
  `rune-fehu`/`runic-fehu` と `ayb`/`ben`/`gim`/
  `small-ayb`/`small-ben`/`small-gim`/
  `armenian-ayb`/`armenian-small-ayb`、`azu`/`buky`/
  `vede`/`glagolitic-azu` の別名解決を追加。
  post名 `uni16A0`（Noto Sans Runic）と
  `uni0561`/`uni0562`（Noto Sans Armenian）が
  そのまま解決することは実測済み。グラゴル文字の
  post名 `uni2C00` 等は Noto Sans Glagolitic で
  実測した形である。

## テスト

- 新規 `test_compiler150_realuse_a.py`: **52/52 PASS**
  （実フォント3件、ハフマン独立照合、実使用
  3用途とバイト不変、post名の解決、診断37件）。
- 回帰確認: `test_compiler149_realuse_a.py` 51/51 PASS、
  `test_compiler148_realuse_a.py` 52/52 PASS、
  `test_compiler147_realuse_a.py` 55/55 PASS。

## 残り・申し送り

- 実バグ（意味論）は踏んでいない。仕様判断・受理範囲
  変更が要る申し送りは新たに発生していない。
- 未検証: 生成フォントの実ラスタライザ描画、
  ハフマンの prep バイトコードを実インタプリタで
  実行した結果（独立Pythonシミュレーションとの
  照合と生成バイト不変まで）。TH071 のルーン文字
  post名は Noto Sans Runic、アルメニア文字 post名は
  Noto Sans Armenian、グラゴル文字 post名は
  Noto Sans Glagolitic で実測した形で、他フォント
  では post名が異なることがある。
- 編集は `diag_catalog.py`（自分の追加箇所のみ。
  `_consume` 系周辺には触っていない）、新規テスト、
  本報告のみ。他系統ファイルには触っていない。
  統合回帰全体・ZIP・pushは統合担当に委ねる。
