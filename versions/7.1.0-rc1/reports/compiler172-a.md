# compiler172 系統A 実使用検証（保守モード）

beta2保守モード。能動的FAIL掘り（K08感度・敵対的
オブジェクト上書き）は行っていない。必須3用途を
compiler130〜171とは別の実例で実行した（篩・
Brainfuck・ライフゲーム・Rule110・LEB128・UTF-8・
Hamming・トポロジカルソート・LIS・最大フロー・
Bellman-Ford・Viterbi・A*等は既出のため、
reports／realuseテストをgrepして未使用を確認した
Manacher法を採用。minimax・Fenwick・Tarjanも
未使用だった）。意味論バグは踏まず、修正は全て
`diag_catalog.py` の診断表示・具体策のみ（意味論・
受理範囲・診断コード・終了コード不変）。版番号は
7.1.0-beta2のまま上げていない。GA・凍結・完了
宣言ではない。

## 実使用3用途

1. チューリング完全で遊ぶ: Manacher法。12文字
   `aabaabaaabaa`（文字コード1/2）を
   tape<int, 12> で持ち、奇数中心の半径 d1・
   偶数中心の半径 d2 を各 tape<int, 12> に、
   既知の右端 l/r の内側では鏡像の半径を流用して
   計算した。d1=[1,1,3,1,1,3,1,5,1,3,1,1]・
   d2=[0,1,0,0,4,0,0,1,1,0,0,1]・回文部分文字列
   合計30・最長9（開始位置3、`aabaaabaa`）・
   重み付きチェックサム699を、独立Python Manacher
   と全部分文字列の総当たり列挙の両方で照合した
   （while ループ・再帰なし・文字列型なし）。
   輪郭は Liberation Mono Regular
   （LiberationMono-Regular.ttf、UPEM 2048）の Y
   （1輪郭、realuseテストで未使用のグリフ）を
   借用し、合計-30で変位。生成グリフは
   .notdef/Y/space、Yの命令104バイト、prep 1920
   バイト、生成2992バイト。この書体ファイル自体は
   compiler141・163〜171等で使用済みだが、この
   マシンで Standalone輪郭借用に使えるUPEM 2048
   書体は compiler130〜171で全て使用済みのため、
   未使用のグリフ・役割で再利用した（正直に残す）。
2. ヒンティングを楽にする: Noto Sans Warang Citi
   Regular（UPEM 1000、181グリフ。cvt・fpgm・
   prep・命令が当初一切無い未ヒンティング書体）の
   𑢠 𑢡 𑢢 𑢣（大文字 NGAA/A/WI/YU、輪郭1/1/1/1、
   命令は当初すべて0バイト）。NGAA に ppem帯
   （9..13 / 14..24）、A にステムトークン
   70.funits（VerticalPair.Leftmost.Width）。
   Modify keep-appendで4文字の命令が
   169/72/55/55 バイトになり、cvt が [70] のみで
   新規作成され、fpgm・prep は無いまま、グリフ数
   181不変、生成25696バイトであることを実測した。
   この書体ファイルは compiler130〜171のテスト・
   報告で未使用であることを照合した（「warang-citi」
   の語自体は compiler163のCLIフラグ名としてのみ
   既出）。
3. 既存フォント改造: Noto Sans Chakma Regular
   （UPEM 1000、212グリフ。cvt・fpgm・prep ありの
   既ヒンティング書体）の 𑄃（aa_chakma、AA、
   1輪郭、命令67→122バイト）と 𑄇（kaa_chakma、
   KAA、1輪郭、41→96バイト）を keep-append。
   グリフ数212不変、cvt 不変、生成59504バイトで
   あることを実測した。この書体ファイルも
   compiler130〜171で未使用であることを照合した
   （「chakma」の語自体は compiler160のCLIフラグ名
   としてのみ既出）。

実フォント3件はいずれも実在確認した
（Liberation Mono、Noto Sans Warang Citi、
Noto Sans Chakma）。Warang Citi文字・Chakma文字
（UPEM 1000）は Standalone の輪郭借用には使えず
（UPEM 2048固定）、セレクタ・グリフ名の診断
プローブにのみ使った。診断プローブの輪郭入力には
Liberation Mono Regular を使った。

