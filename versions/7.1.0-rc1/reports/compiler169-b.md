# compiler169 系統B（前弾申し送り処理）

beta2保守モード。能動的FAIL掘りはせず、版番号・仕様・
診断コード・診断位置・受理範囲・生成意味論は変更して
いない。判断待ち8件はcompiler168とは別の判別変形で
再測定し、現行挙動を固定＋判断材料を整理した。
表示摩擦15系統173件は `diag_catalog.py` へ具体策追加
のみで修正した。正常入力helloの生成バイトは既知
SHA-256（`9d2643200f39f2b7…`）と編集前後で一致。
173件は取り込み前後で診断コード・位置・終了コードを
照合し差分0（全件、素→具体策付き）。

## 判断待ち8件の再測定（未変更、判断材料）

1. 床除算 `//` 尾: `** y;`・`<< y;`・`&& y;`・
   `|| y;`・`== y;`・`!= y;`・`<= y;`・`+= y;`・
   `-= y;`・`*= y;`・`/= y;`・`%= y;`・`| y;`・
   `& y;`・`^ y;`・`+y;`・`"s";`・`[y];`・`..y;`・
   `... y;` は次行（2:1）のままでヒントなし。一方
   `~y;`・`!y;`・`-y;`・`y;`・`1;`・`1.5;`・
   `80.funits;` は `//`（1:39）へ寄ってヒント付き
   （二項演算子・複合代入で始まる尾だけが寄らない形と
   一貫。単項 `+` だけは寄らず `-`・`!`・`~` は寄る
   非対称が残る）。文脈ではwhile条件（1:33）・
   tokens const（1:30）・metrics advance（2:37）・
   compose第1オフセット（1:38）・配列添字（1:41）・
   関数第1引数（2:25）・ShiftY引数（1:30）・
   if条件（1:14）・for初期化（1:28）・stab interval
   （1:95）がヒント付きで、三項演算子はif/else案内
   （`//` ヒントなし）。kerning正値の `//` は素
   だったため下の表示摩擦で具体策追加した（負値は
   従来どおり寄せ＋ヒント）。寄せ・ヒント拡大の是非は
   表示側の判断で未変更。
2. 空値CLI: パス系は `--config ''`・`--output ''` と
   `--outline-json=`・`--input-font=`・
   `--outline-font=` も空値が取り消しでrc 0、
   `-o` タブ1文字は `--check` 下でrc 0。列挙系は
   前後空白付き（`auto `・` auto`・`json `・
   `keep-append `・`forbid `）と空の `=` 形
   （`--profile=` 等4件）がrc 2。`--selector-band` は
   `+10`・`none`・`NONE`・`None` がrc 0で、`10px`・
   `0x10`・`1e3`・`-10`・空値（分離・`=` 両形）は
   rc 2（none側は大文字小文字不問だが空白は不可、
   数値側は前後空白可の非対称が残る）。パス空値の
   エラー化は現行の取り消し利用を壊すため判断待ち。
3. 複数compose TH050: 8成分の4+4・2+6・7+1分割と、
   負オフセット2成分の1+1分割はいずれも単一形と
   バイト同一（SHA-256先頭 `c101167fa69fcdc0`／
   `63a817ff4f317ab0`）。重複宣言の対照はtokens val・
   prep変数の重複が具体策付きTH011、関数重複が
   具体策付きTH018、metrics項目重複が具体策付き
   TH050、第2composeでの未知成分が具体策付きTH028
   で、同じ成分の重複composeとcompose＋metricsは
   受理される。ほぼ全ての重複宣言が診断される中で
   複数composeだけが例外であり、TH050化は仕様判断
   待ち。
4. TH068候補混入: Width→Bottom×2→Width異なる値、
   Height→Right×2→Height異なる値、RightmostWidth→
   Top／Bottom→RightmostWidth異なる値、Width→
   CapHeight→Baseline→Width異なる値、Width→Bottom→
   Top→Width異なる値は正確（候補は真の競合1本）。
   一方Height→Align→Baseline→Height異なる値、
   整列アンカー単独を挟む2形、Width→Left→Width
   異なる値、Height→Top／Bottom→Height異なる値、
   同値→異なる値の繰り返し2形、RightmostWidth→
   RightAlign→RightmostWidth異なる値、Width→Right→
   Width異なる値は候補が混入する（候補2本、診断行も
   競合行より前に出る形がある）。正確な競合相手の
   名指しは中核の診断詳細拡張待ち。
5. TH002再分類: Contour Left＋RightはShiftY可・
   ShiftXがTH002、Bottom＋TopはShiftX可・ShiftYが
   TH002、VerticalPair＋Baseline／CapHeightは
   ShiftY可・ShiftXがTH002、HorizontalBar＋CapHeight・
   Contour Top＋Baseline・Baseline＋CapHeightは
   ShiftX可・ShiftYがTH002、Contour Left＋Baselineは
   ShiftY可・ShiftXがTH002で168と一貫（軸違いの
   ShiftはTH014ではなく未拘束TH002）。仕様判断待ち。
