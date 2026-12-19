# コンパイラ第七弾 統合報告（2026-12-19）

GA・凍結・完了宣言ではない。UNINTEGRATED 3件ほか既知残FAILは
未解消（3件ともFAIL表示を維持）。rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を統合前後で照合した。仕様は無編集。

## 3系統

1. **Lean実コンパイル**（`reports/compiler9-lean.md`）
   - 公式配布 Lean 4.22.0 を取得し、生成表2件と本体部
     （生成部より前10,243行）を実コンパイル: いずれも
     exit 0・警告なし（normative71 12.0秒、semantic71
     618秒 `-j1`、本体部362秒 `-j1`）。生成器・syncの
     `--check` もPASS。第六弾の残FAIL「Leanコンパイル
     未検証」は生成表・本体部については解消した。
   - 残FAIL: 本体全体13,134行の単一ファイルコンパイルは
     本環境（メモリ約8GB共有）でOOM kill（既定306秒・
     `-j1` 467秒とも exit 137）で未完。分割では同居時の
     名前衝突・相互作用は未検証。Lean 4.15.0再確認も未実施。
     義務矛盾の不在は依然未証明（残件1,685/891ペア）。
2. **sdist docs同梱**（`reports/compiler9-sdist-docs.md`）
   - `MANIFEST.in` へ `docs/` 4件・`examples/README.md`・
     `STATUS.md` を追加し、sdist同梱READMEのdocsリンク切れ
     （第六弾残FAIL）を解消。wheel allowlistは無変更
     （実行物のみ方針維持）。
   - 新規 `test_compiler9_sdist.py` 14/14: sdist実ビルド、
     相対リンク51件全てがsdist内で解決、展開sdistから
     オフラインwheel再構築成功・docs混入なしを機械照合。
     変異確認（同梱行を外すと7/14・リンク切れ16件検出）済み。
   - 残FAIL: 現行sdistそのものの別venvインストール実測、
     リンクアンカー先の妥当性は未検証。
3. **保存高速化**（`reports/compiler9-save-perf.md`）
   - Sazanami Modify全量の保存経路をプロファイルし、
     出力バイト不変の高速化3件を実装（命令なし単純グリフの
     高速展開・再コンパイル、テーブル順保持保存の1パス化、
     入力チェックサムの内容アドレスキャッシュ）。
     全量CPU 4.0–4.2s → 2.3–2.6s（約1.7倍）、ベンチ5ケース
     出力SHA-256一致。新規
     `modify/test_compiler9_save_perf.py` 34/34
     （Sazanami・DejaVu全グリフ照合含む）。
   - 生glyf保持は意味論同等で更に速い（推定0.6–0.8秒級）が
     出力バイト列が変わるため未実装。採用するなら仕様側で
     出力glyf正規形の裁定が先、として検討を記録した。
   - 残FAIL: 性能保証なし、命令・複合の多いフォントでは
     効果小（DejaVu対象率41%）、open_input 3回の繰り返し
     未解消、全グリフ一括適用未実測。

## 統合回帰（逐次、全てexit 0、分母は各スイートのみ）

- test_cli 60/60、test_compiler4 34/34、
  test_compiler5_refs 25/25、test_compiler5_fonts 26/26、
  test_outline_cli 38/38、test_compiler9_sdist 14/14
- modify/test_modify 74/74、modify/test_integration4 38/38、
  modify/test_compiler9_save_perf 34/34、
  modify/test_compiler8_cjk_perf 29/29、
  modify/test_compiler8_unintegrated 31/31
  （UNINTEGRATED FAIL行は意図どおり表示）、
  modify/test_compiler8_k04k05 41/41
- ga-lean/test_k08_round12_k08 18/18
  （オーバーフロー残件1,685/891未裁定の明記付き）
- 受け入れハーネス PASS 31 / FAIL 0 / 全31件
  （他スイートと合算しない）

## 残FAIL

- UNINTEGRATED 3件（既定注釈なし素通り、stab O(P)完走保証
  なし、Modify合成の実装分離）、K04性能・censored 10,779件、
  K05片枝/上書き/ループ内書込み等、K08義務矛盾不在未証明・
  オーバーフロー残件1,685/891ペア。
- Lean本体全体の単一ファイルコンパイル未完（本環境OOM）、
  Lean 4.15.0再確認未実施。
- 現行sdistの別venvインストール実測未実施、参照命令の
  自動書き換え未実装、CFF/可変フォント未対応、
  Python 3.10/3.11・tomli経路未検証、ライセンス未宣言。
- 生glyf保持（保存の更なる高速化）は仕様裁定待ちで未実装。
- rc64凍結版は不変（記録のみの欠陥含む）。
