# compiler175 系統A 実使用検証（保守モード）

beta2保守モード。能動的FAIL掘り（K08感度・敵対的
オブジェクト上書き）は行っていない。必須3用途を
compiler130〜174とは別の実例で実行した（篩・
Brainfuck・ライフゲーム・Rule110・LEB128・UTF-8・
Hamming・トポロジカルソート・LIS・最大フロー・
Bellman-Ford・Viterbi・A*・Manacher・Fenwick・
minimax等は既出のため、reports／realuseテストを
grepして未使用を確認したTarjanを採用。Tarjanの語
自体は compiler172〜174で未使用候補として名前だけ
既出）。意味論バグは踏まず、修正は全て
`diag_catalog.py` の診断表示・具体策のみ（意味論・
受理範囲・診断コード・終了コード不変）。版番号は
7.1.0-beta2のまま上げていない。GA・凍結・完了宣言
ではない。

## 実使用3用途

1. チューリング完全で遊ぶ: Tarjan法（強連結成分）。
   9頂点の有向グラフ（辺 0→1,3 / 1→2 / 2→0,3 /
   3→4 / 4→5 / 5→3,6 / 6→7 / 7→6 / 8→6）を、
   隣接オフセット・隣接先・発見時刻 disc・lowlink・
   スタック上フラグ・成分番号 comp・Tarjanスタック・
   明示DFSフレーム（頂点＋次の辺添字）を各 tape、
   時刻カウンタ・スタック先端・成分数を int 変数で
   持ち、再帰なしの while ループで実行した
   （関数定義は fpgm 内だけのため）。結果は
   disc 0..8、low [0,0,0,3,3,3,6,6,8]、
   comp [2,2,2,1,1,1,0,0,3]（成分数4、切り出し順の
   大きさ 2,3,3,1）、重み付き comp 和54、重み付き
   low 和207で、独立Pythonの再帰Tarjan、Kosaraju法
   （帰りがけ順での成分 {8},{0,1,2},{3,4,5},{6,7}）、
   および明示フレームの逐語再現で照合した。輪郭は
   Liberation Mono Regular（LiberationMono-Regular.ttf、
   UPEM 2048）の C（1輪郭、realuseテストで
   `glyph("C")` が未使用のグリフ）を借用し、
   成分数-4で変位。生成グリフは .notdef/C/space、
   Cの命令104バイト、prep 2048バイト、生成3160
   バイト。この書体ファイル自体は compiler141・
   163〜174等で使用済みだが、このマシンで
   Standalone輪郭借用に使えるUPEM 2048書体は
   compiler130〜174で全て使用済みのため、未使用の
   グリフ・役割で再利用した（正直に残す）。
2. ヒンティングを楽にする: Noto Sans Pahawh Hmong
   Regular（UPEM 1000、135グリフ。cvt・fpgm・
   prep・命令が当初一切無い未ヒンティング書体）の
   母音KEEB・子音VAU・子音HAU・数字ZERO
   （輪郭2/1/2/1、命令は当初すべて0バイト）。
   KEEB に ppem帯（9..13 / 14..24）、VAU に
   ステムトークン80.funits
   （VerticalPair.Leftmost.Width）。Modify
   keep-appendで4文字の命令が 175/80/61/55 バイトに
   なり、cvt が [80] のみで新規作成され、fpgm・prep
   は無いまま、グリフ数135不変、生成18688バイトで
   あることを実測した。この書体ファイルは
   compiler130〜174のテスト・報告で未使用である
   ことを照合した（CLIフラグ綴り `--pahaw-hmong` /
   `pahawHmong` のみ compiler160 系統Dに既出）。
3. 既存フォント改造: Noto Sans Syloti Nagri Regular
   （UPEM 1000、87グリフ。cvt・fpgm・prep ありの
   既ヒンティング書体）の文字A（uniA800、1輪郭、
   命令135→190バイト）と文字O（uniA805、3輪郭、
   100→167バイト）を keep-append。グリフ数87不変、
   cvt 不変、生成26724バイトであることを実測した。
   この書体ファイルも compiler130〜174で未使用で
   あることを照合した（CLIフラグ綴り
   `--syloti-nagari` / `sylotiNagari` のみ
   compiler159 系統Dに既出）。

実フォント3件はいずれも実在確認した
（Liberation Mono、Noto Sans Pahawh Hmong、
Noto Sans Syloti Nagri。fc-list でも確認）。
Pahawh Hmong文字・Syloti Nagri文字（UPEM 1000）は
Standalone の輪郭借用には使えず（UPEM 2048固定）、
セレクタ・グリフ名の診断プローブにのみ使った。
診断プローブの輪郭入力には Liberation Mono
Regular を使った。

正常入力の生成バイトは編集前ベースラインと
SHA-256一致:

