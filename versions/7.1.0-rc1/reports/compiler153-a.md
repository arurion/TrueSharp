# compiler153 系統A 実使用検証（第百五十一弾・保守モード）

beta2保守モード。能動的FAIL掘り（K08感度・敵対的
オブジェクト上書き）は行っていない。必須3用途を
compiler130〜152とは別の実例で実行した。意味論バグは
踏まず、修正は全て `diag_catalog.py` の診断表示・
具体策のみ（意味論・受理範囲・診断コード・終了コード
不変）。版番号は上げていない。GA宣言なし。

## 実使用3用途

1. チューリング完全で遊ぶ: xorshift16 疑似乱数
   （種 44257、初回値 54031。状態遷移は fpgm 内 fn
   next16 で `x ^= (x << 7) & 65535; x ^= x >> 9;
   x ^= (x << 8) & 65535`）で Fisher-Yates シャッフル
   （山札 0..7 → [5, 3, 6, 1, 4, 0, 2, 7]、最終状態
   1013）を独立Pythonシミュレーションで照合。
   輪郭は IPAゴシック（ipag.ttf、UPEM 2048）の
   「あ」（3輪郭、aj843）を借用し、deck[0] で変位。
   生成グリフは .notdef/uni3042/space、「あ」の命令
   122バイト。ipag.ttf はこれまで未使用で、通常の
   プローブ用 ipagp.ttf（IPA Pゴシック）とは別
   ファイルである。真の乱数源は無く、同じ種からは
   同じ列になる点も診断文面に明記した。
2. ヒンティングを楽にする: Noto Sans Lycian Regular
   （UPEM 1000、34グリフ、fpgmなし）の
   𐊀 𐊁 𐊂 𐊃（輪郭2/1/3/1、命令は当初空）。
   𐊀 に ppem帯（9..13 / 14..24）、𐊁 にステム
   トークン 80.funits（VerticalPair.Leftmost.Width。
   同じトークンを 𐊀・𐊂 に置くと TH067 曖昧と
   なるため 𐊁 に置いた）。Modify keep-append で
   4文字の命令が 175/72/67/55 バイト、CVTは
   無し→[80] になることを実測した。
3. 既存フォント改造: Noto Sans Cherokee Regular
   （UPEM 1000、273グリフ）の Ꭰ（uni13A0、命令
   51→112バイト）と Ꭱ（uni13A1、156→217バイト）を
   keep-append。グリフ数と fpgm長（3,596バイト）は
   不変であることを実測した。

実フォント3件はいずれも実在確認した（IPAゴシック
ipag.ttf、Noto Sans Lycian、Noto Sans Cherokee）。
ゴート文字（Noto Sans Gothic、UPEM 1000）は
Standalone の輪郭借用には使えず（TH070、UPEM 2048
固定）、セレクタ・グリフ名の診断プローブにのみ
使った。

正常入力の生成バイトは編集前ベースラインとSHA-256一致:

- xorshift: `ff9f7c11a22f2e78bd3f06b8e29e57b225e9b32beb02963bf86b8bf9df745149`
- リュキア文字: `9a4a93e143543d4258696bd3f131d3ad71ae5163e8a1b170ed548d40c940b07f`
- Modify: `838aabd90c89a116a2d7aeae2e6358678803d0c9fd1e7ce45d03031f253ab00d`

## 踏んだ摩擦と修正（diag_catalog.py のみ）

- TH001: `random r;` / `rng r;` / `prng`・`seed`・
  `shuffle`・`deck`・`card`・`generator`・`state`
  宣言が素だった。乱数生成器・山札型自体が無く、
  種・状態は int 変数、次の値は fpgm 内 fn、山札は
  tape の要素、真の乱数源は無い旨を案内。
  `var x: random` 等（TH051）も同様に案内。
