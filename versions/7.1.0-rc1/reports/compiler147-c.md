# compiler147 系統C 報告（例／チュートリアル／FAQ）

beta2保守モード。能動的FAIL掘りはせず、既存examples
（最小例・必須用途3件・font-metrics・explicit-points・
compose・round-O・小文字・約物・等幅数字・全角かな・
結合記号・空白類・追加面・矢印・ギリシャ文字・
数学演算子・括弧類・通貨記号・キリル文字）と重複
しない新規例を1件追加した。版番号は上げていない
（7.1.0-beta2のまま）。GA・凍結・完了宣言ではない。
コード本体には触っていない（`diag_catalog.py`／
`truesharp.py`／`cli_config.py`／`outline_input.py`
は未編集）。

## 新規例

- `examples/hebrew-letters.tsharp`＋
  `examples/outline-hebrew.json`
  （ヘブライ文字の字面 `א`／`ב`／`ה`／`ל`／`מ`／`ם`／
  `ן`＋`space`。実演多角形で、`א` は斜めの十字、`ב` は
  上辺バー・右縦棒・下辺バー、`ה` は上辺バーと右縦棒に
  分離した左脚、`ל` は y = 1750 まで届く鉤形、`מ` は
  カウンター付きの閉じた箱、`ם`（語末形メム）はやや
  狭い閉じた箱、`ן`（語末形ヌン）は上辺バーから
  y = −650 まで下りる縦棒。送り幅は `ב` 1150
  （lsb／rsb 200／250 と非対称）以外1100、`space` 512）。

## 実測して文書化した挙動（CLI実行＋読み戻し）

- 警告なしで生成（1536バイト、exit 0）。グリフ順
  `['.notdef', 'uni05D0', 'uni05D1', 'uni05D4',
  'uni05DC', 'uni05DE', 'uni05DD', 'uni05DF', 'space']`、
  cmap Format 4（3,1）／12（3,10）の両方が U+0020／
  U+05D0／U+05D1／U+05D4／U+05DC／U+05DD／U+05DE／
  U+05DF の8件をバインド。外接矩形は `א`
  (100, 0, 1000, 1400)、`ב` (200, 0, 900, 1400)、`ה`
  (150, 0, 950, 1400)、`ל` (300, 0, 800, 1750)、`מ`
  (150, 0, 950, 1400)、`ם` (200, 0, 900, 1400)、`ן`
  (350, −650, 750, 1400)、命令長はグリフ順に
  14／14／26／14／26／26／14バイト、`hmtx` は
  (1100, 100)／(1150, 200)／(1100, 150)／(1100, 300)／
  (1100, 150)／(1100, 200)／(1100, 350)／`space`
  (512, 0)、`head` 矩形 (100, −650, 1000, 1750)、
  `hhea` ascent／descent 1750／−650・
  `advanceWidthMax` 1150（`ב` 由来）、`OS/2` typo
  1750／−650、win 1750／650、sxHeight／sCapHeight 0、
  `ulUnicodeRange` 0x00000001／0／0／0、
  `ulCodePageRange` 0／0、
  GSUB／GPOS／GDEF／COLR／CPAL なし、全体チェックサム
  `0xB1B0AFBA`。
- 語末形は別グリフ。`מ`／`ם`、`כ`／`ך`、`נ`／`ן`、
  `פ`／`ף`、`צ`／`ץ` の5対は各自のコードポイントへ
  入り、GSUB が無いため選択はテキスト側の
  コードポイントで決まる。
- 入る転写名がない。`alef`〜`tav` の転写名22件、
  `kaf-final` 等と `kaffinal` 等の語末形名12件、
  `uni05D0`／`uni05D1`／`u05D0`／`uni05DA`／`uni05DD`
  は全て死にグリフで cmap は空。字面だけが入り post 名は
  `uni05xx`。`glyph("uni05D0")` と字面 `א` の両宣言は
  post 名衝突で `TH050`、死に名前 `alef` は `א` と共存。
  接尾辞付き字面 `א.alt`／`ב.small` は入らず post 名
  `_05D0.alt`／`_05D1.small` で、`א.alt` は `א` と共存。
  同じ字面の二重宣言は `TH050`。
