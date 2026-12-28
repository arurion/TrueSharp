# compiler158 系統B（前弾申し送り処理）

beta2保守モード。能動的FAIL掘りはせず、版番号・仕様・
診断コード・診断位置・受理範囲・生成意味論は変更して
いない。判断待ち8件はcompiler157とは別の判別変形で
再測定し、現行挙動を固定＋判断材料を整理した（本体
コード未変更）。表示摩擦候補5系統は新たに実測し、全て
診断コード・位置・受理範囲を変えず具体策追加だけで
直せたため `diag_catalog.py` へ最小追記して修正した
（編集直前に再読込・ハッシュ照合し、他系統の変更は
上書きしていない。作業開始時 `6392d87e…`、編集直前
`6ffc1378…` と他系統の追記が入っていた）。
新規 `test_compiler158_handoff_b.py` は単独実行
**179/179 PASS**（exit 0）。正常入力helloの生成バイトは
既知SHA-256（`9d2643200f39f2b7…`）と一致。
compiler157系統Bテストも再実行し155/155 PASSで、
旧表示ピンの追随は不要だった。

## 判断待ち8件の再測定（未変更、判断材料）

1. 床除算 `//` 尾: 二項・複合代入系の尾 `&& y;`・
   `|| y;`・`** y;`・`+= y;`・`-= y;`・`*= y;`・
   `== y;`・`< y;`、空白あり前置 `++ y;`、`+y;`、
   文字列／文字リテラル、`y?1:2;`、単独 `;`、`else y;`
   は次行（2:1）のままでヒントなし。式として読める尾
   `--y;`・`-y;`・空白あり `! y;`・`~ y;`・`true;`・
   `y[0];`・`y.x;`・`0x10;`・`1.5;`・`null;`・`(y+1);`
   は `//` 位置（1:39）へ寄りヒント付き。文脈を変えても
   metrics `advance = 600 // 2;`（1:30）・代入文（1:46）・
   tokens const（1:22）・fpgm return（1:33）は寄って
   ヒント付き、metricsの二項尾 `// %= 2;` は寄らない。
   ただし `Baseline.ShiftX(1.px // 2)` は位置だけ
   `//`（1:30）へ寄ってヒントは出ない。寄せの拡大は
   表示側の判断で未変更。
2. 空値CLI: `--stab-host-time=`・`--stab-host-time
   " forbid"` はrc 2。`--outline-font=` は取り消しで
   rc 0。`--format JSON`／`Json`、`--profile " modify"`
   はrc 2で大文字小文字の畳み込み・トリミングなし。
   一方 `--selector-band NONE`／`None`／`0` と空白で
   挟んだ数値 `" 100"`／`"100 "` はrc 0（noneは
   大文字小文字を問わず、数値は空白を許す）、`-1`・
   `100.5` はrc 2。空の `--format=` は前後の有効値でも
   救われずrc 2。略記 `--form json`・`--forma=json` は
   受理される。パス系は取り消し→再設定・再設定→
   不正値とも最後勝ち。`--config ""` は取り消しでrc 0、
   空・タブのソース位置引数はrc 2。`--check` なしの
   `--output ""` は既定名 `hello.ttf` を書いてrc 0。
   パス空値のエラー化は現行の取り消し利用を壊すため
   判断待ち。
3. 複数compose TH050: 負オフセット2成分の分割、
   同一成分3回の分割、metricsブロックを後ろに置いた
   分割、分割の間にブロックコメントを挟んだ形は
   いずれも単一composeとバイト同一。対照として
   metrics重複・kerningペア重複はTH050になる。
   TH050化は仕様判断待ち。
4. TH068候補混入: 同値Height二重指定・HorizontalBar
   Align二重指定は受理される。Width→Height→Width
   （異なる値）ではHeightは候補に入らず正確だが、
   Height→Width→Height（異なる値）ではWidthが候補に
   入る。Align→Width→Alignでは診断が1本目のAlign、
   候補がWidthと2本目のAlign。Rightmost Width＋
   Leftmost Widthの後に異なるLeftmost Widthを書くと
   両方が候補に入る。CapHeight／Baselineの繰り返しは
   受理される。HorizontalBar AlignとHeightの競合は
   順序によらず正確な名指し。Width3本（w→v→w）は
   2本目が報告され候補は1・3本目。正確な競合相手の
   名指しは中核の診断詳細拡張待ち。
5. TH002再分類: HorizontalBar.Middleアンカー＋
   BaselineのShiftX・ShiftYはどちらも受理される。
   Extremes.Bottomアンカー＋LeftはShiftX可・ShiftYが
   TH002、Extremes.Rightアンカー＋TopはShiftXが
   TH002・ShiftY可で「平行可・垂直TH002」で一貫。
   垂直Shift量0、異なるセレクタへのShiftX＋ShiftY、
   `unsafe(IgnoreDof)` 内の垂直Shiftはいずれも受理
   される。仕様判断待ち。