- TH057: `random(1)` / `rand(1)` / `randint(1)` /
  `xorshift(1)` / `next_random`・`srand`・`seed`・
  `shuffle`・`choice`・`sample`・`draw`・`deal` が
  素だった。疑似乱数は fpgm 内 fn で状態を進め
  範囲は `% n` で寄せる形、種は int 変数の初期値
  （xorshift では 0 は進まない）、シャッフル・
  抽選は Fisher-Yates の交換ループである旨を案内。
- TH059: `stats.state` / `.random` / `.deck` /
  `.card`・`.draw`・`.shuffle`・`.next`・`.rng` が
  素で、`.seed` は CRC の初期値としてしか説明
  されていなかった（疑似乱数の種の文脈では誤誘導）。
  種・状態は int 変数、次の値は fpgm 内 fn、山札・
  カードは tape の要素である旨を案内（入口の
  正規表現の選択肢へも新フィールド名を追加し、
  `.seed` は CRC 分岐からこの分岐へ移した）。
- TH004: `Ahsa`/`Bairkan`/`Giba`/`Dags`/`Gothic`/
  `Rune` と `Lycian`/`Bh`、`Cherokee`/`Syllable`/
  `Syllabary`/`Ga`/`Ka`/`A`/`E` が raw_pt 案内へ
  落ちていた（`Stem`/`Stroke` は説明済み）。
  ゴート文字・リュキア文字・チェロキー文字は
  文字名・音節名では選べず字形は輪郭の集まりで
  ある旨を案内。一般名（Rune/Bh、Ga/Ka/A/E）は
  同行にその文字体系のグリフがある場合だけに
  限定した。あわせて既存のルーン文字分岐で
  `Rune` を同行ルーン文字必須に絞り、ゴート文字
  行ではゴート文字の案内が返るようにした
  （compiler150 のルーン文字行での案内は不変）。
- TH071: `ahsa`/`bairkan`/`giba`/`dags`/
  `gothic-ahsa`、`lycian-a`/`lycian-e`/`lycian-b`/
  `lycian-bh`/`lycian-g`、`cherokee-a`/`cherokee-e`/
  `cherokee-i`/`cherokee-o`/`syllable-a` の別名解決を
  追加。裸の `ga`/`ka` は仮名ローマ字・他音節文字と
  衝突するため意図的に入れていない。post名
  `u10280`（Noto Sans Lycian）と `uni13A0`/
  `uni13A1`（Noto Sans Cherokee）がそのまま解決
  することは実測済み。

## テスト

- 新規 `test_compiler153_realuse_a.py`: **78/78 PASS**
  （実フォント3件、xorshift独立照合、実使用3用途と
  バイト不変、post名の解決、診断63件）。
- 回帰確認: `test_compiler152_realuse_a.py` 68/68 PASS、
  `test_compiler151_realuse_a.py` 53/53 PASS、
  `test_compiler150_realuse_a.py` 52/52 PASS
  （Rune の絞り込みと `.seed` 分岐移動の影響範囲）。

## 残り・申し送り

- 実バグ（意味論）は踏んでいない。仕様判断・受理範囲
  変更が要る申し送りは新たに発生していない。
- 未検証: 生成フォントの実ラスタライザ描画、
  xorshift の prep/fpgm バイトコードを実インタプリタで
  実行した結果（独立Python照合と生成バイト不変まで）。
  TH071 のゴート文字 post名は Noto Sans Gothic、
  リュキア文字 post名は Noto Sans Lycian、チェロキー
  文字 post名は Noto Sans Cherokee で実測した形で、
  他フォントでは post名が異なることがある。
  `Rune` 単独（同行にルーン文字もゴート文字も無い）
  は raw_pt の一般案内に戻る。
- 編集は `diag_catalog.py`（自分の追加箇所と、上記
  Rune の絞り込み1箇所・`.seed` の分岐移動のみ）、
  新規テスト、本報告のみ。他系統ファイルには
  触っていない。統合回帰全体・ZIP・pushは統合担当に
  委ねる。
