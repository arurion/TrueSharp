# compiler176 系統B（前弾申し送り処理）

beta2保守モード。能動的FAIL掘りはせず、版番号・仕様・
診断コード・診断位置・受理範囲・生成意味論は変更して
いない。判断待ち8件はcompiler175とは別の判別変形で
再測定し、現行挙動を固定＋判断材料を整理した。
表示摩擦19系統276件（素259件＋もしかしてのみ17件）は
`diag_catalog.py` へ独立した表・分岐
（`_C176_B_*` 表と `_compiler176_handoff_b_hint`）による
具体策追加のみで修正した（編集直前に再読し、系統Aの
`_C176_A_*` 変更は上書きしていない。呼び出しは
contextual_hint で系統Aの後・175Bの前）。正常入力helloの
生成バイトは既知SHA-256
（`9d2643200f39f2b7356ff70b84173395e4befa2e69bff87dfb8edf9a2f4a2004`）
と一致。276件は取り込み前後で診断コード・位置・
終了コードを照合し差分0（全件、素／もしかしてのみ→
具体策付き）。

## 判断待ち8件の再測定（未変更、判断材料）

1. 床除算 `//` 尾: 演算子で始まる尾（`>y;`・`==y;`・
   `!=y;`・`&&y;`・`||y;`・`<<y;`・`>>y;`・`+=y;`・
   `-=y;`・`*=y;`・`=>y;`・`->y;`・`?y;`・`:y;`・
   `::y;`・`..y;`・`...y;`・`#y;`・`@y;`・`$y;`・
   `'a';`・`y?;`・`y:z;`・`y=>z;`・`y->z;`・`y::z;`）と
   複合代入尾（`y+=z;`・`y-=z;`・`y*=z;`・`y/=z;`・
   `y%=z;`・`y&=z;`・`y|=z;`・`y^=z;`）は次行（2:1）の
   ままでヒントなし。一方キーワード・リテラル・二項式尾
   （`else;`・`while;`・`fn;`・`tokens;`・`kerning;`・
   `metrics;`・`true;`・`false;`・`ppem;`・`Tokens;`・
   `0x10;`・`0b10;`・`08;`・`1_000;`・`2.5px;`・
   `80funits;`・`y<z;`・`y>z;`・`y==z;`・`y&&z;`・
   `y||z;`・`y<<z;`・`y>>z;`・`y[z];`・`y(z);`）は
   `//`（1:55）へ寄ってヒント付き（175の「単項・括弧・
   メンバー・数値・型名・ブロック名は寄る」と一貫し、
   演算子開始と複合代入は寄らない）。文脈ではlsb・rsb
   （2:32）・compose x（1:38）・compose y（1:48）・
   ShiftX（1:49）・ConstrainTo引数（2:61）・tape代入
   （1:33）・if条件（1:30）・return（1:33）・tokens
   const（1:22）・prep val（1:23）がヒント付きで、
   when帯（1:31）は素だったため下の表示摩擦で具体策
   追加した（寄せ自体は不変）。寄せ・ヒント拡大の是非は
   表示側の判断で未変更。
2. 空値CLI: `--profile=`・`--mode=`・
   `--selector-band=`・`--stab-host-time=`・`--check=`・
   `--no-config=`・`--verbose=`・`--format ''`・
   `--profile ''`・`--mode ''`・`--selector-band ''`・
   `--prof=`・`--sel=`・`--stab=`・`--=`・`---` はrc 2。
   `-o ''`・`--output ' '`・`--outline-json=`・`--in=`・
   `--conf=`・`--output==`・`--output=-` はrc 0だが、
   `--config ' '`・`--input-font ' '`・`--out=` はrc 2
   （パス取り消しの非対称が残る: 空白outputは取り消すが
   空白config／input-fontと `--out` 省略形は取り消さ
   ない。`--outp ''` は175でrc 0）。`--check --check` は
   rc 0、`--format json --format=` と
   `--format= --format json` は順序によらずrc 2、
   `--output= --output x.ttf` はrc 0。
   `--selector-band` は `NoNe`・`nOnE`・`00`・`01`・
   `+1`・`'1 '` がrc 0（数値の末尾空白は許すがnoneの
   空白は許さない非対称が175から継続）。
   `--profile AUTO`・`--mode REPLACE`・`--format JSON`
   はrc 2（列挙値は大文字不可）、`--stab-host-time` の
   `1.5`・`-1` はrc 2。VT・BS・DEL・CRのみのstdinは
   rc 1、タブのみ・空白のみ・ブロックコメントのみ・
   行コメントEOF・BOM+コメント・CRLFのみはrc 0。
   パス空値のエラー化は現行の取り消し利用を壊すため
   判断待ち。