6. 高さセレクタ名: `xHeight`（TH010）は既に
   Baseline／CapHeight案内が出る。`sCapHeight`・
   `sXHeight`（候補はCapHeight）・`cap_height`・
   `base_line`（TH010）と `BaselineLine`・`BaseLine`・
   `CapHeightPx`・`MidHeight`・`HalfHeight`・
   `DigitHeight`（TH004）は「もしかして」候補のみ。
   `OS2TypoAscender`・`WinAscender`・`WinDescender`・
   `HheaAscent`・`HheaDescent`・`Ascent`・`Descent`・
   `BASE_LINE`・`CAPHEIGHTLINE`・`TypoLine`・
   `WinLine`・`HheaLine`・`AscenderPx`・`Mean`・
   `FigureHeight`・`LowercaseHeight`・
   `UppercaseHeight`（TH004）は高さ線案内も候補も
   ない。高さセレクタ追加・別名受理は仕様判断待ち。
7. 空白入りグリフ名・文字列リテラル: 絵文字名は受理
   される。NBSP入り名前と空白入りmetrics、末尾空白の
   metrics、大文字小文字違い（`h` 対 `H`、大文字小文字
   区別の注記付き）はTH042で「もしかして」候補が出る。
   ASCII 63文字は受理、64文字と2バイト文字31・32個は
   TH043（バイト長だけでは決まらない）。NULリテラルは
   TH001。`\u` エスケープと単一引用符はTH001で専用
   ヒント付き。結合文字形同士の重複宣言はTH050だが、
   合成済みアクセントと結合文字形の重複宣言は受理
   される。全角 `Ｈ`・合字 `ﬁ` はmetricsと一致せず
   TH042で候補も出ない。文字列リテラル仕様の判断待ち。
8. tokens px演算: `val` の `1.px * 2`・`2 * 1.px`・
   `2.px / 2`・`1.px + 1.funits`、metrics `lsb` のpx、
   composeオフセットのpx、`ShiftX` へのfunits、prepの
   funits変数へのpx代入・px変数へのfunits代入、
   kerningのpx・const pxはいずれもTH104。tokens `val`
   の `cast<funits>(1.px)` はTH044。`val` の
   `1.funits * 2` とkerningのfunitsは受理される。
   pxが禁じられるのはtokens `val`（CVT登録値）と
   CVT／funits要求箇所で、px型の格納・演算自体では
   ない。tokens px値の受理は仕様判断待ち。

## 表示摩擦候補5系統（全て修正済み、`diag_catalog.py` のみ）

いずれも実測で具体策なしを確認したもので、診断
コード・位置・受理範囲は不変、具体策の追加だけである。

1. glyph内 `advance_height`・`verticalAdvance`・
   `SideBearing`・`LSBearing` の代入（TH010）に
   metricsブロックへの案内が出るようになった。
   同じくglyph内 `unicode`・`codepoint` の代入には
   割当がグリフ名（文字／post名）で決まる案内が出る。
   prep内の `advance_height` 代入には出ない
   （glyph内限定）。
2. metrics内 `advanceWidth`・`advance_width`（→
   advance）、`left`・`bearing`・`lsbearing`（→
   lsb／rsb）、`kern`（→トップレベルkerning）、
   `height`（項目なし、advance／lsb／rsbのみ）の
   代入（TH001）に実項目への案内が出るようになった
   （`width` は従来から案内あり）。
3. 裸の `Translate()`・`Move()`・`Offset()`（→
   ShiftX／ShiftY）と `Set()`・`GridAlign()`（→
   AlignToGrid等）（TH014）に案内が出るようになった
   （軸付き `TranslateX` 等は従来から案内あり）。
4. 型名 `pixel`・`pixels`・`F26Dot6`（→px型）・
   `number`（→int／px／funits）（TH051）に実在の型への
   案内が出るようになった。
5. 単位サフィックス `.pxs`・`.PX`・`.Funits`・
   `.FUnits`・`.fun`・`.fu`・`.grid`（TH059）に
   `.funits` と `.px` の列挙が出るようになった。

## テスト

- 新規 `test_compiler158_handoff_b.py` 179/179 PASS
  （判断待ち再測定・表示修正の固定と誤発火対照・
  helloバイト固定）。
- 表示修正による旧表示ピンの衝突は確認されなかった
  （対象語の旧テスト内検索で該当なし、compiler157
  系統Bテスト再実行155/155 PASS）。期待緩和・旧テスト
  変更は行っていない。
- 統合回帰・受け入れ・ZIP・push・gitは統合担当に
  委ねる（本系統では実行していない）。

## 申し送り

判断待ち8件は仕様判断・受理範囲変更・中核診断詳細
拡張が要るため未変更。表示候補5系統は修正済みで、
次弾候補として残らない。残FAIL・既知制限は
LIMITATIONS.mdのとおり残る。GA・凍結・完了宣言では
ない。
