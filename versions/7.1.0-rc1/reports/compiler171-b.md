# compiler171 系統B（前弾申し送り処理）

beta2保守モード。能動的FAIL掘りはせず、版番号・仕様・
診断コード・診断位置・受理範囲・生成意味論は変更して
いない。判断待ち8件はcompiler170とは別の判別変形で
再測定し、現行挙動を固定＋判断材料を整理した。
表示摩擦12系統221件（素203件＋誤誘導・不完全18件）は
`diag_catalog.py` へ具体策追加のみで修正した。正常入力
helloの生成バイトは既知SHA-256
（`9d2643200f39f2b7356ff70b84173395e4befa2e69bff87dfb8edf9a2f4a2004`）
と一致。221件は取り込み前後で診断コード・位置・
終了コードを照合し差分0（全件、素／誤誘導→具体策付き）。
なお宣言形 `var x: int = 7.frames;` は当初frames汎用
文面がcompiler170の宣言文面を上書きし旧ピン3件を壊した
ため、宣言形だけ旧文面へ戻して再照合した。

## 判断待ち8件の再測定（未変更、判断材料）

1. 床除算 `//` 尾: `| y;`・`& y;`・`^ y;`・`% y;`・
   `/ y;`・`* y;`・`< y;`・`<= y;`・`== y;`・`!= y;`・
   `&& y;`・`|| y;`・`+= y;`・`-=`・`*=`・`/=`・`%=`・
   `&=`・`|=`・`^=`・`, y;`・`: y;`・`? y;`・`;`・
   `y++;`・`y--;`・`[1];`・`"s";`・`y or/and/is/in` は
   次行（2:1）のままでヒントなし。一方 `= y;`・`--y;`・
   `y.y;`・`0b10;`・`1e3;`・`1.5;`・`1.5.px;`・
   `80.funits;`・`7.frames;`・`null;`・`none;` は
   `//`（1:39）へ寄ってヒント付き（二項演算子・複合
   代入で始まる尾は寄らず、`=` だけが寄る非対称が残る。
   `++y` は寄らず `--y` は寄る）。文脈ではkerning
   （4:39）・metrics advance（2:37）・compose第1
   オフセット（1:38）・関数第1引数（2:25）・tokens
   const（1:23）・if条件（1:30）・while条件（1:33）・
   for初期化（1:28）・tape添字（1:28）・Shift引数
   （1:30）・ConstrainTo引数（2:61）がヒント付きで、
   when帯 `in 9 // 2..12`（1:92）はヒントなし。
   寄せ・ヒント拡大の是非は表示側の判断で未変更。
2. 空値CLI: 列挙・数値系の空値（`--format ''`・
   `--profile ''`・`--mode ''`・`--selector-band ''`・
   `--stab-host-time ''`）と値欠落（`--output`・`-o`・
   `--config`）はいずれもrc 2で、空値取り消しはパス系
   だけであることが明確になった。`--selector-band` は
   `none`・`None`・`NONE` がrc 0（none側は大文字小文字
   不問）だが `-1`・`1.5`・`0x10`・`1e3` はrc 2。
   `--format=json` はrc 0、`JSON`・`TEXT` はrc 2。
   接頭辞省略は `--inp ''` がrc 0（取り消し）なのに
   `--out ''` はrc 2（曖昧）。`-o x --output=` と
   `--output= -o y` はrc 0、`--check`・`--quiet` の
   重複もrc 0。空白・コメントのみ・空行のみのstdinは
   警告付きrc 0。パス空値のエラー化は現行の取り消し
   利用を壊すため判断待ち。
3. 複数compose TH050: 4成分の1+1+1+1・2+2・1+3・3+1
   分割はいずれも単一形とバイト同一（SHA-256先頭
   `afb2de42975569cb`）。重複宣言の対照はval・const・
   var同名がTH011、関数同名がTH018、metrics項目重複が
   TH050で、AlignToGrid重複と同値ConstrainTo重複は
   受理される（composeの間にAlignToGridを挟むと
   TH032）。ほぼ全ての重複宣言が診断される中で複数
   composeだけが例外であり、TH050化は仕様判断待ち。
