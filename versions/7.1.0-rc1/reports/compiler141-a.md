# compiler141 系統A 実使用検証（第百三十九弾・保守モード）

beta2保守モード。能動的FAIL掘り（K08感度・敵対的
オブジェクト上書き）は行っていない。必須3用途を
compiler130〜140とは別の実例・実フォントで実行した。
意味論バグは踏まず、修正は全て `diag_catalog.py` の
診断表示・具体策のみ（意味論・受理範囲・診断コード・
終了コード不変）。版番号は上げていない。GA宣言なし。

## 実使用3用途

1. チューリング完全で遊ぶ: KMP文字列照合（パターン
   ABABC、テキスト ABABABCABABABC。失敗関数
   [0,0,1,2,0]、出現位置2と9を独立Pythonシミュレーション
   で照合）。輪郭は msam10 の K を借用し、出現数で変位。
2. ヒンティングを楽にする: Liberation Mono Regular の
   括弧 ( ) [ ]（各1輪郭）。[ にステムトークン
   240.funits、( に ppem帯（9..13 / 14..24）。
3. 既存フォント改造: FreeSerif Italic（UPEM 1000、
   5,103グリフ）の °（degree）と ±（plusminus）を
   keep-append。両グリフの命令列が伸び、グリフ数と
   fpgm長は不変であることを実測した。

正常入力の生成バイトは編集前ベースラインとSHA-256一致:

- KMP: `c124865688c33bd4698a40631ed5c97871823178427137bfc3eb460235218a8a`
- 括弧: `3d29c5b808ecf4bc355754d5db7d25f2044313404ce1fe581f268cbf2089b7c1`
- Modify: `995037495d9c4c7afbbb70708577f38de106edbd787cf61984bbf9afc2f37373`

## 踏んだ摩擦と修正（diag_catalog.py のみ）

- TH057: `ord`/`chr`/`codepoint`/`ascii`、
  `search`/`find`/`index`/`substring`、`strlen` が
  素の未定義関数だった。文字・文字列型が無いこと、
  数値コードとループ・添字計算、`t.length` を案内。
- TH059: tape の `indexOf`/`contains`/`startsWith`/
  `endsWith`/`slice`/`reverse`/`sort`/`fill`/`copy`/
  `join`/`push`/`pop` が素か誤誘導（contains→
  ConstrainTo、endsWith→Width、pop→Top）だった。
  検索・要素処理はループ、スタックは添字変数管理と案内。
- TH104: boolをintへ数える `f += (data[0] == 1);` /
  `var f: int = (data[0] == 1);` が汎用cast案内
  だった（castでは直らない）。条件分岐で数える形を案内。
- TH107: `if (data[0])` は裸の名前形だけ説明済みで
  素だった。`data[0] != 0` の形を案内。
- TH004: `Paren`/`Parenthesis`/`Bracket`/`Brace`/
  `LeftParen`/`BracketStem`/`TopTerminal` 等、
  `Ring`/`Circle`/`DegreeRing`/`Superscript`、
  `Plus`/`Minus`/`PlusSign`/`TopBar`/`MiddleBar`/
  `Cross`/`PlusMinus` が raw_pt 案内へ落ちていた。
  輪郭・VerticalPair・HorizontalBar.Middle へ案内。
  `HorizontalPair.Middle` は HorizontalBar.Middle、
  `.Top` 等は輪郭極値と明示（従来は HorizontalBar への
  did-you-mean のみで .Top では誤誘導）。
- TH014: `PairWith`/`MatchPair`/`SymmetricTo`/
  `MirrorOf`/`BalanceWith`/`EqualHeight`/
  `SameHeightAs`/`AlignTopWith` が素か Width/Height への
  did-you-mean だった。対拘束は無く個別拘束＋同じ
  トークン・ppem帯で揃える旨を案内。
  `VerticalPair.Leftmost.Height` は太さ=Width・
  高さ=輪郭極値、`HorizontalBar.Middle.Width` は
  横棒の太さ=Height.ConstrainTo と案内（従来は
  VerticalPair のステム幅へ誤誘導。Height形が有効な
  ことは実測済み）。
- TH001: when帯を `||` でつなぐ形が素だった
  （カンマ形は説明済み）。帯ごとにアームを分ける旨を案内。
- TH108: 同一行で有効な Contour[0] の後にある
  範囲外 Contour[1] に対し、具体策が Contour[0] を
  範囲外と誤って名指ししていた。診断列位置の
  Contour[...] を優先するよう表示を修正。
- TH071: `left-paren`/`open-paren`/`lparen`/
  `paren-left`/`right-paren`/`close-paren`/`rparen`、
  `left-bracket`/`lbracket`/`right-bracket` 等、
  `left-brace`/`right-brace`、`degree-sign`/`deg`、
  `plus-minus`/`pm`/`plusminus-sign` の別名解決を
  追加。対表記 `()`/`[]`/`{}` は別々に宣言する旨、
  `parenleft-alt` のような `-alt` 形も代替名として案内。

## テスト

- 新規 `test_compiler141_realuse_a.py`: **44/44 PASS**
  （実フォント3件、KMPシミュレーション、実使用3用途と
  バイト不変、post名・横棒Height形の解決、診断30件）。
- 回帰確認: `test_compiler140_realuse_a.py` 47/47 PASS、
  `test_compiler139_realuse_a.py` 58/58 PASS。

## 残り・申し送り

- 実バグ（意味論）は踏んでいない。
- 編集は `diag_catalog.py`、新規テスト、本報告のみ。
  他系統ファイルには触っていない。
