# compiler143 系統A 実使用検証（第百四十一弾・保守モード）

beta2保守モード。能動的FAIL掘り（K08感度・敵対的
オブジェクト上書き）は行っていない。必須3用途を
compiler130〜142とは別の実例・実フォントで実行した。
意味論バグは踏まず、修正は全て `diag_catalog.py` の
診断表示・具体策のみ（意味論・受理範囲・診断コード・
終了コード不変）。版番号は上げていない。GA宣言なし。

## 実使用3用途

1. チューリング完全で遊ぶ: 0/1ナップサック（品目
   (重さ,価値) (2,3) (3,4) (4,6) (5,7) (6,8)、容量10。
   DP表を1次元tapeへ平坦化し、最適値14（品目3+4）・
   dp[5][7]=10・dp[3][10]=13を独立Python総当たり＋DPで
   照合）。輪郭は esint10 の `!`（varoiint、4輪郭）を
   借用し、最適値で変位。esint10 の space は dispfint
   （1輪郭）で空グリフではないため、空の space 宣言は
   置いていない（置くと TH002 になることを実測）。
2. ヒンティングを楽にする: DejaVu Sans Mono Bold の
   ≤ ≥ ≠ ∞（輪郭2/2/1/3）。≤ にステムトークン
   260.funits（VerticalPair.Leftmost.Width。自然な
   HorizontalBar.Middle.Height は ≤ では TH004 で
   存在せず、VerticalPair 側が通ることを実測）、∞ に
   ppem帯（9..13 / 14..24）。
3. 既存フォント改造: Noto Sans Mono Regular（UPEM 1000、
   3,787グリフ）の √（radical、命令41→96バイト）と
   ×（multiply、6→61バイト）を keep-append。グリフ数と
   fpgm長（3,596バイト）は不変であることを実測した。

正常入力の生成バイトは編集前ベースラインとSHA-256一致:

- ナップサック: `ebb4e21e08ddf97c0c3c67785c1ab676e33af4f921990951cf6a65da206f4597`
- ≤≥≠∞: `e38f36e9e91216f8f6575f8ca057485c6176b61351e7757ec3730066142d8127`
- Modify: `2e46188be902527b96bdb2efc13b335c11f053ea0da2820f53ba18c922315d59`

## 踏んだ摩擦と修正（diag_catalog.py のみ）

- TH010: `Math.max(1, 2)` / `Math.min` が素の未定義
  変数だった（素の `max` は説明済み）。名前空間も
  組み込み関数も無く、if/else・fpgm の fn と案内。
- TH057: `range(5)` が素だった。添字の for ループと
  案内（`xrange`/`enumerate`/`zip` も同様）。
- TH066: DP表の `data[1][2]` が素だった（カンマ形
  `data[1, 2]` は説明済み）。1次元への平坦化
  （`dp[i * 11 + c]`）を案内。
- TH059: 品目の `data.weight` が Height への
  did-you-mean で誤誘導、`data.value` が素だった。
  構造体・レコード型は無く、組は別tapeか離れた区画へ
  分ける旨を案内（`cost`/`price` も同様）。
- TH004: `LessEqual`/`GreaterEqual`/`NotEqual`/
  `LessThanOrEqualTo`/`GreaterThanOrEqualTo`/
  `EqualSign`/`Infinity`/`Lemniscate`/`FigureEight`/
  `Angle`/`Diagonal`/`Radical`/`SquareRoot`/`RootSign`/
  `Times`/`Multiply`/`MultiplicationSign` が raw_pt
  案内へ落ちていた。山形・横棒・斜線・輪・根号・乗算
  記号は独立した輪郭である旨と、≤ のステム太さは
  VerticalPair.Leftmost.Width である旨を案内。
- TH071: `less-equal`/`less-than-or-equal`/`leq`/`le`/
  `<=`、`greater-equal`/`greater-than-or-equal`/`geq`/
  `ge`/`>=`、`not-equal`/`neq`/`ne`/`!=`、`inf`/
  `infinity-sign`、`sqrt`/`root`/`radical-sign`/
  `square-root`、`times`/`multiply-sign`/
  `multiplication-sign` の別名解決を追加。post名
  `lessequal`/`greaterequal`/`notequal`/`infinity` が
  そのまま解決することは実測済み。

## テスト

- 新規 `test_compiler143_realuse_a.py`: **42/42 PASS**
  （実フォント3件、ナップサック総当たり照合、実使用
  3用途とバイト不変、post名の解決、診断28件）。
- 回帰確認: `test_compiler142_realuse_a.py` 44/44 PASS、
  `test_compiler141_realuse_a.py` 44/44 PASS、
  `test_compiler140_realuse_a.py` 47/47 PASS。

## 残り・申し送り

- 実バグ（意味論）は踏んでいない。仕様判断・受理範囲
  変更が要る申し送りは新たに発生していない。
- ≤ で HorizontalBar.Middle が TH004 になる件は、
  具体策が輪郭指定への汎用案内のままで、≤ の横棒が
  Middle でないこと自体は名指ししていない（診断行だけ
  では対象グリフを特定できないため。LessEqual 等の
  部位名経由ではステム位置を案内済み）。
- 編集は `diag_catalog.py`、新規テスト、本報告のみ。
  他系統ファイルには触っていない。統合回帰全体・ZIP・
  pushは統合担当に委ねる。
