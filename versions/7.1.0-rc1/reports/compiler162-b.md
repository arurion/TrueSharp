# compiler162 系統B（前弾申し送り処理）

beta2保守モード。能動的FAIL掘りはせず、版番号・仕様・
診断コード・診断位置・受理範囲・生成意味論は変更して
いない。判断待ち8件はcompiler161とは別の判別変形で
再測定し、現行挙動を固定＋判断材料を整理した（本体
コード未変更）。`diag_catalog.py` は直接編集せず、
表示摩擦は候補として具体文案まで下に書いた（統合時に
具体策追加のみで取り込む想定。診断コード・位置・
受理範囲・生成バイトは不変）。測定中に
`diag_catalog.py` は447,390→463,884バイトへ増加して
いた（他系統の並行編集）が、新規
`test_compiler162_handoff_b.py` は単独実行で2回とも
**219/219 PASS**（exit 0）だった。正常入力helloの
生成バイトは既知SHA-256（`9d2643200f39f2b7…`）と一致。

## 判断待ち8件の再測定（未変更、判断材料）

1. 床除算 `//` 尾: 複合代入・論理・比較尾
   `/= y;`・`&= y;`・`|= y;`・`^= y;`・`%= y;`・
   `&& y;`・`|| y;`・`== y;`・`< y;`・`> y;`・
   `>= y;` とキーワード尾 `else y;`・`while y;`・
   `var z: int = 1;`、前置・後置尾 `++y;`・`+y;`・
   `[y];`・`y++;`・`? y;`・`=> y;`・`-> y;` は次行
   （2:1）のままでヒントなし。一方 `--y;`・`-y;`・
   `(y);` は `//` 位置（1:39）へ寄ってヒント付きで、
   161の `~y;`・`!y;` と合わせ、単項・括弧で始まる
   尾だけが寄る形が一貫する。文脈ではreturn（1:33）・
   for条件（1:35）・関数引数（2:25）・cast（1:33）・
   括弧内（1:24）・tokens val（1:28）・metrics rsb
   （1:54）・ShiftY引数（1:65）・Width引数（1:52）が
   寄ってヒント付きだが、glyph名（1:7）とcompose名
   （2:1）は素のTH001（下の表示候補11）。名前文脈の
   ヒント欠けは161のShiftX引数・kerning pair名と
   同系統。寄せ・ヒント拡大は表示側の判断で未変更。
2. 空値CLI: パス系は空白区切り形でも空値が取り消しで
   rc 0（`--output ""`・`--outline-json ""`・
   `--input-font ""`・`--outline-font ""`・
   `--outline-font=`・`--config ""`・`--config=`）。
   列挙系 `--stab-host-time ""` はrc 2。
   `--selector-band` は `0` がrc 0、`-1`・`1e3`・
   `0x10`・`" "` がrc 2（負値・指数・16進・空白のみ
   不可）。`--profile AUTO`・`--mode keep`・
   `--format JSON` はrc 2（大文字・略称不可、161の
   略記フラグ受理とは対照的）。パス空値のエラー化は
   現行の取り消し利用を壊すため判断待ち。
3. 複数compose TH050: 3成分の2+1分割、同成分重複の
   分割、ゼロオフセット（オフセットなしとバイト
   同一）、yオフセット2成分分割はいずれも単一形と
   バイト同一。2つ目のcompose文の未知成分はTH028、
   自己composeはTH026で、分割で診断が弱まることは
   ない。重複宣言の対照はkerning pair重複・metrics
   項目重複がTH050、fn重複がTH018、prep var重複・
   tokens const重複・tape重複がTH011。ほぼ全ての
   重複宣言が診断される中で複数composeだけが例外
   であり、TH050化は仕様判断待ち。
4. TH068候補混入: Width→Height→Width異なる値と
   Height→Width→Height異なる値、Baseline→CapHeight→
   Width→Width異なる値、Width→Baseline→Width異なる
   値、Rightmost異なる値が先行する形、CapHeight→
   Width→CapHeight→Width異なる値、Baseline→Width→
   Baseline→Width異なる値は正確（候補は真の競合
   1本）。一方Align→Width→Align→Width異なる値と
   Width→Align→Align→Width異なる値はAlign行
   （4行目）が報告され候補は3・5・6行目の3本で、
   Height版のAlign挟み2形もAlign行報告（候補3・
   5行目）。Width→Width異なる値→Width異なる値と
   Height→Height異なる値→Heightは2本目報告・候補
   1・3本目。Width→Rightmost同値→Width異なる値は
   候補にRightmost行も入る。正確な競合相手の名指しは
   中核の診断詳細拡張待ち。
