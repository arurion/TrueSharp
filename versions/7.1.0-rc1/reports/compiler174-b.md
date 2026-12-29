# compiler174 系統B（前弾申し送り処理）

beta2保守モード。能動的FAIL掘りはせず、版番号・仕様・
診断コード・診断位置・受理範囲・生成意味論は変更して
いない。判断待ち8件はcompiler173とは別の判別変形で
再測定し、現行挙動を固定＋判断材料を整理した。
表示摩擦13系統263件（素228件＋もしかしてのみ35件）は
`diag_catalog.py` へ独立した表・分岐
（`_C174_B_*` 表と `_compiler174_handoff_b_hint`）による
具体策追加のみで修正した（編集直前に再読し、系統Aの
`_C174_A_*` 変更は上書きしていない）。正常入力helloの
生成バイトは既知SHA-256
（`9d2643200f39f2b7356ff70b84173395e4befa2e69bff87dfb8edf9a2f4a2004`）
と一致。263件は取り込み前後で診断コード・位置・
終了コードを照合し差分0（全件、素／もしかしてのみ→
具体策付き）。

## 判断待ち8件の再測定（未変更、判断材料）

1. 床除算 `//` 尾: `<< y;`・`>> y;`・`** y;`・
   `-> y;`・`=> y;`・`?.y;`・`::y;`・`...y;`・
   `y?;`・`++y;`・`y += 1;`・`y = 1;`・`{ y; }`・
   `@y;`・`#y;`・`$y;`・`\y;`・`'a';`・`.5;`・
   `y::z;`・`y->z;`・`y?.z;` は次行（2:1）のままで
   ヒントなし。一方 `true;`・`false;`・`null;`・
   `Tokens.a;`・`cast<int>(y);`・`ppem;`・`y[0];`・
   `y(1);`・`0x10;`・`0b10;`・`1_000;`・`5.;` は
   `//`（1:39）へ寄ってヒント付き（リテラル・
   メンバー・添字・呼び出し形は寄り、演算子・
   代入・記号で始まる尾は寄らない。173で寄った
   `--y` に対し `++y` は寄らない非対称が残る）。
   文脈ではfor条件（1:35）・if条件（1:30）・return
   （1:33）・tokens val（1:28）・metrics lsb／rsb
   （2:32）・compose yオフセット（1:48）・ShiftX引数
   （1:49）・ConstrainTo引数（1:54）・tape長
   （1:20）・when条件（1:20）がヒント付きだった。
   寄せ・ヒント拡大の是非は表示側の判断で未変更。
2. 空値CLI: `--outline-json=`・`--config=`・`-o ''`・
   接頭辞省略 `--con ''` はrc 0（空値取り消しは
   パス系だけ、173の `--input-font=` 等と一貫）。
   列挙・数値系の空値（`--profile=`・`--mode=`・
   `--selector-band=`・`--stab-host-time=`）と真偽
   フラグへの `=`（`--no-verbose=`・`--quiet=`・
   `--no-quiet=`・`--check=`・`--verb=`）はrc 2。
   接頭辞省略は `--verb` がrc 0だが `--prof ''`・
   `--form ''`・`--sel ''`・`--stab ''` はrc 2、
   曖昧な `--out ''` もrc 2。`--selector-band` は
   `00`・`+1`・`01`・`' 1'`・`'1 '`・`nOnE`・
   `65535`・`65536` がrc 0だが `no`・`null`・`off`
   はrc 2（数値は空白・符号を許すが、173のとおり
   noneは空白を許さない非対称）。列挙値の空白付き
   （`--format ' text'`・`--profile ' auto'`）は
   rc 2。`--output -` はrc 0、`--config -` はrc 2。
   空・空白のみ・行コメントのみ・タブのみ・
   ブロックコメントのみ・BOM＋コメントのstdinは
   警告付きrc 0、CRのみ・VT・FSのみはTH001でrc 1。
   パス空値のエラー化は現行の取り消し利用を壊すため
   判断待ち。
