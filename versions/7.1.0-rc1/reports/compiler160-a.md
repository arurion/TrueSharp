# compiler160 系統A 実使用検証（保守モード）

beta2保守モード。能動的FAIL掘り（K08感度・敵対的
オブジェクト上書き）は行っていない。必須3用途を
compiler130〜159とは別の実例で実行した（篩・
Floyd-Warshall・基数ソート等は既出のため未使用の
Sobel畳み込みを採用）。意味論バグは踏まず、修正は全て
`diag_catalog.py` の診断表示・具体策のみ（意味論・
受理範囲・診断コード・終了コード不変）。版番号は上げて
いない。GA宣言なし。

## 実使用3用途

1. チューリング完全で遊ぶ: Sobel-X畳み込み（5x5
   グレースケール画像を tape<int, 25>、3x3カーネル
   [-1,0,1;-2,0,2;-1,0,1] を tape<int, 9> へ平坦化、
   y/x/ky/kx の四重 while ループ、再帰なし）で内側
   3x3出力 [80, 720, 720]×3・合計4560・最大720を
   得て、独立Pythonシミュレーションで出力列そのもの
   まで照合。輪郭は Liberation Sans Regular
   （UPEM 2048）の #（2輪郭）を借用し、合計で変位。
   生成グリフは .notdef/#/space、#の命令114バイト、
   prep 1303バイト、生成5580バイト。この書体ファイルは
   これまで未使用。
2. ヒンティングを楽にする: Noto Sans Old Permic Regular
   （UPEM 1000、56グリフ。cvt・fpgm・prep・命令が
   当初一切無い未ヒンティング書体）の 𐍐 𐍑 𐍒 𐍓
   （an/bur/gai/doi、輪郭1/3/1/1、命令は当初すべて
   0バイト）。𐍐 に ppem帯（9..13 / 14..24）、𐍑 に
   ステムトークン 70.funits
   （VerticalPair.Leftmost.Width）。Modify keep-append
   で4文字の命令が 169/88/55/55 バイトになり、cvt が
   [70] のみで新規作成され、fpgm・prep は無いまま、
   グリフ数56不変、生成10396バイトであることを
   実測した。この書体ファイルはこれまで未使用。
3. 既存フォント改造: Noto Sans Deseret Regular
   （UPEM 1000、85グリフ。cvt・fpgm・prep ありの
   既ヒンティング書体）の 𐐀（uni10400、capital
   long i、2輪郭、命令62→123バイト）と 𐐁
   （uni10401、capital long e、1輪郭、63→118バイト）
   を keep-append。グリフ数85不変、cvt 不変、生成
   19960バイトであることを実測した。この書体ファイルも
   これまで未使用。

実フォント3件はいずれも実在確認した（Liberation Sans
Regular、Noto Sans Old Permic、Noto Sans Deseret）。
古代ペルミ文字・デセレット文字（UPEM 1000）は
Standalone の輪郭借用には使えず（UPEM 2048固定）、
セレクタ・グリフ名の診断プローブにのみ使った。

正常入力の生成バイトは編集前ベースラインとSHA-256一致:

- Sobel畳み込み: `81b0572936bd12af0a38092a0a3e2ff8bdc1daf77ff892659dce1755cae14142`
- 古代ペルミ文字: `956a15248ce9ea486f2e02ff8642a50110174ca8bc8d7e4e671d775c5fe90d53`
- Modify: `361a01b8a675dbdce649f10ae8b29f3857ac227e7038fe35a2de7e06288a2567`

## 踏んだ摩擦と修正（diag_catalog.py のみ）

- TH001: `image i;` / `pixel p;` / `kernel k;` /
  `convolution c;` / `sobel s;` / `grayscale g;` /
  `bitmap b;` / `framebuffer f;` / `canvas c;` /
  `filter f;` / `blur b;` / `sharpen s;` /
  `edge_map e;` 宣言が素だった。画像・カーネル・
  フィルタ型自体が無く、画素は tape の要素の int
  （輝度）、カーネル・出力先も別の tape、ピクセル量は
  px 型である旨を案内。`var x: image` 等（TH051）も
  同様に案内（`pixel` は px 量として説明済み）。
- TH057: `convolve(1)` / `convolution(1)` /
  `sobel(1)` / `blur(1)` / `sharpen(1)` /
  `grayscale(1)` / `edge_detect(1)` /
  `filter_image(1)` が素だった（`clamp` / `abs` は
  汎用 fn 定義として説明済み）。近傍3x3を四重 while
  ループで累積し、ぼかし・鮮鋭化はカーネルの重みを
  変えるだけである旨を案内。
- TH059: `img.pixels` / `img.pixel` / `img.kernel` /
  `img.rows` / `img.cols` / `img.channels` /
  `img.stride` / `img.convolution` / `img.sobel` /
  `img.blurred` / `img.grayscale` が素で、
  `img.width` / `img.height` は Width/Height
  セレクタへ did-you-mean されていた（`.edge` は
  グラフ文脈で説明済み）。画素は tape の要素そのもの、
  幅・高さ・行列数・ストライドは int 定数／変数、
  カーネル・出力先は別の tape である旨を案内
  （入口の正規表現の選択肢へも新フィールド名を追加。
  tape 宣言がある場合だけに限定）。
