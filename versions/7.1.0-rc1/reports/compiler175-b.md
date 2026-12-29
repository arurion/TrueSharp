# compiler175 系統B（前弾申し送り処理）

beta2保守モード。能動的FAIL掘りはせず、版番号・仕様・
診断コード・診断位置・受理範囲・生成意味論は変更して
いない。判断待ち8件はcompiler174とは別の判別変形で
再測定し、現行挙動を固定＋判断材料を整理した。
表示摩擦15系統299件（素280件＋もしかしてのみ16件＋
誤誘導3件）は `diag_catalog.py` へ独立した表・分岐
（`_C175_B_*` 表と `_compiler175_handoff_b_hint`）による
具体策追加のみで修正した（編集直前に再読し、系統Aの
`_C175_A_*` 変更は上書きしていない）。誤誘導3件
（`BASE_LINE2`・`Cap_Line`・`X_Line` の汎用raw_pt案内）
は高さ線の具体策へ差し替えた。正常入力helloの
生成バイトは既知SHA-256
（`9d2643200f39f2b7356ff70b84173395e4befa2e69bff87dfb8edf9a2f4a2004`）
と一致。299件は取り込み前後で診断コード・位置・
終了コードを照合し差分0（全件、素／もしかしてのみ／
誤誘導→具体策付き）。

## 判断待ち8件の再測定（未変更、判断材料）

1. 床除算 `//` 尾: `y--;`・`y++;`・`+y;`・`[y];`・
   `"a";`・`*y;`・`&y;`・`|y;`・`^y;`・`%y;`・
   `/y;`・`<y;`・`;`・`y..z;`・`y, z;`・`var z;`・
   `return y;`・`if (y) { }` は次行（2:1）のままで
   ヒントなし。一方 `~y;`・`!y;`・`-y;`・`(y);`・
   `y.z;`・`0o10;`・`1e3;`・`1.5;`・`=y;`・`int;`・
   `glyph;`・`prep;`・`_y;`・`y_;`・`9y;`・`1px;` は
   `//`（1:39）へ寄ってヒント付き（単項 `-`/`!`/`~`
   と括弧・メンバー・数値・型名・ブロック名は寄るが、
   後置 `++`/`--`・単項 `+`・添字括弧・文字列・
   二項演算子で始まる尾は寄らない）。文脈ではwhile
   条件（1:33）・関数引数（2:25）・添字（1:41）・
   cast引数（1:33）・単項（1:25）・二項右辺（1:27）・
   else-if条件（1:57）・tokens val2件目（1:47）・
   kerning値（3:39）・metrics advance（2:37）・
   ShiftY引数（1:30）がヒント付きだった。
   寄せ・ヒント拡大の是非は表示側の判断で未変更。
2. 空値CLI: `--output=`・`--input-font=`・
   `--outline-json ''`・`--config ''`・`-o=`・
   接頭辞省略 `--inp ''`・`--outp ''`・`--verbos` は
   rc 0（空値取り消しはパス系だけ、174と一貫）。
   `--format=`・`--help=`・`--version=`・`--verbos=`・
   `--check-only`・`--`・`-- --check` はrc 2。
   `--selector-band` は `+0`・`-0`・`NONE`・`None` が
   rc 0だが `' none'`・`'none '`・`'  '`・`0x10`・
   `1e3`・`1.0`・`-1` はrc 2（noneは大文字小文字を
   許すが空白を許さない非対称が残る）。列挙値の
   空白付き（`--profile 'auto '`・`--mode ' replace'`・
   `--format 'text '`）と `--stab-host-time` の
   `0`・`''`・`' 1'`・`+1` はrc 2。BOMのみ・CRLF
   コメントのstdinは警告付きrc 0、FF・NEL・LS・PS・
   NBSP・ZWSP・shebang・CRコメント・入れ子コメントは
   TH001でrc 1、未終了ブロックコメントはTH034。
   パス空値のエラー化は現行の取り消し利用を壊すため
   判断待ち。
3. 複数compose TH050: 5成分の2+3・1+1+1+1+1・4+1
   分割はいずれも単一形とバイト同一
   （SHA-256先頭 `d0430db2d6c93481`）、オフセット付き
   3成分の分割もバイト同一（`061913c4b3f9e206`）。
   重複宣言の対照はval・const・var同名がTH011、
   関数重複がTH018、metrics項目重複・kerningブロック
   重複がTH050で、同成分のcompose二重・AlignToGrid
   重複は受理される。ほぼ全ての重複宣言が診断される
   中で複数composeだけが例外であり、TH050化は
   仕様判断待ち。
