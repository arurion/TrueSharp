# acceptanceハーネス再実行: H03/H04 FAILの切り分け

- 日付: 2026-12-17
- 結論: **H03/H04のFAILは実FAILではなく、共有`.ttf`への並行書込み競合**。一時ファイル分離を実装し、単独・並行とも再実行でFAIL 0を確認した。
- 本結果はGA・凍結可能の宣言ではない。H03/H04は引き続きPASS（参照モデル範囲）であり、通常PASSへ繰り上げていない。

## 1. 単独再実行（修正前）

`python3 kit/harness/acceptance.py` を単独実行し、終了コード0、
**PASS 24 / PASS（参照モデル範囲）7 / FAIL 0 / 全31件**。
H03（曲線極値、ppem13、両FTビルド）・H04（傾斜0.25境界、微傾斜整列、TH067）とも参照モデル範囲PASS。

## 2. 競合の再現（修正前）

原因候補: `stage2_cases.run_outline()` が固定名 `t_stage2g.ttf`（cwd相対）へ書いてから
FreeTypeで読む。H03（stage2）とH04（stage4、同じ `run_outline` をimport）が
並行すると、buildとrunの間に相手が同名ファイルを上書きし、相手の輪郭点が返る。
`c_group_tightening.py` / `d_i_tightening.py` / `test_fullpath.py` も同じ経路を使う。

再現: H03とH04を同時に起動する組を20回実行 → **40実行中5件FAIL**
（H03側3件、H04側2件）。失敗時の点列は相手側の輪郭そのものだった
（例: H03が4点の微傾斜ステム点列 `[(64,0),(60,569),(192,569),(196,0)]` を受け取り、
H04が8点の曲線点列を受け取る）。単独では再現しないことと合わせ、競合と確定した。

## 3. 一時ファイル分離の修正

`kit/patched/vtlib.py` に `temp_ttf(prefix)` コンテキストマネージャを追加
（`tempfile.mkstemp` で呼び出しごとに一意な`.ttf`を作り、終了時に削除）。
acceptance経路の固定名`.ttf`を全て置換した。

| ファイル | 旧固定名 |
|---|---|
| `kit/patched/stage2_cases.py` | `t_stage2.ttf`（run_scalar）、`t_stage2g.ttf`（run_outline、T06）、`t_comp.ttf`（H05） |
| `kit/patched/stage4_cases.py` | `t_comp.ttf`（H05） |
| `kit/patched/geo_test.py` | `geo_t.ttf`（K04/H02） |
| `kit/patched/pipe_check.py` | `pipeO.ttf`（K05/H01） |
| `kit/patched/gpos_test.py` | `t_gpos.ttf`（K03） |
| `kit/harness/acceptance.py` | `t_call.ttf`（T02の埋込みコード） |

## 4. 修正後の再実行

- 並行ストレス: H03・H04・H05を同時起動する組を20回 → **60実行すべて終了コード0、FAIL 0**。
- acceptance単独再実行: 終了コード0、
  **PASS 24 / PASS（参照モデル範囲）7 / FAIL 0 / 全31件**（見出し不変）。
- 原本3ファイル（仕様・Lean・GA報告）のSHA-256は記録値と一致し未変更。

## 5. 残件（FAILとして明記）

- acceptance経路外の固定名`.ttf`は未分離: `e_group_tightening.py` の
  `t_egroup.ttf` / `t_egroup_empty.ttf`、`test_tsc_arg_order.py` の `t_argorder.ttf`。
  これら同士、または同一スイートの並行実行では競合し得る。
- ハーネス自体を2つ並行実行すると `kit/results/acceptance.{json,md}` を
  互いに上書きする（結果ファイルの分離は未実施）。
- 旧固定名`.ttf`の残骸ファイルが `kit/patched/` に残っているが、修正後は参照されない。