- TH004: `OldPermic`/`Permic`/`An`/`Bur`/`Gai`/
  `Doi`/`Zhoi`/`Dzhoi`/`Zata`/`Dzita`/`Koke`/`Lei`/
  `Menoe`/`Nenoe`/`Vooi`/`Peei`/`Rei`/`Sii`/`Tai`/
  `Chery`/`Shooi`/`Shchooi`/`Yry`/`Yeru`/`Oo`/`Ef`/
  `Ha`/`Tsiu`/`Ver`/`Yer`/`Yeri`/`Yat`/`Ie`/`Yu`/
  `Ya`/`Ia` と `Deseret`/`LongI`/`LongE`/`LongA`/
  `LongAh`/`LongO`/`LongOo`/`ShortI`/`ShortE`/
  `ShortA`/`ShortAh`/`ShortO`/`ShortOo`（Capital/
  Small 接頭辞付きも）/`Ay`/`Ow`/`Wu`/`Yee`/`Pee`/
  `Bee`/`Tee`/`Dee`/`Chee`/`Jee`/`Kay`/`Gay`/`Ef`/
  `Vee`/`Eth`/`Ith`/`Thee`/`Es`/`Zee`/`Esh`/`Zhee`/
  `Er`/`El`/`Em`/`En`/`Eng`/`Oi`/`Ew`/`Aitch` が
  一般案内へ落ちていた。古代ペルミ文字・デセレット
  文字は文字名では選べず字形は輪郭の集まりである旨を
  案内。一般名は同行にその文字体系のグリフがある
  場合だけに限定した（`An`/`Ya` はマンダ文字・
  ティフィナグ文字名とも共有するため同行のグリフ範囲で
  振り分け、マンダ文字行での `An` 案内とティフィナグ
  文字行での `Ya` 案内は不変であることをテストで
  固定した。1文字名 E/I/U/O/H は入れていない）。
- TH071: `old-permic-an`〜`old-permic-ia`（字母
  38件）・`old-permic-combining-an`〜
  `-combining-sii`（結合字母5件）と
  `deseret-capital-long-i`〜`deseret-capital-ew`
  （大文字40件）・`deseret-small-long-i`〜
  `deseret-small-ew`（小文字40件）の別名解決を追加
  （計123件）。裸の文字名は他文字体系名や英単語とも
  衝突するため、また `deseret-long-i` は大文字・
  小文字で曖昧なため意図的に入れて
  いない。post名 `u10350`/`u10351`（Noto Sans Old
  Permic）と `uni10400`/`uni10401`（Noto Sans
  Deseret）がそのまま解決することは実測済み。

## テスト

- 新規 `test_compiler160_realuse_a.py`: **96/96 PASS**
  （実フォント3件、Sobel独立照合、実使用3用途と
  バイト不変、post名の解決、診断81件）。
- 回帰確認: `test_compiler159_realuse_a.py` 79/79 PASS
  （セレクタの文字体系限定・篩案内の影響範囲）、
  `test_compiler155_realuse_a.py` 68/68 PASS
  （Ef/El/Em 等を共有する古イタリック文字案内）。

## 残り・申し送り

- 実バグ（意味論）は踏んでいない。仕様判断・受理範囲
  変更が要る申し送りは新たに発生していない。
  `clamp` / `abs` / `.edge` / `var x: pixel` の具体策は
  汎用・グラフ・px量の文脈のままで、画像文脈では
  やや的外れだが、文脈を区別できないため今回は
  触っていない。
- 未検証: 生成フォントの実ラスタライザ描画、Sobel
  畳み込みの prep バイトコードを実インタプリタで
  実行した結果（独立Python照合と生成バイト不変まで）。
  未ヒンティング書体への keep-append で cvt が新規
  作成される形は Noto Sans Old Permic で実測したが、
  他の未ヒンティング書体・他ラスタライザでの描画は
  未検証。TH071 の古代ペルミ文字 post名は Noto Sans
  Old Permic、デセレット文字 post名は Noto Sans
  Deseret で実測した形で、他フォントでは post名が
  異なることがある。`An`/`Ya`/`Ef` 単独（同行にどの
  文字体系のグリフも無い）は一般案内に戻る。
  `deseret-long-i` のような大文字・小文字曖昧形と
  1文字名セレクタ（E/I/U/O/H）は入れていない。
- 編集は `diag_catalog.py`（自分の追加箇所のみ、
  追記中心。既存行の変更は TH059 入口正規表現の
  選択肢追加と TH071 別名表の末尾のみ。他系統も
  同ファイルへ並行追記中であることを確認し、編集前に
  再読込してアンカー一意を確認してから追記した）、
  新規テスト、本報告のみ。examples/・docs/・CLIヒント
  表など他系統ファイルには触っていない。統合回帰全体・
  ZIP・pushは統合担当に委ねる。