5. TH002再分類: Bottomアンカー＋Right、Right
   アンカー＋Top、Baselineアンカー＋Left、Leftmost
   アンカー＋Baseline、CapHeightアンカー＋Left、
   HorizontalBarアンカー＋Leftはいずれも「平行可・
   垂直TH002」で161と一貫。TopアンカーへのBaseline
   ShiftYは受理。LeftアンカーへのLeftmost ShiftXは
   TH002ではなくTH014（点ではないセレクタへの
   Shift）。仕様判断待ち。
6. 高さセレクタ名: `ascenderHeight`・`xHeightLine`・
   `baselineHeight`・`ascenderLine`・`capHeightLine`・
   `meanHeight`・`medianHeight`（TH010）は
   「もしかして」候補のみ。`overshoot`・`xLine`
   （TH010）は既にBaseline／CapHeight案内が出る。
   `capTop`・`blueValues`・`familyBlues`・
   `otherBlues`・`stemSnapH`・`stemSnapV`・`hStem`・
   `vStem`（TH010）は高さ線案内も候補もなかった
   （下の表示候補1）。161で入った高さ名案内との
   取りこぼし。高さセレクタ追加・別名受理は仕様
   判断待ち。
7. 空白入りグリフ名・文字列リテラル: `\n` エスケープ
   と末尾バックスラッシュ名・絵文字・ZWJ・NBSP・
   `${x}` を含む名前は受理される（補間は行われず
   名前の一部）。`\0`・`\a`・`\b`・`\f`・`\v`・
   `\x`・`\U`・`\'` エスケープは使えるエスケープ
   一覧付きTH001、単一引用符のglyph名・compose名も
   具体策付きTH001。一方空のcompose／metrics／
   kerning名は具体策は出るが「フォント内に
   ありません／宣言済みグリフにありません」と
   不在として案内され、空であることが示されない
   （下の表示候補12）。文字列リテラル仕様の判断待ち。
8. tokens px演算: `val` の `8.px / 2.px`・
   `8.px % 3.px`・`(8.px)`、kerningへの直接px、
   composeオフセットへの直接pxはいずれも具体策付き
   TH104、const pxのShiftYは受理。一方metrics
   advance／lsbへのconst pxと `var x: px =
   80.funits;` は素のTH104、`val` の
   `cast<funits>(8.px)` は素のTH044、const pxの
   Width.ConstrainToは素のTH036（下の表示候補10。
   161のkerning／compose const px案内との取り
   こぼし）。pxが禁じられるのはtokens `val`（CVT
   登録値）とCVT／funits要求箇所で、px型の格納・
   演算・変位使用自体ではない。tokens px値の受理は
   仕様判断待ち。

## 表示摩擦候補（具体文案付き、統合時に取り込み想定）

いずれも実測で具体策なし（候補9・12は誤誘導・
不正確な案内）を確認したもので、診断コード・位置・
受理範囲・生成バイトを変えず具体策追加（9・12は
文案差し替え）だけで直せる。文案はそのまま具体策
として入れられる形で書いた。他系統の追記と重複・
競合する場合は統合時に調整し、
`test_compiler162_handoff_b.py` の素ピン・誤誘導
ピンを新文面ピンへ更新すること（期待緩和ではなく
文面追随で、診断コードと件数は同じ）。対照として
glyph内 `bbox`、metrics内 `topSideBearing`、型
`float`、ブロック `module`、キーワード `def`、
メソッド `SnapToGrid`、prep内 `let` は既に具体策が
出ることを実測し、テストでは現行文面でピンした
（候補には数えない）。候補は12系統82件。

1. 高さ・ブルー・ステム名の取りこぼし（TH010、
   161候補1と同系統）: 既存高さ線案内リストへの
   名前追加で直せる。対象 `capTop`・`blueValues`・
   `familyBlues`・`otherBlues`・`stemSnapH`・
   `stemSnapV`・`hStem`・`vStem`。文案は既存形に
   合わせ「`capTop` セレクタはありません。名前の
   ある水平線は Baseline と CapHeight だけです。
   その高さは Contour[i].Extremes.Top / .Bottom で
   拘束してください。」ブルー値・ステムスナップ
   系（blueValues等）は「ブルー値／ステムスナップの
   宣言はありません。寸法は tokens { val 名前 =
   80.funits; } で持ち、拘束は Baseline /
   CapHeight / Contour[i].Extremes.* で書いて
   ください。」としてもよい。
