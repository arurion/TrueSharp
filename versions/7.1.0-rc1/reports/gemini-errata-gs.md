# Gemini指摘 errata: §5.7.7.3 Graphics State初期化列

- 日付: 2026-12-18
- 対象: 7.1.0-rc1（7.0.0-rc64限定凍結版は変更しない。凍結ZIP SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574` 不変を確認）
- GA宣言ではない。

## 指摘（検証済み・正しい）

rc64 §5.7.7.3表と `modify_proto.py` の `GS_INIT`（29バイト）が一致して誤っていた。

1. 表記: 1要素プッシュを `PUSHB[1] 1` / `PUSHW[1] 64` と表記。
   §4.4構文では `PUSHB[n]` は n+1 要素であり、正しくは `PUSHB[0]`。
   実装バイト列自体は `0xB0`（PUSHB[0]）で、コメントが誤り。
2. 即値: `SCVTCI=1` / `SSWCI=1`。OpenType標準既定値・
   `RestoreDefaultGS` は `SCVTCI=68`（17/16px）/ `SSWCI=0`。
3. 丸め: `RTDG[]`（Round to Double Grid, 0x3D）で「グリッド丸め」と記載。
   正しくは `RTG[]`（Round to Grid, 0x18）。

加えて旧列は RP0–RP2・SCANCTRL・SCANTYPE を初期化しておらず、
「既存コードが残したGSに依存しない」という目的に対して不完全だった。

## 修正（7.1作業場のみ）

- 作業場へ仕様コピー（`spec/truesharp-spec-7.1.0-rc1-draft.md`）、
  Modify一式（`modify/`）、kit patched（`kit/patched/`、ftrun等バイナリ含む）
  を rc64-revision からコピーしてから修正した。
- §5.7.7.3表（仕様・`modify/modify-profile.md` 双方）を
  `RestoreDefaultGS`（§5.3(3)・§5.5.3(8)、42バイト）と同一列へ差し替え:
  `SVTCA[1]; RTG[]; FLIPON[]; PUSHB[0] 1; SZPS[]; PUSHB[0] 1; SLOOP[];`
  `PUSHB[0] 9; SDB[]; PUSHB[0] 3; SDS[]; PUSHB[0] 64; SMD[];`
  `PUSHB[0] 68; SCVTCI[]; PUSHB[0] 0; SSWCI[]; PUSHB[0] 0; SSW[];`
  `PUSHB[0] 0; SRP0[]; PUSHB[0] 0; SRP1[]; PUSHB[0] 0; SRP2[];`
  `PUSHB[0] 0; SCANCTRL[]; PUSHB[0] 0; SCANTYPE[];`
  errataである旨を表直下に明記。
- `modify/modify_proto.py` の `GS_INIT` を同42バイト列へ差し替え
  （`fullpath.restore_default_gs()` とバイト一致）。
- 影響: Keep+Append追加部が prep・グリフごとに +13バイト。
  命令長・スタックピーク算定は `len(GS_INIT)` 経由のため自動追随
  （境界テスト含め回帰で確認）。

## テスト・回帰（逐次実行）

- 新規 `modify/test_gs_errata.py`: 14/14 PASS
  （42B、RestoreDefaultGS一致、RTG有/RTDG無、SCVTCI=68、SSWCI=0、
  PUSHW無、仕様・profile表の表記）
- `test_modify.py` 74/74、`test_stackpeak.py` 55/55、
  `test_storage_plan.py` 39/39、`test_integration.py` 23/23、
  `test_integration2.py` 39/39、`test_integration3.py` 31/31、
  `test_integration4.py` 38/38、`test_integration5.py` 75/75、
  `test_d03_shadow_modify.py` 78/78。いずれも終了コード0。
- 途中FAILはすべて作業場へのバイナリ未コピー（ftrun、ots-sanitize）が
  原因で、コピー後に解消。期待値の書き換えはしていない。

## 残件

- rc64凍結版の表・実装は誤りのまま残る（凍結のため）。本errataが
  その記録であり、是正は7.1.0-rc1以降にのみ入る。
- §5.7.7.5の「SCVTCI値に依存してcut-inを回避してはならない」は不変。
  SCVTCI=68化でも生成ConstrainToの `MIRP[0x00]` 強制は維持する。