3. 複数compose TH050: 6成分の3+3・2+2+2分割はいずれも
   単一形とバイト同一（SHA-256先頭 `70b9ddf1c9841c65`）、
   オフセット付き5成分の分割もバイト同一
   （`79c4f3ecf8bf0e21`）。空の `compose();` は単独でも
   前後どちらでもTH001。重複宣言の対照はtokens・prep・
   fpgmブロック重複、同名glyph、同グリフmetricsブロック
   重複、同ペアpair重複が全てTH050、同帯when帯重複は
   受理、二重unsafeはTH001。ほぼ全ての重複宣言が診断
   される中で複数composeだけが例外であり、TH050化は
   仕様判断待ち。
4. TH068候補混入: Height→Right→Height異なる値、
   Cap→Width→Height→Width異なる値、
   Width→Cap→Height→Width異なる値、
   RightmostWidth→Height→RightmostWidth異なる値、
   Height→RightmostWidth→Height異なる値、
   Cap→Baseline→Width→Width異なる値は正確（候補は真の
   競合1本）。一方Width→Right→Width異なる値、
   Left→Width→Width異なる値、Top→Height→Height異なる値、
   Baseline→Height→Height異なる値、Width同値2段→異なる値
   →同値、異なる値→Width同値2段、
   Baseline→Cap→Height→Height異なる値、
   Bottom→Height→Height異なる値、
   Width→Left→Right→Width異なる値、
   Height→Top→Bottom→Height異なる値は候補が混入する
   （候補2〜3本、診断行より後の行が候補に出る形も
   ある）。正確な競合相手の名指しは中核の診断詳細
   拡張待ち。
5. TH002再分類: Baseline・CapHeight・Extremes.Bottom・
   Extremes.Top・HorizontalBar.Middleをアンカーとし
   Extremes.Right／Top／BottomへShiftする形はいずれも
   ShiftX可・ShiftYがTH002、Extremes.Right・
   VerticalPair.Leftmost／RightmostアンカーではShiftY可・
   ShiftXがTH002で175と一貫（ターゲットによらずアンカー
   の軸で決まり、軸違いのShiftはTH014ではなく未拘束
   TH002。Contour[1]アンカーは輪郭数不足でTH108）。
   仕様判断待ち。
6. 高さセレクタ名: `winDescent`・`typoAscender`・
   `typoDescender`・`hheaDescender`・`sTypoDescender`・
   `underlinePosition`・`strikeoutPosition`・
   `overshootLine`・`ascender`・`descender`・`capheight`・
   `xheight`・`meanline`・`capLine`・`xLine`・
   `ascenderLine`・`descenderLine`・`meanLine` は
   具体策付きTH010だった。`subscript`・`superscript`・
   `baseline`（もしかしてのみ）等43件は下の表示摩擦で
   具体策追加した（受理範囲は不変）。高さセレクタ追加・
   別名受理は仕様判断待ち。
7. 空白入りグリフ名・文字列リテラル: `$`・`#`・`@`・
   `\`・`/`・`=`・`+`・`-`・`_`・`.`・`:`・空白・実タブ
   を含む名前、`\n`・`\t`・`\"`・`\\` エスケープ、
   ASCII62文字、`.`・`123`・`1abc` は受理される。
   ASCII64文字、2バイト文字31個・32個、3バイト文字
   21個・22個、絵文字15個は具体策付きTH043、空名も
   具体策付きTH043（境界はpost正規化後のバイト数で、
   非ASCIIはソース63バイト未満でも上限に達する）。
   `\r` エスケープは具体策付きTH001。文字列リテラル
   仕様の判断待ち。
8. tokens px演算: constの `8.px - 2.px`・`8.px * 2`・
   `2 * 8.px`・`8.px / 2.px`・`8.px % 2.px`・
   `8.px == 2.px`・`8.px >= 2.px`・`-8.px`・
   `8.px + 2.px`、valの `80.funits + 40.funits`、
   ShiftYへのpx constは受理され、valの `8.px - 2.px`・
   `7.frames`・`8`・`true`、metrics lsb／rsbへのpx
   const、compose xオフセットへのpx const、tape<frames>
   要素へのpx／int、fn引数funitsへのpxリテラルはTH104、
   funits戻り値へのpx constはTH017だった。包んだconst式
   （`Tokens.a - Tokens.a`・`Tokens.a * Tokens.a`・
   `Tokens.a + 0`・`0 + Tokens.a`・`Tokens.a - 0`・
   `Tokens.a * 1`・`1 * Tokens.a`・`Tokens.a / 1`・
   `(Tokens.a) + (Tokens.a)`・`-Tokens.a - Tokens.a`）の
   funits要求箇所、tape要素の型違いで宣言と代入が別行の
   形、const経由の戻り値型違いは素だったため下の表示
   摩擦で具体策追加した（受理範囲は不変）。pxが禁じ
   られるのはtokens `val`（CVT登録値）とfunits要求箇所
   で、px型の格納・演算・比較・明示cast自体ではない。
   tokens px値の受理は仕様判断待ち。

