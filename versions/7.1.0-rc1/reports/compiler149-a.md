# compiler149 系統A 実使用検証（第百四十七弾・保守モード）

beta2保守モード。能動的FAIL掘り（K08感度・敵対的
オブジェクト上書き）は行っていない。必須3用途を
compiler130〜148とは別の実例で実行した。意味論バグは
踏まず、修正は全て `diag_catalog.py` の診断表示・
具体策のみ（意味論・受理範囲・診断コード・終了コード
不変）。版番号は上げていない。GA宣言なし。

## 実使用3用途

1. チューリング完全で遊ぶ: パーセプトロンの AND 学習
   （重み・バイアスを tape<int, 3>、学習行 (x1, x2, y)
   4行を tape<int, 12> へ平坦化。6エポック・更新10回・
   最終重み [2, 1, -2]・予測 [0,0,0,1] を独立Python
   シミュレーションで照合）。輪郭は Liberation Sans
   Bold の N（1輪郭）を借用し、エポック数で変位。
   生成グリフは .notdef/N/space、N の命令106バイト。
   この書体は compiler132 で輪郭借用に登場済みで、
   新規なのは実例とグリフである（正直に明記する）。
2. ヒンティングを楽にする: Noto Sans Symbols2 Regular
   （UPEM 1000、2,674グリフ、fpgmなし）の
   ⚀ ⚁ ⚂ ⚃（輪郭3/4/5/6、命令は当初空）。⚁ にステム
   トークン 90.funits（VerticalPair.Leftmost.Width。
   Contour[1] の左辺 AlignToGrid 併記は TH068 競合と
   なるため外した）、⚀ に ppem帯（9..13 / 14..24）。
   Modify keep-append で4面の命令が 181/90/79/85
   バイト、CVTは無し→[90] になることを実測した。
3. 既存フォント改造: Noto Sans Georgian Regular
   （UPEM 1000、225グリフ）の ა（uni10D0、命令
   76→131バイト）と ბ（uni10D1、38→99バイト）を
   keep-append。グリフ数と fpgm長（3,596バイト）は
   不変であることを実測した。

正常入力の生成バイトは編集前ベースラインとSHA-256一致:

- パーセプトロン: `830c7f257b9cc609e7cd992b6627c1bac7b5d5be1462c079f99c6f4e79509c1a`
- サイコロ: `80c84253eaa31b8129f429217d31018b9afbb8782def2c84e59ca9699b15b64a`
- Modify: `580e2bd15fed00692fe43a6fde397661e41e69690a6508909a9b7f1d97158fd9`

## 踏んだ摩擦と修正（diag_catalog.py のみ）

- TH001: `neuron w;` / `prep { Perceptron p; }` /
  tensor・matrix・model・dataset・vector 宣言が素
  だった。モデル・テンソル型は無く重みとバイアスは
  tape 要素、学習データは tape 区画へ平坦化する旨を
  案内。`var w: neuron` / `var w: vector`（TH051、
  vector は Selector へ誤誘導）/ `var w: weights` も
  同様に案内。
- TH057: `sigmoid(1)` / `relu(1)` / `train(1)` /
  `fit(1)` / `predict(1)` / `classify(1)` / `dot(1)`
  （tanh・activate・step・learn・update_weights・
  perceptron・neuron も）が素だった。活性化は閾値比較
  （滑らかな関数は固定小数点 fn）、学習は誤差行だけ
  更新する while ループ、推論は重み付き和＋閾値比較
  である旨を案内。
- TH059: `w.bias` / `w.weights` / `w.epoch` /
  `w.loss` / `w.accuracy`（epochs・error・errors・
  output・input・activation も）が素だった
  （weights・epoch は Height・Touch へ誤誘導）。
  重みとバイアスは tape 要素そのもの、エポック数・
  誤差数は数えた変数そのものである旨を案内。
- TH004: `Die`/`Dice`/`Pip`/`Pips`/`Face`/`Border`/
  `Frame`/`Corner`/`Rounded` が raw_pt 案内へ落ちて
  いた（Corner は Contour へ誤誘導）。サイコロの面は
  外枠も目も輪郭の集まり（目は1個ずつ独立した輪郭、
  外枠の太さは VerticalPair.Leftmost.Width）である旨
  を案内。Face/Border/Frame/Corner/Rounded のような
  一般名はサイコログリフ上でのみ案内する。
  `Ani`/`Bani`/`Gani`/`Doni`/`Mkhedruli`/`Georgian`/
  `Asomtavruli` も raw_pt 案内へ落ちていた。ジョージア
  文字は書体名・文字名では選べず字形は輪郭の集まり
  である旨を案内。
- TH071: `die-1`〜`die-6`/`dice-1`〜`dice-6`/
  `die-one`/`die-face-1`/`dice-face-1`/`face-1`/
  `die_1` と `ani`/`bani`/`gani`/`doni`/`eni`/`vini`/
  `zeni`/`tani`/`ini`/`kani`/`georgian-ani`/
  `mkhedruli-ani`/`georgian-a` の別名解決を追加。
  post名 `uni2680`（Noto Sans Symbols2）と
  `uni10D0`/`uni10D1`（Noto Sans Georgian）が
  そのまま解決することは実測済み。FreeSans では
  サイコロの post名は `die_1` 形であり、フォントに
  よって post名が異なることがある。

## テスト

- 新規 `test_compiler149_realuse_a.py`: **51/51 PASS**
  （実フォント3件、パーセプトロン独立照合、実使用
  3用途とバイト不変、post名の解決、診断36件）。
- 回帰確認: `test_compiler148_realuse_a.py` 52/52 PASS、
  `test_compiler147_realuse_a.py` 55/55 PASS、
  `test_compiler146_realuse_a.py` 49/49 PASS。

## 残り・申し送り

- 実バグ（意味論）は踏んでいない。仕様判断・受理範囲
  変更が要る申し送りは新たに発生していない。
- 未検証: 生成フォントの実ラスタライザ描画、
  パーセプトロンの prep バイトコードを実インタプリタ
  で実行した結果（独立Pythonシミュレーションとの
  照合と生成バイト不変まで）。TH071 のサイコロ
  post名は Noto Sans Symbols2、ジョージア文字
  post名は Noto Sans Georgian で実測した形で、
  他フォントでは post名が異なることがある
  （FreeSans のサイコロは die_1 形）。
- 編集は `diag_catalog.py`（自分の追加箇所のみ）、
  新規テスト、本報告のみ。他系統ファイルには触って
  いない。統合回帰全体・ZIP・pushは統合担当に委ねる。
