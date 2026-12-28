# compiler159 系統B（前弾申し送り処理）

beta2保守モード。能動的FAIL掘りはせず、版番号・仕様・
診断コード・診断位置・受理範囲・生成意味論は変更して
いない。判断待ち8件はcompiler158とは別の判別変形で
再測定し、現行挙動を固定＋判断材料を整理した（本体
コード未変更）。`diag_catalog.py` は系統Aが編集中のため
直接編集せず、表示摩擦は候補として具体文案まで下に
書いた（統合時に修正済み。下の6系統を具体策追加のみで
取り込み、診断コード・位置・受理範囲・生成バイトは
不変）。なお測定中に系統Aの追記が
入り、当初素だった複数系統（高さ名の一部、glyph内
advanceWidth／lsb／rsb、Align／Snap／Round／Nudge／Pin／
Constrain、float／double／string／uint型、`.em` 等の
単位サフィックス、function／let、Center／Stem／
Topmost）には具体策が付いたことを実測し、テストでは
現行文面でピンした（候補には数えない）。
新規 `test_compiler159_handoff_b.py` は単独実行
**167/167 PASS**（exit 0）。正常入力helloの生成バイトは
既知SHA-256（`9d2643200f39f2b7…`）と一致。

## 判断待ち8件の再測定（未変更、判断材料）

1. 床除算 `//` 尾: 複合代入・シフト・比較の尾
   `%= 2;`・`/= 2;`・`&= y;`・`|= y;`・`^= y;`・
   `<< y;`・`>> y;`・`>= y;`・`<= y;`・`!= y;`、
   後置 `y++;`・`y--;`、`...;`、`if y;`、ブロック
   `{ y; }`、配列 `[1,2];`、前置 `++y;` は次行
   （2:1）のままでヒントなし。`break;`・`return;`・
   `false;`・`!y;`・`~y;` は `//` 位置（1:39）へ
   寄りヒント付き。文脈ではkerning（3:32）・compose
   オフセット（2:38）・if条件（1:30）・型注釈なし
   var（1:18）・metrics lsb（1:26）が寄ってヒント
   付きだが、`Baseline.ShiftY(1.px // 2)` は位置だけ
   `//`（1:30）へ寄ってヒントは出ない（158の
   ShiftX引数と同じ。引数文脈だけヒントが欠ける）。
   寄せ・ヒント拡大は表示側の判断で未変更。
2. 空値CLI: `--profile=`・`--mode=`・`--mode REPLACE`・
   `--mode " replace"`・`--selector-band 1e2`・同 `""`・
   同 `" none "`・`--format " json"`・同 `"text "`・
   `--stab-host-time FORBID` はrc 2（列挙は大文字小文字
   区別・トリミングなし、数値は指数表記不可・空不可・
   noneの空白挟み不可）。一方 `--selector-band +100`・
   `0100` はrc 0（符号・先行ゼロ可）。パス系
   `--outline-json=`・`--input-font=` は取り消しで
   rc 0。空の `--mode=` は後続の有効値でも救われず
   rc 2。略記 `--sel none`・`--prof auto` は受理。
   `--output=` は `--check` 併用でrc 0。空のstdin
   ソース（`-`）はrc 0で警告付き生成。パス空値の
   エラー化は現行の取り消し利用を壊すため判断待ち。
3. 複数compose TH050: 成分順を入れ替えた分割
   （acute→A）は入れ替え単一形とバイト同一で、
   入れ替えなしとはバイトが異なる（順序は意味を持つ
   が分割自体は無害）。対照として `compose()` は
   TH001、自己composeはTH026、分割の間に幾何拘束を
   挟むとTH032。重複宣言の対照はglyph重複がTH050、
   tokens val・prep varの重複はTH011。TH050化は
   仕様判断待ち。