正常入力の生成バイトは編集前ベースラインと
SHA-256一致:

- Manacher: `648e9fb84d6a4d7889062ea4a829a7b93ebf9be192fdba7e460dcc8d8449420b`
- Warang Citi文字: `7aedf434bb8c75f38546d77c92baa7550a97ab77ee5d65a102fbc96a81771ebb`
- Modify: `1930246ebd61808a5f7e57f5f29a6c9c7710ec5c08c9dff42ed90c39af3634fa`

## 踏んだ摩擦と修正（diag_catalog.py のみ）

- TH001: `manacher x;` / `palindrome x;` /
  `palindromic x;` / `radius x;` / `radii x;` /
  `center x;` / `centre x;` / `substring x;` /
  `d1 x;` / `d2 x;` / `longest_palindrome x;`
  宣言が素だった（`string` は説明済みのため
  対象外）。回文型自体が無く、文字コード・半径
  d1/d2 は tape の要素の int、中心・最長・開始
  位置は int 変数である旨を案内。
- TH051: `var x: manacher` 等（manacher/
  palindrome/radius/radii/center/substring）が
  素だった（`string`/`char` は説明済みのため
  対象外）。上記と同様に案内し、誤誘導の
  「もしかして」が出ないことをテストで固定した。
- TH057: `manacher(1)` / `palindrome(1)` /
  `is_palindrome(1)` / `longest_palindrome(1)` /
  `palindromic_radius(1)` / `radius(1)` /
  `expand_around_center(1)` / `center_expand(1)`
  が素だった。既知の右端の内側では鏡像の半径を
  流用し、s[i-k] と s[i+k] を比べて展開する旨を
  案内。
- TH059: `s.manacher` / `s.palindrome` /
  `s.radius` / `s.radii` / `s.center` /
  `s.centre` / `s.d1` / `s.d2` / `s.longest` /
  `s.start` が素だった（`.length` は実在し、
  `.substring` は説明済みのため対象外）。
  文字コード・半径は要素そのもの、最長・開始
  位置は int 変数である旨を案内（入口の正規表現
  の選択肢へも新フィールド名を追加。tape宣言が
  ある場合だけに限定）。
- TH004: `Warang`/`Citi`/`Capital`/`Small`/
  `Digit`/`Number`/`Ngaa`/`Wi`/`Yu`/`Ya`/`Yo`/
  `Ii`/`Uu`/`Ang`/`Ga`/`Ko`/`Eny`/`Yuj`/`Uc`/
  `Enn`/`Odd`/`Tte`/`Nung`/`Da`/`Am`/`Bu`/`Pu`/
  `Hiyo`/`Holo`/`Horr`/`Har`/`Ssuu`/`Sii`/
  `Viyo`/`A`/`E`/`O` と `Chakma`/`Aa`/`Ii`/`Uu`/
  `Kaa`/`Khaa`/`Gaa`/`Ghaa`/`Ngaa`/`Caa`/`Chaa`/
  `Jaa`/`Jhaa`/`Nyaa`/`Ttaa`/`Tthaa`/`Ddaa`/
  `Ddhaa`/`Nnaa`/`Taa`/`Thaa`/`Daa`/`Dhaa`/`Naa`/
  `Paa`/`Phaa`/`Baa`/`Bhaa`/`Maa`/`Yyaa`/`Yaa`/
  `Raa`/`Laa`/`Waa`/`Saa`/`Haa`/`Vaa`/`Lhaa`/
  `Vowel`/`Sign`/`Virama`/`Digit`/`Danda`/
  `Candrabindu`/`Anusvara`/`Visarga`/`Maayyaa`/
  `A`/`E`/`U`/`I` が一般案内（raw_pt）へ落ちて
  いた（`Capital` は `CapHeight` へ誤誘導されて
  いた。`At` は @ 文脈で説明済みのため対象外）。
  どちらも文字名では選べず字形は輪郭の集まりで
  ある旨を案内。一般名は同行にその文字体系の
  グリフがある場合だけに限定した（`Ngaa` は
  Warang Citi と Chakma の両方にあるため同行の
  グリフ範囲で振り分け、Lepcha文字行での `Aa`
  案内、チェロキー文字行での `A` 案内、Osage
  文字行での `Capital` 案内は不変であることを
  テストで固定した）。
