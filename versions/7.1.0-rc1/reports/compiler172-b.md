# compiler172 系統B（前弾申し送り処理）

beta2保守モード。能動的FAIL掘りはせず、版番号・仕様・
診断コード・診断位置・受理範囲・生成意味論は変更して
いない。判断待ち8件はcompiler171とは別の判別変形で
再測定し、現行挙動を固定＋判断材料を整理した。
表示摩擦11系統176件（素156件＋誤誘導・不完全20件）は
`diag_catalog.py` へ具体策追加のみで修正した。正常入力
helloの生成バイトは既知SHA-256
（`9d2643200f39f2b7356ff70b84173395e4befa2e69bff87dfb8edf9a2f4a2004`）
と一致。176件は取り込み前後で診断コード・位置・
終了コードを照合し差分0（全件、素／誤誘導→具体策付き）。
なお `stemLine` は当初高さ線案内へ追加したが
compiler166の「もしかして `Baseline`」旧ピンを壊すため、
期待緩和ではなく条件側を直して対象から外し、旧文面の
ままにした。

## 判断待ち8件の再測定（未変更、判断材料）

1. 床除算 `//` 尾: `** y;`・`<< y;`・`>> y;`・
   `=== y;`・`!== y;`・`=> y;`・`-> y;`・`.. y;`・
   `... y;`・`:: y;`・`?. y;`・`?? y;`・`++y;`・
   `+y;`・`{ y; }`・`y?y:y;`・`'a';` は次行（2:1）の
   ままでヒントなし。一方 `!y;`・`~y;`・`-y;`・
   `(y);`・`y[0];`・`f(y);`・`true;`・`false;`・
   `0x10;`・`0o10;`・`1_000;` は `//`（1:39）へ
   寄ってヒント付き（他言語の二項・複合演算子で
   始まる尾は寄らず、単項・括弧・呼び出し・リテラル
   形は寄る。`++y` は寄らず `!y`・`-y` は寄る）。
   文脈ではreturn（1:33）・関数第2引数（2:28）・
   tokens val（1:28）・compose第2オフセット（1:48）・
   metrics lsb（2:32）・tape長（1:20）・for条件
   （1:31）・for更新（1:43）・if本体（1:43）・
   when条件（1:81）がヒント付きだった。寄せ・
   ヒント拡大の是非は表示側の判断で未変更。
2. 空値CLI: `--format=`・`--profile=`・`--mode=`・
   `--selector-band=`・`--stab-host-time=` はrc 2、
   `--output=`・`--input=`・`--config=`・
   `--outline-json=` はrc 0（空値取り消しはパス系
   だけ）。空白付き `--format ' json'`・`'json '` は
   rc 2だが、`--selector-band` の `' 1'`・`'1 '`・
   `+1`・`01`・`0`・巨大整数はrc 0（数値解釈は
   空白・符号・先行ゼロを許す）。接頭辞省略は
   `--outp ''`・`--inpu ''` がrc 0（取り消し）で
   `--forma ''` はrc 2。真偽フラグへの `=`
   （`--check=`・`--quiet=`・`--no-config=`）はrc 2。
   重複指定はいずれもrc 0で後勝ち。空・空白・
   ブロックコメントのみ・行コメントのみのstdinは
   警告付きrc 0、未終了ブロックコメントはTH034で
   rc 1。パス空値のエラー化は現行の取り消し利用を
   壊すため判断待ち。
3. 複数compose TH050: 5成分の1+1+1+1+1・2+3・3+2・
   1+4分割はいずれも単一形とバイト同一（SHA-256
   先頭 `d0430db2d6c93481`）。オフセット付き2成分の
   1+1分割も順序を保てばバイト同一
   （`63c253de9ac4ae10`）、逆順分割は逆順単一形と
   バイト同一で順序自体は意味を持つ。重複宣言の
   対照はtokens・prep・fpgm・glyph・metricsブロック
   重複とkerning pair重複がTH050、ShiftY重複は
   同値・異値とも受理され、異値ConstrainTo重複は
   TH068。ほぼ全ての重複宣言が診断される中で複数
   composeだけが例外であり、TH050化は仕様判断待ち。
4. TH068候補混入: Width→CapHeight→Width異なる値、
   Width→Baseline→Width異なる値は正確（候補は真の
   競合1本）。一方Width→Right→Width異なる値、
   RightmostWidth→CapHeight／Bottom→RightmostWidth
   異なる値、Height→Baseline／Top→Height異なる値、
   3値のWidth競合（順序2通り）、同値2回→異なる値、
   異なる値→同値2回、Height交互4回、RightmostWidth
   異なる値→同値へ戻る形は候補が混入する（候補
   2〜3本、診断行より後の行が候補に出る形もある）。
   正確な競合相手の名指しは中核の診断詳細拡張待ち。