4. TH068候補混入: Rightmost Widthの異なる値2本は
   正確な名指しだが、前にRightmost Alignがあると
   Alignも候補に入る。Height→Align→Height（異なる
   値）とHorizontalBar Align→Height→Alignは外側2本
   が候補。Width間の無関係なCapHeightは候補に入らず
   正確で、Cap→Width→Cap→Width（異なる値）も正確。
   Leftmost WidthとRightmost Width（異なる値）は
   競合になる。同値Widthの後に異なるWidthを書くと
   先行2本とも候補。Height異なる値→同値（1本目と
   同じ）では2本目が報告され候補は1・3本目。
   Baseline／CapHeight繰り返しは受理。正確な競合
   相手の名指しは中核の診断詳細拡張待ち。
5. TH002再分類: Extremes.Topアンカー＋Leftは
   ShiftX可・ShiftYがTH002、Extremes.Leftアンカー＋
   TopはShiftXがTH002・ShiftY可で「平行可・垂直
   TH002」が158と一貫。CapHeightアンカーでは
   BaselineのShiftX・ShiftYとも受理。Leftmost
   アンカーへのRightmost ShiftX／ShiftYはTH002では
   なくTH014。HorizontalBarアンカー＋CapHeight
   ShiftY、負の垂直Shift量は受理。仕様判断待ち。
6. 高さセレクタ名: `capHeight`・`baseline`（TH010）
   は「もしかして」候補のみ。`XHeight`・`BASELINE`・
   `Capheight`・`AscenderLine`・`DescenderLine`・
   `MeanLine`・`CapLine`・`X_Height`・`Overshoot`
   （TH004）と `ascender`・`x_height`・`overshoot`
   （TH010）は系統Aの追記で既にBaseline／CapHeight
   案内が出る。`Base`・`Cap` は別の具体策が出る。
   `typoAscender`・`hheaAscender`・`sTypoAscender`・
   `usWinAscent`・`xLine`（TH010）は測定時点で高さ線
   案内も候補もなかった（下の表示候補6、統合時に
   修正済みで既存高さ線案内が出る）。高さセレクタ追加・
   別名受理は仕様判断待ち。
7. 空白入りグリフ名・文字列リテラル: 空名はTH043。
   空白のみ・タブ入り・`\n` 文字列・`\"`・`\\`・
   ドット付き別名・数字始まり・`_` 始まり・ZWJ入り・
   RTL文字名は受理される。結合文字形のmetrics重複は
   TH050。合成済みアクセントのglyphに対し結合文字形
   のmetricsはTH042、kerningはTH033で、どちらも
   合成済み形への「もしかして」候補が出る（NFC
   畳み込みはしない）。文字列リテラル仕様の判断待ち。
8. tokens px演算: `val` の `2.px - 1.px`・`-1.px`・
   `1.funits + 1.px`・const px参照・`cast<int>(1.px)`、
   metrics `advance` のpx、composeオフセットの
   const pxはいずれもTH104。kerningの
   `cast<funits>(1.px)` はTH044。prepのpx演算
   （`1.px + 2.px`）と、アンカー付きShiftXへの
   const pxは受理される。pxが禁じられるのはtokens
   `val`（CVT登録値）とCVT／funits要求箇所で、px型
   の格納・演算・変位使用自体ではない。tokens px値
   の受理は仕様判断待ち。

## 表示摩擦候補（統合時に修正済み、具体文案付き）

いずれも実測で具体策なしを確認したもので、診断
コード・位置・受理範囲・生成バイトを変えず具体策
追加だけで直せる。文案はそのまま具体策として入れ
られる形で書き、統合時に6系統とも `diag_catalog.py`
へ取り込んだ（系統Aの追記と重複・競合しないことを
確認済み。候補6は既存高さ線案内への名前追加、候補5
裸Middleは既存Center案内と競合しない形）。
`test_compiler159_handoff_b.py` の素ピンは新文面ピンへ
更新した（期待緩和ではなく文面追随で、診断コードと
件数は同じ）。