2. glyph内項目名（TH010、161候補2と同系統。
   `bbox`・`xMin` は案内済みだが以下は素）:
   - `boundingBox`・`yMin`・`xMax`・`yMax`:
     「`boundingBox` という変数は宣言されていません。
     輪郭の外接矩形の項目はなく、辺は
     Contour[i].Extremes.Left / .Right / .Top /
     .Bottom で拘束してください。」
     （他も同文で名前を差し替え。）
   - `onCurve`・`offCurve`: 「`onCurve` という変数は
     宣言されていません。輪郭の点は輪郭JSON／入力
     フォントから来て、拘束は Contour[i].Extremes.*
     で書きます。」
   - `phantom`: 「`phantom` という変数は宣言されて
     いません。ファントムポイントの項目はなく、
     送り幅・ベアリングは metrics("名前") で宣言
     してください。」
   - `sideBearing`: 「`sideBearing` は glyph
     ブロック内では宣言できません。送り幅・サイド
     ベアリングは metrics("名前") { advance =
     600.funits; lsb = 40.funits; } のように別
     ブロックで宣言してください。」
     （glyph内 `leftSideBearing` の既存案内と同形。）
   - `ligature`・`mark`: 「`ligature` という変数は
     宣言されていません。合字・マーク配置の宣言は
     なく、複合グリフは compose("A", "acute"); と
     書いてください。」
   - `origin`: 「`origin` という変数は宣言されて
     いません。原点の項目はなく、位置は Baseline /
     VerticalPair.Leftmost 等の拘束で決まります。」
   - `stemWidth`: 「`stemWidth` という変数は宣言
     されていません。ステム幅は
     VerticalPair.Leftmost.Width.ConstrainTo
     (Tokens.名前); で拘束してください。」
   - `counter`・`serif`: 「`counter` という変数は
     宣言されていません。その部位は
     Contour[i].Extremes.Left / .Bottom 等で拘束
     してください。」
3. metrics内項目名（TH001、161候補3と同系統。
   `topSideBearing`・`tsb`・`bsb` は案内済みだが
   以下は素）:
   - `bottomSideBearing`: 「metricsに
     `bottomSideBearing` の項目はありません。項目は
     advance / lsb / rsb だけです（縦書きの送り・
     ベアリングは宣言できません）。」
   - `xOffset`・`yOffset`: 「metricsに `xOffset` の
     項目はありません。項目は advance / lsb / rsb
     だけです（配置オフセットは compose の
     @(...) で書きます）。」
4. 型名（TH051、161候補4と同系統）:
   - `F2DOT14`・`Fixed`: 「`F2DOT14` 型はあり
     ません。計算は int（固定小数点として使う）、
     フォント単位は funits、変位は px で書いて
     ください。」（`Fixed` も同文で名前を差し替え。）
   - `Tag`: 「`Tag` 型はありません。1文字は int の
     コードで持ち、名前は glyph("...") 等の文字列
     リテラルで書いてください。」
   - `dword`: 「`dword` 型はありません。整数は
     符号付き32ビットの int だけです。」
   - `percent`: 「`percent` 型はありません。割合は
     int の固定小数点か px の変位量で書いて
     ください。」
   - `f32`: 「`f32` 型はありません。計算は int
     （固定小数点として使う）、変位は px、フォント
     単位は funits で書いてください。」
5. トップレベルブロック誤記（TH001、161候補5と
   同系統）:
   - `font`・`table`・`tables`: 「`font` ブロックは
     ありません。グリフは glyph("名前") { ... }、
     寸法は tokens、関数は fpgm とトップレベルに
     書いてください。」
   - `name`・`OS2`・`loca`・`glyf`: 「`name`
     ブロックはありません。フォントのテーブルを
     直接宣言する形はなく、生成時に作られます。」
     （161の head／hhea 等と同形。name／OS2 は
     固定値で生成される旨を添えてもよい。）
   - `GPOS`・`GSUB`・`layout`・`features`・
     `feature`・`script`・`language`: 「`GPOS`
     ブロックはありません。レイアウト宣言はなく、
     カーニングだけが kerning { pair("H", "A") =>
     -40.funits; } から GPOS として生成されます
     （GSUB は生成されません）。」
   - `axes`・`variation`・`masters`・`instances`:
     「`axes` ブロックはありません。可変フォントの
     軸・マスター宣言はなく、単一スタイルで生成
     されます。」
   - `anchors`・`components`: 「`anchors` ブロックは
     ありません。アンカー・成分の項目はなく、位置は
     glyph 内の拘束、成分は compose(...) で書いて
     ください。」
   - `metadata`・`info`・`settings`・`options`・
     `globals`: 「`metadata` ブロックはありません。
     フォント情報・設定の宣言はなく、生成条件は
     [Render(...)] 属性と CLI／設定ファイルで
     指定します。」
     （[Render] がトップレベル属性であることは
     examples/font-metrics.tsharp で実測確認済み。）
