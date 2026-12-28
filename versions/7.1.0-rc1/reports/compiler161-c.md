# compiler161 系統C 報告（例／チュートリアル／FAQ）

beta2保守モード。「より良くなる方向」で、既存examples（最小例・
必須用途3件・font-metrics・explicit-points・compose・round-O・小
文字・約物・等幅数字・全角かな・結合記号・空白類・追加面・矢印・
ギリシャ文字・数学演算子・括弧類・通貨記号・キリル文字・ヘブライ
文字・アラビア文字・デーヴァナーガリー文字・タイ文字・ハングル音
節・ジョージア文字・アルメニア文字・エチオピア文字・ルーン文字・
モンゴル文字・チベット文字・ラーオ文字・クメール文字・ミャンマー
文字）と重複しない新規例を1件追加した。版番号・仕様・診断コード・
受理範囲・生成意味論は変更していない（7.1.0-beta2のまま）。GA・
凍結・完了宣言ではない。本体コード（`truesharp.py`、
`diag_catalog.py`、`cli_config.py`、`outline_input.py`等）は系統
Cでは未編集（`setup.py` は `EXAMPLES` 一覧への追随のみ）。push・
ZIP・統合回帰・統合報告はしていない。

## 新規例

- `examples/sinhala-letters.tsharp`＋
  `examples/outline-sinhala.json`（シンハラ文字 `ක`／`ඛ`／`ග`／
  `ඞ`／`ච`／`න`／`ම`＋`space`。実演多角形で字形ではなく、`ක` は
  カウンター付きの胴と2本の脚で上端1740、`ඛ` は細いカウンターと
  ベースラインまで届く右縦棒（左部は y = 280 止まり）で上端1580、
  `ග` は下端380で吊り下がり、`ඞ` は上バー・右縦棒・下バー、`ච` 
  は基部バーの上の歯と分離した上バー、`න` は3本の縦棒で中央だけ 
  y = −400 まで下り、`ම` は上バーとベースラインへの斜め画。送り
  幅は7種とも1200（`ම` は lsb／rsb 200／230 と非対称）、`space` 
  512）。

## 実測して文書化した挙動（CLI実行＋読み戻し）

- 警告なしで生成（1568バイト、exit 0）。グリフ順 
  `['.notdef', 'uni0D9A', 'uni0D9B', 'uni0D9C', 'uni0D9E', 'uni0DA0', 'uni0DB1', 'uni0DB8', 'space']`、
  cmap Format 4（3,1）／12（3,10）の両方が U+0020 とシンハラ7件
  （U+0D9A／U+0D9B／U+0D9C／U+0D9E／U+0DA0／U+0DB1／U+0DB8）の8
  件をバインド。外接矩形は `ක` (200, 0, 1000, 1740)、`ඛ` (200, 0
  , 1000, 1580)、`ග` (200, 380, 1000, 1580)、`ඞ` (200, 0, 1000, 
  1580)、`ච` (200, 0, 1000, 1580)、`න` (200, −400, 1000, 1580)、
  `ම` (200, 0, 970, 1580)、命令長はグリフ順に26／26／14／14／26／
  14／14バイト、`hmtx` は7文字とも (1200, 200)、`space` (512, 0)、
  `head` 矩形 (100, −400, 1000, 1740)（xMin は `.notdef` 由来）、
  `hhea` ascent／descent 1740／−400・`advanceWidthMax` 1200、
  `OS/2` typo 1740／−400、win 1740／400、sxHeight／sCapHeight 0、
  `ulUnicodeRange` 0x00000001／0／0／0、`ulCodePageRange` 0／0、
  GSUB／GPOS／GDEF／COLR／CPAL なし、全体チェックサム 
  `0xB1B0AFBA`。

