# compiler161 系統B（前弾申し送り処理）

beta2保守モード。能動的FAIL掘りはせず、版番号・仕様・
診断コード・診断位置・受理範囲・生成意味論は変更して
いない。判断待ち8件はcompiler160とは別の判別変形で
再測定し、現行挙動を固定＋判断材料を整理した（本体
コード未変更）。`diag_catalog.py` は系統Aが編集中
（測定中に415,477→432,641バイトへ増加、初回実行は
208/209で1件失敗したが再実行で全件PASS）のため直接
編集せず、表示摩擦は候補として具体文案まで下に書いた
（統合時に具体策追加のみで取り込む想定。診断コード・
位置・受理範囲・生成バイトは不変）。新規
`test_compiler161_handoff_b.py` は単独実行
**209/209 PASS**（exit 0）。正常入力helloの生成バイトは
既知SHA-256（`9d2643200f39f2b7…`）と一致。

## 判断待ち8件の再測定（未変更、判断材料）

1. 床除算 `//` 尾: 複合代入・ビット演算子尾
   `+= y;`・`-= y;`・`*= y;`・`<< y;`・`& y;`・
   `| y;`・`^ y;`・`% y;`・`!= y;`・`<= y;` と
   キーワード尾 `if y;`・`for y;`・`return y;` は次行
   （2:1）のままでヒントなし。一方単項演算子尾
   `~y;`・`!y;` は `//` 位置（1:39）へ寄ってヒント
   付きで、尾の字句クラスで寄せが分かれる。文脈では
   tokens const（1:23）・metrics lsb（1:25）・kerning
   値（3:32）・composeオフセット（1:31）・tape
   サイズ（1:13）・if条件（1:30）・代入（1:30）・
   二項右辺（1:27）が寄ってヒント付きだが、ShiftX
   引数（1:55）とkerning pair名（3:16）は位置だけ
   寄ってヒントなし、metrics名（2:1）は寄せ自体が
   ない。引数・名前文脈のヒント欠けは160の
   ConstrainTo／Contour添字と同系統。寄せ・ヒント
   拡大は表示側の判断で未変更。
2. 空値CLI: 列挙・数値系は空値が一律rc 2
   （`--profile=`・`--profile ""`・`--mode ""`・
   `--format ""`・`--selector-band ""`・
   `--selector-band=`）。パス系は `=` 形でも取り消しで
   rc 0（`--output=`・`--outline-json=`・
   `--input-font=`）。`--selector-band` は `+100`・
   `" 100 "`・`NONE`・`010` がrc 0（符号・両端空白・
   none大文字・先行ゼロ可）で、`100_`・`_100`・
   `100.0`・`"none "`・`null` はrc 2（下線は数字の
   間だけ、noneは空白なし）。略記 `--prof`・`--sel`・
   `--mod`・`--conf=` は受理。`--format Json`・
   `" json"` はrc 2。空・BOMのみのstdinソースは
   rc 0で警告付き生成、空の位置引数はrc 2（
   ディレクトリ扱い）。パス空値のエラー化は現行の
   取り消し利用を壊すため判断待ち。
3. 複数compose TH050: 4成分分割（2+2・1+1+1+1とも）
   と、異なるオフセットの重複成分分割はいずれも単一形
   とバイト同一。成分順を入れ替えるとバイトが変わる
   （順序は意味を持つが分割自体は無害）。拘束を
   composeの間に挟む形は単一形・分割形ともTH032、
   自己composeはTH026で、分割で診断が弱まることは
   ない。重複宣言の対照はglyph・metrics・prep・
   tokens・fpgm・kerningブロックの重複と、ブロックを
   またぐval重複がいずれもTH050、同一ブロック内の
   val重複はTH011。ほぼ全ての重複宣言が診断される
   中で複数composeだけが例外であり、TH050化は
   仕様判断待ち。
