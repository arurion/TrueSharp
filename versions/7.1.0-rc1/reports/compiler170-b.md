# compiler170 系統B（前弾申し送り処理）

beta2保守モード。能動的FAIL掘りはせず、版番号・仕様・
診断コード・診断位置・受理範囲・生成意味論は変更して
いない。判断待ち8件はcompiler169とは別の判別変形で
再測定し、現行挙動を固定＋判断材料を整理した。
表示摩擦13系統191件（素182件＋誤誘導9件）は
`diag_catalog.py` へ具体策追加のみで修正した。正常入力
helloの生成バイトは既知SHA-256
（`9d2643200f39f2b7356ff70b84173395e4befa2e69bff87dfb8edf9a2f4a2004`）
と編集前後で一致。191件は取り込み前後で診断コード・
位置・終了コードを照合し差分0（全件、素／誤誘導→
具体策付き）。

## 判断待ち8件の再測定（未変更、判断材料）

1. 床除算 `//` 尾: `>> y;`・`>>> y;`・`-> y;`・
   `=> y;`・`:: y;`・`?. y;`・`?? y;`・`**= y;`・
   `<<= y;`・`>>= y;`・`{y};`・`+ +y;`・`.5;`・
   `'a';`・`y ** 2;` は次行（2:1）のままでヒントなし。
   一方 `(y);`・`y[0];`・`f(y);`・`- -y;`・`! !y;`・
   `~ ~y;`・`0x10;`・`1_000;`・`true;`・`false;`・
   `y << 2;`・`y && true;` は `//`（1:39）へ寄って
   ヒント付き（二項演算子で始まる尾・複合代入形の尾は
   寄らず、単項 `+` の重ねも寄らない非対称が残る）。
   文脈ではreturn（1:33）・tape要素代入（1:33）・
   metrics lsb／rsb（2:32）・compose第2オフセット
   （1:48）・関数第2引数（2:28）・tokens val
   （1:28）・when条件（1:81）・代入（1:30）・複合代入
   （1:31）がヒント付き。寄せ・ヒント拡大の是非は
   表示側の判断で未変更。
2. 空値CLI: `--output=`・`-o ''`・`--config=`・
   `--input-font ''`・`--outline-json ''`・
   `--outline-font ''` は空値が取り消しでrc 0（空の
   outputは既定名 `hello.ttf` へ落ちることを実測）。
   一方 `--output ' '` は空白1文字の名前のファイルを
   実際に作り、`--config ' '`・タブ1文字はrc 2
   （空値だけが取り消しで、空白は取り消しでない）。
   列挙系は大文字形（`AUTO`・`JSON`・`KEEP-APPEND`・
   `FORBID`）がrc 2で、接頭辞省略 `--prof auto` は
   rc 0。`--selector-band` は前後空白付き数値・`+0`・
   `00`・`010`・`65536`・巨大数がrc 0で、` none`・
   `none ` はrc 2（none側だけ空白不可の非対称が残る）。
   `--check=true`・`--quiet=true` はrc 2、空のソース
   パスはrc 2、空のstdinは警告付きrc 0。パス空値の
   エラー化は現行の取り消し利用を壊すため判断待ち。
3. 複数compose TH050: 3成分の1+1+1・2+1分割と、
   オフセット付き3成分の1+2分割はいずれも単一形と
   バイト同一（SHA-256先頭 `39b1a1c9a1add14f`／
   `1691b7c1d4539d25`）。重複宣言の対照はmetrics・
   kerning・tokens・prep・fpgm・glyphの各ブロック
   重複とkerning pair重複が具体策付きTH050で、同じ
   成分の3回composeとオフセット違いの重複composeは
   受理される（空のcompose()は具体策付きTH001）。
   ほぼ全ての重複宣言が診断される中で複数compose
   だけが例外であり、TH050化は仕様判断待ち。
4. TH068候補混入: Width→CapHeight→Width異なる値、
   Width→Baseline→Width異なる値、Width→Top→Width
   異なる値、RightmostWidth→CapHeight→
   RightmostWidth異なる値は正確（候補は真の競合
   1本）。一方Height→Align→Height異なる値、
   RightmostWidth→RightAlign→Baseline→
   RightmostWidth異なる値、Width→Right→Bottom→Width
   異なる値、Height→Top→Bottom→Height異なる値、
   Width→Left→Right→Width異なる値、同値3回→異なる
   値、異なる値→同値へ戻る形、Height→CapHeight→
   Baseline→Height異なる値、Height→Left／Right→
   Height異なる値、Width→Align→CapHeight→Width
   異なる値、Height→Baseline→Height異なる値は候補が
   混入する（候補2〜3本、診断行より後の行が候補に
   出る形もある）。正確な競合相手の名指しは中核の
   診断詳細拡張待ち。
