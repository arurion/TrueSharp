# examples/ の説明

同梱の使用例ファイルの索引です。すべて作業場ルートから
実行できます（インストール済みなら `python3 truesharp.py` を
`truesharp` に読み替え）。手順の解説は
[`tutorial.md`](tutorial.md)、オプションの詳細は
[`cli-reference.md`](cli-reference.md) を参照してください。
TrueSharp 7.1.0（正式版、2026-12-30宣言）。対応範囲内で既知 FAIL はなく、範囲外は診断で安全に止まります。主張は証拠の範囲内です。対応範囲は現行の単一 `glyf`／CLI／Standalone UPEM 2048 に限定し、新機能は追加しません。
完成後の保守はベストエフォートであり、不具合修正中心です。次期版の約束はありません。制限は
[`../LIMITATIONS.md`](../LIMITATIONS.md) を参照してください。

必須用途3つ（1. チューリング完全で遊ぶ、2. ヒンティングを
楽にする、3. 既存フォントを改造する）に対応する実例として、
`turing-sieve.trs`、`hint-ppem.tsharp`、
`modify-capitals.tsharp` を用意しています。以下の実行例は
すべて実際に CLI で実行し、終了コード 0（警告なし）と出力
フォントの読み戻し（チェックサム `0xB1B0AFBA`）を確認した
ものだけを載せています。Modify 例の入力フォントは
DejaVu Sans（`/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf`）
で確認したもので、書体が変わればセレクタ抽出の結果も
変わり得ます（下記 `modify-capitals.tsharp` の注意参照）。

## 一覧

| ファイル | 種類 | 何を示すか |
|---|---|---|
| [`../examples/hello.tsharp`](../examples/hello.tsharp) | Standalone ソース | 最小のグリフ宣言とセレクタ拘束 |
| [`../examples/standalone-H.tsharp`](../examples/standalone-H.tsharp) | Standalone ソース | 実輪郭入力と組み合わせる宣言（`H`＋`space`） |
| [`../examples/outline-H.json`](../examples/outline-H.json) | 輪郭 JSON | 仕様 1.1.2 の正規スキーマの実例 |
| [`../examples/hint-H.tsharp`](../examples/hint-H.tsharp) | Modify ソース | 既存フォントの `H` へのヒンティング追加 |
| [`../examples/compute.trs`](../examples/compute.trs) | ソース（短形拡張子） | `tape`／`fpgm` 関数／`prep`／`compute` の計算 |
| [`../examples/turing-sieve.trs`](../examples/turing-sieve.trs) | 必須用途1 | エラトステネスの篩＋計算結果によるグリフ変位 |
| [`../examples/hint-ppem.tsharp`](../examples/hint-ppem.tsharp) | 必須用途2 | `tokens`／`Width.ConstrainTo`／`when (ppem)` 帯 |
| [`../examples/modify-capitals.tsharp`](../examples/modify-capitals.tsharp) | 必須用途3 | Modify で大文字4グリフへヒンティング追加 |
| [`../examples/font-metrics.tsharp`](../examples/font-metrics.tsharp) | Standalone ソース | `metrics`／`kerning`（GPOS）／`[Render]`（gasp） |
| [`../examples/explicit-points.tsharp`](../examples/explicit-points.tsharp) | Standalone ソース | `Contour[i].Extremes`／`unsafe(RawPoints)` の明示指定 |
| [`../examples/compose-acute.tsharp`](../examples/compose-acute.tsharp) | Standalone ソース | `compose` による複合グリフと cmap バインド |
| [`../examples/outline-compose.json`](../examples/outline-compose.json) | 輪郭 JSON | `compose-acute.tsharp` の成分輪郭（`A`／`acute`／`space`） |
| [`../examples/round-O.tsharp`](../examples/round-O.tsharp) | Standalone ソース | 曲線字形のオーバーシュート／カウンターと `Extremes` 拘束 |
| [`../examples/outline-O.json`](../examples/outline-O.json) | 輪郭 JSON | `round-O.tsharp` の曲線輪郭（`O`／`space`、off-curve 頂点含む） |
| [`../examples/lowercase-i-p.tsharp`](../examples/lowercase-i-p.tsharp) | Standalone ソース | 小文字の分離輪郭（`i` の点）とディセンダー（`p`） |
| [`../examples/outline-lowercase.json`](../examples/outline-lowercase.json) | 輪郭 JSON | `lowercase-i-p.tsharp` の矩形輪郭（`i`／`p`／`space`） |
| [`../examples/punctuation.tsharp`](../examples/punctuation.tsharp) | Standalone ソース | 約物の軸アンカー（`Baseline`／`Extremes`／`HorizontalBar.Middle`） |
| [`../examples/outline-punctuation.json`](../examples/outline-punctuation.json) | 輪郭 JSON | `punctuation.tsharp` の実演輪郭（`period`／`comma`／`hyphen`／`space`） |
| [`../examples/tabular-digits.tsharp`](../examples/tabular-digits.tsharp) | Standalone ソース | 等幅ライニング数字の送り幅固定と斜め画のアンカー |
| [`../examples/outline-digits.json`](../examples/outline-digits.json) | 輪郭 JSON | `tabular-digits.tsharp` の実演輪郭（`one`／`seven`／`space`） |
| [`../examples/fullwidth-kana.tsharp`](../examples/fullwidth-kana.tsharp) | Standalone ソース | 全角かなの送り幅＝UPEM と字面名による cmap バインド |
| [`../examples/outline-kana.json`](../examples/outline-kana.json) | 輪郭 JSON | `fullwidth-kana.tsharp` の実演輪郭（`あ`／`ー`／`space`） |
| [`../examples/combining-marks.tsharp`](../examples/combining-marks.tsharp) | Standalone ソース | 結合記号の送り幅0・負の lsb・原点左のインク |
| [`../examples/outline-marks.json`](../examples/outline-marks.json) | 輪郭 JSON | `combining-marks.tsharp` の実演輪郭（`acutecomb`／`gravecomb`／`space`） |
| [`../examples/whitespace.tsharp`](../examples/whitespace.tsharp) | Standalone ソース | 空白類の送り幅（明示 `metrics`）とエスケープ名の cmap バインド |
| [`../examples/outline-whitespace.json`](../examples/outline-whitespace.json) | 輪郭 JSON | `whitespace.tsharp` の空白輪郭（全グリフ `contours: []`） |
| [`../examples/astral-plane.tsharp`](../examples/astral-plane.tsharp) | Standalone ソース | 追加面グリフ（U+20000／U+1D11E）と cmap Format 12 のみへのバインド |
| [`../examples/outline-astral.json`](../examples/outline-astral.json) | 輪郭 JSON | `astral-plane.tsharp` の実演輪郭（`𠀀`／`𝄞`／`space`） |
| [`../examples/arrows.tsharp`](../examples/arrows.tsharp) | Standalone ソース | 矢印4方向（U+2190〜U+2193）の AGL 名バインドと共通送り幅 |
| [`../examples/outline-arrows.json`](../examples/outline-arrows.json) | 輪郭 JSON | `arrows.tsharp` の実演輪郭（矢印4種／`space`） |
| [`../examples/greek-letters.tsharp`](../examples/greek-letters.tsharp) | Standalone ソース | ギリシャ文字の名前バインド（`Delta`／`Omega`／`mu` はブロック外）と字面との共存 |
| [`../examples/outline-greek.json`](../examples/outline-greek.json) | 輪郭 JSON | `greek-letters.tsharp` の実演輪郭（ギリシャ8種／`space`） |
| [`../examples/math-operators.tsharp`](../examples/math-operators.tsharp) | Standalone ソース | 数学演算子の名前バインド（`minus` は U+2212、U+002D は不在）と浮いたインクのアンカー |
| [`../examples/outline-math.json`](../examples/outline-math.json) | 輪郭 JSON | `math-operators.tsharp` の実演輪郭（演算子8種／`space`） |
| [`../examples/brackets.tsharp`](../examples/brackets.tsharp) | Standalone ソース | 括弧類の背の高いインクと形で変わる `Baseline`／`CapHeight` |
| [`../examples/outline-brackets.json`](../examples/outline-brackets.json) | 輪郭 JSON | `brackets.tsharp` の実演輪郭（括弧6種／`space`） |
| [`../examples/currency-symbols.tsharp`](../examples/currency-symbols.tsharp) | Standalone ソース | 通貨記号の名前バインド（`pound`／`euro` は死に名前、`sterling`／`Euro` が正解） |
| [`../examples/outline-currency.json`](../examples/outline-currency.json) | 輪郭 JSON | `currency-symbols.tsharp` の実演輪郭（通貨6種／`space`） |
| [`../examples/cyrillic-letters.tsharp`](../examples/cyrillic-letters.tsharp) | Standalone ソース | キリル文字の字面バインド（ASCII名は死に名前）とラテン同形字の共存 |
| [`../examples/outline-cyrillic.json`](../examples/outline-cyrillic.json) | 輪郭 JSON | `cyrillic-letters.tsharp` の実演輪郭（キリル7種／`space`） |
| [`../examples/hebrew-letters.tsharp`](../examples/hebrew-letters.tsharp) | Standalone ソース | ヘブライ文字の字面バインド（語末形は別コードポイント、`aleph` は U+2135） |
| [`../examples/outline-hebrew.json`](../examples/outline-hebrew.json) | 輪郭 JSON | `hebrew-letters.tsharp` の実演輪郭（ヘブライ7種／`space`） |
| [`../examples/arabic-letters.tsharp`](../examples/arabic-letters.tsharp) | Standalone ソース | アラビア文字の字面バインド（結合形は GSUB なしでは選ばれず、表示形は別コードポイント） |
| [`../examples/outline-arabic.json`](../examples/outline-arabic.json) | 輪郭 JSON | `arabic-letters.tsharp` の実演輪郭（アラビア7種／`space`） |
| [`../examples/devanagari-letters.tsharp`](../examples/devanagari-letters.tsharp) | Standalone ソース | デーヴァナーガリー文字の字面バインド（半形・結合字は GSUB なしでは作られず、マトラに送り幅0は自動で付かない） |
| [`../examples/outline-devanagari.json`](../examples/outline-devanagari.json) | 輪郭 JSON | `devanagari-letters.tsharp` の実演輪郭（デーヴァナーガリー7種／`space`） |
| [`../examples/thai-letters.tsharp`](../examples/thai-letters.tsharp) | Standalone ソース | タイ文字の字面バインド（上下記号・声調記号の配置は GPOS なしでは行われず、結合記号に送り幅0は自動で付かない） |
| [`../examples/outline-thai.json`](../examples/outline-thai.json) | 輪郭 JSON | `thai-letters.tsharp` の実演輪郭（タイ7種／`space`） |
| [`../examples/hangul-syllables.tsharp`](../examples/hangul-syllables.tsharp) | Standalone ソース | ハングル音節の字面バインド（字母合成・分解は行われず、全角送り幅も強制されない） |
| [`../examples/outline-hangul.json`](../examples/outline-hangul.json) | 輪郭 JSON | `hangul-syllables.tsharp` の実演輪郭（ハングル7種／`space`） |
| [`../examples/georgian-letters.tsharp`](../examples/georgian-letters.tsharp) | Standalone ソース | ジョージア文字の字面バインド（大文字・書体間変換は行われず、`fi` も入らない） |
| [`../examples/outline-georgian.json`](../examples/outline-georgian.json) | 輪郭 JSON | `georgian-letters.tsharp` の実演輪郭（ジョージア7種／`space`） |
| [`../examples/armenian-letters.tsharp`](../examples/armenian-letters.tsharp) | Standalone ソース | アルメニア文字の字面バインド（合字置換は行われず、`ayb`／`ev`／`dram` は入らない） |
| [`../examples/outline-armenian.json`](../examples/outline-armenian.json) | 輪郭 JSON | `armenian-letters.tsharp` の実演輪郭（アルメニア7種／`space`） |
| [`../examples/ethiopic-syllables.tsharp`](../examples/ethiopic-syllables.tsharp) | Standalone ソース | エチオピア文字の字面バインド（音節合成・分解は行われず、`ha`／`wordspace`／`birr` は入らない） |
| [`../examples/outline-ethiopic.json`](../examples/outline-ethiopic.json) | 輪郭 JSON | `ethiopic-syllables.tsharp` の実演輪郭（エチオピア7種／`space`） |
| [`../examples/runic-letters.tsharp`](../examples/runic-letters.tsharp) | Standalone ソース | ルーン文字の字面バインド（結合ルーン合成は行われず、`fehu` は入らず `thorn`／`eth` はラテン側へ入る） |
| [`../examples/outline-runic.json`](../examples/outline-runic.json) | 輪郭 JSON | `runic-letters.tsharp` の実演輪郭（ルーン7種／`space`） |
| [`../examples/mongolian-letters.tsharp`](../examples/mongolian-letters.tsharp) | Standalone ソース | モンゴル文字の字面バインド（文脈形・FVS・母音分離子は行われず縦書きメトリクスもなく、`mongoliana` は入らず `a`／`oe`／`zero` は他所へ入る） |
| [`../examples/outline-mongolian.json`](../examples/outline-mongolian.json) | 輪郭 JSON | `mongolian-letters.tsharp` の実演輪郭（モンゴル7種／`space`） |
| [`../examples/tibetan-letters.tsharp`](../examples/tibetan-letters.tsharp) | Standalone ソース | チベット文字の字面バインド（下接字の積み重ね・母音記号配置は行われず、`tibetanka`／`ka` は入らず `a`／`zero`／`period` は他所へ入る） |
| [`../examples/outline-tibetan.json`](../examples/outline-tibetan.json) | 輪郭 JSON | `tibetan-letters.tsharp` の実演輪郭（チベット7種／`space`） |
| [`../examples/lao-letters.tsharp`](../examples/lao-letters.tsharp) | Standalone ソース | ラーオ文字の字面バインド（母音記号・声調記号の配置と前置母音の並べ替えは行われず、`laoko`／`ko`／`kip` は入らず `o`／`zero`／`ellipsis` は他所へ入る） |
| [`../examples/outline-lao.json`](../examples/outline-lao.json) | 輪郭 JSON | `lao-letters.tsharp` の実演輪郭（ラーオ7種／`space`） |
| [`../examples/khmer-letters.tsharp`](../examples/khmer-letters.tsharp) | Standalone ソース | クメール文字の字面バインド（下接字（coeng）の結合・母音記号の配置は行われず、`khmerka`／`ka`／`riel` は入らず `a`／`zero`／`colon` は他所へ入る） |
| [`../examples/outline-khmer.json`](../examples/outline-khmer.json) | 輪郭 JSON | `khmer-letters.tsharp` の実演輪郭（クメール7種／`space`） |
| [`../examples/myanmar-letters.tsharp`](../examples/myanmar-letters.tsharp) | Standalone ソース | ミャンマー文字の字面バインド（kinzi・virama の重ね・medial の付着・母音記号の配置は行われず、`myanmarka`／`ka`／`kyat` は入らず `a`／`zero`／`section` は他所へ入る） |
| [`../examples/outline-myanmar.json`](../examples/outline-myanmar.json) | 輪郭 JSON | `myanmar-letters.tsharp` の実演輪郭（ミャンマー7種／`space`） |
| [`../examples/sinhala-letters.tsharp`](../examples/sinhala-letters.tsharp) | Standalone ソース | シンハラ文字の字面バインド（al-lakuna の結合字・前置母音記号の並べ替え・母音記号の配置は行われず、`sinhalaka`／`ka`／`rupee` は入らず `a`／`zero`／`cent` は他所へ入る） |
| [`../examples/outline-sinhala.json`](../examples/outline-sinhala.json) | 輪郭 JSON | `sinhala-letters.tsharp` の実演輪郭（シンハラ7種／`space`） |
| [`../examples/malayalam-letters.tsharp`](../examples/malayalam-letters.tsharp) | Standalone ソース | マラヤーラム文字の字面バインド（chandrakkala の結合字・chillu 形成・dot reph・前置母音記号の並べ替え・母音記号の配置は行われず、`malayalamka`／`ka`／`rupee` は入らず `a`／`zero`／`cent`／`onehalf` は他所へ入る） |
| [`../examples/outline-malayalam.json`](../examples/outline-malayalam.json) | 輪郭 JSON | `malayalam-letters.tsharp` の実演輪郭（マラヤーラム7種／`space`） |
| [`../examples/cherokee-letters.tsharp`](../examples/cherokee-letters.tsharp) | Standalone ソース | チェロキー文字の字面バインド（大小変換・音節分解は行われず小文字は2ブロックに分かれ、`cherokeega`／`ga` は入らず `a`／`A`／`mu`／`nu`／`dollar` は他所へ入る） |
| [`../examples/outline-cherokee.json`](../examples/outline-cherokee.json) | 輪郭 JSON | `cherokee-letters.tsharp` の実演輪郭（チェロキー7種／`space`） |
| [`../examples/bengali-letters.tsharp`](../examples/bengali-letters.tsharp) | Standalone ソース | ベンガル文字の字面バインド（結合字・repha・前置母音記号・二部構成母音記号・nukta 合成は行われず、`bengalika`／`ka`／`taka` は入らず `a`／`e`／`o`／`dollar` は他所へ入る） |
| [`../examples/outline-bengali.json`](../examples/outline-bengali.json) | 輪郭 JSON | `bengali-letters.tsharp` の実演輪郭（ベンガル7種／`space`） |
| [`../examples/gujarati-letters.tsharp`](../examples/gujarati-letters.tsharp) | Standalone ソース | グジャラート文字の字面バインド（結合字・repha・前置母音記号・二部構成母音記号・nukta 列は行われず、`gujaratika`／`ka`／`rupee` は入らず `a`／`e`／`o`／`dollar` は他所へ入る） |
| [`../examples/outline-gujarati.json`](../examples/outline-gujarati.json) | 輪郭 JSON | `gujarati-letters.tsharp` の実演輪郭（グジャラート7種／`space`） |
| [`../examples/gurmukhi-letters.tsharp`](../examples/gurmukhi-letters.tsharp) | Standalone ソース | グルムキー文字の字面バインド（結合字・pairin 形・前置母音記号（sihari）・addak の重子音・tippi／bindi・nukta 列は行われず、`gurmukhika`／`ka`／`rupee` は入らず `a`／`e`／`o`／`dollar` は他所へ入る） |
| [`../examples/outline-gurmukhi.json`](../examples/outline-gurmukhi.json) | 輪郭 JSON | `gurmukhi-letters.tsharp` の実演輪郭（グルムキー7種／`space`） |
| [`../examples/oriya-letters.tsharp`](../examples/oriya-letters.tsharp) | Standalone ソース | オリヤー文字の字面バインド（結合字・下接形（phala）・前置母音記号・二部構成母音記号・candrabindu／anusvara／visarga・nukta 列は行われず、`oriyaka`／`ka`／`rupee` は入らず `a`／`e`／`o`／`onequarter`／`dollar` は他所へ入る） |
| [`../examples/outline-oriya.json`](../examples/outline-oriya.json) | 輪郭 JSON | `oriya-letters.tsharp` の実演輪郭（オリヤー7種／`space`） |
| [`../examples/tamil-letters.tsharp`](../examples/tamil-letters.tsharp) | Standalone ソース | タミル文字の字面バインド（結合字（ksha・sri）・前置母音記号・二部構成母音記号・akh 列・au length mark 列は行われず、`tamilka`／`ka`／`rupee` は入らず `a`／`e`／`o`／`numbersign`／`dollar` は他所へ入る） |
| [`../examples/outline-tamil.json`](../examples/outline-tamil.json) | 輪郭 JSON | `tamil-letters.tsharp` の実演輪郭（タミル7種／`space`） |
| [`../examples/kannada-letters.tsharp`](../examples/kannada-letters.tsharp) | Standalone ソース | カンナダ文字の字面バインド（結合字（ksha・jna・arkavattu）・母音記号の並べ替え／分解・anusvara／visarga は行われず、`kannadaka`／`ka`／`rupee` は入らず `a`／`e`／`o`／`dollar` は他所へ入る） |
| [`../examples/outline-kannada.json`](../examples/outline-kannada.json) | 輪郭 JSON | `kannada-letters.tsharp` の実演輪郭（カンナダ7種／`space`） |
| [`../examples/telugu-letters.tsharp`](../examples/telugu-letters.tsharp) | Standalone ソース | テルグ文字の字面バインド（結合字（下接形・ksha・jna）・母音記号の並べ替え／分解・anusvara／visarga は行われず、`teluguka`／`ka`／`rupee` は入らず `a`／`e`／`o`／`dollar` は他所へ入る） |
| [`../examples/outline-telugu.json`](../examples/outline-telugu.json) | 輪郭 JSON | `telugu-letters.tsharp` の実演輪郭（テルグ7種／`space`） |
| [`../examples/syriac-letters.tsharp`](../examples/syriac-letters.tsharp) | Standalone ソース | シリア文字の字面バインド（結合形の選択・lamadh-alaph 合字・母音点・硬軟点の配置は行われず、`syriacbeth`／`beth`／`pthaha` は入らず `aleph`／`a`／`dollar` は他所へ入る） |
| [`../examples/outline-syriac.json`](../examples/outline-syriac.json) | 輪郭 JSON | `syriac-letters.tsharp` の実演輪郭（シリア7種／`space`） |
| [`../examples/thaana-letters.tsharp`](../examples/thaana-letters.tsharp) | Standalone ソース | ター�ナ文字の字面バインド（fili の上下配置・sukun の配置・alifu 合成は行われず、`thaanahaa`／`haa`／`abafili`／`rufiyaa` は入らず `a`／`alpha`／`mu`／`dollar` は他所へ入る） |
| [`../examples/outline-thaana.json`](../examples/outline-thaana.json) | 輪郭 JSON | `thaana-letters.tsharp` の実演輪郭（ター�ナ7種／`space`） |
| [`../examples/nko-letters.tsharp`](../examples/nko-letters.tsharp) | Standalone ソース | ンンコ文字の字面バインド（結合形の選択・声調記号／鼻音化記号の配置は行われず、`nkoa`／`ba`／`shorthightone`／`dorome` は入らず `a`／`n`／`comma`／`franc` は他所へ入る） |
| [`../examples/outline-nko.json`](../examples/outline-nko.json) | 輪郭 JSON | `nko-letters.tsharp` の実演輪郭（ンンコ7種／`space`） |
| [`../examples/ogham-letters.tsharp`](../examples/ogham-letters.tsharp) | Standalone ソース | オガム文字の字面バインド（幹線への接続・羽根印による囲み・縦書き配置は行われず、`beith`／`spacemark`／`feathermark`／`stemline` は入らず `b`／`space`／`bracketleft`／`bar` は他所へ入る） |
| [`../examples/outline-ogham.json`](../examples/outline-ogham.json) | 輪郭 JSON | `ogham-letters.tsharp` の実演輪郭（オガム7種／`space`） |
| [`../examples/tifinagh-letters.tsharp`](../examples/tifinagh-letters.tsharp) | Standalone ソース | ティフィナグ文字の字面バインド（子音結合子による結合・区切り印の扱い・唇音化記号の配置は行われず、`ya`／`separatormark`／`consonantjoiner` は入らず `a`／`space`／`colon`／`plus` は他所へ入る） |
| [`../examples/outline-tifinagh.json`](../examples/outline-tifinagh.json) | 輪郭 JSON | `tifinagh-letters.tsharp` の実演輪郭（ティフィナグ7種／`space`） |
| [`../examples/glagolitic-letters.tsharp`](../examples/glagolitic-letters.tsharp) | Standalone ソース | グラゴル文字の字面バインド（大文字・小文字の対応付け・結合グラゴル文字の配置は行われず、`azu`／`glagolitic`／`combiningazu` は入らず `a`／`A`／`mu`／`dollar` は他所へ入る） |
| [`../examples/outline-glagolitic.json`](../examples/outline-glagolitic.json) | 輪郭 JSON | `glagolitic-letters.tsharp` の実演輪郭（グラゴル7種／`space`） |
| [`../examples/truesharp.toml.example`](../examples/truesharp.toml.example) | 設定雛形 | `truesharp.toml` の全項目コメント付き雛形 |

## hello.tsharp

```sh
python3 truesharp.py examples/hello.tsharp -o hello.ttf
```

グリフ `A` に `VerticalPair.Leftmost` と
`HorizontalBar.Middle` の拘束を付けた最小例です。
輪郭入力が無いため、生成グリフの輪郭は参照モデルの
プレースホルダであり、描画された字形ではありません。
コンパイル経路の確認用です。

## standalone-H.tsharp と outline-H.json

```sh
python3 truesharp.py examples/standalone-H.tsharp \
  --outline-json examples/outline-H.json -o H.ttf

# UPEM 2048 の既存フォントから輪郭だけ借りる形
python3 truesharp.py examples/standalone-H.tsharp \
  --outline-font /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf -o H.ttf
```

ソースはグリフ `H`（`VerticalPair.Leftmost` と `Baseline` の
拘束）と空白グリフ `space`（空宣言）を宣言します。
`outline-H.json` は `unitsPerEm: 2048` で、`H` の輪郭
（12頂点・1輪郭）と `space` の `"contours": []` を持ちます。
頂点は `x`／`y`／`onCurve` の3字段です。輪郭入力なしで
実行するとプレースホルダ輪郭になります。出力の cmap
（Format 4／12 とも）は `U+0020 → space` と `U+0048 → H`
の2件で、空白グリフも文字として引けます（名前から
コードポイントが決まる規則は下記 `compose-acute.tsharp`
と [`faq.md`](faq.md)）。`--outline-font` は
輪郭のみ借用で、メトリクス・カーニングは借りません。
UPEM が 2048 でないフォントは `TH070` です。

## hint-H.tsharp

```sh
python3 truesharp.py examples/hint-H.tsharp \
  --input-font /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf \
  -o DejaVuSans-hinted.ttf

# 検証のみ
python3 truesharp.py examples/hint-H.tsharp \
  --input-font /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf --check
```

Modify の基本例です。既定モード `keep-append` で、既存
フォントのグリフ `H` に拘束を追加します。入力フォントは
上書きされません。対象は `glyf` 輪郭の単体 TrueType
フォントのみで、CFF／可変フォント等は `TH070` です。
`--mode replace` や孤立参照の扱いは
[`tutorial.md`](tutorial.md) 第3.1節を参照してください。
フォントのパスは環境に合わせて読み替えてください。

## compute.trs

```sh
python3 truesharp.py examples/compute.trs --check
```

短形拡張子 `.trs` の実例で、`.tsharp` と同一言語です。
`tape<int, 8>` のメモリ、`fpgm` の関数 `dbl`、`prep` での
初期化、グリフ内 `compute` ブロックの `while` ループを
組み合わせ、計算結果がヒンティング側の文脈に置かれる形を
示します。輪郭入力が無いため Standalone 出力の輪郭は
プレースホルダです。再帰は禁止で、停止性は保証されません。

## turing-sieve.trs（必須用途1: チューリング完全で遊ぶ）

```sh
python3 truesharp.py examples/turing-sieve.trs -o sieve.ttf

# 実輪郭（outline-H.json の H）で生成する形
python3 truesharp.py examples/turing-sieve.trs \
  --outline-json examples/outline-H.json -o sieve.ttf
```

`compute.trs` の一歩先の例です。`prep` で `tape<int, 33>` 上に
エラトステネスの篩を回し（入れ子の `for` と `if`）、グリフ
`H` の `compute` ブロックで `while` ループとビット演算
（`p & 1`、関数 `is_odd`）を使って32未満の奇素数を数え、
結果をテープへ書き戻したうえで
`VerticalPair.Rightmost.Inner.ShiftX(cast<px>(count % 3))`
により計算結果をグリフの変位として観測できる形にします。
個数は10なので変位は 1px です（この対応付けは実演用で、
タイポグラフィ上の推奨ではありません）。再帰は禁止
（`TH019`）で、反復で計算を進めます。停止性は保証されず、
物理上限を超えると診断で止まります。輪郭入力なしでは
プレースホルダ輪郭です。

## hint-ppem.tsharp（必須用途2: ヒンティングを楽にする）

```sh
python3 truesharp.py examples/hint-ppem.tsharp \
  --outline-json examples/outline-H.json -o H-ppem.ttf
```

点番号を書かずに意味的セレクタで字形の部品を指定する例です。
`tokens` でステム幅 `300.funits` を宣言し
`VerticalPair.Leftmost.Width.ConstrainTo(Tokens.stem)` で
CVT 経由の幅拘束にし（出力の `cvt` は `[300]`）、右ステム・
`Baseline`・`CapHeight` は `AlignToGrid()` で拘束します。
さらに `when (ppem)` で小サイズ帯（9〜12、13〜20）だけ
左ステム内側辺を `0.5.px`／`0.25.px` 変位させます。帯は
既定の delta 適用帯域（ppem 9〜56）の内側に収めてあるため
`TH206` 警告は出ません。トークン値と変位量は
`outline-H.json` の幾何（ステム幅300）に合わせた実演値です。
`--outline-font` で UPEM 2048 の既存フォントから輪郭を借りる
形でもコンパイルできますが、実書体では値の再調整が要ります。

なお `HorizontalBar.Middle` のメンバー（`.Top` 等）を
`outline-H.json` の `H` へ使うと、候補が一意に決まらず
`TH067` になることを確認しています。曖昧な場合は黙って
選ばずに止まるのが仕様であり、`Contour[i].Extremes.*` 等の
明示指定へ切り替えてください。

## modify-capitals.tsharp（必須用途3: 既存フォントを改造する）

```sh
python3 truesharp.py examples/modify-capitals.tsharp \
  --input-font /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf \
  -o DejaVuSans-capitals.ttf
```

`hint-H.tsharp`（1グリフ）の発展形で、`H`／`I`／`E`／`L` の
4グリフへ意味的セレクタの拘束をまとめて追加します。既定
モード `keep-append` なので既存命令は保持され、その後ろへ
追加されます（DejaVu Sans で、対象4グリフとも既存命令列が
接頭辞として保たれ、グリフ順も不変であることを読み戻して
確認済み）。入力フォントは上書きされません。

セレクタ抽出は書体依存です。このソースは DejaVu Sans と
DejaVu Sans Bold で成功を確認していますが、DejaVu Serif と
DejaVu Sans Mono では `TH067`（候補が一意でない）で止まります。
壊れた出力を黙って出す代わりに診断で止まる挙動であり、
その書体向けにはセレクタを絞る必要があります。また抽出は
実グリフで重く、4グリフでも数秒かかります。フォント全体への
一括適用は実用にならない水準です（[`../LIMITATIONS.md`](../LIMITATIONS.md)）。

## font-metrics.tsharp

```sh
python3 truesharp.py examples/font-metrics.tsharp \
  --outline-json examples/outline-H.json -o H-metrics.ttf
```

ヒンティングだけではフォントとして使えません。送り幅・
カーニング・描画フラグを明示する例です。`metrics("H")` は
`advance = 1400`／`lsb = 100`／`rsb = 100`（輪郭は
x = 100〜1300 なので 100 + 1200 + 100 = 1400 と整合）、
空白グリフ `space` にも `advance = 512` を明示します。
省略した場合は仕様 5.2.2 の補完規則で決まります。
`kerning` のペアは旧来の `kern` テーブルではなく GPOS の
`kern` フィーチャ（`PairPosFormat1`）として出力されます。
`[Render(...)]` は `gasp` フラグの指定で、この例の出力は
全 ppem 帯域で `0x0003`（GridFit + Grayscale）です。

読み戻して確認した値: `hmtx` は `H = (1400, 100)`、
`space = (512, 0)`、GPOS のペアは `H`→`H` で
`XAdvance = -40`、`gasp = {65535: 3}`、全体チェックサムは
`0xB1B0AFBA` です。

注意が2つあります。`[Render(...)]` で書かなかったフラグは
すべて `false` になります（属性自体を省略した場合の既定
「4フラグすべて true（`0x000F`）」とは違います）。
`PreserveClearTypeV40` は gasp ビットではなく `prep` 先頭の
`INSTCTRL` 出力を抑止する別スイッチです（仕様 4.1.1）。
また `metrics`／`kerning` のグリフ名が宣言に無いと
それぞれ `TH042`／`TH033`、宣言 `rsb` が輪郭から計算される
値と食い違うと警告 `TH202`（出力は生成され終了コード 0）、
送り幅が字形に食い込むと警告 `TH201` です。

## explicit-points.tsharp

```sh
python3 truesharp.py examples/explicit-points.tsharp \
  --outline-json examples/outline-H.json -o H-explicit.ttf
```

意味的セレクタが字形に合わず `TH004`（候補なし）や
`TH067`（候補が一意でない）で止まったときの明示指定です。
`Contour[0].Extremes.Left` 等は輪郭0の極値にある単一の
on-curve 頂点を指します（同点では最小の頂点番号）。
ステム対ではないため幅の意味論は持ちません。
`unsafe(RawPoints)` の `raw_pt(n)` は物理頂点番号の直接
指定で、この例では頂点9（横棒左上）の変位と、頂点2
（横棒左下）の `InterpolateBetween` による上下極値間の
補間を示します。補間の基準点は対象軸で先に拘束されて
いなければ `TH055` です。

**`raw_pt` の番号は範囲検査されません。** 頂点数以上の
番号でもコンパイルは通り、描画時の挙動は未定義です
（仕様 7.2 節4項。実測でも `raw_pt(99)` は警告なしで
成功しました）。番号は輪郭入力の頂点順に依存するので、
輪郭を差し替えたら必ず数え直してください。まず意味的
セレクタで書き、合わない要素だけを明示指定へ落とすのが
安全な順序です。

## compose-acute.tsharp と outline-compose.json

```sh
python3 truesharp.py examples/compose-acute.tsharp \
  --outline-json examples/outline-compose.json -o Aacute.ttf
```

成分グリフを参照する複合グリフ（Composite Glyph）の例です。
`outline-compose.json` に輪郭があるのは成分の `A`（外形と
カウンターの2輪郭）と `acute`（原点付近に描いた小さい
平行四辺形）、空白の `space` だけです。`Aacute` 自身の輪郭は
無く、ソースの

```text
glyph("Aacute") {
  compose("A" @(0.funits, 0.funits),
          "acute" @(400.funits, 1550.funits));
}
```

が `A` を原点に、`acute` を (400, 1550) ずらして重ねます。
`@(x, y)` を省略した成分は (0, 0) に置かれます（実測）。
複合グリフは成分の輪郭をコピーせず参照するので、成分側の
輪郭やヒンティングを直せば複合側にも反映されます。
拘束は成分グリフ側に書き、複合グリフの中に幾何セレクタを
書くと `TH032` です（純粋な `compute` ブロックは置けます）。
`compose` 文は1グリフに1つ書いてください。成分名が宣言に
無いと `TH028`、展開後の外接矩形が int16 の範囲を超えると
`TH063` で止まります（いずれも実測）。

読み戻して確認した値: グリフ順は
`['.notdef', 'A', 'acute', 'Aacute', 'space']`、`Aacute` は
複合レコード（`numberOfContours = -1`）で成分は
`A@(0, 0)`／`acute@(400, 1550)`、展開後の外接矩形は
(100, 0, 1300, 1800)、`hmtx` は `Aacute = (1400, 100)`
（展開後矩形からの補完。`metrics("Aacute")` で送り幅は
上書きできます）、`maxp` の複合欄は
`maxCompositePoints = 15`／`maxCompositeContours = 3`／
`maxComponentElements = 2`／`maxComponentDepth = 1`、
全体チェックサムは `0xB1B0AFBA` です。

この例は cmap の確認にもなります。Format 4／12 とも
`U+0020 → space`、`U+0041 → A`、`U+00B4 → acute`、
`U+00C1 → Aacute` の4件が入ります。単一文字のグリフ名と
AGL 名（`space`／`acute`／`Aacute` のような Adobe Glyph
List の名前）はコードポイントへバインドされますが、
`uni0043`／`u1F600`／`base_stem` のような開発用名は
バインドされません（実測）。名前の規則と制限
（AGL 表の範囲、重複時の `TH040` 等）は
[`faq.md`](faq.md) の「文字が cmap に入らない／入る名前」
を参照してください。

なお Modify では `compose` の意味が違います。既存フォントの
複合構造を新規に作ったり変えたりはできず、宣言が入力
フォントの既存成分列（名前とオフセット）と一致する場合
だけ受理されます（不一致は `TH073`。DejaVu Sans の
`Aacute` で実測）。

## round-O.tsharp と outline-O.json

```sh
python3 truesharp.py examples/round-O.tsharp \
  --outline-json examples/outline-O.json -o O.ttf
```

既存例が直線字形（`H`／`A`）中心なのに対し、こちらは
曲線字形の例です。`outline-O.json` の `O` は外形と
カウンター（内側の穴）の2輪郭・各12頂点で、極値の
on-curve 頂点の間に off-curve 制御点を置いた二次ベジェ
輪郭です。外形は x = 100〜1300、y = −25〜1425 で、
丸字形らしくベースライン（0）と平らな大文字高（1400）を
上下とも25 funits オーバーシュートしています。

この形では `Baseline`／`CapHeight` がそのまま使えません
（実測）。`Baseline` の帯域は 0±20 で、最も近い水平候補辺の
平均Yは −25（帯域下限より5下）のため `TH004` です。
`CapHeight` も、ymax 1400 の `H` を宣言した状態では帯域
1400±20 に対して上端1425が5上に出て `TH004` です
（診断の `実測:` 行に帯域と最近辺が出ます）。そこで例では
各輪郭の極値頂点を `Contour[i].Extremes.*` で直接拘束します。

拘束は輪郭ごとに両軸必要です。外形（輪郭0）だけ拘束して
カウンター（輪郭1）を放置すると `TH002` で止まります
（実測）。各輪郭へ `Left` と `Bottom` を付けるだけでも
コンパイルは通りますが（実測）、例では上下左右すべての
極値を `AlignToGrid()` し、オーバーシュート頂点自体も
グリッドへ合わせる形にしています。`Extremes` は単一頂点の
指定でステム対ではないため、幅拘束の意味論は持ちません。
なおこの輪郭では `VerticalPair.Leftmost` も抽出できて
コンパイルが通りましたが（実測）、カウンター側の拘束は
別途必要であり、例では決定的な極値指定に統一しています。

読み戻して確認した値: グリフ順は
`['.notdef', 'O', 'space']`、`O` は2輪郭・24頂点
（輪郭終端は `[11, 23]`）、外接矩形は (100, −25, 1300, 1425)、
グリフ命令列は34バイト、`hmtx` は `O = (1400, 100)`、
`space = (512, 0)`、cmap は Format 4／12 とも
`U+0020 → space` と `U+004F → O`、全体チェックサムは
`0xB1B0AFBA` です。ラスタライザでの描画（小サイズでの
見え方）は未検証です。

## lowercase-i-p.tsharp と outline-lowercase.json

```sh
python3 truesharp.py examples/lowercase-i-p.tsharp \
  --outline-json examples/outline-lowercase.json -o lowercase.ttf
```

既存例が大文字中心なのに対し、こちらは小文字の例です。
輪郭は実演用の矩形で、`i` はステム（x = 400〜700、
y = 0〜1000。上が x-height）と分離した点の輪郭
（y = 1250〜1550）、`p` は y = −500 まで下がるステムと
ボウル（y = 0〜1000）・カウンター輪郭からなります。

要点は、**x-height やディセンダー用のセレクタが無い**
ことです。`XHeight.AlignToGrid()`／
`Descender.AlignToGrid()` と書くと、未知のセレクタとして
`TH004` で止まります（実測）。`CapHeight` も代用になりません。
`H` を宣言していない状態では帯域中心はフォント全体の
`head.yMax` で、この例では `i` の点の上端1550です。そのため
`p` への `CapHeight` は帯域1530〜1570に対して最近辺1000で
`TH004`、`i` への `CapHeight` はステムではなく点の輪郭を
拘束します（いずれも実測）。x-height の上端とディセンダーの
下端は `Contour[i].Extremes.Top`／`.Bottom` で直接拘束
してください。

`i` は `VerticalPair` も使えません。ステムと点の x 範囲が
同じため、`Leftmost`／`Rightmost` とも候補が一意に決まらず
`TH067` です（実測）。そこで例では各輪郭を `Extremes` で
両軸とも拘束しています。点や `p` のカウンターを放置すると
`TH002` です（輪郭ごとに両軸のアンカーが必要）。
一方 `p` では意味的セレクタが働き、
`VerticalPair.Leftmost` がディセンダー付きステムを、
`Baseline` が y = 0 のボウル下辺を捉えます。例ではそれに
`Extremes.Bottom`（ディセンダー下端 −500）と
`Extremes.Top`（x-height 上端1000）を足しています。

読み戻して確認した値: グリフ順は
`['.notdef', 'i', 'p', 'space']`、`i` は2輪郭・外接矩形
(400, 0, 700, 1550)・`hmtx` (1100, 400)、`p` は2輪郭・
外接矩形 (100, −500, 1200, 1000)・`hmtx` (1300, 100)、
`space = (512, 0)`、cmap は Format 4／12 とも
`U+0020 → space`、`U+0069 → i`、`U+0070 → p` です。
垂直メトリクスは外接矩形から導出され、`head` の矩形は
(100, −500, 1200, 1550)、`hhea` の ascent／descent は
1550／−500、`OS/2` の `sTypoAscender`／`sTypoDescender` は
1550／−500、`usWinAscent`／`usWinDescent` は1550／500です。
ただし `sxHeight` と `sCapHeight` はどちらも0のままで、
`i`／`p` の宣言からは導出されません（それぞれ宣言した
`x`／`H` の輪郭からのみ決まります）。全体チェックサムは
`0xB1B0AFBA` です。ラスタライザでの描画は未検証です。

## punctuation.tsharp と outline-punctuation.json

```sh
python3 truesharp.py examples/punctuation.tsharp \
  --outline-json examples/outline-punctuation.json \
  -o punctuation.ttf
```

既存例が文字（大文字・曲線・小文字）中心なのに対し、
こちらは約物の例です。輪郭は実演用の図形で、`period` は
ベースラインに座る四角（x = 150〜450、y = 0〜300）、
`comma` は同じ頭に y = −300 まで下がる尾を付けた多角形、
`hyphen` は y = 600〜800 に浮く横棒です。約物専用の
セレクタは無く、グリフごとに合う Y 軸アンカーが違います。

- `period` は下辺が y = 0 にあるため `Baseline` がそのまま
  使えます。
- `comma` へ `Baseline` を書くと `TH004` です（実測）。
  帯域 0±20 の中に水平候補辺が無く、最も近い辺は
  y = −300 と y = 300 で、どちらも帯域から280 funits
  外れています（診断の `実測:` 行に両側が出ます）。尾の
  下端と頭の上端を `Contour[0].Extremes.Bottom`／`.Top` で
  直接拘束してください。
- `hyphen` へ `Baseline` を書いても `TH004` です（実測。
  最近辺は下辺 y = 600）。横棒そのものを指す
  `HorizontalBar.Middle` が合います。メンバーは `Middle`
  だけです（`HorizontalBar.Top`／`.Bottom` は `TH014`。
  実測）。`Extremes.Left`／`.Bottom` だけでも通りますが
  （実測）、棒の厚みや浮き高さを対として拘束する形には
  なりません。
- `CapHeight` も約物には使えません。`H` の宣言が無い状態
  では帯域中心は自動 `.notdef` の ymax 1400 で、3グリフ
  とも `TH004` です（実測。最近辺は `period`／`comma` が
  300、`hyphen` が800）。

名前は AGL 名の `period`／`comma`／`hyphen` で、cmap は
Format 4／12 とも `U+0020 → space`、`U+002C → comma`、
`U+002D → hyphen`、`U+002E → period` です。字面の `"."` 等
の単一文字名でも同じコードポイントへバインドされますが
（実測）、`period` と `"."` の両方を宣言すると同一
コードポイントの重複で `TH040` です（実測）。どちらか
一方にしてください。

送り幅は明示しています（`period`／`comma` とも600で
揃え、`hyphen` は800）。`metrics` を全て省略すると補完
規則で `lsb` と同じ値が `rsb` になり、送り幅は
`period` 600、`comma` 550、`hyphen` 800 になります
（実測）。`comma` の送り幅を `period` と揃えたい場合は
明示が要ります。

読み戻して確認した値: グリフ順は
`['.notdef', 'period', 'comma', 'hyphen', 'space']`、
外接矩形は `period` (150, 0, 450, 300)、
`comma` (100, −300, 450, 300)、`hyphen` (100, 600, 700, 800)、
命令列は16／14／25バイト、`hmtx` は `period = (600, 150)`、
`comma = (600, 100)`、`hyphen = (800, 100)`、
`space = (512, 0)` です。垂直メトリクスは
`head` 矩形 (100, −300, 924, 1400)、`hhea` の
ascent／descent 1400／−300、`OS/2` の
`sTypoAscender`／`sTypoDescender` 1400／−300、
`usWinAscent`／`usWinDescent` 1400／300で、
ascent と xMax 924 は約物（最高点は `hyphen` 上端800）
ではなく自動 `.notdef` から来ています。`sxHeight` と
`sCapHeight` はどちらも0です。全体チェックサムは
`0xB1B0AFBA` です。ラスタライザでの描画は未検証です。

## tabular-digits.tsharp と outline-digits.json

```sh
python3 truesharp.py examples/tabular-digits.tsharp \
  --outline-json examples/outline-digits.json \
  -o tabular-digits.ttf
```

既存例が文字・約物中心なのに対し、こちらは数字の例です。
輪郭は実演用の多角形で、`one`（x = 100〜900）と
`seven`（x = 100〜1100）はどちらもベースラインに座り
上端 y = 1400 のライニング数字ですが、インク幅が違います。
表組みで桁を揃える等幅（tabular）にするには、送り幅を
`metrics` で両方とも1200に固定し、サイドベアリングで
差を吸収します（`one` は lsb／rsb 100／300、`seven` は
100／100）。

- **等幅はコンパイラが保証しません。** `metrics` を省略
  すると補完規則（`lsb` を `rsb` に鏡写し）で送り幅は
  `one` 1000、`seven` 1200 になり、桁が揃いません
  （実測）。1200／1300 と食い違う値を明示しても警告なしで
  通ります（実測）。数字同士の一致は作者側で守ってください。
- アンカーは数字ごとに違います。`one` は垂直ステムがある
  ため `VerticalPair.Leftmost` が使えます。`seven` は上辺の
  横棒＋斜め画で、斜め画専用の `Diagonal` セレクタは無く
  （書くと `TH004`。実測）、`VerticalPair.Leftmost` も
  垂直ステム対が無いため `TH004` です。さらに上辺の横棒も
  下辺が斜め画に切られているためか `HorizontalBar.Middle`
  では抽出されず `TH004` です（実測。`one` の足も同様に
  `TH004`）。見た目が横棒でもセレクタになるとは限らない
  ので、`seven` は `Contour[0].Extremes.Left` で拘束します。
- 高さは両方とも `Baseline`＋`CapHeight` です。上端
  y = 1400 がこの例では `CapHeight` の帯域に入ります
  （`H` 未宣言のため帯域中心はフォントの `head.yMax`／
  自動 `.notdef` の ymax で、どちらも1400）。ただし
  `OS/2` の `sCapHeight` は0のままです（宣言した `H` の
  輪郭からのみ導出され、数字や `CapHeight` の使用では
  埋まりません。実測）。
- 名前は AGL 名の `one`／`seven` で、cmap は Format 4／12
  とも `U+0020 → space`、`U+0031 → one`、`U+0037 → seven`
  です。字面の `"1"`／`"7"` でも同じコードポイントへ
  バインドされますが、`one` と `"1"` の両方を宣言すると
  重複で `TH040` です（実測）。

読み戻して確認した値: グリフ順は
`['.notdef', 'one', 'seven', 'space']`、外接矩形は
`one` (100, 0, 900, 1400)、`seven` (100, 0, 1100, 1400)、
命令列は41／26バイト、`hmtx` は `one = (1200, 100)`、
`seven = (1200, 100)`、`space = (512, 0)` です。
垂直メトリクスは `head` 矩形 (100, 0, 1100, 1400)、
`hhea` の ascent／descent 1400／0、`OS/2` の
`sTypoAscender`／`sTypoDescender` 1400／0、
`usWinAscent`／`usWinDescent` 1400／0で、`sxHeight` と
`sCapHeight` はどちらも0です。全体チェックサムは
`0xB1B0AFBA` です。ラスタライザでの描画は未検証です。

## fullwidth-kana.tsharp と outline-kana.json

```sh
python3 truesharp.py examples/fullwidth-kana.tsharp \
  --outline-json examples/outline-kana.json \
  -o fullwidth-kana.ttf
```

既存例がラテン文字・数字・約物中心なのに対し、こちらは
全角かなの例です。輪郭は実演用の多角形で、`あ`
（x = 200〜1850、y = 0〜1800、十字型の輪郭＋分離した
塊の輪郭）と `ー`（x = 200〜1850、y = 950〜1150 の横棒）
は描かれた字形ではありません。示すのは全角の約束事で、
送り幅を `unitsPerEm` と同じ2048に固定し、インク幅1650を
lsb 200／rsb 198 でその内側に置きます。

- **全角はコンパイラが保証しません。** `metrics` を省略
  すると補完規則（`lsb` を `rsb` に鏡写し）で送り幅は
  両方とも2050になり、em をはみ出します（実測）。
  送り幅1024を明示しても生成はされますが、インクが
  送り幅に収まらないため警告 `TH201`（MetricOverlap）が
  出ます（実測）。送り幅＝UPEM は作者側の宣言です。
- **名前は字面で書きます。** ソースの `glyph("あ")` と
  輪郭 JSON のキー `"あ"` の両方を字面にすると、cmap は
  Format 4／12 とも U+3042／U+30FC へバインドされ、出力
  post 名は `uni3042`／`uni30FC` になります。宣言名を
  `uni3042`／`uni30FC` にしても同じ post 名で生成されます
  が、cmap にはどちらも入らなくなります（実測）。
  エスケープ書き `"\u{3042}"` も U+3042 へバインド
  されますが、輪郭 JSON の項目とは同じエスケープキーで
  しか一致せず（字面キーは `TH071`。実測）、その場合も
  出力 post 名は `uni3042` ではなく文字列 `"\u{3042}"`
  のまま残ります（実測）。字面とエスケープ書きの両宣言は
  重複で `TH050` です（実測）。
- アンカーは字種に合わせます。`あ` はベースラインに座る
  ので `Baseline` が使えますが、上端 y = 1800 はラテンの
  キャップハイトではなく em ボックスの上端なので、
  `Contour[0].Extremes.Top` で実際の上端を拘束します
  （代わりに `CapHeight` を書いてもこの輪郭では通ります
  が、アンカーの指す先がラテンの帯域になります。実測）。
  分離した第2輪郭には輪郭ごとの X／Y アンカーが要り、
  省くと `TH002` です（実測）。浮いた横棒の `ー` は
  `Baseline` が `TH004` で（実測）、`HorizontalBar.Middle`
  が合います。

読み戻して確認した値: グリフ順は
`['.notdef', 'uni3042', 'uni30FC', 'space']`、外接矩形は
`uni3042` (200, 0, 1850, 1800)、`uni30FC`
(200, 950, 1850, 1150)、命令列は28／25バイト、`hmtx` は
`uni3042 = (2048, 200)`、`uni30FC = (2048, 200)`、
`space = (512, 0)` です。垂直メトリクスは `head` 矩形
(100, 0, 1850, 1800)（xMin 100 は自動 `.notdef` 由来）、
`hhea` の ascent／descent 1800／0、`OS/2` の
`sTypoAscender`／`sTypoDescender` 1800／0、
`usWinAscent`／`usWinDescent` 1800／0で、`sxHeight` と
`sCapHeight` はどちらも0です。全体チェックサムは
`0xB1B0AFBA` です。ラスタライザでの描画と縦書き
（`vmtx`／`vert`）は未検証です。

## combining-marks.tsharp と outline-marks.json

```sh
python3 truesharp.py examples/combining-marks.tsharp \
  --outline-json examples/outline-marks.json \
  -o combining-marks.ttf
```

既存例の `acute`（`compose-acute.tsharp`）は単独で幅を
持つ spacing アクセント（U+00B4）なのに対し、こちらは
直前の基底文字に重なる結合記号の例です。輪郭は実演用の
平行四辺形で、`acutecomb`／`gravecomb` とも
x = −700〜−100、y = 1250〜1550、つまりインクはグリフ
原点の左、基底文字の上に来る位置にあります。結合の
仕組みは、送り幅を明示的に0にしてペンを進めず、インクを
原点左へ描くことだけです。

- **結合はコンパイラが保証しません。** `metrics` を省略
  すると警告なしで送り幅600（インク幅）になり、結合
  ではなく spacing になります（実測）。同じインクを
  正の x（100〜700）に描いて送り幅0にしても警告なしで
  通り、今度は後続文字に重なります（実測）。送り幅0と
  原点左のインクは作者側の宣言です。
- **負の lsb には例外があります。** 通常は警告 `TH201`
  （MetricOverlap）ですが、明示した `advance = 0` で
  `rsb` が省略または幾何 rsb（−xMax、この例では100）と
  一致する場合だけ、ゼロ幅結合記号として警告が出ません。
  `advance = 0` だけ書けば `hmtx` は (0, −700) に
  なります（実測）。`rsb` を300と誤る、または送り幅を
  512にすると、どちらも `TH201` と `TH202`
  （InconsistentRsb）が出ますが生成はされます（実測）。
- 名前は AGL の結合名 `acutecomb`／`gravecomb` で、cmap は
  Format 4／12 とも U+0301／U+0300（と U+0020 → `space`）
  です。`acute` と名付けると送り幅0でも spacing の
  U+00B4 へバインドされます（実測）。コードポイントを
  決めるのはメトリクスではなく名前です。字面の結合文字
  （U+0301 そのもの）を名前にしてもバインドされますが
  （post 名 `uni0301`）、`acutecomb` と両方宣言すると
  重複で `TH040` です（実測）。
- アンカーは `Contour[0].Extremes` で付けます。記号は
  ベースラインから浮いているため `Baseline` は `TH004`
  （帯域 0±20、最近辺 y = 1250）、斜めの平行四辺形には
  垂直ステム対も横棒も無いため `VerticalPair.Leftmost` と
  `HorizontalBar.Middle` も `TH004` です（いずれも実測）。

読み戻して確認した値: グリフ順は
`['.notdef', 'acutecomb', 'gravecomb', 'space']`、外接矩形は
両方とも (−700, 1250, −100, 1550)、命令列は14／14バイト、
`hmtx` は `acutecomb = (0, -700)`、`gravecomb = (0, -700)`、
`space = (512, 0)` です。垂直メトリクスは `head` 矩形
(−700, 0, 924, 1550)（xMin は記号の左端、xMax と yMin は
自動 `.notdef` 由来）、`hhea` の ascent／descent 1550／0、
`OS/2` の `sTypoAscender`／`sTypoDescender` 1550／0、
`usWinAscent`／`usWinDescent` 1550／0で、`sxHeight` と
`sCapHeight` はどちらも0です。出力に GPOS／GDEF テーブルは
無く、マーク付着（mark attachment）の位置決めは生成され
ません。配置は送り幅0と原点左のインクだけに依ります。
全体チェックサムは `0xB1B0AFBA` です。基底文字＋結合記号の
シェーピングとラスタライザでの描画は未検証です。

## whitespace.tsharp と outline-whitespace.json

```sh
python3 truesharp.py examples/whitespace.tsharp \
  --outline-json examples/outline-whitespace.json \
  -o whitespace.ttf
```

`space` と Unicode の空白類（NBSP U+00A0、en space
U+2002、em space U+2003、figure space U+2007、
punctuation space U+2008、thin space U+2009、zero width
space U+200B）の例です。全グリフにインクが無く、輪郭
JSON は全件 `"contours": []`、グリフ本体は空です。空白
グリフが持つのは送り幅だけなので、`metrics` が例の
本体です。値は UPEM 2048 での慣用値（実演値）で、
`space`／NBSP が512、en が半角1024、em が全角2048、
figure は `tabular-digits.tsharp` の等幅数字と同じ1200、
punctuation は `punctuation.tsharp` の `period` と同じ
600、thin は約1/5 em の410、ZWSP は0です。

- **慣用値は強制されません。** em space を送り幅512や
  4096にしても警告なしで生成されます（実測）。
- **省略時の既定は粗いです。** `metrics` を全て省略
  しても警告なしで生成されますが、値が残るのは
  `space`／NBSP の512と ZWSP の0だけで、en／figure／
  punctuation／thin は全て空白グリフの汎用既定2048に
  なります（実測）。意図した字幅は明示してください。
- **名前が罠です。** `space` は AGL 名で U+0020 へ
  バインドされますが、`nbspace`／`emspace` は TrueSharp
  が使う AGL 表に無く、警告なしで生成されても cmap へ
  入りません。`uni00A0` も入りません（いずれも実測）。
  エスケープ書き `"\u{00A0}"` はソースと輪郭 JSON の
  キーの両方でその形にすればバインドされますが、post
  名は `uni00A0` にならず文字列 `"\u{00A0}"` のまま
  残ります（実測）。字面の文字もバインドされます
  （U+2003 は post 名 `uni2003`、NBSP は字面そのもの。
  実測）が、ソース上で見えないため、この例はエスケープ
  書きにしています。字面とエスケープの両宣言は重複で
  `TH050`、`nbspace` と `"\u{00A0}"` の併存は警告なしで
  通り、バインドされるのはエスケープ側だけです
  （実測）。バインドされない同名風グリフは重複では
  なく、ただの死にグリフです。
- 空白グリフに拘束や副作用は書けません。`Baseline` は
  `TH004`、`compute` は `TH069` です（実測）。輪郭入力
  なしでは空のグリフ本体は空白にならず、プレース
  ホルダ輪郭のため `TH002` で止まり、輪郭 JSON に宣言
  グリフの項目が欠けると `TH071` です（実測）。
  `lsb`／`rsb` はインクが無いと意味を持たず、送り幅
  だけ書けば `lsb` は0で読み戻ります。em space に
  `lsb = 100`／`rsb = 100` と書くと `TH202` が出ますが
  生成はされます（実測。空白グリフの幾何 rsb は
  送り幅 − lsb です）。

読み戻して確認した値: グリフ順は
`['.notdef', 'space', '\u{00A0}', '\u{2002}', '\u{2003}', '\u{2007}', '\u{2008}', '\u{2009}', '\u{200B}']`、
空白グリフは全て輪郭数0で `glyf` レコードは空
（`loca` オフセットが全て同一）、cmap は Format 4／12
とも上記8コードポイント、`hmtx` の送り幅は
512／512／1024／2048／1200／600／410／0で `lsb` は全て
0です。垂直メトリクスは `head` 矩形 (100, 0, 924, 1400)
と `hhea` の ascent／descent 1400／0が自動 `.notdef`
由来（`advanceWidthMax` 2048 は em space）、`OS/2` の
`sTypoAscender`／`sTypoDescender` 1400／0、
`usWinAscent`／`usWinDescent` 1400／0で、`sxHeight` と
`sCapHeight` はどちらも0です。出力に `prep`／`fpgm`／
GPOS／GDEF テーブルはありません。全体チェックサムは
`0xB1B0AFBA` です。改行可否（NBSP で改行しない、ZWSP
が改行機会になる等）・両端揃え・シェーピングと
ラスタライザでの描画は未検証です。これらはフォントの
宣言ではなくシェーパ側の振る舞いです。

## astral-plane.tsharp と outline-astral.json

```sh
python3 truesharp.py examples/astral-plane.tsharp \
  --outline-json examples/outline-astral.json \
  -o astral-plane.ttf
```

BMP 外（追加面）のグリフ、`𠀀`（U+20000、CJK 統合漢字
拡張B）と `𝄞`（U+1D11E、ト音記号）の例です。輪郭は
実演用の角ばった多角形で、`𠀀` は x = 200〜1850、
y = 0〜1800 を全角の送り幅2048（lsb／rsb 200／198）、
`𝄞` は x = 250〜1100、y = −250〜1850 を送り幅1400
（lsb／rsb 250／300）に置きます。`𝄞` は em の上端を
超えてベースラインの下へも出るため、垂直メトリクスは
このグリフが決めます。

- **cmap は Format 12 だけが追加面を持ちます。**
  Format 4 は U+FFFF 超を表せないため、バインドは
  U+0020 → `space` のみで、Format 12（platform 3、
  encoding 10）が U+0020／U+1D11E／U+20000 の3件を
  持ちます（読み戻し実測）。Format 4 しか見ない
  リーダには追加面グリフは存在しないように見えます。
  グリフが欠けているのではなく、サブテーブルの
  分担です。`OS/2` の `ulUnicodeRange` は
  0x00000001／0x02000000／0／0で、汎用の Non-Plane 0
  ビット（57）は立ちますが、CJK 拡張B（59）や
  Musical Symbols（88）の個別ブロックビットは
  立ちません（実測）。どの追加面ブロックを収録した
  かを範囲ビットで示すことはできません。
- **名前は字面で書いてください。** ソースと輪郭 JSON
  の両方を字面（`𠀀`／`𝄞`）にすると出力 post 名は
  `u20000`／`u1D11E` になります。宣言名を
  `u20000`／`u1D11E` にしても、また
  `uni20000`／`uni1D11E` にしても、警告なしで
  生成され post 名もそれらしくなりますが、cmap には
  どちらも入らず `ulUnicodeRange2` も0になります
  （いずれも実測）。一番標準らしく見える名前が
  死にグリフです。エスケープ書き `"\u{20000}"` も
  バインドされますが、輪郭 JSON の項目とは同じ
  エスケープキーでしか一致せず（字面キーは
  `TH071`）、post 名は `u20000` ではなく文字列
  `"\u{20000}"` のまま残ります（実測）。字面と
  エスケープの両宣言は重複で `TH050` です。
  エスケープは UTF-16 ではなくスカラ値で、
  サロゲート `"\u{D83D}"` と範囲外 `"\u{110000}"` は
  `TH001`、上限 `"\u{10FFFF}"` は他の追加面と同様に
  Format 12 へバインドされます（いずれも実測）。
- 送り幅は強制されません。`metrics` を省略すると
  警告なしで2050／1350になり（補完規則が lsb を
  rsb に鏡写し）、`𠀀` を送り幅1024にすると
  インクが収まらず `TH201`＋`TH202` が出ますが
  生成はされます（実測）。
- アンカー: `𠀀` はベースライン上に座るため
  `Baseline` が使え、上端は
  `Contour[0].Extremes.Top` で拘束します。`𝄞` は
  ベースラインを横切りますが帯域（y = 0±20）内に
  水平辺が無く（最寄り候補は −250 と1850）、
  `Baseline` は `TH004` です（実測）。
  `Contour[0].Extremes.Bottom`／`.Top` で実際の
  極値を拘束してください。

読み戻して確認した値: グリフ順は
`['.notdef', 'u20000', 'u1D11E', 'space']`、外接矩形は
`u20000` (200, 0, 1850, 1800)、`u1D11E`
(250, −250, 1100, 1850)、命令長は20／14バイト、
`hmtx` は `u20000` (2048, 200)、`u1D11E` (1400, 250)、
`space` (512, 0) です。`head` 矩形は
(100, −250, 1850, 1850)（xMin 100 は自動 `.notdef`
由来、他は追加面2グリフ由来）、`hhea` の
ascent／descent 1850／−250、`advanceWidthMax` 2048、
`OS/2` の `sTypoAscender`／`sTypoDescender`
1850／−250、`usWinAscent`／`usWinDescent` 1850／250
で、`sxHeight` と `sCapHeight` はどちらも0、
`ulCodePageRange` は0／0です。出力に GSUB／GPOS／
GDEF／COLR／CPAL テーブルは無く、`𝄞` はカラー
グリフではなく単色輪郭です。全体チェックサムは
`0xB1B0AFBA` です。実シェーパでのフォールバック
（どのサブテーブルを読むか、Format 12 非対応環境で
どうなるか）・カラー絵文字としての表示・
ラスタライザでの描画は未検証です。

## arrows.tsharp と outline-arrows.json

```sh
python3 truesharp.py examples/arrows.tsharp \
  --outline-json examples/outline-arrows.json \
  -o arrows.ttf
```

矢印4方向、`arrowleft`（← U+2190）／`arrowright`
（→ U+2192）／`arrowup`（↑ U+2191）／`arrowdown`
（↓ U+2193）の例です。輪郭は軸＋三角の頭の実演用
多角形で、4方向とも送り幅1800に揃えます。水平対は
インク x = 200〜1600、y = 350〜1250（lsb／rsb
200／200、軸の中心 y = 800）、垂直対は
x = 350〜1450、y = 100〜1500（lsb／rsb 350／350）です。

- **共通送り幅も向きも強制されません。**
  `arrowright` を送り幅4096にしても生成されます
  （宣言した rsb 200 と合わず `TH202`）。送り幅1200
  ではインクが収まらず `TH201`＋`TH202` ですが生成は
  されます。左右の輪郭を U+2190／U+2192 の間で
  入れ替えても警告なしで通ります（いずれも実測）。
  矢印がコードポイントどおりの向きを向いているかは
  コンパイラは見ないので、字形は自分で校正して
  ください。
- **`metrics` 省略で同じ値になるのは偶然です。**
  全て省略しても警告なしで送り幅1800×4／`space` 512
  になりますが（実測）、これは左右のベアリングが
  対称で、lsb を rsb に鏡写しする補完規則が1800を
  再現するためです。`arrowright` のインクを100
  funits 右へずらすと既定の送り幅は2000になります
  （実測）。意図した字幅は明示してください。
- **AGL 名がそのまま使えます。** `arrowleft` 等4名は
  AGL 名で、cmap Format 4／12 の両方へバインド
  されます（読み戻し実測）。字面の文字でもバインド
  され、post 名は `uni2190`／`uni2192`／`uni2191`／
  `uni2193` になりますが、字面と AGL 名を同じ矢印で
  両宣言すると重複マッピングで `TH040` です（実測。
  宣言の綴り違いの重複である `TH050` とは別です）。
  似た名前は入りません。`uni2190`、TeX 風の
  `leftarrow`／`rightarrow`、`arrow-left` は警告なしで
  生成されても cmap に入らず、`uni2190` を
  `arrowleft` の隣に置いても警告なしで死にグリフと
  して共存します（いずれも実測）。基本4方向の外では
  `arrowboth`（U+2194）／`arrowupdn`（U+2195）／
  `arrowdblleft`（U+21D0）は名前で入りますが、斜めの
  `arrowne`／`arrowse`／`arrowsw`／`arrownw` と
  `dblarrowleft` は入りません。斜め・二重矢印は字面
  （U+2196〜U+2199、U+21D0〜U+21D3、U+27F5／U+27F6）
  なら `uniXXXX` の post 名で入ります（いずれも実測）。
  `OS/2` の `ulUnicodeRange` は 0x00000001／0／0／0で、
  `space` 由来の Basic Latin ビットだけが立ち、矢印
  ブロックのビットは立ちません（実測）。収録範囲の
  申告には使えません。
- アンカーは軸に合わせます。水平対はベースラインの
  上に浮く（y = 350〜1250）ため `Baseline`／
  `CapHeight`／`VerticalPair` はいずれも `TH004` で、
  軸は `HorizontalBar.Middle` が指します。垂直対は
  その鏡像で `HorizontalBar` が `TH004`、軸は
  `VerticalPair.Leftmost`、`Baseline`／`CapHeight` も
  `TH004` です（いずれも実測）。残りは
  `Contour[0].Extremes.*` で実際の極値を拘束して
  ください。

読み戻して確認した値: グリフ順は
`['.notdef', 'arrowleft', 'arrowright', 'arrowup', 'arrowdown', 'space']`、
cmap は Format 4／12 とも U+0020 と U+2190〜U+2193 の
5件、外接矩形は水平対 (200, 350, 1600, 1250)、垂直対
(350, 100, 1450, 1500)、命令長は各29バイト、`hmtx` は
(1800, 200)／(1800, 200)／(1800, 350)／(1800, 350)／
`space` (512, 0) です。`head` 矩形は (100, 0, 1600, 1500)
（xMin／yMin は自動 `.notdef` 由来、他は矢印由来）、
`hhea` の ascent／descent 1500／0、`advanceWidthMax`
1800、`OS/2` の `sTypoAscender`／`sTypoDescender`
1500／0、`usWinAscent`／`usWinDescent` 1500／0で、
`sxHeight` と `sCapHeight` はどちらも0、
`ulCodePageRange` は0／0です。出力に GSUB／GPOS／
GDEF／COLR／CPAL テーブルはありません。全体
チェックサムは `0xB1B0AFBA` です。実シェーパでの
フォールバック（本文フォントに無い矢印をどのフォント
が補うか、RTL 文脈での鏡像化等）とラスタライザでの
描画は未検証です。

## greek-letters.tsharp と outline-greek.json

```sh
python3 truesharp.py examples/greek-letters.tsharp \
  --outline-json examples/outline-greek.json \
  -o greek.ttf
```

ギリシャ文字 `Alpha`／`Delta`／`Omega`／`alpha`／
`omega`／`mu`／`sigma`／`sigma1` の例です。輪郭は実演用
多角形で、大文字はインク y = 0〜1400、小文字は
y = 0〜1000、`mu`／`sigma1` は y = -400 まで下がります。
送り幅は `Alpha` 1700（lsb／rsb 200／300 と意図的に
非対称）、`Delta`／`Omega` 1600、`alpha` 1200、
`omega` 1400、`mu`／`sigma`／`sigma1` 1300、`space`
512 です。

- **名前の罠: 3つはギリシャブロック外へ入ります。**
  `Alpha`（U+0391）／`alpha`（U+03B1）／`omega`
  （U+03C9）／`sigma`（U+03C3）／`sigma1`（U+03C2、
  語末形）はギリシャブロックのコードポイントへ
  バインドされますが、`Delta` は U+2206（INCREMENT）、
  `Omega` は U+2126（OHM SIGN）、`mu` は U+00B5
  （MICRO SIGN）です。この例の cmap には U+0394／
  U+03A9／U+03BC が一切ありません（読み戻し実測）。
  ギリシャ文字のコードポイントで打った本文は、その
  3グリフへ届きません。
- **字面は欠けた側を埋め、名前と共存できます。**
  字面の Δ／Ω／μ は U+0394／U+03A9／U+03BC へ
  `uni0394`／`uni03A9`／`uni03BC` の post 名で入り、
  名前側とコードポイントが違うため `Delta`＋Δ、
  `Omega`＋Ω、`mu`＋μ は警告なしで6グリフとして
  共存します（実測）。名前と字面が一致する側では
  両宣言が重複マッピングで `TH040` です（字面 Α＋
  `Alpha`、字面 ς＋`sigma1`。実測）。似た名前 `ohm`／
  `micro`／`finalsigma`／`uni0394`／`uni03A9`／
  `uni03BC`／`Delta1`／`alphaacute` は警告なしで
  生成されても cmap に入らず、`uni03A9` を `Omega` の
  隣に置いても死にグリフとして共存します（実測）。
  他のギリシャ名で実測したもの（`Beta`／`Gamma`／
  `Epsilon`／`Theta`／`Lambda`／`Pi`／`Sigma`／`Phi`／
  `Psi` と `beta`／`gamma`／`delta`／`epsilon`／
  `theta`／`lambda`／`pi`／`phi`／`psi`）は
  ギリシャブロックへ入り、トノス名 `alphatonos`
  （U+03AC）／`Alphatonos`（U+0386）／`omegatonos`
  （U+03CE）と記号変種 `theta1`（U+03D1）／`phi1`
  （U+03D5）／`partialdiff`（U+2202）も入ります。
- `OS/2` の `ulUnicodeRange` は 0x00000003／0／0／0、
  `ulCodePageRange` は1／0ですが、どちらもギリシャ
  文字由来ではありません。`alpha`／`omega`／`sigma`
  だけでは 0／0／0／0 と0／0、`space`＋`alpha` で
  0x1 ビット、`mu` 単独で 0x2 ビットとコードページ1
  が立ちます（いずれも実測）。収録範囲の申告には
  使えません。
- **`metrics` 省略は非対称な `Alpha` だけずれます。**
  全て省略しても警告なしで生成され、他の送り幅は
  再現されますが、`Alpha` は rsb 300 が lsb 200 の
  鏡像でないため1700から1600へ落ちます（実測）。
  `Alpha` の送り幅4096は `TH202`、1200は
  `TH201`＋`TH202` でどちらも生成されます（実測）。
  意図した字幅は明示してください。
- アンカーは形に合わせます。平らな上端 y = 1400 を
  持つ `Alpha`／`Omega` は `CapHeight` が指しますが、
  `Delta` の頂点は点で `CapHeight` 帯（1400±20）に
  水平辺が無いため `TH004` で、頂点は
  `Contour[0].Extremes.Top` です。上端 y = 1000 の
  `alpha` でも `CapHeight` は `TH004` で、`XHeight`／
  `Descender` というセレクタ自体がありません（どちらも
  `TH004`。実測）。`mu` は右ステムの下端 y = 0 が
  `Baseline` 辺になりディセンダーは `Extremes.Bottom`、
  y = 0 に水平辺の無い `sigma1` では `Baseline` が
  `TH004` です（いずれも実測）。

読み戻して確認した値: グリフ順は
`['.notdef', 'Alpha', 'Delta', 'Omega', 'alpha', 'omega', 'mu', 'sigma', 'sigma1', 'space']`、
cmap は Format 4／12 とも U+0020／U+00B5／U+0391／
U+03B1／U+03C2／U+03C3／U+03C9／U+2126／U+2206 の
9件、外接矩形は大文字 (200, 0, 1400, 1400)、`alpha`
(200, 0, 1000, 1000)、`omega` (200, 0, 1200, 1000)、
`mu`／`sigma1` (200, -400, 1100, 1000)、`sigma`
(200, 0, 1100, 1000)、命令長は `Alpha` 34／`Delta`
28／`Omega` 34／`alpha` 20／`omega` 24／`mu` 24／
`sigma` 20／`sigma1` 14バイト、`hmtx` は (1700, 200)／
(1600, 200)／(1600, 200)／(1200, 200)／(1400, 200)／
(1300, 200)／(1300, 200)／(1300, 200)／`space`
(512, 0) です。`head` 矩形は (100, -400, 1400, 1400)
（xMin は自動 `.notdef` 由来、他は文字由来）、`hhea`
の ascent／descent 1400／-400、`advanceWidthMax` 1700、
`OS/2` の `sTypoAscender`／`sTypoDescender`
1400／-400、`usWinAscent`／`usWinDescent` 1400／400で、
`sxHeight` と `sCapHeight` はどちらも0です。出力に
GSUB／GPOS／GDEF／COLR／CPAL テーブルはありません。
全体チェックサムは `0xB1B0AFBA` です。実シェーパでの
ギリシャ本文の整形・語末シグマの扱い・U+2126／U+00B5
の正規化・フォールバックとラスタライザでの描画は
未検証です。

## math-operators.tsharp と outline-math.json

```sh
python3 truesharp.py examples/math-operators.tsharp \
  --outline-json examples/outline-math.json \
  -o math.ttf
```

数学演算子 `plus`／`minus`／`multiply`／`divide`／
`equal`／`less`／`greater`／`plusminus` の例です。輪郭は
実演用多角形で、インクは数学軸の周りに浮いています
（`plus` y = 100〜1100、`minus` y = 500〜700、
`multiply`／`less`／`greater` y = 250〜950、`divide`
y = 150〜1050、`equal` y = 350〜850、`plusminus`
y = 200〜1100。ベースラインに乗るものはありません）。
送り幅は全演算子1400、`plusminus` だけ1500（lsb／rsb
200／300 と意図的に非対称）、`space` 512 です。

- **名前の罠: `minus` は U+002D へ入りません。**
  `plus`（U+002B）／`equal`（U+003D）／`less`
  （U+003C）／`greater`（U+003E）は ASCII、
  `multiply`（U+00D7）／`divide`（U+00F7）／
  `plusminus`（U+00B1）は Latin-1 へバインドされますが、
  `minus` は U+2212（MINUS SIGN）です。この例の cmap
  には U+002D が一切ありません（読み戻し実測）。
  ASCII ハイフンマイナスで打った本文は `minus` へ
  届きません。
- **字面 `-` は欠けた側を埋め、名前と共存できます。**
  字面の `-` は U+002D へ post 名 `-` で入り、
  `minus` と警告なしで共存します（実測）。名前と字面が
  一致する側では両宣言が重複マッピングで `TH040`
  です（字面 `+`＋`plus`、字面 −＋`minus`、字面
  ×＋`multiply`、字面 ±＋`plusminus`、字面
  `=`＋`equal`。実測）。似た名前 `minusplus`／
  `hyphenminus`／`times`／`division`／`notsign`／
  `not`／`uni2212`／`uni00D7` は警告なしで生成されても
  cmap に入らず、`uni2212` を `minus` の隣に置いても
  死にグリフとして共存します（実測）。他の演算子名で
  実測したもの（`notequal` U+2260、`lessequal` U+2264、
  `greaterequal` U+2265、`approxequal` U+2248、
  `infinity` U+221E、`radical` U+221A、`summation`
  U+2211、`product` U+220F、`integral` U+222B、
  `element` U+2208、`emptyset` U+2205、`asteriskmath`
  U+2217、`proportional` U+221D、`logicalnot` U+00AC）
  は入りますが、`exists`／`forall` は入りません。
- `OS/2` の `ulUnicodeRange` は 0x00000003／0／0／0、
  `ulCodePageRange` は 0x20000001／0 ですが、`minus`
  はどちらにも寄与しません。`minus` 単独では
  0／0／0／0 と0／0、`plus` 単独で 0x1 ビットと
  コードページ全体、`multiply` 単独で 0x2 ビットと
  コードページ1、`space`＋`minus` では 0x1 ビット
  だけでコードページ0です（いずれも実測）。収録範囲の
  申告には使えません。
- **`metrics` 省略は非対称な `plusminus` だけ
  ずれます。** 全て省略しても警告なしで生成され、
  他の送り幅は再現されますが、`plusminus` は rsb 300
  が lsb 200 の鏡像でないため1500から1400へ落ちます
  （実測）。`plusminus` の送り幅4096は `TH202`、
  1100は `TH201`＋`TH202` でどちらも生成されます
  （実測）。意図した字幅は明示してください。
- アンカーは形に合わせます。どの演算子も y = 0 に
  水平辺が無いため `Baseline` は `plus` でも `minus`
  でも `TH004`、`plus` では `CapHeight` も `TH004`
  です（実測）。浮いたインクは `Extremes` と、水平の
  バーが1本だけある場合の `HorizontalBar.Middle` で
  拘束します（`plus`／`minus`／`divide` は可）。
  バーが2本ある `equal` では `HorizontalBar.Middle`
  が曖昧で `TH067`、バー自体が無い `multiply`／
  `less` では `TH004` です（実測）。多輪郭グリフ
  （`divide` 3輪郭、`equal`／`plusminus` 2輪郭）は
  輪郭ごとにアンカーします。

読み戻して確認した値: グリフ順は
`['.notdef', 'plus', 'minus', 'multiply', 'divide', 'equal', 'less', 'greater', 'plusminus', 'space']`、
cmap は Format 4／12 とも U+0020／U+002B／U+003C／
U+003D／U+003E／U+00B1／U+00D7／U+00F7／U+2212 の
9件、外接矩形は `plus` (200, 100, 1200, 1100)、
`minus` (200, 500, 1200, 700)、`multiply`／`less`／
`greater` (300, 250, 1100, 950)、`divide`
(200, 150, 1200, 1050)、`equal` (200, 350, 1200, 850)、
`plusminus` (200, 200, 1200, 1100)、命令長は `plus`
37／`minus` 29／`multiply` 14／`divide` 41／`equal`
18／`less` 14／`greater` 14／`plusminus` 22バイト、
`hmtx` は (1400, 200)／(1400, 200)／(1400, 300)／
(1400, 200)／(1400, 200)／(1400, 300)／(1400, 300)／
(1500, 200)／`space` (512, 0) です。`head` 矩形は
(100, 0, 1200, 1400)（xMin と yMax は自動 `.notdef`
由来、他は演算子由来）、`hhea` の ascent／descent
1400／0、`advanceWidthMax` 1500、`OS/2` の
`sTypoAscender`／`sTypoDescender` 1400／0、
`usWinAscent`／`usWinDescent` 1400／0で、`sxHeight`
と `sCapHeight` はどちらも0です。出力に GSUB／GPOS／
GDEF／COLR／CPAL テーブルはありません。全体
チェックサムは `0xB1B0AFBA` です。実シェーパでの
ハイフンマイナスの置換・演算子の間隔・フォールバックと
ラスタライザでの描画は未検証です。

## brackets.tsharp と outline-brackets.json

```sh
python3 truesharp.py examples/brackets.tsharp \
  --outline-json examples/outline-brackets.json \
  -o brackets.ttf
```

括弧類 `parenleft`／`parenright`／`bracketleft`／
`bracketright`／`braceleft`／`braceright` の例です。輪郭は
実演用多角形で、右側は左側の鏡像です。インクは全て
y = −300〜1700 と背が高く、ベースラインの下と自動
`.notdef` の上端1400の上へはみ出します。送り幅は全括弧900、
`braceright` だけ1000（lsb／rsb 200／300 と意図的に非対称で、
波括弧の対は送り幅が揃いません）、`space` 512 です。

- **名前は ASCII へ素直に入ります。** 6名は U+0028／U+0029／
  U+005B／U+005D／U+007B／U+007D へバインドされ（読み戻し
  実測）、字面の `(`／`[`／`{` との両宣言は重複で `TH040`
  です（実測）。似た名前 `parenLeft`／`leftparen`／
  `parenthesisleft`／`bracketLeft`／`squarebracketleft`／
  `braceLeft`／`curlybracketleft`／`uni0028`／`uni005B`／
  `uni007B` は警告なしで生成されても cmap に入らず、
  `uni0028` を `parenleft` の隣に置いても死にグリフとして
  共存します（実測）。大型括弧の部品名 `parenlefttp`／
  `parenleftex`／`parenleftbt`／`bracketlefttp`／
  `bracketleftex`／`bracketleftbt`／`bracelefttp`／
  `braceleftmid`／`braceleftbt`／`braceex` も入りません
  （実測）。組み立て用の名前経路はありません。
- **他の括弧系の名前は行き先に注意が要ります。**
  `angleleft`／`angleright` は数学用の U+27E8／U+27E9 では
  なく、旧来の U+2329／U+232A へ入ります。字面の ⟨ は
  U+27E8 へ post 名 `uni27E8` で入り、`angleleft` と共存
  できます（実測）。`guilsinglleft`／`guilsinglright` は
  U+2039／U+203A、`guillemotleft`／`guillemotright` は
  U+00AB／U+00BB です（実測）。CJK の名前
  `cornerbracketleft`／`cornerbracketright`／
  `whitecornerbracketleft`／`whitecornerbracketright`／
  `blacklenticularbracketleft`／
  `blacklenticularbracketright`／
  `tortoiseshellbracketleft`／
  `tortoiseshellbracketright` は入りません（実測）。字面の
  「 は U+300C へ post 名 `uni300C` で入り、死にグリフの
  `cornerbracketleft` と共存できます。字面の全角 （ は
  U+FF08（post 名 `uniFF08`）で `parenleft` と共存でき、
  接尾辞付きの `parenleft.full`／`bracketleft.full`／
  `braceleft.full` は入りません（いずれも実測）。
- `OS/2` の `ulUnicodeRange` は 0x00000001／0／0／0、
  `ulCodePageRange` は 0x20000001／0 です。`parenleft`
  単独でも同じ組になり、`space` 単独では 0x1 ビットだけで
  コードページ0です（実測）。コードページ値は ASCII 括弧
  由来です。
- **`metrics` 省略は非対称な `braceright` だけずれます。**
  全て省略しても警告なしで生成され、他の送り幅は再現
  されますが、`braceright` は rsb 300 が lsb 200 の鏡像で
  ないため1000から900へ落ちます（実測）。省略で波括弧の対が
  揃って見えるのは、宣言した字幅を捨てた結果です。
  `braceright` の送り幅4096は `TH202`、650は
  `TH201`＋`TH202` でどちらも生成されます（実測）。
- アンカーは形に合わせます。どの括弧も y = 0 に水平辺が
  無いため、`Baseline` は `parenleft` でも `bracketleft`
  でも `braceleft` でも `TH004` です（実測）。ベースラインを
  跨ぐことと、ベースラインに乗ることは別です。
  `CapHeight` は形で分かれます。`H` の宣言が無い状態では
  帯域はフォント全体の `head.yMax` に追随し、この例では
  括弧が押し上げた1700です。上端が y = 1700 の水平辺である
  `bracketleft`／`braceleft` は `CapHeight` を受け付け
  （`bracketleft` では `Extremes.Top` の代わりに使えます）、
  上端が斜めの先端で水平辺の無い `parenleft` は `TH004`
  です（実測）。それでも `OS/2` の `sCapHeight` は0のまま
  です（実測）。セレクタが通ることと大文字高の宣言は別です。
  `Descender`／`XHeight` は `bracketleft` で `TH004`、
  `HorizontalBar.Middle` は3形とも `TH004` で、角括弧の
  セリフは水平バーとして認識されません（実測）。
  `VerticalPair.Leftmost` は3形とも受け付けられ、
  `parenleft`／`braceleft` では `Extremes.Left` の代わりに
  使えます（実測）。例では対の扱いを揃えるため全括弧を
  `Extremes` の Left／Bottom／Top で拘束しています。

読み戻して確認した値: グリフ順は
`['.notdef', 'parenleft', 'parenright', 'bracketleft', 'bracketright', 'braceleft', 'braceright', 'space']`、
cmap は Format 4／12 とも U+0020／U+0028／U+0029／U+005B／
U+005D／U+007B／U+007D の7件、外接矩形は丸括弧・角括弧が
(250, −300, 650, 1700)、波括弧が (200, −300, 700, 1700)、
命令長は全括弧14バイト、`hmtx` は (900, 250)／(900, 250)／
(900, 250)／(900, 250)／(900, 200)／(1000, 200)／
`space` (512, 0) です。`head` 矩形は (100, −300, 924, 1700)
（xMin と xMax は自動 `.notdef` 由来、yMin と yMax は括弧
由来）、`hhea` の ascent／descent 1700／−300、
`advanceWidthMax` 1024（`braceright` の1000ではなく
`.notdef` 由来）、`OS/2` の
`sTypoAscender`／`sTypoDescender` 1700／−300、
`usWinAscent`／`usWinDescent` 1700／300で、`sxHeight` と
`sCapHeight` はどちらも0です。出力に GSUB／GPOS／GDEF／
COLR／CPAL テーブルはありません。全体チェックサムは
`0xB1B0AFBA` です。実シェーパでの括弧の対応付け・右から左への横書き
での鏡像・行高による背の高いインクの切り取り・
フォールバックと、ラスタライザでの描画は未検証です。

## currency-symbols.tsharp と outline-currency.json

```sh
python3 truesharp.py examples/currency-symbols.tsharp \
  --outline-json examples/outline-currency.json \
  -o currency-symbols.ttf
```

通貨記号 `dollar`／`cent`／`sterling`／`currency`／
`yen`／`Euro` の例です。輪郭は実演用多角形です。
`dollar` と `cent` は縦棒の第2輪郭（y = −100〜1500）が
ベースラインの下と本体上端1400の上へはみ出し、
`currency` は y = 200〜1200 に浮いた八角形リング
（カウンター輪郭付き）、`sterling`／`yen`／`Euro` は
ベースラインに乗って上端1400（`yen` と `Euro` は横棒
2本、`sterling` は横棒1本）です。送り幅は `Euro` の
1250（lsb／rsb 150／300 と意図的に非対称）以外は1100、
`space` 512 です。

- **名前が罠です。** `dollar`／`cent`／`sterling`／
  `currency`／`yen`／`Euro` は U+0024／U+00A2／U+00A3／
  U+00A4／U+00A5／U+20AC へバインドされ（読み戻し実測）、
  字面の `$`／`£`／`€`／`¥` との両宣言は重複で `TH040`
  です（実測）。しかし直感的な `pound` と `euro` は
  cmap に入らない死にグリフで、警告なしで生成され
  `sterling`／`Euro` の隣に共存します（実測）。正解は
  `sterling` と大文字始まりの `Euro` です。`Dollar` と
  `uni20AC` も入らず死にグリフとして共存し、接尾辞付きの
  `dollar.oldstyle`／`euro.alt`／`yen.full`／
  `dollar.tabular`／`Euro.alt` も入りません（実測）。
- **他の通貨名は入るものと入らないものが混ざります。**
  `dollarSign`／`centSign`／`poundSign`／`yenSign`／
  `euroSign`／`currencySign`／`wonSign`／`rupeeSign` の
  `*Sign` 形は全て入らず、`won`／`rupee`／`ruble`／
  `bitcoin`／`peso`／`IndianRupee`／`indianrupee` も
  入りません（実測）。古い AGL 名は入ります。`florin`
  U+0192、`franc` U+20A3、`lira` U+20A4、`peseta`
  U+20A7、`dong` U+20AB で、`shekel` は入りません
  （実測）。字面は常に入りますが post 名が違い、字面の
  `$`／`¢`／`£`／`¤`／`¥` は字面そのものが post 名に
  なる一方、字面の `€` は `uni20AC` になります（実測）。
  全角字面は U+FF04／U+FFE0／U+FFE1／U+FFE5／U+FFE6
  （post 名 `uniFFxx`）、新しい通貨字面 `₩`／`₹`／`₽`／
  `₿`／`₺`／`₴`／`₸` は U+20A9／U+20B9／U+20BD／
  U+20BF／U+20BA／U+20B4／U+20B8（post 名 `uni20xx`）
  で入ります（実測）。後者は英語名が入らないため、
  ここで実測した範囲では字面が唯一の経路です。
- `OS/2` の `ulUnicodeRange` は 0x00000003／0／0／0、
  `ulCodePageRange` は 0x20000001／0 です。分離実測では
  `dollar` 単独で範囲ビット 0x1 とコードページ
  0x20000001 全体、`cent` 単独で 0x2 とコードページ
  0x1、`Euro` 単独ではどちらも0です。U+20AC のユーロ
  記号はどちらの値にも寄与しません（実測）。
- **`metrics` 省略は非対称な `Euro` だけずれます。**
  全て省略しても警告なしで生成され、他の送り幅は再現
  されますが、`Euro` は rsb 300 が lsb 150 の鏡像で
  ないため1250から1100へ落ちます（実測）。`Euro` の
  送り幅4096は `TH202`、650は `TH201`＋`TH202` で
  どちらも生成されます（実測）。
- アンカーは形に合わせます。`Baseline` は縦棒が
  y = −100 まで伸びる `dollar`／`cent` でも受け付け
  られます（本体の下辺が y = 0 にあります）。`sterling`／
  `yen`／`Euro` でも可で、5種とも
  `Contour[0].Extremes.Bottom` の代わりに使えます。
  浮いた `currency` は `TH004` です（実測）。
  `CapHeight` は縦棒上端1500が `head.yMax` になる
  `dollar`／`cent` だけ受け付け、上端1400の
  `sterling`／`yen`／`Euro` と上端1200の `currency` は
  `TH004` です。それでも `OS/2` の `sCapHeight` は0の
  ままです（実測）。`HorizontalBar.Middle` は横棒1本の
  `sterling` と横棒2本の `yen` で受け付けられ
  （どちらも `Contour[0].Extremes.Bottom` の代替可）、
  `dollar` と `Euro` では候補が一意でなく `TH067`、
  `currency` では `TH004` です（実測）。横棒2本でも
  `yen` と `Euro` で挙動が違います。
  `VerticalPair.Leftmost` は `dollar` で受け付けられ
  `Contour[0].Extremes.Left` の代替可ですが、`Euro` は
  `TH067`、`currency` は `TH068` です（実測）。
  `Descender`／`XHeight` は `sterling` で `TH004` です。
  例では扱いを揃えるため全グリフを `Extremes` の
  Left／Bottom／Top（第2輪郭があるものはそちらも）で
  拘束しています。

読み戻して確認した値: グリフ順は
`['.notdef', 'dollar', 'cent', 'sterling', 'currency', 'yen', 'Euro', 'space']`、
cmap は Format 4／12 とも U+0020／U+0024／U+00A2／
U+00A3／U+00A4／U+00A5／U+20AC の7件、外接矩形は
`dollar` (250, −100, 850, 1500)、`cent`
(300, −100, 800, 1500)、`sterling` (200, 0, 900, 1400)、
`currency` (200, 200, 900, 1200)、`yen`
(200, 0, 900, 1400)、`Euro` (150, 0, 950, 1400)、
命令長は `dollar`／`cent`／`currency` 26バイト、
`sterling`／`yen`／`Euro` 14バイト、`hmtx` は
(1100, 250)／(1100, 300)／(1100, 200)／(1100, 200)／
(1100, 200)／(1250, 150)／`space` (512, 0) です。
`head` 矩形は (100, −100, 950, 1500)（xMin は自動
`.notdef`、yMin と yMax は `dollar`／`cent` の縦棒、
xMax は `Euro` 由来）、`hhea` の ascent／descent
1500／−100、`advanceWidthMax` 1250（`.notdef` の1024
ではなく `Euro` 由来）、`OS/2` の
`sTypoAscender`／`sTypoDescender` 1500／−100、
`usWinAscent`／`usWinDescent` 1500／100で、`sxHeight`
と `sCapHeight` はどちらも0です。出力に GSUB／GPOS／
GDEF／COLR／CPAL テーブルはありません。全体
チェックサムは `0xB1B0AFBA`（1496バイト）です。
実シェーパでの金額表記・右から左への横書きでの配置・
フォールバックと、ラスタライザでの描画は未検証です。

## cyrillic-letters.tsharp と outline-cyrillic.json

```sh
python3 truesharp.py examples/cyrillic-letters.tsharp \
  --outline-json examples/outline-cyrillic.json \
  -o cyrillic-letters.ttf
```

キリル文字 `А`／`Б`／`В`／`Г`／`Д`／`Ё`／`Ж`（字面名）の
例です。輪郭は実演用多角形です。`А` は頂点 y = 1450 の
三角形＋カウンター、`Б` は上辺バー＋カウンター、`В` は
カウンター2つの縦棒、`Г` は上辺バーと左縦棒、`Д` は
y = −200 まで届く脚2本付きの台形、`Ё` は上端1400の
本体に y = 1550〜1750 の点2つが分離した形、`Ж` は中央の
縦棒と斜めの腕4本です。送り幅は `Б` の1150
（lsb／rsb 200／250 と意図的に非対称）を除き
1100／1050、`space` 512 です。

- **入る ASCII 名がありません。** ギリシャ文字や通貨記号と
  逆向きの罠で、`Acy`／`Becy`／`Vecy`／`Gecy`／`Decy`／
  `Zhecy`／`Iocy` と小文字形、ハイフン形 `A-cy`／`Be-cy`／
  `Ve-cy`／`Ghe-cy`／`De-cy`／`Zhe-cy`／`Io-cy`、旧
  `afii10017`〜`afii10023`、`uni0410`／`uni0411`／
  `u0410`／`cyrA`／`CyrillicA` は全て cmap に入らない
  死にグリフです（実測）。入るのは字面だけで、
  `А`／`Б`／`В`／`Г`／`Д`／`Ё`／`Ж` が U+0410／U+0411／
  U+0412／U+0413／U+0414／U+0401／U+0416 へバインドされ、
  post 名は `uni0410`／`uni0411`／`uni0412`／`uni0413`／
  `uni0414`／`uni0401`／`uni0416` になります（読み戻し
  実測）。つまり `uni0410` は字面 `А` の行き先であって
  宣言して届く名前ではなく、`glyph("uni0410")` と字面
  `А` の両宣言は post 名の衝突で `TH050` です（実測）。
  死に名前 `Acy` は字面 `А` の隣に警告なしで共存します
  （実測）。接尾辞付き字面 `А.alt`／`Б.small` も入らず
  post 名は `_0410.alt`／`_0411.small` で、`А.alt` は
  `А` と共存します（実測）。
- **同形字は別グリフです。** ラテン `A B C E H K M O P T X`
  とキリル `А В С Е Н К М О Р Т Х` の11組、ラテン
  `a c e o p x y` とキリル `а с е о р х у` の7組は全て
  警告なしで共存し、それぞれ自分のコードポイントへ
  入ります（実測）。キリル語にラテン文字が混ざっても
  ビルドは警告しません。同じ字面の二重宣言は `TH050`
  です（実測）。
- ブロックの残りも字面で入ります。ロシア語大文字全てと
  小文字の標本、ウクライナ語・セルビア語・マケドニア語
  の文字（`Ґ`／`Є`／`І`／`Ї`／`Ў`／`Џ`／`Ђ`／`Ѓ`／
  `Ѕ`／`Ј`／`Љ`／`Њ`／`Ћ`／`Ќ` と小文字）、改革前文字
  （`Ѣ`／`Ѳ`／`Ѵ`／`ѣ`／`ѳ`／`ѵ`／`Ҁ`／`ҁ`）、キリル
  結合記号 U+0483〜U+0489 は全て `uni04xx` の post 名で
  入ります（実測）。
- `OS/2` の `ulUnicodeRange` は 0x00000001／0／0／0、
  `ulCodePageRange` は 0／0 です。分離実測ではキリル
  `А` 単独でどちらも0、`space` 単独で範囲ビット 0x1 と
  コードページ0、ラテン `A` 単独で 0x1 とコードページ
  0x20000001 です（実測）。範囲ビットは `space` 由来で、
  キリルのコードページビットは立ちません。
- **`metrics` 省略は非対称な `Б` だけずれます。** 全て
  省略しても警告なしで生成され、他の送り幅は再現され
  ますが、`Б` は rsb 250 が lsb 200 の鏡像でないため
  1150から1100へ落ちます（実測）。`Б` の送り幅4096は
  `TH202`、650は `TH201`＋`TH202` でどちらも生成され
  ます（実測）。
- アンカーは文字体系でなく形に合わせます。`Baseline` は
  脚が y = −200 まで届く `Д` を含む7種全てで受け付け
  られ（`Д` の本体には y = 0 の辺があります）、7種とも
  `Contour[0].Extremes.Bottom` の代わりに使えます
  （実測）。`CapHeight` は点の上端1750が `head.yMax` に
  なる `Ё` だけ受け付けますが、そのアンカーは上端1400の
  本体でなく分音符の点です。`Ё` では
  `Contour[0].Extremes.Top` の代替可で、頂点1450の `А`
  と上端1400の他は `TH004`、それでも `OS/2` の
  `sCapHeight` は0のままです（実測）。`XHeight` と
  `Descender` はベースライン下へ出る `Д` を含む7種全てで
  `TH004` です（実測）。`HorizontalBar.Middle` は
  `Б`／`Ё`／`Ж` で受け付けられ（3種とも
  `Contour[0].Extremes.Bottom` の代替可）、`А` は
  `TH004`、`В`／`Г`／`Д` は `TH068` です（実測）。
  `VerticalPair.Leftmost` は `Г`／`Д`／`Ж` で受け付け
  られ（3種とも `Contour[0].Extremes.Left` の代替可）、
  `А` は `TH004`、`Б`／`В`／`Ё` は `TH067` です
  （実測）。例では扱いを揃えるため全輪郭を `Extremes` の
  Left／Bottom／Top で拘束しています。

読み戻して確認した値: グリフ順は
`['.notdef', 'uni0410', 'uni0411', 'uni0412', 'uni0413', 'uni0414', 'uni0401', 'uni0416', 'space']`、
cmap は Format 4／12 とも U+0020／U+0401／U+0410／
U+0411／U+0412／U+0413／U+0414／U+0416 の8件、外接矩形は
`А` (150, 0, 950, 1450)、`Б` (200, 0, 900, 1400)、
`В` (200, 0, 850, 1400)、`Г` (200, 0, 900, 1400)、
`Д` (100, −200, 1000, 1400)、`Ё` (200, 0, 850, 1750)、
`Ж` (100, 0, 1000, 1400)、命令長はグリフ順に
26／26／38／14／26／38／14バイト、`hmtx` は
(1100, 150)／(1150, 200)／(1050, 200)／(1100, 200)／
(1100, 100)／(1050, 200)／(1100, 100)／`space` (512, 0)
です。`head` 矩形は (100, −200, 1000, 1750)（yMin は
`Д` の脚、yMax は `Ё` の点、xMax は `Д`／`Ж` 由来）、
`hhea` の ascent／descent 1750／−200、
`advanceWidthMax` 1150（`.notdef` の1024ではなく `Б`
由来）、`OS/2` の `sTypoAscender`／`sTypoDescender`
1750／−200、`usWinAscent`／`usWinDescent` 1750／200で、
`sxHeight` と `sCapHeight` はどちらも0です。出力に
GSUB／GPOS／GDEF／COLR／CPAL テーブルはありません。
全体チェックサムは `0xB1B0AFBA`（1628バイト）です。
実シェーパでのロシア語・ウクライナ語の組版・
フォールバック・同形字の扱いと、ラスタライザでの描画は
未検証です。

## hebrew-letters.tsharp と outline-hebrew.json

```sh
python3 truesharp.py examples/hebrew-letters.tsharp \
  --outline-json examples/outline-hebrew.json \
  -o hebrew-letters.ttf
```

ヘブライ文字 `א`／`ב`／`ה`／`ל`／`מ`／`ם`／`ן`（字面名）の
例です。輪郭は実演用多角形です。`א` は斜めの十字、`ב` は
上辺バー・右縦棒・下辺バー、`ה` は上辺バーと右縦棒に
分離した左脚、`ל` は y = 1750 まで届く背の高い鉤形、
`מ` はカウンター付きの閉じた箱、`ם`（語末形メム）は
やや狭い閉じた箱、`ן`（語末形ヌン）は上辺バーから
y = −650 まで下りる縦棒です。送り幅は `ב` の1150
（lsb／rsb 200／250 と意図的に非対称）を除き1100、
`space` 512 です。

- **語末形は別グリフです。** `מ` と `ם` は1つのグリフの
  変形ではなく、それぞれ U+05DE と U+05DD へバインド
  されます。他の語末形の対 `כ`／`ך`、`נ`／`ן`、`פ`／`ף`、
  `צ`／`ץ` も同様です（実測）。出力に GSUB テーブルは
  ないため（実測）、どちらが出るかはフォントでなく
  テキスト中のコードポイントで決まります。
- **入る転写名がありません。** `alef`／`bet`／`gimel`／
  `dalet`／`he`／`vav`／`zayin`／`het`／`tet`／`yod`／
  `kaf`／`lamed`／`mem`／`nun`／`samekh`／`ayin`／`pe`／
  `tsadi`／`qof`／`resh`／`shin`／`tav`、語末形の
  `kaf-final`／`mem-final`／`nun-final`／`pe-final`／
  `tsadi-final` と `kaffinal`／`memfinal`／`nunfinal`／
  `pefinal`／`tsadifinal`／`finalkaf`／`finalmem`、
  `uni05D0`／`uni05D1`／`u05D0`／`uni05DA`／`uni05DD` は
  全て cmap に入らない死にグリフです（実測）。入るのは
  字面だけで、`א`／`ב`／`ה`／`ל`／`מ`／`ם`／`ן` が
  U+05D0／U+05D1／U+05D4／U+05DC／U+05DE／U+05DD／U+05DF
  へバインドされ、post 名は `uni05D0`／`uni05D1`／
  `uni05D4`／`uni05DC`／`uni05DE`／`uni05DD`／`uni05DF`
  になります（読み戻し実測）。つまり `uni05D0` は字面
  `א` の行き先であって宣言して届く名前ではなく、
  `glyph("uni05D0")` と字面 `א` の両宣言は post 名の
  衝突で `TH050` です（実測）。死に名前 `alef` は字面
  `א` の隣に警告なしで共存します（実測）。接尾辞付き
  字面 `א.alt`／`ב.small` も入らず post 名は
  `_05D0.alt`／`_05D1.small` で、`א.alt` は `א` と
  共存します（実測）。
- **近い綴り2つは別の場所へ入ります。** `aleph` は文字
  `א`（U+05D0）でなくアレフ記号 ℵ（U+2135）へ、`tau` は
  `ת`（U+05EA）でなくギリシャ小文字 τ（U+03C4）へ
  バインドされます（実測）。`beth`／`gimmel`／`daleth`／
  `heh`／`waw`／`zain`／`cheth`／`teth`／`yodh`／`kaph`／
  `lamedh`／`samech`／`ain`／`phe`／`tzadi`／`kof`／`sin`
  と `alef-hb`／`alefhebrew`／`hebrew-alef` は入りません
  （実測）。同じ字面の二重宣言は `TH050` です（実測）。
- ブロックの残りも字面で入ります。語末形5つを含む全27文字、
  ニクード（母音記号）U+05B0〜U+05BD の14件、約物
  （`־`／`׃`／`׀`／`׆`／`׳`／`״`）、表示形
  （Alphabetic Presentation Forms）U+FB20〜U+FB4F の
  標本44件は全て `uni05xx`／`uniFBxx` の post 名で
  入ります（実測）。表示形は通常の文字とは別コード
  ポイントで、ここではどちらかへ畳み込まれません。
- `OS/2` の `ulUnicodeRange` は 0x00000001／0／0／0、
  `ulCodePageRange` は 0／0 です。分離実測ではヘブライ
  `א` 単独でどちらも0、`space` 単独で範囲ビット 0x1 と
  コードページ0、ラテン `A` 単独で 0x1 とコードページ
  0x20000001 です（実測）。範囲ビットは `space` 由来で、
  ヘブライのコードページビットは立ちません。
- **`metrics` 省略は非対称な `ב` だけずれます。** 全て
  省略しても警告なしで生成され、他の送り幅は再現され
  ますが、`ב` は rsb 250 が lsb 200 の鏡像でないため
  1150から1100へ落ちます（実測）。`ב` の送り幅4096は
  `TH202`、650は `TH201`＋`TH202` でどちらも生成され
  ます（実測）。
- アンカーは文字体系でなく形に合わせます。`Baseline` は
  `א`／`ב`／`ה`／`ל`／`מ`／`ם` で受け付けられ
  （6種とも `Contour[0].Extremes.Bottom` の代替可）、
  縦棒が y = 0 に辺を持たず −650 まで通過する `ן` では
  `TH004` です（実測）。`CapHeight` は上端1750が
  `head.yMax` になる `ל` だけ受け付け
  （`Contour[0].Extremes.Top` の代替可）、上端1400の他は
  `TH004`、それでも `OS/2` の `sCapHeight` は0のまま
  です（実測）。`XHeight` は7種全て `TH004`、`Descender`
  も y = −650（`head.yMin`）の `ן` を含む7種全てで
  `TH004` です（実測）。`HorizontalBar.Middle` は7種の
  どれでも受け付けられず、`א`／`ב`／`ל` は `TH004`、
  `ה`／`מ`／`ם`／`ן` は `TH068` です（実測）。
  `VerticalPair.Leftmost` は `ב`／`ה`／`ל`／`מ`／`ם`／
  `ן` で受け付けられますが斜めの `א` は `TH004` です。
  `Contour[0].Extremes.Left` の代替としては `ב`／`ל`／
  `מ`／`ם`／`ן` で使えますが、`ה` は分離した左脚に
  自前のアンカーが要るため未拘束（`TH002`）になります
  （実測）。例では扱いを揃えるため全輪郭を `Extremes` の
  Left／Bottom／Top で拘束しています。

読み戻して確認した値: グリフ順は
`['.notdef', 'uni05D0', 'uni05D1', 'uni05D4', 'uni05DC', 'uni05DE', 'uni05DD', 'uni05DF', 'space']`、
cmap は Format 4／12 とも U+0020／U+05D0／U+05D1／
U+05D4／U+05DC／U+05DD／U+05DE／U+05DF の8件、外接矩形は
`א` (100, 0, 1000, 1400)、`ב` (200, 0, 900, 1400)、
`ה` (150, 0, 950, 1400)、`ל` (300, 0, 800, 1750)、
`מ` (150, 0, 950, 1400)、`ם` (200, 0, 900, 1400)、
`ן` (350, −650, 750, 1400)、命令長はグリフ順に
14／14／26／14／26／26／14バイト、`hmtx` は
(1100, 100)／(1150, 200)／(1100, 150)／(1100, 300)／
(1100, 150)／(1100, 200)／(1100, 350)／`space` (512, 0)
です。`head` 矩形は (100, −650, 1000, 1750)（yMin は
`ן` の縦棒、yMax は `ל` の上端、xMax は `א` 由来）、
`hhea` の ascent／descent 1750／−650、
`advanceWidthMax` 1150（`.notdef` の1024ではなく `ב`
由来）、`OS/2` の `sTypoAscender`／`sTypoDescender`
1750／−650、`usWinAscent`／`usWinDescent` 1750／650で、
`sxHeight` と `sCapHeight` はどちらも0です。出力に
GSUB／GPOS／GDEF／COLR／CPAL テーブルはありません。
全体チェックサムは `0xB1B0AFBA`（1536バイト）です。
実シェーパでの右横書きの組版・語末形の選択・ニクードの
配置・フォールバックと、ラスタライザでの描画は未検証です。

## arabic-letters.tsharp と outline-arabic.json

```sh
python3 truesharp.py examples/arabic-letters.tsharp \
  --outline-json examples/outline-arabic.json \
  -o arabic-letters.ttf
```

アラビア文字 `ا`／`ب`／`س`／`ع`／`ل`／`م`／`ه`（字面名）の
例です。輪郭は実演用多角形です。`ا` は y = 1750 まで届く
縦棒、`ب` は浅い鉢とその下に分離した点（y = −450〜−250）、
`س` は基部バーの上の3つの歯、`ع` は上の鉤と y = −650 まで
届く深い下鉢、`ل` は上端1500の縦棒と下の鉤、`م` は
カウンター付きの頭と y = −650 まで下りる縦棒、`ه` は
カウンター付きの輪です。送り幅は `ل` の1150
（lsb／rsb 200／250 と意図的に非対称）を除き1100、
`space` 512 です。

- **結合形は別グリフではありません。** 7文字はそれぞれ
  U+0627／U+0628／U+0633／U+0639／U+0644／U+0645／U+0647
  へバインドされるだけで、出力に GSUB テーブルはないため
  （実測）、語頭・語中・語末の形の選択はこのフォントでは
  行われません。旧来の表示形はまた別コードポイントで、
  この7文字の独立形・語末形・語頭形・語中形とラーム・
  アリフ合字形 U+FEFB／U+FEFC を合わせた28件は、字面で
  宣言すれば `uniFExx` の post 名で入ります（実測）が、
  通常の文字へ畳み込まれはしません。2文字の字面名 `لا` も
  入らず、post 名 `_0644_0627` の死にグリフとして `ل` と
  `ا` の隣に共存します（実測）。合字は2文字を名前に
  書いても作れません。
- **入る転写名がありません。** `alef`／`beh`／`seen`／
  `ain`／`lam`／`meem`／`heh`／`teh`／`jeem`／`dal`／
  `reh`／`kaf`／`noon`／`waw`／`yeh`、`-ar` 接尾辞形
  （`alef-ar`／`beh-ar` 等）、結合形名 `beh.init`／
  `beh.medi`／`beh.fina`／`beh.isol`／`alef.fina`／
  `beh-ar.init`／`beh-ar.medi`、`lam-alef`／`lam_alef`／
  `lamalef`、`afii57409`／`afii57410`／`uni0627`／
  `uni0628`／`u0627`／`uni0644`／`alefarabic`／
  `arabicalef` は全て cmap に入らない死にグリフです
  （実測）。入るのは字面だけで、post 名は `uni0627`／
  `uni0628`／`uni0633`／`uni0639`／`uni0644`／`uni0645`／
  `uni0647` になります（読み戻し実測）。つまり `uni0627`
  は字面 `ا` の行き先であって宣言して届く名前ではなく、
  `glyph("uni0627")` と字面 `ا` の両宣言は post 名の
  衝突で `TH050` です（実測）。死に名前 `beh` は字面 `ب`
  の隣に警告なしで共存します（実測）。接尾辞付き字面
  `ب.init`／`ب.medi`／`ا.fina` も入らず post 名は
  `_0628.init`／`_0628.medi`／`_0627.fina` で、`ب.init`
  は `ب` と共存します（実測）。同じ字面の二重宣言は
  `TH050` です（実測）。
- ブロックの残りも字面で入ります。U+0621〜U+064A の
  42件（タトウィール U+0640 を含む）、ハラカート
  U+064B〜U+0652、数字2系統 U+0660〜U+0669 と
  U+06F0〜U+06F9、約物・記号（U+060C／U+061B／U+061F／
  U+066A〜U+066C／U+06DD／U+06DE／U+06E9／U+FDF2／
  U+FDFD）、ペルシア語・ウルドゥー語の拡張文字
  （`پ`／`چ`／`گ`／`ڧ`／`ڭ`／`ڨ`／`ٹ`／`ڈ`／`ڑ`／
  `ے`／`ھ`）は全て `uni06xx`／`uniFDxx` の post 名で
  入ります（実測）。結合制御も字面だけです。U+200C／
  U+200D は字面で宣言すれば入りますが、`zwnj`／`zwj`／
  `zerowidthnonjoiner` は入りません（実測）。
- `OS/2` の `ulUnicodeRange` は 0x00000001／0／0／0、
  `ulCodePageRange` は 0／0 です。分離実測ではアラビア
  `ا` 単独でどちらも0、`space` 単独で範囲ビット 0x1 と
  コードページ0、ラテン `A` 単独で 0x1 とコードページ
  0x20000001 です（実測）。範囲ビットは `space` 由来で、
  アラビアのコードページビットは立ちません。
- **`metrics` 省略は非対称な `ل` だけずれます。** 全て
  省略しても警告なしで生成され、他の送り幅は再現され
  ますが、`ل` は rsb 250 が lsb 200 の鏡像でないため
  1150から1100へ落ちます（実測）。`ل` の送り幅4096は
  `TH202`、650は `TH201`＋`TH202` でどちらも生成され
  ます（実測）。
- アンカーは文字体系でなく形に合わせます。`Baseline` は
  `ا`／`ب`／`س`／`ل`／`ه` で受け付けられ（5種とも
  `Contour[0].Extremes.Bottom` の代替可。点がベース
  ライン下にある `ب` でも鉢の底に y = 0 の辺があるため
  可）、鉢・縦棒が y = 0 に辺を持たず通過する `ع`／`م`
  では `TH004` です（実測）。`CapHeight` は上端1750が
  `head.yMax` になる `ا` だけ受け付け
  （`Contour[0].Extremes.Top` の代替可）、上端1500の `ل`
  を含む他は `TH004`、それでも `OS/2` の `sCapHeight`
  は0のままです（実測）。`XHeight` は7種全て `TH004`、
  `Descender` も y = −650（`head.yMin`）の `ع`／`م` を
  含む7種全てで `TH004` です（実測）。
  `HorizontalBar.Middle` は `س` だけ受け付けられ
  （`Contour[0].Extremes.Bottom` の代替可）、`ا`／`ب`／
  `م`／`ه` は `TH068`、`ع`／`ل` は `TH004` です
  （実測）。`VerticalPair.Leftmost` は `م`（`TH068`）
  以外で受け付けられますが、`Contour[0].Extremes.Left`
  の代替としては `ا`／`ب`／`س`／`ل`／`ه` で使え、`ع`
  は上の鉤が未拘束（`TH002`）になります（実測）。例では
  扱いを揃えるため全輪郭を `Extremes` の
  Left／Bottom／Top で拘束しています。

読み戻して確認した値: グリフ順は
`['.notdef', 'uni0627', 'uni0628', 'uni0633', 'uni0639', 'uni0644', 'uni0645', 'uni0647', 'space']`、
cmap は Format 4／12 とも U+0020／U+0627／U+0628／
U+0633／U+0639／U+0644／U+0645／U+0647 の8件、外接矩形は
`ا` (400, 0, 700, 1750)、`ب` (150, −450, 950, 550)、
`س` (150, 0, 950, 700)、`ع` (200, −650, 900, 1400)、
`ل` (200, 0, 900, 1500)、`م` (300, −650, 800, 1400)、
`ه` (200, 0, 900, 1100)、命令長はグリフ順に
14／26／14／26／14／26／26バイト、`hmtx` は
(1100, 400)／(1100, 150)／(1100, 150)／(1100, 200)／
(1150, 200)／(1100, 300)／(1100, 200)／`space` (512, 0)
です。`head` 矩形は (100, −650, 950, 1750)（xMin は
`.notdef`、yMin は `ع`／`م`、xMax は `ب`／`س`、yMax は
`ا` 由来）、`hhea` の ascent／descent 1750／−650、
`advanceWidthMax` 1150（`.notdef` の1024ではなく `ل`
由来）、`OS/2` の `sTypoAscender`／`sTypoDescender`
1750／−650、`usWinAscent`／`usWinDescent` 1750／650で、
`sxHeight` と `sCapHeight` はどちらも0です。出力に
GSUB／GPOS／GDEF／COLR／CPAL テーブルはありません。
全体チェックサムは `0xB1B0AFBA`（1564バイト）です。
実シェーパでの右横書きの組版・結合形の選択・ラーム・
アリフ合字の形成・ハラカートの配置・タトウィールの
伸長・フォールバックと、ラスタライザでの描画は
未検証です。

## devanagari-letters.tsharp と outline-devanagari.json

```sh
python3 truesharp.py examples/devanagari-letters.tsharp \
  --outline-json examples/outline-devanagari.json \
  -o devanagari-letters.ttf
```

デーヴァナーガリー文字 `अ`／`क`／`ग`／`त`／`न`／`म`／
`र`（字面名）の例です。輪郭は実演用多角形です。`अ` は
カウンター付きの胴が2本の脚で立ち上端1750、`क` は細い
カウンターとベースラインまで届く右縦棒（左部は y = 300
止まり）で頭線の上端1600、`ग` は下端350で吊り下がり、
`त` は頭線・右縦棒・下バー、`न` は基部バーの上の歯
（y = 0〜700）と分離した頭線バー（y = 1400〜1600）、
`म` は頭線の下の3本の縦棒で中央だけ y = −500 まで
下り両側は y = 0 で終わり、`र` は頭線とベースラインへの
斜め画です。送り幅は7種とも1200（`र` は幅750に対し
lsb／rsb 200／250 と意図的に非対称、他は幅800に対し
200／200）、`space` 512 です。

- **半形・結合字は作られません。** 7文字はそれぞれ
  U+0905／U+0915／U+0917／U+0924／U+0928／U+092E／
  U+0930 へバインドされるだけで、出力に GSUB／GPOS／
  GDEF テーブルはないため（実測）、半形・結合字合字・
  レーフ／ラカール・イー・マトラの並べ替え・ヌクタ合成は
  このフォントでは行われません。文字列をそのまま
  グリフ名に書いても入らず、`का`／`कि`／`की`／`कु`／
  `के`／`कै`／`को`／`कं`／`कः`／`क़`（`क`＋ヌクタ）と
  `क`＋ヴィラーマ＋ZWJ／ZWNJ は post 名 `_0915_093E`／
  `_0915_093F` 等／`_0915_093C`／`_0915_094D_200D`／
  `_0915_094D_200C` の死にグリフです（実測）。`क्`／
  `क्ष`／`त्र`／`ज्ञ`／`क्र`／`र्क` も同様です。部品は
  別々に入ります。`क्` を `क` とヴィラーマ `्` の隣に
  宣言すると `क्` は死んだまま共存し、`क` と `्` が
  U+0915 と U+094D へ入ります（実測）。
- **入る転写名がありません。** `a-deva`／`ka-deva`／
  `ga-deva`／`ta-deva`／`na-deva`／`ma-deva`／`ra-deva`、
  ハイフンなしの `adeva`／`kadeva`／`gadeva`／`tadeva`／
  `nadeva`／`madeva`／`radeva`、裸の `ka`／`ga`／`ta`／
  `na`／`ma`／`ra`、`devanagari`／`devanagariletterka`／
  `letterka`／`devanagari-ka`／`ka-devanagari`、半形・
  結合字名 `ka.half`／`kadeva.half`／`ka-deva.half`／
  `halfka`／`ksha`／`kshadeva`／`kSha`／`jnya`／`tra`／
  `gya`／`dya`／`rka`／`reph`／`rakar`／`halant`／
  `virama`、マトラ・記号名 `aa-matra`／`aamatra`／
  `matraaa`／`i-matra`／`u-matra`／`virama-deva`／
  `nukta`／`anusvara`／`candrabindu`／`visarga`／
  `danda`／`doubledanda`／`om`／`aum`、数字名
  `zero-deva`／`one-deva`／`zerodeva`／`onedeva`／
  `devanagaridigitone`／`digitone`、`uni0905`／
  `uni0915`／`u0905`／`u0915`／`uni092E`／`uni0930` は
  全て cmap に入らない死にグリフです（実測）。入るのは
  字面だけで、post 名は `uni0905`／`uni0915`／
  `uni0917`／`uni0924`／`uni0928`／`uni092E`／
  `uni0930` になります（読み戻し実測）。つまり
  `uni0915` は字面 `क` の行き先であって宣言して届く
  名前ではなく、`glyph("uni0915")` と字面 `क` の両宣言は
  post 名の衝突で `TH050` です（実測）。死に名前
  `kadeva` は字面 `क` の隣に警告なしで共存します
  （実測）。接尾辞付き字面 `क.half`／`क.alt`／`अ.alt`
  も入らず post 名は `_0915.half`／`_0915.alt`／
  `_0905.alt` で、`क.half` は `क` と共存します
  （実測）。同じ字面の二重宣言は `TH050` です（実測）。
- ブロックの残りも字面で入ります。独立母音
  U+0904〜U+0914 の17件、子音 U+0915〜U+0939 の37件、
  従属母音記号とヴィラーマ U+093E〜U+094D の16件、
  記号 U+0900〜U+0903・ヌクタ U+093C・アヴァグラハ
  U+093D・オーム U+0950・アクセント記号
  U+0951〜U+0954、ダンダ U+0964／U+0965 と数字
  U+0966〜U+096F、ヌクタ付き合成済み文字
  U+0958〜U+0961 の10件、追加母音 U+0972〜U+0977、
  Devanagari Extended の記号（U+A8E0／U+A8F1／
  U+A8F2／U+A8FE／U+A8FF）は全て `uni09xx`／
  `uniA8xx` の post 名で入ります（実測）。マトラや
  記号に送り幅0はコードポイントから自動では付き
  ません。`ा`／`ि`／`ं`／`्` を `metrics` なしで
  幅800・lsb 150 の輪郭で宣言すると全て送り幅1100に
  なります（実測）ので、送り幅0は `metrics` に明示
  してください。Devanagari Extended-A（U+11B00／
  U+11B09／U+11B5F）も字面で入りますが cmap は
  Format 12 のみで、post 名は `u11Bxx`、
  `ulUnicodeRange` は第2語に 0x2000000 が立ちます
  （実測）。結合制御も字面だけです。U+200C／U+200D は
  字面で宣言すれば入りますが、`zwnj`／`zwj` は
  入りません（実測）。
- `OS/2` の `ulUnicodeRange` は 0x00000001／0／0／0、
  `ulCodePageRange` は 0／0 です。分離実測では
  デーヴァナーガリー `क` 単独でどちらも0、`space`
  単独で範囲ビット 0x1 とコードページ0、ラテン `A`
  単独で 0x1 とコードページ 0x20000001 です（実測）。
  範囲ビットは `space` 由来で、デーヴァナーガリーの
  コードページビットは立ちません。
- **`metrics` 省略は非対称な `र` だけずれます。** 全て
  省略しても警告なしで生成され、他の送り幅は再現され
  ますが、`र` は rsb 250 が lsb 200 の鏡像でないため
  1200から1150へ落ちます（実測）。`र` の送り幅4096は
  `TH202`、700は `TH201`＋`TH202` でどちらも生成され
  ます（実測）。
- アンカーは文字体系でなく形に合わせます。`Baseline`
  は `अ`／`क`／`त`／`न`／`म`／`र` で受け付けられ
  （6種とも `Contour[0].Extremes.Bottom` の代替可。
  左部が y = 300 止まりの `क` でも右縦棒が y = 0 に
  届くため可、中央が −500 まで下りる `म` でも両側の
  縦棒が y = 0 で終わるため可）、下端350で吊り下がる
  `ग` では `TH004` です（実測）。`CapHeight` は上端
  1750が `head.yMax` になる `अ` だけ受け付け
  （`Contour[0].Extremes.Top` の代替可）、頭線の上端が
  1600の他は `TH004`、それでも `OS/2` の
  `sCapHeight` は0のままです（実測）。`XHeight` は
  7種全て `TH004`、`Descender` も y = −500
  （`head.yMin`）の `म` を含む7種全てで `TH004` です
  （実測）。`HorizontalBar.Middle` は `क`／`म`／`र`
  で受け付けられ（`Contour[0].Extremes.Bottom` の
  代替可）、`अ`／`ग` は `TH068`、`त`／`न` は `TH004`
  です（実測）。歯が基部バーの上にあり頭線バーが
  分離している `न` でも `TH004` です。
  `VerticalPair.Leftmost` は7種全てで受け付けられ、
  7種全てで `Contour[0].Extremes.Left` の代替に
  なります（実測）。例では扱いを揃えるため全輪郭を
  `Extremes` の Left／Bottom／Top で拘束しています。

読み戻して確認した値: グリフ順は
`['.notdef', 'uni0905', 'uni0915', 'uni0917', 'uni0924', 'uni0928', 'uni092E', 'uni0930', 'space']`、
cmap は Format 4／12 とも U+0020／U+0905／U+0915／
U+0917／U+0924／U+0928／U+092E／U+0930 の8件、外接
矩形は `अ` (200, 0, 1000, 1750)、`क` (200, 0, 1000,
1600)、`ग` (200, 350, 1000, 1600)、`त` (200, 0, 1000,
1600)、`न` (200, 0, 1000, 1600)、`म` (200, −500,
1000, 1600)、`र` (200, 0, 950, 1600)、命令長は
グリフ順に26／26／14／14／26／14／14バイト、`hmtx`
は7文字とも (1200, 200)、`space` (512, 0) です。
`head` 矩形は (100, −500, 1000, 1750)（xMin は
`.notdef`、yMin は `म`、xMax は幅1000の文字、yMax は
`अ` 由来）、`hhea` の ascent／descent 1750／−500、
`advanceWidthMax` 1200、`OS/2` の
`sTypoAscender`／`sTypoDescender` 1750／−500、
`usWinAscent`／`usWinDescent` 1750／500で、
`sxHeight` と `sCapHeight` はどちらも0です。出力に
GSUB／GPOS／GDEF／COLR／CPAL テーブルはありません。
全体チェックサムは `0xB1B0AFBA`（1596バイト）です。
実シェーパでの半形・結合字の形成・レーフ／ラカールの
配置・イー・マトラの並べ替え・ヌクタ合成・頭線の
接続・フォールバックと、ラスタライザでの描画は
未検証です。

## thai-letters.tsharp と outline-thai.json

```sh
python3 truesharp.py examples/thai-letters.tsharp \
  --outline-json examples/outline-thai.json \
  -o thai-letters.ttf
```

タイ文字 `ก`／`ข`／`ค`／`ง`／`จ`／`น`／`ม`（字面名）の
例です。輪郭は実演用多角形です。`ก` はカウンター付きの
胴が2本の脚で立ち上端1750、`ข` は細いカウンターと
ベースラインまで届く右縦棒（左部は y = 300 止まり）で
上端1600、`ค` は下端350で吊り下がり、`ง` は上バー・
右縦棒・下バー、`จ` は基部バーの上の歯（y = 0〜720）と
分離した上バー（y = 1380〜1600）、`น` は3本の縦棒で
中央だけ y = −500 まで下り両側は y = 0 で終わり、`ม` は
上バーとベースラインへの斜め画です。送り幅は7種とも
1200（`ม` は幅750に対し lsb／rsb 200／250 と意図的に
非対称、他は幅800に対し200／200）、`space` 512 です。

- **上下記号・声調記号の配置は行われません。** 7文字は
  それぞれ U+0E01／U+0E02／U+0E04／U+0E07／U+0E08／
  U+0E19／U+0E21 へバインドされるだけで、出力に GSUB／
  GPOS／GDEF テーブルはないため（実測）、上下の母音記号や
  声調記号の基字への配置・記号の重ね置き・子音結合の
  置換・タントゥカートによる無音化・サラ・アムの分解／
  合成はこのフォントでは行われません。文字列をそのまま
  グリフ名に書いても入らず、`กา`／`กิ`／`กี`／`กุ`、
  前置母音の `เก`／`แก`／`โก`／`ไก`（母音記号を子音の
  前に書く綴り）、`กำ` とその分解形 `กํา`
  （`ก`＋ニッカヒット＋サラ・アー）、`ก่`／`ก๊`／
  `ก์`（タントゥカート）／`กฺ`（ピントゥ）は post 名
  `_0E01_0E32`／`_0E01_0E34` 等／`_0E40_0E01` 等／
  `_0E01_0E33`／`_0E01_0E4D_0E32`／`_0E01_0E48`／
  `_0E01_0E4A`／`_0E01_0E4C`／`_0E01_0E3A` の死に
  グリフです（実測）。子音結合 `กร`／`กว`／`กล`／
  `ทร`／`อย`／`รร`／`กระ` も同様です。部品は別々に
  入ります。`กา` を `ก` と `า`、`เก` を `เ` と `ก`、
  `กำ` を `ก` と `ำ`、`กํา` を `ก` と `ํ` と `า` の隣に
  宣言すると文字列名は死んだまま共存し、部品がそれぞれの
  コードポイントへ入ります（実測）。
- **入る転写名がありません。** `ko-thai`／`kho-thai`／
  `ngo-thai`／`cho-thai`／`no-thai`／`mo-thai`、
  `ko-kai`／`kho-khai`／`kho-khwai`／`ngo-ngu`／
  `cho-chan`／`no-nu`／`mo-ma`、`koKai`／`khoKhai`／
  `khoKhwai`／`ngoNgu`／`choChan`／`noNu`／`moMa`、
  連結形 `kokai`／`khokhai`／`khokhwai`／`ngongu`／
  `chochan`／`nonu`／`moma`、`kothai`／`khothai`／
  `ngothai`／`chothai`／`nothai`／`mothai`、
  `kokai-thai`／`thaikokai`、裸の `ko`／`kho`／`ngo`／
  `cho`／`no`／`mo`、`thai`／`thailetterkokai`／
  `letterkokai`／`thai-kokai`／`thai-ko-kai`、母音・
  記号名 `saraaa`／`sara-aa`／`saraa`／`sarai`／
  `sara-i`／`saraii`／`saraam`／`sara-am`／`maiek`／
  `mai-ek`／`maitho`／`mai-tho`／`maitri`／
  `maichattawa`／`thanthakhat`／`nikhahit`／`phinthu`／
  `maihanakat`／`maitaikhu`／`sarae`／`sara-e`／
  `saraae`／`sarao`／`sara-o`／`saraaimaimuan`／
  `saraaimaimalai`／`lakkhangyao`／`yamakkan`、数字・
  記号・通貨名 `zerothai`／`one-thai`／`onethai`／
  `thaidigitone`／`digitone`／`baht`／`bahtthai`／
  `thai-baht`／`paiyannoi`／`maiyamok`／`fongman`／
  `angkhankhu`／`khomut`／`ru`／`lu`、`uni0E01`／
  `uni0E02`／`u0E01`／`u0E02`／`uni0E19`／`uni0E21` は
  全て cmap に入らない死にグリフです（実測）。`baht` も
  入らないので、バーツ記号は字面 `฿` でしか届きません。
  入るのは字面だけで、post 名は `uni0E01`／`uni0E02`／
  `uni0E04`／`uni0E07`／`uni0E08`／`uni0E19`／`uni0E21`
  になります（読み戻し実測）。つまり `uni0E01` は字面
  `ก` の行き先であって宣言して届く名前ではなく、
  `glyph("uni0E01")` と字面 `ก` の両宣言は post 名の
  衝突で `TH050` です（実測）。死に名前 `kokai` は字面
  `ก` の隣に警告なしで共存します（実測）。接尾辞付き
  字面 `ก.alt`／`ก.mark`／`ม.alt` も入らず post 名は
  `_0E01.alt`／`_0E01.mark`／`_0E21.alt` で、`ก.alt` は
  `ก` と共存します（実測）。同じ字面の二重宣言は
  `TH050` です（実測）。
- ブロックの残りも字面で入ります。子音 U+0E01〜U+0E2E の
  46件、パイヤンノーイとサラ・ア／マイ・ハンアーカート／
  サラ・アー／サラ・アム U+0E2F〜U+0E33 の5件、上下の
  母音記号とピントゥ U+0E34〜U+0E3A の7件、バーツ記号
  U+0E3F、前置母音とラックハンギャーオ／マイ・ヤモック
  U+0E40〜U+0E46 の7件、マイ・タイクー・声調記号・
  タントゥカート・ニッカヒット・ヤマッカン
  U+0E47〜U+0E4E の8件、フォンマンと数字と
  アンクハンカー／コームート U+0E4F〜U+0E5B の13件は
  全て `uni0Exx` の post 名で入ります（実測。未割り当ての
  U+0E3B〜U+0E3E は含めていません）。結合記号に送り幅0は
  コードポイントから自動では付きません。`ิ`／`ุ`／
  `่`／`์` を `metrics` なしで幅800・lsb 150 の輪郭で
  宣言すると全て送り幅1100になり、間隔母音 `า`／`เ` も
  同じく1100です（実測）ので、送り幅0は `metrics` に
  明示してください。タイ語は単語間に空白を置かないため
  語境界の制御が効きます。U+200B（ZWSP）は字面で宣言
  すれば入り、U+200C／U+200D も同様ですが、`zwsp`／
  `zwnj`／`zwj` は入りません（実測）。
- `OS/2` の `ulUnicodeRange` は 0x00000001／0／0／0、
  `ulCodePageRange` は 0／0 です。分離実測ではタイ `ก`
  単独でどちらも0（バーツ記号・タイ数字単独でも0／0）、
  `space` 単独で範囲ビット 0x1 とコードページ0、ラテン
  `A` 単独で 0x1 とコードページ 0x20000001 です（実測）。
  範囲ビットは `space` 由来で、タイのコードページ
  ビットは立ちません。
- **`metrics` 省略は非対称な `ม` だけずれます。** 全て
  省略しても警告なしで生成され、他の送り幅は再現され
  ますが、`ม` は rsb 250 が lsb 200 の鏡像でないため
  1200から1150へ落ちます（実測）。`ม` の送り幅4096は
  `TH202`、700は `TH201`＋`TH202` でどちらも生成され
  ます（実測）。
- アンカーは文字体系でなく形に合わせます。`Baseline`
  は `ก`／`ข`／`ง`／`จ`／`น`／`ม` で受け付けられ
  （6種とも `Contour[0].Extremes.Bottom` の代替可。
  左部が y = 300 止まりの `ข` でも右縦棒が y = 0 に
  届くため可、中央が −500 まで下りる `น` でも両側の
  縦棒が y = 0 で終わるため可）、下端350で吊り下がる
  `ค` では `TH004` です（実測）。`CapHeight` は上端
  1750が `head.yMax` になる `ก` だけ受け付け
  （`Contour[0].Extremes.Top` の代替可）、上端が1600の
  他は `TH004`、それでも `OS/2` の `sCapHeight` は0の
  ままです（実測）。`XHeight` は7種全て `TH004`、
  `Descender` も y = −500（`head.yMin`）の `น` を含む
  7種全てで `TH004` です（実測）。
  `HorizontalBar.Middle` は `ข`／`น`／`ม` で受け付け
  られ（`Contour[0].Extremes.Bottom` の代替可）、
  `ก`／`ค` は `TH068`、`ง`／`จ` は `TH004` です
  （実測）。歯が基部バーの上にあり上バーが分離している
  `จ` でも `TH004` です。`VerticalPair.Leftmost` は
  7種全てで受け付けられ、7種全てで
  `Contour[0].Extremes.Left` の代替になります（実測）。
  例では扱いを揃えるため全輪郭を `Extremes` の
  Left／Bottom／Top で拘束しています。

読み戻して確認した値: グリフ順は
`['.notdef', 'uni0E01', 'uni0E02', 'uni0E04', 'uni0E07', 'uni0E08', 'uni0E19', 'uni0E21', 'space']`、
cmap は Format 4／12 とも U+0020／U+0E01／U+0E02／
U+0E04／U+0E07／U+0E08／U+0E19／U+0E21 の8件、外接
矩形は `ก` (200, 0, 1000, 1750)、`ข` (200, 0, 1000,
1600)、`ค` (200, 350, 1000, 1600)、`ง` (200, 0, 1000,
1600)、`จ` (200, 0, 1000, 1600)、`น` (200, −500,
1000, 1600)、`ม` (200, 0, 950, 1600)、命令長は
グリフ順に26／26／14／14／26／14／14バイト、`hmtx`
は7文字とも (1200, 200)、`space` (512, 0) です。
`head` 矩形は (100, −500, 1000, 1750)（xMin は
`.notdef`、yMin は `น`、xMax は幅1000の文字、yMax は
`ก` 由来）、`hhea` の ascent／descent 1750／−500、
`advanceWidthMax` 1200、`OS/2` の
`sTypoAscender`／`sTypoDescender` 1750／−500、
`usWinAscent`／`usWinDescent` 1750／500で、
`sxHeight` と `sCapHeight` はどちらも0です。出力に
GSUB／GPOS／GDEF／COLR／CPAL テーブルはありません。
全体チェックサムは `0xB1B0AFBA`（1568バイト）です。
実シェーパでの上下記号・声調記号の配置と重ね置き・
前置母音の配置・サラ・アムの分解・タントゥカートの
無音化・子音結合の形成・ZWSP での語境界・
フォールバックと、ラスタライザでの描画は未検証です。

## hangul-syllables.tsharp と outline-hangul.json

```sh
python3 truesharp.py examples/hangul-syllables.tsharp \
  --outline-json examples/outline-hangul.json \
  -o hangul-syllables.ttf
```

ハングル音節 `가`／`나`／`다`／`라`／`마`／`바`／`사`
（字面名）の例です。輪郭は字母（ジャモ）部品から合成した
ものではなく実演用多角形です。`가` はカウンター付きの
胴が2本の脚で立ち上端1750、`나` は細いカウンターと
ベースラインまで届く右縦棒（左部は y = 300 止まり）で
上端1600、`다` は下端350で吊り下がり、`라` は上バー・
右縦棒・下バー、`마` は基部バーの上の歯（y = 0〜720）と
分離した上バー（y = 1380〜1600）、`바` は3本の縦棒で
中央だけ y = −500 まで下り両側は y = 0 で終わり、`사` は
上バーとベースラインへの斜め画です。送り幅は7種とも
1200（`사` は幅750に対し lsb／rsb 200／250 と意図的に
非対称、他は幅800に対し200／200）、`space` 512 です。
1200 はハングルで通常使う全角送り幅（＝UPEM 2048）では
ありませんが、その慣習は強制されません。`사` を送り幅
2048・rsb 1098 にすると警告なしで生成され、送り幅だけ
2048 にして rsb 250 を残すと `TH202` で生成されます
（実測）。

- **字母合成・分解は行われません。** 7音節はそれぞれ
  U+AC00／U+B098／U+B2E4／U+B77C／U+B9C8／U+BC14／
  U+C0AC へバインドされるだけで、出力に GSUB／GPOS／
  GDEF テーブルはないため（実測）、初声＋中声（＋終声）
  字母の音節への合成・音節の分解・互換字母の置換・
  声調記号の配置はこのフォントでは行われません。
  文字列をそのままグリフ名に書いても入らず、分解形
  `가`（U+1100 U+1161）／`한`
  （U+1112 U+1161 U+11AB）、互換字母の綴り `ㄱㅏ`
  （U+3131 U+314F）、音節＋終声の `각`
  （U+AC00 U+11A8）、2音節の `한글`／`가나` は post 名
  `_1100_1161`／`_1112_1161_11AB`／`_3131_314F`／
  `_AC00_11A8`／`_D55C_AE00`／`_AC00_B098` の死に
  グリフです（実測）。部品は別々に入ります。`가` を
  `ᄀ` と `ᅡ` と `가`、`한` を `ᄒ` と `ᅡ` と `ᆫ` と
  `한`、`ㄱㅏ` を `ㄱ` と `ㅏ` と `가` の隣に宣言すると
  文字列名は死んだまま共存し、部品がそれぞれの
  コードポイントへ入ります（実測）。合成済み音節と
  その分解形は別宣言であり、どちらも他方へ正規化
  されません（上記共存で実測）。
- **入る転写名がありません。** ローマ字表記 `ga`／`na`／
  `da`／`ra`／`ma`／`ba`／`sa`、`hangulga`／
  `ga-hangul`／`hangul-ga`／`syllablega`／
  `hangulsyllablega`／`gahangul`／
  `ga-hangul-syllable`／`hangul-syllable-ga`、`hangul`／
  `syllable`／`hangeul`／`hanguljamo`／`jamo`／
  `choseong`／`jungseong`／`jongseong`／`batchim`、
  字母名 `kiyeok`／`nieun`／`tikeut`／`rieul`／
  `mieum`／`pieup`／`sios`／`giyeok`／`giyeog`、
  `choseongkiyeok`／`jungseonga`／`jongseongkiyeok`／
  `hangulkiyeok`／`hangulletterkiyeok`／
  `letterkiyeok`／`kiyeokhangul`／`kiyeok-a`／
  `a-hangul`／`hangula`、フィラー・声調記号名
  `filler`／`choseongfiller`／`jungseongfiller`／
  `hangulfiller`／`hangulsingledottonemark`／
  `singledottonemark`／`doubledottonemark`／
  `tonemark`、ウォン記号名 `won`／`Won`／`wonsign`／
  `won-sign`／`wonhangul`／`hangulwon`／`koreanwon`／
  `won-kr`／`krw`／`KRW`、`uniAC00`／`uAC00`／
  `uniB098`／`uB098`／`uni1100`／`uni3131` は全て cmap
  に入らない死にグリフです（実測）。`won` も入らない
  ので、ウォン記号は字面 `₩`（U+20A9）でしか届き
  ません（全角 `￦` U+FFE6 も字面で入ります）。入る
  のは字面だけで、post 名は `uniAC00`／`uniB098`／
  `uniB2E4`／`uniB77C`／`uniB9C8`／`uniBC14`／
  `uniC0AC` になります（読み戻し実測）。つまり
  `uniAC00` は字面 `가` の行き先であって宣言して届く
  名前ではなく、`glyph("uniAC00")` と字面 `가` の
  両宣言は post 名の衝突で `TH050` です（実測）。
  死に名前 `ga` は字面 `가` の隣に警告なしで共存
  します（実測）。接尾辞付き字面 `가.alt`／`가.mark`／
  `사.alt` も入らず post 名は `_AC00.alt`／
  `_AC00.mark`／`_C0AC.alt` で、`가.alt` は `가` と
  共存します（実測）。同じ字面の二重宣言は `TH050`
  です（実測）。
- ブロックの残りも字面で入ります。音節
  U+AC00〜U+D7A3 の全11172件を空輪郭で一括宣言しても
  全て `uniXXXX` の post 名で入り、字母
  U+1100〜U+11FF の256件（フィラー U+115F／U+1160
  含む）、互換字母 U+3131〜U+318E の94件、字母拡張A
  U+A960〜U+A97C の29件、字母拡張B U+D7B0〜U+D7C6 と
  U+D7CB〜U+D7FB の72件、半角字母 U+FFA0〜U+FFBE・
  U+FFC2〜U+FFC7・U+FFCA〜U+FFCF・U+FFD2〜U+FFD7・
  U+FFDA〜U+FFDC の52件（半角フィラー U+FFA0 含む）、
  声調記号 U+302E／U+302F も全て入ります（実測。
  未割り当てのコードポイントは含めていません）。
  字母に送り幅はコードポイントから自動では付き
  ません。`ᄀ`／`ᅡ`／`ᆨ`／`ㄱ`／`ㅏ` を `metrics`
  なしで幅800・lsb 150 の輪郭で宣言すると全て
  送り幅1100です（実測）ので、送り幅0も全角も
  `metrics` に明示してください。
- `OS/2` の `ulUnicodeRange` は 0x00000001／0／0／0、
  `ulCodePageRange` は 0／0 です。分離実測では `가`
  単独でどちらも0（`힣`・`ㄱ`・`ᄀ`・`ᅡ`・`ᆨ`・`₩`・
  `￦`・半角字母・拡張A／B字母単独でも0／0）、
  `space` 単独で範囲ビット 0x1 とコードページ0、
  ラテン `A` 単独で 0x1 とコードページ 0x20000001
  です（実測）。範囲ビットは `space` 由来で、韓国語の
  コードページビットは立ちません。
- **`metrics` 省略は非対称な `사` だけずれます。** 全て
  省略しても警告なしで生成され、他の送り幅は再現され
  ますが、`사` は rsb 250 が lsb 200 の鏡像でないため
  1200から1150へ落ちます（実測）。`사` の送り幅4096は
  `TH202`、700は `TH201`＋`TH202` でどちらも生成され
  ます（実測）。
- アンカーは文字体系でなく形に合わせます。`Baseline`
  は `가`／`나`／`라`／`마`／`바`／`사` で受け付けられ
  （6種とも `Contour[0].Extremes.Bottom` の代替可。
  左部が y = 300 止まりの `나` でも右縦棒が y = 0 に
  届くため可、中央が −500 まで下りる `바` でも両側の
  縦棒が y = 0 で終わるため可）、下端350で吊り下がる
  `다` では `TH004` です（実測）。`CapHeight` は上端
  1750が `head.yMax` になる `가` だけ受け付け
  （`Contour[0].Extremes.Top` の代替可）、上端が1600の
  他は `TH004`、それでも `OS/2` の `sCapHeight` は0の
  ままです（実測）。`XHeight` は7種全て `TH004`、
  `Descender` も y = −500（`head.yMin`）の `바` を含む
  7種全てで `TH004` です（実測）。
  `HorizontalBar.Middle` は `나`／`바`／`사` で受け付け
  られ（`Contour[0].Extremes.Bottom` の代替可）、
  `가`／`다` は `TH068`、`라`／`마` は `TH004` です
  （実測）。歯が基部バーの上にあり上バーが分離している
  `마` でも `TH004` です。`VerticalPair.Leftmost` は
  7種全てで受け付けられ、7種全てで
  `Contour[0].Extremes.Left` の代替になります（実測）。
  例では扱いを揃えるため全輪郭を `Extremes` の
  Left／Bottom／Top で拘束しています。

読み戻して確認した値: グリフ順は
`['.notdef', 'uniAC00', 'uniB098', 'uniB2E4', 'uniB77C', 'uniB9C8', 'uniBC14', 'uniC0AC', 'space']`、
cmap は Format 4／12 とも U+0020／U+AC00／U+B098／
U+B2E4／U+B77C／U+B9C8／U+BC14／U+C0AC の8件、外接
矩形は `가` (200, 0, 1000, 1750)、`나` (200, 0, 1000,
1600)、`다` (200, 350, 1000, 1600)、`라` (200, 0, 1000,
1600)、`마` (200, 0, 1000, 1600)、`바` (200, −500,
1000, 1600)、`사` (200, 0, 950, 1600)、命令長は
グリフ順に26／26／14／14／26／14／14バイト、`hmtx`
は7音節とも (1200, 200)、`space` (512, 0) です。
`head` 矩形は (100, −500, 1000, 1750)（xMin は
`.notdef`、yMin は `바`、xMax は幅1000の音節、yMax は
`가` 由来）、`hhea` の ascent／descent 1750／−500、
`advanceWidthMax` 1200、`OS/2` の
`sTypoAscender`／`sTypoDescender` 1750／−500、
`usWinAscent`／`usWinDescent` 1750／500で、
`sxHeight` と `sCapHeight` はどちらも0です。出力に
GSUB／GPOS／GDEF／COLR／CPAL テーブルはありません。
全体チェックサムは `0xB1B0AFBA`（1608バイト）です。
実シェーパでの字母合成・分解・NFC／NFD 正規化・
互換字母の扱い・フィラー挿入・声調記号の配置・
フォールバックと、ラスタライザでの描画（縦書き
含む）は未検証です。

## georgian-letters.tsharp と outline-georgian.json

```sh
python3 truesharp.py examples/georgian-letters.tsharp \
  --outline-json examples/outline-georgian.json \
  -o georgian-letters.ttf
```

ジョージア文字（ムヘドルリ）`ა`／`ბ`／`გ`／`დ`／`ე`／
`ვ`／`ზ`（字面名）の例です。輪郭は実演用多角形で、
ジョージア文字の字形ではありません。`ა` はカウンター
付きの胴が2本の脚で立ち上端1750、`ბ` は細い
カウンターとベースラインまで届く右縦棒（左部は
y = 300 止まり）で上端1600、`გ` は下端350で
吊り下がり、`დ` は上バー・右縦棒・下バー、`ე` は
基部バーの上の歯（y = 0〜720）と分離した上バー
（y = 1380〜1600）、`ვ` は3本の縦棒で中央だけ
y = −500 まで下り両側は y = 0 で終わり、`ზ` は
上バーとベースラインへの斜め画です。送り幅は7種とも
1200（`ზ` は幅750に対し lsb／rsb 200／250 と意図的に
非対称、他は幅800に対し200／200）、`space` 512 です。

- **大文字・書体間の変換は行われません。** 7文字は
  それぞれ U+10D0〜U+10D6 へバインドされるだけで、
  出力に GSUB／GPOS／GDEF テーブルはないため
  （実測）、ムヘドルリ `ა` からムタヴルリ大文字
  `Ა`（U+1C90）、アソムタヴルリ `Ⴀ`（U+10A0）、
  ヌスフリ `ⴀ`（U+2D00）への変換・スモールキャップ
  置換・結合記号の配置はこのフォントでは行われ
  ません。大文字・小文字変換とシェーピングは
  テキストエンジン側の仕事で、未検証です。他の
  書体は別々に入ります。`ა`／`Ა`／`Ⴀ`／`ⴀ` を
  並べて宣言すると U+10D0／U+1C90／U+10A0／U+2D00
  へそれぞれ入ります（実測）。文字列をそのまま
  グリフ名に書いても入らず、`ააბ`、`აბგ`、
  結合ダイアレシス付きの `ა̈`（U+10D0 U+0308）、
  `Აა`（U+1C90 U+10D0）、`Ⴀⴀ`（U+10A0 U+2D00）は
  post 名 `_10D0_10D0_10D1`／`_10D0_10D1_10D2`／
  `_10D0_0308`／`_1C90_10D0`／`_10A0_2D00` の死に
  グリフです（実測）。部品は別々に入ります。
  `ააბ` を `ა` と `ბ`、`Აა` を `Ა` と `ა`、`Ⴀⴀ` を
  `Ⴀ` と `ⴀ`、ダイアレシス付き文字列を `ა` の隣に
  宣言すると文字列名は死んだまま共存し、部品が
  それぞれのコードポイントへ入ります（実測）。
- **入る転写名がありません。** 文字名 `an`／`ban`／
  `gan`／`don`／`en`／`vin`／`zen`／`tan`／`in`／
  `kan`／`las`／`man`／`nar`／`on`／`par`／`zhar`／
  `rae`／`san`／`tar`／`un`／`phar`／`khar`／
  `ghan`／`qar`／`shin`／`chin`／`can`／`jil`／
  `cil`／`char`／`xan`／`jhan`／`hae`／`he`／`hie`／
  `we`／`har`／`hoe`／`fi`／`yn`／`elifi`／`ain`／
  `aen`（`fi` も入らず、fi 合字へも届きません）、
  書体名 `georgianan`／`an-georgian`／
  `georgian-an`／`angeorgian`／`georgian`／
  `mkhedruli`／`mtavruli`／`asomtavruli`／
  `nuskhuri`／`anmkhedruli`／`mkhedrulian`／
  `capitalan`／`an.capital`／`An`／`AN`／`Ban`／
  `a-georgian`／`georgian-a`／`letteran`／
  `anletter`、ラリ記号名 `lari`／`Lari`／
  `larisign`／`lari-sign`／`gel`／`GEL`／
  `georgianlari`、`uni10D0`／`u10D0`／`uni1C90`／
  `uni10A0`／`uni2D00`／`uni20BE` は全て cmap に
  入らない死にグリフです（実測）。`lari` も入らない
  ので、ラリ記号は字面 `₾`（U+20BE）でしか届き
  ません。入るのは字面だけで、post 名は `uni10D0`／
  `uni10D1`／`uni10D2`／`uni10D3`／`uni10D4`／
  `uni10D5`／`uni10D6` になります（読み戻し実測）。
  つまり `uni10D0` は字面 `ა` の行き先であって
  宣言して届く名前ではなく、`glyph("uni10D0")` と
  字面 `ა` の両宣言は post 名の衝突で `TH050` です
  （実測）。死に名前 `an` は字面 `ა` の隣に警告なし
  で共存します（実測）。接尾辞付き字面 `ა.alt`／
  `ა.capital`／`ა.sc`／`ა.smcp` も入らず post 名は
  `_10D0.alt`／`_10D0.capital`／`_10D0.sc`／
  `_10D0.smcp` です（実測）。同じ字面の二重宣言は
  `TH050` です（実測）。
- ブロックの残りも字面で入ります。アソムタヴルリ
  大文字 U+10A0〜U+10C5 と U+10C7・U+10CD の40件、
  ムヘドルリ U+10D0〜U+10FA と段落区切り U+10FB・
  修飾文字 U+10FC・U+10FD〜U+10FF の48件、
  ムタヴルリ大文字 U+1C90〜U+1CBA と
  U+1CBD〜U+1CBF の46件、ヌスフリ小文字
  U+2D00〜U+2D25 と U+2D27・U+2D2D の40件、ラリ
  記号 U+20BE も全て `uniXXXX` の post 名で入り
  ます（実測。未割り当てのコードポイントは含めて
  いません）。送り幅はコードポイントから自動では
  付きません。`ჼ`（U+10FC）／`჻`（U+10FB）／`ა`／
  `Ა`／`Ⴀ`／`ⴀ` を `metrics` なしで幅800・lsb 150
  の輪郭で宣言すると全て送り幅1100です（実測）
  ので、修飾文字の送り幅0等は `metrics` に明示
  してください。
- `OS/2` の `ulUnicodeRange` は 0x00000001／0／0／0、
  `ulCodePageRange` は 0／0 です。分離実測では `ა`
  単独でどちらも0（`Ა`・`Ⴀ`・`ⴀ`・`₾`・`ჼ`・`჻`
  単独でも0／0）、`space` 単独で範囲ビット 0x1 と
  コードページ0、ラテン `A` 単独で 0x1 と
  コードページ 0x20000001 です（実測）。範囲
  ビットは `space` 由来で、ジョージア文字の
  コードページビットは立ちません。
- **`metrics` 省略は非対称な `ზ` だけずれます。**
  全て省略しても警告なしで生成され、他の送り幅は
  再現されますが、`ზ` は rsb 250 が lsb 200 の
  鏡像でないため1200から1150へ落ちます（実測）。
  `ზ` の送り幅4096は `TH202`、700は
  `TH201`＋`TH202` でどちらも生成されます（実測）。
- アンカーは文字体系でなく形に合わせます。
  `Baseline` は `ა`／`ბ`／`დ`／`ე`／`ვ`／`ზ` で
  受け付けられ（6種とも
  `Contour[0].Extremes.Bottom` の代替可。左部が
  y = 300 止まりの `ბ` でも右縦棒が y = 0 に届く
  ため可、中央が −500 まで下りる `ვ` でも両側の
  縦棒が y = 0 で終わるため可）、下端350で
  吊り下がる `გ` では `TH004` です（実測）。
  `CapHeight` は上端1750が `head.yMax` になる `ა`
  だけ受け付け（`Contour[0].Extremes.Top` の代替
  可）、上端が1600の他は `TH004`、それでも `OS/2`
  の `sCapHeight` は0のままです（実測）。`XHeight`
  は7種全て `TH004`、`Descender` も y = −500
  （`head.yMin`）の `ვ` を含む7種全てで `TH004`
  です（実測）。`HorizontalBar.Middle` は `ბ`／
  `ვ`／`ზ` で受け付けられ
  （`Contour[0].Extremes.Bottom` の代替可）、
  `ა`／`გ` は `TH068`、`დ`／`ე` は `TH004` です
  （実測）。歯が基部バーの上にあり上バーが分離
  している `ე` でも `TH004` です。
  `VerticalPair.Leftmost` は7種全てで受け付けられ、
  7種全てで `Contour[0].Extremes.Left` の代替に
  なります（実測）。例では扱いを揃えるため全輪郭を
  `Extremes` の Left／Bottom／Top で拘束しています。

読み戻して確認した値: グリフ順は
`['.notdef', 'uni10D0', 'uni10D1', 'uni10D2', 'uni10D3', 'uni10D4', 'uni10D5', 'uni10D6', 'space']`、
cmap は Format 4／12 とも U+0020 と U+10D0〜U+10D6
の8件、外接矩形は `ა` (200, 0, 1000, 1750)、
`ბ` (200, 0, 1000, 1600)、`გ` (200, 350, 1000,
1600)、`დ` (200, 0, 1000, 1600)、`ე` (200, 0,
1000, 1600)、`ვ` (200, −500, 1000, 1600)、
`ზ` (200, 0, 950, 1600)、命令長はグリフ順に
26／26／14／14／26／14／14バイト、`hmtx` は7文字
とも (1200, 200)、`space` (512, 0) です。`head`
矩形は (100, −500, 1000, 1750)（xMin は
`.notdef`、yMin は `ვ`、xMax は幅1000の文字、yMax
は `ა` 由来）、`hhea` の ascent／descent
1750／−500、`advanceWidthMax` 1200、`OS/2` の
`sTypoAscender`／`sTypoDescender` 1750／−500、
`usWinAscent`／`usWinDescent` 1750／500で、
`sxHeight` と `sCapHeight` はどちらも0です。出力に
GSUB／GPOS／GDEF／COLR／CPAL テーブルはありません。
全体チェックサムは `0xB1B0AFBA`（1488バイト）です。
実シェーパでの大文字・小文字変換（ムヘドルリ／
ムタヴルリ／アソムタヴルリ／ヌスフリ間）・
スモールキャップ置換・結合記号の配置・
フォールバックと、ラスタライザでの描画（縦書き
含む）は未検証です。

## armenian-letters.tsharp と outline-armenian.json

```sh
python3 truesharp.py examples/armenian-letters.tsharp \
  --outline-json examples/outline-armenian.json \
  -o armenian-letters.ttf
```

アルメニア文字（小文字）`ա`／`բ`／`գ`／`դ`／`ե`／
`զ`／`է`（字面名）の例です。輪郭は実演用多角形で、
アルメニア文字の字形ではありません。`ա` はカウンター
付きの胴が2本の脚で立ち上端1700、`բ` は細い
カウンターとベースラインまで届く右縦棒（左部は
y = 300 止まり）で上端1550、`գ` は下端400で
吊り下がり、`դ` は上バー・右縦棒・下バー、`ե` は
基部バーの上の歯（y = 0〜700）と分離した上バー
（y = 1330〜1550）、`զ` は3本の縦棒で中央だけ
y = −450 まで下り両側は y = 0 で終わり、`է` は
上バーとベースラインへの斜め画です。送り幅は7種とも
1200（`է` は幅700に対し lsb／rsb 200／300 と意図的に
非対称、他は幅800に対し200／200）、`space` 512 です。

- **大文字変換・合字置換は行われません。** 7文字は
  それぞれ U+0561〜U+0567 へバインドされるだけで、
  出力に GSUB／GPOS／GDEF テーブルはないため
  （実測）、`ա` から大文字 `Ա`（U+0531）への変換、
  `ե`＋`ւ`（U+0565 U+0582）から合字 `և`（U+0587）
  への置換・スモールキャップ置換・結合記号の配置は
  このフォントでは行われません。大文字・小文字変換と
  シェーピングはテキストエンジン側の仕事で、未検証
  です。他の形は別々に入ります。`ա`／`Ա`／`և`／
  ドラム記号 `֏`（U+058F）を並べて宣言すると
  U+0561／U+0531／U+0587／U+058F へそれぞれ入ります
  （実測）。文字列をそのままグリフ名に書いても
  入らず、`աաբ`、`աբգ`、`եւ`（U+0565 U+0582）、
  `Աա`（U+0531 U+0561）、結合ダイアレシス付きの
  `ա̈`（U+0561 U+0308）は post 名
  `_0561_0561_0562`／`_0561_0562_0563`／`_0565_0582`／
  `_0531_0561`／`_0561_0308` の死にグリフです
  （実測）。部品は別々に入ります。`եւ` を `ե` と
  `ւ`、ダイアレシス付き文字列を `ա` の隣に宣言
  すると文字列名は死んだまま共存し、部品がそれぞれの
  コードポイントへ入ります（実測）。
- **入る転写名がありません。** 文字名 `ayb`／`ben`／
  `gim`／`da`／`ech`／`za`／`eh`／`et`／`to`／
  `zhe`／`ini`／`liwn`／`xeh`／`ca`／`ken`／`ho`／
  `ja`／`ghad`／`cheh`／`men`／`yi`／`now`／`sha`／
  `vo`／`cha`／`peh`／`jheh`／`ra`／`seh`／`vew`／
  `tiwn`／`reh`／`co`／`yiwn`／`piwr`／`keh`／`oh`／
  `feh`、書体・大小名 `Ayb`／`Ben`／`AYB`／
  `ayb-armenian`／`armenian-ayb`／`armenianayb`／
  `armenian`／`aybarmenian`／`capitalayb`／
  `ayb.capital`／`a-armenian`／`armenian-a`／
  `letterayb`／`aybletter`／`smallayb`／`ayb.small`、
  合字・ドラム名 `echyiwn`／`ech-yiwn`／`ech_yiwn`／
  `ev`／`dram`／`Dram`／`dramsign`／`dram-sign`／
  `amd`／`AMD`／`armeniandram`／`mennow`／`menech`／
  `menini`／`vewnow`／`menxeh`、`uni0561`／`u0561`／
  `uni0531`／`uni0587`／`uni058F`／`uniFB13` は全て
  cmap に入らない死にグリフです（実測）。`dram` も
  `ev` も入らないので、ドラム記号は字面 `֏`
  （U+058F）、ech-yiwn 合字は字面 `և`（U+0587）で
  しか届きません。入るのは字面だけで、post 名は
  `uni0561`／`uni0562`／`uni0563`／`uni0564`／
  `uni0565`／`uni0566`／`uni0567` になります
  （読み戻し実測）。つまり `uni0561` は字面 `ա` の
  行き先であって宣言して届く名前ではなく、
  `glyph("uni0561")` と字面 `ա` の両宣言は post 名の
  衝突で `TH050` です（実測）。死に名前 `ayb` は字面
  `ա` の隣に警告なしで共存します（実測）。接尾辞付き
  字面 `ա.alt`／`ա.capital`／`ա.sc`／`ա.smcp` も
  入らず post 名は `_0561.alt`／`_0561.capital`／
  `_0561.sc`／`_0561.smcp` です（実測）。同じ字面の
  二重宣言は `TH050` です（実測）。
- ブロックの残りも字面で入ります。大文字
  U+0531〜U+0556 の38件、修飾文字・約物
  U+0559〜U+055F の7件、転倒 ayb・小文字・
  ech-yiwn 合字・yi with stroke U+0560〜U+0588 の
  41件、句点 U+0589・ハイフン U+058A・永遠記号
  U+058D／U+058E・ドラム記号 U+058F の5件、
  提示形合字 U+FB13〜U+FB17 の5件も全て
  `uniXXXX` の post 名で入ります（実測。未割り当ての
  コードポイントは含めていません）。送り幅は
  コードポイントから自動では付きません。`ՙ`
  （U+0559）／`ա`／`Ա`／`և`／`֏`／`ե` を
  `metrics` なしで幅800・lsb 150 の輪郭で宣言
  すると全て送り幅1100です（実測）ので、修飾文字の
  送り幅0等は `metrics` に明示してください。
- `OS/2` の `ulUnicodeRange` は 0x00000001／0／0／0、
  `ulCodePageRange` は 0／0 です。分離実測では `ա`
  単独でどちらも0（`Ա`・`և`・`֏`・`ՙ` 単独でも
  0／0）、`space` 単独で範囲ビット 0x1 と
  コードページ0、ラテン `A` 単独で 0x1 と
  コードページ 0x20000001 です（実測）。範囲
  ビットは `space` 由来で、アルメニア文字の
  コードページビットは立ちません。
- **`metrics` 省略は非対称な `է` だけずれます。**
  全て省略しても警告なしで生成され、他の送り幅は
  再現されますが、`է` は rsb 300 が lsb 200 の
  鏡像でないため1200から1100へ落ちます（実測）。
  `է` の送り幅4096は `TH202`、700は
  `TH201`＋`TH202` でどちらも生成されます（実測）。
- アンカーは文字体系でなく形に合わせます。
  `Baseline` は `ա`／`բ`／`դ`／`ե`／`զ`／`է` で
  受け付けられ（6種とも
  `Contour[0].Extremes.Bottom` の代替可。左部が
  y = 300 止まりの `բ` でも右縦棒が y = 0 に届く
  ため可、中央が −450 まで下りる `զ` でも両側の
  縦棒が y = 0 で終わるため可）、下端400で
  吊り下がる `գ` では `TH004` です（実測）。
  `CapHeight` は上端1700が `head.yMax` になる `ա`
  だけ受け付け（`Contour[0].Extremes.Top` の代替
  可）、上端が1550の他は `TH004`、それでも `OS/2`
  の `sCapHeight` は0のままです（実測）。`XHeight`
  は7種全て `TH004`、`Descender` も y = −450
  （`head.yMin`）の `զ` を含む7種全てで `TH004`
  です（実測）。`HorizontalBar.Middle` は `բ`／
  `զ`／`է` で受け付けられ
  （`Contour[0].Extremes.Bottom` の代替可）、
  `ա`／`գ` は `TH068`、`դ`／`ե` は `TH004` です
  （実測）。歯が基部バーの上にあり上バーが分離
  している `ե` でも `TH004` です。
  `VerticalPair.Leftmost` は7種全てで受け付けられ、
  7種全てで `Contour[0].Extremes.Left` の代替に
  なります（実測）。例では扱いを揃えるため全輪郭を
  `Extremes` の Left／Bottom／Top で拘束しています。

読み戻して確認した値: グリフ順は
`['.notdef', 'uni0561', 'uni0562', 'uni0563', 'uni0564', 'uni0565', 'uni0566', 'uni0567', 'space']`、
cmap は Format 4／12 とも U+0020 と U+0561〜U+0567
の8件、外接矩形は `ա` (200, 0, 1000, 1700)、
`բ` (200, 0, 1000, 1550)、`գ` (200, 400, 1000,
1550)、`դ` (200, 0, 1000, 1550)、`ե` (200, 0,
1000, 1550)、`զ` (200, −450, 1000, 1550)、
`է` (200, 0, 900, 1550)、命令長はグリフ順に
26／26／14／14／26／14／14バイト、`hmtx` は7文字
とも (1200, 200)、`space` (512, 0) です。`head`
矩形は (100, −450, 1000, 1700)（xMin は
`.notdef`、yMin は `զ`、xMax は幅1000の文字、yMax
は `ա` 由来）、`hhea` の ascent／descent
1700／−450、`advanceWidthMax` 1200、`OS/2` の
`sTypoAscender`／`sTypoDescender` 1700／−450、
`usWinAscent`／`usWinDescent` 1700／450で、
`sxHeight` と `sCapHeight` はどちらも0です。出力に
GSUB／GPOS／GDEF／COLR／CPAL テーブルはありません。
全体チェックサムは `0xB1B0AFBA`（1488バイト）です。
実シェーパでの大文字・小文字変換・合字置換
（`ե`＋`ւ`→`և`）・スモールキャップ置換・結合
記号の配置・フォールバックと、ラスタライザでの
描画（縦書き含む）は未検証です。

## ethiopic-syllables.tsharp と outline-ethiopic.json

```sh
python3 truesharp.py examples/ethiopic-syllables.tsharp \
  --outline-json examples/outline-ethiopic.json \
  -o ethiopic-syllables.ttf
```

エチオピア文字（音節文字）`ሀ`／`ሁ`／`ሂ`／`ሃ`／`ሄ`／
`ህ`／`ሆ`（ha 系列の母音順、字面名）の例です。輪郭は
実演用多角形で、エチオピア文字の字形ではありません。
`ሀ` はカウンター付きの胴が2本の脚で立ち上端1650、
`ሁ` は細いカウンターとベースラインまで届く右縦棒
（左部は y = 280 止まり）で上端1500、`ሂ` は下端380で
吊り下がり、`ሃ` は上バー・右縦棒・下バー、`ሄ` は
基部バーの上の歯（y = 0〜680）と分離した上バー
（y = 1290〜1500）、`ህ` は3本の縦棒で中央だけ
y = −420 まで下り両側は y = 0 で終わり、`ሆ` は
上バーとベースラインへの斜め画です。送り幅は7種とも
1200（`ሆ` は幅720に対し lsb／rsb 200／280 と意図的に
非対称、他は幅800に対し200／200）、`space` 512 です。

- **音節の合成・分解は行われません。** 7音節は
  それぞれ U+1200〜U+1206 へバインドされるだけで、
  出力に GSUB／GPOS／GDEF テーブルはないため
  （実測）、部品から音節を作ること、`ሀ` を子音と
  母音へ分けること、結合記号（重音記号 U+135F 等）の
  配置、エチオピア文字の単語間隔 `፡`（U+1361）を
  `space` の代わりに使うことはこのフォントでは
  行われません。シェーピングはテキストエンジン側の
  仕事で、未検証です。他の形は別々に入ります。
  `ሀ`／hoa 音節 `ሇ`（U+1207）／単語間隔 `፡`／句点
  `።`（U+1362）／数字1 `፩`（U+1369）を並べて宣言
  すると U+1200／U+1207／U+1361／U+1362／U+1369 へ
  それぞれ入ります（実測）。文字列をそのままグリフ名に
  書いても入らず、`ሀሀሁ`、`ሀሁሂ`、`ሃሄ`、結合
  重音記号付きの `ሀ፟`（U+1200 U+135F）、単語間隔付きの
  `ሀ፡`（U+1200 U+1361）は post 名
  `_1200_1200_1201`／`_1200_1201_1202`／`_1203_1204`／
  `_1200_135F`／`_1200_1361` の死にグリフです
  （実測）。部品は別々に入ります。`ሀሁሂ` を `ሀ` と
  `ሁ` と `ሂ`、`ሃሄ` を `ሃ` と `ሄ`、`ሀ፡` を `ሀ` と
  `፡`、重音記号付き文字列を `ሀ` の隣に宣言すると
  文字列名は死んだまま共存し、部品がそれぞれの
  コードポイントへ入ります（実測）。
- **入る転写名がありません。** 音節名 `ha`／`hu`／
  `hi`／`haa`／`hee`／`he`／`ho`／`hoa`／`hha`／
  `la`／`ma`／`sa`／`ra`／`ba`／`ta`／`na`／`ka`／
  `wa`／`za`／`ya`／`da`／`ga`／`pa`／`fa`／`va`／
  `qa`／`xa`／`ca`／`ja`／`nya`／`tza`／`tsa`／
  `ppa`、書体名 `Ha`／`HA`／`Hu`／`ha-ethiopic`／
  `ethiopic-ha`／`ethiopicha`／`haethiopic`／
  `ethiopic`／`amharic`／`geez`／`fidel`／
  `syllableha`／`ha-syllable`／`letterha`／
  `ha-letter`／`capitalha`／`ha.capital`／`smallha`、
  約物・数字・ブル名 `wordspace`／
  `ethiopicwordspace`／`word-space`／
  `ethiopic-wordspace`／`fullstop`／
  `ethiopicfullstop`／`sectionmark`／`digitone`／
  `ethiopicdigitone`／`numberten`／`birr`／`Birr`／
  `ETB`／`etb`／`ethiopianbirr`／`gemination`／
  `vowellength`、`uni1200`／`u1200`／`uni1207`／
  `uni1361`／`uni1362`／`uni1369`／`uni135F`／
  `uni2D80`／`uniAB01` は全て cmap に入らない
  死にグリフです（実測）。`wordspace` も `birr` も
  入らないので、単語間隔は字面 `፡`（U+1361）でしか
  届きません。入るのは字面だけで、post 名は
  `uni1200`／`uni1201`／`uni1202`／`uni1203`／
  `uni1204`／`uni1205`／`uni1206` になります
  （読み戻し実測）。つまり `uni1200` は字面 `ሀ` の
  行き先であって宣言して届く名前ではなく、
  `glyph("uni1200")` と字面 `ሀ` の両宣言は post 名の
  衝突で `TH050` です（実測）。死に名前 `ha` は字面
  `ሀ` の隣に警告なしで共存します（実測）。接尾辞付き
  字面 `ሀ.alt`／`ሀ.capital`／`ሀ.sc`／`ሀ.smcp` も
  入らず post 名は `_1200.alt`／`_1200.capital`／
  `_1200.sc`／`_1200.smcp` です（実測）。同じ字面の
  二重宣言は `TH050` です（実測）。
- ブロックの残りも字面で入ります。エチオピア文字
  ブロックの割り当て済み358件（音節 U+1200〜U+1248 と
  欠番のある音節範囲 U+135A まで、結合記号・約物・
  数字 U+135D〜U+137C）、Supplement
  U+1380〜U+1399 の26件、Extended（U+2D80〜U+2DDE
  の割り当て済み79件）、Extended-A（U+AB01〜U+AB2E
  の割り当て済み32件）、Extended-B（U+1E7E0〜
  U+1E7FE の割り当て済み28件、cmap Format 12 で
  `uXXXXX` の post 名）も入ります（実測。BMP 内は
  `uniXXXX` の post 名、未割り当てのコードポイントは
  含めていません）。送り幅はコードポイントから
  自動では付きません。結合重音記号（U+135F）／`ሀ`／
  `ሇ`／`፡`／`።`／`፩` を `metrics` なしで幅800・
  lsb 150 の輪郭で宣言すると全て送り幅1100です
  （実測）ので、結合記号の送り幅0等は `metrics` に
  明示してください。
- `OS/2` の `ulUnicodeRange` は 0x00000001／0／0／0、
  `ulCodePageRange` は 0／0 です。分離実測では `ሀ`
  単独でどちらも0（`ሇ`・`፡`・`፩`・結合記号単独でも
  0／0）、`space` 単独で範囲ビット 0x1 と
  コードページ0、ラテン `A` 単独で 0x1 と
  コードページ 0x20000001 です（実測）。範囲
  ビットは `space` 由来で、エチオピア文字の
  コードページビットは立ちません。
- **`metrics` 省略は非対称な `ሆ` だけずれます。**
  全て省略しても警告なしで生成され、他の送り幅は
  再現されますが、`ሆ` は rsb 280 が lsb 200 の
  鏡像でないため1200から1120へ落ちます（実測）。
  `ሆ` の送り幅4096は `TH202`、700は
  `TH201`＋`TH202` でどちらも生成されます（実測）。
- アンカーは文字体系でなく形に合わせます。
  `Baseline` は `ሀ`／`ሁ`／`ሃ`／`ሄ`／`ህ`／`ሆ` で
  受け付けられ（6種とも
  `Contour[0].Extremes.Bottom` の代替可。左部が
  y = 280 止まりの `ሁ` でも右縦棒が y = 0 に届く
  ため可、中央が −420 まで下りる `ህ` でも両側の
  縦棒が y = 0 で終わるため可）、下端380で
  吊り下がる `ሂ` では `TH004` です（実測）。
  `CapHeight` は上端1650が `head.yMax` になる `ሀ`
  だけ受け付け（`Contour[0].Extremes.Top` の代替
  可）、上端が1500の他は `TH004`、それでも `OS/2`
  の `sCapHeight` は0のままです（実測）。`XHeight`
  は7種全て `TH004`、`Descender` も y = −420
  （`head.yMin`）の `ህ` を含む7種全てで `TH004`
  です（実測）。`HorizontalBar.Middle` は `ሁ`／
  `ህ`／`ሆ` で受け付けられ
  （`Contour[0].Extremes.Bottom` の代替可）、
  `ሀ`／`ሂ` は `TH068`、`ሃ`／`ሄ` は `TH004` です
  （実測）。歯が基部バーの上にあり上バーが分離
  している `ሄ` でも `TH004` です。
  `VerticalPair.Leftmost` は7種全てで受け付けられ、
  7種全てで `Contour[0].Extremes.Left` の代替に
  なります（実測）。例では扱いを揃えるため全輪郭を
  `Extremes` の Left／Bottom／Top で拘束しています。

読み戻して確認した値: グリフ順は
`['.notdef', 'uni1200', 'uni1201', 'uni1202', 'uni1203', 'uni1204', 'uni1205', 'uni1206', 'space']`、
cmap は Format 4／12 とも U+0020 と U+1200〜U+1206
の8件、外接矩形は `ሀ` (200, 0, 1000, 1650)、
`ሁ` (200, 0, 1000, 1500)、`ሂ` (200, 380, 1000,
1500)、`ሃ` (200, 0, 1000, 1500)、`ሄ` (200, 0,
1000, 1500)、`ህ` (200, −420, 1000, 1500)、`ሆ`
(200, 0, 920, 1500)、命令長はグリフ順に
26／26／14／14／26／14／14バイト、`hmtx` は7音節
とも (1200, 200)、`space` (512, 0) です。`head`
矩形は (100, −420, 1000, 1650)（xMin は
`.notdef`、yMin は `ህ`、xMax は幅1000の音節、yMax
は `ሀ` 由来）、`hhea` の ascent／descent
1650／−420、`advanceWidthMax` 1200、`OS/2` の
`sTypoAscender`／`sTypoDescender` 1650／−420、
`usWinAscent`／`usWinDescent` 1650／420で、
`sxHeight` と `sCapHeight` はどちらも0です。出力に
GSUB／GPOS／GDEF／COLR／CPAL テーブルはありません。
全体チェックサムは `0xB1B0AFBA`（1484バイト）です。
実シェーパでの音節合成・結合記号の配置・単語間隔の
扱い・フォールバックと、ラスタライザでの描画
（縦書き含む）は未検証です。

## runic-letters.tsharp と outline-runic.json

```sh
python3 truesharp.py examples/runic-letters.tsharp \
  --outline-json examples/outline-runic.json \
  -o runic-letters.ttf
```

ルーン文字 `ᚠ`／`ᚢ`／`ᚦ`／`ᚨ`／`ᚱ`／`ᚲ`／`ᚷ`
（fehu／uruz／thurisaz／ansuz／raido／kauna／gebo、
字面名）の例です。輪郭は実演用多角形で、ルーン文字の
字形ではありません。`ᚠ` はカウンター付きの胴が2本の
脚で立ち上端1650、`ᚢ` は細いカウンターとベースライン
まで届く右縦棒（左部は y = 280 止まり）で上端1500、
`ᚦ` は下端380で吊り下がり、`ᚨ` は上バー・右縦棒・
下バー、`ᚱ` は基部バーの上の歯（y = 0〜700）と
分離した上バー（y = 1280〜1500）、`ᚲ` は3本の縦棒で
中央だけ y = −420 まで下り両側は y = 0 で終わり、
`ᚷ` は上バーとベースラインへの斜め画です。送り幅は
7種とも1200（`ᚷ` は幅720に対し lsb／rsb 200／280 と
意図的に非対称、他は幅800に対し200／200）、
`space` 512 です。

- **結合ルーンの合成は行われません。** 7文字は
  それぞれ U+16A0／U+16A2／U+16A6／U+16A8／U+16B1／
  U+16B2／U+16B7 へバインドされるだけで、出力に
  GSUB／GPOS／GDEF テーブルはないため（実測）、
  ルーン同士を結合ルーンへつなぐこと、単一約物
  `᛫`（U+16EB）を `space` の代わりに使うこと、
  長枝・短枝の異体字間変換はこのフォントでは
  行われません。シェーピングはテキストエンジン側の
  仕事で、未検証です。他の形は別々に入ります。
  `ᚠ`／V字 `ᚡ`（U+16A1）／単一約物 `᛫`／複数約物
  `᛬`（U+16EC）／アーラウグ記号 `ᛮ`（U+16EE）を
  並べて宣言すると U+16A0／U+16A1／U+16EB／U+16EC／
  U+16EE へそれぞれ入ります（実測）。文字列をそのまま
  グリフ名に書いても入らず、`ᚠᚢ`、`ᚠᚢᚦ`、`ᚨᚱ`、
  単一約物付きの `ᚠ᛫`（U+16A0 U+16EB）、ZWJ 付きの
  `ᚠ`＋U+200D＋`ᚢ` は post 名 `_16A0_16A2`／
  `_16A0_16A2_16A6`／`_16A8_16B1`／`_16A0_16EB`／
  `_16A0_200D_16A2` の死にグリフです（実測）。部品は
  別々に入ります。`ᚠᚢᚦ` を `ᚠ` と `ᚢ` と `ᚦ`、
  `ᚨᚱ` を `ᚨ` と `ᚱ`、`ᚠ᛫` を `ᚠ` と `᛫`、ZWJ
  文字列を `ᚠ` と `ᚢ` の隣に宣言すると文字列名は
  死んだまま共存し、部品がそれぞれのコードポイントへ
  入ります（実測）。
- **名前の罠は両方向です。** ルーン名 `fehu`／
  `feoh`／`uruz`／`thurisaz`／`thurs`／`ansuz`／
  `raido`／`rad`／`reid`／`kauna`／`cen`／`kaun`／
  `gebo`／`gyfu`／`wunjo`／`wynn`／`hagalaz`／
  `haegl`／`naudiz`／`isaz`／`jeran`／`iwaz`／
  `eoh`／`pertho`／`peorth`／`algiz`／`sowilo`／
  `sigel`／`tiwaz`／`tir`／`tyr`／`berkanan`／
  `beorc`／`ehwaz`／`mannaz`／`laukaz`／`lagu`／
  `ingwaz`／`dagaz`／`daeg`／`othalan`／`ethel`／
  `cweorth`／`calc`／`stan`／`arlaug`／`tvimadur`／
  `belgthor`、書体名 `Fehu`／`FEHU`／`Uruz`／
  `fehu-runic`／`runic-fehu`／`runicfehu`／
  `fehurunic`／`runic`／`runes`／`rune`／`futhark`／
  `elderfuthark`／`youngerfuthark`／`letterfehu`／
  `fehu-letter`／`capitalfehu`／`fehu.capital`／
  `smallfehu`／`longbranch`／`shorttwig`／
  `long-branch-oss`／`short-twig-oss`／`dotted-n`／
  `bindrune`／`bind-rune`、約物名
  `singlepunctuation`／`multiplepunctuation`／
  `crosspunctuation`／`runicsinglepunctuation`／
  `runicmultiplepunctuation`／
  `runiccrosspunctuation`／`runicpunctuation`／
  `worddivider`／`word-divider`、`uni16A0`／`u16A0`／
  `uni16A2`／`uni16EB`／`uni16EC`／`uni16EE`／
  `uni16F1`／`uni00FE` は全て cmap に入らない
  死にグリフです（実測）。一方 `thorn`／`eth`／
  `ae`／`oe` は入りますが、行き先はルーンではなく
  ラテン文字 þ（U+00FE）／ð（U+00F0）／æ（U+00E6）／
  œ（U+0153）です（実測）。`thorn` を字面 `ᚦ` の隣に
  宣言すると共存し、cmap には U+00FE と U+16A6 が
  並びます（実測）。転写の単独文字 `f`／`u`／`a`／
  `r`／`k`／`g`／`v`／`w`／`y`／`q`／`x` も ASCII の
  コードポイントへ入ります（実測）。ルーンの
  コードポイントへ入るのは字面だけで、post 名は
  `uni16A0`／`uni16A2`／`uni16A6`／`uni16A8`／
  `uni16B1`／`uni16B2`／`uni16B7` になります
  （読み戻し実測）。つまり `uni16A0` は字面 `ᚠ` の
  行き先であって宣言して届く名前ではなく、
  `glyph("uni16A0")` と字面 `ᚠ` の両宣言は post 名の
  衝突で `TH050` です（実測）。死に名前 `fehu` は字面
  `ᚠ` の隣に警告なしで共存します（実測）。接尾辞付き
  字面 `ᚠ.alt`／`ᚠ.capital`／`ᚠ.sc`／`ᚠ.smcp` も
  入らず post 名は `_16A0.alt`／`_16A0.capital`／
  `_16A0.sc`／`_16A0.smcp` です（実測）。同じ字面の
  二重宣言は `TH050` です（実測）。
- ブロックの残りも字面で入ります。ルーン文字
  ブロックの割り当て済み89件（U+16A0〜U+16F8。
  約物 U+16EB〜U+16ED とアーラウグ／トヴィマドゥル／
  ベルグトール記号 U+16EE〜U+16F0 を含む）は
  `uniXXXX` の post 名で入ります（実測）。送り幅は
  コードポイントから自動では付きません。`ᚠ`／`ᚡ`／
  `᛫`／`᛬`／`ᛮ` を `metrics` なしで幅800・lsb 150
  の輪郭で宣言すると全て送り幅1100です（実測）。
- `OS/2` の `ulUnicodeRange` は 0x00000001／0／0／0、
  `ulCodePageRange` は 0／0 です。分離実測では `ᚠ`
  単独でどちらも0（`ᚡ`・`᛫`・`ᛮ` 単独でも0／0）、
  `space` 単独で範囲ビット 0x1 とコードページ0、
  ラテン `A` 単独で 0x1 とコードページ 0x20000001、
  `thorn` 単独で範囲ビット 0x2 とコードページ 0x1
  です（実測）。範囲ビットは `space` 由来で、
  ルーン文字のコードページビットは立ちません。
- **`metrics` 省略は非対称な `ᚷ` だけずれます。**
  全て省略しても警告なしで生成され、他の送り幅は
  再現されますが、`ᚷ` は rsb 280 が lsb 200 の
  鏡像でないため1200から1120へ落ちます（実測）。
  `ᚷ` の送り幅4096は `TH202`、700は
  `TH201`＋`TH202` でどちらも生成されます（実測）。
- アンカーは文字体系でなく形に合わせます。
  `Baseline` は `ᚠ`／`ᚢ`／`ᚨ`／`ᚱ`／`ᚲ`／`ᚷ` で
  受け付けられ（6種とも
  `Contour[0].Extremes.Bottom` の代替可。左部が
  y = 280 止まりの `ᚢ` でも右縦棒が y = 0 に届く
  ため可、中央が −420 まで下りる `ᚲ` でも両側の
  縦棒が y = 0 で終わるため可）、下端380で
  吊り下がる `ᚦ` では `TH004` です（実測）。
  `CapHeight` は上端1650が `head.yMax` になる `ᚠ`
  だけ受け付け（`Contour[0].Extremes.Top` の代替
  可）、上端が1500の他は `TH004`、それでも `OS/2`
  の `sCapHeight` は0のままです（実測）。`XHeight`
  は7種全て `TH004`、`Descender` も y = −420
  （`head.yMin`）の `ᚲ` を含む7種全てで `TH004`
  です（実測）。`HorizontalBar.Middle` は `ᚢ`／
  `ᚲ`／`ᚷ` で受け付けられ
  （`Contour[0].Extremes.Bottom` の代替可）、
  `ᚠ`／`ᚦ` は `TH068`、`ᚨ`／`ᚱ` は `TH004` です
  （実測）。歯が基部バーの上にあり上バーが分離
  している `ᚱ` でも `TH004` です。
  `VerticalPair.Leftmost` は7種全てで受け付けられ、
  7種全てで `Contour[0].Extremes.Left` の代替に
  なります（実測）。例では扱いを揃えるため全輪郭を
  `Extremes` の Left／Bottom／Top で拘束しています。

読み戻して確認した値: グリフ順は
`['.notdef', 'uni16A0', 'uni16A2', 'uni16A6', 'uni16A8', 'uni16B1', 'uni16B2', 'uni16B7', 'space']`、
cmap は Format 4／12 とも U+0020 とルーン7件の8件、
外接矩形は `ᚠ` (200, 0, 1000, 1650)、
`ᚢ` (200, 0, 1000, 1500)、`ᚦ` (200, 380, 1000,
1500)、`ᚨ` (200, 0, 1000, 1500)、`ᚱ` (200, 0,
1000, 1500)、`ᚲ` (200, −420, 1000, 1500)、`ᚷ`
(200, 0, 920, 1500)、命令長はグリフ順に
26／26／14／14／26／14／14バイト、`hmtx` は7文字
とも (1200, 200)、`space` (512, 0) です。`head`
矩形は (100, −420, 1000, 1650)（xMin は
`.notdef`、yMin は `ᚲ`、xMax は幅1000の文字、yMax
は `ᚠ` 由来）、`hhea` の ascent／descent
1650／−420、`advanceWidthMax` 1200、`OS/2` の
`sTypoAscender`／`sTypoDescender` 1650／−420、
`usWinAscent`／`usWinDescent` 1650／420で、
`sxHeight` と `sCapHeight` はどちらも0です。出力に
GSUB／GPOS／GDEF／COLR／CPAL テーブルはありません。
全体チェックサムは `0xB1B0AFBA`（1592バイト）です。
実シェーパでの結合ルーン合成・約物の扱い・異体字
選択・フォールバックと、ラスタライザでの描画
（縦書き含む）は未検証です。

## mongolian-letters.tsharp と outline-mongolian.json

```sh
python3 truesharp.py examples/mongolian-letters.tsharp \
  --outline-json examples/outline-mongolian.json \
  -o mongolian-letters.ttf
```

モンゴル文字 `ᠠ`／`ᠡ`／`ᠢ`／`ᠣ`／`ᠤ`／`ᠥ`／`ᠦ`
（a／e／i／o／u／oe／ue、字面名）の例です。輪郭は
実演用多角形で、モンゴル文字の字形ではありません。
`ᠠ` はカウンター付きの胴が2本の脚で立ち上端1650、
`ᠡ` は細いカウンターとベースラインまで届く右縦棒
（左部は y = 280 止まり）で上端1500、`ᠢ` は下端380で
吊り下がり、`ᠣ` は上バー・右縦棒・下バー、`ᠤ` は
基部バーの上の歯（y = 0〜700）と分離した上バー
（y = 1280〜1500）、`ᠥ` は3本の縦棒で中央だけ
y = −420 まで下り両側は y = 0 で終わり、`ᠦ` は
上バーとベースラインへの斜め画です。送り幅は7種とも
1200（`ᠦ` は幅720に対し lsb／rsb 200／280 と意図的に
非対称、他は幅800に対し200／200）、`space` 512 です。

- **文脈形の選択は行われません。** 7文字はそれぞれ
  U+1820／U+1821／U+1822／U+1823／U+1824／U+1825／
  U+1826 へバインドされるだけで、出力に GSUB／GPOS／
  GDEF テーブルはなく、`vhea`／`vmtx`／`VORG` も
  ないため（実測）、語頭・語中・語末・独立形の選択、
  自由異体字セレクタ FVS1〜FVS4（U+180B〜U+180D と
  U+180F）の適用、母音分離子（U+180E）後の母音の
  分離、ニルグ（U+180A）による幹の延長、縦書き用
  メトリクスの供給はこのフォントでは行われません。
  シェーピングと縦書き配置はテキストエンジン側の
  仕事で、未検証です。他の形は別々に入ります。`ᠠ`／
  `ᠧ`（U+1827）／`ᠨ`（U+1828）／FVS1 `᠋`／FVS2 `᠌`
  （U+180C）／FVS3 `᠍`（U+180D）／FVS4 `᠏`（U+180F）／
  母音分離子 `᠎`／ニルグ `᠊`／トド短ハイフン `᠆`
  （U+1806）／ビルガ `᠀`（U+1800）／省略記号 `᠁`
  （U+1801）／数字ゼロ `᠐`（U+1810）を並べて宣言
  すると U+1820／U+1827／U+1828／U+180B／U+180C／
  U+180D／U+180F／U+180E／U+180A／U+1806／U+1800／
  U+1801／U+1810 へそれぞれ入ります（実測）。文字列を
  そのままグリフ名に書いても入らず、FVS1 付き `ᠠ`、
  FVS2 付き `ᠠ`、母音分離子を挟んだ `ᠠ`＋`᠎`＋`ᠡ`、
  ニルグを挟んだ `ᠠ`＋`᠊`＋`ᠨ`、ZWJ 付きの
  `ᠠ`＋U+200D＋`ᠡ`、`ᠨᠠ`、`ᠠᠡ` は post 名
  `_1820_180B`／`_1820_180C`／`_1820_180E_1821`／
  `_1820_180A_1828`／`_1820_200D_1821`／`_1828_1820`／
  `_1820_1821` の死にグリフです（実測）。部品は別々に
  入ります。FVS1 文字列を `ᠠ` と `᠋`、母音分離子
  文字列を `ᠠ` と `᠎` と `ᠡ`、ニルグ文字列を `ᠠ` と
  `᠊` と `ᠨ`、ZWJ 文字列を `ᠠ` と `ᠡ` の隣に宣言
  すると文字列名は死んだまま共存し、部品がそれぞれの
  コードポイントへ入ります（実測）。
- **名前の罠は両方向です。** 文字・書体名
  `mongoliana`／`mongoliane`／`mongoliani`／
  `mongoliano`／`mongolianu`／`mongolianoe`／
  `mongolianue`／`mongolianlettera`／`lettera`／
  `a-mongolian`／`mongolian-a`／`mongolian`／`mongol`／
  `MongolianA`／`MONGOLIANA`／`todo`／`sibe`／
  `manchu`／`aligali`／`cha`／`chawithtwodots`／
  `anusvara`／`baluda`／`lha`／`a.mongolian`／
  `a.init`／`a.medi`／`a.fina`／`a.isol`／`a.vert`、
  制御・約物名 `fvs1`／`fvs`／
  `freevariationselectorone`／`vowelseparator`／
  `mongolianvowelseparator`／`nirugu`／
  `mongoliannirugu`／`birga`／`mongolianbirga`／
  `fullstop`／`fourdots`／`softhyphen`／
  `mongoliancomma`／`mongolianfullstop`／
  `mongoliancolon`／`mongolianellipsis`／
  `mongolianfourdots`／`manchucomma`／
  `manchufullstop`／`sibesyllableboundarymarker`／
  `todosofthyphen`／`mongoliandigitzero`／
  `mongolianzero`、転写の二重文字 `ue`／`ee`／`na`／
  `ang`／`ba`／`pa`／`qa`／`ga`／`ma`／`la`、
  `uni1820`／`u1820`／`uni1821`／`uni180B`／
  `uni180E`／`uni180A`／`uni00F3` は全て cmap に
  入らない死にグリフです（実測）。一方転写の単独文字
  `a`／`e`／`i`／`o`／`u` は入りますが、行き先は
  モンゴル文字ではなく ASCII のコードポイントで、
  `oe` はラテン文字 œ（U+0153）へ入ります（実測）。
  `oe` を字面 `ᠥ` の隣に宣言すると共存し、cmap には
  U+0153 と U+1825 が並び、`a` と字面 `ᠠ` では
  U+0061 と U+1820 が並びます（実測）。数字名
  `zero`〜`nine` も U+0030〜U+0039 へ入り、モンゴル
  数字 U+1810〜U+1819 ではありません。`ellipsis`／
  `comma`／`colon`／`hyphen`／`period` は U+2026／
  U+002C／U+003A／U+002D／U+002E へ入り、`᠁`
  （U+1801）／`᠂`（U+1802）／`᠃`（U+1803）／`᠆` では
  ありません（実測）。`ellipsis` と字面 `᠁`、`comma`
  と字面 `᠂` は共存し、cmap に U+2026 と U+1801、
  U+002C と U+1802 が並びます（実測）。モンゴル文字の
  コードポイントへ入るのは字面だけで、post 名は
  `uni1820`／`uni1821`／`uni1822`／`uni1823`／
  `uni1824`／`uni1825`／`uni1826` になります
  （読み戻し実測）。つまり `uni1820` は字面 `ᠠ` の
  行き先であって宣言して届く名前ではなく、
  `glyph("uni1820")` と字面 `ᠠ` の両宣言は post 名の
  衝突で `TH050` です（実測）。死に名前 `mongoliana`
  は字面 `ᠠ` の隣に警告なしで共存します（実測）。
  接尾辞付き字面 `ᠠ.alt`／`ᠠ.init`／`ᠠ.medi`／
  `ᠠ.fina`／`ᠠ.isol`／`ᠠ.vert`／`ᠠ.vrt2` も入らず
  post 名は `_1820.alt`／`_1820.init`／`_1820.medi`／
  `_1820.fina`／`_1820.isol`／`_1820.vert`／
  `_1820.vrt2` です（実測）。同じ字面の二重宣言は
  `TH050` です（実測）。
- ブロックの残りも字面で入ります。モンゴル文字
  ブロックの割り当て済み158件（約物・制御・数字
  U+1800〜U+1819、文字 U+1820〜U+1878、アリ・ガリ
  文字 U+1880〜U+18AA）は `uniXXXX` の post 名で
  入ります（実測）。割り当て有無は検査されません。
  未割り当ての隙間 U+181A／U+1879／U+18AB も字面で
  入るため（実測）、バインドされたことは割り当て
  済みの証拠にはなりません。送り幅はコードポイント
  から自動では付きません。`ᠠ`／FVS1 `᠋`／母音分離子
  `᠎`／ニルグ `᠊`／数字ゼロ `᠐` を `metrics` なしで
  幅800・lsb 150 の輪郭で宣言すると全て送り幅1100
  です（実測）。制御文字にもカテゴリ由来の送り幅0は
  付きません。
- `OS/2` の `ulUnicodeRange` は 0x00000001／0／0／0、
  `ulCodePageRange` は 0／0 です。分離実測では `ᠠ`
  単独でどちらも0（FVS1 `᠋`・母音分離子 `᠎`・ニルグ
  `᠊` 単独でも0／0）、`space` 単独で範囲ビット 0x1 と
  コードページ0、ラテン `A` 単独で 0x1 とコードページ
  0x20000001、`oe` 単独で0／0 です（実測）。範囲
  ビットは `space` 由来で、モンゴル文字のコードページ
  ビットは立ちません。
- **`metrics` 省略は非対称な `ᠦ` だけずれます。**
  全て省略しても警告なしで生成され、他の送り幅は
  再現されますが、`ᠦ` は rsb 280 が lsb 200 の鏡像で
  ないため1200から1120へ落ちます（実測）。`ᠦ` の
  送り幅4096は `TH202`、700は `TH201`＋`TH202` で
  どちらも生成されます（実測）。
- アンカーは文字体系でなく形に合わせます。
  `Baseline` は `ᠠ`／`ᠡ`／`ᠣ`／`ᠤ`／`ᠥ`／`ᠦ` で
  受け付けられ（6種とも
  `Contour[0].Extremes.Bottom` の代替可。左部が
  y = 280 止まりの `ᠡ` でも右縦棒が y = 0 に届く
  ため可、中央が −420 まで下りる `ᠥ` でも両側の
  縦棒が y = 0 で終わるため可）、下端380で吊り下がる
  `ᠢ` では `TH004` です（実測）。`CapHeight` は上端
  1650が `head.yMax` になる `ᠠ` だけ受け付け
  （`Contour[0].Extremes.Top` の代替可）、上端が1500の
  他は `TH004`、それでも `OS/2` の `sCapHeight` は0の
  ままです（実測）。`XHeight` は7種全て `TH004`、
  `Descender` も y = −420（`head.yMin`）の `ᠥ` を
  含む7種全てで `TH004` です（実測）。
  `HorizontalBar.Middle` は `ᠡ`／`ᠥ`／`ᠦ` で受け
  付けられ（`Contour[0].Extremes.Bottom` の代替可）、
  `ᠠ`／`ᠢ` は `TH068`、`ᠣ`／`ᠤ` は `TH004` です
  （実測）。歯が基部バーの上にあり上バーが分離して
  いる `ᠤ` でも `TH004` です。`VerticalPair.Leftmost`
  は7種全てで受け付けられ、7種全てで
  `Contour[0].Extremes.Left` の代替になります
  （実測）。例では扱いを揃えるため全輪郭を
  `Extremes` の Left／Bottom／Top で拘束しています。

読み戻して確認した値: グリフ順は
`['.notdef', 'uni1820', 'uni1821', 'uni1822', 'uni1823', 'uni1824', 'uni1825', 'uni1826', 'space']`、
cmap は Format 4／12 とも U+0020 とモンゴル7件の8件、
外接矩形は `ᠠ` (200, 0, 1000, 1650)、
`ᠡ` (200, 0, 1000, 1500)、`ᠢ` (200, 380, 1000,
1500)、`ᠣ` (200, 0, 1000, 1500)、`ᠤ` (200, 0,
1000, 1500)、`ᠥ` (200, −420, 1000, 1500)、`ᠦ`
(200, 0, 920, 1500)、命令長はグリフ順に
26／26／14／14／26／14／14バイト、`hmtx` は7文字
とも (1200, 200)、`space` (512, 0) です。`head`
矩形は (100, −420, 1000, 1650)（xMin は
`.notdef`、yMin は `ᠥ`、xMax は幅1000の文字、yMax
は `ᠠ` 由来）、`hhea` の ascent／descent
1650／−420、`advanceWidthMax` 1200、`OS/2` の
`sTypoAscender`／`sTypoDescender` 1650／−420、
`usWinAscent`／`usWinDescent` 1650／420で、
`sxHeight` と `sCapHeight` はどちらも0です。出力に
GSUB／GPOS／GDEF／COLR／CPAL／`vhea`／`vmtx`／
`VORG` テーブルはありません。全体チェックサムは
`0xB1B0AFBA`（1492バイト）です。実シェーパでの文脈形
選択・自由異体字セレクタ・母音分離子・ニルグ接続・
縦書き配置・フォールバックと、ラスタライザでの描画は
未検証です。

## tibetan-letters.tsharp と outline-tibetan.json

```sh
python3 truesharp.py examples/tibetan-letters.tsharp \
  --outline-json examples/outline-tibetan.json \
  -o tibetan-letters.ttf
```

チベット文字 `ཀ`／`ཁ`／`ག`／`གྷ`／`ང`／`ཅ`／`ཆ`
（ka／kha／ga／gha／nga／ca／cha、字面名）の例です。
輪郭は実演用多角形で、チベット文字の字形では
ありません。`ཀ` はカウンター付きの胴が2本の脚で立ち
上端1700、`ཁ` は細いカウンターとベースラインまで
届く右縦棒（左部は y = 280 止まり）で上端1550、`ག` は
下端350で吊り下がり、`གྷ` は上バー・右縦棒・下バー、
`ང` は基部バーの上の歯（y = 0〜700）と分離した上バー
（y = 1280〜1550）、`ཅ` は3本の縦棒で中央だけ
y = −480 まで下り両側は y = 0 で終わり、`ཆ` は
上バーとベースラインへの斜め画です。送り幅は7種とも
1200（`ཆ` は幅750に対し lsb／rsb 200／250 と意図的に
非対称、他は幅800に対し200／200）、`space` 512 です。

- **下接字の積み重ね・母音記号配置は行われません。**
  7文字はそれぞれ U+0F40／U+0F41／U+0F42／U+0F43／
  U+0F44／U+0F45／U+0F46 へバインドされるだけで、
  出力に GSUB／GPOS／GDEF テーブルはないため
  （実測）、下接字を基字の下へ積むこと、上下の母音
  記号の配置、結合字の形成、ハランタ（U+0F84）の
  適用、ツェク（U+0F0B）での音節区切りはこの
  フォントでは行われません。シェーピングはテキスト
  エンジン側の仕事で、未検証です。他の形は別々に
  入ります。`ཀ`／`ཁ`／下接 ka `ྐ`（U+0F90）／
  下接 kha `ྑ`（U+0F91）／下接 ga `ྒ`（U+0F92）／
  母音記号 aa `ཱ`（U+0F71）／i `ི`（U+0F72）／
  u `ུ`（U+0F74）／e `ེ`（U+0F7A）／o `ོ`（U+0F7C）／
  ハランタ `྄`（U+0F84）／ツェク `་`（U+0F0B）／
  シャド `།`（U+0F0D）／オーム `ༀ`（U+0F00）／
  数字ゼロ `༠`（U+0F20）／rjes su nga ro `ཾ`
  （U+0F7E）／文字 a `ཨ`（U+0F68）を並べて宣言すると
  U+0F40／U+0F41／U+0F90／U+0F91／U+0F92／U+0F71／
  U+0F72／U+0F74／U+0F7A／U+0F7C／U+0F84／U+0F0B／
  U+0F0D／U+0F00／U+0F20／U+0F7E／U+0F68 へそれぞれ
  入ります（実測）。文字列をそのままグリフ名に書いても
  入らず、`ཀྐ`／`ཀྒ`／`ཀི`／`ཀུ`／`ཀེ`／`ཀོ`／
  `ཀ྄`／`ཨོཾ`／`ཀ་ཀ`／ZWJ 付きの `ཀ`＋U+200D＋`ྐ`／
  `བཀ`／`རྒྱ`／`ཀྲ`／`ཀྱ` は post 名 `_0F40_0F90`／
  `_0F40_0F92`／`_0F40_0F72`／`_0F40_0F74`／
  `_0F40_0F7A`／`_0F40_0F7C`／`_0F40_0F84`／
  `_0F68_0F7C_0F7E`／`_0F40_0F0B_0F40`／
  `_0F40_200D_0F90`／`_0F56_0F40`／`_0F62_0F92_0FB1`／
  `_0F40_0FB2`／`_0F40_0FB1` の死にグリフです
  （実測）。部品は別々に入ります。積み重ね名を `ཀ` と
  `ྐ`、母音記号名を `ཀ` と `ི`、ハランタ名を `ཀ` と
  `྄`、ツェク名を `ཀ` と `་`、ZWJ 名を `ཀ` と `ྐ`、
  オーム文字列を `ཨ` と `ོ` と `ཾ` と合成済み `ༀ` の
  隣に宣言すると文字列名は死んだまま共存し、部品が
  それぞれのコードポイントへ入ります（実測）。
- **名前の罠は両方向です。** 文字・書体名
  `tibetanka`／`tibetankha`／`tibetanga`／
  `tibetangha`／`tibetannga`／`tibetanca`／
  `tibetancha`／`letterka`／`ka-tibetan`／
  `tibetan-ka`／`katibetan`／`tibetan`／`tibet`／
  `TibetanKa`／`TIBETANKA` と裸の転写 `ka`／`kha`／
  `ga`／`gha`／`nga`／`ca`／`cha`／`ja`／`nya`／
  `tta`／`ttha`／`dda`／`ddha`／`nna`／`ta`／`tha`／
  `da`／`dha`／`na`／`pa`／`pha`／`ba`／`bha`／`ma`／
  `tsa`／`tsha`／`dza`／`dzha`／`wa`／`zha`／`za`／
  `ya`／`ra`／`la`／`sha`／`ssa`／`sa`／`ha`／`kssa`／
  `kka`／`rra`、下接字・母音記号名 `subjoinedka`／
  `subjoinedkha`／`kasubjoined`／`ka.sub`／
  `ka.subjoined`／`ka.stack`／`stackedka`／
  `fixedformwa`／`vowelsignaa`／`vowelsigni`／
  `vowelsignu`／`vowelsigne`／`vowelsigno`／`aasign`／
  `isign`／`usign`／`esign`／`osign`／`aa-matra`／
  `i-matra`／`matra`／`halanta`／`virama`／`tsheg`／
  `intersyllabictsheg`／`shad`／`nyisshad`／`om`／
  `aum`／`anusvara`／`rjes`／`candrabindu`／
  `visarga`／`nukta`／`danda`／`paluta`／`lce`／
  `mchu`、数字・約物名 `tibetandigitzero`／
  `tibetanzero`／`tibetandigitone`／`digitzero`／
  `halfone`／`tibetanhalfone`／`fullstop`／
  `verticalbar`、`uni0F40`／`u0F40`／`uni0F41`／
  `uni0F90`／`uni0F72`／`uni0F0B`／`uni0F84`／
  `uni00F3` は全て cmap に入らない死にグリフです
  （実測）。一方単独の母音文字 `a`／`e`／`i`／`o`／`u`
  は入りますが、行き先はチベットの母音記号ではなく
  ASCII のコードポイントです（実測）。`a` を字面 `ཨ` の
  隣に宣言すると共存し、cmap には U+0061 と U+0F68 が
  並びます（実測）。数字名 `zero`〜`nine` も
  U+0030〜U+0039 へ入り、チベット数字
  U+0F20〜U+0F29 ではありません。`period`／`comma`／
  `hyphen`／`asterisk`／`bar`／`slash`／
  `bracketleft`／`bracketright`／`parenleft`／
  `parenright`／`backslash` は U+002E／U+002C／
  U+002D／U+002A／U+007C／U+002F／U+005B／U+005D／
  U+0028／U+0029／U+005C へ入り、ツェク `་`
  （U+0F0B）／シャド `།`（U+0F0D）／オーム `ༀ`
  （U+0F00）やチベットの括弧ではありません（実測）。
  `period` と字面 `་`、`bar` と字面 `།`、`asterisk` と
  字面 `ༀ`、`zero` と字面 `༠` は共存し、cmap に
  U+002E と U+0F0B、U+007C と U+0F0D、U+002A と
  U+0F00、U+0030 と U+0F20 が並びます（実測）。
  チベット文字のコードポイントへ入るのは字面だけで、
  post 名は `uni0F40`／`uni0F41`／`uni0F42`／
  `uni0F43`／`uni0F44`／`uni0F45`／`uni0F46` になります
  （読み戻し実測）。つまり `uni0F40` は字面 `ཀ` の
  行き先であって宣言して届く名前ではなく、
  `glyph("uni0F40")` と字面 `ཀ` の両宣言は post 名の
  衝突で `TH050` です（実測）。死に名前 `tibetanka` は
  字面 `ཀ` の隣に警告なしで共存します（実測）。
  接尾辞付き字面 `ཀ.alt`／`ཀ.sub`／`ཀ.subjoined`／
  `ཀ.stack`／`ཀ.init`／`ཀ.medi`／`ཀ.fina`／`ཀ.vert`
  も入らず post 名は `_0F40.alt`／`_0F40.sub`／
  `_0F40.subjoined`／`_0F40.stack`／`_0F40.init`／
  `_0F40.medi`／`_0F40.fina`／`_0F40.vert` です
  （実測）。同じ字面の二重宣言は `TH050` です（実測）。
- ブロックの残りも字面で入ります。チベット文字
  ブロックの割り当て済み211件（U+0F00〜U+0F47、
  U+0F49〜U+0F6C、U+0F71〜U+0F97、U+0F99〜U+0FBC、
  U+0FBE〜U+0FCC、U+0FCE〜U+0FDA）は `uniXXXX` の
  post 名で入ります（実測）。割り当て有無は検査され
  ません。未割り当ての隙間 U+0F48／U+0F6D／U+0F98／
  U+0FBD／U+0FCD／U+0FDB も字面で入るため（実測）、
  バインドされたことは割り当て済みの証拠にはなり
  ません。送り幅はコードポイントから自動では付き
  ません。`ཀ`／下接 ka `ྐ`／母音記号 i `ི`／
  ハランタ `྄`／ツェク `་`／数字ゼロ `༠` を
  `metrics` なしで幅800・lsb 150 の輪郭で宣言すると
  全て送り幅1100です（実測）。結合する下接字・母音
  記号・ハランタにもカテゴリ由来の送り幅0は付き
  ません。
- `OS/2` の `ulUnicodeRange` は 0x00000001／0／0／0、
  `ulCodePageRange` は 0／0 です。分離実測では `ཀ`
  単独でどちらも0（下接 ka `ྐ`・母音記号 i `ི`・
  ツェク `་`・シャド `།`・オーム `ༀ` 単独でも0／0）、
  `space` 単独で範囲ビット 0x1 とコードページ0、
  ラテン `A` 単独で 0x1 とコードページ 0x20000001
  です（実測）。範囲ビットは `space` 由来で、チベット
  文字のコードページビットは立ちません。
- **`metrics` 省略は非対称な `ཆ` だけずれます。**
  全て省略しても警告なしで生成され、他の送り幅は
  再現されますが、`ཆ` は rsb 250 が lsb 200 の鏡像で
  ないため1200から1150へ落ちます（実測）。`ཆ` の
  送り幅4096は `TH202`、700は `TH201`＋`TH202` で
  どちらも生成されます（実測）。
- アンカーは文字体系でなく形に合わせます。
  `Baseline` は `ཀ`／`ཁ`／`གྷ`／`ང`／`ཅ`／`ཆ` で
  受け付けられ（6種とも
  `Contour[0].Extremes.Bottom` の代替可。左部が
  y = 280 止まりの `ཁ` でも右縦棒が y = 0 に届く
  ため可、中央が −480 まで下りる `ཅ` でも両側の
  縦棒が y = 0 で終わるため可）、下端350で吊り下がる
  `ག` では `TH004` です（実測）。`CapHeight` は上端
  1700が `head.yMax` になる `ཀ` だけ受け付け
  （`Contour[0].Extremes.Top` の代替可）、上端が1550の
  他は `TH004`、それでも `OS/2` の `sCapHeight` は0の
  ままです（実測）。`XHeight` は7種全て `TH004`、
  `Descender` も y = −480（`head.yMin`）の `ཅ` を
  含む7種全てで `TH004` です（実測）。
  `HorizontalBar.Middle` は `ཁ`／`ཅ`／`ཆ` で受け
  付けられ（`Contour[0].Extremes.Bottom` の代替可）、
  `ཀ`／`ག` は `TH068`、`གྷ`／`ང` は `TH004` です
  （実測）。歯が基部バーの上にあり上バーが分離して
  いる `ང` でも `TH004` です。`VerticalPair.Leftmost`
  は7種全てで受け付けられ、7種全てで
  `Contour[0].Extremes.Left` の代替になります
  （実測）。例では扱いを揃えるため全輪郭を
  `Extremes` の Left／Bottom／Top で拘束しています。

読み戻して確認した値: グリフ順は
`['.notdef', 'uni0F40', 'uni0F41', 'uni0F42', 'uni0F43', 'uni0F44', 'uni0F45', 'uni0F46', 'space']`、
cmap は Format 4／12 とも U+0020 とチベット7件の8件、
外接矩形は `ཀ` (200, 0, 1000, 1700)、
`ཁ` (200, 0, 1000, 1550)、`ག` (200, 350, 1000,
1550)、`གྷ` (200, 0, 1000, 1550)、`ང` (200, 0,
1000, 1550)、`ཅ` (200, −480, 1000, 1550)、`ཆ`
(200, 0, 950, 1550)、命令長はグリフ順に
26／26／14／14／26／14／14バイト、`hmtx` は7文字
とも (1200, 200)、`space` (512, 0) です。`head`
矩形は (100, −480, 1000, 1700)（xMin は
`.notdef`、yMin は `ཅ`、xMax は幅1000の文字、yMax
は `ཀ` 由来）、`hhea` の ascent／descent
1700／−480、`advanceWidthMax` 1200、`OS/2` の
`sTypoAscender`／`sTypoDescender` 1700／−480、
`usWinAscent`／`usWinDescent` 1700／480で、
`sxHeight` と `sCapHeight` はどちらも0です。出力に
GSUB／GPOS／GDEF／COLR／CPAL テーブルはありません。
全体チェックサムは `0xB1B0AFBA`（1492バイト）です。
実シェーパでの下接字の積み重ね・母音記号配置・
結合字形成・ハランタ・ツェクでの音節区切り・
フォールバックと、ラスタライザでの描画は未検証です。

## lao-letters.tsharp と outline-lao.json

```sh
python3 truesharp.py examples/lao-letters.tsharp \
  --outline-json examples/outline-lao.json \
  -o lao-letters.ttf
```

ラーオ文字 `ກ`／`ຂ`／`ຄ`／`ງ`／`ຈ`／`ນ`／`ມ`
（ko／kho sung／kho tam／ngo／co／no／mo、字面名）の
例です。輪郭は実演用多角形で、ラーオ文字の字形では
ありません。`ກ` はカウンター付きの胴が2本の脚で立ち
上端1680、`ຂ` は細いカウンターとベースラインまで
届く右縦棒（左部は y = 260 止まり）で上端1520、`ຄ` は
下端340で吊り下がり、`ງ` は上バー・右縦棒・下バー、
`ຈ` は基部バーの上の歯（y = 0〜680）と分離した上バー
（y = 1250〜1520）、`ນ` は3本の縦棒で中央だけ
y = −460 まで下り両側は y = 0 で終わり、`ມ` は
上バーとベースラインへの斜め画です。送り幅は7種とも
1200（`ມ` は幅740に対し lsb／rsb 200／260 と意図的に
非対称、他は幅800に対し200／200）、`space` 512 です。

- **母音記号・声調記号の配置、前置母音の並べ替えは
  行われません。** 7文字はそれぞれ U+0E81／U+0E82／
  U+0E84／U+0E87／U+0E88／U+0E99／U+0EA1 へ
  バインドされるだけで、出力に GSUB／GPOS／GDEF
  テーブルはないため（実測）、上下の母音記号・声調
  記号を基字へ配置すること、記号を積むこと、子音の
  前に書かれる前置母音記号を並べ替えること、母音
  記号 am `ຳ`（U+0EB3）とニッガヒータ＋aa `ໍ`＋`າ`
  の分解・合成、ho no／ho mo `ໜ`／`ໝ` への
  `ຫນ`／`ຫມ` の置換、消去記号（U+0ECC）・ko la
  （U+0EC6）の適用、ZWSP での単語区切りはこの
  フォントでは行われません。シェーピングはテキスト
  エンジン側の仕事で、未検証です。他の形は別々に
  入ります。`ກ`／`ຂ`／母音記号 a `ະ`（U+0EB0）／
  aa `າ`（U+0EB2）／am `ຳ`（U+0EB3）／i `ິ`
  （U+0EB4）／ii `ີ`（U+0EB5）／u `ຸ`（U+0EB8）／
  uu `ູ`（U+0EB9）／e `ເ`（U+0EC0）／ei `ແ`
  （U+0EC1）／o `ໂ`（U+0EC2）／ay `ໃ`（U+0EC3）／
  ai `ໄ`（U+0EC4）／声調 mai ek `່`（U+0EC8）／
  mai tho `້`（U+0EC9）／消去記号 `໌`（U+0ECC）／
  ニッガヒータ `ໍ`（U+0ECD）／半母音記号 lo `ຼ`
  （U+0EBC）／ko la `ໆ`（U+0EC6）／省略記号 `ຯ`
  （U+0EAF）／数字ゼロ `໐`（U+0ED0）／ho no `ໜ`
  （U+0EDC）／ho mo `ໝ`（U+0EDD）／文字 o `ອ`
  （U+0EAD）を並べて宣言するとそれぞれの
  コードポイントへ入ります（実測）。文字列をそのまま
  グリフ名に書いても入らず、`ກາ`／`ກິ`／`ກີ`／
  `ກຸ`／前置母音の `ເກ`／`ແກ`／`ໂກ`／`ໄກ`／`ໃກ`／
  `ກຳ`／分解形 `ກໍາ`／`ກ່`／`ກ້`／`ກ໌`／結合の
  `ຫນ`／`ຫມ`／`ຫຼ`／`ກວ`／ZWJ 付きの `ກ`＋U+200D＋
  `ິ`／`ກາ່` は post 名 `_0E81_0EB2`／`_0E81_0EB4`／
  `_0E81_0EB5`／`_0E81_0EB8`／`_0EC0_0E81`／
  `_0EC1_0E81`／`_0EC2_0E81`／`_0EC4_0E81`／
  `_0EC3_0E81`／`_0E81_0EB3`／`_0E81_0ECD_0EB2`／
  `_0E81_0EC8`／`_0E81_0EC9`／`_0E81_0ECC`／
  `_0EAB_0E99`／`_0EAB_0EA1`／`_0EAB_0EBC`／
  `_0E81_0EA7`／`_0E81_200D_0EB4`／`_0E81_0EB2_0EC8`
  の死にグリフです（実測）。部品は別々に入ります。
  `ກາ` を `ກ` と `າ`、`ເກ` を `ເ` と `ກ`、`ກຳ` を
  `ກ` と `ຳ`、`ກໍາ` を `ກ` と `ໍ` と `າ`、`ຫນ` を
  `ຫ` と `ນ` と合成済み `ໜ`、`ຫຼ` を `ຫ` と `ຼ`、
  `ກ່` を `ກ` と `່` の隣に宣言すると文字列名は
  死んだまま共存し、部品がそれぞれのコードポイントへ
  入ります（実測）。
- **名前の罠は両方向です。** 文字・書体名 `laoko`／
  `laokhosung`／`laokhotam`／`laongo`／`laoco`／
  `laono`／`laomo`／`letterko`／`ko-lao`／`lao-ko`／
  `kolao`／`lao`／`laoletterko`／`LaoKo`／`LAOKO` と
  裸の転写 `ko`／`kho`／`khosung`／`khotam`／`ngo`／
  `co`／`so`／`nyo`／`do`／`to`／`tho`／`no`／`bo`／
  `po`／`pho`／`fo`／`mo`／`yo`／`lo`／`wo`／`ho`／
  `khmugo`、母音・記号名 `vowelsigna`／
  `vowelsignaa`／`vowelsignam`／`vowelsigni`／
  `vowelsignu`／`vowelsigne`／`vowelsigno`／
  `vowelsignai`／`aasign`／`isign`／`usign`／`esign`／
  `osign`／`aisign`／`maiek`／`mai-ek`／`maitho`／
  `mai-tho`／`maiti`／`maicatawa`／`tonemaiek`／
  `cancellationmark`／`niggahita`／`yamakkan`／
  `semivowelsignlo`／`hono`／`homo`／`kola`／
  `laokola`／`ellipsislao`／`laoellipsis`、数字・
  通貨名 `laodigitzero`／`laozero`／`laodigitone`／
  `digitzero`／`kip`／`kipsign`／`laokip`／
  `currencykip`／`fullstop`／`verticalbar`、
  `uni0E81`／`u0E81`／`uni0E82`／`uni0EB4`／
  `uni0EC8`／`uni0ED0`／`uni20AD` は全て cmap に
  入らない死にグリフです（実測）。`kip` も入らず、
  キープ記号は字面 `₭`（U+20AD）でだけ届き、死に
  名前 `kip` と共存します（実測）。一方単独の母音
  文字 `a`／`e`／`i`／`o`／`u` は入りますが、行き先は
  ラーオの母音記号ではなく ASCII のコードポイント
  です（実測）。`o` を字面 `ອ` の隣に宣言すると
  共存し、cmap には U+006F と U+0EAD が並びます
  （実測）。数字名 `zero`〜`nine` も U+0030〜U+0039
  へ入り、ラーオ数字 U+0ED0〜U+0ED9 ではありません。
  `period`／`comma`／`hyphen`／`asterisk`／`bar`／
  `slash`／`bracketleft`／`bracketright`／
  `parenleft`／`parenright`／`backslash`／`ellipsis`
  は U+002E／U+002C／U+002D／U+002A／U+007C／
  U+002F／U+005B／U+005D／U+0028／U+0029／U+005C／
  U+2026 へ入り、ラーオの省略記号 `ຯ`（U+0EAF）
  ではありません（実測）。`period` と字面 `ຯ`、
  `ellipsis` と字面 `ຯ`、`zero` と字面 `໐` は共存し、
  cmap に U+002E と U+0EAF、U+2026 と U+0EAF、
  U+0030 と U+0ED0 が並びます（実測）。ラーオ文字の
  コードポイントへ入るのは字面だけで、post 名は
  `uni0E81`／`uni0E82`／`uni0E84`／`uni0E87`／
  `uni0E88`／`uni0E99`／`uni0EA1` になります
  （読み戻し実測）。つまり `uni0E81` は字面 `ກ` の
  行き先であって宣言して届く名前ではなく、
  `glyph("uni0E81")` と字面 `ກ` の両宣言は post 名の
  衝突で `TH050` です（実測）。死に名前 `laoko` は
  字面 `ກ` の隣に警告なしで共存します（実測）。
  接尾辞付き字面 `ກ.alt`／`ກ.mark`／`ກ.init`／
  `ກ.medi`／`ກ.fina`／`ກ.vert`／`ມ.alt` も入らず
  post 名は `_0E81.alt`／`_0E81.mark`／`_0E81.init`／
  `_0E81.medi`／`_0E81.fina`／`_0E81.vert`／
  `_0EA1.alt` です（実測）。`ກ.alt` は字面 `ກ` と
  共存します（実測）。同じ字面の二重宣言は `TH050`
  です（実測）。
- ブロックの残りも字面で入ります。ラーオ文字
  ブロックの割り当て済み83件（U+0E81〜U+0E82、
  U+0E84、U+0E86〜U+0E8A、U+0E8C〜U+0EA3、U+0EA5、
  U+0EA7〜U+0EBD、U+0EC0〜U+0EC4、U+0EC6、
  U+0EC8〜U+0ECE、U+0ED0〜U+0ED9、U+0EDC〜U+0EDF）
  は `uniXXXX` の post 名で入ります（実測）。
  割り当て有無は検査されません。未割り当ての隙間
  U+0E80／U+0E83／U+0E85／U+0E8B／U+0EA4／U+0EA6／
  U+0EBE／U+0EC5／U+0EC7／U+0ECF／U+0EDA も字面で
  入るため（実測）、バインドされたことは割り当て
  済みの証拠にはなりません。送り幅はコードポイント
  から自動では付きません。`ກ`／母音記号 i `ິ`／
  u `ຸ`／声調 mai ek `່`／間隔のある aa `າ`／
  前置母音 e `ເ`／数字ゼロ `໐` を `metrics` なしで
  幅800・lsb 150 の輪郭で宣言すると全て送り幅1100
  です（実測）。結合する母音記号・声調記号にも
  カテゴリ由来の送り幅0は付かず、送り幅0は
  `metrics` に明示する必要があります。ラーオ文字は
  単語間に空白を置かないため単語区切りの制御文字が
  問題になります。U+200B（ZWSP）は字面で宣言すれば
  入り、U+200C／U+200D も同様ですが、`zwsp`／
  `zwnj`／`zwj` は入りません（実測）。
- `OS/2` の `ulUnicodeRange` は 0x00000001／0／0／0、
  `ulCodePageRange` は 0／0 です。分離実測では `ກ`
  単独でどちらも0（母音記号 i `ິ`・声調 mai ek `່`・
  省略記号 `ຯ`・数字ゼロ `໐`・キープ記号 `₭` 単独
  でも0／0）、`space` 単独で範囲ビット 0x1 と
  コードページ0、ラテン `A` 単独で 0x1 と
  コードページ 0x20000001 です（実測）。範囲ビットは
  `space` 由来で、ラーオ文字のコードページビットは
  立ちません。
- **`metrics` 省略は非対称な `ມ` だけずれます。**
  全て省略しても警告なしで生成され、他の送り幅は
  再現されますが、`ມ` は rsb 260 が lsb 200 の鏡像で
  ないため1200から1140へ落ちます（実測）。`ມ` の
  送り幅4096は `TH202`、700は `TH201`＋`TH202` で
  どちらも生成されます（実測）。
- アンカーは文字体系でなく形に合わせます。
  `Baseline` は `ກ`／`ຂ`／`ງ`／`ຈ`／`ນ`／`ມ` で
  受け付けられ（6種とも
  `Contour[0].Extremes.Bottom` の代替可。左部が
  y = 260 止まりの `ຂ` でも右縦棒が y = 0 に届く
  ため可、中央が −460 まで下りる `ນ` でも両側の
  縦棒が y = 0 で終わるため可）、下端340で吊り下がる
  `ຄ` では `TH004` です（実測）。`CapHeight` は上端
  1680が `head.yMax` になる `ກ` だけ受け付け
  （`Contour[0].Extremes.Top` の代替可）、上端が1520の
  他は `TH004`、それでも `OS/2` の `sCapHeight` は0の
  ままです（実測）。`XHeight` は7種全て `TH004`、
  `Descender` も y = −460（`head.yMin`）の `ນ` を
  含む7種全てで `TH004` です（実測）。
  `HorizontalBar.Middle` は `ຂ`／`ນ`／`ມ` で受け
  付けられ（`Contour[0].Extremes.Bottom` の代替可）、
  `ກ`／`ຄ` は `TH068`、`ງ`／`ຈ` は `TH004` です
  （実測）。歯が基部バーの上にあり上バーが分離して
  いる `ຈ` でも `TH004` です。`VerticalPair.Leftmost`
  は7種全てで受け付けられ、7種全てで
  `Contour[0].Extremes.Left` の代替になります
  （実測）。例では扱いを揃えるため全輪郭を
  `Extremes` の Left／Bottom／Top で拘束しています。

読み戻して確認した値: グリフ順は
`['.notdef', 'uni0E81', 'uni0E82', 'uni0E84', 'uni0E87', 'uni0E88', 'uni0E99', 'uni0EA1', 'space']`、
cmap は Format 4／12 とも U+0020 とラーオ7件の8件、
外接矩形は `ກ` (200, 0, 1000, 1680)、
`ຂ` (200, 0, 1000, 1520)、`ຄ` (200, 340, 1000,
1520)、`ງ` (200, 0, 1000, 1520)、`ຈ` (200, 0,
1000, 1520)、`ນ` (200, −460, 1000, 1520)、`ມ`
(200, 0, 940, 1520)、命令長はグリフ順に
26／26／14／14／26／14／14バイト、`hmtx` は7文字
とも (1200, 200)、`space` (512, 0) です。`head`
矩形は (100, −460, 1000, 1680)（xMin は
`.notdef`、yMin は `ນ`、xMax は幅1000の文字、yMax
は `ກ` 由来）、`hhea` の ascent／descent
1680／−460、`advanceWidthMax` 1200、`OS/2` の
`sTypoAscender`／`sTypoDescender` 1680／−460、
`usWinAscent`／`usWinDescent` 1680／460で、
`sxHeight` と `sCapHeight` はどちらも0です。出力に
GSUB／GPOS／GDEF／COLR／CPAL テーブルはありません。
全体チェックサムは `0xB1B0AFBA`（1572バイト）です。
実シェーパでの上下母音記号・声調記号の配置と積み
重ね、前置母音の並べ替え、am の分解、ho no／ho mo
置換、消去記号、ko la、ZWSP での単語区切り、
フォールバックと、ラスタライザでの描画は未検証です。

## khmer-letters.tsharp と outline-khmer.json

```sh
python3 truesharp.py examples/khmer-letters.tsharp \
  --outline-json examples/outline-khmer.json \
  -o khmer-letters.ttf
```

クメール文字 `ក`／`ខ`／`គ`／`ង`／`ច`／`ន`／`ម`
（ka／kha／ko／ngo／ca／no／mo、字面名）の例です。
輪郭は実演用多角形で、クメール文字の字形では
ありません。`ក` はカウンター付きの胴が2本の脚で立ち
上端1720、`ខ` は細いカウンターとベースラインまで
届く右縦棒（左部は y = 260 止まり）で上端1560、`គ` は
下端360で吊り下がり、`ង` は上バー・右縦棒・下バー、
`ច` は基部バーの上の歯（y = 0〜680）と分離した上バー
（y = 1280〜1560）、`ន` は3本の縦棒で中央だけ
y = −420 まで下り両側は y = 0 で終わり、`ម` は
上バーとベースラインへの斜め画です。送り幅は7種とも
1200（`ម` は幅760に対し lsb／rsb 200／240 と意図的に
非対称、他は幅800に対し200／200）、`space` 512 です。

- **下接字（coeng）・母音記号の配置は行われません。**
  7文字はそれぞれ U+1780／U+1781／U+1782／U+1784／
  U+1785／U+1793／U+1798 へバインドされるだけで、
  出力に GSUB／GPOS／GDEF テーブルはないため
  （実測）、coeng `្`（U+17D2）＋後続子音を基字の
  下の下接形にすること、上下・周囲の母音記号を
  配置すること、前置母音記号を並べ替えること、
  音域転換記号 muusikatoan `៉`（U+17C9）／triisap
  `៊`（U+17CA）、robat `៌`（U+17CC）、消音記号
  toandakhiat `៍`（U+17CD）の適用、lek too `ៗ`
  （U+17D7）での語の反復、ZWSP での単語区切りは
  このフォントでは行われません。シェーピングは
  テキストエンジン側の仕事で、未検証です。他の形は
  別々に入ります。`ក`／`ខ`／文字 qa `អ`（U+17A2）／
  母音記号 aa `ា`（U+17B6）／i `ិ`（U+17B7）／
  ii `ី`（U+17B8）／u `ុ`（U+17BB）／uu `ូ`
  （U+17BC）／e `េ`（U+17C1）／ae `ែ`（U+17C2）／
  ai `ៃ`（U+17C3）／oo `ោ`（U+17C4）／au `ៅ`
  （U+17C5）／nikahit `ំ`（U+17C6）／reahmuk `ះ`
  （U+17C7）／muusikatoan `៉`（U+17C9）／triisap
  `៊`（U+17CA）／bantoc `់`（U+17CB）／robat `៌`
  （U+17CC）／toandakhiat `៍`（U+17CD）／coeng `្`
  （U+17D2）／khan `។`（U+17D4）／camnuc pii kuuh
  `៖`（U+17D6）／lek too `ៗ`（U+17D7）／リエル記号
  `៛`（U+17DB）／数字ゼロ `០`（U+17E0）／固有母音
  aq `឴`（U+17B4）／aa `឵`（U+17B5）を並べて
  宣言するとそれぞれのコードポイントへ入ります
  （実測）。文字列をそのままグリフ名に書いても
  入らず、`កា`／`កិ`／`កី`／`កុ`／`កេ`／`កែ`／
  `កៃ`／`កោ`／`កៅ`／`កំ`／`កះ`／`ក៉`／`ក៊`／
  `ក់`／`ក៌`／`ក៍`／coeng 結合の `ក្ក`／`ក្ខ`／
  `ក្ម`／`ក្រ`／`ក្ល`／`ក្វ`／`ក្ស`／`ក្កា`／`ក្កិ`／
  `គេ`／ZWJ 付きの `ក`＋U+200D＋`ិ`／`ក្កំ` は
  post 名 `_1780_17B6`／`_1780_17B7`／`_1780_17B8`／
  `_1780_17BB`／`_1780_17C1`／`_1780_17C2`／
  `_1780_17C3`／`_1780_17C4`／`_1780_17C5`／
  `_1780_17C6`／`_1780_17C7`／`_1780_17C9`／
  `_1780_17CA`／`_1780_17CB`／`_1780_17CC`／
  `_1780_17CD`／`_1780_17D2_1780`／`_1780_17D2_1781`／
  `_1780_17D2_1798`／`_1780_17D2_179A`／
  `_1780_17D2_179B`／`_1780_17D2_179C`／
  `_1780_17D2_179F`／`_1780_17D2_1780_17B6`／
  `_1780_17D2_1780_17B7`／`_1782_17C1`／
  `_1780_200D_17B7`／`_1780_17D2_1780_17C6` の
  死にグリフです（実測）。部品は別々に入ります。
  `កា` を `ក` と `ា`、`កិ` を `ក` と `ិ`、`កេ` を
  `ក` と `េ`、`ក្ក` を `ក` と `្`、`ក្ម` を `ក` と
  `្` と `ម`、`ក់` を `ក` と `់`、`កំ` を `ក` と
  `ំ` の隣に宣言すると文字列名は死んだまま共存し、
  部品がそれぞれのコードポイントへ入ります（実測）。
- **名前の罠は両方向です。** 文字・書体名 `khmerka`／
  `khmerkha`／`khmerko`／`khmerngo`／`khmerca`／
  `khmerno`／`khmermo`／`letterka`／`ka-khmer`／
  `khmer-ka`／`kakhmer`／`khmer`／`khmerletterka`／
  `KhmerKa`／`KHMERKA` と裸の転写 `ka`／`kha`／`ko`／
  `ngo`／`ca`／`cha`／`co`／`cho`／`nyo`／`da`／
  `ta`／`tha`／`to`／`tho`／`no`／`ba`／`pha`／
  `po`／`pho`／`mo`／`yo`／`ro`／`lo`／`vo`／`sa`／
  `ha`／`la`／`qa`／`khmugo`、母音・記号名
  `vowelsignaa`／`vowelsigni`／`vowelsignii`／
  `vowelsignu`／`vowelsignuu`／`vowelsigne`／
  `vowelsignae`／`vowelsignai`／`vowelsignoo`／
  `vowelsignau`／`aasign`／`isign`／`usign`／
  `esign`／`osign`／`coeng`／`signcoeng`／
  `khmercoeng`／`subscript`／`nikahit`／`reahmuk`／
  `muusikatoan`／`triisap`／`bantoc`／`robat`／
  `toandakhiat`／`kakabat`／`ahsda`／
  `samyoksannya`／`viriam`／`bathamasat`／`khan`／
  `bariyoosan`／`camnucpiikuuh`／`lektoo`／
  `beyyal`／`phnaekmuan`／`koomuut`／
  `avakrahasanya`／`atthacan`／`inherent`／
  `inherentaq`／`inherentaa`、数字・通貨名
  `khmerdigitzero`／`khmerzero`／`khmerdigitone`／
  `digitzero`／`riel`／`rielsign`／`khmerriel`／
  `currencyriel`／`lekattak`／`lekattakson`／
  `fullstop`／`verticalbar`、`uni1780`／`u1780`／
  `uni1781`／`uni17B7`／`uni17D2`／`uni17D4`／
  `uni17DB`／`uni17E0` は全て cmap に入らない
  死にグリフです（実測）。`riel` も入らず、リエル
  記号は字面 `៛`（U+17DB）でだけ届き、死に名前
  `riel` と共存します（実測）。一方単独の母音文字
  `a`／`e`／`i`／`o`／`u` は入りますが、行き先は
  クメールの母音記号ではなく ASCII のコードポイント
  です（実測）。`a` を字面の母音記号 aa `ា`、`o` を
  字面 `អ` の隣に宣言すると共存し、cmap には
  U+0061 と U+17B6、U+006F と U+17A2 が並びます
  （実測）。数字名 `zero`〜`nine` も U+0030〜U+0039
  へ入り、クメール数字 U+17E0〜U+17E9 では
  ありません。`period`／`comma`／`hyphen`／
  `asterisk`／`bar`／`slash`／`bracketleft`／
  `bracketright`／`parenleft`／`parenright`／
  `backslash`／`ellipsis`／`colon` は U+002E／
  U+002C／U+002D／U+002A／U+007C／U+002F／U+005B／
  U+005D／U+0028／U+0029／U+005C／U+2026／U+003A へ
  入り、khan `។`（U+17D4）や camnuc pii kuuh `៖`
  （U+17D6）ではありません（実測）。`period` と
  字面 `។`、`colon` と字面 `៖`、`zero` と字面 `០`
  は共存し、cmap に U+002E と U+17D4、U+003A と
  U+17D6、U+0030 と U+17E0 が並びます（実測）。
  クメール文字のコードポイントへ入るのは字面だけで、
  post 名は `uni1780`／`uni1781`／`uni1782`／
  `uni1784`／`uni1785`／`uni1793`／`uni1798` に
  なります（読み戻し実測）。つまり `uni1780` は
  字面 `ក` の行き先であって宣言して届く名前では
  なく、`glyph("uni1780")` と字面 `ក` の両宣言は
  post 名の衝突で `TH050` です（実測）。死に名前
  `khmerka` は字面 `ក` の隣に警告なしで共存します
  （実測）。接尾辞付き字面 `ក.alt`／`ក.mark`／
  `ក.sub`／`ក.blwf`／`ក.pstf`／`ក.vert`／`ម.alt`
  も入らず post 名は `_1780.alt`／`_1780.mark`／
  `_1780.sub`／`_1780.blwf`／`_1780.pstf`／
  `_1780.vert`／`_1798.alt` です（実測）。`ក.alt` は
  字面 `ក` と共存します（実測）。同じ字面の二重
  宣言は `TH050` です（実測）。
- ブロックの残りも字面で入ります。クメール文字
  ブロックの割り当て済み114件（U+1780〜U+17DD、
  U+17E0〜U+17E9、lek attak 記号 U+17F0〜U+17F9）は
  `uniXXXX` の post 名で入ります（実測）。
  割り当て有無は検査されません。未割り当ての隙間
  U+17DE／U+17DF／U+17EA〜U+17EF／U+17FA〜U+17FF も
  字面で入るため（実測）、バインドされたことは
  割り当て済みの証拠にはなりません。送り幅は
  コードポイントから自動では付きません。`ក`／母音
  記号 i `ិ`／u `ុ`／bantoc `់`／間隔のある aa
  `ា`／前置母音 e `េ`／coeng `្`／数字ゼロ `០` を
  `metrics` なしで幅800・lsb 150 の輪郭で宣言すると
  全て送り幅1100です（実測）。結合する母音記号・
  bantoc・coeng にもカテゴリ由来の送り幅0は付かず、
  送り幅0は `metrics` に明示する必要があります。
  クメール文字は単語間に空白を置かないため単語
  区切りの制御文字が問題になります。U+200B（ZWSP）
  は字面で宣言すれば入り、U+200C／U+200D も同様
  ですが、`zwsp`／`zwnj`／`zwj` は入りません
  （実測）。
- `OS/2` の `ulUnicodeRange` は 0x00000001／0／0／0、
  `ulCodePageRange` は 0／0 です。分離実測では `ក`
  単独でどちらも0（母音記号 i `ិ`・coeng `្`・
  khan `។`・数字ゼロ `០`・リエル記号 `៛` 単独でも
  0／0）、`space` 単独で範囲ビット 0x1 と
  コードページ0、ラテン `A` 単独で 0x1 と
  コードページ 0x20000001 です（実測）。範囲ビットは
  `space` 由来で、クメール文字のコードページビットは
  立ちません。
- **`metrics` 省略は非対称な `ម` だけずれます。**
  全て省略しても警告なしで生成され、他の送り幅は
  再現されますが、`ម` は rsb 240 が lsb 200 の鏡像で
  ないため1200から1160へ落ちます（実測）。`ម` の
  送り幅4096は `TH202`、700は `TH201`＋`TH202` で
  どちらも生成されます（実測）。
- アンカーは文字体系でなく形に合わせます。
  `Baseline` は `ក`／`ខ`／`ង`／`ច`／`ន`／`ម` で
  受け付けられ（6種とも
  `Contour[0].Extremes.Bottom` の代替可。左部が
  y = 260 止まりの `ខ` でも右縦棒が y = 0 に届く
  ため可、中央が −420 まで下りる `ន` でも両側の
  縦棒が y = 0 で終わるため可）、下端360で吊り下がる
  `គ` では `TH004` です（実測）。`CapHeight` は上端
  1720が `head.yMax` になる `ក` だけ受け付け
  （`Contour[0].Extremes.Top` の代替可）、上端が1560の
  他は `TH004`、それでも `OS/2` の `sCapHeight` は0の
  ままです（実測）。`XHeight` は7種全て `TH004`、
  `Descender` も y = −420（`head.yMin`）の `ន` を
  含む7種全てで `TH004` です（実測）。
  `HorizontalBar.Middle` は `ខ`／`ន`／`ម` で受け
  付けられ（`Contour[0].Extremes.Bottom` の代替可）、
  `ក`／`គ` は `TH068`、`ង`／`ច` は `TH004` です
  （実測）。歯が基部バーの上にあり上バーが分離して
  いる `ច` でも `TH004` です。`VerticalPair.Leftmost`
  は7種全てで受け付けられ、7種全てで
  `Contour[0].Extremes.Left` の代替になります
  （実測）。例では扱いを揃えるため全輪郭を
  `Extremes` の Left／Bottom／Top で拘束しています。

読み戻して確認した値: グリフ順は
`['.notdef', 'uni1780', 'uni1781', 'uni1782', 'uni1784', 'uni1785', 'uni1793', 'uni1798', 'space']`、
cmap は Format 4／12 とも U+0020 とクメール7件の8件、
外接矩形は `ក` (200, 0, 1000, 1720)、
`ខ` (200, 0, 1000, 1560)、`គ` (200, 360, 1000,
1560)、`ង` (200, 0, 1000, 1560)、`ច` (200, 0,
1000, 1560)、`ន` (200, −420, 1000, 1560)、`ម`
(200, 0, 960, 1560)、命令長はグリフ順に
26／26／14／14／26／14／14バイト、`hmtx` は7文字
とも (1200, 200)、`space` (512, 0) です。`head`
矩形は (100, −420, 1000, 1720)（xMin は
`.notdef`、yMin は `ន`、xMax は幅1000の文字、yMax
は `ក` 由来）、`hhea` の ascent／descent
1720／−420、`advanceWidthMax` 1200、`OS/2` の
`sTypoAscender`／`sTypoDescender` 1720／−420、
`usWinAscent`／`usWinDescent` 1720／420で、
`sxHeight` と `sCapHeight` はどちらも0です。出力に
GSUB／GPOS／GDEF／COLR／CPAL テーブルはありません。
全体チェックサムは `0xB1B0AFBA`（1552バイト）です。
実シェーパでの coeng 下接結合、母音記号の配置と
前置母音の並べ替え、音域転換記号、robat、消音記号、
lek too の反復、ZWSP での単語区切り、
フォールバックと、ラスタライザでの描画は未検証です。

## myanmar-letters.tsharp と outline-myanmar.json

```sh
python3 truesharp.py examples/myanmar-letters.tsharp \
  --outline-json examples/outline-myanmar.json \
  -o myanmar-letters.ttf
```

ミャンマー文字 `က`／`ခ`／`ဂ`／`င`／`စ`／`န`／`မ`
（ka／kha／ga／nga／ca／na／ma、字面名）の例です。
輪郭は実演用多角形で、ミャンマー文字の字形では
ありません。`က` はカウンター付きの胴が2本の脚で立ち
上端1720、`ခ` は細いカウンターとベースラインまで
届く右縦棒（左部は y = 260 止まり）で上端1560、`ဂ` は
下端360で吊り下がり、`င` は上バー・右縦棒・下バー、
`စ` は基部バーの上の歯（y = 0〜680）と分離した上バー
（y = 1280〜1560）、`န` は3本の縦棒で中央だけ
y = −420 まで下り両側は y = 0 で終わり、`မ` は
上バーとベースラインへの斜め画です。送り幅は7種とも
1200（`မ` は幅760に対し lsb／rsb 200／240 と意図的に
非対称、他は幅800に対し200／200）、`space` 512 です。

- **kinzi・重ね・medial・母音記号の配置は行われません。**
  7文字はそれぞれ U+1000／U+1001／U+1002／U+1004／
  U+1005／U+1014／U+1019 へバインドされるだけで、
  出力に GSUB／GPOS／GDEF テーブルはないため
  （実測）、`င`＋asat `်`（U+103A）＋virama `္`
  （U+1039）を後続子音の上の kinzi にすること、
  virama で子音を下に重ねること、asat で末子音を
  消すこと、medial ya `ျ`（U+103B）／ra `ြ`
  （U+103C）／wa `ွ`（U+103D）／ha `ှ`（U+103E）を
  基字の周囲に付けること、上下・周囲の母音記号を
  配置すること、前置母音記号 e `ေ`（U+1031）を
  並べ替えること、anusvara `ံ`（U+1036）・dot below
  `့`（U+1037）・visarga `း`（U+1038）の適用、ZWSP
  での単語区切りはこのフォントでは行われません。
  シェーピングはテキストエンジン側の仕事で、
  未検証です。他の形は別々に入ります。`က`／`ခ`／
  独立母音 a `အ`（U+1021）／i `ဣ`（U+1023）／u `ဥ`
  （U+1025）／e `ဧ`（U+1027）／o `ဩ`（U+1029）／
  母音記号 tall aa `ါ`（U+102B）／aa `ာ`（U+102C）／
  i `ိ`（U+102D）／ii `ီ`（U+102E）／u `ု`（U+102F）／
  uu `ူ`（U+1030）／e `ေ`（U+1031）／ai `ဲ`
  （U+1032）／anusvara `ံ`（U+1036）／dot below `့`
  （U+1037）／visarga `း`（U+1038）／virama `္`
  （U+1039）／asat `်`（U+103A）／medial ya `ျ`
  （U+103B）／ra `ြ`（U+103C）／wa `ွ`（U+103D）／
  ha `ှ`（U+103E）／great sa `ဿ`（U+103F）／数字
  ゼロ `၀`（U+1040）／little section `၊`（U+104A）／
  section `။`（U+104B）／aforementioned `၎`
  （U+104E）／genitive `၏`（U+104F）を並べて
  宣言するとそれぞれのコードポイントへ入ります
  （実測）。文字列をそのままグリフ名に書いても
  入らず、`ကာ`／`ကိ`／`ကီ`／`ကု`／`ကေ`／`ကဲ`／
  `ကံ`／`က့`／`ကား`／`က်`／`ကျ`／`ကြ`／`ကွ`／
  `ကှ`／`ကြွ`／`ကြှ`／`ကျာ`／`ကြာ`／`ကော`／
  `ကော်`／kinzi の `င်္က`／`င်္`／重ねの `က္က`／
  `က္`／`မ္မ`／ZWJ 付きの `က`＋U+200D＋`ိ`／
  `ကျော်`／`ဿာ` は post 名 `_1000_102C`／
  `_1000_102D`／`_1000_102E`／`_1000_102F`／
  `_1000_1031`／`_1000_1032`／`_1000_1036`／
  `_1000_1037`／`_1000_102C_1038`／`_1000_103A`／
  `_1000_103B`／`_1000_103C`／`_1000_103D`／
  `_1000_103E`／`_1000_103C_103D`／`_1000_103C_103E`／
  `_1000_103B_102C`／`_1000_103C_102C`／
  `_1000_1031_102C`／`_1000_1031_102C_103A`／
  `_1004_103A_1039_1000`／`_1004_103A_1039`／
  `_1000_1039_1000`／`_1000_1039`／`_1019_1039_1019`／
  `_1000_200D_102D`／`_1000_103B_1031_102C_103A`／
  `_103F_102C` の死にグリフです（実測）。部品は
  別々に入ります。`ကာ` を `က` と `ာ`、`ကိ` を `က` と
  `ိ`、`ကေ` を `က` と `ေ`、`ကျ` を `က` と `ျ`、
  `ကြွ` を `က` と `ြ` と `ွ`、`က်` を `က` と `်`、
  `က္က` を `က` と `္`、`င်္က` を `င` と `်` と `္` と
  `က`、`က့` を `က` と `့`、`ကံ` を `က` と `ံ` の
  隣に宣言すると文字列名は死んだまま共存し、部品が
  それぞれのコードポイントへ入ります（実測）。
- **名前の罠は両方向です。** 文字・書体名
  `myanmarka`／`myanmarkha`／`myanmarga`／
  `myanmarnga`／`myanmarca`／`myanmarna`／
  `myanmama`／`burmeseka`／`letterka`／`ka-myanmar`／
  `myanmar-ka`／`kamyanmar`／`myanmar`／`burmese`／
  `myanmarletterka`／`MyanmarKa`／`MYANMARKA` と裸の
  転写 `ka`／`kha`／`ga`／`gha`／`nga`／`ca`／
  `cha`／`ja`／`jha`／`nya`／`nnya`／`tta`／
  `ttha`／`dda`／`ddha`／`nna`／`ta`／`tha`／`da`／
  `dha`／`na`／`pa`／`pha`／`ba`／`bha`／`ma`／
  `ya`／`ra`／`la`／`wa`／`sa`／`ha`／`lla`／
  `shana`／`mone`／`greatsa`、母音・記号名
  `vowelsigntallaa`／`vowelsignaa`／`vowelsigni`／
  `vowelsignii`／`vowelsignu`／`vowelsignuu`／
  `vowelsigne`／`vowelsignai`／`aasign`／`isign`／
  `usign`／`esign`／`anusvara`／`dotbelow`／
  `visarga`／`virama`／`asat`／`medialya`／
  `medialra`／`medialwa`／`medialha`／
  `consonantsignmedialya`／`kinzi`／`signvirama`／
  `signasat`／`signanusvara`／`signdotbelow`／
  `signvisarga`／`littlesection`／`locative`／
  `completed`／`aforementioned`／`genitive`／
  `symbolgenitive`／`shanone`／`shanexclamation`／
  `tone1`／`hathi`、数字・通貨名
  `myanmardigitzero`／`myanmarzero`／
  `myanmardigitone`／`digitzero`／`kyat`／
  `kyatsign`／`myanmarkyat`／`currencykyat`／`pya`／
  `shandigitzero`、`uni1000`／`u1000`／`uni1001`／
  `uni102D`／`uni1039`／`uni103A`／`uni1040`／
  `uni104B` は全て cmap に入らない死にグリフです
  （実測）。`kyat` も入らず、死に名前 `kyat` は
  字面 `က` の隣に共存します（実測）。一方単独の
  母音文字 `a`／`e`／`i`／`o`／`u` は入りますが、
  行き先はミャンマーの独立母音ではなく ASCII の
  コードポイントです（実測）。`a` を字面 `အ`、`e` を
  `ဧ`、`i` を `ဣ`、`o` を `ဩ`、`u` を `ဥ` の隣に
  宣言すると共存し、cmap には U+0061 と U+1021、
  U+0065 と U+1027、U+0069 と U+1023、U+006F と
  U+1029、U+0075 と U+1025 が並びます（実測）。
  数字名 `zero`〜`nine` も U+0030〜U+0039 へ入り、
  ミャンマー数字 U+1040〜U+1049 ではありません。
  `period`／`comma`／`hyphen`／`asterisk`／`bar`／
  `slash`／`bracketleft`／`bracketright`／
  `parenleft`／`parenright`／`backslash`／
  `ellipsis`／`colon` は U+002E／U+002C／U+002D／
  U+002A／U+007C／U+002F／U+005B／U+005D／U+0028／
  U+0029／U+005C／U+2026／U+003A へ入り、little
  section `၊`（U+104A）や section `။`（U+104B）では
  ありません（実測）。`period` と字面 `။`、`comma` と
  字面 `၊`、`zero` と字面 `၀` は共存し、cmap に
  U+002E と U+104B、U+002C と U+104A、U+0030 と
  U+1040 が並びます（実測）。記号名のうち `section`
  だけは死なず他所へ入ります。`section` は U+00A7 へ
  入り section `။`（U+104B）ではなく、字面 `။` と
  共存して cmap に U+00A7 と U+104B が並びます
  （実測）。ミャンマー文字のコードポイントへ入るのは
  字面だけで、post 名は `uni1000`／`uni1001`／
  `uni1002`／`uni1004`／`uni1005`／`uni1014`／
  `uni1019` になります（読み戻し実測）。つまり
  `uni1000` は字面 `က` の行き先であって宣言して
  届く名前ではなく、`glyph("uni1000")` と字面 `က` の
  両宣言は post 名の衝突で `TH050` です（実測）。
  死に名前 `myanmarka` は字面 `က` の隣に警告なしで
  共存します（実測）。接尾辞付き字面 `က.alt`／
  `က.mark`／`က.sub`／`က.blwf`／`က.pstf`／
  `က.vert`／`က.abvm`／`မ.alt` も入らず post 名は
  `_1000.alt`／`_1000.mark`／`_1000.sub`／
  `_1000.blwf`／`_1000.pstf`／`_1000.vert`／
  `_1000.abvm`／`_1019.alt` です（実測）。`က.alt` は
  字面 `က` と共存します（実測）。同じ字面の二重
  宣言は `TH050` です（実測）。
- ブロックの残りも字面で入ります。ミャンマー文字
  ブロック U+1000〜U+109F の160件全て（未割り当ての
  隙間はありません）は `uniXXXX` の post 名で
  入ります（U+1000〜U+103F、U+1040〜U+107F、
  U+1080〜U+109F の3回に分けて実測）。送り幅は
  コードポイントから自動では付きません。`က`／母音
  記号 i `ိ`／u `ု`／dot below `့`／間隔のある aa
  `ာ`／前置母音 e `ေ`／virama `္`／asat `်`／
  medial ya `ျ`／数字ゼロ `၀` を `metrics` なしで
  幅800・lsb 150 の輪郭で宣言すると全て送り幅1100
  です（実測）。結合する母音記号・dot below・
  virama・asat・medial ya にもカテゴリ由来の送り幅0
  は付かず、送り幅0は `metrics` に明示する必要が
  あります。ミャンマー文字は単語間に空白を置かない
  ため単語区切りの制御文字が問題になります。
  U+200B（ZWSP）は字面で宣言すれば入り、U+200C／
  U+200D も同様ですが、`zwsp`／`zwnj`／`zwj` は
  入りません（実測）。
- `OS/2` の `ulUnicodeRange` は 0x00000001／0／0／0、
  `ulCodePageRange` は 0／0 です。分離実測では `က`
  単独でどちらも0（母音記号 i `ိ`・virama `္`・
  section `။`・数字ゼロ `၀`・shan exclamation `႟`
  単独でも0／0）、`space` 単独で範囲ビット 0x1 と
  コードページ0、ラテン `A` 単独で 0x1 と
  コードページ 0x20000001 です（実測）。範囲ビットは
  `space` 由来で、ミャンマー文字のコードページ
  ビットは立ちません。
- **`metrics` 省略は非対称な `မ` だけずれます。**
  全て省略しても警告なしで生成され、他の送り幅は
  再現されますが、`မ` は rsb 240 が lsb 200 の鏡像で
  ないため1200から1160へ落ちます（実測）。`မ` の
  送り幅4096は `TH202`、700は `TH201`＋`TH202` で
  どちらも生成されます（実測）。
- アンカーは文字体系でなく形に合わせます。
  `Baseline` は `က`／`ခ`／`င`／`စ`／`န`／`မ` で
  受け付けられ（6種とも
  `Contour[0].Extremes.Bottom` の代替可。左部が
  y = 260 止まりの `ခ` でも右縦棒が y = 0 に届く
  ため可、中央が −420 まで下りる `န` でも両側の
  縦棒が y = 0 で終わるため可）、下端360で吊り下がる
  `ဂ` では `TH004` です（実測）。`CapHeight` は上端
  1720が `head.yMax` になる `က` だけ受け付け
  （`Contour[0].Extremes.Top` の代替可）、上端が1560の
  他は `TH004`、それでも `OS/2` の `sCapHeight` は0の
  ままです（実測）。`XHeight` は7種全て `TH004`、
  `Descender` も y = −420（`head.yMin`）の `န` を
  含む7種全てで `TH004` です（実測）。
  `HorizontalBar.Middle` は `န`／`မ` で受け
  付けられ（`Contour[0].Extremes.Bottom` の代替可）、
  `က`／`ခ`／`ဂ` は `TH068`、`င`／`စ` は `TH004`
  です（実測）。歯が基部バーの上にあり上バーが
  分離している `စ` でも `TH004` です。
  `VerticalPair.Leftmost` は7種全てで受け付けられ、
  7種全てで `Contour[0].Extremes.Left` の代替に
  なります（実測）。例では扱いを揃えるため全輪郭を
  `Extremes` の Left／Bottom／Top で拘束しています。

読み戻して確認した値: グリフ順は
`['.notdef', 'uni1000', 'uni1001', 'uni1002', 'uni1004', 'uni1005', 'uni1014', 'uni1019', 'space']`、
cmap は Format 4／12 とも U+0020 とミャンマー7件の8件、
外接矩形は `က` (200, 0, 1000, 1720)、
`ခ` (200, 0, 1000, 1560)、`ဂ` (200, 360, 1000,
1560)、`င` (200, 0, 1000, 1560)、`စ` (200, 0,
1000, 1560)、`န` (200, −420, 1000, 1560)、`မ`
(200, 0, 960, 1560)、命令長はグリフ順に
26／26／14／14／26／14／14バイト、`hmtx` は7文字
とも (1200, 200)、`space` (512, 0) です。`head`
矩形は (100, −420, 1000, 1720)（xMin は
`.notdef`、yMin は `န`、xMax は幅1000の文字、yMax
は `က` 由来）、`hhea` の ascent／descent
1720／−420、`advanceWidthMax` 1200、`OS/2` の
`sTypoAscender`／`sTypoDescender` 1720／−420、
`usWinAscent`／`usWinDescent` 1720／420で、
`sxHeight` と `sCapHeight` はどちらも0です。出力に
GSUB／GPOS／GDEF／COLR／CPAL テーブルはありません。
全体チェックサムは `0xB1B0AFBA`（1552バイト）です。
実シェーパでの kinzi、virama の重ね、asat の末子音、
medial の付着、母音記号の配置と前置母音の並べ替え、
anusvara／dot below／visarga、ZWSP での単語区切り、
フォールバックと、ラスタライザでの描画は未検証です。

## sinhala-letters.tsharp と outline-sinhala.json

```sh
python3 truesharp.py examples/sinhala-letters.tsharp \
  --outline-json examples/outline-sinhala.json \
  -o sinhala-letters.ttf
```

シンハラ文字 `ක`／`ඛ`／`ග`／`ඞ`／`ච`／`න`／`ම`（ka／kha／ga／nga／
ca／na／ma、字面名）の例です。輪郭は実演用多角形で、シンハラ文字
の字形ではありません。`ක` はカウンター付きの胴が2本の脚で立ち上
端1740、`ඛ` は細いカウンターとベースラインまで届く右縦棒（左部は
y = 280 止まり）で上端1580、`ග` は下端380で吊り下がり、`ඞ` は上
バー・右縦棒・下バー、`ච` は基部バーの上の歯（y = 0〜680）と分離
した上バー（y = 1280〜1580）、`න` は3本の縦棒で中央だけ y = −400
まで下り両側は y = 0 で終わり、`ම` は上バーとベースラインへの斜
め画です。送り幅は7種とも1200（`ම` は幅770に対し lsb／rsb 200／
230 と意図的に非対称、他は幅800に対し200／200）、`space` 512 で
す。

- **al-lakuna 結合字・前置母音・母音記号の配置は行われません。**
  7文字は U+0D9A／U+0D9B／U+0D9C／U+0D9E／U+0DA0／U+0DB1／U+0DB8
  へ入るだけで、出力に GSUB／GPOS／GDEF はないため al-lakuna `්`
  （U+0DCA）での子音の結合、ZWJ 付き結合字 `ක්‍ෂ`（kssa）／
  `ත්‍ර`（rakaransaya）／`ක්‍ර`／`ක්‍ය`（yansaya）／`ර්‍ක`（
  repaya）の形成、前置母音記号 kombuva `ෙ`（U+0DD9）／diga 
  kombuva `ේ`（U+0DDA）／kombu deka `ෛ`（U+0DDB）と二部構成の 
  kombuva haa aela-pilla `ො`（U+0DDC）の並べ替え、上下・周囲の母
  音記号の配置、anusvaraya `ං`（U+0D82）／visargaya `ඃ`（U+0D83）／
  candrabindu `ඁ`（U+0D81）の適用はこのフォントでは行われません
  （実測）。シェーピングはテキストエンジン側の仕事で、未検証です。
  他の形は別々に入ります。`ක`／`ඛ`／独立母音 ayanna `අ`（U+0D85）／
  aayanna `ආ`（U+0D86）／aeyanna `ඇ`（U+0D87）／iyanna `ඉ`（
  U+0D89）／uyanna `උ`（U+0D8B）／eyanna `එ`（U+0D91）／oyanna 
  `ඔ`（U+0D94）／母音記号 aela-pilla `ා`（U+0DCF）／ketti 
  aeda-pilla `ැ`（U+0DD0）／ketti is-pilla `ි`（U+0DD2）／diga 
  is-pilla `ී`（U+0DD3）／ketti paa-pilla `ු`（U+0DD4）／diga 
  paa-pilla `ූ`（U+0DD6）／gaetta-pilla `ෘ`（U+0DD8）／kombuva 
  `ෙ`（U+0DD9）／diga kombuva `ේ`（U+0DDA）／kombu deka `ෛ`（
  U+0DDB）／kombuva haa aela-pilla `ො`（U+0DDC）／kombuva haa 
  diga aela-pilla `ෝ`（U+0DDD）／kombuva haa gayanukitta `ෞ`（
  U+0DDE）／gayanukitta `ෟ`（U+0DDF）／anusvaraya `ං`（U+0D82）／
  visargaya `ඃ`（U+0D83）／candrabindu `ඁ`（U+0D81）／al-lakuna 
  `්`（U+0DCA）／lith 数字ゼロ `෦`（U+0DE6）／kunddaliya `෴`（
  U+0DF4） を並べて宣言するとそれぞれのコードポイントへ入ります
  （実測）。文字列をそのままグリフ名に書いても入らず、`කා`／`කි`／
  `කී`／`කු`／`කූ`／`කෙ`／`කේ`／`කෛ`／`කො`／`කෝ`／`කෞ`／`කැ`／
  `කෑ`／`කෘ`／`කං`／`කඃ`／`ක්`／`ක්ක`／`ක්‍ක`／`ක්‍ෂ`／`ත්‍ර`／
  `ක්‍ර`／`ක්‍ය`／`ර්‍ක`／`ර්‍ය`／`ක‍ි`／`කෟ`／`කෲ` は post 名 
  `_0D9A_0DCF`／`_0D9A_0DD2`／`_0D9A_0DD3`／`_0D9A_0DD4`／
  `_0D9A_0DD6`／`_0D9A_0DD9`／`_0D9A_0DDA`／`_0D9A_0DDB`／
  `_0D9A_0DDC`／`_0D9A_0DDD`／`_0D9A_0DDE`／`_0D9A_0DD0`／
  `_0D9A_0DD1`／`_0D9A_0DD8`／`_0D9A_0D82`／`_0D9A_0D83`／
  `_0D9A_0DCA`／`_0D9A_0DCA_0D9A`／`_0D9A_0DCA_200D_0D9A`／
  `_0D9A_0DCA_200D_0DC2`／`_0DAD_0DCA_200D_0DBB`／
  `_0D9A_0DCA_200D_0DBB`／`_0D9A_0DCA_200D_0DBA`／
  `_0DBB_0DCA_200D_0D9A`／`_0DBB_0DCA_200D_0DBA`／
  `_0D9A_200D_0DD2`／`_0D9A_0DDF`／`_0D9A_0DF2` の死にグリフです
  （実測）。部品は別々に入ります。`කා` を `ක` と `ා`、`කි` を 
  `ක` と `ි`、`කෙ` を `ක` と `ෙ`、`කො` を `ක` と `ො`、`ක්` を 
  `ක` と `්`、`ක්ක` を `ක` と `්`、`ක්‍ෂ` を `ක` と `්` と `ෂ`、
  `ත්‍ර` を `ත` と `්` と `ර`、`ර්‍ක` を `ර` と `්` と `ක`、`කං`
  を `ක` と `ං` の隣に宣言すると文字列名は死んだまま共存し、部品
  がそれぞれのコードポイントへ入ります（実測）。

- **名前の罠は両方向です。** 文字・書体名 `sinhalaka`／
  `sinhalakha`／`sinhalaga`／`sinhalanga`／`sinhalaca`／
  `sinhalana`／`sinhalama`／`sinhaleseka`／`letterka`／
  `ka-sinhala`／`sinhala-ka`／`kasinhala`／`sinhala`／
  `sinhalese`／`sinhalaletterka`／`SinhalaKa`／`SINHALAKA` と裸
  の転写 `ka`／`kha`／`ga`／`gha`／`nga`／`ca`／`cha`／`ja`／
  `jha`／`nya`／`tta`／`ttha`／`dda`／`ddha`／`nna`／`ta`／`tha`／
  `da`／`dha`／`na`／`pa`／`pha`／`ba`／`bha`／`ma`／`ya`／`ra`／
  `la`／`va`／`sa`／`ha`／`lla`、Unicode 名由来 `fa`／
  `alpapraanakayanna`／`kayanna`／`gayanna`／`mayanna`／
  `nayanna`／`cayanna`／`ayanna`／`aayanna`／`aeyanna`／`iyanna`／
  `uyanna`／`eyanna`／`oyanna`／`kantajanaasikyaya`／
  `sanyakagayanna`／`ambabayanna`、母音・記号名 `aelapilla`／
  `aedapilla`／`ketiaedapilla`／`digaaedapilla`／`ispilla`／
  `ketiispilla`／`digaispilla`／`paapilla`／`ketipaapilla`／
  `digapaapilla`／`kombuva`／`digakombuva`／`kombudeka`／
  `kombuvahaaaelapilla`／`gayanukitta`／`digagayanukitta`／
  `gaettapilla`／`digagaettapilla`／`allakuna`／`al-lakuna`／
  `signallakuna`／`virama`／`anusvaraya`／`visargaya`／
  `candrabindu`／`signanusvaraya`／`signvisargaya`／
  `signcandrabindu`／`vowelsignaelapilla`／`vowelsignkombuva`／
  `vowelsignispilla`／`vowelsignpaapilla`／`aasign`／`isign`／
  `usign`／`esign`／`osign`／`anusvara`／`visarga`／`kunddaliya`／
  `punctuationkunddaliya`／`repaya`／`yansaya`／`rakaransaya`／
  `bandi`／`touching`／`conjunct`／`halant`、数字・通貨名 
  `sinhaladigitzero`／`sinhalalithdigitzero`／`lithdigitzero`／
  `lithzero`／`sinhalazero`／`digitzero`／`rupee`／`rupees`／
  `srilankanrupee`／`rs`／`cents`、`uni0D9A`／`u0D9A`／`uni0D9B`／
  `uni0DCA`／`uni0DCF`／`uni0DD9`／`uni0DE6`／`uni0DF4` は全て 
  cmap に入らない死にグリフです（実測）。`rupee` も入らず、死に
  名前 `rupee` は字面 `ක` の隣に共存します（実測）。一方単独の母
  音文字 `a`／`e`／`i`／`o`／`u` は入りますが、行き先はシンハラ
  の独立母音ではなく ASCII のコードポイントです（実測）。`a` を
  字面 `අ`、`e` を `එ`、`i` を `ඉ`、`o` を `ඔ`、`u` を `උ` の隣
  に宣言すると共存し、cmap には U+0061 と U+0D85、U+0065 と 
  U+0D91、U+0069 と U+0D89、U+006F と U+0D94、U+0075 と U+0D8B 
  が並びます（実測）。数字名 `zero`〜`nine` も U+0030〜U+0039 へ
  入り、lith 数字 U+0DE6〜U+0DEF ではありません。`period`／
  `comma`／`hyphen`／`asterisk`／`bar`／`slash`／`bracketleft`／
  `bracketright`／`parenleft`／`parenright`／`backslash`／
  `ellipsis`／`colon` は U+002E／U+002C／U+002D／U+002A／U+007C／
  U+002F／U+005B／U+005D／U+0028／U+0029／U+005C／U+2026／U+003A
  へ入り、kunddaliya `෴`（U+0DF4）ではありません（実測）。
  `period` と字面 `෴`、`zero` と字面 `෦` は共存し、cmap に 
  U+002E と U+0DF4、U+0030 と U+0DE6 が並びます（実測）。通貨名
  のうち `cent` だけは死なず他所へ入ります。`cent` は U+00A2 へ
  入りシンハラのセントではなく、字面 `ක` と共存して cmap に 
  U+00A2 と U+0D9A が並びます（実測）。シンハラ文字のコードポイ
  ントへ入るのは字面だけで、post 名は `uni0D9A`／`uni0D9B`／
  `uni0D9C`／`uni0D9E`／`uni0DA0`／`uni0DB1`／`uni0DB8` になりま
  す（読み戻し実測）。つまり `uni0D9A` は字面 `ක` の行き先であっ
  て宣言して届く名前ではなく、`glyph("uni0D9A")` と字面 `ක` の両
  宣言は post 名の衝突で `TH050` です（実測）。死に名前 
  `sinhalaka` は字面 `ක` の隣に警告なしで共存します（実測）。接
  尾辞付き字面 `ක.alt`／`ක.mark`／`ක.half`／`ක.blws`／`ක.abvs`／
  `ක.pstf`／`ක.pres`／`ම.alt` も入らず post 名は `_0D9A.alt`／
  `_0D9A.mark`／`_0D9A.half`／`_0D9A.blws`／`_0D9A.abvs`／
  `_0D9A.pstf`／`_0D9A.pres`／`_0DB8.alt` です（実測）。`ක.alt` 
  は字面 `ක` と共存します（実測）。同じ字面の二重宣言は `TH050` 
  です（実測）。

- **ブロックの残りも字面で入ります。** シンハラ文字ブロック 
  U+0D80〜U+0DFF の128件全て（未割り当ての隙間も含む）は 
  `uniXXXX` の post 名で入ります（U+0D80〜U+0DBF、U+0DC0〜U+0DFF
  の2回に分けて実測）。送り幅はコードポイントから自動では付きま
  せん。`ක`／母音記号 ketti is-pilla `ි`／ketti paa-pilla `ු`／
  間隔のある aela-pilla `ා`／前置母音 kombuva `ෙ`／al-lakuna `්`／
  anusvaraya `ං`／lith 数字ゼロ `෦`／kunddaliya `෴`／ketti 
  aeda-pilla `ැ` を `metrics` なしで幅800・lsb 150 の輪郭で宣言
  すると全て送り幅1100です（実測）。結合する母音記号・al-lakuna・
  anusvaraya にも送り幅0は付きません。U+200B（ZWSP）／U+200C／
  U+200D は字面で入りますが `zwsp`／`zwnj`／`zwj` は入りません（
  実測）。結合する母音記号・al-lakuna・anusvaraya にもカテゴリ由
  来の送り幅0は付かず、送り幅0は `metrics` に明示する必要があり
  ます。結合字は ZWJ の有無で形が変わるため制御文字が問題になり
  ます。U+200D は字面で宣言すれば入り、U+200B／U+200C も同様です
  が、`zwsp`／`zwnj`／`zwj` は入りません（実測）。

- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と 
  `ulCodePageRange` 0／0 について、分離実測では `ක` 単独でどちら
  も0（母音記号 ketti is-pilla・al-lakuna・kunddaliya・lith 数字
  ゼロ・anusvaraya 単独でも0／0）、`space` 単独で範囲ビット 0x1、
  ラテン `A` 単独で 0x1 とコードページ 0x20000001 です（実測）。
  範囲ビットは `space` 由来です。シンハラ文字のコードページビッ
  トは立ちません。

- **`metrics` 省略は非対称な `ම` だけずれます。** 全て省略しても
  警告なしで生成され、他の送り幅は再現されますが、非対称な `ම`（
  lsb／rsb 200／230）だけ送り幅が1200から1170へ落ちます（実測）。
  `ම` の送り幅4096は `TH202`、700は `TH201`＋`TH202` で生成はさ
  れます（実測）。

- **アンカーは文字体系でなく形に合わせます。** `Baseline` は `ක`／
  `ඛ`／`ඞ`／`ච`／`න`／`ම` で受け付けられ（6種とも 
  `Contour[0].Extremes.Bottom` の代替可。左部が y = 280 止まりの
  `ඛ` でも右縦棒が y = 0 に届くため可、中央が −400 まで下りる 
  `න` でも両側の縦棒が y = 0 で終わるため可）、下端380で吊り下が
  る `ග` では `TH004` です（実測）。`CapHeight` は上端1740が 
  `head.yMax` になる `ක` だけ受け付け（`Contour[0].Extremes.Top`
  の代替可）、上端1580の他は `TH004` で、`sCapHeight` は0のまま
  です。`XHeight`／`Descender` は7種全て `TH004` です（
  `Descender` は −400 の `න` でも）。`HorizontalBar.Middle` は 
  `න`／`ම` で可（`Contour[0].Extremes.Bottom` の代替可）で、`ක`／
  `ඛ`／`ග` は `TH068`、`ඞ`／`ච` は `TH004`、
  `VerticalPair.Leftmost` は7種全てで可で 
  `Contour[0].Extremes.Left` の代替にもなります（実測）。例では
  全輪郭を `Extremes` の Left／Bottom／Top で拘束して扱いを揃え
  ています。

読み戻して確認した値: グリフ順は 
`['.notdef', 'uni0D9A', 'uni0D9B', 'uni0D9C', 'uni0D9E', 'uni0DA0', 'uni0DB1', 'uni0DB8', 'space']`、
cmap は Format 4／12 とも U+0020 とシンハラ7件の8件、外接矩形は 
`ක` (200, 0, 1000, 1740)、`ඛ` (200, 0, 1000, 1580)、`ග` (200, 
380, 1000, 1580)、`ඞ` (200, 0, 1000, 1580)、`ච` (200, 0, 1000, 
1580)、`න` (200, −400, 1000, 1580)、`ම` (200, 0, 970, 1580)、命
令長はグリフ順に26／26／14／14／26／14／14バイト、`hmtx` は7文字
とも (1200, 200)、`space` (512, 0) です。`head` 矩形は (100, −
400, 1000, 1740)（xMin は `.notdef`、yMin は `න`、xMax は幅1000
の文字、yMax は `ක` 由来）、`hhea` の ascent／descent 1740／−400、
`advanceWidthMax` 1200、`OS/2` の `sTypoAscender`／
`sTypoDescender` 1740／−400、`usWinAscent`／`usWinDescent` 1740／
400で、`sxHeight` と `sCapHeight` はどちらも0です。出力に GSUB／
GPOS／GDEF／COLR／CPAL テーブルはありません。全体チェックサムは 
`0xB1B0AFBA`（1568バイト）です。実シェーパでの al-lakuna 結合字
（ZWJ 有無とも）、rakaransaya／yansaya／repaya、前置母音記号の並
べ替えと二部構成母音記号、母音記号の配置、anusvaraya／visargaya／
candrabindu、フォールバックと、ラスタライザでの見え方は未検証で
す。

## malayalam-letters.tsharp と outline-malayalam.json

```sh
python3 truesharp.py examples/malayalam-letters.tsharp \
  --outline-json examples/outline-malayalam.json \
  -o malayalam-letters.ttf
```

マラヤーラム文字 `ക`／`ഖ`／`ഗ`／`ങ`／`ച`／`ന`／`മ`（ka／kha／ga／nga
／ca／na／ma、字面名）の例です。輪郭は実演用多角形で、マラヤーラム文
字の字形ではありません。`ക` はカウンター付きの胴が2本の脚で立ち上端
1740、`ഖ` は細いカウンターとベースラインまで届く右縦棒（左部は y =
280 止まり）で上端1580、`ഗ` は下端380で吊り下がり、`ങ` は上バー・右
縦棒・下バー、`ച` は基部バーの上の歯（y = 0〜680）と分離した上バー（
y = 1280〜1580）、`ന` は3本の縦棒で中央だけ y = −400 まで下り両側は
y = 0 で終わり、`മ` は上バーとベースラインへの斜め画です。送り幅は7
種とも1200（`മ` は幅770に対し lsb／rsb 200／230 と意図的に非対称、他
は幅800に対し200／200）、`space` 512 です。

- **chandrakkala の結合字・chillu・dot reph・前置母音・母音記号の配
  置は行われません。** 7文字は U+0D15／U+0D16／U+0D17／U+0D19／U+0D1A
  ／U+0D28／U+0D2E へ入るだけで、出力に GSUB／GPOS／GDEF はないため
  virama（chandrakkala）`്`（U+0D4D）での子音の結合、子音+virama+ZWJ
  からの chillu 形成（`ന്‍`／`ര്‍`／`ല്‍`／`ള്‍`／`ണ്‍`／`ക്‍`）と原子
  chillu 文字の扱い、dot reph `ൎ`（U+0D4E）の処理、前置母音記号 e `െ`
  （U+0D46）／ee `േ`（U+0D47）／ai `ൈ`（U+0D48）と二部構成の o `ൊ`（
  U+0D4A）／oo `ോ`（U+0D4B）／au `ൌ`（U+0D4C）の並べ替え、上下・周囲の
  母音記号の配置、anusvara `ം`（U+0D02）／visarga `ഃ`（U+0D03）／
  candrabindu `ഁ`（U+0D01）の適用はこのフォントでは行われません（実測
  ）。シェーピングはテキストエンジン側の仕事で、未検証です。他の形は別
  々に入ります。`ക`／`ഖ`／独立母音 a `അ`（U+0D05）／aa `ആ`（U+0D06）／
  i `ഇ`（U+0D07）／u `ഉ`（U+0D09）／e `എ`（U+0D0E）／o `ഒ`（U+0D12）／
  母音記号 aa `ാ`（U+0D3E）／i `ി`（U+0D3F）／ii `ീ`（U+0D40）／u `ു`
  （U+0D41）／uu `ൂ`（U+0D42）／vocalic r `ൃ`（U+0D43）／e `െ`（U+0D46
  ）／ee `േ`（U+0D47）／ai `ൈ`（U+0D48）／o `ൊ`（U+0D4A）／oo `ോ`（
  U+0D4B）／au `ൌ`（U+0D4C）／au length mark `ൗ`（U+0D57）／anusvara
  `ം`（U+0D02）／visarga `ഃ`（U+0D03）／candrabindu `ഁ`（U+0D01）／
  virama（chandrakkala）`്`（U+0D4D）／dot reph `ൎ`（U+0D4E）／chillu
  n `ൻ`（U+0D7B）／chillu rr `ർ`（U+0D7C）／chillu l `ൽ`（U+0D7D）／
  chillu ll `ൾ`（U+0D7E）／chillu k `ൿ`（U+0D7F）／数字ゼロ `൦`（
  U+0D66）／date mark `൹`（U+0D79）／fraction one half `൴`（U+0D74）／
  para `൏`（U+0D4F） を並べて宣言するとそれぞれのコードポイントへ入り
  ます（実測）。文字列をそのままグリフ名に書いても入らず、`കാ`／`കി`／
  `കീ`／`കു`／`കൂ`／`കൃ`／`കെ`／`കേ`／`കൈ`／`കൊ`／`കോ`／`കൌ`／`ക`+au
  length mark（U+0D15 U+0D57）／`കം`／`കഃ`／`ക്`／`ക്ക`／`ക്ഷ`／`ങ്ക`
  ／`മ്പ`／`ന്റ`／ZWJ 付き chillu 文字列 `ന്‍`／`ര്‍`／`ല്‍`／`ള്‍`／
  `ണ്‍`／`ക്‍`／`ര്‍ക`／dot reph+`ക` `ൎക`／`ക`+ZWJ+`ി`（U+0D15 U+200D
  U+0D3F） は post 名 `_0D15_0D3E`／`_0D15_0D3F`／`_0D15_0D40`／
  `_0D15_0D41`／`_0D15_0D42`／`_0D15_0D43`／`_0D15_0D46`／`_0D15_0D47`
  ／`_0D15_0D48`／`_0D15_0D4A`／`_0D15_0D4B`／`_0D15_0D4C`／
  `_0D15_0D57`／`_0D15_0D02`／`_0D15_0D03`／`_0D15_0D4D`／
  `_0D15_0D4D_0D15`／`_0D15_0D4D_0D37`／`_0D19_0D4D_0D15`／
  `_0D2E_0D4D_0D2A`／`_0D28_0D4D_0D31`／`_0D28_0D4D_200D`／
  `_0D30_0D4D_200D`／`_0D32_0D4D_200D`／`_0D33_0D4D_200D`／
  `_0D23_0D4D_200D`／`_0D15_0D4D_200D`／`_0D30_0D4D_200D_0D15`／
  `_0D4E_0D15`／`_0D15_200D_0D3F` の死にグリフです（実測）。部品は別々
  に入ります。`കാ` を `ക` と `ാ`、`കി` を `ക` と `ി`、`കെ` を `ക` と
  `െ`、`കൊ` を `ക` と `ൊ`、`ക്` を `ക` と `്`、`ക്ക` を `ക` と `്`、
  `ക്ഷ` を `ക` と `്` と `ഷ`、ZWJ 付き chillu 文字列 `ന്‍` を原子
  chillu `ൻ`、`ൎക` を `ൎ` と `ക`、`കം` を `ക` と `ം` の隣に宣言すると
  文字列名は死んだまま共存し、部品（と原子 chillu）がそれぞれのコード
  ポイントへ入ります（実測）。

- **名前の罠は両方向です。** 文字・書体名・裸の転写 `malayalamka`／
  `malayalamkha`／`malayalamga`／`malayalamnga`／`malayalamca`／
  `malayalamna`／`malayalamma`／`letterka`／`ka-malayalam`／
  `malayalam-ka`／`kamalayalam`／`malayalam`／`malayalee`／
  `malayalamletterka`／`MalayalamKa`／`MALAYALAMKA`／`ka`／`kha`／`ga`
  ／`gha`／`nga`／`ca`／`cha`／`ja`／`jha`／`nya`／`tta`／`ttha`／
  `dda`／`ddha`／`nna`／`ta`／`tha`／`da`／`dha`／`na`／`nnna`／`pa`／
  `pha`／`ba`／`bha`／`ma`／`ya`／`ra`／`rra`／`la`／`lla`／`llla`／
  `va`／`sha`／`ssa`／`sa`／`ha`／`ttta`、母音・記号・chillu 名
  `aasign`／`isign`／`iisign`／`usign`／`uusign`／`vocalicrsign`／
  `esign`／`eesign`／`aisign`／`osign`／`oosign`／`ausign`／
  `aulengthmark`／`vowelsignaa`／`vowelsigni`／`vowelsigne`／
  `vowelsigno`／`chandrakkala`／`virama`／`signvirama`／`anusvara`／
  `visarga`／`candrabindu`／`combininganusvaraabove`／`signanusvara`／
  `signvisarga`／`signcandrabindu`／`dotreph`／`reph`／`letterdotreph`
  ／`chillu`／`chillunn`／`chillun`／`chillurr`／`chillul`／`chillull`
  ／`chilluk`／`chillum`／`chilluy`／`chillulll`／`letterchillun`／
  `avagraha`／`signavagraha`／`verticalbarvirama`／`circularvirama`／
  `para`／`signpara`／`datemark`、数字・分数・通貨・uni 名
  `malayalamdigitzero`／`digitzero`／`malayalamzero`／`numberten`／
  `numberhundred`／`numberthousand`／`malayalamfractiononehalf`／
  `fractiononehalf`／`fractiononequarter`／`rupee`／`rupees`／
  `indianrupee`／`rupeesymbol`／`rs`／`cents`／`uni0D15`／`u0D15`／
  `uni0D16`／`uni0D4D`／`uni0D3E`／`uni0D46`／`uni0D7B`／`uni0D4E`／
  `uni0D66`／`uni0D79` は全て cmap に入らない死にグリフです（実測）。
  `rupee` も入らず、死に名前 `rupee` は字面 `ക` の隣に共存します（実測
  ）。一方単独の母音文字 `a`／`e`／`i`／`o`／`u` は入りますが、行き先
  はマラヤーラムの独立母音ではなく ASCII のコードポイントです（実測）
  。`a` を字面 `അ`、`e` を `എ`、`i` を `ഇ`、`o` を `ഒ`、`u` を `ഉ` の
  隣に宣言すると共存し、cmap には U+0061 と U+0D05、U+0065 と U+0D0E、
  U+0069 と U+0D07、U+006F と U+0D12、U+0075 と U+0D09 が並びます（実
  測）。数字名 `zero`〜`nine` も U+0030〜U+0039 へ入り、マラヤーラム数
  字 U+0D66〜U+0D6F ではありません。`period`／`comma`／`hyphen`／
  `asterisk`／`bar`／`slash`／`bracketleft`／`bracketright`／
  `parenleft`／`parenright`／`backslash`／`ellipsis`／`colon` は
  U+002E／U+002C／U+002D／U+002A／U+007C／U+002F／U+005B／U+005D／
  U+0028／U+0029／U+005C／U+2026／U+003A へ入り、date mark `൹`（U+0D79
  ）ではありません（実測）。`period` と字面 `൹`、`zero` と字面 `൦` は
  共存し、cmap に U+002E と U+0D79、U+0030 と U+0D66 が並びます（実測
  ）。通貨名・分数名は死なず他所へ入ります。`cent` は U+00A2 へ入りマ
  ラヤーラムのセントではなく、字面 `ക` と共存して cmap に U+00A2 と
  U+0D15 が並びます（実測）。`onequarter`／`onehalf`／`threequarters`
  ／`oneeighth`／`fraction` は U+00BC／U+00BD／U+00BE／U+215B／U+2044
  へ入りマラヤーラムの分数ではなく、`onequarter` と字面 `൳`、`onehalf`
  と字面 `൴`、`threequarters` と字面 `൵` は共存して cmap に U+00BC と
  U+0D73、U+00BD と U+0D74、U+00BE と U+0D75 が並びます（実測）。マラ
  ヤーラム文字のコードポイントへ入るのは字面だけで、post 名は
  `uni0D15`／`uni0D16`／`uni0D17`／`uni0D19`／`uni0D1A`／`uni0D28`／
  `uni0D2E` になります（読み戻し実測）。つまり `uni0D15` は字面 `ക` の
  行き先であって宣言して届く名前ではなく、`glyph("uni0D15")` と字面
  `ക` の両宣言は post 名の衝突で `TH050` です（実測）。死に名前
  `malayalamka` は字面 `ക` の隣に警告なしで共存します（実測）。接尾辞
  付き字面 `ക.alt`／`ക.mark`／`ക.half`／`ക.blws`／`ക.abvs`／`ക.pstf`／
  `ക.pres`／`മ.alt` も入らず post 名は `_0D15.alt`／`_0D15.mark`／
  `_0D15.half`／`_0D15.blws`／`_0D15.abvs`／`_0D15.pstf`／`_0D15.pres`
  ／`_0D2E.alt` です（実測）。`ക.alt` は字面 `ക` と共存します（実測）
  。同じ字面の二重宣言は `TH050` です（実測）。

- **ブロックの残りも字面で入ります。** マラヤーラム文字ブロック
  U+0D00〜U+0D7F の128件全て（未割り当ての隙間も含む）は `uniXXXX` の
  post 名で入ります（U+0D00〜U+0D3F、U+0D40〜U+0D7F の2回に分けて実測
  ）。送り幅はコードポイントから自動では付きません。`ക`／母音記号 i
  `ി`／u `ു`／間隔のある aa `ാ`／前置母音 e `െ`／virama `്`／anusvara
  `ം`／数字ゼロ `൦`／date mark `൹`／chillu n `ൻ` を `metrics` なしで幅
  800・lsb 150 の輪郭で宣言すると全て送り幅1100です（実測）。結合する
  母音記号・virama・anusvara にもカテゴリ由来の送り幅0は付かず、送り幅
  0は `metrics` に明示する必要があります。chillu は ZWJ の有無で形が変
  わるため制御文字が問題になります。U+200B（ZWSP）／U+200C／U+200D は
  字面で入りますが `zwsp`／`zwnj`／`zwj` は入りません（実測）。

- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と
  `ulCodePageRange` 0／0 について、分離実測では `ക` 単独でどちらも0（
  母音記号 i・virama・date mark・数字ゼロ・anusvara・chillu n・dot
  reph 単独でも0／0）、`space` 単独で範囲ビット 0x1、ラテン `A` 単独で
  0x1 とコードページ 0x20000001 です（実測）。範囲ビットは `space` 由
  来です。マラヤーラム文字のコードページビットは立ちません。

- **`metrics` 省略は非対称な `മ` だけずれます。** 全て省略しても警告
  なしで生成され、他の送り幅は再現されますが、非対称な `മ`（lsb／rsb
  200／230）だけ送り幅が1200から1170へ落ちます（実測）。`മ` の送り幅
  4096は `TH202`、700は `TH201`＋`TH202` で生成はされます（実測）。

- **アンカーは文字体系でなく形に合わせます。** `Baseline` は `ക`／
  `ഖ`／`ങ`／`ച`／`ന`／`മ` で受け付けられ（6種とも
  `Contour[0].Extremes.Bottom` の代替可。左部が y = 280 止まりの `ഖ`
  でも右縦棒が y = 0 に届くため可、中央が −400 まで下りる `ന` でも両側
  の縦棒が y = 0 で終わるため可）、下端380で吊り下がる `ഗ` では
  `TH004` です（実測）。`CapHeight` は上端1740が `head.yMax` になる
  `ക` だけ受け付け（`Contour[0].Extremes.Top` の代替可）、上端1580の他
  は `TH004` で、`sCapHeight` は0のままです。`XHeight`／`Descender` は
  7種全て `TH004` です（`Descender` は −400 の `ന` でも）。
  `HorizontalBar.Middle` は `ന`／`മ` で可（
  `Contour[0].Extremes.Bottom` の代替可）で、`ക`／`ഖ`／`ഗ` は `TH068`
  、`ങ`／`ച` は `TH004`、`VerticalPair.Leftmost` は7種全てで可で
  `Contour[0].Extremes.Left` の代替にもなります（実測）。例では全輪郭
  を `Extremes` の Left／Bottom／Top で拘束して扱いを揃えています。

読み戻して確認した値: グリフ順は
`['.notdef', 'uni0D15', 'uni0D16', 'uni0D17', 'uni0D19', 'uni0D1A', 'uni0D28', 'uni0D2E', 'space']`
、cmap は Format 4／12 とも U+0020 とマラヤーラム7件の8件、外接矩形
は `ക` (200, 0, 1000, 1740)、`ഖ` (200, 0, 1000, 1580)、`ഗ` (200, 380
, 1000, 1580)、`ങ` (200, 0, 1000, 1580)、`ച` (200, 0, 1000, 1580)、
`ന` (200, −400, 1000, 1580)、`മ` (200, 0, 970, 1580)、命令長はグリフ
順に26／26／14／14／26／14／14バイト、`hmtx` は7文字とも (1200, 200)
、`space` (512, 0) です。`head` 矩形は (100, −400, 1000, 1740)（xMin
は `.notdef`、yMin は `ന`、xMax は幅1000の文字、yMax は `ക` 由来）、
`hhea` の ascent／descent 1740／−400、`advanceWidthMax` 1200、`OS/2`
の `sTypoAscender`／`sTypoDescender` 1740／−400、`usWinAscent`／
`usWinDescent` 1740／400で、`sxHeight` と `sCapHeight` はどちらも0で
す。出力に GSUB／GPOS／GDEF／COLR／CPAL テーブルはありません。全体チ
ェックサムは `0xB1B0AFBA`（1548バイト）です。実シェーパでの
chandrakkala の結合字、ZWJ 付き chillu 形成と原子 chillu、dot reph、
前置母音記号の並べ替えと二部構成母音記号、母音記号の配置、anusvara／
visarga／candrabindu、フォールバックと、ラスタライザでの見え方は未検
証です。

## cherokee-letters.tsharp と outline-cherokee.json

```sh
python3 truesharp.py examples/cherokee-letters.tsharp \
  --outline-json examples/outline-cherokee.json \
  -o cherokee-letters.ttf
```

チェロキー文字 `Ꭰ`／`Ꭱ`／`Ꭲ`／`Ꭳ`／`Ꭴ`／`Ꭵ`／`Ꭶ`（a／e／i／o／u／v／ga、
字面名）の例です。輪郭は実演用多角形で、チェロキー文字の字形ではありませ
ん。`Ꭰ` はカウンター付きの胴が2本の脚で立ち上端1740、`Ꭱ` は細いカウンター
とベースラインまで届く右縦棒（左部は y = 280 止まり）で上端1580、`Ꭲ` は
下端380で吊り下がり、`Ꭳ` は上バー・右縦棒・下バー、`Ꭴ` は基部バーの上の
歯（y = 0〜680）と分離した上バー（y = 1280〜1580）、`Ꭵ` は3本の縦棒で中
央だけ y = −400 まで下り両側は y = 0 で終わり、`Ꭶ` は上バーとベースライ
ンへの斜め画です。送り幅は7種とも1200（`Ꭶ` は幅770に対し lsb／rsb 200／
230 と意図的に非対称、他は幅800に対し200／200）、`space` 512 です。

- **大文字・小文字の変換も音節の分解も行われません。** 7文字は U+13A0／
  U+13A1／U+13A2／U+13A3／U+13A4／U+13A5／U+13A6 へ入るだけで、出力に
  GSUB／GPOS／GDEF はないため、大文字を宣言しても小文字 `ꭰ`／`ꭱ`／`ꭲ`／
  `ꭳ`／`ꭴ`／`ꭵ`／`ꭶ`（U+AB70〜U+AB76）は付いて来ず、逆に小文字だけを宣言
  しても大文字は入りません（単独宣言の cmap で実測）。小文字の置き場所も
  一様ではなく、a〜ya の小文字はチェロキー補助ブロック U+AB70〜U+ABBF、
  ye〜mv の小文字 `ᏸ`／`ᏹ`／`ᏺ`／`ᏻ`／`ᏼ`／`ᏽ` は大文字と同じブロックの
  U+13F8〜U+13FD です。音節文字 `Ꭶ`（ga）が子音と母音へ分解されることも、
  母音なしの `Ꮝ`（s、U+13CD）や結合アクセント（U+0301）の配置、ZWJ／ZWNJ
  での結合もこのフォントでは行われません（実測）。大小変換とシェーピング
  はテキストエンジン側の仕事で、未検証です。他の形は別々に入ります。`Ꭰ`／
  `Ꭱ`／小文字 a `ꭰ`（U+AB70）／e `ꭱ`（U+AB71）／i `ꭲ`（U+AB72）／o `ꭳ`（
  U+AB73）／u `ꭴ`（U+AB74）／v `ꭵ`（U+AB75）／ga `ꭶ`（U+AB76）／ka `Ꭷ`（
  U+13A7）／ge `Ꭸ`（U+13A8）／gi `Ꭹ`（U+13A9）／go `Ꭺ`（U+13AA）／gu `Ꭻ`
  （U+13AB）／gv `Ꭼ`（U+13AC）／s `Ꮝ`（U+13CD）／小文字 s `ꮝ`（U+AB9D）／
  ye `Ᏸ`（U+13F0）／yi `Ᏹ`（U+13F1）／yo `Ᏺ`（U+13F2）／yu `Ᏻ`（U+13F3）／
  yv `Ᏼ`（U+13F4）／mv `Ᏽ`（U+13F5）／小文字 ye `ᏸ`（U+13F8）／yi `ᏹ`（
  U+13F9）／yo `ᏺ`（U+13FA）／yu `ᏻ`（U+13FB）／yv `ᏼ`（U+13FC）／mv `ᏽ`
  （U+13FD）を並べて宣言するとそれぞれのコードポイントへ入ります（実測）。
  文字列をそのままグリフ名に書いても入らず、`ᎠᎡ`／`ᎦᎠ`／`Ꭶꭰ`／`ꭶꭰ`／`Ꭰ`+
  結合アクセント（U+13A0 U+0301）／`Ꭶ`+結合アクセント（U+13A6 U+0301）／
  `Ꭰ`+ZWJ+`Ꭱ`（U+13A0 U+200D U+13A1）／`ᎦᎦ`／`ꭰꭱ`／`ᏍᎠ`／`ᎧᎠ`／`Ꭰ`+ZWNJ+
  `Ꭱ`（U+13A0 U+200C U+13A1）は post 名 `_13A0_13A1`／`_13A6_13A0`／
  `_13A6_AB70`／`_AB76_AB70`／`_13A0_0301`／`_13A6_0301`／
  `_13A0_200D_13A1`／`_13A6_13A6`／`_AB70_AB71`／`_13CD_13A0`／
  `_13A7_13A0`／`_13A0_200C_13A1` の死にグリフです（実測）。部品は別々に
  入ります。`ᎦᎠ` を `Ꭶ` と `Ꭰ`、`Ꭰ`+結合アクセントを `Ꭰ` と結合アクセン
  ト字面の隣に宣言すると文字列名は死んだまま共存し、部品がそれぞれのコー
  ドポイントへ入ります（実測）。大小の組も別々です。小文字 `ꭶ` と大文字
  `Ꭶ`、小文字 `ꭰ` と大文字 `Ꭰ`、小文字 `ᏸ` と大文字 `Ᏸ` は共存して cmap
  に U+AB76 と U+13A6、U+AB70 と U+13A0、U+13F8 と U+13F0 が並びます（実
  測）。

- **名前の罠は両方向です。** 文字・書体名 `cherokeea`／`cherokeee`／
  `cherokeei`／`cherokeeo`／`cherokeeu`／`cherokeev`／`cherokeega`／
  `cherokeeka`／`cherokeesmallga`／`smallga`／`letterga`／`ga-cherokee`／
  `cherokee-ga`／`gacherokee`／`cherokee`／`tsalagi`／`cherokeeletterga`／
  `CherokeeGa`／`CHEROKEEGA`／`cherokeesyllabary`／`sequoyah`／
  `cherokeesmallletterga`／`smallletterga`、裸の転写 `ga`／`ka`／`ge`／
  `gi`／`go`／`gu`／`gv`／`ha`／`he`／`hi`／`ho`／`hu`／`hv`／`la`／`le`／
  `li`／`lo`／`lu`／`lv`／`ma`／`me`／`mi`／`mo`／`na`／`hna`／`nah`／
  `ne`／`ni`／`no`／`nv`／`qua`／`que`／`qui`／`quo`／`quu`／`quv`／`sa`／
  `se`／`si`／`so`／`su`／`sv`／`da`／`ta`／`de`／`te`／`di`／`ti`／`do`／
  `du`／`dv`／`dla`／`tla`／`tle`／`tli`／`tlo`／`tlu`／`tlv`／`tsa`／
  `tse`／`tsi`／`tso`／`tsu`／`tsv`／`wa`／`we`／`wi`／`wo`／`wu`／`wv`／
  `ya`／`ye`／`yi`／`yo`／`yu`／`yv`／`mv`、数字・通貨・uni 名
  `cherokeedigitzero`／`digitzero`／`cherokeezero`／`numberten`／
  `numberhundred`／`rupee`／`rupees`／`cents`／`dollars`／`apostrophe`／`uni13A0`／
  `u13A0`／`uni13A6`／`uniAB70`／`uniAB76`／`uni13F8`／`uni13CD`／
  `uni13F5` は全て cmap に入らない死にグリフです（実測）。転写の例外は
  `mu`／`nu` で、死なずに `mu` は U+00B5、`nu` は U+03BD へ入り、字面
  `Ꮍ`（mu、U+13BD）／`Ꮔ`（nu、U+13C4）と共存してcmap に U+00B5 と U+13BD、
  U+03BD と U+13C4 が並びます（実測）。一方単独の `a`／`e`／`i`／`o`／
  `u`／`v`／`s` は入りますが、行き先はチェロキー文字ではなく ASCII の
  U+0061／U+0065／U+0069／U+006F／U+0075／U+0076／U+0073 です（実測）。
  大文字の `A`／`E`／`I`／`O`／`U`／`V`／`S` もASCII の U+0041／U+0045／
  U+0049／U+004F／U+0055／U+0056／U+0053 へ入ります（実測）。`a` を字面
  `ꭰ` とも `Ꭰ` とも、`A` を `Ꭰ`、`v` を `Ꭵ` とも `ꭵ` とも、`s` を `Ꮝ` と
  も `ꮝ` とも隣に宣言すると共存し、cmap には U+0061 と U+AB70、U+0061 と
  U+13A0、U+0041 と U+13A0、U+0076 と U+13A5、U+0076 と U+AB75、U+0073
  と U+13CD、U+0073 と U+AB9D が並びます（実測）。数字名 `zero`〜`nine`
  も U+0030〜U+0039 へ入ります。`period`／`comma`／`hyphen`／`asterisk`／
  `bar`／`slash`／`bracketleft`／`bracketright`／`parenleft`／
  `parenright`／`backslash`／`ellipsis`／`colon`／`question`／`exclam`／
  `quotedbl`／`quotesingle`／`semicolon` は U+002E／U+002C／U+002D／
  U+002A／U+007C／U+002F／U+005B／U+005D／U+0028／U+0029／U+005C／U+2026／
  U+003A／U+003F／U+0021／U+0022／U+0027／U+003B へ入ります（実測）。
  `period` と字面 `Ꭰ`、`zero` と字面 `Ꭰ` は共存して cmap に U+002E と
  U+13A0、U+0030 と U+13A0 が並びます（実測）。通貨名も死なず他所へ入り
  ます。`dollar` は U+0024、`cent` は U+00A2 へ入り、どちらも字面 `Ꭰ` と
  共存して cmap に U+0024 と U+13A0、U+00A2 と U+13A0 が並びます（実測）。
  チェロキー文字のコードポイントへ入るのは字面だけで、post 名は
  `uni13A0`／`uni13A1`／`uni13A2`／`uni13A3`／`uni13A4`／`uni13A5`／
  `uni13A6` になります（読み戻し実測）。つまり `uni13A0` は字面 `Ꭰ` の行
  き先であって宣言して届く名前ではなく、`glyph("uni13A0")` と字面 `Ꭰ` の
  両宣言は post 名の衝突で `TH050` です（実測）。死に名前 `cherokeega`／
  `ga` は字面 `Ꭶ` の隣に警告なしで共存します（実測）。接尾辞付き字面
  `Ꭰ.alt`／`Ꭰ.smcp`／`Ꭰ.case`／`Ꭰ.sups`／`Ꭰ.init`／`Ꭶ.alt`／`ꭰ.alt` も入
  らず post 名は `_13A0.alt`／`_13A0.smcp`／`_13A0.case`／`_13A0.sups`／
  `_13A0.init`／`_13A6.alt`／`_AB70.alt` です（実測）。`Ꭰ.alt` は字面
  `Ꭰ` と共存します（実測）。同じ字面の二重宣言は `TH050` です（実測）。

- **ブロックの残りも字面で入ります。** チェロキー文字ブロック U+13A0〜
  U+13FF の96件全て（未割り当ての U+13F6／U+13F7／U+13FE／U+13FF も含む）
  は `uniXXXX` の post 名で入ります（U+13A0〜U+13CF、U+13D0〜U+13FF の2
  回に分けて実測）。チェロキー補助ブロック U+AB70〜U+ABBF の80件も同様で
  す（U+AB70〜U+AB97、U+AB98〜U+ABBF の2回に分けて実測）。送り幅はコード
  ポイントから自動では付きません。大文字 `Ꭰ`／小文字 `ꭰ`／大文字 `Ꭶ`／小
  文字 `ꭶ`／ye `Ᏸ`／小文字 ye `ᏸ`／s `Ꮝ`／小文字 s `ꮝ` を `metrics` なし
  で幅800・lsb 150 の輪郭で宣言すると全て送り幅1100です（実測）。小文字
  だからといって小さい送り幅が自動で付くことはなく、大小で送り幅を変える
  なら `metrics` に明示する必要があります。U+200B（ZWSP）／U+200C／
  U+200D は字面で入りますが `zwsp`／`zwnj`／`zwj` は入りません（実測）。

- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と `ulCodePageRange` 0／
  0 について、分離実測では `Ꭰ` 単独でどちらも0（小文字 `ꭰ`・ye `Ᏸ`・小文
  字 ye `ᏸ`・s `Ꮝ`・小文字 s `ꮝ` 単独でも0／0）、`space` 単独で範囲ビッ
  ト 0x1、ラテン `A`／`a` 単独で 0x1 とコードページ 0x20000001 です（実
  測）。範囲ビットは `space` 由来です。チェロキー文字のコードページビッ
  トは立ちません。

- **`metrics` 省略は非対称な `Ꭶ` だけずれます。** 全て省略しても警告なし
  で生成され、他の送り幅は再現されますが、非対称な `Ꭶ`（lsb／rsb 200／
  230）だけ送り幅が1200から1170へ落ちます（実測）。`Ꭶ` の送り幅4096は
  `TH202`、700は `TH201`＋`TH202` で生成はされます（実測）。

- **アンカーは文字体系でなく形に合わせます。** `Baseline` は `Ꭰ`／`Ꭱ`／
  `Ꭳ`／`Ꭴ`／`Ꭵ`／`Ꭶ` で受け付けられ（6種とも
  `Contour[0].Extremes.Bottom` の代替可。左部が y = 280 止まりの `Ꭱ` で
  も右縦棒が y = 0 に届くため可、中央が −400 まで下りる `Ꭵ` でも両側の縦
  棒が y = 0 で終わるため可）、下端380で吊り下がる `Ꭲ` では `TH004` です
  （実測）。`CapHeight` は上端1740が `head.yMax` になる `Ꭰ` だけ受け付け
  （`Contour[0].Extremes.Top` の代替可）、上端1580の他は `TH004` で、
  `sCapHeight` は0のままです。`XHeight`／`Descender` は7種全て `TH004`
  です（`Descender` は −400 の `Ꭵ` でも）。`HorizontalBar.Middle` は `Ꭵ`／
  `Ꭶ` で可（`Contour[0].Extremes.Bottom` の代替可）で、`Ꭰ`／`Ꭱ`／`Ꭲ` は
  `TH068`、`Ꭳ`／`Ꭴ` は `TH004`、`VerticalPair.Leftmost` は7種全てで可で
  `Contour[0].Extremes.Left` の代替にもなります（実測）。例では全輪郭を
  `Extremes` の Left／Bottom／Top で拘束して扱いを揃えています。

読み戻して確認した値: グリフ順は
`['.notdef', 'uni13A0', 'uni13A1', 'uni13A2', 'uni13A3', 'uni13A4', 'uni13A5', 'uni13A6', 'space']`、
cmap は Format 4／12 とも U+0020 とチェロキー7件の8件、外接矩形は `Ꭰ` (
200, 0, 1000, 1740)、`Ꭱ` (200, 0, 1000, 1580)、`Ꭲ` (200, 380, 1000, 1580
)、`Ꭳ` (200, 0, 1000, 1580)、`Ꭴ` (200, 0, 1000, 1580)、`Ꭵ` (200, −400,
1000, 1580)、`Ꭶ` (200, 0, 970, 1580)、命令長はグリフ順に26／26／14／14／
26／14／14バイト、`hmtx` は7文字とも (1200, 200)、`space` (512, 0) です。
`head` 矩形は (100, −400, 1000, 1740)（xMin は `.notdef`、yMin は `Ꭵ`、
xMax は幅1000の文字、yMax は `Ꭰ` 由来）、`hhea` の ascent／descent 1740／
−400、`advanceWidthMax` 1200、`OS/2` の `sTypoAscender`／
`sTypoDescender` 1740／−400、`usWinAscent`／`usWinDescent` 1740／400で、
`sxHeight` と `sCapHeight` はどちらも0です。出力に GSUB／GPOS／GDEF／
COLR／CPAL テーブルはありません。全体チェックサムは `0xB1B0AFBA`（1488バ
イト）です。実シェーパでの大小変換・ケースフォールディング、音節の分解・
結合、結合アクセントの配置、ZWJ／ZWNJ の扱い、フォールバックと、ラスタラ
イザでの見え方は未検証です。

## bengali-letters.tsharp と outline-bengali.json

```sh
python3 truesharp.py examples/bengali-letters.tsharp \
  --outline-json examples/outline-bengali.json \
  -o bengali-letters.ttf
```

ベンガル文字 `অ`／`আ`／`ক`／`র`／`ি`／`্`／`ড়`（a／aa／
ka／ra／母音記号 i／virama／rra、字面名）の例です。輪郭は実演用多角形
で、ベンガル文字の字形ではありません。`অ` はカウンター付きの胴が2本の
脚で立ち上端1740、`আ` は細いカウンターとベースラインまで届く右縦棒
（左部は y = 280 止まり）で上端1580、`ক` は下端380で吊り下がり、`র`
は上バー・右縦棒・下バー、`ি` は基部バーの上の歯（y = 0〜680）と分
離した上バー（y = 1280〜1580）、`্` は3本の縦棒で中央だけ y = −400
まで下り両側は y = 0 で終わり、`ড়` は上バーとベースラインへの斜め画
です。送り幅は7種とも1200（`ড়` は幅770に対し lsb／rsb 200／230 と意
図的に非対称、他は幅800に対し200／200）、`space` 512 です。母音記号
`ি` と virama `্` にも他と同じ1200を明示しています。

- **結合字・repha・前置母音記号・二部構成母音記号・nukta 合成は行われ
  ません。** 7グリフは U+0985／U+0986／U+0995／U+09B0／U+09BF／
  U+09CD／U+09DC へ入るだけで、出力に GSUB／GPOS／GDEF はないため、
  `ক` と `্` を宣言しても結合字 `ক্ক` は作られず、`র` と
  `্` を宣言しても `র্ক` の repha は作られず、`কি` の前置
  母音記号 `ি` の並べ替え・配置も、`কো` の二部構成母音記号が
  `কো` へ分かれる（逆も）ことも、`ড়`（U+09DC）が `ড`＋nukta
  `়` へ分解される（逆に組み立てられる）こともありません（実測）。
  シェーピングはテキストエンジン側の仕事で、未検証です。他の形は別々に
  入ります。`অ`／`আ`／`ই`（i、U+0987）／`এ`（e、U+098F）／
  `ও`（o、U+0993）／`ক`／`খ`（kha、U+0996）／`গ`（ga、
  U+0997）／`ড`（dda、U+09A1）／`ঢ`（ddha、U+09A2）／`ত`（ta、
  U+09A4）／`প`（pa、U+09AA）／`ম`（ma、U+09AE）／`য`（ya、
  U+09AF）／`র`／`ল`（la、U+09B2）／`স`（sa、U+09B8）／`হ`
  （ha、U+09B9）／`়`（nukta、U+09BC）／`া`（母音記号 aa、
  U+09BE）／`ি`／`ী`（母音記号 ii、U+09C0）／`ু`（母音記号
  u、U+09C1）／`ে`（母音記号 e、U+09C7）／`ৈ`（母音記号 ai、
  U+09C8）／`ো`（母音記号 o、U+09CB）／`ৌ`（母音記号 au、
  U+09CC）／`্`／`ৎ`（khanda ta、U+09CE）／`ৗ`（au length
  mark、U+09D7）／`ড়`／`ঢ়`（rha、U+09DD）／`য়`（yya、
  U+09DF）／`০`（数字0、U+09E6）／`১`（数字1、U+09E7）／`৯`
  （数字9、U+09EF）／`৲`（rupee mark、U+09F2）／`৳`（rupee
  sign、U+09F3）／`ঁ`（candrabindu、U+0981）／`ং`（anusvara、
  U+0982）／`ঃ`（visarga、U+0983）／`ঽ`（avagraha、U+09BD）を
  並べて宣言するとそれぞれのコードポイントへ入ります（実測）。文字列を
  そのままグリフ名に書いても入らず、`ক্ক`／`র্ক`／
  `কি`／`কা`／`কো`／`কো`／`ড়`／`য়`／`ক্`+ZWJ
  （U+0995 U+09CD U+200D）／`ক্`+ZWNJ+`ক`／`ক`+結合アクセント
  （U+0995 U+0301）／`ক্র`／`ত্`+ZWJ／`কু`／`অআ` は post 名
  `_0995_09CD_0995`／`_09B0_09CD_0995`／`_0995_09BF`／`_0995_09BE`／
  `_0995_09CB`／`_0995_09C7_09BE`／`_09A1_09BC`／`_09AF_09BC`／
  `_0995_09CD_200D`／`_0995_09CD_200C_0995`／`_0995_0301`／
  `_0995_09CD_09B0`／`_09A4_09CD_200D`／`_0995_09C1`／`_0985_0986` の
  死にグリフです（実測）。部品は別々に入ります。`ক্ক` を `ক`
  と `্`、`কি` を `ক` と `ি` の隣に宣言すると文字列名は
  死んだまま共存し、部品がそれぞれのコードポイントへ入ります（実測）。
  nukta の組も別々です。`ড়` を `ড়`・`ড`・`়`、`য়` を
  `য়`・`য`・`়` の隣に宣言すると共存し、cmap には U+09DC と
  U+09A1 と U+09BC、U+09DF と U+09AF と U+09BC だけが並びます（実
  測）。分解列の名前が合成済みコードポイントへ入ることはありません。

- **名前の罠は両方向です。** 文字・書体名 `bengalia`／`bengalika`／
  `bengalira`／`bengalii`／`bengalivirama`／`bengalinukta`／
  `ka-bengali`／`bengali-ka`／`kabengali`／`bengali`／`bangla`／
  `bengaliletterka`／`letterka`／`bengalisignvirama`／`signvirama`／
  `virama`／`hasant`／`hasanta`／`nukta`／`candrabindu`／`anusvara`／
  `visarga`／`avagraha`／`khandata`／`repha`／`raphalaphala`、裸の転写
  `aa`／`ii`／`uu`／`vocalicr`／`ai`／`au`／`ka`／`kha`／`ga`／`gha`／
  `nga`／`ca`／`cha`／`ja`／`jha`／`nya`／`tta`／`ttha`／`dda`／`ddha`／
  `nna`／`ta`／`tha`／`da`／`dha`／`na`／`pa`／`pha`／`ba`／`bha`／`ma`／
  `ya`／`ra`／`la`／`sha`／`ssa`／`sa`／`ha`／`rra`／`rha`／`yya`、母音記
  号名 `vowelsignaa`／`vowelsigni`／`vowelsignii`／`vowelsignu`／
  `vowelsignuu`／`vowelsigne`／`vowelsignai`／`vowelsigno`／
  `vowelsignau`／`matra`／`ikar`／`aakar`、数字・通貨・uni 名
  `bengalidigitzero`／`digitzero`／`bengalizero`／`taka`／`takas`／
  `rupee`／`rupees`／`bengalirupee`／`bengalirupeesign`／`rupeesign`／
  `rupeemark`／`paisa`／`poisha`／`cents`／`dollars`／`apostrophe`／
  `uni0985`／`u0985`／`uni0995`／`uni09BF`／`uni09CD`／`uni09DC`／
  `uni09E6`／`uni09F3` は全て cmap に入らない死にグリフです（実測）。転
  写の例外は単独の `e`／`o` で、死なずに `e` は U+0065、`o` は U+006F
  へ入ります。同様に `a`／`i`／`u` は U+0061／U+0069／U+0075 へ入り
  （実測）、大文字の `A`／`E`／`I`／`O`／`U` も ASCII の U+0041／
  U+0045／U+0049／U+004F／U+0055 へ入ります（実測）。行き先はベンガル
  文字ではありません。`a` を字面 `অ`、`A` を `অ`、`i` を `ি` の隣
  に宣言すると共存し、cmap には U+0061 と U+0985、U+0041 と U+0985、
  U+0069 と U+09BF が並びます（実測）。数字名 `zero`〜`nine` も U+0030
  〜U+0039 へ入ります。`period`／`comma`／`hyphen`／`asterisk`／`bar`／
  `slash`／`bracketleft`／`bracketright`／`parenleft`／`parenright`／
  `backslash`／`ellipsis`／`colon`／`question`／`exclam`／`quotedbl`／
  `quotesingle`／`semicolon` は U+002E／U+002C／U+002D／U+002A／U+007C／
  U+002F／U+005B／U+005D／U+0028／U+0029／U+005C／U+2026／U+003A／
  U+003F／U+0021／U+0022／U+0027／U+003B へ入ります（実測）。`period`
  と字面 `ক`、`zero` と字面 `০` は共存して cmap に U+002E と
  U+0995、U+0030 と U+09E6 が並びます（実測）。通貨名も死なず他所へ入り
  ます。`dollar` は U+0024、`cent` は U+00A2、`sterling` は U+00A3、
  `Euro` は U+20AC、`yen` は U+00A5 へ入ります（実測）。`dollar`／
  `cent` はどちらも字面 `ক` と共存して cmap に U+0024 と U+0995、
  U+00A2 と U+0995 が並びます（実測）。ベンガル文字のコードポイントへ入
  るのは字面だけで、post 名は `uni0985`／`uni0986`／`uni0995`／
  `uni09B0`／`uni09BF`／`uni09CD`／`uni09DC` になります（読み戻し実
  測）。つまり `uni0985` は字面 `অ` の行き先であって宣言して届く名前で
  はなく、`glyph("uni0985")` と字面 `অ` の両宣言は post 名の衝突で
  `TH050` です（実測）。死に名前 `bengalika`／`ka` は字面 `ক` の隣に
  警告なしで共存します（実測）。接尾辞付き字面 `অ.alt`／`অ.half`／
  `ক.half`／`ক.alt`／`ক.init`／`ি.alt`／`্.alt`／`ড়.alt`
  も入らず post 名は `_0985.alt`／`_0985.half`／`_0995.half`／
  `_0995.alt`／`_0995.init`／`_09BF.alt`／`_09CD.alt`／`_09DC.alt` です
  （実測）。`ক.half` は字面 `ক` と共存します（実測）。同じ字面の二
  重宣言は `TH050` です（実測）。

- **ブロックの残りも字面で入ります。** ベンガル文字ブロック U+0980〜
  U+09FF の128件全て（未割り当ての隙間も含む）は `uniXXXX` の post 名
  で入ります（U+0980〜U+09BF、U+09C0〜U+09FF の2回に分けて実測）。送
  り幅はコードポイントから自動では付きません。`অ`／`ক`／`ি`／
  `্`／`ড়`／`০`／`৳` を `metrics` なしで幅800・lsb 150 の輪
  郭で宣言すると全て送り幅1100です（実測）。母音記号・virama だからと
  いって送り幅0が自動で付くことはなく、変えるなら `metrics` に明示する
  必要があります。この例では `ি`／`্` にも他と同じ1200を明示して
  います。U+200B（ZWSP）／U+200C／U+200D は字面で入りますが `zwsp`／
  `zwnj`／`zwj` は入りません（実測）。

- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と `ulCodePageRange` 0／
  0 について、分離実測では `অ` 単独でどちらも0（`ক`・`ি`・
  `্`・`ড়`・`০`・`৳` 単独でも0／0）、`space` 単独で範囲ビッ
  ト 0x1、ラテン `A`／`a` 単独で 0x1 とコードページ 0x20000001 です（実
  測）。範囲ビットは `space` 由来です。ベンガル文字のコードページビッ
  トは立ちません。

- **`metrics` 省略は非対称な `ড়` だけずれます。** 全て省略しても警告
  なしで生成され、他の送り幅は再現されますが、非対称な `ড়`（lsb／
  rsb 200／230）だけ送り幅が1200から1170へ落ちます（実測）。`ড়` の
  送り幅4096は `TH202`、700は `TH201`＋`TH202` で生成はされます（実
  測）。

- **アンカーは文字体系でなく形に合わせます。** `Baseline` は `অ`／
  `আ`／`র`／`ি`／`্`／`ড়` で受け付けられ（6種とも
  `Contour[0].Extremes.Bottom` の代替可。左部が y = 280 止まりの `আ`
  でも右縦棒が y = 0 に届くため可、中央が −400 まで下りる `্` でも
  両側の縦棒が y = 0 で終わるため可）、下端380で吊り下がる `ক` では
  `TH004` です（実測）。`CapHeight` は上端1740が `head.yMax` になる
  `অ` だけ受け付け（`Contour[0].Extremes.Top` の代替可）、上端1580の
  他は `TH004` で、`sCapHeight` は0のままです。`XHeight`／`Descender`
  は7種全て `TH004` です（`Descender` は −400 の `্` でも）。
  `HorizontalBar.Middle` は `্`／`ড়` で可
  （`Contour[0].Extremes.Bottom` の代替可）で、`অ`／`আ`／`ক` は
  `TH068`、`র`／`ি` は `TH004`、`VerticalPair.Leftmost` は7種全
  てで可で `Contour[0].Extremes.Left` の代替にもなります（実測）。例では
  全輪郭を `Extremes` の Left／Bottom／Top で拘束して扱いを揃えていま
  す。

読み戻して確認した値: グリフ順は
`['.notdef', 'uni0985', 'uni0986', 'uni0995', 'uni09B0', 'uni09BF', 'uni09CD', 'uni09DC', 'space']`、
cmap は Format 4／12 とも U+0020 とベンガル7件の8件、外接矩形は `অ` (
200, 0, 1000, 1740)、`আ` (200, 0, 1000, 1580)、`ক` (200, 380, 1000,
1580)、`র` (200, 0, 1000, 1580)、`ি` (200, 0, 1000, 1580)、`্`
(200, −400, 1000, 1580)、`ড়` (200, 0, 970, 1580)、命令長はグリフ順に
26／26／14／14／26／14／14バイト、`hmtx` は7グリフとも (1200, 200)、
`space` (512, 0) です。`head` 矩形は (100, −400, 1000, 1740)（xMin は
`.notdef`、yMin は `্`、xMax は幅1000のグリフ、yMax は `অ` 由来）、
`hhea` の ascent／descent 1740／−400、`advanceWidthMax` 1200、`OS/2` の
`sTypoAscender`／`sTypoDescender` 1740／−400、`usWinAscent`／
`usWinDescent` 1740／400で、`sxHeight` と `sCapHeight` はどちらも0です。
出力に GSUB／GPOS／GDEF／COLR／CPAL テーブルはありません。全体チェック
サムは `0xB1B0AFBA`（1588バイト）です。実シェーパでの結合字・repha 形
成、前置母音記号の並べ替え、二部構成母音記号の分割、nukta 合成、virama
+ ZWJ／ZWNJ の扱い、結合アクセントの配置、フォールバックと、ラスタライ
ザでの見え方は未検証です。


## gujarati-letters.tsharp と outline-gujarati.json

```sh
python3 truesharp.py examples/gujarati-letters.tsharp \
  --outline-json examples/outline-gujarati.json \
  -o gujarati-letters.ttf
```

グジャラート文字 `અ`
／`આ`／`ક`／`ર`／`િ`／`્`／`ળ`（a／aa／ka／ra／母音記号
i／virama／lla、字面名）の例です。輪郭は実演用多角形で、グジャラート文字の字形ではありません。`અ`
はカウンター付きの胴が2本の脚で立ち上端1740、`આ`
は細いカウンターとベースラインまで届く右縦棒（左部は y = 280
止まり）で上端1580、`ક` は下端380で吊り下がり、`ર`
は上バー・右縦棒・下バー、`િ` は基部バーの上の歯（y =
0〜680）と分離した上バー（y = 1280〜1580）、`્` は3本の縦棒で中央だけ y
= −400 まで下り両側は y = 0 で終わり、`ળ`
は上バーとベースラインへの斜め画です。送り幅は7種とも1200（`ળ`
は幅770に対し lsb／rsb 200／230
と意図的に非対称、他は幅800に対し200／200）、`space` 512 です。母音記号
`િ`と virama `્`にも他と同じ1200を明示しています。

- **結合字・repha・前置母音記号・二部構成母音記号・nukta 列は行われませ
  ん。** 7グリフは U+0A85／U+0A86／U+0A95／U+0AB0／U+0ABF／U+0ACD／U+0AB
  3 へ入るだけで、出力に GSUB／GPOS／GDEF はないため、`ક` と `્` を宣言
  しても結合字 `ક્ક` は作られず、`ર` と `્` を宣言しても `ર્ક` の repha
  は作られず、`કિ` の前置母音記号 `િ` の並べ替え・配置も、`કો` の二部構
  成母音記号が `કેા` へ分かれる（逆も）ことも、`ડ઼`／`જ઼` のような nukta
  列が1グリフへ合成されることもありません（実測）。シェーピングはテキス
  トエンジン側の仕事で、未検証です。他の形は別々に入ります。`અ`／`આ`／
  `ઇ`（i、U+0A87）／`એ`（e、U+0A8F）／`ઓ`（o、U+0A93）／`ક`／`ખ`（kha、U
  +0A96）／`ગ`（ga、U+0A97）／`ડ`（dda、U+0AA1）／`ઢ`（ddha、U+0AA2）／
  `ત`（ta、U+0AA4）／`પ`（pa、U+0AAA）／`મ`（ma、U+0AAE）／`ય`（ya、U+0A
  AF）／`ર`／`લ`（la、U+0AB2）／`ળ`（lla、U+0AB3）／`સ`（sa、U+0AB8）／
  `હ`（ha、U+0AB9）／`઼`（nukta、U+0ABC）／`ા`（母音記号 aa、U+0ABE）／
  `િ`／`ી`（母音記号 ii、U+0AC0）／`ુ`（母音記号 u、U+0AC1）／`ે`（母音
  記号 e、U+0AC7）／`ૈ`（母音記号 ai、U+0AC8）／`ો`（母音記号 o、U+0ACB
  ）／`ૌ`（母音記号 au、U+0ACC）／`્`／`ૐ`（om、U+0AD0）／`ૠ`（vocalic r
  r、U+0AE0）／`ૹ`（zha、U+0AF9）／`૦`（数字0、U+0AE6）／`૧`（数字1、U+0
  AE7）／`૯`（数字9、U+0AEF）／`૰`（abbreviation sign、U+0AF0）／`૱`（ru
  pee sign、U+0AF1）／`ઁ`（candrabindu、U+0A81）／`ં`（anusvara、U+0A82
  ）／`ઃ`（visarga、U+0A83）／`ઽ`（avagraha、U+0ABD）を並べて宣言すると
  それぞれのコードポイントへ入ります（実測）。文字列をそのままグリフ名に
  書いても入らず、`ક્ક`／`ર્ક`／`કિ`／`કા`／`કો`／`કેા`／`ડ઼`／`જ઼`／
  `ક્`+ZWJ（U+0A95 U+0ACD U+200D）／`ક્`+ZWNJ+`ક`／`ક`+結合アクセント（U
  +0A95 U+0301）／`ક્ર`／`ત્`+ZWJ／`કુ`／`અઆ`／`ક્ષ`／`જ્ઞ` は post 名
  `_0A95_0ACD_0A95`／`_0AB0_0ACD_0A95`／`_0A95_0ABF`／`_0A95_0ABE`／
  `_0A95_0ACB`／`_0A95_0AC7_0ABE`／`_0AA1_0ABC`／`_0A9C_0ABC`／
  `_0A95_0ACD_200D`／`_0A95_0ACD_200C_0A95`／`_0A95_0301`／
  `_0A95_0ACD_0AB0`／`_0AA4_0ACD_200D`／`_0A95_0AC1`／`_0A85_0A86`／
  `_0A95_0ACD_0AB7`／`_0A9C_0ACD_0A9E` の死にグリフです（実測）。部品は
  別々に入ります。`ક્ક` を `ક` と `્`、`કિ` を `ક` と `િ` の隣に宣言する
  と文字列名は死んだまま共存し、部品がそれぞれのコードポイントへ入ります
  （実測）。nukta 列も別々です。`ડ઼` を `ડ`・`઼`・`ળ`、`જ઼` を `જ`・`઼`
  ・`ૹ` の隣に宣言すると共存し、cmap には U+0AA1 と U+0ABC と U+0AB3、U+
  0A9C と U+0ABC と U+0AF9 だけが並びます（実測）。

- **名前の罠は両方向です。** 文字・書体名 `gujaratia`／`gujaratika`／
  `gujaratira`／`gujaratii`／`gujarativirama`／`gujaratinukta`／
  `ka-gujarati`／`gujarati-ka`／`kagujarati`／`gujarati`／
  `gujaratiletterka`／`letterka`／`gujaratisignvirama`／`signvirama`／
  `virama`／`halant`／`halanta`／`nukta`／`candrabindu`／`anusvara`／
  `visarga`／`avagraha`／`repha`／`om`／`abbreviation`、裸の転写 `aa`／
  `ii`／`uu`／`vocalicr`／`vocalicrr`／`vocalicl`／`ai`／`au`／`ka`／
  `kha`／`ga`／`gha`／`nga`／`ca`／`cha`／`ja`／`jha`／`nya`／`tta`／
  `ttha`／`dda`／`ddha`／`nna`／`ta`／`tha`／`da`／`dha`／`na`／`pa`／
  `pha`／`ba`／`bha`／`ma`／`ya`／`ra`／`la`／`lla`／`va`／`sha`／`ssa`
  ／`sa`／`ha`／`zha`、母音記号名 `vowelsignaa`／`vowelsigni`／
  `vowelsignii`／`vowelsignu`／`vowelsignuu`／`vowelsigne`／
  `vowelsignai`／`vowelsigno`／`vowelsignau`／`vowelsigncandrae`／
  `vowelsigncandrao`／`vowelsignvocalicr`／`matra`／`ikar`／`aakar`、数
  字・通貨・uni 名 `gujaratidigitzero`／`digitzero`／`gujaratizero`／
  `rupee`／`rupees`／`gujaratirupee`／`gujaratirupeesign`／`rupeesign`／
  `paisa`／`cents`／`dollars`／`apostrophe`／`uni0A85`／`u0a85`／
  `uni0A95`／`uni0ABF`／`uni0ACD`／`uni0AB3`／`uni0AE6`／`uni0AF1` は全
  て cmap に入らない死にグリフです（実測）。転写の例外は単独の `e`／`o`
  で、死なずに `e` は U+0065、`o` は U+006F へ入ります。同様に `a`／`i`
  ／`u` は U+0061／U+0069／U+0075 へ入り（実測）、大文字の `A`／`E`／`I`
  ／`O`／`U` も ASCII の U+0041／U+0045／U+0049／U+004F／U+0055 へ入りま
  す（実測）。行き先はグジャラート文字ではありません。`a` を字面 `અ`、
  `A` を `અ`、`i` を `િ` の隣に宣言すると共存し、cmap には U+0061 と U+0
  A85、U+0041 と U+0A85、U+0069 と U+0ABF が並びます（実測）。数字名
  `zero`〜`nine` も U+0030〜U+0039 へ入ります。`period`／`comma`／
  `hyphen`／`asterisk`／`bar`／`slash`／`bracketleft`／`bracketright`／
  `parenleft`／`parenright`／`backslash`／`ellipsis`／`colon`／
  `question`／`exclam`／`quotedbl`／`quotesingle`／`semicolon` は U+002E
  ／U+002C／U+002D／U+002A／U+007C／U+002F／U+005B／U+005D／U+0028／U+00
  29／U+005C／U+2026／U+003A／U+003F／U+0021／U+0022／U+0027／U+003B へ
  入ります（実測）。`period` と字面 `ક`、`zero` と字面 `૦` は共存して cm
  ap に U+002E と U+0A95、U+0030 と U+0AE6 が並びます（実測）。通貨名も
  死なず他所へ入ります。`dollar` は U+0024、`cent` は U+00A2、`sterling`
  は U+00A3、`Euro` は U+20AC、`yen` は U+00A5 へ入ります（実測）。
  `dollar`／`cent` はどちらも字面 `ક` と共存して cmap に U+0024 と U+0A9
  5、U+00A2 と U+0A95 が並びます（実測）。グジャラート文字のコードポイン
  トへ入るのは字面だけで、post 名は `uni0A85`／`uni0A86`／`uni0A95`／
  `uni0AB0`／`uni0ABF`／`uni0ACD`／`uni0AB3` になります（読み戻し実測）
  。つまり `uni0A85` は字面 `અ` の行き先であって宣言して届く名前ではなく
  、`glyph("uni0A85")` と字面 `અ` の両宣言は post 名の衝突で `TH050` で
  す（実測）。死に名前 `gujaratika`／`ka` は字面 `ક` の隣に警告なしで共
  存します（実測）。接尾辞付き字面 `અ.alt`／`અ.half`／`ક.half`／`ક.alt`
  ／`ક.init`／`િ.alt`／`્.alt`／`ળ.alt` も入らず post 名は `_0A85.alt`／
  `_0A85.half`／`_0A95.half`／`_0A95.alt`／`_0A95.init`／`_0ABF.alt`／
  `_0ACD.alt`／`_0AB3.alt` です（実測）。`ક.half` は字面 `ક` と共存しま
  す（実測）。同じ字面の二重宣言は `TH050` です（実測）。

- **ブロックの残りも字面で入ります。** グジャラート文字ブロック U+0A80〜
  U+0AFF の128件全て（未割り当ての隙間も含む）は `uniXXXX` の post 名で
  入ります（U+0A80〜U+0ABF、U+0AC0〜U+0AFF の2回に分けて実測）。送り幅は
  コードポイントから自動では付きません。`અ`／`ક`／`િ`／`્`／`ળ`／`૦`／
  `૱` を `metrics` なしで幅800・lsb 150 の輪郭で宣言すると全て送り幅1100
  です（実測）。母音記号・virama だからといって送り幅0が自動で付くことは
  なく、変えるなら `metrics` に明示する必要があります。この例では `િ`／
  `્` にも他と同じ1200を明示しています。U+200B（ZWSP）／U+200C／U+200D
  は字面で入りますが `zwsp`／`zwnj`／`zwj` は入りません（実測）。

- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と `ulCodePageRange` 0
  ／0 について、分離実測では `અ` 単独でどちらも0（`ક`・`િ`・`્`・`ળ`・
  `૦`・`૱` 単独でも0／0）、`space` 単独で範囲ビット 0x1、ラテン `A`／`a`
  単独で 0x1 とコードページ 0x20000001 です（実測）。範囲ビットは
  `space` 由来です。グジャラート文字のコードページビットは立ちません。

- **`metrics` 省略は非対称な `ળ` だけずれます。** 全て省略しても警告なし
  で生成され、他の送り幅は再現されますが、非対称な `ળ`（lsb／rsb 200／23
  0）だけ送り幅が1200から1170へ落ちます（実測）。`ળ` の送り幅4096は
  `TH202`、700は `TH201`＋`TH202` で生成はされます（実測）。

- **アンカーは文字体系でなく形に合わせます。** `Baseline` は `અ`／`આ`／
  `ર`／`િ`／`્`／`ળ` で受け付けられ（6種とも
  `Contour[0].Extremes.Bottom` の代替可。左部が y = 280 止まりの `આ` で
  も右縦棒が y = 0 に届くため可、中央が −400 まで下りる `્` でも両側の縦
  棒が y = 0 で終わるため可）、下端380で吊り下がる `ક` では `TH004` です
  （実測）。`CapHeight` は上端1740が `head.yMax` になる `અ` だけ受け付け
  （`Contour[0].Extremes.Top` の代替可）、上端1580の他は `TH004` で、
  `sCapHeight` は0のままです。`XHeight`／`Descender` は7種全て `TH004`
  です（`Descender` は −400 の `્` でも）。`HorizontalBar.Middle` は `્`
  ／`ળ` で可（`Contour[0].Extremes.Bottom` の代替可）で、`અ`／`આ`／`ક`
  は `TH068`、`ર`／`િ` は `TH004`、`VerticalPair.Leftmost` は7種全てで可
  で `Contour[0].Extremes.Left` の代替にもなります（実測）。例では全輪郭
  を `Extremes` の Left／Bottom／Top で拘束して扱いを揃えています。

読み戻して確認した値: グリフ順は
`['.notdef', 'uni0A85', 'uni0A86', 'uni0A95', 'uni0AB0', 'uni0ABF', 'uni0ACD', 'uni0AB3', 'space']`
、cmap は Format 4／12 とも U+0020 とグジャラート7件の8件、外接矩形は
`અ`(200, 0, 1000, 1740)、`આ` (200, 0, 1000, 1580)、`ક` (200, 380, 1000,
1580)、`ર` (200, 0, 1000, 1580)、`િ` (200, 0, 1000, 1580)、`્` (200,
−400, 1000, 1580)、`ળ` (200, 0, 970,
1580)、命令長はグリフ順に26／26／14／14／26／14／14バイト、`hmtx`
は7グリフとも (1200, 200)、`space` (512, 0) です。`head` 矩形は (100,
−400, 1000, 1740)（xMin は `.notdef`、yMin は `્`、xMax
は幅1000のグリフ、yMax は `અ`由来）、`hhea` の ascent／descent
1740／−400、`advanceWidthMax` 1200、`OS/2` の `sTypoAscender`
／`sTypoDescender` 1740／−400、`usWinAscent`／`usWinDescent`
1740／400で、`sxHeight` と `sCapHeight`はどちらも0です。出力に
GSUB／GPOS／GDEF／COLR／CPAL テーブルはありません。全体チェックサムは
`0xB1B0AFBA`（1588バイト）です。実シェーパでの結合字・repha
形成、前置母音記号の並べ替え、二部構成母音記号の分割、nukta
列の扱い、virama + ZWJ／ZWNJ
の扱い、結合アクセントの配置、フォールバックと、ラスタライザでの見え方は未検証です。


## gurmukhi-letters.tsharp と outline-gurmukhi.json

```sh
python3 truesharp.py examples/gurmukhi-letters.tsharp \
  --outline-json examples/outline-gurmukhi.json \
  -o gurmukhi-letters.ttf
```

グルムキー文字 `ਅ`／`ਆ`／`ਕ`／`ਰ`／`ਿ`／`੍`／`ੱ`（a／aa／ka／ra／母音記
号 i／virama／addak、字面名）の例です。輪郭は実演用多角形で、グルムキー
文字の字形ではありません。`ਅ` はカウンター付きの胴が2本の脚で立ち上端174
0、`ਆ` は細いカウンターとベースラインまで届く右縦棒（左部は y = 280 止ま
り）で上端1580、`ਕ` は下端380で吊り下がり、`ਰ` は上バー・右縦棒・下バー
、`ਿ` は基部バーの上の歯（y = 0〜680）と分離した上バー（y = 1280〜1580）
、`੍` は3本の縦棒で中央だけ y = −400 まで下り両側は y = 0 で終わり、`ੱ`
は上バーとベースラインへの斜め画です。送り幅は7種とも1200（`ੱ` は幅770に
対し lsb／rsb 200／230 と意図的に非対称、他は幅800に対し200／200）、`spa
ce` 512 です。母音記号 `ਿ`・virama `੍`・addak `ੱ` にも他と同じ1200を明示
しています。

- **結合字・pairin（下接）形・前置母音記号（sihari）・addak による重子音
  ・tippi／bindi の配置・nukta 列は行われません。** 7グリフは U+0A05／U+
  0A06／U+0A15／U+0A30／U+0A3F／U+0A4D／U+0A71 へ入るだけで、出力に GSUB
  ／GPOS／GDEF はないため、`ਕ` と `੍` を宣言しても結合字 `ਕ੍ਕ` は作られ
  ず、`ਕ੍ਰ`／`ਕ੍ਹ` の pairin ra／ha も作られず、`ਕਿ` の前置母音記号`ਿ`（
  sihari）の並べ替え・配置も、`ਪੱਕਾ` の addak による重子音も、`ਕੰ`／`ਕਂ`
  の tippi／bindi の配置も、`ਖ਼`／`ਲ਼`／`ਗ਼` のような nukta 列が1グリフ
  へ合成されることもありません（実測）。シェーピングはテキストエンジン側
  の仕事で、未検証です。他の形は別々に入ります。`ਅ`／`ਆ`／`ਇ`（i、U+0A07
  ）／`ਏ`（ee、U+0A0F）／`ਓ`（oo、U+0A13）／`ਕ`／`ਖ`（kha、U+0A16）／`ਗ`
  （ga、U+0A17）／`ਡ`（dda、U+0A21）／`ਢ`（ddha、U+0A22）／`ਤ`（ta、U+0A
  24）／`ਪ`（pa、U+0A2A）／`ਮ`（ma、U+0A2E）／`ਯ`（ya、U+0A2F）／`ਰ`／`ਲ
  `（la、U+0A32）／`ਲ਼`（lla、U+0A33）／`ਸ`（sa、U+0A38）／`ਹ`（ha、U+0A3
  9）／`਼`（nukta、U+0A3C）／`ਾ`（母音記号 aa、U+0A3E）／`ਿ`／`ੀ`（母音
  記号 ii、U+0A40）／`ੁ`（母音記号 u、U+0A41）／`ੇ`（母音記号 ee、U+0A47
  ）／`ੈ`（母音記号 ai、U+0A48）／`ੋ`（母音記号 oo、U+0A4B）／`ੌ`（母音
  記号 au、U+0A4C）／`੍`／`ੑ`（udaat、U+0A51）／`ਖ਼`（khha、U+0A59）／`ਜ਼`
  （za、U+0A5B）／`ੜ`（rra、U+0A5C）／`ਫ਼`（fa、U+0A5E）／`੦`（数字0、U+0
  A66）／`੧`（数字1、U+0A67）／`੯`（数字9、U+0A6F）／`ੰ`（tippi、U+0A70
  ）／`ੱ`／`ੲ`（iri、U+0A72）／`ੳ`（ura、U+0A73）／`ੴ`（ek onkar、U+0A74
  ）／`ੵ`（yakash、U+0A75）／`੶`（abbreviation sign、U+0A76）／`ਁ`（adak
  bindi、U+0A01）／`ਂ`（bindi、U+0A02）／`ਃ`（visarga、U+0A03）を並べて
  宣言するとそれぞれのコードポイントへ入ります（実測）。文字列をそのまま
  グリフ名に書いても入らず、`ਕ੍ਕ`／`ਕ੍ਰ`／`ਕ੍ਹ`／`ਕਿ`／`ਕਾ`／`ਪੱਕਾ`／`ਖ਼
  `／`ਲ਼`／`ਕ੍`+ZWJ（U+0A15 U+0A4D U+200D）／`ਕ੍`+ZWNJ+`ਕ`／`ਕ`+結合アク
  セント（U+0A15 U+0301）／`ਤ੍`+ZWJ／`ਕੁ`／`ਅਆ`／`ਕੰ`／`ਕਂ`／`ਗ਼` は pos
  t 名 `_0A15_0A4D_0A15`／`_0A15_0A4D_0A30`／`_0A15_0A4D_0A39`／`_0A15_0
  A3F`／`_0A15_0A3E`／`_0A2A_0A71_0A15_0A3E`／`_0A16_0A3C`／`_0A32_0A3C`
  ／`_0A15_0A4D_200D`／`_0A15_0A4D_200C_0A15`／`_0A15_0301`／`_0A24_0A4D
  _200D`／`_0A15_0A41`／`_0A05_0A06`／`_0A15_0A70`／`_0A15_0A02`／`_0A17
  _0A3C` の死にグリフです（実測）。部品は別々に入ります。`ਕ੍ਕ` を `ਕ` と
  `੍`、`ਕਿ` を `ਕ` と `ਿ` の隣に宣言すると文字列名は死んだまま共存し、部
  品がそれぞれのコードポイントへ入ります（実測）。nukta 列も別々です。`ਖ
  ਼` を `ਖ`・`਼`・`ਖ਼`、`ਲ਼` を `ਲ`・`਼`・`ਲ਼` の隣に宣言すると共存し、cma
  p には U+0A16 と U+0A3C と U+0A59、U+0A32 と U+0A3C と U+0A33 だけが並
  びます（実測）。addak 列も別々で、`ਪੱਕਾ` を `ਪ`・`ੱ`・`ਕ` の隣に宣言す
  ると共存し、cmap には U+0A2A と U+0A71 と U+0A15 だけが並びます（実測
  ）。

- **名前の罠は両方向です。** 文字・書体名 `gurmukhia`／`gurmukhika`／`gu
  rmukhira`／`gurmukhii`／`gurmukhivirama`／`gurmukhinukta`／`ka-gurmukh
  i`／`gurmukhi-ka`／`kagurmukhi`／`gurmukhi`／`gurmukhiletterka`／`lett
  erka`／`gurmukhisignvirama`／`signvirama`／`virama`／`halant`／`nukta`
  ／`tippi`／`addak`／`bindi`／`adakbindi`／`visarga`／`udaat`／`yakash`
  ／`ekonkar`／`ikoankar`／`iri`／`ura`／`sihari`／`pairin`／`abbreviati
  on`／`punjabi`／`punjabika`、裸の転写 `aa`／`ii`／`uu`／`ee`／`ai`／`o
  o`／`au`／`ka`／`kha`／`ga`／`gha`／`nga`／`ca`／`cha`／`ja`／`jha`／`
  nya`／`tta`／`ttha`／`dda`／`ddha`／`nna`／`ta`／`tha`／`da`／`dha`／`
  na`／`pa`／`pha`／`ba`／`bha`／`ma`／`ya`／`ra`／`la`／`lla`／`va`／`s
  ha`／`sa`／`ha`／`khha`／`ghha`／`za`／`rra`／`fa`、母音記号名 `vowels
  ignaa`／`vowelsigni`／`vowelsignii`／`vowelsignu`／`vowelsignuu`／`vow
  elsignee`／`vowelsignai`／`vowelsignoo`／`vowelsignau`／`matra`／`aaka
  r`、数字・通貨・uni 名 `gurmukhidigitzero`／`digitzero`／`gurmukhizero
  `／`rupee`／`rupees`／`gurmukhirupee`／`paisa`／`cents`／`dollars`／`a
  postrophe`／`uni0A05`／`u0a05`／`uni0A15`／`uni0A3F`／`uni0A4D`／`uni0
  A71`／`uni0A66`／`uni0A74` は全て cmap に入らない死にグリフです（実測
  ）。転写の例外は単独の `e`／`o`で、死なずに `e` は U+0065、`o` は U+00
  6F へ入ります。同様に `a`／`i`／`u` は U+0061／U+0069／U+0075 へ入り（
  実測）、大文字の `A`／`E`／`I`／`O`／`U` も ASCII の U+0041／U+0045／U
  +0049／U+004F／U+0055 へ入ります（実測）。行き先はグルムキー文字ではあ
  りません。`a` を字面 `ਅ`、`A` を `ਅ`、`i` を `ਿ` の隣に宣言すると共存
  し、cmap には U+0061 と U+0A05、U+0041 と U+0A05、U+0069 と U+0A3F が
  並びます（実測）。数字名 `zero`〜`nine` も U+0030〜U+0039 へ入ります。
  `period`／`comma`／`hyphen`／`asterisk`／`bar`／`slash`／`bracketleft`
  ／`bracketright`／`parenleft`／`parenright`／`backslash`／`ellipsis`／
  `colon`／`question`／`exclam`／`quotedbl`／`quotesingle`／`semicolon`
  は U+002E／U+002C／U+002D／U+002A／U+007C／U+002F／U+005B／U+005D／U+0
  028／U+0029／U+005C／U+2026／U+003A／U+003F／U+0021／U+0022／U+0027／U
  +003B へ入ります（実測）。`period` と字面 `ਕ`、`zero` と字面 `੦` は共
  存して cmap に U+002E と U+0A15、U+0030 と U+0A66 が並びます（実測）。
  通貨名も死なず他所へ入ります。`dollar` は U+0024、`cent` は U+00A2、`s
  terling` は U+00A3、`Euro` は U+20AC、`yen` は U+00A5 へ入ります（実測
  ）。`dollar`／`cent` はどちらも字面 `ਕ` と共存して cmap に U+0024 と U
  +0A15、U+00A2 と U+0A15 が並びます（実測）。グルムキー文字のコードポイ
  ントへ入るのは字面だけで、post 名は `uni0A05`／`uni0A06`／`uni0A15`／`
  uni0A30`／`uni0A3F`／`uni0A4D`／`uni0A71` になります（読み戻し実測）。
  つまり `uni0A05` は字面 `ਅ` の行き先であって宣言して届く名前ではなく、
  `glyph("uni0A05")` と字面 `ਅ` の両宣言は post 名の衝突で `TH050` です
  （実測）。死に名前 `gurmukhika`／`ka` は字面 `ਕ` の隣に警告なしで共存
  します（実測）。接尾辞付き字面 `ਅ.alt`／`ਅ.half`／`ਕ.half`／`ਕ.alt`／`
  ਕ.init`／`ਿ.alt`／`੍.alt`／`ੱ.alt` も入らず post 名は `_0A05.alt`／`_0
  A05.half`／`_0A15.half`／`_0A15.alt`／`_0A15.init`／`_0A3F.alt`／`_0A4
  D.alt`／`_0A71.alt` です（実測）。`ਕ.half` は字面 `ਕ` と共存します（実
  測）。同じ字面の二重宣言は `TH050` です（実測）。

- **ブロックの残りも字面で入ります。** グルムキー文字ブロック U+0A00〜U+
  0A7F の128件全て（未割り当ての隙間も含む）は `uniXXXX` の post 名で入
  ります（U+0A00〜U+0A3F、U+0A40〜U+0A7F の2回に分けて実測）。送り幅はコ
  ードポイントから自動では付きません。`ਅ`／`ਕ`／`ਿ`／`੍`／`ੱ`／`੦`／`ੴ`
  を `metrics` なしで幅800・lsb 150 の輪郭で宣言すると全て送り幅1100です
  （実測）。母音記号・virama・addak だからといって送り幅0が自動で付くこ
  とはなく、変えるなら `metrics` に明示する必要があります。この例では `ਿ
  `／`੍`／`ੱ` にも他と同じ1200を明示しています。U+200B（ZWSP）／U+200C／
  U+200D は字面で入りますが `zwsp`／`zwnj`／`zwj` は入りません（実測）。

- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と `ulCodePageRange` 0
  ／0 について、分離実測では `ਅ` 単独でどちらも0（`ਕ`・`ਿ`・`੍`・`ੱ`・`੦
  `・`ੴ` 単独でも0／0）、`space` 単独で範囲ビット 0x1、ラテン `A`／`a`
  単独で 0x1 とコードページ 0x20000001 です（実測）。範囲ビットは `space
  ` 由来です。グルムキー文字のコードページビットは立ちません。

- **`metrics` 省略は非対称な `ੱ` だけずれます。** 全て省略しても警告なし
  で生成され、他の送り幅は再現されますが、非対称な `ੱ`（lsb／rsb 200／23
  0）だけ送り幅が1200から1170へ落ちます（実測）。`ੱ` の送り幅4096は `TH2
  02`、700は `TH201`＋`TH202` で生成はされます（実測）。

- **アンカーは文字体系でなく形に合わせます。** `Baseline` は `ਅ`／`ਆ`／`
  ਰ`／`ਿ`／`੍`／`ੱ` で受け付けられ（6種とも `Contour[0].Extremes.Bottom`
  の代替可。左部が y = 280 止まりの `ਆ` でも右縦棒が y = 0 に届くため可
  、中央が −400 まで下りる `੍` でも両側の縦棒が y = 0 で終わるため可）、
  下端380で吊り下がる `ਕ` では `TH004` です（実測）。`CapHeight` は上端1
  740が `head.yMax` になる `ਅ` だけ受け付け（`Contour[0].Extremes.Top`
  の代替可）、上端1580の他は `TH004` で、`sCapHeight` は0のままです。`XH
  eight`／`Descender` は7種全て `TH004` です（`Descender` は −400 の `੍`
  でも）。`HorizontalBar.Middle` は `੍`／`ੱ` で可（`Contour[0].Extremes.
  Bottom` の代替可）で、`ਅ`／`ਆ`／`ਕ` は `TH068`、`ਰ`／`ਿ` は `TH004`、`
  VerticalPair.Leftmost` は7種全てで可で `Contour[0].Extremes.Left` の代
  替にもなります（実測）。例では全輪郭を `Extremes` の Left／Bottom／Top
  で拘束して扱いを揃えています。

読み戻して確認した値: グリフ順は `['.notdef', 'uni0A05', 'uni0A06', 'uni
0A15', 'uni0A30', 'uni0A3F', 'uni0A4D', 'uni0A71', 'space']`、cmap は Fo
rmat 4／12 とも U+0020 とグルムキー7件の8件、外接矩形は `ਅ`(200, 0, 1000
, 1740)、`ਆ` (200, 0, 1000, 1580)、`ਕ` (200, 380, 1000, 1580)、`ਰ` (200,
0, 1000, 1580)、`ਿ` (200, 0, 1000, 1580)、`੍` (200, −400, 1000, 1580)、`
ੱ` (200, 0, 970, 1580)、命令長はグリフ順に26／26／14／14／26／14／14バイ
ト、`hmtx` は7グリフとも (1200, 200)、`space` (512, 0) です。`head` 矩形
は (100, −400, 1000, 1740)（xMin は `.notdef`、yMin は `੍`、xMax は幅100
0のグリフ、yMax は `ਅ`由来）、`hhea` の ascent／descent 1740／−400、`adv
anceWidthMax` 1200、`OS/2` の `sTypoAscender`／`sTypoDescender` 1740／−4
00、`usWinAscent`／`usWinDescent` 1740／400で、`sxHeight` と `sCapHeight
`はどちらも0です。出力に GSUB／GPOS／GDEF／COLR／CPAL テーブルはありませ
ん。全体チェックサムは `0xB1B0AFBA`（1588バイト）です。実シェーパでの結
合字・pairin 形成、前置母音記号（sihari）の並べ替え、addak による重子音
、tippi／bindi の配置、nukta 列の扱い、virama + ZWJ／ZWNJ の扱い、結合ア
クセントの配置、フォールバックと、ラスタライザでの見え方は未検証です。


## oriya-letters.tsharp と outline-oriya.json

```sh
python3 truesharp.py examples/oriya-letters.tsharp \
  --outline-json examples/outline-oriya.json \
  -o oriya-letters.ttf
```

オリヤー文字 `ଅ`／`ଆ`／`କ`／`ର`／`ି`／`୍`／`ଡ଼`（a／aa／ka／ra／母音記号 i／v
irama／rra、字面名）の例です。輪郭は実演用多角形で、オリヤー文字の字形ではあ
りません。`ଅ` はカウンター付きの胴が2本の脚で立ち上端1720、`ଆ` は細いカウン
ターとベースラインまで届く右縦棒（左部は y = 280 止まり）で上端1560、`କ` は
下端360で吊り下がり、`ର` は上バー・右縦棒・下バー、`ି` は基部バーの上の歯（y
 = 0〜660）と分離した上バー（y = 1260〜1560）、`୍` は3本の縦棒で中央だけ y =
 −380 まで下り両側は y = 0 で終わり、`ଡ଼` は上バーとベースラインへの斜め画で
す。送り幅は7種とも1200（`ଡ଼` は幅760に対し lsb／rsb 200／240 と意図的に非対
称、他は幅800に対し200／200）、`space` 512 です。母音記号 `ି`・virama `୍` に
も他と同じ1200を明示しています。

- **結合字・下接形（phala）・前置母音記号の並べ替え・二部構成母音記号・candr
  abindu／anusvara／visarga の配置・nukta 列は行われません。** 7グリフは U+0
  B05／U+0B06／U+0B15／U+0B30／U+0B3F／U+0B4D／U+0B5C へ入るだけで、出力に G
  SUB／GPOS／GDEF はないため、`କ` と `୍` を宣言しても結合字 `କ୍କ` は作られず
  、`କ୍ର`／`କ୍ଯ` の下接 ra／ya も、`ର୍କ` の形も作られず、`କି`／`କେ` の前置母
  音記号の並べ替え・配置も、`କୋ`／`କୌ` の二部構成母音記号の分割・配置も、`କଁ
  `／`କଂ`／`କଃ` の配置も、`ଡ଼`／`ଢ଼`／`ଯ଼` のような nukta 列が1グリフへ合成
  されることもありません（実測）。シェーピングはテキストエンジン側の仕事で、
  未検証です。他の形は別々に入ります。`ଅ`／`ଆ`／`ଇ`（i、U+0B07）／`ଏ`（e、U+
  0B0F）／`ଓ`（o、U+0B13）／`କ`／`ଖ`（kha、U+0B16）／`ଗ`（ga、U+0B17）／`ଡ`
  （dda、U+0B21）／`ଢ`（ddha、U+0B22）／`ତ`（ta、U+0B24）／`ପ`（pa、U+0B2A）
  ／`ମ`（ma、U+0B2E）／`ଯ`（ya、U+0B2F）／`ର`／`ଲ`（la、U+0B32）／`ଳ`（lla、
  U+0B33）／`ସ`（sa、U+0B38）／`ହ`（ha、U+0B39）／`଼`（nukta、U+0B3C）／`ଽ`
  （avagraha、U+0B3D）／`ା`（母音記号 aa、U+0B3E）／`ି`／`ୀ`（母音記号 ii、U
  +0B40）／`ୁ`（母音記号 u、U+0B41）／`େ`（母音記号 e、U+0B47）／`ୈ`（母音記
  号 ai、U+0B48）／`ୋ`（母音記号 o、U+0B4B）／`ୌ`（母音記号 au、U+0B4C）／`୍
  `／`୕`（overline、U+0B55）／`ୖ`（ai length mark、U+0B56）／`ୗ`（au length 
  mark、U+0B57）／`ଡ଼`／`ଢ଼`（rha、U+0B5D）／`ୟ`（yya、U+0B5F）／`୦`（数字0、U
  +0B66）／`୧`（数字1、U+0B67）／`୯`（数字9、U+0B6F）／`୰`（isshar、U+0B70）
  ／`ୱ`（wa、U+0B71）／`୲`（分数1/4、U+0B72）／`୳`（分数1/2、U+0B73）／`୴`（
  分数3/4、U+0B74）／`ଁ`（candrabindu、U+0B01）／`ଂ`（anusvara、U+0B02）／`ଃ
  `（visarga、U+0B03）を並べて宣言するとそれぞれのコードポイントへ入ります（
  実測）。文字列をそのままグリフ名に書いても入らず、`କ୍କ`／`କ୍ର`／`କ୍ଯ`／`ର୍
  କ`／`କି`／`କେ`／`କୋ`／`କୌ`／`ଡ଼`／`ଢ଼`／`କ୍`+ZWJ（U+0B15 U+0B4D U+200D）／
  `କ୍`+ZWNJ+`କ`／`କ`+結合アクセント（U+0B15 U+0301）／`କୁ`／`ଅଆ`／`କଁ`／`କଂ`
  ／`କଃ`／`ଯ଼` は post 名 `_0B15_0B4D_0B15`／`_0B15_0B4D_0B30`／`_0B15_0B4D_
  0B2F`／`_0B30_0B4D_0B15`／`_0B15_0B3F`／`_0B15_0B47`／`_0B15_0B4B`／`_0B15
  _0B4C`／`_0B21_0B3C`／`_0B22_0B3C`／`_0B15_0B4D_200D`／`_0B15_0B4D_200C_0B
  15`／`_0B15_0301`／`_0B15_0B41`／`_0B05_0B06`／`_0B15_0B01`／`_0B15_0B02`
  ／`_0B15_0B03`／`_0B2F_0B3C` の死にグリフです（実測）。部品は別々に入りま
  す。`କ୍କ` を `କ` と `୍`、`କ୍ର` を `କ`・`୍`・`ର`、`କି` を `କ` と `ି` の隣に
  宣言すると文字列名は死んだまま共存し、部品がそれぞれのコードポイントへ入り
  ます（実測）。二部構成も別々で、`କୋ` を `କ`・`େ`・`ା`・`ୋ` の隣に宣言する
  と共存し、cmap には U+0B15 と U+0B47 と U+0B3E と U+0B4B だけが並びます（
  実測）。nukta 列も別々です。`ଡ଼` を `ଡ`・`଼`・`ଡ଼`、`ଢ଼` を `ଢ`・`଼`・`ଢ଼` 
  の隣に宣言すると共存し、cmap には U+0B21 と U+0B3C と U+0B5C、U+0B22 と U+
  0B3C と U+0B5D だけが並びます（実測）。candrabindu 列も別々で、`କଁ` を `କ`
  ・`ଁ` の隣に宣言すると共存し、cmap には U+0B15 と U+0B01 だけが並びます（
  実測）。

- **名前の罠は両方向です。** 文字・書体名 `oriyaa`／`oriyaka`／`oriyara`／`o
  riyai`／`oriyavirama`／`oriyanukta`／`ka-oriya`／`oriya-ka`／`kaoriya`／`o
  riya`／`oriyalettera`／`letterka`／`oriyasignvirama`／`signvirama`／`viram
  a`／`halant`／`nukta`／`candrabindu`／`anusvara`／`visarga`／`avagraha`／`
  isshar`／`odia`／`odiaka`／`phala`／`repha`、裸の転写 `aa`／`ii`／`uu`／`v
  ocalicr`／`vocalicl`／`ee`／`ai`／`oo`／`au`／`ka`／`kha`／`ga`／`gha`／`n
  ga`／`ca`／`cha`／`ja`／`jha`／`nya`／`tta`／`ttha`／`dda`／`ddha`／`nna`
  ／`ta`／`tha`／`da`／`dha`／`na`／`pa`／`pha`／`ba`／`bha`／`ma`／`ya`／`r
  a`／`la`／`lla`／`va`／`sha`／`ssa`／`sa`／`ha`／`rra`／`rha`／`yya`／`wa`
  、母音記号名 `vowelsignaa`／`vowelsigni`／`vowelsignii`／`vowelsignu`／`vo
  welsignuu`／`vowelsignee`／`vowelsignai`／`vowelsignoo`／`vowelsignau`／`m
  atra`／`aakar`／`ailengthmark`／`aulengthmark`／`overline`、数字・通貨・un
  i 名 `oriyadigitzero`／`digitzero`／`oriyazero`／`rupee`／`rupees`／`oriya
  rupee`／`paisa`／`cents`／`dollars`／`apostrophe`／`uni0B05`／`u0b05`／`un
  i0B15`／`uni0B3F`／`uni0B4D`／`uni0B5C`／`uni0B66`／`fractiononequarter`／
  `onesixteenth`／`threesixteenths` は全て cmap に入らない死にグリフです（実
  測）。転写の例外は単独の `e`／`o`で、死なずに `e` は U+0065、`o` は U+006F
   へ入ります。同様に `a`／`i`／`u` は U+0061／U+0069／U+0075 へ入り（実測）
  、大文字の `A`／`E`／`I`／`O`／`U` も ASCII の U+0041／U+0045／U+0049／U+0
  04F／U+0055 へ入ります（実測）。行き先はオリヤー文字ではありません。`a` を
  字面 `ଅ`、`A` を `ଅ`、`i` を `ି` の隣に宣言すると共存し、cmap には U+0061 
  と U+0B05、U+0041 と U+0B05、U+0069 と U+0B3F が並びます（実測）。数字名 `
  zero`〜`nine` も U+0030〜U+0039 へ入ります。`period`／`comma`／`hyphen`／`
  asterisk`／`bar`／`slash`／`bracketleft`／`bracketright`／`parenleft`／`pa
  renright`／`backslash`／`ellipsis`／`colon`／`question`／`exclam`／`quoted
  bl`／`quotesingle`／`semicolon` は U+002E／U+002C／U+002D／U+002A／U+007C
  ／U+002F／U+005B／U+005D／U+0028／U+0029／U+005C／U+2026／U+003A／U+003F／
  U+0021／U+0022／U+0027／U+003B へ入ります（実測）。`period` と字面 `କ`、`z
  ero` と字面 `୦` は共存して cmap に U+002E と U+0B15、U+0030 と U+0B66 が並
  びます（実測）。通貨名も死なず他所へ入ります。`dollar` は U+0024、`cent` 
  は U+00A2、`sterling` は U+00A3、`Euro` は U+20AC、`yen` は U+00A5 へ入り
  ます（実測）。`dollar`／`cent` はどちらも字面 `କ` と共存して cmap に U+002
  4 と U+0B15、U+00A2 と U+0B15 が並びます（実測）。分数名も分かれます。`one
  quarter` は U+00BC、`onehalf` は U+00BD、`threequarters` は U+00BE、`oneei
  ghth` は U+215B へ入り（実測）、`onequarter` と字面 `୲`、`onehalf` と `୳`
  、`oneeighth` と `୶`（分数1/8、U+0B76）は共存して cmap に U+00BC と U+0B72
  、U+00BD と U+0B73、U+215B と U+0B76 が並びます（実測）。`onesixteenth`／`
  threesixteenths` の方は死に名前です（上記実測）。オリヤー文字のコードポイ
  ントへ入るのは字面だけで、post 名は `uni0B05`／`uni0B06`／`uni0B15`／`uni0
  B30`／`uni0B3F`／`uni0B4D`／`uni0B5C` になります（読み戻し実測）。つまり `
  uni0B05` は字面 `ଅ` の行き先であって宣言して届く名前ではなく、`glyph("uni0
  B05")` と字面 `ଅ` の両宣言は post 名の衝突で `TH050` です（実測）。死に名
  前 `oriyaka`／`ka` は字面 `କ` の隣に警告なしで共存します（実測）。接尾辞付
  き字面 `ଅ.alt`／`ଅ.half`／`କ.half`／`କ.alt`／`କ.init`／`ି.alt`／`୍.alt`／`
  ଡ଼.alt` も入らず post 名は `_0B05.alt`／`_0B05.half`／`_0B15.half`／`_0B15.
  alt`／`_0B15.init`／`_0B3F.alt`／`_0B4D.alt`／`_0B5C.alt` です（実測）。`କ
  .half` は字面 `କ` と共存します（実測）。同じ字面の二重宣言は `TH050` です
  （実測）。

- **ブロックの残りも字面で入ります。** オリヤー文字ブロック U+0B00〜U+0B7F 
  の128件全て（未割り当ての隙間も含む）は `uniXXXX` の post 名で入ります（U+
  0B00〜U+0B3F、U+0B40〜U+0B7F の2回に分けて実測）。送り幅はコードポイントか
  ら自動では付きません。`ଅ`／`କ`／`ି`／`୍`／`ଡ଼`／`୦`／`୰` を `metrics` なし
  で幅800・lsb 150 の輪郭で宣言すると全て送り幅1100です（実測）。母音記号・v
  irama だからといって送り幅0が自動で付くことはなく、変えるなら `metrics` に
  明示する必要があります。この例では `ି`／`୍` にも他と同じ1200を明示していま
  す。U+200B（ZWSP）／U+200C／U+200D は字面で入りますが `zwsp`／`zwnj`／`zwj
  ` は入りません（実測）。

- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と `ulCodePageRange` 0／0 
  について、分離実測では `ଅ` 単独でどちらも0（`କ`・`ି`・`୍`・`ଡ଼`・`୦`・`୰` 
  単独でも0／0）、`space` 単独で範囲ビット 0x1、ラテン `A`／`a` 単独で 0x1 
  とコードページ 0x20000001 です（実測）。範囲ビットは `space` 由来です。オ
  リヤー文字のコードページビットは立ちません。

- **`metrics` 省略は非対称な `ଡ଼` だけずれます。** 全て省略しても警告なしで生
  成され、他の送り幅は再現されますが、非対称な `ଡ଼`（lsb／rsb 200／240）だけ
  送り幅が1200から1160へ落ちます（実測）。`ଡ଼` の送り幅4096は `TH202`、700は 
  `TH201`＋`TH202` で生成はされます（実測）。

- **アンカーは文字体系でなく形に合わせます。** `Baseline` は `ଅ`／`ଆ`／`ର`／
  `ି`／`୍`／`ଡ଼` で受け付けられ（6種とも `Contour[0].Extremes.Bottom` の代替
  可。左部が y = 280 止まりの `ଆ` でも右縦棒が y = 0 に届くため可、中央が −3
  80 まで下りる `୍` でも両側の縦棒が y = 0 で終わるため可）、下端360で吊り下
  がる `କ` では `TH004` です（実測）。`CapHeight` は上端1720が `head.yMax` 
  になる `ଅ` だけ受け付け（`Contour[0].Extremes.Top` の代替可）、上端1560の
  他は `TH004` で、`sCapHeight` は0のままです。`XHeight`／`Descender` は7種
  全て `TH004` です（`Descender` は −380 の `୍` でも）。`HorizontalBar.Middl
  e` は `୍`／`ଡ଼` で可（`Contour[0].Extremes.Bottom` の代替可）で、`ଅ`／`ଆ`／
  `କ` は `TH068`、`ର`／`ି` は `TH004`、`VerticalPair.Leftmost` は7種全てで可
  で `Contour[0].Extremes.Left` の代替にもなります（実測）。例では全輪郭を `
  Extremes` の Left／Bottom／Top で拘束して扱いを揃えています。

読み戻して確認した値: グリフ順は `['.notdef', 'uni0B05', 'uni0B06', 'uni0B15
', 'uni0B30', 'uni0B3F', 'uni0B4D', 'uni0B5C', 'space']`、cmap は Format 4／
12 とも U+0020 とオリヤー7件の8件、外接矩形は `ଅ`(200, 0, 1000, 1720)、`ଆ` (
200, 0, 1000, 1560)、`କ` (200, 360, 1000, 1560)、`ର` (200, 0, 1000, 1560)、`
ି` (200, 0, 1000, 1560)、`୍` (200, −380, 1000, 1560)、`ଡ଼` (200, 0, 960, 1560
)、命令長はグリフ順に26／26／14／14／26／14／14バイト、`hmtx` は7グリフとも 
(1200, 200)、`space` (512, 0) です。`head` 矩形は (100, −380, 1000, 1720)（x
Min は `.notdef`、yMin は `୍`、xMax は幅1000のグリフ、yMax は `ଅ`由来）、`hh
ea` の ascent／descent 1720／−380、`advanceWidthMax` 1200、`OS/2` の `sTypoA
scender`／`sTypoDescender` 1720／−380、`usWinAscent`／`usWinDescent` 1720／3
80で、`sxHeight` と `sCapHeight`はどちらも0です。出力に GSUB／GPOS／GDEF／CO
LR／CPAL テーブルはありません。全体チェックサムは `0xB1B0AFBA`（1588バイト）
です。実シェーパでの結合字・下接形（phala）形成、前置母音記号の並べ替え、二
部構成母音記号の分割・配置、candrabindu／anusvara／visarga の配置、nukta 列
の扱い、virama + ZWJ／ZWNJ の扱い、結合アクセントの配置、フォールバックと、
ラスタライザでの見え方は未検証です。

## tamil-letters.tsharp と outline-tamil.json

```sh
python3 truesharp.py examples/tamil-letters.tsharp \
  --outline-json examples/outline-tamil.json \
  -o tamil-letters.ttf
```

タミル文字 `அ`／`ஆ`／`க`／`ர`／`ி`／`்`／`ற`（a／aa／ka／ra／母音記号 i
／virama（pulli）／rra、字面名）の例です。輪郭は実演用多角形で、タミル文
字の字形ではありません。`அ` はカウンター付きの胴が2本の脚で立ち上端1720
、`ஆ` は細いカウンターとベースラインまで届く右縦棒（左部は y = 280 止ま
り）で上端1560、`க` は下端360で吊り下がり、`ர` は上バー・右縦棒・下バー
、`ி` は基部バーの上の歯（y = 0〜660）と分離した上バー（y = 1260〜1560）
、`்` は3本の縦棒で中央だけ y = −380 まで下り両側は y = 0 で終わり、`ற` 
は上バーとベースラインへの斜め画です。送り幅は7種とも1200（`ற` は幅760に
対し lsb／rsb 200／240 と意図的に非対称、他は幅800に対し200／200）、`spa
ce` 512 です。母音記号 `ி`・virama `்` にも他と同じ1200を明示しています
。

- **結合字・前置母音記号の並べ替え・二部構成母音記号・akh 列・au length ma
  rk 列は行われません。** 7グリフは U+0B85／U+0B86／U+0B95／U+0BB0／U+0B
  BF／U+0BCD／U+0BB1 へ入るだけで、出力に GSUB／GPOS／GDEF はないため、`
  க` と `்` を宣言しても結合字 `க்க` は作られず、Grantha の `க்ஷ`（ksha
  ）や `ஸ்ரீ`（sri）も作られず、`கி`／`கெ` の前置母音記号の並べ替え・配
  置も、`கொ`／`கௌ` の二部構成母音記号の分割・配置も、`ஃக` や `கௌௗ` が1グ
  リフへ合成されることもありません（実測）。シェーピングはテキストエンジ
  ン側の仕事で、未検証です。他の形は別々に入ります。`ஃ`（akh、U+0B83）／
  `அ`／`ஆ`／`இ`（i、U+0B87）／`எ`（e、U+0B8E）／`ஒ`（o、U+0B92）／`க`／`
  ங`（nga、U+0B99）／`ச`（ca、U+0B9A）／`ஜ`（ja、U+0B9C）／`ஞ`（nya、U+0
  B9E）／`ட`（tta、U+0B9F）／`ண`（nna、U+0BA3）／`த`（ta、U+0BA4）／`ந`
  （na、U+0BA8）／`ப`（pa、U+0BAA）／`ம`（ma、U+0BAE）／`ய`（ya、U+0BAF
  ）／`ர`／`ற`／`ல`（la、U+0BB2）／`ள`（lla、U+0BB3）／`ழ`（zha、U+0BB4
  ）／`வ`（va、U+0BB5）／`ஶ`（sha、U+0BB6）／`ஷ`（ssa、U+0BB7）／`ஸ`（sa
  、U+0BB8）／`ஹ`（ha、U+0BB9）／`ா`（母音記号 aa、U+0BBE）／`ி`／`ீ`（
  母音記号 ii、U+0BC0）／`ு`（母音記号 u、U+0BC1）／`ெ`（母音記号 e、U+0
  BC6）／`ே`（母音記号 ee、U+0BC7）／`ை`（母音記号 ai、U+0BC8）／`ொ`（母
  音記号 o、U+0BCA）／`ோ`（母音記号 oo、U+0BCB）／`ௌ`（母音記号 au、U+0B
  CC）／`்`／`ௐ`（om、U+0BD0）／`ௗ`（au length mark、U+0BD7）／`௧`（数字
  1、U+0BE7）／`௯`（数字9、U+0BEF）／`௰`（number ten、U+0BF0）／`௹`（rup
  ee sign、U+0BF9）／`௺`（number sign、U+0BFA） を並べて宣言するとそれぞ
  れのコードポイントへ入ります（実測）。文字列をそのままグリフ名に書いて
  も入らず、`க்க`／`க்ஷ`／`ஸ்ரீ`／`கி`／`கெ`／`கொ`／`கௌ`／`க்‍`／`க்‌க`
  ／`க́`／`கு`／`அஆ`／`ஃக`／`கௌௗ`／`ங்க`／`ட்ட`／`ர்க`／`கை`／`ழ்` は po
  st 名 `_0B95_0BCD_0B95`／`_0B95_0BCD_0BB7`／`_0BB8_0BCD_0BB0_0BC0`／`_
  0B95_0BBF`／`_0B95_0BC6`／`_0B95_0BCA`／`_0B95_0BCC`／`_0B95_0BCD_200D
  `／`_0B95_0BCD_200C_0B95`／`_0B95_0301`／`_0B95_0BC1`／`_0B85_0B86`／`
  _0B83_0B95`／`_0B95_0BCC_0BD7`／`_0B99_0BCD_0B95`／`_0B9F_0BCD_0B9F`／
  `_0BB0_0BCD_0B95`／`_0B95_0BC8`／`_0BB4_0BCD` の死にグリフです（実測）
  。部品は別々に入ります。`க்க` を `க` と `்`、`க்ஷ` を `க`・`்`・`ஷ`、`
  கி` を `க` と `ி` の隣に宣言すると文字列名は死んだまま共存し、部品がそ
  れぞれのコードポイントへ入ります（実測）。二部構成も別々で、`கொ` を `க
  `・`ெ`・`ா`・`ொ` の隣に宣言すると共存し、cmap には U+0B95 と U+0BC6 と
   U+0BBE と U+0BCA だけが並びます（実測）。sri 列も別々で、`ஸ்ரீ` を `ஸ
  `・`்`・`ர`・`ீ` の隣に宣言すると共存し、cmap には U+0BB8 と U+0BCD と
   U+0BB0 と U+0BC0 だけが並びます（実測）。akh 列も別々で、`ஃக` を `ஃ`
  ・`க` の隣に宣言すると共存し、cmap には U+0B83 と U+0B95 だけが並びま
  す（実測）。

- **名前の罠は両方向です。** 文字・書体名 `tamila`／`tamilka`／`tamilra`／
  `tamili`／`tamilvirama`／`tamilpulli`／`ka-tamil`／`tamil-ka`／`katami
  l`／`tamil`／`tamillettera`／`letterka`／`tamilsignvirama`／`signviram
  a`／`virama`／`pulli`／`akh`／`aytham`／`aytam`／`grantha`／`ksha`／`s
  ri`／`om`、裸の転写 `aa`／`ii`／`uu`／`ee`／`ai`／`oo`／`au`／`ka`／`n
  ga`／`ca`／`nya`／`tta`／`nna`／`ta`／`na`／`pa`／`ma`／`ya`／`ra`／`r
  ra`／`la`／`lla`／`zha`／`va`／`sha`／`ssa`／`sa`／`ha`、母音記号名 `v
  owelsignaa`／`vowelsigni`／`vowelsignii`／`vowelsignu`／`vowelsignuu`
  ／`vowelsignee`／`vowelsignai`／`vowelsignoo`／`vowelsignau`／`matra`
  ／`aakar`／`aulengthmark`、数字・通貨・uni 名 `tamildigitone`／`digito
  ne`／`tamilone`／`rupee`／`rupees`／`tamilrupee`／`paisa`／`cents`／`d
  ollars`／`uni0B85`／`u0b85`／`uni0B95`／`uni0BBF`／`uni0BCD`／`uni0BB1
  `／`uni0BE7`／`numberten`／`numberhundred`／`numberthousand`／`ten`／`
  hundred`／`thousand`／`daysign`／`monthsign`／`yearsign`／`debitsign`
  ／`creditsign` は全て cmap に入らない死にグリフです（実測）。転写の例
  外は単独の `e`／`o`で、死なずに `e` は U+0065、`o` は U+006F へ入りま
  す。同様に `a`／`i`／`u` は U+0061／U+0069／U+0075 へ入り（実測）、大
  文字の `A`／`E`／`I`／`O`／`U` も ASCII の U+0041／U+0045／U+0049／U+0
  04F／U+0055 へ入ります（実測）。行き先はタミル文字ではありません。`a` 
  を字面 `அ`、`A` を `அ`、`i` を `ி` の隣に宣言すると共存し、cmap には U
  +0061 と U+0B85、U+0041 と U+0B85、U+0069 と U+0BBF が並びます（実測）
  。数字名 `zero`〜`nine` も U+0030〜U+0039 へ入ります。`period`／`comma
  `／`hyphen`／`asterisk`／`bar`／`slash`／`bracketleft`／`bracketright`
  ／`parenleft`／`parenright`／`backslash`／`ellipsis`／`colon`／`questi
  on`／`exclam`／`quotedbl`／`quotesingle`／`semicolon` は U+002E／U+002
  C／U+002D／U+002A／U+007C／U+002F／U+005B／U+005D／U+0028／U+0029／U+0
  05C／U+2026／U+003A／U+003F／U+0021／U+0022／U+0027／U+003B へ入ります
  （実測）。`period` と字面 `க`、`zero` と字面 `௧` は共存して cmap に U+
  002E と U+0B95、U+0030 と U+0BE7 が並びます（実測）。通貨名も死なず他
  所へ入ります。`dollar` は U+0024、`cent` は U+00A2、`sterling` は U+00
  A3、`Euro` は U+20AC、`yen` は U+00A5 へ入ります（実測）。`dollar`／`c
  ent` はどちらも字面 `க` と共存して cmap に U+0024 と U+0B95、U+00A2 と
   U+0B95 が並びます（実測）。`numbersign` も死なず、タミルの number sig
  n U+0BFA でなく U+0023（`#`）へ入ります（実測）。`numbersign` と字面 `
  ௺` は共存して cmap に U+0023 と U+0BFA が並びます（実測）。タミル文字
  のコードポイントへ入るのは字面だけで、post 名は `uni0B85`／`uni0B86`／
  `uni0B95`／`uni0BB0`／`uni0BBF`／`uni0BCD`／`uni0BB1` になります（読み
  戻し実測）。つまり `uni0B85` は字面 `அ` の行き先であって宣言して届く名
  前ではなく、`glyph("uni0B85")` と字面 `அ` の両宣言は post 名の衝突で `
  TH050` です（実測）。死に名前 `tamilka`／`ka` は字面 `க` の隣に警告な
  しで共存します（実測）。接尾辞付き字面 `அ.alt`／`அ.half`／`க.half`／`க
  .alt`／`க.init`／`ி.alt`／`்.alt`／`ற.alt` も入らず post 名は `_0B85.a
  lt`／`_0B85.half`／`_0B95.half`／`_0B95.alt`／`_0B95.init`／`_0BBF.alt
  `／`_0BCD.alt`／`_0BB1.alt` です（実測）。`க.half` は字面 `க` と共存し
  ます（実測）。同じ字面の二重宣言は `TH050` です（実測）。

- **ブロックの残りも字面で入ります。** タミル文字ブロック U+0B80〜U+0BFF 
  の128件全て（未割り当ての隙間も含む）は `uniXXXX` の post 名で入ります
  （U+0B80〜U+0BBF、U+0BC0〜U+0BFF の2回に分けて実測）。送り幅はコードポ
  イントから自動では付きません。`அ`／`க`／`ி`／`்`／`ற`／`௧`／`௹` を `me
  trics` なしで幅800・lsb 150 の輪郭で宣言すると全て送り幅1100です（実測
  ）。母音記号・virama だからといって送り幅0が自動で付くことはなく、変え
  るなら `metrics` に明示する必要があります。この例では `ி`／`்` にも他
  と同じ1200を明示しています。U+200B（ZWSP）／U+200C／U+200D は字面で入
  りますが `zwsp`／`zwnj`／`zwj` は入りません（実測）。

- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と `ulCodePageRange` 0／0
   について、分離実測では `அ` 単独でどちらも0（`க`・`ி`・`்`・`ற`・`௧`・
  `௹` 単独でも0／0）、`space` 単独で範囲ビット 0x1、ラテン `A`／`a` 単独
  で 0x1 とコードページ 0x20000001 です（実測）。範囲ビットは `space` 由
  来です。タミル文字のコードページビットは立ちません。

- **`metrics` 省略は非対称な `ற` だけずれます。** 全て省略しても警告なしで
  生成され、他の送り幅は再現されますが、非対称な `ற`（lsb／rsb 200／240
  ）だけ送り幅が1200から1160へ落ちます（実測）。`ற` の送り幅4096は `TH20
  2`、700は `TH201`＋`TH202` で生成はされます（実測）。

- **アンカーは文字体系でなく形に合わせます。** `Baseline` は `அ`／`ஆ`／`ர`
  ／`ி`／`்`／`ற` で受け付けられ（6種とも `Contour[0].Extremes.Bottom` 
  の代替可。左部が y = 280 止まりの `ஆ` でも右縦棒が y = 0 に届くため可
  、中央が −380 まで下りる `்` でも両側の縦棒が y = 0 で終わるため可）、
  下端360で吊り下がる `க` では `TH004` です（実測）。`CapHeight` は上端1
  720が `head.yMax` になる `அ` だけ受け付け（`Contour[0].Extremes.Top` 
  の代替可）、上端1560の他は `TH004` で、`sCapHeight` は0のままです。`XH
  eight`／`Descender` は7種全て `TH004` です（`Descender` は −380 の `்`
   でも）。`HorizontalBar.Middle` は `்`／`ற` で可（`Contour[0].Extremes
  .Bottom` の代替可）で、`அ`／`ஆ`／`க` は `TH068`、`ர`／`ி` は `TH004`、
  `VerticalPair.Leftmost` は7種全てで可で `Contour[0].Extremes.Left` の
  代替にもなります（実測）。例では全輪郭を `Extremes` の Left／Bottom／T
  op で拘束して扱いを揃えています。

読み戻して確認した値: グリフ順は `['.notdef', 'uni0B85', 'uni0B86', 'uni
0B95', 'uni0BB0', 'uni0BBF', 'uni0BCD', 'uni0BB1', 'space']`、cmap は Fo
rmat 4／12 とも U+0020 とタミル7件の8件、外接矩形は `அ`(200, 0, 1000, 17
20)、`ஆ` (200, 0, 1000, 1560)、`க` (200, 360, 1000, 1560)、`ர` (200, 0, 
1000, 1560)、`ி` (200, 0, 1000, 1560)、`்` (200, −380, 1000, 1560)、`ற` 
(200, 0, 960, 1560)、命令長はグリフ順に26／26／14／14／26／14／14バイト
、`hmtx` は7グリフとも (1200, 200)、`space` (512, 0) です。`head` 矩形は
 (100, −380, 1000, 1720)（xMin は `.notdef`、yMin は `்`、xMax は幅1000
のグリフ、yMax は `அ`由来）、`hhea` の ascent／descent 1720／−380、`adva
nceWidthMax` 1200、`OS/2` の `sTypoAscender`／`sTypoDescender` 1720／−38
0、`usWinAscent`／`usWinDescent` 1720／380で、`sxHeight` と `sCapHeight`
はどちらも0です。出力に GSUB／GPOS／GDEF／COLR／CPAL テーブルはありませ
ん。全体チェックサムは `0xB1B0AFBA`（1584バイト）です。実シェーパでの結
合字（ksha・sri 含む）形成、前置母音記号の並べ替え、二部構成母音記号の分
割・配置、akh 列・au length mark 列の扱い、virama + ZWJ／ZWNJ の扱い、結
合アクセントの配置、フォールバックと、ラスタライザでの見え方は未検証です
。

## kannada-letters.tsharp と outline-kannada.json

```sh
python3 truesharp.py examples/kannada-letters.tsharp \
  --outline-json examples/outline-kannada.json \
  -o kannada-letters.ttf
```

カンナダ文字 `ಅ`／`ಆ`／`ಕ`／`ರ`／`ಿ`／`್`／`ಱ`（a／aa／ka／ra／母音記号 
i／virama／rra、字面名）の例です。輪郭は実演用多角形で、カンナダ文字の字
形ではありません。`ಅ` はカウンター付きの胴が2本の脚で立ち上端1740、`ಆ` 
は細いカウンターとベースラインまで届く右縦棒（左部は y = 300 止まり）で
上端1580、`ಕ` は下端340で吊り下がり、`ರ` は上バー・右縦棒・下バー、`ಿ` 
は基部バーの上の歯（y = 0〜640）と分離した上バー（y = 1280〜1580）、`್` 
は3本の縦棒で中央だけ y = −360 まで下り両側は y = 0 で終わり、`ಱ` は上バ
ーとベースラインへの斜め画です。送り幅は7種とも1200（`ಱ` は幅780に対し l
sb／rsb 200／220 と意図的に非対称、他は幅800に対し200／200）、`space` 51
2 です。母音記号 `ಿ`・virama `್` にも他と同じ1200を明示しています。

- **結合字（ksha・jna・arkavattu 含む）・母音記号の並べ替え／分割・anusv
ara／visarga の配置は行われません。** 7グリフは U+0C85／U+0C86／U+0C95／
U+0CB0／U+0CBF／U+0CCD／U+0CB1 へ入るだけで、出力に GSUB／GPOS／GDEF は
ないため、`ಕ` と `್` を宣言しても結合字 `ಕ್ಕ` は作られず、`ಕ್ಷ`（ksha）
や `ಜ್ಞ`（jna）も作られず、`ರ್ಕ` が arkavattu 形へ変わることもなく、`ಕಿ`
／`ಕೆ`／`ಕೊ`／`ಕೌ` の母音記号の並べ替え・分割・配置も、`ಕಂ`／`ಕಃ` が1グ
リフへ合成されることもありません（実測）。母音記号 o（U+0CCA）は U+0CC6 
+ U+0CC2 へ、oo（U+0CCB）／ee（U+0CC7）は length mark（U+0CD5）と、ai（U
+0CC8）は ai length mark（U+0CD6）と、ii（U+0CC0）は母音記号 i と length
 mark へ分解される関係にありますが、その分解・合成も行われません（実測）
。シェーピングはテキストエンジン側の仕事で、未検証です。他の形は別々に入
ります。`ಀ`（spacing candrabindu、U+0C80）／`ಁ`（candrabindu、U+0C81）／
`ಂ`（anusvara、U+0C82）／`ಃ`（visarga、U+0C83）／`಄`（siddham、U+0C84）
／`ಅ`／`ಆ`／`ಇ`（i、U+0C87）／`ಎ`（e、U+0C8E）／`ಒ`（o、U+0C92）／`ಕ`／`
ಙ`（nga、U+0C99）／`ಚ`（ca、U+0C9A）／`ಜ`（ja、U+0C9C）／`ಞ`（nya、U+0C9
E）／`ಟ`（tta、U+0C9F）／`ಣ`（nna、U+0CA3）／`ತ`（ta、U+0CA4）／`ನ`（na
、U+0CA8）／`ಪ`（pa、U+0CAA）／`ಮ`（ma、U+0CAE）／`ಯ`（ya、U+0CAF）／`ರ`
／`ಱ`／`ಲ`（la、U+0CB2）／`ಳ`（lla、U+0CB3）／`ವ`（va、U+0CB5）／`ಶ`（sh
a、U+0CB6）／`ಷ`（ssa、U+0CB7）／`ಸ`（sa、U+0CB8）／`ಹ`（ha、U+0CB9）／`
಼`（nukta、U+0CBC）／`ಽ`（avagraha、U+0CBD）／`ಾ`（母音記号 aa、U+0CBE）
／`ಿ`／`ೀ`（母音記号 ii、U+0CC0）／`ು`（母音記号 u、U+0CC1）／`ೆ`（母音
記号 e、U+0CC6）／`ೇ`（母音記号 ee、U+0CC7）／`ೈ`（母音記号 ai、U+0CC8）
／`ೊ`（母音記号 o、U+0CCA）／`ೋ`（母音記号 oo、U+0CCB）／`ೌ`（母音記号 a
u、U+0CCC）／`್`／`ೕ`（length mark、U+0CD5）／`ೖ`（ai length mark、U+0CD
6）／`೧`（数字1、U+0CE7）／`೯`（数字9、U+0CEF）／`ೱ`（jihvamuliya、U+0CF
1）／`ೲ`（upadhmaniya、U+0CF2） を並べて宣言するとそれぞれのコードポイン
トへ入ります（実測）。文字列をそのままグリフ名に書いても入らず、`ಕ್ಕ`／`
ಕ್ಷ`／`ಜ್ಞ`／`ರ್ಕ`／`ಕಿ`／`ಕೆ`／`ಕೊ`／`ಕೌ`／`ಕ್‍`／`ಕ್‌ಕ`／`ಕ́`／`ಕು`／`
ಅಆ`／`ಕಂ`／`ಕಃ`／`ಕೀ`／`ಕೇ`／`ಕೈ`／`ಕೋ`／`ಙ್ಕ`／`ಟ್ಟ`／`ಕ಼`／`ಓಂ` は pos
t 名 `_0C95_0CCD_0C95`／`_0C95_0CCD_0CB7`／`_0C9C_0CCD_0C9E`／`_0CB0_0CC
D_0C95`／`_0C95_0CBF`／`_0C95_0CC6`／`_0C95_0CCA`／`_0C95_0CCC`／`_0C95_
0CCD_200D`／`_0C95_0CCD_200C_0C95`／`_0C95_0301`／`_0C95_0CC1`／`_0C85_0
C86`／`_0C95_0C82`／`_0C95_0C83`／`_0C95_0CC0`／`_0C95_0CC7`／`_0C95_0CC
8`／`_0C95_0CCB`／`_0C99_0CCD_0C95`／`_0C9F_0CCD_0C9F`／`_0C95_0CBC`／`_
0C93_0C82` の死にグリフです（実測）。部品は別々に入ります。`ಕ್ಕ` を `ಕ` 
と `್`、`ಕ್ಷ` を `ಕ`・`್`・`ಷ`、`ರ್ಕ` を `ರ`・`್`・`ಕ`、`ಕಿ` を `ಕ` と `
ಿ` の隣に宣言すると文字列名は死んだまま共存し、部品がそれぞれのコードポ
イントへ入ります（実測）。分解形も別々で、`ಕೊ` を `ಕ`・`ೆ`・`ೂ`・`ೊ` の
隣に宣言すると共存し、cmap には U+0C95 と U+0CC6 と U+0CC2 と U+0CCA だ
けが並びます（実測）。`ಕೋ` を `ಕ`・`ೊ`・`ೕ`・`ೋ`、`ಕೈ` を `ಕ`・`ೆ`・`ೖ`
・`ೈ` の隣に宣言した場合も同様に共存し、cmap には部品と完成形のコードポ
イントだけが並びます（実測）。anusvara 列も別々で、`ಕಂ` を `ಕ`・`ಂ` の隣
に宣言すると共存し、cmap には U+0C95 と U+0C82 だけが並びます（実測）。

- **名前の罠は両方向です。** 文字・書体名 `kannadaa`／`kannadaka`／`kann
adara`／`kannadai`／`kannadavirama`／`ka-kannada`／`kannada-ka`／`kakann
ada`／`kannada`／`kannadalettera`／`letterka`／`kannadasignvirama`／`sig
nvirama`／`virama`／`halant`／`pulli`／`arkavattu`／`reph`／`ksha`／`jna
`／`om`／`siddham`／`avagraha`／`jihvamuliya`／`upadhmaniya`／`candrabin
du`／`anusvara`／`visarga`／`nukta`、裸の転写 `aa`／`ii`／`uu`／`ee`／`a
i`／`oo`／`au`／`ka`／`kha`／`ga`／`nga`／`ca`／`ja`／`nya`／`tta`／`nna
`／`ta`／`na`／`pa`／`ma`／`ya`／`ra`／`rra`／`la`／`lla`／`va`／`sha`／
`ssa`／`sa`／`ha`／`fa`、母音記号・length mark 名 `vowelsignaa`／`vowels
igni`／`vowelsignii`／`vowelsignu`／`vowelsignuu`／`vowelsigne`／`vowels
ignee`／`vowelsignai`／`vowelsigno`／`vowelsignoo`／`vowelsignau`／`matr
a`／`aakar`／`lengthmark`／`ailengthmark`、数字・通貨・uni 名 `kannadadi
gitone`／`digitone`／`kannadaone`／`rupee`／`rupees`／`kannadarupee`／`p
aisa`／`cents`／`dollars`／`uni0C85`／`u0c85`／`uni0C95`／`uni0CBF`／`un
i0CCD`／`uni0CB1`／`uni0CE7` は全て cmap に入らない死にグリフです（実測
）。転写の例外は単独の `e`／`o`で、死なずに `e` は U+0065、`o` は U+006F
 へ入ります。同様に `a`／`i`／`u` は U+0061／U+0069／U+0075 へ入り（実測
）、大文字の `A`／`E`／`I`／`O`／`U` も ASCII の U+0041／U+0045／U+0049
／U+004F／U+0055 へ入ります（実測）。行き先はカンナダ文字ではありません
。`a` を字面 `ಅ`、`A` を `ಅ`、`i` を `ಿ` の隣に宣言すると共存し、cmap に
は U+0061 と U+0C85、U+0041 と U+0C85、U+0069 と U+0CBF が並びます（実測
）。数字名 `zero`〜`nine` も U+0030〜U+0039 へ入ります。`period`／`comma
`／`hyphen`／`asterisk`／`bar`／`slash`／`bracketleft`／`bracketright`／
`parenleft`／`parenright`／`backslash`／`ellipsis`／`colon`／`question`
／`exclam`／`quotedbl`／`quotesingle`／`semicolon` は U+002E／U+002C／U+
002D／U+002A／U+007C／U+002F／U+005B／U+005D／U+0028／U+0029／U+005C／U+
2026／U+003A／U+003F／U+0021／U+0022／U+0027／U+003B へ入ります（実測）
。`period` と字面 `ಕ`、`zero` と字面 `೧` は共存して cmap に U+002E と U+
0C95、U+0030 と U+0CE7 が並びます（実測）。通貨名も死なず他所へ入ります
。`dollar` は U+0024、`cent` は U+00A2、`sterling` は U+00A3、`Euro` は 
U+20AC、`yen` は U+00A5 へ入ります（実測）。`dollar`／`cent` はどちらも
字面 `ಕ` と共存して cmap に U+0024 と U+0C95、U+00A2 と U+0C95 が並びま
す（実測）。カンナダ文字のコードポイントへ入るのは字面だけで、post 名は 
`uni0C85`／`uni0C86`／`uni0C95`／`uni0CB0`／`uni0CBF`／`uni0CCD`／`uni0C
B1` になります（読み戻し実測）。つまり `uni0C85` は字面 `ಅ` の行き先であ
って宣言して届く名前ではなく、`glyph("uni0C85")` と字面 `ಅ` の両宣言は p
ost 名の衝突で `TH050` です（実測）。死に名前 `kannadaka`／`ka` は字面 `
ಕ` の隣に警告なしで共存します（実測）。接尾辞付き字面 `ಅ.alt`／`ಅ.half`
／`ಕ.half`／`ಕ.alt`／`ಕ.init`／`ಿ.alt`／`್.alt`／`ಱ.alt` も入らず post 
名は `_0C85.alt`／`_0C85.half`／`_0C95.half`／`_0C95.alt`／`_0C95.init`
／`_0CBF.alt`／`_0CCD.alt`／`_0CB1.alt` です（実測）。`ಕ.half` は字面 `ಕ
` と共存します（実測）。同じ字面の二重宣言は `TH050` です（実測）。

- **ブロックの残りも字面で入ります。** カンナダ文字ブロック U+0C80〜U+0C
FF の128件全て（未割り当ての隙間も含む）は `uniXXXX` の post 名で入りま
す（U+0C80〜U+0CBF、U+0CC0〜U+0CFF の2回に分けて実測）。送り幅はコードポ
イントから自動では付きません。`ಅ`／`ಕ`／`ಿ`／`್`／`ಱ`／`೧`／`ಂ` を `metr
ics` なしで幅800・lsb 150 の輪郭で宣言すると全て送り幅1100です（実測）。
母音記号・virama だからといって送り幅0が自動で付くことはなく、変えるなら
 `metrics` に明示する必要があります。この例では `ಿ`／`್` にも他と同じ120
0を明示しています。U+200B（ZWSP）／U+200C／U+200D は字面で入りますが `zw
sp`／`zwnj`／`zwj` は入りません（実測）。

- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と `ulCodePageRange` 0
／0 について、分離実測では `ಅ` 単独でどちらも0（`ಕ`・`ಿ`・`್`・`ಱ`・`೧`
・`ಂ` 単独でも0／0）、`space` 単独で範囲ビット 0x1、ラテン `A`／`a` 単独
で 0x1 とコードページ 0x20000001 です（実測）。範囲ビットは `space` 由来
です。カンナダ文字のコードページビットは立ちません。

- **`metrics` 省略は非対称な `ಱ` だけずれます。** 全て省略しても警告なし
で生成され、他の送り幅は再現されますが、非対称な `ಱ`（lsb／rsb 200／220
）だけ送り幅が1200から1180へ落ちます（実測）。`ಱ` の送り幅4096は `TH202`
、700は `TH201`＋`TH202` で生成はされます（実測）。

- **アンカーは文字体系でなく形に合わせます。** `Baseline` は `ಅ`／`ಆ`／`
ರ`／`ಿ`／`್`／`ಱ` で受け付けられ（6種とも `Contour[0].Extremes.Bottom` 
の代替可。左部が y = 300 止まりの `ಆ` でも右縦棒が y = 0 に届くため可、
中央が −360 まで下りる `್` でも両側の縦棒が y = 0 で終わるため可）、下端
340で吊り下がる `ಕ` では `TH004` です（実測）。`CapHeight` は上端1740が 
`head.yMax` になる `ಅ` だけ受け付け（`Contour[0].Extremes.Top` の代替可
）、上端1580の他は `TH004` で、`sCapHeight` は0のままです。`XHeight`／`D
escender` は7種全て `TH004` です（`Descender` は −360 の `್` でも）。`Ho
rizontalBar.Middle` は `್`／`ಱ` で可（`Contour[0].Extremes.Bottom` の代
替可）で、`ಅ`／`ಆ`／`ಕ` は `TH068`、`ರ`／`ಿ` は `TH004`、`VerticalPair.L
eftmost` は7種全てで可で `Contour[0].Extremes.Left` の代替にもなります（
実測）。例では全輪郭を `Extremes` の Left／Bottom／Top で拘束して扱いを
揃えています。

読み戻して確認した値: グリフ順は `['.notdef', 'uni0C85', 'uni0C86', 'uni
0C95', 'uni0CB0', 'uni0CBF', 'uni0CCD', 'uni0CB1', 'space']`、cmap は Fo
rmat 4／12 とも U+0020 とカンナダ7件の8件、外接矩形は `ಅ`(200, 0, 1000, 
1740)、`ಆ` (200, 0, 1000, 1580)、`ಕ` (200, 340, 1000, 1580)、`ರ` (200, 0
, 1000, 1580)、`ಿ` (200, 0, 1000, 1580)、`್` (200, −360, 1000, 1580)、`ಱ
` (200, 0, 980, 1580)、命令長はグリフ順に26／26／14／14／26／14／14バイ
ト、`hmtx` は7グリフとも (1200, 200)、`space` (512, 0) です。`head` 矩形
は (100, −360, 1000, 1740)（xMin は `.notdef`、yMin は `್`、xMax は幅100
0のグリフ、yMax は `ಅ`由来）、`hhea` の ascent／descent 1740／−360、`adv
anceWidthMax` 1200、`OS/2` の `sTypoAscender`／`sTypoDescender` 1740／−3
60、`usWinAscent`／`usWinDescent` 1740／360で、`sxHeight` と `sCapHeight
`はどちらも0です。出力に GSUB／GPOS／GDEF／COLR／CPAL テーブルはありませ
ん。全体チェックサムは `0xB1B0AFBA`（1588バイト）です。実シェーパでの結
合字（ksha・jna・arkavattu 含む）形成、母音記号の並べ替え・分解／合成・
配置、anusvara／visarga／nukta の扱い、virama + ZWJ／ZWNJ の扱い、結合ア
クセントの配置、フォールバックと、ラスタライザでの見え方は未検証です。

## telugu-letters.tsharp と outline-telugu.json

```sh
python3 truesharp.py examples/telugu-letters.tsharp \
  --outline-json examples/outline-telugu.json \
  -o telugu-letters.ttf
```

テルグ文字 `అ`／`ఆ`／`క`／`ర`／`ి`／`్`／`ఱ`（a／aa／ka／ra／母音記号 i
／virama／rra、字面名）の例です。輪郭は実演用多角形で、テルグ文字の字形
ではありません。`అ` はカウンター付きの胴が2本の脚で立ち上端1720、`ఆ` は
細いカウンターとベースラインまで届く右縦棒（左部は y = 280 止まり）で上
端1560、`క` は下端320で吊り下がり、`ర` は上バー・右縦棒・下バー、`ి` は
基部バーの上の歯（y = 0〜620）と分離した上バー（y = 1260〜1560）、`్` は
3本の縦棒で中央だけ y = −340 まで下り両側は y = 0 で終わり、`ఱ` は上バー
とベースラインへの斜め画です。送り幅は7種とも1200（`ఱ` は幅760に対し lsb
／rsb 200／240 と意図的に非対称、他は幅800に対し200／200）、`space` 512 
です。母音記号 `ి`・virama `్` にも他と同じ1200を明示しています。

- **結合字（下接形 vattu、ksha・jna 含む）・母音記号の並べ替え／分割・an
usvara／visarga の配置は行われません。** 7グリフは U+0C05／U+0C06／U+0C1
5／U+0C30／U+0C3F／U+0C4D／U+0C31 へ入るだけで、出力に GSUB／GPOS／GDEF 
はないため、`క` と `్` を宣言しても結合字 `క్క` は作られず、`క్ష`（ksha
）や `జ్ఞ`（jna）も作られず、`ర్క` が ra+virama の形へ変わることもなく、
`కి`／`కె`／`కొ`／`కౌ` の母音記号の並べ替え・分割・配置も、`కం`／`కః` が
1グリフへ合成されることもありません（実測）。母音記号 ai（U+0C48）は U+0
C46 + U+0C56（ai length mark）へ分解される関係にありますが、その分解・合
成も行われません（実測）。シェーピングはテキストエンジン側の仕事で、未検
証です。他の形は別々に入ります。`ఀ`（combining candrabindu above、U+0C00
）／`ఁ`（candrabindu、U+0C01）／`ం`（anusvara、U+0C02）／`ః`（visarga、U
+0C03）／`ఄ`（combining anusvara above、U+0C04）／`అ`／`ఆ`／`ఇ`（i、U+0C
07）／`ఎ`（e、U+0C0E）／`ఒ`（o、U+0C12）／`క`／`ఙ`（nga、U+0C19）／`చ`（
ca、U+0C1A）／`జ`（ja、U+0C1C）／`ఞ`（nya、U+0C1E）／`ట`（tta、U+0C1F）
／`ణ`（nna、U+0C23）／`త`（ta、U+0C24）／`న`（na、U+0C28）／`ప`（pa、U+0
C2A）／`మ`（ma、U+0C2E）／`య`（ya、U+0C2F）／`ర`／`ఱ`／`ల`（la、U+0C32）
／`ళ`（lla、U+0C33）／`ఴ`（llla、U+0C34）／`వ`（va、U+0C35）／`శ`（sha、
U+0C36）／`ష`（ssa、U+0C37）／`స`（sa、U+0C38）／`హ`（ha、U+0C39）／`఼`
（nukta、U+0C3C）／`ఽ`（avagraha、U+0C3D）／`ా`（母音記号 aa、U+0C3E）／
`ి`／`ీ`（母音記号 ii、U+0C40）／`ు`（母音記号 u、U+0C41）／`ె`（母音記
号 e、U+0C46）／`ే`（母音記号 ee、U+0C47）／`ై`（母音記号 ai、U+0C48）／
`ొ`（母音記号 o、U+0C4A）／`ో`（母音記号 oo、U+0C4B）／`ౌ`（母音記号 au
、U+0C4C）／`్`／`ౕ`（length mark、U+0C55）／`ౖ`（ai length mark、U+0C56
）／`ౘ`（tsa、U+0C58）／`ౙ`（dza、U+0C59）／`ౝ`（nakaara pollu、U+0C5D）
／`౧`（数字1、U+0C67）／`౯`（数字9、U+0C6F）／`౷`（siddham、U+0C77）／`౿
`（tuumu、U+0C7F） を並べて宣言するとそれぞれのコードポイントへ入ります
（実測）。文字列をそのままグリフ名に書いても入らず、`క్క`／`క్ష`／`జ్ఞ`
／`ర్క`／`కి`／`కె`／`కొ`／`కౌ`／`క్‍`／`క్‌క`／`క́`／`కు`／`అఆ`／`కం`／
`కః`／`కీ`／`కే`／`కై`／`కో`／`ఙ్క`／`ట్ట`／`క఼`／`ఓం` は post 名 `_0C15
_0C4D_0C15`／`_0C15_0C4D_0C37`／`_0C1C_0C4D_0C1E`／`_0C30_0C4D_0C15`／`_
0C15_0C3F`／`_0C15_0C46`／`_0C15_0C4A`／`_0C15_0C4C`／`_0C15_0C4D_200D`
／`_0C15_0C4D_200C_0C15`／`_0C15_0301`／`_0C15_0C41`／`_0C05_0C06`／`_0C
15_0C02`／`_0C15_0C03`／`_0C15_0C40`／`_0C15_0C47`／`_0C15_0C48`／`_0C15
_0C4B`／`_0C19_0C4D_0C15`／`_0C1F_0C4D_0C1F`／`_0C15_0C3C`／`_0C13_0C02`
の死にグリフです（実測）。部品は別々に入ります。`క్క` を `క` と `్`、`క్
ష` を `క`・`్`・`ష`、`ర్క` を `ర`・`్`・`క`、`కి` を `క` と `ి` の隣に宣
言すると文字列名は死んだまま共存し、部品がそれぞれのコードポイントへ入り
ます（実測）。分解形も別々で、`కై` を `క`・`ె`・`ౖ`・`ై` の隣に宣言する
と共存し、cmap には U+0C15 と U+0C46 と U+0C56 と U+0C48 だけが並びます
（実測）。`కొ` を `క`・`ొ`、`కో` を `క`・`ో` の隣に宣言した場合も同様に
共存し、cmap には部品と完成形のコードポイントだけが並びます（実測）。anu
svara 列も別々で、`కం` を `క`・`ం` の隣に宣言すると共存し、cmap には U+0
C15 と U+0C02 だけが並びます（実測）。

- **名前の罠は両方向です。** 文字・書体名 `telugua`／`teluguka`／`telugu
ra`／`telugui`／`teluguvirama`／`ka-telugu`／`telugu-ka`／`katelugu`／`t
elugu`／`telugulettera`／`letterka`／`telugusignvirama`／`signvirama`／`
virama`／`halant`／`pulli`／`vattu`／`subjoined`／`reph`／`ksha`／`jna`
／`om`／`siddham`／`avagraha`／`candrabindu`／`anusvara`／`visarga`／`nu
kta`／`tuumu`／`nakaarapollu`／`tsa`／`dza`、裸の転写 `aa`／`ii`／`uu`／
`ee`／`ai`／`oo`／`au`／`ka`／`kha`／`ga`／`nga`／`ca`／`ja`／`nya`／`tt
a`／`nna`／`ta`／`na`／`pa`／`ma`／`ya`／`ra`／`rra`／`la`／`lla`／`llla
`／`va`／`sha`／`ssa`／`sa`／`ha`／`fa`／`rrra`、母音記号・length mark 
名 `vowelsignaa`／`vowelsigni`／`vowelsignii`／`vowelsignu`／`vowelsignu
u`／`vowelsigne`／`vowelsignee`／`vowelsignai`／`vowelsigno`／`vowelsign
oo`／`vowelsignau`／`matra`／`aakar`／`lengthmark`／`ailengthmark`、数字
・通貨・uni 名 `telugudigitone`／`digitone`／`teluguone`／`rupee`／`rupe
es`／`telugurupee`／`paisa`／`cents`／`dollars`／`uni0C05`／`u0c05`／`un
i0C15`／`uni0C3F`／`uni0C4D`／`uni0C31`／`uni0C67` は全て cmap に入らな
い死にグリフです（実測）。転写の例外は単独の `e`／`o`で、死なずに `e` は
U+0065、`o` は U+006F へ入ります。同様に `a`／`i`／`u` は U+0061／U+0069
／U+0075 へ入り（実測）、大文字の `A`／`E`／`I`／`O`／`U` も ASCII の U+
0041／U+0045／U+0049／U+004F／U+0055 へ入ります（実測）。行き先はテルグ
文字ではありません。`a` を字面 `అ`、`A` を `అ`、`i` を `ి` の隣に宣言す
ると共存し、cmap には U+0061 と U+0C05、U+0041 と U+0C05、U+0069 と U+0C
3F が並びます（実測）。数字名 `zero`〜`nine` も U+0030〜U+0039 へ入りま
す。`period`／`comma`／`hyphen`／`asterisk`／`bar`／`slash`／`bracketlef
t`／`bracketright`／`parenleft`／`parenright`／`backslash`／`ellipsis`／
`colon`／`question`／`exclam`／`quotedbl`／`quotesingle`／`semicolon` は
U+002E／U+002C／U+002D／U+002A／U+007C／U+002F／U+005B／U+005D／U+0028／
U+0029／U+005C／U+2026／U+003A／U+003F／U+0021／U+0022／U+0027／U+003B 
へ入ります（実測）。`period` と字面 `క`、`zero` と字面 `౧` は共存して cm
ap に U+002E と U+0C15、U+0030 と U+0C67 が並びます（実測）。通貨名も死
なず他所へ入ります。`dollar` は U+0024、`cent` は U+00A2、`sterling` は 
U+00A3、`Euro` は U+20AC、`yen` は U+00A5 へ入ります（実測）。`dollar`／
`cent` はどちらも字面 `క` と共存して cmap に U+0024 と U+0C15、U+00A2 と
U+0C15 が並びます（実測）。テルグ文字のコードポイントへ入るのは字面だけ
で、post 名は `uni0C05`／`uni0C06`／`uni0C15`／`uni0C30`／`uni0C3F`／`un
i0C4D`／`uni0C31` になります（読み戻し実測）。つまり `uni0C05` は字面 `అ
` の行き先であって宣言して届く名前ではなく、`glyph("uni0C05")` と字面 `అ
` の両宣言は post 名の衝突で `TH050` です（実測）。死に名前 `teluguka`／
`ka` は字面 `క` の隣に警告なしで共存します（実測）。接尾辞付き字面 `అ.al
t`／`అ.half`／`క.half`／`క.alt`／`క.init`／`ి.alt`／`్.alt`／`ఱ.alt` も
入らず post 名は `_0C05.alt`／`_0C05.half`／`_0C15.half`／`_0C15.alt`／`
_0C15.init`／`_0C3F.alt`／`_0C4D.alt`／`_0C31.alt` です（実測）。`క.half
` は字面 `క` と共存します（実測）。同じ字面の二重宣言は `TH050` です（実
測）。

- **ブロックの残りも字面で入ります。** テルグ文字ブロック U+0C00〜U+0C7F
の128件全て（未割り当ての隙間も含む）は `uniXXXX` の post 名で入ります（
U+0C00〜U+0C3F、U+0C40〜U+0C7F の2回に分けて実測）。送り幅はコードポイン
トから自動では付きません。`అ`／`క`／`ి`／`్`／`ఱ`／`౧`／`ం` を `metrics`
なしで幅800・lsb 150 の輪郭で宣言すると全て送り幅1100です（実測）。母音
記号・virama だからといって送り幅0が自動で付くことはなく、変えるなら `me
trics` に明示する必要があります。この例では `ి`／`్` にも他と同じ1200を
明示しています。U+200B（ZWSP）／U+200C／U+200D は字面で入りますが `zwsp`
／`zwnj`／`zwj` は入りません（実測）。

- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と `ulCodePageRange` 0
／0 について、分離実測では `అ` 単独でどちらも0（`క`・`ి`・`్`・`ఱ`・`౧`
・`ం` 単独でも0／0）、`space` 単独で範囲ビット 0x1、ラテン `A`／`a` 単独
で 0x1 とコードページ 0x20000001 です（実測）。範囲ビットは `space` 由来
です。テルグ文字のコードページビットは立ちません。

- **`metrics` 省略は非対称な `ఱ` だけずれます。** 全て省略しても警告なし
で生成され、他の送り幅は再現されますが、非対称な `ఱ`（lsb／rsb 200／240
）だけ送り幅が1200から1160へ落ちます（実測）。`ఱ` の送り幅4096は `TH202`
、700は `TH201`＋`TH202` で生成はされます（実測）。

- **アンカーは文字体系でなく形に合わせます。** `Baseline` は `అ`／`ఆ`／`
ర`／`ి`／`్`／`ఱ` で受け付けられ（6種とも `Contour[0].Extremes.Bottom` 
の代替可。左部が y = 280 止まりの `ఆ` でも右縦棒が y = 0 に届くため可、
中央が −340 まで下りる `్` でも両側の縦棒が y = 0 で終わるため可）、下端
320で吊り下がる `క` では `TH004` です（実測）。`CapHeight` は上端1720が 
`head.yMax` になる `అ` だけ受け付け（`Contour[0].Extremes.Top` の代替可
）、上端1560の他は `TH004` で、`sCapHeight` は0のままです。`XHeight`／`D
escender` は7種全て `TH004` です（`Descender` は −340 の `్` でも）。`Ho
rizontalBar.Middle` は `ఆ`／`్`／`ఱ` で可（`Contour[0].Extremes.Bottom` 
の代替可）で、`అ`／`క` は `TH068`、`ర`／`ి` は `TH004`、`VerticalPair.Le
ftmost` は7種全てで可で `Contour[0].Extremes.Left` の代替にもなります（
実測）。例では全輪郭を `Extremes` の Left／Bottom／Top で拘束して扱いを
揃えています。

読み戻して確認した値: グリフ順は `['.notdef', 'uni0C05', 'uni0C06', 'uni
0C15', 'uni0C30', 'uni0C3F', 'uni0C4D', 'uni0C31', 'space']`、cmap は Fo
rmat 4／12 とも U+0020 とテルグ7件の8件、外接矩形は `అ`(200, 0, 1000, 17
20)、`ఆ` (200, 0, 1000, 1560)、`క` (200, 320, 1000, 1560)、`ర` (200, 0, 
1000, 1560)、`ి` (200, 0, 1000, 1560)、`్` (200, −340, 1000, 1560)、`ఱ` 
(200, 0, 960, 1560)、命令長はグリフ順に26／26／14／14／26／14／14バイト
、`hmtx` は7グリフとも (1200, 200)、`space` (512, 0) です。`head` 矩形は
(100, −340, 1000, 1720)（xMin は `.notdef`、yMin は `్`、xMax は幅1000の
グリフ、yMax は `అ`由来）、`hhea` の ascent／descent 1720／−340、`advanc
eWidthMax` 1200、`OS/2` の `sTypoAscender`／`sTypoDescender` 1720／−340
、`usWinAscent`／`usWinDescent` 1720／340で、`sxHeight` と `sCapHeight`
はどちらも0です。出力に GSUB／GPOS／GDEF／COLR／CPAL テーブルはありませ
ん。全体チェックサムは `0xB1B0AFBA`（1588バイト）です。実シェーパでの結
合字（下接形・ksha・jna 含む）形成、ra+virama の形、母音記号の並べ替え・
分解／合成・配置、anusvara／visarga／nukta の扱い、virama + ZWJ／ZWNJ の
扱い、結合アクセントの配置、フォールバックと、ラスタライザでの見え方は未
検証です。

## syriac-letters.tsharp と outline-syriac.json

```sh
python3 truesharp.py examples/syriac-letters.tsharp \
  --outline-json examples/outline-syriac.json \
  -o syriac-letters.ttf
```

シリア文字 `ܐ`／`ܒ`／`ܕ`／`ܘ`／`ܤ`／`ܰ`／`݁`（alaph／beth／dalath／waw／
final semkath／pthaha above／qushshaya、字面名）の例です。輪郭は実演用多
角形で、シリア文字の字形ではありません。`ܐ` はカウンター付きの胴が2本の
脚で立ち上端1720、`ܒ` は細いカウンターとベースラインまで届く右縦棒（左部
は y = 280 止まり）で上端1560、`ܕ` は下端320で吊り下がり、`ܘ` は上バー・
右縦棒・下バー、`ܤ` は上バーとベースラインへの斜め画、`ܰ` は基部バーの上
の歯（y = 0〜620）と分離した上バー（y = 1260〜1560）、`݁` は3本の縦棒で
中央だけ y = −340 まで下り両側は y = 0 で終わります。送り幅は7種とも1200
（`ܤ` は幅760に対し lsb／rsb 200／240 と意図的に非対称、他は幅800に対し2
00／200）、`space` 512 です。母音点 `ܰ`・硬点 `݁` にも他と同じ1200を明示
しています。

- **結合形（初期形・中間形・末尾形・孤立形）の選択、lamadh-alaph 合字、
母音点・硬軟点の配置は行われません。** 7グリフは U+0710／U+0712／U+0715
／U+0718／U+0724／U+0730／U+0741 へ入るだけで、出力に GSUB／GPOS／GDEF
はないため、`ܒ` と `ܐ` を宣言しても結合した形は作られず、`ܠܐ`（lamadh-al
aph）も合字にならず、`ܒܰ`／`ܒܱ` の母音点（pthaha）の上下配置も、`ܒ݁`（qu
shshaya、硬点）／`ܒ݂`（rukkakha、軟点）の点の配置も、`ܕ݃` の2点（two ver
tical dots above）も1グリフへ合成されることはありません（実測）。右から
左への並べ替えもこの出力の仕事ではありません。シェーピングはテキストエン
ジン側の仕事で、未検証です。他の形は別々に入ります。`܀`（end of paragrap
h、U+0700）／`܁`（supralinear full stop、U+0701）／`܂`（sublinear full s
top、U+0702）／`܃`（supralinear colon、U+0703）／`܄`（sublinear colon、U
+0704）／`܅`（horizontal colon、U+0705）／`܆`（colon skewed left、U+0706
）／`܇`（colon skewed right、U+0707）／`܈`（supralinear colon skewed lef
t、U+0708）／`܉`（sublinear colon skewed right、U+0709）／`܊`（contracti
on、U+070A）／`܋`（Harklean obelus、U+070B）／`܌`（Harklean metobelus、U
+070C）／`܍`（Harklean asteriscus、U+070D）／`܏`（abbreviation mark、U+0
70F）／`ܐ`／`ܑ`（superscript alaph、U+0711）／`ܒ`／`ܓ`（gamal、U+0713）
／`ܔ`（gamal garshuni、U+0714）／`ܕ`／`ܖ`（dotless dalath rish、U+0716）
／`ܗ`（he、U+0717）／`ܘ`／`ܙ`（zain、U+0719）／`ܚ`（heth、U+071A）／`ܛ`
（teth、U+071B）／`ܜ`（teth garshuni、U+071C）／`ܝ`（yudh、U+071D）／`ܞ`
（yudh he、U+071E）／`ܟ`（kaph、U+071F）／`ܠ`（lamadh、U+0720）／`ܡ`（mi
m、U+0721）／`ܢ`（nun、U+0722）／`ܣ`（semkath、U+0723）／`ܤ`／`ܥ`（e、U+
0725）／`ܦ`（pe、U+0726）／`ܧ`（reversed pe、U+0727）／`ܨ`（sadhe、U+072
8）／`ܩ`（qaph、U+0729）／`ܪ`（rish、U+072A）／`ܫ`（shin、U+072B）／`ܬ`
（taw、U+072C）／`ܭ`（Persian bheth、U+072D）／`ܮ`（Persian ghamal、U+07
2E）／`ܯ`（Persian dhalath、U+072F）／`ܰ`／`ܱ`（pthaha below、U+0731）／
`ܲ`（pthaha dotted、U+0732）／`ܳ`（zqapha above、U+0733）／`ܴ`（zqapha b
elow、U+0734）／`ܵ`（zqapha dotted、U+0735）／`ܶ`（rbasa above、U+0736）
／`ܷ`（rbasa below、U+0737）／`ܸ`（dotted zlama horizontal、U+0738）／`ܹ
`（dotted zlama angular、U+0739）／`ܺ`（hbasa above、U+073A）／`ܻ`（hbas
a below、U+073B）／`ܼ`（hbasa-esasa dotted、U+073C）／`ܽ`（esasa above、
U+073D）／`ܾ`（esasa below、U+073E）／`ܿ`（rwaha、U+073F）／`݀`（feminin
e dot、U+0740）／`݁`／`݂`（rukkakha、U+0742）／`݃`（two vertical dots ab
ove、U+0743）／`݄`（two vertical dots below、U+0744）／`݅`（three dots a
bove、U+0745）／`݆`（three dots below、U+0746）／`݇`（oblique line above
、U+0747）／`݈`（oblique line below、U+0748）／`݉`（music、U+0749）／`݊`
（barrekh、U+074A）／`ݍ`（Sogdian zhain、U+074D）／`ݎ`（Sogdian khaph、U
+074E）／`ݏ`（Sogdian fe、U+074F） を並べて宣言するとそれぞれのコードポ
イントへ入ります（実測）。文字列をそのままグリフ名に書いても入らず、`ܒܐ`
／`ܒܒ`／`ܠܐ`／`ܒܰ`／`ܒܱ`／`ܒ݁`／`ܒ݂`／`ܕ݃`／`ܒ‍`／`ܒ‌ܒ`／`ܒ́`／`ܐܒ`／`ܒ܃
`／`ܒ܏`／`ܒ݀`／`ܗܘ`／`ܝܗ`／`ܒܺ`／`ܒܾ`／`ܫܰ`／`ܒ݅`／`ܐܰ`／`ܠܐܰ`／`ܒܰ݁` は
post 名 `_0712_0710`／`_0712_0712`／`_0720_0710`／`_0712_0730`／`_0712_0
731`／`_0712_0741`／`_0712_0742`／`_0715_0743`／`_0712_200D`／`_0712_200
C_0712`／`_0712_0301`／`_0710_0712`／`_0712_0703`／`_0712_070F`／`_0712_
0740`／`_0717_0718`／`_071D_0717`／`_0712_073A`／`_0712_073E`／`_072B_07
30`／`_0712_0745`／`_0710_0730`／`_0720_0710_0730`／`_0712_0730_0741`の
死にグリフです（実測）。部品は別々に入ります。`ܒܐ` を `ܒ` と `ܐ`、`ܠܐ`
を `ܠ`・`ܐ`、`ܒܰ` を `ܒ` と `ܰ`、`ܒ݁` を `ܒ` と `݁`、`ܕ݃` を `ܕ` と `݃`
の隣に宣言すると文字列名は死んだまま共存し、部品がそれぞれのコードポイン
トへ入ります（実測）。`ܝܗ` を `ܝ`・`ܗ`・`ܞ`（yudh he）の隣に宣言した場合
も同様に共存し、cmap には U+071D と U+0717 と U+071E だけが並びます（実
測）。

- **名前の罠は両方向です。** 文字・書体名 `syriacalaph`／`syriacbeth`／`
syriacdalath`／`syriacwaw`／`syriacfinalsemkath`／`syriacpthaha`／`syria
cqushshaya`／`alaph-syriac`／`syriac-alaph`／`alaph`／`syriac`／`syriacl
etteralaph`／`letteralaph`／`syriacpthahaabove`／`pthahaabove`／`pthaha`
／`qushshaya`／`rukkakha`／`seyame`／`garshuni`／`estrangelo`／`serto`／
`madnhaya`／`abbreviationmark`／`contraction`、裸の転写 `beth`／`gamal`
／`dalath`／`he`／`waw`／`zain`／`heth`／`teth`／`yudh`／`kaph`／`lamadh
`／`mim`／`nun`／`semkath`／`pe`／`sadhe`／`qaph`／`rish`／`shin`／`taw`
／`alef`／`bet`／`gimel`／`dalet`／`vav`／`zayin`／`het`／`tet`／`yod`／
`kaf`／`lamed`／`mem`／`samekh`／`ayin`／`peh`／`tsadi`／`qof`／`resh`／
`tav`、母音点・約物・結合形名 `zqapha`／`rbasa`／`zlama`／`hbasa`／`esas
a`／`rwaha`／`femininedot`／`supralinearfullstop`／`sublinearfullstop`／
`supralinearcolon`／`horizontalcolon`／`harkleanobelus`／`barrekh`／`mus
ic`／`finalsemkath`／`dotlessdalathrish`／`superscriptalaph`／`gamalgars
huni`／`tethgarshuni`／`yudhhe`／`reversedpe`／`persianbheth`／`sogdianz
hain`／`pthahabelow`／`pthahadotted`／`zqaphaabove`／`hbasaabove`／`esas
aabove`／`twodotsabove`／`threedotsabove`／`obliquelineabove`／`vowelpoi
nt`／`harddot`／`softdot`／`pluraldots`／`lamadhalaph`／`ligature`／`joi
ning`／`initial`／`medial`／`final`／`isolated`、数字・通貨・uni 名 `syr
iacdigitone`／`digitone`／`syriacone`／`rupee`／`rupees`／`paisa`／`cent
s`／`dollars`／`uni0710`／`u0710`／`uni0712`／`uni0715`／`uni0724`／`uni
0730`／`uni0741` は全て cmap に入らない死にグリフです（実測）。転写の例
外は `aleph` で、死なずに U+2135（ALEF SYMBOL）へ入ります。`alaph`／`ale
f` は入らないのに `aleph` だけ他所へ入ります（実測）。同様に `a`／`e`／`
i`／`o`／`u` は U+0061／U+0065／U+0069／U+006F／U+0075 へ入り（実測）、
大文字の `A`／`E`／`I`／`O`／`U` も ASCII の U+0041／U+0045／U+0049／U+0
04F／U+0055 へ入ります（実測）。行き先はシリア文字ではありません。`a` を
字面 `ܐ`、`A` を `ܐ`、`aleph` を `ܐ` の隣に宣言すると共存し、cmap には U
+0061 と U+0710、U+0041 と U+0710、U+2135 と U+0710 が並びます（実測）。
数字名 `zero`〜`nine` も U+0030〜U+0039 へ入ります。`period`／`comma`／`
hyphen`／`asterisk`／`bar`／`slash`／`bracketleft`／`bracketright`／`par
enleft`／`parenright`／`backslash`／`ellipsis`／`colon`／`question`／`ex
clam`／`quotedbl`／`quotesingle`／`semicolon` は U+002E／U+002C／U+002D
／U+002A／U+007C／U+002F／U+005B／U+005D／U+0028／U+0029／U+005C／U+2026
／U+003A／U+003F／U+0021／U+0022／U+0027／U+003B へ入ります（実測）。`pe
riod` と字面 `ܒ`、`zero` と字面 `܁` は共存して cmap に U+002E と U+0712
、U+0030 と U+0701 が並びます（実測）。通貨名も死なず他所へ入ります。`do
llar` は U+0024、`cent` は U+00A2、`sterling` は U+00A3、`Euro` は U+20A
C、`yen` は U+00A5 へ入ります（実測）。`dollar`／`cent` はどちらも字面 `
ܒ` と共存して cmap に U+0024 と U+0712、U+00A2 と U+0712 が並びます（実
測）。シリア文字のコードポイントへ入るのは字面だけで、post 名は `uni0710
`／`uni0712`／`uni0715`／`uni0718`／`uni0724`／`uni0730`／`uni0741` にな
ります（読み戻し実測）。つまり `uni0710` は字面 `ܐ` の行き先であって宣言
して届く名前ではなく、`glyph("uni0710")` と字面 `ܐ` の両宣言は post 名の
衝突で `TH050` です（実測）。死に名前 `syriacbeth`／`beth`／`alaph` は字
面 `ܒ`／`ܐ` の隣に警告なしで共存します（実測）。結合形の接尾辞付き字面 `
ܐ.alt`／`ܐ.init`／`ܒ.init`／`ܒ.medi`／`ܒ.fina`／`ܕ.alt`／`ܰ.alt`／`݁.alt
`／`ܤ.alt` も入らず post 名は `_0710.alt`／`_0710.init`／`_0712.init`／`
_0712.medi`／`_0712.fina`／`_0715.alt`／`_0730.alt`／`_0741.alt`／`_0724
.alt` です（実測）。`ܒ.init` は字面 `ܒ` と共存します（実測）。同じ字面の
二重宣言は `TH050` です（実測）。

- **ブロックの残りも字面で入ります。** シリア文字ブロック U+0700〜U+074F
の80件全て（未割り当ての U+070E／U+074B／U+074C も含む）は `uniXXXX` の
post 名で入ります（U+0700〜U+072F、U+0730〜U+074F の2回に分けて実測）。
送り幅はコードポイントから自動では付きません。`ܐ`／`ܒ`／`ܕ`／`ܘ`／`ܤ`／`
ܰ`／`݁` を `metrics` なしで幅800・lsb 150 の輪郭で宣言すると全て送り幅11
00です（実測）。母音点・硬点だからといって送り幅0が自動で付くことはなく
、変えるなら `metrics` に明示する必要があります。この例では `ܰ`／`݁` に
も他と同じ1200を明示しています。結合の制御に使う U+200B（ZWSP）／U+200C
（ZWNJ）／U+200D（ZWJ）は字面で入りますが `zwsp`／`zwnj`／`zwj` は入りま
せん（実測）。

- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と `ulCodePageRange` 0
／0 について、分離実測では `ܐ` 単独でどちらも0（`ܒ`・`ܕ`・`ܘ`・`ܤ`・`ܰ`
・`݁` 単独でも0／0、`aleph` 単独でも0／0）、`space` 単独で範囲ビット 0x1
、ラテン `A`／`a` 単独で 0x1 とコードページ 0x20000001 です（実測）。範
囲ビットは `space` 由来です。シリア文字のコードページビットは立ちません
。

- **`metrics` 省略は非対称な `ܤ` だけずれます。** 全て省略しても警告なし
で生成され、他の送り幅は再現されますが、非対称な `ܤ`（lsb／rsb 200／240
）だけ送り幅が1200から1160へ落ちます（実測）。`ܤ` の送り幅4096は `TH202`
、700は `TH201`＋`TH202` で生成はされます（実測）。

- **アンカーは文字体系でなく形に合わせます。** `Baseline` は `ܐ`／`ܒ`／`
ܘ`／`ܤ`／`ܰ`／`݁` で受け付けられ（6種とも `Contour[0].Extremes.Bottom`
の代替可。左部が y = 280 止まりの `ܒ` でも右縦棒が y = 0 に届くため可、
中央が −340 まで下りる `݁` でも両側の縦棒が y = 0 で終わるため可）、下端
320で吊り下がる `ܕ` では `TH004` です（実測）。`CapHeight` は上端1720が
`head.yMax` になる `ܐ` だけ受け付け（`Contour[0].Extremes.Top` の代替可
）、上端1560の他は `TH004` で、`sCapHeight` は0のままです。`XHeight`／`D
escender` は7種全て `TH004` です（`Descender` は −340 の `݁` でも）。`Ho
rizontalBar.Middle` は `ܤ`／`݁` で可（`Contour[0].Extremes.Bottom` の代
替可）で、`ܐ`／`ܒ`／`ܕ` は `TH068`、`ܘ`／`ܰ` は `TH004`、`VerticalPair.L
eftmost` は7種全てで可で `Contour[0].Extremes.Left` の代替にもなります（
実測）。例では全輪郭を `Extremes` の Left／Bottom／Top で拘束して扱いを
揃えています。

読み戻して確認した値: グリフ順は `['.notdef', 'uni0710', 'uni0712', 'uni
0715', 'uni0718', 'uni0724', 'uni0730', 'uni0741', 'space']`、cmap は Fo
rmat 4／12 とも U+0020 とシリア7件の8件、外接矩形は `ܐ`(200, 0, 1000, 17
20)、`ܒ` (200, 0, 1000, 1560)、`ܕ` (200, 320, 1000, 1560)、`ܘ` (200, 0,
1000, 1560)、`ܤ` (200, 0, 960, 1560)、`ܰ` (200, 0, 1000, 1560)、`݁` (200
, −340, 1000, 1560)、命令長はグリフ順に26／26／14／14／14／26／14バイト
、`hmtx` は7グリフとも (1200, 200)、`space` (512, 0) です。`head` 矩形は
(100, −340, 1000, 1720)（xMin は `.notdef`、yMin は `݁`、xMax は幅1000の
グリフ、yMax は `ܐ`由来）、`hhea` の ascent／descent 1720／−340、`advanc
eWidthMax` 1200、`OS/2` の `sTypoAscender`／`sTypoDescender` 1720／−340
、`usWinAscent`／`usWinDescent` 1720／340で、`sxHeight` と `sCapHeight`
はどちらも0です。出力に GSUB／GPOS／GDEF／COLR／CPAL テーブルはありませ
ん。全体チェックサムは `0xB1B0AFBA`（1612バイト）です。実シェーパでの結
合形（初期形・中間形・末尾形・孤立形）の選択、lamadh-alaph 合字、母音点
・硬軟点・2点の配置、ZWJ／ZWNJ による結合の制御、右から左への並べ替え、
結合アクセントの配置、フォールバックと、ラスタライザでの見え方は未検証で
す。

## thaana-letters.tsharp と outline-thaana.json

```sh
python3 truesharp.py examples/thaana-letters.tsharp \
  --outline-json examples/outline-thaana.json \
  -o thaana-letters.ttf
```

ター�ナ文字 `ހ`／`ށ`／`ނ`／`ބ`／`ަ`／`ި`／`ް`（haa／shaviyani／noonu／baa／a
bafili／ibifili／sukun、字面名）の例です。輪郭は実演用多角形で、ター�ナ文字
の字形ではありません。`ހ` はカウンター付きの胴が2本の脚で立ち上端1720、`ށ` 
は細いカウンターとベースラインまで届く右縦棒（左部は y = 300 止まり）で上端1
560、`ނ` は下端320で吊り下がり、`ބ` は上バーとベースラインへの斜め画、`ަ` は
基部バーの上の歯（y = 0〜600）と分離した上バー（y = 1240〜1560）、`ި` は上バ
ー・右縦棒・下バー、`ް` は3本の縦棒で中央だけ y = −340 まで下り両側は y = 0 
で終わります。送り幅は7種とも1200（`ބ` は幅760に対し lsb／rsb 200／240 と意
図的に非対称、他は幅800に対し200／200）、`space` 512 です。fili `ަ`／`ި`・su
kun `ް` にも他と同じ1200を明示しています。

- **母音記号（fili）の上下配置、sukun の配置、alifu を母音の担い手にする合成
、結合・合字のシェーピングは行われません。** 7グリフは U+0780／U+0781／U+078
2／U+0784／U+07A6／U+07A8／U+07B0 へ入るだけで、出力に GSUB／GPOS／GDEF はな
いため、`ހަ`／`ހި` の fili が子音の上・下へ配置されたり1グリフへ合成されたり
することはなく、`ހް` も母音なしの形へ変換されず、alifu＋fili の列（`އަ` 等）
も合字になりません（実測）。右から左への並べ替えもこの出力の仕事ではありませ
ん。シェーピングはテキストエンジン側の仕事で、未検証です。他の文字・fili は
別々に入ります。`ހ`／`ށ`／`ނ`／`ރ`（raa、U+0783）／`ބ`／`ޅ`（lhaviyani、U+07
85）／`ކ`（kaafu、U+0786）／`އ`（alifu、U+0787）／`ވ`（vaavu、U+0788）／`މ`
（meemu、U+0789）／`ފ`（faafu、U+078A）／`ދ`（dhaalu、U+078B）／`ތ`（thaa、U
+078C）／`ލ`（laamu、U+078D）／`ގ`（gaafu、U+078E）／`ޏ`（gnaviyani、U+078F
）／`ސ`（seenu、U+0790）／`ޑ`（daviyani、U+0791）／`ޒ`（zaviyani、U+0792）／
`ޓ`（taviyani、U+0793）／`ޔ`（yaa、U+0794）／`ޕ`（paviyani、U+0795）／`ޖ`（j
aviyani、U+0796）／`ޗ`（chaviyani、U+0797）／`ޘ`（ttaa、U+0798）／`ޙ`（hhaa
、U+0799）／`ޚ`（khaa、U+079A）／`ޛ`（thaalu、U+079B）／`ޜ`（zaa、U+079C）／
`ޝ`（sheenu、U+079D）／`ޞ`（saadhu、U+079E）／`ޟ`（daadhu、U+079F）／`ޠ`（to
、U+07A0）／`ޡ`（zo、U+07A1）／`ޢ`（ainu、U+07A2）／`ޣ`（ghainu、U+07A3）／`
ޤ`（qaafu、U+07A4）／`ޥ`（waavu、U+07A5）／`ަ`／`ާ`（aabaafili、U+07A7）／`ި
`／`ީ`（eebeefili、U+07A9）／`ު`（ubufili、U+07AA）／`ޫ`（ooboofili、U+07AB
）／`ެ`（ebefili、U+07AC）／`ޭ`（eybeyfili、U+07AD）／`ޮ`（obofili、U+07AE）
／`ޯ`（oaboafili、U+07AF）／`ް`／`ޱ`（naa、U+07B1） を並べて宣言するとそれぞ
れのコードポイントへ入ります（実測）。文字列をそのままグリフ名に書いても入ら
ず、`ހަ`／`ހި`／`ހް`／`ހހ`／`އަ`／`އި`／`އެް`／`ން`／`ނަ`／`ބަ`／`ށި`／`ދިވެ
ހި`／`ތާނަ`／`ހ‍`／`ހ‌ހ`／`ހ́`／`ަހ`／`ހަް`／`ހާ`／`ހު`／`ހެ`／`ންނ`／`ހްހ`／
`އް` は post 名 `_0780_07A6`／`_0780_07A8`／`_0780_07B0`／`_0780_0780`／`_07
87_07A6`／`_0787_07A8`／`_0787_07AC_07B0`／`_0782_07B0`／`_0782_07A6`／`_078
4_07A6`／`_0781_07A8`／`_078B_07A8_0788_07AC_0780_07A8`／`_078C_07A7_0782_07
A6`／`_0780_200D`／`_0780_200C_0780`／`_0780_0301`／`_07A6_0780`／`_0780_07A
6_07B0`／`_0780_07A7`／`_0780_07AA`／`_0780_07AC`／`_0782_07B0_0782`／`_0780
_07B0_0780`／`_0787_07B0` の死にグリフです（実測）。部品は別々に入ります。`ހ
ަ` を `ހ` と `ަ`、`ހި` を `ހ` と `ި`、`ހް` を `ހ` と `ް`、`އަ` を `އ`・`ަ`、
`ން` を `ނ` と `ް`、`ހ‍` を `ހ` と ZWJ の隣に宣言すると文字列名は死んだまま
共存し、部品がそれぞれのコードポイントへ入ります（実測）。`ތާނަ` を `ތ`・`ާ`
・`ނ`・`ަ` の隣に宣言した場合も同様に共存し、cmap には U+078C と U+07A7 と U
+0782 と U+07A6 だけが並びます（実測）。

- **名前の罠は両方向です。** 文字・書体名 `thaanahaa`／`thaanashaviyani`／`t
haanaabafili`／`thaanasukun`／`haa-thaana`／`thaana-haa`／`haa`／`thaana`／`
dhivehi`／`maldivian`／`maldives`／`rufiyaa`／`laari`／`fili`、fili・sukun・
シェーピング名 `abafili`／`aabaafili`／`ibifili`／`eebeefili`／`ubufili`／`o
oboofili`／`ebefili`／`eybeyfili`／`obofili`／`oaboafili`／`sukun`／`vowelma
rk`／`prenasal`／`gemination`／`ligature`／`joining`／`initial`／`medial`／`
final`／`isolated`／`rtl`／`righttoleft`、裸の転写 `shaviyani`／`noonu`／`ra
a`／`baa`／`lhaviyani`／`kaafu`／`alifu`／`vaavu`／`meemu`／`faafu`／`dhaalu
`／`thaa`／`laamu`／`gaafu`／`gnaviyani`／`seenu`／`daviyani`／`zaviyani`／`
taviyani`／`yaa`／`paviyani`／`javiyani`／`chaviyani`／`ttaa`／`hhaa`／`khaa
`／`thaalu`／`zaa`／`sheenu`／`saadhu`／`daadhu`／`to`／`zo`／`ainu`／`ghain
u`／`qaafu`／`waavu`／`naa`、短い転写 `ha`／`sha`／`no`／`ra`／`ba`／`lha`／
`kaa`／`ali`／`vaa`／`mee`／`faa`／`dhaa`／`laa`／`gaa`／`gna`／`see`／`da`
／`za`／`ta`／`pa`／`ja`／`cha`／`tta`／`hha`／`kha`／`shee`／`saa`／`daa`／
`ai`／`ghai`／`qaa`／`waa`／`na`、数字・通貨・uni 名 `thaanadigitone`／`digi
tone`／`thaanaone`／`rupee`／`rupees`／`paisa`／`cents`／`dollars`／`uni0780
`／`u0780`／`uni0781`／`uni0782`／`uni0784`／`uni07A6`／`uni07A8`／`uni07B0`
 は全て cmap に入らない死にグリフです（実測）。一方 `a`／`e`／`i`／`o`／`u` 
は U+0061／U+0065／U+0069／U+006F／U+0075 へ入り（実測）、大文字の `A`／`E`
／`I`／`O`／`U` も ASCII の U+0041／U+0045／U+0049／U+004F／U+0055 へ入りま
す（実測）。行き先はター�ナ文字ではありません。`a` を字面 `ހ`、`A` を `ހ`、`
alpha` を `ހ` の隣に宣言すると共存し、cmap には U+0061 と U+0780、U+0041 と 
U+0780、U+03B1 と U+0780 が並びます（実測）。ギリシャ名 `alpha`／`nu`／`pi`
／`omega` は U+03B1／U+03BD／U+03C0／U+03C9 へ入り、`mu` は U+00B5（MICRO SI
GN）、`aleph` は U+2135（ALEF SYMBOL）へ入ります（実測）。`mu` と字面 `ަ` は
共存して cmap に U+00B5 と U+07A6 が並びます（実測）。数字名 `zero`〜`nine` 
も U+0030〜U+0039 へ入ります。`period`／`comma`／`hyphen`／`asterisk`／`bar`
／`slash`／`bracketleft`／`bracketright`／`parenleft`／`parenright`／`backsl
ash`／`ellipsis`／`colon`／`question`／`exclam`／`quotedbl`／`quotesingle`／
`semicolon` は U+002E／U+002C／U+002D／U+002A／U+007C／U+002F／U+005B／U+005
D／U+0028／U+0029／U+005C／U+2026／U+003A／U+003F／U+0021／U+0022／U+0027／U
+003B へ入ります（実測）。`period` と字面 `ށ`、`zero` と字面 `އ` は共存して 
cmap に U+002E と U+0781、U+0030 と U+0787 が並びます（実測）。通貨名も死な
ず他所へ入ります。`dollar` は U+0024、`cent` は U+00A2、`sterling` は U+00A3
、`Euro` は U+20AC、`yen` は U+00A5 へ入ります（実測）。`dollar`／`cent` は
どちらも字面 `ށ` と共存して cmap に U+0024 と U+0781、U+00A2 と U+0781 が並
びます（実測）。ター�ナ文字のコードポイントへ入るのは字面だけで、post 名は `
uni0780`／`uni0781`／`uni0782`／`uni0784`／`uni07A6`／`uni07A8`／`uni07B0` 
になります（読み戻し実測）。つまり `uni0780` は字面 `ހ` の行き先であって宣言
して届く名前ではなく、`glyph("uni0780")` と字面 `ހ` の両宣言は post 名の衝突
で `TH050` です（実測）。死に名前 `thaanahaa`／`haa`／`abafili` は字面 `ހ`／
`ަ` の隣に警告なしで共存します（実測）。結合形の接尾辞付き字面 `ހ.alt`／`ހ.i
nit`／`ށ.init`／`ށ.medi`／`ށ.fina`／`ނ.alt`／`ަ.alt`／`ް.alt`／`ބ.alt` も入
らず post 名は `_0780.alt`／`_0780.init`／`_0781.init`／`_0781.medi`／`_0781
.fina`／`_0782.alt`／`_07A6.alt`／`_07B0.alt`／`_0784.alt` です（実測）。`ށ.
init` は字面 `ށ` と共存します（実測）。同じ字面の二重宣言は `TH050` です（実
測）。

- **ブロックの残りも字面で入ります。** ター�ナ文字ブロック U+0780〜U+07BF の
64件全て（未割り当ての U+07B2〜U+07BF も含む）は `uniXXXX` の post 名で入り
ます（U+0780〜U+079F、U+07A0〜U+07BF の2回に分けて実測）。送り幅はコードポイ
ントから自動では付きません。`ހ`／`ށ`／`ނ`／`ބ`／`ަ`／`ި`／`ް` を `metrics` 
なしで幅800・lsb 150 の輪郭で宣言すると全て送り幅1100です（実測）。fili・suk
un だからといって送り幅0が自動で付くことはなく、変えるなら `metrics` に明示
する必要があります。この例では `ަ`／`ި`／`ް` にも他と同じ1200を明示していま
す。結合の制御に使う U+200B（ZWSP）／U+200C（ZWNJ）／U+200D（ZWJ）は字面で入
りますが `zwsp`／`zwnj`／`zwj` は入りません（実測）。

- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と `ulCodePageRange` 0／0 
について、分離実測では `ހ` 単独でどちらも0（`ށ`・`ނ`・`ބ`・`ަ`・`ި`・`ް` 単
独でも0／0、`alpha` 単独でも0／0）、`space` 単独で範囲ビット 0x1、ラテン `A`
／`a` 単独で 0x1 とコードページ 0x20000001 です（実測）。範囲ビットは `space
` 由来です。ター�ナ文字のコードページビットは立ちません。

- **`metrics` 省略は非対称な `ބ` だけずれます。** 全て省略しても警告なしで生
成され、他の送り幅は再現されますが、非対称な `ބ`（lsb／rsb 200／240）だけ送
り幅が1200から1160へ落ちます（実測）。`ބ` の送り幅4096は `TH202`、700は `TH2
01`＋`TH202` で生成はされます（実測）。

- **アンカーは文字体系でなく形に合わせます。** `Baseline` は `ހ`／`ށ`／`ބ`／
`ަ`／`ި`／`ް` で受け付けられ（6種とも `Contour[0].Extremes.Bottom` の代替可
。左部が y = 300 止まりの `ށ` でも右縦棒が y = 0 に届くため可、中央が −340 
まで下りる `ް` でも両側の縦棒が y = 0 で終わるため可）、下端320で吊り下がる 
`ނ` では `TH004` です（実測）。`CapHeight` は上端1720が `head.yMax` になる `
ހ` だけ受け付け（`Contour[0].Extremes.Top` の代替可）、上端1560の他は `TH004
` で、`sCapHeight` は0のままです。`XHeight`／`Descender` は7種全て `TH004` 
です（`Descender` は −340 の `ް` でも）。`HorizontalBar.Middle` は `ބ`／`ް` 
で可（`Contour[0].Extremes.Bottom` の代替可）で、`ހ`／`ށ`／`ނ` は `TH068`、`
ަ`／`ި` は `TH004`、`VerticalPair.Leftmost` は7種全てで可で `Contour[0].Extr
emes.Left` の代替にもなります（実測）。例では全輪郭を `Extremes` の Left／Bo
ttom／Top で拘束して扱いを揃えています。

読み戻して確認した値: グリフ順は `['.notdef', 'uni0780', 'uni0781', 'uni0782
', 'uni0784', 'uni07A6', 'uni07A8', 'uni07B0', 'space']`、cmap は Format 4／
12 とも U+0020 とター�ナ7件の8件、外接矩形は `ހ`(200, 0, 1000, 1720)、`ށ` (2
00, 0, 1000, 1560)、`ނ` (200, 320, 1000, 1560)、`ބ` (200, 0, 960, 1560)、`ަ`
 (200, 0, 1000, 1560)、`ި` (200, 0, 1000, 1560)、`ް` (200, −340, 1000, 1560)
、命令長はグリフ順に26／26／14／14／26／14／14バイト、`hmtx` は7グリフとも (
1200, 200)、`space` (512, 0) です。`head` 矩形は (100, −340, 1000, 1720)（xM
in は `.notdef`、yMin は `ް`、xMax は幅1000のグリフ、yMax は `ހ` 由来）、`hh
ea` の ascent／descent 1720／−340、`advanceWidthMax` 1200、`OS/2` の `sTypoA
scender`／`sTypoDescender` 1720／−340、`usWinAscent`／`usWinDescent` 1720／3
40で、`sxHeight` と `sCapHeight` はどちらも0です。出力に GSUB／GPOS／GDEF／C
OLR／CPAL テーブルはありません。全体チェックサムは `0xB1B0AFBA`（1572バイト
）です。実シェーパでの fili の上下配置、sukun の配置、alifu を母音の担い手に
する合成、結合・合字のシェーピング、ZWJ／ZWNJ による制御、右から左への並べ替
え、結合アクセントの配置、フォールバックと、ラスタライザでの見え方は未検証で
す。

## nko-letters.tsharp と outline-nko.json

```sh
python3 truesharp.py examples/nko-letters.tsharp \
  --outline-json examples/outline-nko.json \
  -o nko-letters.ttf
```

ンンコ文字
`ߊ`／`ߓ`／`ߞ`／`ߟ`／`߫`／`߲`／`ߴ`（letter
a／ba／ka／la／combining short high
tone／combining nasalization mark／high
tone apostrophe、字面名）の例です。輪郭は実演用多角形で、ンン
コ文字の字形ではありません。`ߊ`
はカウンター付きの胴が2本の脚で立ち上端1720、`ߓ`
は細いカウンターとベースラインまで届く右縦棒（左部は y = 300
止まり）で上端1560、`ߞ` は下端320で吊り下がり、`ߟ`
は上バーとベースラインへの斜め画、`߫` は基部バーの上の歯（y =
0〜600）と分離した上バー（y = 1240〜1560）、`߲`
は上バー・右縦棒・下バー、`ߴ` は3本の縦棒で中央だけ y = −340
まで下り両側は y = 0 で終わります。送り幅は7種とも1200（`ߟ`
は幅760に対し lsb／rsb 200／240
と意図的に非対称、他は幅800に対し200／200）、`space` 512
です。結合声調記号 `߫`・鼻音化記号 `߲`・声調アポストロフィ `ߴ`
にも他と同じ1200を明示しています。

- **結合形の選択、声調記号・鼻音化記号の配置、合字のシェーピングは行われ
ません。** 7グリフは U+07CA／U+07D3／U+07DE／U+07
DF／U+07EB／U+07F2／U+07F4 へ入るだけで、出力に
GSUB／GPOS／GDEF はないため、`ߓߊ`／`ߓߞ`
の文字が前後とつながる形へ選ばれたり、`ߊ߫` の声調記号や `ߊ߲` の鼻
音化記号が基字の上・下へ配置されたり1グリフへ合成されたりすることはなく、`
ߊߴ` の声調アポストロフィも合字になりません（実測）。右から左への並べ替え
もこの出力の仕事ではありません。シェーピングはテキストエンジン側の仕事で、未
検証です。他の文字・記号は別々に入ります。`߀`（digit
zero、U+07C0）／`߁`（digit
one、U+07C1）／`߂`（digit
two、U+07C2）／`߃`（digit
three、U+07C3）／`߄`（digit
four、U+07C4）／`߅`（digit
five、U+07C5）／`߆`（digit
six、U+07C6）／`߇`（digit
seven、U+07C7）／`߈`（digit
eight、U+07C8）／`߉`（digit
nine、U+07C9）／`ߊ`／`ߋ`（letter
ee、U+07CB）／`ߌ`（letter
i、U+07CC）／`ߍ`（letter
e、U+07CD）／`ߎ`（letter
u、U+07CE）／`ߏ`（letter
oo、U+07CF）／`ߐ`（letter
o、U+07D0）／`ߑ`（letter
dagbasinna、U+07D1）／`ߒ`（letter
n、U+07D2）／`ߓ`／`ߔ`（letter
pa、U+07D4）／`ߕ`（letter
ta、U+07D5）／`ߖ`（letter
ja、U+07D6）／`ߗ`（letter
cha、U+07D7）／`ߘ`（letter
da、U+07D8）／`ߙ`（letter
ra、U+07D9）／`ߚ`（letter
rra、U+07DA）／`ߛ`（letter
sa、U+07DB）／`ߜ`（letter
gba、U+07DC）／`ߝ`（letter
fa、U+07DD）／`ߞ`／`ߟ`／`ߠ`（letter na
woloso、U+07E0）／`ߡ`（letter
ma、U+07E1）／`ߢ`（letter
nya、U+07E2）／`ߣ`（letter
na、U+07E3）／`ߤ`（letter
ha、U+07E4）／`ߥ`（letter
wa、U+07E5）／`ߦ`（letter
ya、U+07E6）／`ߧ`（letter nya
woloso、U+07E7）／`ߨ`（letter jona
ja、U+07E8）／`ߩ`（letter jona
cha、U+07E9）／`ߪ`（letter jona
ra、U+07EA）／`߫`／`߬`（combining short low
tone、U+07EC）／`߭`（combining short
rising tone、U+07ED）／`߮`（combining long
descending tone、U+07EE）／`߯`（combining
long high tone、U+07EF）／`߰`（combining
long low tone、U+07F0）／`߱`（combining
long rising
tone、U+07F1）／`߲`／`߳`（combining double
dot above、U+07F3）／`ߴ`／`ߵ`（low tone
apostrophe、U+07F5）／`߶`（symbol oo
dennen、U+07F6）／`߷`（symbol gbakurunen、U
+07F7）／`߸`（comma、U+07F8）／`߹`（exclamati
on mark、U+07F9）／`ߺ`（lajanyalan、U+07FA）
／`߽`（dantayalan、U+07FD）／`߾`（dorome
sign、U+07FE）／`߿`（taman sign、U+07FF） を並
べて宣言するとそれぞれのコードポイントへ入ります（実測）。文字列をそのままグ
リフ名に書いても入らず、`ߊ߫`／`ߊ߲`／`ߓߊ`／`ߓߞ`／`ߞߟ`／`
ߊߊ`／`ߊߴ`／`ߊߵ`／`ߊߺ`／`ߊ߽`／`ߒߞߐ`／`ߓ߫ߟߌ`／`
ߊ‍`／`ߓ‌ߓ`／`ߊ́`／`߫ߊ`／`ߊ߲߫`／`ߊ߬`／`ߊ߳`／`ߞ
߫ߞ`／`߁߂`／`ߊ߸`／`ߊ߹`／`߾߿` は post 名 `_07C
A_07EB`／`_07CA_07F2`／`_07D3_07CA`／`_07
D3_07DE`／`_07DE_07DF`／`_07CA_07CA`／`_0
7CA_07F4`／`_07CA_07F5`／`_07CA_07FA`／`_
07CA_07FD`／`_07D2_07DE_07D0`／`_07D3_07
EB_07DF_07CC`／`_07CA_200D`／`_07D3_200C
_07D3`／`_07CA_0301`／`_07EB_07CA`／`_07C
A_07EB_07F2`／`_07CA_07EC`／`_07CA_07F3`
／`_07DE_07EB_07DE`／`_07C1_07C2`／`_07CA
_07F8`／`_07CA_07F9`／`_07FE_07FF`
の死にグリフです（実測）。部品は別々に入ります。`ߊ߫` を `ߊ` と
`߫`、`ߊ߲` を `ߊ` と `߲`、`ߓߊ` を `ߓ` と
`ߊ`、`ߓߞ` を `ߓ` と `ߞ`、`ߊߴ` を `ߊ` と
`ߴ`、`ߊ‍` を `ߊ` と ZWJ の隣に宣言すると文字列名は死んだま
ま共存し、部品がそれぞれのコードポイントへ入ります（実測）。`ߒߞߐ` を
`ߒ`・`ߞ`・`ߐ` の隣に宣言した場合も同様に共存し、cmap には
U+07D2 と U+07DE と U+07D0 だけが並びます（実測）。

- **名前の罠は両方向です。** 文字・書体名 `nkoa`／`nkoee
`／`nkoi`／`nkoe`／`nkou`／`nkooo`／`nkoo`／
`nkoba`／`nkoka`／`nkola`／`nko-a`／`a-nko
`／`nko`／`maninka`／`manding`／`mandingo`
／`bambara`／`dyula`／`guinea`／`mali`、声調・
鼻音化・シェーピング名 `shorthightone`／`shortlowt
one`／`shortrisingtone`／`longdescending
tone`／`longhightone`／`longlowtone`／`lo
ngrisingtone`／`nasalization`／`nasalisa
tion`／`nasalizationmark`／`doubledotabo
ve`／`hightoneapostrophe`／`lowtoneapost
rophe`／`lajanyalan`／`dantayalan`／`oode
nnen`／`gbakurunen`／`joining`／`initial`
／`medial`／`final`／`isolated`／`cursive`
／`ligature`／`rtl`／`righttoleft`／`vowel
mark`／`tonemark`／`lengthmark`／`tone`／`
high`／`low`／`rising`／`descending`／`apo
strophe`、裸の転写 `ee`／`oo`／`dagbasinna`／`
ba`／`pa`／`ta`／`ja`／`cha`／`da`／`ra`／`rr
a`／`sa`／`gba`／`fa`／`ka`／`la`／`nawoloso
`／`ma`／`nya`／`na`／`ha`／`wa`／`ya`／`nyaw
oloso`／`jonaja`／`jonacha`／`jonara`、数字・
通貨・uni 名 `nkodigitone`／`digitone`／`nko
one`／`dorome`／`taman`／`francs`／`cfa`／`
cents`／`dollars`／`uni07CA`／`u07CA`／`un
i07D3`／`uni07DE`／`uni07DF`／`uni07EB`／`
uni07F2`／`uni07F4` は全て cmap
に入らない死にグリフです（実測）。一方
`a`／`e`／`i`／`o`／`u` は
U+0061／U+0065／U+0069／U+006F／U+0075
へ入り（実測）、大文字の `A`／`E`／`I`／`O`／`U` も
ASCII の
U+0041／U+0045／U+0049／U+004F／U+0055
へ入ります（実測）。`n`／`N` も U+006E／U+004E
へ入ります。行き先はンンコ文字ではありません。`a` を字面 `ߊ`、`A`
を `ߊ`、`n` を `ߒ`、`alpha` を `ߊ`
の隣に宣言すると共存し、cmap には U+0061 と
U+07CA、U+0041 と U+07CA、U+006E と
U+07D2、U+03B1 と U+07CA が並びます（実測）。ギリシャ名
`alpha`／`nu`／`pi`／`omega` は
U+03B1／U+03BD／U+03C0／U+03C9 へ入り、`mu` は
U+00B5（MICRO SIGN）、`aleph` は
U+2135（ALEF SYMBOL）へ入ります（実測）。`mu` と字面
`߫` は共存して cmap に U+00B5 と U+07EB
が並びます（実測）。数字名 `zero`〜`nine` も
U+0030〜U+0039 へ入ります。`period`／`comma`／`
hyphen`／`asterisk`／`bar`／`slash`／`brac
ketleft`／`bracketright`／`parenleft`／`p
arenright`／`backslash`／`ellipsis`／`col
on`／`question`／`exclam`／`quotedbl`／`qu
otesingle`／`quoteleft`／`quoteright`／`s
emicolon` は U+002E／U+002C／U+002D／U+002
A／U+007C／U+002F／U+005B／U+005D／U+0028／U
+0029／U+005C／U+2026／U+003A／U+003F／U+00
21／U+0022／U+0027／U+2018／U+2019／U+003B 
へ入ります（実測）。ンンコ文字の読点・感嘆符の行き先ではありません。`com
ma` と字面 `߸`、`exclam` と字面 `߹`、`period`
と字面 `ߓ`、`zero` と字面 `߁` は共存して cmap に
U+002C と U+07F8、U+0021 と U+07F9、U+002E
と U+07D3、U+0030 と U+07C1
が並びます（実測）。通貨名も死なず他所へ入ります。`dollar` は
U+0024、`cent` は U+00A2、`sterling` は
U+00A3、`Euro` は U+20AC、`yen` は
U+00A5、`franc` は U+20A3（FRENCH FRANC
SIGN）へ入ります（実測）。`franc` と字面 `߾`（dorome
sign）、`dollar`／`cent` と字面 `ߓ` は共存して
cmap に U+20A3 と U+07FE、U+0024 と
U+07D3、U+00A2 と U+07D3
が並びます（実測）。ンンコ文字のコードポイントへ入るのは字面だけで、post
名は `uni07CA`／`uni07D3`／`uni07DE`／`uni0
7DF`／`uni07EB`／`uni07F2`／`uni07F4`
になります（読み戻し実測）。つまり `uni07CA` は字面 `ߊ` の行
き先であって宣言して届く名前ではなく、`glyph("uni07CA")`
と字面 `ߊ` の両宣言は post 名の衝突で `TH050`
です（実測）。死に名前
`nkoa`／`ba`／`shorthightone` は字面
`ߊ`／`ߓ`／`߫`
の隣に警告なしで共存します（実測）。結合形の接尾辞付き字面 `ߊ.alt`／
`ߊ.init`／`ߓ.init`／`ߓ.medi`／`ߓ.fina`／`ߞ
.alt`／`߫.alt`／`ߴ.alt`／`ߟ.alt` も入らず
post 名は `_07CA.alt`／`_07CA.init`／`_07D
3.init`／`_07D3.medi`／`_07D3.fina`／`_07
DE.alt`／`_07EB.alt`／`_07F4.alt`／`_07DF
.alt` です（実測）。`ߓ.init` は字面 `ߓ`
と共存します（実測）。同じ字面の二重宣言は `TH050` です（実測）。

- **ブロックの残りも字面で入ります。** ンンコ文字ブロック
U+07C0〜U+07FF の64件全て（未割り当ての
U+07FB／U+07FC も含む）は `uniXXXX` の post
名で入ります（U+07C0〜U+07DF、U+07E0〜U+07FF の2回
に分けて実測）。送り幅はコードポイントから自動では付きません。`ߊ`／`ߓ`
／`ߞ`／`ߟ`／`߫`／`߲`／`ߴ` を `metrics`
なしで幅800・lsb 150 の輪郭で宣言すると全て送り幅1100です（実
測）。結合声調記号・鼻音化記号だからといって送り幅0が自動で付くことはなく、
変えるなら `metrics` に明示する必要があります。この例では
`߫`／`߲`／`ߴ`
にも他と同じ1200を明示しています。結合の制御に使う U+200B（ZWS
P）／U+200C（ZWNJ）／U+200D（ZWJ）は字面で入りますが
`zwsp`／`zwnj`／`zwj` は入りません（実測）。

- `OS/2` の `ulUnicodeRange`
0x00000001／0／0／0 と `ulCodePageRange`
0／0 について、分離実測では `ߊ`
単独でどちらも0（`ߓ`・`ߞ`・`ߟ`・`߫`・`߲`・`ߴ`
単独でも0／0、`alpha` 単独でも0／0）、`space`
単独で範囲ビット 0x1、ラテン `A`／`a` 単独で 0x1
とコードページ 0x20000001 です（実測）。範囲ビットは
`space` 由来です。ンンコ文字のコードページビットは立ちません。

- **`metrics` 省略は非対称な `ߟ` だけずれます。**
全て省略しても警告なしで生成され、他の送り幅は再現されますが、非対称な
`ߟ`（lsb／rsb
200／240）だけ送り幅が1200から1160へ落ちます（実測）。`ߟ`
の送り幅4096は `TH202`、700は `TH201`＋`TH202`
で生成はされます（実測）。

- **アンカーは文字体系でなく形に合わせます。** `Baseline`
は `ߊ`／`ߓ`／`ߟ`／`߫`／`߲`／`ߴ` で受け付けられ（6種とも
`Contour[0].Extremes.Bottom` の代替可。左部が
y = 300 止まりの `ߓ` でも右縦棒が y = 0
に届くため可、中央が −340 まで下りる `ߴ` でも両側の縦棒が y =
0 で終わるため可）、下端320で吊り下がる `ߞ` では `TH004`
です（実測）。`CapHeight` は上端1720が
`head.yMax` になる `ߊ`
だけ受け付け（`Contour[0].Extremes.Top`
の代替可）、上端1560の他は `TH004` で、`sCapHeight`
は0のままです。`XHeight`／`Descender` は7種全て
`TH004` です（`Descender` は −340 の `ߴ`
でも）。`HorizontalBar.Middle` は `ߟ`／`ߴ`
で可（`Contour[0].Extremes.Bottom`
の代替可）で、`ߊ`／`ߓ`／`ߞ` は `TH068`、`߫`／`߲` は
`TH004`、`VerticalPair.Leftmost`
は7種全てで可で `Contour[0].Extremes.Left`
の代替にもなります（実測）。例では全輪郭を `Extremes` の
Left／Bottom／Top で拘束して扱いを揃えています。

読み戻して確認した値: グリフ順は `['.notdef',
'uni07CA', 'uni07D3', 'uni07DE',
'uni07DF', 'uni07EB', 'uni07F2',
'uni07F4', 'space']`、cmap は Format
4／12 とも U+0020 とンンコ7件の8件、外接矩形は
`ߊ`(200, 0, 1000, 1720)、`ߓ` (200, 0,
1000, 1560)、`ߞ` (200, 320, 1000,
1560)、`ߟ` (200, 0, 960, 1560)、`߫`
(200, 0, 1000, 1560)、`߲` (200, 0,
1000, 1560)、`ߴ` (200, −340, 1000, 1560
)、命令長はグリフ順に26／26／14／14／26／14／14バイト、`hm
tx` は7グリフとも (1200, 200)、`space` (512,
0) です。`head` 矩形は (100, −340, 1000,
1720)（xMin は `.notdef`、yMin は `ߴ`、xMax
は幅1000のグリフ、yMax は `ߊ` 由来）、`hhea` の
ascent／descent
1720／−340、`advanceWidthMax`
1200、`OS/2` の
`sTypoAscender`／`sTypoDescender`
1720／−340、`usWinAscent`／`usWinDescent`
1720／340で、`sxHeight` と `sCapHeight`
はどちらも0です。出力に GSUB／GPOS／GDEF／COLR／CPAL
テーブルはありません。全体チェックサムは `0xB1B0AFBA`（1592
バイト）です。実シェーパでの結合形の選択、声調記号・鼻音化記号の配置、声調ア
ポストロフィ・lajanyalan・dantayalan
の扱い、合字のシェーピング、ZWJ／ZWNJ による制御、右から左への並べ替
え、結合アクセントの配置、フォールバックと、ラスタライザでの見え方は未検証で
す。

## ogham-letters.tsharp と outline-ogham.json

```sh
python3 truesharp.py examples/ogham-letters.tsharp \
  --outline-json examples/outline-ogham.json \
  -o ogham-letters.ttf
```

オガム文字
` `／`ᚁ`／`ᚂ`／`ᚅ`／`ᚐ`／`᚛`／`᚜`（space
mark／letter beith／letter luis／letter
nion／letter ailm／feather mark／reversed
feather mark、字面名）の例です。輪郭は実演用多角形で、オガム文字
の字形ではありません（空白印 ` `
も、バインドが見えるよう意図的に描いています）。` `
は下端320で吊り下がり、`ᚁ`
はカウンター付きの胴が2本の脚で立ち上端1720、`ᚂ`
は細いカウンターとベースラインまで届く右縦棒（左部は y = 300
止まり）で上端1560、`ᚅ` は上バーとベースラインへの斜め画、`ᚐ`
は基部バーの上の歯（y = 0〜600）と分離した上バー（y =
1240〜1560）、`᚛` は上バー・右縦棒・下バー、`᚜`
は3本の縦棒で中央だけ y = −340 まで下り両側は y = 0
で終わります。送り幅は7種とも1200（`ᚅ` は幅760に対し
lsb／rsb 200／240
と意図的に非対称、他は幅800に対し200／200）、`space`
512です。空白印 ` `・羽根印 `᚛`／`᚜`
にも他と同じ1200を明示しています。

- **幹線（stem line）への接続、羽根印による囲み、縦書き配置、合
字のシェーピングは行われません。** 7グリフは U+1680／U+1681
／U+1682／U+1685／U+1690／U+169B／U+169C
へ入るだけで、出力に GSUB／GPOS／GDEF はないため、`᚛ᚁᚂ᚜`
が羽根印で囲まれた1つの碑文として幹線でつながったり、`ᚁᚂ` が合字になっ
たり、縦方向へ配置されたりすることはありません（実測）。シェーピングと配置は
テキストエンジン側の仕事で、未検証です。他の文字は別々に入ります。`ᚃ`（l
etter fearn、U+1683）／`ᚄ`（letter
sail、U+1684）／`ᚆ`（letter
uath、U+1686）／`ᚇ`（letter
dair、U+1687）／`ᚈ`（letter
tinne、U+1688）／`ᚉ`（letter
coll、U+1689）／`ᚊ`（letter
ceirt、U+168A）／`ᚋ`（letter
muin、U+168B）／`ᚌ`（letter
gort、U+168C）／`ᚍ`（letter
ngeadal、U+168D）／`ᚎ`（letter
straif、U+168E）／`ᚏ`（letter
ruis、U+168F）／`ᚑ`（letter
onn、U+1691）／`ᚒ`（letter
ur、U+1692）／`ᚓ`（letter
eadhadh、U+1693）／`ᚔ`（letter
iodhadh、U+1694）／`ᚕ`（letter
eabhadh、U+1695）／`ᚖ`（letter
or、U+1696）／`ᚗ`（letter
uilleann、U+1697）／`ᚘ`（letter
ifin、U+1698）／`ᚙ`（letter
eamhancholl、U+1699）／`ᚚ`（letter
peith、U+169A） を並べて宣言するとそれぞれのコードポイントへ入り
ます（実測）。文字列をそのままグリフ名に書いても入らず、`᚛ᚁ`／`ᚁᚂ`／
` ᚁ`／`ᚁ `／`ᚐᚑ`／`ᚁᚁ`／`᚛ᚁᚂ᚜`／`ᚁ‍`／`ᚁ‌ᚂ`／
`ᚁ́`／`᚜ᚁ`／`ᚁᚐ`／`ᚒᚐ`／`ᚁᚋ`／`ᚐᚑᚒ`／`᚛᚜`／`ᚅ
ᚐ`／`ᚂᚅ`／`ᚁ᚛`／`  `／`ᚃᚄ`／`ᚁᚚ`／`᚛ᚁ᚜`／`ᚐᚓ`
は post 名 `_169B_1681`／`_1681_1682`／`_1
680_1681`／`_1681_1680`／`_1690_1691`／`_
1681_1681`／`_169B_1681_1682_169C`／`_16
81_200D`／`_1681_200C_1682`／`_1681_0301
`／`_169C_1681`／`_1681_1690`／`_1692_169
0`／`_1681_168B`／`_1690_1691_1692`／`_16
9B_169C`／`_1685_1690`／`_1682_1685`／`_1
681_169B`／`_1680_1680`／`_1683_1684`／`_
1681_169A`／`_169B_1681_169C`／`_1690_16
93` の死にグリフです（実測）。部品は別々に入ります。`᚛ᚁᚂ᚜` を
`᚛`・`ᚁ`・`ᚂ`・`᚜`、` ᚁ` を ` ` と `ᚁ`、`ᚁ `
を `ᚁ` と ` `、`ᚁᚂ` を `ᚁ` と `ᚂ`、`ᚐᚑ` を
`ᚐ` と `ᚑ`、`ᚁ‍` を `ᚁ` と ZWJ の隣に宣言すると文字列
名は死んだまま共存し、部品がそれぞれのコードポイントへ入ります（実測）。

- **名前の罠は両方向です。** 文字名 `oghambeith`／`be
ith`／`luis`／`fearn`／`sail`／`nion`／`uat
h`／`dair`／`tinne`／`coll`／`ceirt`／`muin
`／`gort`／`ngeadal`／`straif`／`ruis`／`ai
lm`／`onn`／`ur`／`eadhadh`／`iodhadh`／`ea
bhadh`／`or`／`uilleann`／`ifin`／`eamhanc
holl`／`peith`、書体・印・幹名 `ogham`／`oghamsp
acemark`／`spacemark`／`feathermark`／`re
versedfeathermark`／`feather`／`stemline
`／`stem`／`forfeda`／`aicme`／`ogam`／`ogh
amletterbeith`／`letterbeith`／`vertical
`／`upright`／`inscription`／`joining`／`l
igature`、複数文字の転写 `ng`／`st`／`ea`／`oi`／`
ui`／`ia`／`blfsn`、数字・通貨・uni 名 `uni1680`
／`uni1681`／`uni1682`／`uni1685`／`uni169
0`／`uni169B`／`uni169C`／`u1681`／`digito
ne`／`oneogham`／`pound`／`pounds`／`cents
`／`dollars` は全て cmap
に入らない死にグリフです（実測）。一方、1文字の転写 `b`／`l`／`f`
／`s`／`n`／`h`／`d`／`t`／`c`／`m`／`g`／`r`／`
p` と母音 `a`／`o`／`u`／`e`／`i` は ASCII の U
+0062／U+006C／U+0066／U+0073／U+006E／U+00
68／U+0064／U+0074／U+0063／U+006D／U+0067／
U+0072／U+0070 と
U+0061／U+006F／U+0075／U+0065／U+0069
へ入り（実測）、大文字の
`B`／`L`／`N`／`A`／`O`／`U`／`E`／`I` も
ASCII
へ入ります（実測）。行き先はオガム文字ではありません。`space` を字面
` `、`b` を `ᚁ`、`l` を `ᚂ`、`n` を `ᚅ`、`a`
を `ᚐ`、`bracketleft` を
`᚛`、`bracketright` を `᚜`、`bar` を
`ᚁ`、`mu` を `ᚋ`、`alpha` を `ᚐ`、`dollar`
を `ᚁ` の隣に宣言すると共存し、cmap には U+0020 と
U+1680、U+0062 と U+1681、U+006C と
U+1682、U+006E と U+1685、U+0061 と
U+1690、U+005B と U+169B、U+005D と
U+169C、U+007C と U+1681、U+00B5 と
U+168B、U+03B1 と U+1690、U+0024 と U+1681
が並びます（実測）。ギリシャ名 `alpha`／`beta`／`lambda
`／`nu`／`pi`／`omega` は U+03B1／U+03B2／U+
03BB／U+03BD／U+03C0／U+03C9 へ入り、`mu` は
U+00B5（MICRO SIGN。letter muin
の行き先ではありません）、`aleph` は U+2135（ALEF
SYMBOL）へ入ります（実測）。数字名 `zero`〜`nine` も
U+0030〜U+0039 へ入ります。`space`／`period`／`
comma`／`hyphen`／`asterisk`／`bar`／`slas
h`／`bracketleft`／`bracketright`／`paren
left`／`parenright`／`backslash`／`ellips
is`／`colon`／`question`／`exclam`／`quote
dbl`／`quotesingle`／`quoteleft`／`quoter
ight`／`semicolon`／`underscore` は U+002
0／U+002E／U+002C／U+002D／U+002A／U+007C／U
+002F／U+005B／U+005D／U+0028／U+0029／U+00
5C／U+2026／U+003A／U+003F／U+0021／U+0022／
U+0027／U+2018／U+2019／U+003B／U+005F
へ入ります（実測）。`space` はオガムの空白印（U+1680）、`br
acketleft`／`bracketright` は羽根印、`bar`
は幹線の行き先ではありません。通貨名も死なず他所へ入ります。`dollar`
は U+0024、`cent` は U+00A2、`sterling` は
U+00A3、`Euro` は U+20AC、`yen` は
U+00A5、`franc` は U+20A3（FRENCH FRANC
SIGN）へ入ります（実測。`pound`
は入りません）。オガム文字のコードポイントへ入るのは字面だけで、post
名は `uni1680`／`uni1681`／`uni1682`／`uni1
685`／`uni1690`／`uni169B`／`uni169C`
になります（読み戻し実測）。つまり `uni1681` は字面 `ᚁ` の行
き先であって宣言して届く名前ではなく、`glyph("uni1681")`
と字面 `ᚁ` の両宣言は post 名の衝突で `TH050`
です（実測）。死に名前
`beith`／`spacemark`／`feathermark` は字面
`ᚁ`／` `／`᚛` の隣に警告なしで共存します（実測）。接尾辞付き字面 
`ᚁ.alt`／`ᚁ.init`／`ᚂ.alt`／`ᚅ.alt`／`ᚐ.al
t`／`᚛.alt`／`᚜.alt`／` .alt`／`ᚁ.vert`
も入らず post 名は `_1681.alt`／`_1681.init`／
`_1682.alt`／`_1685.alt`／`_1690.alt`／`_
169B.alt`／`_169C.alt`／`_1680.alt`／`_16
81.vert` です（実測）。`ᚁ.vert` は字面 `ᚁ`
と共存します（実測）。同じ字面の二重宣言は `TH050` です（実測）。

- **ブロックの残りも字面で入ります。** オガム文字ブロック
U+1680〜U+169F の32件全て（未割り当ての
U+169D〜U+169F も含む）は `uniXXXX` の post 名
で入ります（1回で実測）。送り幅はコードポイントから自動では付きません。` 
`／`ᚁ`／`ᚂ`／`ᚅ`／`ᚐ`／`᚛`／`᚜` を `metrics`
なしで幅800・lsb 150 の輪郭で宣言すると全て送り幅1100です（実
測）。空白印・羽根印だからといって空白らしい送り幅や送り幅0が自動で付くこと
はなく、変えるなら `metrics` に明示する必要があります。この例では
` `／`᚛`／`᚜`
にも他と同じ1200を明示しています。結合の制御に使う U+200B（ZWS
P）／U+200C（ZWNJ）／U+200D（ZWJ）は字面で入りますが
`zwsp`／`zwnj`／`zwj` は入りません（実測）。

- `OS/2` の `ulUnicodeRange`
0x00000001／0／0／0 と `ulCodePageRange`
0／0 について、分離実測では ` `
単独でどちらも0（`ᚁ`・`ᚂ`・`ᚅ`・`ᚐ`・`᚛`・`᚜`
単独でも0／0、`alpha` 単独でも0／0）、`space`
単独で範囲ビット 0x1、ラテン `A`／`a` 単独で 0x1
とコードページ 0x20000001 です（実測）。範囲ビットは
`space` 由来です。オガム文字のコードページビットは立ちません。

- **`metrics` 省略は非対称な `ᚅ` だけずれます。**
全て省略しても警告なしで生成され、他の送り幅は再現されますが、非対称な
`ᚅ`（lsb／rsb
200／240）だけ送り幅が1200から1160へ落ちます（実測）。`ᚅ`
の送り幅4096は `TH202`、700は `TH201`＋`TH202`
で生成はされます（実測）。

- **アンカーは文字体系でなく形に合わせます。** `Baseline`
は `ᚁ`／`ᚂ`／`ᚅ`／`ᚐ`／`᚛`／`᚜` で受け付けられ（6種とも
`Contour[0].Extremes.Bottom` の代替可。左部が
y = 300 止まりの `ᚂ` でも右縦棒が y = 0
に届くため可、中央が −340 まで下りる `᚜` でも両側の縦棒が y =
0 で終わるため可）、下端320で吊り下がる ` ` では `TH004`
です（実測）。`CapHeight` は上端1720が
`head.yMax` になる `ᚁ`
だけ受け付け（`Contour[0].Extremes.Top`
の代替可）、上端1560の他は `TH004` で、`sCapHeight`
は0のままです。`XHeight`／`Descender` は7種全て
`TH004` です（`Descender` は −340 の `᚜`
でも）。`HorizontalBar.Middle` は `ᚅ`／`᚜`
で可（`Contour[0].Extremes.Bottom`
の代替可）で、` `／`ᚁ`／`ᚂ` は `TH068`、`ᚐ`／`᚛` は
`TH004`、`VerticalPair.Leftmost`
は7種全てで可で `Contour[0].Extremes.Left`
の代替にもなります（実測）。例では全輪郭を `Extremes` の
Left／Bottom／Top で拘束して扱いを揃えています。

読み戻して確認した値: グリフ順は `['.notdef',
'uni1680', 'uni1681', 'uni1682',
'uni1685', 'uni1690', 'uni169B',
'uni169C', 'space']`、cmap は Format
4／12 とも U+0020 とオガム7件の8件、外接矩形は ` `
(200, 320, 1000, 1560)、`ᚁ` (200, 0,
1000, 1720)、`ᚂ` (200, 0, 1000,
1560)、`ᚅ` (200, 0, 960, 1560)、`ᚐ`
(200, 0, 1000, 1560)、`᚛` (200, 0,
1000, 1560)、`᚜` (200, −340, 1000, 1560
)、命令長はグリフ順に14／26／26／14／26／14／14バイト、`hm
tx` は7グリフとも (1200, 200)、`space` (512,
0) です。`head` 矩形は (100, −340, 1000,
1720)（xMin は `.notdef`、yMin は `᚜`、xMax
は幅1000のグリフ、yMax は `ᚁ` 由来）、`hhea` の
ascent／descent
1720／−340、`advanceWidthMax`
1200、`OS/2` の
`sTypoAscender`／`sTypoDescender`
1720／−340、`usWinAscent`／`usWinDescent`
1720／340で、`sxHeight` と `sCapHeight`
はどちらも0です。出力に GSUB／GPOS／GDEF／COLR／CPAL
テーブルはありません。全体チェックサムは `0xB1B0AFBA`（1552
バイト）です。実シェーパでの幹線への接続、羽根印による囲み、縦書き配置、合字
のシェーピング、ZWJ／ZWNJ による制御、結合アクセントの配置、フォール
バックと、ラスタライザでの見え方は未検証です。

## tifinagh-letters.tsharp と outline-tifinagh.json

```sh
python3 truesharp.py examples/tifinagh-letters.tsharp \
  --outline-json examples/outline-tifinagh.json \
  -o tifinagh-letters.ttf
```

ティフィナグ文字 `ⴰ`／`ⴱ`／`ⴳ`／`ⴻ`／`ⵉ`／`⵰`／`⵿`（letter ya／letter ya
b／letter yag／letter yey／letter yi／separator mark／consonant joiner、
字面名）の例です。輪郭は実演用多角形で、ティフィナグ文字の字形ではありま
せん（区切り印 `⵰` と子音結合子 `⵿` も、バインドが見えるよう意図的に描い
ています）。`ⴰ` は下端320で吊り下がり、`ⴱ` はカウンター付きの胴が2本の脚
で立ち上端1720、`ⴳ` は細いカウンターとベースラインまで届く右縦棒（左部は
y = 300 止まり）で上端1560、`ⴻ` は上バーとベースラインへの斜め画、`ⵉ` は
基部バーの上の歯（y = 0〜600）と分離した上バー（y = 1240〜1560）、`⵰` は
上バー・右縦棒・下バー、`⵿` は3本の縦棒で中央だけ y = −340 まで下り両側
は y = 0 で終わります。送り幅は7種とも1200（`ⴻ` は幅760に対し lsb／rsb 2
00／240 と意図的に非対称、他は幅800に対し200／200）、`space` 512です。区
切り印 `⵰`・子音結合子 `⵿` にも他と同じ1200を明示しています。

- **子音結合子による結合、区切り印の扱い、唇音化記号の配置、合字のシェー
ピングは行われません。** 7グリフは U+2D30／U+2D31／U+2D33／U+2D3B／U+2D4
9／U+2D70／U+2D7F へ入るだけで、出力に GSUB／GPOS／GDEF はないため、`ⴱ⵿ⴳ
` が結合子で1つに結合したり、`ⴱⴳ` が合字になったり、唇音化記号 `ⵯ` が前
の子音へ配置されたりすることはありません（実測）。シェーピングと配置はテ
キストエンジン側の仕事で、未検証です。他の文字は別々に入ります。`ⴲ`（let
ter yabh、U+2D32）／`ⴴ`（letter yaghh、U+2D34）／`ⴵ`（letter berber acad
emy yaj、U+2D35）／`ⴶ`（letter yaj、U+2D36）／`ⴷ`（letter yad、U+2D37）
／`ⴸ`（letter yadh、U+2D38）／`ⴹ`（letter yadd、U+2D39）／`ⴺ`（letter ya
ddh、U+2D3A）／`ⴼ`（letter yaf、U+2D3C）／`ⴽ`（letter yak、U+2D3D）／`ⴾ`
（letter tuareg yak、U+2D3E）／`ⴿ`（letter yakhh、U+2D3F）／`ⵀ`（letter 
yah、U+2D40）／`ⵁ`（letter berber academy yah、U+2D41）／`ⵂ`（letter tua
reg yah、U+2D42）／`ⵃ`（letter yahh、U+2D43）／`ⵄ`（letter yaa、U+2D44）
／`ⵅ`（letter yakh、U+2D45）／`ⵆ`（letter tuareg yakh、U+2D46）／`ⵇ`（le
tter yaq、U+2D47）／`ⵈ`（letter tuareg yaq、U+2D48）／`ⵊ`（letter yazh、
U+2D4A）／`ⵋ`（letter ahaggar yazh、U+2D4B）／`ⵌ`（letter tuareg yazh、U
+2D4C）／`ⵍ`（letter yal、U+2D4D）／`ⵎ`（letter yam、U+2D4E）／`ⵏ`（lett
er yan、U+2D4F）／`ⵐ`（letter tuareg yagn、U+2D50）／`ⵑ`（letter tuareg 
yang、U+2D51）／`ⵒ`（letter yap、U+2D52）／`ⵓ`（letter yu、U+2D53）／`ⵔ`
（letter yar、U+2D54）／`ⵕ`（letter yarr、U+2D55）／`ⵖ`（letter yagh、U+
2D56）／`ⵗ`（letter tuareg yagh、U+2D57）／`ⵘ`（letter ayer yagh、U+2D58
）／`ⵙ`（letter yas、U+2D59）／`ⵚ`（letter yass、U+2D5A）／`ⵛ`（letter y
ash、U+2D5B）／`ⵜ`（letter yat、U+2D5C）／`ⵝ`（letter yath、U+2D5D）／`ⵞ
`（letter yach、U+2D5E）／`ⵟ`（letter yatt、U+2D5F）／`ⵠ`（letter yav、U
+2D60）／`ⵡ`（letter yaw、U+2D61）／`ⵢ`（letter yay、U+2D62）／`ⵣ`（lett
er yaz、U+2D63）／`ⵤ`（letter tawellemet yaz、U+2D64）／`ⵥ`（letter yazz
、U+2D65）／`ⵦ`（letter ye、U+2D66）／`ⵧ`（letter yo、U+2D67）／`ⵯ`（mod
ifier letter labialization mark、U+2D6F） を並べて宣言するとそれぞれのコ
ードポイントへ入ります（実測）。文字列をそのままグリフ名に書いても入らず
、`ⴱ⵿ⴳ`／`ⴱⴳ`／`ⴰⴱ`／`ⴱⴰ`／`ⵉⵓ`／`ⴱⴱ`／`ⴱ⵿`／`ⴱ‍`／`ⴱ‌ⴳ`／`ⴱ́`／`⵰ⴱ`／`ⴱ
⵰`／`ⴻⵉ`／`ⴰⵦ`／`ⴱⵎ`／`ⵉⵧ`／`⵰⵿`／`⵿ⴱ`／`ⴱⵯ`／`ⵯⴱ`／`ⴰⴰ`／`ⴱⵣ`／`ⴱ⵿ⴳ⵰`／
`ⵉⵓⵔ` は post 名 `_2D31_2D7F_2D33`／`_2D31_2D33`／`_2D30_2D31`／`_2D31_2
D30`／`_2D49_2D53`／`_2D31_2D31`／`_2D31_2D7F`／`_2D31_200D`／`_2D31_200
C_2D33`／`_2D31_0301`／`_2D70_2D31`／`_2D31_2D70`／`_2D3B_2D49`／`_2D30_
2D66`／`_2D31_2D4E`／`_2D49_2D67`／`_2D70_2D7F`／`_2D7F_2D31`／`_2D31_2D
6F`／`_2D6F_2D31`／`_2D30_2D30`／`_2D31_2D63`／`_2D31_2D7F_2D33_2D70`／`
_2D49_2D53_2D54` の死にグリフです（実測）。部品は別々に入ります。`ⴱ⵿ⴳ` 
を `ⴱ`・`⵿`・`ⴳ`、`⵰ⴱ` を `⵰` と `ⴱ`、`ⴱ⵰` を `ⴱ` と `⵰`、`ⴱⴳ` を `ⴱ` と
`ⴳ`、`ⵉⵓ` を `ⵉ` と `ⵓ`、`ⴱ‍` を `ⴱ` と ZWJ の隣に宣言すると文字列名は死
んだまま共存し、部品がそれぞれのコードポイントへ入ります（実測）。

- **名前の罠は両方向です。** 文字名 `tifinaghya`／`ya`／`yab`／`yabh`／`
yag`／`yaghh`／`yaj`／`yad`／`yadh`／`yadd`／`yaddh`／`yey`／`yaf`／`yak
`／`yakhh`／`yah`／`yahh`／`yaa`／`yakh`／`yaq`／`yi`／`yazh`／`yal`／`y
am`／`yan`／`yap`／`yu`／`yar`／`yarr`／`yagh`／`yas`／`yass`／`yash`／`
yat`／`yath`／`yach`／`yatt`／`yav`／`yaw`／`yay`／`yaz`／`yazz`／`ye`／
`yo`、書体・印・結合子名 `tifinagh`／`tifinaghletterya`／`letterya`／`se
paratormark`／`consonantjoiner`／`joiner`／`separator`／`labializationma
rk`／`modifierletterlabializationmark`／`berber`／`amazigh`／`tuareg`／`
ahaggar`／`ayer`／`tawellemet`／`berberacademy`／`academy`／`labializati
on`／`modifier`／`punctuation`／`ligature`／`joining`、複数文字の転写 `g
h`／`kh`／`zh`／`sh`／`ch`／`tt`／`ss`／`rr`／`dd`／`tifinaghletters`、
数字・通貨・uni 名 `uni2D30`／`uni2D31`／`uni2D33`／`uni2D3B`／`uni2D49`
／`uni2D70`／`uni2D7F`／`u2d30`／`digitone`／`onetifinagh`／`pound`／`po
unds`／`cents`／`dollars`／`dirham`／`dinar` は全て cmap に入らない死に
グリフです（実測）。一方、1文字の転写 `a`／`b`／`g`／`d`／`e`／`f`／`k`
／`h`／`q`／`i`／`l`／`m`／`n`／`p`／`r`／`s`／`t`／`v`／`w`／`y`／`z` 
は ASCII の U+0061／U+0062／U+0067／U+0064／U+0065／U+0066／U+006B／U+00
68／U+0071／U+0069／U+006C／U+006D／U+006E／U+0070／U+0072／U+0073／U+00
74／U+0076／U+0077／U+0079／U+007A へ入り（実測）、大文字の `A`／`B`／`G
`／`D`／`E`／`I`／`K`／`L`／`M`／`N`／`P`／`R`／`S`／`T`／`V`／`Y`／`Z` 
も ASCII へ入ります（実測）。行き先はティフィナグ文字ではありません。`sp
ace` を字面 `⵰`、`a` を `ⴰ`、`b` を `ⴱ`、`g` を `ⴳ`、`e` を `ⴻ`、`i` を 
`ⵉ`、`colon` を `⵰`、`plus` を `⵰`、`mu` を `ⵎ`、`alpha` を `ⴰ`、`dollar
` を `ⴱ` の隣に宣言すると共存し、cmap には U+0020 と U+2D70、U+0061 と U
+2D30、U+0062 と U+2D31、U+0067 と U+2D33、U+0065 と U+2D3B、U+0069 と U
+2D49、U+003A と U+2D70、U+002B と U+2D70、U+00B5 と U+2D4E、U+03B1 と U
+2D30、U+0024 と U+2D31 が並びます（実測）。ギリシャ名 `alpha`／`beta`／
`lambda`／`nu`／`pi`／`omega` は U+03B1／U+03B2／U+03BB／U+03BD／U+03C0
／U+03C9 へ入り、`mu` は U+00B5（MICRO SIGN。letter yam の行き先ではあり
ません）、`aleph` は U+2135（ALEF SYMBOL）へ入ります（実測）。数字名 `ze
ro`〜`nine` も U+0030〜U+0039 へ入ります。`space`／`period`／`comma`／`h
yphen`／`asterisk`／`bar`／`slash`／`bracketleft`／`bracketright`／`pare
nleft`／`parenright`／`backslash`／`ellipsis`／`colon`／`question`／`exc
lam`／`quotedbl`／`quotesingle`／`quoteleft`／`quoteright`／`semicolon`
／`underscore`／`plus`／`equal`／`numbersign`／`percent`／`ampersand`／`
at` は U+0020／U+002E／U+002C／U+002D／U+002A／U+007C／U+002F／U+005B／U
+005D／U+0028／U+0029／U+005C／U+2026／U+003A／U+003F／U+0021／U+0022／U
+0027／U+2018／U+2019／U+003B／U+005F／U+002B／U+003D／U+0023／U+0025／U
+0026／U+0040 へ入ります（実測）。`space`／`colon`／`plus` は区切り印（U
+2D70）の行き先ではありません。通貨名も死なず他所へ入ります。`dollar` は
U+0024、`cent` は U+00A2、`sterling` は U+00A3、`Euro` は U+20AC、`yen` 
は U+00A5、`franc` は U+20A3（FRENCH FRANC SIGN）へ入ります（実測。`poun
d`／`dirham`／`dinar` は入りません）。ティフィナグ文字のコードポイントへ
入るのは字面だけで、post 名は `uni2D30`／`uni2D31`／`uni2D33`／`uni2D3B`
／`uni2D49`／`uni2D70`／`uni2D7F` になります（読み戻し実測）。つまり `un
i2D30` は字面 `ⴰ` の行き先であって宣言して届く名前ではなく、`glyph("uni2
D30")` と字面 `ⴰ` の両宣言は post 名の衝突で `TH050` です（実測）。死に
名前 `ya`／`separatormark`／`consonantjoiner` は字面 `ⴰ`／`⵰`／`⵿` の隣
に警告なしで共存します（実測）。接尾辞付き字面 `ⴰ.alt`／`ⴰ.init`／`ⴱ.alt
`／`ⴳ.alt`／`ⴻ.alt`／`ⵉ.alt`／`⵰.alt`／`⵿.alt`／`ⴱ.vert` も入らず post 
名は `_2D30.alt`／`_2D30.init`／`_2D31.alt`／`_2D33.alt`／`_2D3B.alt`／`
_2D49.alt`／`_2D70.alt`／`_2D7F.alt`／`_2D31.vert` です（実測）。`ⴱ.vert
` は字面 `ⴱ` と共存します（実測）。同じ字面の二重宣言は `TH050` です（実
測）。

- **ブロックの残りも字面で入ります。** ティフィナグ文字ブロック U+2D30〜
U+2D7F の80件全て（未割り当ての U+2D68〜U+2D6E、U+2D71〜U+2D7E も含む）
は `uniXXXX` の post 名で入ります（1回で実測）。送り幅はコードポイントか
ら自動では付きません。`ⴰ`／`ⴱ`／`ⴳ`／`ⴻ`／`ⵉ`／`⵰`／`⵿` を `metrics` な
しで幅800・lsb 150 の輪郭で宣言すると全て送り幅1100です（実測）。区切り
印・子音結合子だからといって空白らしい送り幅や送り幅0が自動で付くことは
なく、変えるなら `metrics` に明示する必要があります。この例では `⵰`／`⵿`
にも他と同じ1200を明示しています。結合の制御に使う U+200B（ZWSP）／U+200
C（ZWNJ）／U+200D（ZWJ）は字面で入りますが `zwsp`／`zwnj`／`zwj` は入り
ません（実測）。

- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と `ulCodePageRange` 0
／0 について、分離実測では `ⴰ` 単独でどちらも0（`ⴱ`・`ⴳ`・`ⴻ`・`ⵉ`・`⵰`
・`⵿` 単独でも0／0、`alpha` 単独でも0／0）、`space` 単独で範囲ビット 0x1
、ラテン `A`／`a` 単独で 0x1 とコードページ 0x20000001 です（実測）。範
囲ビットは `space` 由来です。ティフィナグ文字のコードページビットは立ち
ません。

- **`metrics` 省略は非対称な `ⴻ` だけずれます。** 全て省略しても警告なし
で生成され、他の送り幅は再現されますが、非対称な `ⴻ`（lsb／rsb 200／240
）だけ送り幅が1200から1160へ落ちます（実測）。`ⴻ` の送り幅4096は `TH202`
、700は `TH201`＋`TH202` で生成はされます（実測）。

- **アンカーは文字体系でなく形に合わせます。** `Baseline` は `ⴱ`／`ⴳ`／`
ⴻ`／`ⵉ`／`⵰`／`⵿` で受け付けられ（6種とも `Contour[0].Extremes.Bottom` 
の代替可。左部が y = 300 止まりの `ⴳ` でも右縦棒が y = 0 に届くため可、
中央が −340 まで下りる `⵿` でも両側の縦棒が y = 0 で終わるため可）、下端
320で吊り下がる `ⴰ` では `TH004` です（実測）。`CapHeight` は上端1720が 
`head.yMax` になる `ⴱ` だけ受け付け（`Contour[0].Extremes.Top` の代替可
）、上端1560の他は `TH004` で、`sCapHeight` は0のままです。`XHeight`／`D
escender` は7種全て `TH004` です（`Descender` は −340 の `⵿` でも）。`Ho
rizontalBar.Middle` は `ⴻ`／`⵿` で可（`Contour[0].Extremes.Bottom` の代
替可）で、`ⴰ`／`ⴱ`／`ⴳ` は `TH068`、`ⵉ`／`⵰` は `TH004`、`VerticalPair.L
eftmost` は7種全てで可で `Contour[0].Extremes.Left` の代替にもなります（
実測）。例では全輪郭を `Extremes` の Left／Bottom／Top で拘束して扱いを
揃えています。

読み戻して確認した値: グリフ順は `['.notdef', 'uni2D30', 'uni2D31', 'uni
2D33', 'uni2D3B', 'uni2D49', 'uni2D70', 'uni2D7F', 'space']`、cmap は Fo
rmat 4／12 とも U+0020 とティフィナグ7件の8件、外接矩形は `ⴰ` (200, 320,
1000, 1560)、`ⴱ` (200, 0, 1000, 1720)、`ⴳ` (200, 0, 1000, 1560)、`ⴻ` (20
0, 0, 960, 1560)、`ⵉ` (200, 0, 1000, 1560)、`⵰` (200, 0, 1000, 1560)、`⵿
` (200, −340, 1000, 1560)、命令長はグリフ順に14／26／26／14／26／14／14
バイト、`hmtx` は7グリフとも (1200, 200)、`space` (512, 0) です。`head` 
矩形は (100, −340, 1000, 1720)（xMin は `.notdef`、yMin は `⵿`、xMax は
幅1000のグリフ、yMax は `ⴱ` 由来）、`hhea` の ascent／descent 1720／−340
、`advanceWidthMax` 1200、`OS/2` の `sTypoAscender`／`sTypoDescender` 17
20／−340、`usWinAscent`／`usWinDescent` 1720／340で、`sxHeight` と `sCap
Height` はどちらも0です。出力に GSUB／GPOS／GDEF／COLR／CPAL テーブルは
ありません。全体チェックサムは `0xB1B0AFBA`（1592バイト）です。実シェー
パでの子音結合子による結合、区切り印の扱い、唇音化記号の配置、合字のシェ
ーピング、ZWJ／ZWNJ による制御、結合アクセントの配置、フォールバックと、
ラスタライザでの見え方は未検証です。

## glagolitic-letters.tsharp と outline-glagolitic.json

```sh
python3 truesharp.py examples/glagolitic-letters.tsharp \
  --outline-json examples/outline-glagolitic.json \
  -o glagolitic-letters.ttf
```

グラゴル文字 `Ⰰ`／`ⰰ`／`Ⰳ`／`ⰳ`／`Ⱄ`／`Ⱔ`／`ⱘ`（capital letter azu／smal
l letter azu／capital letter glagoli／small letter glagoli／capital lett
er slovo／capital letter small yus／small letter big yus、字面名）の例で
す。輪郭は実演用多角形で、グラゴル文字の字形ではありません。`Ⰰ` は下端32
0で吊り下がり、`ⰰ` はカウンター付きの胴が2本の脚で立ち上端1720、`Ⰳ` は細
いカウンターとベースラインまで届く右縦棒（左部は y = 300 止まり）で上端1
560、`ⰳ` は上バーとベースラインへの斜め画、`Ⱄ` は基部バーの上の歯（y = 0
〜600）と分離した上バー（y = 1240〜1560）、`Ⱔ` は上バー・右縦棒・下バー
、`ⱘ` は3本の縦棒で中央だけ y = −340 まで下り両側は y = 0 で終わります。
送り幅は7種とも1200（`ⰳ` は幅760に対し lsb／rsb 200／240 と意図的に非対
称、他は幅800に対し200／200）、`space` 512です。大文字・小文字の対（`Ⰰ`
／`ⰰ`、`Ⰳ`／`ⰳ`）にも同じ1200を明示しています。

- **大文字・小文字の対応付け、結合グラゴル文字の配置、合字のシェーピング
は行われません。** 7グリフは U+2C00／U+2C30／U+2C03／U+2C33／U+2C14／U+2
C24／U+2C58 へ入るだけで、出力に GSUB／GPOS／GDEF はないため、`Ⰰ` と `ⰰ`
（capital／small letter azu）が大文字・小文字として対応付けられたり、結
合グラゴル文字 `𞀀`（combining letter azu、U+1E000）が前の文字の上へ配置
されたり、`Ⰳⰳ` が合字になったりすることはありません（実測）。大文字・小
文字変換やシェーピングと配置はテキストエンジン側の仕事で、未検証です。他
の文字は別々に入ります。`Ⰱ`（capital letter buky、U+2C01）／`Ⰲ`（capital
letter vede、U+2C02）／`Ⰴ`（capital letter dobro、U+2C04）／`Ⰵ`（capital
letter yestu、U+2C05）／`Ⰶ`（capital letter zhivete、U+2C06）／`Ⰷ`（capi
tal letter dzelo、U+2C07）／`Ⰸ`（capital letter zemlja、U+2C08）／`Ⰹ`（c
apital letter izhe、U+2C09）／`Ⰺ`（capital letter initial izhe、U+2C0A）
／`Ⰻ`（capital letter i、U+2C0B）／`Ⰼ`（capital letter djervi、U+2C0C）
／`Ⰽ`（capital letter kako、U+2C0D）／`Ⰾ`（capital letter ljudije、U+2C0
E）／`Ⰿ`（capital letter myslite、U+2C0F）／`Ⱀ`（capital letter nashi、U
+2C10）／`Ⱁ`（capital letter onu、U+2C11）／`Ⱂ`（capital letter pokoji、
U+2C12）／`Ⱃ`（capital letter ritsi、U+2C13）／`Ⱅ`（capital letter tvrid
o、U+2C15）／`Ⱆ`（capital letter uku、U+2C16）／`Ⱇ`（capital letter frit
u、U+2C17）／`Ⱈ`（capital letter heru、U+2C18）／`Ⱉ`（capital letter otu
、U+2C19）／`Ⱊ`（capital letter pe、U+2C1A）／`Ⱋ`（capital letter shta、
U+2C1B）／`Ⱌ`（capital letter tsi、U+2C1C）／`Ⱍ`（capital letter chrivi
、U+2C1D）／`Ⱎ`（capital letter sha、U+2C1E）／`Ⱏ`（capital letter yeru
、U+2C1F）／`Ⱐ`（capital letter yeri、U+2C20）／`Ⱑ`（capital letter yati
、U+2C21）／`Ⱒ`（capital letter spidery ha、U+2C22）／`Ⱓ`（capital lette
r yu、U+2C23）／`Ⱕ`（capital letter small yus with tail、U+2C25）／`Ⱖ`（
capital letter yo、U+2C26）／`Ⱗ`（capital letter iotated small yus、U+2C
27）／`Ⱘ`（capital letter big yus、U+2C28）／`Ⱙ`（capital letter iotated
big yus、U+2C29）／`Ⱚ`（capital letter fita、U+2C2A）／`Ⱛ`（capital lett
er izhitsa、U+2C2B）／`Ⱜ`（capital letter shtapic、U+2C2C）／`Ⱝ`（capita
l letter trokutasti a、U+2C2D）／`Ⱞ`（capital letter latinate myslite、U
+2C2E）／`Ⱟ`（capital letter caudate chrivi、U+2C2F）／`ⰱ`（small letter
buky、U+2C31）／`ⰲ`（small letter vede、U+2C32）／`ⰴ`（small letter dobr
o、U+2C34）／`ⰵ`（small letter yestu、U+2C35）／`ⰶ`（small letter zhivet
e、U+2C36）／`ⰷ`（small letter dzelo、U+2C37）／`ⰸ`（small letter zemlja
、U+2C38）／`ⰹ`（small letter izhe、U+2C39）／`ⰺ`（small letter initial
izhe、U+2C3A）／`ⰻ`（small letter i、U+2C3B）／`ⰼ`（small letter djervi
、U+2C3C）／`ⰽ`（small letter kako、U+2C3D）／`ⰾ`（small letter ljudije
、U+2C3E）／`ⰿ`（small letter myslite、U+2C3F）／`ⱀ`（small letter nashi
、U+2C40）／`ⱁ`（small letter onu、U+2C41）／`ⱂ`（small letter pokoji、U
+2C42）／`ⱃ`（small letter ritsi、U+2C43）／`ⱄ`（small letter slovo、U+2
C44）／`ⱅ`（small letter tvrido、U+2C45）／`ⱆ`（small letter uku、U+2C46
）／`ⱇ`（small letter fritu、U+2C47）／`ⱈ`（small letter heru、U+2C48）
／`ⱉ`（small letter otu、U+2C49）／`ⱊ`（small letter pe、U+2C4A）／`ⱋ`（
small letter shta、U+2C4B）／`ⱌ`（small letter tsi、U+2C4C）／`ⱍ`（small
letter chrivi、U+2C4D）／`ⱎ`（small letter sha、U+2C4E）／`ⱏ`（small let
ter yeru、U+2C4F）／`ⱐ`（small letter yeri、U+2C50）／`ⱑ`（small letter
yati、U+2C51）／`ⱒ`（small letter spidery ha、U+2C52）／`ⱓ`（small lette
r yu、U+2C53）／`ⱔ`（small letter small yus、U+2C54）／`ⱕ`（small letter
small yus with tail、U+2C55）／`ⱖ`（small letter yo、U+2C56）／`ⱗ`（smal
l letter iotated small yus、U+2C57）／`ⱙ`（small letter iotated big yus
、U+2C59）／`ⱚ`（small letter fita、U+2C5A）／`ⱛ`（small letter izhitsa
、U+2C5B）／`ⱜ`（small letter shtapic、U+2C5C）／`ⱝ`（small letter troku
tasti a、U+2C5D）／`ⱞ`（small letter latinate myslite、U+2C5E）／`ⱟ`（sm
all letter caudate chrivi、U+2C5F） を並べて宣言するとそれぞれのコードポ
イントへ入ります（実測。89件）。文字列をそのままグリフ名に書いても入らず
、`Ⰰⰰ`／`ⰰⰀ`／`Ⰳⰳ`／`ⰳⰃ`／`Ⰰ𞀀`／`Ⱄ𞀔`／`ⰰ‍`／`ⰰ‌ⰳ`／`ⰰ́`／`ⰧⰤ`／`ⰤⰥ`／`ⱘⱙ
`／`ⰊⰉ`／`ⰹⰺ`／`ⰀⰀ`／`ⰰⰰ`／`ⰔⰤ`／`Ⱔⱘ`／`ⰛⰔ`／`ⰃⰔ`／`ⰀⰤⰰ`／`ⰰ𞀀ⰳ`／`𞀀Ⰰ`／`
ⱘⱔ` は post 名 `_2C00_2C30`／`_2C30_2C00`／`_2C03_2C33`／`_2C33_2C03`／`
_2C00_1E000`／`_2C14_1E014`／`_2C30_200D`／`_2C30_200C_2C33`／`_2C30_030
1`／`_2C27_2C24`／`_2C24_2C25`／`_2C58_2C59`／`_2C0A_2C09`／`_2C39_2C3A`
／`_2C00_2C00`／`_2C30_2C30`／`_2C14_2C24`／`_2C24_2C58`／`_2C1B_2C14`／
`_2C03_2C14`／`_2C00_2C24_2C30`／`_2C30_1E000_2C33`／`_1E000_2C00`／`_2C
58_2C54` の死にグリフです（実測）。部品は別々に入ります。`Ⰰⰰ` を `Ⰰ` と
`ⰰ`、`ⰰⰀ` を `ⰰ` と `Ⰰ`、`Ⰰ𞀀` を `Ⰰ` と `𞀀`、`Ⱄ𞀔` を `Ⱄ` と `𞀔`、`Ⰳⰳ` を
`Ⰳ` と `ⰳ`、`ⰰ‍` を `ⰰ` と ZWJ の隣に宣言すると文字列名は死んだまま共存
し、部品がそれぞれのコードポイントへ入ります（実測）。

- **名前の罠は両方向です。** 文字名 `azu`／`buky`／`vede`／`glagoli`／`d
obro`／`yestu`／`zhivete`／`dzelo`／`zemlja`／`izhe`／`initializhe`／`dj
ervi`／`kako`／`ljudije`／`myslite`／`nashi`／`onu`／`pokoji`／`ritsi`／
`slovo`／`tvrido`／`uku`／`fritu`／`heru`／`otu`／`pe`／`shta`／`tsi`／`
chrivi`／`sha`／`yeru`／`yeri`／`yati`／`spideryha`／`yu`／`smallyus`／`
bigyus`／`iotatedsmallyus`／`iotatedbigyus`／`fita`／`izhitsa`／`shtapic
`／`trokutastia`／`latinatemyslite`／`caudatechrivi`／`smallyuswithtail`
／`yo`、書体・大小・結合名 `glagolitic`／`capitalazu`／`smallazu`／`glag
oliticcapitalletterazu`／`glagoliticsmallletterazu`／`capital`／`small`
／`combining`／`combiningazu`／`combiningglagoliticletterazu`／`titlo`／
`cyrillic`／`oldchurchslavonic`／`slavonic`／`croatian`／`churchslavonic
`／`numeral`／`ligature`／`ha`／`spidery`／`yus`／`iotated`／`initial`／
`letter`／`letters`／`glagoliticletters`、複数文字の転写 `zh`／`dz`／`lj
`／`nj`／`ch`／`sh`／`sht`／`ts`／`kh`、数字・通貨・uni 名 `uni2C00`／`u
ni2C30`／`uni2C03`／`uni2C33`／`uni2C14`／`uni2C24`／`uni2C58`／`u2c00`
／`digitone`／`oneglagolitic`／`pound`／`pounds`／`cents`／`dollars`／`l
ev`／`kuna`／`denar`／`dinar`／`ruble`／`rouble`／`hryvnia`／`zloty`／`k
oruna`／`leu`／`lek`／`dram`／`lari`／`manat`／`som`／`tenge`／`tugrik`
は全て cmap に入らない死にグリフです（実測）。一方、1文字の転写 `a`／`b`
／`v`／`g`／`d`／`e`／`z`／`i`／`j`／`k`／`l`／`m`／`n`／`o`／`p`／`r`／
`s`／`t`／`u`／`f`／`h`／`c` は ASCII の U+0061／U+0062／U+0076／U+0067
／U+0064／U+0065／U+007A／U+0069／U+006A／U+006B／U+006C／U+006D／U+006E
／U+006F／U+0070／U+0072／U+0073／U+0074／U+0075／U+0066／U+0068／U+0063
へ入り（実測）、大文字の `A`／`B`／`V`／`G`／`D`／`E`／`Z`／`I`／`J`／`K
`／`L`／`M`／`N`／`O`／`P`／`R`／`S`／`T`／`U`／`F`／`H`／`C` も ASCII
へ入ります（実測）。行き先はグラゴル文字ではありません。`a` を字面 `Ⰰ`、
`A` を `Ⰰ`、`a` を `ⰰ`、`g` を `Ⰳ`、`s` を `Ⱄ`、`mu` を `Ɀ`、`alpha` を
`Ⰰ`、`dollar` を `Ⰱ`、`space` を `Ⰰ` の隣に宣言すると共存し、cmap には U
+0061 と U+2C00、U+0041 と U+2C00、U+0061 と U+2C30、U+0067 と U+2C03、U
+0073 と U+2C14、U+00B5 と U+2C3F、U+03B1 と U+2C00、U+0024 と U+2C01、U
+0020 と U+2C00 が並びます（実測）。ギリシャ名 `alpha`／`beta`／`lambda`
／`nu`／`pi`／`omega` は U+03B1／U+03B2／U+03BB／U+03BD／U+03C0／U+03C9
へ入り、`mu` は U+00B5（MICRO SIGN。small letter myslite の行き先ではあ
りません）、`aleph` は U+2135（ALEF SYMBOL）へ入ります（実測）。数字名 `
zero`〜`nine` も U+0030〜U+0039 へ入ります。`space`／`period`／`comma`／
`hyphen`／`asterisk`／`bar`／`slash`／`bracketleft`／`bracketright`／`pa
renleft`／`parenright`／`backslash`／`ellipsis`／`colon`／`question`／`e
xclam`／`quotedbl`／`quotesingle`／`quoteleft`／`quoteright`／`semicolon
`／`underscore`／`plus`／`equal`／`numbersign`／`percent`／`ampersand`／
`at` は U+0020／U+002E／U+002C／U+002D／U+002A／U+007C／U+002F／U+005B／
U+005D／U+0028／U+0029／U+005C／U+2026／U+003A／U+003F／U+0021／U+0022／
U+0027／U+2018／U+2019／U+003B／U+005F／U+002B／U+003D／U+0023／U+0025／
U+0026／U+0040 へ入ります（実測）。通貨名も死なず他所へ入ります。`dollar
` は U+0024、`cent` は U+00A2、`sterling` は U+00A3、`Euro` は U+20AC、`
yen` は U+00A5、`franc` は U+20A3（FRENCH FRANC SIGN）へ入ります（実測。
`pound`／`lev`／`kuna`／`denar`／`ruble` は入りません）。グラゴル文字の
コードポイントへ入るのは字面だけで、post 名は `uni2C00`／`uni2C30`／`uni
2C03`／`uni2C33`／`uni2C14`／`uni2C24`／`uni2C58` になります（読み戻し実
測）。つまり `uni2C00` は字面 `Ⰰ` の行き先であって宣言して届く名前ではな
く、`glyph("uni2C00")` と字面 `Ⰰ` の両宣言は post 名の衝突で `TH050` で
す（実測）。死に名前 `azu`／`glagolitic`／`combiningazu` は字面 `Ⰰ`／`Ⰰ`
／`𞀀` の隣に警告なしで共存します（実測）。接尾辞付き字面 `Ⰰ.alt`／`ⰰ.alt
`／`Ⰳ.alt`／`ⰳ.alt`／`Ⱄ.alt`／`Ⱔ.alt`／`ⱘ.alt`／`Ⰰ.init`／`ⰰ.vert` も入
らず post 名は `_2C00.alt`／`_2C30.alt`／`_2C03.alt`／`_2C33.alt`／`_2C1
4.alt`／`_2C24.alt`／`_2C58.alt`／`_2C00.init`／`_2C30.vert` です（実測
）。`ⰰ.vert` は字面 `ⰰ` と共存します（実測）。同じ字面の二重宣言は `TH05
0` です（実測）。

- **ブロックの残りも字面で入ります。** グラゴル文字ブロック U+2C00〜U+2C
5F の96件全ては `uniXXXX` の post 名で入ります（1回で実測）。結合グラゴ
ル文字 U+1E000〜U+1E02A の43件（未割り当ての隙間を含む）は post 名 `u1E0
00`〜`u1E02A` で Format 12 にだけ入り、Format 4 には入りません（実測）。
送り幅はコードポイントから自動では付きません。`Ⰰ`／`ⰰ`／`Ⰳ`／`ⰳ`／`Ⱄ`／`
Ⱔ`／`ⱘ` と結合文字 `𞀀` を `metrics` なしで幅800・lsb 150 の輪郭で宣言す
ると全て送り幅1100です（実測）。結合文字だからといって送り幅0が自動で付
くことはなく、変えるなら `metrics` に明示する必要があります。結合の制御
に使う U+200B（ZWSP）／U+200C（ZWNJ）／U+200D（ZWJ）は字面で入りますが `
zwsp`／`zwnj`／`zwj` は入りません（実測）。

- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と `ulCodePageRange` 0
／0 について、分離実測では `Ⰰ` 単独でどちらも0（`ⰰ`・`Ⰳ`・`ⰳ`・`Ⱄ`・`Ⱔ`
・`ⱘ` 単独でも0／0、`alpha` 単独でも0／0）、結合文字 `𞀀` 単独で `ulUnico
deRange` 0／0x02000000／0／0、`space` 単独で範囲ビット 0x1、ラテン `A`／
`a` 単独で 0x1 とコードページ 0x20000001 です（実測）。範囲ビットは `spa
ce` 由来です。グラゴル文字のコードページビットは立ちません。

- **`metrics` 省略は非対称な `ⰳ` だけずれます。** 全て省略しても警告なし
で生成され、他の送り幅は再現されますが、非対称な `ⰳ`（lsb／rsb 200／240
）だけ送り幅が1200から1160へ落ちます（実測）。`ⰳ` の送り幅4096は `TH202`
、700は `TH201`＋`TH202` で生成はされます（実測）。

- **アンカーは文字体系でなく形に合わせます。** `Baseline` は `ⰰ`／`Ⰳ`／`
ⰳ`／`Ⱄ`／`Ⱔ`／`ⱘ` で受け付けられ（6種とも `Contour[0].Extremes.Bottom`
の代替可。左部が y = 300 止まりの `Ⰳ` でも右縦棒が y = 0 に届くため可、
中央が −340 まで下りる `ⱘ` でも両側の縦棒が y = 0 で終わるため可）、下端
320で吊り下がる `Ⰰ` では `TH004` です（実測）。`CapHeight` は上端1720が
`head.yMax` になる `ⰰ` だけ受け付け（`Contour[0].Extremes.Top` の代替可
。大文字 `Ⰰ`／`Ⰳ` でも上端1560のため不可）、上端1560の他は `TH004` で、`
sCapHeight` は0のままです。`XHeight`／`Descender` は7種全て `TH004` です
（`Descender` は −340 の `ⱘ` でも）。`HorizontalBar.Middle` は `ⰳ`／`ⱘ`
で可（`Contour[0].Extremes.Bottom` の代替可）で、`Ⰰ`／`ⰰ`／`Ⰳ` は `TH068
`、`Ⱄ`／`Ⱔ` は `TH004`、`VerticalPair.Leftmost` は7種全てで可で `Contour
[0].Extremes.Left` の代替にもなります（実測）。例では全輪郭を `Extremes`
の Left／Bottom／Top で拘束して扱いを揃えています。

読み戻して確認した値: グリフ順は `['.notdef', 'uni2C00', 'uni2C30', 'uni
2C03', 'uni2C33', 'uni2C14', 'uni2C24', 'uni2C58', 'space']`、cmap は Fo
rmat 4／12 とも U+0020 とグラゴル7件の8件、外接矩形は `Ⰰ` (200, 320, 100
0, 1560)、`ⰰ` (200, 0, 1000, 1720)、`Ⰳ` (200, 0, 1000, 1560)、`ⰳ` (200,
0, 960, 1560)、`Ⱄ` (200, 0, 1000, 1560)、`Ⱔ` (200, 0, 1000, 1560)、`ⱘ` (
200, −340, 1000, 1560)、命令長はグリフ順に14／26／26／14／26／14／14バイ
ト、`hmtx` は7グリフとも (1200, 200)、`space` (512, 0) です。`head` 矩形
は (100, −340, 1000, 1720)（xMin は `.notdef`、yMin は `ⱘ`、xMax は幅100
0のグリフ、yMax は `ⰰ` 由来）、`hhea` の ascent／descent 1720／−340、`ad
vanceWidthMax` 1200、`OS/2` の `sTypoAscender`／`sTypoDescender` 1720／−
340、`usWinAscent`／`usWinDescent` 1720／340で、`sxHeight` と `sCapHeigh
t` はどちらも0です。出力に GSUB／GPOS／GDEF／COLR／CPAL テーブルはありま
せん。全体チェックサムは `0xB1B0AFBA`（1612バイト）です。実シェーパでの
大文字・小文字変換、結合グラゴル文字の配置、合字のシェーピング、ZWJ／ZWN
J による制御、結合アクセントの配置、フォールバックと、ラスタライザでの見
え方は未検証です。

## truesharp.toml.example

設定ファイルの雛形です。`truesharp.toml` にコピーして
使います（カレントディレクトリとソースのディレクトリから
上方探索されます）。トップレベル項目、`[modify]`、
`[modify.components]`、`[[modify.glyphs]]` の全項目が
コメント付きで書かれています。優先順位は CLI 引数 ＞
設定ファイル ＞ 既定値、相対パスは設定ファイルの
ディレクトリ基準です。詳細は
[`cli-reference.md`](cli-reference.md) の設定節を参照して
ください。
