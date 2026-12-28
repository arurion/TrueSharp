# compiler157 系統B（前弾申し送り処理）

beta2保守モード。能動的FAIL掘りはせず、版番号・仕様・
診断コード・診断位置・受理範囲・生成意味論は変更して
いない。判断待ち8件はcompiler156とは別の判別変形で
再測定し、現行挙動を固定＋判断材料を整理した（本体
コード未変更）。表示摩擦候補5件は全て、診断コード・
位置・受理範囲を変えず具体策追加だけで直せたため
`diag_catalog.py` へ最小追記して修正した（編集前に
再読込・ハッシュ照合し、他系統の変更は上書きして
いない）。
新規 `test_compiler157_handoff_b.py` は単独実行
**155/155 PASS**（exit 0）。正常入力helloの生成バイトは
既知SHA-256（`9d2643200f39f2b7…`）と一致。

## 判断待ち8件の再測定（未変更、判断材料）

1. 床除算 `//` 尾: 残りの二項専用尾 `!= y;`・`<= y;`・
   `<< y;`・`^ y;`・`& y;`・`| y;`・`* y;`・`/ y;`・
   `% y;`・`, y;`・`? y : 1;`・`=> y;`・`: y;`・`.y;` と
   前置 `++y;` は次行（2:1）のままでヒントなし。式として
   読める尾 `= y;`・`!y;`・`~y;`・`false;`・`1;`・
   `y();`・`-- y;`（空白あり）・`- y;`・`(y);`・
   `y + 1;` は `//` 位置（1:39）へ寄りヒント付き。
   tokens `val` 初期化（`val a = 7 // 2;` 対
   `val a = 7 // %= 2;`）でも同じ分かれ方で、prep固有
   ではない。前置 `++y;` は寄らず `-- y;` は寄るなど、
   寄せは尾の先頭トークン列の形で決まっている。
   寄せの拡大は表示側の判断で未変更。
2. 空値CLI: `--format=`・`--profile=`・`--mode=`・
   `--selector-band=` はrc 2。空白で挟んだ有効値
   `--format " json"`・`"json "`・`"\tjson"`、
   `--selector-band " none"` もrc 2で、トリミングは
   されない。パス系 `--output=`・`-o ""`・
   `--input-font=`・`--outline-json=`・`--config=` は
   取り消しとしてrc 0（`--check`下）。不正な
   `--input-font nope.ttf` の後の取り消しでもrc 0に
   戻る一方、不正な `--format bogus` は後の有効値でも
   救われずrc 2（enumは即時検証、パスは最後勝ち）。
   空白のみのソース位置引数は字面どおりのパスでrc 2。
   パス空値のエラー化は現行の取り消し利用を壊すため
   判断待ち。
3. 複数compose TH050: オフセット付き2成分の分割、
   5成分の2+3・1+1+1+1+1分割、同一成分を異なる
   オフセットで2回置く形の分割はいずれも単一composeと
   バイト同一。成分順序を入れ替えるとバイトは変わる
   （順序は意味を持つ）。TH050化は仕様判断待ち。
4. TH068候補混入: 同値Width二重指定・Align二重指定は
   受理される。異なる値のHeight二重指定は正確な
   名指し、Height→Align→Heightでは両Heightが候補に
   入る。Width→Baseline→Width（異なる値）では
   Baselineは候補に入らず正確だが、Align→Baseline→
   WidthではAlignが名指しされる。LeftmostとRightmostの
   Width同士も競合する。Width→Align→Alignでは診断が
   1本目のAlign、候補がWidthと2本目のAlign。
   HorizontalBar Align→Width→HeightではHeightが報告
   され候補に前2本全部が入る。Baseline→CapHeight→
   BaselineのAlignは受理される。正確な競合相手の
   名指しは中核の診断詳細拡張待ち。
5. TH002再分類: Rightmostアンカー＋Baseline、
   Extremes.Topアンカー＋Baseline、Extremes.Left
   アンカー＋Rightの3組とも「アンカー線に平行なShiftは
   可、垂直はTH002」で一貫。垂直Shiftをアンカーより
   先に書いてもTH002。ただしShiftXとShiftYを両方書く
   と順序によらず受理され（垂直だけではTH002）、
   Xアンカーのみ＋ShiftY単独も受理される。仕様判断
   待ち。
