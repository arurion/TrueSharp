# TrueSharp rc64 回帰スイープ2（単独再実行・全体確定）

- 実行日: 2026-12-17（単独・逐次実行。acceptanceハーネスと主要回帰22件を1件ずつ順に実行し、共有ファイル競合を避けた）
- 原本: `~/workspace/projects/truesharp/rc64-pre6/` は未変更。実行前後でSHA-256照合済み（仕様 `b5f2f03b…`、Lean `a9f56e46…`、GA `f95b0ec6…`、記録値と一致）。
- 本結果はGA・凍結可能の宣言ではない。参照モデル範囲の確認を通常PASSへ繰り上げない。追加ケースを見出しへ加算しない。

## 確定見出し

**acceptance: PASS 24 / PASS（参照モデル範囲）7 / FAIL 0 / 全31件、終了コード0**

単独再実行で確定した。`kit/results/acceptance.{md,json}` も同値。参照モデル範囲7件は T07 / T08 / H03 / H04 / H05 / H06 / H08 で、通常PASSとは分けて数える。

前回スイープ（regression-sweep.md）の実FAIL **test_fullpath 37/39** は解消し、今回は **39/39 PASS、終了コード0**。幾何ハンドル型付けで複合グリフ `TH032` 優先・未知チェーン `TH004` 委譲が入ったためである。

**主要回帰23件すべて終了コード0。** ただし各スイートが明示出力する未解決・制限・未統合FAILは成功扱いにしない（下記）。

## 主要回帰の結果（23件、逐次）

| テスト | 結果 | 終了コード |
|---|---|---:|
| acceptance（31件ハーネス） | PASS 24 / 参照7 / FAIL 0 | 0 |
| test_refparser | 133/133 PASS | 0 |
| e01_e10_cases | 40/40（参照。未解決FAIL 2件を明示出力） | 0 |
| e_group_tightening | 14/14（未解決FAIL 3件を明示出力） | 0 |
| c_group_tightening | 8/8（参照モデル範囲） | 0 |
| d_i_tightening | 35/35（残FAIL明示） | 0 |
| a01_a05_two_impl | 42/42 agree（参照モデル範囲） | 0 |
| a01_a05_layout | 24/24（参照モデル範囲。制限FAILを明示出力） | 0 |
| helper_size_audit | 12表行一致、0 FAIL（全19,136B） | 0 |
| test_contour_material | 7/7 PASS | 0 |
| test_extractor_unify | checked=186 mismatch=0 | 0 |
| test_fullpath | **39/39 PASS（参照モデル範囲）** | 0 |
| test_fullpath2 | 50/50（参照モデル範囲） | 0 |
| test_fullpath3 | 43/43（参照モデル範囲） | 0 |
| test_geometry_typing | 51/51 PASS（参照モデル範囲） | 0 |
| test_storage_accounting | 24/24 PASS | 0 |
| test_tsc_arg_order | 4ケース×2ビルド PASS | 0 |
| modify/test_modify | 74/74 PASS | 0 |
| modify/test_integration | 23/23 PASS | 0 |
| modify/test_integration2 | 39/39 PASS | 0 |
| modify/test_integration3 | 31/31 PASS | 0 |
| modify/test_integration4 | 34/34 PASS | 0 |
| modify/test_stackpeak | 55/55 PASS | 0 |

23/23件が終了コード0。

## FAILとして残すもの（明示出力・未統合）

終了コード0でも、以下は成功扱いにしない。

- **fullpath系（test_fullpath / 2 / 3 / geometry_typing 共通の UNINTEGRATED）**: スカラー＋幾何ハンドル部分集合を超えるフル型推論（オーバーロード、汎用tape要素推論）、stab Continuous 16倍アンロール／大P命令数上限未証明、asm BYTE・動的CALL・ループ命令のスタック効果（MayLeakAsm不明、GS復元部分）、asm `WS[]` 絶対スロット／Modify BaseStorageオフセットの正規Storage会計（Standalone計画のみ）、fullpathからのModify Profile表合成（Standalone合成のみ、曲線はlineTo平坦化）、属性（[Render]/[PreserveNativeOutlines]）生成。
- **e01_e10_cases**: 未解決FAIL 2件を明示。うちE07/E08「生成バイトコード・FreeType未確認」の文言は陳腐化している（e_group・test_tsc_arg_orderで確認済み）。E06任意実装実物比較も同様に一部進展済みだが、文言更新までは行っていない。
- **e_group_tightening**: 未解決FAIL 3件を明示（フルコンパイラ未統合、空白グリフ `TH069` はコンパイル時診断等）。
- **a01_a05_layout**: 制限FAILを明示。非整列オフセットは許容変種として主張しない、GPOS Lookup順列の一般等価性未証明、ヘルパ正規値の境界保証未証明、実ヘルパ二サイズ生成・FreeType実行未実施。なお「チェックサム未検証」制限文は陳腐化している（Modify側で検証実装済み、test_modify 74/74に含まれる）。
- **d_i_tightening**: フル文法・型検査、代表輪郭外の抽出、`ftruncnt32` 欠落、計装ビルドのローカルFreeTypeソース依存、D03会計のCVT・ヘルパフレーム欠落。

## 結論

- acceptance見出しは単独再実行で **PASS 24 / 参照モデル範囲7 / FAIL 0 / 全31件** と確定。
- 主要回帰23件すべて終了コード0。前回の実FAIL test_fullpath 37/39 は 39/39 へ解消した。
- ただし未統合・制限FAILは上記のとおり残る。凍結ゲートは閉じていない。GA・凍結宣言はしない。
