# compiler159 系統C 報告（例／チュートリアル／FAQ）

beta2保守モード。「より良くなる方向」で、既存examples
（最小例・必須用途3件・font-metrics・explicit-points・
compose・round-O・小文字・約物・等幅数字・全角かな・
結合記号・空白類・追加面・矢印・ギリシャ文字・
数学演算子・括弧類・通貨記号・キリル文字・
ヘブライ文字・アラビア文字・デーヴァナーガリー文字・
タイ文字・ハングル音節・ジョージア文字・
アルメニア文字・エチオピア文字・ルーン文字・
モンゴル文字・チベット文字・ラーオ文字）と重複しない
新規例を1件追加した。版番号・仕様・診断コード・
受理範囲・生成意味論は変更していない（7.1.0-beta2の
まま）。GA・凍結・完了宣言ではない。本体コード
（`truesharp.py`、`diag_catalog.py`、`cli_config.py`、
`outline_input.py` 等）は系統Cでは未編集（`setup.py`
は `EXAMPLES` 一覧への追随のみ）。push・ZIP・統合
回帰・統合報告はしていない。

## 新規例

- `examples/khmer-letters.tsharp`＋
  `examples/outline-khmer.json`
  （クメール文字 `ក`／`ខ`／`គ`／`ង`／`ច`／`ន`／`ម`
  ＋`space`。実演多角形で字形ではなく、`ក` は
  カウンター付きの胴と2本の脚で上端1720、`ខ` は
  細いカウンターとベースラインまで届く右縦棒
  （左部は y = 260 止まり）で上端1560、`គ` は下端
  360で吊り下がり、`ង` は上バー・右縦棒・下バー、
  `ច` は基部バーの上の歯と分離した上バー、`ន` は
  3本の縦棒で中央だけ y = −420 まで下り、`ម` は
  上バーとベースラインへの斜め画。送り幅は7種とも
  1200（`ម` は lsb／rsb 200／240 と非対称）、
  `space` 512）。

## 実測して文書化した挙動（CLI実行＋読み戻し）

- 警告なしで生成（1552バイト、exit 0）。グリフ順
  `['.notdef', 'uni1780', 'uni1781', 'uni1782',
  'uni1784', 'uni1785', 'uni1793', 'uni1798', 'space']`、
  cmap Format 4（3,1）／12（3,10）の両方が U+0020 と
  クメール7件（U+1780／U+1781／U+1782／U+1784／
  U+1785／U+1793／U+1798）の8件をバインド。
  外接矩形は `ក` (200, 0, 1000, 1720)、`ខ` (200, 0,
  1000, 1560)、`គ` (200, 360, 1000, 1560)、`ង`
  (200, 0, 1000, 1560)、`ច` (200, 0, 1000, 1560)、
  `ន` (200, −420, 1000, 1560)、`ម` (200, 0, 960,
  1560)、命令長はグリフ順に26／26／14／14／26／14／
  14バイト、`hmtx` は7文字とも (1200, 200)、`space`
  (512, 0)、`head` 矩形 (100, −420, 1000, 1720)
  （xMin は `.notdef` 由来）、`hhea` ascent／descent
  1720／−420・`advanceWidthMax` 1200、`OS/2` typo
  1720／−420、win 1720／420、sxHeight／sCapHeight
  0、`ulUnicodeRange` 0x00000001／0／0／0、
  `ulCodePageRange` 0／0、GSUB／GPOS／GDEF／COLR／
  CPAL なし、全体チェックサム `0xB1B0AFBA`。