- TH071: `warang-citi-capital-ngaa`〜
  `warang-citi-number-ninety`（大文字・小文字・
  数字・数詞83件）と `chakma-sign-candrabindu`〜
  `chakma-vowel-sign-ei`（記号・字母・母音記号・
  数字・句読点等70件）の別名解決を追加（計153件。
  Chakma の VAA（U+11147）は Noto Sans Chakma に
  収録が無いため入れていない）。裸の文字名は他
  文字体系名や英単語とも衝突するため意図的に
  入れていない。post名 `NGAA_wara`/`A_wara`/
  `WI_wara`/`YU_wara`（Noto Sans Warang Citi）と
  `aa_chakma`/`kaa_chakma`（Noto Sans Chakma）が
  そのまま解決することは実測済み。なお
  `warang-ngaa` / `chakma-letter-aa` の別名は
  追加していない。

## テスト

- 新規 `test_compiler172_realuse_a.py`: **154/154
  PASS**（exit 0。実フォント3件、Manacher独立
  照合＋総当たり、実使用3用途とバイト不変、
  post名の解決、診断139件）。初回実行は d1 の
  期待値の写し間違い（d1[2]=3）と、説明済みの
  `At` を Warang Citi 対象に入れていたため
  153/155だったが、どちらもテスト側を直して
  154/154を確認した（diag側の追加修正は不要
  だった）。
- 回帰確認: 共有名の振り分け（Lepcha `Aa`・
  チェロキー `A`・Osage `Capital`、および
  `Ngaa` の両文脈）は新規テスト内で固定し、
  `test_compiler171_realuse_a.py` 120/120 PASS を
  直接実行で確認した。
- 既存テストのピン更新は不要だった。

## 残り・申し送り

- 実バグ（意味論）は踏んでいない。仕様判断・受理
  範囲変更が要る申し送りは新たに発生していない。
  `At` の具体策は @ 文脈のままで、Warang Citi
  文脈ではやや的外れだが、文脈を区別できないため
  今回は触っていない。`.center` / `.start` /
  `.longest` 等の具体策はManacher文脈で追加した
  ため、他文脈でも同じ案内が出る（内容は文字
  コード・半径を tape 要素と int 変数で持つ旨で、
  文脈によらず誤りではない）。`center x;` /
  `substring x;` の案内もManacher文脈だが、
  文字列型が無く文字コード列を tape で持つ旨
  自体は文脈によらず正しい。
- 未検証: 生成フォントの実ラスタライザ描画、
  Manacherの prep バイトコードを実インタプリタで
  実行した結果（独立Python照合・総当たりと生成
  バイト不変まで）。未ヒンティング書体への
  keep-append で cvt が新規作成される形は Noto
  Sans Warang Citi で実測したが、他の未
  ヒンティング書体・他ラスタライザでの描画は
  未検証。TH071 の Warang Citi文字・Chakma文字
  post名はそれぞれ Noto Sans Warang Citi / Noto
  Sans Chakma で実測した形で、他フォントでは
  post名が異なることがある。`warang-ngaa` /
  `chakma-letter-aa` の別名は未追加。Chakma の
  VAA は当該フォント未収録のため別名も無い。
  `Ngaa`/`Aa`/`A` 単独（同行にどの文字体系の
  グリフも無い）は従来案内に戻る。
- Standalone輪郭借用に使えるUPEM 2048書体はこの
  マシンでは compiler130〜171 で全て使用済みの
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
  競合確認が要る（自分の追加は TH004 Warang
  Citi/Chakmaブロック、TH059・TH001・TH057・
  TH051 のManacher案内、TH071 別名153件）。
  統合回帰全体・ZIP・pushは統合担当に委ねる。
