# compiler170 系統A 実使用検証（保守モード）

beta2保守モード。能動的FAIL掘り（K08感度・敵対的
オブジェクト上書き）は行っていない。必須3用途を
compiler130〜169とは別の実例で実行した（篩・
Brainfuck・ライフゲーム・Rule110・LEB128・UTF-8・
Hamming・トポロジカルソート・LIS・最大フロー・
Bellman-Ford等は既出のため、reports／realuseテストを
grepして未使用を確認した Viterbi法を採用）。意味論
バグは踏まず、修正は全て `diag_catalog.py` の診断
表示・具体策のみ（意味論・受理範囲・診断コード・
終了コード不変）。版番号は7.1.0-beta2のまま上げて
いない。GA・凍結・完了宣言ではない。

## 実使用3用途

1. チューリング完全で遊ぶ: Viterbi法による隠れ
   マルコフモデルの復号。3状態・6観測（観測列
   0/1/2/1/0/2）、初期・遷移・出力スコア（対数
   確率の整数化）を tape<int, 3>／tape<int, 9>、
   dp表・逆ポインタを tape<int, 18> で持ち、各時刻・
   状態で前状態の最大を取って末尾から逆ポインタを
   たどった。最良スコア-32・状態列0/1/1/1/0/2・
   重み付きチェックサム21を、独立Python Viterbi
   実装と全3^6経路の総当たり列挙の両方で照合した
   （while ループ・再帰なし。なおスコア-32の最適
   経路は5本あり、DPの同点処理（先勝ち）で得た
   上記経路がその1本であることを総当たりで確認
   した）。輪郭は Liberation Mono Regular
   （LiberationMono-Regular.ttf、UPEM 2048）の F
   （1輪郭、realuseテストで未使用のグリフ）を借用
   し、チェックサム-18で変位。生成グリフは
   .notdef/F/space、Fの命令104バイト、prep 2039
   バイト、生成3240バイト。この書体ファイル自体は
   compiler141・163〜169等で使用済みだが、この
   マシンで Standalone輪郭借用に使えるUPEM 2048
   書体は compiler130〜169で全て使用済みのため、
   未使用のグリフ・役割で再利用した（正直に残す）。
2. ヒンティングを楽にする: Noto Sans Brahmi
   Regular（UPEM 1000、257グリフ。cvt・fpgm・
   prep・命令が当初一切無い未ヒンティング書体）の
   𑀅 𑀳 𑀏 𑀩（a/ha/e/ba、輪郭1/1/2/2、命令は当初
   すべて0バイト）。a に ppem帯（9..13 / 14..24）、
   ha にステムトークン 70.funits
   （VerticalPair.Leftmost.Width。同じステムを ka
   に置くと曖昧セレクタ TH067 で拒否されたため
   ha に置いた）。Modify keep-appendで4文字の
   命令が 169/76/61/61 バイトになり、cvt が [70]
   のみで新規作成され、fpgm・prep は無いまま、
   グリフ数257不変、生成42304バイトであることを
   実測した。この書体ファイルは compiler130〜169
   のテスト・報告で未使用であることを照合した。
3. 既存フォント改造: Noto Sans Osage Regular
   （UPEM 1000、82グリフ。cvt・fpgm・prep ありの
   既ヒンティング書体）の 𐒰（u104B0、capital a、
   1輪郭、命令33→88バイト）と 𐒹（u104B9、
   capital ha、1輪郭、78→133バイト）を
   keep-append。グリフ数82不変、cvt 不変、生成
   21068バイトであることを実測した。この書体
   ファイルもcompiler130〜169で未使用であることを
   照合した。

実フォント3件はいずれも `fc-list` で実在確認した
（Liberation Mono、Noto Sans Brahmi、Noto Sans
Osage）。Brahmi文字・Osage文字（UPEM 1000）は
Standalone の輪郭借用には使えず（UPEM 2048
固定）、セレクタ・グリフ名の診断プローブにのみ
使った。なお診断プローブの輪郭入力には、従来弾が
使った IPA P Gothic がこのマシンに無いため
Liberation Mono Regular を使った。

