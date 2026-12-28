# compiler166 系統A 実使用検証（保守モード）

beta2保守モード。能動的FAIL掘り（K08感度・敵対的
オブジェクト上書き）は行っていない。必須3用途を
compiler130〜165とは別の実例で実行した（篩・
Brainfuck・ライフゲーム・Rule110・LEB128・UTF-8・
Hamming等は既出のため未使用のKahnトポロジカル
ソートを採用）。意味論バグは踏まず、修正は全て
`diag_catalog.py` の診断表示・具体策のみ（意味論・
受理範囲・診断コード・終了コード不変）。版番号は
7.1.0-beta2のまま上げていない。GA・凍結・完了宣言
ではない。

## 実使用3用途

1. チューリング完全で遊ぶ: Kahnトポロジカルソート
   （7頂点・9辺 (3,1)(3,4)(1,0)(1,2)(4,0)(4,6)
   (0,6)(2,5)(6,5) を tape<int, 18> へ (始点,終点)
   の2つ組で平坦化し、入次数 [2, 1, 1, 0, 1, 2, 2]
   を tape<int, 7>、キューを head/tail 添字付き
   tape で管理して順序 [3, 1, 4, 2, 0, 6, 5]・
   重み付きチェックサム96・詰めた順序3142065を
   独立Python実装で照合。全辺で始点が終点より前に
   来ることも照合した。while ループ・再帰なし）。
   輪郭は Liberation Mono Regular
   （LiberationMono-Regular.ttf、UPEM 2048）の !
   （2輪郭）を借用し、チェックサムで変位。生成
   グリフは .notdef/!/space、!の命令114バイト、
   prep 2000バイト、生成6200バイト。この書体
   ファイル自体はcompiler141でヒンティング用途
   （括弧）、compiler163でLEB128用途（@）、
   compiler164でUTF-8用途（#）、compiler165で
   Hamming用途（?）に使用済みだが、このマシンで
   Standalone輪郭借用に使えるUPEM 2048書体は
   compiler130〜165で全て使用済みのため、未使用の
   グリフ・役割で再利用した（正直に残す）。
2. ヒンティングを楽にする: Noto Sans Tagalog
   Regular（UPEM 1000、31グリフ。cvt・fpgm・
   prep・命令が当初一切無い未ヒンティング書体）の
   ᜀ ᜊ ᜂ ᜃ（a/ba/u/ka、輪郭1/2/1/1、命令は当初
   すべて0バイト）。ᜀ に ppem帯（9..13 / 14..24）、
   ᜊ にステムトークン 70.funits
   （VerticalPair.Leftmost.Width）。Modify
   keep-appendで4文字の命令が 169/82/55/55 バイトに
   なり、cvt が [70] のみで新規作成され、fpgm・
   prep は無いまま、グリフ数31不変、生成6988
   バイトであることを実測した。この書体ファイルは
   compiler130〜165のテスト・報告で未使用である
   ことを照合した。なお ᜁ（i、2輪郭）は
   Contour[1].Extremes.Bottom で TH002
   UnresolvedDoF となり、ステム対象は ᜊ へ変えた
   （意味論バグではなく字形側の拘束不足として
   記録する）。
3. 既存フォント改造: Noto Sans Tai Le Regular
   （UPEM 1000、71グリフ。cvt・fpgm・prep ありの
   既ヒンティング書体）の ᥐ（uni1950、letter ka、
   1輪郭、命令41→96バイト）と ᥑ（uni1951、
   letter xa、2輪郭、171→232バイト）を
   keep-append。グリフ数71不変、cvt 不変、生成
   19844バイトであることを実測した。この書体
   ファイルもcompiler130〜165で未使用であることを
   照合した。

実フォント3件はいずれも `fc-list` で実在確認した
（Liberation Mono、Noto Sans Tagalog、Noto Sans
Tai Le）。Tagalog文字・Tai Le文字（UPEM 1000）は
Standalone の輪郭借用には使えず（UPEM 2048固定）、
セレクタ・グリフ名の診断プローブにのみ使った。

正常入力の生成バイトは編集前ベースラインと
SHA-256一致:

- トポロジカルソート: `923cc8c68a514c843debbb6ae6b682ee73a4dd7daf71c9d7d2e51559105fcf85`
- Tagalog文字: `947579b3563b8fa9aebd50950eb8a7d4b074a732496ab2f6d22220488d91efce`
- Modify: `46c534c5e03fd1ab14090afbfb0f462adeb761e9f44dcf9770ac8e07a9a4b5dc`

## 踏んだ摩擦と修正（diag_catalog.py のみ）

- TH001: `topological x;` / `toposort x;` /
  `topo_sort x;` / `dag x;` / `indegree x;` /
  `vertices x;` / `kahn x;` / `dependency x;` /
  `dependencies x;` / `prerequisite x;` /
  `prerequisites x;` 宣言が素だった（`vertex` /
  `adjacency` / `graph` / `node` / `edge` はグラフ
  文脈で説明済み）。有向グラフ・依存関係型自体が
  無く、辺・入次数・順序・キューは tape の要素の
  int、頂点・処理済み数は int 変数である旨を案内。
- TH051: `var x: topological` 等（topological/
  toposort/topo_sort/dag/indegree/vertices/
  dependency/dependencies/prerequisite/
  prerequisites/kahn）が素だった。上記と同様に
  案内し、誤誘導の「もしかして」が出ないことを
  テストで固定した。