4. TH068候補混入: Width同値→Align→Width同値→Width
   異なる値とHeight版の同形は、Align行（4行目）が
   報告され候補は3・5・6行目の3本。Align→Width→
   Align→Width異なる値も同形。Width4本（異なる値が
   後続3本）は2本目が報告され候補は1・3・4本目。
   Height→Align→Width→Width異なる値は候補にAlign行
   と1本目のWidthが入る。一方Width異なる値の前に
   CapHeightを挟む形、Leftmost幅とRightmost幅の
   異なる値は正確で、Leftmost／Rightmost同値幅と
   Baseline→CapHeight→Baselineは受理。正確な競合
   相手の名指しは中核の診断詳細拡張待ち。
5. TH002再分類: Extremes.Topアンカー＋RightはShiftX
   可・ShiftYがTH002、Extremes.Leftアンカー＋Bottomは
   ShiftXがTH002・ShiftY可で「平行可・垂直TH002」が
   160と一貫。CapHeightアンカーへのBaseline
   ShiftX／ShiftY、BaselineアンカーへのCapHeight
   ShiftY、HorizontalBarアンカーへのCapHeight
   ShiftX／ShiftY、負の垂直Shift量は受理。Rightmost
   アンカーへのRightmost／Leftmost ShiftはTH002では
   なくTH014（点ではないセレクタへのShift）。
   仕様判断待ち。
6. 高さセレクタ名: `capHeight`・`cap_height`・
   `sCapHeight`（TH010）は「もしかして」候補のみ。
   `BASELINE`・`Capheight`（TH004）と `x_height`・
   `ascender`・`descender`（TH010）は既にBaseline／
   CapHeight案内が出る。`descenderHeight`・
   `meanLine`・`medianLine`・`descenderLine`・
   `capLine`・`figureHeight`・`liningHeight`・
   `oldstyleHeight`・`blueZone`・`alignmentZone`
   （TH010）は測定時点で高さ線案内も候補もなかった
   （下の表示候補1）。160で入った降下側・行間系との
   取りこぼし。高さセレクタ追加・別名受理は仕様
   判断待ち。
7. 空白入りグリフ名・文字列リテラル: `\t`・`\\`・
   `\"` エスケープは受理される（160の `\r`・`\u` は
   具体策付きTH001だったのと対照的）。空白のみ・
   `.notdef`・数字・`@`・`#`・ハイフン・ドット・
   リテラルタブ・全角・合字・ソフトハイフン・RLM・
   異体字セレクタ・キーキャップ名も受理。raw文字列・
   変数によるglyph名・空compose・末尾カンマは具体策
   付きTH001。一方空名（TH043）、三重引用符、リテラル
   改行、制御文字・DEL、f文字列、metrics／kerning名の
   文字列連結は素の診断（下の表示候補7）。文字列
   リテラル仕様の判断待ち。
8. tokens px演算: `val` の `1.px + 2.px`・
   `2.px - 1.px`・`-1.px`・`1.px * 2.px`・const pxの
   代入、metrics advanceのpx、`80.funits + 1.px` は
   いずれも具体策付きTH104、裸のconst参照は具体策
   付きTH010。`const` の `1.px + 2.px`、fnのpx引数、
   prepのpx変数、`cast<int>(1.px)`・
   `cast<px>(80.funits)`、`tape<px, 4>`、ShiftXへの
   pxリテラルは受理される。一方kerningへのconst pxと
   composeオフセットへのconst pxは素のTH104（下の
   表示候補8。160の直接px形は具体策付きだった）。
   pxが禁じられるのはtokens `val`（CVT登録値）と
   CVT／funits要求箇所で、px型の格納・演算・変位
   使用自体ではない。tokens px値の受理は仕様判断待ち。

## 表示摩擦候補（具体文案付き、統合時に取り込み想定）

いずれも実測で具体策なしを確認したもので、診断
コード・位置・受理範囲・生成バイトを変えず具体策
追加だけで直せる。文案はそのまま具体策として入れ
られる形で書いた。系統Aの追記と重複・競合する場合は
統合時に調整し、`test_compiler161_handoff_b.py` の
素ピンを新文面ピンへ更新すること（期待緩和ではなく
文面追随で、診断コードと件数は同じ）。対照として
glyph／metrics内 `advanceWidth`、型 `uint`、ブロック
`kern`、キーワード `function` は既に具体策が出る
ことを実測し、テストでは現行文面でピンした（候補には
数えない）。