6. 高さセレクタ名: `XHeight`・`XHEIGHT`・
   `Cap_Height` はTH004でBaseline／CapHeight案内が
   出て、`ascender`・`descender`・`x_height`・
   `figureLine` もTH010で同案内が出る。
   `cap_height`・`baseHeight`・`meanHeight`・
   `smallCapHeight`・`petiteCapHeight` は
   「もしかして CapHeight」候補のみ。高さセレクタ
   追加・別名受理は仕様判断待ち（`x-height` 等の
   ハイフン名への案内追加は下の表示摩擦で行ったが、
   受理範囲は不変）。
7. 空白入りグリフ名・文字列リテラル: 異体字セレクタ・
   私用領域・ゼロ幅空白・ワードジョイナ・行区切り・
   段落区切り・RLM・囲み結合記号・タグ文字・未割当
   文字の名前とASCII63文字は受理される。`\r`・`\0`・
   `\u`・`\x` エスケープ、BOM、素の制御文字・DELは
   具体策付きTH001。一方絵文字15・16・20個と
   ASCII64・100文字はいずれも具体策付きTH043で、
   上限はpost正規化後63バイトちょうどが境界である。
   文字列リテラル仕様の判断待ち（バッククォート名
   への案内追加は下の表示摩擦で行ったが、受理範囲は
   不変）。
8. tokens px演算: `val` の `8.px + 2.px`・
   `8.px / 2`・`2 * 8.px` は具体策付きTH104、
   cast経由 `cast<funits>(8.px)` は具体策付きTH044。
   一方 `const` の `8.px + 2.px` とprepの
   `8.px - 2.px`・`8.px >= 2.px`・`8.px == 2.px` は
   受理され、metrics advance／lsbへのpx、
   `tape<funits, 4>` 要素へのpxは具体策付きTH104、
   px／funitsの戻り値取り違えは具体策付きTH017、
   constトークンの裸参照は `Tokens.a` 案内付き
   TH010、ShiftXへのfunits／整数は具体策付きTH014、
   ConstrainToへのpxリテラルは具体策付きTH104。
   pxが禁じられるのはtokens `val`（CVT登録値）と
   funits要求箇所で、px型の格納・演算・比較自体では
   ない。tokens px値の受理は仕様判断待ち
   （px==funits等への案内追加は下の表示摩擦で行った
   が、受理範囲は不変）。

## 表示摩擦の修正（具体策追加のみ）

いずれも実測で具体策なしを確認したもので、診断
コード・位置・受理範囲・生成バイトを変えず具体策
追加だけで直した。取り込み前後の173件で診断
コード・位置・終了コード差分0を実測した（hello生成
バイトは編集前後SHA-256一致）。対照として型
`valueType`、高さ `capTop`、ブロック `outlines`、
メソッド `AnchorTo`／`Shear`、glyph内 `unicodeName`、
metrics内 `kernAmount`、fpgm内 `internal` は既に
具体策が出ること、同名の通常変数（`module`・
`midline`・`character`・`class`）が受理されること、
kerning負値 `//`・連鎖比較・単一引用符・
`unless (条件)`・`elsif (条件)` の既存案内が不変で
あることを実測し、テストでは現行文面でピンした
（件数には含めない）。修正は15系統173件。うち
`x-height`（TH010）・バッククォート名（TH001）・
px==funits（TH023）・自己compose（TH026）は
compiler168報告で「素ケースはまだ残る」と明記された
残件である。

1. 高さ線top／bottom／line・ハイフン名（TH010）:
   `undershootBottom`・`flatTop`・`roundTop`・
   `pointTop`・`meanLineTop`・`midline`・
   `sittingLine`・`hangingLine`・`flatLine`・
   `roundLine`・`pointedTop`・`apexTop`・
   `vertexTop`・`bodyLine`・`emLine`・`enLine`・
   `liningFigureHeight`・`x_line`・
   `mean_height_line` を既存高さ線案内リストへ追加し、
   `x-height`・`base-line`・`mean-line` はハイフン
   形で同案内を出す。
2. 型名 `*Type`（TH051）: `metricType`・
   `metricsType`・`kernType`・`kerningType`・
   `stemType`・`zoneType`・`guideType`・`hintType`・
   `pointType`・`nodeType`・`edgeType`・`pathType`・
   `unitType`・`numberType`・`stringType`・
   `axisType`。
3. モジュール・集合トップレベルブロック（TH001）:
   `modules`・`packages`・`namespaces`・`scales`・
   `sizes`・`weights`・`widths`・`families`・
   `fonts`・`faces`・`collections`・`sets`・
   `triples`・`sequences`・`series`・`chains`・
   `stacks`。
