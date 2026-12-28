# compiler159 系統A 実使用検証（保守モード）

beta2保守モード。能動的FAIL掘り（K08感度・敵対的
オブジェクト上書き）は行っていない。必須3用途を
compiler130〜158とは別の実例で実行した（Floyd-Warshall・
基数ソート等は既出のため未使用のエラトステネスの篩を
採用）。意味論バグは踏まず、修正は全て
`diag_catalog.py` の診断表示・具体策のみ（意味論・
受理範囲・診断コード・終了コード不変）。版番号は上げて
いない。GA宣言なし。

## 実使用3用途

1. チューリング完全で遊ぶ: エラトステネスの篩（100まで、
   合成数表を tape<int, 101> へ、p * p <= 100 の二重
   while ループ、再帰なし）で素数25個
   [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43,
   47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97]・和1060・
   最大97・印付け74個を得て、独立Pythonシミュレーション
   で素数列そのものまで照合。輪郭は DejaVu Serif Bold
   （UPEM 2048）の P（2輪郭）を借用し、素数の個数で
   変位。生成グリフは .notdef/P/space、Pの命令114
   バイト、prep 502バイト、生成4764バイト。この書体
   ファイルは G・Q の輪郭借用で使用済みで、Pの輪郭
   借用は初。
2. ヒンティングを楽にする: Noto Sans Samaritan Regular
   （UPEM 1000、68グリフ。cvt・fpgm・prep・命令が
   当初一切無い未ヒンティング書体）の ࠀ ࠁ ࠂ ࠃ
   （alaf/bit/gaman/dalat、輪郭1/2/1/2、命令は当初
   すべて0バイト）。ࠀ に ppem帯（9..13 / 14..24）、
   ࠁ にステムトークン 65.funits
   （VerticalPair.Leftmost.Width）。Modify keep-append
   で4文字の命令が 169/82/55/61 バイトになり、cvt が
   [65] のみで新規作成され、fpgm・prep は無いまま、
   グリフ数68不変、生成11508バイトであることを
   実測した。この書体ファイルはこれまで未使用。
3. 既存フォント改造: Noto Sans Old Turkic Regular
   （UPEM 1000、78グリフ。cvt・fpgm・prep ありの
   既ヒンティング書体）の 𐰀（u10C00、orkhon a、
   1輪郭、命令41→96バイト）と 𐰁（u10C01、yenisei a、
   1輪郭、41→96バイト）を keep-append。グリフ数78
   不変、cvt 不変、生成15192バイトであることを
   実測した。この書体ファイルもこれまで未使用。

実フォント3件はいずれも実在確認した（DejaVu Serif
Bold、Noto Sans Samaritan、Noto Sans Old Turkic）。
サマリア文字・古代テュルク文字（UPEM 1000）は
Standalone の輪郭借用には使えず（UPEM 2048固定）、
セレクタ・グリフ名の診断プローブにのみ使った。

正常入力の生成バイトは編集前ベースラインとSHA-256一致:

- 篩: `56e322fbf296c76949a22b5c15240df3204fc5d878bbfe0efe7e27b4eec0f2f3`
- サマリア文字: `f1569370a222a5339b85426886f7846eb641de38a03355a33f64461696e4729b`
- Modify: `ddf19b979097e6259438fa9236b38f47fd840aa52eb88aae86c5cc03776ba9e5`

## 踏んだ摩擦と修正（diag_catalog.py のみ）

- TH001: `sieve s;` / `primes p;` / `composite c;` /
  `multiple m;` / `divisor d;` / `factor f;` /
  `eratosthenes e;` / `bitset b;` / `boolean_array a;`
  宣言が素だった（`prime` は説明済み）。篩・素数表・
  ビット集合型自体が無く、合成数表は tape の要素の
  0/1、素数・倍数・約数は int 変数である旨を案内。
  `var x: sieve` 等（TH051）も同様に案内。
- TH057: `sieve(1)` / `primes(1)` / `eratosthenes(1)` /
  `next_prime(1)` / `prime_count(1)` /
  `is_composite(1)` / `mark_multiples(1)` が素だった
  （`is_prime` は説明済み）。p * p <= 100 の間、未印の
  p の倍数を m = p * p から m += p で印付けする旨を
  案内。
- TH059: `c.primes` / `c.is_prime` / `c.composite` /
  `c.marked` / `c.largest` / `c.sieve` / `c.multiples`
  が素だった（`.prime` / `.count` はRSA・長さの文脈で
  説明済み）。合成数表は tape の要素そのもの、個数・
  最大値は数えた int 変数である旨を案内（入口の
  正規表現の選択肢へも新フィールド名を追加）。
