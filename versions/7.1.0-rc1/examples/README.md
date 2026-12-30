# examples

TrueSharp 7.1.0（正式版、2026-12-30宣言）。対応範囲内で既知 FAIL はなく、範囲外は診断で安全に止まります。主張は証拠の範囲内です。その使用例です。対応範囲は現行の単一 `glyf`／CLI／Standalone UPEM 2048 に限定し、新機能は追加しません。
完成後の保守はベストエフォートであり、不具合修正中心です。次期版の約束はありません。
各ファイルの説明と実行コマンドは
[`../docs/examples.md`](../docs/examples.md)、
手順の解説は [`../docs/tutorial.md`](../docs/tutorial.md) を
参照してください。

必須用途3つ（1. チューリング完全で遊ぶ、2. ヒンティングを
楽にする、3. 既存フォントを改造する）には、それぞれ
`turing-sieve.trs`、`hint-ppem.tsharp`、
`modify-capitals.tsharp` が対応します。いずれも実際に CLI で
実行して成功を確認した例だけを置いています（確認範囲と
注意点は `docs/examples.md`）。

| ファイル | 内容 |
|---|---|
| `hello.tsharp` | Standalone 最小例（輪郭はプレースホルダ） |
| `standalone-H.tsharp` | 実輪郭入力と組み合わせる Standalone 宣言 |
| `outline-H.json` | 輪郭 JSON（仕様 1.1.2、`unitsPerEm` 2048） |
| `hint-H.tsharp` | Modify: 既存フォントの `H` へヒンティング追加 |
| `compute.trs` | 短形拡張子。`tape`／関数／`compute` の計算例 |
| `turing-sieve.trs` | 必須用途1: 篩の計算結果でグリフを変位させる |
| `hint-ppem.tsharp` | 必須用途2: `tokens`／`ConstrainTo`／`when (ppem)` 帯 |
| `modify-capitals.tsharp` | 必須用途3: Modify で複数グリフへ一括追加 |
| `font-metrics.tsharp` | Standalone の仕上げ: `metrics`／`kerning`／`[Render]` |
| `explicit-points.tsharp` | セレクタが合わない時の明示指定（`Extremes`／`raw_pt`） |
| `compose-acute.tsharp` | Standalone の複合グリフ（`compose`）と cmap バインド |
| `outline-compose.json` | `compose-acute.tsharp` 用の輪郭 JSON（`A`／`acute`／`space`） |
| `round-O.tsharp` | 曲線字形: オーバーシュートとカウンターを `Extremes` で拘束 |
| `outline-O.json` | `round-O.tsharp` 用の輪郭 JSON（`O`／`space`） |
| `lowercase-i-p.tsharp` | 小文字: `i` の分離した点と `p` のディセンダー |
| `outline-lowercase.json` | `lowercase-i-p.tsharp` 用の輪郭 JSON（`i`／`p`／`space`） |
| `punctuation.tsharp` | 約物: `period`／`comma`／`hyphen` の軸アンカーの違い |
| `outline-punctuation.json` | `punctuation.tsharp` 用の輪郭 JSON（`period`／`comma`／`hyphen`／`space`） |
| `tabular-digits.tsharp` | 数字: 等幅（tabular）のライニング数字 `one`／`seven` |
| `outline-digits.json` | `tabular-digits.tsharp` 用の輪郭 JSON（`one`／`seven`／`space`） |
| `fullwidth-kana.tsharp` | 全角かな: `あ`／`ー` の送り幅＝UPEM と字面名の cmap バインド |
| `outline-kana.json` | `fullwidth-kana.tsharp` 用の輪郭 JSON（`あ`／`ー`／`space`） |
| `combining-marks.tsharp` | 結合記号: `acutecomb`／`gravecomb` の送り幅0と原点左のインク |
| `outline-marks.json` | `combining-marks.tsharp` 用の輪郭 JSON（`acutecomb`／`gravecomb`／`space`） |
| `whitespace.tsharp` | 空白類: `space`／NBSP／en・em・figure・punctuation・thin space／ZWSP の送り幅と名前 |
| `outline-whitespace.json` | `whitespace.tsharp` 用の輪郭 JSON（全グリフ `contours: []`） |
| `astral-plane.tsharp` | 追加面（BMP外）: `𠀀`（U+20000）／`𝄞`（U+1D11E）と cmap Format 12 |
| `outline-astral.json` | `astral-plane.tsharp` 用の輪郭 JSON（`𠀀`／`𝄞`／`space`） |
| `arrows.tsharp` | 矢印: `arrowleft`／`arrowright`／`arrowup`／`arrowdown` の共通送り幅と軸セレクタ |
| `outline-arrows.json` | `arrows.tsharp` 用の輪郭 JSON（矢印4種／`space`） |
| `greek-letters.tsharp` | ギリシャ文字: `Delta`／`Omega`／`mu` がギリシャブロック外（U+2206／U+2126／U+00B5）へ入る名前の罠 |
| `outline-greek.json` | `greek-letters.tsharp` 用の輪郭 JSON（ギリシャ8種／`space`） |
| `math-operators.tsharp` | 数学演算子: `minus` が U+002D でなく U+2212 へ入る名前の罠と浮いたインクのアンカー |
| `outline-math.json` | `math-operators.tsharp` 用の輪郭 JSON（演算子8種／`space`） |
| `brackets.tsharp` | 括弧類: 背の高いインク（y = −300〜1700）と `Baseline`／`CapHeight` の形依存 |
| `outline-brackets.json` | `brackets.tsharp` 用の輪郭 JSON（括弧6種／`space`） |
| `currency-symbols.tsharp` | 通貨記号: `pound`／`euro` は入らず `sterling`／`Euro` が正解という名前の罠 |
| `outline-currency.json` | `currency-symbols.tsharp` 用の輪郭 JSON（通貨6種／`space`） |
| `cyrillic-letters.tsharp` | キリル文字: ASCII名（`Acy`／`afii10017`／`uni0410`）は入らず字面だけが入る＋ラテン同形字 |
| `outline-cyrillic.json` | `cyrillic-letters.tsharp` 用の輪郭 JSON（キリル7種／`space`） |
| `hebrew-letters.tsharp` | ヘブライ文字: 語末形（`ם`／`ן`）は別コードポイント、`alef` は入らず `aleph` は U+2135 へ入る名前の罠 |
| `outline-hebrew.json` | `hebrew-letters.tsharp` 用の輪郭 JSON（ヘブライ7種／`space`） |
| `arabic-letters.tsharp` | アラビア文字: 結合形は別コードポイントでなく表示形（U+FE8D 等）は別物、`beh`／`beh-ar`／`beh.init` は入らない名前の罠 |
| `outline-arabic.json` | `arabic-letters.tsharp` 用の輪郭 JSON（アラビア7種／`space`） |
| `devanagari-letters.tsharp` | デーヴァナーガリー文字: 半形・結合字は GSUB なしでは作られず、`kadeva`／`ka-deva`／`ka.half` は入らない名前の罠 |
| `outline-devanagari.json` | `devanagari-letters.tsharp` 用の輪郭 JSON（デーヴァナーガリー7種／`space`） |
| `thai-letters.tsharp` | タイ文字: 上下の母音記号・声調記号の配置は GPOS なしでは行われず、`kokai`／`ko-kai`／`baht` は入らない名前の罠 |
| `outline-thai.json` | `thai-letters.tsharp` 用の輪郭 JSON（タイ7種／`space`） |
| `hangul-syllables.tsharp` | ハングル音節: 字母合成は GSUB なしでは行われず、`ga`／`kiyeok`／`won` は入らない名前の罠 |
| `outline-hangul.json` | `hangul-syllables.tsharp` 用の輪郭 JSON（ハングル7種／`space`） |
| `georgian-letters.tsharp` | ジョージア文字: 大文字・書体間変換は GSUB なしでは行われず、`an`／`fi`／`lari` は入らない名前の罠 |
| `outline-georgian.json` | `georgian-letters.tsharp` 用の輪郭 JSON（ジョージア7種／`space`） |
| `armenian-letters.tsharp` | アルメニア文字: 合字置換（`ե`+`ւ`→`և`）は GSUB なしでは行われず、`ayb`／`ev`／`dram` は入らない名前の罠 |
| `outline-armenian.json` | `armenian-letters.tsharp` 用の輪郭 JSON（アルメニア7種／`space`） |
| `ethiopic-syllables.tsharp` | エチオピア文字: 音節合成・分解は GSUB なしでは行われず、`ha`／`wordspace`／`birr` は入らない名前の罠 |
| `outline-ethiopic.json` | `ethiopic-syllables.tsharp` 用の輪郭 JSON（エチオピア7種／`space`） |
| `runic-letters.tsharp` | ルーン文字: 結合ルーン合成は GSUB なしでは行われず、`fehu` は入らず `thorn`／`eth` はラテン側へ入る名前の罠 |
| `outline-runic.json` | `runic-letters.tsharp` 用の輪郭 JSON（ルーン7種／`space`） |
| `mongolian-letters.tsharp` | モンゴル文字: 文脈形・FVS・母音分離子は GSUB なしでは行われず縦書きメトリクスもなく、`mongoliana` は入らず `a`／`oe`／`zero` は他所へ入る名前の罠 |
| `outline-mongolian.json` | `mongolian-letters.tsharp` 用の輪郭 JSON（モンゴル7種／`space`） |
| `tibetan-letters.tsharp` | チベット文字: 下接字の積み重ね・母音記号配置は GSUB／GPOS なしでは行われず、`tibetanka`／`ka` は入らず `a`／`zero`／`period` は他所へ入る名前の罠 |
| `outline-tibetan.json` | `tibetan-letters.tsharp` 用の輪郭 JSON（チベット7種／`space`） |
| `lao-letters.tsharp` | ラーオ文字: 母音記号・声調記号の配置と前置母音の並べ替えは GSUB／GPOS なしでは行われず、`laoko`／`ko`／`kip` は入らず `o`／`zero`／`ellipsis` は他所へ入る名前の罠 |
| `outline-lao.json` | `lao-letters.tsharp` 用の輪郭 JSON（ラーオ7種／`space`） |
| `khmer-letters.tsharp` | クメール文字: 下接字（coeng）の結合・母音記号の配置は GSUB／GPOS なしでは行われず、`khmerka`／`ka`／`riel` は入らず `a`／`zero`／`colon` は他所へ入る名前の罠 |
| `outline-khmer.json` | `khmer-letters.tsharp` 用の輪郭 JSON（クメール7種／`space`） |
| `myanmar-letters.tsharp` | ミャンマー文字: kinzi・virama の重ね・medial の付着・母音記号の配置は GSUB／GPOS なしでは行われず、`myanmarka`／`ka`／`kyat` は入らず `a`／`zero`／`section` は他所へ入る名前の罠 |
| `outline-myanmar.json` | `myanmar-letters.tsharp` 用の輪郭 JSON（ミャンマー7種／`space`） |
| `sinhala-letters.tsharp` | シンハラ文字: al-lakuna の結合字（ZWJ 付き）・前置母音記号の並べ替え・母音記号の配置は GSUB／GPOS なしでは行われず、`sinhalaka`／`ka`／`rupee` は入らず `a`／`zero`／`cent` は他所へ入る名前の罠 |
| `outline-sinhala.json` | `sinhala-letters.tsharp` 用の輪郭 JSON（シンハラ7種／`space`） |
| `malayalam-letters.tsharp` | マラヤーラム文字: chandrakkala の結合字・chillu 形成・dot reph・前置母音記号の並べ替え・母音記号の配置は GSUB／GPOS なしでは行われず、`malayalamka`／`ka`／`rupee` は入らず `a`／`zero`／`cent`／`onehalf` は他所へ入る名前の罠 |
| `outline-malayalam.json` | `malayalam-letters.tsharp` 用の輪郭 JSON（マラヤーラム7種／`space`） |
| `cherokee-letters.tsharp` | チェロキー文字: 大小変換・音節分解は GSUB なしでは行われず小文字は2ブロックに分かれ、`cherokeega`／`ga` は入らず `a`／`A`／`mu`／`nu`／`dollar` は他所へ入る名前の罠 |
| `outline-cherokee.json` | `cherokee-letters.tsharp` 用の輪郭 JSON（チェロキー7種／`space`） |
| `bengali-letters.tsharp` | ベンガル文字: 結合字・repha・前置母音記号・二部構成母音記号・nukta 合成は GSUB なしでは行われず、`bengalika`／`ka`／`taka` は入らず `a`／`e`／`o`／`dollar` は他所へ入る名前の罠 |
| `outline-bengali.json` | `bengali-letters.tsharp` 用の輪郭 JSON（ベンガル7種／`space`） |
| `gujarati-letters.tsharp` | グジャラート文字: 結合字・repha・前置母音記号・二部構成母音記号・nukta 列は GSUB なしでは行われず、`gujaratika`／`ka`／`rupee` は入らず `a`／`e`／`o`／`dollar` は他所へ入る名前の罠 |
| `outline-gujarati.json` | `gujarati-letters.tsharp` 用の輪郭 JSON（グジャラート7種／`space`） |
| `gurmukhi-letters.tsharp` | グルムキー文字: 結合字・pairin 形・前置母音記号（sihari）・addak の重子音・tippi／bindi・nukta 列は GSUB なしでは行われず、`gurmukhika`／`ka`／`rupee` は入らず `a`／`e`／`o`／`dollar` は他所へ入る名前の罠 |
| `outline-gurmukhi.json` | `gurmukhi-letters.tsharp` 用の輪郭 JSON（グルムキー7種／`space`） |
| `oriya-letters.tsharp` | オリヤー文字: 結合字・下接形（phala）・前置母音記号・二部構成母音記号・candrabindu／anusvara／visarga・nukta 列は GSUB なしでは行われず、`oriyaka`／`ka`／`rupee` は入らず `a`／`e`／`o`／`onequarter`／`dollar` は他所へ入る名前の罠 |
| `outline-oriya.json` | `oriya-letters.tsharp` 用の輪郭 JSON（オリヤー7種／`space`） |
| `tamil-letters.tsharp` | タミル文字: 結合字（ksha・sri）・前置母音記号・二部構成母音記号・akh 列・au length mark 列は GSUB なしでは行われず、`tamilka`／`ka`／`rupee` は入らず `a`／`e`／`o`／`numbersign`／`dollar` は他所へ入る名前の罠 |
| `outline-tamil.json` | `tamil-letters.tsharp` 用の輪郭 JSON（タミル7種／`space`） |
| `kannada-letters.tsharp` | カンナダ文字: 結合字（ksha・jna・arkavattu）・母音記号の並べ替え／分解・anusvara／visarga は GSUB なしでは行われず、`kannadaka`／`ka`／`rupee` は入らず `a`／`e`／`o`／`dollar` は他所へ入る名前の罠 |
| `outline-kannada.json` | `kannada-letters.tsharp` 用の輪郭 JSON（カンナダ7種／`space`） |
| `telugu-letters.tsharp` | テルグ文字: 下接形（vattu）の結合字・母音記号の並べ替え／分解・anusvara／visarga は GSUB なしでは行われず、`teluguka`／`ka`／`rupee` は入らず `a`／`e`／`o`／`dollar` は他所へ入る名前の罠 |
| `outline-telugu.json` | `telugu-letters.tsharp` 用の輪郭 JSON（テルグ7種／`space`） |
| `syriac-letters.tsharp` | シリア文字: 結合形の選択・lamadh-alaph 合字・母音点・硬軟点の配置は GSUB／GPOS なしでは行われず、`syriacbeth`／`beth`／`pthaha` は入らず `aleph`／`a`／`dollar` は他所へ入る名前の罠 |
| `outline-syriac.json` | `syriac-letters.tsharp` 用の輪郭 JSON（シリア7種／`space`） |
| `thaana-letters.tsharp` | ター�ナ文字: fili の上下配置・sukun の配置・alifu 合成は GSUB／GPOS なしでは行われず、`thaanahaa`／`haa`／`abafili`／`rufiyaa` は入らず `a`／`alpha`／`mu`／`dollar` は他所へ入る名前の罠 |
| `outline-thaana.json` | `thaana-letters.tsharp` 用の輪郭 JSON（ター�ナ7種／`space`） |
| `nko-letters.tsharp` | ンンコ文字: 結合形の選択・声調記号／鼻音化記号の配置は GSUB／GPOS なしでは行われず、`nkoa`／`ba`／`shorthightone`／`dorome` は入らず `a`／`n`／`comma`／`franc` は他所へ入る名前の罠 |
| `outline-nko.json` | `nko-letters.tsharp` 用の輪郭 JSON（ンンコ7種／`space`） |
| `ogham-letters.tsharp` | オガム文字: 幹線への接続・羽根印による囲み・縦書き配置は GSUB／GPOS なしでは行われず、`beith`／`spacemark`／`feathermark`／`stemline` は入らず `b`／`space`／`bracketleft`／`bar` は他所へ入る名前の罠 |
| `outline-ogham.json` | `ogham-letters.tsharp` 用の輪郭 JSON（オガム7種／`space`） |
| `tifinagh-letters.tsharp` | ティフィナグ文字: 子音結合子による結合・区切り印の扱い・唇音化記号の配置は GSUB／GPOS なしでは行われず、`ya`／`separatormark`／`consonantjoiner` は入らず `a`／`space`／`colon`／`plus` は他所へ入る名前の罠 |
| `outline-tifinagh.json` | `tifinagh-letters.tsharp` 用の輪郭 JSON（ティフィナグ7種／`space`） |
| `glagolitic-letters.tsharp` | グラゴル文字: 大文字・小文字の対応付け・結合グラゴル文字の配置は GSUB／GPOS なしでは行われず、`azu`／`glagolitic`／`combiningazu` は入らず `a`／`A`／`mu`／`dollar` は他所へ入る名前の罠 |
| `outline-glagolitic.json` | `glagolitic-letters.tsharp` 用の輪郭 JSON（グラゴル7種／`space`） |
| `truesharp.toml.example` | 設定ファイルの雛形 |
