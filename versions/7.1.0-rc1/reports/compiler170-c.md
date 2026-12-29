# 第百六十八弾（compiler170）系統C報告: 例・チュートリアル・FAQ

beta2保守モード「より良くなる方向」。能動的FAIL掘りは
していない。版番号は7.1.0-beta2のまま。
GA・凍結・完了宣言ではない。
統合（回帰全体・ZIP・push）はしていない。
他系統並行中のため `diag_catalog.py` やCLI本体は
編集していない。

## 新規例

- 新規例 `examples/telugu-letters.tsharp`＋
  `examples/outline-telugu.json`（既存88件に未収録の
  テルグ文字7種＋space。字面 `అ`／`ఆ`／`క`／`ర`／
  `ి`／`్`／`ఱ`＝U+0C05／U+0C06／U+0C15／U+0C30／
  U+0C3F／U+0C4D／U+0C31、a／aa／ka／ra／母音記号 i／
  virama／rra）。
- 実際に実行し exit 0・警告なし・生成1588バイト
  （全体チェックサム `0xB1B0AFBA`）を実測。
  cmap Format 4／12とも8件（U+0020＋テルグ7件）、
  グリフ順は `.notdef`＋`uni0C05`／`uni0C06`／
  `uni0C15`／`uni0C30`／`uni0C3F`／`uni0C4D`／
  `uni0C31`＋`space`、hmtxは7種とも (1200, 200)
  （母音記号・viramaも同じ。送り幅0は自動で
  付かない）、`space` (512, 0)、命令長26／26／14／14／
  26／14／14、GSUB／GPOS／GDEF／COLR／CPALなしを
  読み戻しで確認。
- 実測挙動のみ文書化した主な点:
  - 結合字（`క్క`・`క్ష` ksha・`జ్ఞ` jna、下接形
    vattu）・ra+virama（`ర్క`）・母音記号の
    並べ替え／分割／配置（`కి`／`కె`／`కొ`／`కౌ`。
    U+0C48→U+0C46+U+0C56 の分解関係の合成・分解
    含む）・anusvara／visarga 列（`కం`／`కః`）の
    合成は行われず、文字列名は死にグリフ
    （`_0C15_0C4D_0C15` 等）で部品が別々に入る。
  - 名前の罠は両方向。`teluguka`／`ka`／`virama`／
    `vattu`／`ksha`／`jna`／`rupee`／母音記号名／
    `lengthmark`／`uni0C05` 等は入らず、
    `a`／`e`／`i`／`o`／`u`・`A`／`E`／`I`／`O`／`U`
    はASCIIへ、`zero`〜`nine`・約物名・`dollar`／
    `cent`／`sterling`／`Euro`／`yen` は他所へ入る。
    `uni0C05` と字面 `అ` の両宣言と同じ字面の二重宣言
    は `TH050`、接尾辞付き字面（`క.half` 等）は
    入らない。
  - ブロック全体 U+0C00〜U+0C7F の128件（未割り当て
    含む）が字面で入る（2回に分けて実測）。送り幅は
    自動で付かず（母音記号・virama・anusvara含め
    1100）、ZWSP／ZWNJ／ZWJは字面のみ。
    `ulUnicodeRange` 0x1／`ulCodePageRange` 0 は
    `space` 由来で、テルグ単独は0／0。
    `metrics` 省略は非対称な `ఱ`（lsb／rsb 200／240）
    だけ1200→1160、送り幅4096は `TH202`、700は
    `TH201`＋`TH202` で生成される。
  - アンカーは形依存。`Baseline` は `క`（下端320）
    以外可（`క` は `TH004`）、`CapHeight` は上端1720
    の `అ` のみ可、`XHeight`／`Descender` は全て
    `TH004`、`HorizontalBar.Middle` は `ఆ`／`్`／`ఱ`
    可・`అ`／`క` は `TH068`・`ర`／`ి` は `TH004`、
    `VerticalPair.Leftmost` は全て可（代替形含め実測）。

## 文書同期

- `examples/README.md`、`docs/examples.md`
  （一覧表＋専用節）、`docs/tutorial.md`
  第2.44節（新設）、`docs/faq.md`（専用節）へ
  実測挙動のみ同期した。
- `MANIFEST.in`／`setup.py` の examples 追随を
  機械照合した（examples 90件一致。setup.py
  EXAMPLES 89件＝examples/ 90件−README.md、
  MANIFEST.in 90件＝examples/ 90件）。
- 生成した `.ttf` 等の副産物は残していない
  （並行生成されていた `examples/hello.ttf` は
  除去した）。

## テスト

- 新規 `test_compiler170_examples_c.py`
  **134/134 PASS**（exit 0）。

## 未検証事項

- 実シェーパでの結合字（下接形・ksha・jna含む）
  形成、ra+virama の形、母音記号の並べ替え・
  分解／合成・配置、anusvara／visarga／nuktaの扱い、
  virama＋ZWJ／ZWNJの扱い、結合アクセントの配置、
  フォールバックは未検証。
- ラスタライザでの描画は未検証。
- 統合回帰・受け入れは系統Cでは実行していない
  （統合側の作業）。