- 下接字（coeng）の結合、母音記号の配置は行われない。
  7文字は各自のコードポイントへ入るだけで
  GSUB／GPOS／GDEF が無く、coeng `្`（U+17D2）＋
  後続子音の下接形化、上下・周囲の母音記号の配置、
  前置母音記号の並べ替え、音域転換記号
  muusikatoan／triisap、robat、消音記号
  toandakhiat の適用、lek too での語の反復、ZWSP
  での単語区切りはこのフォントでは行われない。他の
  形は別々に入り、`ក`／`ខ`／文字 qa `អ`／母音記号
  aa `ា`／i `ិ`／ii `ី`／u `ុ`／uu `ូ`／e `េ`／
  ae `ែ`／ai `ៃ`／oo `ោ`／au `ៅ`／nikahit `ំ`／
  reahmuk `ះ`／muusikatoan `៉`／triisap `៊`／
  bantoc `់`／robat `៌`／toandakhiat `៍`／coeng
  `្`／khan `។`／camnuc pii kuuh `៖`／lek too
  `ៗ`／リエル記号 `៛`／数字ゼロ `០`／固有母音
  aq `឴`／aa `឵` の28件並記はそれぞれの
  コードポイントへ入る。文字列をグリフ名に書いても
  入らず、`កា`／`កិ`／`កី`／`កុ`／`កេ`／`កែ`／
  `កៃ`／`កោ`／`កៅ`／`កំ`／`កះ`／`ក៉`／`ក៊`／
  `ក់`／`ក៌`／`ក៍`／`ក្ក`／`ក្ខ`／`ក្ម`／`ក្រ`／
  `ក្ល`／`ក្វ`／`ក្ស`／`ក្កា`／`ក្កិ`／`គេ`／ZWJ
  付き文字列（U+1780 U+200D U+17B7）／`ក្កំ` は
  `_1780_17B6` 等の死にグリフ。部品は別々に入り、
  文字列名は部品の隣で死んだまま共存する。
- 名前の罠は両方向。文字・書体名・裸の転写44件
  （`khmerka`〜`khmugo`）、母音・記号名43件
  （`vowelsignaa`〜`inherentaa`）、数字・通貨・uni名
  20件（`khmerdigitzero`〜`uni17E0`、`riel` 含む）は
  全て死にグリフで cmap は空。リエル記号は字面 `៛`
  （U+17DB）でだけ届き、死に名前 `riel` と共存する。
  一方 `a`／`e`／`i`／`o`／`u` は ASCII へ入り、
  `a` と字面 `ា`、`o` と字面 `អ` は共存して cmap に
  U+0061 と U+17B6、U+006F と U+17A2 が並ぶ。数字名
  `zero`〜`nine` は U+0030〜U+0039 へ入りクメール
  数字ではなく、`period`／`comma`／`hyphen`／
  `asterisk`／`bar`／`slash`／`bracketleft`／
  `bracketright`／`parenleft`／`parenright`／
  `backslash`／`ellipsis`／`colon` は U+002E／
  U+002C／U+002D／U+002A／U+007C／U+002F／U+005B／
  U+005D／U+0028／U+0029／U+005C／U+2026／U+003A へ
  入る（`period` と字面 `។`、`colon` と字面 `៖`、
  `zero` と字面 `០` は共存）。字面だけがクメール
  文字へ入り post 名は `uni1780` 等。
  `glyph("uni1780")` と字面 `ក` の両宣言は post 名
  衝突で `TH050`、死に名前 `khmerka` は `ក` と共存。
  接尾辞付き字面 `ក.alt`／`ក.mark`／`ក.sub`／
  `ក.blwf`／`ក.pstf`／`ក.vert`／`ម.alt` は入らず
  post 名は `_1780.alt` 等で、`ក.alt` は字面 `ក` と
  共存。同じ字面の二重宣言は `TH050`。
- ブロックの残りも字面で入る。クメール文字ブロックの
  割り当て済み114件（U+1780〜U+17DD、U+17E0〜U+17E9、
  lek attak 記号 U+17F0〜U+17F9）は `uniXXXX` の
  post 名で入る。割り当て有無は検査されず、
  未割り当ての隙間 U+17DE／U+17DF／U+17EA〜U+17EF／
  U+17FA〜U+17FF も字面で入るため、バインドは
  割り当て済みの証拠にならない。送り幅は自動では
  付かず、`ក`／母音記号 i `ិ`／u `ុ`／bantoc `់`／
  aa `ា`／前置母音 e `េ`／coeng `្`／数字ゼロ `០`
  を `metrics` なしで幅800・lsb 150 の輪郭で宣言
  すると全て送り幅1100で、結合する母音記号・
  bantoc・coeng にもカテゴリ由来の送り幅0は付かない。
  U+200B（ZWSP）／U+200C／U+200D は字面で入るが
  `zwsp`／`zwnj`／`zwj` は入らない。