- 近い綴り2つは別の場所へ入る。`aleph` はアレフ記号 ℵ
  （U+2135）、`tau` はギリシャ小文字 τ（U+03C4）で、
  `beth` 等の残り20件は入らない。
- ブロックの残りも字面で入る。語末形を含む全27文字、
  ニクード U+05B0〜U+05BD の14件、約物6件、表示形
  U+FB20〜U+FB4F の標本44件が `uni05xx`／`uniFBxx`
  post 名で入る。
- 範囲ビット分離実測: ヘブライ `א` 単独で
  `ulUnicodeRange`・コードページとも0、`space` 単独で
  0x1 とコードページ0、ラテン `A` 単独で 0x1 と
  コードページ 0x20000001。範囲ビットは `space`
  由来で、ヘブライのコードページビットは立たない。
- `metrics` 全省略で非対称な `ב` だけ1150→1100へ
  落ち、他は再現される。`ב` 送り幅4096は `TH202`、
  650は `TH201`＋`TH202` でどちらも生成される。
- アンカーは形で選ぶ。`Baseline` は `א`／`ב`／`ה`／
  `ל`／`מ`／`ם` で可（6種とも
  `Contour[0].Extremes.Bottom` の代替可）で、縦棒が
  y = 0 に辺を持たず −650 まで通過する `ן` は `TH004`。
  `CapHeight` は上端1750が `head.yMax` の `ל` だけ可
  （`Contour[0].Extremes.Top` の代替可）で、上端1400の
  他は `TH004`、それでも `sCapHeight` は0のまま。
  `XHeight`／`Descender` は7種全て `TH004`
  （`Descender` は −650 の `ן` でも）。
  `HorizontalBar.Middle` は7種とも不可で、`א`／`ב`／
  `ל` は `TH004`、`ה`／`מ`／`ם`／`ן` は `TH068`。
  `VerticalPair.Leftmost` は `ב`／`ה`／`ל`／`מ`／`ם`／
  `ן` で可、`א` は `TH004`。`Contour[0].Extremes.Left`
  の代替は `ב`／`ל`／`מ`／`ם`／`ן` で可だが、`ה` は
  分離した左脚が未拘束になり `TH002`。

未検証と明記したもの: 実シェーパでの右横書きの組版・
語末形の選択・ニクードの配置・フォールバックと、
ラスタライザでの描画。

## 文書・梱包同期

- `examples/README.md`（表2行）、`docs/examples.md`
  （一覧2行＋専用節）、`docs/tutorial.md`（第2.21節を
  新設）、`docs/faq.md`（「ヘブライ文字（`א`／`ם`／
  `ן`）で詰まる」を新設）へ実測挙動のみ同期した。
- `MANIFEST.in` と `setup.py` の `EXAMPLES` へ2件を
  追随し、機械照合で examples/ 実ファイル44件＝
  MANIFEST.in 44件、setup.py 43件（README.md を除く
  全件）と一致する形にした（テスト内の照合2件で固定。
  実行中に並行作業の生成物 `examples/hello.ttf`
  （968バイト）が残っていたため作業場外
  `/tmp/hello-parallel-147.ttf` へ退避した。統合時に
  生成物が再び残っている場合は機械照合2件が不一致に
  なるため、生成物が無い状態で確認すること）。

## テスト

- 新規 `test_compiler147_examples_c.py` **95件**
  （例の実行・読み戻し、metrics省略／送り幅変形、
  転写名・語末形名・uni名の死に名前3バッチ、
  `aleph`／`tau` の別バインド、`uni05D0`＋字面
  `TH050`、`alef`／接尾辞の共存、二重宣言 `TH050`、
  語末形5対、ブロック残り4バッチ、範囲ビット分離
  3形、セレクタ受理／`TH004`／`TH068`、代替形と
  `ה` の `TH002`、文書同期4件、梱包追随2件を固定）。
  実行し、**95/95 PASS** を確認した。

## 編集範囲

`examples/hebrew-letters.tsharp`、
`examples/outline-hebrew.json`、`examples/README.md`、
`docs/examples.md`、`docs/tutorial.md`、`docs/faq.md`、
`MANIFEST.in`、`setup.py`、
`test_compiler147_examples_c.py`、本報告のみ。
コード本体・版番号は不変。統合回帰全体・ZIP・pushは
していない。
