# 第百七十四弾（compiler176）系統C: 例・文書

beta2保守モード。能動的FAIL掘りは行っていない。
版番号は7.1.0-beta2のまま、GA・凍結・完了宣言ではない。
仕様書（spec/）・本体コードには触れていない。

## 追加した例と実測値

- 新規例 `examples/glagolitic-letters.tsharp` ＋
  `examples/outline-glagolitic.json`（グラゴル文字7種＋space。
  U+2C00／U+2C30／U+2C03／U+2C33／U+2C14／U+2C24／
  U+2C58、capital／small letter azu、capital／small
  letter glagoli、capital letter slovo、capital letter
  small yus、small letter big yus。輪郭は実演用多角形）。
- 実行し exit 0・警告なし・生成1612バイト
  （全体チェックサム `0xB1B0AFBA`）。cmap Format 4／12
  とも8件、hmtxは7種とも (1200, 200)、`space` (512, 0)、
  命令長14／26／26／14／26／14／14、
  GSUB／GPOS／GDEF／COLR／CPALなしを読み戻しで確認。
- 実測して文書化した罠: 大文字・小文字の対応付け、
  結合グラゴル文字（U+1E000等）の配置、合字の
  シェーピングは行われず、文字列名は死にグリフで
  部品が別々に入る。名前の罠は両方向（`azu`／
  `glagoli`／`slovo`／`smallyus`／`bigyus`／
  `glagolitic`／`capitalazu`／`combiningazu`／`titlo`／
  `zh`／`sht`／`pound`／`lev`／`kuna`／`denar`／
  `ruble` 等は入らず、1文字転写は ASCII、`alpha`／
  `beta`／`lambda`／`nu`／`pi`／`omega` はギリシャ、
  `mu` は U+00B5（small myslite ではない）、`aleph` は
  U+2135、`space` は U+0020、通貨名は他所へ入る）。
  ブロック全体 U+2C00〜U+2C5F の96件が字面で入り、
  結合グラゴル文字 U+1E000〜U+1E02A の43件は
  Format 12 にだけ入る。送り幅は自動で付かない
  （結合文字含む）。アンカーは形依存（`Baseline` は
  `Ⰰ` 以外可、`CapHeight` は `ⰰ` のみ可等）。

## 同期した文書

- `examples/README.md`、`docs/examples.md`、
  `docs/tutorial.md` 第2.50節（新設）、`docs/faq.md`。
- `MANIFEST.in`／`setup.py` の examples 追随を機械照合
  （examples 102件一致、setup.py EXAMPLES 101件＋README。
  内訳は `.tsharp` 52件・輪郭JSON 46件・その他4件）。

## テスト

- 新規 `test_compiler176_examples_c.py` 139/139 PASS。

## 未検証事項

- 実シェーパでの大文字・小文字変換、結合グラゴル
  文字の配置、合字のシェーピング、ZWJ／ZWNJ による
  制御、結合アクセントの配置、フォールバックは未検証。
- ラスタライザでの描画は未検証。