## 表示摩擦の修正（具体策追加のみ）

いずれも実測で具体策なし（259件）またはもしかしてのみの
具体策（17件）を確認したもので、診断コード・位置・
受理範囲・生成バイトを変えず具体策追加だけで直した。
取り込み前後の276件で診断コード・位置・終了コード
差分0を実測した（hello生成バイトはSHA-256一致）。
対照として同名の通常変数（`footline`・`centerline`・
`inkHeight`・`single`・`option`・`PasteTo`・`Jitter`・
`fontTable`・`comptime`・`guideCount`・`leading`・`ex`・
`IgnoreErrors`・`subscript`・`scale`・`rotate`・`flip`・
`mirror`・`scoped`・`guard`・`where`）と、when帯・
tape<px>／tape<bool>要素（別行宣言）、funits constの
metrics参照、px constのShiftY、関数名 `guard` の呼び
出し、prepのvar／val、型の合うconst戻り値、通常の
compose・kerning・tokens・fpgm fn・while・if／elseが
受理されることを実測し、テストでは現行文面でピンした
（件数には含めない。`select` は予約語で変数名・関数名に
使えないため対照から外した）。修正は19系統276件。
うち包んだconst式は175で案内が入った形の残件で、
実測で素だった（型・箇所・形）の組み合わせだけに
限定し、既に案内のある組み合わせの文面は変えていない
（composeは素だったy引数側だけに限定。x引数側は一部
既に案内がある）。

1. 高さ線footline・subscript・baseline（TH010）:
   `ascenderLine2`・`descenderLine2`・`capLine2`・
   `xLine2`・`footline`・`centerline`・`medianline`・
   `inkHeight`・`emHeight`・`bboxHeight`・
   `advanceHeight`・`stemline`・`capline`・`xline`・
   `topline`・`bottomline`・`eyeLine`・`crossLine`・
   `strokeLine`・`serifLine`・`bracketLine`・
   `terminalLine`・`xTopLine`・`baseTopLine`・
   `ascBottom`・`descTop`・`overShootLine`・`subLine`・
   `superLine`・`guideLine`・`subscript`・
   `superscript`・`subLine2`・`superLine2`・
   `footnoteLine`・`sidenoteLine`・`marginLine`・
   `headerLine`・`footerLine`・`titleLine`・
   `captionLine`・`labelLine`・`baseline`
   （175申し送りの `ascenderLine2` 等11件を含む）。
2. 型名single／option（TH051）: `intptr`・`uintptr`・
   `single`・`variant`・`option`・`result`・`mutex`・
   `atomic`・`volatile`・`signed8`・`unsigned8`・
   `int24`・`uint24`・`float8`・`bfloat16`・`fp16`。
3. 固定・接続メソッド（TH014）: `PasteTo`・`TackTo`・
   `PegTo`・`StakeTo`・`MoorTo`・`KnotAt`・`LaceTo`・
   `SealTo`。
4. 変形メソッド（TH014）: `Jitter`・`Tremor`・
   `Vibrate`・`Oscillate`・`Swirl`。
5. OpenTypeテーブルトップレベルブロック（TH001）:
   `fontTable`・`OS2Table`・`metaTable`・`SVGTable`。
6. fpgm修飾子・宣言形（TH001）: `comptime`・
   `strictfp`・`pure`（修飾子形）、`fn f(): int` の
   コロン戻り値形、fpgm内の `var`・`val` 宣言。
7. prep内キーワード（TH001）: `scoped`（名前:型の形）と
   `for`・`do`・`repeat`・`loop`・`goto`・`throw`・
   `try`・`catch`・`finally`・`with`・`defer`・
   `select`・`where`・`guard`（括弧付きの形、prep内
   限定で同名の通常変数・関数は従来どおり受理。
   `select` は予約語）。
8. glyph内個数・寸法項目（TH010）: `guideCount`・
   `height`・`inkLeft`・`inkRight`・`inkTop`・
   `inkBottom`・`bboxLeft`・`bboxRight`・`bboxTop`・
   `bboxBottom`・`xmin`・`xmax`・`ymin`・`ymax`。
9. metrics内行送り・属性項目（TH001）: `leading`・
   `lineGap`・`ascender`・`descender`・`capHeight`・
   `xHeight`・`underlinePosition`・`strikeoutPosition`・
   `unicode`・`codepoint`・`name`・`category`・`color`・
   `layer`・`export`・`visible`・`locked`・`note`・
   `tracking2`。