5. TH002再分類: Contour Right＋TopはShiftY可・
   ShiftXがTH002、Left＋BottomはShiftY可・ShiftXが
   TH002、Rightmost＋CapHeightはShiftY可・ShiftXが
   TH002、HorizontalBar＋BaselineはShiftX可・ShiftYが
   TH002、Top＋CapHeight・Bottom＋BaselineはShiftX
   可・ShiftYがTH002、Right＋Baseline・Left＋
   CapHeightはShiftY可・ShiftXがTH002で169と一貫
   （軸違いのShiftはTH014ではなく未拘束TH002）。
   仕様判断待ち。
6. 高さセレクタ名: `CAPHEIGHT`・`Xheight` はTH004で
   Baseline／CapHeight案内が出て、`cap-height`・
   `descenderHeight`・`typoAscender`・`hheaAscender`
   もTH010で同案内が出る。`capheight`・`baseLine`・
   `baseline`・`xheight`・`ascenderHeight`・
   `sCapHeight`・`sxHeight` は「もしかして
   CapHeight／Baseline」候補のみ。高さセレクタ追加・
   別名受理は仕様判断待ち（下端・上端名への案内追加
   は下の表示摩擦で行ったが、受理範囲は不変）。
7. 空白入りグリフ名・文字列リテラル: 空白・ハイフン・
   ドット・スラッシュ・コロン・先頭数字・アンダー
   スコア・`+`・`@`・`#` を含む名前、`\n`・`\t`・
   `\\`・`\"` エスケープ、生タブ、NBSP、全角空白、
   ソフトハイフン、CGJ、ALM、ZWJ家族絵文字、国旗、
   肌色修飾、キーキャップ、結合アクセントの名前は
   受理される。`\a`・`\e`・`\f`・`\v`・`\b`・`\s`・
   `\'` エスケープは具体策付きTH001。一方空名と
   絵文字14個はいずれも具体策付きTH043で、絵文字は
   post正規化で展開され63バイト境界を超える（生の
   UTF-8バイト数では56バイトでも長すぎる）。
   文字列リテラル仕様の判断待ち。
8. tokens px演算: const pxのprep `var x: px` 参照・
   `8.px * 2`・`-8.px`・`cast<int>(8.px)`・
   ShiftY引数、prepの `8.px % 2.px`・`8.px != 2.px`・
   `x += 2.px`、`tape<px, 4>` 要素へのpxは受理され、
   `val b = Tokens.<px const>` とmetrics rsbへのpx、
   kerning値・composeオフセットへのpx constは具体策
   付きTH104、`val` の `80.funits + 8.px`・
   `8.px * 2.funits` はpxリテラル案内付きTH104。
   constの `cast<px>(80.funits)` は素TH044、
   Height.ConstrainToへのpx constは素TH036だった
   ため下の表示摩擦で具体策追加した（受理範囲は
   不変）。pxが禁じられるのはtokens `val`（CVT登録
   値）とfunits要求箇所で、px型の格納・演算・比較
   自体ではない。tokens px値の受理は仕様判断待ち。

## 表示摩擦の修正（具体策追加のみ）

いずれも実測で具体策なし（182件）または誤誘導する
具体策（9件）を確認したもので、診断コード・位置・
受理範囲・生成バイトを変えず具体策追加だけで直した。
取り込み前後の191件で診断コード・位置・終了コード
差分0を実測した（hello生成バイトは編集前後SHA-256
一致）。対照としてpx→int代入のpxリテラル案内、
Width.ConstrainTo px const案内、val cast<funits>(px)
案内、px==funits案内、bool→funits代入案内、連鎖比較
案内は既存文面のままであること、同名の通常変数
（`friend`・`record`・`switch`・`xBottom`・`mirror`・
`records`・`action`・`state`）とframes同士比較・
framesと0の比較・const cast<int>(px)・valの
ConstrainToが受理されることを実測し、テストでは
現行文面でピンした（件数には含めない）。修正は
13系統191件。うちbool↔px代入の誤誘導はcompiler169
報告で「素ケースはまだ残る」と明記された残件である。

1. 高さ線bottom／top名（TH010）: `xBottom`・
   `meanTop`・`capBottom`・`baseTop`・
   `figureBottom`・`smallCapTop`・`textTop`・
   `textBottom`・`bodyTop`・`bodyBottom`・`emTop`・
   `emBottom`・`enTop`・`enBottom`・`baseBottom`・
   `meanBottom`・`flatBottom`・`roundBottom`・
   `digitTop`・`digitBottom`・`numeralTop`・
   `numeralBottom`・`barTop`・`barBottom` を既存
   高さ線案内リストへ追加。
2. 型名 `*Type`（TH051）: `renderType`・
   `hintingType`・`compositeType`・`advanceType`・
   `bearingType`・`spacingType`・`gridType`・
   `snapType`・`deltaType`・`ppemType`・`cvtType`・
   `storageType`・`functionType`・`glyphNameType`・
   `unicodeType`・`lengthType`。
3. レコード・集合トップレベルブロック（TH001）:
   `records`・`entries`・`composites`・`positions`・
   `adjustments`・`categories`・`languages`・
   `systems`・`engines`・`renderers`・`outputs`・
   `inputs`・`targets`・`profiles`・`names`・
   `aliases`・`mappings`・`bindings`・`procedures`。
