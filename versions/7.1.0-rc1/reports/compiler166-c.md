# 第百六十四弾（compiler166）系統C報告: 例・チュートリアル・FAQ

beta2保守モード。版番号は7.1.0-beta2のまま。
GA・凍結・完了宣言ではない。
push・ZIP・統合回帰はしていない。
他系統並行中のため `diag_catalog.py` やCLI本体は
編集していない。

## 新規例

- 新規例 `examples/gurmukhi-letters.tsharp`＋
  `examples/outline-gurmukhi.json`（未収録のグルムキー文字
  7種＋space。字面 `ਅ`／`ਆ`／`ਕ`／`ਰ`／`ਿ`／`੍`／`ੱ`
  ＝U+0A05／U+0A06／U+0A15／U+0A30／U+0A3F／U+0A4D／
  U+0A71、a／aa／ka／ra／母音記号 i／virama／addak）。
- 実際に実行し exit 0・警告なし・生成1588バイト
  （全体チェックサム `0xB1B0AFBA`）を実測。
  cmap Format 4／12とも8件（U+0020＋グルムキー7件）、
  グリフ順は `.notdef`＋`uni0A05`／`uni0A06`／
  `uni0A15`／`uni0A30`／`uni0A3F`／`uni0A4D`／
  `uni0A71`＋`space`、hmtxは7種とも (1200, 200)
  （母音記号・virama・addakも同じ。送り幅0は自動で
  付かない）、`space` (512, 0)、命令長26／26／14／14／
  26／14／14、GSUB／GPOS／GDEF／COLR／CPALなしを
  読み戻しで確認。
- 実測挙動のみ文書化した主な点:
  - 結合字（`ਕ੍ਕ`）・pairin（下接）形（`ਕ੍ਰ`／`ਕ੍ਹ`）・
    前置母音記号（`ਕਿ` の sihari）の並べ替え・addakに
    よる重子音（`ਪੱਕਾ`）・tippi／bindiの配置
    （`ਕੰ`／`ਕਂ`）・nukta列（`ਖ਼`／`ਲ਼`／`ਗ਼`）の合成は
    行われず、文字列名は死にグリフで部品が別々に入る。
  - 名前の罠は両方向。`gurmukhika`／`ka`／`tippi`／
    `addak`／`sihari`／`pairin`／`rupee`／母音記号名／
    `uni0A05` 等は入らず、`a`／`e`／`i`／`o`／`u`・
    `A`／`E`／`I`／`O`／`U` はASCIIへ、`zero`〜`nine`・
    約物名・`dollar`／`cent`／`sterling`／`Euro`／
    `yen` は他所へ入る。`uni0A05` と字面 `ਅ` の両宣言と
    同じ字面の二重宣言は `TH050`、接尾辞付き字面
    （`ਕ.half` 等）は入らない。
  - ブロック全体 U+0A00〜U+0A7F の128件（未割り当て
    含む）が字面で入る。送り幅は自動で付かず
    （母音記号・virama・addak含め1100）、ZWSP／ZWNJ／
    ZWJは字面のみ。`ulUnicodeRange` 0x1／
    `ulCodePageRange` 0 は `space` 由来で、グルムキー
    単独は0／0。`metrics` 省略は非対称な `ੱ` だけ
    1200→1170、送り幅4096は `TH202`、700は
    `TH201`＋`TH202`。
  - アンカーは形依存。`Baseline` は `ਕ` 以外可
    （`ਕ` は `TH004`）、`CapHeight` は `ਅ` のみ可、
    `XHeight`／`Descender` は全て `TH004`、
    `HorizontalBar.Middle` は `੍`／`ੱ` 可・
    `ਅ`／`ਆ`／`ਕ` は `TH068`・`ਰ`／`ਿ` は `TH004`、
    `VerticalPair.Leftmost` は全て可（代替形含め実測）。

## 文書同期

- `examples/README.md`、`docs/examples.md`
  （一覧表＋専用節）、`docs/tutorial.md`
  第2.40節（新設）、`docs/faq.md`（専用節）へ
  実測挙動のみ同期した。
- `MANIFEST.in`／`setup.py` の examples 追随を
  機械照合した（examples 82件一致。setup.py
  EXAMPLES 81件＝examples/ 82件−README.md、
  MANIFEST.in 82件＝examples/ 82件）。

## テスト

- 新規 `test_compiler166_examples_c.py`
  **131/131 PASS**（exit 0）。

## 未検証事項

- 実シェーパでの結合字・pairin形成、前置母音記号
  （sihari）の並べ替え、addakによる重子音、
  tippi／bindiの配置、nukta列の扱い、
  virama＋ZWJ／ZWNJの扱い、結合アクセントの配置、
  フォールバックは未検証。
- ラスタライザでの描画は未検証。
- 統合回帰・受け入れは系統Cでは実行していない
  （統合側の作業）。