6. 高さセレクタ名: `TypoAscender`・`WinAscent`・
   `HheaAscender`・`HheaDescender`・`AscenderLine`・
   `DescenderLine`・`MeanLine`・`XLine`（TH004）は既に
   Baseline／CapHeight案内が出る。`capHeight`・
   `baseLine`・`xheight`・`_CapHeight`（TH010）と
   `Baseline_Height`・`CapHeight_`（TH004）は
   「もしかして」候補のみ。`sTypoAscender`・
   `usWinAscent`・`hheaAscender`・`Cap-Height`・
   `X-Height`（TH010）と `Undershoot`・
   `OvershootLine`（TH004）は高さ線案内も候補もない。
   高さセレクタ追加・別名受理は仕様判断待ち。
7. 空白入りグリフ名・文字列リテラル: 空白入り名前は
   metricsと字面どおりにだけ一致し、先頭空白は別名。
   空名はTH043。バックスラッシュのみ・改行のみの名前は
   受理される。`\t` エスケープとリテラルのタブは
   metricsではどちらの向きでも一致しない（TH042）のに、
   同じ組をglyph宣言2本で書くと重複TH050になる
   （同一性判定が場所で違う）。合成済みアクセントと
   結合文字形はmetricsで一致せず候補が出て、結合文字形
   同士の完全一致は受理される。ZWJ・RTL文字の名前も
   受理される。文字列リテラル仕様の判断待ち。
8. tokens px演算: `val` の `2.px - 1.px`・`-1.px`・
   `(1.px)`・`Tokens.c`（const px参照）・
   `1.funits + Tokens.c`・`1.px < 2.px` はTH104。
   const pxをmetrics `advance` に使う形、リテラルpxの
   metrics `advance`・`ConstrainTo(80.px)` もTH104。
   prepのpx算術とconst `1.px * 2` は受理。pxが
   禁じられるのはtokens `val`（CVT登録値）とCVT／
   funits要求箇所で、px型の格納・演算自体ではない。
   tokens px値の受理は仕様判断待ち。

## 表示摩擦候補5件（全て修正済み、`diag_catalog.py` のみ）

いずれも診断コード・位置・受理範囲は不変で、具体策の
追加だけである。

1. 空composeの複数行ブロックコメント形
   `compose(/*`＋改行＋`x`＋改行＋`*/);`（3:3）と
   2行形（2:4）、カンマ形 `compose(/*…*/,);` に成分
   案内が出るようになった。成分＋複数行コメント＋末尾
   カンマは従来どおり末尾カンマ案内のままで、誤発火
   しないことを対照で固定した。
2. glyph内 `AdvanceWidth`・`advance_width`・`LSB`・
   `WIDTH`・`Advance`・`RSB`・`LeftSideBearing`・
   `Advance_Width`・`bearing` の代入（TH010）に
   metricsブロックへの案内が出るようになった。prep内の
   `AdvanceWidth` 代入には出ない（glyph内限定）。
3. `metrics("hh")`・`metrics("hhh")`（宣言は
   `glyph("H")`）に「もしかして `H`」が出るように
   なった。`metrics("aa")` には出ない。
4. グリフ名の `\b`・`\f`・`\v`・`\a`・`\e`・`\r`・
   `\0`・`\'`・`\q`・`\x` エスケープ（glyph・
   metrics・compose・pairの名前、第2引数でも）に、
   許容エスケープ `\t`・`\n`・`\"`・`\\` の列挙が
   出るようになった。`\u` の専用ヒントは従来どおり。
5. `XHeightLine`・`XheightLine`（TH004）に高さ線案内
   （Baseline／CapHeight＋Extremes.Top）が出るように
   なった（従来は前者が「もしかして `CapHeight`」のみ、
   後者は一般案内のみ）。高さセレクタ自体の追加は
   仕様判断のまま。

## テスト

- 新規 `test_compiler157_handoff_b.py` 155/155 PASS
  （判断待ち再測定・表示修正の固定と誤発火対照・
  helloバイト固定）。
- 表示修正により、compiler156系統Bテストの表示候補
  ピン（空compose複数行コメント・glyph内metrics語・
  `metrics("hh")`・不正エスケープ無ヒント・
  `XHeightLine`）とcompiler155の `metrics("hh")`
  ピンは旧挙動前提のため、そのままでは失敗する。
  統合担当が当該ピンを新挙動へ更新する必要がある
  （本系統では他系統・前弾テストを変更していない）。
- 統合回帰・受け入れ・ZIP・push・gitは統合担当に
  委ねる（本系統では実行していない）。

## 申し送り

判断待ち8件は仕様判断・受理範囲変更・中核診断詳細
拡張が要るため未変更。表示候補5件は修正済みで、
次弾候補として残らない。残FAIL・既知制限は
LIMITATIONS.mdのとおり残る。GA・凍結・完了宣言では
ない。
