# compiler166 系統B（前弾申し送り処理）

beta2保守モード。能動的FAIL掘りはせず、版番号・仕様・
診断コード・診断位置・受理範囲・生成意味論は変更して
いない。判断待ち8件はcompiler165とは別の判別変形で
再測定し、現行挙動を固定＋判断材料を整理した（本体
コード未変更）。`diag_catalog.py` は直接編集せず、
表示摩擦は候補として具体文案まで下に書いた（統合時に
具体策追加のみで取り込む想定。診断コード・位置・
受理範囲・生成バイトは不変）。正常入力helloの
生成バイトは既知SHA-256（`9d2643200f39f2b7…`）と一致。

## 判断待ち8件の再測定（未変更、判断材料）

1. 床除算 `//` 尾: 比較・論理・複合代入尾
   `>= y;`・`== y;`・`> y;`・`% y;`・`>> y;`・
   `&& y;`・`|| y;`・`? y;`・`.y;`・`-> y;`・
   `=> y;`・`, y;`・`/ y;`・`/= y;`・`) ;`・`}`・
   `else { }`・`++ ;`・`-- ;` は次行（2:1）のままで
   ヒントなし。一方 `~y;`・`(y+1);`・`f(y);`・
   `true;`・`0.5.px;`・`80.funits;`・`Tokens.w;`
   は `//`（1:39）へ寄ってヒント付き（165の
   単項・括弧・値尾だけが寄る形と一貫し、二項演算子
   尾は寄らない）。文脈ではtokens val（1:28）・
   metrics lsb／rsb（2:32）・ShiftX引数（1:43）・
   関数引数（2:25）・関数return（1:33）・
   tape／storage／cvt添字（1:21／1:31／1:27）・
   compose第2オフセット（1:48）・ConstrainTo引数
   （2:61）・prep複合代入（1:31）・配列第2要素
   （1:21）・kerning／metrics／glyph内裸の式
   （3:13／2:18／1:77）がヒント付きで、文字列内の
   `//` は受理される。一方トップレベル（1:1）と
   tokens内裸の式（1:10）は素でヒントなし
   （下の表示候補12）。寄せ・ヒント拡大は表示側の
   判断で未変更。
2. 空値CLI: パス系は `--outline-font=`・
   `--config=`・`--output=`・`-o ''`・`--config ''`
   も空値が取り消しでrc 0。`--selector-band` は
   `None`・`NONE`・` 10`・全角数字＋末尾空白が
   rc 0（noneは大文字小文字を問わず、数値は前空白も
   受理される。一方165で `none `・` none` はrc 2
   で、none側の空白は不可のまま）、`-10`・`0x10`・
   `1e3`・`+ 10`・`1__0`・`_10`・`10_` がrc 2。
   列挙値は大文字小文字に厳密（`AUTO`・`JSON`・
   `Replace`・`Relocate`・` text`・` standalone`
   はrc 2）。空白1文字は空値ではなく、
   `--outline-json ' '`・`--input-font ' '` は
   パス不在でrc 2、`--output ' '` は `--check`
   下でrc 0。パス空値のエラー化は現行の取り消し
   利用を壊すため判断待ち。
3. 複数compose TH050: 4成分の3+1・1+3・2+2・
   1+1+1+1分割と、同成分・同オフセット三重複の
   1+2分割はいずれも単一形とバイト同一。重複宣言の
   対照はmetrics・glyph・tokens／prep／fpgm／
   kerningブロック・kerning pairの重複が全て
   具体策付きTH050、compose＋幾何拘束が具体策付き
   TH032、空compose＋実composeが具体策付きTH001
   （成分1つ以上）、第2composeでの自己composeが
   素のTH026。ほぼ全ての重複宣言がTH050で診断
   される中で複数composeだけが例外であり、TH050化
   は仕様判断待ち。
4. TH068候補混入: Width→Top／Bottom→Width異なる値、
   Height→Left／Right→Height異なる値、
   RightmostWidth→CapHeight→RightmostWidth異なる値、
   Width→Height→Width異なる値、Height→Width→
   Height異なる値は正確（候補は真の競合1本）。
   一方Width→Left→Width異なる値、Height→Baseline→
   Height異なる値、RightmostWidth→Right／Baseline→
   RightmostWidth異なる値（Right経由は診断行が
   Right行で候補に後続のRightmostWidth行も入る）、
   同値→異なる値→同値の2形、異なる値→異なる値→
   同値、Width／RightmostWidth交差の2形は候補が
   混入する。正確な競合相手の名指しは中核の診断
   詳細拡張待ち。
