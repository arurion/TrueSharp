# compiler173 系統B（前弾申し送り処理）

beta2保守モード。能動的FAIL掘りはせず、版番号・仕様・
診断コード・診断位置・受理範囲・生成意味論は変更して
いない。判断待ち8件はcompiler172とは別の判別変形で
再測定し、現行挙動を固定＋判断材料を整理した。
表示摩擦14系統228件（素209件＋誤誘導・不完全19件）は
`diag_catalog.py` へ独立した表・分岐
（`_C173_*` 表と `_compiler173_handoff_hint`）による
具体策追加のみで修正した。正常入力helloの生成バイトは
既知SHA-256
（`9d2643200f39f2b7356ff70b84173395e4befa2e69bff87dfb8edf9a2f4a2004`）
と一致。228件は取り込み前後で診断コード・位置・
終了コードを照合し差分0（全件、素／誤誘導→具体策付き）。

## 判断待ち8件の再測定（未変更、判断材料）

1. 床除算 `//` 尾: `| y;`・`& y;`・`^ y;`・`< y;`・
   `> y;`・`<= y;`・`>= y;`・`== y;`・`!= y;`・
   `&& y;`・`|| y;`・`% y;`・`* y;`・`/ y;`・
   `y++;`・`y--;`・`[0];`・`, y;`・`;`・`}`・`);`・
   `];`・`"a";`・`y y;`・`y`・`+ y;`（空白あり）は
   次行（2:1）のままでヒントなし。一方 `--y;`・
   `y.y;`・`(2);`・`2.5;`・`2.px;`・`2.funits;`・
   `~y;`・`!y;`・`-y;` は `//`（1:39）へ寄って
   ヒント付き（二項演算子・後置・区切りで始まる尾は
   寄らず、前置・メンバー・数値リテラル形は寄る。
   `y++` は寄らず `--y` は寄り、`+ y` は寄らず
   `-y` は寄る非対称が残る）。文脈ではwhile条件
   （1:33）・else本体（1:59）・ShiftY引数（1:30）・
   kerning値（3:39）・metrics advance（2:37）・
   tokens const（1:30）・compose xオフセット（1:38）・
   関数引数（2:25）・tape添字（1:28）・tape代入
   （1:33）がヒント付きだった。寄せ・ヒント拡大の
   是非は表示側の判断で未変更。
2. 空値CLI: `--input-font=`・`--outline-font=` は
   rc 0（空値取り消しはパス系だけ、172の
   `--output=` 等と一貫）。真偽フラグへの `=`
   （`--verbose=`・`--list-references=`・
   `--allow-checksum-mismatch=`・`--no-check=`・
   `--auto-remove-referencing-glyphs=`）はrc 2。
   接頭辞省略は `--inp ''` がrc 0（取り消し）で、
   曖昧な `--outl ''`・`--outline ''` はrc 2。
   `--selector-band` の `'none '`・`' none'` はrc 2
   だが `None`・`NONE` はrc 0（noneだけ大文字小文字を
   許し空白は許さない）、`-1`・`1.5`・`1e3`・`0x10`・
   `' '` はrc 2。列挙値は大文字小文字を区別し
   `--format JSON`・`Json`・`--profile AUTO`・
   `--mode REPLACE`・`--stab-host-time FORBID` は
   rc 2。`--output` は設定後空値・空値後設定とも
   rc 0、`--format` は空値が前後どちらでもrc 2。
   空の位置引数はrc 2、`--output ' '` はrc 0、
   `--config ' '` はrc 2。BOMのみ・CRLFのみのstdinは
   警告付きrc 0、BOM＋グリフはrc 0、shebang・NUL・
   フォームフィード・NBSP・ZWSPのみはTH001でrc 1。
   パス空値のエラー化は現行の取り消し利用を壊すため
   判断待ち。
