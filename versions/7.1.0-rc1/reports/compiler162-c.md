# compiler162 系統C 報告（例／チュートリアル／FAQ）

beta2保守モード。「より良くなる方向」で、既存examples（最小例・
必須用途3件・font-metrics・explicit-points・compose・round-O・小
文字・約物・等幅数字・全角かな・結合記号・空白類・追加面・矢印・
ギリシャ文字・数学演算子・括弧類・通貨記号・キリル文字・ヘブライ
文字・アラビア文字・デーヴァナーガリー文字・タイ文字・ハングル音
節・ジョージア文字・アルメニア文字・エチオピア文字・ルーン文字・
モンゴル文字・チベット文字・ラーオ文字・クメール文字・ミャンマー
文字・シンハラ文字）と重複しない新規例を1件追加した。版番号・仕
様・診断コード・受理範囲・生成意味論は変更していない（7.1.0-
beta2のまま）。GA・凍結・完了宣言ではない。本体コード
（`truesharp.py`、`diag_catalog.py`、`cli_config.py`、
`outline_input.py`等）は系統Cでは未編集（`setup.py` は
`EXAMPLES` 一覧への追随のみ）。push・ZIP・統合回帰・統合報告は
していない。

## 新規例

- `examples/malayalam-letters.tsharp`＋
  `examples/outline-malayalam.json`（マラヤーラム文字 `ക`／`ഖ`／
  `ഗ`／`ങ`／`ച`／`ന`／`മ`＋`space`。実演多角形で字形ではなく、
  `ക` はカウンター付きの胴と2本の脚で上端1740、`ഖ` は細いカウン
  ターとベースラインまで届く右縦棒（左部は y = 280 止まり）で上端
  1580、`ഗ` は下端380で吊り下がり、`ങ` は上バー・右縦棒・下
  バー、`ച` は基部バーの上の歯と分離した上バー、`ന` は3本の縦棒
  で中央だけ y = −400 まで下り、`മ` は上バーとベースラインへの斜
  め画。送り幅は7種とも1200（`മ` は lsb／rsb 200／230 と非対
  称）、`space` 512）。

## 実測して文書化した挙動（CLI実行＋読み戻し）

- 警告なしで生成（1548バイト、exit 0）。グリフ順
  `['.notdef', 'uni0D15', 'uni0D16', 'uni0D17', 'uni0D19', 'uni0D1A', 'uni0D28', 'uni0D2E', 'space']`、
  cmap Format 4（3,1）／12（3,10）の両方が U+0020 とマラヤーラム
  7件（U+0D15／U+0D16／U+0D17／U+0D19／U+0D1A／U+0D28／U+0D2E）
  の8件をバインド。外接矩形は `ക` (200, 0, 1000, 1740)、`ഖ`
  (200, 0, 1000, 1580)、`ഗ` (200, 380, 1000, 1580)、`ങ` (200,
  0, 1000, 1580)、`ച` (200, 0, 1000, 1580)、`ന` (200, −400,
  1000, 1580)、`മ` (200, 0, 970, 1580)、命令長はグリフ順に26／
  26／14／14／26／14／14バイト、`hmtx` は7文字とも (1200, 200)、
  `space` (512, 0)、`head` 矩形 (100, −400, 1000, 1740)（xMin
  は `.notdef` 由来）、`hhea` ascent／descent 1740／−400・
  `advanceWidthMax` 1200、`OS/2` typo 1740／−400、win 1740／
  400、sxHeight／sCapHeight 0、`ulUnicodeRange` 0x00000001／0／
  0／0、`ulCodePageRange` 0／0、GSUB／GPOS／GDEF／COLR／CPAL な
  し、全体チェックサム `0xB1B0AFBA`。

