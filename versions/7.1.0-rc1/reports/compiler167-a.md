# compiler167 系統A 実使用検証（保守モード）

beta2保守モード。能動的FAIL掘り（K08感度・敵対的
オブジェクト上書き）は行っていない。必須3用途を
compiler130〜166とは別の実例で実行した（篩・
Brainfuck・ライフゲーム・Rule110・LEB128・UTF-8・
Hamming・トポロジカルソート等は既出のため未使用の
最長増加部分列を採用）。意味論バグは踏まず、修正は
全て `diag_catalog.py` の診断表示・具体策のみ
（意味論・受理範囲・診断コード・終了コード不変）。
版番号は7.1.0-beta2のまま上げていない。GA・凍結・
完了宣言ではない。

## 実使用3用途

1. チューリング完全で遊ぶ: 最長増加部分列（LIS）の
   O(n^2) DP。列 [0, 8, 4, 12, 2, 10, 6, 14, 1, 9,
   5, 13, 3, 11, 7, 15] を tape<int, 16>、dp表と
   前任者を各 tape<int, 16> で持ち、二重 while で
   a[j] < a[i] かつ dp[j] + 1 > dp[i] のとき更新し、
   前任者をたどって復元した。長さ6・部分列
   [0, 4, 6, 9, 13, 15]・重み付きチェックサム217・
   比較120回・更新36回・dp合計52を独立Python DP
   実装で照合し、長さは patience sorting（bisect）
   でも6であること、部分列が狭義増加で元の列の
   部分列であることも照合した（while ループ・
   再帰なし）。輪郭は Liberation Mono Regular
   （LiberationMono-Regular.ttf、UPEM 2048）の $
   （3輪郭）を借用し、チェックサムで変位。生成
   グリフは .notdef/$/space、$の命令122バイト、
   prep 1174バイト、生成5404バイト。この書体
   ファイル自体はcompiler141でヒンティング用途
   （括弧）、compiler163でLEB128用途（@）、
   compiler164でUTF-8用途（#）、compiler165で
   Hamming用途（?）、compiler166でトポロジカル
   ソート用途（!）に使用済みだが、このマシンで
   Standalone輪郭借用に使えるUPEM 2048書体は
   compiler130〜166で全て使用済みのため、未使用の
   グリフ・役割で再利用した（正直に残す）。
2. ヒンティングを楽にする: Noto Sans Tagbanwa
   Regular（UPEM 1000、29グリフ。cvt・fpgm・
   prep・命令が当初一切無い未ヒンティング書体）の
   ᝠ ᝪ ᝢ ᝣ（a/ba/u/ka、輪郭1/2/1/1、命令は当初
   すべて0バイト）。ᝠ に ppem帯（9..13 / 14..24）、
   ᝪ にステムトークン 70.funits
   （VerticalPair.Leftmost.Width）。Modify
   keep-appendで4文字の命令が 169/82/55/55 バイトに
   なり、cvt が [70] のみで新規作成され、fpgm・
   prep は無いまま、グリフ数29不変、生成6600
   バイトであることを実測した。この書体ファイルは
   compiler130〜166のテスト・報告で未使用である
   ことを照合した。なお ᝡ（i、2輪郭）は
   Contour[1].Extremes.Bottom で TH002
   UnresolvedDoF となり、ステム対象は ᝪ へ変えた
   （compiler166のTagalog iと同型。意味論バグでは
   なく字形側の拘束不足として記録する）。
3. 既存フォント改造: Noto Sans Tai Viet Regular
   （UPEM 1000、83グリフ。cvt・fpgm・prep ありの
   既ヒンティング書体）の ꪀ（uniAA80、letter low
   ko、1輪郭、命令36→91バイト）と ꪁ（uniAA81、
   letter high ko、2輪郭、39→100バイト）を
   keep-append。グリフ数83不変、cvt 不変、生成
   31012バイトであることを実測した。この書体
   ファイルもcompiler130〜166で未使用であることを
   照合した。

実フォント3件はいずれも `fc-list` で実在確認した
（Liberation Mono、Noto Sans Tagbanwa、Noto Sans
Tai Viet）。Tagbanwa文字・Tai Viet文字（UPEM 1000）
は Standalone の輪郭借用には使えず（UPEM 2048
固定）、セレクタ・グリフ名の診断プローブにのみ
使った。

正常入力の生成バイトは編集前ベースラインと
SHA-256一致:

- LIS: `2aa4e115fd8960e7033d1471c4f90c54f532e61cefe64768b75ca9610314aafd`
- Tagbanwa文字: `8ddafd009168b15da0f9f3aceeea9ff8da2e5a31238fe6040b996ca4bc24709b`
- Modify: `f6307fb3d79655cfd9d7c49b51afff13ad91ce23f88f2cf6f4026c73b4169dca`

## 踏んだ摩擦と修正（diag_catalog.py のみ）

- TH001: `lis x;` / `subsequence x;` /
  `increasing x;` / `patience x;` / `tails x;` /
  `predecessor x;` / `dp x;` /
  `dynamic_programming x;` / `longest x;` 宣言が
  素だった（`sequence` はラン長文脈で説明済み）。
  部分列・動的計画法型自体が無く、入力列・dp表・
  前任者・部分列は tape の要素の int、最良の
  添字・長さは int 変数である旨を案内。
- TH051: `var x: lis` 等（lis/subsequence/
  patience/tails/predecessor）が素だった。上記と
  同様に案内し、誤誘導の「もしかして」が出ない
  ことをテストで固定した。
- TH057: `lis(1)` /
  `longest_increasing_subsequence(1)` /
  `lis_length(1)` / `patience_sort(1)` /
  `subsequence_length(1)` /
  `increasing_subsequence(1)` が素だった。
  a[j] < a[i] かつ dp[j] + 1 > dp[i] なら dp[i] と
  pred[i] = j を更新し、前任者をたどって復元する
  旨を案内。
