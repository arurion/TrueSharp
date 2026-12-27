# compiler142 系統A 実使用検証（保守モード）

beta2保守モード。能動的FAIL掘り（K08感度・敵対的
オブジェクト上書き）は行っていない。必須3用途を
compiler130〜141とは別の実例・実フォントで実行した。
意味論バグは踏まず、修正は全て `diag_catalog.py` の
診断表示・具体策のみ（意味論・受理範囲・診断コード・
終了コード不変）。版番号は上げていない。GA宣言なし。

## 実使用3用途

1. チューリング完全で遊ぶ: Dijkstra法（6ノード、辺
   0-1:7 0-2:9 0-5:14 1-2:10 1-3:15 2-3:11 2-5:2
   3-4:6 4-5:9。最短距離 [0,7,9,20,20,11]・合計67を
   独立Pythonシミュレーションで照合。優先度キューは
   無く未確定ノードを走査）。輪郭は eufm10 の D を借用し、
   ノード3の距離で変位。
2. ヒンティングを楽にする: Liberation Sans Regular の
   @ # + ~（輪郭2/2/1/1）。# と + にステムトークン
   280.funits（# は VerticalPair.Leftmost.Width、
   + は HorizontalBar.Middle.Height）、@ に ppem帯
   （9..13 / 14..24）。
3. 既存フォント改造: Noto Sans Bold（UPEM 1000、
   3,317グリフ）の ©（copyright、3輪郭）と
   ®（registered、4輪郭）を keep-append。両グリフの
   命令列が伸び、グリフ数と fpgm長は不変であることを
   実測した。Noto系は UPEM 1000 のため輪郭借用
   （Standalone、UPEM 2048固定）には使えず、Modify側で
   使用した。

正常入力の生成バイトは編集前ベースラインとSHA-256一致:

- Dijkstra: `624630d1b7ae0c0bc931f341a5fb04d91e511ec5243f32544dd393f9a688cfca`
- @#+~: `adc7178a5a218a88e730e26e79e0ce9c245d9fb4f0e6370a58dc82ed1ec877ef`
- Modify: `9866d2326865248d0aa1f2f0a26a71fa3b7b4c18d6f5c1d2d5a1837794be1798`

## 踏んだ摩擦と修正（diag_catalog.py のみ）

- TH010: `inf`/`Infinity`/`INF`/`INT_MAX`/`MAX_INT` が
  素の未定義変数だった。無限大・定数は無く、番兵は
  十分大きい通常の整数（例: 999）で表す旨を案内。
  裸の `Inner`/`Outer` も素だったため、内側・外側も
  独立した輪郭である旨を案内。
- TH057: `argmin`/`argmax`、`priority_queue`/`heapq`/
  `heappush`/`heappop` が素だった。走査ループで最小と
  添字を保持する形、集合は tape 要素の 0/1 と案内。
- TH027/TH059: 訪問済み集合の `data.add(1);` が素、
  `data.has(1)`/`data.includes(1)` が素だった。
  0/1要素・検索ループを案内（式形の `.add()` も同様）。
- TH001: `var dist: int[6];`、`tape<int, 6, 6> adj;`、
  `tape<int[6]> adj;`、prep内の `list<int>`/`set<int>`/
  `vector<int>`/`array<int, 6>`（行頭形のみ説明済み）、
  タプル代入 `(u, v) = (v, u);` が素だった。tapeへの
  平坦化・一時変数経由の交換を案内。既存の
  「配列型は tape だけです」の文面は維持した。
- TH004: `AtSign`/`At`/`Hash`/`NumberSign`/`Pound`/
  `Tilde`/`Wave`/`Squiggle`/`HashBar`/`SlantedBar`、
  `Copyright`/`Registered`/`OuterRing`/`InnerContour`/
  `OuterContour`/`InnerLetter`/`LetterC`/`LetterR`/
  `EnclosingCircle`/`CircledLetter` が raw_pt 案内へ
  落ちていた（`Copyright` は CapHeight への
  did-you-mean で誤誘導）。輪郭・VerticalPair・
  HorizontalBar.Middle へ案内。
- TH014: `CenterHorizontally`/`CenterVertically`/
  `CenterInAdvance`/`AlignCenter`/`Center` が素だった。
  中央寄せ拘束は無く、向かい合う辺の個別拘束＋
  ShiftX/ShiftY、送り幅は metrics の advance と案内。
- TH071: `at-sign`/`at_sign`/`atsign`、`hash`/
  `number-sign`、`plus-sign`、`tilde-sign`、
  `copyright-sign`/`copy`/`(c)`/`circled-c`、
  `registered-sign`/`reg`/`(r)`/`circled-r`、
  `trade-mark`/`trademark-sign`/`(tm)`/`tm` の
  別名解決を追加。post名 `at`/`numbersign`/`plus`/
  `asciitilde` がそのまま解決することは実測済み。

## テスト

- 新規 `test_compiler142_realuse_a.py`: **44/44 PASS**
  （実フォント3件、Dijkstraシミュレーション、実使用
  3用途とバイト不変、post名の解決、診断30件）。
- 回帰確認: `test_compiler141_realuse_a.py` 44/44 PASS、
  `test_compiler140_realuse_a.py` 47/47 PASS、
  `test_compiler137_realuse_a.py` 61/61 PASS
  （Array型案内の文面維持を含む）。

## 残り・申し送り

- 実バグ（意味論）は踏んでいない。
- 編集は `diag_catalog.py`、新規テスト、本報告のみ。
  他系統ファイルには触っていない。統合回帰全体・ZIP・
  pushは統合担当に委ねる。
