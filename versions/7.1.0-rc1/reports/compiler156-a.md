# compiler156 系統A 実使用検証（第百五十四弾・保守モード）

beta2保守モード。能動的FAIL掘り（K08感度・敵対的
オブジェクト上書き）は行っていない。必須3用途を
compiler130〜155とは別の実例で実行した。意味論バグは
踏まず、修正は全て `diag_catalog.py` の診断表示・
具体策のみ（意味論・受理範囲・診断コード・終了コード
不変）。版番号は上げていない。GA宣言なし。

## 実使用3用途

1. チューリング完全で遊ぶ: ボトムアップ・マージソート
   （区間幅を1/2/4/8と倍にし、補助 tape へ併合して
   書き戻す。再帰なし）で
   [38, 27, 43, 3, 9, 82, 10, 55, 21, 64] を
   [3, 9, 10, 21, 27, 38, 43, 55, 64, 82] へ並べ替え、
   比較26回・移動40回を独立Pythonシミュレーションで
   照合。輪郭は Liberation Serif Bold Italic
   （UPEM 2048）の M（1輪郭）を借用し、比較回数で
   変位。生成グリフは .notdef/M/space、Mの命令
   106バイト、prep 977バイト。この書体ファイル自体は
   使用済みで、Mの輪郭借用は初。
2. ヒンティングを楽にする: Noto Sans Ugaritic Regular
   （UPEM 1000、36グリフ。cvt・fpgm・命令が当初一切
   無い未ヒンティング書体）の 𐎀 𐎁 𐎂 𐎅
   （輪郭1/1/1/3、命令は当初すべて0バイト）。
   𐎀 に ppem帯（9..13 / 14..24）、𐎂 にステム
   トークン 75.funits（VerticalPair.Leftmost.Width）。
   Modify keep-append で4文字の命令が 169/55/92/67
   バイトになり、cvt が [75] のみで新規作成され、
   fpgm は無いままであることを実測した。この書体
   ファイルはこれまで未使用。
3. 既存フォント改造: Noto Sans Imperial Aramaic
   Regular（UPEM 1000、36グリフ。こちらも
   未ヒンティング）の 𐡀（u10840、命令0→55バイト）と
   𐡁（u10841、0→55バイト）を keep-append。
   グリフ数は不変で、cvt・fpgm は無いままであることを
   実測した。この書体ファイルもこれまで未使用。

実フォント3件はいずれも実在確認した（Liberation Serif
Bold Italic、Noto Sans Ugaritic、Noto Sans Imperial
Aramaic）。ウガリット文字・帝国アラム文字
（UPEM 1000）は Standalone の輪郭借用には使えず
（UPEM 2048固定）、セレクタ・グリフ名の診断プローブに
のみ使った。

正常入力の生成バイトは編集前ベースラインとSHA-256一致:

- マージソート: `9f873b992e119c4bc7013780bafb4a3f0db59cb93f078dff44181b789b89ccc1`
- ウガリット文字: `05b2562d16b175df890f35b1d6c12445c5cad111381d4b76b86af815a19b6aab`
- Modify: `84c6d39ea6d72de14a092f74f234760b47919b766a15698b6042cc6e948ca335`

## 踏んだ摩擦と修正（diag_catalog.py のみ）

- TH001: `mergesort m;` / `merge_sort m;` / `merge m;` /
  `auxiliary a;` / `buffer b;` / `run r;` /
  `stable_sort s;` / `msort m;` 宣言が素だった
  （`sort s;` は説明済み）。マージ・ソート・補助配列型
  自体が無く、対象列と補助配列は tape の要素、区間幅と
  lo/mid/hi は int 変数である旨を案内。
  `var x: mergesort` 等（TH051）も同様に案内。
- TH057: `mergesort(1)` / `merge_sort(1)` / `msort(1)` /
  `stable_sort(1)` / `split(1)` / `divide(1)` が素だった
  （`merge` はハフマン木構築として説明済みで、そのまま）。
  併合は幅を倍にしながら補助 tape へ、分割は添字計算で
  ある旨を案内。
- TH059: `a.merge` / `a.aux` / `a.buffer` / `a.run` /
  `a.mid` / `a.left_half` / `a.right_half` / `a.merged`
  が素だった。補助配列は別の tape、幅と境界は int 変数、
  左右の半分は添字範囲である旨を案内（入口の正規表現の
  選択肢へも新フィールド名を追加）。
