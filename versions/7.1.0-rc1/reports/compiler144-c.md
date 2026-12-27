# compiler144 系統C 報告（例／チュートリアル／FAQ）

beta2保守モード。能動的FAIL掘りはせず、既存examples
（最小例・必須用途3件・font-metrics・explicit-points・
compose・round-O・小文字・約物・等幅数字・全角かな・
結合記号・空白類・追加面・矢印・ギリシャ文字・数学演算子）と
重複しない新規例を1件追加した。版番号は上げていない
（7.1.0-beta2のまま）。GA・凍結・完了宣言ではない。
コード本体には触っていない（`diag_catalog.py`／
`truesharp.py`／`cli_config.py`／`outline_input.py` は
未編集）。

## 新規例

- `examples/brackets.tsharp`＋
  `examples/outline-brackets.json`
  （括弧類 `parenleft`／`parenright`／`bracketleft`／
  `bracketright`／`braceleft`／`braceright`＋`space`。
  実演多角形で右側は左側の鏡像、インクは全て
  y = −300〜1700 と背が高くベースラインの下と自動
  `.notdef` 上端1400の上へはみ出す。送り幅は全括弧900、
  `braceright` だけ1000（lsb／rsb 200／300 と非対称）、
  `space` 512）。

## 実測して文書化した挙動（CLI実行＋読み戻し）

- 警告なしで生成（1428バイト、exit 0）。グリフ順
  `['.notdef', 'parenleft', 'parenright', 'bracketleft',
  'bracketright', 'braceleft', 'braceright', 'space']`、
  cmap Format 4（3,1）／12（3,10）の両方が U+0020／
  U+0028／U+0029／U+005B／U+005D／U+007B／U+007D の
  7件をバインド。外接矩形は丸・角括弧
  (250, −300, 650, 1700)、波括弧 (200, −300, 700, 1700)、
  命令長は全括弧14バイト、`hmtx` は (900, 250)／
  (900, 250)／(900, 250)／(900, 250)／(900, 200)／
  (1000, 200)／`space` (512, 0)、`head` 矩形
  (100, −300, 924, 1700)、`hhea` ascent／descent
  1700／−300・`advanceWidthMax` 1024（`.notdef` 由来）、
  `OS/2` typo 1700／−300、win 1700／300、
  sxHeight／sCapHeight 0、`ulUnicodeRange`
  0x00000001／0／0／0、`ulCodePageRange` 0x20000001／0、
  GSUB／GPOS／GDEF／COLR／CPAL なし、全体チェックサム
  `0xB1B0AFBA`。
- 名前は ASCII へ素直に入り、字面 `(`／`[`／`{` との
  両宣言は `TH040`。似た名前10件（`parenLeft` 等）と
  大型括弧の部品名10件（`parenlefttp`／`braceleftmid`／
  `braceex` 等）は警告なしで生成されても cmap に入らず、
  `uni0028` は `parenleft` の隣で死にグリフとして共存する。
- 他の括弧系は行き先がずれる。`angleleft`／`angleright`
  は数学用の U+27E8／U+27E9 でなく U+2329／U+232A で、
  字面 ⟨ は U+27E8 へ post 名 `uni27E8` で入り共存する。
  `guilsinglleft`／`guilsinglright` は U+2039／U+203A、
  `guillemotleft`／`guillemotright` は U+00AB／U+00BB。
  CJK 名8件（`cornerbracketleft` 等）は入らず、字面
  「 は U+300C（post 名 `uni300C`）で死にグリフと共存し、
  字面の全角 （ は U+FF08（post 名 `uniFF08`）で
  `parenleft` と共存する。`parenleft.full` 等の接尾辞
  付き3名は入らない。
- 範囲ビットは ASCII 括弧由来。`parenleft` 単独で
  `ulUnicodeRange` 0x1 ビットとコードページ
  0x20000001 全体、`space` 単独では 0x1 ビットだけで
  コードページ0（分離実測）。
- `metrics` 全省略で非対称な `braceright` だけ
  1000→900へ落ち、他は再現される（省略で波括弧の対が
  揃うのは宣言を捨てた結果）。`braceright` 送り幅4096は
  `TH202`、650は `TH201`＋`TH202` でどちらも生成される。
- アンカーは形で選ぶ。y = 0 に水平辺が無いため
  `Baseline` は3形とも `TH004`（跨ぐ≠乗る）。
  `CapHeight` の帯域は `H` が無い状態では `head.yMax`
  （括弧が押し上げた1700）に追随し、上端が水平辺の
  `bracketleft`／`braceleft` は受け付け（前者は
  `Extremes.Top` の代替可）、斜めの先端の `parenleft`
  は `TH004`。それでも `sCapHeight` は0のまま。
  `Descender`／`XHeight` は `bracketleft` で `TH004`、
  `HorizontalBar.Middle` は3形とも `TH004`（角括弧の
  セリフは水平バーでない）、`VerticalPair.Leftmost` は
  3形とも可で `parenleft`／`braceleft` では
  `Extremes.Left` の代替可。

未検証と明記したもの: 実シェーパでの括弧の対応付け・
右から左への横書きでの鏡像・行高による背の高いインクの
切り取り・フォールバックと、ラスタライザでの描画。

## 文書・梱包同期

- `examples/README.md`（表2行）、`docs/examples.md`
  （一覧2行＋専用節）、`docs/tutorial.md`（第2.18節を
  新設）、`docs/faq.md`（「括弧類（`parenleft`／
  `bracketleft`／`braceleft`）で詰まる」を新設）へ
  実測挙動のみ同期した。
- `MANIFEST.in` と `setup.py` の `EXAMPLES` へ2件を
  追随し、機械照合で examples/ 実ファイル38件＝
  MANIFEST.in 38件、setup.py 37件（README.md を除く
  全件）と一致を確認した。

## テスト

- 新規 `test_compiler144_examples_c.py` **54/54 PASS**
  （例の実行・読み戻し、metrics省略／送り幅変形、
  字面重複 `TH040` 3形、死に名前・部品名・CJK名・
  `.full` 名、angle／guil名と字面共存3形、範囲ビット
  分離2形、セレクタ `TH004` 9形＋受理・代替6形、
  文書同期4件、梱包追随2件を固定）。

## 編集範囲

`examples/brackets.tsharp`、
`examples/outline-brackets.json`、`examples/README.md`、
`docs/examples.md`、`docs/tutorial.md`、`docs/faq.md`、
`MANIFEST.in`、`setup.py`、
`test_compiler144_examples_c.py`、本報告のみ。
コード本体・版番号は不変。統合回帰全体・ZIP・pushは
していない。
