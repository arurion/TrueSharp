# compiler163 系統B（前弾申し送り処理）

beta2保守モード。能動的FAIL掘りはせず、版番号・仕様・
診断コード・診断位置・受理範囲・生成意味論は変更して
いない。判断待ち8件はcompiler162とは別の判別変形で
再測定し、現行挙動を固定＋判断材料を整理した（本体
コード未変更）。`diag_catalog.py` は直接編集せず、
表示摩擦は候補として具体文案まで下に書いた（統合時に
具体策追加のみで取り込む想定。診断コード・位置・
受理範囲・生成バイトは不変）。正常入力helloの
生成バイトは既知SHA-256（`9d2643200f39f2b7…`）と一致。

## 判断待ち8件の再測定（未変更、判断材料）

1. 床除算 `//` 尾: 比較・複合代入・その他演算尾
   `<= y;`・`!= y;`・`+= y;`・`-= y;`・`*= y;`・
   `** y;`・`?? y;`・`:: y;`・`.y;`・`; y;`・
   `<< y;`・`| y;`・`& y;`・`^ y;` は次行（2:1）の
   ままでヒントなし（162の単項・括弧尾だけが寄る形と
   一貫）。文脈ではif条件（1:14）・while条件（1:17）・
   代入右辺（1:30）・tokens const（1:30）・metrics
   advance（1:37）・kerning値（1:39）・compose
   オフセット（1:38）が寄ってヒント付き。三項文脈
   `true ? 7 // 2 : 1` は1:26で三項演算子案内が出て
   `//` ヒントは出ない。metrics名
   `metrics("H" // "A")` とkerning名
   `pair("H" // "A", "A")`・`pair("H", "A" // "H")`
   は素のTH001（下の表示候補11。162でglyph／compose
   名は案内済みだがmetrics／kerning名が取りこぼし）。
   寄せ・ヒント拡大は表示側の判断で未変更。
2. 空値CLI: パス系は `=` 形でも空値が取り消しで
   rc 0（`--output=`・`--outline-json=`・
   `--input-font=`）。列挙・数値系は空値を両形とも
   rc 2（`--profile=`・`--mode=`・`--format=`・
   `--stab-host-time=`・`--selector-band=` と空白
   区切りの空値4件）。`--selector-band` は `none`・
   `00`・`+10`・`" 10"`・`"10 "` がrc 0、`10.5` が
   rc 2（前後空白・符号・先行ゼロ可、小数不可）。
   `--profile Standalone` はrc 2（大文字不可）。
   `--output " "` は `--check` 下でrc 0、
   `--config " "` はrc 2。パス空値のエラー化は現行の
   取り消し利用を壊すため判断待ち。
3. 複数compose TH050: 3成分の1+2分割・1+1+1分割、
   オフセット+素・素+オフセットの2成分分割はいずれも
   単一形とバイト同一。重複宣言の対照はglyph重複が
   具体策付きTH050、kerning逆順pairは受理。一方
   metrics／kerning／tokens／prep／fpgmブロックの
   重複は素のTH050（下の表示候補12）。ほぼ全ての
   重複宣言が診断される中で複数composeだけが例外で
   あり、TH050化は仕様判断待ち。
4. TH068候補混入: Width→CapHeight→Width異なる値と
   Width→HorizontalBarAlign→Width異なる値は正確
   （候補は真の競合1本）。一方Width→RightmostAlign→
   Width異なる値はAlign行（4行目）が報告され候補は
   3・5行目、RightmostAlign挟み2形・
   HorizontalBarAlign挟みHeight形も同様。Height→
   Baseline→Height異なる値は候補にBaseline行も入り、
   Height→CapHeight→Height異なる値はCapHeight行
   報告。RightmostWidth異なる値の3形、同値→異なる値
   の三つ組2形、Baseline→Height→Baseline→Height
   異なる値（候補3本）も混入する。正確な競合相手の
   名指しは中核の診断詳細拡張待ち。
5. TH002再分類: Topアンカー＋Left、Leftアンカー＋
   Bottom、Rightアンカー＋Bottom、HorizontalBar
   アンカー＋Top、CapHeightアンカー＋Right、Baseline
   アンカー＋Right、Leftmostアンカー＋CapHeight、
   Rightmostアンカー＋Baselineはいずれも「平行可・
   垂直TH002」で162と一貫。仕様判断待ち。