5. TH002再分類: HorizontalBar＋Baseline／
   CapHeight、Left＋Right、Top＋Bottom、
   Leftmost＋Baseline、Rightmost＋CapHeightの
   アンカー対はいずれも「平行可・垂直TH002」で
   165と一貫。判別としてContour[1]はTH002ではなく
   TH108（輪郭番号範囲外）、VerticalPair.Rightmost
   へのShiftX／ShiftYは両軸ともTH014（適用不可
   メソッド）になる。仕様判断待ち。
6. 高さセレクタ名: `capTop`・`xLine`・
   `descenderLine`・`figureHeight`・`liningHeight`・
   `overshoot`・`overshootBottom`・`alignmentZone`
   は既にBaseline／CapHeight案内が出て、
   `CAPHEIGHT`・`XHEIGHT` もTH004で同案内が出る。
   `meanHeight`・`ascenderLine`・`baseLine`・
   `stemHeight`・`blueHeight`・`stemLine`・
   `barHeight`・`armHeight`・`halfHeight`・
   `fullHeight` は「もしかして」候補のみ
   （`BaseLine` はTH004で候補のみ）。一方
   `cap_height_line`・`shoulder`・`waist`・
   `crossBar`・`middleLine`・`touchLine` 等16件と
   ステム／ブルー／スナップ系16件は案内も候補も
   ない（下の表示候補1・2。高さセレクタ追加・
   別名受理は仕様判断待ち）。
7. 空白入りグリフ名・文字列リテラル: `\n`
   エスケープ、ZWJ絵文字、異体字セレクタ、NBSP、
   全角空白、ASCII記号24種（`@+:;()[]{}<>=?!#%&*~`
   バッククォート `^|$`）を含む名前は受理される。
   実改行、`\0`・`\x`・`\101` エスケープは
   具体策付きTH001で、使えるエスケープは `\t`・
   `\n`・`\"`・`\\` だけである。一方空名と
   多バイト文字（é）31・32・63文字は具体策付き
   TH043で、上限は文字数ではなくpost正規化後の
   バイト長（1〜63バイト）で決まる。文字列
   リテラル仕様の判断待ち。
8. tokens px演算: `val` の `8.px / 2`・
   `8.px < 2.px` は具体策付きTH104。一方 `const`
   の `8.px - 2.px`・`8.px / 2`・`8.px == 2.px`
   とprepの `8.px % 2` は受理され、prepの
   px+int・int+px・px*px・px/px、metrics advance
   へのpx、kerning値のpx、composeオフセットのpx、
   funits引数へのpxは具体策付きTH104、funits
   戻り値へのpxはTH017、const pxのConstrainToは
   TH036、tape要素へのpxはTH001、storageへのpxは
   TH010。pxが禁じられるのはtokens `val`（CVT
   登録値）とfunits要求箇所で、px型の格納・
   演算・変位使用自体ではない。tokens px値の
   受理は仕様判断待ち。

## 表示摩擦候補（具体文案付き、統合時に取り込み想定）

いずれも実測で具体策なし（候補10は誤誘導）を
確認したもので、診断コード・位置・受理範囲・
生成バイトを変えず具体策追加（誤誘導は文案
差し替え）だけで直せる。文案はそのまま具体策と
して入れられる形で書いた。他系統の追記と重複・
競合する場合は統合時に調整し、
`test_compiler166_handoff_b.py` の素ピン・誤誘導
ピンを新文面ピンへ更新すること（期待緩和ではなく
文面追随で、診断コードと件数は同じ）。対照として
高さ `capTop`、glyph内 `unicode`、metrics内
`leftBearing`、型 `u64`、ブロック `head`、fpgm内
`def`、prep内 `let`、メソッド `Round`、kerning内
`kern`、戻り値型不一致は既に具体策が出ることを
実測し、テストでは現行文面でピンした（候補には
数えない）。候補は12系統159件。

