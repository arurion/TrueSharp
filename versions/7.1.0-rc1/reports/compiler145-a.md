# compiler145 系統A 実使用検証（第百四十三弾・保守モード）

beta2保守モード。能動的FAIL掘り（K08感度・敵対的
オブジェクト上書き）は行っていない。必須3用途を
compiler130〜144とは別の実例・実フォントで実行した。
意味論バグは踏まず、修正は全て `diag_catalog.py` の
診断表示・具体策のみ（意味論・受理範囲・診断コード・
終了コード不変）。版番号は上げていない。GA宣言なし。

## 実使用3用途

1. チューリング完全で遊ぶ: Kruskal法＋Union-Find
   （7ノード・11辺を (始点, 終点, 重み) の3つ組で
   1本のtapeへ平坦化し、重みでバブルソート、親配列の
   根辿りで併合。MST重み39・採用6辺・棄却5辺を
   独立Python Kruskalで照合）。輪郭は Noto Mono Regular
   の K（1輪郭）を借用し、MST重みで変位。
2. ヒンティングを楽にする: IPA Pゴシックの
   ♩ ♪ ♫ ♬（輪郭1/1/1/2）。♩ にステムトークン
   180.funits（VerticalPair.Leftmost.Width）、
   ♫ に ppem帯（9..13 / 14..24）。
3. 既存フォント改造: Noto Sans Symbols Regular
   （UPEM 1000、1,218グリフ）の ♭（uni266D、命令
   60→121バイト）と ♮（uni266E、36→97バイト）を
   keep-append。グリフ数と fpgm長（3,596バイト）は
   不変であることを実測した。

正常入力の生成バイトは編集前ベースラインとSHA-256一致:

- Kruskal: `a7ed094fe77887bf7def2dfc35c0a3af307be3a4d59478d89275a6f70a31ebde`
- 音符: `ac46cd142d81a12835773cf63bc3291e509f017554bf7a78766f8689c09f1039`
- Modify: `9ac8ad465d342546cde80b6ce3d22f5514df6b2bf1aee3087a5f9fd9ed193ac3`

## 踏んだ摩擦と修正（diag_catalog.py のみ）

- TH001/TH051: `disjoint_set<int>`/`union_find`/
  `DisjointSet` 宣言と `var d: dsu` が素だった
  （`queue<...>` は説明済み）。素集合は親配列の tape
  で表し、根は while で辿る旨を案内。
- TH059: 辺・素集合のレコード欄 `data.parent`/`rank`/
  `root`/`leader`/`src`/`dst`/`from`/`to` が素だった。
  親配列は要素そのもの、辺は3つ組の平坦化である旨を
  案内。`data.sort_by()`/`sortBy()` は `.sort()` と
  名指しされていたため、実名で案内するよう是正
  （tape集計メソッドの正規表現に語境界も追加）。
- TH057: `sort(data)`/`sorted(data)`/`union(1, 2)`/
  `mst(1)` が素だった。並べ替えは重み添字の比較・交換、
  併合は親配列への代入である旨を案内。
- TH001: 比較ラムダ `data.sort((a, b) => a - b)` が
  「変数は1宣言に1つだけです」と誤診断され、キー
  ラムダ `sort_by(data, a => a)` は素だった。ラムダ
  判定を拡張（kerning の `pair(...) =>` と when の
  アームは除外）。
- TH004: `NoteHead`/`Flag`/`Beam`/`Note`/
  `Accidental`/`Flat`/`Natural`/`Sharp`/`Clef` が
  raw_pt 案内へ落ちていた。音符の頭も符幹も旗・連桁も
  輪郭の一部で、符幹の太さは
  VerticalPair.Leftmost.Width、変化記号・音部記号は
  独立した輪郭である旨を案内。
- TH071: `quarter-note`/`eighth-note`/`musical-note`/
  `music-note`/`beamed-eighth-notes`/
  `beamed-sixteenth-notes`/`flat-sign`/
  `accidental-flat`/`natural-sign`/
  `accidental-natural`/`sharp-sign`/
  `accidental-sharp` の別名解決を追加。post名
  `musicalnote`/`musicalnotedbl`/`uni2669` がそのまま
  解決することは実測済み。

## テスト

- 新規 `test_compiler145_realuse_a.py`: **51/51 PASS**
  （実フォント3件、Kruskal独立照合、実使用3用途と
  バイト不変、post名の解決、診断37件）。
- 回帰確認: `test_compiler144_realuse_a.py` 45/45 PASS、
  `test_compiler143_realuse_a.py` 42/42 PASS、
  `test_compiler142_realuse_a.py` 44/44 PASS。

## 残り・申し送り

- 実バグ（意味論）は踏んでいない。仕様判断・受理範囲
  変更が要る申し送りは新たに発生していない。
- 未検証: 生成フォントの実ラスタライザ描画、Kruskalの
  prepバイトコードを実インタプリタで実行した結果
  （独立Python Kruskalとの照合と生成バイト不変まで）。
- 編集は `diag_catalog.py`（自分の追加箇所のみ）、
  新規テスト、本報告のみ。他系統ファイルには触って
  いない。統合回帰全体・ZIP・pushは統合担当に委ねる。