5. TH002再分類: Leftmost.Inner・Rightmost.Inner・
   Leftmost.Outer・Rightmost.Outer・
   Contour[0].Extremes.Left をアンカーとし
   Extremes.Left／Right へShiftする形はShiftY可・
   ShiftXがTH002、HorizontalBar.Middleアンカーでは
   ShiftX可・ShiftYがTH002で171と一貫（軸違いの
   ShiftはTH014ではなく未拘束TH002）。仕様判断待ち。
6. 高さセレクタ名: `xHeight2`・`baseline2`・
   `capheight2`・`sCapHeight2`・`capHeightLine2`・
   `baseLine2`・`ascLine2` は「もしかして」候補のみ、
   `capHt2`・`ascender2`・`descender2`・
   `typoAscender2`・`winAscent2`・`hheaAscent2`・
   `os2Ascent`・`meanLine2`・`descLine2` は素TH010、
   `CAPHT2`・`XHT2`・`BASEHT2`・`CapHt2`・`XHt2`・
   `AscHt2`・`DescHt2`・`BaseHt2`・`MeanHt2` は
   高さ案内なしTH004だった。末尾数字なしのHt形
   （`BASEHT` 等9件）は下の表示摩擦で具体策追加
   した（受理範囲は不変）。高さセレクタ追加・別名
   受理は仕様判断待ち。
7. 空白入りグリフ名・文字列リテラル: 空白・
   スラッシュ・コロン・`@`・`#`・`+`・`=` を含む
   名前、下線・数字・ドット始まり、1文字、ZWJ・
   ZWNJ・NBSP・全角空白を含む名前、`\n`・`\t`・
   `\"`・`\\` エスケープは受理される。空名、
   é31個、CJK21個は具体策付きTH043（post正規化後
   の63バイト境界で、é31個はUTF-8 62バイトでも
   超える）。`\r`・`\'`・`\a`・`\e`・`\s`
   エスケープは具体策付きTH001。文字列リテラル
   仕様の判断待ち。
8. tokens px演算: constの `8.px - 2.px`・
   `8.px * 2`・`2 * 8.px`・`8.px % 2.px`・
   `8.px == 2.px`、tape<px>要素へのpx、ShiftYへの
   px const、px戻り値へのpxリテラル、prepの
   `cast<funits>(Tokens.<px const>)` は受理され、
   `8.px < 2.funits` はTH023、valの `8.px + 2.px`・
   `8.px - 2.px`、metrics advance／lsbへのpx const、
   kerning値・composeオフセットへのpx const、
   metrics rsbへのpxリテラルは具体策付きTH104、
   ConstrainToへのpx constはTH036だった。metrics
   rsbへのpx constは素TH104だったため下の表示摩擦
   で具体策追加した（受理範囲は不変）。pxが
   禁じられるのはtokens `val`（CVT登録値）と
   funits要求箇所で、px型の格納・演算・比較自体
   ではない。tokens px値の受理は仕様判断待ち。

## 表示摩擦の修正（具体策追加のみ）

いずれも実測で具体策なし（156件）または誤誘導・不完全な
具体策（20件）を確認したもので、診断コード・位置・
受理範囲・生成バイトを変えず具体策追加だけで直した。
取り込み前後の176件で診断コード・位置・終了コード
差分0を実測した（hello生成バイトはSHA-256一致）。
対照として同名の通常変数（`lazy`・`owned`・
`borrowed`・`unowned`・`open`・`closed`・
`singleton`・`service`・`repository`・`adapter`・
`wrapper`・`proxy`・`router`・`objects`・`tasks`・
`jobs`・`queues`・`trees`・`graphs`・`ascTop`・
`stemLine`・`capht`・`delta`・`vertical`・
`horizontal`・`upem`・`orientation`・`shaping`・
`hinting`）と、funits valをmetrics rsb・kerning・
composeへ渡す形、px constのShiftY、frames constの
prep参照が受理されることを実測し、テストでは現行
文面でピンした（件数には含めない）。修正は11系統
176件。うちmetrics rsbへのpx constはadvance／lsb
だけ案内があった非対称、frames constのmetrics／
kerning／composeはpx const形だけ案内があった残件
である。

1. 高さ線ascTop／ascLine名（TH010）: `ascTop`・
   `descBottom`・`typoLine`・`winLine`・`hheaLine`・
   `os2Line`・`sCapLine`・`desc_height`・`capht`・
   `xht`・`meanht`・`ascht`・`descht`・`digitLine`・
   `smallLine`・`textLine` を既存高さ線案内リストへ
   追加し、`ascLine`・`capheight_line`・
   `baseline_line`・`asc_height` は「もしかして」
   のみの誤誘導から同案内へ差し替え（計20件。
   `stemLine` は旧ピンのため対象外）。
2. 高さ線Ht名（TH004）: `BASEHT`・`CAPHT`・`XHT`・
   `CapHt`・`XHt`・`AscHt`・`DescHt`・`BaseHt`・
   `MeanHt` を既存高さ線セレクタ案内へ追加
   （汎用raw_pt／もしかして案内だった）。