1. 高さ線名の取りこぼし（TH010、165候補1と
   同系統）: 既存高さ線案内リストへの名前追加で
   直せる。対象 `cap_height_line`・`shoulder`・
   `waist`・`crossBar`・`middleLine`・`touchLine`・
   `capLineTop`・`figureLine`・`liningFigure`・
   `oldStyleLine`・`superiorLine`・`inferiorLine`・
   `numeratorLine`・`denominatorLine`・
   `ideographicBaseline`・`mathematicalBaseline`。
   文案は既存形に合わせ「`shoulder` セレクタは
   ありません。名前のある水平線は Baseline と
   CapHeight だけです。その高さは
   Contour[i].Extremes.Top / .Bottom で拘束して
   ください。」
2. ステム／ブルー／スナップ名（TH010、165候補2と
   同系統）: 対象 `blueZoneTop`・`stemZone`・
   `snapTop`・`snapBottom`・`gridZone`・`zoneLine`・
   `snapValue`・`hintZone`・`stemTopLine`・
   `stemBottomLine`・`blueTopLine`・
   `blueBottomLine`・`snapZoneTop`・
   `snapZoneBottom`・`gridZoneTop`・
   `blueZoneHeight`。文案: 「`blueZoneTop`
   セレクタはありません。ブルー値／ステム
   スナップの宣言はなく、名前のある水平線は
   Baseline と CapHeight だけです。寸法は
   tokens { val 名前 = 80.funits; } で持ち、拘束は
   Baseline / CapHeight / Contour[i].Extremes.*
   で書いてください。」
3. glyph内項目名（TH010、165候補3と同系統）:
   対象 `sortOrder`・`className`・`sortIndex`・
   `glyphClass`・`glyphCategory`・`glyphGroup`・
   `glyphTag`・`glyphNote`・`glyphColor`・
   `glyphLayer`・`displayName`・`unicodeName`・
   `productionName`・`friendlyName`・`altName`・
   `alias`。文案: 「`sortOrder` という変数は宣言
   されていません。グリフの順序・分類・名前・
   表示の項目はなく、グリフは glyph("名前") の
   名前と輪郭拘束だけで宣言します（成分は
   compose(...)、寸法は metrics("名前") で書いて
   ください）。」
4. metrics内項目名（TH001、165候補4と同系統）:
   対象 `topBearing`・`bottomBearing`・`xMax`・
   `yMax`・`centerX`・`centerY`・`hOrigin`・
   `bearings`・`leftAdvance`・`rightAdvance`・
   `topAdvance`・`bottomAdvance`・`advanceVector`・
   `kerningValue`・`kernAmount`・`sidebearings`。
   文案: 「metricsに `topBearing` の項目はあり
   ません。項目は advance / lsb / rsb だけです
   （輪郭の辺は glyph 内の Contour[i].Extremes.*
   で拘束し、配置オフセットは compose の @(...)、
   字間は kerning の pair で調整します）。」
5. 型名（TH051、165候補5と同系統）:
   - `signed`・`signedInt`・`unsignedInt`・
     `ubyte`: 「`signed` 型はありません。整数は
     符号付き32ビットの int だけです。」
   - `rect`・`offset`・`table`・`record`・
     `tuple`・`map`・`set`・`dict`・`hash`・
     `reference`: 「`rect` 型はありません。値は
     int / bool / px / funits のいずれかで宣言
     してください。」
6. トップレベルブロック誤記（TH001、165候補6と
   同系統）:
   - `prepTable`・`fpgmTable`・`metricsTable`・
     `kerningTable`・`tokensTable`・`stab`・
     `programs`・`bytecode`・`assembly`・`code`・
     `program`・`routines`: 「`prepTable` ブロック
     はありません。テーブル・プログラムを直接宣言
     する形はなく、prep / fpgm / tokens /
     metrics("名前") / kerning とトップレベルに
     書いてください。」
   - `values`・`dimensions`: 「`values` ブロック
     はありません。寸法は tokens { val 名前 =
     80.funits; }、送り幅は metrics("名前") で
     書いてください。」
7. fpgm内キーワード誤記（TH001、165候補7と
   同系統）: 対象 `handler`・`listener`・
   `observer`・`subscriber`・`publisher`・
   `emitter`・`receiver`・`sender`・`worker`・
   `task`・`thread`・`coroutine`・`iterator`・
   `comparator`。文案: 「`handler` はありません。
   イベント・スレッド・生成子の形はなく、関数は
   fpgm 内に fn 名前(...) -> 型 { ... } と定義
   してください。」