4. TH068候補混入: Width→Bottom→Width異なる値、
   Width→Top→Bottom→Width異なる値、Width→CapHeight→
   Bottom→Width異なる値は正確（候補は真の競合1本）。
   一方RightmostWidth→Baseline→RightmostWidth異なる値、
   Height→CapHeight→Height異なる値、Width→RightAlign→
   Width異なる値、Height→Bottom→Height異なる値、
   Width→Left→Width異なる値、RightmostWidth→
   CapHeight→Baseline→RightmostWidth異なる値、Height→
   Align→CapHeight→Height異なる値、同値3回→異なる値、
   異なる値→同値へ戻る形は候補が混入する（候補2〜3本、
   診断行より後の行が候補に出る形もある）。正確な
   競合相手の名指しは中核の診断詳細拡張待ち。
5. TH002再分類: Rightmost＋Baseline、Leftmost＋
   CapHeight、Right＋CapHeight、Left＋Baselineは
   ShiftY可・ShiftXがTH002、Top＋Baseline、Bottom＋
   CapHeight、HorizontalBar＋CapHeightはShiftX可・
   ShiftYがTH002、Rightmost＋Top、Leftmost＋Bottomは
   ShiftY可・ShiftXがTH002、HorizontalBar＋Leftは
   ShiftX可・ShiftYがTH002で170と一貫（軸違いのShiftは
   TH014ではなく未拘束TH002。注記が軸不整合の理由を
   名指しする）。仕様判断待ち。
6. 高さセレクタ名: `x_height`・`winAscent`・
   `ascender`・`descender`・`usWinAscent`・
   `sTypoAscender`・`sTypoDescender`・`winDescent` は
   TH010でBaseline／CapHeight案内が出て、`Cap_Height`
   はTH004で同案内が出る。`cap_height`・`base_line`・
   `sCapheight`・`cap_line`・`meanline`・
   `baselineHeight`・`capheightLine`・
   `ascender_line` は「もしかして」候補のみ。
   `sxheight`・`typoAscenderHeight`・`hheaAscent`・
   `xheight_line`・`os2Ascender`・`hheaDescent` は素
   TH010、`BASE_LINE`・`CAP_LINE`・`Meanline`・
   `MEANLINE` は高さ案内なしTH004だったため下の表示
   摩擦で具体策追加した（受理範囲は不変）。高さ
   セレクタ追加・別名受理は仕様判断待ち。
7. 空白入りグリフ名・文字列リテラル: `~`・`!`・`$`・
   `%`・`^`・`&`・`*`・`()`・`,`・`;`・`<>`・`?`・
   `[]`・`{}`・`|`・バッククォートを含む名前、異体字
   セレクタ、私用領域、タグ文字、RTL文字、ZWSP、
   63バイトASCII名は受理される。`\0`・`\x41`・
   `\u0041`・`\U00000041` エスケープ、生改行・制御
   文字・DEL・BOMは具体策付きTH001。一方64バイト
   ASCII、絵文字21個・10個、結合アクセント20組は
   いずれも具体策付きTH043（post正規化後の63バイト
   境界）。文字列リテラル仕様の判断待ち。
8. tokens px演算: const pxのShiftX引数・関数引数・
   関数戻り値、`8.px / 2.px`、prepの `8.px < 2.px` は
   受理され、metrics advance／lsbへのpx、tape<funits>
   要素へのpx、`8.px * 2.px`・`8.px + 2`・`2 + 8.px`・
   valの `-8.px`・kerning値・composeオフセット・
   ConstrainToへのpxリテラル、valの `8.px / 2` は
   具体策付きTH104、`8.px == 2.funits` はTH023、
   when条件形へのpx constはTH001だった。
   `val b = cast<funits>(Tokens.<px const>)` は素
   TH044だったため下の表示摩擦で具体策追加した
   （受理範囲は不変）。pxが禁じられるのはtokens
   `val`（CVT登録値）とfunits要求箇所で、px型の
   格納・演算・比較自体ではない。tokens px値の受理は
   仕様判断待ち。

