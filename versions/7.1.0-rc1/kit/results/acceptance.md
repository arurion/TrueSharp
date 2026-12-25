# TrueSharp 7.1.0-rc1 受け入れテスト結果（31件）

- 実行日時: 2026-12-25 07:13:37 UTC
- PASS: 31 / PASS（参照モデル範囲）: 0 / FAIL: 0 / 全31件（分母は本ハーネスの31件のみ。他スイートの件数を合算しない）
- 未実装・未対応・受け入れ条件を実証できていないものはFAILとして記録する(成功に見せない)。
- PASS（参照モデル範囲）は参照モデル確認であり、受け入れPASSとは分けて数える。
- H01/H02 は K05/K04 と同一実績の再掲である（詳細欄に注記）。
- 本結果はGA・凍結・完了の宣言ではない。UNINTEGRATEDは0件（compiler127で決着、制限はLIMITATIONS.mdに明記）だが、K04/K05/K06/K08 の残FAILは STATUS.md の記録どおり残る。

| ID | 用途 | ケース | 結果 | 詳細 |
|---|---|---|---|---|
| K01 | kit | I02 絶対パス除去 | PASS | files with /home/claude: none |
| K02 | kit | I01 空結果で非0終了 | PASS | empty geo run exit=1 (must be non-zero) |
| K03 | kit | I03 GPOS決定性(seed先行) | PASS | runs: [(0, 0, 589), (0, 0, 589)] |
| K04 | kit | I05 ジオメトリ比較範囲表示 | PASS | exit=0; compared axis coords: 1620/3240 = 50.0% |
| K05 | kit | Phase2 pipe ppem8-64 | PASS | exit=0; preserve=False ftrun      ppem 8..64: 57/57 exact  | preserve=False ftrun2121  ppem 8..64: 57/57 exact  | preserve=True  ftrun      ppem 8..64: 57/57 exact  | preserve=True  ftrun2121  ppem 8..64: 57/57 exact |
| T01 | turing | D02/I04 関数呼出生成(到達可能) | PASS | programs=200 call_nodes=623 programs_with_call=176 |
| T02 | turing | D02 呼出含む実機照合 | PASS | executions=120 mismatches_or_errors=0 |
| T03 | turing | カウンタ/入れ子ループ/tape | PASS | counter=210 nested_tape_sum=1176 fib15=610; interpreter+FT executions=6 mismatches=0 |
| T04 | turing | 素数判定/列挙 | PASS | primes<=50 count=15 sum=328; primes<=30 count=10 sum=129; interpreter+FT executions=4 mismatches=0 |
| T05 | turing | 状態遷移(Rule110等) | PASS | Rule110 width=13 gens=3 final_bits=0000001011000 value=88; interpreter+FT executions=2 mismatches=0 |
| T06 | turing | D04 計算結果でグリフ変形観測 | PASS | prime-count(<=30)=10 computed in glyph; right edge dx=+160 top edge dy=+80 (26.6), left/bottom unchanged; both FT builds |
| T07 | turing | 資源上限診断(Storage/呼出深度/命令数) | PASS | PASS T07 single-entry: depth32 OK/33 TH112, dead40 no reject, storage65535 OK (slot0+globals+CVT in plan, match), tape65535 TH031, total65536 TH101, peak256 OK/257 TH102, generated glyph>65535 TH111 |
| T08 | turing | 再帰TH019診断 | PASS | PASS T08 single-entry source: direct/indirect/dead/glyph-entry recursion TH019, acyclic+diamond OK and FT-executed, comment excluded |
| H01 | hinting | 直線ステム/Phase2 ppem8-64 | PASS | exit=0; preserve=False ftrun      ppem 8..64: 57/57 exact  | preserve=False ftrun2121  ppem 8..64: 57/57 exact  | preserve=True  ftrun      ppem 8..64: 57/57 exact  | preserve=True  ftrun2121  ppem 8..64: 57/57 exact; 注: K05と同一実績の再掲 |
| H02 | hinting | 直線輪郭ジオメトリfuzz(比較範囲付き) | PASS | exit=0; compared axis coords: 1620/3240 = 50.0%; 注: K04と同一実績の再掲 |
| H03 | hinting | 曲線輪郭の極値合わせ | PASS | PASS H03 single-entry: Extremes Top/Bottom/Left/Right on curve, generated MDAP/IUP on-grid ppem8..64 + exact snap ppem13, both FT builds; pair selectors on curve resolve+execute |
| H04 | hinting | 微傾斜ステム抽出/しきい値外診断 | PASS | PASS H04 single-entry: micro-slope stem aligned ppem8..64 both FT builds, slope 0.25 boundary OK / above TH004, steep TH004, tied TH067, horizontal bar resolves+executes |
| H05 | hinting | 複合構造保持+幾何操作TH032 | PASS | PASS H05 single-entry: compose direct/alias/when/HorizontalBar/control TH032, pure compute + comment OK, composite structure preserved + FT err=0 |
| H06 | hinting | when ppem帯域/DELTAP-SHPIX分割 | PASS | PASS H06 single-entry when source 8..60 +0.5px: DELTAP1/2/3 in-band + SHPIX out-of-band, shift exact at ppem 8/16/24/40/56/57/60, none at 61, both FT builds; warnings [TH206] / non-1/8 [TH206, TH237] code order |
| H07 | hinting | IUP未拘束点 | PASS | IUP0 interpolates untouched pts to [123, 288] (26.6) between snapped 0/576 at ppem=13; no-IUP control differs; both FT builds |
| H08 | hinting | DoF不足/競合/曖昧抽出診断 | PASS | PASS H08 single-entry: X-only/Y-only TH002, steep TH004, exact + alias repetition idempotent, Align vs ConstrainTo and ConstrainTo(a) vs (b) TH068, tied TH067 |
| M01 | modify | 無変更保持(unitsPerEm/保持テーブル生バイト/cmap/GPOS) | PASS | modify/test_modify.py 74/74 PASS, 0 FAIL; required 9/9 PASS |
| M02 | modify | Replaceモード(gasp含む) | PASS | modify/test_modify.py 74/74 PASS, 0 FAIL; required 5/5 PASS |
| M03 | modify | Keep+Append/オフセット配置 | PASS | modify/test_modify.py 74/74 PASS, 0 FAIL; required 8/8 PASS |
| M04 | modify | 非2048 UPEM cast/帯域 | PASS | modify/test_modify.py 74/74 PASS, 0 FAIL; required 7/7 PASS |
| M05 | modify | Phantom Points非混入 | PASS | modify/test_modify.py 74/74 PASS, 0 FAIL; required 1/1 PASS |
| M06 | modify | 複合フラグSCALE/XY_SCALE/2x2保持 | PASS | modify/test_modify.py 74/74 PASS, 0 FAIL; required 6/6 PASS |
| M07 | modify | maxp/チェックサム/loca再計算+OTS/HB/FT受理 | PASS | modify/test_modify.py 74/74 PASS, 0 FAIL; required 9/9 PASS |
| M08 | modify | 非対応形式(CFF/TTC/可変)診断 | PASS | modify/test_modify.py 74/74 PASS, 0 FAIL; required 4/4 PASS |
| M09 | modify | 失敗時元ファイル不変 | PASS | modify/test_modify.py 74/74 PASS, 0 FAIL; required 5/5 PASS |
| M10 | modify | Storage[0]/stab共存診断 | PASS | modify/test_modify.py 74/74 PASS, 0 FAIL; required 2/2 PASS |
