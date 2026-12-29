# 第百七十二弾（compiler174）系統C: 例・文書

beta2保守モード。能動的FAIL掘りは行っていない。
版番号は7.1.0-beta2のまま、GA・凍結・完了宣言ではない。
仕様条項・beta2成果物・rc64凍結ZIPには触れていない。

## 追加した例と実測値

- 新規例 `examples/ogham-letters.tsharp` ＋
  `examples/outline-ogham.json`（オガム文字7種＋space。
  U+1680／U+1681／U+1682／U+1685／U+1690／U+169B／
  U+169C、space mark／letter beith／letter luis／
  letter nion／letter ailm／feather mark／reversed
  feather mark。輪郭は実演用多角形で、空白印も
  バインドが見えるよう意図的に描画）。
- 実行し exit 0・警告なし・生成1552バイト
  （全体チェックサム `0xB1B0AFBA`）。cmap Format 4／12
  とも8件、hmtxは7種とも (1200, 200)、`space` (512, 0)、
  命令長14／26／26／14／26／14／14、
  GSUB／GPOS／GDEF／COLR／CPALなしを読み戻しで確認。
- 実測して文書化した罠: 幹線への接続、羽根印による
  囲み、縦書き配置、合字のシェーピングは行われず、
  文字列名は死にグリフで部品が別々に入る。
  名前の罠は両方向（`beith`／`luis`／`nion`／`ailm`／
  `spacemark`／`feathermark`／`stemline`／`ng`／
  `pound` 等は入らず、`b`／`l`／`n`／`a` 等の1文字転写は
  ASCII、`alpha`／`beta`／`lambda`／`nu`／`pi`／
  `omega` はギリシャ、`mu` は U+00B5（muin ではない）、
  `aleph` は U+2135、`space` は U+0020（空白印
  U+1680 ではない）、`bracketleft`／`bracketright`／
  `bar` は U+005B／U+005D／U+007C、通貨名は他所へ入る）。
  ブロック全体 U+1680〜U+169F の32件が字面で入る。
  送り幅は自動で付かない（空白印・羽根印含む）。
  アンカーは形依存（`Baseline` は ` ` 以外可、
  `CapHeight` は `ᚁ` のみ可等）。

## 同期した文書

- `examples/README.md`、`docs/examples.md`、
  `docs/tutorial.md` 第2.48節（新設）、`docs/faq.md`。
- `MANIFEST.in`／`setup.py` の examples 追随を機械照合
  （examples 98件一致、setup.py EXAMPLES 97件＋README）。

## テスト

- 新規 `test_compiler174_examples_c.py` 140/140 PASS。

## 未検証事項

- 実シェーパでの幹線への接続、羽根印による囲み、
  縦書き配置、合字のシェーピング、ZWJ／ZWNJ による
  制御、結合アクセントの配置、フォールバックは未検証。
- ラスタライザでの描画は未検証。
