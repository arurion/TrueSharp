# compiler145 系統C 報告（例／チュートリアル／FAQ）

beta2保守モード。能動的FAIL掘りはせず、既存examples
（最小例・必須用途3件・font-metrics・explicit-points・
compose・round-O・小文字・約物・等幅数字・全角かな・
結合記号・空白類・追加面・矢印・ギリシャ文字・
数学演算子・括弧類）と重複しない新規例を1件追加した。
版番号は上げていない（7.1.0-beta2のまま）。
GA・凍結・完了宣言ではない。コード本体には触っていない
（`diag_catalog.py`／`truesharp.py`／`cli_config.py`／
`outline_input.py` は未編集）。

## 新規例

- `examples/currency-symbols.tsharp`＋
  `examples/outline-currency.json`
  （通貨記号 `dollar`／`cent`／`sterling`／`currency`／
  `yen`／`Euro`＋`space`。実演多角形で、`dollar`／`cent`
  は縦棒の第2輪郭が y = −100〜1500 と本体の上下へ
  はみ出し、`currency` は y = 200〜1200 に浮いた
  八角形リング、`sterling`／`yen`／`Euro` は上端1400で
  ベースラインに乗る。送り幅は `Euro` 1250
  （lsb／rsb 150／300 と非対称）以外1100、`space` 512）。

## 実測して文書化した挙動（CLI実行＋読み戻し）

- 警告なしで生成（1496バイト、exit 0）。グリフ順
  `['.notdef', 'dollar', 'cent', 'sterling', 'currency',
  'yen', 'Euro', 'space']`、cmap Format 4（3,1）／
  12（3,10）の両方が U+0020／U+0024／U+00A2／U+00A3／
  U+00A4／U+00A5／U+20AC の7件をバインド。外接矩形は
  `dollar` (250, −100, 850, 1500)、`cent`
  (300, −100, 800, 1500)、`sterling` (200, 0, 900, 1400)、
  `currency` (200, 200, 900, 1200)、`yen`
  (200, 0, 900, 1400)、`Euro` (150, 0, 950, 1400)、
  命令長は `dollar`／`cent`／`currency` 26バイト・他
  14バイト、`hmtx` は (1100, 250)／(1100, 300)／
  (1100, 200)／(1100, 200)／(1100, 200)／(1250, 150)／
  `space` (512, 0)、`head` 矩形 (100, −100, 950, 1500)、
  `hhea` ascent／descent 1500／−100・
  `advanceWidthMax` 1250（`Euro` 由来）、`OS/2` typo
  1500／−100、win 1500／100、sxHeight／sCapHeight 0、
  `ulUnicodeRange` 0x00000003／0／0／0、
  `ulCodePageRange` 0x20000001／0、
  GSUB／GPOS／GDEF／COLR／CPAL なし、全体チェックサム
  `0xB1B0AFBA`。
- 名前が罠。直感的な `pound` と `euro` は cmap に
  入らない死にグリフで、`sterling`／`Euro` の隣に
  共存する。正解は `sterling` と大文字始まりの `Euro`。
  字面 `$`／`£`／`€`／`¥` と名前の両宣言は `TH040`。
  `Dollar`／`uni20AC` と接尾辞付き5名も入らない。
- 他の通貨名は混在する。`*Sign` 形8件と `won`／
  `rupee`／`ruble`／`bitcoin`／`peso`／`IndianRupee`／
  `indianrupee` は入らず、`florin` U+0192／`franc`
  U+20A3／`lira` U+20A4／`peseta` U+20A7／`dong`
  U+20AB は入って `shekel` は入らない。字面は常に入り、
  `$`／`¢`／`£`／`¤`／`¥` は字面が post 名、`€` は
  `uni20AC`。全角字面5件は U+FF04／U+FFE0／U+FFE1／
  U+FFE5／U+FFE6、新しい通貨字面7件（`₩`／`₹`／`₽`／
  `₿`／`₺`／`₴`／`₸`）は U+20A9／U+20B9／U+20BD／
  U+20BF／U+20BA／U+20B4／U+20B8 で入る。英語名が
  入らない通貨は実測範囲では字面が唯一の経路。
