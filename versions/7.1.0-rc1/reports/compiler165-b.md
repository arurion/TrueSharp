# compiler165 系統B（前弾申し送り処理）

beta2保守モード。能動的FAIL掘りはせず、版番号・仕様・
診断コード・診断位置・受理範囲・生成意味論は変更して
いない。判断待ち8件はcompiler164とは別の判別変形で
再測定し、現行挙動を固定＋判断材料を整理した（本体
コード未変更）。`diag_catalog.py` は直接編集せず、
表示摩擦は候補として具体文案まで下に書いた（統合時に
具体策追加のみで取り込む想定。診断コード・位置・
受理範囲・生成バイトは不変）。正常入力helloの
生成バイトは既知SHA-256（`9d2643200f39f2b7…`）と一致。

## 判断待ち8件の再測定（未変更、判断材料）

1. 床除算 `//` 尾: 比較・ビット・複合代入尾
   `< y;`・`<= y;`・`!= y;`・`** y;`・`<< y;`・
   `& y;`・`| y;`・`^ y;`・`: y;`・`;`・`+= y;`・
   `-= y;`・`*= y;`・`<<= y;`・`<=> y;` と、
   単項様でも `+ y;`・`* y;`・`&y;`・`[y];`・
   `{y};` は次行（2:1）のままでヒントなし。一方
   `- y;`・`(y);`・`y;`・`2;`・`-2;`・`!true;`
   は `//`（1:39）へ寄ってヒント付き（164の
   単項・括弧尾だけが寄る形と一貫し、`+`・`*`・
   `&` は寄らない）。文脈ではwhile条件（1:37）・
   if条件（1:34）・prep代入（1:30）・tokens const
   （1:22）・kerning値（3:39）・metrics advance
   （2:37）・composeオフセット（1:38）・括弧式
   （1:24）・負号式（1:24）・ShiftY引数（1:30）が
   寄ってヒント付き。一方Contour添字（1:22）・
   tape要素代入（1:12）・fpgm内var（1:8）は素で、
   配列リテラル文脈（1:21）は配列案内へ誤誘導
   される（下の表示候補12）。寄せ・ヒント拡大は
   表示側の判断で未変更。
2. 空値CLI: パス系は `--outline-json=`・
   `--input-font=` も空値が取り消しでrc 0。一方
   列挙・帯系の空値は全てrc 2（`--format=`・
   `--profile=`・`--mode=`・`--selector-band=`・
   `--selector-band ''`・`--stab-host-time=`）。
   `--selector-band` は `+10`・`010`・`10 `・
   `1_0`・全角数字がrc 0、`none `・` none`・
   `NaN`・`inf`・`10.5` がrc 2（none前後の空白は
   不可だが、数値側は符号・前ゼロ・末尾空白・
   アンダースコア・全角数字まで受理される）。
   列挙値は大文字小文字に厳密（`Standalone`・
   `Json`・`keep_append`・`FORBID` はrc 2）。
   空白1文字は空値ではなく、`--config ' '`・
   `--outline-font ' '` はパス不在でrc 2、
   `-o ' '` は `--check` 下でrc 0。パス空値の
   エラー化は現行の取り消し利用を壊すため判断待ち。
3. 複数compose TH050: 3成分の2+1・1+2分割、
   オフセット付き1+1分割、同成分・同オフセット
   重複の分割はいずれも単一形とバイト同一で、
   重複は単一成分とは異なる（重複成分は二重に
   描かれる）。重複宣言の対照はtokens val+const・
   prep var+val・fpgm fn＋prep var同名が具体策
   付きTH011、空composeが具体策付きTH001
   （成分1つ以上）、自己composeがTH026、未知成分
   がTH028。ほぼ全ての重複宣言が診断される中で
   複数composeだけが例外であり、TH050化は仕様
   判断待ち。