- TH004: `Ugaritic`/`Alpa`/`Beta`/`Gamla`/`Kha`/`Delta`/
  `Ho`/`Wo`/`Zeta`/`Hota`/`Tet`/`Yod`/`Kaf`/`Shin`/
  `Lamda`/`Mem`/`Dhal`/`Nun`/`Zu`/`Samka`/`Ain`/`Pu`/
  `Sade`/`Qopa`/`Rasha`/`Ras`/`Thanna`/`Ghain`/`To`/`I`/
  `U`/`Ssu`/`WordDivider` と `ImperialAramaic`/`Aramaic`/
  `Aleph`/`Beth`/`Gimel`/`Daleth`/`He`/`Waw`/`Zayin`/
  `Heth`/`Teth`/`Yodh`/`Kaph`/`Lamedh`/`Mem`/`Nun`/
  `Samekh`/`Ayin`/`Pe`/`Sadhe`/`Qoph`/`Resh`/`Shin`/
  `Taw`/`SectionSign`/`NumberSign`/`NumberOne`/
  `NumberTen` が raw_pt 案内へ落ちていた。ウガリット
  文字・帝国アラム文字は文字名では選べず字形は輪郭の
  集まりである旨を案内。一般名は同行にその文字体系の
  グリフがある場合だけに限定した（`Shin`/`Mem`/`Nun` は
  両文字体系の文字名なので同行のグリフ範囲で振り分け、
  リュディア文字行での `A` 案内は不変であることを
  テストで固定した）。
- TH071: `ugaritic-alpa`〜`ugaritic-ssu`（全30文字）・
  `ugaritic-word-divider`・`ugaritic-letter-alpa`・裸の
  `alpa`/`gamla`/`qopa`/`thanna`、
  `imperial-aramaic-aleph`〜`imperial-aramaic-taw`
  （全22文字）・`imperial-aramaic-section-sign`・
  `-number-one`/`-number-ten`、`aramaic-aleph`/`-beth`/
  `-taw` の別名解決を追加。裸の `aleph` は IPA P Gothic
  の post 名としてそのまま解決し（実測）、裸の `beth` は
  ヘブライ文字名とも衝突するため、どちらも意図的に
  入れていない。post名 `u10380`（Noto Sans Ugaritic）と
  `u10840`/`u10841`（Noto Sans Imperial Aramaic）が
  そのまま解決することは実測済み。

## テスト

- 新規 `test_compiler156_realuse_a.py`: **76/76 PASS**
  （実フォント3件、マージソート独立照合、実使用
  3用途とバイト不変、post名の解決、診断61件）。
- 回帰確認: `test_compiler155_realuse_a.py` 68/68 PASS、
  `test_compiler150_realuse_a.py` 52/52 PASS
  （セレクタの文字体系限定と `merge` 既存案内の影響範囲）。

## 残り・申し送り

- 実バグ（意味論）は踏んでいない。仕様判断・受理範囲
  変更が要る申し送りは新たに発生していない。
  `merge(1)` の具体策はハフマン木構築の文脈のままで、
  マージソート文脈ではやや的外れだが、文脈を区別
  できないため今回は触っていない。
- 未検証: 生成フォントの実ラスタライザ描画、
  マージソートの prep バイトコードを実インタプリタで
  実行した結果（独立Python照合と生成バイト不変まで）。
  未ヒンティング書体への keep-append で cvt が新規
  作成される形は Noto Sans Ugaritic で実測したが、
  他の未ヒンティング書体・他ラスタライザでの描画は
  未検証。TH071 のウガリット文字 post名は Noto Sans
  Ugaritic、帝国アラム文字 post名は Noto Sans Imperial
  Aramaic で実測した形で、他フォントでは post名が
  異なることがある。`Shin`/`Mem`/`Nun` 単独（同行に
  ウガリット文字も帝国アラム文字も無い）は raw_pt の
  一般案内に戻る。
- 編集は `diag_catalog.py`（自分の追加箇所のみ、
  追加267行・既存行の変更2行）、新規テスト、本報告
  のみ。examples/・docs/・CLIヒント表など他系統
  ファイルには触っていない。統合回帰全体・ZIP・pushは
  統合担当に委ねる。