8. prep内キーワード誤記（TH001、165候補8と
   同系統）: 対象 `params`・`arguments`・
   `parameters`・`args`・`kwargs`・`options`・
   `settings`・`data`・`result`・`output`・
   `input`・`temp`・`temporary`・`cache`。文案:
   「`params` はありません。変数は
   `var x: int = ...;` / `val x: int = ...;` と
   書いてください。」
9. メソッド誤記（TH014、165候補9と同系統）:
   - `Lerp`・`Normalize`・`Justify`・`Bind`・
     `Position`・`Place`: 「`Lerp()` メソッドは
     ありません。位置は Baseline / CapHeight /
     Contour[i].Extremes.* の拘束で決まります
     （計算は prep / fpgm の式で書いてください）。」
   - `Flip`・`Skew`・`Grow`・`Shrink`・`Blend`・
     `Mix`・`Tween`・`Ease`・`Smooth`・`Blur`:
     「`Flip()` メソッドはありません。グリフ全体
     の変換はなく、変位は軸ごとに ShiftX(...) /
     ShiftY(...) で書いてください。」
10. kerning内名前の誤誘導（TH001、文案差し替え。
    165候補10の残り）: `kerning { pairKerning
    ("H", "A") => -40.funits; }` 等16件
    （pairKerning／delta／xAdvance／xPlacement／
    yPlacement／pos／positioning／distance／gap／
    tracking／advance／bearing／pairAmount／
    pairOffset／pairSpacing／kernOffset）は
    「ラムダ式はありません。関数は fpgm 内に…」と
    案内され、kerningの書き方に触れない（165で
    14件は修正済みだが、この16件が取りこぼし）。
    文案: 「kerning の項目は pair("H", "A") =>
    -40.funits; の形だけです。`pairKerning` では
    なく pair と書いてください。」（165と同じく
    kerning ブロック内＋`=>`付きで発火させる想定。
    本物のラムダ式の案内は不変にすること。）
11. bool・型の使用箇所（TH104、165候補11と
    同系統）:
    - px引数へ `f(false)`・funits引数へ
      `f(true)`・bool引数へ `f(1)`: 「引数の型が
      合いません。px の引数には 0.5.px、funits の
      引数には 80.funits、bool の引数には
      true / false を渡してください。」（型名は
      実際の仮引数型で差し替えてもよい。165で
      int引数へのtrueは案内済みと対照的。）
    - int変数への `x = true;`・bool変数への
      `x = 1;`: 「代入の型が合いません。int には
      整数、bool には true / false を代入して
      ください（数値で持つなら int で宣言して
      ください）。」
12. `//` のトップレベル・tokens内文脈（TH001、
    165候補12の残り）: トップレベル `7 // 2;`
    （1:1）とtokens内裸の式 `tokens { 7 // 2; }`
    （1:10）は具体策なしで `//` ヒントが出ない
    （kerning／metrics／glyph内の裸の式は既に
    ヒントが出ることと対照的）。文案は既存形と
    同文「`//` は行コメントで、床除算・複合代入
    ではありません（行の残りがコメント化して
    います）。除算は `/`、複合代入は `x /= 2;`
    と書いてください。」（発火は診断位置の行に
    `//` を含む場合に限定し、通常の構文案内は
    不変にすること。）

## テスト

- 新規 `test_compiler166_handoff_b.py` **367/367 PASS**
  （exit 0、判断待ち再測定・表示候補の素ピン／
  誤誘導ピンと誤発火対照・helloバイト固定）。
- 関連既存テストの再実行は統合担当に委ねる
  （本系統では実行していない）。
- 旧テスト変更・期待緩和は行っていない。系統Bで
  触ったファイルは新規テストと本報告のみ。
- 統合回帰・受け入れ・ZIP・push・gitは統合担当に
  委ねる（本系統では実行していない）。

## 申し送り

判断待ち8件は仕様判断・受理範囲変更・中核診断詳細
拡張が要るため未変更。表示候補12系統159件は統合時に
具体策追加（誤誘導は文案差し替え）のみで取り込み、
素ピン・誤誘導ピンを新文面ピンへ更新すること。
残FAIL・既知制限はLIMITATIONS.mdのとおり残る。
GA・凍結・完了宣言ではない。