4. TH068候補混入: Cap→Width→Width異なる値、
   Width→Top→Width異なる値、Width→Bottom→Width
   異なる値、Height→Left→Height異なる値、
   Width→Height→Height異なる値、
   Height→Width→Width異なる値、Width→Baseline→Width
   異なる値は正確（候補は真の競合1本）。一方
   Height→Top→Height異なる値、Height→Bottom→Height
   異なる値、Width／RightmostWidth交差（両順）、
   4段のWidth・Height、RightmostWidth同値3段、
   Width→Cap→RightmostWidth→Width異なる値、
   Height→Cap→Height異なる値、Height→Baseline→Height
   異なる値は候補が混入する（候補2〜3本、診断行より
   後の行が候補に出る形もある）。正確な競合相手の
   名指しは中核の診断詳細拡張待ち。
5. TH002再分類: Extremes.Bottom・Extremes.Top・
   Baseline・CapHeightをアンカーとしExtremes.Leftへ
   Shiftする形はShiftX可・ShiftYがTH002、
   Extremes.Right・VerticalPair.Leftmost・Rightmost
   アンカーではShiftY可・ShiftXがTH002で174と一貫
   （軸違いのShiftはTH014ではなく未拘束TH002。
   `.Width`／`.Height` アンカー自体はTH014）。
   仕様判断待ち。
6. 高さセレクタ名: `usWinDescent`・`hheaAscender`・
   `sTypoAscender`・`typoLine`・`typoLineGap`・`sCap`・
   `ascTop`・`descBottom`・`capBottom`・`xBottom`・
   `meanBottom` は具体策付きTH010だった。
   `stemLine`・`sXHeight`・`BaseLine`（174申し送り）・
   `winAscentLine` 等36件は下の表示摩擦で具体策
   追加した（受理範囲は不変）。高さセレクタ追加・
   別名受理は仕様判断待ち。
7. 空白入りグリフ名・文字列リテラル: `~`・`` ` ``・
   `!`・`?`・`*`・`(`・`)`・`[`・`]`・`{`・`}`・
   `<`・`>`・`|`・`^`・`%`・`&`・`;`・`,`・`'`・
   絵文字・結合文字・RTL文字・NBSP・ZWSPを含む名前、
   ASCII63文字は受理される。ハングル21個・キリル
   21個・アラビア21個、絵文字16個は具体策付きTH043
   （境界はpost正規化後のバイト数）。`\0`・`\x`・
   `\u`・`\U`・`\/`・`\b`・`\f`・`\v` エスケープは
   具体策付きTH001。文字列リテラル仕様の判断待ち。
8. tokens px演算: constの `8.px < 2.px`・
   `8.px != 2.px`・`7.frames - 1.frames`・
   `7.frames * 2`、`cast<px>(8)`・`cast<int>(8.px)`・
   `cast<funits>(8.px)`・`cast<px>(80.funits)` は
   受理され、valの `8.px * 2`・`2 * 8.px`、metrics
   advanceへのframes const、ShiftXへのframes
   リテラル、ConstrainToへのpxリテラル、kerningへの
   pxリテラル、tape<funits>要素へのpx、funits／
   frames変数へのpx、constの `8.px + 80.funits`・
   `8.px + 7.frames`・`8.px + 2` はTH104、px／frames
   戻り値の取り違えはTH017だった。包んだconst式
   （`+Tokens.a`・`((Tokens.a))`・`-(Tokens.a)`・
   `cast<int>(Tokens.a)`）のfunits要求箇所、ppem帯
   でないwhen条件、tape要素の型違いは素だったため
   下の表示摩擦で具体策追加した（受理範囲は不変）。
   pxが禁じられるのはtokens `val`（CVT登録値）と
   funits要求箇所で、px型の格納・演算・比較・明示
   cast自体ではない。tokens px値の受理は仕様判断待ち。

## 表示摩擦の修正（具体策追加のみ）

いずれも実測で具体策なし（280件）、もしかしてのみの
具体策（16件）または誤誘導の汎用具体策（3件、
`BASE_LINE2`・`Cap_Line`・`X_Line` のraw_pt案内を
差し替え）を確認したもので、診断コード・位置・
受理範囲・生成バイトを変えず具体策追加（誤誘導3件は
差し替え）だけで直した。取り込み前後の299件で診断
コード・位置・終了コード差分0を実測した（hello生成
バイトはSHA-256一致）。対照として同名の通常変数
（`stemLine`・`ulong`・`LashTo`・`Quiver`・
`cmapTable`・`lazy`・`queue`・`shapeCount`・
`originLeft`・`meter`・`FreeAccess`・`winAscentLine`・
`sX`・`ref`・`ptr`・`view`・`label`・`tag`・`flag`・
`mask`・`reader`・`cursor`・`iterator`・`fiber`）と、
when帯・tape<px>／tape<bool>要素、funits constの
metrics参照、px constの括弧付きShiftYが受理される
ことを実測し、テストでは現行文面でピンした（件数には
含めない）。修正は15系統299件。うち包んだconst式は
174で案内が入った `-Tokens.a`・`(Tokens.a)`・
`Tokens.a + Tokens.a` 形の残件である。

