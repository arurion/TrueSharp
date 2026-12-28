# compiler164 系統B（前弾申し送り処理）

beta2保守モード。能動的FAIL掘りはせず、版番号・仕様・
診断コード・診断位置・受理範囲・生成意味論は変更して
いない。判断待ち8件はcompiler163とは別の判別変形で
再測定し、現行挙動を固定＋判断材料を整理した（本体
コード未変更）。`diag_catalog.py` は直接編集せず、
表示摩擦は候補として具体文案まで下に書いた（統合時に
具体策追加のみで取り込む想定。診断コード・位置・
受理範囲・生成バイトは不変）。正常入力helloの
生成バイトは既知SHA-256（`9d2643200f39f2b7…`）と一致。

## 判断待ち8件の再測定（未変更、判断材料）

1. 床除算 `//` 尾: 比較・矢印・その他演算尾
   `>= y;`・`== y;`・`=> y;`・`-> y;`・`... y;`・
   `? y;`・`++ y;`・`/= y;`・`%= y;`・`&& y;`・
   `|| y;`・`, y;`・`) ;`・`] ;`・`} ;` は次行
   （2:1）のままでヒントなし。一方単項様の尾
   `! y;`・`~ y;`・`-- y;` は `//`（1:39）へ寄って
   ヒント付き（163の単項・括弧尾だけが寄る形と
   一貫）。文脈ではfpgm return（1:33）・tokens val
   （1:28）・prep var初期化（1:23）・metrics lsb
   （2:32）・else分岐（1:58）・for条件（1:35）・
   関数呼び出し引数（2:25）が寄ってヒント付き。
   一方Shift引数（1:30）・ConstrainTo引数（2:61）・
   tape添字（1:21）・属性（1:9）は位置は `//` に
   あるのにヒントが出ない（下の表示候補12）。
   寄せ・ヒント拡大は表示側の判断で未変更。
2. 空値CLI: パス系は両形とも空値が取り消しでrc 0
   （`--outline-font=`・`--outline-font ''`・
   `--config=`・`--config ''`・`-o ''`・
   `--output ''`・`--outline-json ''`・
   `--input-font ''`。`--config` の空値は163の
   `--config ' '`（rc 2）と対照的）。`--output=` は
   生成時も既定名hello.ttfへ書いてrc 0。列挙系
   `--stab-host-time ''` はrc 2。`--selector-band`
   は `NONE`・`None`・`0`・`999999`・タブ前置が
   rc 0、`-1`・`1e2`・`0x10`・`10px` がrc 2
   （noneの大文字小文字は問わず、負数・指数・
   16進・単位付きは不可）。列挙値は大文字・前後
   空白に厳密（`--profile AUTO`・`' standalone'`・
   `--format JSON`・`'json '`・`--mode REPLACE` は
   rc 2）。パス空値のエラー化は現行の取り消し
   利用を壊すため判断待ち。
3. 複数compose TH050: 4成分の2+2分割・1+1+1+1
   分割、同成分重複の1+1分割はいずれも単一形と
   バイト同一で、単一成分とは異なる（重複成分は
   二重に描かれる）。compose文の間にセレクタ文を
   挟む形は具体策付きTH032。重複宣言の対照は
   tokens val重複・prep var重複が具体策付きTH011、
   fpgm fn重複が具体策付きTH018。一方metrics項目
   重複（advance 2回）とkerning同一pair重複は素の
   TH050（下の表示候補11）。ほぼ全ての重複宣言が
   診断される中で複数composeだけが例外であり、
   TH050化は仕様判断待ち。
4. TH068候補混入: Width→Top→Width異なる値、
   Height→Left／Right／LeftmostAlign→Height異なる
   値、異なる値→同値の順序2形、Width→CapHeight→
   Width異なる値→CapHeightは正確（候補は真の競合
   1本）。一方Width→Bottom→Width異なる値は候補に
   LeftmostAlign行も入り、Width→Left→Width異なる
   値は候補にLeft行も入る。Align挟み同値→異なる値
   の三つ組2形、RightmostWidth→Baseline→
   RightmostWidth異なる値、Width→RightmostWidth
   同値→RightmostWidth異なる値（候補3本）、
   Height→Baseline→Height異なる値→Baseline
   （候補3本）も混入する。正確な競合相手の名指しは
   中核の診断詳細拡張待ち。