1. 高さ名の取りこぼし（TH010、160候補1と同系統）:
   既存高さ線案内リストへの名前追加で直せる。対象
   `descenderHeight`・`meanLine`・`medianLine`・
   `descenderLine`・`capLine`・`figureHeight`・
   `liningHeight`・`oldstyleHeight`・`blueZone`・
   `alignmentZone`。文案は既存形に合わせ
   「`descenderHeight` セレクタはありません。名前の
   ある水平線は Baseline と CapHeight だけです。
   その高さは Contour[i].Extremes.Top / .Bottom で
   拘束してください。」
2. glyph内項目名（TH010、160候補2と同系統）:
   - `name`: 「`name` という変数は宣言されていません。
     グリフ名の項目はなく、名前は glyph("名前") で
     決まります。」
   - `codePoint`: 「`codePoint` への代入でコード
     ポイントは指定できません。割当は glyph の名前
     （文字そのものか post 名）で決まります。」
     （既存の `unicode`／`codepoint` 案内と同形。）
   - `components`: 「`components` という変数は宣言
     されていません。複合グリフの成分は
     compose("A", "acute"); と書いてください。」
   - `anchors`・`anchor`: 「`anchors` という変数は
     宣言されていません。アンカーの項目はなく、
     位置は Baseline / CapHeight /
     Contour[i].Extremes.* の拘束で決まります。」
     （`anchor` も同文で名前を差し替え。）
   - `composite`・`simple`: 「`composite` という変数は
     宣言されていません。複合かどうかを指定する項目は
     なく、compose(...) を書いたグリフが複合グリフに
     なります。」（`simple` も同文で名前を差し替え。）
   - `hinted`: 「`hinted` という変数は宣言されて
     いません。ヒンティングの有無を指定する項目は
     なく、拘束を書いたグリフに命令が付きます。」
   - `unitsPerEm`: 「`unitsPerEm` という変数は宣言
     されていません。unitsPerEm の項目はなく、
     Standalone の輪郭入力は 2048 固定です。」
3. metrics内項目名（TH001、160候補3と同系統）:
   - `xAdvance`・`horizontalAdvance`: 「横の送り幅は
     `advance` です（例: advance = 600.funits;）。」
     （160の `advanceX` 案内と同形。）
   - `yAdvance`: 「metricsに `yAdvance` の項目は
     ありません。項目は advance / lsb / rsb だけです
     （縦書きの送りは宣言できません）。」
   - `horizontalBearing`: 「サイドベアリングは左が
     `lsb`、右が `rsb` です。」
   - `verticalBearing`: 「metricsに `verticalBearing`
     の項目はありません。項目は advance / lsb / rsb
     だけです（縦書きのベアリングは宣言できません）。」
   - `minX`・`maxX`・`minY`・`maxY`: 「metricsに
     `minX` の項目はありません。輪郭の辺は glyph 内で
     Contour[i].Extremes.Left / .Right / .Top /
     .Bottom で拘束してください。」
     （他も同文で名前を差し替え。）
4. 型名（TH051、160候補4と同系統）:
   - `size`・`dimension`: 「`size` 型はありません。
     寸法はフォント単位なら funits、変位は px、計算は
     int で書いてください。」
     （`dimension` も同文で名前を差し替え。）
   - `coordinate`: 「`coordinate` 型はありません。
     座標型はなく、軸ごとに int / funits / px で
     書いてください。」
   - `FWord`・`UFWord`: 「`FWord` 型はありません。
     フォント単位は funits で書いてください。」
     （`UFWord` も同文で名前を差し替え。）
   - `scalar`: 「`scalar` 型はありません。計算は int、
     フォント単位は funits、変位は px で書いて
     ください。」