6. fpgm内キーワード誤記（TH001、161候補6と同系統）:
   - `lambda`: 「`lambda` はありません。関数は fpgm
     内に fn 名前(...) -> 型 { ... } と定義して
     ください（関数を値として渡す形もありません）。」
   - `await`: 「`async` / `await` はありません。
     処理は同期的に順に実行されます。」
     （`async` の既存案内と同文。）
   - `subroutine`・`macro`・`inline`・`extern`・
     `global`: 「`subroutine` はありません。関数は
     fpgm 内に fn 名前(...) -> 型 { ... } と定義して
     ください。」（他も同文で名前を差し替え。）
7. prep内キーワード誤記（TH001）:
   - `declare`・`dim`・`set`・`assign`: 「`declare`
     はありません。可変なら `var x: int = ...;`、
     不変なら `val x: int = ...;` と書いて
     ください。」（`let` の既存案内と同形。他も
     同文で名前を差し替え。）
8. メソッド誤記（TH014）:
   - `MoveToGrid`: 「`MoveToGrid()` メソッドは
     ありません。グリッドへ合わせるのは
     `AlignToGrid()` です。」
     （`SnapToGrid` の既存案内と同形。）
9. kerning内名前の誤誘導（TH001、文案差し替え）:
   `kerning { kern("H", "A") => -40.funits; }`・
   `pair2(...)`・`left(...)` はいずれも「ラムダ式は
   ありません。関数は fpgm 内に…」と案内され、
   kerningの書き方に触れない。文案:
   「kerning の項目は pair("H", "A") =>
   -40.funits; の形だけです。`kern` ではなく
   pair と書いてください。」
   （`=>` を含む kerning 文脈で発火させる想定。
   ラムダ案内が正しい文脈を壊さないよう統合時に
   発火条件を確認すること。）
10. px・boolの使用箇所（161候補8と同系統）:
    - metrics advance／lsbへのconst px（TH104）:
      「metrics の advance は funits 型です。px の
      const は渡せないため、直接 600.funits と書くか
      tokens の val（funits）を参照してください。」
      （lsbも同文で項目名を差し替え。）
    - `var x: px = 80.funits;`（TH104）: 「px 型の
      変数に funits は代入できません。変位量は
      0.5.px のように px で書くか、cast<px>(...)
      で明示変換してください。」
    - tokens `val` の `cast<funits>(8.px)`（TH044）:
      「tokens の val は CVTに登録される funits
      値だけです。px からの cast は置けないため、
      260.funits のように直接書いてください。」
    - const pxのWidth.ConstrainTo（TH036）:
      「Width.ConstrainTo には CVTに登録される
      tokens の val（funits）が要ります。px の const
      は渡せないため、val で宣言し直してください。」
    - `var x: bool = 1;`（TH104。`bool = true` は
      受理を実測）: 「bool 型には true / false だけが
      代入できます。数値で持つなら int で宣言して
      ください。」
11. `//` の名前文脈（TH001）: `glyph("H" // "A")` と
    `compose("A" // "B")` は素のTH001で、`//` が
    コメントであることが示されない。文案は既存
    ヒントと同文「`//` は行コメントで、床除算・
    複合代入ではありません（行の残りがコメント化
    しています）。」に「名前は1つの文字列リテラルで
    書いてください。」を添える形。
12. 空名の不在案内（TH028／TH042／TH033、文案
    差し替え）: 空のcompose／metrics／kerning名は
    「成分グリフ `` がフォント内にありません」等と
    案内され、空であることが示されない。文案:
    「グリフ名が空です。文字そのものか post 名で
    書いてください（例: compose("H")）。」
    （metrics／pair も例を差し替え。161で入った
    glyph空名TH043案内と同形。）

## テスト

- 新規 `test_compiler162_handoff_b.py` 219/219 PASS
  （判断待ち再測定・表示候補の素ピン／誤誘導ピンと
  誤発火対照・helloバイト固定）。測定中に
  `diag_catalog.py` が他系統の編集で増加していたが、
  2回実行して2回とも219/219 PASSを確認した。
- 関連既存テストの再実行は統合担当に委ねる
  （本系統では実行していない。初回試行はサービス
  再起動で完了しなかった）。
- 旧テスト変更・期待緩和は行っていない。系統Bで
  触ったファイルは新規テストと本報告のみ。
- 統合回帰・受け入れ・ZIP・push・gitは統合担当に
  委ねる（本系統では実行していない）。

## 申し送り

判断待ち8件は仕様判断・受理範囲変更・中核診断詳細
拡張が要るため未変更。表示候補12系統82件は統合時に
具体策追加（候補9・12は文案差し替え）のみで取り込み、
素ピン・誤誘導ピンを新文面ピンへ更新すること。
残FAIL・既知制限はLIMITATIONS.mdのとおり残る。
GA・凍結・完了宣言ではない。