5. TH002再分類: Bottom＋Right、Top＋Right、
   Left＋Top、Right＋Top、Bottom＋Left、Top＋Left、
   HorizontalBar＋Bottom、CapHeight＋Left、
   Baseline＋Left、Leftmost＋Bottom、Rightmost＋Top、
   Left＋Baseline、Right＋CapHeight、
   HorizontalBar＋Baselineのアンカー対はいずれも
   「平行可・垂直TH002」で163と一貫。仕様判断待ち。
6. 高さセレクタ名: `xLine`・`capTop`・
   `descenderLine`・`typoAscender`・`typoDescender`・
   `winAscent`・`winDescent`・`hheaAscender`・
   `hheaDescender`・`overshoot`・`figureHeight`・
   `liningHeight`・`xHeight`・`XHEIGHT`・`Ascender`・
   `Descender`・`sTypoDescender`・`usWinDescent` は
   既にBaseline／CapHeight案内が出る。
   `ascenderLine`・`stemHeight`・`horizontalStem`・
   `xHeightLine`・`capHeightLine`・`baselineHeight`・
   `smallCapHeight`・`axisHeight`・`subHeight`・
   `supHeight`・`capHeight2`（TH010）は「もしかして」
   候補のみ。一方 `overshootBottom`・`blueValue`・
   `mainStem`・`snapWidth`・`gridSnap`・`mathAxis`・
   `underlinePosition`・`strikeoutPosition`・`capHt`・
   `xHt`・`baseHt`（TH010）は案内も候補もなく、
   `BASE`・`CAP` はTH004で輪郭要素・raw_ptの汎用
   案内になる（下の表示候補1。`BASELINE`・
   `CAPHEIGHT`・`XHEIGHT` は高さ案内済みと対照的）。
   高さセレクタ追加・別名受理は仕様判断待ち。
7. 空白入りグリフ名・文字列リテラル: コロン・
   セミコロン・波括弧・角括弧・丸括弧・カンマ・
   イコール・プラス・パーセント・チルダ・
   バッククォート・パイプ・アンパサンド・スター・
   クエスチョン・バン・ドル・キャレット・絵文字・
   漢字・NBSP・ZWJを含む名前と `\n` エスケープは
   受理される。`\0`・`\a`・`\x`・`\'` エスケープと
   実DEL文字は具体策付きで診断される。一方漢字
   21文字（UTF-8で63バイト）は既に具体策付きTH043
   で、漢字20文字＋HHもTH043。長さ制限はpost
   正規化後に掛かるため、非ASCII名はUTF-8バイト数
   の見かけより早く上限に達する。文字列リテラル
   仕様の判断待ち。
8. tokens px演算: `const` のpx自体は受理され、
   px型varへの格納・ShiftX量としての使用も受理
   されるが、const pxのmetrics advance渡しと
   composeオフセット渡しは具体策付きTH104。
   `val` の `8.px + 2.px`・`8.px / 2`・`8.px % 2`・
   `8.px < 2.px` は具体策付きTH104、
   `cast<funits>(8.px)` は具体策付きTH044、
   `cast<px>(80.funits)` はTH044。prepの
   funits+px・px+funitsとconstのfunits+pxは
   具体策付きTH104。一方composeオフセットの
   funits＋素の整数混在は左右どちらでも受理され、
   163の全て素の整数（具体策付きTH104）と対照的。
   pxが禁じられるのはtokens `val`（CVT登録値）と
   funits要求箇所で、px型の格納・演算・変位使用
   自体ではない。tokens px値の受理は仕様判断待ち。

## 表示摩擦候補（具体文案付き、統合時に取り込み想定）

いずれも実測で具体策なし（候補1の一部・9は誤誘導・
汎用案内）を確認したもので、診断コード・位置・
受理範囲・生成バイトを変えず具体策追加（誤誘導は
文案差し替え）だけで直せる。文案はそのまま具体策
として入れられる形で書いた。他系統の追記と重複・
競合する場合は統合時に調整し、
`test_compiler164_handoff_b.py` の素ピン・誤誘導
ピンを新文面ピンへ更新すること（期待緩和ではなく
文面追随で、診断コードと件数は同じ）。対照として
高さ名 `xLine`、glyph内 `width`、metrics内 `width`、
型 `i32`、ブロック `head`、fpgm内 `public`、prep内
`let`、メソッド `Snap` は既に具体策が出ることを
実測し、テストでは現行文面でピンした（候補には
数えない）。候補は12系統157件。