## 表示摩擦の修正（具体策追加のみ）

いずれも実測で具体策なし（203件）または誤誘導・不完全な
具体策（18件）を確認したもので、診断コード・位置・
受理範囲・生成バイトを変えず具体策追加だけで直した。
取り込み前後の221件で診断コード・位置・終了コード
差分0を実測した（hello生成バイトはSHA-256一致）。
対照としてpx→int代入のpxリテラル案内、val
cast<funits>(pxリテラル)案内、int関数のreturn true
案内、frames==px案内、frames宣言の型違い案内
（宣言形はcompiler170文面のまま）は既存文面である
こと、同名の通常変数（`delegate`・`event`・`signal`・
`property`・`init`・`constructor`・`lists`・`maps`・
`shapes`・`runner`・`parser`・`capTopLine`・`topLine`・
`sxheight`・`kern`・`caseFolding`・`bidi`）とframes
同士比較・cast<int>(frames)・cast<frames>(int)・
frames引数・frames戻り値が受理されることを実測し、
テストでは現行文面でピンした（件数には含めない）。
修正は12系統221件。うちframes引数・戻り値の型違いと
高さ線の短い接頭辞名はcompiler170報告で「素ケースは
まだ残る」と明記された残件である。

1. 高さ線Line／Ht／top／bottom名（TH010）:
   `capTopLine`・`topLine`・`bottomLine`・
   `upperLine`・`lowerLine`・`descLine`・
   `capHtLine`・`xHtLine`・`meanHt`・`ascHt`・
   `descHt`・`figureHt`・`smallHt`・`textHt`・
   `bodyHt`・`emHt`・`enHt`・`digitHt`・`barHt`・
   `vertexLine`・`shoulderTop`・`waistTop`・
   `crossbarTop`・`crossbarLine`・`strikeLine`・
   `underlineLine`・`overlineLine`・`hangingTop`・
   `sittingTop`・`opticalTop`・`opticalBottom`・
   `visualTop`・`visualBottom`・`centerTop`・
   `centreTop`・`centerBottom`・`centreBottom`・
   `midTop`・`midBottom`・`quarterLine`・
   `thirdLine`・`goldenLine`・`capLineBottom`・
   `xLineBottom`・`meanLineBottom`・
   `baseLineBottom`・`sxheight`・
   `typoAscenderHeight`・`hheaAscent`・
   `xheight_line`・`os2Ascender`・`hheaDescent` を
   既存高さ線案内リストへ追加。
2. 高さ線CAPS／Meanline名（TH004）: `BASE_LINE`・
   `CAP_LINE`・`Meanline`・`MEANLINE` を既存高さ線
   セレクタ案内へ追加（汎用raw_pt／もしかして案内
   だった）。
3. 型名 `*Type`（TH051）: `barType`・`pairType`・
   `tokenType`・`pixelType`・`sizeType`・
   `scaleType`・`offsetType`・`positionType`・
   `coordinateType`・`directionType`・`modeType`・
   `styleType`・`weightType`・`widthType`・
   `heightType`・`nameType`・`charType`・
   `indexType`・`countType`・`ratioType`・
   `angleType`・`shapeType`。
4. 集合・型定義トップレベルブロック（TH001）:
   `lists`・`maps`・`dicts`・`arrays`・`vectors`・
   `tuples`・`structs`・`enums`・`unions`・
   `interfaces`・`traits`・`methods`・`properties`・
   `fields`・`annotations`・`decorators`・`macros`・
   `templates`・`generics`・`extensions`・`plugins`・
   `themes`・`assets`・`resources`・`shapes`。
5. fpgm処理単位キーワード（TH001）: `runner`・
   `executor`・`dispatcher`・`scheduler`・
   `controller`・`manager`・`provider`・`consumer`・
   `producer`・`transformer`・`converter`・
   `validator`・`checker`・`analyzer`・`optimizer`・
   `compiler`・`interpreter`・`evaluator`・
   `calculator`・`resolver`・`loader`・`parser`・
   `lexer`。
