# compiler176 系統A 実使用検証（保守モード）

beta2保守モード。能動的FAIL掘り（K08感度・敵対的
オブジェクト上書き）は行っていない。必須3用途を
compiler130〜175とは別の実例で実行した（篩・
Brainfuck・ライフゲーム・Rule110・LEB128・UTF-8・
Hamming・トポロジカルソート・LIS・最大フロー・
Bellman-Ford・Viterbi・A*・Manacher・Fenwick・
minimax・Tarjan等は既出のため、reports/compiler1*.md
と realuseテストを grep して未使用を確認した
Zアルゴリズムを採用。接尾辞配列・Miller-Rabin・
凸包・セグメント木・Suffix Automaton も同じ grep で
未使用を確認したが今回は使っていない）。意味論
バグは踏まず、修正は全て `diag_catalog.py` の
診断表示・具体策のみ（意味論・受理範囲・診断
コード・終了コード不変）。版番号は7.1.0-beta2の
まま上げていない。GA・凍結・完了宣言ではない。

## 実使用3用途

1. チューリング完全で遊ぶ: Zアルゴリズム。
   文字列 "aab#aabaabaaab"（パターン "aab"＋区切り
   ＋テキスト、a=1・b=2・#=0）を文字列 tape と
   Z配列 tape、各位置で Z-box の左端・右端・一致数・
   統計を int 変数で持ち、再帰なしの while ループで
   実行した（関数定義は fpgm 内だけのため）。
   i が Z-box 内なら z[i-l] を右端までで切り取って
   写し、接頭辞と一致する間伸ばす。結果は
   z [0,1,0,0,3,1,0,3,1,0,2,3,1,0]、パターン完全
   一致は位置4・7・11（テキスト内オフセット0・3・7）、
   z和15、重み付きz和127、最大3、最終Z-box [11,13]
   で、独立Pythonの位置ごとの素朴な最長共通接頭辞
   計算、重なりを許す部分文字列検索、および
   TrueSharpソースの逐語再現で照合した。輪郭は
   Liberation Mono Regular（LiberationMono-Regular.ttf、
   UPEM 2048）の Z（1輪郭、realuseテストで
   `glyph("Z")` が未使用のグリフ）を借用し、
   最大z-2で変位。生成グリフは .notdef/Z/space、
   Zの命令104バイト、prep 1029バイト、生成2104
   バイト。この書体ファイル自体は compiler141・
   163〜175等で使用済みだが、このマシンで
   Standalone輪郭借用に使えるUPEM 2048書体は
   compiler130〜175で全て使用済みのため、未使用の
   グリフ・役割で再利用した（正直に残す）。
2. ヒンティングを楽にする: Noto Sans Mayan
   Numerals Regular（UPEM 1000、25グリフ。cvt・
   fpgm・prep・命令が当初一切無い未ヒンティング
   書体）の数字ZERO・ONE・FIVE・TEN
   （輪郭6/1/1/2、命令は当初すべて0バイト）。
   ZERO に ppem帯（9..13 / 14..24）、ONE に
   ステムトークン80.funits
   （VerticalPair.Leftmost.Width）。Modify
   keep-appendで4文字の命令が 199/76/55/61 バイトに
   なり、cvt が [80] のみで新規作成され、fpgm・prep
   は無いまま、グリフ数25不変、生成5128バイトで
   あることを実測した。この書体ファイルは
   compiler130〜175のテスト・報告で未使用である
   ことを照合した（compiler175-a.md で未使用候補
   として名前だけ既出）。
3. 既存フォント改造: Noto Sans Indic Siyaq
   Numbers Regular（UPEM 1000、95グリフ。cvt・
   fpgm・prep ありの既ヒンティング書体）の数字ONE
   （one_siyaq、2輪郭、命令135→196バイト）と
   数字FIFTY（fifty_siyaq、3輪郭、56→123バイト）を
   keep-append。グリフ数95不変、cvt 不変
   （16件）、生成32700バイトであることを実測した。
   この書体ファイルも compiler130〜175で未使用で
   あることを照合した（同じく compiler175-a.md の
   候補名のみ既出）。

実フォント3件はいずれも実在確認した
（Liberation Mono、Noto Sans Mayan Numerals、
Noto Sans Indic Siyaq Numbers。fc-list でも確認）。
Mayan Numerals文字・Indic Siyaq Numbers文字
（UPEM 1000）は Standalone の輪郭借用には使えず
（UPEM 2048固定）、セレクタ・グリフ名の診断
プローブにのみ使った。診断プローブの輪郭入力には
Liberation Mono Regular を使った。

