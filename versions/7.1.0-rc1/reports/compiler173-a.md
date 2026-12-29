# compiler173 系統A 実使用検証（保守モード）

beta2保守モード。能動的FAIL掘り（K08感度・敵対的
オブジェクト上書き）は行っていない。必須3用途を
compiler130〜172とは別の実例で実行した（篩・
Brainfuck・ライフゲーム・Rule110・LEB128・UTF-8・
Hamming・トポロジカルソート・LIS・最大フロー・
Bellman-Ford・Viterbi・A*・Manacher等は既出のため、
reports／realuseテストをgrepして未使用を確認した
Fenwick木を採用。minimax・Tarjanも未使用だった。
fenwick の語自体は compiler172で未使用候補として
名前だけ既出）。意味論バグは踏まず、修正は全て
`diag_catalog.py` の診断表示・具体策のみ（意味論・
受理範囲・診断コード・終了コード不変）。版番号は
7.1.0-beta2のまま上げていない。GA・凍結・完了
宣言ではない。

## 実使用3用途

1. チューリング完全で遊ぶ: Fenwick木（binary
   indexed tree）。配列 [3,1,4,1,5,9,2,6,5,3,5,8] を
   tape<int, 12> で持ち、bit配列を tape<int, 13> の
   1始まり添字で、lowbit `j & (0 - j)` をインライン
   展開して（関数定義は fpgm 内だけのため補助関数は
   使えない）点更新で構築し、add(3, +7)・
   add(10, -2) の後、bit=[0,3,4,11,16,5,14,2,38,5,
   6,5,19]・累積和 [0,3,4,15,16,21,30,32,38,43,44,
   49,57]・合計57・区間和（4..9）28・二分リフティング
   による kth(25)=6・kth(50)=12・重み付きチェック
   サム1051を、独立Python Fenwickと総当たり累積和・
   kthの両方で照合した（while ループ・再帰なし）。
   輪郭は Liberation Mono Regular
   （LiberationMono-Regular.ttf、UPEM 2048）の T
   （1輪郭、realuseテストで未使用のグリフ）を
   借用し、合計-57で変位。生成グリフは
   .notdef/T/space、Tの命令104バイト、prep 1279
   バイト、生成9884バイト。この書体ファイル自体は
   compiler141・163〜172等で使用済みだが、この
   マシンで Standalone輪郭借用に使えるUPEM 2048
   書体は compiler130〜172で全て使用済みのため、
   未使用のグリフ・役割で再利用した（正直に残す）。
2. ヒンティングを楽にする: Noto Sans Miao
   Regular（UPEM 1000、365グリフ。cvt・fpgm・
   prep・命令が当初一切無い未ヒンティング書体）の
   𖼀 𖼁 𖼂 𖼄（PA/BA/YI PA/MA、輪郭1/2/1/1、
   命令は当初すべて0バイト）。PA に ppem帯
   （9..13 / 14..24）、BA にステムトークン
   70.funits（VerticalPair.Leftmost.Width）。
   Modify keep-appendで4文字の命令が
   169/78/55/55 バイトになり、cvt が [70] のみで
   新規作成され、fpgm・prep は無いまま、グリフ数
   365不変、生成36652バイトであることを実測した。
   この書体ファイルは compiler130〜172のテスト・
   報告で未使用であることを照合した（「miao」の語
   自体は compiler160のCLIフラグ名としてのみ既出）。
3. 既存フォント改造: Noto Sans Hanifi Rohingya
   Regular（UPEM 1000、179グリフ。cvt・fpgm・prep
   ありの既ヒンティング書体）の 𐴔（ma-rohg、MA、
   3輪郭、命令95→162バイト）と 𐴰（zero-rohg、
   数字0、2輪郭、49→110バイト）を keep-append。
   グリフ数179不変、cvt 不変、生成27236バイトで
   あることを実測した。この書体ファイルも
   compiler130〜172で未使用であることを照合した
   （「hanifi-rohingya」の語自体は compiler161の
   CLIフラグ名としてのみ既出）。

