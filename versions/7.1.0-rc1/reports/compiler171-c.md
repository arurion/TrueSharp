# 第百六十九弾（compiler171）トラックC: 例・文書

beta2保守モード。能動的FAIL掘りは再開していない。
版番号は7.1.0-beta2のまま、GA・凍結・完了宣言ではない。
仕様条項・beta2成果物・rc64凍結ZIPには触れていない。

## 追加した例と実測値

- 新規例 `examples/syriac-letters.tsharp` ＋
  `examples/outline-syriac.json`（シリア文字7種＋space。
  U+0710／U+0712／U+0715／U+0718／U+0724／U+0730／
  U+0741、alaph／beth／dalath／waw／final semkath／
  pthaha above／qushshaya。輪郭は実演用多角形）。
- 実行し exit 0・警告なし・生成1612バイト
  （全体チェックサム `0xB1B0AFBA`）。cmap Format 4／12
  とも8件、hmtxは7種とも (1200, 200)、`space` (512, 0)、
  命令長26／26／14／14／14／26／14、
  GSUB／GPOS／GDEF／COLR／CPALなしを読み戻しで確認。
- 実測して文書化した罠: 結合形（初期形・中間形・
  末尾形・孤立形）の選択、lamadh-alaph合字、母音点・
  硬軟点・2点の配置、右から左への並べ替えは行われず、
  文字列名は死にグリフで部品が別々に入る。名前の罠は
  両方向（`syriacbeth`／`beth`／`alaph` 等は入らず、
  `aleph` だけ U+2135 へ入る等）。ブロック全体
  U+0700〜U+074F の80件が字面で入る。送り幅は自動で
  付かない。アンカーは形依存（`Baseline` は `ܕ` 以外可、
  `CapHeight` は `ܐ` のみ可等）。

## 同期した文書

- `examples/README.md`、`docs/examples.md`、
  `docs/tutorial.md` 第2.45節（新設）、`docs/faq.md`。
- `MANIFEST.in`／`setup.py` の examples 追随を機械照合
  （examples 92件一致）。

## テスト

- 新規 `test_compiler171_examples_c.py` 136/136 PASS。

## 未検証事項

- 実シェーパでの結合形選択、lamadh-alaph合字、母音点・
  硬軟点・2点の配置、ZWJ／ZWNJによる結合制御、
  右から左への並べ替え、フォールバックは未検証。
- ラスタライザでの描画は未検証。
