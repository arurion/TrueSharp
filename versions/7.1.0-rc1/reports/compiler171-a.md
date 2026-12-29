# compiler171 系統A 実使用検証（保守モード）

beta2保守モード。能動的FAIL掘り（K08感度・敵対的
オブジェクト上書き）は行っていない。必須3用途を
compiler130〜170とは別の実例で実行した（篩・
Brainfuck・ライフゲーム・Rule110・LEB128・UTF-8・
Hamming・トポロジカルソート・LIS・最大フロー・
Bellman-Ford・Viterbi等は既出のため、reports／realuse
テストをgrepして未使用を確認した A*探索を採用）。
意味論バグは踏まず、修正は全て `diag_catalog.py` の
診断表示・具体策のみ（意味論・受理範囲・診断コード・
終了コード不変）。版番号は7.1.0-beta2のまま上げて
いない。GA・凍結・完了宣言ではない。

## 実使用3用途

1. チューリング完全で遊ぶ: A*探索。7×5の重み付き
   グリッド（進入コスト1または9、開始セル14・
   目標セル20、マンハッタン距離ヒューリスティック）
   を tape<int, 35>（地形コスト・gスコア・親・
   open/closed状態）で持ち、優先度付きキューは
   使わず f = g + h が最小の open 要素を走査で
   選んで展開した。経路14/15/16/17/24/25/26/19/20・
   コスト8・展開12ノード・重み付きチェックサム944を、
   独立Python A*走査と heapq Dijkstra の両方で
   照合した（Dijkstraは同じ最適コスト8で24ノード
   展開。while ループ・再帰なし）。輪郭は
   Liberation Mono Regular（LiberationMono-Regular.ttf、
   UPEM 2048）の J（1輪郭、realuseテストで未使用の
   グリフ）を借用し、展開数-12で変位。生成グリフは
   .notdef/J/space、Jの命令104バイト、prep 1697
   バイト、生成6316バイト。この書体ファイル自体は
   compiler141・163〜170等で使用済みだが、この
   マシンで Standalone輪郭借用に使えるUPEM 2048
   書体は compiler130〜170で全て使用済みのため、
   未使用のグリフ・役割で再利用した（正直に残す）。
2. ヒンティングを楽にする: Noto Sans Lepcha
   Regular（UPEM 1000、141グリフ。cvt・fpgm・
   prep・命令が当初一切無い未ヒンティング書体）の
   ᰀ ᰊ ᰂ ᰍ（ka/ta/kha/na、輪郭1/1/1/1、命令は当初
   すべて0バイト）。ka に ppem帯（9..13 / 14..24）、
   ta にステムトークン 70.funits
   （VerticalPair.Leftmost.Width）。Modify
   keep-appendで4文字の命令が 169/76/55/55 バイトに
   なり、cvt が [70] のみで新規作成され、fpgm・
   prep は無いまま、グリフ数141不変、生成24832
   バイトであることを実測した。この書体ファイルは
   compiler130〜170のテスト・報告で未使用である
   ことを照合した（「lepcha」の語自体は
   compiler160のCLIフラグ名としてのみ既出）。
3. 既存フォント改造: Noto Sans Bamum Regular
   （UPEM 1000、662グリフ。cvt・fpgm・prep ありの
   既ヒンティング書体）の ꚠ（uniA6A0、a、1輪郭、
   命令51→106バイト）と ꚡ（uniA6A1、ka、1輪郭、
   35→90バイト）を keep-append。グリフ数662不変、
   cvt 不変、生成228064バイトであることを実測した。
   この書体ファイルもcompiler130〜170で未使用で
   あることを照合した。

実フォント3件はいずれも実在確認した
（Liberation Mono、Noto Sans Lepcha、Noto Sans
Bamum）。Lepcha文字・Bamum文字（UPEM 1000）は
Standalone の輪郭借用には使えず（UPEM 2048
固定）、セレクタ・グリフ名の診断プローブにのみ
使った。診断プローブの輪郭入力には Liberation
Mono Regular を使った。

正常入力の生成バイトは編集前ベースラインと
SHA-256一致:

- A*: `17546f7a92b3e4b01062be458f32da14e3d2bc338a4b277216f7c0f2668e2157`
- Lepcha文字: `6cb8955d236192f857a4176dbadc8ee226083244b4f6de6ea81e0cc22c38723b`
- Modify: `f64aafbebd14b2e6145ce9d0774ad2bf815633c36ebcb9a95ea61e0a2c868717`

## 踏んだ摩擦と修正（diag_catalog.py のみ）

- TH001: `astar x;` / `a_star x;` /
  `heuristic x;` / `open_list x;` /
  `closed_list x;` / `priority_queue x;` /
  `grid x;` / `pathfinding x;` / `manhattan x;`
  宣言が素だった。A*探索型自体が無く、地形
  コスト・gスコア・親・open/closed状態は tape の
  要素の int、展開数・最良の f は int 変数で
  ある旨を案内。
- TH051: `var x: astar` 等（astar/heuristic/
  open_list/closed_list/grid/cost）が素だった
  （`node` は Huffman 文脈で説明済みのため対象外）。
  上記と同様に案内し、誤誘導の「もしかして」が
  出ないことをテストで固定した。
- TH057: `astar(1)` / `a_star(1)` /
  `heuristic(1)` / `manhattan(1)` /
  `find_path(1)` が素だった（`shortest_path` は
  Floyd 文脈で説明済みのため対象外）。
  ヒューリスティックは添字からマンハッタン距離で
  計算し、f = g + h 最小の open 要素を走査で
  選ぶ旨を案内。