4. TH068候補混入: Width→CapHeight→Width異なる値、
   Width→HorizontalBarAlign→Width異なる値→
   HorizontalBarAlign、Height→LeftmostAlign→
   Height異なる値→LeftmostAlign、
   RightmostWidth→Top→RightmostWidth異なる値は
   正確（候補は真の競合1本）。一方
   Width→Right→Width異なる値（診断行はRight行で
   候補に後続のWidth行も入る）、Width→Baseline→
   Width異なる値、Height→Top／Bottom／CapHeight→
   Height異なる値、RightmostWidth→Left→
   RightmostWidth異なる値、同値→異なる値の2形、
   異なる値→同値→同値の2形、Width／
   RightmostWidth交差の2形は候補が混入する。
   正確な競合相手の名指しは中核の診断詳細拡張待ち。
5. TH002再分類: CapHeight＋Right、Baseline＋
   Right、Leftmost＋Top、Rightmost＋Bottom、
   HorizontalBar＋Top、Top＋Baseline、Bottom＋
   CapHeight、Left＋CapHeight、Right＋Baseline、
   Baseline＋CapHeight、CapHeight＋Baselineの
   アンカー対はいずれも「平行可・垂直TH002」で
   164と一貫。仕様判断待ち。
6. 高さセレクタ名: `capLine`・`descender`・
   `ascender`・`blueZone`・`overshootTop`・
   `meanLine`・`XHeight`・`Capheight` は既に
   Baseline／CapHeight案内が出て、`stemWidth` は
   Width.ConstrainTo案内、`underline` は固定値
   案内が出る。`baselineLine`・`capheight`・
   `baseline`・`xheight`・`cap_height`・
   `mathBaseline` は「もしかして」候補のみ。
   一方 `median`・`waistLine`・`shoulderHeight`・
   `crossbar`・`strikeout`・`axis`・`centerLine`・
   `midLine`・`smallCap`・`petiteCap`・
   `shoulderLine`・`armLine`・`barLine`・
   `underlineHeight`・`strikeoutHeight`・
   `centerHeight`・`smallCapLine`・
   `petiteCapLine`（TH010）とステム／ブルー／
   スナップ系10件は案内も候補もなく、`BASELINE2`
   はTH004で輪郭要素・raw_ptの汎用案内になる
   （下の表示候補1・2。高さセレクタ追加・別名
   受理は仕様判断待ち）。
7. 空白入りグリフ名・文字列リテラル: スラッシュ・
   結合文字・ZWSP・実タブ・アンダースコア・
   ハイフン・ドット・数字始まり・空白のみ・
   二重空白・前後空白・ASCII63文字・絵文字2個・
   RTL文字・全角・単一引用符を含む名前と
   `\\`・`\"`・`\t` エスケープは受理される。
   `\r`・`\b`・`\f`・`\v`・`\u` エスケープ、
   BOM、実制御文字、単一引用符文字列は具体策
   付きで診断され、使えるエスケープは `\t`・
   `\n`・`\"`・`\\` だけである。一方ASCII
   64文字は具体策付きTH043で、63文字が上限
   （post正規化後1〜63バイト）。文字列リテラル
   仕様の判断待ち。
8. tokens px演算: `val` のpx単独・`-8.px`・
   `8.px * 2`・`2 * 8.px`・`8.px - 2.px`・
   `8.px == 2.px`（bool）は具体策付きTH104、
   `val` のfunits+px・px+funitsも具体策付き
   TH104。一方 `const` の `8.px + 2.px`・
   `8.px * 2`・`8.px < 2.px` とprepのpx+px・
   px-px・px*int・px/int・px比較は受理され、
   const pxのShiftY量使用も受理されるが、
   const pxのkerning渡しは具体策付きTH104。
   px型varへのfunits代入とfunits型varへのpx
   代入も具体策付きTH104。pxが禁じられるのは
   tokens `val`（CVT登録値）とfunits要求箇所で、
   px型の格納・演算・変位使用自体ではない。
   tokens px値の受理は仕様判断待ち。

## 表示摩擦候補（具体文案付き、統合時に取り込み想定）

