# compiler134 系統A 実使用検証（beta2保守モード）

能動的FAIL掘りはせず（K08感度・敵対的オブジェクト探索なし）、
必須用途3つをcompiler130〜133とは別の実フォント・実例で端から
端まで通し、踏んだ摩擦のうち診断表示に直結するものを直した。
編集は `diag_catalog.py` と新規 `test_compiler134_realuse_a.py`
および本報告のみ（`truesharp.py`・`cli_config.py`・`modify/`・
`examples/`・`docs/` は触っていない。作業中に他系統が
`truesharp.py` 等を更新していた）。版番号は上げていない。
GA・凍結・完了宣言ではない。push・ZIP・統合報告更新は
していない。

compiler130〜133との差分: 130はDejaVu Sans/Serif・fib+Collatz、
131はLiberation Serif / Noto Sans・バブルソート・n/x/zero、
132はLiberation Sans Bold / FreeSans・Rule 110・m/u/k、
133はDejaVu Sans Mono / Liberation Sans Italic / FreeMono Bold・
ライフゲーム・a/t/s・M+w。本系統はLiberation Mono Bold Italic /
Liberation Serif Italic / Noto Serif Regular、Brainfuck
インタプリタ、小文字b/d/p/q、S＋2のModifyである。

## 必須用途3つの実測（単発の壁時計）

### 1. チューリング完全で遊ぶ: Brainfuckインタプリタ

`tape<int,64>` にプログラム `++++++[>+++++++<-]>.` のASCII
コード列とBFテープを同居させ、prep内のインタプリタ（括弧の
前後スキャンによるジャンプ含む）で実行した。結果セル42
（6×7、75ステップ、Python側の独立実装でも一致）をグリフ `B`
（Liberation Mono Bold Italicから `--outline-font` で輪郭借用、
3輪郭）のcomputeで `ShiftX(cast<px>(answer % 5))`（=2px）の
変位に変えた。

- 成功、0.48秒、出力5,056バイト、SHA-256
  `bf4a32eacc108020ba0edfb0436de4c714892d91144b36b91e33e6bda68364a7`
- 読み戻し: glyphOrder `[.notdef, B, space]`、B命令128バイト、
  fpgm 3,151バイト、prep 720バイト
- 途中の摩擦: プログラムを文字列・文字リテラルで書く形は無く
  数値コード列になるが、`'+'` は「二重引用符で書きます」、
  `x == "+"` は汎用TH001で、数値43への誘導が無かった。

### 2. ヒンティングを楽にする: 小文字b/d/p/q

Liberation Serif Italic輪郭で `b`（トークン `stem=260.funits`
を `Width.ConstrainTo`、ppem帯9..12/13..20のShiftX）、
`d`/`p`/`q`（各2輪郭Extremes）を1ソースに書いた。

- 成功、0.29秒、出力1,656バイト、SHA-256
  `0623a8476fb13aa5f4a2aeaaffcf5abd8ccc805f55ade573f21fb6e5d1b3b392`
- 読み戻し: cvt `[260]`、b命令135バイト、d/p/q各18バイト
- 途中の摩擦: 最初は `b` にステム幅拘束と
  `Contour[1].Extremes.Left.AlignToGrid()` を併記し、同一辺への
  異なる静的拘束としてTH068で停止したが、具体策が無く
  どちらを外せばよいか分からなかった（片方を外して通した）。
  また小文字ヒンティングで最初に探す `XHeight` / `Ascender` /
  `Descender` / `Overshoot` セレクタは存在せず、汎用ヒントは
  raw_ptへ誘導していた。

### 3. 既存フォントを改造する: Noto Serif S+2

Noto Serif Regular（UPEM 1000、3,256グリフ）の `S` と `2`
（post名 `two`）へ両軸Extremesをkeep-appendで追加した。

- 成功、1.34秒、出力584,320バイト、SHA-256
  `cf4ba2ea9280374d8cfe043cc676eb231fd61d2761cc0c762a1e6868dd3d5ad2`
- 読み戻し: S命令59→114バイト、two 108→163バイト、
  グリフ数3,256不変、fpgm 3,596バイト不変

## 踏んだ摩擦と修正（全て diag_catalog.py）

意味論のバグは踏まなかった。修正は全て診断表示で、
生成意味論・診断コード・終了コードは不変。

1. **TH068の具体策**: 同一頂点・同一軸への異なる静的拘束で
   あること、よくある形（ステムの `Width.ConstrainTo` と同じ
   辺への `Extremes.Left` / `AlignToGrid` の併記）、どちらか
   一方を外すことを明記（同じ拘束の重複は競合しないことも）。
