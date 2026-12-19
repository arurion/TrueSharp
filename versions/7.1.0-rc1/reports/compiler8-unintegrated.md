# compiler8: UNINTEGRATED 3件の再評価と実装統合

2026-12-19。対象は `kit/patched/fullpath.py` の `UNINTEGRATED` 3件。
結論として3件すべてに実質前進を入れたが、**どれも解消とは主張しない**
（3件とも FAIL 表示のまま残し、文面だけ実態へ追随させた）。
GA・凍結・完了宣言はしない。rc64 は不変（凍結 ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
を再確認）。ZIP 作成と push は統合側。

## 1) 型検査網羅性／Modify 直接 API 注釈なし単位不一致

再評価: 既定で注釈必須化すると従来形式の直接 API 入力を壊すため
採れない（仕様 5.7.6.4 の従来判断どおり）。可能なのは
**明示オプトインの注釈必須モード**。

実装（`modify/generate.py`）:

- `Program(strict_types=True)` を追加（既定 `False`）。
- strict 時は全 `decl`・非ゼロ `lit`・`tape`/`top_tapes` 要素型・
  関数の `param_types`（`None` 不可）と `return_type`・`cast2`
  入力型の注釈を必須とし、欠落は `TH104`。単位を検査できない
  `raw`/`raw_rs` 文も `TH104`。ゼロ多相の素の `lit 0` だけ無注釈可。
- 通常の形状・注釈・推論検証の後に走査するため、壊れた Program は
  従来診断が先に出る。非 bool の `strict_types` は `TH073`。
- ソース経路の型注釈付き AST は必須形を満たすことを実測確認。
- 生成バイト列は strict の有無で不変（payload 一致をテスト固定）。
- 仕様 5.7.6.4 へ「注釈必須モード（オプトイン）」を追記し、
  限界（FAIL）の文面を既定モードの話として明確化した。

残 FAIL: 既定モードでは注釈もアンカーも無い単位不一致は依然
素通りする（テストで意図的受理として明示固定）。型検査網羅性
そのもの（トークン走査ベース等）も未証明のまま。

## 2) stab select=All 総命令数上限

再評価: 実行命令数は意味論上 O(P) で O(1) 化は不可能。可能なのは
**1頂点あたりの定数削減**。変位符号の偶奇判定が
`signed_mod(u, 2)` で、ほぼ全 RNG 状態（`u > 33,554,431`）で
31段長除算を踏んでいた（軸・フィールドあたり長除算3本のうち1本）。

実装（両プロファイル共通）:

- 偶奇判定を「上位ビット（30..25）減算列で `u mod 2^25` へ落とし、
  小さい値の除算で偶奇を見る」形へ変更。`u ∈ [1, 2^31-2]` で
  偶奇は厳密に保存される。意味論モデル一致テストで確認。
- TH238 推定係数を再当てはめ: 軸通常振幅 3650→**2700**、
  振幅0／巨大 2450→**1520**。`lerp32` 項・基礎分・例外区間項は不変。
- 仕様 5.6.2(3) の実測・係数・警告開始点を改訂（本項は
  「生成最適化で係数を変える場合は本項の改訂を要する」と
  定めているため）。

実測（FreeType 両ビルド、`ftruncnt` INSCNT、AlignToGrid 込み、
例外なし、`default = 0.5.px`。Standalone 基準、Modify も約1%以内）:

| 条件 | 完走最大 P（旧→新） |
|---|---|
| Discrete k=10 | 138 → **184**（185 で err=139） |
| Continuous k=10, r_t=5 | 54 → **68**（69 で err=139） |
| Continuous k=10, r_t=0 | 68 → **91** |
| Continuous k=1e9+7, r_t=k/3 | 19 → **19**（20 で err=139、警告開始も 20） |
| Discrete 振幅0 | （203）→ **327** |

Modify 実測（推定対比）: Discrete P=184 で 994,590 対 999,200、
Continuous k=10 P=64 で 941,055 対 945,600、
k=1e9+7 P=16 で 813,456 対 808,704、振幅0 P=324 で
988,257 対 990,560。いずれも約1%以内。
Continuous k=10 は推定が完走する P=68 で1点早く警告する
（安全側のずれとして明記）。