- TH004: `Samaritan`/`Alaf`/`Bit`/`Gaman`/`Dalat`/
  `Iy`/`Baa`/`Zen`/`It`/`Tit`/`Yut`/`Kaaf`/`Labat`/
  `Mim`/`Nun`/`Singaat`/`In`/`Fi`/`Tsaadiy`/`Quf`/
  `Rish`/`Shan`/`Taaf`/`Occlusion`/`Dagesh`/
  `EpentheticYut`/`Nequdaa` と `OldTurkic`/`Turkic`/
  `Orkhon`/`Yenisei`/`OrkhonA`/`YeniseiA`/`OrkhonB`/
  `YeniseiE`/`OrkhonBash` が raw_pt 案内へ落ちていた。
  サマリア文字・古代テュルク文字は文字名では選べず
  字形は輪郭の集まりである旨を案内。一般名は同行に
  その文字体系のグリフがある場合だけに限定した
  （`Mim`/`Nun`/`It`/`In` はマンダ文字・ヘブライ文字名
  とも共有するため同行のグリフ範囲で振り分け、
  マンダ文字行での `It`/`In` 案内とハトラ文字行での
  `Aleph` 案内は不変であることをテストで固定した。
  古代テュルク文字は Orkhon/Yenisei の後に大文字で
  始まる文字名が続く形を一括で受ける）。
- TH071: `samaritan-alaf`〜`samaritan-taaf`（字母
  22件）・`samaritan-mark-in`/`-mark-in-alaf`/
  `-mark-occlusion`/`-mark-dagesh`（計26件）と
  `old-turkic-orkhon-a`〜`old-turkic-orkhon-bash`
  （字母73件全て）の別名解決を追加（計99件）。裸の
  文字名はマンダ文字・ヘブライ文字名や英単語
  （bit/in/it）とも衝突するため意図的に入れて
  いない。post名 `uni0800`（Noto Sans Samaritan）と
  `u10C00`/`u10C01`（Noto Sans Old Turkic）がそのまま
  解決することは実測済み。

## テスト

- 新規 `test_compiler159_realuse_a.py`: **79/79 PASS**
  （実フォント3件、篩独立照合、実使用3用途と
  バイト不変、post名の解決、診断64件）。
- 回帰確認: `test_compiler158_realuse_a.py` 77/77 PASS
  （セレクタの文字体系限定の影響範囲）、
  `test_compiler152_realuse_a.py` 68/68 PASS
  （prime/is_prime の既存表示ピン）。
  初回実行時は他系統の編集中に `truesharp.py` が
  一時的に構文エラーとなり60/79だったが、復旧後の
  再実行で79/79（期待緩和なし）。

## 残り・申し送り

- 実バグ（意味論）は踏んでいない。仕様判断・受理範囲
  変更が要る申し送りは新たに発生していない。
  `prime` / `is_prime` / `.prime` / `.count` の具体策は
  RSA・長さの文脈のままで、篩文脈ではやや的外れだが、
  文脈を区別できないため今回は触っていない
  （`.is_prime` は TH059 側だけ篩文脈の案内を追加
  した）。
- 未検証: 生成フォントの実ラスタライザ描画、篩の
  prep バイトコードを実インタプリタで実行した結果
  （独立Python照合と生成バイト不変まで）。
  未ヒンティング書体への keep-append で cvt が新規
  作成される形は Noto Sans Samaritan で実測したが、
  他の未ヒンティング書体・他ラスタライザでの描画は
  未検証。TH071 のサマリア文字 post名は Noto Sans
  Samaritan、古代テュルク文字 post名は Noto Sans
  Old Turkic で実測した形で、他フォントでは post名が
  異なることがある。`It`/`In`/`Nun` 単独（同行にどの
  文字体系のグリフも無い）は raw_pt の一般案内に戻る。
  サマリア文字の母音記号・句読点（U+081A以降）の
  TH071 別名は入れていない。
- 編集は `diag_catalog.py`（自分の追加箇所のみ、
  追記中心。既存行の変更は TH059 入口正規表現の
  選択肢追加と TH071 別名表の末尾のみ。他系統も
  同ファイルへ並行追記中であることを確認し、編集前に
  再読込して上書きしていない）、新規テスト、本報告
  のみ。examples/・docs/・CLIヒント表など他系統
  ファイルには触っていない。統合回帰全体・ZIP・pushは
  統合担当に委ねる。
