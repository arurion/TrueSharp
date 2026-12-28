# compiler155 系統A 実使用検証（第百五十三弾・保守モード）

beta2保守モード。能動的FAIL掘り（K08感度・敵対的
オブジェクト上書き）は行っていない。必須3用途を
compiler130〜154とは別の実例で実行した。意味論バグは
踏まず、修正は全て `diag_catalog.py` の診断表示・
具体策のみ（意味論・受理範囲・診断コード・終了コード
不変）。版番号は上げていない。GA宣言なし。

## 実使用3用途

1. チューリング完全で遊ぶ: ヒープソート（最大ヒープを
   tape 上に置き、sift-down を phase ループへインライン
   化。再帰なし）で
   [31, 8, 47, 15, 62, 4, 28, 53, 19, 40] を
   [4, 8, 15, 19, 28, 31, 40, 47, 53, 62] へ並べ替え、
   比較38回・交換26回を独立Pythonシミュレーションで
   照合。輪郭は DejaVu Sans Mono Bold（UPEM 2048）の
   K（1輪郭）を借用し、比較回数で変位。生成グリフは
   .notdef/K/space、Kの命令106バイト、prep 868バイト。
   この書体ファイル自体は記号ヒンティングで使用済みで、
   Kの輪郭借用は初。
2. ヒンティングを楽にする: Noto Sans Lydian Regular
   （UPEM 1000、32グリフ。cvt・fpgm・命令が当初一切
   無い未ヒンティング書体）の 𐤠 𐤡 𐤢 𐤣
   （輪郭2/3/1/1、命令は当初すべて0バイト）。
   𐤠 に ppem帯（9..13 / 14..24）、𐤢 にステム
   トークン 80.funits（VerticalPair.Leftmost.Width）。
   Modify keep-append で4文字の命令が 175/67/76/55
   バイトになり、cvt が [80] のみで新規作成され、
   fpgm は無いままであることを実測した。この書体
   ファイルはこれまで未使用。
3. 既存フォント改造: Noto Sans Old Italic Regular
   （UPEM 1000、65グリフ。こちらも未ヒンティング）の
   𐌀（u10300、命令0→61バイト）と 𐌁（u10301、
   0→67バイト）を keep-append。グリフ数は不変で、
   cvt・fpgm は無いままであることを実測した。この
   書体ファイルもこれまで未使用。

実フォント3件はいずれも実在確認した（DejaVu Sans Mono
Bold、Noto Sans Lydian、Noto Sans Old Italic）。
リュディア文字・古イタリック文字（UPEM 1000）は
Standalone の輪郭借用には使えず（UPEM 2048固定）、
セレクタ・グリフ名の診断プローブにのみ使った。

正常入力の生成バイトは編集前ベースラインとSHA-256一致:

- ヒープソート: `b19069ae36095ef93736987aaf8633328d6a1a3284f8385eeb65e770926cfb92`
- リュディア文字: `0104dcc3ea43fb3126554edfa627e7edc6c122ddb604e4b7777e22f6816bbb44`
- Modify: `0bdb42203283df173f0a294203aab380b382bd4b3a3055387d7d79609610f344`

## 踏んだ摩擦と修正（diag_catalog.py のみ）

- TH001: `heapsort h;` / `heap_sort h;` / `sift s;` /
  `siftdown s;` / `heapify h;` / `maxheap h;` /
  `minheap h;` / `priorityqueue q;` 宣言が素だった
  （`heap h;` は説明済み）。ヒープ・ソート型自体が
  無く、対象列は tape の要素そのもの、根・子・親は
  添字計算、構築と取り出しは sift-down の while
  ループである旨を案内。`var x: heapsort` 等（TH051）
  も同様に案内。
- TH057: `heapsort(1)` / `heapify(1)` / `sift(1)` /
  `sift_down(1)` / `siftdown(1)` / `extract_max(1)` /
  `make_heap(1)` / `push_heap(1)` / `pop_heap(1)` /
  `sort_heap(1)` が素だった（`priority_queue` /
  `heappush` / `heappop` は説明済み）。構築は後ろの
  親から sift-down、取り出しは根と末尾の交換、追加は
  親と比べながら浮かせる旨を案内。