代償（隠さない）: 偶奇列が16倍アンロール内に増えるため
グリフ命令列が Discrete 約 +9.7KB、Continuous 約 +19.4KB
増え、`TH111`（65,535B）余裕は減る。stab と大きな他コードが
同居するグリフでは従来より早く `TH111` に当たる場合がある。

残 FAIL: 実行命令数は依然 O(P) で、新境界を超えれば
FreeType 1M 上限で途中打ち切り／pedantic `err=139`。
TH238 は断片単独推定であり、無警告は完走保証ではない。

## 3) Modify 表合成が fullpath 外

再評価: 合成コード自体の fullpath への移設は大規模で、
並行作業との衝突リスクが高い。可能なのは**入口結果型の統一**。

実装（`kit/patched/fullpath.py`、`packaging/truesharp/__init__.py`）:

- `compile_entry_unified(src, profile=..., ...)` と `EntryResult`
  （`profile`/`ok`/`diagnostics`/`warnings`/`font_bytes`/
  `output_path`/`raw`/`codes`）を追加。既存 `compile_entry` へ
  委譲するので引数規律は同一。
- Standalone 失敗は例外でなく `ok=False`＋診断。Modify 成功は
  `ok=True`、出力は `compile_entry` とバイト同一。Modify 失敗は
  従来どおり TH コード付き例外（部分結果の形は作らない）。
- パッケージ公開面へ `compile_entry_unified` を追加（遅延解決は
  既存 `compile_entry` と同じ配置前提）。

残 FAIL: 合成コードは依然 `modify/` にあり、直接
`generate.Program` API は入口を迂回し、`compile_entry` 自体は
`Result` と `generate.Generated` を返し分ける。

## テスト

新規 `modify/test_compiler8_unintegrated.py` **31/31 PASS**
（strict 各欠落形・既定素通りの明示固定・ソース経路必須形・
推定境界・unified 両プロファイル・UNINTEGRATED 3件維持）。

境界追随で更新した既存テスト（旧境界を固定していたもの）:

- `kit/patched/test_k06_round2.py` 36/36
- `kit/patched/test_k06_round7.py` 34/34（アンカー値・境界表）
- `kit/patched/test_k06_round8.py` 25/25（警告開始点）
- `modify/test_k06_round3.py` 41/41（184/188 等）
- `modify/test_k06_round8.py` 10/10（警告開始 P=36/P=20）

関連回帰（緑）: `test_k06_stab.py` 64/64、`test_k06_when.py`
71/71、`test_k06_round9.py` 17/17、`test_k06_round10.py` 31/31、
`modify/test_k06_modify.py` 56/56、
`modify/test_k06_when_modify.py` 33/33、
`modify/test_k06_round7.py` 16/16、
`modify/test_round8_fullpath_modify_entry.py` 27/27、
`modify/test_k05_modify_types.py` 49/49、
`modify/test_k05_round4_source_types.py` 27/27。
各テスト末尾の UNINTEGRATED FAIL 3行は意図どおり残る。

## 変更ファイル

- `kit/patched/fullpath.py`（偶奇生成、推定係数、EntryResult/
  compile_entry_unified、UNINTEGRATED 文面）
- `modify/generate.py`（strict_types、偶奇生成、推定係数）
- `packaging/truesharp/__init__.py`（公開面追加）
- `spec/truesharp-spec-7.1.0-rc1-draft.md`（5.6.2(3)、5.7.6.4）
- テスト5件の境界追随＋新規1件（上記）

## 統合側への申し送り

- 仕様文面を変更したため、Lean 生成表・候補集合への影響は
  統合側で再生成／確認が必要（本作業では Lean 再生成していない）。
- STATUS.md は歴史ログ形式のため本作業では触っていない。
  compiler8 の追記は統合側でお願いしたい。
- グリフ命令列の増大（Discrete +9.7KB／Continuous +19.4KB）は
  `TH111` 余裕の減少として残る。命令列長を固定する他テストが
  あれば統合時に衝突し得る。
