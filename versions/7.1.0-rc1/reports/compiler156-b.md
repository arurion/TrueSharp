# compiler156 系統B（前弾申し送り処理）

beta2保守モード。能動的FAIL掘りはせず、版番号・仕様・
診断コード・診断位置・受理範囲・生成意味論は変更して
いない。本系統の担当は
`test_compiler156_handoff_b.py` と本報告のみで、本体
コードには触っていない（`diag_catalog.py` はA系統担当
のため、表示摩擦は候補として記録するに留めた）。
判断待ち8件はcompiler155とは別の判別変形で再測定し、
現行挙動を固定＋判断材料を整理した。仕様判断・受理
範囲変更・中核診断詳細拡張が要るものは未変更で
申し送る。
新規 `test_compiler156_handoff_b.py` は単独実行
**128/128 PASS**（exit 0）。正常入力helloの生成バイトは
既知SHA-256（`9d2643200f39f2b7…`）と一致。

## 判断待ち8件の再測定（未変更、判断材料）

1. 床除算 `//` 尾: 残りの複合代入・論理・比較の
   二項専用尾 `/= y;`・`&= y;`・`|= y;`・`** y;`・
   `&& y;`・`|| y;`・`== y;`・`< y;`・`>= y;`・
   `>> y;` と後置 `y++;`・`y--;`、単項 `+y;`、
   文字列・配列リテラル尾 `"s";`・`[1,2];`、裸の
   `;` は次行（2:1）のままでヒントなし。式として
   読める尾 `-y;`・`true;`・`y[0];`・`Tokens.w;`・
   `(y + 1) * 2;` は `//` 位置（1:39）へ寄り
   ヒント付き。代入文の文脈（`x = 7 // y;` 対
   `x = 7 // %= y;`）でも同じ分かれ方で、var初期化
   固有ではない。前置 `--y;`（前弾）は寄るが後置
   `y--;` は寄らず、寄せは尾の先頭トークン列の形で
   決まっている。寄せの拡大は表示側の判断で未変更。
2. 空値CLI: 空白のみの値は空値ではない。
   `--format " "`・`--profile " "`・`--mode " "`・
   `--stab-host-time " "`・`--selector-band " "`／
   タブはrc 2、パス系 `--input-font " "`・
   `--config " "`・`--outline-json " "` は字面どおり
   のパスとして不在rc 2（取り消しにならない）。
   例外は `--check` 下の `-o " "` で、開かれないため
   rc 0。有効値の後の空値（`--format json
   --format=`、`--selector-band none
   --selector-band=`）もrc 2。取り消しの後に不正値を
   再指定すると再びrc 2（`--input-font=
   --input-font nope.ttf`）で、取り消しは順序依存・
   最後勝ち。空のソース位置引数はrc 2。分類
   （enum・数値は拒否、パス空値は取り消し、空白は
   字面）は例外なく一貫。パス空値のエラー化は現行の
   取り消し利用を壊すため判断待ち。
3. 複数compose TH050: 4成分の3+1・1+3・2+2分割は
   単一composeとバイト同一（SHA-256先頭
   `afb2de42975569cb`）。複合グリフへmetricsを付けた
   形でも分割と単一は同一（`300574932f38726f`）。
   セレクタ文は分割composeの間・後だけでなく前でも
   TH032。空composeを2本目・1本目に置く形は成分
   案内付きTH001で、分割等価性は空成分へは広がら
   ない。TH050化は仕様判断待ち。
4. TH068候補混入: 異なる値のWidth二重指定、
   Height対Align（順序によらず）、Rightmostの
   Align対Widthは診断が2本目・候補が1本目だけの
   正確な名指しになる。Align＋Width＋Heightの三つ
   巴では最初の競合（Width）だけが報告される。
   混入は同軸の余分な文で増え、Align3本の後の
   Widthでは候補にAlign3本全部、Width→Align→
   Width（同値）では両Widthが候補に入る。
   Baseline＋CapHeightの同時Alignは受理される。
   正確な競合相手の名指しは中核の診断詳細拡張待ち。
5. TH002再分類: CapHeightアンカー＋Baseline、
   Extremes.Bottomアンカー＋Top、
   Extremes.Rightアンカー＋Leftの3組とも
   「アンカー線に平行なShiftは可、垂直はTH002」で
   一貫。HorizontalBarアンカー＋CapHeight ShiftYも
   TH002。`ShiftY(0.px)` でもTH002で、ゼロ量は
   免除にならない。LeftmostアンカーではBaseline
   ShiftYは可・ShiftXはTH002で、軸規則はアンカーの
   軸で決まる。仕様判断待ち。
