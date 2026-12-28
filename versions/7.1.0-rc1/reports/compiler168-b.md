# compiler168 系統B（前弾申し送り処理）

beta2保守モード。能動的FAIL掘りはせず、版番号・仕様・
診断コード・診断位置・受理範囲・生成意味論は変更して
いない。判断待ち8件はcompiler167とは別の判別変形で
再測定し、現行挙動を固定＋判断材料を整理した。
表示摩擦11系統154件は `diag_catalog.py` へ具体策追加
のみで修正した。正常入力helloの生成バイトは既知
SHA-256（`9d2643200f39f2b7…`）と編集前後で一致。

## 判断待ち8件の再測定（未変更、判断材料）

1. 床除算 `//` 尾: `=== y;`・`!== y;`・`=> y;`・
   `-> y;`・`++ y;`・`...y;`・`?.y;`・`?? y;`・
   `:: y;`・`@ y;`・`# y;`・`$y;`・`\ y;`・`;`・
   `else {}`・`catch {}`・`finally {}` は次行
   （2:1）のままでヒントなし。一方 `-- y;`・`(y);`・
   `abs(y);`・`true;`・`false;`・`0.px;` は `//`
   （1:39）へ寄ってヒント付き（167の単項・括弧・
   値尾だけが寄る形と一貫）。文脈ではswitch条件
   （1:18）・関数return（1:33）・metrics rsb
   （2:32）・tokens val（1:28）・compose第2
   オフセット（1:48）・cast引数（1:33）・否定
   （1:26）・else-if条件（1:34）・二重括弧
   （1:25）・配列第3要素（1:21）・関数第3引数
   （2:31）・ShiftX引数（1:43）・ConstrainTo引数
   （1:54）・kerning負値（3:39）がヒント付きで、
   do-whileはwhile案内（`//` ヒントなし）。
   interval以外のstab項目への代入（host等）は素
   だったため下の表示摩擦で具体策追加した。
   寄せ・ヒント拡大の是非は表示側の判断で未変更。
2. 空値CLI: パス系は `--config=`・`--output=`・
   `-o ''`・`--outline-json ''`・`--input-font ''`・
   `--outline-font ''` も空値が取り消しでrc 0。
   列挙系は `--profile ''`・`--format ''`・
   `--mode ''`・`--stab-host-time ''` と大文字・
   区切り違い（`AUTO`・`JSON`・`keep_append`・
   `FORBID`）がrc 2。`--selector-band` は `0`・
   `-0`・`00`・` 10 `・`10 `・タブ前置・全角数字・
   `1_000`・巨大整数（10^20-1）がrc 0で、
   `None `・` NONE`・空白1文字はrc 2（none側の
   空白は不可、数値側は前後空白可の非対称が残る）。
   空白1文字は空値ではなく `--outline-json ' '` は
   rc 2、`-o ' '` は `--check` 下でrc 0。パス空値の
   エラー化は現行の取り消し利用を壊すため判断待ち。
3. 複数compose TH050: 6成分の3+3・2+2+2・
   1×6分割と、オフセット違い三重複の1+2分割は
   いずれも単一形とバイト同一（SHA-256先頭
   `70b9ddf1c9841c65`／`9df96b02b7f5ddaa`）。
   重複宣言の対照はglyph・metrics／tokens／prep／
   fpgm／kerningブロック・kerning pairの重複が
   全て具体策付きTH050、compose＋整列（順序
   どちらでも）が具体策付きTH032、第2composeでの
   自己composeが素のTH026、空composeが具体策付き
   TH001。ほぼ全ての重複宣言がTH050で診断される
   中で複数composeだけが例外であり、TH050化は
   仕様判断待ち。
4. TH068候補混入: Width→CapHeight×2→Width異なる値、
   Width→Baseline×2→Width異なる値、Width→Top×2→
   Width異なる値、Height→Left×2→Height異なる値、
   Height→Right→Height異なる値、RightmostWidth→
   CapHeight／Baseline→RightmostWidth異なる値は
   正確（候補は真の競合1本）。一方Width／Height
   交差の2形、異なる値→同値・同値→異なる値の
   繰り返し3形、整列アンカー二重の3形、
   RightmostWidth→Left×2→RightmostWidth異なる値、
   Width→Left→Right→Width異なる値、Height→Top→
   Bottom→Height異なる値は候補が混入する（候補
   2〜3本、診断行も競合行より前に出る形がある）。
   正確な競合相手の名指しは中核の診断詳細拡張待ち。
