# compiler161 系統A 実使用検証（保守モード）

beta2保守モード。能動的FAIL掘り（K08感度・敵対的
オブジェクト上書き）は行っていない。必須3用途を
compiler130〜160とは別の実例で実行した（篩・
Sobel畳み込み等は既出のため未使用のBase64符号化を
採用）。意味論バグは踏まず、修正は全て
`diag_catalog.py` の診断表示・具体策のみ（意味論・
受理範囲・診断コード・終了コード不変）。版番号は上げて
いない。GA宣言なし。

## 実使用3用途

1. チューリング完全で遊ぶ: Base64符号化（"hinting!" の
   8バイトを tape<int, 8>、3バイトずつ24ビットへ詰めて
   6ビット値11個を tape<int, 12> へ、while ループ・
   再帰なし、範囲分岐で文字コード化）で
   "aGludGluZyE="（6ビット値合計312、パディング1個、
   重み付きコードチェックサム6428）を得て、Pythonの
   base64モジュールで出力文字列そのものまで照合。
   輪郭は DejaVu Sans Bold（UPEM 2048）の @（2輪郭）を
   借用し、チェックサムで変位。生成グリフは
   .notdef/@/space、@の命令114バイト、prep 1060バイト、
   生成13848バイト。この書体ファイルはこれまで未使用。
2. ヒンティングを楽にする: Noto Sans Old South Arabian
   Regular（UPEM 1000、37グリフ。cvt・fpgm・prep・命令が
   当初一切無い未ヒンティング書体）の 𐩠 𐩡 𐩢 𐩣
   （he/lamed/heth/mem、輪郭1/1/1/3、命令は当初すべて
   0バイト）。𐩠 に ppem帯（9..13 / 14..24）、𐩡 に
   ステムトークン 65.funits
   （VerticalPair.Leftmost.Width）。Modify keep-append
   で4文字の命令が 169/72/55/67 バイトになり、cvt が
   [65] のみで新規作成され、fpgm・prep は無いまま、
   グリフ数37不変、生成5656バイトであることを
   実測した。この書体ファイルはこれまで未使用。
3. 既存フォント改造: Noto Sans Avestan Regular
   （UPEM 1000、76グリフ。cvt・fpgm・prep ありの
   既ヒンティング書体）の 𐬀（u10B00、letter a、1輪郭、
   命令52→107バイト）と 𐬐（u10B10、letter ke、2輪郭、
   38→99バイト）を keep-append。グリフ数76不変、
   cvt 不変、生成23044バイトであることを実測した。
   この書体ファイルもこれまで未使用。

実フォント3件はいずれも `fc-list` で実在確認した
（DejaVu Sans Bold、Noto Sans Old South Arabian、
Noto Sans Avestan）。古代南アラビア文字・アヴェスター
文字（UPEM 1000）は Standalone の輪郭借用には使えず
（UPEM 2048固定）、セレクタ・グリフ名の診断プローブに
のみ使った。

正常入力の生成バイトは編集前ベースラインとSHA-256一致:

- Base64符号化: `664d8b68e8e29148500d219ab3924995c95c896017dd17f67ccc39f786bbc02f`
- 古代南アラビア文字: `a8b7ceee8142e8e4db500994baa24a77a9dd15e134ebda527dde58596d5ba1e5`
- Modify: `2c5de4137e1c0fdb9e5584a13c9a038e7bb122540e2f5bbfeac75f57a41bf364`

## 踏んだ摩擦と修正（diag_catalog.py のみ）

- TH001: `base64 b;` / `byte b;` / `bytes b;` /
  `string s;` / `char c;` / `text t;` / `ascii a;` /
  `alphabet a;` / `sextet s;` / `encoding e;` /
  `b64 b;` / `codepoint c;` / `unicode u;` 宣言が
  素だった（`octet` はCRC文脈で説明済み）。文字列・
  バイト列・符号化型自体が無く、入力バイト・6ビット値・
  出力文字コードは tape の要素の int、パディング個数は
  int 変数である旨を案内。`var x: base64` 等（TH051、
  base64/bytes/ascii/alphabet/sextet/encoding/b64/
  codepoint/unicode）も同様に案内（`byte`/`string`/
  `char`/`text` は説明済み）。
- TH057: `base64_encode(1)` / `encode_base64(1)` /
  `b64encode(1)` / `base64_decode(1)` /
  `decode_base64(1)` / `b64decode(1)` /
  `to_base64(1)` / `from_base64(1)` が素だった
  （`encode`/`decode` はハフマン文脈、`ord`/`chr` は
  int 文字コードとして説明済み）。3バイトを24ビットへ
  詰めてシフトとマスクで取り出し、範囲分岐で
  文字コードへ直す旨を案内。
- TH059: `data.bytes` / `data.chars` / `data.text` /
  `data.encoded` / `data.decoded` / `data.alphabet` /
  `data.padding` / `data.sextets` / `data.base64` /
  `data.ascii` が素だった（`.byte`/`.codes` はCRC・
  ハフマン文脈で説明済み、`.length` は tape の長さ
  そのもの）。バイト・6ビット値・文字コードは要素
  そのもの、アルファベット対応は範囲分岐、パディング
  個数は int 変数である旨を案内（入口の正規表現の
  選択肢へも新フィールド名を追加。tape 宣言がある
  場合だけに限定）。