3. 複数compose TH050: 6成分の1×6・3+3・2+2+2・
   1+5・5+1分割はいずれも単一形とバイト同一
   （SHA-256先頭 `70b9ddf1c9841c65`）。オフセット
   付き3成分の1+2・2+1分割もバイト同一
   （`964f81feec18ba73`）、同一compose文の重複は
   成分を2つ並べた単一形とバイト同一
   （`ac853bfaeab0928c`）。空の `compose()` は
   具体策付きTH001。重複宣言の対照はkerning
   ブロック重複・metrics項目重複（同値・異値とも）が
   TH050、関数重複がTH018、変数・tokens val重複が
   TH011で、kerning pairの逆順・AlignToGrid重複・
   同値ConstrainTo重複・複数グリフでのcomposeは
   受理される。ほぼ全ての重複宣言が診断される中で
   複数composeだけが例外であり、TH050化は仕様
   判断待ち。
4. TH068候補混入: Width→Baseline→CapHeight→Width
   異なる値、Width→CapHeight→Baseline→Width異なる値、
   Height→Left→Height異なる値、Width／Height交差
   （両順）は正確（候補は真の競合1本）。一方
   Width→Align→Width異なる値、Height→CapHeight／
   Baseline→CapHeight→Height異なる値、
   RightmostWidth→Baseline／CapHeight→Baseline→
   RightmostWidth異なる値、RightmostWidth→Align→
   RightmostWidth異なる値、Width値の往復（2通り）、
   Height往復、RightmostWidth→Width→RightmostWidth
   異なる値は候補が混入する（候補2〜3本、診断行
   より後の行が候補に出る形もある）。正確な競合
   相手の名指しは中核の診断詳細拡張待ち。
5. TH002再分類: VerticalPair.Leftmost・Rightmost・
   Contour[0].Extremes.Right をアンカーとし
   Extremes.Left へShiftする形はShiftY可・ShiftXが
   TH002、HorizontalBar.Middle.Top／Bottom・
   Extremes.Top／Bottom・Baseline・CapHeight
   アンカーではShiftX可・ShiftYがTH002で172と一貫
   （軸違いのShiftはTH014ではなく未拘束TH002）。
   仕様判断待ち。
6. 高さセレクタ名: `sTypoAscender`・`os2Ascender`・
   `hheaAscent`・`winAscent`・`cap_height_line`・
   `x_height_line` は具体策付きTH010、
   `sXHeight`・`stemLine` は「もしかして」のみ
   TH010、`BaseLine` は「もしかして」のみTH004
   だった。複数形・末尾3形（`ascenders`・
   `baselines`・`xHeight3` 等22件）は下の表示摩擦で
   具体策追加した（受理範囲は不変）。高さセレクタ
   追加・別名受理は仕様判断待ち。
7. 空白入りグリフ名・文字列リテラル: `%`・`&`・
   `'`・括弧・`*`・カンマ・セミコロン・角括弧・
   波括弧・`<>`・`?`・`!`・`~`・`^`・`|` を含む
   名前、絵文字・結合文字・RTL文字を含む名前、
   ASCII63文字、空白のみ、ドットのみは受理される。
   ASCII64文字、é30個、CJK20個は具体策付きTH043
   （post正規化後の63バイト境界）。`\0`・`\b`・
   `\f`・`\v`・`\x`・`\/`・`\ `・`\U`・`\u0041`
   エスケープは具体策付きTH001。文字列リテラル
   仕様の判断待ち。
8. tokens px演算: constの `8.px / 2.px`・`-8.px`・
   `8.px > 2.px`・`8.px != 2.px`、prepのpx変数への
   px const、px引数、`cast<int>(8.px)`・
   `cast<px>(80.funits)`、valからconstへの参照、
   Inner.ShiftXへのpx constは受理され、constの
   `8.px - 2`・`8 - 2.px`、valの `8.px * 2`・
   `2 * 8.px`・`-8.px`・`8.px / 2`、tape<funits>
   要素へのpx、funits変数へのpxリテラル、metrics
   advanceへのpx式、kerning値・compose y
   オフセットへのpxリテラル、px constからvalへの
   参照、ConstrainToへのpxリテラルはTH104、funits
   戻り値へのpxはTH017だった。px／frames constの
   compose yオフセットとint／bool constのfunits
   要求箇所・非int constのtape長は素TH104だった
   ため下の表示摩擦で具体策追加した（受理範囲は
   不変）。pxが禁じられるのはtokens `val`
   （CVT登録値）とfunits要求箇所で、px型の格納・
   演算・比較自体ではない。tokens px値の受理は
   仕様判断待ち。