いずれも実測で具体策なし（候補1の一部・10・12の
一部は誤誘導・汎用案内）を確認したもので、診断
コード・位置・受理範囲・生成バイトを変えず具体策
追加（誤誘導は文案差し替え）だけで直せる。文案は
そのまま具体策として入れられる形で書いた。他系統の
追記と重複・競合する場合は統合時に調整し、
`test_compiler165_handoff_b.py` の素ピン・誤誘導
ピンを新文面ピンへ更新すること（期待緩和ではなく
文面追随で、診断コードと件数は同じ）。対照として
glyph内 `name`、metrics内 `advanceWidth`、型 `i8`、
ブロック `cmap`、fpgm内 `func`、prep内 `dim`、
メソッド `Align`、kerning内 `kernPair` は既に
具体策が出ることを実測し、テストでは現行文面で
ピンした（候補には数えない）。候補は12系統160件。

1. 高さ線名の取りこぼし（TH010／TH004、164候補1
   と同系統）: 既存高さ線案内リストへの名前追加で
   直せる。対象 `median`・`waistLine`・
   `shoulderHeight`・`crossbar`・`strikeout`・
   `axis`・`centerLine`・`midLine`・`smallCap`・
   `petiteCap`・`shoulderLine`・`armLine`・
   `barLine`・`underlineHeight`・
   `strikeoutHeight`・`centerHeight`・
   `smallCapLine`・`petiteCapLine`（TH010素）と
   `BASELINE2`（TH004汎用案内）。文案は既存形に
   合わせ「`median` セレクタはありません。名前の
   ある水平線は Baseline と CapHeight だけです。
   その高さは Contour[i].Extremes.Top / .Bottom
   で拘束してください。」`BASELINE2` は
   `BASELINE` の既存案内と同形に「`BASELINE2`
   セレクタはありません。名前のある水平線は
   Baseline と CapHeight だけです。ベースラインは
   Baseline で拘束してください。」
2. ステム／ブルー／スナップ名（TH010、164候補1の
   ステム系と同系統）: 対象 `stemTop`・
   `stemBottom`・`blueTop`・`blueBottom`・
   `snapZone`・`gridLine`・`zoneTop`・
   `zoneBottom`・`blueLine`・`snapLine`。文案:
   「`stemTop` セレクタはありません。ブルー値／
   ステムスナップの宣言はなく、名前のある水平線は
   Baseline と CapHeight だけです。寸法は
   tokens { val 名前 = 80.funits; } で持ち、拘束は
   Baseline / CapHeight / Contour[i].Extremes.*
   で書いてください。」
3. glyph内項目名（TH010、164候補2と同系統）:
   対象 `glyphName`・`id`・`stem`・`point`・
   `reference`・`path`・`fill`・`stroke`・
   `opacity`・`hidden`・`selected`・`note`・
   `comment`・`tag`・`group`・`variant`・
   `alternate`・`caret`。文案: 「`glyphName` と
   いう変数は宣言されていません。グリフの名前・
   識別子・描画・表示状態の項目はなく、グリフは
   glyph("名前") の名前と輪郭拘束だけで宣言
   します（成分は compose(...)、寸法は
   metrics("名前") で書いてください）。」
4. metrics内項目名（TH001、164候補3と同系統）:
   対象 `xmin`・`xmax`・`ymin`・`ymax`・`adv`・
   `hAdvance`・`vBearing`・`bearingX`・
   `bearingY`・`offsetX`・`offsetY`・`kernX`・
   `kernY`・`glyphWidth`・`glyphHeight`・
   `bboxX`。文案: 「metricsに `xmin` の項目は
   ありません。項目は advance / lsb / rsb だけ
   です（輪郭の辺は glyph 内の
   Contour[i].Extremes.* で拘束し、配置オフセット
   は compose の @(...)、字間は kerning の pair
   で調整します）。」
