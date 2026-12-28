# compiler155 系統B（前弾申し送り処理）

beta2保守モード。能動的FAIL掘りはせず、版番号・仕様・
診断コード・診断位置・受理範囲・生成意味論は変更して
いない。本系統の担当は
`test_compiler155_handoff_b.py` と本報告のみで、本体
コードには触っていない（`diag_catalog.py` はA系統担当
のため、表示摩擦は候補として記録するに留めた）。
判断待ち8件はcompiler154とは別の判別変形で再測定し、
現行挙動を固定＋判断材料を整理した。仕様判断・受理
範囲変更・中核診断詳細拡張が要るものは未変更で
申し送る。
新規 `test_compiler155_handoff_b.py` は単独実行
**113/113 PASS**（exit 0）。正常入力helloの生成バイトは
既知SHA-256（`9d2643200f39f2b7…`）と一致。

## 判断待ち8件の再測定（未変更、判断材料）

1. 床除算 `//` 尾: 複合代入・シフト・ビット演算・
   比較の二項専用尾 `%= y;`・`*= y;`・`-= y;`・
   `<< y;`・`^ y;`・`| y;`・`!= y;`・`<= y;`・
   `> y;` と前置 `++y;` は次行（2:1）のままで
   ヒントなし。式として読める尾 `(y);`・`y;`・
   `2;`・`-2;`・`!true;`・`~2;`・`y + 1;`・
   `f(y);` は `//` 位置（1:39）へ寄りヒント付き。
   前弾の `--y;` は寄ったが `++y;` は寄らない
   （`- y`／`+ y` と同じプラスマイナス非対称）。
   「単項／素の式として読める尾は寄り、二項専用尾は
   寄らない」がさらに固まった。寄せの拡大は表示側の
   判断で未変更。
2. 空値CLI: `--stab-host-time=`・`--stab-host-time ""`・
   `--format ""`・`--mode ""`・`--selector-band=`・
   有効値の後の `--profile=` はrc 2。
   `--outline-font=`・`--outline-font ""`・
   `--input-font ""`・`--outline-json ""`・
   `--config ""`・`--output=`・`-o ""` は取り消しで
   rc 0。存在しないパスを与えた後の空値
   （`--input-font nope.ttf --input-font=`、
   `--outline-json nope.json --outline-json ""`）も
   取り消しとしてrc 0で、取り消しは実利用形として
   機能している。分類（enum・真偽・数値は拒否、
   パスは取り消し）は例外なく一貫。パス空値の
   エラー化は現行の取り消し利用を壊すため判断待ち。
3. 複数compose TH050: 2+1分割・1+1+1分割は単一
   composeとバイト同一（SHA-256先頭
   `39b1a1c9a1add14f`）。成分順を入れ替えると
   バイトは変わる（`b15030e441401448`）ので等価性は
   成分列の連結そのものである。compose文の間の
   ブロックコメント・行コメントは等価性を壊さない
   （単一composeと同一 `21643483f89ae54e`）。
   一方セレクタ文は間だけでなく分割composeの後に
   置いてもTH032。TH050化は仕様判断待ち。
4. TH068候補混入: AlignToGridの二重指定（VerticalPair・
   Baselineとも）と同値Width／Heightの二重指定は
   受理される（冪等）。単純なAlign対Widthは順序に
   よらず診断が2本目・候補が1本目だけの正確な
   名指しになる。Leftmost対RightmostのWidthも正確。
   混入が起きるのは同軸の文が余分にあるときで、
   Width→Align→Alignでは診断は1本目のAlign、
   候補は前のWidthと後の2本目Align（Align二重自体は
   無害なのに候補に入る）。正確な競合相手の名指しは
   中核の診断詳細拡張待ち。
5. TH002再分類: Baselineアンカー＋CapHeight、
   HorizontalBarアンカー＋Baseline、
   Extremes.Topアンカー＋Bottom、
   Extremes.Leftアンカー＋Rightの4組とも
   「アンカー線に平行なShiftは可、垂直はTH002」で
   一貫。なおVerticalPair.RightmostのShiftは軸に
   よらずTH014（メソッド不適合）で、軸規則の境界は
   セレクタ型側にある。仕様判断待ち。