1. 高さ・ステム名の取りこぼし（TH010／TH004、
   163候補1と同系統）: 既存高さ線案内リストへの
   名前追加で直せる。対象 `overshootBottom`・
   `blueValue`・`mainStem`・`snapWidth`・`gridSnap`・
   `mathAxis`・`underlinePosition`・
   `strikeoutPosition`・`capHt`・`xHt`・`baseHt`
   （TH010素）と `BASE`・`CAP`（TH004汎用案内）。
   文案は既存形に合わせ「`overshootBottom`
   セレクタはありません。名前のある水平線は
   Baseline と CapHeight だけです。その高さは
   Contour[i].Extremes.Top / .Bottom で拘束して
   ください。」ステム系（mainStem等）は「ブルー値／
   ステムスナップの宣言はありません。寸法は
   tokens { val 名前 = 80.funits; } で持ち、拘束は
   Baseline / CapHeight / Contour[i].Extremes.* で
   書いてください。」としてもよい。`BASE`・`CAP` は
   `BASELINE`・`CAPHEIGHT` の既存案内と同形に
   「`BASE` セレクタはありません。名前のある
   水平線は Baseline と CapHeight だけです。
   ベースラインは Baseline で拘束してください。」
   （CAPはCapHeightで差し替え）。
2. glyph内項目名（TH010、163候補2と同系統）:
   - `bounds`・`order`・`category`・`script`・
     `language`・`export`・`visible`・`locked`・
     `color`・`layer`・`master`・`instance`・
     `style`・`family`・`version`・`copyright`・
     `license`: 「`bounds` という変数は宣言されて
     いません。グリフのメタ情報・分類・色・レイヤー
     の項目はなく、グリフは glyph("名前") の名前と
     輪郭拘束だけで宣言します。」
   - `units`・`upm`・`grid`: 「`units` という変数は
     宣言されていません。フォント全体の寸法の項目は
     なく、寸法は tokens { val 名前 = 80.funits; }
     で持ち、拘束は Baseline / CapHeight /
     Contour[i].Extremes.* で書いてください。」
   - `scale`・`rotation`・`transform`・`matrix`・
     `offset`・`center`: 「`scale` という変数は宣言
     されていません。グリフ全体の変換の項目はなく、
     配置は compose の @(...)、変位は ShiftX /
     ShiftY で書いてください。」
   - `left`・`right`・`top`・`bottom`: 「`left` と
     いう変数は宣言されていません。輪郭の辺は
     Contour[i].Extremes.Left / .Right / .Top /
     .Bottom で拘束してください。」
   - `ppem`（TH008）: 「`ppem` へは代入できません。
     ppemの項目はなく、寸法は tokens { val 名前 =
     80.funits; } で持ってください。」
3. metrics内項目名（TH001、163候補3と同系統）:
   - `vAdvance`・`advanceY`: 「metricsに `vAdvance`
     の項目はありません。項目は advance / lsb / rsb
     だけです（縦書きの送り幅の宣言はありません）。」
   - `ligature`・`anchor`: 「metricsに `ligature` の
     項目はありません。項目は advance / lsb / rsb
     だけです（合字・アンカーの宣言はありません。
     字間は kerning の pair で調整します）。」
   - `bboxWidth`・`bboxHeight`: 「metricsに
     `bboxWidth` の項目はありません。項目は
     advance / lsb / rsb だけです（輪郭の辺は glyph
     内の Contour[i].Extremes.* で拘束します）。」
   - `em`・`units`・`scale`: 「metricsに `em` の
     項目はありません。項目は advance / lsb / rsb
     だけです（フォント全体の寸法の項目はありません）。」
   - `advance2`・`lsbX`・`rsbX`: 「metricsに
     `advance2` の項目はありません。送り幅は
     `advance`、サイドベアリングは `lsb` / `rsb`
     です（例: advance = 600.funits;）。」
   - `right`: 「metricsに `right` の項目はあり
     ません。項目は advance / lsb / rsb だけです
     （右サイドベアリングは `rsb` です）。」