6. 高さセレクタ名: `xHeightTop`・`capheight`・
   `baseline`・`sCapHeight`・`xheight`（TH010）は
   「もしかして」候補のみ。`capLine`・`ascender`・
   `descender`・`sTypoAscender`・`usWinAscent`・
   `blueZone`・`meanLine`（TH010）は既にBaseline／
   CapHeight案内が出る。`overshootTop`・`stemSnap`・
   `snapH`・`snapV`・`dominantStem`・`verticalStem`・
   `cap`・`xTop`（TH010）は案内も候補もなく、
   `Cap`・`StdHW`・`StdVW` はTH004で輪郭要素・
   raw_ptの汎用案内になる（下の表示候補1）。
   高さセレクタ追加・別名受理は仕様判断待ち。
7. 空白入りグリフ名・文字列リテラル: `\t`・`\"`・
   `\\` エスケープと空白・スラッシュ・ドット・
   ハイフン・先頭数字・結合文字・RTL・単一引用符
   内包・タブ実文字・アンダースコア・`@`・`#` を
   含む名前と63バイト名は受理される。`\r`・`\u`
   エスケープ、実改行、空名は具体策付きで診断され、
   空白入りmetrics／compose名は不在として案内される。
   一方64バイト名は素のTH043（下の表示候補13。
   空名は案内済みだが長さ超過は素）。文字列リテラル
   仕様の判断待ち。
8. tokens px演算: `val` の `8.px * 2`・
   `8.px - 2.px`・`-8.px`・`80.funits + 8.px`・
   `cast<int>(8.px)`・`8.px + 1` はいずれも具体策
   付きTH104、prepのpx演算・px比較とconst funitsの
   metrics渡しは受理。一方 `var x: int = true;`・
   `var x: int = 80.funits;`・composeオフセットへの
   素の整数は素のTH104（下の表示候補10）。
   pxが禁じられるのはtokens `val`（CVT登録値）と
   CVT／funits要求箇所で、px型の格納・演算・変位
   使用自体ではない。tokens px値の受理は仕様判断待ち。

## 表示摩擦候補（具体文案付き、統合時に取り込み想定）

いずれも実測で具体策なし（候補9・11・13の一部と
prep `register` は誤誘導・汎用案内）を確認したもので、
診断コード・位置・受理範囲・生成バイトを変えず具体策
追加（誤誘導は文案差し替え）だけで直せる。文案は
そのまま具体策として入れられる形で書いた。他系統の
追記と重複・競合する場合は統合時に調整し、
`test_compiler163_handoff_b.py` の素ピン・誤誘導
ピンを新文面ピンへ更新すること（期待緩和ではなく
文面追随で、診断コードと件数は同じ）。対照として
高さ名 `capLine`、glyph内 `advanceWidth`、metrics内
`advanceWidth`、型 `uint`、ブロック `cmap`、
キーワード `function`、メソッド `Align`、prep内
`mut` は既に具体策が出ることを実測し、テストでは
現行文面でピンした（候補には数えない）。
候補は13系統118件。

1. 高さ・ステム名の取りこぼし（TH010／TH004、
   162候補1と同系統）: 既存高さ線案内リストへの
   名前追加で直せる。対象 `overshootTop`・`stemSnap`・
   `snapH`・`snapV`・`dominantStem`・`verticalStem`・
   `cap`・`xTop`（TH010素）と `Cap`・`StdHW`・
   `StdVW`（TH004汎用案内）。文案は既存形に合わせ
   「`overshootTop` セレクタはありません。名前の
   ある水平線は Baseline と CapHeight だけです。
   その高さは Contour[i].Extremes.Top / .Bottom で
   拘束してください。」ステムスナップ系（stemSnap等）
   は「ブルー値／ステムスナップの宣言はありません。
   寸法は tokens { val 名前 = 80.funits; } で持ち、
   拘束は Baseline / CapHeight /
   Contour[i].Extremes.* で書いてください。」
   （162のblueValues系と同文）としてもよい。
2. glyph内項目名（TH010、162候補2と同系統）:
   - `leftBearing`・`rightBearing`・`topBearing`・
     `bottomBearing`・`tsb`・`bsb`: 「`leftBearing`
     は glyph ブロック内では宣言できません。送り幅・
     サイドベアリングは metrics("名前") { advance =
     600.funits; lsb = 40.funits; } のように別
     ブロックで宣言してください。」
     （162のsideBearing案内と同形。他も同文で名前を
     差し替え。）
   - `depth`・`lineGap`・`emSize`: 「`depth` という
     変数は宣言されていません。フォント全体の寸法の
     項目はなく、寸法は tokens { val 名前 =
     80.funits; } で持ち、拘束は Baseline /
     CapHeight / Contour[i].Extremes.* で書いて
     ください。」
   - `italicAngle`・`underline`: 「`italicAngle` と
     いう変数は宣言されていません。書体の傾き・
     下線の項目はなく、生成時に固定値で作られます。」
   - `hint`・`instructions`・`cvt`: 「`hint` という
     変数は宣言されていません。ヒンティングは glyph
     内の拘束と prep / fpgm で書き、CVTに登録される
     寸法は tokens { val 名前 = 80.funits; } です。」
   - `index`: 「`index` という変数は宣言されて
     いません。グリフID・番号の項目はなく、グリフは
     glyph("名前") の名前で識別します。」