5. 型名（TH051、164候補4と同系統）:
   - `isize`・`u128`・`i128`・`size_t`・
     `ptrdiff_t`・`intptr_t`・`uintptr_t`:
     「`isize` 型はありません。整数は符号付き
     32ビットの int だけです。」
   - `ratio`・`fraction`: 「`ratio` 型はあり
     ません。割合は int の固定小数点か px の
     変位量で書いてください。」
   - `fixed16_16`: 「`fixed16_16` 型はあり
     ません。計算は int（固定小数点として使う）、
     変位は px、フォント単位は funits で書いて
     ください。」
   - `degrees`・`radian`: 「`degrees` 型はあり
     ません。角度の型はなく、計算は int、変位は
     px、フォント単位は funits で書いてください。」
   - `quaternion`: 「`quaternion` 型はあり
     ません。値は int / bool / px / funits の
     いずれかで宣言してください。」
   - `FUNITS`: 「`FUNITS` 型はありません。
     フォント単位の型は小文字の funits です。」
6. トップレベルブロック誤記（TH001、164候補5と
   同系統）:
   - `EBSC`・`EBLC`・`MATH`・`VORG`・`LTSH`・
     `VDMX`・`PCLT`・`cvar`: 「`EBSC` ブロックは
     ありません。フォントのテーブルを直接宣言する
     形はなく、生成時に作られます。」
   - `layers`・`outlines`: 「`layers` ブロックは
     ありません。レイヤー・輪郭の宣言はなく、
     グリフは glyph("名前") で宣言し、輪郭は
     輪郭JSON／入力フォントから来ます。」
   - `cvtTable`: 「`cvtTable` ブロックはあり
     ません。CVTに登録される寸法は tokens
     { val 名前 = 80.funits; } です。」
   - `metric`: 「`metric` ブロックはありません。
     送り幅は metrics("名前") { advance =
     600.funits; } と書いてください。」
   - `render`・`attributes`: 「`render` ブロックは
     ありません。生成条件は [Render(...)] 属性と
     CLI／設定ファイルで指定します。」
7. fpgm内キーワード誤記（TH001、164候補6と
   同系統）:
   - `callback`・`delegate`・`event`・
     `property`・`getter`・`setter`・`accessor`・
     `mutator`・`factory`: 「`callback` はあり
     ません。コールバック・プロパティ・生成子の
     形はなく、関数は fpgm 内に fn 名前(...) ->
     型 { ... } と定義してください。」
   - `get`・`set`・`init`・`deinit`・
     `constructor`: 「`get` はありません。取得子・
     初期化子の形はなく、関数は fpgm 内に
     fn 名前(...) -> 型 { ... } と定義して
     ください。」
8. prep内キーワード誤記（TH001、164候補7と
   同系統）:
   - `mutable`・`transient`: 「`mutable` はあり
     ません。可変なら `var x: int = ...;`、不変
     なら `val x: int = ...;` と書いてください。」
   - `my`・`using`・`namespace`・`import`・
     `include`・`require`: 「`my` はありません。
     名前空間・取り込みの宣言はなく、変数は
     `var x: int = ...;` / `val x: int = ...;`
     と書いてください。」
   - `move`・`copy`・`clone`・`borrow`・
     `shared`・`unique`: 「`move` はありません。
     所有権・借用の宣言はなく、値は代入で写り
     ます（例: var y: int = x;）。」
9. メソッド誤記（TH014、164候補8と同系統）:
   - `Abs`・`Min`・`Max`・`Clamp`・`Sqrt`・
     `Pow`・`Sin`・`Cos`・`Hypot`・`Sign`:
     「`Abs()` メソッドはありません。セレクタへの
     数学関数はなく、位置は Baseline / CapHeight /
     Contour[i].Extremes.* の拘束で決まります
     （計算は prep / fpgm の式で書いてください）。」
   - `DistanceTo`: 「`DistanceTo()` メソッドは
     ありません。寸法の固定は .Width.ConstrainTo
     (Tokens.<名前>) です。」
   - `Stretch`・`Compress`・`Expand`:
     「`Stretch()` メソッドはありません。グリフ
     全体の変換はなく、変位は軸ごとに
     ShiftX(...) / ShiftY(...) で書いてください。」
