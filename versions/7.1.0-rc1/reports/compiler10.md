# コンパイラ第八弾 統合報告（2026-12-19）

GA・凍結・完了宣言ではない。UNINTEGRATED 3件ほか既知残FAILは
未解消（3件ともFAIL表示を維持）。rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を統合前後で照合した。

## 3系統＋統合修正

1. **sdist別venv**（`reports/compiler10-sdist-venv.md`）
   - 現行sdistを素の別venvへ依存込み・build isolationありで
     インストールし、fontTools 4.69.1を解決。初回実測は
     30/32で、Modify 2件が保存高速化の
     `compileCoordinates` 差し替え署名（4.46前提）により
     exit 3になる実バグを検出した。
   - 統合で署名互換を修正: 高速経路は
     `optimizeSize=True` の貪欲符号化のみ、
     `optimizeSize=False` と非拡張表cubicはstock委譲。
     splice（modify/Standalone）と輪郭数0保持compileも
     新キーワードを受ける。再実測 **32/32 PASS**、
     Modify出力は作業場CLIとバイト同一。
   - 新規 `test_compiler10_sdist_venv.py`（オフライン12件常時、
     ネットワーク部はopt-in）。MANIFEST.inへ追加。
   - 残FAIL: PKG-INFOにRequires-Distなし、Python 3.10/3.11・
     fontTools中間版未検証。
2. **Lean分割検証強化**（`reports/compiler10-lean.md`）
   - 分割境界の機械照合: 本体部899・normative71 46・
     semantic71 98宣言、名前衝突・影候補・大域効果いずれも0。
   - 全1043宣言スケルトンの単一環境コンパイルと、
     normative71実物.olean＋他部スケルトン同居プローブが
     Lean 4.22/4.15で警告なしexit 0。normative71実物全体も
     4.15で通過。
   - 残FAIL: 本体全体13,136行単一ファイルは依然未完
     （OOM回避のため再試行せず）、semantic71・本体部全体の
     4.15と実物.olean全同居は未実施、義務矛盾不在未証明。
3. **K05片枝等**（`reports/compiler10-k05.md`）
   - 呼出前大域端点を導入し、片枝のみ・枝違い・書込み前
     return・ループ内・上書き・算術値・自己参照・tape複合・
     局所算術経由・推移的書込み等を最終値代替の選言制約で
     伝播。呼出前値で整合する正当形は受理し、生成バイト不変。
   - 新規 `modify/test_compiler10_k05.py` 39/39。
   - 残FAIL: 最終値追跡不能経路、再代入局所算術、代替端点
     3つ以上、上限超過、再帰推移、注釈なし素通り等。
4. **K08再裁定**（`reports/compiler10-k08.md`）
   - 仕様編集で曖昧形64→66、新規候補72件を全件裁定し
     確定矛盾0件。オーバーフロー残件1,685/891は不変。
   - 生成表再生成・sync済み（条項526、本体13,136行）。

## 統合回帰（逐次、全てexit 0、分母は各スイートのみ）

- test_cli 60/60、test_compiler4 34/34、test_compiler5_refs 25/25、
  test_compiler5_fonts 26/26、test_outline_cli 38/38、
  test_compiler9_sdist 14/14、
  test_compiler10_sdist_venv ネットワーク部32/32
  （オフライン部12/12＋SKIP 1件は別計上）
- modify/test_modify 74/74、modify/test_integration4 38/38、
  modify/test_compiler10_k05 39/39、
  modify/test_compiler8_k04k05 41/41、
  modify/test_compiler9_save_perf 34/34、
  modify/test_compiler8_cjk_perf 29/29、
  modify/test_compiler8_unintegrated 31/31
  （UNINTEGRATED FAIL行は意図どおり表示）
- K08 6本 18/18・22/22・18/18・29/29・26/26・18/18、
  lean_split PASS
- 受け入れハーネス PASS 31 / FAIL 0 / 全31件
  （他スイートと合算しない）

## 残FAIL

- UNINTEGRATED 3件、K04性能・censored 10,779件、
  K05追跡不能書込み等、K08義務矛盾不在未証明・
  オーバーフロー残件1,685/891ペア。
- Lean本体全体単一ファイル未完、semantic71・本体部全体の
  4.15未実施。
- 参照命令の自動書き換え未実装、CFF/可変フォント未対応、
  Python 3.10/3.11・tomli経路未検証、ライセンス未宣言。
- rc64凍結版は不変（記録のみの欠陥含む）。
