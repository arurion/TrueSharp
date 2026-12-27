# compiler144 系統A 実使用検証（第百四十二弾・保守モード）

beta2保守モード。能動的FAIL掘り（K08感度・敵対的
オブジェクト上書き）は行っていない。必須3用途を
compiler130〜143とは別の実例・実フォントで実行した。
意味論バグは踏まず、修正は全て `diag_catalog.py` の
診断表示・具体策のみ（意味論・受理範囲・診断コード・
終了コード不変）。版番号は上げていない。GA宣言なし。

## 実使用3用途

1. チューリング完全で遊ぶ: 7×7迷路のBFS最短路
   （S(0,0)→G(6,6)、壁は行ビットマスク、距離表と
   キューを1本のtapeの区画へ平坦化。ゴール距離12・
   訪問36セル・(6,0)距離12を独立Python BFSで照合）。
   輪郭は cmex10 の `?`（arrowvertex、1輪郭）を借用し、
   ゴール距離で変位。
2. ヒンティングを楽にする: DejaVu Sans Regular の
   ← ↑ → ↓（各1輪郭）。← にステムトークン
   240.funits（HorizontalBar.Middle.Height）、
   ↓ に ppem帯（9..13 / 14..24）。
3. 既存フォント改造: DejaVu Serif Regular（UPEM 2048、
   3,528グリフ）の •（bullet、命令16→71バイト）と
   …（ellipsis、38→105バイト）を keep-append。
   グリフ数と fpgm長（139バイト）は不変であることを
   実測した。

正常入力の生成バイトは編集前ベースラインとSHA-256一致:

- BFS迷路: `17335b6d27337be12b35dbb5b4f75c38eb36fe144a9dc91c8ffc2cfd52f01930`
- 矢印: `599b6a736eca4c4d41bb0f45989cb674b17150bd622071cbf41d4da92f0a9219`
- Modify: `cd639e3287b5f0e0464530002fd300246c4e603eebff8fa5d0881ea6096e5650`

## 踏んだ摩擦と修正（diag_catalog.py のみ）

- TH059: キュー操作 `data.append/enqueue/dequeue/front/
  back/peek` が素、`data.shift` が Shift への
  did-you-mean で誤誘導、`data.empty` が素だった。
  tape区画＋head/tail添字でのキュー管理と、空判定は
  `head < tail` である旨を案内（`isEmpty`/`is_empty`
  も同様）。
- TH001: `queue<int>`/`deque<int>`/`stack<int>` 宣言が
  素だった（`set<...>` は説明済み）。配列型は tape
  だけである旨を案内。
- TH001: 座標のタプルリテラル `var p: int = (1, 2);` が
  「変数は1宣言に1つだけです」と誤診断されていた。
  タプル型は無く、別々の変数か平坦化した添字で表す旨を
  案内。
- TH004: `Arrow`/`Arrowhead`/`Head`/`Shaft`/`Tip`/
  `Point`/`Barb`/`Bullet`/`Ellipsis`/`Dots` が raw_pt
  案内へ落ちていた。矢印の軸も矢じりも1つの輪郭で、
  軸の太さは横向き HorizontalBar.Middle.Height・
  縦向き VerticalPair.Leftmost.Width である旨、箇条書き
  の点と省略記号の各点は独立した輪郭である旨を案内。
- TH071: `left-arrow`/`arrow-left`/`leftarrow`/`<-`、
  `right-arrow`/`arrow-right`/`rightarrow`/`->`、
  `up-arrow`/`arrow-up`/`uparrow`、
  `down-arrow`/`arrow-down`/`downarrow`、
  `bullet-point`、`middle-dot`（• ではなく · middot）、
  `three-dots`/`horizontal-ellipsis`/`dots` の別名解決を
  追加。post名 `arrowleft`/`arrowright`/`bullet`/
  `ellipsis` がそのまま解決することは実測済み。

## テスト

- 新規 `test_compiler144_realuse_a.py`: **45/45 PASS**
  （実フォント3件、BFS独立照合、実使用3用途とバイト
  不変、post名の解決、診断31件）。
- 回帰確認: `test_compiler143_realuse_a.py` 42/42 PASS、
  `test_compiler142_realuse_a.py` 44/44 PASS、
  `test_compiler141_realuse_a.py` 44/44 PASS。

## 残り・申し送り

- 実バグ（意味論）は踏んでいない。仕様判断・受理範囲
  変更が要る申し送りは新たに発生していない。
- 未検証: 生成フォントの実ラスタライザ描画、BFSの
  prepバイトコードを実インタプリタで実行した結果
  （独立Python BFSとの照合と生成バイト不変まで）。
- 編集は `diag_catalog.py`（自分の追加箇所のみ）、
  新規テスト、本報告のみ。他系統ファイルには触って
  いない。統合回帰全体・ZIP・pushは統合担当に委ねる。