- al-lakuna 結合字・前置母音・母音記号の配置は行われない。7文字
  は各自のコードポイントへ入るだけで GSUB／GPOS／GDEF が無く、
  al-lakuna `්`（U+0DCA）での子音の結合、ZWJ 付き結合字 `ක්‍ෂ`（
  kssa）／`ත්‍ර`（rakaransaya）／`ක්‍ර`／`ක්‍ය`（yansaya）／
  `ර්‍ක`（repaya）の形成、前置母音記号 kombuva `ෙ`／diga kombuva
  `ේ`／kombu deka `ෛ` と二部構成の kombuva haa aela-pilla `ො` の
  並べ替え、上下・周囲の母音記号の配置、anusvaraya `ං`／
  visargaya `ඃ`／candrabindu `ඁ` の適用はこのフォントでは行われ
  ない。他の形は別々に入り、`ක`／`ඛ`／独立母音 ayanna `අ`／
  aayanna `ආ`／aeyanna `ඇ`／iyanna `ඉ`／uyanna `උ`／eyanna `එ`／
  oyanna `ඔ`／母音記号 aela-pilla `ා`／ketti aeda-pilla `ැ`／
  ketti is-pilla `ි`／diga is-pilla `ී`／ketti paa-pilla `ු`／
  diga paa-pilla `ූ`／gaetta-pilla `ෘ`／kombuva `ෙ`／diga 
  kombuva `ේ`／kombu deka `ෛ`／kombuva haa aela-pilla `ො`／
  kombuva haa diga aela-pilla `ෝ`／kombuva haa gayanukitta `ෞ`／
  gayanukitta `ෟ`／anusvaraya `ං`／visargaya `ඃ`／candrabindu 
  `ඁ`／al-lakuna `්`／lith 数字ゼロ `෦`／kunddaliya `෴` の29件並
  記はそれぞれのコードポイントへ入る。文字列をグリフ名に書いても
  入らず、`කා`／`කි`／`කී`／`කු`／`කූ`／`කෙ`／`කේ`／`කෛ`／`කො`／
  `කෝ`／`කෞ`／`කැ`／`කෑ`／`කෘ`／`කං`／`කඃ`／`ක්`／`ක්ක`／ZWJ 付
  き結合字 `ක්‍ක`／`ක්‍ෂ`／`ත්‍ර`／`ක්‍ර`／`ක්‍ය`／`ර්‍ක`／
  `ර්‍ය`／ZWJ 付き文字列（U+0D9A U+200D U+0DD2）／`කෟ`／`කෲ` は 
  `_0D9A_0DCF` 等の死にグリフ。部品は別々に入り、文字列名は部品
  の隣で死んだまま共存する。

- 名前の罠は両方向。文字・書体名・裸の転写・Unicode 名由来66件（
  `sinhalaka`〜`ambabayanna`）、母音・記号名48件（`aelapilla`〜
  `halant`）、数字・通貨・uni名19件（`sinhaladigitzero`〜
  `uni0DF4`、`rupee` 含む）は全て死にグリフで cmap は空。死に名
  前 `rupee` は字面 `ක` と共存する。一方 `a`／`e`／`i`／`o`／`u`
  は ASCII へ入り、字面の独立母音 `අ`／`එ`／`ඉ`／`ඔ`／`උ` と共存
  して cmap に U+0061 と U+0D85 等が並ぶ。数字名 `zero`〜`nine` 
  は U+0030〜U+0039 へ入り lith 数字ではなく、`period`／`comma`／
  `hyphen`／`asterisk`／`bar`／`slash`／`bracketleft`／
  `bracketright`／`parenleft`／`parenright`／`backslash`／
  `ellipsis`／`colon` は U+002E／U+002C／U+002D／U+002A／U+007C／
  U+002F／U+005B／U+005D／U+0028／U+0029／U+005C／U+2026／U+003A
  へ入る（`period` と字面 `෴`、`zero` と字面 `෦` は共存）。通貨
  名のうち `cent` だけは死なず U+00A2 へ入りシンハラのセントでは
  なく、字面 `ක` と共存して cmap に U+00A2 と U+0D9A が並ぶ。字
  面だけがシンハラ文字へ入り post 名は `uni0D9A` 等。
  `glyph("uni0D9A")` と字面 `ක` の両宣言は post 名衝突で `TH050`、
  死に名前 `sinhalaka` は `ක` と共存。接尾辞付き字面 `ක.alt`／
  `ක.mark`／`ක.half`／`ක.blws`／`ක.abvs`／`ක.pstf`／`ක.pres`／
  `ම.alt` は入らず post 名は `_0D9A.alt` 等で、`ක.alt` は字面 
  `ක` と共存。同じ字面の二重宣言は `TH050`。

- ブロックの残りも字面で入る。シンハラ文字ブロック U+0D80〜
  U+0DFF の128件全て（未割り当ての隙間も含む）は `uniXXXX` の 
  post 名で入る（U+0D80〜U+0DBF、U+0DC0〜U+0DFF の2回に分けて実
  測）。送り幅は自動では付かず、`ක`／母音記号 ketti is-pilla `ි`／
  ketti paa-pilla `ු`／aela-pilla `ා`／前置母音 kombuva `ෙ`／
  al-lakuna `්`／anusvaraya `ං`／lith 数字ゼロ `෦`／kunddaliya 
  `෴`／ketti aeda-pilla `ැ` を `metrics` なしで幅800・lsb 150 の
  輪郭で宣言すると全て送り幅1100で、結合する母音記号・al-lakuna・
  anusvaraya にもカテゴリ由来の送り幅0は付かない。U+200B（ZWSP）／
  U+200C／U+200D は字面で入るが `zwsp`／`zwnj`／`zwj` は入らない。