正常入力の生成バイトは編集前ベースラインと
SHA-256一致:

- Viterbi: `b7d3b540a0180d17bde96aa6bf5a66cce9386757ea8cf1ac372e0f909a776796`
- Brahmi文字: `891cf21904c6885040bf637d3c3dae4cb7327880ac758a1d3e10c5295446c76f`
- Modify: `e3c814bdf9895a4e3cf16ba8fb6dacbfa65df3dd08decb6a2fa4e2cf343e3792`

## 踏んだ摩擦と修正（diag_catalog.py のみ）

- TH001: `viterbi x;` / `hmm x;` /
  `hidden_markov x;` / `markov_chain x;` /
  `emission x;` / `transition x;` /
  `observation x;` / `state_sequence x;` /
  `backpointer x;` / `trellis x;` 宣言が素だった。
  隠れマルコフ型自体が無く、初期・遷移・出力
  スコア・観測列・dp表・逆ポインタ・状態列は
  tape の要素の int、最良の状態・スコアは int
  変数である旨を案内。
- TH051: `var x: viterbi` 等（viterbi/hmm/
  emission/transition/observation/probability/
  log_probability）が素だった（`state` はシャッフル
  文脈で説明済みのため対象外）。上記と同様に
  案内し、誤誘導の「もしかして」が出ないことを
  テストで固定した。
- TH057: `viterbi(1)` / `forward_backward(1)` /
  `baum_welch(1)` / `most_likely_path(1)` が素
  だった（`decode` は Huffman 文脈で説明済みの
  ため対象外）。各時刻・状態で前状態の最大を取り、
  逆ポインタをたどる旨、確率の積は対数スコアの
  和に整数化する旨を案内。
- TH059: `dp.viterbi` / `dp.emission` /
  `dp.transition` / `dp.observation(s)` /
  `dp.backpointer(s)` / `dp.state_sequence` /
  `dp.trellis` / `dp.log_probability` /
  `dp.states` が素だった（`.path` は Floyd 文脈で
  既に説明済みのため対象外）。スコア・観測列・
  dp表・逆ポインタ・状態列は要素そのもの、最良の
  状態・スコアは int 変数である旨を案内（入口の
  正規表現の選択肢へも新フィールド名を追加。
  tape宣言がある場合だけに限定）。
- TH004: `Brahmi`/`Ka`/`Kha`/`Ga`/`Gha`/`Nga`/
  `Ca`/`Cha`/`Ja`/`Jha`/`Nya`/`Tta`/`Ttha`/
  `Dda`/`Ddha`/`Nna`/`Ta`/`Tha`/`Da`/`Dha`/
  `Na`/`Pa`/`Pha`/`Ba`/`Bha`/`Ma`/`Ya`/`Ra`/
  `La`/`Va`/`Sha`/`Ssa`/`Sa`/`Ha`/`Lla`/`Aa`/
  `Ai`/`Au`/`Virama`/`Danda`/`Candrabindu`/
  `Anusvara`/`Visarga`/`Vocalic`/`Digit` と
  `Osage`/`Capital`/`Small`/`Ai`/`Ain`/`Ah`/
  `Bra`/`Cha`/`Ehcha`/`Ein`/`Ha`/`Hya`/`Ka`/
  `Ehka`/`Kya`/`La`/`Ma`/`Na`/`Oin`/`Pa`/
  `Ehpa`/`Sa`/`Sha`/`Ta`/`Ehta`/`Tsa`/`Ehtsa`/
  `Tsha`/`Dha`/`Wa`/`Kha`/`Gha`/`Za`/`Zha` が
  一般案内へ落ちていた（`Capital` は `CapHeight`
  への誤誘導「もしかして」まで出ていた）。どちら
  の文字も文字名では選べず字形は輪郭の集まりで
  ある旨を案内。一般名は同行にその文字体系の
  グリフがある場合だけに限定した（`Ha`/`La` 等は
  他文字体系名とも衝突するため同行のグリフ範囲
  で振り分け、Batak文字行での `Ha` 案内、Rejang
  文字行での `La` 案内、チェロキー文字行での
  `A` 案内は不変であることをテストで固定した）。