3. metrics内項目名（TH001、162候補3と同系統）:
   - `originX`・`originY`: 「metricsに `originX` の
     項目はありません。項目は advance / lsb / rsb
     だけです（配置オフセットは compose の @(...)
     で書きます）。」
   - `top`・`bottom`・`xMin`・`yMin`: 「metricsに
     `top` の項目はありません。項目は advance / lsb /
     rsb だけです（輪郭の辺は glyph 内の
     Contour[i].Extremes.* で拘束します）。」
   - `spacing`・`tracking`: 「metricsに `spacing` の
     項目はありません。項目は advance / lsb / rsb
     だけです（字間は advance と kerning の pair で
     調整します）。」
   - `lsb2`: 「metricsに `lsb2` の項目はありません。
     左サイドベアリングは `lsb` です（例: lsb =
     40.funits;）。」
4. 型名（TH051、162候補4と同系統）:
   - `i8`・`i16`・`sbyte`・`usize`: 「`i8` 型は
     ありません。整数は符号付き32ビットの int だけ
     です。」（他も同文で名前を差し替え。）
   - `any`・`object`: 「`any` 型はありません。値は
     int / bool / px / funits のいずれかで宣言して
     ください。」
   - `PX`: 「`PX` 型はありません。変位の型は小文字の
     px です。」
   - `float64`・`f64`・`f16`・`half`: 「`float64`
     型はありません。計算は int（固定小数点として
     使う）、変位は px、フォント単位は funits で
     書いてください。」
5. トップレベルブロック誤記（TH001、162候補5と
   同系統）:
   - `CFF`・`COLR`・`SVG`・`sbix`: 「`CFF`
     ブロックはありません。カラー／CFF形式の宣言は
     なく、単色のTrueType輪郭で生成されます。」
   - `hmtx`・`vmtx`・`vhea`: 「`hmtx` ブロックは
     ありません。フォントのテーブルを直接宣言する形は
     なく、生成時に作られます。送り幅は metrics
     ("名前") で宣言してください。」
   - `STAT`・`fvar`・`gvar`・`avar`: 「`STAT`
     ブロックはありません。可変フォントの軸・
     マスター宣言はなく、単一スタイルで生成されます。」
     （162のaxes系と同形。）
   - `meta`・`nameTable`・`fontInfo`: 「`meta`
     ブロックはありません。フォント情報・設定の宣言は
     なく、生成条件は [Render(...)] 属性と CLI／
     設定ファイルで指定します。」
   - `unitsPerEm`: 「`unitsPerEm` ブロックはあり
     ません。unitsPerEm の項目はなく、Standalone の
     輪郭入力は 2048 固定です。」
   - `glyphOrder`: 「`glyphOrder` ブロックはあり
     ません。グリフの順序は glyph("名前") の宣言順で
     決まります。」
   - `classes`・`groups`・`lookups`・`rules`・
     `substitutions`・`positioning`: 「`classes`
     ブロックはありません。レイアウト宣言はなく、
     カーニングだけが kerning { pair("H", "A") =>
     -40.funits; } から GPOS として生成されます。」
   - `hints`: 「`hints` ブロックはありません。
     ヒンティングは glyph 内の拘束と prep / fpgm で
     書きます。」
   - `storage`: 「`storage` ブロックはありません。
     状態は tape の要素へ保存してください（prep で
     初期化し、compute から読めます）。」
6. fpgm内キーワード誤記（TH001、162候補6と同系統）:
   - `virtual`・`override`・`abstract`・`final`:
     「`virtual` はありません。修飾子を外して fn
     名前(...) -> 型 { ... } と定義してください。」
   - `extends`: 「`extends` はありません。継承の形は
     なく、関数は fpgm 内に fn 名前(...) -> 型
     { ... } と定義してください。」
   - `new`・`this`・`self`: 「`new` はありません。
     オブジェクトの生成・参照の形はなく、状態は
     個別の var か tape の要素で持ってください。」
   - `typeof`・`sizeof`: 「`typeof` はありません。
     型は宣言時に int / bool / px / funits で固定
     されます。」
7. prep内キーワード誤記（TH001）:
   - `auto`・`volatile`・`final`・`readonly`・
     `constant`・`variable`: 「`auto` はありません。
     可変なら `var x: int = ...;`、不変なら
     `val x: int = ...;` と書いてください。」
     （162のdeclare系と同形。他も同文で名前を
     差し替え。）
   - `register`（誤誘導）: `prep { register x: int =
     1; }` は型名として読まれCRC案内になる。文案は
     上と同形「`register` はありません。可変なら
     `var x: int = ...;`、不変なら `val x: int =
     ...;` と書いてください。」（宣言位置で発火
     させる想定。CRC案内が正しい文脈を壊さないよう
     統合時に発火条件を確認すること。）
