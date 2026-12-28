# compiler165 系統A 実使用検証（保守モード）

beta2保守モード。能動的FAIL掘り（K08感度・敵対的
オブジェクト上書き）は行っていない。必須3用途を
compiler130〜164とは別の実例で実行した（篩・
Brainfuck・ライフゲーム・Rule110・LEB128・UTF-8等は
既出のため未使用のHamming(7,4)誤り訂正を採用）。
意味論バグは踏まず、修正は全て `diag_catalog.py` の
診断表示・具体策のみ（意味論・受理範囲・診断コード・
終了コード不変）。版番号は7.1.0-beta2のまま上げて
いない。GA・凍結・完了宣言ではない。

## 実使用3用途

1. チューリング完全で遊ぶ: Hamming(7,4)誤り訂正
   （データビット [1, 0, 1, 1] を tape<int, 4>、
   符号語 [0, 1, 1, 0, 0, 1, 1] を tape<int, 7> へ
   パリティを対象ビットの和 % 2 で書き、5番目
   （添字4）を反転してからシンドローム
   s1 + s2 * 2 + s3 * 4 = 5 で誤り位置を特定・
   再反転し、復号値11・重み付きチェックサム18・
   符号語整数51を独立Python実装で照合。while
   ループ・再帰なし）。輪郭は Liberation Mono
   Regular（LiberationMono-Regular.ttf、UPEM
   2048）の ?（2輪郭）を借用し、チェックサムで
   変位。生成グリフは .notdef/?/space、?の命令
   114バイト、prep 2108バイト、生成6264バイト。
   この書体ファイル自体はcompiler141で
   ヒンティング用途（括弧）、compiler163で
   LEB128用途（@）、compiler164でUTF-8用途（#）に
   使用済みだが、このマシンで Standalone輪郭借用に
   使えるUPEM 2048書体はcompiler130〜164で全て
   使用済みのため、未使用のグリフ・役割で再利用
   した（正直に残す）。
2. ヒンティングを楽にする: Noto Sans Hanunoo
   Regular（UPEM 1000、48グリフ。cvt・fpgm・
   prep・命令が当初一切無い未ヒンティング書体）の
   ᜠ ᜡ ᜢ ᜣ（a/i/u/ka、輪郭1/2/1/2、命令は当初
   すべて0バイト）。ᜠ に ppem帯（9..13 / 14..24）、
   ᜡ にステムトークン 70.funits
   （VerticalPair.Leftmost.Width）。Modify
   keep-appendで4文字の命令が 169/78/55/61 バイトに
   なり、cvt が [70] のみで新規作成され、fpgm・
   prep は無いまま、グリフ数48不変、生成8232
   バイトであることを実測した。この書体ファイルは
   compiler130〜164のテスト・報告で未使用である
   ことを照合した。
3. 既存フォント改造: Noto Sans Osmanya Regular
   （UPEM 1000、45グリフ。cvt・fpgm・prep ありの
   既ヒンティング書体）の 𐒀（u10480、letter alef、
   2輪郭、命令42→103バイト）と 𐒃（u10483、
   letter ja、1輪郭、74→129バイト）を
   keep-append。グリフ数45不変、cvt 不変、生成
   17084バイトであることを実測した。この書体
   ファイルもcompiler130〜164で未使用であることを
   照合した。

実フォント3件はいずれも `fc-list` で実在確認した
（Liberation Mono、Noto Sans Hanunoo、Noto Sans
Osmanya）。Hanunoo文字・Osmanya文字（UPEM 1000）は
Standalone の輪郭借用には使えず（UPEM 2048固定）、
セレクタ・グリフ名の診断プローブにのみ使った。

正常入力の生成バイトは編集前ベースラインと
SHA-256一致:

- Hamming(7,4): `4c1ab588bb819bb279090d4f5d8accf4debd274c39a36e33273b330c0da5221b`
- Hanunoo文字: `157581ba366f16caf2810e4843f4ad9d9fb9e2632dceed200baeff8172a19945`
- Modify: `5b37956e820f1f3161377d32897720574e251b5edcfe042ac92f56cc7ea6f79e`

## 踏んだ摩擦と修正（diag_catalog.py のみ）

- TH001: `hamming c;` / `codeword c;` /
  `parity p;` / `syndrome s;` / `ecc e;` /
  `bit b;` / `bits b;` / `data_bits d;` /
  `parity_bit p;` / `hamming74 c;` / `sec c;` /
  `secded c;` 宣言が素だった（`checksum` はCRC
  文脈で説明済み）。誤り訂正符号・ビット列型自体が
  無く、データビット・符号語・訂正後は tape の
  要素の int、パリティ・シンドロームは int 変数で
  ある旨を案内。
- TH051: `var x: hamming` 等（hamming/codeword/
  parity/syndrome/ecc/data_bits/parity_bit）が素で、
  `bit`/`bits` は int/funits へ誤誘導の
  「もしかして」が出ていた。上記と同様に案内し、
  誤誘導が出ないことをテストで固定した。
- TH057: `hamming_encode(1)` / `hamming_decode(1)` /
  `encode_hamming(1)` / `parity_bit(1)` /
  `syndrome_of(1)` / `correct_error(1)` /
  `error_correct(1)` / `ecc_encode(1)` /
  `popcount(1)` / `parity_of(1)` /
  `check_parity(1)` / `flip_bit(1)` が素だった。
  パリティは対象ビットの和 % 2、シンドローム
  s1 + s2 * 2 + s3 * 4 が誤り位置を指し、その要素を
  1 - 値で反転する旨を案内。