- TH071: `brahmi-candrabindu`〜
  `brahmi-digit-nine`（字母・母音記号・virama・
  danda・数字等80件）と `osage-capital-a`〜
  `osage-small-zha`（大文字・小文字68件）の別名
  解決を追加（計148件）。裸の文字名は他文字体系名
  や英単語とも衝突するため意図的に入れていない。
  post名 `brm_A`/`brm_HA`/`brm_E`/`brm_BA`
  （Noto Sans Brahmi）と `u104B0`/`u104B9`
  （Noto Sans Osage）がそのまま解決することは
  実測済み。なお `osage-a`（大文字・小文字の
  区別が要る）、`brahmi-letter-a` の別名は追加
  していない。

## テスト

- 新規 `test_compiler170_realuse_a.py`: **140/140
  PASS**（exit 0。実フォント3件、Viterbi独立
  照合、実使用3用途とバイト不変、post名の解決、
  診断125件）。初回実行はテスト側の総当たり
  照合が最適経路の一意性を仮定して139/140
  だったが、最適経路が5本あることを確認して
  テストを直し、140/140を確認した（自分の
  diag変更起因ではない）。
- 回帰確認: 共有名の振り分け（Batak `Ha`・
  Rejang `La`・チェロキー `A`）は新規テスト内で
  固定し、Bellman-Ford の TH001 案内と Batak の
  TH071 別名解決が不変であることを直接プローブ
  で確認した。`test_compiler168/169_realuse_a.py`
  は診断プローブの輪郭入力 IPA P Gothic がこの
  マシンに無く、そのままでは環境起因で落ちる
  ため未実行（統合担当の環境で要確認）。
- 既存テストのピン更新は不要だった。

## 残り・申し送り

- 実バグ（意味論）は踏んでいない。仕様判断・受理
  範囲変更が要る申し送りは新たに発生していない。
  `.path` の具体策は Floyd 文脈のままで、Viterbi
  文脈ではやや的外れだが、文脈を区別できない
  ため今回は触っていない。`.emission`/
  `.transition` 等の具体策は隠れマルコフ文脈で
  追加したため、他文脈でも同じ案内が出る（内容は
  スコア・観測列を tape 要素と int 変数で持つ旨
  で、文脈によらず誤りではない）。ka へのステム
  拘束が TH067 で拒否される件は、曖昧セレクタの
  既存診断どおりで、今回は ha で回避した。
- 未検証: 生成フォントの実ラスタライザ描画、
  Viterbiの prep バイトコードを実インタプリタで
  実行した結果（独立Python照合と生成バイト不変
  まで）。未ヒンティング書体への keep-append で
  cvt が新規作成される形は Noto Sans Brahmi で
  実測したが、他の未ヒンティング書体・他ラスタ
  ライザでの描画は未検証。TH071 の Brahmi文字・
  Osage文字 post名はそれぞれ Noto Sans Brahmi /
  Noto Sans Osage で実測した形で、他フォントでは
  post名が異なることがある。`osage-a`/
  `brahmi-letter-a` の別名は未追加。`Ha`/`La`
  単独（同行にどの文字体系のグリフも無い）は
  従来案内に戻る。
- Standalone輪郭借用に使えるUPEM 2048書体はこの
  マシンでは compiler130〜169 で全て使用済みの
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
  並行系統も編集中の可能性があるため、統合時に
  競合確認が要る（自分の追加は TH004 Brahmi/
  Osageブロック、TH059・TH001・TH057・TH051 の
  Viterbi案内、TH071 別名148件）。
  統合回帰全体・ZIP・pushは統合担当に委ねる。
