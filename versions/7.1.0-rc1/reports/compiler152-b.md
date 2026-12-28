# compiler152 系統B（前弾申し送り処理）

beta2保守モード。能動的FAIL掘りはせず、版番号・仕様・
診断コード・受理範囲・生成意味論は変更していない。
本体コードは変更せず、新規 `test_compiler152_handoff_b.py`
（単独実行 **129/129 PASS**、exit 0）と本報告のみ。
TH001表示の効率形は全て投入済みのため再訪していない。
判断待ち8件はcompiler151で固定したものとは別の判別
変形で実測し、現行挙動をテストで固定した。仕様判断・
受理範囲変更・中核診断詳細拡張が要るものは未変更で
申し送る。正常入力helloの生成バイトは既知SHA-256
（`9d2643200f39f2b7…`）と一致。

## 1 床除算の未寄せ（`//` 尾）

判別変形: 単項可能尾 `!y;`・`~y;`・`--y;`、` = y;`、
素の `2;` は `//` 位置（1:39）へ寄り床除算ヒント付き。
二項専用尾 `== y;`・`& y;`・`+= y;`・`.y;`・`? y : y;`・
`+2;` は次行（2:1）のままでヒントなし。文脈変形
`7//2`（空白なし）・`(7 // 2)`・代入 `x = x // 2`・
if条件内はいずれも寄る。`advance = 600.funits // 2;`
はglyph内 `advance` 自体がTH001（1:75、ヒントなし）で、
`//` 尾の有無で変わらない。

判断材料: 151の「二項演算子尾全般で `-` だけ寄る」は
「単項としても読める尾・素の式尾・代入尾は寄り、二項
専用尾は寄らない」と精密化できる。`+` は単項形が
無いため寄らない側。寄せを二項専用尾へ広げるかは
表示（diag_catalog、系統A所有）の判断で、本系統では
未変更で申し送る。

## 2 空値CLI

判別変形: enum系は全てrc 2（`--format=` は
`invalid choice: ''`、`--mode=`／`--mode ""`、
`--stab-host-time=`、`--profile ""`、
`--selector-band ""`）。真偽系 `--check=`／`--quiet=`
もrc 2（boolean flags take no value）。パス系は全て
rc 0で取り消し／既定（`--outline-font` 両形、
`--input-font ""`、`--outline-json=`、`--config=`／
`--config ""` 単独、先行 `--input-font=nope.ttf`・
`--outline-json=nope.json`・`--output=nope.ttf` の
後置空値による取り消し、`--output ""`／`-o=` の
既定hello.ttf書き出し）。

判断材料: 分類は「enum・真偽は空値を拒否、パスは
空値を取り消しとして受理」で一貫し、例外は見つから
なかった。パス空値をエラー化すると現行の取り消し
利用が壊れるため、仕様判断待ちとして未変更で申し
送る（CLIは系統D所有）。

## 3 複数compose TH050

判別変形: 分割composeの間のブロックコメント、第2
成分だけのオフセット、同一成分の重複分割、3成分
1+1+1はいずれも単一composeとバイト同一。間の `var`
文は受理、間の整列文はTH032、空 `compose()`（前後
とも）と二重 `;;` はTH001、未定義の第2分割成分は
第2 compose位置でTH028、単一compose後の `advance`
はTH001（通常glyph内 `advance` と同じで、compose
固有ではない）。

判断材料: 分割は成分列の連結として単一と等価で、
TH050（同一グリフcompose重複）にはならない現行
挙動がさらに固まった。複数composeをTH050化するか
は仕様判断待ちとして未変更で申し送る。

## 4 TH068候補混入

判別変形: Leftmost.AlignToGrid後のWidth競合は候補に
Align行のみ混入しBaseline行は混入しない（混入は
軸対応）。CapHeight+Baseline後のHeight競合は両行
混入。同一Width値の二重指定は競合なしで受理。
Width 3値では中間行が診断行となり他2行が候補。
間に入るHeight文・コメント・空行は候補に入らない。
Rightmost Width競合、Leftmost対Rightmost Width競合
は初行のみ候補。

判断材料: 候補混入の範囲は「同一軸の先行拘束行」
までで、他軸・他グリフ・コメントは入らない。正確な
競合相手の名指しは中核の診断詳細拡張待ちとして
未変更で申し送る。

## 5 TH002再分類／アンカー組み合わせ

