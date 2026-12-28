# compiler163 系統A 実使用検証（保守モード）

beta2保守モード。能動的FAIL掘り（K08感度・敵対的
オブジェクト上書き）は行っていない。必須3用途を
compiler130〜162とは別の実例で実行した（RLE・Base64等は
既出のため未使用のLEB128可変長符号化を採用）。意味論
バグは踏まず、修正は全て `diag_catalog.py` の診断表示・
具体策のみ（意味論・受理範囲・診断コード・終了コード
不変）。版番号は上げていない。GA宣言なし。

## 実使用3用途

1. チューリング完全で遊ぶ: 符号なしLEB128可変長符号化
   （値 [0, 63, 127, 128, 300, 16384, 1000000] を
   tape<int, 7>、符号化13バイトを tape<int, 13> へ、
   while ループ・再帰なし）で復号まで戻し、復号7値・
   重み付きチェックサム8745を独立Pythonシミュレーション
   で照合。輪郭は Liberation Mono Regular
   （LiberationMono-Regular.ttf、UPEM 2048）の @
   （2輪郭）を借用し、チェックサムで変位。生成グリフは
   .notdef/@/space、@の命令114バイト、prep 959バイト、
   生成13312バイト。この書体ファイル自体はcompiler141で
   ヒンティング用途（括弧）に使用済みだが、このマシンで
   Standalone輪郭借用に使えるUPEM 2048書体は
   compiler130〜162で全て使用済みのため、未使用の
   グリフ・役割で再利用した（正直に残す）。
2. ヒンティングを楽にする: Noto Sans Elymaic Regular
   （UPEM 1000、46グリフ。cvt・fpgm・prep・命令が
   当初一切無い未ヒンティング書体）の 𐿠 𐿡 𐿢 𐿣
   （aleph/beth/gimel/daleth、輪郭2/1/1/1、命令は当初
   すべて0バイト）。𐿠 に ppem帯（9..13 / 14..24）、
   𐿡 にステムトークン 70.funits
   （VerticalPair.Leftmost.Width）。Modify keep-append
   で4文字の命令が 175/72/55/55 バイトになり、cvt が
   [70] のみで新規作成され、fpgm・prep は無いまま、
   グリフ数46不変、生成9400バイトであることを
   実測した。この書体ファイルはこれまで未使用。
3. 既存フォント改造: Noto Sans Elbasan Regular
   （UPEM 1000、79グリフ。cvt・fpgm・prep ありの
   既ヒンティング書体）の 𐔀（u10500、letter a、
   1輪郭、命令61→116バイト）と 𐔁（u10501、letter
   be、2輪郭、57→118バイト）を keep-append。
   グリフ数79不変、cvt 不変、生成19160バイトである
   ことを実測した。この書体ファイルもこれまで未使用。

実フォント3件はいずれも `fc-list` で実在確認した
（Liberation Mono、Noto Sans Elymaic、Noto Sans
Elbasan）。Elymaic文字・Elbasan文字（UPEM 1000）は
Standalone の輪郭借用には使えず（UPEM 2048固定）、
セレクタ・グリフ名の診断プローブにのみ使った。

正常入力の生成バイトは編集前ベースラインとSHA-256一致:

- LEB128符号化: `ea2000f94f7dbb9a151096d77e9dda2970abbe38fb36cacf78ca7cf9e62eb677`
- Elymaic文字: `26806e2454556edfa6b21a737503b854aa2410029acd35b1a7d7837c48bb26ae`
- Modify: `e7aa2ee0acc525ee0b7a5c44af190e76e1988389fa1ffb53f41c06177cb06ebd`

## 踏んだ摩擦と修正（diag_catalog.py のみ）

- TH001: `varint v;` / `leb128 v;` / `uleb128 v;` /
  `sleb128 v;` / `zigzag z;` / `continuation c;` /
  `payload p;` / `chunk c;` / `encoded e;` 宣言が
  素だった（`byte`/`bytes` はBase64文脈、`octet` は
  CRC文脈で説明済み）。可変長符号化・バイト列型自体が
  無く、元の値・符号化バイト・復号値は tape の要素の
  int、符号化後の長さは int 変数である旨を案内。
- TH051: `var x: varint` 等（varint/leb128/uleb128/
  sleb128/zigzag/continuation/payload/chunk/encoded）が
  素だった（varint は `int` への「もしかして」付き）。
  上記と同様に案内し、誤誘導の「もしかして」は出ない
  ことをテストで固定した。
- TH057: `encode_varint(1)` / `decode_varint(1)` /
  `varint_encode(1)` / `varint_decode(1)` /
  `leb128_encode(1)` / `encode_leb128(1)` /
  `decode_leb128(1)` / `write_varint(1)` /
  `read_varint(1)` / `zigzag_encode(1)` /
  `zigzag_decode(1)` / `encode_uleb128(1)` が素だった
  （`encode`/`decode` はハフマン文脈で説明済み）。
  v & 127 を書いて v >> 7 し、残れば継続ビット
  | 128 を立て、復号は (byte & 127) * mult を積む旨を
  案内。