1. glyph内 `cmap`・`encoding` の代入（TH010、統合時に修正済み）:
   「`cmap` という変数は宣言されていません。文字
   コードの割当はグリフ名（文字／post名）で決まり、
   cmap／encodingの項目はありません。」
   （`encoding` も同文で名前を差し替え。158で入った
   unicode／codepoint案内と同系統。）
2. metrics内項目名（TH001、統合時に修正済み）:
   - `advanceHeight`: 「metricsに `advanceHeight`
     の項目はありません。項目は advance / lsb / rsb
     だけです（縦書きの送りは宣言できません）。」
   - `leftSideBearing`・`bearingLeft`: 「左サイド
     ベアリングは `lsb` です（例: lsb = 40.funits;）。」
   - `rightSideBearing`: 「右サイドベアリングは
     `rsb` です（例: rsb = 40.funits;）。」
   - `sideBearing`: 「サイドベアリングは左が `lsb`、
     右が `rsb` です。」
3. 型名 `em`（TH051、統合時に修正済み。`int32`→int・`units`→
   funitsの候補は既にある）:
   「`em` 型はありません。フォント単位は funits、
   変位は px、計算は int で書いてください。」
4. トップレベルブロック・キーワード誤記（TH001、統合時に修正済み）:
   - `glyphs("A")`: 「`glyphs` ブロックはありません。
     グリフは glyph("名前") { ... } と1字ずつ宣言
     してください。」
   - `metric("H")`: 「`metric` ブロックはありません。
     送り幅・サイドベアリングは metrics("名前")
     { advance = 600.funits; } です。」
   - `kern { ... }`: 「`kern` ブロックはありません。
     カーニングは kerning { pair("H", "A") =>
     -40.funits; } です。」
   - `token { ... }`: 「`token` ブロックはありません。
     定数・寸法は tokens { val 名前 = 80.funits; }
     です。」
   - `func`（fpgm内）: 「`func` はありません。関数は
     fpgm 内に fn 名前(...) -> 型 { ... } と定義して
     ください。」（function／letは系統Aで案内済み。）
5. 裸セレクタ `Middle`（TH010、統合時に修正済み。Center／Stem／
   Topmostは系統Aで案内済み）:
   「`Middle` セレクタはありません。横棒の中央は
   HorizontalBar.Middle で拘束してください。」
6. 高さ名 `typoAscender`・`hheaAscender`・
   `sTypoAscender`・`usWinAscent`・`xLine`（TH010、
   統合時に修正済み）: 既存高さ線案内リストへの追加で直した。
   文案は既存形に合わせ「`typoAscender` セレクタは
   ありません。名前のある水平線は Baseline と
   CapHeight だけです。その高さは
   Contour[i].Extremes.Top / .Bottom で拘束して
   ください。」

## テスト

- 新規 `test_compiler159_handoff_b.py` 167/167 PASS
  （判断待ち再測定・系統A追記分の現行文面ピン・
  表示候補の新文面ピンと誤発火対照・helloバイト固定）。
  測定途中で系統Aの編集により `diag_catalog.py` が
  一時的に壊れた状態（IndentationError）も観測した
  が、復旧後に全件実行してPASSを確認した。統合時に
  表示候補6系統を取り込み、素ピンを新文面ピンへ
  更新して再実行し、全PASSを確認した（期待緩和では
  なく文面追随）。
- 旧テスト変更・期待緩和は行っていない。系統Bで
  触ったファイルは新規テストと本報告のみで、統合時
  の取り込みで触ったのは `diag_catalog.py`・同テスト・
  本報告のみ。
- 統合回帰・受け入れ・ZIP・push・gitは統合担当に
  委ねる（本系統では実行していない）。

## 申し送り

判断待ち8件は仕様判断・受理範囲変更・中核診断詳細
拡張が要るため未変更。表示候補6系統は統合時に
修正済み。残FAIL・既知制限は
LIMITATIONS.mdのとおり残る。GA・凍結・完了宣言では
ない。