- chandrakkala の結合字・chillu 形成・dot reph・前置母音・母音記
  号の配置は行われない。7文字は各自のコードポイントへ入るだけで
  GSUB／GPOS／GDEF が無く、virama（chandrakkala）`്`（U+0D4D）
  での子音の結合、子音+virama+ZWJ からの chillu 形成（`ന്‍`／
  `ര്‍`／`ല്‍`／`ള്‍`／`ണ്‍`／`ക്‍`）と原子 chillu 文字の扱い、
  dot reph `ൎ`（U+0D4E）の処理、前置母音記号 e `െ`／ee `േ`／
  ai `ൈ` と二部構成の o `ൊ`／oo `ോ`／au `ൌ` の並べ替え、上下・
  周囲の母音記号の配置、anusvara `ം`／visarga `ഃ`／candrabindu
  `ഁ` の適用はこのフォントでは行われない。他の形は別々に入り、
  `ക`／`ഖ`／独立母音 a `അ`／aa `ആ`／i `ഇ`／u `ഉ`／e `എ`／o
  `ഒ`／母音記号 aa `ാ`／i `ി`／ii `ീ`／u `ു`／uu `ൂ`／vocalic r
  `ൃ`／e `െ`／ee `േ`／ai `ൈ`／o `ൊ`／oo `ോ`／au `ൌ`／au length
  mark `ൗ`／anusvara `ം`／visarga `ഃ`／candrabindu `ഁ`／virama
  `്`／dot reph `ൎ`／chillu n `ൻ`／chillu rr `ർ`／chillu l `ൽ`／
  chillu ll `ൾ`／chillu k `ൿ`／数字ゼロ `൦`／date mark `൹`／
  fraction one half `൴`／para `൏` の35件並記はそれぞれのコード
  ポイントへ入る。文字列をグリフ名に書いても入らず、`കാ`／`കി`／
  `കീ`／`കു`／`കൂ`／`കൃ`／`കെ`／`കേ`／`കൈ`／`കൊ`／`കോ`／
  `കൌ`／`ക`+au length mark／`കം`／`കഃ`／`ക്`／`ക്ക`／`ക്ഷ`／
  `ങ്ക`／`മ്പ`／`ന്റ`／ZWJ 付き chillu 文字列 `ന്‍`／`ര്‍`／`ല്‍`／
  `ള്‍`／`ണ്‍`／`ക്‍`／`ര്‍ക`／dot reph+`ക` `ൎക`／`ക`+ZWJ+`ി` は
  `_0D15_0D3E` 等の死にグリフ。部品は別々に入り、文字列名は部品
  （と原子 chillu `ൻ`）の隣で死んだまま共存する。

- 名前の罠は両方向。文字・書体名・裸の転写・Unicode 名由来54件
  （`malayalamka`〜`ttta`）、母音・記号・chillu 名48件
  （`aasign`〜`datemark`）、数字・分数・通貨・uni 名25件
  （`malayalamdigitzero`〜`uni0D79`、`rupee`／`indianrupee` 含
  む）は全て死にグリフで cmap は空。死に名前 `rupee` は字面 `ക`
  と共存する。一方 `a`／`e`／`i`／`o`／`u` は ASCII へ入り、字
  面の独立母音 `അ`／`എ`／`ഇ`／`ഒ`／`ഉ` と共存して cmap に
  U+0061 と U+0D05 等が並ぶ。数字名 `zero`〜`nine` は U+0030〜
  U+0039 へ入りマラヤーラム数字ではなく、`period`／`comma`／
  `hyphen`／`asterisk`／`bar`／`slash`／`bracketleft`／
  `bracketright`／`parenleft`／`parenright`／`backslash`／
  `ellipsis`／`colon` は U+002E／U+002C／U+002D／U+002A／U+007C／
  U+002F／U+005B／U+005D／U+0028／U+0029／U+005C／U+2026／U+003A
  へ入る（`period` と字面 `൹`、`zero` と字面 `൦` は共存）。通貨
  名のうち `cent` だけは死なず U+00A2 へ入りマラヤーラムのセント
  ではなく、字面 `ക` と共存して cmap に U+00A2 と U+0D15 が並
  ぶ。分数名 `onequarter`／`onehalf`／`threequarters`／
  `oneeighth`／`fraction` も死なず U+00BC／U+00BD／U+00BE／
  U+215B／U+2044 へ入りマラヤーラムの分数ではなく、`onequarter`
  と字面 `൳`、`onehalf` と字面 `൴`、`threequarters` と字面 `൵`
  は共存する。字面だけがマラヤーラム文字へ入り post 名は
  `uni0D15` 等。`glyph("uni0D15")` と字面 `ക` の両宣言は post 名
  衝突で `TH050`、死に名前 `malayalamka` は `ക` と共存。接尾辞
  付き字面 `ക.alt`／`ക.mark`／`ക.half`／`ക.blws`／`ക.abvs`／
  `ക.pstf`／`ക.pres`／`മ.alt` は入らず post 名は `_0D15.alt`
  等で、`ക.alt` は字面 `ക` と共存。同じ字面の二重宣言は
  `TH050`。

- ブロックの残りも字面で入る。マラヤーラム文字ブロック U+0D00〜
  U+0D7F の128件全て（未割り当ての隙間も含む）は `uniXXXX` の
  post 名で入る（U+0D00〜U+0D3F、U+0D40〜U+0D7F の2回に分けて実
  測）。送り幅は自動では付かず、`ക`／母音記号 i `ി`／u `ു`／間隔
  のある aa `ാ`／前置母音 e `െ`／virama `്`／anusvara `ം`／数字
  ゼロ `൦`／date mark `൹`／chillu n `ൻ` を `metrics` なしで幅
  800・lsb 150 の輪郭で宣言すると全て送り幅1100で、結合する母音
  記号・virama・anusvara にもカテゴリ由来の送り幅0は付かない。
  U+200B（ZWSP）／U+200C／U+200D は字面で入るが `zwsp`／`zwnj`／
  `zwj` は入らない。