3. 複数compose TH050: 4成分の1+3・3+1・2+2・
   1+1+1+1分割はいずれも単一形とバイト同一
   （SHA-256先頭 `8dda45bfd840a326`）、負オフセット
   付き2成分の分割もバイト同一
   （`e23d1c2deb9d2bb4`）。重複宣言の対照はtokens・
   prep・fpgm・metricsブロック重複、グリフ重複、
   kerning pair重複（同値・異値とも）がTH050、
   compose＋AlignToGridがTH032で、同値・異値の
   ShiftY重複は受理される。ほぼ全ての重複宣言が
   診断される中で複数composeだけが例外であり、
   TH050化は仕様判断待ち。
4. TH068候補混入: Height→Width→Height異なる値、
   Width→CapHeight→Width異なる値、
   Height→Align→Height異なる値、
   Height→Right→Height異なる値は正確（候補は真の
   競合1本）。一方 Width値の3段（w→v→u）、
   Height値の3段、Width／RightmostWidth交差
   （両順）、Width→Height→RightmostWidth→Width
   異なる値、RightmostWidth→Left→RightmostWidth
   異なる値、Width→Right→Width異なる値、同値
   Width／Heightを挟んだ異なる値、
   RightmostWidth→CapHeight→RightmostWidth異なる
   値は候補が混入する（候補2本、診断行より後の行が
   候補に出る形もある）。正確な競合相手の名指しは
   中核の診断詳細拡張待ち。
5. TH002再分類: VerticalPair.Leftmost.Inner・
   Rightmost.Inner・Contour[0].Extremes.Left を
   アンカーとし Extremes.Right へShiftする形は
   ShiftY可・ShiftXがTH002、HorizontalBar.Middle
   アンカーではShiftX可・ShiftYがTH002で173と一貫
   （軸違いのShiftはTH014ではなく未拘束TH002）。
   仕様判断待ち。
6. 高さセレクタ名: `sTypoDescender`・`usWinAscent`・
   `hheaDescent`・`typoAscender`・`typoDescender`・
   `capTop`・`xTop`・`meanTop` は具体策付きTH010
   だった。`ascenderLine`・`Baseline2` 等25件は
   下の表示摩擦で具体策追加した（受理範囲は不変）。
   高さセレクタ追加・別名受理は仕様判断待ち。
7. 空白入りグリフ名・文字列リテラル: `$`・`#`・
   `@`・`\`・`/`・`:`・`=`・`+`・`-`・`_`・`.`・
   タブ・ZWJ・VS16を含む名前、ASCII62文字、
   アンダースコアのみ、数字のみは受理される。
   é20個・é31個、CJK21個、ASCII61文字＋é、空名は
   具体策付きTH043（éはpost正規化で展開されるため
   境界は生バイト数ではない）。`\a`・`\e`・`\s`・
   `\d`・`\w`・`\'`・`\r` エスケープは具体策付き
   TH001、`\"`・`\\`・`\n`・`\t` は受理される。
   文字列リテラル仕様の判断待ち。
8. tokens px演算: constの `8.px % 3.px`・
   `8.px <= 2.px`・`8.px >= 2.px`・`8.px == 2.px`・
   `7.frames + 1.frames`・`8.px * 2`・`2 * 8.px`・
   `8.px / 2`、tape<px>要素へのpx、prepのframes
   変数、px比較からbool constへの参照は受理され、
   valの `8.px + 2.px`・`8.px - 2.px`・`7.frames`・
   `80.funits + 8.px`、metrics advanceへのpx const
   式、ShiftY・compose・kerningへのframesリテラル、
   `cast<frames>(8.px)`・`cast<px>(7.frames)`、
   px変数へのfunitsリテラル、tape<frames>要素への
   pxはTH104、px戻り値へのfunitsはTH017だった。
   包んだconst式（`-Tokens.a`・`(Tokens.a)`・
   `Tokens.a + Tokens.a`）のfunits要求箇所は
   素TH104だったため下の表示摩擦で具体策追加した
   （受理範囲は不変）。pxが禁じられるのはtokens
   `val`（CVT登録値）とfunits要求箇所で、px型の
   格納・演算・比較自体ではない。tokens px値の
   受理は仕様判断待ち。

## 表示摩擦の修正（具体策追加のみ）