4. fpgm処理単位キーワード（TH001）: `action`・
   `command`・`operation`・`helper`・`job`・`step`・
   `phase`・`workflow`・`pipeline`・`stage`・
   `process`・`reducer`・`mapper`・`sorter`・
   `visitor`・`builder`・`creator`。
5. prep型定義・分岐キーワード（TH001）: `friend`・
   `singleton`・`object`・`record`・`fileprivate`・
   `switch`・`case`・`begin`・`with`・`new`・
   `delete`・`sizeof`・`typeof`・`instanceof`・
   `sync`・`parallel`・`atomic`（名前:型の形＋prep内
   限定で、同名の通常変数は従来どおり受理）。
6. 固定・接続メソッド（TH014）: `StayAt`・
   `MergeTo`・`AnchorAt`・`PositionAt`・`LocateAt`・
   `PutAt`・`RestOn`・`StandOn`・`LeanOn`・
   `HangFrom`・`FloatAt`・`HoverAt`・`ParkOn`・
   `StandAt`・`HangAt`・`FloatOn`・`HoverOn`。
7. 変形メソッド（TH014）: `Rescale`・`Tilt`・
   `ScaleX`・`ScaleY`・`RotateX`・`RotateY`・
   `Italic`・`Bold`・`Shadow`・`Embolden`・
   `Unbold`・`Glow`。
8. glyph内Unicode特性・状態項目（TH010）: `mirror`・
   `normalization`・`charClass`・`cmapIndex`・
   `nameIndex`・`orderIndex`・`layers`・
   `canonicalClass`・`bidiType`・`joiningType`・
   `graphemeCluster`・`uppercase`・`lowercase`・
   `titlecase`・`block`・`plane`・`age`・`tags`・
   `flag`・`flags`・`state`・`status`。
9. metrics内Value／Offset／Amount項目（TH001）:
   `advanceValue`・`lsbValue`・`rsbValue`・
   `widthValue`・`heightValue`・`spacingValue`・
   `trackingValue`・`advanceOffset`・`lsbOffset`・
   `rsbOffset`・`widthOffset`・`heightOffset`・
   `spacingAmount`・`trackingAmount`・`hmtx`・
   `vmtx`・`hhea`・`maxp`。
10. frames比較（TH023／TH038）: frames==px・
    px==frames・frames==funits・frames==true・
    true==framesの5件はframesに触れない既存案内が
    誤誘導していたためframes同士の案内へ差し替え、
    frames==7・7==frames・frames==1・1==framesの
    4件は素だったため具体策追加（連鎖比較・
    px==funitsの既存案内は不変）。
11. bool／px・int／funits・frames代入（TH104）:
    bool→px代入2件とpx→bool代入1件は宣言側のpxを
    指す誤誘導案内だったため型名指しの案内へ差し替え、
    int→funits・funits→int代入とframes宣言の型違い
    7件（frames→int・int→frames・bool→frames・
    px→frames・funits→frames・frames→px・
    frames→funits）は素だったため具体策追加
    （px→int代入・bool→funits代入の既存案内は不変）。
12. tokens px／funits間cast（TH044）: const
    cast<px>(funits)・const cast<funits>(px)・val
    cast<px>(funits)の3件（val cast<funits>(px)は
    従来どおり案内あり）。
13. ConstrainToへのconstトークン（TH036）:
    Heightへのpx／funits／int const、Widthへの
    funits／bool constの5件（Widthへのpx constは
    従来どおり案内あり）。

## テスト

- 新規 `test_compiler170_handoff_b.py` **389/389 PASS**
  （exit 0、判断待ち再測定・表示摩擦13系統191件の
  新文面ピンと誤発火対照・helloバイト固定）。
- 前弾 `test_compiler169_handoff_b.py` 再実行は
  **355/355 PASS**（本系統の具体策追加による旧ピン
  破壊なし）。
- 旧テスト変更・期待緩和は行っていない。系統Bで
  触ったファイルは `diag_catalog.py`（具体策追加
  のみ）、新規テスト、本報告のみ。
- 統合回帰・受け入れ・ZIP・push・統合報告更新は
  統合担当に委ねる（本系統では実行していない）。

## 申し送り

判断待ち8件は仕様判断・受理範囲変更・中核診断詳細
拡張が要るため未変更。床除算の二項専用尾は未寄せの
まま（単項 `+` 尾の非対称含む）、空値CLIオプションは
パス取り消しとして現行利用があり判断待ち（空白は
取り消しでなく実ファイル名になる点も含む）、複数
compose文のTH050未診断、TH068正確な競合名指しは
中核の診断詳細拡張待ち、TH002再分類・高さセレクタ
追加・文字列リテラル・tokens px値は仕様判断待ち。
表示摩擦の素ケースはまだ残る（例: framesへの
px／funits代入形以外のframes引数・戻り値の型違い、
高さ線の短い接頭辞名）。残FAIL・既知制限は
LIMITATIONS.mdのとおり残る。GA・凍結・完了宣言では
ない。