6. 高さセレクタ名: `TypoDescender`・`WinDescent`・
   `Descender`・`Ascender`・`CapLine`・
   `CapHeightLine`・`Cap_Height`・`CAPHEIGHT`・
   `BASELINE`（TH004）は既にBaseline／CapHeight
   案内が出る。`BaselineLine`（TH004）と
   `xHeightLine`・`meanline`・`sCapHeight`
   （TH010）は「もしかして」候補のみ。
   `XheightLine`・`OS2Ascender` は高さ線案内も
   候補もなく一般のContour案内のみ。`x-height` は
   減算として読まれTH010で具体策なし。分類
   （大文字始まりTH004／小文字始まりTH010）は
   不変で、高さセレクタ追加・別名受理は仕様判断
   待ち。
7. 空白入りグリフ名・文字列リテラル: `\t`・`\n`・
   `\"`・`\\` エスケープは受理される。`\b`・
   `\f`・`\v`・`\a`・`\e` は一般TH001文面のみで
   拒否。リテラルのタブ・アクセント付き・CJK・
   絵文字を含む名前は受理され、metricsとは字面
   どおりにだけ一致する。不正エスケープはmetrics・
   composeの名前でも同じ一般TH001。名前は字面
   どおり同一性判定され正規化されない。文字列
   リテラル仕様の判断待ち。
8. tokens px演算: `val` の `1.px * 2`・`2 * 1.px`・
   `1.px + 1.funits`・`(1.px + 1.px)`・
   `cast<px>(1)` はTH104。`val` への型注釈
   （`val a: px = 1.px;`）はTH001で専用ヒント付き。
   const pxをWidth／Heightの `ConstrainTo` に使う
   形はTH104ではなくTH036（CVT文脈）。prepの
   `var x: px = 1.px;` とconst pxのShiftYは受理。
   pxが禁じられるのはtokens `val`（CVT登録値）と
   CVT要求箇所で、px型の格納自体ではない。
   tokens px値の受理は仕様判断待ち。

## 表示摩擦の候補（未修正、A系統／次弾向け）

`diag_catalog.py` は本系統の担当外のため、現行挙動を
テストに固定したうえで、表示だけで直せるかの材料を
整理する。いずれも診断コード・位置・受理範囲を
変えず具体策の追加だけで直せる見込み。

1. 空composeの複数行ブロックコメント形
   `compose(/*`＋改行＋`x`＋改行＋`*/);`（診断位置
   3:3）と2行形 `compose(/*x`＋改行＋`y*/);`
   （2:4）は成分案内が出ず一般文面。一方、行コメント
   形 `compose(//x`＋改行＋`);` と改行だけの形には
   成分案内が出る。複数行ブロックコメント形だけが
   取り残されており、表示側の判定条件の拡充で直せる
   見込み。
2. glyph内 `AdvanceWidth`・`advance_width`・`LSB`・
   `WIDTH` に加え `Advance`・`RSB`・
   `LeftSideBearing`・`Advance_Width`・`bearing` の
   代入もTH010で具体策が一切ない。metrics案内の
   対象語表の拡充で直せる見込み。
3. `metrics("hh")`（宣言は `glyph("H")`）は
   「もしかして」候補が出ないが、`"HH"`・`"Hh"`・
   `"hH"` では候補 `H` が出る。全小文字＋長さ違い
   の組み合わせだけが掛からず、候補判定の大小文字
   正規化の拡充で直せる見込み。
4. グリフ名の `\b`・`\f`・`\v`・`\a`・`\e`
   （前弾の `\r`・`\0`・`\'`・`\q`・`\x` も同様）
   エスケープは一般TH001文面のみで、metrics・
   composeの名前でも同じ。受理されるのは `\t`・
   `\n`・`\"`・`\\`（と `\u` は専用ヒント付き
   拒否）で、許容エスケープの列挙を具体策に足す
   だけで直せる見込み。
5. `XHeightLine` は高さ線案内ではなく
   「もしかして `CapHeight`」のみ。隣接形の
   `CapHeightLine` には高さ線案内が出る一方、
   `XheightLine` は案内も候補もない。x-height系の
   名前を高さ線案内の対象語へ足すだけで直せる
   見込み（高さセレクタ自体の追加は仕様判断のまま）。

## テスト

- 新規 `test_compiler156_handoff_b.py` 128/128 PASS
  （判断待ち再測定・表示候補の現行固定・helloバイト
  固定）。A系統の `diag_catalog.py` 更新が並行して
  入った後の状態で実行し、全PASSを確認した。
- 統合回帰・受け入れ・ZIP・push・gitは統合担当に
  委ねる（本系統では実行していない）。

## 申し送り

判断待ち8件は仕様判断・受理範囲変更・中核診断詳細
拡張が要るため未変更。表示候補5件は `diag_catalog.py`
担当系統へ申し送る。残FAIL・既知制限はLIMITATIONS.md
のとおり残る。GA・凍結・完了宣言ではない。