- Tarjan: `3f8a5c49a652e3f63fea64e55a0ee016a7811790796b394b002e7af18c8dbad9`
- Pahawh Hmong文字: `12dede2505740997d8fc58b17be14fb51ba83ad20797ad5c8a875c522276935b`
- Modify: `127e12a6278bd07640883905da5cd58076f1f188b5c60305a3670af8e4f65778`

## 踏んだ摩擦と修正（diag_catalog.py のみ）

いずれも `_C175_A_` 系の独立した表・分岐として
追加した。

- TH001: `tarjan x;` / `scc x;` /
  `strongly_connected x;` /
  `strongly_connected_components x;` /
  `lowlink x;` / `discovery x;` / `on_stack x;` /
  `onstack x;` / `component x;` / `components x;` /
  `kosaraju x;` / `condensation x;` /
  `dfs_tree x;` / `back_edge x;` / `cross_edge x;`
  宣言が素だった。Tarjan型自体が無く、隣接リスト・
  発見時刻・lowlink・スタック上フラグ・成分番号・
  明示DFSフレームは tape の要素の int、時刻
  カウンタ・スタック先端・成分数は int 変数である
  旨を案内。
- TH051: `var x: tarjan` 等（tarjan/scc/lowlink/
  component/kosaraju/discovery_time/on_stack）が素
  だった。上記と同様に案内し、誤誘導の「もしかして」
  が出ないことをテストで固定した。
- TH057: `tarjan(1)` / `scc(1)` /
  `strongly_connected_components(1)` /
  `kosaraju(1)` / `lowlink(1)` / `dfs(1)` /
  `strongconnect(1)` / `find_scc(1)` /
  `components(1)` が素だった。明示スタックでDFSし、
  辺先が未発見なら降り、スタック上なら low を発見
  時刻で下げ、low[v] == disc[v] で成分を切り出す旨
  （Kosaraju法も同じ形）を案内。
- TH059: `disc.tarjan` / `disc.scc` /
  `disc.lowlink` / `disc.low` / `disc.disc` /
  `disc.discovery` / `disc.index` / `disc.onstack` /
  `disc.on_stack` / `disc.component` /
  `disc.components` / `disc.comp` / `disc.kosaraju` /
  `disc.condensation` が素だった（`.stack` は
  クイックソート文脈で説明済みのため対象外）。
  隣接リスト・発見時刻・lowlink・スタック上
  フラグ・成分番号・明示DFSフレームは要素そのもの、
  時刻カウンタ・スタック先端・成分数は int 変数で
  ある旨を案内（入口の正規表現の選択肢へも新
  フィールド名を追加。tape宣言がある場合だけに
  限定）。
- TH004: `Pahawh`/`Hmong`/`Vowel`/`Consonant`/
  `Mark`/`Sign`/`Digit`/`Number`/`Clan`/`Keeb`/
  `Keev`/`Kib`/`Vau`/`Ntsau`/`Lau`/`Hau`/`Cim`/
  `Tub`/`So`/`Vos`/`Thom`/`Xyeem`/`Tsheej`/`Zero`/
  `Nine`/`Tens`/`Hundreds`/`Millions`/`Trillions`/
  `Lub`/`Xyoo`/`Hli`/`Tau`/`Los`/`Mus` と
  `Syloti`/`Nagri`/`Letter`/`Sign`/`Vowel`/
  `Poetry`/`Mark`/`Alternate`/`Hasanta`/
  `Dvisvara`/`Anusvara`/`Ko`/`Kho`/`Go`/`Gho`/
  `Co`/`Cho`/`Jo`/`Tto`/`To`/`Tho`/`Do`/`No`/`Po`/
  `Pho`/`Bo`/`Mo`/`Ro`/`Lo`/`So`/`Ho`/`A`/`I`/`U`/
  `E`/`O`/`Oo` が一般案内（raw_pt）へ落ちていた。
  どちらも文字名では選べず字形は輪郭の集まりで
  ある旨を案内。一般名は同行にその文字体系の
  グリフがある場合だけに限定した（`Hmong` 単独も
  他のHmong系文字体系があるため同行グリフ範囲で
  限定し、`Pahawh`/`Syloti` のみ無条件。`Sign`/
  `Letter`/`A`/`Ko` は他文字体系とも共通のため
  同行のグリフ範囲で振り分け、Wancho文字行での
  `Sign` 案内、Adlam文字行での `Letter` 案内、
  チェロキー文字行での `A` 案内、Tai Viet文字行
  での `Ko` 案内、Miao文字行での `Pa` 案内は
  不変であることをテストで固定した）。