10. kerning内名前の誤誘導（TH001、文案差し替え。
    164候補9の残り）: `kerning { pairPos("H",
    "A") => -40.funits; }` 等14件（pairPos／
    kerningPair／right／glyphA／glyphB／value／
    amount／offset／spacing／override／Kern／
    from／to／source）は「ラムダ式はありません。
    関数は fpgm 内に…」と案内され、kerningの
    書き方に触れない（164で20件は修正済みだが、
    この14件が取りこぼし）。文案: 「kerning の
    項目は pair("H", "A") => -40.funits; の形
    だけです。`pairPos` ではなく pair と書いて
    ください。」（164と同じく kerning ブロック内
    ＋`=>`付きで発火させる想定。本物のラムダ式の
    案内は不変にすること。）
11. bool・型の使用箇所（TH017／TH104、164候補10と
    同系統）:
    - 戻り値型不一致4件（int関数で `return true;`、
      px関数で `return false;`、bool関数で
      `return 1;`、int関数で `return 0.5.px;`）:
      「戻り値の型が宣言と合いません。int なら
      整数、bool なら true / false、px なら
      0.5.px のように、宣言した型の値を返して
      ください。」（型名は実際の宣言・値で差し替え
      てもよい。）
    - int引数へ `f(true)`: 「引数の型が合い
      ません。int の引数には整数を渡してください
      （真偽値で持つなら仮引数を bool で宣言して
      ください）。」
    - metrics `advance = true;`・`advance =
      false;`・`rsb = false;`: 「metrics の
      advance は funits 型です。600.funits の
      ように書いてください。」（rsbは「metrics の
      rsb は funits 型です。40.funits のように
      書いてください。」164でlsbは案内済みと
      対照的。）
12. `//` の添字・代入・fpgm内・配列文脈（TH001、
    164候補12の残り）: Contour添字
    `Contour[0 // 2]`・`Contour[1 // 2]`、tape要素
    代入 `tape[0] = 7 // 2;`、fpgm内
    `var x: int = 7 // 2;` は具体策なしで、配列
    リテラル文脈 `var x: int = [7 // 2];` は
    配列案内へ誤誘導され、いずれも `//` ヒントが
    出ない。文案は既存形と同文「`//` は行コメント
    で、床除算・複合代入ではありません（行の残りが
    コメント化しています）。除算は `/`、複合代入は
    `x /= 2;` と書いてください。」（tape代入・
    fpgm内varは診断位置が `//` 自体にないため、
    発火条件は統合時に実測して合わせること。
    配列リテラル文脈は `//` を含む場合だけ
    ヒントを優先し、通常の配列案内は不変に
    すること。）

## テスト

- 新規 `test_compiler165_handoff_b.py` **352/352 PASS**
  （exit 0、判断待ち再測定・表示候補の素ピン／誤誘導
  ピンと誤発火対照・helloバイト固定）。初回実行は
  351/352（fpgm fn＋prep var同名の文面ピン誤り1件）
  で、文面ピンを実測文面へ直し再実行して352/352を
  確認した（期待緩和なし）。
- 関連既存テストの再実行は統合担当に委ねる
  （本系統では実行していない）。
- 旧テスト変更・期待緩和は行っていない。系統Bで
  触ったファイルは新規テストと本報告のみ。
- 統合回帰・受け入れ・ZIP・push・gitは統合担当に
  委ねる（本系統では実行していない）。

## 申し送り

判断待ち8件は仕様判断・受理範囲変更・中核診断詳細
拡張が要るため未変更。表示候補12系統160件は統合時に
具体策追加（誤誘導は文案差し替え）のみで取り込み、
素ピン・誤誘導ピンを新文面ピンへ更新すること。
残FAIL・既知制限はLIMITATIONS.mdのとおり残る。
GA・凍結・完了宣言ではない。