- 範囲ビット分離実測: `dollar` 単独で
  `ulUnicodeRange` 0x1 とコードページ 0x20000001 全体、
  `cent` 単独で 0x2 とコードページ 0x1、`Euro` 単独では
  どちらも0。U+20AC はどちらの値にも寄与しない。
- `metrics` 全省略で非対称な `Euro` だけ1250→1100へ
  落ち、他は再現される。`Euro` 送り幅4096は `TH202`、
  650は `TH201`＋`TH202` でどちらも生成される。
- アンカーは形で選ぶ。`Baseline` は縦棒が y = −100
  まで伸びる `dollar`／`cent` でも可（本体下辺が
  y = 0）で、`sterling`／`yen`／`Euro` と合わせて5種で
  `Contour[0].Extremes.Bottom` の代替可。浮いた
  `currency` は `TH004`。`CapHeight` は縦棒上端1500が
  `head.yMax` の `dollar`／`cent` だけ可で他は
  `TH004`、それでも `sCapHeight` は0のまま。
  `HorizontalBar.Middle` は横棒1本の `sterling` と
  横棒2本の `yen` で可（代替可）、`dollar`／`Euro` は
  候補が一意でなく `TH067`、`currency` は `TH004`
  （横棒2本でも `yen` と `Euro` で違う）。
  `VerticalPair.Leftmost` は `dollar` で可（代替可）、
  `Euro` は `TH067`、`currency` は `TH068`。
  `Descender`／`XHeight` は `sterling` で `TH004`。

未検証と明記したもの: 実シェーパでの金額表記・
右から左への横書きでの配置・フォールバックと、
ラスタライザでの描画。

## 文書・梱包同期

- `examples/README.md`（表2行）、`docs/examples.md`
  （一覧2行＋専用節）、`docs/tutorial.md`（第2.19節を
  新設）、`docs/faq.md`（「通貨記号（`sterling`／
  `Euro`）で詰まる」を新設）へ実測挙動のみ同期した。
- `MANIFEST.in` と `setup.py` の `EXAMPLES` へ2件を
  追随し、機械照合で examples/ 実ファイル40件＝
  MANIFEST.in 40件、setup.py 39件（README.md を除く
  全件）と一致する形にした（テスト内の照合2件で固定。
  実行時に並行作業の生成物 `examples/hello.ttf` が
  残っているとこの2件だけ不一致になるため、統合時に
  生成物が無い状態で再確認すること）。

## テスト

- 新規 `test_compiler145_examples_c.py` **72件**
  （例の実行・読み戻し、metrics省略／送り幅変形、
  字面重複 `TH040` 4形、死に名前・`*Sign`・接尾辞・
  共存、旧AGL名、字面・全角・新通貨字面、範囲ビット
  分離3形、セレクタ受理／`TH004`／`TH067`／`TH068`、
  代替形、文書同期4件、梱包追随2件を固定）。
  初回実行は並行生成物 `examples/hello.ttf` の残存で
  機械照合2件のみ不一致の70/72だった。生成物
  （968バイト、再生成可能な出力）を作業場外へ退避して
  再実行し、**72/72 PASS** を確認した。統合時に
  同生成物が再び残っている場合は機械照合2件が
  不一致になるため、生成物が無い状態で確認すること。

## 編集範囲

`examples/currency-symbols.tsharp`、
`examples/outline-currency.json`、`examples/README.md`、
`docs/examples.md`、`docs/tutorial.md`、`docs/faq.md`、
`MANIFEST.in`、`setup.py`、
`test_compiler145_examples_c.py`、本報告のみ。
コード本体・版番号は不変。統合回帰全体・ZIP・pushは
していない。