5. TH002再分類: Contour Right＋Leftは
   ShiftY可・ShiftXがTH002、Top＋Bottomは
   ShiftX可・ShiftYがTH002、HorizontalBar＋
   BaselineはShiftX可・ShiftYがTH002で167と一貫。
   判別としてHorizontalBar＋VerticalPair（両順序）・
   Baseline＋HorizontalBar・CapHeight＋VerticalPair・
   VerticalPair同士へのShiftX／ShiftYは両軸とも
   TH014（点ではない）になる。仕様判断待ち。
6. 高さセレクタ名: `xHeight`・`mean_height` は
   Baseline／CapHeight案内が出て、`BASELINE`・
   `Capheight` もTH004で同案内が出る。
   `capHeightLine`・`baseline`・`capheight`・
   `xheight`・`base_height` は「もしかして」候補
   のみで、`x-height` は案内も候補もない素の
   TH010（下の表示摩擦で拾ったtop／bottom／
   centre系16件とは別に残る）。高さセレクタ追加・
   別名受理は仕様判断待ち。
7. 空白入りグリフ名・文字列リテラル: 絵文字・国旗・
   家族ZWJ列・肌色・キーキャップ・アラビア語・
   ヘブライ語・漢字・ハングル・タイ語・
   デーヴァナーガリー・結合記号2連・ZWJ・ZWNJ・
   ソフトハイフン・NBSP・全角空白・空白のみ・
   タブのみ・`\n` のみの名前は受理される。
   `\/`・`\'`・`\ `・`\e` エスケープと単一引用符は
   具体策付きTH001で、使えるエスケープは `\t`・
   `\n`・`\"`・`\\` だけである。バッククォート名は
   素のTH001、空名は具体策付きTH043。一方漢字
   21文字・21文字＋ASCII・20文字＋ASCII2文字は
   いずれも具体策付きTH043で、上限は文字数でも
   UTF-8バイト数（63バイトちょうど）でもなく
   post正規化後のバイト長で決まる。文字列
   リテラル仕様の判断待ち。
8. tokens px演算: `val` の `8.px - 2.px`・
   `8.px * 2`・`-8.px` は具体策付きTH104。一方
   `const` の `8.px % 2`・`8.px < 2.px` とprepの
   `8.px / 2.px`・`8.px % 2.px`・`x *= 2`・
   `x /= 2`（px変数）、px引数へのpx、
   `tape<px, 4>` 要素へのpxは受理され、prepの
   px+funits・funits+px・px+=int、px引数への
   funits、metrics rsbへのpx、kerning値のpx、
   composeオフセットのpxは具体策付きTH104、
   px==funits比較は素のTH023。pxが禁じられるのは
   tokens `val`（CVT登録値）とfunits要求箇所で、
   px型の格納・演算・変位使用自体ではない。
   tokens px値の受理は仕様判断待ち。

## 表示摩擦の修正（具体策追加のみ）

いずれも実測で具体策なしを確認したもので、診断
コード・位置・受理範囲・生成バイトを変えず具体策
追加だけで直した。取り込み前後の154件で診断
コード・位置・終了コードを照合し、119件は差分0、
残り35件は並行他系統の編集で `diag_catalog.py` が
一時的に構文エラーだった窓に当たり前後照合が
取れなかったが、いずれも本弾前半の探査で同じ
診断コード・位置の素ケースとして実測済みである
（hello生成バイトは編集前後SHA-256一致）。対照
として高さ `meanLine`、型 `vector`、ブロック
`font`、メソッド `Rotate`、glyph内 `codepoint`、
metrics内 `advanceWidth` は既に具体策が出ることを
実測し、テストでは現行文面でピンした（件数には
含めない）。修正は11系統154件。

1. 高さ線top／bottom／centre名（TH010）:
   `descenderBottom`・`ascenderTop`・`centreline`・
   `opticalCenter`・`opticalCentre`・
   `visualCenter`・`visualCentre`・`capCenter`・
   `xCenter`・`xLineTop`・`figureTop`・`liningTop`・
   `oldStyleTop`・`superiorTop`・`inferiorBottom`・
   `numeratorTop` を既存高さ線案内リストへ追加。
2. 型名 `*Type`（TH051）: `glyphType`・
   `outlineType`・`contourType`・`anchorType`・
   `componentType`・`layerType`・`segmentType`・
   `curveType`・`lineType`・`fontType`・
   `tableType`・`recordType`・`tupleType`・
   `arrayType`・`listType`・`setType`。
