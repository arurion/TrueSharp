# compiler169 系統A 実使用検証（保守モード）

beta2保守モード。能動的FAIL掘り（K08感度・敵対的
オブジェクト上書き）は行っていない。必須3用途を
compiler130〜168とは別の実例で実行した（篩・
Brainfuck・ライフゲーム・Rule110・LEB128・UTF-8・
Hamming・トポロジカルソート・LIS・最大フロー等は
既出のため、reports／realuseテストをgrepして
未使用を確認した Bellman-Ford法を採用）。意味論
バグは踏まず、修正は全て `diag_catalog.py` の診断
表示・具体策のみ（意味論・受理範囲・診断コード・
終了コード不変）。版番号は7.1.0-beta2のまま上げて
いない。GA・凍結・完了宣言ではない。

## 実使用3用途

1. チューリング完全で遊ぶ: Bellman-Ford法による
   単一始点最短路。5頂点・10辺の有向グラフ
   （重み 6/7/8/5/-4/-3/9/-2/2/7、負の辺を含む）
   の辺の始点・終点・重みを tape<int, 10>、距離を
   tape<int, 5> で持ち、全辺を頂点数-1=4回緩和し、
   さらにもう1回走査して負閉路の有無を判定した。
   距離 0/2/7/4/-2・緩和7回・辺走査40回・重み付き
   チェックサム31・負閉路なしを、独立Python
   Bellman-Ford実装と全単純路の総当たり列挙の
   両方で照合した（while ループ・再帰なし）。
   輪郭は Liberation Mono Regular
   （LiberationMono-Regular.ttf、UPEM 2048）の V
   （1輪郭、realuseテストで未使用のグリフ）を借用
   し、終点距離+4で変位。生成グリフは
   .notdef/V/space、Vの命令104バイト、prep 1223
   バイト、生成2300バイト。この書体ファイル自体は
   compiler141・163〜168等で使用済みだが、この
   マシンで Standalone輪郭借用に使えるUPEM 2048
   書体は compiler130〜168で全て使用済みのため、
   未使用のグリフ・役割で再利用した（正直に残す）。
2. ヒンティングを楽にする: Noto Sans Batak
   Regular（UPEM 1000、66グリフ。cvt・fpgm・
   prep・命令が当初一切無い未ヒンティング書体）の
   ᯀ ᯂ ᯇ ᯅ（a/ha/pa/ba、輪郭1/1/1/2、命令は当初
   すべて0バイト）。ᯀ に ppem帯（9..13 / 14..24）、
   ᯂ にステムトークン 65.funits
   （VerticalPair.Leftmost.Width）。Modify
   keep-appendで4文字の命令が 169/76/55/61 バイトに
   なり、cvt が [65] のみで新規作成され、fpgm・
   prep は無いまま、グリフ数66不変、生成15484
   バイトであることを実測した。この書体ファイルは
   compiler130〜168のテスト・報告で未使用である
   ことを照合した。
3. 既存フォント改造: Noto Sans Ol Chiki Regular
   （UPEM 1000、55グリフ。cvt・fpgm・prep ありの
   既ヒンティング書体）の ᱚ（uni1C5A、letter la、
   2輪郭、命令70→131バイト）と ᱜ（uni1C5C、
   letter ag、1輪郭、80→135バイト）を
   keep-append。グリフ数55不変、cvt 不変、生成
   15232バイトであることを実測した。この書体
   ファイルもcompiler130〜168で未使用であることを
   照合した。

実フォント3件はいずれも `fc-list` で実在確認した
（Liberation Mono、Noto Sans Batak、Noto Sans
Ol Chiki）。Batak文字・Ol Chiki文字（UPEM 1000）は
Standalone の輪郭借用には使えず（UPEM 2048
固定）、セレクタ・グリフ名の診断プローブにのみ
使った。

正常入力の生成バイトは編集前ベースラインと
SHA-256一致:

