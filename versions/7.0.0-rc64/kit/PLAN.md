# 検証キット修正計画 (I群・D02・D04)

対象差分: I01–I10、D02、D04。原本 `rc64-pre6/` は不変。作業は本ディレクトリのみ。

## 構成

- `patched/` — 原本キット(.py/.c/README/span_fails.json)の修正コピー。Leanファイルは対象外のため未コピー。
- `tools/apply_patches.py` — 原本コピーへ修正を再適用するスクリプト(再現用)。
- `harness/acceptance.py` — 3用途受け入れテストのレジストリ兼ランナー。未実装はFAIL記録、全体も非0終了。
- `results/acceptance.{md,json}` — 実行結果。

## 項目別対応

| ID | 対応 | 状態 |
|---|---|---|
| I01 失敗時終了コード | geo/gpos/pipe/tsdrive の主ドライバに `sys.exit(1 if 失敗/空 else 0)`。fuzzhelpers.rep は成否を返すよう変更。空結果(geo 0件)も失敗 | 実施・確認済み |
| I02 絶対パス除去 | `/home/claude/vt` 全廃。`_BASE=os.environ.get('TS_VT_DIR', スクリプト位置)` に統一。tsdrive の shell 文字列も argv 形式へ | 実施・確認済み(grep 0件) |
| I03 GPOS決定性 | ペア生成前に `random.seed(20261217)`。run() が (mismatch, empty, checked) を返し、empty>0・checked=0 も失敗 | 実施・2回実行一致を確認 |
| I04/D02 呼出分岐 | tsfuzz.py の到達不能分岐 `c<.2 and fnames` を `c<.34` へ。生成10seed×20本で call 623ノード、呼出含む176/200本(修正前0)。実機照合 3seed×20本×2ビルド=120実行、不一致0 | 実施・確認済み |
| I05 ジオメトリ比較範囲 | geo_test が比較軸座標数/分母/率と「touched座標のみ、IUP除外」を出力。例 seed0-3: 1860/3240=57.4% | 実施・確認済み |
| I06 チューリング受け入れ | harness T01–T08。`patched/stage2_cases.py` でT03カウンタ/入れ子/tape、T04素数、T05 Rule110、T06グリフ変形観測を参照インタプリタ+FreeType両ビルドで実判定。T07資源上限・T08再帰TH019は参照チェッカ判定 | 実施(診断系は参照チェッカ範囲) |
| I07 ヒンティング受け入れ | harness H01–H08。stage2_cases.pyでH03曲線極値、H04微傾斜抽出/TH004/TH067、H05複合保持+TH032、H06 when DELTAP/SHPIX分割、H07 IUP、H08 DoF/競合/曖昧診断を実判定 | 実施(抽出・診断は参照実装範囲、しきい値0.25は暫定) |
| I08 Modify受け入れ | harness M01–M10。全件骨組みのみ、Modify実装待ちでFAIL記録 | 未実施(骨組みのみ) |
| I09 件数/seed/分母明記 | geo・gpos・pipe・tsdrive の出力に件数・分母を追加。GA§2全24行の数値・seed・分母・比較対象と現行ドライバの対応表をGA報告§4へ追加（2026-12-18）。対応ありはPhase 2・Lean（範囲限定）のみで、ヘルパ値照合・PushConst32・DELTAP・cmap・tapeゼロ初期化・抽出手順等のドライバ欠落と、GPOS・ミニコンパイラ・幾何等の件数不一致が残る | 部分実施（FAIL残） |
| I10 次版送り | GA全主張再現、32-bit、型検査・全80診断、when/stab全面は次版送りとして本書に明記 | 明記済み |
| D04 グリフ変形観測 | harness T06。グリフ内素数カウント結果で右辺・上辺を変位させ、左辺・下辺不変を両FTビルドで確認 | 実施 |

## 未対応・残課題

1. `ftruncnt` / `ftruncnt32` が同梱されておらず、tsdrive 全体(スタックピーク実測・32-bit)は完走しない。ビルド手順の文書化が必要(I09/I10)。
2. phase_test.py は値表示のみで合否判定がない。期待値表の追加が必要。
3. vtlib.run は subprocess 終了コード・stderr を無視する。伝播の追加が必要。
4. geo の比較は touched 軸座標のみ。IUP期待値の独立計算と全点比較は未実施(H07)。
5. cmap/composite/fullfont/helpers のドライバ欠落は未補填。GA主張との対応表はGA報告§4へ作成したが、欠落・件数不一致が残るため I09 はFAILとして残る。
6. 診断系(TH019/TH032/DoF/曖昧抽出)は stage2_cases.py の参照チェッカで判定済みだが、フルコンパイラの型検査・診断系への統合は未実施。抽出・診断のPASSは参照実装範囲であり、仕様しきい値(傾斜0.25等)は暫定。
7. ftrun/ftrun2121 は監査再現物へのシンボリックリンク。恒久化する場合は README.txt の手順で ftrun.c からビルドし、版を固定すること。

## 実行方法

```sh
# 前提: patched/ に ftrun, ftrun2121 (FreeType master / 2.12.1) を配置
python3 harness/acceptance.py            # 全件。FAILがあれば非0終了
python3 harness/acceptance.py --only K   # キット衛生のみ
python3 harness/acceptance.py --only T   # 用途1のみ
```

Python依存: fontTools、uharfbuzz(GPOS)。既定では監査再現venvを使用し、なければ `--python` で指定する。
