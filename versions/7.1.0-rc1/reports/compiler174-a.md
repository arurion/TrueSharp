# compiler174 系統A 実使用検証（保守モード）

beta2保守モード。能動的FAIL掘り（K08感度・敵対的
オブジェクト上書き）は行っていない。必須3用途を
compiler130〜173とは別の実例で実行した（篩・
Brainfuck・ライフゲーム・Rule110・LEB128・UTF-8・
Hamming・トポロジカルソート・LIS・最大フロー・
Bellman-Ford・Viterbi・A*・Manacher・Fenwick等は
既出のため、reports／realuseテストをgrepして
未使用を確認したminimaxを採用。Tarjanも未使用
だった。minimaxの語自体は compiler172・173で
未使用候補として名前だけ既出）。意味論バグは
踏まず、修正は全て `diag_catalog.py` の診断表示・
具体策のみ（意味論・受理範囲・診断コード・
終了コード不変）。版番号は7.1.0-beta2のまま
上げていない。GA・凍結・完了宣言ではない。

## 実使用3用途

1. チューリング完全で遊ぶ: minimax（三目並べ
   全探索）。盤面 X O X / . O . / . . X を
   tape<int, 9>（X=1、O=-1、空き=0）、勝ち筋
   8本を tape<int, 24>、手ごとの評価値を
   tape<int, 9> で持ち、Xの手番で合法手すべてを
   入れ子 while ループで評価した（再帰なし。
   関数定義は fpgm 内だけのため勝敗判定は
   各手番にインライン展開）。評価値は
   [99,99,99,-8,99,9,-8,7,99]（99は占有マス）、
   最良手は5（2-5-8の列が揃う）で評価値9、
   着手評価31回、重み付きチェックサム22を、
   独立Pythonの再帰minimax（根の値9、32ノード）
   とalpha-beta（同じく値9、18ノード）、および
   入れ子ループの着手回数の再現で照合した。
   輪郭は Liberation Mono Regular
   （LiberationMono-Regular.ttf、UPEM 2048）の X
   （1輪郭、realuseテストで未使用のグリフ）を
   借用し、評価値-9で変位。生成グリフは
   .notdef/X/space、Xの命令104バイト、prep 3062
   バイト、生成4284バイト。この書体ファイル自体は
   compiler141・163〜173等で使用済みだが、この
   マシンで Standalone輪郭借用に使えるUPEM 2048
   書体は compiler130〜173で全て使用済みのため、
   未使用のグリフ・役割で再利用した（正直に残す）。
2. ヒンティングを楽にする: Noto Sans Wancho
   Regular（UPEM 1000、95グリフ。cvt・fpgm・
   prep・命令が当初一切無い未ヒンティング書体）の
   AA A CA GA（輪郭2/3/1/1、命令は当初すべて
   0バイト）。AA に ppem帯（9..13 / 14..24）、
   CA にステムトークン80.funits
   （VerticalPair.Leftmost.Width）。当初ステムは
   A（3輪郭）に置いたが Contour[1].Left との
   TH068拘束競合に当たったため CA へ移した
   （診断自体は具体的で、意味論バグではない）。
   Modify keep-appendで4文字の命令が
   175/67/76/55 バイトになり、cvt が [80] のみで
   新規作成され、fpgm・prep は無いまま、グリフ数
   95不変、生成19328バイトであることを実測した。
   この書体ファイルは compiler130〜173のテスト・
   報告で未使用であることを照合した（「wancho」
   の語自体も既出なし）。
3. 既存フォント改造: Noto Sans Adlam Regular
   （UPEM 1000、361グリフ。cvt・fpgm・prep
   ありの既ヒンティング書体）の大文字ALIF
   （u1E900、1輪郭、命令74→129バイト）と
   大文字BA（u1E904、2輪郭、139→200バイト）を
   keep-append。グリフ数361不変、cvt 不変、
   生成94208バイトであることを実測した。この
   書体ファイルも compiler130〜173で未使用で
   あることを照合した（「adlam」の語自体も
   既出なし）。

実フォント3件はいずれも実在確認した
（Liberation Mono、Noto Sans Wancho、
Noto Sans Adlam）。Wancho文字・Adlam文字
（UPEM 1000）は Standalone の輪郭借用には
使えず（UPEM 2048固定）、セレクタ・グリフ名の
診断プローブにのみ使った。診断プローブの輪郭
入力には Liberation Mono Regular を使った。

正常入力の生成バイトは編集前ベースラインと
SHA-256一致:

