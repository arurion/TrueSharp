# compiler153 系統B（前弾申し送り処理）

beta2保守モード。能動的FAIL掘りはせず、版番号・仕様・
診断コード・診断位置・受理範囲・生成意味論は変更して
いない。compiler152-b末尾の表示摩擦5件のうち4件を
`diag_catalog.py` の表示・具体策だけで処理し、1件は
再測定で既に案内があることを確認した。判断待ち8件は
compiler152とは別の判別変形で再測定し、仕様判断・
受理範囲変更・中核診断詳細拡張が要るものは未変更で
申し送る。examples/・docs/には触っていない。
新規 `test_compiler153_handoff_b.py` は単独実行
**100/100 PASS**（初回実行は並行系統の `diag_catalog.py`
編集中に99/100でFAIL名を取得できず、再実行2回とも
100/100）。正常入力helloの生成バイトは既知SHA-256
（`9d2643200f39f2b7…`）と一致。

## 処理したもの（表示・案内・具体策のみ）

編集ファイルは `diag_catalog.py` のみ（4箇所）。
他系統も同ファイルを編集中だったため、競合しない
箇所への小さな編集に限った。

1. TH004高さ名: `AscenderHeight`・`CAP_HEIGHT`・
   `OverShoot`・`StemHeight` 等（152固定の8名＋
   `Cap_Height`・`BASELINE`・`MeanHeight`・
   `TypoAscender` 等の判別変形、計20名）が輪郭指定の
   一般案内（raw_pt）へ落ちていた。既存の高さ線案内
   （名前のある水平線はBaselineとCapHeightだけ）の
   対象名表へ追加し、大文字系はCapHeight自体、
   アセンダー系はContour[i].Extremes.Top、
   ディセンダー系は.Extremes.Bottomを名指しする。
   `sCapHeight`・`sxHeight`（OS/2欄名）はTH010の
   ままで既存のCapHeight提案が出ることを固定した。
2. TH028 compose未定義名: 具体策・「もしかして」が
   無かった。宣言済みグリフへの候補提案を追加
   （近似名 `HH`→`H`、末尾空白 `H `→`H`＋空白は
   別名の注記、オフセット後の第2成分、複数行
   composeの成分）。候補が無い場合（`ZZZ`・空名・
   空白のみ名）は宣言済み／Modify入力フォント内
   グリフでなければならない旨と宣言追加・綴り確認
   の具体策を出す。
3. TH104 tokens `val` の真偽結果: `1.funits ==
   1.funits` は `.funits` を含むため既存のfunits
   限定案内を素通りし具体策が無かった。比較・論理
   演算（`==`・`<`・`&&`、複数行形含む）の結果は
   boolでtokens valに置けない旨と、代替（tokens
   `const`＋`Tokens.名前` 参照、prep内 `val`）を
   案内する。複数行の `val a = 1.px;` にも既存の
   funits限定案内が出るようになった。`funits + int`
   と `cast<funits>(true)` には真偽案内を出さない
   ことも固定した（誤誘導回避）。
4. TH001空 `compose()`: 一般文面だった。成分が
   1つ以上要る旨と例を案内する（`compose( )`・
   複数行 `compose(\n)`・有効compose後の空compose
   でも出る）。
5. glyph内 `advance = ...;` のTH001: 152-bは
   metrics案内が無いと記録していたが、再測定では
   単一行・複数行・compose後・`//` 尾付きのいずれ
   でも既にmetricsブロックへの案内が出ていた。
   コード変更はせず、`advance`／`lsb`／`rsb` の
   案内をテストで固定した（152-bの記録の訂正）。

## 判断待ち8件の再測定（未変更、判断材料）

1. 床除算 `//` 尾: 二項専用尾 `* y;`・`<< y;`・
   `| y;`・`^ y;`・`% y;` と `++y;` は次行（2:1）
   のままでヒントなし。素の式尾 `(y);`・`y;`・
   `y == 2;` と単項尾 `-2;`・`!2;`・`~2;` は
   `//` 位置（1:39）へ寄りヒント付き。「単項／
   素の式として読める尾は寄り、二項専用尾は寄ら
   ない」という152の精密化がさらに固まった。
   寄せの拡大は表示側の判断で未変更。