3. 幾何トップレベルブロック（TH001）: `contours`・
   `points`・`paths`・`segments`・`curves`・
   `scripts`・`nodes`・`vertices`・`edges`・
   `stems`・`zones`・`guides`・`rulers`・`grids`・
   `snapshots`・`variations`。
4. fpgm継承・修飾子キーワード（TH001）:
   `implements`・`inherit`・`derive`・`defer`・
   `guard`・`readonly`・`mutable`・`volatile`・
   `transient`・`constexpr`・`weak`・`strong`・
   `synchronized`・`checked`・`unchecked`・
   `explicit`。
5. prep例外・非同期キーワード（TH001）: `await`・
   `defer`・`guard`・`inherit`・`derive`・
   `implements`・`extends`・`throws`・`raises`・
   `except`・`ensure`・`rescue`・`skip`・`todo`・
   `unimplemented`・`until`（名前:型の形＋prep内
   限定で、同名の通常変数は従来案内のまま）。
6. 固定・接続メソッド（TH014）: `PinTo`・`LockTo`・
   `AttachTo`・`JoinTo`・`LinkTo`・`BindTo`・
   `FixTo`・`HoldAt`・`KeepAt`・`SetAt`・
   `PlaceAt`・`DockTo`・`SnapAt`・`AlignAt`・
   `CenterAt`・`CentreAt`。
7. 変形メソッド（TH014）: `Warp`・`Distort`・
   `Twist`・`Curl`・`Wave`・`Ripple`・`Bulge`・
   `Pinch`・`Inflate`・`Deflate`・`Taper`・
   `Slant`・`Italicize`・`Oblique`・`Condense`・
   `Extend`。
8. glyph内Unicode・順序項目（TH010）:
   `glyphIndex`・`glyphOrder`・`sortKey`・
   `direction`・`bidiClass`・`combiningClass`・
   `decomposition`・`mirrored`・`unicodeBlock`・
   `unicodeCategory`・`generalCategory`・
   `eastAsianWidth`・`lineBreak`・`wordBreak`・
   `graphemeBreak`・`sentenceBreak`。
9. metrics内Amount／Value項目（TH001）:
   `advanceAmount`・`lsbAmount`・`rsbAmount`・
   `widthAmount`・`heightAmount`・`bearingValue`・
   `kernValue`・`pairValue`・`offsetValue`・
   `originValue`・`extentValue`・`boundValue`・
   `sizeValue`・`rectValue`・`frameValue`・
   `insetValue`。
10. interval以外のstab項目代入内の `//`（TH001）:
    `stab { host = 7 // 2; }` 等6件（host／x／
    ppem／size／threshold／value）は診断位置
    1:82のまま `//` ヒントを追加（interval形は
    従来どおり寄せ＋ヒントで不変）。
11. boolへのfunits（TH104）: bool引数への
    `f(80.funits)`・`f(0.funits)`・
    `f(-80.funits)` とbool変数への
    `x = 80.funits;`。

## テスト

- 新規 `test_compiler168_handoff_b.py` **342/342 PASS**
  （exit 0、判断待ち再測定・表示摩擦11系統154件の
  新文面ピンと誤発火対照・helloバイト固定）。
- 前弾 `test_compiler167_handoff_b.py` 再実行
  **359/359 PASS**（本系統の具体策追加で文面ピン
  失敗なし）。
- 旧テスト変更・期待緩和は行っていない。系統Bで
  触ったファイルは `diag_catalog.py`（具体策追加
  のみ）、新規テスト、本報告のみ。
- 統合回帰・受け入れ・ZIP・push・統合報告更新は
  統合担当に委ねる（本系統では実行していない）。

## 申し送り

判断待ち8件は仕様判断・受理範囲変更・中核診断詳細
拡張が要るため未変更。床除算の二項専用尾は未寄せの
まま、空値CLIオプションはパス取り消しとして現行
利用があり判断待ち、複数compose文のTH050未診断、
TH068正確な競合名指しは中核の診断詳細拡張待ち、
TH002再分類・高さセレクタ追加・文字列リテラル・
tokens px値は仕様判断待ち。表示摩擦の素ケースは
まだ残る（例: `x-height` の素TH010、バック
クォート名の素TH001、px==funitsの素TH023、
自己composeの素TH026）。残FAIL・既知制限は
LIMITATIONS.mdのとおり残る。GA・凍結・完了宣言
ではない。
