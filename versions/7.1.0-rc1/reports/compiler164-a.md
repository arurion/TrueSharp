# compiler164 系統A 実使用検証（保守モード）

beta2保守モード。能動的FAIL掘り（K08感度・敵対的
オブジェクト上書き）は行っていない。必須3用途を
compiler130〜163とは別の実例で実行した（篩・
Brainfuck・ライフゲーム・Rule110・LEB128等は既出の
ため未使用のUTF-8符号化を採用）。意味論バグは
踏まず、修正は全て `diag_catalog.py` の診断表示・
具体策のみ（意味論・受理範囲・診断コード・終了
コード不変）。版番号は7.1.0-beta2のまま上げて
いない。GA・凍結・完了宣言ではない。

## 実使用3用途

1. チューリング完全で遊ぶ: UTF-8符号化（コード
   ポイント [65, 233, 8364, 12354, 128512]
   （A・é・€・あ・😀）を tape<int, 5>、符号化
   13バイトを tape<int, 13> へ、範囲分岐と
   while ループ・再帰なし）で復号まで戻し、復号
   5値・重み付きチェックサム14976をPython自身の
   UTF-8コーデックで照合。輪郭は Liberation Mono
   Regular（LiberationMono-Regular.ttf、UPEM
   2048）の #（2輪郭）を借用し、チェックサムで
   変位。生成グリフは .notdef/#/space、#の命令
   114バイト、prep 1842バイト、生成14088バイト。
   この書体ファイル自体はcompiler141で
   ヒンティング用途（括弧）、compiler163で
   LEB128用途（@）に使用済みだが、このマシンで
   Standalone輪郭借用に使えるUPEM 2048書体は
   compiler130〜163で全て使用済みのため、未使用の
   グリフ・役割で再利用した（正直に残す）。
2. ヒンティングを楽にする: Noto Sans Bassa Vah
   Regular（UPEM 1000、45グリフ。cvt・fpgm・
   prep・命令が当初一切無い未ヒンティング書体）の
   𖫐 𖫑 𖫗 𖫚（enni/ka/dhii/hwah、輪郭1/1/2/2、
   命令は当初すべて0バイト）。𖫐 に ppem帯
   （9..13 / 14..24）、𖫑 にステムトークン
   70.funits（VerticalPair.Leftmost.Width）。
   Modify keep-appendで4文字の命令が
   169/76/61/61 バイトになり、cvt が [70] のみで
   新規作成され、fpgm・prep は無いまま、グリフ数
   45不変、生成8192バイトであることを実測した。
   この書体ファイルはcompiler130〜163のテスト・
   報告で未使用であることを照合した。
3. 既存フォント改造: Noto Sans Buhid Regular
   （UPEM 1000、44グリフ。cvt・fpgm・prep ありの
   既ヒンティング書体）の ᝀ（uni1740、letter a、
   1輪郭、命令43→98バイト）と ᝁ（uni1741、
   letter i、2輪郭、59→120バイト）を
   keep-append。グリフ数44不変、cvt 不変、生成
   11524バイトであることを実測した。この書体
   ファイルもcompiler130〜163で未使用であることを
   照合した。

実フォント3件はいずれも `fc-list` で実在確認した
（Liberation Mono、Noto Sans Bassa Vah、Noto Sans
Buhid）。Bassa Vah文字・Buhid文字（UPEM 1000）は
Standalone の輪郭借用には使えず（UPEM 2048固定）、
セレクタ・グリフ名の診断プローブにのみ使った。

正常入力の生成バイトは編集前ベースラインと
SHA-256一致:

- UTF-8符号化: `570ccc4aa22bebe9b92985a45ae0fab4faf4487dd79f48e24fc2d14cff49ab5d`
- Bassa Vah文字: `61b41607851912437e9a79f164b0466d04676f7b5d4ff01b6e02a28361f52534`
- Modify: `4bf0f435eb2bee571980bf29ed8320e7f16a46982617346256e954825ef75e45`

## 踏んだ摩擦と修正（diag_catalog.py のみ）

- TH001: `utf8 u;` / `utf_8 u;` / `code_point c;` /
  `scalar s;` / `surrogate s;` / `utf16 u;` /
  `utf32 u;` / `rune r;` / `char32 c;` /
  `lead_byte b;` / `trail_byte b;` 宣言が素だった
  （`codepoint`/`unicode`/`encoding` はBase64文脈で
  説明済み）。UTF-8・文字列・バイト列型自体が無く、
  コードポイント・符号化バイト・復号値は tape の
  要素の int、符号化後の長さは int 変数である旨を
  案内。
- TH051: `var x: utf8` 等（utf8/utf_8/utf16/utf32/
  code_point/surrogate/rune/char32/lead_byte/
  trail_byte）が素だった（`scalar` は素の int 量
  として説明済み）。上記と同様に案内し、誤誘導の
  「もしかして」は出ないことをテストで固定した。
