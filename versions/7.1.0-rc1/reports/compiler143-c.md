# compiler143 系統C 報告（例／チュートリアル／FAQ）

beta2保守モード。能動的FAIL掘りはせず、既存examples
（最小例・必須用途3件・font-metrics・explicit-points・
compose・round-O・小文字・約物・等幅数字・全角かな・
結合記号・空白類・追加面・矢印・ギリシャ文字）と
重複しない新規例を1件追加した。版番号は上げていない
（7.1.0-beta2のまま）。GA・凍結・完了宣言ではない。
コード本体には触っていない。

## 新規例

- `examples/math-operators.tsharp`＋
  `examples/outline-math.json`
  （数学演算子 `plus`／`minus`／`multiply`／`divide`／
  `equal`／`less`／`greater`／`plusminus`＋`space`。
  実演多角形、インクは数学軸の周りに浮き `plus`
  y = 100〜1100、`minus` y = 500〜700、`multiply`／
  `less`／`greater` y = 250〜950、`divide`
  y = 150〜1050、`equal` y = 350〜850、`plusminus`
  y = 200〜1100、送り幅は全演算子1400、`plusminus`
  1500（lsb／rsb 200／300 と非対称）、`space` 512）。

## 実測して文書化した挙動（CLI実行＋読み戻し）

- 警告なしで生成（1656バイト）。グリフ順
  `['.notdef', 'plus', 'minus', 'multiply', 'divide',
  'equal', 'less', 'greater', 'plusminus', 'space']`、
  cmap Format 4（3,1）／12（3,10）の両方が U+0020／
  U+002B／U+003C／U+003D／U+003E／U+00B1／U+00D7／
  U+00F7／U+2212 の9件をバインド。外接矩形は `plus`
  (200, 100, 1200, 1100)、`minus` (200, 500, 1200,
  700)、`multiply`／`less`／`greater`
  (300, 250, 1100, 950)、`divide` (200, 150, 1200,
  1050)、`equal` (200, 350, 1200, 850)、`plusminus`
  (200, 200, 1200, 1100)、命令長は `plus` 37／
  `minus` 29／`multiply` 14／`divide` 41／`equal`
  18／`less` 14／`greater` 14／`plusminus` 22バイト、
  `hmtx` は (1400, 200)／(1400, 200)／(1400, 300)／
  (1400, 200)／(1400, 200)／(1400, 300)／(1400, 300)／
  (1500, 200)／`space` (512, 0)、`head` 矩形
  (100, 0, 1200, 1400)、`hhea` ascent／descent
  1400／0・`advanceWidthMax` 1500、`OS/2` typo
  1400／0、win 1400／0、sxHeight／sCapHeight 0、
  `ulUnicodeRange` 0x00000003／0／0／0、
  `ulCodePageRange` 0x20000001／0、GSUB／GPOS／GDEF／
  COLR／CPAL なし、全体チェックサム `0xB1B0AFBA`。
- 名前の罠が核。`plus`（U+002B）／`equal`（U+003D）／
  `less`（U+003C）／`greater`（U+003E）は ASCII、
  `multiply`（U+00D7）／`divide`（U+00F7）／
  `plusminus`（U+00B1）は Latin-1 へ入るが、`minus`
  は U+2212（MINUS SIGN）で、cmap に U+002D が
  一切ない。字面 `-` は欠けた U+002D へ post 名 `-`
  で入り、`minus` と警告なしで共存する。名前と字面が
  一致する `+`＋`plus`、−＋`minus`、×＋`multiply`、
  ±＋`plusminus`、`=`＋`equal` の両宣言は `TH040`。
- `minusplus`／`hyphenminus`／`times`／`division`／
  `notsign`／`not`／`uni2212`／`uni00D7` は警告なしで
  生成されても cmap に入らず、`uni2212` は `minus` の
  隣で死にグリフとして共存する。他の演算子名で
  実測した14名（`notequal`／`lessequal`／
  `greaterequal`／`approxequal`／`infinity`／
  `radical`／`summation`／`product`／`integral`／
  `element`／`emptyset`／`asteriskmath`／
  `proportional`／`logicalnot`）は入り、`exists`／
  `forall` は入らない。
- 範囲ビットは `minus` 由来ではない。`minus` 単独では
  `ulUnicodeRange` 0／0／0／0・`ulCodePageRange`
  0／0、`plus` 単独で 0x1 ビットとコードページ
  0x20000001 全体、`multiply` 単独で 0x2 ビットと
  コードページ1、`space`＋`minus` では 0x1 ビット
  だけでコードページ0（分離実測）。
- `metrics` 全省略で非対称な `plusminus` だけ
  1500→1400へ落ち、他は再現される。`plusminus`
  送り幅4096は `TH202`、1100は `TH201`＋`TH202` で
  どちらも生成される。
- アンカーは形で選ぶ。y = 0 に水平辺が無いため
  `Baseline` は `plus`／`minus` とも `TH004`、
  `plus` では `CapHeight` も `TH004`。水平バー1本の
  `plus`／`minus`／`divide` は `HorizontalBar.Middle`
  可、バー2本の `equal` では曖昧で `TH067`、バーが
  無い `multiply`／`less` では `TH004`。多輪郭
  （`divide` 3、`equal`／`plusminus` 2）は輪郭ごとに
  アンカーする。

未検証と明記したもの: 実シェーパでのハイフンマイナスの
置換・演算子の間隔・フォールバックとラスタライザでの
描画。

## 文書・梱包同期

- `examples/README.md`（表2行）、`docs/examples.md`
  （一覧2行＋専用節）、`docs/tutorial.md`（第2.17節を
  新設）、`docs/faq.md`（「数学演算子（−／×／÷）で
  詰まる」を新設）へ実測挙動のみ同期した。
- `MANIFEST.in` と `setup.py` の `EXAMPLES` へ2件を
  追随し、機械照合で examples/ 実ファイル36件＝
  MANIFEST.in 36件、setup.py 35件（README.md を除く
  全件）と一致を確認した。

## テスト

- 新規 `test_compiler143_examples_c.py` **44/44 PASS**
  （例の実行・読み戻し、U+002D の不在、metrics省略／
  送り幅変形、字面共存／`TH040` 5形、死に名前／他の
  演算子名／`exists`・`forall`、範囲ビット分離4形、
  セレクタ `TH004` 5形＋`TH067` 1形、文書同期4件、
  梱包追随2件を固定）。

## 編集範囲

`examples/math-operators.tsharp`、
`examples/outline-math.json`、`examples/README.md`、
`docs/examples.md`、`docs/tutorial.md`、`docs/faq.md`、
`MANIFEST.in`、`setup.py`、
`test_compiler143_examples_c.py`、本報告のみ。
コード本体・版番号は不変。統合回帰全体・ZIP・pushは
していない。