判別変形: 151未固定の組み合わせでアンカー×Shift軸
対応表を完成させた。水平線アンカー（Extremes.Top／
Bottom、HorizontalBar.Middle、CapHeight、Baseline）は
ShiftX可・ShiftYがTH002、垂直線アンカー
（Extremes.Left／Right、VerticalPair.Leftmost／
Rightmost）はShiftY可・ShiftXがTH002。アンカーなし
ShiftX／ShiftY、水平2アンカー＋ShiftY、垂直2アン
カー＋ShiftXはいずれもTH002、Extremes.Left+Bottom
＋ShiftYは受理。

判断材料: TH002は「アンカー線に平行なShiftは可、
垂直方向は未解決」という一貫した軸規則で説明でき、
再分類の要否はこの表が判断材料になる。仕様判断
待ちとして未変更で申し送る。

## 6 高さセレクタ名

判別変形: `CAP_HEIGHT`・`X_HEIGHT`・
`AscenderHeight`・`DescenderHeight`・
`BaselineHeight`・`OverShoot`・`Xheight`・
`StemHeight` はTH004。`xheight`・`capHeight`・
`ascenderHeight`・`descenderHeight`・`baseline`・
`overshoot_height`・`capheight`・`stemHeight`・
`height`・`Height` はTH010（`Height` は大文字始まり
でもTH010で例外）。`HorizontalBar.CapHeight`・
`CapHeight.Top` のサブセレクタ形はTH014。TH010側の
具体策は `CapHeight` を提案する。

判断材料: 分類は概ね「大文字始まり＝セレクタ候補
TH004、小文字始まり＝変数TH010」で、`Height` のみ
例外。高さセレクタ追加・別名受理は仕様判断待ち
として未変更で申し送る。

## 7 空白入りグリフ名

判別変形: 二重空白名の定義＋pairは受理、単一対
二重空白はTH033で単一空白名への「もしかして」付き。
空白のみの名はmetricsで受理（TH201警告は出る）。
空名はglyphでTH043、metricsでTH042。ドット＋空白、
引用符エスケープ、バックスラッシュ、U+00A0入り名は
pairで解決。空白名はcomposeでも解決し、未定義空白
名のcomposeはTH028、空白名の二重定義はTH050、
タブ対空白は別名としてTH033。

判断材料: 名前は空白の個数・種類まで含めて字面
どおりに同一性判定され、正規化は行われない。文字列
リテラル仕様の判断待ちとして未変更で申し送る。

## 8 tokens px演算

判別変形: `val` の `-1.px`・`1.px * 2`・`2 * 1.px`・
`0.px`・`1.px < 2.px`・`1.px && true`・
`1.px + 1.funits` は全てTH104。`val` の
`1.funits == 1.funits` もTH104（真偽結果はtokens
valにならず、px固有ではない）。一方 `const` のpx
（未使用・ShiftY使用とも）、prepの `var` px、glyph
内 `var` pxのShiftY、`val` のfunits除算・乗算は受理。

判断材料: pxが禁じられるのはtokens `val`（CVT登録
値）だけで、定数・変数・使用箇所では使える。tokens
px値の受理は仕様判断待ちとして未変更で申し送る。

## 表示・案内だけで直せる摩擦（材料、本体未変更）

- TH004の高さ系名（`AscenderHeight`・`CAP_HEIGHT`
  等）の具体策は輪郭指定の一般案内で、`CapHeight`
  への提案がない。TH010側（`xheight`・`Height`）は
  提案する。系統AでTH004側に既知高さ名表を足すと
  揃う。
- TH028（compose未定義名、空白名含む）には具体策・
  「もしかして」がない。TH033側は提案する。
- tokens `val` の `funits == funits` TH104には具体策
  がない。px形には「tokensに置けるのはfunitsだけ」
  の具体策がある。
- glyph内 `advance = ...;` のTH001は一般文面で、
  metricsブロックへの案内がない。空 `compose()` の
  TH001も一般文面で、成分が1つ以上要る旨の案内が
  ない。
- 空値CLIのenum・真偽系エラー文面は既に具体的
  （`invalid choice: ''` 等）で、摩擦は見つからな
  かった。パス系空値は無言で取り消しになる点のみ
  系統Dの判断材料。

## 申し送り

8件とも仕様判断・受理範囲変更・中核診断詳細拡張が
要るため未変更。残FAIL・既知制限はLIMITATIONS.mdの
とおり残る。GA・凍結・完了宣言ではない。
