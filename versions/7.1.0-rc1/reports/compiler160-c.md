# compiler160 系統C 報告（例／チュートリアル／FAQ）

beta2保守モード。「より良くなる方向」で、既存examples
（最小例・必須用途3件・font-metrics・explicit-points・
compose・round-O・小文字・約物・等幅数字・全角かな・
結合記号・空白類・追加面・矢印・ギリシャ文字・
数学演算子・括弧類・通貨記号・キリル文字・
ヘブライ文字・アラビア文字・デーヴァナーガリー文字・
タイ文字・ハングル音節・ジョージア文字・
アルメニア文字・エチオピア文字・ルーン文字・
モンゴル文字・チベット文字・ラーオ文字・
クメール文字）と重複しない新規例を1件追加した。
版番号・仕様・診断コード・受理範囲・生成意味論は
変更していない（7.1.0-beta2のまま）。GA・凍結・
完了宣言ではない。本体コード（`truesharp.py`、
`diag_catalog.py`、`cli_config.py`、`outline_input.py`
等）は系統Cでは未編集（`setup.py` は `EXAMPLES`
一覧への追随のみ）。push・ZIP・統合回帰・統合報告は
していない。

## 新規例

- `examples/myanmar-letters.tsharp`＋
  `examples/outline-myanmar.json`
  （ミャンマー文字 `က`／`ခ`／`ဂ`／`င`／`စ`／`န`／`မ`
  ＋`space`。実演多角形で字形ではなく、`က` は
  カウンター付きの胴と2本の脚で上端1720、`ခ` は
  細いカウンターとベースラインまで届く右縦棒
  （左部は y = 260 止まり）で上端1560、`ဂ` は下端
  360で吊り下がり、`င` は上バー・右縦棒・下バー、
  `စ` は基部バーの上の歯と分離した上バー、`န` は
  3本の縦棒で中央だけ y = −420 まで下り、`မ` は
  上バーとベースラインへの斜め画。送り幅は7種とも
  1200（`မ` は lsb／rsb 200／240 と非対称）、
  `space` 512）。

## 実測して文書化した挙動（CLI実行＋読み戻し）

- 警告なしで生成（1552バイト、exit 0）。グリフ順
  `['.notdef', 'uni1000', 'uni1001', 'uni1002',
  'uni1004', 'uni1005', 'uni1014', 'uni1019', 'space']`、
  cmap Format 4（3,1）／12（3,10）の両方が U+0020 と
  ミャンマー7件（U+1000／U+1001／U+1002／U+1004／
  U+1005／U+1014／U+1019）の8件をバインド。
  外接矩形は `က` (200, 0, 1000, 1720)、`ခ` (200, 0,
  1000, 1560)、`ဂ` (200, 360, 1000, 1560)、`င`
  (200, 0, 1000, 1560)、`စ` (200, 0, 1000, 1560)、
  `န` (200, −420, 1000, 1560)、`မ` (200, 0, 960,
  1560)、命令長はグリフ順に26／26／14／14／26／14／
  14バイト、`hmtx` は7文字とも (1200, 200)、`space`
  (512, 0)、`head` 矩形 (100, −420, 1000, 1720)
  （xMin は `.notdef` 由来）、`hhea` ascent／descent
  1720／−420・`advanceWidthMax` 1200、`OS/2` typo
  1720／−420、win 1720／420、sxHeight／sCapHeight
  0、`ulUnicodeRange` 0x00000001／0／0／0、
  `ulCodePageRange` 0／0、GSUB／GPOS／GDEF／COLR／
  CPAL なし、全体チェックサム `0xB1B0AFBA`。