10. 単位サフィックス（TH059）: `.ex`・`.ch`・`.us`・
    `.ns`・`.byte`・`.bit`・`.dpi`・`.ppi`・`.kHz`・
    `.MHz`・`.GHz`・`.mol`・`.candela2`・`.lumen2`
    （数字直後の形限定）。
11. セレクタメンバー（TH014）: `Baseline.Extremes`・
    `Contour[0].Inner`・`Contour[0].Outer`。
12. unsafeフラグ（TH012）: `IgnoreErrors`・`PermitAll`・
    `TrustAll`・`OverrideChecks`・`RelaxChecks`・
    `LenientMode`・`WildMode`・`ChaosMode`・`YoloMode`・
    `TurboMode`・`ExpertMode`・`ProMode`・`MasterMode`。
13. 包んだconst式のfunits要求箇所（TH104／TH024）:
    metrics advance／kerning値／compose yオフセット
    へのpx／frames／int／bool constの
    `Tokens.a - Tokens.a`・`Tokens.a * Tokens.a`・
    `Tokens.a + 0`・`0 + Tokens.a`・`Tokens.a - 0`・
    `Tokens.a * 1`・`1 * Tokens.a`・`Tokens.a / 1`・
    `(Tokens.a) + (Tokens.a)`・`-Tokens.a - Tokens.a`
    形のうち実測で素だった84件（boolの
    `-Tokens.a - Tokens.a` 形はTH024。既に案内のある
    組み合わせ、例えばpx／framesのmetrics・kerningの
    `-`・`*`・`+ 0` 形は従来文面のまま）。
14. tape要素の型違い・別行宣言（TH104）: tape<px>要素
    へのfunits／bool、tape<bool>要素へのint、tape<int>
    要素へのbool、tape<funits>要素へのint／boolで、
    宣言と代入が別行の形12件（175の同行形と同一文面。
    同型の代入は従来どおり受理）。
15. tokens内宣言形（TH001）: tokens内の `var`・`tape`
    宣言、初期値なしの `val a;`・`const a;`。
16. kerning形（TH001）: `pair("H","A"): -40.funits;` の
    コロン形、`"H" "A" => -40.funits;` のグリフ名だけの形。
17. compose修飾形（TH001）: 成分への `scale(...)`・
    `rotate(...)`・`flip(...)`・`mirror(...)`、
    括弧なしの `@10.funits`。
18. when形（TH001）: `when (ppem in 9..12)` の帯を条件に
    書く形、when帯内の `in 9 // 2`・`in 9..12 // 2`
    （床除算の具体策。正しい帯の形は従来どおり受理）。
19. const経由の戻り値型違い（TH017）: funits戻り値への
    px const、px戻り値へのfunits const、int戻り値への
    px／bool const、frames戻り値へのpx const、bool
    戻り値へのint const（リテラル形は従来どおり案内あり、
    型の合うconst戻り値は受理）。

## テスト

- 新規 `test_compiler176_handoff_b.py` **589/589 PASS**
  （exit 0、判断待ち再測定・表示摩擦19系統276件の
  新文面ピンと誤発火対照・helloバイト固定）。
- 前弾 `test_compiler175_handoff_b.py` 再実行は
  **542/542 PASS**（本系統の具体策追加による旧ピン
  破壊なし。新文面ピンへの追随が必要な既存テストは
  なし）。
- 旧テスト変更・期待緩和は行っていない。系統Bで
  触ったファイルは `diag_catalog.py`（独立した表・
  分岐による具体策追加のみ）、新規テスト、本報告のみ。
- 統合回帰・受け入れ・ZIP・push・統合報告更新は
  統合担当に委ねる（本系統では実行していない）。

## 申し送り

判断待ち8件は仕様判断・受理範囲変更・中核診断詳細
拡張が要るため未変更。床除算の演算子開始尾・複合代入尾は
未寄せのまま、空値CLIオプションはパス取り消しとして
現行利用があり判断待ち（空白outputは取り消すが空白
config／input-fontと `--out` 省略形は取り消さない点、
`--selector-band` の数値末尾空白は許すがnoneの空白は
許さない点も含む）、複数compose文のTH050未診断、
TH068正確な競合名指しは中核の診断詳細拡張待ち、
TH002再分類・高さセレクタ追加・文字列リテラル・
tokens px値は仕様判断待ち。表示摩擦の素ケースはまだ
残る（例: 包んだconst式のcompose x引数側の一部
（`Tokens.a - Tokens.a` のint形等）、tape要素の型違いで
宣言が別ブロックの形、制御構文キーワードの括弧なし形）。
残FAIL・既知制限はLIMITATIONS.mdのとおり残る。
GA・凍結・完了宣言ではない。