- Bellman-Ford: `279853947415bc6d9790ff3d5be3b9014ef5c028f82e47c14c5f35fc86a54a79`
- Batak文字: `7c05957fc3ea1f2b183f49b017d86c0a21a47202b0572bd4019275f646bd351f`
- Modify: `44240300aabbf93237a8ebaa8bbdd8cba41633212227af552c73fc49a14555ed`

## 踏んだ摩擦と修正（diag_catalog.py のみ）

- TH001: `bellman_ford x;` / `shortest_path x;` /
  `negative_cycle x;` / `relaxation x;` /
  `distances x;` / `edge_weight x;` /
  `weighted_graph x;` 宣言が素だった
  （`distance`/`graph`/`predecessor` は Floyd／LIS
  文脈で説明済み）。最短路型自体が無く、距離・辺の
  始点・終点・重みは tape の要素の int、負閉路の
  有無・緩和回数は int 変数である旨を案内。
- TH051: `var x: bellman_ford` 等（bellman_ford/
  shortest_path/negative_cycle/weight）が素だった。
  上記と同様に案内し、誤誘導の「もしかして」が出
  ないことをテストで固定した。
- TH057: `bellman_ford(1)` / `relax_edges(1)` /
  `negative_cycle(1)` / `dijkstra(1)` が素だった
  （`shortest_path`/`relax` は Floyd 文脈で説明
  済みのため対象外）。全辺を頂点数-1回緩和し、
  もう1回緩和できれば負閉路、負の辺があるとき
  Dijkstra 法は使えない旨を案内。
- TH059: `dist.distances` / `dist.negative_cycle` /
  `dist.shortest_path` / `dist.relax` が素だった
  （`.dist`/`.distance`/`.weight`/`.predecessor` は
  Floyd／編集距離／ナップサック／LIS文脈で既に
  説明済みのため対象外）。距離・辺の端点・重みは
  要素そのもの、負閉路の有無・緩和回数は int 変数
  である旨を案内（入口の正規表現の選択肢へも新
  フィールド名を追加。tape宣言がある場合だけに
  限定）。
- TH004: `Batak`/`A`/`Ha`/`Ba`/`Pa`/`Na`/`Wa`/
  `Ga`/`Ja`/`Da`/`Ra`/`Ma`/`Ta`/`Sa`/`Ya`/`Nga`/
  `La`/`Nya`/`Ca`/`Nda`/`Mba`/`I`/`U`/
  `Simalungun`/`Mandailing`/`Karo`/`Pakpak`/
  `VowelSign`/`Pangolat`/`Bindu` と `OlChiki`/
  `Ol`/`Chiki`/`La`/`Ag`/`Ang`/`Al`/`Laa`/`Aak`/
  `Aaj`/`Aam`/`Aaw`/`Li`/`Is`/`Ih`/`Iny`/`Ir`/
  `Lu`/`Uc`/`Ud`/`Unn`/`Uy`/`Le`/`Ep`/`Edd`/`En`/
  `Err`/`Lo`/`Ott`/`Ob`/`Ov`/`Oh`/`Digit`/`Zero`/
  `One`/`Mucaad`/`Ttuddag` が一般案内へ落ちていた。
  どちらの文字も文字名では選べず字形は輪郭の
  集まりである旨を案内。一般名は同行にその文字
  体系のグリフがある場合だけに限定した（`La`/`A`
  等は他文字体系名とも衝突するため同行のグリフ
  範囲で振り分け、Rejang文字行での `La` 案内、
  チェロキー文字行での `A` 案内は不変であることを
  テストで固定した）。なお `At` は既存の具体策
  （記号の各部は独立した輪郭）が先に当たるため
  今回の固定対象には入れていない。