- TH004: `OldSouthArabian`/`SouthArabian`/`He`/`Lamed`/
  `Lamedh`/`Het`/`Heth`/`Mem`/`Qof`/`Qoph`/`Waw`/
  `Shin`/`Resh`/`Beth`/`Taw`/`Sat`/`Kaph`/`Nun`/
  `Kheth`/`Sadhe`/`Samekh`/`Fe`/`Aleph`/`Alef`/`Ain`/
  `Ayn`/`Dhadhe`/`Gimel`/`Daleth`/`Ghayn`/`Teth`/
  `Zayin`/`Zayn`/`Dhaleth`/`Yeh`/`Yodh`/`Thaw`/
  `Theth`/`NumberOne`/`NumberFifty`/`NumericIndicator`
  と `Avestan`/`Aa`/`Ao`/`Aao`/`An`/`Aan`/`Ae`/`Aee`/
  `Ee`/`Oo`/`Ii`/`Uu`/`Ke`/`Xe`/`Xye`/`Xve`/`Ge`/
  `Gge`/`Ghe`/`Ce`/`Je`/`Te`/`The`/`De`/`Dhe`/`Tte`/
  `Pe`/`Fe`/`Be`/`Bhe`/`Nge`/`Ngye`/`Ngve`/`Ne`/`Nye`/
  `Nne`/`Me`/`Hme`/`Yye`/`Ye`/`Ve`/`Re`/`Le`/`Se`/
  `Ze`/`She`/`Zhe`/`Shye`/`Sshe`/`He` が一般案内へ
  落ちていた。古代南アラビア文字・アヴェスター文字は
  文字名では選べず字形は輪郭の集まりである旨を案内。
  一般名は同行にその文字体系のグリフがある場合だけに
  限定した（`He`/`Mem`/`Aleph` 等は帝国アラム文字・
  パルミラ文字・ナバテア文字・ハトラ文字名、`An` は
  古代ペルミ文字・マンダ文字名とも共有するため同行の
  グリフ範囲で振り分け、帝国アラム文字行での `He`
  案内と古代ペルミ文字行での `An` 案内は不変である
  ことをテストで固定した。1文字名 A/E/O/I/U は入れて
  いない）。
- TH071: `old-south-arabian-he`〜
  `old-south-arabian-numeric-indicator`（字母29件＋
  数字・指示記号3件）と `avestan-a`〜`avestan-he`
  （字母54件）の別名解決を追加（計86件）。裸の文字名は
  他文字体系名や英単語とも衝突するため意図的に入れて
  いない。post名 `He`/`Lamed`/`Het`/`Mem`（Noto Sans
  Old South Arabian）と `u10B00`/`u10B10`（Noto Sans
  Avestan）がそのまま解決することは実測済み。

## テスト

- 新規 `test_compiler161_realuse_a.py`: **95/95 PASS**
  （実フォント3件、Base64独立照合、実使用3用途と
  バイト不変、post名の解決、診断80件）。
- 回帰確認: `test_compiler160_realuse_a.py` 96/96 PASS
  （セレクタの文字体系限定・Sobel案内の影響範囲）、
  `test_compiler158_realuse_a.py` 77/77 PASS
  （He/Aleph 等を共有するハトラ文字・マンダ文字案内）。

## 残り・申し送り

- 実バグ（意味論）は踏んでいない。仕様判断・受理範囲
  変更が要る申し送りは新たに発生していない。
  `encode`/`decode`/`octet`/`.byte`/`.codes` の具体策は
  ハフマン・CRC文脈のままで、Base64文脈ではやや
  的外れだが、文脈を区別できないため今回は触って
  いない。
- 未検証: 生成フォントの実ラスタライザ描画、Base64
  符号化の prep バイトコードを実インタプリタで実行
  した結果（独立Python照合と生成バイト不変まで）。
  未ヒンティング書体への keep-append で cvt が新規
  作成される形は Noto Sans Old South Arabian で
  実測したが、他の未ヒンティング書体・他ラスタライザ
  での描画は未検証。TH071 の古代南アラビア文字 post名は
  Noto Sans Old South Arabian、アヴェスター文字 post名は
  Noto Sans Avestan で実測した形で、他フォントでは
  post名が異なることがある。`He`/`An`/`Fe` 単独（同行に
  どの文字体系のグリフも無い）は一般案内に戻る。
  1文字名セレクタ（A/E/O/I/U）は入れていない。
- 編集は `diag_catalog.py`（自分の追加箇所のみ、
  追記中心。既存行の変更は TH059 入口正規表現の
  選択肢追加と TH071 別名表の末尾のみ）、新規テスト、
  本報告のみ。examples/・docs/・CLIヒント表など他系統
  ファイルには触っていない。統合回帰全体・ZIP・pushは
  統合担当に委ねる。