- TH057: `topological_sort(1)` / `toposort(1)` /
  `topo_sort(1)` / `kahn_sort(1)` /
  `sort_topological(1)` / `indegree_of(1)` /
  `is_dag(1)` / `has_cycle(1)` / `find_cycle(1)` /
  `dependency_order(1)` / `topo_order(1)` が素
  だった。入次数0の頂点をキューへ入れ、取り出した
  頂点の終点の入次数を減らして0になったら追加し、
  処理済み数が頂点数に届かなければ閉路である旨を
  案内。
- TH059: `data.indegree` / `data.topo_order` /
  `data.topological_order` / `data.order` /
  `data.dag` / `data.vertices` /
  `data.dependencies` / `data.prerequisites` /
  `data.visited` / `data.queue` が素だった。辺・
  入次数・順序・キュー・訪問済みは要素そのもの、
  処理済み数は int 変数である旨を案内（入口の
  正規表現の選択肢へも新フィールド名を追加。tape
  宣言がある場合だけに限定）。
- TH004: `Tagalog`/`Virama`/`Ka`/`Nga`/`Ta`/`Pa`/
  `Ba`/`Ma`/`Wa`/`Sa`/`Ha`/`VowelSign` と
  `TaiLe`/`Tai`/`Le`/`Ka`/`Xa`/`Tsa`/`Tha`/`Pha`/
  `Qa`/`Kha`/`Tsha`/`Tone`/`Ee`/`Oo` が一般案内へ
  落ちていた。Tagalog文字・Tai Le文字は文字名では
  選べず字形は輪郭の集まりである旨を案内。一般名は
  同行にその文字体系のグリフがある場合だけに限定
  した（`Ka`/`Ba` 等は他文字体系名や英単語とも
  衝突するため同行のグリフ範囲で振り分け、Hanunoo
  文字行での `Ka` 案内、Osmanya文字行での `Ba`
  案内、Buhid文字行での `Ka` 案内は不変である
  ことをテストで固定した）。
- TH071: `tagalog-a`〜`tagalog-ha`（字母18件）＋
  `tagalog-vowel-sign-i`/`tagalog-vowel-sign-u`＋
  `tagalog-sign-virama` と `tai-le-ka`〜
  `tai-le-ai`（字母30件）＋`tai-le-tone-2`〜
  `tai-le-tone-6` の別名解決を追加（計56件）。
  裸の文字名は他文字体系名や英単語とも衝突する
  ため意図的に入れていない。post名 `uni1700`/
  `uni170A`/`uni1702`/`uni1703`（Noto Sans
  Tagalog）と `uni1950`/`uni1951`（Noto Sans
  Tai Le）がそのまま解決することは実測済み。
  なお Tagalog の ra（U+170D）は Noto Sans
  Tagalog の cmap に無く、別名は Unicode 上の
  文字・post名 `uni170D` への案内である。

## テスト

- 新規 `test_compiler166_realuse_a.py`: **103/103
  PASS**（exit 0。実フォント3件、トポロジカル
  ソート独立照合、実使用3用途とバイト不変、post名
  の解決、診断88件）。
- 回帰確認: `test_compiler165_realuse_a.py`
  101/101 PASS（Hanunoo文字／Osmanya文字・Hamming
  案内の影響範囲）、`test_compiler164_realuse_a.py`
  102/102 PASS。
- 既存テストのピン更新は不要だった。

## 残り・申し送り

- 実バグ（意味論）は踏んでいない。仕様判断・受理
  範囲変更が要る申し送りは新たに発生していない。
  `vertex`/`adjacency`/`graph` の具体策は距離行列
  文脈のままで、トポロジカルソート文脈ではやや
  的外れだが、文脈を区別できないため今回は触って
  いない。`.order`/`.queue`/`.visited` の具体策は
  トポロジカルソート文脈で追加したため、他文脈
  でも同じ案内が出る（内容はキュー・訪問済みを
  tape 要素で持つ旨で、文脈によらず誤りではない）。
- 未検証: 生成フォントの実ラスタライザ描画、
  トポロジカルソートの prep バイトコードを実
  インタプリタで実行した結果（独立Python照合と
  生成バイト不変まで）。閉路のある入力での挙動
  （処理済み数が頂点数に届かない形）は診断文面で
  案内しただけで、実プログラムでは未実行。
  未ヒンティング書体への keep-append で cvt が
  新規作成される形は Noto Sans Tagalog で実測
  したが、他の未ヒンティング書体・他ラスタライザ
  での描画は未検証。TH071 の Tagalog文字・
  Tai Le文字 post名はそれぞれ Noto Sans Tagalog /
  Noto Sans Tai Le で実測した形で、他フォントでは
  post名が異なることがある。`Ka`/`Ba` 単独（同行に
  どの文字体系のグリフも無い）は一般案内に戻る。
  ᜁ（Tagalog i）の TH002 は字形側の拘束不足と
  して記録し、原因の深掘りはしていない。
- Standalone輪郭借用に使えるUPEM 2048書体はこの
  マシンでは compiler130〜165 で全て使用済みの
  ため、今回は Liberation Mono Regular の未使用
  グリフ・役割で再利用した。次弾以降も同様の再利用に
  なるか、新しい実フォントの入手が要るかは判断待ち。
- 編集は `diag_catalog.py`（自分の追加箇所のみ、
  追記中心。既存行の変更は TH059 入口正規表現の
  選択肢追加と TH071 別名表の末尾のみ）、新規テスト、
  本報告のみ。examples/・docs/・truesharp.py・
  CLIヒント表など他系統ファイルには触っていない。
  統合回帰全体・ZIP・pushは統合担当に委ねる。