- TH071: `pahawh-hmong-vowel-keeb`〜
  `pahawh-hmong-clan-sign-vwj`（母音・子音・
  記号・数字・氏族記号127件）と
  `syloti-nagri-letter-a`〜
  `syloti-nagri-sign-alternate-hasanta`
  （文字・記号・詩歌記号45件）の別名解決を追加
  （計172件）。裸の文字名は他文字体系名や英単語
  とも衝突するため意図的に入れていない。post名
  `u16B00`/`u16B1C`/`u16B1F`/`u16B50`
  （Noto Sans Pahawh Hmong）と
  `uniA800`/`uniA805`（Noto Sans Syloti Nagri）が
  そのまま解決することは実測済み。なお
  `pahawh-keeb` / `syloti-a` の別名は追加して
  いない。

## テスト

- 新規 `test_compiler175_realuse_a.py`: **153/153
  PASS**（exit 0。実フォント3件、Tarjan独立照合＋
  Kosaraju＋明示フレーム再現、実使用3用途と
  バイト不変、post名の解決、診断138件）。
- 回帰確認: 共有名の振り分け（Wancho `Sign`・
  Adlam `Letter`・チェロキー `A`・Tai Viet `Ko`・
  Miao `Pa`、および `Sign`/`Letter`/`A`/`Ko` の
  新文脈）は新規テスト内で固定した。前弾
  `test_compiler174_realuse_a.py` の直接実行は
  統合担当の回帰に委ねる（共有名ピンは上記の
  通り新規テスト内でも確認）。
- 既存テストのピン更新は不要だった。

## 残り・申し送り

- 実バグ（意味論）は踏んでいない。仕様判断・
  受理範囲変更が要る申し送りは新たに発生して
  いない。`component` / `components` / `dfs` /
  `low` / `index` / `comp` 等の具体策は Tarjan
  文脈で追加したため、他文脈でも同じ案内が出る
  （内容は隣接リスト・発見時刻・lowlink 等を
  tape 要素と int 変数で持つ旨で、文脈によらず
  誤りではない）。
- 未検証: 生成フォントの実ラスタライザ描画、
  Tarjanの prep バイトコードを実インタプリタで
  実行した結果（独立Python照合と生成バイト
  不変まで）。未ヒンティング書体への
  keep-append で cvt が新規作成される形は Noto
  Sans Pahawh Hmong で実測したが、他の
  未ヒンティング書体・他ラスタライザでの描画は
  未検証。TH071 の Pahawh Hmong文字・Syloti
  Nagri文字 post名はそれぞれ Noto Sans Pahawh
  Hmong / Noto Sans Syloti Nagri で実測した形で、
  他フォントでは post名が異なることがある。
  `pahawh-keeb` / `syloti-a` の別名は未追加。
  `Hmong`/`Sign`/`Letter`/`A`/`Ko` 単独（同行に
  どの文字体系のグリフも無い）は従来案内に戻る。
  Pahawh Hmongの氏族記号の一部（U+16B7D・
  U+16B8B）は複合グリフだが、keep-appendしたのは
  基本形4グリフのみで、複合グリフへの波及・
  実シェーパでの表示は未検証。Syloti Nagriは
  結合記号（母音記号・hasanta）を持つ書体だが、
  keep-appendしたのは独立文字2グリフのみで、
  結合表示は未検証。
- Standalone輪郭借用に使えるUPEM 2048書体は
  このマシンでは compiler130〜174 で全て使用済み
  のため、今回は Liberation Mono Regular の
  未使用グリフ・役割で再利用した。次弾以降も
  同様の再利用になるか、新しい実フォントの
  入手が要るかは判断待ち。未使用の実フォント
  候補として Noto Sans Mayan Numerals・
  Noto Sans Indic Siyaq Numbers・
  Noto Serif Nyiakeng Puachue Hmong 等が残って
  いる（語・ファイルとも compiler130〜174の
  テスト・報告で未使用を grep 確認済み。ただし
  Nyiakeng Puachue Hmong は `Hmong` 共有名の
  振り分けに注意）。未使用のアルゴリズム候補は
  今回 Tarjan を消費したため新たに探す必要が
  ある。
- 編集は `diag_catalog.py`（自分の追加箇所のみ、
  追記中心。既存行の変更は TH059 入口正規表現の
  選択肢追加と TH071 別名表の末尾のみ）、新規
  テスト、本報告のみ。examples/・docs/・
  truesharp.py・CLIヒント表など他系統ファイル
  には触っていない。ただし `diag_catalog.py` は
  並行系統（系統B）も編集中のため、統合時に
  競合確認が要る（自分の追加は TH004 Pahawh
  Hmong/Syloti Nagriブロック、TH059・TH001・
  TH057・TH051 の Tarjan案内、TH071 別名172件）。
  統合回帰全体・ZIP・pushは統合担当に委ねる。