- TH059: `data.parity` / `data.syndrome` /
  `data.codeword` / `data.data_bits` /
  `data.parity_bits` / `data.hamming` / `data.ecc` /
  `data.corrected` が素だった（`.checksum`/
  `.errors` はCRC・パーセプトロン文脈で説明済み）。
  データビット・符号語・訂正後は要素そのもの、
  シンドロームは int 変数である旨を案内（入口の
  正規表現の選択肢へも新フィールド名を追加。tape
  宣言がある場合だけに限定）。
- TH004: `Hanunoo`/`Pamudpod`/`Ka`/`Ga`/`Nga`/
  `Ta`/`Da`/`Na`/`Pa`/`Ba`/`Ma`/`Ya`/`Ra`/`La`/
  `Wa`/`Sa`/`Ha`/`A`/`I`/`U`/`VowelSign` と
  `Osmanya`/`Alef`/`Ba`/`Ta`/`Ja`/`Xa`/`Kha`/
  `Deel`/`Ra`/`Sa`/`Shiin`/`Dha`/`Cayn`/`Ga`/`Fa`/
  `Qaaf`/`Kaaf`/`Laan`/`Miin`/`Nuun`/`Waw`/`Ha`/
  `Ya`/`A`/`E`/`I`/`O`/`U`/`Aa`/`Ee`/`Oo` が
  一般案内へ落ちていた。Hanunoo文字・Osmanya文字は
  文字名では選べず字形は輪郭の集まりである旨を
  案内。一般名は同行にその文字体系のグリフがある
  場合だけに限定した（`Ka`/`Ba`/`A` 等は他文字
  体系名や英単語とも衝突するため同行のグリフ範囲で
  振り分け、Buhid文字行での `Ka` 案内、Bassa Vah
  文字行での `Ba` 案内、Elbasan文字行での `A`
  案内は不変であることをテストで固定した）。
- TH071: `hanunoo-a`〜`hanunoo-ha`（字母18件）＋
  `hanunoo-vowel-sign-i`/`hanunoo-vowel-sign-u`＋
  `hanunoo-sign-pamudpod` と `osmanya-alef`〜
  `osmanya-oo`（字母30件）＋
  `osmanya-digit-zero`〜`osmanya-digit-nine` の
  別名解決を追加（計61件）。裸の文字名は他文字
  体系名や英単語とも衝突するため意図的に入れて
  いない。post名 `uni1720`〜`uni1723`（Noto Sans
  Hanunoo）と `u10480`/`u10483`（Noto Sans
  Osmanya）がそのまま解決することは実測済み。

## テスト

- 新規 `test_compiler165_realuse_a.py`: **101/101
  PASS**（exit 0。実フォント3件、Hamming独立照合、
  実使用3用途とバイト不変、post名の解決、診断
  86件）。初回実行は並行系統が `truesharp.py` を
  編集中だった瞬間に当たって1件がSyntaxErrorで
  落ちたが、再実行で101/101 PASSを確認した
  （自分の変更起因ではない）。
- 回帰確認: `test_compiler164_realuse_a.py`
  102/102 PASS（Bassa Vah文字／Buhid文字・UTF-8
  案内の影響範囲）、`test_compiler163_realuse_a.py`
  97/97 PASS（Elymaic文字／Elbasan文字・LEB128
  案内の影響範囲）。
- 既存テストのピン更新は不要だった（上記2件は
  無変更で全PASS）。

## 残り・申し送り

- 実バグ（意味論）は踏んでいない。仕様判断・受理
  範囲変更が要る申し送りは新たに発生していない。
  `checksum`/`.checksum`/`.errors` の具体策は
  CRC・パーセプトロン文脈のままで、Hamming文脈では
  やや的外れだが、文脈を区別できないため今回は
  触っていない。
- 未検証: 生成フォントの実ラスタライザ描画、
  Hammingの prep バイトコードを実インタプリタで
  実行した結果（独立Python照合と生成バイト不変
  まで）。未ヒンティング書体への keep-append で
  cvt が新規作成される形は Noto Sans Hanunoo で
  実測したが、他の未ヒンティング書体・他
  ラスタライザでの描画は未検証。TH071 の
  Hanunoo文字・Osmanya文字 post名はそれぞれ
  Noto Sans Hanunoo / Noto Sans Osmanya で実測した
  形で、他フォントでは post名が異なることがある。
  `Ka`/`Ba`/`A` 単独（同行にどの文字体系のグリフも
  無い）は一般案内に戻る。
- Standalone輪郭借用に使えるUPEM 2048書体はこの
  マシンでは compiler130〜164 で全て使用済みの
  ため、今回は Liberation Mono Regular の未使用
  グリフ・役割で再利用した。次弾以降も同様の再利用に
  なるか、新しい実フォントの入手が要るかは判断待ち。
- 編集は `diag_catalog.py`（自分の追加箇所のみ、
  追記中心。既存行の変更は TH059 入口正規表現の
  選択肢追加と TH071 別名表の末尾のみ。作業中に
  他系統の追記も入ったが、自分の追加箇所は無事で
  あることを確認した）、新規テスト、本報告のみ。
  examples/・docs/・CLIヒント表など他系統ファイル
  には触っていない。統合回帰全体・ZIP・pushは
  統合担当に委ねる。
