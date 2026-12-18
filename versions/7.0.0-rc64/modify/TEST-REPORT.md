# Modify Profile テスト報告（I08）

- 実行日: 2026-12-17
- 実行コマンド: `python3 test_modify.py`（本ディレクトリ）
- 環境: Python 3.12.3、fontTools 4.46.0、libfreetype.so.6（ctypes 経由）
- 入力フォント: DejaVuSans.ttf（UPEM 2048、既存 fpgm/prep/cvt、複合グリフ、GPOS/GSUB/GDEF/kern あり）
- 結果: **49/49 PASS、0 FAIL**（終了コード 0）

## 検証できたこと

| 差分 | 内容 | 結果 |
|---|---|---|
| B01 | OTTO／ttcf／wOF2 入力が `TH070` | PASS |
| B03 | gid／name／unicode 解決、不一致が `TH072`、未収録が `TH071` | PASS |
| B04/B14 | `name`、`OS/2`、`hhea`、`cmap`、`GPOS`、`GSUB`、`GDEF`、`kern` の生バイト保持、unitsPerEm 保持 | PASS |
| B05 | 複合グリフのコンポーネント・フラグ保持。SCALE は合成フォントで変換値と生フラグ `0x0008` の保持を確認 | PASS（合成） |
| B06 | cast 一般化式の 2048 帰着、1000 UPEM での値、帯域 20/10、非2048 計画 | PASS |
| B07 | 実頂点数に Phantom Points を含めない（'A' = 11点） | PASS |
| B08 | 孤立参照のある Replace は `TH073`、既存命令なしフォントでは Replace 成功し旧命令残存なし | PASS |
| B09/B10 | Keep＋Append で cvt 追加、BaseFDEF=8／BaseCVT=255／BaseStorage=153、maxp 更新 | PASS |
| B11 | prep・グリフ命令の追加部先頭に GS 正規初期化列（29バイト）が入る | PASS |
| B12 | stab 共存不可が `TH073`、relocate 明示で専用スロット割当 | PASS |
| B13 | 全体チェックサム `0xB1B0AFBA`、`head.modified` 保持 | PASS |
| B15 | 入力ハッシュ不変、失敗時に部分出力なし、同一パス指定が `TH073` | PASS |
| B10/TH113 | Storage 資源超過が `TH113` | PASS |
| I08 | FreeType で append／replace／scaled 出力を読み込み、'A' を 16ppem で `FT_LOAD_DEFAULT` と `FT_LOAD_PEDANTIC` 描画 | PASS |

## FAIL・未検証（隠蔽しない）

- **FAIL（未検証）: HarfBuzz／OTS 受理**。この環境に `ots-sanitize`、`hb-shape`、`uharfbuzz` がないため未検証。合格として扱わない。
- **FAIL（未実装）: `gasp` replace**。プロトタイプは `TH073` で止める。仕様案 §2・§6.1 には定義済み。
- **未検証: XY_SCALE／2x2 複合**。テストフォントに該当グリフがなく、SCALE のみ合成で確認した。
- **未検証: 実在の 1000 UPEM フォント**。B06 は式の単体確認と `unitsPerEm` を書き換えた合成複製での計画確認まで。実フォントでの描画照合は未実施。
- **未実装: True# コンパイラ連携**。プロトタイプは生成コードを `Payload` バイト列で受け取る。オフセット適用済みコードの生成、セレクタ抽出、孤立参照の完全な静的証明（現状は保守的に `TH073`）は対象外。
- **未検証: チェックサム不一致入力の許可継続**（仕様案 §1.4）。プロトタイプは未実装。

## 注意

- fontTools は複合コンポーネントの scale フラグを `transform` 行列へ展開して保持するため、オブジェクト上の `flags` には `0x0008` が残らない。生バイトでは保持されていることを別途確認した（flags=0x102e）。
- 保持対象テーブルのバイト保持は、fontTools が未アクセスのテーブルを生データのまま書き出すことに依存している。対象テーブルへアクセスする変更を加える場合は再検証が必要。

## 第3段階追記（2026-12-17）

残FAIL M02/M04/M06/M07/M08 に対応し、テストは **66/66 PASS、0 FAIL** になった。

- M02 `gasp` replace: `Payload.gasp=[(rangeMaxPPEM, behavior), ...]` を実装。Version 1 で置換、既定 keep では生バイト保持、内容未指定・behavior 不正（下位4ビット外）は `TH073`、空リストはテーブル削除。
- M08 可変フォント: `fvar` テーブルを持つ合成フォント入力が `TH070` で診断されることを確認（実在可変フォントは手元になく合成）。
- M06 XY_SCALE／2x2: 合成複合で生フラグ `0x0040`／`0x0080` と変換行列の保持、FreeType 受理を確認（実在フォントの該当グリフではない）。
- M04 実在1000 UPEM: NotoSans-Regular.ttf（UPEM 1000、既存 fpgm/prep/cvt/gasp あり）で Keep＋Append し、UPEM保持・計画（BaseCVT=150、BaseStorage=252）・チェックサム・FreeType受理を確認。
- M07 HarfBuzz／OTS: 監査venvの uharfbuzz で入力・出力の整形結果（グリフID・送り・オフセット）が一致。OTS は公開配布物 ots-9.2.0 を `kit/tools/ots-build/` で構築した `ots-sanitize` で append 出力が受理された。

残る留保: True# コンパイラ連携、孤立参照の完全な静的証明、チェックサム不一致入力の許可継続は未実装のまま。XY_SCALE／2x2 と fvar は合成フォントでの確認であり、実在フォントでの確認ではない。

## チェックサム検証追記（2026-12-17）

§1.4 のチェックサム不一致入力を実装した。`open_input` がディレクトリ／テーブルチェックサムを照合し、不一致は既定で `TH070`、設定プロファイルの `allow_checksum_mismatch` 明示許可時のみ継続する（構造破損は許可あっても `TH070`）。テスト8件追加で **74/74 PASS、0 FAIL**。詳細は `../reports/modify-checksum-fix.md`。上記の「チェックサム不一致入力の許可継続は未実装」は本追記で解消。