正常入力の生成バイトは編集前ベースラインと
SHA-256一致:

- Zアルゴリズム: `95eaf055763e462a90fb24536e05162aedfd3c5cd39b8227851fbcba4d8a0187`
- Mayan Numerals文字: `5a5d3b420a9b941a2b8a7eb4cecd3e38d03b5eec212e8ef400b36b59de7528d4`
- Modify: `48ef55b4b28fd81556e72eb000eecd1f1ad364861aece196837f8373d88cf10e`

## 踏んだ摩擦と修正（diag_catalog.py のみ）

いずれも新規関数 `_compiler176_realuse_a_hint`
（`contextual_hint` の冒頭から呼ぶ）と、その
`_C176_A_` 系の表として追加した。既存の分岐・
別名表には触っていない。

- TH001: `zalgorithm x;` / `z_algorithm x;` /
  `zarray x;` / `z_array x;` / `zbox x;` /
  `z_box x;` / `lcp x;` /
  `longest_common_prefix x;` / `prefix_match x;` /
  `pattern_matching x;` / `string_matching x;` /
  `zfunction x;` / `z_function x;` 宣言が素だった。
  Zアルゴリズム型自体が無く、文字列・Z配列は tape
  の要素の int、Z-box の左端・右端は int 変数で
  ある旨を案内。
- TH051: `var x: zalgorithm` 等（zalgorithm/
  z_algorithm/zarray/z_array/zbox/z_box/lcp/
  zfunction/z_function）が素だった。上記と同様に
  案内し、誤誘導の「もしかして」が出ないことを
  テストで固定した（`pattern` 型は既存案内がある
  ため対象外）。
- TH057: `zalgorithm(1)` / `z_algorithm(1)` /
  `z_array(1)` / `zarray(1)` / `lcp(1)` /
  `longest_common_prefix(1)` / `pattern_match(1)` /
  `find_pattern(1)` / `zbox(1)` / `compute_z(1)` /
  `z_function(1)` が素だった。Z-box 内では
  z[i-l] を切り取って写し、接頭辞と一致する間
  伸ばし、z[i] がパターン長と等しい位置が一致
  である旨を案内。
- TH059: `z.zalgorithm` / `z.z` / `z.zarray` /
  `z.z_array` / `z.zbox` / `z.z_box` / `z.lcp` /
  `z.match` / `z.matches` / `z.pattern` /
  `z.window` が素だった（`.prefix` は Fenwick
  文脈、`.text` は Base64 文脈、`.left`/`.right`
  は Huffman 文脈で説明済みのため対象外）。
  文字列・Z配列は要素そのもの、Z-box の左端・
  右端・一致数は int 変数である旨を案内
  （tape宣言がある場合だけに限定）。
- TH004: `Mayan`/`Numeral`/`Numerals`/`Zero`〜
  `Nineteen`/`Number`/`Digit` と
  `Indic`/`Siyaq`/`Number`/`Numbers`/`One`〜`Ten`/
  `Twenty`〜`Ninety`/`Hundred`/`Thousand`/`Lakh`/
  `Lakhan`/`Karor`/`Karoran`/`Prefixed`/
  `Placeholder`/`Fraction`/`Quarter`/`Half`/
  `Quarters`/`Rupee`/`Mark`/`Alternate` が一般
  案内（raw_pt）へ落ちていた（`Ten` は Tokens への
  「もしかして」まで出ていた）。どちらも数字名では
  選べず字形は輪郭の集まりである旨を案内。一般名は
  同行にその文字体系のグリフがある場合だけに
  限定した（`Mayan`/`Siyaq` のみ無条件。`Zero`/
  `Number`/`Ten` は Pahawh Hmong、`Mark`/
  `Alternate` は Syloti Nagri、`Digit`/`One` は
  Adlam とも共通のため同行のグリフ範囲で振り分け、
  Pahawh Hmong文字行での `Zero`/`Number`/`Ten`
  案内、Syloti Nagri文字行での `Mark`/`Alternate`
  案内、Adlam文字行での `Digit` 案内は不変である
  ことをテストで固定した）。