3. 型名duration／index／大文字始まり（TH051）:
   `duration`・`index`・`Int32`・`Float64`・
   `String`・`Boolean`・`Integer`・`Number`・
   `Real`・`Decimal`・`Char`・`Byte`・`Short`・
   `Long`・`UInt`・`Float`・`Double`・`Int64`・
   `Int16`・`Float32`。
4. 固定・接続メソッド（TH014）: `StayOn`・
   `PerchAt`・`NestOn`・`RoostOn`・`SquatOn`・
   `KneelOn`・`LingerOn`・`DwellOn`・`AbideOn`・
   `ResideOn`・`SettleOn`・`AnchorOn`・`MoorAt`・
   `BerthAt`・`LodgeAt`・`CampAt`（素）と `SitOn`・
   `CrouchOn`（もしかして誤誘導）。
5. 変形・描画メソッド（TH014）: `Bevel`・
   `Chamfer`・`Fillet`・`Emboss`・`Deboss`・
   `Engrave`・`Etch`・`Carve`・`Sculpt`・`Mold`・
   `Cast`・`Stamp`・`Press`・`Drill`・`Bore`・
   `Lathe`（素）と `Punch`・`Mill`（もしかして
   誤誘導）。
6. 集合・処理単位トップレベルブロック（TH001）:
   `objects`・`singletons`・`repositories`・
   `providers`・`factories`・`builders`・
   `observers`・`visitors`・`adapters`・`wrappers`・
   `proxies`・`middlewares`・`routers`・
   `dispatchers`・`schedulers`・`executors`・
   `runners`・`workers`・`tasks`・`jobs`・`queues`・
   `heaps`・`trees`・`graphs`。
7. fpgm処理単位キーワード（TH001）: `singleton`・
   `service`・`repository`・`adapter`・`wrapper`・
   `proxy`・`router`。
8. prep所有権・修飾子キーワード（TH001）: `lazy`・
   `owned`・`borrowed`・`unowned`・`open`・`closed`
   （名前:型の形＋prep内限定で、同名の通常変数は
   従来どおり受理）。
9. glyph内レイアウト・複数形項目（TH010）:
   `orientation`・`flipped`・`justification`・
   `hyphenation`・`grapheme`・`cluster`・`shaping`・
   `harfbuzz`・`opentype`・`truetype`・`hinting`・
   `bytecode`・`instruction`・`delta`・`ligatures`・
   `marks`・`carets`・`scripts`・`languages`・
   `directions`・`orientations`・`rotations`・
   `scales`・`translations`・`transforms`・
   `colors`・`stems`・`bars`・`serifs`・
   `terminals`・`apertures`・`counters`・`bowls`・
   `arches`・`shoulders`（素）と `vertical`・
   `horizontal`・`upem`（もしかして誤誘導）。
10. metrics内原点・縦書き・Z軸項目（TH001）:
    `xOrigin`・`yOrigin`・`verticalOrigin`・
    `vadvance`・`vorg`・`advanceZ`・`centreZ`・
    `centerZ`・`deltaZ`・`offsetZ`。
11. px／frames constのfunits要求箇所（TH104）:
    metrics rsbへのpx const、metrics advance／lsb／
    rsbへのframes const、kerning値・compose
    オフセットへのframes constの6件（リテラル形と
    px const形は従来どおり案内あり）。

## テスト

- 新規 `test_compiler172_handoff_b.py` **417/417 PASS**
  （exit 0、判断待ち再測定・表示摩擦11系統176件の
  新文面ピンと誤発火対照・helloバイト固定）。
- 前弾 `test_compiler171_handoff_b.py` 再実行は
  **454/454 PASS**（本系統の具体策追加による旧ピン
  破壊なし。`stemLine` の上書きは検出して対象から
  外した）。
- 旧テスト変更・期待緩和は行っていない。系統Bで
  触ったファイルは `diag_catalog.py`（具体策追加
  のみ）、新規テスト、本報告のみ。
- 統合回帰・受け入れ・ZIP・push・統合報告更新は
  統合担当に委ねる（本系統では実行していない）。

## 申し送り

判断待ち8件は仕様判断・受理範囲変更・中核診断詳細
拡張が要るため未変更。床除算の二項専用尾は未寄せの
まま（`++y` は寄らず `!y`・`-y` は寄る非対称含む）、
空値CLIオプションはパス取り消しとして現行利用があり
判断待ち（列挙・数値系空値はrc 2、真偽フラグへの
`=` もrc 2の点も含む）、複数compose文のTH050
未診断、TH068正確な競合名指しは中核の診断詳細
拡張待ち、TH002再分類・高さセレクタ追加・文字列
リテラル・tokens px値は仕様判断待ち。表示摩擦の素
ケースはまだ残る（例: 高さ線の末尾数字付き名、
`stemLine` のもしかしてのみ）。残FAIL・既知制限は
LIMITATIONS.mdのとおり残る。GA・凍結・完了宣言では
ない。
