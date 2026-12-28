# compiler168 系統A 実使用検証（保守モード）

beta2保守モード。能動的FAIL掘り（K08感度・敵対的
オブジェクト上書き）は行っていない。必須3用途を
compiler130〜167とは別の実例で実行した（篩・
Brainfuck・ライフゲーム・Rule110・LEB128・UTF-8・
Hamming・トポロジカルソート・LIS等は既出のため
未使用の最大フローを採用）。意味論バグは踏まず、
修正は全て `diag_catalog.py` の診断表示・具体策のみ
（意味論・受理範囲・診断コード・終了コード不変）。
版番号は7.1.0-beta2のまま上げていない。GA・凍結・
完了宣言ではない。

## 実使用3用途

1. チューリング完全で遊ぶ: 最大フローの
   Edmonds-Karp法。6頂点ネットワーク（容量
   16/13/10/4/12/9/14/7/20/4）の容量行列・流量
   行列を tape<int, 36>、親・キュー・訪問済みを
   tape<int, 6> で持ち、残余容量が正の辺だけを
   BFSでたどって増加路を流した。最大流量23・
   増加12+4+7の3回・辺走査132回・流量の重み付き
   チェックサム-575を独立Python Edmonds-Karp実装で
   照合し、最小カットの総当たり列挙でも23
   （始点側 {0, 1, 2, 4}）であること、流量の
   反対称性と容量以下も照合した（while ループ・
   再帰なし）。輪郭は Liberation Mono Regular
   （LiberationMono-Regular.ttf、UPEM 2048）の *
   （1輪郭）を借用し、総流量で変位。生成グリフは
   .notdef/*/space、*の命令106バイト、prep 1790
   バイト、生成6024バイト。この書体ファイル自体は
   compiler141・163〜167等で使用済みだが、この
   マシンで Standalone輪郭借用に使えるUPEM 2048
   書体は compiler130〜167で全て使用済みのため、
   未使用のグリフ・役割で再利用した（正直に残す）。
2. ヒンティングを楽にする: Noto Sans Rejang
   Regular（UPEM 1000、46グリフ。cvt・fpgm・
   prep・命令が当初一切無い未ヒンティング書体）の
   ꤰ ꤵ ꤱ ꤳ（ka/na/ga/ta、輪郭1/1/1/2、命令は当初
   すべて0バイト）。ꤰ に ppem帯（9..13 / 14..24）、
   ꤵ にステムトークン 70.funits
   （VerticalPair.Leftmost.Width）。Modify
   keep-appendで4文字の命令が 169/76/55/61 バイトに
   なり、cvt が [70] のみで新規作成され、fpgm・
   prep は無いまま、グリフ数46不変、生成7956
   バイトであることを実測した。この書体ファイルは
   compiler130〜167のテスト・報告で未使用である
   ことを照合した。なお ꤷ（ba、1輪郭）は
   VerticalPair で TH004 UndefinedSelector となり、
   ステム対象は ꤵ へ変えた（意味論バグではなく
   字形側にそのトポロジー要素が無いものとして
   記録する）。
3. 既存フォント改造: Noto Sans Vai Regular
   （UPEM 1000、305グリフ。cvt・fpgm・prep ありの
   既ヒンティング書体）の ꔂ（uA502、syllable hee、
   1輪郭、命令72→127バイト）と ꔃ（uA503、
   syllable wee、2輪郭、135→196バイト）を
   keep-append。グリフ数305不変、cvt 不変、生成
   91524バイトであることを実測した。この書体
   ファイルもcompiler130〜167で未使用であることを
   照合した。

実フォント3件はいずれも `fc-list` で実在確認した
（Liberation Mono、Noto Sans Rejang、Noto Sans
Vai）。Rejang文字・Vai文字（UPEM 1000）は
Standalone の輪郭借用には使えず（UPEM 2048
固定）、セレクタ・グリフ名の診断プローブにのみ
使った。

正常入力の生成バイトは編集前ベースラインと
SHA-256一致:

- 最大フロー: `6bf92a88c4610b3a0c1945b4f42332ffd760204387fd4cbd3fcab42049950b74`
- Rejang文字: `8c96903dc006ff8df834ed6437e77e251df3da827627fe6b9c304f1932478a3f`
- Modify: `79e12a36e6584fb1ceec2c405ef79528f703a09e51ad8fdc6edb7c7177053c03`

## 踏んだ摩擦と修正（diag_catalog.py のみ）

- TH001: `max_flow x;` / `flow x;` /
  `residual x;` / `capacity x;` / `network x;` /
  `source x;` / `sink x;` / `augmenting_path x;` /
  `edmonds_karp x;` / `ford_fulkerson x;` /
  `min_cut x;` / `bottleneck x;` 宣言が素だった
  （`graph`/`edge`/`vertex` はグラフ文脈で説明
  済み）。ネットワークフロー型自体が無く、容量・
  流量・親・キューは tape の要素の int、始点・
  終点・総流量・ボトルネックは int 変数である旨を
  案内。
- TH051: `var x: max_flow` 等（max_flow/flow/
  residual/capacity/source/sink）が素だった。上記と
  同様に案内し、誤誘導の「もしかして」が出ない
  ことをテストで固定した。
- TH057: `max_flow(1)` / `edmonds_karp(1)` /
  `ford_fulkerson(1)` / `augment(1)` /
  `min_cut(1)` / `bfs(1)` が素だった。残余容量が
  正の辺だけを BFS でたどり、増加路の最小残余
  容量だけ流量と逆向き流量を更新する旨を案内。
- TH059: `cap.flow` / `cap.residual` /
  `cap.source` / `cap.sink` / `cap.bottleneck` /
  `cap.max_flow` が素だった（`.capacity` は
  tape長さの推測として、`.parent` は union-find
  文脈で既に説明済みのため対象外）。容量・流量・
  親は要素そのもの、始点・終点・総流量・ボトル
  ネックは int 変数である旨を案内（入口の正規
  表現の選択肢へも新フィールド名を追加。tape
  宣言がある場合だけに限定）。
- TH004: `Rejang`/`Ka`/`Ga`/`Nga`/`Ta`/`Da`/
  `Na`/`Pa`/`Ba`/`Ma`/`Ca`/`Ja`/`Nya`/`Sa`/`Ra`/
  `La`/`Ya`/`Wa`/`Ha`/`Mba`/`Ngga`/`Nda`/
  `VowelSign`/`Virama` と `Vai`/`Syllable`/`Ee`/
  `Hee`/`Wee`/`Pee`/`Bee`/`Mbee`/`Kpee`/`Gbee`/
  `Fee`/`Vee`/`Tee`/`Dee`/`Ndee`/`See`/`Shee`/
  `Zee`/`Yee`/`Jee`/`Gee`/`Lee`/`Ree`/`Dhee` が
  一般案内へ落ちていた（Vai行の `Syllable` は
  チェロキー文字の案内へ誤誘導されていた）。
  Rejang文字は文字名では、Vai文字は音節名では
  選べず字形は輪郭の集まりである旨を案内。一般名は
  同行にその文字体系のグリフがある場合だけに
  限定した（`Ka`/`Syllable` 等は他文字体系名や
  英単語とも衝突するため同行のグリフ範囲で
  振り分け、チェロキー文字行での `Syllable`
  案内、Tagbanwa文字行での `Ka` 案内は不変で
  あることをテストで固定した。Vaiブロックは
  `Syllable` を無条件に拾うチェロキーブロックの
  前に置いた）。
- TH071: `rejang-ka`〜`rejang-virama`・
  `rejang-section-mark`（字母・母音記号・子音
  記号・virama等37件）と `vai-ee`〜`vai-nyee`・
  `vai-syllable-ee`〜`vai-syllable-nyee`
  （ee系列36音節×2形72件）の別名解決を追加
  （計109件）。裸の文字名は他文字体系名や英単語と
  も衝突するため意図的に入れていない。post名
  `uniA930`/`uniA935`/`uniA931`/`uniA933`
  （Noto Sans Rejang）と `uA502`/`uA503`
  （Noto Sans Vai）がそのまま解決することは
  実測済み。なお Vai の ee系列以外の音節
  （i/a/oo/u/o/e系列）の別名は追加していない。

## テスト

- 新規 `test_compiler168_realuse_a.py`: **113/113
  PASS**（exit 0。実フォント3件、最大フロー独立
  照合、実使用3用途とバイト不変、post名の解決、
  診断98件）。初回実行は並行系統が
  `diag_catalog.py`/`truesharp.py` 編集中に当たって
  102/113だったが、編集収束後に再実行して
  113/113を確認した（自分の変更起因ではない）。
- 回帰確認: `test_compiler167_realuse_a.py`
  104/104 PASS（Tagbanwa文字・LIS案内の影響
  範囲。初回は並行編集の traceback で103/104、
  再実行で104/104）、
  `test_compiler153_realuse_a.py` 78/78 PASS
  （チェロキー `Syllable` 案内の影響範囲）。
- 既存テストのピン更新は不要だった。

## 残り・申し送り

- 実バグ（意味論）は踏んでいない。仕様判断・受理
  範囲変更が要る申し送りは新たに発生していない。
  `.capacity`/`.parent` の具体策は tape長さ／
  union-find文脈のままで、最大フロー文脈ではやや
  的外れだが、文脈を区別できないため今回は
  触っていない。`.flow`/`.source`/`.sink` 等の
  具体策は最大フロー文脈で追加したため、他文脈
  でも同じ案内が出る（内容は容量・流量を tape
  要素と int 変数で持つ旨で、文脈によらず誤りでは
  ない）。
- 未検証: 生成フォントの実ラスタライザ描画、
  最大フローの prep バイトコードを実インタプリタで
  実行した結果（独立Python照合と生成バイト不変
  まで）。未ヒンティング書体への keep-append で
  cvt が新規作成される形は Noto Sans Rejang で
  実測したが、他の未ヒンティング書体・他
  ラスタライザでの描画は未検証。TH071 の
  Rejang文字・Vai文字 post名はそれぞれ
  Noto Sans Rejang / Noto Sans Vai で実測した
  形で、他フォントでは post名が異なることが
  ある。Vai の ee系列以外の音節別名は未追加。
  `Ka`/`Syllable` 単独（同行にどの文字体系の
  グリフも無い）は従来案内に戻る。ꤷ（Rejang ba）
  の VerticalPair TH004 は字形側に要素が無いもの
  として記録し、原因の深掘りはしていない。
- Standalone輪郭借用に使えるUPEM 2048書体はこの
  マシンでは compiler130〜167 で全て使用済みの
  ため、今回は Liberation Mono Regular の未使用
  グリフ・役割で再利用した。次弾以降も同様の
  再利用になるか、新しい実フォントの入手が要るか
  は判断待ち。
- 編集は `diag_catalog.py`（自分の追加箇所のみ、
  追記中心。既存行の変更は TH059 入口正規表現の
  選択肢追加と TH071 別名表の末尾のみ）、新規
  テスト、本報告のみ。examples/・docs/・
  truesharp.py・CLIヒント表など他系統ファイル
  には触っていない。ただし `diag_catalog.py` は
  並行系統Bも編集中で、統合時に競合確認が要る
  （自分の追加は TH004 Rejang/Vaiブロック、
  TH059・TH001・TH057・TH051 の最大フロー案内、
  TH071 別名109件）。統合回帰全体・ZIP・pushは
  統合担当に委ねる。
