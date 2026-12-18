# TrueSharp rc64 回帰スイープ（単独再実行）

- 実行日: 2026-12-17（単独・逐次実行。並行実行による共有ファイル競合を避けるため、acceptanceハーネスと主要回帰20件を1件ずつ順に実行）
- 原本: `~/workspace/projects/truesharp/rc64-pre6/` は未変更。実行前後でSHA-256照合済み（仕様 `b5f2f03b…`、Lean `a9f56e46…`、GA `f95b0ec6…`、記録値と一致）。
- 本結果はGA・凍結可能の宣言ではない。参照モデル範囲の確認を通常PASSへ繰り上げない。

## 確定見出し

**acceptance: PASS 24 / PASS（参照モデル範囲）7 / FAIL 0 / 全31件、終了コード0**

単独再実行で確定した。`kit/results/acceptance.{md,json}` も同値。参照モデル範囲7件は T07 / T08 / H03 / H04 / H05 / H06 / H08 で、通常PASSとは分けて数える。

ただし主要回帰側に **実FAIL 1件（test_fullpath 37/39、終了コード1）** があるため、「回帰全体が緑」とは主張しない。

## 主要回帰の結果（20件、逐次）

| テスト | 結果 | 終了コード |
|---|---|---:|
| acceptance（31件ハーネス） | PASS 24 / 参照7 / FAIL 0 | 0 |
| test_refparser | 133/133 PASS | 0 |
| e01_e10_cases | 40/40（参照。未解決FAIL 2件を明示出力） | 0 |
| e_group_tightening | 14/14（未解決FAIL 3件を明示出力） | 0 |
| c_group_tightening | 8/8（参照モデル範囲） | 0 |
| d_i_tightening | 35/35 | 0 |
| a01_a05_two_impl | 42/42 agree（参照モデル範囲） | 0 |
| a01_a05_layout | 24/24（参照モデル範囲。制限FAILを明示出力） | 0 |
| helper_size_audit | 12表行一致、0 FAIL（core5 16,066B / 全19,136B） | 0 |
| test_contour_material | 7/7 PASS | 0 |
| test_extractor_unify | checked=186 mismatch=0 | 0 |
| **test_fullpath** | **37/39 PASS（FAIL 2件、下記）** | **1** |
| test_fullpath2 | 50/50（参照モデル範囲） | 0 |
| test_fullpath3 | 43/43（参照モデル範囲） | 0 |
| test_tsc_arg_order | 4ケース×2ビルド PASS | 0 |
| modify/test_modify | 74/74 PASS | 0 |
| modify/test_integration | 23/23 PASS | 0 |
| modify/test_integration2 | 39/39 PASS | 0 |
| modify/test_integration3 | 31/31 PASS | 0 |
| modify/test_stackpeak | 55/55 PASS | 0 |

19/20件が終了コード0、1件が終了コード1。

## FAILとして残すもの

### 実FAIL（要修正）

- **test_fullpath 37/39**: 診断コードの不一致2件。
  - `geo-composite-alias`: got `TH054`、want `TH032`
  - `geo-undefined-selector`: got `TH014`、want `TH004`
  - 後段（fullpath2/3）で幾何ハンドル型付け等を拡張した際、幾何診断より前の段階（geometry-type）で別コードを送出するようになったとみられる。acceptance側の H05（`TH032`）・H08（`TH004`）は参照チェッカ経路のため影響を受けず PASS（参照モデル範囲）のまま。どちらが仕様どおりか（早期診断のコードを正とするか、幾何診断へ寄せるか）は未確定であり、テスト期待値の書き換えで消さずFAILとして残す。

### 明示出力される未解決・制限FAIL（終了コード0だが成功扱いにしない）

- e01_e10_cases: E06任意実装実物なし、E07/E08参照インタプリタ確認（ただし e_group 側では生成バイトコード・tsc回帰で確認済みのため、この文言は一部陳腐化している）。
- e_group_tightening: フルコンパイラ未統合、空白グリフ `TH069` はコンパイル時診断。
- a01_a05_layout: 非整列オフセット、GPOS Lookup順列の一般等価性未証明、ヘルパ正規値の境界保証未証明、実ヘルパ二サイズ生成未実施。なお「チェックサム未検証」制限文は陳腐化している（Modify側で検証実装済み、test_modify 74/74に含まれる）。
- d_i_tightening: フル文法・型検査、代表輪郭外の抽出、`ftruncnt32` 欠落、D03会計のCVT・ヘルパフレーム欠落。
- fullpath系: フル型推論残部、stab Continuous 16倍アンロール／大P命令数、asm動的命令のスタック効果、正規Storage会計一致、Modify接続、属性生成。

## 結論

- acceptance見出しは単独再実行で **PASS 24 / 参照モデル範囲7 / FAIL 0 / 全31件** と確定。
- 主要回帰は19/20件が終了コード0。test_fullpathの診断コード不一致2件は実FAILとして残り、修正または仕様確定が必要。
- 凍結ゲートは閉じていない。GA・凍結宣言はしない。