- `OS/2` 範囲ビットの分離実測: `ക` 単独で `ulUnicodeRange`／
  `ulCodePageRange` とも0（母音記号 i・virama・date mark・数字ゼ
  ロ・anusvara・chillu n・dot reph 単独でも0／0）、`space` 単独
  で範囲ビット 0x1 とコードページ0、ラテン `A` 単独で 0x1 とコー
  ドページ 0x20000001。範囲ビットは `space` 由来で、マラヤーラム
  文字のコードページビットは立たない。

- `metrics` 全省略でも生成され、非対称な `മ`（lsb／rsb 200／
  230）だけ送り幅が1200から1170へ落ちる。`മ` の送り幅4096は
  `TH202`、700は `TH201`＋`TH202` でどちらも生成される。

- アンカーは形依存。`Baseline` は `ക`／`ഖ`／`ങ`／`ച`／`ന`／`മ`
  で可（`Contour[0].Extremes.Bottom` の代替可。左部280止まりの
  `ഖ`、中央 −400 の `ന` でも可）、下端380の `ഗ` は `TH004`。
  `CapHeight` は上端1740が `head.yMax` の `ക` だけ可
  （`Extremes.Top` の代替可、`sCapHeight` は0のまま）、上端1580
  の他は `TH004`。`XHeight`／`Descender` は7種全て `TH004`
  （`Descender` は −400 の `ന` でも）。`HorizontalBar.Middle`
  は `ന`／`മ` で可（`Extremes.Bottom` の代替可）、`ക`／`ഖ`／`ഗ`
  は `TH068`、`ങ`／`ച` は `TH004`。`VerticalPair.Leftmost` は7
  種全てで可で `Extremes.Left` の代替にもなる。例では全輪郭を
  `Extremes` の Left／Bottom／Top で拘束した。

## 同期先

- `examples/malayalam-letters.tsharp`（新規、実測挙動をヘッダー
  に記載）

- `examples/outline-malayalam.json`（新規）

- `examples/README.md`（一覧に2行追加）

- `docs/examples.md`（一覧に2行＋
  `malayalam-letters.tsharp と outline-malayalam.json` 節を
  `truesharp.toml.example` 節の前に追加）

- `docs/tutorial.md`（次節番号 2.36「マラヤーラム文字:
  chandrakkala の結合字・chillu は行われない」を第3節の前に追
  加）

- `docs/faq.md`（「マラヤーラム文字（`ക`／`ന്‍`／`കി`）で詰ま
  る」を複合グリフ節の前に追加）

- `MANIFEST.in`（examples 2件追加）

- `setup.py`（`EXAMPLES` に2件追加）

- `test_compiler162_examples_c.py`（新規）

- `reports/compiler162-c.md`（本報告）

機械照合: `examples/` 実ファイル74件＝`setup.py` `EXAMPLES` 73
件＋`README.md`＝`MANIFEST.in` の examples 項目74件で一致。確認
時点で生成物（`.ttf` 等）は `examples/` に残っていない。

## テスト

- `test_compiler162_examples_c.py` を単独実行し **139/139 PASS**
  （exit 0）。内訳: 例の生成・読み戻し14件、`metrics` 省略・送り
  幅警告3件、死に名前3バッチ＋単独文字・数字名・約物名・`cent`・
  分数名・共存11件の罠19件、衝突・共存・接尾辞・二重宣言6件、形
  別バインド・文字列名・部品共存12件、ブロック2件＋送り幅自動付
  与なし1件＋ZWSP等2件、範囲ビット分離10件、アンカー挿入42件、
  アンカー代替22件、機械照合2件＋文書言及4件。

- 関連既存テスト `test_compiler161_examples_c.py` も再実行し
  **133/133 PASS**（exit 0）。系統Cの変更による失敗は確認されて
  いない。

## 未検証範囲

- 実シェーパでの chandrakkala の結合字、ZWJ 付き chillu 形成と
  原子 chillu、dot reph、前置母音記号の並べ替えと二部構成母音記
  号、母音記号の配置、anusvara／visarga／candrabindu、フォール
  バックは未検証。

- ラスタライザでの描画は未検証。

- 統合回帰・push・ZIP・統合報告は系統Cの範囲外で未実施。
