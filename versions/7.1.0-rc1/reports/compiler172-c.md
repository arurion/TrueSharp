# 第百七十弾（compiler172）系統C: 例・文書

beta2保守モード。能動的FAIL掘りは行っていない。
版番号は7.1.0-beta2のまま、GA・凍結・完了宣言ではない。
仕様条項・beta2成果物・rc64凍結ZIPには触れていない。

## 追加した例と実測値

- 新規例 `examples/thaana-letters.tsharp` ＋
  `examples/outline-thaana.json`（ター�ナ文字7種＋space。
  U+0780／U+0781／U+0782／U+0784／U+07A6／U+07A8／
  U+07B0、haa／shaviyani／noonu／baa／abafili／
  ibifili／sukun。輪郭は実演用多角形）。
- 実行し exit 0・警告なし・生成1572バイト
  （全体チェックサム `0xB1B0AFBA`）。cmap Format 4／12
  とも8件、hmtxは7種とも (1200, 200)、`space` (512, 0)、
  命令長26／26／14／14／26／14／14、
  GSUB／GPOS／GDEF／COLR／CPALなしを読み戻しで確認。
- 実測して文書化した罠: 母音記号（fili）の上下配置、
  sukun の配置、alifu を母音の担い手にする合成、
  結合・合字のシェーピング、右から左への並べ替えは
  行われず、文字列名は死にグリフで部品が別々に入る。
  名前の罠は両方向（`thaanahaa`／`haa`／`abafili`／
  `sukun`／`dhivehi`／`rufiyaa` 等は入らず、`a`／`A` は
  ASCII、`alpha`／`nu`／`pi`／`omega` はギリシャ、
  `mu` は U+00B5、`aleph` は U+2135、通貨名は他所へ
  入る）。ブロック全体 U+0780〜U+07BF の64件が字面で
  入る。送り幅は自動で付かない（fili・sukun 含む）。
  アンカーは形依存（`Baseline` は `ނ` 以外可、
  `CapHeight` は `ހ` のみ可等）。

## 同期した文書

- `examples/README.md`、`docs/examples.md`、
  `docs/tutorial.md` 第2.46節（新設）、`docs/faq.md`。
- `MANIFEST.in`／`setup.py` の examples 追随を機械照合
  （examples 94件一致、setup.py EXAMPLES 93件＋README）。

## テスト

- 新規 `test_compiler172_examples_c.py` 139/139 PASS。

## 未検証事項

- 実シェーパでの fili の上下配置、sukun の配置、
  alifu を母音の担い手にする合成、結合・合字の
  シェーピング、ZWJ／ZWNJ による制御、右から左への
  並べ替え、フォールバックは未検証。
- ラスタライザでの描画は未検証。
