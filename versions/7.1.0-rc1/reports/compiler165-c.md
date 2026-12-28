# 第百六十三弾（compiler165）系統C報告: 例・チュートリアル・FAQ

beta2保守モード。版番号は7.1.0-beta2のまま。
GA・凍結・完了宣言ではない。
push・ZIP・統合回帰はしていない。
他系統並行中のため `diag_catalog.py` やCLI本体は
編集していない。

## 新規例

- 新規例 `examples/gujarati-letters.tsharp`＋
  `examples/outline-gujarati.json`（未収録のグジャラート文字
  7種＋space。字面 `અ`／`આ`／`ક`／`ર`／`િ`／`્`／`ળ`
  ＝U+0A85／U+0A86／U+0A95／U+0AB0／U+0ABF／U+0ACD／
  U+0AB3、a／aa／ka／ra／母音記号 i／virama／lla）。
- 実際に実行し exit 0・警告なし・生成1588バイト
  （全体チェックサム `0xB1B0AFBA`）を実測。
  cmap Format 4／12とも8件（U+0020＋グジャラート7件）、
  グリフ順は `.notdef`＋`uni0A85`／`uni0A86`／
  `uni0A95`／`uni0AB0`／`uni0ABF`／`uni0ACD`／
  `uni0AB3`＋`space`、hmtxは7種とも (1200, 200)
  （母音記号・viramaも同じ。送り幅0は自動で付かない）、
  `space` (512, 0)、命令長26／26／14／14／26／14／14、
  GSUB／GPOS／GDEF／COLR／CPALなしを読み戻しで確認。
- 実測挙動のみ文書化した主な点:
  - 結合字（`ક્ક`・`ક્ષ`・`જ્ઞ`）・repha（`ર્ક`）・
    前置母音記号（`કિ`）の並べ替え・二部構成母音記号
    （`કો` と `કેા`）・nukta列（`ડ઼`・`જ઼`）の合成は
    行われず、文字列名は死にグリフで部品が別々に入る。
  - 名前の罠は両方向。`gujaratika`／`ka`／`halant`／
    `om`／`rupee`／母音記号名／`uni0A85` 等は入らず、
    `a`／`e`／`i`／`o`／`u`・`A`／`E`／`I`／`O`／`U`
    はASCIIへ、`zero`〜`nine`・約物名・
    `dollar`／`cent`／`sterling`／`Euro`／`yen` は
    他所へ入る。`uni0A85` と字面 `અ` の両宣言と
    同じ字面の二重宣言は `TH050`、接尾辞付き字面
    （`ક.half` 等）は入らない。
  - ブロック全体 U+0A80〜U+0AFF の128件（未割り当て
    含む）が字面で入る。送り幅は自動で付かず
    （母音記号・virama含め1100）、ZWSP／ZWNJ／ZWJは
    字面のみ。`ulUnicodeRange` 0x1／
    `ulCodePageRange` 0 は `space` 由来で、グジャラート
    単独は0／0。`metrics` 省略は非対称な `ળ` だけ
    1200→1170、送り幅4096は `TH202`、700は
    `TH201`＋`TH202`。
  - アンカーは形依存。`Baseline` は `ક` 以外可
    （`ક` は `TH004`）、`CapHeight` は `અ` のみ可、
    `XHeight`／`Descender` は全て `TH004`、
    `HorizontalBar.Middle` は `્`／`ળ` 可・
    `અ`／`આ`／`ક` は `TH068`・`ર`／`િ` は `TH004`、
    `VerticalPair.Leftmost` は全て可（代替形含め実測）。

## 文書同期

- `examples/README.md`、`docs/examples.md`
  （一覧表＋専用節）、`docs/tutorial.md`
  第2.39節（新設）、`docs/faq.md`（専用節）へ
  実測挙動のみ同期した。
- `MANIFEST.in`／`setup.py` の examples 追随を
  機械照合した（examples 80件一致。setup.py
  EXAMPLES 79件＝examples/ 80件−README.md、
  MANIFEST.in 80件＝examples/ 80件）。

## テスト

- 新規 `test_compiler165_examples_c.py`
  **130/130 PASS**（exit 0）。

## 未検証事項

- 実シェーパでの結合字・repha形成、前置母音記号の
  並べ替え、二部構成母音記号の分割、nukta列の扱い、
  virama＋ZWJ／ZWNJの扱い、結合アクセントの配置、
  フォールバックは未検証。
- ラスタライザでの描画は未検証。
- 統合回帰・受け入れは系統Cでは実行していない
  （統合側の作業）。
