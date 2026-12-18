# TrueSharp rc64 陳腐化FAIL文言の整理

- 実行日: 2026-12-17
- 原本 `~/workspace/projects/truesharp/rc64-pre6/` は未変更。仕様・Lean・GAのSHA-256は記録値と一致。
- GA・凍結宣言はしない。acceptance見出し PASS 24 / 参照モデル範囲7 / FAIL 0 / 全31件へ本件を加算しない。

## 整理した文言

### e01_e10_cases.py

- 旧: 「E06: 実在する任意実装がない」「E07/E08: 生成バイトコード・FreeType未確認」
- 新: 実任意変種（leaf schrage、save-variant mul）と生成バイトコード・FreeType順序は `e_group_tightening.py` / `test_tsc_arg_order.py` で確認済みであることを明記。本ファイル単独では会計モデル／参照トレースのみであり、独立実装による切替やフルコンパイラ確認ではない点は未解決FAILとして残した。
- `TH074` の「code unnamed」コメントを、仕様ドラフトで確定済みの `TH074 StaticPpemOutOfRange` へ是正。

### a01_a05_layout.py

- 旧: 「modify_proto.open_input はチェックサムを検証しないため dir_zero / dir_corrupt が受理される（未実装FAIL）」
- 新: チェックサム検証は実装済みで、両ケースとも `TH070` と診断されることを実測確認。陳腐化した制限FAIL行と、docstring・コメント内の同趣旨の記述を削除・是正した。

### e_group_tightening.py

- 文言は現状と一致していたため変更なし。未解決3件（フルコンパイラ未統合、構造化ソース参照チェッカ範囲、空白グリフ `TH069` はコンパイル時診断）は実在する残件として維持。

## 再実行結果（逐次）

| テスト | 結果 | 終了コード |
|---|---|---:|
| e01_e10_cases.py | 40/40 PASS、未解決FAIL 2件を明示 | 0 |
| e_group_tightening.py | 14/14 PASS、未解決FAIL 3件を明示 | 0 |
| a01_a05_layout.py | 24/24 PASS、制限FAIL 4件を明示 | 0 |

a01_a05_layout の制限FAILは、非整列オフセットを許容変種と主張しないこと、GPOS Lookup順列の一般等価性未証明、ヘルパ正規値の境界保証未証明、実ヘルパ二サイズ生成・FreeType実行未実施であり、いずれも現状どおり残した。

## 結論

陳腐化していたFAIL文言は現状へ合わせたが、未解決・制限FAIL自体は消していない。凍結ゲートは閉じておらず、GA・凍結宣言はしない。