- minimax: `0d7481949c2ceee13b5186472a53db3654c004e6bff352e6121ef2f5e2a05db2`
- Wancho文字: `f2dc8ddaba5e6c8337b07e60b3c3823afd8aa7187ff717c8b3dad6f64f3cb425`
- Modify: `e38d499afac828c5601b4407fb9be829db17bd6ad6d5a537daac7e0519fca199`

## 踏んだ摩擦と修正（diag_catalog.py のみ）

いずれも `_C174_A_` 系の独立した表・分岐として
追加した。

- TH001: `minimax x;` / `alpha_beta x;` /
  `alphabeta x;` / `game_tree x;` /
  `tic_tac_toe x;` / `tictactoe x;` /
  `best_move x;` / `negamax x;` /
  `evaluation x;` / `maximizer x;` /
  `minimizer x;` / `player x;` / `opponent x;` /
  `winner x;` / `move x;` 宣言が素だった
  （`board` は説明済みのため対象外）。minimax型
  自体が無く、盤面・勝ち筋・手ごとの評価値は
  tape の要素の int、最良手・評価値・alpha/beta・
  探索ノード数は int 変数である旨を案内。
- TH051: `var x: minimax` 等（minimax/alpha_beta/
  best_move/negamax/evaluation/game_tree）が素
  だった（`board` は説明済みのため対象外）。
  上記と同様に案内し、誤誘導の「もしかして」が
  出ないことをテストで固定した。
- TH057: `minimax(1)` / `alpha_beta(1)` /
  `negamax(1)` / `best_move(1)` / `evaluate(1)` /
  `winner(1)` / `game_over(1)` /
  `legal_moves(1)` / `make_move(1)` /
  `undo_move(1)` / `tic_tac_toe(1)` が素だった。
  空きマスを走査して着手し、勝敗を判定したら
  戻し、相手の手では最小・自分の手では最大を
  取る旨（alpha-beta枝刈りも同じ形）を案内。
- TH059: `board.minimax` / `board.alpha` /
  `board.beta` / `board.best_move` /
  `board.bestmove` / `board.score` /
  `board.winner` / `board.turn` / `board.player` /
  `board.opponent` / `board.moves` /
  `board.legal_moves` / `board.game_over` /
  `board.nodes` が素だった（`.winner` は `Inner`
  へ誤誘導されていた。`.length` は実在し、
  `.value`/`.depth` は説明済みのため対象外）。
  盤面・勝ち筋・手ごとの評価値は要素そのもの、
  最良手・評価値・alpha/beta・探索ノード数は
  int 変数である旨を案内（入口の正規表現の
  選択肢へも新フィールド名を追加。tape宣言が
  ある場合だけに限定）。
- TH004: `Wancho`/`Letter`/`Tone`/`Digit`/
  `Sign`/`Ngun`/`Tup`/`Koini`/`Aa`/`A`/`Ba`/
  `Ca`/`Da`/`Ga`/`Ya`/`Pha`/`La`/`Na`/`Pa`/
  `Ta`/`Tha`/`Fa`/`Sa`/`Sha`/`Ha`/`Ka`/`Kha`/
  `Nga`/`Za`/`Ja`/`Llha`/`Tsa`/`Zero`/`Nine`/
  `Ang`/`Ong`/`Aan`/`Yih` と `Adlam`/`Capital`/
  `Small`/`Letter`/`Digit`/`Initial`/
  `Exclamation`/`Question`/`Mark`/`Vowel`/
  `Lengthener`/`Gemination`/`Geminate`/
  `Consonant`/`Modifier`/`Hamza`/`Nukta`/
  `Nasalization`/`Alif`/`Daali`/`Laam`/`Miim`/
  `Ba`/`Sinnyiiyhe`/`Pe`/`Bhe`/`Ra`/`E`/`Fa`/
  `I`/`O`/`Dha`/`Yhe`/`Waw`/`Nun`/`Kaf`/`Ya`/
  `U`/`Jiim`/`Chi`/`Ha`/`Qaaf`/`Ga`/`Nya`/
  `Tu`/`Nha`/`Va`/`Kha`/`Gbe`/`Zal`/`Kpo`/
  `Sha`/`Zero`/`Nine` が一般案内（raw_pt）へ
  落ちていた（`Tone` は `Tokens` へ、`Capital`
  は `CapHeight` へ誤誘導されていた）。どちらも
  文字名では選べず字形は輪郭の集まりである旨を
  案内。一般名は同行にその文字体系のグリフが
  ある場合だけに限定した（`Pa`/`Ba`/`Aa`/`A`/
  `Capital` は他文字体系とも共通のため同行の
  グリフ範囲で振り分け、Lepcha文字行での `Aa`
  案内、チェロキー文字行での `A` 案内、Osage
  文字行での `Capital` 案内、Miao文字行での
  `Pa` 案内、Hanifi Rohingya文字行での `Ma`
  案内は不変であることをテストで固定した）。
