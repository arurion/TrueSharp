# 第百七十三弾（compiler175）系統C: 例・文書

beta2保守モード。能動的FAIL掘りは行っていない。
版番号は7.1.0-beta2のまま、GA・凍結・完了宣言ではない。
仕様条項・beta2成果物・rc64凍結ZIPには触れていない。

## 追加した例と実測値

- 新規例 `examples/tifinagh-letters.tsharp` ＋
  `examples/outline-tifinagh.json`（ティフィナグ文字7種＋space。
  U+2D30／U+2D31／U+2D33／U+2D3B／U+2D49／U+2D70／
  U+2D7F、letter ya／letter yab／letter yag／
  letter yey／letter yi／separator mark／
  consonant joiner。輪郭は実演用多角形で、区切り印・
  子音結合子もバインドが見えるよう意図的に描画）。
- 実行し exit 0・警告なし・生成1592バイト
  （全体チェックサム `0xB1B0AFBA`）。cmap Format 4／12
  とも8件、hmtxは7種とも (1200, 200)、`space` (512, 0)、
  命令長14／26／26／14／26／14／14、
  GSUB／GPOS／GDEF／COLR／CPALなしを読み戻しで確認。
- 実測して文書化した罠: 子音結合子による結合、区切り印の
  扱い、唇音化記号の配置、合字のシェーピングは行われず、
  文字列名は死にグリフで部品が別々に入る。
  名前の罠は両方向（`ya`／`yab`／`yag`／`yey`／`yi`／
  `separatormark`／`consonantjoiner`／`joiner`／
  `separator`／`tifinagh`／`gh`／`kh`／`zh`／`sh`／
  `pound`／`dirham`／`dinar` 等は入らず、`a`／`b`／
  `g`／`e`／`i` 等の1文字転写は ASCII、`alpha`／`beta`／
  `lambda`／`nu`／`pi`／`omega` はギリシャ、`mu` は
  U+00B5（yam ではない）、`aleph` は U+2135、`space` は
  U+0020、`colon`／`plus` は U+003A／U+002B（いずれも
  区切り印 U+2D70 ではない）、通貨名は他所へ入る）。
  ブロック全体 U+2D30〜U+2D7F の80件が字面で入る。
  送り幅は自動で付かない（区切り印・子音結合子含む）。
  アンカーは形依存（`Baseline` は `ⴰ` 以外可、
  `CapHeight` は `ⴱ` のみ可等）。

## 同期した文書

- `examples/README.md`、`docs/examples.md`、
  `docs/tutorial.md` 第2.49節（新設）、`docs/faq.md`。
- `MANIFEST.in`／`setup.py` の examples 追随を機械照合
  （examples 100件一致、setup.py EXAMPLES 99件＋README。
  内訳は `.tsharp` 51件・輪郭JSON 45件・その他4件）。

## テスト

- 新規 `test_compiler175_examples_c.py` 139/139 PASS。
  （初回実行は並行系統によるコアファイル更新と重なり
  138/139、更新後に再実行して139/139を確認。）

## 未検証事項

- 実シェーパでの子音結合子による結合、区切り印の扱い、
  唇音化記号の配置、合字のシェーピング、ZWJ／ZWNJ による
  制御、結合アクセントの配置、フォールバックは未検証。
- ラスタライザでの描画は未検証。