8. メソッド誤記（TH014／TH016）:
   - `Shift`（TH016素）: 「`Shift()` メソッドは
     ありません。変位は軸ごとに ShiftX(...) /
     ShiftY(...) で、向きは量の符号で表してください
     （例: ShiftX(-0.5.px)）。」
   - `SnapTo`: 「`SnapTo()` メソッドはありません。
     グリッドへ合わせるのは `AlignToGrid()` です。」
   - `Floor`・`Ceil`: 「`Floor()` メソッドはあり
     ません。グリッドへ合わせるのは軸を問わず
     `AlignToGrid()` です。」
   - `Anchor`・`Attach`: 「`Anchor()` メソッドは
     ありません。位置は Baseline / CapHeight /
     Contour[i].Extremes.* の拘束で決まります。」
   - `Measure`: 「`Measure()` メソッドはありません。
     寸法の固定は .Width.ConstrainTo(Tokens.<名前>)
     です。」
9. kerning内名前の誤誘導（TH001、文案差し替え。
   162候補9の残り）: `kerning { pairs("H", "A") =>
   -40.funits; }` 等14件（pairs／kernPair／
   leftGlyph／rightGlyph／first／second／classPair／
   exception／subtable／lookup／kern2／Pair／PAIR／
   glyphPair）は「ラムダ式はありません。関数は fpgm
   内に…」と案内され、kerningの書き方に触れない
   （162で kern／pair2／left は修正済み）。文案:
   「kerning の項目は pair("H", "A") => -40.funits;
   の形だけです。`pairs` ではなく pair と書いて
   ください。」（162と同じく kerning ブロック内＋
   `=>` 付きで発火させる想定。）
10. px・boolの使用箇所（162候補10と同系統）:
    - `var x: int = true;`（TH104）: 「int 型に
      bool は代入できません。真偽値で持つなら bool、
      数値で持つなら 1 / 0 の int で宣言してください。」
    - `var x: int = 80.funits;`（TH104）: 「int 型に
      funits は代入できません。フォント単位で持つなら
      funits 型、数値で持つなら cast<int>(...) で
      明示変換してください。」
    - composeオフセットへの素の整数（TH104）:
      「compose のオフセットは funits 型です。
      @(10.funits, 0.funits) のように `.funits` を
      付けてください。」
11. `//` の名前文脈（TH001、162候補11の残り）:
    `metrics("H" // "A")` と `pair("H" // "A", "A")`・
    `pair("H", "A" // "H")` は素のTH001で、`//` が
    コメントであることが示されない。文案は162で
    glyph／compose名に入ったものと同文「`//` は行
    コメントで、床除算・複合代入ではありません（行の
    残りがコメント化しています）。名前は1つの文字列
    リテラルで書いてください。」
12. 重複ブロック（TH050）: metrics／kerning／
    tokens／prep／fpgmブロックの重複は素のTH050で、
    glyph重複（具体策付き）と対照的。文案:
    「`metrics` ブロックの宣言が重複しています。
    1つのブロックへ統合してください（同名ブロックを
    分けて書く形はありません）。」（他も同文で名前を
    差し替え。metricsはグリフ名を含めてもよい。）
13. 長いグリフ名（TH043）: 64バイト名は素のTH043で、
    空名（具体策付き）と対照的。文案: 「グリフ名が
    長すぎます。1〜63バイト（post正規化後）の名前で
    書いてください。」

## テスト

- 新規 `test_compiler163_handoff_b.py` **259/259 PASS**
  （exit 0、判断待ち再測定・表示候補の素ピン／誤誘導
  ピンと誤発火対照・helloバイト固定）。
- 関連既存テストの再実行は統合担当に委ねる
  （本系統では実行していない）。
- 旧テスト変更・期待緩和は行っていない。系統Bで
  触ったファイルは新規テストと本報告のみ。
- 統合回帰・受け入れ・ZIP・push・gitは統合担当に
  委ねる（本系統では実行していない）。

## 申し送り

判断待ち8件は仕様判断・受理範囲変更・中核診断詳細
拡張が要るため未変更。表示候補13系統118件は統合時に
具体策追加（誤誘導は文案差し替え）のみで取り込み、
素ピン・誤誘導ピンを新文面ピンへ更新すること。
残FAIL・既知制限はLIMITATIONS.mdのとおり残る。
GA・凍結・完了宣言ではない。