- TH071: `wancho-letter-aa`〜`wancho-ngun-sign`
  （字母・声調・数字・記号59件）と
  `adlam-capital-letter-alif`〜
  `adlam-initial-question-mark`（大文字・小文字・
  記号・数字88件）の別名解決を追加（計147件）。
  裸の文字名は他文字体系名や英単語とも衝突する
  ため意図的に入れていない。post名 `aa-wcho`/
  `a-wcho`/`ca-wcho`/`ga-wcho`（Noto Sans
  Wancho）と `u1E900`/`u1E904`（Noto Sans
  Adlam）がそのまま解決することは実測済み。
  なお `wancho-aa` / `adlam-alif` の別名は
  追加していない。

## テスト

- 新規 `test_compiler174_realuse_a.py`: **173/173
  PASS**（exit 0。実フォント3件、minimax独立
  照合＋alpha-beta＋着手回数再現、実使用3用途と
  バイト不変、post名の解決、診断158件）。
- 回帰確認: 共有名の振り分け（Lepcha `Aa`・
  チェロキー `A`・Osage `Capital`・Miao `Pa`・
  Hanifi Rohingya `Ma`、および `Pa`/`Ba`/`Aa`/
  `A`/`Capital` の新文脈）は新規テスト内で
  固定した。前弾 `test_compiler173_realuse_a.py`
  の直接実行は統合担当の回帰に委ねる（共有名
  ピンは上記の通り新規テスト内でも確認）。
- 既存テストのピン更新は不要だった。

## 残り・申し送り

- 実バグ（意味論）は踏んでいない。仕様判断・
  受理範囲変更が要る申し送りは新たに発生して
  いない。`score` / `turn` / `player` / `moves` /
  `nodes` / `alpha` / `beta` 等の具体策は
  minimax文脈で追加したため、他文脈でも同じ
  案内が出る（内容は盤面・評価値を tape 要素と
  int 変数で持つ旨で、文脈によらず誤りではない）。
- 未検証: 生成フォントの実ラスタライザ描画、
  minimaxの prep バイトコードを実インタプリタで
  実行した結果（独立Python照合と生成バイト
  不変まで）。未ヒンティング書体への
  keep-append で cvt が新規作成される形は Noto
  Sans Wancho で実測したが、他の未ヒンティング
  書体・他ラスタライザでの描画は未検証。TH071
  の Wancho文字・Adlam文字 post名はそれぞれ
  Noto Sans Wancho / Noto Sans Adlam で実測した
  形で、他フォントでは post名が異なることが
  ある。`wancho-aa` / `adlam-alif` の別名は
  未追加。`Pa`/`Aa`/`A`/`Capital` 単独（同行に
  どの文字体系のグリフも無い）は従来案内に戻る。
  Adlamは右横書き・文脈形（.fina/.init/.medi）
  を持つ書体だが、keep-appendしたのは基本形
  2グリフのみで、文脈形への波及・実シェーパ
  での表示は未検証。
- Standalone輪郭借用に使えるUPEM 2048書体は
  このマシンでは compiler130〜173 で全て使用済み
  のため、今回は Liberation Mono Regular の
  未使用グリフ・役割で再利用した。次弾以降も
  同様の再利用になるか、新しい実フォントの
  入手が要るかは判断待ち。未使用候補として
  Tarjan（強連結成分）が残っている。
- 編集は `diag_catalog.py`（自分の追加箇所のみ、
  追記中心。既存行の変更は TH059 入口正規表現の
  選択肢追加と TH071 別名表の末尾のみ）、新規
  テスト、本報告のみ。examples/・docs/・
  truesharp.py・CLIヒント表など他系統ファイル
  には触っていない。ただし `diag_catalog.py` は
  並行系統（系統B）も編集中のため、統合時に
  競合確認が要る（自分の追加は TH004 Wancho/
  Adlamブロック、TH059・TH001・TH057・TH051 の
  minimax案内、TH071 別名147件）。
  統合回帰全体・ZIP・pushは統合担当に委ねる。