- `OS/2` 範囲ビットの分離実測: `ක` 単独で `ulUnicodeRange`／
  `ulCodePageRange` とも0（母音記号 ketti is-pilla・al-lakuna・
  kunddaliya・lith 数字ゼロ・anusvaraya 単独でも0／0）、`space` 
  単独で範囲ビット 0x1 とコードページ0、ラテン `A` 単独で 0x1 と
  コードページ 0x20000001。範囲ビットは `space` 由来で、シンハラ
  文字のコードページビットは立たない。

- `metrics` 全省略でも生成され、非対称な `ම`（lsb／rsb 200／230）
  だけ送り幅が1200から1170へ落ちる。`ම` の送り幅4096は `TH202`、
  700は `TH201`＋`TH202` でどちらも生成される。

- アンカーは形依存。`Baseline` は `ක`／`ඛ`／`ඞ`／`ච`／`න`／`ම` 
  で可（`Contour[0].Extremes.Bottom` の代替可。左部280止まりの 
  `ඛ`、中央 −400 の `න` でも可）、下端380の `ග` は `TH004`。
  `CapHeight` は上端1740が `head.yMax` の `ක` だけ可（
  `Extremes.Top` の代替可、`sCapHeight` は0のまま）、上端1580の
  他は `TH004`。`XHeight`／`Descender` は7種全て `TH004`（
  `Descender` は −400 の `න` でも）。`HorizontalBar.Middle` は 
  `න`／`ම` で可（`Extremes.Bottom` の代替可）、`ක`／`ඛ`／`ග` は 
  `TH068`、`ඞ`／`ච` は `TH004`。`VerticalPair.Leftmost` は7種全
  てで可で `Extremes.Left` の代替にもなる。例では全輪郭を 
  `Extremes` の Left／Bottom／Top で拘束した。

## 同期先

- `examples/sinhala-letters.tsharp`（新規、実測挙動をヘッダーに
  記載）

- `examples/outline-sinhala.json`（新規）

- `examples/README.md`（一覧に2行追加）

- `docs/examples.md`（一覧に2行＋
  `sinhala-letters.tsharp と outline-sinhala.json` 節を 
  `truesharp.toml.example` 節の前に追加）

- `docs/tutorial.md`（次節番号 2.35「シンハラ文字: al-lakuna の
  結合字・前置母音は行われない」を第3節の前に追加）

- `docs/faq.md`（「シンハラ文字（`ක`／`ක්‍ෂ`／`කි`）で詰まる」を
  複合グリフ節の前に追加）

- `MANIFEST.in`（examples 2件追加）

- `setup.py`（`EXAMPLES` に2件追加）

- `test_compiler161_examples_c.py`（新規）

- `reports/compiler161-c.md`（本報告）

機械照合: `examples/` 実ファイル72件＝`setup.py` `EXAMPLES` 71件
＋`README.md`＝`MANIFEST.in` の examples 項目72件で一致。確認時
点で生成物（`.ttf` 等）は `examples/` に残っていない。

## テスト

- `test_compiler161_examples_c.py` を単独実行し **133/133 PASS**
  （exit 0）。内訳: 例の生成・読み戻し14件、`metrics` 省略・送り
  幅警告3件、死に名前3バッチ＋単独文字・数字名・約物名・`cent`・
  共存8件の罠15件、衝突・共存・接尾辞・二重宣言6件、形別バインド・
  文字列名・部品共存12件、ブロック2件＋送り幅自動付与なし1件＋
  ZWSP等2件、範囲ビット分離8件、アンカー挿入42件、アンカー代替22
  件、機械照合2件＋文書言及4件。

- 関連既存テスト `test_compiler160_examples_c.py` も再実行し **
  135/135 PASS**（exit 0）。系統Cの変更による失敗は確認されてい
  ない。

## 未検証範囲

- 実シェーパでの al-lakuna 結合字（ZWJ 有無とも）、rakaransaya／
  yansaya／repaya、前置母音記号の並べ替えと二部構成母音記号、母
  音記号の配置、anusvaraya／visargaya／candrabindu、フォールバッ
  クは未検証。

- ラスタライザでの描画は未検証。

- 統合回帰・push・ZIP・統合報告は系統Cの範囲外で未実施。