4. fpgm型定義・取り込みキーワード（TH001）:
   `typedef`・`where`・`require`・`load`・`open`・
   `define`・`each`。
5. prep型定義・取り込みキーワード（TH001）:
   `module`・`package`・`typedef`・`enum`・
   `struct`・`class`・`interface`・`trait`・`impl`・
   `where`・`macro`・`template`・`generic`・
   `unless`・`elsif`・`lambda`・`closure`・
   `unsafe`・`export`（名前:型の形＋prep内限定で、
   同名の通常変数は従来どおり受理）。
6. 固定・接続メソッド（TH014）: `StickTo`・
   `GlueTo`・`FastenTo`・`MountAt`・`ParkAt`・
   `RestAt`・`SeatAt`・`BaseAt`・`GroundAt`・
   `RootAt`・`TieTo`・`WeldTo`・`ClampTo`。
7. 変形メソッド（TH014）: `Squeeze`・`Reverse`・
   `Fatten`・`Thin`・`Thicken`・`Narrow`・
   `Bolden`・`Darken`・`Sharpen`・`Soften`・
   `Square`・`Flatten`・`Elongate`・`Shorten`・
   `Lengthen`・`Dilate`・`Erode`。
8. glyph内文字・添字・順序項目（TH010）:
   `character`・`charName`・`lookupIndex`・
   `classIndex`・`anchorIndex`・`layerIndex`・
   `charIndex`・`characterIndex`・`unicodeIndex`・
   `codepointIndex`・`glyphID`・`charId`・
   `unicodeId`・`displayOrder`・`renderOrder`・
   `paintOrder`。
9. metrics内Amount／Size項目（TH001）:
   `pairAmount`・`offsetAmount`・`originAmount`・
   `extentAmount`・`boundAmount`・`sizeAmount`・
   `rectAmount`・`frameAmount`・`insetAmount`・
   `advanceSize`・`lsbSize`・`rsbSize`・
   `widthSize`・`heightSize`・`kernSize`・
   `pairSize`。
10. バッククォート名（TH001）: glyph／metrics／
    compose／kerning pair／var の5形は診断位置の
    まま二重引用符・素の識別子への案内を追加。
11. 単位・bool比較（TH023）: px==funits・
    px!=funits・px<funits・funits==px・bool==int・
    funits>px・px>=funits・bool!=int・int<bool・
    px==true の10件（連鎖比較の既存案内は不変）。
12. 単位と非ゼロ整数の比較（TH038）: int==px・
    int==funits・px==1・funits==1 の4件。
13. compose循環（TH026）: 自己compose（第1・第2）・
    相互compose・3循環の4件は成分名を名指しして
    循環を外す案内を追加。
14. kerning正値代入内の `//`（TH001）: pair値
    40／0／1／600.funitsと第2pair正値の5件は診断
    位置のまま `//` ヒントを追加（負値形は従来
    どおり寄せ＋ヒントで不変）。
15. funitsへのbool代入（TH104）: `x = true;`・
    `x = false;`（funits変数）の2件（宣言形は
    従来どおり案内あり）。

## テスト

- 新規 `test_compiler169_handoff_b.py` **355/355 PASS**
  （exit 0、判断待ち再測定・表示摩擦15系統173件の
  新文面ピンと誤発火対照・helloバイト固定）。
- 前弾 `test_compiler168_handoff_b.py` 再実行は
  **338/342 PASS**。FAIL 4件は上記の残件修正
  （x-height素TH010・バッククォート素TH001・
  px==funits素TH023・自己compose第2素TH026の
  「素である」ピン）そのもので、診断コード・位置は
  不変、具体策が付いたことだけが差分である。旧テスト
  のピン追随は統合担当に委ねる（本系統では旧テストを
  変更していない）。
- 旧テスト変更・期待緩和は行っていない。系統Bで
  触ったファイルは `diag_catalog.py`（具体策追加
  のみ）、新規テスト、本報告のみ。
- 統合回帰・受け入れ・ZIP・push・統合報告更新は
  統合担当に委ねる（本系統では実行していない）。

## 申し送り

判断待ち8件は仕様判断・受理範囲変更・中核診断詳細
拡張が要るため未変更。床除算の二項専用尾は未寄せの
まま（単項 `+` 尾の非対称含む）、空値CLIオプションは
パス取り消しとして現行利用があり判断待ち、複数
compose文のTH050未診断、TH068正確な競合名指しは
中核の診断詳細拡張待ち、TH002再分類・高さセレクタ
追加・文字列リテラル・tokens px値は仕様判断待ち。
表示摩擦の素ケースはまだ残る（例: boolへのpx代入・
pxへのbool代入の案内が「px リテラルが混ざって
います」でやや誤誘導する形）。残FAIL・既知制限は
LIMITATIONS.mdのとおり残る。GA・凍結・完了宣言では
ない。