- TH057: `encode_utf8(1)` / `decode_utf8(1)` /
  `utf8_encode(1)` / `utf8_decode(1)` /
  `to_utf8(1)` / `from_utf8(1)` /
  `encode_codepoint(1)` / `decode_codepoint(1)` /
  `codepoint_of(1)` / `char_from(1)` /
  `utf8_length(1)` / `lead_byte(1)` が素だった
  （`encode`/`decode` はハフマン文脈、`ord`/`chr`
  は int 文字コードで説明済み）。cp の範囲分岐で
  先行バイトと継続バイト 128 | (cp & 63) を書き、
  復号は先行バイトの範囲で継続バイトを積む旨を
  案内。
- TH059: `data.utf8` / `data.codepoints` /
  `data.codepoint` / `data.unicode` / `data.scalar` /
  `data.surrogate` / `data.encoding` /
  `data.utf8_bytes` / `data.byte_length` /
  `data.lead` / `data.trailing` が素だった
  （`.bytes`/`.encoded` はBase64文脈で説明済み）。
  コードポイント・符号化バイト・復号値は要素
  そのもの、符号化後の長さは int 変数である旨を
  案内（入口の正規表現の選択肢へも新フィールド名を
  追加。tape 宣言がある場合だけに限定）。
- TH004: `BassaVah`/`Enni`/`Ka`/`Se`/`Fa`/`Mbe`/
  `Yie`/`Gah`/`Dhii`/`Kpah`/`Jo`/`Hwah`/`Wa`/`Zo`/
  `Gbu`/`Do`/`Ce`/`Uwu`/`To`/`Ba`/`Vu`/`Yein`/`Pa`/
  `Wadda`/`A`/`O`/`Oo`/`U`/`Ee`/`E`/`I`/
  `HighTone`/`LowTone`/`MidTone`/`LowMidTone`/
  `HighLowTone`/`FullStop` と `Buhid`/`A`/`I`/`U`/
  `Ka`/`Ga`/`Nga`/`Ta`/`Da`/`Na`/`Pa`/`Ba`/`Ma`/
  `Ya`/`Ra`/`La`/`Wa`/`Sa`/`Ha`/`VowelSign` が
  一般案内へ落ちていた。Bassa Vah文字・Buhid文字は
  文字名では選べず字形は輪郭の集まりである旨を
  案内。一般名は同行にその文字体系のグリフがある
  場合だけに限定した（`Ka`/`Wa`/`Ba`/`Pa`/`A` は
  両文字体系、`Se`/`Fa`/`Do`/`Ce`/`To`/`Vu`/`O`/
  `U`/`E`/`I` と `Ga`/`Ta`/`Da`/`Na`/`Ma`/`Ya`/
  `Ra`/`La`/`Sa`/`Ha` は他文字体系名や英単語とも
  衝突するため同行のグリフ範囲で振り分け、
  Elbasan文字行での `A` 案内とチェロキー文字行での
  `Ka` 案内は不変であることをテストで固定した）。
- TH071: `bassa-vah-enni`〜`bassa-vah-i`（字母
  30件）＋結合声調5件＋`bassa-vah-full-stop` と
  `buhid-a`〜`buhid-ha`（字母18件）＋
  `buhid-vowel-sign-i`/`buhid-vowel-sign-u` の
  別名解決を追加（計56件）。裸の文字名は他文字
  体系名や英単語とも衝突するため意図的に入れて
  いない。post名 `u16AD0`/`u16AD1`/`u16AD7`/
  `u16ADA`（Noto Sans Bassa Vah）と
  `uni1740`/`uni1741`（Noto Sans Buhid）がそのまま
  解決することは実測済み。

## テスト

- 新規 `test_compiler164_realuse_a.py`: **102/102
  PASS**（exit 0。実フォント3件、UTF-8独立照合、
  実使用3用途とバイト不変、post名の解決、診断
  87件）。
- 回帰確認: `test_compiler163_realuse_a.py`
  97/97 PASS（Elymaic文字／Elbasan文字・LEB128
  案内の影響範囲）、`test_compiler162_realuse_a.py`
  103/103 PASS（古代北アラビア文字／Shavian文字・
  RLE案内と共有名の振り分け）。
- 既存テストのピン更新は不要だった（上記2件は
  無変更で全PASS）。

## 残り・申し送り

- 実バグ（意味論）は踏んでいない。仕様判断・受理
  範囲変更が要る申し送りは新たに発生していない。
  `codepoint`/`unicode`/`encoding`/`.bytes`/
  `.encoded`/`encode`/`decode` の具体策はBase64・
  ハフマン文脈のままで、UTF-8文脈ではやや的外れ
  だが、文脈を区別できないため今回は触っていない。
- 未検証: 生成フォントの実ラスタライザ描画、UTF-8の
  prep バイトコードを実インタプリタで実行した結果
  （Pythonコーデック照合と生成バイト不変まで）。
  未ヒンティング書体への keep-append で cvt が新規
  作成される形は Noto Sans Bassa Vah で実測したが、
  他の未ヒンティング書体・他ラスタライザでの描画は
  未検証。TH071 の Bassa Vah文字・Buhid文字 post名は
  それぞれ Noto Sans Bassa Vah / Noto Sans Buhid で
  実測した形で、他フォントでは post名が異なることが
  ある。`Ka`/`A` 単独（同行にどの文字体系のグリフも
  無い）は一般案内に戻る。
- Standalone輪郭借用に使えるUPEM 2048書体はこの
  マシンでは compiler130〜163 で全て使用済みの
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
