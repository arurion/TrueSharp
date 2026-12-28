# compiler160 系統B（前弾申し送り処理）

beta2保守モード。能動的FAIL掘りはせず、版番号・仕様・
診断コード・診断位置・受理範囲・生成意味論は変更して
いない。判断待ち8件はcompiler159とは別の判別変形で
再測定し、現行挙動を固定＋判断材料を整理した（本体
コード未変更）。`diag_catalog.py` は系統Aが編集中
（測定中に6801→7210行へ増加、`truesharp.py` が一時的に
壊れた状態も観測）のため直接編集せず、表示摩擦は候補
として具体文案まで下に書いた（統合時に具体策追加のみで
取り込む想定。診断コード・位置・受理範囲・生成バイトは
不変）。新規 `test_compiler160_handoff_b.py` は単独実行
**176/176 PASS**（exit 0、一時破損中の初回146/176は
復旧後に全件再実行してPASS）。関連既存
`test_compiler159_handoff_b.py` も **167/167 PASS**。
正常入力helloの生成バイトは既知SHA-256
（`9d2643200f39f2b7…`）と一致。

## 判断待ち8件の再測定（未変更、判断材料）

1. 床除算 `//` 尾: 演算子・キーワード尾 `** y;`・
   `?? y;`・`?.y;`・`->y;`・`=> y;`・`::y;`・`..y;`・
   `&& y;`・`|| y;`・`== y;`・`< y;`・`while y;`・
   `else y;`・`match y;`・`await y;` は次行（2:1）の
   ままでヒントなし。文脈ではtokens val（1:28）・
   metrics advance（1:30）・while条件（1:33）・return
   （1:33）・cast引数（1:33）・when帯（1:43）・括弧内
   （1:24）・fn呼び出し引数（2:25）が `//` 位置へ寄って
   ヒント付きだが、ConstrainTo引数（2:61）とContour
   添字（1:22）は位置だけ寄ってヒントなし、compose成分
   （2:1）は寄せ自体がない。引数文脈のヒント欠けは
   159のShiftY引数と同系統。寄せ・ヒント拡大は表示側
   の判断で未変更。
2. 空値CLI: `--config=`・`--config ""` は取り消しで
   rc 0（`--no-config` とも衝突しない）。パス系
   `--output ""`・`--outline-json ""`・`--input-font ""`
   も取り消しでrc 0。列挙は `--format JSON`・
   `--format=`・`--profile AUTO`・同 `" auto"`、有効値の
   後の `--mode=`、略記 `--out=` がrc 2（大文字小文字
   区別・トリミングなし・空で救われない）。一方
   `--selector-band` は `0`・`1_000`・`" 100"`・`None`
   がrc 0（数値はPython int解釈で下線・前置空白可、
   noneは大文字混じりも可）で、`-1`・`0x10` はrc 2。
   略記 `--form json` は受理。空白のみ・コメントのみの
   stdinソースはrc 0で警告付き生成。パス空値の
   エラー化は現行の取り消し利用を壊すため判断待ち。
3. 複数compose TH050: 3成分分割（1+2・1+1+1とも）、
   重複成分の分割、オフセット付き分割はいずれも単一形
   とバイト同一。オフセットを入れ替えるとバイトが
   変わる（成分とオフセットの対応は意味を持つが分割
   自体は無害）。重複宣言の対照はkerning pair重複が
   TH050、tokens const・tapeの重複はTH011、fn重複は
   TH018。TH050化は仕様判断待ち。
4. TH068候補混入: Width→Align→Width（異なる値）と
   Align→Width→Width（異なる値）は外側2本が候補。
   Width→Height→Width（異なる値）とHeight→Width→
   Height（異なる値）は正確で、無関係な軸の拘束は候補
   に入らない。Width異なる値→2本目と同値では2本目が
   報告され候補は1・3本目。Rightmost→Leftmost異なる値
   →Rightmost異なる値も外側2本が候補。同値Height
   3本は受理。Baseline／CapHeightの後のWidth競合は
   正確。HorizontalBar Align→Height→Align→Height
   （異なる値）は候補3本。正確な競合相手の名指しは
   中核の診断詳細拡張待ち。
5. TH002再分類: Extremes.Bottomアンカー＋Leftは
   ShiftX可・ShiftYがTH002、Extremes.Rightアンカー＋
   TopはShiftXがTH002・ShiftY可で「平行可・垂直
   TH002」が159と一貫。Baselineアンカーへの
   HorizontalBar.Middle ShiftX／ShiftY、Leftmost
   アンカーへのLeftmost ShiftX／ShiftYはTH002ではなく
   TH014（点ではないセレクタへのShift）。HorizontalBar
   アンカー＋Baseline ShiftX、垂直Shift量0・10pxは
   受理。仕様判断待ち。