## 表示摩擦の修正（具体策追加のみ）

いずれも実測で具体策なし（209件）または誤誘導・不完全な
具体策（19件）を確認したもので、診断コード・位置・
受理範囲・生成バイトを変えず具体策追加だけで直した。
取り込み前後の228件で診断コード・位置・終了コード
差分0を実測した（hello生成バイトはSHA-256一致）。
対照として同名の通常変数（`timestamp`・`date`・
`range`・`point`・`designspace`・`colors`・
`partial`・`future`・`immutable`・`scope`・
`tracking`・`weight`・`emWidth`・`rem`・`percent`・
`Force`・`Strict`・`ascenders`・`baselines`・
`sCap`・`Fold`・`SecureTo`）と、int constのtape長、
funits valのmetrics参照、px constのShiftYが受理
されることを実測し、テストでは現行文面でピンした
（件数には含めない）。修正は14系統228件。うち
px／frames constのcomposeはxオフセットだけ案内が
あった非対称、int／bool constはpx／frames const形
だけ案内があった残件である。

1. 高さ線複数形・末尾3名（TH010）: `ascenders`・
   `descenders`・`xLINE`・`ascLINE`・`sAscender`・
   `sDescender`・`capHt3`・`meanLine3`・`typoAscent`・
   `sCap`（素）と `baselines`・`capHeights`・
   `xHeights`・`sBaseline`・`xHeight3`・`baseline3`・
   `ascLine3`（もしかして誤誘導）。
2. 高さ線複数形・大文字名（TH004）: `AscLines`・
   `BASELINES`・`CapLINE`・`CAPline`・`BASEHT3`
   （汎用raw_pt案内だった）。
3. 型名timestamp／date／point（TH051）:
   `timestamp`・`date`・`time`・`datetime`・`uuid`・
   `guid`・`url`・`uri`・`regex`・`pattern`・
   `range`・`slice`・`span`・`position`・
   `percentage`・`rational`・`money`・`currency`
   （素）と `point`（もしかして誤誘導）。
4. 固定・接続メソッド（TH014）: `SecureTo`・
   `FuseTo`・`LatchTo`・`FixAt`・`BraceTo`・
   `RivetTo`・`ScrewTo`・`NailTo`・`StapleTo`・
   `HookTo`・`TetherTo`・`YokeTo`・`CoupleTo`・
   `SpliceTo`・`GraftTo`・`StitchTo`・`SewTo`・
   `KnitTo`・`WeaveTo`・`HitchTo`・`BuckleTo`（素）と
   `BoltTo`（もしかして誤誘導）。
5. 変形メソッド（TH014）: `Fold`・`Crease`・
   `Dent`・`Deform`・`Morph`・`Crinkle`・`Wrinkle`・
   `Pucker`・`Gather`・`Pleat`・`Drape`・`Sag`・
   `Droop`・`Lean`・`Pivot`・`Swing`・`Sway`・
   `Rock`・`Roll`・`Spin`・`Whirl`・`Crush`（素）と
   `Invert`・`Contract`・`Widen`（もしかして誤誘導）。
6. デザイン空間・カラートップレベルブロック
   （TH001）: `designspace`・`palettes`・`colors`・
   `slants`・`opticalSizes`・`grades`・
   `fontFamilies`・`typefaces`・`subfamilies`・
   `namedInstances`・`variableFonts`・`colorFonts`・
   `bitmapStrikes`・`designSpaces`・`axisMappings`・
   `sourceFonts`・`interpolations`。
7. fpgm修飾子・非同期キーワード（TH001）:
   `partial`・`destructor`・`extension`・`noexcept`・
   `future`・`promise`・`actor`・`requires`・
   `concept`・`protocol`・`mixin`・`aspect`・
   `advice`。
8. prep修飾子キーワード（TH001）: `immutable`・
   `scope`・`deferred`・`computed`・`stored`・
   `observed`・`published`・`binding`・`environment`・
   `persistent`・`ephemeral`・`cached`・`memoized`・
   `derived`・`reactive`・`observable`
   （名前:型の形＋prep内限定で、同名の通常変数は
   従来どおり受理）。