6. 高さセレクタ名: `XHeight`・`TypoAscender`・
   `WinAscent`・`MeanLine`・`Overshoot`・
   `AscenderHeight`・`DescenderHeight`（TH004）と
   `xHeight`・`ascender`・`descender`・`overshoot`
   （TH010）は既にBaseline／CapHeight案内が出る。
   `capheight`・`baseline`・`capHeight`・`xheight`・
   `BaseLine` は高さ線案内ではなく「もしかして」
   候補のみ（候補自体は妥当）。分類（大文字始まり
   TH004／小文字始まりTH010）は不変で、高さ
   セレクタ追加・別名受理は仕様判断待ち。
7. 空白入りグリフ名・文字列リテラル: `\u` エスケープは
   専用ヒント付きで拒否、`\r`・`\0`・`\'`・`\q`・
   `\x` は一般TH001文面のみで拒否。単一引用符名は
   二重引用符ヒント付きで拒否。先行空白名・二重
   空白名は字面どおりの名前だけが一致し（metrics）、
   無空白・一重空白名はTH042で字面名が候補に出る。
   文字列連結はTH001、空名はTH043、ドット入り・
   スラッシュ入り名は受理。名前は字面どおり同一性
   判定され正規化されない。文字列リテラル仕様の
   判断待ち。
8. tokens px演算: `val` の `1.px - 1.px`・
   `1.px / 2`・`-1.px`・`(1.px)`・
   `val a = Tokens.c`（const px参照）・
   `1.funits + 1.px`・`1.px == 1.px` はTH104。
   `cast<funits>(1.px)`・`cast<px>(1.funits)` は
   TH104ではなくTH044（定数式要求）。const px同士の
   加算を `Baseline.ShiftX(Tokens.c)` に使う形は
   受理、const pxをmetrics advance・kerningに使う形は
   TH104。pxが禁じられるのはtokens `val`（CVT登録値）
   とfunits要求箇所で、定数・演算自体ではない。
   tokens px値の受理は仕様判断待ち。

## 表示摩擦の候補（未修正、A系統／次弾向け）

`diag_catalog.py` は本系統の担当外のため、現行挙動を
テストに固定したうえで候補として記録する。

1. 空composeの複数行ブロックコメント形
   `compose(/*`＋改行＋`x`＋改行＋`*/);` は成分案内が
   出ず一般文面（診断位置3:3）。前弾で直した1行
   コメント形の隣接変種。
2. glyph内 `AdvanceWidth`・`advance_width`・`LSB`・
   `WIDTH` の代入はTH010で具体策が一切ない
   （前弾で直した `width`・`advanceWidth` 等の
   大小文字・snake_case変種）。metrics案内の対象語表の
   拡充で直せる見込み。
3. `metrics("hh")`（宣言は `glyph("H")`）は
   「もしかして」候補が出ない（前弾の大小文字候補は
   完全な大小文字違いのみで、長さが違うと掛からない）。
4. グリフ名の `\r`・`\0`・`\'`・`\q`・`\x`
   エスケープは一般TH001文面のみ（`\u` には専用
   ヒントがある）。許容エスケープの列挙で直せる
   見込み。
5. `XHeightLine` は高さ線案内ではなく
   「もしかして `CapHeight`」のみで、x-heightを
   意図した利用者にはやや誤誘導。

## テスト

- 新規 `test_compiler155_handoff_b.py` 113/113 PASS
  （判断待ち再測定・表示候補の現行固定・helloバイト
  固定）。
- 統合回帰・受け入れ・ZIP・push・gitは統合担当に
  委ねる（本系統では実行していない）。

## 申し送り

判断待ち8件は仕様判断・受理範囲変更・中核診断詳細
拡張が要るため未変更。表示候補5件は `diag_catalog.py`
担当系統へ申し送る。残FAIL・既知制限はLIMITATIONS.md
のとおり残る。GA・凍結・完了宣言ではない。
