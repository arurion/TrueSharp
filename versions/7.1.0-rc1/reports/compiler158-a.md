# compiler158 系統A 実使用検証（保守モード）

beta2保守モード。能動的FAIL掘り（K08感度・敵対的
オブジェクト上書き）は行っていない。必須3用途を
compiler130〜157とは別の実例で実行した（ヨセフス問題・
コラッツ数列・バケットソートは既出のため未使用の
Floyd-Warshall法を採用）。意味論バグは踏まず、修正は
全て `diag_catalog.py` の診断表示・具体策のみ（意味論・
受理範囲・診断コード・終了コード不変）。版番号は上げて
いない。GA宣言なし。

## 実使用3用途

1. チューリング完全で遊ぶ: Floyd-Warshall法（全点対
   最短路、5ノード、距離行列を tape<int, 25> へ平坦化、
   k/i/j 三重ループ、再帰なし）で距離行列
   [0,3,4,6,9] / [3,0,1,3,6] / [4,1,0,2,5] /
   [6,3,2,0,3] / [9,6,5,3,0] を得て、緩和20回・
   距離和84・d[0][4]=9・d[2][4]=5 と経由点 k=1 時点の
   中間行列を独立Pythonシミュレーションで照合。輪郭は
   Liberation Sans Italic（UPEM 2048）の M（1輪郭）を
   借用し、緩和回数で変位。生成グリフは
   .notdef/M/space、Mの命令106バイト、prep 2678バイト、
   生成6928バイト。この書体ファイルは小文字a/t/sの
   ヒンティングとKの輪郭借用で使用済みで、Mの輪郭借用は初。
2. ヒンティングを楽にする: Noto Sans Hatran Regular
   （UPEM 1000、32グリフ。cvt・fpgm・prep・命令が
   当初一切無い未ヒンティング書体）の 𐣠 𐣡 𐣢 𐣴
   （aleph/beth/gimel/shin、輪郭1/1/1/2、命令は当初
   すべて0バイト）。𐣠 に ppem帯（9..13 / 14..24）、
   𐣡 にステムトークン 70.funits
   （VerticalPair.Leftmost.Width。gimel には垂直ペアが
   無く TH004 になることを実測し beth へ移した）。
   Modify keep-append で4文字の命令が 169/76/55/61
   バイトになり、cvt が [70] のみで新規作成され、
   fpgm・prep は無いまま、グリフ数32不変、生成5428
   バイトであることを実測した。この書体ファイルは
   これまで未使用。
3. 既存フォント改造: Noto Sans Mandaic Regular
   （UPEM 1000、132グリフ。cvt・fpgm・prep ありの
   既ヒンティング書体）の ࡀ（uni0840、halqa、2輪郭、
   命令49→110バイト）と ࡁ（uni0841、ab、1輪郭、
   58→113バイト）を keep-append。グリフ数132不変、
   cvt 不変、生成29088バイトであることを実測した。
   この書体ファイルもこれまで未使用。

実フォント3件はいずれも実在確認した（Liberation Sans
Italic、Noto Sans Hatran、Noto Sans Mandaic）。
ハトラ文字・マンダ文字（UPEM 1000）は Standalone の
輪郭借用には使えず（UPEM 2048固定）、セレクタ・
グリフ名の診断プローブにのみ使った。

正常入力の生成バイトは編集前ベースラインとSHA-256一致:

- Floyd-Warshall: `3dcd3922a9ca6974a88b713419657d2b6decdeffa3cbdde0cc59924478980731`
- ハトラ文字: `1ffb63ff7713775152c54b554b38bf8065e79297cff69e31f72070575f0ad0a0`
- Modify: `ddbd1eb422fbc957067eb5c990469909c21700c7bd1478fee6ba1eb8588fe650`

## 踏んだ摩擦と修正（diag_catalog.py のみ）

- TH001: `floyd f;` / `warshall w;` / `graph g;` /
  `distance d;` / `vertex v;` / `edge e;` / `path p;` /
  `adjacency a;` / `relax r;` 宣言が素だった
  （`matrix` は説明済み）。グラフ・距離行列型自体が無く、
  距離行列は平坦化した tape の要素、頂点・経由点・辺の
  端点は int 変数である旨を案内。`var x: floyd` 等
  （TH051）も同様に案内。
- TH057: `floyd_warshall(1)` / `shortest_path(1)` /
  `all_pairs(1)` / `relax(1)` / `distance(1)` が素だった。
  経由点 k を外側にした三重ループで
  `d[i * 5 + k] + d[k * 5 + j]` と比較して緩和する旨を案内。
