# compiler154 系統A 実使用検証（第百五十二弾・保守モード）

beta2保守モード。能動的FAIL掘り（K08感度・敵対的
オブジェクト上書き）は行っていない。必須3用途を
compiler130〜153とは別の実例で実行した。意味論バグは
踏まず、修正は全て `diag_catalog.py` の診断表示・
具体策のみ（意味論・受理範囲・診断コード・終了コード
不変）。版番号は上げていない。GA宣言なし。

## 実使用3用途

1. チューリング完全で遊ぶ: 反復クイックソート
   （Lomuto分割、未処理区間 lo/hi の組を tape 上の
   明示スタックへ積む。再帰なし）で
   [42, 7, 19, 73, 3, 58, 25, 11, 90, 34] を
   [3, 7, 11, 19, 25, 34, 42, 58, 73, 90] へ並べ替え、
   比較19回・交換14回を独立Pythonシミュレーションで
   照合。輪郭は Liberation Mono Bold Italic
   （UPEM 2048）の Q（2輪郭）を借用し、比較回数で変位。
   生成グリフは .notdef/Q/space、Qの命令114バイト、
   prep 795バイト。この書体ファイルはこれまで未使用。
2. ヒンティングを楽にする: Noto Sans Carian Regular
   （UPEM 1000、54グリフ）の 𐊠 𐊡 𐊢 𐊣
   （輪郭2/3/1/2、命令は当初44/57/55/43バイト）。
   𐊠 に ppem帯（9..13 / 14..24）、𐊢 にステム
   トークン 70.funits（VerticalPair.Leftmost.Width。
   同じトークンは 𐊡 では TH067 曖昧、𐊠 では TH004
   となるため 𐊢 に置いた）。Modify keep-append で
   4文字の命令が 219/124/131/104 バイト、既存CVTの
   末尾に 70 が追加され、fpgm長（3,596バイト）は
   不変であることを実測した。
3. 既存フォント改造: Noto Sans Cypriot Regular
   （UPEM 1000、60グリフ）の 𐠀（u10800、命令
   38→93バイト）と 𐠁（u10801、55→110バイト）を
   keep-append。グリフ数と fpgm長（3,596バイト）は
   不変であることを実測した。

実フォント3件はいずれも実在確認した（Liberation Mono
Bold Italic、Noto Sans Carian、Noto Sans Cypriot）。
カリア文字・キプロス音節文字（UPEM 1000）は
Standalone の輪郭借用には使えず（UPEM 2048固定）、
セレクタ・グリフ名の診断プローブにのみ使った。

正常入力の生成バイトは編集前ベースラインとSHA-256一致:

- クイックソート: `639140e8ef4406b914c3d6b8ecf3f4c01cf44f64fc28384aa69f310d94302074`
- カリア文字: `5248392802d6b90fe1a6496651b334cd2a70df93de7dd6de93f44f7a232247a0`
- Modify: `c4a18a097881384dba00db591a91a91c2ecfa335c887acd12e157a24af6fd4a2`

## 踏んだ摩擦と修正（diag_catalog.py のみ）

- TH001: `quicksort q;` / `sort s;` / `stack st;` /
  `pivot p;` / `partition part;` / `array a;` /
  `list a;` 宣言が素だった（`stack<...>` /
  `list<...>` は説明済み）。配列・スタック・ソート型
  自体が無く、対象列と未処理区間は tape の要素、
  ピボットとスタックポインタは int 変数、再帰は
  無い旨を案内。`var x: quicksort` 等（TH051）も
  同様に案内。
- TH057: `quicksort(1)` / `partition(1)` /
  `compare(1)` / `push(1)` / `pop(1)` / `reverse(1)`
  が素だった（`sort` / `swap` は説明済み）。分割は
  while ループと明示スタック、push/pop は tape と
  添字変数、逆順は両端を寄せる交換ループである旨を
  案内。
- TH059: `a.pivot` / `.stack` / `.sorted` / `.swap`
  が素で、`.top` は `Top` セレクタへの「もしかして」
  へ誤誘導されていた（`.push` / `.pop` / `.size` は
  説明済み、`.length` は実在）。対象列・スタックは
  tape の要素、ピボットは int 変数、先端は添字変数の
  下の要素である旨を案内（入口の正規表現の選択肢へも
  新フィールド名を追加）。
- TH004: `Carian`/`A`/`D`/`L`/`P2` と
  `Cypriot`/`Syllable`/`A`/`E`/`Pa`/`Ta` が raw_pt
  案内へ落ちており、キプロス音節文字の行での
  `Syllable` はチェロキー文字の分岐に拾われて
  誤誘導されていた。カリア文字・キプロス音節文字は
  文字名・音節名では選べず字形は輪郭の集まりである
  旨を案内。一般名（A/D/L/P2、A/E/Pa/Ta）と
  `Syllable`（キプロス側）は同行にその文字体系の
  グリフがある場合だけに限定し、チェロキー文字行での
  `Syllable` 案内は不変であることをテストで固定した。
- TH071: `carian-a`/`carian-p2`/`carian-d`/
  `carian-l`、`cypriot-a`/`cypriot-e`/`cypriot-i`/
  `cypriot-o`/`cypriot-pa`/`cypriot-ta`/
  `syllable-pa` の別名解決を追加。裸の `a`/`pa`/`ta`
  は他文字体系の名前と衝突するため意図的に入れて
  いない。post名 `u102A0`（Noto Sans Carian）と
  `u10800`/`u10801`（Noto Sans Cypriot）がそのまま
  解決することは実測済み。

## テスト

- 新規 `test_compiler154_realuse_a.py`: **61/61 PASS**
  （実フォント3件、クイックソート独立照合、実使用
  3用途とバイト不変、post名の解決、診断46件）。
- 回帰確認: `test_compiler153_realuse_a.py` 78/78 PASS、
  `test_compiler152_realuse_a.py` 68/68 PASS、
  `test_compiler151_realuse_a.py` 53/53 PASS
  （`Syllable` の文字体系限定の影響範囲）。

## 残り・申し送り

- 実バグ（意味論）は踏んでいない。仕様判断・受理範囲
  変更が要る申し送りは新たに発生していない。
- 未検証: 生成フォントの実ラスタライザ描画、
  クイックソートの prep バイトコードを実インタプリタで
  実行した結果（独立Python照合と生成バイト不変まで）。
  TH071 のカリア文字 post名は Noto Sans Carian、
  キプロス音節文字 post名は Noto Sans Cypriot で
  実測した形で、他フォントでは post名が異なることが
  ある。`A`/`E` 単独（同行にカリア文字もキプロス
  音節文字もチェロキー文字も無い）は raw_pt の一般
  案内に戻る。
- 編集は `diag_catalog.py`（自分の追加箇所のみ）、
  新規テスト、本報告のみ。他系統ファイルには
  触っていない。統合回帰全体・ZIP・pushは統合担当に
  委ねる。