2. **高さセレクタの不在（TH004/TH010）**: `XHeight` /
   `xHeight` / `Ascender` / `Descender` / `Overshoot` は無く、
   名前のある水平線はBaselineとCapHeightだけであること、
   代替の `Contour[i].Extremes.Top/.Bottom` を明記。
   `Extremes.TopLeft` 等の角、`Baseline.Width` にも具体策。
3. **文字コードへの誘導（TH001）**: `'+'` / `x == "+"` に
   数値コード（43）を明記。従来の「二重引用符で」は
   `glyph('H')` の場合のみ維持。複数文字の文字列代入には
   tapeへ数値コードで代入する形を明記。
4. **他言語の癖・第3弾（TH001）**: `switch`/`case`、
   do-while、`let`、`mut`、`0b` 2進リテラル、配列リテラル
   代入、初期値なし変数宣言、型注釈なし仮引数に、それぞれ
   正しい形の具体策を追加（キーワードが識別子として読まれ
   診断位置が次トークンになる分は後方参照で拾う）。
5. **when (ppem) アーム形（TH001）**: `else`/`default`
   アーム、`in 12` 単一値、`in <=12` 不等号帯に、帯の明示形
   （`in 21..56` / `in 12..12` / `in 9..12`）を明記。
   アーム行に `when` が無い複数行ソースでも、開いたままの
   whenブロックを遡って判定する。
6. **TH029/TH104/TH016/TH025/TH063**: `float`/`double` 型
   （従来は「.pxを付けて」と誤誘導）、px/intトークン
   （tokensはfunitsのみ。従来のcast具体策では直らない）、
   `AlignToGrid(1.px)` / `ShiftX(a, b)` の引数形、
   `t[4]` に対するtape名と長さ・添字範囲、負の
   `advance` に具体策を追加。

## 正常入力の生成バイト不変（修正前後SHA-256比較）

| ケース | バイト数 | SHA-256（前後同一） |
|---|---:|---|
| examples/hello.tsharp | 968 | `9d2643200f39f2b7…` |
| examples/compute.trs | 1,172 | `44429d537b01aa67…` |
| examples/turing-sieve.trs | 9,180 | `b066db33e566e705…` |
| 本系統 brainfuck（Liberation Mono Bold Italic B） | 5,056 | `bf4a32eacc108020…` |
| 本系統 b/d/p/q（Liberation Serif Italic） | 1,656 | `0623a8476fb13aa5…` |
| 本系統 Modify Noto Serif S+2 | 584,320 | `cf4ba2ea9280374d…` |

6件全て修正前後でSHA-256一致（本系統3件は修正前に生成した
出力との比較、他3件は既知ハッシュとの比較。新規テスト内で
再生成して照合している）。

## テスト

- 新規 `test_compiler134_realuse_a.py`: **42/42 PASS**
  （必須用途3つの端から端まで＋上記診断修正＋正常入力
  ハッシュ。壁時計約9秒）
- 既存 `test_cli.py`: 60/60 PASS
- 既存 `test_compiler133_realuse_a.py`: 42/44、
  `test_compiler132_realuse_a.py`: 26/28。FAILはいずれも
  作業中に `/usr/share/fonts/truetype/freefont/` が環境から
  消えたことによる入力フォント不在（FreeMonoBold / FreeSans）
  で、診断・生成系のチェックは全てPASS。本系統の変更とは
  無関係だが、統合時に環境が戻っているか要確認。
- 統合回帰全体は統合担当の範囲（本系統では未実行）。

## 残課題・報告のみ（編集範囲外）

- `XHeight` 等の高さセレクタ自体の追加は仕様判断のため
  未実施。本系統では「無いことと代替」を診断で示すまで。
- TH068は競合した頂点・軸・相手の拘束を名指ししない。
  本系統ではよくある形の説明までで、位置・対象の明示は
  意味論側の判断。
- Brainfuck等のプログラム列は文字列・文字リテラルが無いため
  数値コード列で書くしかない。言語拡張は仕様判断のため
  未実施。
- tokensにpx値を置く形は無く、変位量は使用箇所へ直接書く。
  同上、仕様判断のため未実施。
- 残FAIL・既知制限はLIMITATIONS.mdのとおり不変。
  型検査網羅性未証明、K08義務矛盾不在未証明、Lean未完等を
  本系統の実使用で解消したとは主張しない。
