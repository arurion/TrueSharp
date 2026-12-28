# compiler162 系統A 実使用検証（保守モード）

beta2保守モード。能動的FAIL掘り（K08感度・敵対的
オブジェクト上書き）は行っていない。必須3用途を
compiler130〜161とは別の実例で実行した（Base64符号化等は
既出のため未使用のランレングス符号化を採用）。意味論
バグは踏まず、修正は全て `diag_catalog.py` の診断表示・
具体策のみ（意味論・受理範囲・診断コード・終了コード
不変）。版番号は上げていない。GA宣言なし。

## 実使用3用途

1. チューリング完全で遊ぶ: ランレングス符号化
   （"aaabbbbcdd" の10コードを tape<int, 10>、連続回数と
   記号を counts/symbols の tape<int, 4> へ、while ループ・
   再帰なし、ランは (3,97) (4,98) (1,99) (2,100)）で
   復号まで戻し、復号10コード・重み付きチェックサム
   5430を独立Pythonシミュレーションで照合。輪郭は
   IPAGothic（fonts-japanese-gothic.ttf、UPEM 2048）の
   #（2輪郭）を借用し、チェックサムで変位。生成グリフは
   .notdef/#/space、#の命令114バイト、prep 738バイト、
   生成4892バイト。この書体ファイルはこれまで未使用。
2. ヒンティングを楽にする: Noto Sans Old North Arabian
   Regular（UPEM 1000、37グリフ。cvt・fpgm・prep・命令が
   当初一切無い未ヒンティング書体）の 𐪀 𐪁 𐪂 𐪃
   （heh/lam/hah/meem、輪郭1/1/1/1、命令は当初すべて
   0バイト）。𐪀 に ppem帯（9..13 / 14..24）、𐪁 に
   ステムトークン 70.funits
   （VerticalPair.Leftmost.Width）。Modify keep-append
   で4文字の命令が 169/84/55/55 バイトになり、cvt が
   [70] のみで新規作成され、fpgm・prep は無いまま、
   グリフ数37不変、生成7612バイトであることを
   実測した。この書体ファイルはこれまで未使用。
3. 既存フォント改造: Noto Sans Shavian Regular
   （UPEM 1000、53グリフ。cvt・fpgm・prep ありの
   既ヒンティング書体）の 𐑐（u10450、letter peep、
   1輪郭、命令64→119バイト）と 𐑙（u10459、letter
   hung、2輪郭、29→90バイト）を keep-append。
   グリフ数53不変、cvt 不変、生成13488バイトである
   ことを実測した。この書体ファイルもこれまで未使用。

実フォント3件はいずれも `fc-list` で実在確認した
（IPAGothic、Noto Sans Old North Arabian、Noto Sans
Shavian）。古代北アラビア文字・Shavian文字（UPEM 1000）は
Standalone の輪郭借用には使えず（UPEM 2048固定）、
セレクタ・グリフ名の診断プローブにのみ使った。

正常入力の生成バイトは編集前ベースラインとSHA-256一致:

- ランレングス符号化: `49886772db8164fee87ba12eeffa9dd12555aee3601afeba32b4bcef76fdf06c`
- 古代北アラビア文字: `cc00e07952513792b3fcf80be0172d34ee101aca2fb51ef19fa46cbc661aaf25`
- Modify: `19ddb2c7dcd356a2f905e9045e5b501875902b353cf9692cab65b74a37c6eae3`

## 踏んだ摩擦と修正（diag_catalog.py のみ）

- TH001: `rle r;` / `runs r;` / `runlength r;` /
  `compress c;` / `compression c;` / `packed p;` /
  `pair p;` / `pairs p;` / `symbol s;` / `symbols s;` /
  `count c;` / `counts c;` / `repeats r;` /
  `sequence s;` 宣言が素だった（`run` はマージソート
  文脈、`repeat` はループ文脈で説明済み）。圧縮・ラン・
  組・列型自体が無く、入力記号・連続回数・出力記号は
  tape の要素の int、ランの個数は int 変数である旨を
  案内。`var x: pair = 0;` はカーニング予約語のため
  TH051ではなくTH001で素だったので、予約語である旨と
  counts/symbols の tape で持つ旨を案内。
- TH051: `var x: rle` 等（rle/runs/runlength/compress/
  compression/packed/pairs/symbol/symbols/count/counts/
  repeats/sequence/repeat）が素だった（`run` は
  マージソート文脈で説明済みで不変であることをテストで
  固定）。上記と同様に案内。
- TH057: `rle_encode(1)` / `encode_rle(1)` /
  `run_length_encode(1)` / `compress_rle(1)` /
  `rle_decode(1)` / `decode_rle(1)` /
  `run_length_decode(1)` / `decompress_rle(1)` /
  `pack_runs(1)` / `unpack_runs(1)` が素だった
  （`encode`/`decode` はハフマン文脈で説明済み）。
  同じ記号が続く間 cnt を増やして組を記録し、復号は
  counts[r] 回 symbols[r] を書き戻す旨を案内。
