# compiler132 系統A 実使用検証（beta2保守モード）

能動的FAIL掘りはせず（K08感度・敵対的オブジェクト探索なし）、
必須用途3つをcompiler130/131とは別の実フォント・実例で端から
端まで通し、踏んだ摩擦のうち診断表示に直結するものを直した。
編集は `diag_catalog.py` と新規 `test_compiler132_realuse_a.py`
のみ（`truesharp.py` 等、他系統と重なるファイルは触っていない。
作業中に他系統が `truesharp.py` を更新していたが、後述の
バイト不変はその前後でも成立した）。前弾申し送りの帯域値
診断提示・`.otf` 拡張子警告は系統D担当のため触っていない。
版番号は上げていない。GA・凍結・完了宣言ではない。

compiler130/131との差分: 130はDejaVu Sans/Serif・fib+Collatz、
131はLiberation Serif / Noto Sans・バブルソート・小文字n/x+zero・
設定ファイル経由Modify。本系統はLiberation Sans Bold /
FreeSans、Rule 110セル・オートマトン、小文字m/u/k、
CLI直接のModifyである。

## 必須用途3つの実測（単発の壁時計）

### 1. チューリング完全で遊ぶ: Rule 110

`tape<int,32>` の12セル環に種1個を置き、fpgm関数 `next_cell`
（近傍3セルのパターン判定）と二重バッファで6世代回し、
グリフ `R`（Liberation Sans Boldから `--outline-font` で輪郭
借用）のcomputeで生存数5・重み付き合計26を数えて
`ShiftX(cast<px>(weighted % 3))`（=2px）で変位に変えた。

- 成功、0.44秒、出力4,980バイト、SHA-256
  `9acb8cd62e29a41b9fc16f247f61802e7f654e975b21f70b5131b4d43e1ccf8e`
- 読み戻し: glyphOrder `[.notdef, R, space]`、R命令311バイト、
  fpgm 3,394バイト、prep 252バイト
- 途中の摩擦: Rに自然に `VerticalPair.Leftmost` を付けると
  TH067（曖昧）。具体策は「Contour[i].Extremes.* や
  raw_pt(...) で絞ってください」だけで、raw_ptには
  `unsafe(RawPoints)` の配置形が要ることが書かれておらず、
  そのまま書くとTH007、その具体策も配置形を言わず、
  自然な配置（`glyph("R") unsafe(...)`、グリフ内の裸の
  `unsafe(...)` 文）は汎用TH001だった。結局
  `Contour[0]`/`Contour[1]` 両輪郭へExtremes.Left+Bottomを
  付けて通した（Rは2輪郭で、片輪郭だけではTH002）。

### 2. ヒンティングを楽にする: 小文字m/u/k

Liberation Sans Bold輪郭で `m`（トークン `stem=340.funits` を
`Width.ConstrainTo`、ppem帯9..12/13..20のShiftX）、`u`、`k`
を1ソースに書いた。

- 成功、0.41秒、出力1,628バイト、SHA-256
  `0548c59ea81ce0da9b9144e569960f184084cc775b3254040506c9f91ec02bb2`
- 読み戻し: cvt `[340]`、m命令272バイト、u 64バイト、
  k 39バイト
- 途中の摩擦: `ShiftX(1)`（整数）は汎用TH104で、px型が要る
  ことが出なかった。`ConstrainTo(180)` も
  `ConstrainTo(180.funits)` も汎用TH104で、トークン経由で
  しか渡せないことが出なかった。`.Width.AlignToGrid()` は
  TH014だが、Widthが寸法である説明が無かった。

### 3. 既存フォントを改造する: FreeSans R+k

FreeSans（UPEM 1000、8,536グリフ）の `R`（両輪郭Extremes）と
`k`（左右ステム＋Baseline）へkeep-appendで追加した。

- 成功、9.18秒、出力1,835,096バイト、SHA-256
  `e4af7d07807cbe0d780ddb2fdb93d7d1cba3a8782284332d0e5fd5f75b9451b4`
- 読み戻し: R命令117→178バイト、k 53→137バイト、
  グリフ数8,536不変
- 他の実測: `glyph("é")` は複合グリフでTH032（コンポーネント
  側への誘導あり、正しい停止）、`glyph("Omega")` は成功、
  `glyph("あ")` はFreeSansに無くTH071。`glyph("7")` と
  `glyph("seven")` はどちらも通った。

## 踏んだ摩擦と修正（全て diag_catalog.py）

意味論のバグは踏まなかった。修正は全て診断表示で、
生成意味論・診断コード・終了コードは不変。

1. **unsafe配置形の明記**: TH004/TH067の具体策と
   TH007/TH047/TH048の修正提案に
   `unsafe(RawPoints) glyph("...") { raw_pt(n)... }` /
   `unsafe(...) { ... }` ブロックの形を明記し、Contour[i]の
   iが0始まりであること、raw_pt番号が範囲検査されないことも
   添えた。配置を間違えたTH001（`glyph("R") unsafe(...)` 等）
   にも配置形の具体策を追加した。