6. 高さセレクタ名: `Xheight`・`CAPHEIGHT`（TH004）と
   `xHeight`（TH010）は既にBaseline／CapHeight案内が
   出る。`xheight`・`baseLine`（TH010）は「もしかして」
   候補のみ。降下側・行間系の `sTypoDescender`・
   `usWinDescent`・`typoDescender`・`hheaDescender`・
   `descenderDepth`・`typoLineGap`・`winAscent`・
   `winDescent`・`overshootLine`・
   `underscorePosition`（TH010）は測定時点で高さ線
   案内も候補もなかった（下の表示候補1）。159で入った
   上昇側（typoAscender等）との非対称。高さセレクタ
   追加・別名受理は仕様判断待ち。
7. 空白入りグリフ名・文字列リテラル: `\r`・`\u`
   エスケープと単一引用符名は具体策付きTH001。
   絵文字・結合文字単独・NBSP入り・ZWSP入り・
   スラッシュ付き・コロン付き名は受理される。100文字名
   はTH043（1〜63バイト制限）。prepの文字列・文字
   リテラルは具体策付きTH001。一方BOM入り名と、
   glyph／compose名の文字列連結 `"H" + "x"` は素の
   TH001（下の表示候補7）。文字列リテラル仕様の
   判断待ち。
8. tokens px演算: `const` のpx単独は受理。`val` の
   `1.px * 2`・`2.px / 1.px`、metrics lsb／rsbのpx、
   kerningのpx直接、ConstrainToへのpxリテラル、
   composeオフセットのpx直接はいずれもTH104。
   `val` の `cast<funits>(1.px)` はTH044、ConstrainTo
   へのconst pxはTH036。prepのpx比較、fnのpx戻り値、
   `val` の `40.funits * 2`、アンカー付きShiftYへの
   const pxは受理される。pxが禁じられるのはtokens
   `val`（CVT登録値）とCVT／funits要求箇所で、px型の
   格納・演算・変位使用自体ではない。tokens px値の
   受理は仕様判断待ち。

## 表示摩擦候補（具体文案付き、統合時に取り込み想定）

いずれも実測で具体策なしを確認したもので、診断
コード・位置・受理範囲・生成バイトを変えず具体策
追加だけで直せる。文案はそのまま具体策として入れ
られる形で書いた。系統Aの追記と重複・競合する場合は
統合時に調整し、`test_compiler160_handoff_b.py` の
素ピンを新文面ピンへ更新すること（期待緩和ではなく
文面追随で、診断コードと件数は同じ）。対照として
裸セレクタ `Bottommost`・`Upper`（TH004）は既に
具体策が出ることを実測し、テストでは現行文面で
ピンした（候補には数えない）。

1. 高さ名の降下側・行間系（TH010）: 159候補6と同じ
   既存高さ線案内リストへの名前追加で直せる。
   対象 `sTypoDescender`・`usWinDescent`・
   `typoDescender`・`hheaDescender`・
   `descenderDepth`・`typoLineGap`・`winAscent`・
   `winDescent`・`overshootLine`・
   `underscorePosition`。文案は既存形に合わせ
   「`sTypoDescender` セレクタはありません。名前の
   ある水平線は Baseline と CapHeight だけです。
   その高さは Contour[i].Extremes.Top / .Bottom で
   拘束してください。」
2. glyph内項目名（TH010、159のcmap／encodingと同系統）:
   - `glyphId`・`gid`: 「`glyphId` という変数は宣言
     されていません。グリフIDの項目はなく、グリフは
     glyph("名前") の名前で識別します。」
     （`gid` も同文で名前を差し替え。）
   - `xMin`・`bbox`: 「`xMin` という変数は宣言されて
     いません。輪郭の外接矩形の項目はなく、辺は
     Contour[i].Extremes.Left / .Right / .Top /
     .Bottom で拘束してください。」
     （`bbox` も同文で名前を差し替え。）
   - `unicodeValue`・`charCode`・`postName`:
     「`unicodeValue` という変数は宣言されていません。
     文字コード・post名の項目はなく、割当はグリフ名
     （文字／post名）で決まります。」
     （他も同文で名前を差し替え。）
   - `component`: 「`component` という変数は宣言されて
     いません。複合グリフの成分は compose("A",
     "acute"); と書いてください。」
   - `points`・`outline`: 「`points` という変数は宣言
     されていません。輪郭そのものの項目はなく、輪郭は
     輪郭JSON／入力フォントから来て、拘束は
     Contour[i].Extremes.* で書きます。」
     （`outline` も同文で名前を差し替え。）
3. metrics内項目名（TH001、159の項目名案内と同系統）:
   - `leftBearing`: 「左サイドベアリングは `lsb` です
     （例: lsb = 40.funits;）。」
   - `rightBearing`: 「右サイドベアリングは `rsb` です
     （例: rsb = 40.funits;）。」
   - `tsb`・`bsb`・`topSideBearing`・
     `verticalAdvance`: 「metricsに `tsb` の項目は
     ありません。項目は advance / lsb / rsb だけです
     （縦書きの送り・ベアリングは宣言できません）。」
     （他も同文で名前を差し替え。159のadvanceHeight
     案内と同形。）
   - `advanceX`: 「横の送り幅は `advance` です
     （例: advance = 600.funits;）。」
   - `origin`・`vOrigin`: 「metricsに `origin` の項目は
     ありません。項目は advance / lsb / rsb だけです。」
     （`vOrigin` も同文で名前を差し替え。）