1. 高さ線stemLine・BaseLine・winAscentLine
   （TH010／TH004）: `stemLine`・`sXHeight`・
   `xHeightTop`・`capHeightTop`・`baselineTop`・
   `baselineBottom`・`apexLine`・`capheightLine`
   （もしかしてのみ）と `meanLine2`・`ascenderBase`・
   `descenderTop`・`overLine`・`underLine`・
   `footLine`・`headLine`・`ascender2Line`・`asc_ht`・
   `cap_ht`・`x_ht`・`base_ht`・`winAscentLine`・
   `capAscender`・`xDescender`・`meanAscender`・
   `os2TypoAscender`・`os2WinAscent`・`hheaLineGap`・
   `winLineGap`・`sX`・`capAsc`・`xAsc`・`meanAsc`
   （素）、`BaseLine`（TH004、もしかしてのみ）、
   `BASE_LINE2`・`Cap_Line`・`X_Line`（TH004、
   誤誘導の汎用案内を差し替え）。
2. 型名ulong／int128／ref（TH051）: `int128`・
   `uint128`・`bigInt`・`bool32`（もしかしてのみ）と
   `ulong`・`ushort`・`float128`・`decimal64`・
   `char8`・`wchar_t`・`ssize_t`・`imag`・`quat`・
   `mat2`・`vec4`・`view`・`ref`・`ptr`・`label`・
   `tag`・`flag`・`mask`・`qword`・`nibble`・`crumb`
   （素）。
3. 固定・接続メソッド（TH014）: `LashTo`・`TapeTo`・
   `LoopTo`・`GripTo`・`ClingTo`・`ClampAt`・
   `HookAt`・`LashAt`・`CinchTo`・`TrussTo`・
   `BraidTo`・`TwineTo`・`CordAt`・`RopeAt`・
   `ChainAt`・`WireAt`・`BandAt`（素）と `HitchAt`
   （もしかしてのみ）。
4. 変形メソッド（TH014）: `Quiver`・`Shake`・
   `Tremble`・`Melt`・`Drip`・`Smudge`・`Dimple`・
   `Groove`・`Scallop`・`Jiggle`・`Wiggle`・
   `Flicker`・`Pulse`・`Throb`・`Beat`・`Twirl`・
   `Bounce`・`Spring`（素）と `Notch`・`Flute`
   （もしかしてのみ）。
5. OpenTypeテーブル・可変フォントトップレベル
   ブロック（TH001）: `cmapTable`・`glyfTable`・
   `hheaTable`・`maxpTable`・`postTable`・`kernTable`・
   `gposTable`・`gsubTable`・`layoutFeatures`・
   `openTypeFeatures`・`variableAxes`・`designSpace`・
   `bitmapFonts`・`outlineFonts`・`hintingRules`・
   `gaspTable`・`vmtxTable`・`hmtxTable`・`statTable`・
   `fvarTable`。
6. fpgm修飾子キーワード（TH001）: `lazy`・
   `immutable`・`union`・`out`・`inout`・`scoped`・
   `consteval`・`constinit`・`thread_local`・
   `noinline`・`naked`・`interrupt`・`initializer`・
   `finalizer`。
7. prep修飾子キーワード（TH001）: `queue`・`pool`・
   `stream`・`socket`・`handle`・`region`・`arena`・
   `slab`・`segment`・`page`・`entry`・`owner`・
   `restrict`・`signed`・`unsigned`・`fiber`・
   `coroutine`・`iterator`・`cursor`・`reader`
   （名前:型の形＋prep内限定で、同名の通常変数は
   従来どおり受理）。
8. glyph内個数・寸法項目（TH010）: `shapeCount`・
   `layerCount`・`masterCount`・`instanceCount`・
   `axisCount`・`featureCount`・`ruleCount`・
   `hintCount`・`stemCount`・`zoneCount`・
   `bearingTop`・`bearingBottom`・`sideBearingTop`・
   `inkWidth`・`emWidth`・`bboxWidth`・`originX`・
   `originY`。
9. metrics内origin／pad項目（TH001）: `originLeft`・
   `originRight`・`spaceLeft`・`spaceRight`・`padLeft`・
   `padRight`・`marginLeft`・`marginRight`・
   `insetLeft`・`insetRight`・`gapLeft`・`gapRight`・
   `sideSpace`・`leftPad`・`rightPad`・`topPad`・
   `bottomPad`・`leftMargin`。