- TH071: `batak-a`〜`batak-symbol-bindu-pangolat`
  （字母・母音記号・子音記号・pangolat・bindu等
  56件）と `ol-chiki-digit-zero`〜
  `ol-chiki-punctuation-double-mucaad`（数字・字母・
  ttuddag・mucaad等48件）の別名解決を追加
  （計104件）。裸の文字名は他文字体系名や英単語と
  も衝突するため意図的に入れていない。post名
  `uni1BC0`/`uni1BC2`/`uni1BC7`/`uni1BC5`
  （Noto Sans Batak）と `uni1C5A`/`uni1C5C`
  （Noto Sans Ol Chiki）がそのまま解決することは
  実測済み。なお `batak-virama`（Batakに virama
  という名の文字は無く pangolat が相当）、
  `ol-chiki-zero`、`olchiki-la` の別名は追加して
  いない。

## テスト

- 新規 `test_compiler169_realuse_a.py`: **121/121
  PASS**（exit 0。実フォント3件、Bellman-Ford独立
  照合、実使用3用途とバイト不変、post名の解決、
  診断106件）。初回実行はテスト側の Unicode
  エスケープ二重化で28/118だったが、テストを直し
  て再実行し、最後に既存具体策が当たる `At` を
  固定対象から外して121/121を確認した（自分の
  diag変更起因ではない）。
- 回帰確認: `test_compiler168_realuse_a.py`
  113/113 PASS（最大フロー・Rejang/Vai案内の影響
  範囲）、`test_compiler158_realuse_a.py` 77/77
  PASS（Floyd の `shortest_path`/`relax` 案内と
  TH059入口変更の影響範囲。並列実行時の初回は
  並行編集の窓で rc=2 だったが、単独再実行で
  77/77を確認した）。
- 既存テストのピン更新は不要だった。

## 残り・申し送り

- 実バグ（意味論）は踏んでいない。仕様判断・受理
  範囲変更が要る申し送りは新たに発生していない。
  `.distance`/`.weight`/`.predecessor` の具体策は
  編集距離／ナップサック／LIS文脈のままで、
  Bellman-Ford文脈ではやや的外れだが、文脈を
  区別できないため今回は触っていない。
  `.distances`/`.negative_cycle` 等の具体策は
  最短路文脈で追加したため、他文脈でも同じ案内が
  出る（内容は距離・辺を tape 要素と int 変数で
  持つ旨で、文脈によらず誤りではない）。
- 未検証: 生成フォントの実ラスタライザ描画、
  Bellman-Fordの prep バイトコードを実インタ
  プリタで実行した結果（独立Python照合と生成
  バイト不変まで）。未ヒンティング書体への
  keep-append で cvt が新規作成される形は Noto
  Sans Batak で実測したが、他の未ヒンティング
  書体・他ラスタライザでの描画は未検証。TH071 の
  Batak文字・Ol Chiki文字 post名はそれぞれ Noto
  Sans Batak / Noto Sans Ol Chiki で実測した形で、
  他フォントでは post名が異なることがある。
  `batak-virama`/`ol-chiki-zero`/`olchiki-la` の
  別名は未追加。`La`/`A` 単独（同行にどの文字
  体系のグリフも無い）は従来案内に戻る。
- Standalone輪郭借用に使えるUPEM 2048書体はこの
  マシンでは compiler130〜168 で全て使用済みの
  ため、今回は Liberation Mono Regular の未使用
  グリフ・役割で再利用した。次弾以降も同様の
  再利用になるか、新しい実フォントの入手が要るか
  は判断待ち。
- 編集は `diag_catalog.py`（自分の追加箇所のみ、
  追記中心。既存行の変更は TH059 入口正規表現の
  選択肢追加と TH071 別名表の末尾のみ）、新規
  テスト、本報告のみ。examples/・docs/・
  truesharp.py・CLIヒント表など他系統ファイル
  には触っていない。ただし `diag_catalog.py` は
  並行系統も編集中で（作業中に md5 が変わった）、
  統合時に競合確認が要る（自分の追加は TH004
  Batak/Ol Chikiブロック、TH059・TH001・TH057・
  TH051 の Bellman-Ford案内、TH071 別名104件）。
  統合回帰全体・ZIP・pushは統合担当に委ねる。
