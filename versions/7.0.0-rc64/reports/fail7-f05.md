# 残FAIL7件 F05: geo_usedゲート／輪郭数0 raw_pt TH069／InterpolateBetween対象軸

- 日付: 2026-12-18
- GA・凍結宣言はしていない。原本 `~/workspace/projects/truesharp/rc64-pre6/`
  3ファイルはSHA-256照合一致（未変更）。外部出力なし。
- 新規テストはacceptance 31件へ算入しない。
- 台帳はF05行のみ「閉」へ更新した（他項目・集計は親）。

## 結論

F05残件3件を仕様ドラフトと実装の双方で解消し、単一入口
`compile_source` の新規テスト56件で確認した。F05は「閉」とする。

## 1. 幾何操作なしグリフのgeo_usedゲート

- 仕様: §5.3に「幾何操作の有無は検証の前提ではない。空・
  `compute`のみ・ブロック内のみ`IgnoreDof`はTH002、免除は
  グリフ宣言`unsafe(IgnoreDof)`のみ」を明記。§5.6.1の
  `IgnoreDof`にもブロック内付与は免除でない旨を明記。
- 実装: `fullpath.geometry_stage` の輪郭×軸DoF判定から
  `checker.geo_used` ゲートを撤廃。複合グリフ・グリフ宣言
  `IgnoreDof`・セレクタ抽出失敗の既存判定は維持。
  Checker内部の軸全体TH002判定自体は残るが、単一入口の
  DoF判定をゲートしなくなった。
- 確認: 空／computeのみ／varのみ／ブロック内IgnoreDof
  （空・Xのみ）／asmのみ／2輪郭空／PreserveNativeOutlines空／
  明示`.notdef`空はいずれもTH002。宣言IgnoreDof空・複合は受理。

## 2. 輪郭数0 raw_ptのTH069

- 仕様: §5.3空白グリフ副作用禁止へ「輪郭数0単純グリフで
  `raw_pt`（別名経由含む）への幾何操作」を追加し、優先順位
  `TH032`／`TH056`／`TH014` ＞ `TH069` ＞ `TH007`、複合グリフ
  対象外（純粋compute合法・幾何はTH032）、単独参照は既存規則
  （TH007/TH027）を明記。§7.1の`raw_pt`表（compute/制御行の
  無条件Shift算入・条件付き/when非算入、輪郭数0行、範囲外行の
  DoF無効＋未定義動作への是正、InterpolateBetween行追加）と
  TH069登録説明も同期した。
- 実装: `fullpath._empty_glyph_side_effects` を新設。
  compute/asm/when/stabブロックと、グリフ直下・非制御unsafe
  連鎖直下のraw_pt幾何操作（別名含む）をTH069とし、構文内の
  TH032/TH056/TH014があればそちらを優先、同一操作のTH007は
  抑制する。従来TH069になっていた複合グリフ内computeは
  合法化した（§5.5.6の純粋計算許容と整合）。
- 確認: Align/Shift/Touch/InterpolateBetween/別名/権限なし/
  unsafeブロック内はTH069、単独参照TH027、compute・制御内
  静的操作TH056、when内静的操作TH014、when内Shift TH069、
  複合raw TH032、複合compute受理、セレクタTH004。

## 3. InterpolateBetween raw_pt対象軸

- 仕様: §5.3 Phase 5算入規則と§3.6.1(3)に、固有軸対象は
  その軸のみ、raw_pt対象は基準点双方の共通拘束軸すべて
  （一方または双方）、共通軸空はTH055、SHP追従点として
  静的拘束済みの対象への補間はTH068、基準点同一はTH068、
  自己参照含む循環はTH064を明記（拘束述語表は既存どおり
  compute/条件付き/when変位を数えない）。
- 実装: `stage4_cases.Checker` でInterpolateBetweenを遅延解決
  するよう変更。述語集合（Align/Constrain/Touchの構成頂点
  展開＝SHP追従含む、無条件・非compute Shift、解決済み補間
  対象）から共通軸を決め、連鎖はソース順でなく依存順に解決、
  循環TH064（依存先のTH055は重ねない）、未拘束/共通軸空
  TH055、同一基準点・重複・追従点静的競合TH068、同一軸Shift
  競合TH062をCheckerで判定する。生成側はCheckerの解決軸を
  そのまま使い（raw_ptをXへ既定しない）、両軸時はPhase 5a
  Y→5b Xの両IPを依存順に出力する。
- 既存テスト是正（仕様に反する入力のみ）:
  `test_fullpath2` interp-genは基準点が両軸共有かつ対象が
  上辺SHP追従でY静的拘束済みのためTH068が正しく、Xのみ
  共有の入力へ変更（FreeType中点確認は維持）。
  interp-unconstrainedは軸が割れた基準点でTH055を孤立させた。
  `test_promotion_c07` B-th062は基準点が範囲外・未拘束で
  TH055が正しく、両軸共有の基準点へ変更した。

## テスト（分母は各テスト内、acceptanceへ算入なし）

- 新規 `kit/patched/test_fail7_f05.py`: **56/56 PASS**
  （ゲート13・TH069 18・補間25、全件単一入口。IP軸は
  生成バイト列で確認）。
- 回帰（逐次実行）: test_fail11_group2 106/106（末尾の残FAIL
  表示は旧文面のまま。E16残件と混在するため未編集）、
  test_fullpath 39/39、test_fullpath2 50/50、test_fullpath3
  43/43、test_geometry_typing 51/51、test_promotion_c07 53/53、
  test_scope_diagnostics 43/43、test_fail11_group1 132/132、
  test_promotion_near6 27/27、test_promotion_e10_c08 29/29、
  test_i06_i07_single_entry 7/7、test_storage_accounting 24/24、
  test_refparser 133/133、test_contour_material 7/7、
  test_a05_e06_boundary 100/100、test_e03_guard exit 0、
  test_e10_th074 4/4。UNINTEGRATED等の既存FAIL行は成功扱いに
  していない。
- test_fail11_group3 は仕様スナップショットSHA-256不一致で
  FAIL（本作業と並行作業の仕様編集による）。ハッシュ同期は
  全仕様編集が確定した統合時に親/G06担当が行うこと。
- acceptanceは共有結果ファイル上書きを避けるため複製上で
  実行し、K/T/H 21件PASS（H08 DoF含む）、M群10件は複製環境で
  uharfbuzz/ots-sanitizeが見つからずFAIL。これは複製起因で
  あり実acceptanceの結果ではない。統合時に実環境で再実行が
  必要（算入・集計は親）。

## 変更ファイル

- `spec/truesharp-spec-7.0.0-rc64-draft.md`（§3.6.1(3)・§5.3・
  §5.6.1・§7.1表・TH069登録）
- `kit/patched/stage4_cases.py`（Checker述語集合・補間遅延解決）
- `kit/patched/fullpath.py`（geo_usedゲート撤廃、TH069判定、
  補間軸の生成受け渡し）
- `kit/patched/test_fail7_f05.py`（新規56件）
- `kit/patched/test_fullpath2.py`・`test_promotion_c07.py`
  （仕様に反する補間テスト入力の是正のみ）
- `reports/p0-final-ledger.md`（F05行のみ「閉」）
- `reports/fail7-f05.md`（本書）