- kinzi・重ね・medial・母音記号の配置は行われない。
  7文字は各自のコードポイントへ入るだけで
  GSUB／GPOS／GDEF が無く、`င`＋asat `်`（U+103A）＋
  virama `္`（U+1039）の kinzi 化、virama での子音の
  重ね、asat での末子音消去、medial ya `ျ`／ra `ြ`／
  wa `ွ`／ha `ှ` の付着、上下・周囲の母音記号の
  配置、前置母音記号 e `ေ` の並べ替え、anusvara
  `ံ`／dot below `့`／visarga `း` の適用、ZWSP での
  単語区切りはこのフォントでは行われない。他の形は
  別々に入り、`က`／`ခ`／独立母音 a `အ`／i `ဣ`／
  u `ဥ`／e `ဧ`／o `ဩ`／母音記号 tall aa `ါ`／aa
  `ာ`／i `ိ`／ii `ီ`／u `ု`／uu `ူ`／e `ေ`／ai `ဲ`／
  anusvara `ံ`／dot below `့`／visarga `း`／virama
  `္`／asat `်`／medial ya `ျ`／ra `ြ`／wa `ွ`／ha
  `ှ`／great sa `ဿ`／数字ゼロ `၀`／little section
  `၊`／section `။`／aforementioned `၎`／genitive
  `၏` の30件並記はそれぞれのコードポイントへ入る。
  文字列をグリフ名に書いても入らず、`ကာ`／`ကိ`／
  `ကီ`／`ကု`／`ကေ`／`ကဲ`／`ကံ`／`က့`／`ကား`／
  `က်`／`ကျ`／`ကြ`／`ကွ`／`ကှ`／`ကြွ`／`ကြှ`／
  `ကျာ`／`ကြာ`／`ကော`／`ကော်`／kinzi の `င်္က`／
  `င်္`／重ねの `က္က`／`က္`／`မ္မ`／ZWJ 付き文字列
  （U+1000 U+200D U+102D）／`ကျော်`／`ဿာ` は
  `_1000_102C` 等の死にグリフ。部品は別々に入り、
  文字列名は部品の隣で死んだまま共存する。
- 名前の罠は両方向。文字・書体名・裸の転写53件
  （`myanmarka`〜`greatsa`）、母音・記号名38件
  （`vowelsigntallaa`〜`hathi`、`section` を除く）、
  数字・通貨・uni名18件（`myanmardigitzero`〜
  `uni104B`、`kyat` 含む）は全て死にグリフで cmap は
  空。死に名前 `kyat` は字面 `က` と共存する。一方
  `a`／`e`／`i`／`o`／`u` は ASCII へ入り、字面の
  独立母音 `အ`／`ဧ`／`ဣ`／`ဩ`／`ဥ` と共存して
  cmap に U+0061 と U+1021 等が並ぶ。数字名
  `zero`〜`nine` は U+0030〜U+0039 へ入りミャンマー
  数字ではなく、`period`／`comma`／`hyphen`／
  `asterisk`／`bar`／`slash`／`bracketleft`／
  `bracketright`／`parenleft`／`parenright`／
  `backslash`／`ellipsis`／`colon` は U+002E／
  U+002C／U+002D／U+002A／U+007C／U+002F／U+005B／
  U+005D／U+0028／U+0029／U+005C／U+2026／U+003A へ
  入る（`period` と字面 `။`、`comma` と字面 `၊`、
  `zero` と字面 `၀` は共存）。記号名のうち
  `section` だけは死なず U+00A7 へ入り section `။`
  （U+104B）ではなく、字面 `။` と共存して cmap に
  U+00A7 と U+104B が並ぶ。字面だけがミャンマー文字
  へ入り post 名は `uni1000` 等。
  `glyph("uni1000")` と字面 `က` の両宣言は post 名
  衝突で `TH050`、死に名前 `myanmarka` は `က` と
  共存。接尾辞付き字面 `က.alt`／`က.mark`／`က.sub`／
  `က.blwf`／`က.pstf`／`က.vert`／`က.abvm`／`မ.alt`
  は入らず post 名は `_1000.alt` 等で、`က.alt` は
  字面 `က` と共存。同じ字面の二重宣言は `TH050`。
- ブロックの残りも字面で入る。ミャンマー文字
  ブロック U+1000〜U+109F の160件全て（未割り当ての
  隙間なし）は `uniXXXX` の post 名で入る
  （U+1000〜U+103F、U+1040〜U+107F、U+1080〜U+109F
  の3回に分けて実測）。送り幅は自動では付かず、
  `က`／母音記号 i `ိ`／u `ု`／dot below `့`／aa
  `ာ`／前置母音 e `ေ`／virama `္`／asat `်`／
  medial ya `ျ`／数字ゼロ `၀` を `metrics` なしで
  幅800・lsb 150 の輪郭で宣言すると全て送り幅1100
  で、結合する母音記号・dot below・virama・asat・
  medial ya にもカテゴリ由来の送り幅0は付かない。
  U+200B（ZWSP）／U+200C／U+200D は字面で入るが
  `zwsp`／`zwnj`／`zwj` は入らない。
