# compiler142 系統C 報告（例／チュートリアル／FAQ）

beta2保守モード。能動的FAIL掘りはせず、既存examples
（最小例・必須用途3件・font-metrics・explicit-points・
compose・round-O・小文字・約物・等幅数字・全角かな・
結合記号・空白類・追加面・矢印）と重複しない新規例を
1件追加した。版番号は上げていない（7.1.0-beta2のまま）。
GA・凍結・完了宣言ではない。コード本体には触って
いない。

## 新規例

- `examples/greek-letters.tsharp`＋
  `examples/outline-greek.json`
  （ギリシャ文字 `Alpha`／`Delta`／`Omega`／`alpha`／
  `omega`／`mu`／`sigma`／`sigma1`＋`space`。実演
  多角形、大文字インク y = 0〜1400、小文字
  y = 0〜1000、`mu`／`sigma1` は y = -400 まで下降、
  送り幅は `Alpha` 1700（lsb／rsb 200／300 と非対称）／
  `Delta`・`Omega` 1600／`alpha` 1200／`omega` 1400／
  `mu`・`sigma`・`sigma1` 1300／`space` 512）。

## 実測して文書化した挙動（CLI実行＋読み戻し）

- 警告なしで生成（1708バイト）。グリフ順
  `['.notdef', 'Alpha', 'Delta', 'Omega', 'alpha',
  'omega', 'mu', 'sigma', 'sigma1', 'space']`、cmap
  Format 4（3,1）／12（3,10）の両方が U+0020／
  U+00B5／U+0391／U+03B1／U+03C2／U+03C3／U+03C9／
  U+2126／U+2206 の9件をバインド。外接矩形は大文字
  (200, 0, 1400, 1400)、`alpha` (200, 0, 1000, 1000)、
  `omega` (200, 0, 1200, 1000)、`mu`／`sigma1`
  (200, -400, 1100, 1000)、`sigma` (200, 0, 1100, 1000)、
  命令長は `Alpha` 34／`Delta` 28／`Omega` 34／
  `alpha` 20／`omega` 24／`mu` 24／`sigma` 20／
  `sigma1` 14バイト、`hmtx` は (1700, 200)／
  (1600, 200)／(1600, 200)／(1200, 200)／(1400, 200)／
  (1300, 200)×3／`space` (512, 0)、`head` 矩形
  (100, -400, 1400, 1400)、`hhea` ascent／descent
  1400／-400・`advanceWidthMax` 1700、`OS/2` typo
  1400／-400、win 1400／400、sxHeight／sCapHeight 0、
  `ulUnicodeRange` 0x00000003／0／0／0、
  `ulCodePageRange` 1／0、GSUB／GPOS／GDEF／COLR／
  CPAL なし、全体チェックサム `0xB1B0AFBA`。
- 名前の罠が核。`Alpha`（U+0391）／`alpha`（U+03B1）／
  `omega`（U+03C9）／`sigma`（U+03C3）／`sigma1`
  （U+03C2）はギリシャブロックへ入るが、`Delta` は
  U+2206（INCREMENT）、`Omega` は U+2126（OHM SIGN）、
  `mu` は U+00B5（MICRO SIGN）で、cmap に U+0394／
  U+03A9／U+03BC が一切ない。字面 Δ／Ω／μ はその
  欠けた側へ `uni0394`／`uni03A9`／`uni03BC` で入り、
  名前側と警告なしで共存する（6グリフ）。名前と字面が
  一致する Α＋`Alpha`、ς＋`sigma1` の両宣言は `TH040`。
- `ohm`／`micro`／`finalsigma`／`uni0394`／`uni03A9`／
  `uni03BC`／`Delta1`／`alphaacute` は警告なしで
  生成されても cmap に入らず、`uni03A9` は `Omega` の
  隣で死にグリフとして共存する。他のギリシャ名で
  実測した18名（`Beta`〜`Psi`、`beta`〜`psi` の一部）は
  ギリシャブロックへ入り、トノス名 `alphatonos`
  （U+03AC）／`Alphatonos`（U+0386）／`omegatonos`
  （U+03CE）と `theta1`（U+03D1）／`phi1`（U+03D5）／
  `partialdiff`（U+2202）も入る。
- 範囲ビットはギリシャ文字由来ではない。
  `alpha`／`omega`／`sigma` だけでは
  `ulUnicodeRange` 0／0／0／0・`ulCodePageRange` 0／0、
  `space`＋`alpha` で 0x1 ビット、`mu` 単独で 0x2
  ビットとコードページ1が立つ（分離実測）。
- `metrics` 全省略で非対称な `Alpha` だけ1700→1600へ
  落ち、他は再現される。`Alpha` 送り幅4096は `TH202`、
  1200は `TH201`＋`TH202` でどちらも生成される。
- アンカーは形で選ぶ。平らな上端の `Alpha`／`Omega` は
  `CapHeight`、点の頂点の `Delta` と上端 y = 1000 の
  `alpha` では `CapHeight` が `TH004`、`XHeight`／
  `Descender` セレクタ自体がなくどちらも `TH004`、
  `mu` は `Baseline`＋`Extremes.Bottom`、y = 0 に
  水平辺の無い `sigma1` では `Baseline` が `TH004`。

未検証と明記したもの: 実シェーパでのギリシャ本文の
整形・語末シグマの扱い・U+2126／U+00B5 の正規化・
フォールバックとラスタライザでの描画。

## 文書・梱包同期

- `examples/README.md`（表2行）、`docs/examples.md`
  （一覧2行＋専用節）、`docs/tutorial.md`（第2.16節を
  新設）、`docs/faq.md`（「ギリシャ文字（Δ／Ω／μ）で
  詰まる」を新設）へ実測挙動のみ同期した。
- `MANIFEST.in` と `setup.py` の `EXAMPLES` へ2件を
  追随し、機械照合で examples/ 実ファイル34件＝
  MANIFEST.in 34件、setup.py 33件（README.md を除く
  全件）と一致を確認した。

## テスト

- 新規 `test_compiler142_examples_c.py` **41/41 PASS**
  （例の実行・読み戻し、U+0394／U+03A9／U+03BC の
  不在、metrics省略／送り幅変形、字面バインド／共存／
  `TH040` 2形、死に名前／他のギリシャ名／トノス／
  記号変種、範囲ビット分離3形、セレクタ `TH004` 5形、
  文書同期4件、梱包追随2件を固定）。

## 編集範囲

`examples/greek-letters.tsharp`、
`examples/outline-greek.json`、`examples/README.md`、
`docs/examples.md`、`docs/tutorial.md`、`docs/faq.md`、
`MANIFEST.in`、`setup.py`、
`test_compiler142_examples_c.py`、本報告のみ。
コード本体・版番号は不変。統合回帰全体・ZIP・pushは
していない。
