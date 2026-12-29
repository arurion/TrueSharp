# 第百七十一弾（compiler173）系統C: 例・文書

beta2保守モード。能動的FAIL掘りは行っていない。
版番号は7.1.0-beta2のまま、GA・凍結・完了宣言ではない。
仕様条項・beta2成果物・rc64凍結ZIPには触れていない。

## 追加した例と実測値

- 新規例 `examples/nko-letters.tsharp` ＋
  `examples/outline-nko.json`（ンンコ文字7種＋space。
  U+07CA／U+07D3／U+07DE／U+07DF／U+07EB／U+07F2／
  U+07F4、letter a／ba／ka／la／combining short high
  tone／combining nasalization mark／high tone
  apostrophe。輪郭は実演用多角形）。
- 実行し exit 0・警告なし・生成1592バイト
  （全体チェックサム `0xB1B0AFBA`）。cmap Format 4／12
  とも8件、hmtxは7種とも (1200, 200)、`space` (512, 0)、
  命令長26／26／14／14／26／14／14、
  GSUB／GPOS／GDEF／COLR／CPALなしを読み戻しで確認。
- 実測して文書化した罠: 結合形の選択、声調記号・
  鼻音化記号の配置、声調アポストロフィ・lajanyalan・
  dantayalan の合字、右から左への並べ替えは行われず、
  文字列名は死にグリフで部品が別々に入る。
  名前の罠は両方向（`nkoa`／`ba`／`shorthightone`／
  `nasalization`／`dorome`／`taman` 等は入らず、
  `a`／`A`／`n`／`N` は ASCII、`alpha`／`nu`／`pi`／
  `omega` はギリシャ、`mu` は U+00B5、`aleph` は
  U+2135、`comma`／`exclam` は U+002C／U+0021、
  `franc` は U+20A3、通貨名は他所へ入る）。
  ブロック全体 U+07C0〜U+07FF の64件が字面で入る。
  送り幅は自動で付かない（結合記号含む）。
  アンカーは形依存（`Baseline` は `ߞ` 以外可、
  `CapHeight` は `ߊ` のみ可等）。

## 同期した文書

- `examples/README.md`、`docs/examples.md`、
  `docs/tutorial.md` 第2.47節（新設）、`docs/faq.md`。
- `MANIFEST.in`／`setup.py` の examples 追随を機械照合
  （examples 96件一致、setup.py EXAMPLES 95件＋README）。

## テスト

- 新規 `test_compiler173_examples_c.py` 142/142 PASS。
  （初回実行では VerticalPair 4件が rc=3 でFAILしたが、
  個別再現では再現せず、再実行で全PASS。並行作業中の
  一時的な影響とみられるため、数値は再実行の実測。）

## 未検証事項

- 実シェーパでの結合形の選択、声調記号・鼻音化記号の
  配置、声調アポストロフィ・lajanyalan・dantayalan の
  扱い、合字のシェーピング、ZWJ／ZWNJ による制御、
  右から左への並べ替え、フォールバックは未検証。
- ラスタライザでの描画は未検証。