6. prepイベント・プロパティキーワード（TH001）:
   `delegate`・`event`・`signal`・`slot`・
   `property`・`accessor`・`getter`・`setter`・
   `init`・`deinit`・`constructor`・`destructor`
   （名前:型の形＋prep内限定で、同名の通常変数は
   従来どおり受理）。
7. 固定・接続メソッド（TH014）: `MatchTo`・
   `FollowTo`・`TrackTo`・`SlideTo`・`NudgeTo`・
   `PushTo`・`PullTo`・`DragTo`・`DropAt`・
   `LieOn`・`PerchOn`・`BalanceOn`・`CenterOn`・
   `CentreOn`。
8. 変形・描画メソッド（TH014）: `Squash`・
   `Enlarge`・`Reduce`・`Magnify`・`Stroke`・
   `Fill`・`Clip`・`Mask`。
9. glyph内Unicode特性・レイアウト項目（TH010）:
   `bidi`・`joining`・`substitute`・`mkmk`・
   `cursive`・`attachment`・`componentClass`・
   `compatibility`・`canonical`・`equivalence`・
   `composition`・`exclusion`・`fullComposition`・
   `caseMapping`・`titleMapping`・`upperMapping`・
   `lowerMapping`・`specialCasing`・`numeric`・
   `digit`・`decimal`・`fraction`・`radix`・
   `caseFolding`・`kern`（後2件はもしかして案内の
   誤誘導だった）。
10. metrics内軸・中心・差分項目（TH001）: `widthX`・
    `heightY`・`centreX`・`centreY`・`deltaX`・
    `deltaY`。
11. frames引数・戻り値・tape・代入・演算・cast
    （TH104／TH017）: frames引数へのint／funits／
    bool／px、int／px／funits／bool引数へのframes、
    int／px／funits／bool戻り値へのframes、frames
    戻り値へのpx／int／funits／bool、tape<frames>
    要素へのint／px、tape<int>要素へのframes、frames
    変数へのint／px代入・px複合代入、int／px変数への
    frames代入、frames+int／px、px+frames、
    cast<px>(frames)、cast<frames>(px)の29件
    （px絡み8件はframesに触れない既存案内、frames
    戻り値4件はframesを名指ししない汎用案内だった
    ため差し替え・拡張。宣言形はcompiler170文面の
    まま）。
12. tokens px constからのcast（TH044）: val
    cast<funits>(Tokens.<px const>)の1件（リテラル形は
    従来どおり案内あり）。

## テスト

- 新規 `test_compiler171_handoff_b.py` **454/454 PASS**
  （exit 0、判断待ち再測定・表示摩擦12系統221件の
  新文面ピンと誤発火対照・helloバイト固定）。
- 前弾 `test_compiler170_handoff_b.py` 再実行は
  **389/389 PASS**（本系統の具体策追加による旧ピン
  破壊なし。宣言形frames文面の上書きは検出して
  修正済み）。
- 旧テスト変更・期待緩和は行っていない。系統Bで
  触ったファイルは `diag_catalog.py`（具体策追加
  のみ）、新規テスト、本報告のみ。
- 統合回帰・受け入れ・ZIP・push・統合報告更新は
  統合担当に委ねる（本系統では実行していない）。

## 申し送り

判断待ち8件は仕様判断・受理範囲変更・中核診断詳細
拡張が要るため未変更。床除算の二項専用尾は未寄せの
まま（`=` 尾だけ寄る・`++y`/`--y` 非対称・when帯
ヒントなし含む）、空値CLIオプションはパス取り消しと
して現行利用があり判断待ち（列挙・数値系空値はrc 2、
`--out` 省略だけrc 2の点も含む）、複数compose文の
TH050未診断、TH068正確な競合名指しは中核の診断詳細
拡張待ち、TH002再分類・高さセレクタ追加・文字列
リテラル・tokens px値は仕様判断待ち。表示摩擦の素
ケースはまだ残る（例: framesのwhen帯・kerning等の
要求箇所への型違い、高さ線の更に短い略名）。残FAIL・
既知制限はLIMITATIONS.mdのとおり残る。GA・凍結・
完了宣言ではない。