- TH059: `d.dist` / `d.path` / `d.vertex` / `d.edge` /
  `d.matrix` / `d.graph` / `d.prev` が素だった
  （`.distance` / `.next` は編集距離・乱数の文脈で
  説明済み）。距離行列は平坦化した tape、頂点・経由点は
  int 変数、中継点は別の tape である旨を案内（入口の
  正規表現の選択肢へも新フィールド名を追加）。
- TH004: `Hatran`/`Aleph`/`Beth`/`Gimel`/`DalethResh`/
  `He`/`Waw`/`Zayn`/`Heth`/`Teth`/`Yodh`/`Kaph`/
  `Lamedh`/`Mem`/`Nun`/`Samekh`/`Ayn`/`Pe`/`Sadhe`/
  `Qoph`/`Shin`/`Taw`/`NumberOne`/`NumberFive`/
  `NumberTen`/`NumberTwenty`/`NumberOneHundred` と
  `Mandaic`/`Halqa`/`Ab`/`Ag`/`Ad`/`Ah`/`Ushenna`/
  `Az`/`It`/`Att`/`Aksa`/`Ak`/`Al`/`Am`/`An`/`As`/
  `In`/`Ap`/`Asz`/`Aq`/`Ar`/`Ash`/`At`/`Dushenna`/
  `Kad`/`Ain`/`AffricationMark`/`VocalizationMark`/
  `GeminationMark`/`Punctuation` が raw_pt 案内へ
  落ちていた。ハトラ文字・マンダ文字は文字名では選べず
  字形は輪郭の集まりである旨を案内。一般名は同行にその
  文字体系のグリフがある場合だけに限定した
  （`Aleph`/`Shin`/`Ain` 等はパルミラ文字・ナバテア
  文字・ウガリット文字等とも共有するため同行のグリフ
  範囲で振り分け、パルミラ文字行・ナバテア文字行での
  `Aleph` 案内とウガリット文字行での `Ain` 案内は
  不変であることをテストで固定した）。
- TH071: `hatran-aleph`〜`hatran-number-one-hundred`
  （全26件）・`hatran-number-hundred`・
  `mandaic-halqa`〜`mandaic-punctuation`（全29件）の
  別名解決を追加（計56件）。裸の文字名は帝国アラム
  文字・ヘブライ文字名とも衝突するため意図的に入れて
  いない。post名 `u108E0`（Noto Sans Hatran）と
  `uni0840`/`uni0841`（Noto Sans Mandaic）がそのまま
  解決することは実測済み。

## テスト

- 新規 `test_compiler158_realuse_a.py`: **77/77 PASS**
  （実フォント3件、Floyd-Warshall独立照合、実使用3用途と
  バイト不変、post名の解決、診断62件）。
- 回帰確認: `test_compiler157_realuse_a.py` 78/78 PASS
  （セレクタの文字体系限定の影響範囲）。

## 残り・申し送り

- 実バグ（意味論）は踏んでいない。仕様判断・受理範囲
  変更が要る申し送りは新たに発生していない。
  `matrix` / `.distance` / `.next` の具体策は
  パーセプトロン・編集距離・乱数の文脈のままで、
  Floyd-Warshall文脈ではやや的外れだが、文脈を
  区別できないため今回は触っていない（`.matrix` は
  TH059 側だけグラフ文脈の案内を追加した）。
  gimel（U+108E2）に VerticalPair が無く TH004 になる
  のは輪郭形状どおりの正常な診断で、具体策も既存の
  ものが出ていた。
- 未検証: 生成フォントの実ラスタライザ描画、
  Floyd-Warshallの prep バイトコードを実インタプリタで
  実行した結果（独立Python照合と生成バイト不変まで）。
  未ヒンティング書体への keep-append で cvt が新規
  作成される形は Noto Sans Hatran で実測したが、他の
  未ヒンティング書体・他ラスタライザでの描画は未検証。
  TH071 のハトラ文字 post名は Noto Sans Hatran、
  マンダ文字 post名は Noto Sans Mandaic で実測した形で、
  他フォントでは post名が異なることがある。`Aleph`/
  `Ain` 単独（同行にどの文字体系のグリフも無い）は
  raw_pt の一般案内に戻る。
- 編集は `diag_catalog.py`（自分の追加箇所のみ、
  追記中心。既存行の変更は TH059 入口正規表現の
  選択肢追加と TH071 別名表の末尾のみ。他系統も
  同ファイルへ並行追記中であることを確認し、編集前に
  再読込して上書きしていない）、新規テスト、本報告
  のみ。examples/・docs/・CLIヒント表など他系統
  ファイルには触っていない。統合回帰全体・ZIP・pushは
  統合担当に委ねる。
