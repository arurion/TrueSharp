# compiler157 系統A 実使用検証（保守モード）

beta2保守モード。能動的FAIL掘り（K08感度・敵対的
オブジェクト上書き）は行っていない。必須3用途を
compiler130〜156とは別の実例で実行した。意味論バグは
踏まず、修正は全て `diag_catalog.py` の診断表示・
具体策のみ（意味論・受理範囲・診断コード・終了コード
不変）。版番号は上げていない。GA宣言なし。

## 実使用3用途

1. チューリング完全で遊ぶ: LSD基数ソート（10進、
   桁ごとの数え上げ3パス、比較なし・再帰なし）で
   [170, 45, 75, 90, 802, 24, 2, 66] を
   [2, 24, 45, 66, 75, 90, 170, 802] へ並べ替え、
   散らし移動24回と各パス中間列
   （[170, 90, 802, 2, 24, 45, 75, 66] →
   [802, 2, 24, 45, 66, 170, 75, 90] → 最終列）を
   独立Pythonシミュレーションで照合。輪郭は
   Liberation Sans Italic（UPEM 2048）の K（1輪郭）を
   借用し、移動回数で変位。生成グリフは
   .notdef/K/space、Kの命令106バイト、prep 872バイト、
   生成5360バイト。この書体ファイルは小文字a/t/sの
   ヒンティングで使用済みで、Kの輪郭借用は初。
2. ヒンティングを楽にする: Noto Sans Palmyrene Regular
   （UPEM 1000、57グリフ。cvt・fpgm・prep・命令が
   当初一切無い未ヒンティング書体）の 𐡠 𐡡 𐡢 𐡴
   （輪郭1/1/1/2、命令は当初すべて0バイト）。
   𐡠 に ppem帯（9..13 / 14..24）、𐡢 にステム
   トークン 70.funits（VerticalPair.Leftmost.Width）。
   Modify keep-append で4文字の命令が 169/55/72/61
   バイトになり、cvt が [70] のみで新規作成され、
   fpgm は無いまま、グリフ数57不変、生成16084バイト
   であることを実測した。この書体ファイルはこれまで
   未使用。
3. 既存フォント改造: Noto Sans Nabataean Regular
   （UPEM 1000、45グリフ。こちらも未ヒンティング）の
   𐢀（u10880、終形アレフ、1輪郭、命令0→55バイト）と
   𐢁（u10881、アレフ、2輪郭、0→61バイト）を
   keep-append。グリフ数45不変で、cvt・fpgm は無い
   まま、生成8444バイトであることを実測した。この
   書体ファイルもこれまで未使用。

実フォント3件はいずれも実在確認した（Liberation Sans
Italic、Noto Sans Palmyrene、Noto Sans Nabataean）。
パルミラ文字・ナバテア文字（UPEM 1000）は Standalone
の輪郭借用には使えず（UPEM 2048固定）、セレクタ・
グリフ名の診断プローブにのみ使った。

正常入力の生成バイトは編集前ベースラインとSHA-256一致:

- 基数ソート: `46ed9bc49c02fd0eb80d585189865b093eeffc9a67dbe847e7d3ec62ef31d192`
- パルミラ文字: `26d30e50155ddb84f1c57341918aa6e006daaadb9e74aa53a71cbeefde9467df`
- Modify: `729e81faad7f7db50bf8305632fb3d153e84a51c8410bb588ed79e7f31c3a709`

## 踏んだ摩擦と修正（diag_catalog.py のみ）

- TH001: `radix r;` / `radix_sort r;` / `counting c;` /
  `counting_sort c;` / `bucket b;` / `bucket_sort b;` /
  `digit d;` / `pass p;` / `histogram h;` 宣言が素だった
  （`frequency` は説明済み）。基数・バケット・度数型
  自体が無く、対象列・出力先・度数表は tape の要素、
  桁・パス・指数は int 変数である旨を案内。
  `var x: radix` 等（TH051）も同様に案内。
- TH057: `radix_sort(1)` / `counting_sort(1)` /
  `bucket_sort(1)` / `radix(1)` / `bucket(1)` /
  `digit_of(1)` が素だった（`count` は tape 集計として
  説明済みで、そのまま）。桁ごとの数え上げ・累積位置
  への散らし・指数の10倍、桁は `(a[i] / exp) % 10`
  である旨を案内。
- TH059: `a.bucket` / `a.buckets` / `a.counts` /
  `a.pass` / `a.radix` / `a.histogram` が素で、
  `a.digit` は `Right` セレクタへ誤誘導されていた
  （`.count` / `.frequency` / `.exponent` は説明済み）。
  バケット／度数表・出力先は別の tape、桁・パス・
  指数は int 変数である旨を案内（入口の正規表現の
  選択肢へも新フィールド名を追加）。