4. 型名（TH051、159のem型案内と同系統）:
   - `length`: 「`length` 型はありません。フォント単位は
     funits、変位は px、計算は int で書いてください。」
   - `decimal`・`fixed`・`F2Dot14`・`float32`:
     「`decimal` 型はありません。浮動小数・固定小数型は
     なく、計算は int、フォント単位は funits、変位は
     px で書いてください。」（他も同文で名前を差し替え。）
   - `word`: 「`word` 型はありません。整数は int で
     書いてください。」
   - `text`: 「`text` 型はありません。文字列型はなく、
     文字列リテラルは glyph("...") 等の名前指定だけに
     使えます。」
   - `auto`: 「`auto` 型はありません。型を書くか、
     型注釈自体を省略してください（例: var x = 1;）。」
5. トップレベルブロック・キーワード誤記（TH001、159の
   ブロック誤記案内と同系統）:
   - `preps`・`prepare`: 「`preps` ブロックはありません。
     初期化は prep { ... } です。」
     （`prepare` も同文で名前を差し替え。）
   - `fpgms`: 「`fpgms` ブロックはありません。関数は
     fpgm { fn 名前(...) -> 型 { ... } } です。」
   - `cvts`・`tokenss`: 「`cvts` ブロックはありません。
     定数・寸法は tokens { val 名前 = 80.funits; }
     です。」（`tokenss` も同文で名前を差し替え。）
   - `metricss`: 「`metricss` ブロックはありません。
     送り幅・サイドベアリングは metrics("名前")
     { advance = 600.funits; } です。」
   - `kernings`: 「`kernings` ブロックはありません。
     カーニングは kerning { pair("H", "A") =>
     -40.funits; } です。」
   - `proc`・`sub`（fpgm内）: 「`proc` はありません。
     関数は fpgm 内に fn 名前(...) -> 型 { ... } と
     定義してください。」（`sub` も同文で名前を
     差し替え。159のfunc案内と同形。）
6. 裸セレクタ（159のMiddle案内と同系統）:
   - `Left`・`Right`・`Top`・`Bottom`（TH010）:
     「`Left` セレクタはありません。輪郭の左辺は
     Contour[i].Extremes.Left で拘束してください。」
     （他も辺名を差し替え。）
   - `Leftmost`・`Rightmost`（TH010）:
     「`Leftmost` セレクタはありません。縦画の左端は
     VerticalPair.Leftmost で拘束してください。」
     （`Rightmost` は右端／VerticalPair.Rightmost。）
   - `Width`（TH010）: 「`Width` セレクタはありません。
     幅は VerticalPair.Leftmost.Width.ConstrainTo
     (Tokens.名前) で拘束してください。」
   - `Extremes`（TH010）: 「`Extremes` セレクタは
     ありません。輪郭の辺は Contour[i].Extremes.Left /
     .Right / .Top / .Bottom で拘束してください。」
   - `Contour`（TH014）: 「`Contour` だけでは拘束
     できません。輪郭番号を付けて Contour[0].Extremes
     .Left のように書いてください（iは0始まり）。」
   - `VerticalPair`（TH014）: 「`VerticalPair` だけでは
     拘束できません。VerticalPair.Leftmost /
     .Rightmost のように端を指定してください。」
   - `HorizontalBar`（TH014）: 「`HorizontalBar` だけ
     では拘束できません。横棒の中央は
     HorizontalBar.Middle で拘束してください。」
7. 文字列名のBOM・連結（TH001）:
   - BOM入り名: 「グリフ名にBOM（U+FEFF）は使えません。
     BOMを取り除いて文字そのものか post 名で書いて
     ください。」
   - glyph／compose名の連結 `"H" + "x"`:
     「グリフ名の文字列連結はありません。名前は1つの
     文字列リテラルで書いてください（例:
     glyph("Hx")。composeの成分は引数を分けて
     compose("H", "x") と書きます）。」

## テスト

- 新規 `test_compiler160_handoff_b.py` 176/176 PASS
  （判断待ち再測定・表示候補の素ピンと誤発火対照・
  helloバイト固定）。測定・実行中に系統Aの編集により
  `diag_catalog.py` の増加と `truesharp.py` の一時的な
  破損（初回146/176）も観測したが、復旧後に全件
  再実行してPASSを確認した。
- 関連既存 `test_compiler159_handoff_b.py` 167/167 PASS。
- 旧テスト変更・期待緩和は行っていない。系統Bで
  触ったファイルは新規テストと本報告のみ。
- 統合回帰・受け入れ・ZIP・push・gitは統合担当に
  委ねる（本系統では実行していない）。

## 申し送り

判断待ち8件は仕様判断・受理範囲変更・中核診断詳細
拡張が要るため未変更。表示候補7系統は統合時に
具体策追加のみで取り込み、素ピンを新文面ピンへ
更新すること。残FAIL・既知制限は
LIMITATIONS.mdのとおり残る。GA・凍結・完了宣言では
ない。