実フォント3件はいずれも実在確認した
（Liberation Mono、Noto Sans Miao、
Noto Sans Hanifi Rohingya）。Miao文字・Hanifi
Rohingya文字（UPEM 1000）は Standalone の輪郭借用
には使えず（UPEM 2048固定）、セレクタ・グリフ名の
診断プローブにのみ使った。診断プローブの輪郭入力
には Liberation Mono Regular を使った。

正常入力の生成バイトは編集前ベースラインと
SHA-256一致:

- Fenwick: `8dded7c199c74a54fad7c861671b7a5bf46384743cfca00a1cea7e76c6cbc01b`
- Miao文字: `0215de3af76c5229099afffac05232dd4aeb977f5c32f6ea93ee3ff940fc1f50`
- Modify: `969a5ef47fe958ab01ab63cd1ffdb8b4dc818d25e8bb5960ef580930d0ba12e5`

## 踏んだ摩擦と修正（diag_catalog.py のみ）

- TH001: `fenwick x;` / `binary_indexed_tree x;` /
  `prefix_sum x;` / `lowbit x;` / `range_sum x;` /
  `point_update x;` / `find_kth x;` /
  `index_tree x;` 宣言が素だった（`bit`/`tree` は
  説明済みのため対象外）。Fenwick木型自体が無く、
  元の配列・bit配列・累積和は tape の要素の int、
  合計・区間和・k番目の位置は int 変数である旨を
  案内。
- TH051: `var x: fenwick` 等（fenwick/prefix_sum/
  lowbit/range_sum）が素だった（`bit`/`tree` は
  説明済みのため対象外）。上記と同様に案内し、
  誤誘導の「もしかして」が出ないことをテストで
  固定した。
- TH057: `fenwick(1)` / `prefix_sum(1)` /
  `range_sum(1)` / `point_update(1)` /
  `lowbit(1)` / `find_kth(1)` / `add(1)` /
  `update(1)` / `query(1)` が素だった（`sum` は
  説明済みのため対象外）。点更新は lowbit で添字を
  進め、累積和は戻して集め、区間和は累積和の差、
  k番目は2の冪の step を半分にしながら比べる旨を
  案内。
- TH059: `bit.fenwick` / `bit.bit` /
  `bit.prefix_sum` / `bit.prefix` / `bit.lowbit` /
  `bit.range_sum` / `bit.total` / `bit.find_kth` /
  `bit.kth` が素だった（`.find_kth` は `Width` へ
  誤誘導されていた。`.length` は実在し、`.size` は
  説明済みのため対象外）。元の配列・bit配列・累積和
  は要素そのもの、合計・区間和・k番目の位置は int
  変数である旨を案内（入口の正規表現の選択肢へも
  新フィールド名を追加。tape宣言がある場合だけに
  限定）。
- TH004: `Miao`/`Letter`/`Sign`/`Vowel`/`Tone`/
  `Archaic`/`Reformed`/`Aspiration`/
  `Nasalization`/`Pa`/`Ba`/`Yi`/`Pla`/`Ma`/`Mha`/
  `Fa`/`Va`/`Ta`/`Da`/`Tta`/`Na`/`La`/`Ka`/`Ga`/
  `Qa`/`Nga`/`Ha`/`Xa`/`Sha`/`Tsa`/`Sa`/`Wa`/`Ah`/
  `A`/`Aa`/`O`/`E`/`I`/`U` と `Hanifi`/`Rohingya`/
  `Letter`/`A`/`Ba`/`Pa`/`Ta`/`Tta`/`Ja`/`Ca`/`Ha`/
  `Kha`/`Fa`/`Da`/`Dda`/`Ra`/`Rra`/`Za`/`Sa`/`Sha`/
  `Ka`/`Ga`/`La`/`Ma`/`Na`/`Wa`/`Kinna`/`Ya`/`Nga`/
  `Nya`/`Va`/`Vowel`/`I`/`U`/`E`/`O`/`Mark`/
  `Sakin`/`Khonna`/`Harbahay`/`Tahala`/`Tana`/
  `Tassi`/`Digit`/`Zero`/`One`/`Nine` が一般案内
  （raw_pt）へ落ちていた（`Tone` は `Tokens` へ
  誤誘導されていた）。どちらも文字名では選べず字形
  は輪郭の集まりである旨を案内。一般名は同行にその
  文字体系のグリフがある場合だけに限定した
  （`Pa`/`Ba`/`Ma`/`Ta` 等は Miao と Hanifi
  Rohingya の両方にあるため同行のグリフ範囲で
  振り分け、Lepcha文字行での `Aa` 案内、チェロキー
  文字行での `A` 案内、Osage文字行での `Capital`
  案内、Warang Citi／Chakma文字行での `Ngaa` 案内は
  不変であることをテストで固定した）。