- TH059: `data.lis` / `data.subsequence` /
  `data.tails` / `data.predecessor` / `data.pred` /
  `data.dp` / `data.best` が素だった（`.length` は
  実在する tape メンバーで正常終了することを
  実測し、対象外）。入力列・dp表・前任者・
  部分列・tailsは要素そのもの、最良の添字・
  長さは int 変数である旨を案内（入口の正規表現の
  選択肢へも新フィールド名を追加。tape 宣言が
  ある場合だけに限定）。
- TH004: `Tagbanwa`/`Ka`/`Ga`/`Nga`/`Ta`/`Da`/
  `Na`/`Pa`/`Ba`/`Ma`/`Ya`/`La`/`Wa`/`Sa`/
  `VowelSign` と `TaiViet`/`Tai`/`Viet`/`Ko`/
  `Kho`/`Khho`/`Go`/`Ngo`/`Co`/`Cho`/`So`/`Nyo`/
  `Do`/`To`/`Tho`/`No`/`Bo`/`Po`/`Pho`/`Fo`/`Mo`/
  `Yo`/`Ro`/`Lo`/`Vo`/`Ho`/`Tone`/`MaiEk` が
  一般案内へ落ちていた（Tai Viet行の `Tone` は
  `Tokens` への誤誘導だった）。Tagbanwa文字・
  Tai Viet文字は文字名では選べず字形は輪郭の
  集まりである旨を案内。一般名は同行にその
  文字体系のグリフがある場合だけに限定した
  （`Ka`/`Ba`/`Tai`/`Tone` 等は他文字体系名や
  英単語とも衝突するため同行のグリフ範囲で
  振り分け、Tagalog文字行での `Ka` 案内、
  Tai Le文字行での `Ka` 案内、Osmanya文字行での
  `Ba` 案内は不変であることをテストで固定した）。
- TH071: `tagbanwa-a`〜`tagbanwa-sa`（字母16件）＋
  `tagbanwa-vowel-sign-i`/`tagbanwa-vowel-sign-u`
  と `tai-viet-low-ko`〜`tai-viet-high-o`
  （low/high字母24組48件）の別名解決を追加
  （計66件）。裸の文字名は他文字体系名や英単語と
  も衝突するため意図的に入れていない。post名
  `uni1760`/`uni176A`/`uni1762`/`uni1763`
  （Noto Sans Tagbanwa）と `uniAA80`/`uniAA81`
  （Noto Sans Tai Viet）がそのまま解決することは
  実測済み。なお `tai-viet-letter-low-ko` 形は
  追加していない（low/high形のみ）。

## テスト

- 新規 `test_compiler167_realuse_a.py`: **104/104
  PASS**（exit 0。実フォント3件、LIS独立照合、
  実使用3用途とバイト不変、post名の解決、診断
  92件）。初回実行は並行系統が `truesharp.py`
  編集中の構文エラーに当たって98/104だったが、
  編集収束後に再実行して104/104を確認した
  （自分の変更起因ではない）。
- 回帰確認: `test_compiler166_realuse_a.py`
  103/103 PASS（Tagalog文字／Tai Le文字・
  トポロジカルソート案内の影響範囲）、
  `test_compiler165_realuse_a.py` 101/101 PASS。
- 既存テストのピン更新は不要だった。

## 残り・申し送り

- 実バグ（意味論）は踏んでいない。仕様判断・受理
  範囲変更が要る申し送りは新たに発生していない。
  `sequence` の具体策はラン長文脈のままで、LIS
  文脈ではやや的外れだが、文脈を区別できないため
  今回は触っていない。`.dp`/`.best` の具体策は
  LIS文脈で追加したため、他文脈でも同じ案内が
  出る（内容はdp表・最良値を tape 要素と int
  変数で持つ旨で、文脈によらず誤りではない）。
- 未検証: 生成フォントの実ラスタライザ描画、LISの
  prep バイトコードを実インタプリタで実行した
  結果（独立Python照合と生成バイト不変まで）。
  patience sorting の二分探索版そのものは長さの
  照合にのみ使い、TrueSharpプログラムとしては
  未実行。未ヒンティング書体への keep-append で
  cvt が新規作成される形は Noto Sans Tagbanwa で
  実測したが、他の未ヒンティング書体・他
  ラスタライザでの描画は未検証。TH071 の
  Tagbanwa文字・Tai Viet文字 post名はそれぞれ
  Noto Sans Tagbanwa / Noto Sans Tai Viet で
  実測した形で、他フォントでは post名が異なる
  ことがある。`Ka`/`Ba`/`Tai`/`Tone` 単独（同行に
  どの文字体系のグリフも無い）は一般案内に戻る。
  ᝡ（Tagbanwa i）の TH002 は字形側の拘束不足と
  して記録し、原因の深掘りはしていない。
- Standalone輪郭借用に使えるUPEM 2048書体はこの
  マシンでは compiler130〜166 で全て使用済みの
  ため、今回は Liberation Mono Regular の未使用
  グリフ・役割で再利用した。次弾以降も同様の
  再利用になるか、新しい実フォントの入手が要るか
  は判断待ち。
- 編集は `diag_catalog.py`（自分の追加箇所のみ、
  追記中心。既存行の変更は TH059 入口正規表現の
  選択肢追加と TH071 別名表の末尾のみ）、新規
  テスト、本報告のみ。examples/・docs/・
  truesharp.py・CLIヒント表など他系統ファイル
  には触っていない。統合回帰全体・ZIP・pushは
  統合担当に委ねる。
