# 残FAIL7件の次段階（第27段階）

- 日付: 2026-12-18
- 対象: E15・E16・F05（残FAIL7件のうち着手可能な3件。G06・I09・J01は凍結依存／条件不明、J04は凍結判断自体で宣言せず据え置き）
- GA・凍結宣言はしていない。原本 `~/workspace/projects/truesharp/rc64-pre6/` 未変更（3ファイルSHA-256照合済み）。
- 新規テストの件数はacceptance31件へ算入しない。

## 結果

| ID | 判定 | 根拠 |
|---|---|---|
| E15 | 閉 | 残件4件解消。Modify大tapeゼロ初期化を後方ジャンプ・ループから `tz_0..tz_k` 階層（0バックジャンプ、BaseFDEFオフセット、新規関数数・ピーク算入）へ。兄弟compute同名tapeを宣言出現ごとの非共有割当・長さ総和へ（40000×2はTH111でなくTH101、境界65535受理/65536 TH101、Modify経由・直接API含む）。unsafe内クランプ省略（読/書/複合・glyph修飾子・prep・fn内、呼出先へ非継承）。tzのresource会計（helpers/depth/function_count/peak、輪郭数0は参照なし）。新規 `test_e15_residual.py` 31/31、group1 132/132 |
| E16 | 閉 | 残件3件解消。asm内識別子はニモニックのみでユーザー名を参照・宣言せず、未知・小文字・識別子引数・フラグ付き命令の`[]`/省略はTH001、OpenType標準ニモニック欠落30種を追加し全件受理。大文字未宣言名の素通り（スカラー位置・保護識別子の裸使用・輪郭数0の未知セレクタ連鎖）を位置分類へ仕様裁定（値TH010・呼出TH057・グリフ内連鎖TH004・グリフ外TH010/幾何風TH022・保護識別子値使用TH010、裸raw_ptはグリフ内TH058・外TH022）。文法サブセット外位置（tokens/metrics/kerning/compose/属性/stab列挙/unsafeフラグ/型/tape長/when範囲）の名前解決を単一入口で確認。新規 `test_fail7_e16.py` 132/132（修正前60/130） |
| F05 | 閉 | 残件3件解消。geo_usedゲート撤廃: 有輪郭単純グリフの空／computeのみ／ブロック内のみIgnoreDofはTH002、免除はグリフ宣言`unsafe(IgnoreDof)`のみ。輪郭数0 raw_pt幾何操作（別名含む）はTH069（優先 TH032/TH056/TH014＞TH069＞TH007、複合computeは合法）。InterpolateBetween raw_pt対象軸は基準点共通拘束軸すべて（両軸時はY→X両IP、共通軸空TH055、連鎖は依存順、循環TH064、SHP追従点静的競合TH068、同一軸Shift TH062）。新規 `test_fail7_f05.py` 56/56 |

詳細: `reports/fail7-e15.md`、`reports/fail7-e16.md`、`reports/fail7-f05.md`。

## 統合是正（並行作業後の逐次再実行）

初回逐次再実行で c05_f01 113/123・c06_c03 122/126・d01 128/130・integration4 TH033 の失敗が残り、仕様を根拠に切り分けて是正した（詳細 `reports/fail7-integration.md`）。

- 実装バグ2件: `raw_pt(Tokens.const)`／`Contour[Tokens.const]` 添字が幾何Checkerで解決されずTH002になっていた（リテラルと同一解決へ）。Modifyでkerning/metrics/compose名が宣言グリフのみで解決され `pair("H","A")` がTH033になっていた（仕様§5.7.3(8)追加、入力フォント内グリフでも解決、不在名のみ診断）。
- テスト入力陳腐化（期待不変）: 空本体補助グリフへ宣言`unsafe(IgnoreDof)`付与、自己参照compose（TH026が正しい）入力の是正、TH068不成立入力を真の静的競合へ是正。
- 期待値が現行仕様と矛盾した2件のみ理由明記で是正（複合内compute合法で受理期待、TH056＞TH069で期待TH056）。
- 優先順位裁定をドラフトへ明記: TH068＞TH002（既存§5.3）、TH069の位置、TH026循環とTH032/TH041/TH104/TH063の関係（§5.5.6(3)）。
- GAドラフトの仕様スナップショットSHA-256を現行ドラフトへ同期し group3 66/66 へ回復。

## テスト（分母は各テスト内、acceptanceへ算入なし）

- 新規: `test_e15_residual.py` 31/31、`test_fail7_e16.py` 132/132、`test_fail7_f05.py` 56/56。
- 統合後逐次: c05_f01 123/123、c06_c03 126/126、d01 130/130、modify integration4 38/38、group1 132/132、group2 106/106、group3 66/66。
- acceptance単独実行: **PASS 31 / PASS（参照モデル範囲）0 / FAIL 0 / 全31件**、終了コード0。不変。
- UNINTEGRATED残3件（型推論範囲・stab select=All総命令数上限・Modify表合成）のFAIL行印字は成功扱いにしない。

## 台帳

- P0: 閉60 / 参照範囲0 / FAIL残1（J04）で不変。
- 全体96件: **閉74 / 参照範囲6 / FAIL4 / 次版送り12**（従来 閉71 / 参照6 / FAIL7 / 次版12）。96行・ID重複なし機械照合。
- 残FAIL4件: G06・I09・J01・J04。G06/J01は凍結日・凍結版ハッシュがJ04前には確定不能、I09は欠落ドライバ14行が条件不明のGA数値と対応付け不能、J04は凍結判断自体。
- 台帳は `reports/p0-final-ledger.md` 第27段階、進捗台帳にも追記済み。