- TH059: `data.varint` / `data.leb128` /
  `data.encoded_bytes` / `data.byte_count` /
  `data.continuation` / `data.payload` /
  `data.zigzag` / `data.octets` / `data.chunks` が
  素だった（`.bytes`/`.encoded` はBase64文脈で説明
  済み）。元の値・符号化バイト・復号値は要素そのもの、
  符号化後の長さは int 変数である旨を案内（入口の
  正規表現の選択肢へも新フィールド名を追加。tape
  宣言がある場合だけに限定）。
- TH004: `Elymaic`/`Aleph`/`Beth`/`Gimel`/`Daleth`/
  `He`/`Waw`/`Zayin`/`Heth`/`Teth`/`Yodh`/`Kaph`/
  `Lamedh`/`Mem`/`Nun`/`Samekh`/`Ayin`/`Pe`/`Sadhe`/
  `Qoph`/`Resh`/`Shin`/`Taw`/`Ligature` と
  `Elbasan`/`Be`/`Ce`/`Che`/`De`/`Nde`/`Dhe`/`Ei`/
  `Fe`/`Ge`/`Gje`/`He`/`Je`/`Ke`/`Le`/`Lle`/`Me`/
  `Ne`/`Na`/`Nje`/`Pe`/`Qe`/`Re`/`Rre`/`Se`/`She`/
  `Te`/`The`/`Ve`/`Xe`/`Ze`/`Zhe`/`Ghe`/`Ghamma`/
  `Khe`/`A`/`E`/`I`/`O`/`U`/`Y` が一般案内へ落ちて
  いた。Elymaic文字・Elbasan文字は文字名では選べず
  字形は輪郭の集まりである旨を案内。一般名は同行に
  その文字体系のグリフがある場合だけに限定した
  （`He`/`Pe` は両文字体系、`Waw`/`Nun`/`Ayin`/`Shin`
  等は同名他文字体系、`Be`/`De`/`Fe`/`Ge`/`Je`/`Ke`/
  `Le`/`Me`/`Ne`/`Re`/`Se`/`Te`/`The`/`Ve`/`Xe`/`Ze`
  と単独文字 `A`/`E`/`I`/`O`/`U`/`Y` は他文字体系名や
  英単語とも衝突するため同行のグリフ範囲で振り分け、
  アヴェスター文字行での `He` 案内と古代南アラビア
  文字行での `Waw` 案内は不変であることをテストで
  固定した）。
- TH071: `elymaic-aleph`〜`elymaic-taw`（字母22件）＋
  `elymaic-ligature-zayin-yodh` と `elbasan-a`〜
  `elbasan-khe`（字母40件）の別名解決を追加
  （計63件）。裸の文字名は他文字体系名や英単語とも
  衝突するため意図的に入れていない。post名
  `u10FE0`〜`u10FE3`（Noto Sans Elymaic）と
  `u10500`/`u10501`（Noto Sans Elbasan）がそのまま
  解決することは実測済み。

## テスト

- 新規 `test_compiler163_realuse_a.py`: **97/97 PASS**
  （実フォント3件、LEB128独立照合、実使用3用途と
  バイト不変、post名の解決、診断82件）。初回実行は
  96/97 で、FAIL行を捕捉しない形（tail のみ）で
  実行したため失敗箇所は特定できていない。再実行は
  97/97 PASS（exit 0）。統合時に再確認されたい。
- 回帰確認: `test_compiler162_realuse_a.py` 103/103 PASS
  （古代北アラビア文字／Shavian文字・RLE案内の影響範囲）、
  `test_compiler161_realuse_a.py` 95/95 PASS
  （アヴェスター文字／古代南アラビア文字・Base64案内と
  `He`/`Waw` 等の共有名の振り分け）。

## 残り・申し送り

- 実バグ（意味論）は踏んでいない。仕様判断・受理範囲
  変更が要る申し送りは新たに発生していない。
  `byte`/`bytes`/`octet`/`.encoded`/`encode`/`decode`
  の具体策はBase64・CRC・ハフマン文脈のままで、
  LEB128文脈ではやや的外れだが、文脈を区別できない
  ため今回は触っていない。
- 未検証: 生成フォントの実ラスタライザ描画、LEB128の
  prep バイトコードを実インタプリタで実行した結果
  （独立Python照合と生成バイト不変まで）。未ヒンティング
  書体への keep-append で cvt が新規作成される形は
  Noto Sans Elymaic で実測したが、他の未ヒンティング
  書体・他ラスタライザでの描画は未検証。TH071 の
  Elymaic文字・Elbasan文字 post名はそれぞれ Noto Sans
  Elymaic / Noto Sans Elbasan で実測した形で、他
  フォントでは post名が異なることがある。`He`/`Pe`/
  `A` 単独（同行にどの文字体系のグリフも無い）は
  一般案内に戻る。
- Standalone輪郭借用に使えるUPEM 2048書体はこの
  マシンでは compiler130〜162 で全て使用済みのため、
  今回は Liberation Mono Regular の未使用グリフ・役割
  で再利用した。次弾以降も同様の再利用になるか、
  新しい実フォントの入手が要るかは判断待ち。
- 編集は `diag_catalog.py`（自分の追加箇所のみ、
  追記中心。既存行の変更は TH059 入口正規表現の
  選択肢追加と TH071 別名表の末尾のみ）、新規テスト、
  本報告のみ。examples/・docs/・CLIヒント表など他系統
  ファイルには触っていない。統合回帰全体・ZIP・pushは
  統合担当に委ねる。