2. 空値CLI: `--format ""`・`--selector-band=`・
   `--profile=`・`--mode standalone` 後の `--mode=`
   はrc 2。`--config=nope.toml` 後の `--config=` は
   取り消しでrc 0、`--input-font=` の後に実パスを
   置くと通常どおりrc 2（空値は粘着しない）。
   `-o ""` は既定hello.ttf、`--output=`＋`--check`
   はrc 0でファイルなし。分類（enum・真偽は拒否、
   パスは取り消し）は例外なく一貫。パス空値の
   エラー化は現行の取り消し利用を壊すため判断
   待ち（CLIは系統D所有、本系統では未変更）。
3. 複数compose TH050: 両成分オフセット付き・
   逆順・2+1分割はいずれも単一composeとバイト
   同一。分割＝成分列の連結という等価性がさらに
   固まった。TH050化は仕様判断待ち。
4. TH068候補混入: Height二重指定では診断行の
   前のHeight行と後のBaseline行が候補に入る
   （候補は先行行だけではない）。CapHeight＋
   Height＋Baselineでも両側が候補。Width後の
   Align競合ではBaseline（他軸）は候補に入らず、
   別グリフの同軸行も入らない。Heightを挟んだ
   同値Width二重指定は競合なし。正確な競合相手の
   名指しは中核の診断詳細拡張待ち。
5. TH002再分類: 変位対象自体のアンカーで軸規則を
   確認。CapHeightアンカー＋CapHeight.ShiftX可・
   ShiftYはTH002、Leftmostアンカー＋Inner.ShiftY
   可・ShiftXはTH002、HorizontalBar.Inner.ShiftX
   可、Extremes.Top＋LeftアンカーではBaselineの
   ShiftX・ShiftYとも可。「アンカー線に平行な
   Shiftは可」という一貫規則のまま。仕様判断待ち。
6. 高さセレクタ名: 上記1のとおり表示は処理済み。
   分類自体（大文字始まりTH004／小文字始まり
   TH010、`Height` の例外）は不変で、高さ
   セレクタ追加・別名受理は仕様判断待ち。
7. 空白入りグリフ名: 先頭空白名の定義＋pair、
   末尾空白名と無空白名の併存＋pair、大文字小文字
   区別（`h`／`H`）のpair、`.notdef` のcomposeは
   受理。名前中の `\u0048` エスケープはTH001、
   空名composeはTH028。名前は字面どおり同一性
   判定され正規化されない。文字列リテラル仕様の
   判断待ち。
8. tokens px演算: `val` の `1.px / 1.funits`・
   `Tokens.c`（const px参照）はTH104、
   `cast<funits>(1.px)` はTH044、const pxを
   kerning値に使うとTH104。`val` の
   `3.funits % 2.funits`・`-1.funits` は受理。
   pxが禁じられるのはtokens `val`（CVT登録値）
   とfunits要求箇所で、定数・変数自体ではない。
   tokens px値の受理は仕様判断待ち。

## テスト

- 新規 `test_compiler153_handoff_b.py` 100/100 PASS
  （表示修正・判断待ち再測定・helloバイト固定）。
- 既存関連を単独実行し全PASS:
  `test_compiler152_handoff_b.py` 129/129、
  `test_compiler151_handoff_b.py` 74/74、
  `test_compiler150_handoff_b.py` 64/64、
  `test_compiler148_handoff_b.py` 58/58、
  `test_compiler152_realuse_a.py` 68/68、
  `test_cli.py` 60/60。
- 統合回帰・受け入れ・ZIP・pushは統合担当に委ねる。

## 申し送り

判断待ち8件は仕様判断・受理範囲変更・中核診断詳細
拡張が要るため未変更。残FAIL・既知制限は
LIMITATIONS.mdのとおり残る。GA・凍結・完了宣言
ではない。
