# compiler154 系統B（前弾申し送り処理）

beta2保守モード。能動的FAIL掘りはせず、版番号・仕様・
診断コード・診断位置・受理範囲・生成意味論は変更して
いない。compiler153で直した案内の隣接変種を再実測し、
一般文面へ落ちていた5件を `diag_catalog.py` の表示・
具体策だけで処理した。判断待ち8件はcompiler153とは
別の判別変形で再測定し、仕様判断・受理範囲変更・中核
診断詳細拡張が要るものは未変更で申し送る。
examples/・docs/・性能箇所・CLI本体には触っていない。
新規 `test_compiler154_handoff_b.py` は単独実行
**94/94 PASS**。正常入力helloの生成バイトは既知
SHA-256（`9d2643200f39f2b7…`）と一致。

## 処理したもの（表示・案内・具体策のみ）

編集ファイルは `diag_catalog.py` のみ（5箇所）。

1. TH004/TH010高さ名の追加形: `ASCENDER`・
   `DESCENDER`・`TypoDescender`・`WinDescent`・
   `HheaDescender`・`AscenderLine`・`DescenderLine`・
   `CapLine`・`XLine`・`CapHeightLine` が輪郭指定の
   一般案内（raw_pt）へ落ちていた。既存の高さ線案内
   （名前のある水平線はBaselineとCapHeightだけ）の
   対象名表へ追加し、アセンダー系は
   Contour[i].Extremes.Top、ディセンダー系は
   .Extremes.Bottom、大文字系はCapHeight自体を
   名指しする。snake_caseの `x_height`・
   `ascender_height`・`descender_height`・
   `mean_height`（TH010、具体策なしだった。なお
   `cap_height` は既にCapHeightを提案していた）にも
   同じ案内を出した。
2. 大小文字違いのグリフ名候補: `compose("h")`・
   `pair("h", ...)`・`metrics("h")`（宣言は
   `glyph("H")`）は候補が出なかった（1文字では類似度
   判定に掛からない）。大小文字だけが違う宣言済み
   グリフを「もしかして」候補にし、大文字・小文字は
   区別される旨を添える（TH028/TH033/TH042）。
   あわせてTH042は診断位置が1:1のため、1行目が
   glyph宣言だとその（宣言済みの）名前しか見えず
   具体策が出なかった（`glyph("H")` の後の
   `metrics("HH")`）。診断行に未宣言名が無い場合は
   ソース内の `metrics("...")` 名へフォールバック
   するようになった。
3. TH104 tokens `val` の真偽リテラル: `val a = true;`・
   `!false`・`(true)` は比較演算子を含まないため
   153の真偽案内を素通りし、funits限定案内だけだった。
   真偽リテラル自体が問題である旨と代替（tokens
   `const`＋`Tokens.名前` 参照、prep内 `val`）を
   案内する。`cast<funits>(true)` には真偽案内を
   出さないことも固定した（153の固定を維持）。
4. TH001空composeのコメント/カンマ形:
   `compose(/*x*/);` と行コメント形
   `compose(//x`＋改行＋`);` は括弧間のコメントで
   153の判定に掛からず一般文面だった。先行カンマ形
   `compose(,);`・`compose(,,);`・`compose(,"H");`
   も同様。いずれも成分が1つ以上要る旨と例を案内
   する。末尾カンマ `compose("H",);` は既存の
   末尾カンマ案内のままであることも固定した。
5. glyph内 `width` 等のTH010: `width`・
   `advanceWidth`・`leftSideBearing`・
   `rightSideBearing` の代入は具体策なしだった
   （`advance`／`lsb`／`rsb` は既にmetrics案内あり）。
   metricsブロックへの案内を出す。prep内の `width`
   にはmetrics案内を出さないことも固定した
   （誤誘導回避）。

## 判断待ち8件の再測定（未変更、判断材料）