- TH071: `miao-letter-pa`〜
  `miao-letter-reformed-tone-8`（字母・記号・母音
  記号・声調149件）と `hanifi-rohingya-letter-a`〜
  `hanifi-rohingya-digit-nine`（字母・母音・記号・
  数字50件）の別名解決を追加（計199件）。裸の文字名
  は他文字体系名や英単語とも衝突するため意図的に
  入れていない。post名 `u16F00`/`u16F01`/`u16F02`/
  `u16F04`（Noto Sans Miao）と `ma-rohg`/
  `zero-rohg`（Noto Sans Hanifi Rohingya）がその
  まま解決することは実測済み。なお `miao-pa` /
  `hanifi-rohingya-ma` / `rohingya-letter-ma` の
  別名は追加していない。

## テスト

- 新規 `test_compiler173_realuse_a.py`: **150/150
  PASS**（exit 0。実フォント3件、Fenwick独立
  照合＋総当たり、実使用3用途とバイト不変、
  post名の解決、診断135件）。初回実行は並行系統が
  編集中だった outline_input.py の一時的な構文破損に
  当たり Fenwick生成1件が内部エラーで147/148だったが、
  編集完了後に再実行して150/150を確認した（自分の
  追加・テスト側の修正は不要だった）。
- 回帰確認: 共有名の振り分け（Lepcha `Aa`・
  チェロキー `A`・Osage `Capital`・Warang/Chakma
  `Ngaa`、および `Pa`/`Ba`/`Ma`/`Ta` の両文脈）は
  新規テスト内で固定した。前弾
  `test_compiler172_realuse_a.py` の直接実行は
  統合担当の回帰に委ねる（共有名ピンは上記の通り
  新規テスト内でも確認）。
- 既存テストのピン更新は不要だった。

## 残り・申し送り

- 実バグ（意味論）は踏んでいない。仕様判断・受理
  範囲変更が要る申し送りは新たに発生していない。
  `add` / `update` / `query` / `.total` / `.prefix`
  等の具体策はFenwick文脈で追加したため、他文脈
  でも同じ案内が出る（内容は配列・累積和を tape
  要素と int 変数で持つ旨で、文脈によらず誤りでは
  ない）。
- 未検証: 生成フォントの実ラスタライザ描画、
  Fenwickの prep バイトコードを実インタプリタで
  実行した結果（独立Python照合・総当たりと生成
  バイト不変まで）。未ヒンティング書体への
  keep-append で cvt が新規作成される形は Noto
  Sans Miao で実測したが、他の未ヒンティング書体・
  他ラスタライザでの描画は未検証。TH071 の
  Miao文字・Hanifi Rohingya文字 post名はそれぞれ
  Noto Sans Miao / Noto Sans Hanifi Rohingya で
  実測した形で、他フォントでは post名が異なる
  ことがある。`miao-pa` / `hanifi-rohingya-ma` /
  `rohingya-letter-ma` の別名は未追加。`Pa`/`Aa`/
  `A` 単独（同行にどの文字体系のグリフも無い）は
  従来案内に戻る。
- Standalone輪郭借用に使えるUPEM 2048書体はこの
  マシンでは compiler130〜172 で全て使用済みの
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
  並行系統（系統B）も編集中のため、統合時に
  競合確認が要る（自分の追加は TH004 Miao/Hanifi
  Rohingyaブロック、TH059・TH001・TH057・TH051 の
  Fenwick案内、TH071 別名199件）。
  統合回帰全体・ZIP・pushは統合担当に委ねる。
