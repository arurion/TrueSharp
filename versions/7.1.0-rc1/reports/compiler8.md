# コンパイラ第六弾 統合報告（2026-12-19）

GA・凍結・完了宣言ではない。UNINTEGRATED 3件ほか既知残FAILは
未解消（3件ともFAIL表示を維持）。rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を統合前後で照合した。

## 4系統

1. **A CJK性能**（`reports/compiler8-cjk-perf.md`）
   - Sazanami Gothic Modify全量 CPU 11–12s → 4.0–4.2s
     （遅延輪郭マップ、生glyf保持命令解析、チェックサム/loca
     一括化。結果不変のみ）。5ケース出力SHA-256一致。
   - 新規 `modify/test_compiler8_cjk_perf.py` 29/29。
   - 残FAIL: 保存時全グリフ再コンパイルが支配項のまま
     （回避は出力バイト列変更を伴うため見送り）、性能保証なし、
     抽出高速化未実施、全グリフ一括適用未実測。
2. **B UNINTEGRATED 3件**（`reports/compiler8-unintegrated.md`）
   - 3件とも前進したが解消主張なし、FAIL表示維持。
   - ① `Program(strict_types=True)` 明示オプトイン注釈必須
     モード（既定の注釈なし素通りは残FAIL）。
   - ② stab偶奇生成の定数削減: 完走境界 Discrete P=138→184、
     Continuous k=10 P=54→68（r_t=5）／91（r_t=0）、
     k=1e9+7 P=19不変。TH238係数 3650→2700／2450→1520。
     代償: グリフ命令列 +9.7KB／+19.4KB、TH111余裕減少。
     実行命令数は依然O(P)、完走保証なし。
   - ③ `compile_entry_unified`／`EntryResult` で入口結果型統一
     （合成本体は依然 `modify/`、直接APIは入口迂回）。
   - 新規 `modify/test_compiler8_unintegrated.py` 31/31。
3. **C K04/K05**（`reports/compiler8-k04k05.md`）
   - K05: 必須大域書込み・必須戻り値の選言制約（算術値・
     枝違い・複数returnを閉じた。片枝のみ・上書き・ループ内・
     局所算術経由・推移的書込みは意図的受理/未追跡のまま）。
   - K04: censored 600件追加解決、累計20,619件で署名変化0件
     （censored 10,779件残存）。抽出入力検証TH070追加。
     性能保証なし。
   - 新規 `modify/test_compiler8_k04k05.py` 41/41。
4. **D docs**（`reports/compiler8-docs.md`）
   - README全面書き換え、`docs/tutorial.md`・
     `docs/cli-reference.md`・`docs/examples.md`・
     `docs/development.md`・`examples/README.md` 新規。
   - **同梱判断: docsはZIP・リポジトリに入れる。wheel
     allowlist（`setup.py`）とsdist `MANIFEST.in` には
     入れない**（実行時不要、wheelは実行物のみの従来方針維持。
     sdist同梱README単体ではdocsリンク先が無いことは残FAIL）。

## Lean生成表・K08裁定（統合時）

仕様編集（strict_types MUST条項463/464追加で条項524→526、
TH238係数・必須値選言・TH070入力検証の文面）を受け、
生成表2件（NormativeLaw71・NormativeSemantic71）を再生成し
本体へ再syncした。生成器2件・syncの `--check` はPASS。

compiler7時点の仕様と条項恒等で比較した結果:

- 本体候補ペアは不変: 特異65・汎用241・表層292、
  オーバーフロー本体2,301（信号部分集合616）、診断コード
  候補16コード不変。新規本体ペアなし（裁定表の添字は
  463以降を+2へ移行）。
- 新規ペアは曖昧形のみ: 弱汎用+2件（amb22×条項463/464、
  関数名同名宣言禁止 vs strict注釈義務、異なる行為で裁定）、
  希少+4件（amb59×463/464は範囲相違、amb60×463/464は
  相補として裁定）。確定矛盾0件。
- オーバーフロー曖昧形+6件（amb4/18/20×463/464、共有語
  「場合」）は未裁定残件へ入り、残件は本体1,685・
  曖昧形891ペア。義務矛盾の不在は依然未証明。
- K08テスト6本全て緑: round6 18/18、round7 22/22、
  round9 18/18、round10 29/29、round11 26/26、round12 18/18。
- **残FAIL: 本統合環境にLeanバイナリが無く、生成表・本体の
  Leanコンパイルは未検証**（前弾までは警告なしを確認済みだが、
  本弾の生成表については主張しない）。

## 統合回帰（逐次、全てexit 0、分母は各スイートのみ）

- test_cli 60/60、test_compiler4 34/34、
  test_compiler5_refs 25/25、test_compiler5_fonts 26/26、
  test_outline_cli 38/38
- modify/test_modify 74/74、modify/test_integration4 38/38
- compiler8新規3本: cjk_perf 29/29、unintegrated 31/31
  （UNINTEGRATED FAIL行3件は意図どおり表示）、k04k05 41/41
- K05代表: test_k05_round10_types 56/56、
  test_round11_k05k06 45/45、test_round12_k05k06 45/45
- K04代表: kit/patched/test_k04_round12 8/8
- K08 6本（上記）、受け入れハーネス PASS 31 / FAIL 0 / 全31件
  （他スイートと合算しない）

記録は `logs/compiler8-integration.log`（ZIP外）。

## 残FAIL

- UNINTEGRATED 3件（既定注釈なし素通り、stab O(P)完走保証
  なし、Modify合成の実装分離）、K04性能・censored 10,779件、
  K05片枝/上書き/ループ内書込み等、K08義務矛盾不在未証明・
  オーバーフロー残件1,685/891ペア、Leanコンパイル未検証（本弾）。
- 参照命令の自動書き換え未実装、CFF/可変フォント未対応、
  Python 3.10/3.11・tomli経路未検証、ライセンス未宣言、
  sdist READMEのdocsリンク切れ。
- rc64凍結版は不変（記録のみの欠陥含む）。