- TH059: `data.runs` / `data.symbols` / `data.packed` /
  `data.compressed` / `data.runlength` /
  `data.repeats` / `data.pairs` / `data.run_count` /
  `data.encoded_length` が素だった（`.counts` は基数
  文脈、`.count` は tape の長さ、`.encoded`/`.decoded`
  はBase64文脈で説明済み）。連続回数と記号は別の
  tape、ランの個数・符号化後の長さは int 変数である
  旨を案内（入口の正規表現の選択肢へも新フィールド名を
  追加。tape 宣言がある場合だけに限定）。
- TH004: `OldNorthArabian`/`NorthArabian`/`Heh`/`Lam`/
  `Hah`/`Meem`/`Qaf`/`Waw`/`Es2`/`Reh`/`Beh`/`Teh`/
  `Es1`/`Kaf`/`Noon`/`Khah`/`Sad`/`Es3`/`Feh`/`Alef`/
  `Ain`/`Dad`/`Geem`/`Dal`/`Ghain`/`Tah`/`Zain`/
  `Thal`/`Yeh`/`Theh`/`Zah`/`NumberOne`/`NumberTen`/
  `NumberTwenty` と `Shavian`/`Peep`/`Tot`/`Kick`/
  `Fee`/`Thigh`/`So`/`Sure`/`Church`/`Yea`/`Hung`/
  `Bib`/`Dead`/`Gag`/`Vow`/`They`/`Zoo`/`Measure`/
  `Judge`/`Woe`/`HaHa`/`Loll`/`Mime`/`If`/`Egg`/
  `Ash`/`Ado`/`On`/`Wool`/`Out`/`Ah`/`Roar`/`Nun`/
  `Eat`/`Age`/`Ice`/`Up`/`Oak`/`Ooze`/`Oil`/`Awe`/
  `Are`/`Or`/`Air`/`Err`/`Array`/`Ear`/`Ian`/`Yew` が
  一般案内へ落ちていた。古代北アラビア文字・Shavian
  文字は文字名では選べず字形は輪郭の集まりである旨を
  案内。一般名は同行にその文字体系のグリフがある場合
  だけに限定した（`Waw`/`Alef`/`Ain`/`NumberOne` は
  古代南アラビア文字名、`Nun` は同名他文字体系、
  `So`/`If`/`On`/`Up`/`Or`/`Are`/`Ear` 等は英単語とも
  衝突するため同行のグリフ範囲で振り分け、古代南
  アラビア文字行での `Waw` 案内は不変であることを
  テストで固定した）。
- TH071: `old-north-arabian-heh`〜
  `old-north-arabian-number-twenty`（字母29件＋数字
  3件）と `shavian-peep`〜`shavian-yew`（字母48件）の
  別名解決を追加（計80件）。裸の文字名は他文字体系名や
  英単語とも衝突するため意図的に入れていない。post名
  `u10A80`〜`u10A83`（Noto Sans Old North Arabian）と
  `u10450`/`u10459`（Noto Sans Shavian）がそのまま
  解決することは実測済み。

## テスト

- 新規 `test_compiler162_realuse_a.py`: **103/103 PASS**
  （実フォント3件、RLE独立照合、実使用3用途と
  バイト不変、post名の解決、診断88件）。
- 回帰確認: `test_compiler161_realuse_a.py` 95/95 PASS
  （セレクタの文字体系限定・Base64案内の影響範囲）、
  `test_compiler156_realuse_a.py` 76/76 PASS
  （run/.counts 等を共有するマージソート・基数案内）。

## 残り・申し送り

- 実バグ（意味論）は踏んでいない。仕様判断・受理範囲
  変更が要る申し送りは新たに発生していない。
  `run`/`.counts`/`encode`/`decode` の具体策は
  マージソート・基数・ハフマン文脈のままで、RLE文脈
  ではやや的外れだが、文脈を区別できないため今回は
  触っていない。
- 未検証: 生成フォントの実ラスタライザ描画、RLEの
  prep バイトコードを実インタプリタで実行した結果
  （独立Python照合と生成バイト不変まで）。未ヒンティング
  書体への keep-append で cvt が新規作成される形は
  Noto Sans Old North Arabian で実測したが、他の
  未ヒンティング書体・他ラスタライザでの描画は未検証。
  TH071 の古代北アラビア文字・Shavian文字 post名は
  それぞれ Noto Sans Old North Arabian / Noto Sans
  Shavian で実測した形で、他フォントでは post名が
  異なることがある。`Waw`/`Nun`/`Ear` 単独（同行に
  どの文字体系のグリフも無い）は一般案内に戻る。
- 編集は `diag_catalog.py`（自分の追加箇所のみ、
  追記中心。既存行の変更は TH059 入口正規表現の
  選択肢追加と TH071 別名表の末尾のみ）、新規テスト、
  本報告のみ。examples/・docs/・CLIヒント表など他系統
  ファイルには触っていない。統合回帰全体・ZIP・pushは
  統合担当に委ねる。