1. 床除算 `//` 尾: 二項専用尾 `>> y;`・`& y;`・
   `&& y;`・`|| y;`・`+ y;`・`/ y;`・`== y;`・
   `>= y;`・`< y;` と後置 `y++;`・`y--;` は次行
   （2:1）のままでヒントなし。単項尾 `- y;`・
   `--y;`・`~y;`・`!y;` は `//` 位置（1:39）へ寄り
   ヒント付き。`- y;` は寄るが `+ y;` は寄らない
   （単項プラスが無いことと整合）。「単項／素の式
   として読める尾は寄り、二項専用尾は寄らない」が
   さらに固まった。寄せの拡大は表示側の判断で未変更。
2. 空値CLI: `--format=`・`--mode=`・
   `--selector-band ""`・`--profile ""`・
   `--format json` 後の `--format=` はrc 2。
   `--outline-json=`・`--input-font=`（単独）・
   `--config=`（単独）・`-o=`・`--output ""` は
   取り消しでrc 0。分類（enum・真偽は拒否、パスは
   取り消し）は例外なく一貫。パス空値のエラー化は
   現行の取り消し利用を壊すため判断待ち（CLIは
   系統D所有、本系統では未変更）。
3. 複数compose TH050: 1+2分割・同一成分の重複は
   単一composeとバイト同一。ただし2つのcompose文の
   間にセレクタ文（`Baseline.AlignToGrid();`）を
   挟むとTH032で拒否される。分割＝成分列の連結と
   いう等価性は連続したcompose文の範囲で成り立ち、
   自由に挟み込めるわけではない。TH050化は仕様
   判断待ち。
4. TH068候補混入: 同値でないWidth3連では診断は
   2本目（4行目）で候補は前後のWidth行（3・5行目）。
   Align二重指定では後のWidth行も候補に入る
   （候補3・4行目、診断5行目）。Height二重指定では
   後のCapHeight行が候補に入る。候補は同軸の前後
   両側から入る。正確な競合相手の名指しは中核の
   診断詳細拡張待ち。
5. TH002再分類: Rightmostアンカー＋Inner.ShiftY可・
   ShiftXはTH002、HorizontalBarアンカー＋
   Middle.Inner.ShiftYはTH002、CapHeightアンカー＋
   Baseline.ShiftX可・ShiftYはTH002、
   Extremes.Rightアンカー＋Left.ShiftY可・ShiftXは
   TH002。「アンカー線に平行なShiftは可」という
   一貫規則のまま。仕様判断待ち。
6. 高さセレクタ名: 上記1のとおり表示は処理済み。
   分類自体（大文字始まりTH004／小文字始まり
   TH010、`Height` の例外）は不変で、高さ
   セレクタ追加・別名受理は仕様判断待ち。
7. 空白入りグリフ名・文字列リテラル: 名前中の
   `\t`・`\n`・`\"`・`\\` エスケープは受理され
   pairでも字面どおり一致する。末尾空白名は
   metrics・composeでも字面どおりの名前だけが
   一致し、無空白名はTH042／TH028。名前は字面
   どおり同一性判定され正規化されない。
   文字列リテラル仕様の判断待ち。
8. tokens px演算: `val` の `1.px + 1.px`・
   `1.px * 2`・`cast<int>(1.px)`・
   `1.funits / 1.px` はTH104。const pxを
   `Baseline.ShiftX(Tokens.c)` に使う形と、
   const funitsを `val` から参照する形は受理。
   pxが禁じられるのはtokens `val`（CVT登録値）と
   funits要求箇所で、定数・変数自体ではない。
   tokens px値の受理は仕様判断待ち。

## テスト

- 新規 `test_compiler154_handoff_b.py` 94/94 PASS
  （表示修正・判断待ち再測定・helloバイト固定）。
- 既存関連を単独実行し全PASS:
  `test_compiler153_handoff_b.py` 100/100、
  `test_compiler152_handoff_b.py` 129/129、
  `test_cli.py` 60/60。
- 統合回帰・受け入れ・ZIP・pushは統合担当に委ねる。

## 申し送り

判断待ち8件は仕様判断・受理範囲変更・中核診断詳細
拡張が要るため未変更。残FAIL・既知制限は
LIMITATIONS.mdのとおり残る。GA・凍結・完了宣言
ではない。