- TH071: `mayan-numeral-zero`〜
  `mayan-numeral-nineteen`（数字20件）と
  `indic-siyaq-number-one`〜
  `indic-siyaq-alternate-lakh-mark`
  （数字・分数・記号68件）の別名解決を追加
  （計88件、新規関数内の `_C176_A_ALIAS` 表）。
  裸の数字名は他文字体系名や英単語とも衝突する
  ため意図的に入れていない。post名
  `u1D2E0`/`u1D2E1`/`u1D2E5`/`u1D2EA`
  （Noto Sans Mayan Numerals）と
  `one_siyaq`/`fifty_siyaq`
  （Noto Sans Indic Siyaq Numbers）がそのまま
  解決することは実測済み。なお
  `indic-siyaq-lakh` / `siyaq-number-one` の別名は
  追加していない（Unicode名は
  `indic-siyaq-number-lakh`）。

## テスト

- 新規 `test_compiler176_realuse_a.py`: **143/143
  PASS**（exit 0。実フォント3件、Zアルゴリズム
  独立照合＋部分文字列検索＋逐語再現、実使用
  3用途とバイト不変、post名の解決、診断128件）。
- 回帰確認: 共有名の振り分け（Pahawh Hmong
  `Zero`/`Number`/`Ten`・Syloti Nagri
  `Mark`/`Alternate`・Adlam `Digit`、および
  `Zero`/`Number`/`Mark`/`Alternate`/`Digit` の
  新文脈）は新規テスト内で固定した。前弾
  `test_compiler175_realuse_a.py` の直接実行は
  統合担当の回帰に委ねる（共有名ピンは上記の
  通り新規テスト内でも確認）。
- 既存テストのピン更新は不要だった。

## 残り・申し送り

- 実バグ（意味論）は踏んでいない。仕様判断・
  受理範囲変更が要る申し送りは新たに発生して
  いない。`lcp` / `pattern` / `match` / `window`
  等の具体策は Zアルゴリズム文脈で追加したため、
  他文脈でも同じ案内が出る（内容は文字列・Z配列を
  tape 要素と int 変数で持つ旨で、文脈によらず
  誤りではない）。
- 未検証: 生成フォントの実ラスタライザ描画、
  Zアルゴリズムの prep バイトコードを実
  インタプリタで実行した結果（独立Python照合と
  生成バイト不変まで）。未ヒンティング書体への
  keep-append で cvt が新規作成される形は Noto
  Sans Mayan Numerals で実測したが、他の
  未ヒンティング書体・他ラスタライザでの描画は
  未検証。TH071 の Mayan Numerals文字・Indic
  Siyaq Numbers文字 post名はそれぞれ Noto Sans
  Mayan Numerals / Noto Sans Indic Siyaq Numbers
  で実測した形で、他フォントでは post名が異なる
  ことがある。`indic-siyaq-lakh` /
  `siyaq-number-one` の別名は未追加。`Zero`/
  `Number`/`Mark`/`Alternate`/`Digit` 単独
  （同行にどの文字体系のグリフも無い）は従来案内
  に戻る。Indic Siyaq Numbers はアラビア数字・
  ウルドゥー数字・複合グリフも含む書体だが、
  keep-appendしたのは Siyaq 数字2グリフのみで、
  複合グリフへの波及・実シェーパでの表示は
  未検証。Mayan Numerals は数字20文字のみの
  書体で、二十進の桁組み表示は未検証。
- Standalone輪郭借用に使えるUPEM 2048書体は
  このマシンでは compiler130〜175 で全て使用済み
  のため、今回は Liberation Mono Regular の
  未使用グリフ・役割で再利用した。次弾以降も
  同様の再利用になるか、新しい実フォントの
  入手が要るかは判断待ち。未使用の実フォント
  候補として Noto Serif Nyiakeng Puachue Hmong
  等が残っている（語・ファイルとも
  compiler130〜175のテスト・報告で未使用を grep
  確認済み。ただし `Hmong` 共有名の振り分けに
  注意）。未使用のアルゴリズム候補は接尾辞配列・
  Miller-Rabin決定的判定・凸包（Andrew法）・
  セグメント木・Suffix Automaton が残っている
  （同じ grep で未使用確認済み）。
- 編集は `diag_catalog.py`（自分の追加箇所のみ。
  新規関数 `_compiler176_realuse_a_hint` と
  `_C176_A_` 表の追加、`contextual_hint` 冒頭への
  呼び出し3行のみで、既存行の変更なし）、新規
  テスト、本報告のみ。examples/・docs/・
  truesharp.py・CLIヒント表など他系統ファイル
  には触っていない。ただし `diag_catalog.py` は
  並行系統も編集中のため、統合時に競合確認が
  要る（自分の追加は contextual_hint 直前の
  Zアルゴリズム／Mayan Numerals／Indic Siyaq
  Numbers ブロックと冒頭フック）。統合回帰全体・
  ZIP・pushは統合担当に委ねる。
