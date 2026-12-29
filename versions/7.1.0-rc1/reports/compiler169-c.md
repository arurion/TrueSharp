# 第百六十七弾（compiler169）系統C報告: 例・チュートリアル・FAQ

beta2保守モード「より良くなる方向」。能動的FAIL掘りは
していない。版番号は7.1.0-beta2のまま。
GA・凍結・完了宣言ではない。
統合（回帰全体・ZIP・push）はしていない。
他系統並行中のため `diag_catalog.py` やCLI本体は
編集していない。

## 新規例

- 新規例 `examples/kannada-letters.tsharp`＋
  `examples/outline-kannada.json`（既存86件に未収録の
  カンナダ文字7種＋space。字面 `ಅ`／`ಆ`／`ಕ`／`ರ`／
  `ಿ`／`್`／`ಱ`＝U+0C85／U+0C86／U+0C95／U+0CB0／
  U+0CBF／U+0CCD／U+0CB1、a／aa／ka／ra／母音記号 i／
  virama／rra）。
- 実際に実行し exit 0・警告なし・生成1588バイト
  （全体チェックサム `0xB1B0AFBA`）を実測。
  cmap Format 4／12とも8件（U+0020＋カンナダ7件）、
  グリフ順は `.notdef`＋`uni0C85`／`uni0C86`／
  `uni0C95`／`uni0CB0`／`uni0CBF`／`uni0CCD`／
  `uni0CB1`＋`space`、hmtxは7種とも (1200, 200)
  （母音記号・viramaも同じ。送り幅0は自動で
  付かない）、`space` (512, 0)、命令長26／26／14／14／
  26／14／14、GSUB／GPOS／GDEF／COLR／CPALなしを
  読み戻しで確認。
- 実測挙動のみ文書化した主な点:
  - 結合字（`ಕ್ಕ`・`ಕ್ಷ` ksha・`ಜ್ಞ` jna）・arkavattu
    （`ರ್ಕ`）・母音記号の並べ替え／分割／配置
    （`ಕಿ`／`ಕೆ`／`ಕೊ`／`ಕೌ`。U+0CCA→U+0CC6+U+0CC2、
    U+0CCB／U+0CC7／U+0CC8／U+0CC0 の length mark
    （U+0CD5／U+0CD6）との分解関係の合成・分解含む）・
    anusvara／visarga 列（`ಕಂ`／`ಕಃ`）の合成は
    行われず、文字列名は死にグリフ
    （`_0C95_0CCD_0C95` 等）で部品が別々に入る。
  - 名前の罠は両方向。`kannadaka`／`ka`／`virama`／
    `arkavattu`／`ksha`／`jna`／`rupee`／母音記号名／
    `lengthmark`／`uni0C85` 等は入らず、
    `a`／`e`／`i`／`o`／`u`・`A`／`E`／`I`／`O`／`U`
    はASCIIへ、`zero`〜`nine`・約物名・`dollar`／
    `cent`／`sterling`／`Euro`／`yen` は他所へ入る。
    `uni0C85` と字面 `ಅ` の両宣言と同じ字面の二重宣言
    は `TH050`、接尾辞付き字面（`ಕ.half` 等）は
    入らない。
  - ブロック全体 U+0C80〜U+0CFF の128件（未割り当て
    含む）が字面で入る（2回に分けて実測）。送り幅は
    自動で付かず（母音記号・virama・anusvara含め
    1100）、ZWSP／ZWNJ／ZWJは字面のみ。
    `ulUnicodeRange` 0x1／`ulCodePageRange` 0 は
    `space` 由来で、カンナダ単独は0／0。
    `metrics` 省略は非対称な `ಱ`（lsb／rsb 200／220）
    だけ1200→1180、送り幅4096は `TH202`、700は
    `TH201`＋`TH202` で生成される。
  - アンカーは形依存。`Baseline` は `ಕ`（下端340）
    以外可（`ಕ` は `TH004`）、`CapHeight` は上端1740
    の `ಅ` のみ可、`XHeight`／`Descender` は全て
    `TH004`、`HorizontalBar.Middle` は `್`／`ಱ` 可・
    `ಅ`／`ಆ`／`ಕ` は `TH068`・`ರ`／`ಿ` は `TH004`、
    `VerticalPair.Leftmost` は全て可（代替形含め実測）。

## 文書同期

- `examples/README.md`、`docs/examples.md`
  （一覧表＋専用節）、`docs/tutorial.md`
  第2.43節（新設）、`docs/faq.md`（専用節）へ
  実測挙動のみ同期した。
- `MANIFEST.in`／`setup.py` の examples 追随を
  機械照合した（examples 88件一致。setup.py
  EXAMPLES 87件＝examples/ 88件−README.md、
  MANIFEST.in 88件＝examples/ 88件）。
- 生成した `.ttf` 等の副産物は残していない
  （並行生成されていた `examples/hello.ttf` は
  除去した）。

## テスト

- 新規 `test_compiler169_examples_c.py`
  **134/134 PASS**（exit 0）。

## 未検証事項

- 実シェーパでの結合字（ksha・jna・arkavattu含む）
  形成、母音記号の並べ替え・分解／合成・配置、
  anusvara／visarga／nuktaの扱い、
  virama＋ZWJ／ZWNJの扱い、結合アクセントの配置、
  フォールバックは未検証。
- ラスタライザでの描画は未検証。
- 統合回帰・受け入れは系統Cでは実行していない
  （統合側の作業）。
