# Modify チェックサム検証 実装報告

- 対象: `modify/modify_proto.py` の `open_input`（仕様案 `modify-profile.md` §1.4）
- 方針: GA・凍結宣言はしない。acceptance 見出し（PASS 24 / 参照モデル範囲7 / FAIL 0）は変更していない。本テスト追加分は算入していない。
- 原本（`rc64-pre6/`）は未変更。外部出力なし。

## 実装内容

- `checksum_mismatches(data) -> list[str]` を追加。sfnt テーブルディレクトリを直接走査し、各エントリのチェックサムと実データ（4バイト境界まで0パディングした uint32 BE 加算）を照合する。
  - `head` テーブルは `checkSumAdjustment` フィールドを0として計算する（OpenType 規定）。`checkSumAdjustment` の値自体は検証対象に含めない（§1.4「除く」に対応。出力時に再計算される）。
  - ディレクトリ構造破損（エントリ範囲外、テーブルオフセット／長さのファイル範囲外、タグ重複、`numTables=0`）はチェックサム不一致とは別扱いで、許可フラグがあっても `TH070` で停止する。
- `open_input(path, allow_checksum_mismatch=False)`:
  - チェックサム不一致があれば既定で `TH070 UnsupportedFontProfile`（不一致タグ名を列挙）。
  - `allow_checksum_mismatch=True` の明示許可時のみ継続する。ただし構造が読めることは後段（fontTools 読込、必須テーブル、`unitsPerEm` 範囲）で従来どおり確認するため、許可はチェックサム不一致以外を免除しない。
- `ModifyConfig.allow_checksum_mismatch: bool = False` を追加し、`modify_file` が設定プロファイル経由で `open_input` へ渡す。`modify-profile.md` §2 の設定スキーマにも `allow_checksum_mismatch = false` を追記した。
- 許可継続した場合も出力チェックサムは fontTools 保存時に再計算される（全体チェックサム `0xB1B0AFBA` をテストで確認）。

## テスト

`modify/test_modify.py` へ8件追加し、全件再実行した。

- 追加分:
  - ディレクトリ側チェックサムフィールド破損 → `TH070`、明示許可で継続
  - テーブル実データ（`name` 内1バイト）破損 → `TH070`、許可なし `modify_file` も `TH070` で部分出力なし
  - 明示許可 `modify_file` 成功、出力全体チェックサム再計算＋FreeType受理
  - `head.checkSumAdjustment` のみの不一致は検証対象外（許可なしで受理）
  - テーブルオフセット範囲外は許可あっても `TH070`
- 結果: **74/74 PASS、0 FAIL、終了コード0**（従来66件＋新規8件。HarfBuzz／OTS 含む全件）。

## 影響・残件（隠蔽しない）

- `kit/patched/a01_a05_layout.py` は「チェックサム未検証のため dir_zero／dir_corrupt が受理される」ことを FAIL／LIMITATIONS として記録していた。本実装で当該入力は `TH070` になるが、同スクリプトは `snapshot()` が `TH070` 時に `ots` キーを返さないため、該当箇所（`snap['ots']` 参照）で `KeyError` となり異常終了する。並行作業中のファイルのため本作業では編集していない。`snap.get('ots')` への修正と LIMITATIONS 文面の更新が必要（FAIL解消として数える前に要再実行）。
- 実在フォントでチェックサムが元々不一致のもの（古い生成系等）は、既定では新たに `TH070` で止まるようになる。これは §1.4 の規定どおりだが、利用者には `allow_checksum_mismatch` の明示が必要になる挙動変更である。
- `loca` 単調性、`glyf` 途中切れ等の §1.4 の他の破損検出は本作業の範囲外で、従来どおり fontTools 読込失敗時の `TH070` に依存する部分が残る。
- True# コンパイラ連携、孤立参照の完全な静的証明は従来どおり未実装。