- TH004: `Palmyrene`/`Aleph`/`Beth`/`Gimel`/`Daleth`/
  `He`/`Waw`/`Zayin`/`Heth`/`Teth`/`Yodh`/`Kaph`/
  `Lamedh`/`Mem`/`FinalNun`/`Nun`/`Samekh`/`Ayin`/`Pe`/
  `Sadhe`/`Qoph`/`Resh`/`Shin`/`Taw`/
  `LeftPointingFleuron`/`RightPointingFleuron`/`Fleuron`/
  `NumberOne`〜`NumberTwenty` と `Nabataean`/
  `FinalAleph`/`Aleph`/`FinalBeth`/`Beth`/`Gimel`/
  `Daleth`/`FinalHe`/`He`/`Waw`/`Zayin`/`Heth`/`Teth`/
  `FinalYodh`/`Yodh`/`FinalKaph`/`Kaph`/`FinalLamedh`/
  `Lamedh`/`FinalMem`/`Mem`/`FinalNun`/`Nun`/`Samekh`/
  `Ayin`/`Pe`/`Sadhe`/`Qoph`/`Resh`/`FinalShin`/`Shin`/
  `Taw`/`NumberOne`〜`NumberTwenty`/
  `CruciformNumberFour`/`NumberOneHundred`/
  `NumberHundred` が raw_pt 案内へ落ちていた。
  パルミラ文字・ナバテア文字は文字名では選べず字形は
  輪郭の集まりである旨を案内。一般名は同行にその
  文字体系のグリフがある場合だけに限定した
  （`Aleph`/`Shin`/`Mem`/`Nun` 等は帝国アラム文字・
  ウガリット文字・ヘブライ文字とも共有するため同行の
  グリフ範囲で振り分け、帝国アラム文字行での `Aleph`
  案内とウガリット文字行での `Shin` 案内は不変である
  ことをテストで固定した）。
- TH071: `palmyrene-aleph`〜`palmyrene-number-twenty`
  （全32件）・`nabataean-final-aleph`〜
  `nabataean-number-one-hundred`（全40件）・
  `nabataean-number-hundred` の別名解決を追加
  （計73件）。裸の文字名は帝国アラム文字・ヘブライ
  文字名とも衝突するため意図的に入れていない。
  post名 `u10860`（Noto Sans Palmyrene）と
  `u10880`/`u10881`（Noto Sans Nabataean）がそのまま
  解決することは実測済み。

## テスト

- 新規 `test_compiler157_realuse_a.py`: **78/78 PASS**
  （実フォント3件、基数ソート独立照合、実使用3用途と
  バイト不変、post名の解決、診断63件）。
- 回帰確認: `test_compiler156_realuse_a.py` 76/76 PASS
  （セレクタの文字体系限定の影響範囲）。

## 残り・申し送り

- 実バグ（意味論）は踏んでいない。仕様判断・受理範囲
  変更が要る申し送りは新たに発生していない。
  `frequency` / `count` / `.exponent` の具体策は
  ハフマン木・tape集計・RSAの文脈のままで、基数
  ソート文脈ではやや的外れだが、文脈を区別できない
  ため今回は触っていない。
- 未検証: 生成フォントの実ラスタライザ描画、基数
  ソートの prep バイトコードを実インタプリタで実行
  した結果（独立Python照合と生成バイト不変まで）。
  未ヒンティング書体への keep-append で cvt が新規
  作成される形は Noto Sans Palmyrene で実測したが、
  他の未ヒンティング書体・他ラスタライザでの描画は
  未検証。TH071 のパルミラ文字 post名は Noto Sans
  Palmyrene、ナバテア文字 post名は Noto Sans
  Nabataean で実測した形で、他フォントでは post名が
  異なることがある。`Aleph`/`Shin` 単独（同行に
  パルミラ文字もナバテア文字も帝国アラム文字も
  ウガリット文字も無い）は raw_pt の一般案内に戻る。
- 編集は `diag_catalog.py`（自分の追加箇所のみ、
  追記中心。既存行の変更は TH059 入口正規表現の
  選択肢追加と TH071 別名表の末尾のみ。他系統も
  同ファイルへ並行追記中であることを確認し、編集前に
  再読込して上書きしていない）、新規テスト、本報告
  のみ。examples/・docs/・CLIヒント表など他系統
  ファイルには触っていない。統合回帰全体・ZIP・pushは
  統合担当に委ねる。