5. トップレベルブロック誤記（TH001、160候補5と
   同系統）:
   - `glyphs`: 「`glyphs` ブロックはありません。
     グリフは glyph("名前") { ... } と1つずつ書いて
     ください。」
   - `functions`: 「`functions` ブロックはありません。
     関数は fpgm { fn 名前(...) -> 型 { ... } } です。」
   - `constants`: 「`constants` ブロックはありません。
     定数・寸法は tokens { val 名前 = 80.funits; }
     です。」
   - `variables`: 「`variables` ブロックはありません。
     変数は prep { var 名前: int = ...; } です。」
   - `pairs`: 「`pairs` ブロックはありません。
     カーニングは kerning { pair("H", "A") =>
     -40.funits; } です。」
   - `hinting`・`instructions`: 「`hinting` ブロックは
     ありません。ヒンティングは glyph 内の拘束と
     prep / fpgm で書きます。」
     （`instructions` も同文で名前を差し替え。）
   - `cvt`: 「`cvt` ブロックはありません。CVTに登録
     される寸法は tokens { val 名前 = 80.funits; }
     です。」
   - `cmap`: 「`cmap` ブロックはありません。文字の
     割当はグリフ名（文字そのものか post 名）で
     決まります。」
   - `head`・`hhea`・`maxp`・`post`・`gasp`:
     「`head` ブロックはありません。フォントの
     テーブルを直接宣言する形はなく、生成時に
     作られます。」（他も同文で名前を差し替え。
     `post` はpost名がグリフ名で決まる旨を添えても
     よい。）
6. fpgm内キーワード誤記（TH001、160候補5の
   proc／subと同系統）:
   - `procedure`・`method`: 「`procedure` はあり
     ません。関数は fpgm 内に fn 名前(...) -> 型
     { ... } と定義してください。」
     （`method` も同文で名前を差し替え。）
   - `import`・`include`・`export`: 「`import` は
     ありません。外部ファイルの取り込み・公開の形は
     なく、定義は同じファイルに書いてください。」
     （他も同文で名前を差し替え。取り込み仕様の有無は
     統合時に事実確認すること。）
7. 文字列名・文字列リテラル（160候補7と同系統）:
   - 空名（TH043）: 「グリフ名が空です。文字そのもの
     か post 名で書いてください（例: glyph("H")）。」
   - 三重引用符（TH001）: 「三重引用符の文字列は
     ありません。グリフ名は二重引用符1組で書いて
     ください（例: glyph("H")）。」
   - リテラル改行・制御文字・DEL（TH001）:
     「グリフ名に改行・制御文字は使えません。文字
     そのものか post 名で書いてください。」
   - f文字列（TH001）: 「f文字列はありません。文字列
     リテラルは glyph("...") 等の名前指定だけに
     使えます。」
   - metrics／kerning名の連結（TH001）: 160で入った
     glyph／compose名の連結案内を metrics／pair 名へ
     拡張する。「グリフ名の文字列連結はありません。
     名前は1つの文字列リテラルで書いてください
     （例: metrics("Hx")）。」
8. const pxの使用箇所（TH104、160の直接px案内と
   同系統）:
   - kerningへのconst px: 「カーニング量は funits
     型です。px の const は渡せないため、直接
     -40.funits と書くか tokens の val（funits）を
     参照してください。」
   - composeオフセットへのconst px: 「compose の
     オフセットは funits 型です。px の const は
     渡せないため、@(10.funits, 0.funits) のように
     書いてください。」

## テスト

- 新規 `test_compiler161_handoff_b.py` 209/209 PASS
  （判断待ち再測定・表示候補の素ピンと誤発火対照・
  helloバイト固定）。初回実行は系統Aの編集中に
  208/209で1件失敗したが、再実行で209/209 PASSを
  確認した。
- 関連既存 `test_compiler160_handoff_b.py` も
  176/176 PASS（exit 0）。
- 旧テスト変更・期待緩和は行っていない。系統Bで
  触ったファイルは新規テストと本報告のみ。
- 統合回帰・受け入れ・ZIP・push・gitは統合担当に
  委ねる（本系統では実行していない）。

## 申し送り

判断待ち8件は仕様判断・受理範囲変更・中核診断詳細
拡張が要るため未変更。表示候補8系統63件は統合時に
具体策追加のみで取り込み、素ピンを新文面ピンへ
更新すること。残FAIL・既知制限は
LIMITATIONS.mdのとおり残る。GA・凍結・完了宣言では
ない。