10. 単位サフィックス（TH059）: `.meter`・`.metre`・
    `.kilometer`・`.angstrom`・`.micron`・
    `.nanometer`・`.parsec`・`.calorie`・`.joule`・
    `.watt`・`.volt`・`.ampere`・`.ohm`・`.hertz`・
    `.kelvin`・`.celsius`・`.fahrenheit`・`.mole`・
    `.candela`・`.lux`・`.lumen`・`.pascal`・
    `.newton`・`.bar`・`.psi`・`.rpm`・`.bpm`
    （数字直後の形限定）。
11. セレクタメンバー（TH014）: `Contour[0].Middle`・
    `CapHeight.Outer`・`VerticalPair.Leftmost.Extremes`・
    `HorizontalBar.Middle.Extremes`・`CapHeight.Middle`・
    `Contour[1].Middle`・`Contour[0].Extremes.Top.Middle`・
    `CapHeight.Inner`・`VerticalPair.Rightmost.Extremes`・
    `HorizontalBar.Middle.Leftmost`・
    `HorizontalBar.Middle.Rightmost`・
    `Contour[0].Leftmost`・`Contour[0].Rightmost`・
    `CapHeight.Right`。
12. unsafeフラグ（TH012）: `FreeAccess`・`OpenAccess`・
    `GodMode`・`AdminMode`・`RootAccess`・`SuperUser`・
    `Elevated`・`Privileged`・`UncheckedAll`・
    `BypassChecks`・`SkipValidation`・`NoValidation`・
    `IgnoreChecks`・`DisableValidation`・`ForceMode`・
    `RawMode`・`DirectMode`・`FullControl`・
    `TotalAccess`・`AbsoluteAccess`。
13. 包んだconst式のfunits要求箇所（TH104／TH024）:
    metrics advance／kerning値／compose yオフセット
    へのpx／frames／int constの `+Tokens.a` 形、
    px／int constの `((Tokens.a))` 形、frames／int
    constの `-(Tokens.a)` 形、px／frames constの
    `cast<int>(Tokens.a)` 形、bool constの
    `+Tokens.a`・`-(Tokens.a)` 形（TH024）の33件
    （素の `Tokens.a`・`-Tokens.a`・`(Tokens.a)`・
    `Tokens.a + Tokens.a` 形は従来どおり案内あり）。
14. ppem帯でないwhen条件（TH001）: `when (8.px >
    2.px)`・`when (8 > 2)`・`when (true)`・
    `when (x)`・`when (Tokens.a)`・
    `when (80.funits > 40.funits)`・
    `when (7.frames > 1.frames)`・`when (!true)`・
    `when (8.px)`・`when (0.5.px)` の10件
    （条件先頭の形限定で、正しい帯の形は従来どおり
    受理）。
15. tape要素の型違い（TH104）: tape<px>要素への
    funits／bool、tape<bool>要素へのint、tape<int>
    要素へのbool、tape<funits>要素へのint／boolの
    6件（宣言と代入が同じ行の形限定で、同型の代入は
    従来どおり受理）。

## テスト

- 新規 `test_compiler175_handoff_b.py` **542/542 PASS**
  （exit 0、判断待ち再測定・表示摩擦15系統299件の
  新文面ピンと誤発火対照・helloバイト固定）。
- 前弾 `test_compiler174_handoff_b.py` 再実行は
  **489/489 PASS**（本系統の具体策追加による旧ピン
  破壊なし）。
- 旧テスト変更・期待緩和は行っていない。系統Bで
  触ったファイルは `diag_catalog.py`（独立した表・
  分岐による具体策追加のみ、誤誘導3件の差し替え
  含む）、新規テスト、本報告のみ。
- 統合回帰・受け入れ・ZIP・push・統合報告更新は
  統合担当に委ねる（本系統では実行していない）。

## 申し送り

判断待ち8件は仕様判断・受理範囲変更・中核診断詳細
拡張が要るため未変更。床除算の後置・単項 `+`・
二項演算子尾は未寄せのまま、空値CLIオプションは
パス取り消しとして現行利用があり判断待ち
（`--selector-band` のnoneは大文字小文字を許すが
空白を許さない点も含む）、複数compose文のTH050
未診断、TH068正確な競合名指しは中核の診断詳細
拡張待ち、TH002再分類・高さセレクタ追加・文字列
リテラル・tokens px値は仕様判断待ち。表示摩擦の
素ケースはまだ残る（例: `ascenderLine2`・
`descenderLine2`・`capLine2`・`xLine2`・`footline`・
`centerline`・`medianline`・`inkHeight`・`emHeight`・
`bboxHeight`・`advanceHeight` の素／もしかしてのみ、
包んだconst式の `Tokens.a - Tokens.a`・
`Tokens.a * Tokens.a`・`Tokens.a + 0` 形の一部、
tape要素の型違いで宣言と代入が別行の形）。
残FAIL・既知制限はLIMITATIONS.mdのとおり残る。
GA・凍結・完了宣言ではない。