- TH059: `a.heap` / `a.extract` が素で、`.sift` は
  `Shift` セレクタへの「もしかして」へ誤誘導されて
  いた（`.root` / `.child` / `.parent` / `.max` /
  `.min` は説明済み）。ヒープは tape の要素そのもの、
  根・子・親は添字計算、sift-down は while ループで
  ある旨を案内（入口の正規表現の選択肢へも新
  フィールド名を追加）。
- TH004: `Lydian`/`A`/`B`/`G`/`D`/`SS`/`TT`/`AN`/
  `EN`/`LY`/`NN`/`Triangular` と `OldItalic`/
  `Italic`/`A`/`BE`/`KE`/`DE`/`VE`/`ZE`/`HE`/`THE`/
  `KA`/`EL`/`EM`/`EN`/`ESH`/`PE`/`SHE`/`KU`/`ER`/
  `ES`/`TE`/`EKS`/`PHE`/`KHE`/`EF`/`ERS`/`CHE`/
  `II`/`UU`/`ESS`/`YE`/`Numeral` が raw_pt 案内へ
  落ちていた。リュディア文字・古イタリック文字は
  文字名では選べず字形は輪郭の集まりである旨を案内。
  一般名は同行にその文字体系のグリフがある場合だけに
  限定した（`EN` は両文字体系の文字名なので同行の
  グリフ範囲で振り分け、チェロキー文字行での `A`
  案内は不変であることをテストで固定した）。
- TH071: `lydian-a`/`lydian-b`/`lydian-g`/`lydian-d`/
  `lydian-ss`/`lydian-tt`/`lydian-an`/`lydian-en`/
  `lydian-ly`/`lydian-nn`/`lydian-triangular-mark`、
  `old-italic-a`/`old-italic-be`/`old-italic-ke`/
  `old-italic-de`/`old-italic-the`/`old-italic-ye`/
  `old-italic-numeral-one`/`-five`/`-ten`/`-fifty`、
  `olditalic-a` の別名解決を追加。裸の `italic-a` は
  スタイル名とも衝突するため意図的に入れて
  いない。post名 `u10920`（Noto Sans Lydian）と
  `u10300`/`u10301`（Noto Sans Old Italic）がそのまま
  解決することは実測済み。

## テスト

- 新規 `test_compiler155_realuse_a.py`: **68/68 PASS**
  （実フォント3件、ヒープソート独立照合、実使用
  3用途とバイト不変、post名の解決、診断53件）。
- 回帰確認: `test_compiler154_realuse_a.py` 61/61 PASS、
  `test_compiler153_realuse_a.py` 78/78 PASS、
  `test_compiler152_realuse_a.py` 68/68 PASS
  （セレクタの文字体系限定の影響範囲）。

## 残り・申し送り

- 実バグ（意味論）は踏んでいない。仕様判断・受理範囲
  変更が要る申し送りは新たに発生していない。
- 未検証: 生成フォントの実ラスタライザ描画、
  ヒープソートの prep バイトコードを実インタプリタで
  実行した結果（独立Python照合と生成バイト不変まで）。
  未ヒンティング書体への keep-append で cvt が新規
  作成される形は Noto Sans Lydian で実測したが、
  他の未ヒンティング書体・他ラスタライザでの描画は
  未検証。TH071 のリュディア文字 post名は Noto Sans
  Lydian、古イタリック文字 post名は Noto Sans Old
  Italic で実測した形で、他フォントでは post名が
  異なることがある。`A`/`EN` 単独（同行に
  リュディア文字も古イタリック文字もチェロキー文字も
  無い）は raw_pt の一般案内に戻る。
- 編集は `diag_catalog.py`（自分の追加箇所のみ、
  追加178行・既存行の変更2行）、新規テスト、本報告
  のみ。他系統ファイルには触っていない。統合回帰
  全体・ZIP・pushは統合担当に委ねる。