9. glyph内書体スタイル項目（TH010）: `tracking`・
   `leading`・`smallCaps`・`swash`・`stylistic`・
   `ornament`・`numeral`・`figure`・`tabular`・
   `proportional`・`monospace`・`condensed`・
   `expanded`・`italic`・`bold`・`contrast`（素）と
   `weight`（もしかして誤誘導）。
10. metrics内em／ink項目（TH001）: `emWidth`・
    `setWidth`・`characterWidth`・`hBearing`・
    `inkWidth`・`inkHeight`・`emHeight`・`setHeight`・
    `characterHeight`・`emAdvance`。
11. 単位サフィックス（TH059）: `.rem`・`.pc`・
    `.cm`・`.mm`・`.percent`・`.deg`・`.rad`・`.s`・
    `.ms`・`.hz`・`.cell`・`.dot`・`.point`
    （数字直後の形限定）。
12. セレクタメンバー（TH014）:
    `HorizontalBar.Leftmost`／`.Rightmost`、
    `Baseline.Top`／`.Bottom`／`.Left`／`.Right`／
    `.Center`／`.Middle`／`.Inner`／`.Outer`、
    `CapHeight.Top`／`.Bottom`／`.Left`／`.Center`、
    `HorizontalBar.Inner`／`.Outer`、
    `VerticalPair.Top`／`.Bottom`／`.Inner`／`.Outer`／
    `.Leftmost.Center`／`.Rightmost.Center`、
    `HorizontalBar.Middle.Center`／`.Left`／`.Right`、
    `Contour[0].Extremes.Inner`／`.Outer`（素）と
    `Contour[0].Center`（もしかして誤誘導）。
13. unsafeフラグ（TH012）: `Force`・`Unchecked`・
    `AllowOverflow`・`SkipChecks`・`Unsafe`・
    `Permissive`・`Strict`・`Lenient`。
14. const形のfunits／int要求箇所（TH104）:
    compose yオフセットへのpx／frames const、
    metrics advance／lsb／rsb・kerning値・compose
    x／yオフセットへのint／bool const、tape長への
    px／frames／bool／funits constの18件
    （px／frames constのxオフセットとint constの
    tape長は従来どおり案内あり／受理）。

## テスト

- 新規 `test_compiler173_handoff_b.py` **469/469 PASS**
  （exit 0、判断待ち再測定・表示摩擦14系統228件の
  新文面ピンと誤発火対照・helloバイト固定）。
- 前弾 `test_compiler172_handoff_b.py` 再実行は
  **417/417 PASS**（本系統の具体策追加による旧ピン
  破壊なし）。同名の旧ピンがある
  `test_compiler158_handoff_b.py`（179/179）・
  `test_compiler163_handoff_b.py`（259/259）・
  `test_compiler164_handoff_b.py`（346/346）・
  `test_compiler166_handoff_b.py`（367/367）も
  再実行し全PASSだった。
- 旧テスト変更・期待緩和は行っていない。系統Bで
  触ったファイルは `diag_catalog.py`（独立した表・
  分岐による具体策追加のみ）、新規テスト、本報告
  のみ。
- 統合回帰・受け入れ・ZIP・push・統合報告更新は
  統合担当に委ねる（本系統では実行していない）。

## 申し送り

判断待ち8件は仕様判断・受理範囲変更・中核診断詳細
拡張が要るため未変更。床除算の二項・後置尾は未寄せの
まま（`y++` は寄らず `--y` は寄り、`+ y` は寄らず
`-y` は寄る非対称含む）、空値CLIオプションはパス
取り消しとして現行利用があり判断待ち（列挙値の
大文字小文字区別、`--selector-band` のnoneだけ
大文字小文字を許す点も含む）、複数compose文の
TH050未診断、TH068正確な競合名指しは中核の診断
詳細拡張待ち、TH002再分類・高さセレクタ追加・
文字列リテラル・tokens px値は仕様判断待ち。表示
摩擦の素ケースはまだ残る（例: `stemLine`・
`sXHeight`・`BaseLine` のもしかしてのみ）。残FAIL・
既知制限はLIMITATIONS.mdのとおり残る。GA・凍結・
完了宣言ではない。