4. 型名（TH051、163候補4と同系統）:
   - `u64`: 「`u64` 型はありません。整数は符号付き
     32ビットの int だけです。」
   - `never`・`unknown`: 「`never` 型はありません。
     値は int / bool / px / funits のいずれかで
     宣言してください。」
   - `num`: 「`num` 型はありません。計算は int、
     変位は px、フォント単位は funits で書いて
     ください。」
   - `angle`・`pt`・`rem`: 「`angle` 型はあり
     ません。角度・ポイント・相対単位の型はなく、
     計算は int、変位は px、フォント単位は funits
     で書いてください。」
   - `Px`・`INT`: 「`Px` 型はありません。変位の型は
     小文字の px です。」（INTは「整数の型は小文字の
     int です」で差し替え。）
5. トップレベルブロック誤記（TH001、163候補5と
   同系統）:
   - `os2`・`GDEF`・`hdmx`・`DSIG`・`EBDT`・
     `CBDT`・`CPAL`: 「`os2` ブロックはありません。
     フォントのテーブルを直接宣言する形はなく、
     生成時に作られます。」
   - `HVAR`・`VVAR`: 「`HVAR` ブロックはありません。
     可変フォントの軸・バリエーション宣言はなく、
     単一スタイルで生成されます。」
   - `BASE`・`JSTF`・`marks`・`ligatures`・
     `alternates`: 「`BASE` ブロックはありません。
     レイアウト宣言はなく、カーニングだけが
     kerning { pair("H", "A") => -40.funits; }
     から GPOS として生成されます。」
   - `styles`・`sources`・`exports`・`config`・
     `copyright`・`license`・`version`・`family`・
     `style`・`weight`・`width`・`units`・`grid`:
     「`styles` ブロックはありません。フォント情報・
     設定の宣言はなく、生成条件は [Render(...)]
     属性と CLI／設定ファイルで指定します。」
   - `characters`・`codepoints`・`encoding`:
     「`characters` ブロックはありません。グリフは
     glyph("名前") で宣言し、符号位置の表は生成時に
     作られます。」
   - `compose`: 「`compose` ブロックはありません。
     複合グリフは glyph("名前") { compose("A",
     "acute"); } のように glyph 内で書いてください。」
   - `kerning2`・`metrics2`・`tokens2`・`glyph2`:
     「`kerning2` ブロックはありません。カーニングは
     `kerning` ブロック1つへ統合してください。」
     （他も同文で名前を差し替え。）
6. fpgm内キーワード誤記（TH001、163候補6と同系統）:
   - `yield`・`routine`: 「`yield` はありません。
     関数は fpgm 内に fn 名前(...) -> 型 { ... } と
     定義してください。」
   - `native`・`template`・`generic`: 「`native` は
     ありません。外部関数・テンプレート・総称の形は
     なく、関数は fpgm 内に fn 名前(...) -> 型
     { ... } と定義してください。」
   - `sealed`・`internal`・`friend`・`operator`:
     「`sealed` はありません。修飾子を外して fn
     名前(...) -> 型 { ... } と定義してください。」
7. prep内キーワード誤記（TH001、163候補7と同系統）:
   - `define`・`extern`・`own`: 「`define` はあり
     ません。可変なら `var x: int = ...;`、不変なら
     `val x: int = ...;` と書いてください。」
   - `out`・`inout`: 「参照引数はありません。関数は
     値を受け取って値を返すだけです。カウンタを
     進めるなら戻り値を代入し直してください。」
     （prep内 `ref` の既存案内と同形。）
   - `integer`: 「`integer` はありません。整数の
     型は int です（例: var x: int = 1;）。」
8. メソッド誤記（TH014／TH027、163候補8と同系統）:
   - `Scale`・`Rotate`: 「`Scale()` メソッドは
     ありません。グリフ全体の変換はなく、変位は
     軸ごとに ShiftX(...) / ShiftY(...) で書いて
     ください。」
   - `Dist`・`Distance`: 「`Dist()` メソッドはあり
     ません。寸法の固定は .Width.ConstrainTo
     (Tokens.<名前>) です。」
   - `Delta`・`Push`・`Pull`: 「`Delta()` メソッドは
     ありません。変位は軸ごとに ShiftX(...) /
     ShiftY(...) で、向きは量の符号で表してください
     （例: ShiftX(-0.5.px)）。」
   - `Midpoint`: 「`Midpoint()` メソッドはあり
     ません。位置は Baseline / CapHeight /
     Contour[i].Extremes.* の拘束で決まります。」
   - `Width`・`Height`（TH027）: 「`Width()` は
     メソッドではありません。寸法の固定は
     .Width.ConstrainTo(Tokens.<名前>) と書いて
     ください。」（Heightは .Height. で差し替え。）