- `OS/2` 範囲ビットの分離実測: `က` 単独で
  `ulUnicodeRange`／`ulCodePageRange` とも0
  （母音記号 i・virama・section `။`・数字ゼロ・
  shan exclamation `႟` 単独でも0／0）、`space`
  単独で範囲ビット 0x1 とコードページ0、ラテン `A`
  単独で 0x1 とコードページ 0x20000001。範囲ビットは
  `space` 由来で、ミャンマー文字のコードページ
  ビットは立たない。
- `metrics` 全省略でも生成され、非対称な `မ`
  （lsb／rsb 200／240）だけ送り幅が1200から1160へ
  落ちる。`မ` の送り幅4096は `TH202`、700は
  `TH201`＋`TH202` でどちらも生成される。
- アンカーは形依存。`Baseline` は `က`／`ခ`／`င`／
  `စ`／`န`／`မ` で可（`Contour[0].Extremes.Bottom`
  の代替可。左部260止まりの `ခ`、中央 −420 の `န`
  でも可）、下端360の `ဂ` は `TH004`。`CapHeight`
  は上端1720が `head.yMax` の `က` だけ可
  （`Extremes.Top` の代替可、`sCapHeight` は0の
  まま）、上端1560の他は `TH004`。`XHeight`／
  `Descender` は7種全て `TH004`（`Descender` は
  −420 の `န` でも）。`HorizontalBar.Middle` は
  `န`／`မ` で可（`Extremes.Bottom` の代替可）、
  `က`／`ခ`／`ဂ` は `TH068`、`င`／`စ` は `TH004`。
  `VerticalPair.Leftmost` は7種全てで可で
  `Extremes.Left` の代替にもなる。例では全輪郭を
  `Extremes` の Left／Bottom／Top で拘束した。

## 同期先

- `examples/myanmar-letters.tsharp`（新規、実測挙動を
  ヘッダーに記載）
- `examples/outline-myanmar.json`（新規）
- `examples/README.md`（一覧に2行追加）
- `docs/examples.md`（一覧に2行＋
  `myanmar-letters.tsharp と outline-myanmar.json` 節を
  `truesharp.toml.example` 節の前に追加）
- `docs/tutorial.md`（次節番号 2.34
  「ミャンマー文字: kinzi・重ね・medial は行われない」を
  第3節の前に追加）
- `docs/faq.md`（「ミャンマー文字（`က`／`င်္က`／
  `ကိ`）で詰まる」を複合グリフ節の前に追加）
- `MANIFEST.in`（examples 2件追加）
- `setup.py`（`EXAMPLES` に2件追加）
- `test_compiler160_examples_c.py`（新規）
- `reports/compiler160-c.md`（本報告）

機械照合: `examples/` 実ファイル70件＝`setup.py`
`EXAMPLES` 69件＋`README.md`＝`MANIFEST.in` の
examples 項目70件で一致。確認時点で生成物
（`.ttf` 等）は `examples/` に残っていない。

## テスト

- `test_compiler160_examples_c.py` を単独実行し
  **135/135 PASS**（exit 0、再実行でも同値）。
  内訳: 例の生成・読み戻し14件、`metrics` 省略・
  送り幅警告3件、死に名前3バッチ＋単独文字・数字名・
  約物名・`section`・共存9件の罠17件、衝突・共存・
  接尾辞・二重宣言6件、形別バインド・文字列名・
  部品共存12件、ブロック3件＋送り幅自動付与なし1件＋
  ZWSP等2件、範囲ビット分離8件、アンカー挿入42件、
  アンカー代替22件、機械照合2件＋文書言及4件。
- 関連既存テスト `test_compiler159_examples_c.py` は
  並行系統の作業中に一度 95/128 となったが、再実行で
  **128/128 PASS**（exit 0）。系統Cの変更による
  失敗は確認されていない。

## 未検証範囲

- 実シェーパでの kinzi、virama の重ね、asat の
  末子音、medial の付着、母音記号の配置と前置母音の
  並べ替え、anusvara／dot below／visarga、ZWSP での
  単語区切り、フォールバックは未検証。
- ラスタライザでの描画は未検証。
- 統合回帰・push・ZIP・統合報告は系統Cの範囲外で
  未実施。