2. **存在しないvoid型への誘導を是正**: 旧TH020/TH021の
   修正提案は「戻り値型をvoidに」と言っていたが、`-> void`
   はTH051になる。提案を「戻り値型の宣言自体を省略」に直し、
   TH051で `void` を書いた場合と、戻り値型省略関数が値を
   返すTH021に具体策を追加した。
3. **TH104の具体策追加**: `ShiftX(1)` 等の変位量はpx型
   （`1.px` / `cast<px>(...)`）、`ConstrainTo(180)` は
   トークン経由（`ConstrainTo(Tokens.stem)`）であることを明記。
4. **did-you-meanの候補拡張**: `baseline`→`Baseline` のような
   組み込みセレクタ名（TH010）、`metrics("Hh")` /
   `pair("H", "Hh")` に対する宣言済みグリフ名（TH042/TH033）。
5. **TH016で両側の個数を提示**: `add2(1)` 対
   `fn add2(a: int, b: int)` のように、宣言が同じソースに
   ある場合は「引数2個の関数ですが、この呼び出しは1個です」
   と宣言形まで出す。
6. **TH014で寸法と位置の区別**: `.Width.AlignToGrid()` 等に
   「Widthはステムの寸法。固定は `.Width.ConstrainTo(Tokens.…)`、
   位置拘束は `.Width` を外す」と出す。
7. **TH001の自然な書き間違い**: `x++`/`x--`（診断位置は
   次の `;`）、`and`/`or`/`not`、when帯の `in 9-12` /
   `in 9..12:` / `in` 省略、`tokens.stem` 小文字参照、
   tape初期値リスト、トップレベル `const` に、それぞれ
   正しい形の具体策を追加した。

## 正常入力の生成バイト不変（修正前後SHA-256比較）

| ケース | バイト数 | SHA-256（前後同一） |
|---|---:|---|
| examples/hello.tsharp | 968 | `9d2643200f39f2b7…` |
| examples/compute.trs | 1,172 | `44429d537b01aa67…` |
| examples/turing-sieve.trs | 9,180 | `b066db33e566e705…` |
| examples/font-metrics.tsharp＋outline-H.json | 1,108 | `1115c71978c11aa6…` |
| examples/explicit-points.tsharp＋outline-H.json | 1,012 | `af1a6cdc1cdfe3e5…` |
| Modify FreeSans H（examples/hint-H.tsharp） | 1,835,032 | `33e156cba2ee5e8a…` |
| 本系統 rule110（Liberation Sans Bold R） | 4,980 | `9acb8cd62e29a41b…` |
| 本系統 m/u/k | 1,628 | `0548c59ea81ce0da…` |
| 本系統 Modify FreeSans R+k | 1,835,096 | `e4af7d07807cbe0d…` |

9件全て修正前後でSHA-256一致（本系統3件は修正前に生成した
出力との比較、他6件は修正前後の再生成比較）。

## テスト

- 新規 `test_compiler132_realuse_a.py`: **29/29 PASS**
  （必須用途3つの端から端まで＋上記診断修正＋正常入力
  ハッシュ2件。壁時計約12秒）
- 既存 `test_cli.py`: 60/60 PASS
- 既存 `test_compiler130_realuse_a.py`: 17/17 PASS
- 既存 `test_compiler131_realuse_a.py`: 26/26 PASS
- 統合回帰全体は統合担当の範囲（本系統では未実行）。

## 残課題・報告のみ（編集範囲外）

- 空ソース（コメントのみ）やprepだけのソースでも成功し、
  848バイト級のフォントが出る。グリフ宣言が1つも無いことへの
  警告は無く、ファイル取り違えに気づけない。警告を出すかは
  CLI/意味論側の判断のため、本系統では触らず申し送る。
- `Baseline.ShiftX(0.5.px)` は軸不整合のTH014ではなく
  TH002になる（変位はY拘束にならない、という読みは可能だが
  初見では分かりにくい）。意味論側の分類のため報告のみ。
- Standaloneの `glyph("space") { compute { ... } }` は
  TH069ではなくTH002になる（プレースホルダ輪郭があるため）。
  同じく報告のみ。
- FreeSans級（8,536グリフ）Modifyの約9秒は既知の性能制限の
  範囲で、保証はしない。
- 帯域値診断提示・`.otf` 拡張子警告は系統D担当のため
  未着手（本系統では触っていない）。
- 残FAIL・既知制限はLIMITATIONS.mdのとおり不変。
  型検査網羅性未証明、K08義務矛盾不在未証明、Lean未完等を
  本系統の実使用で解消したとは主張しない。