いずれも実測で具体策なし（228件）またはもしかして
のみの具体策（35件）を確認したもので、診断コード・
位置・受理範囲・生成バイトを変えず具体策追加だけで
直した。取り込み前後の263件で診断コード・位置・
終了コード差分0を実測した（hello生成バイトは
SHA-256一致）。対照として同名の通常変数（`int64`・
`dateTime`・`box`・`deltas`・`data`・`value`・
`alias`・`drop`・`pin`・`contourCount`・
`glyphWidth`・`leftOrigin`・`spaceWidth`・`Bypass`・
`Expert`・`ascenderLine`・`baseline`・`capHeight`・
`StrapTo`・`Puff`・`kg`・`turn`）と、funits constの
metrics参照、px constの括弧付きShiftYが受理される
ことを実測し、テストでは現行文面でピンした（件数には
含めない）。修正は13系統263件。うち包んだconst式は
素の `Tokens.a` 形だけ案内があった残件である。

1. 高さ線ascenderLine・末尾2名（TH010／TH004）:
   `ascenderLine`・`baselineLine`・`meanline`・
   `ascHeight`・`descHeight`・`os2CapHeight`・
   `sxHeight`・`sCapHeight`・`capheight`・`xheight`・
   `baseline_`・`capHeight_`・`stemHeight2`・`xBase`・
   `sCapHt`（もしかしてのみ）と `ascenderHeight2`・
   `xHeightLine2`・`capBase`・`sAsc`・`sDesc`・
   `sXHt`・`ascender2`・`descender2`（素）、
   `Baseline2`・`CapHeight2`（TH004、もしかして
   のみ）。
2. 型名int64／dateTime／box（TH051）: `int64`・
   `int16`・`int8`・`uint64`・`uint32`・`uint16`・
   `uint8`・`instant`・`bool8`・`point2`（もしかして
   のみ）と `float16`・`decimal128`・`imaginary`・
   `dateTime`・`timeSpan`・`period`・`amount`・
   `price`・`char16`・`wchar`・`vec2`・`vec3`・
   `box`（素）。
3. 固定・接続メソッド（TH014）: `StrapTo`・
   `BandTo`・`RopeTo`・`WireTo`・`CordTo`・`BeltTo`・
   `HarnessTo`・`YokeAt`・`ClaspTo`・`SecureAt`・
   `PinAt`・`AttachAt`・`BindAt`・`LockAt`・`TieAt`
   （素）と `ChainTo`・`StringTo`（もしかしてのみ）。
4. 変形メソッド（TH014）: `Puff`・`Swell`・
   `Jagged`・`Flare`・`Wobble`・`Undulate`・`Coil`・
   `Spiral`・`Knot`・`Braid`・`Tangle`・`Unravel`・
   `Fray`・`Shred`・`Rip`・`Tear`・`Slice`・`Chop`・
   `Dice`（素）と `Rough`（もしかしてのみ）。
5. デルタ・軸トップレベルブロック（TH001）:
   `deltas`・`deltaExceptions`・`ppemRanges`・
   `sizeRanges`・`weightAxes`・`widthAxes`・
   `slantAxes`・`gradeAxes`・`fontAxes`・
   `axisDefinitions`・`masterFonts`・`instanceFonts`・
   `namedMasters`・`designAxes`・`variationAxes`・
   `colorPalettes`・`bitmapSizes`・`strikeSizes`・
   `glyphClasses`・`anchorClasses`・`featureFiles`・
   `kerningClasses`・`markClasses`・`ligatureCarets`。
6. fpgm修飾子キーワード（TH001）: `fileprivate`・
   `closed`・`data`・`value`・`record`・`companion`・
   `unit`・`program`・`library`・`assembly`・
   `manifest`・`resource`・`embedded`。
7. prep修飾子キーワード（TH001）: `alias`・`drop`・
   `send`・`pin`・`box`・`arc`・`rc`・`cell`・
   `lock`・`mutex`・`semaphore`・`channel`・
   `thread`・`task`・`spawn`・`join`・`cancel`・
   `timeout`・`retry`
   （名前:型の形＋prep内限定で、同名の通常変数は
   従来どおり受理）。
8. glyph内寸法・個数項目（TH010）: `curveCount`・
   `anchorCount`・`componentCount`・`bearingLeft`・
   `bearingRight`・`sideBearingLeft`・`glyphWidth`・
   `inkBox`・`emBox`・`underlineThickness`（素）と
   `contourCount`・`glyphHeight`・`capHeight`・
   `baseline`（もしかしてのみ）。