- `OS/2` 範囲ビットの分離実測: `ក` 単独で
  `ulUnicodeRange`／`ulCodePageRange` とも0
  （母音記号 i・coeng・khan・数字ゼロ・リエル記号
  単独でも0／0）、`space` 単独で範囲ビット 0x1 と
  コードページ0、ラテン `A` 単独で 0x1 と
  コードページ 0x20000001。範囲ビットは `space`
  由来で、クメール文字のコードページビットは立たない。
- `metrics` 全省略でも生成され、非対称な `ម`
  （lsb／rsb 200／240）だけ送り幅が1200から1160へ
  落ちる。`ម` の送り幅4096は `TH202`、700は
  `TH201`＋`TH202` でどちらも生成される。
- アンカーは形依存。`Baseline` は `ក`／`ខ`／`ង`／
  `ច`／`ន`／`ម` で可（`Contour[0].Extremes.Bottom`
  の代替可。左部260止まりの `ខ`、中央 −420 の `ន`
  でも可）、下端360の `គ` は `TH004`。`CapHeight`
  は上端1720が `head.yMax` の `ក` だけ可
  （`Extremes.Top` の代替可、`sCapHeight` は0の
  まま）、上端1560の他は `TH004`。`XHeight`／
  `Descender` は7種全て `TH004`（`Descender` は
  −420 の `ន` でも）。`HorizontalBar.Middle` は
  `ខ`／`ន`／`ម` で可（`Extremes.Bottom` の代替可）、
  `ក`／`គ` は `TH068`、`ង`／`ច` は `TH004`。
  `VerticalPair.Leftmost` は7種全てで可で
  `Extremes.Left` の代替にもなる。例では全輪郭を
  `Extremes` の Left／Bottom／Top で拘束した。

## 同期先

- `examples/khmer-letters.tsharp`（新規、実測挙動を
  ヘッダーに記載）
- `examples/outline-khmer.json`（新規）
- `examples/README.md`（一覧に2行追加）
- `docs/examples.md`（一覧に2行＋
  `khmer-letters.tsharp と outline-khmer.json` 節を
  `truesharp.toml.example` 節の前に追加）
- `docs/tutorial.md`（次節番号 2.33
  「クメール文字: 下接字（coeng）の結合は行われない」を
  第3節の前に追加）
- `docs/faq.md`（「クメール文字（`ក`／`ក្ក`／`កិ`）で
  詰まる」を複合グリフ節の前に追加）
- `MANIFEST.in`（examples 2件追加）
- `setup.py`（`EXAMPLES` に2件追加）
- `test_compiler159_examples_c.py`（新規）
- `reports/compiler159-c.md`（本報告）

機械照合: `examples/` 実ファイル68件＝`setup.py`
`EXAMPLES` 67件＋`README.md`＝`MANIFEST.in` の
examples 項目68件で一致。確認時点で生成物
（`.ttf` 等）は `examples/` に残っていない。

## テスト

- `test_compiler159_examples_c.py` を単独実行し
  **128/128 PASS**（exit 0）。
  内訳: 例の生成・読み戻し14件、`metrics` 省略・
  送り幅警告3件、死に名前3バッチ＋単独文字・数字名・
  約物名・共存6件の罠12件、衝突・共存・接尾辞・
  二重宣言5件、形別バインド・文字列名・部品共存
  9件、ブロック残り3件＋未割り当て隙間1件＋送り幅
  自動付与なし1件＋ZWSP等2件、範囲ビット分離8件、
  アンカー挿入42件、アンカー代替22件、機械照合2件＋
  文書言及4件。

## 未検証範囲

- 実シェーパでの coeng 下接結合、母音記号の配置と
  前置母音の並べ替え、音域転換記号、robat、消音
  記号、lek too の反復、ZWSP での単語区切り、
  フォールバックは未検証。
- ラスタライザでの描画は未検証。
- 統合回帰・push・ZIP・統合報告は系統Cの範囲外で
  未実施。