9. kerning内名前の誤誘導（TH001、文案差し替え。
   163候補9の残り）: `kerning { kerning("H", "A")
   => -40.funits; }` 等20件（kerning／pairValue／
   kernValue／leftClass／rightClass／firstGlyph／
   secondGlyph／glyph1／glyph2／adjust／adjustment／
   exceptions／overrides／rule／entry／record／
   PairPos／KernPair／KERN／Pair2）は「ラムダ式は
   ありません。関数は fpgm 内に…」と案内され、
   kerningの書き方に触れない（163で14件は修正済み
   だが、この20件が取りこぼし）。文案:
   「kerning の項目は pair("H", "A") => -40.funits;
   の形だけです。`kerning` ではなく pair と書いて
   ください。」（163と同じく kerning ブロック内＋
   `=>` 付きで発火させる想定。本物のラムダ式の
   案内は不変にすること。）
10. boolの使用箇所（TH104、163候補10と同系統）:
    - `var x: px = true;`: 「px 型に bool は代入
      できません。変位量は 0.5.px のように px で
      書いてください。」
    - `var x: funits = true;`: 「funits 型に bool は
      代入できません。フォント単位は 80.funits の
      ように書いてください。」
    - metrics `lsb = true;`: 「metrics の lsb は
      funits 型です。40.funits のように書いて
      ください。」
    - kerning値 `pair("H","A") => true;`:
      「kerning の値は funits 型です。-40.funits の
      ように書いてください。」
    - composeオフセット `@(true, false)`:
      「compose のオフセットは funits 型です。
      @(10.funits, 0.funits) のように `.funits` を
      付けてください。」
11. 重複項目・pair（TH050）: metrics項目重複
    （advance 2回）とkerning同一pair重複は素の
    TH050で、重複ブロック・重複glyph（具体策付き）
    と対照的。文案: 「metrics の `advance` 項目の
    宣言が重複しています。1つに統合してください
    （同じ項目を分けて書く形はありません）。」
    kerningは「kerning の pair の宣言が重複して
    います。1つに統合してください（同じ pair を
    分けて書く形はありません）。」
12. `//` の引数・添字・属性文脈（TH001）:
    Shift引数 `Baseline.ShiftX(0.5.px // 2)`・
    ConstrainTo引数 `ConstrainTo(Tokens.w // 2)`・
    tape添字 `tape[7 // 2]`・属性 `[Render(7 // 2)]`
    は診断位置が `//` にあるのに `//` ヒントが
    出ない（163で寄せ済みの文脈と対照的）。文案は
    既存形と同文「`//` は行コメントで、床除算・
    複合代入ではありません（行の残りがコメント化
    しています）。除算は `/`、複合代入は
    `x /= 2;` と書いてください。」

## テスト

- 新規 `test_compiler164_handoff_b.py` **346/346 PASS**
  （exit 0、判断待ち再測定・表示候補の素ピン／誤誘導
  ピンと誤発火対照・helloバイト固定）。初回実行は
  344/346（metrics `width` 対照の文面ピン誤り1件と、
  他系統の並行編集中に起きたkerning `glyph1` の
  traceback 1件）で、文面ピンを実測文面へ直し
  再実行して346/346を確認した（期待緩和なし。
  tracebackは再実行で再現していない）。
- 関連既存テストの再実行は統合担当に委ねる
  （本系統では実行していない）。
- 旧テスト変更・期待緩和は行っていない。系統Bで
  触ったファイルは新規テストと本報告のみ。
- 統合回帰・受け入れ・ZIP・push・gitは統合担当に
  委ねる（本系統では実行していない）。

## 申し送り

判断待ち8件は仕様判断・受理範囲変更・中核診断詳細
拡張が要るため未変更。表示候補12系統157件は統合時に
具体策追加（誤誘導は文案差し替え）のみで取り込み、
素ピン・誤誘導ピンを新文面ピンへ更新すること。
残FAIL・既知制限はLIMITATIONS.mdのとおり残る。
GA・凍結・完了宣言ではない。