- TH059: `grid.astar` / `grid.heuristic` /
  `grid.open_list` / `grid.closed_list` /
  `grid.g_score` / `grid.f_score` /
  `grid.came_from` / `grid.expanded` が素だった
  （`.parent` は Kruskal 文脈、`.cost` は
  ナップサック文脈で既に説明済みのため対象外）。
  地形コスト・gスコア・親・open/closed状態は
  要素そのもの、展開数は int 変数である旨を案内
  （入口の正規表現の選択肢へも新フィールド名を
  追加。tape宣言がある場合だけに限定）。
- TH004: `Lepcha`/`Ka`/`Kla`/`Kha`/`Ga`/`Gla`/
  `Nga`/`Ca`/`Cha`/`Ja`/`Nya`/`Ta`/`Tha`/`Da`/
  `Na`/`Pa`/`Pla`/`Pha`/`Fa`/`Fla`/`Ba`/`Bla`/
  `Ma`/`Mla`/`Tsa`/`Tsha`/`Dza`/`Ya`/`Ra`/`La`/
  `Ha`/`Hla`/`Va`/`Sa`/`Sha`/`Wa`/`A`/`Vowel`/
  `Sign`/`Subjoined` と `Bamum`/`A`/`Ka`/`U`/
  `Ku`/`Ee`/`Ree`/`Tae`/`O`/`Nyi`/`I`/`La`/`Pa`/
  `Rii`/`M`/`Njaem`/`Samba`/`Koghom`/`Koqndon`/
  `Njaemli` が一般案内へ落ちていた。どちらも
  文字名では選べず字形は輪郭の集まりである旨を
  案内。一般名は同行にその文字体系のグリフが
  ある場合だけに限定した（`Ka`/`Ha`/`La`/`A` 等は
  他文字体系名とも衝突するため同行のグリフ範囲
  で振り分け、Batak文字行での `Ha` 案内、Rejang
  文字行での `La` 案内、チェロキー文字行での
  `A` 案内、Brahmi文字行での `Ka` 案内、Osage
  文字行での `Ha` 案内は不変であることをテストで
  固定した）。
- TH071: `lepcha-ka`〜`lepcha-dda`（字母・
  subjoined・母音記号・子音記号・句読点・数字等
  74件）と `bamum-a`〜`bamum-question-mark`
  （字母・結合記号・句読点88件）の別名解決を
  追加（計162件）。裸の文字名は他文字体系名や
  英単語とも衝突するため意図的に入れていない。
  post名 `uni1C00`/`uni1C0A`/`uni1C02`/`uni1C0D`
  （Noto Sans Lepcha）と `uniA6A0`/`uniA6A1`
  （Noto Sans Bamum）がそのまま解決することは
  実測済み。なお `lepcha-letter-ka` /
  `bamum-letter-a` の別名は追加していない。

## テスト

- 新規 `test_compiler171_realuse_a.py`: **120/120
  PASS**（exit 0。実フォント3件、A*独立照合、
  実使用3用途とバイト不変、post名の解決、診断
  104件）。初回実行は Lepcha の `Tsa` セレクタが
  正規表現から漏れ、`lepcha-subjoined-ya` 別名が
  `lepcha-subjoined-letter-ya` になっていたため
  118/120だったが、どちらも diag 側を直して
  120/120を確認した。
- 回帰確認: 共有名の振り分け（Batak `Ha`・
  Rejang `La`・チェロキー `A`・Brahmi `Ka`・
  Osage `Ha`）は新規テスト内で固定し、
  `test_compiler170_realuse_a.py` 140/140 PASS を
  直接実行で確認した。
- 既存テストのピン更新は不要だった。

## 残り・申し送り

- 実バグ（意味論）は踏んでいない。仕様判断・受理
  範囲変更が要る申し送りは新たに発生していない。
  `.parent` / `.cost` の具体策は Kruskal /
  ナップサック文脈のままで、A*文脈ではやや
  的外れだが、文脈を区別できないため今回は
  触っていない。`.heuristic` / `.open_list` 等の
  具体策はA*文脈で追加したため、他文脈でも同じ
  案内が出る（内容は地形コスト・gスコア・状態を
  tape 要素と int 変数で持つ旨で、文脈によらず
  誤りではない）。`grid x;` / `var x: grid` の
  案内もA*文脈だが、グリッド一般を tape 平坦化で
  持つ旨自体は文脈によらず正しい。
- 未検証: 生成フォントの実ラスタライザ描画、
  A*の prep バイトコードを実インタプリタで
  実行した結果（独立Python照合と生成バイト不変
  まで）。未ヒンティング書体への keep-append で
  cvt が新規作成される形は Noto Sans Lepcha で
  実測したが、他の未ヒンティング書体・他ラスタ
  ライザでの描画は未検証。TH071 の Lepcha文字・
  Bamum文字 post名はそれぞれ Noto Sans Lepcha /
  Noto Sans Bamum で実測した形で、他フォントでは
  post名が異なることがある。`lepcha-letter-ka` /
  `bamum-letter-a` の別名は未追加。`Ka`/`Ha`/`La`/
  `A` 単独（同行にどの文字体系のグリフも無い）は
  従来案内に戻る。
- Standalone輪郭借用に使えるUPEM 2048書体はこの
  マシンでは compiler130〜170 で全て使用済みの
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
  並行系統も編集中の可能性があるため、統合時に
  競合確認が要る（自分の追加は TH004 Lepcha/
  Bamumブロック、TH059・TH001・TH057・TH051 の
  A*案内、TH071 別名162件）。
  統合回帰全体・ZIP・pushは統合担当に委ねる。