9. metrics内origin／space項目（TH001）:
   `leftOrigin`・`rightOrigin`・`spaceWidth`・
   `wordSpace`・`leftSpace`・`rightSpace`・
   `topSpace`・`bottomSpace`・`innerSpace`・
   `outerSpace`・`glyphAdvance`・`characterAdvance`・
   `setAdvance`・`inkAdvance`・`bearingWidth`・
   `bearingHeight`。
10. 単位サフィックス（TH059）: `.kg`・`.khz`・
    `.mhz`・`.fps`・`.pica`・`.twips`・`.dip`・
    `.rpx`・`.upx`・`.vw`・`.vh`・`.vmin`・`.vmax`・
    `.inch`・`.foot`・`.yard`・`.mile`・`.gram`・
    `.liter`・`.second`・`.minute`・`.hour`・
    `.degree`・`.radian`・`.grad`・`.turn`
    （数字直後の形限定）。
11. セレクタメンバー（TH014）:
    `Contour[0].Left`／`.Right`／`.Top`／`.Bottom`、
    `VerticalPair.Leftmost.Top`／`.Bottom`、
    `VerticalPair.Rightmost.Top`／`.Bottom`、
    `HorizontalBar.Middle.Top.Left`、
    `Contour[0].Extremes.Left.Top`／`.Top.Left`、
    `Baseline.Leftmost`、`CapHeight.Rightmost`。
12. unsafeフラグ（TH012）: `Bypass`・`Override`・
    `Relax`・`AllowAll`・`DisableChecks`・`NoChecks`・
    `UnsafeAll`・`Expert`・`Advanced`・`SkipAll`・
    `ForceAll`・`RawAccess`・`DirectAccess`・
    `FullAccess`・`Unrestricted`・`Permitted`・
    `Authorized`・`Trusted`・`Verified`（素）と
    `IgnoreAll`（もしかしてのみ）。
13. 包んだconst式のfunits要求箇所（TH104）:
    metrics advance／kerning値／compose y
    オフセットへのpx／frames／int constの
    `-Tokens.a`・`(Tokens.a)` 形、bool constの
    `(Tokens.a)` 形、int／bool constの
    `Tokens.a + Tokens.a` 形、compose x
    オフセット・metrics lsbへのpx／int constの
    `-Tokens.a` 形、metrics rsbへのpx／int constの
    `(Tokens.a)` 形の33件（素の `Tokens.a` 形は
    従来どおり案内あり）。

## テスト

- 新規 `test_compiler174_handoff_b.py` **489/489 PASS**
  （exit 0、判断待ち再測定・表示摩擦13系統263件の
  新文面ピンと誤発火対照・helloバイト固定）。
- 前弾 `test_compiler173_handoff_b.py` 再実行は
  **469/469 PASS**（本系統の具体策追加による旧ピン
  破壊なし）。
- 旧テスト変更・期待緩和は行っていない。系統Bで
  触ったファイルは `diag_catalog.py`（独立した表・
  分岐による具体策追加のみ）、新規テスト、本報告
  のみ。
- 統合回帰・受け入れ・ZIP・push・統合報告更新は
  統合担当に委ねる（本系統では実行していない）。

## 申し送り

判断待ち8件は仕様判断・受理範囲変更・中核診断詳細
拡張が要るため未変更。床除算の演算子・代入尾は
未寄せのまま（`++y` は寄らず `--y` は寄る非対称
含む）、空値CLIオプションはパス取り消しとして現行
利用があり判断待ち（`--selector-band` の数値は
空白・符号を許すがnoneは空白を許さない点も含む）、
複数compose文のTH050未診断、TH068正確な競合
名指しは中核の診断詳細拡張待ち、TH002再分類・
高さセレクタ追加・文字列リテラル・tokens px値は
仕様判断待ち。表示摩擦の素ケースはまだ残る（例:
173申し送りの `stemLine`・`sXHeight`・`BaseLine` の
もしかしてのみ）。残FAIL・既知制限はLIMITATIONS.mdの
とおり残る。GA・凍結・完了宣言ではない。
