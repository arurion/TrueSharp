# round2 統合: 所有外配線の解消（2026-12-18）

`reports/round2-k04.md` / `round2-k05.md` / `round2-k06.md` /
`round2-k08.md` で所有外として残った配線を解消した。
**GA・完了・凍結の宣言はしない。K04/K06/K08 完了とも主張しない**
（残FAILは末尾）。rc64 凍結 ZIP は不変（SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
を作業前後で照合）。外部出力なし。回帰は逐次実行した。

## 1. K04 配線

### (a) `modify/generate.py` curve_extreme の単一API化

旧コピー（`_curve_segments` + 本体）を削除し、
`generate.curve_extreme(contours, contour_flags, starts, ci, which)`
は形式変換（座標列+flags → `(x, y, on)` 列）だけを行って
`extraction.curve_extreme` へ委譲する。診断は `GenerateError` へ
コード保持で翻訳する。意図的挙動変更は round2-k04 記載の4点
（平坦極値辺の全体 union、implied 結合点の構成頂点化、全
off-curve 真輪郭、空輪郭 TH004・未知方向 TH014。旧コピーは
TH067／候補漏れ／誤値／IndexError・TH073 だった）で、
`curve_align` 生成も同じ結果を使う。形の不正（ci 非整数、
flags/starts 不整合）は直接API検証として TH073 を維持した。

`test_k04_round2.py` の「旧コピーとの等価性」節は委譲確認へ
書き換え（ランダム60件の一致は変換の健全性確認として残し、
旧コピーと乖離していた平坦／implied／全off／空／未知方向／
範囲外を Modify 形式で直接 assert）。39/39 → **47/47 PASS**
（下記 (b) の言語経路4件を含む）。

### (b) fullpath member= 配線（使用部分タイ、仕様3.6.1節7項）

- `fullpath._geo_object`: 直接チェーンが単一メンバー
  （`.Outer` 等）を名指す場合は `sel_pair`/`sel_bar` へ
  `member=` を渡す。メンバーなし（ペア AlignToGrid）・
  `Width`/`Height` はペア全体判定のまま。未使用側は生成へ
  使われない（返るのは使用メンバーの辺のみ）。
- `fullpath._resolve_pt`: `member=` を透過。
- 別名経由: `_binding_objs` が束縛の head/members を保持し、
  ペア別名を単一メンバーで使う場合は `member=` で再解決する
  （生成側）。ただし下記残FAILのとおり Checker 側の宣言時判定が
  先に立つため、現状この経路で受理が広がることはない。
- `stage4_cases.Checker._resolve_chain`: 診断側も同じ配線が
  必要だったため、メンバー連鎖を先読みして `member=` を渡す
  （`Width`/`Height` を含む連鎖はペア全体）。これがないと
  生成だけ直しても Checker が TH067 で止める。

言語経路で確認（two_holes: Outer 一致・Inner 相違）:
`VerticalPair.Leftmost.Outer.AlignToGrid()` 受理+生成、
`val e = VerticalPair.Leftmost.Outer; e.AlignToGrid()` 受理+生成、
`.Inner` は TH067、ペア全体は TH067（test_k04_round2 に追加）。

### (c) c02 独立実装Bの共有頂点追随

`a01_a05_two_impl.py` の `pairs()` 適格判定へ「両境界が構成
頂点を共有する対は候補不成立」（3.6.1節5項）を追加。
`test_c02_two_impl.py` は 15/16（fuzz 189/240）→
**16/16 PASS、fuzz 240/240 一致**。期待値は書き換えていない。

### (d) 追加で見つけた同種の配線漏れ: blind2

回帰で `test_a01_blind2_semantics.py` が disagree=3 で落ち、
原因が同じ共有頂点規則の未追随だったため統合範囲として解消した:

- `a01_blind2.extract2` の対形成へ共有頂点除外を追加。
- `a01_blind2` の `geo_diag` ガードがどこからも設定されておらず、
  抽出失敗 TH004 が DoF TH002 に覆われていた欠陥を修正
  （抽出失敗時にグリフの `geo_diag` を設定）。
- テストの `curved-align` ケースは前提が変わった（曲線輪郭の
  唯一の垂直対が共有頂点対となり両実装とも TH004 が正）ため、
  「受理」ではなく「TH004 で一致」を assert するよう理由
  コメント付きで更新。

結果: semantics **agree=40 disagree=0**、compare
**agree=87 disagree=0 skipped=4**（再実行済み）。

## 2. K06 spec提案の反映と Storage 追随

### spec（`spec/truesharp-spec-7.1.0-rc1-draft.md`）

1. **5.6.2節3項 TH238 規範化**: `select = All` 断片単独の
   推定実行命令数（ホスト時刻最悪ケース）が 1,000,000 超で
   グリフごと警告 TH238 を1件送出 MUST。係数は診断決定論性の
   ため仕様に固定した（軸・フィールド 3,650／振幅0・巨大
   2,450、lerp32 `700+300·bitlen(k)+1600·max(0,bitlen(k)-25)`、
   基礎 5,600/フィールド、例外区間 20/区間/頂点＋軸コスト差）。
   警告である理由・無警告は完走保証でないこと・境界付近の
   誤警告/見逃し・係数変更には本項改訂が要ることを明記。
2. **5.6.2節8項 Storage 一律20**: プロファイル・モード・
   stepping・select・P 不問で 20 スロット。両プロファイルとも
   Continuous は並行 RNG 生成とし変位場を保持しない MUST NOT。
   rc64 `max(20, 16+4P)` からの変更で Storage レイアウトが
   変わり得る破壊的変更である旨を明記。5.2節・5.7節の同趣旨
   記述も追随。
3. **7.1節 TH238 登録**: 警告フェーズ表へ追加、7.1.3 へ
   `TH238 StabAllInstructionCapRisk` 行を追加、「TH238 は予約・
   未登録」記述を更新（TH114 は予約のまま）。
4. ヘッダ変更一覧へ K06 項目を追加。

### refparser

`kit/patched/refparser.py` の `CODE_PHASE` 警告リストへ TH238 を
追加。fullpath 側の phase 明示は明示のまま残しコメントを更新。

### Modify stab Storage 追随（可否判定: 可能、実施した）

Modify の Continuous select=All はフィールドテープ 4P を実使用
していたため算定だけでは変えられなかったが、並行 RNG 化は
可能と判定し実施した:

- `modify/generate.py` `_stab_code_inner`: Continuous All を
  D_s 用 `__x` と D_{s+1} 用 `__x1` の並行進行へ置換。
  頂点・軸ごとに両 RNG を交互に進め（乱数消費順は頂点順に
  X, Y を両フィールドで保持）、頂点ごとに lerp32→SHPIX。
  テープ確保・`field(store_tape)` 経路を削除。実使用は
  13 スロット（変数13、spill なし）で確保20内。
  意味論は既存 `test_k06_modify.py` の all-cont-neg
  （t=-3、例外・軸マスク込み、FreeType 両ビルド変位場一致）で
  確認済み。コード量・実行命令数は頂点ごと展開のため O(P) の
  まま（16倍アンロールループ化はしていない）。
- `modify/storage_plan.py` `stab_alloc`: 一律20。
- `kit/patched/a01_blind2.py` の同等算定も一律20へ追随
  （round2-k06 提案4）。

### 旧算定期待値テストの更新（理由コメント付き）

- `test_storage_accounting.py` stab-vars-counted: 32 → 20
- `test_d03_e03_shadow.py` fp-stab-continuous-accounting-p4/p8:
  32/48 → 20/20
- `test_unintegrated.py` stab-all-storage-canonical:
  P20→P52 の Storage 差 128 → 0（平坦化が正）
- Modify 側も同種: `test_d03_shadow_modify.py`（確保量式・計画・
  生成確保 64→20、不足境界 48/47→20/12。実使用13のため）、
  `test_k06_modify.py`（RSP Continuous 確保量 → 20）

いずれも「旧算定はダミー水増し／テープ実使用分であり、並行
RNG 化と仕様5.6.2節8項改訂により一律20が正」という理由を
テスト内コメントに明記した。生成・Storage 照合
（`storage_match=True`）は維持されている。

## 3. K08 test_k08_ga_lean の陳腐化更新

- `kit/patched/test_k08_ga_lean.py`: 前提を「内容未更新コピー」
  から「K08第2弾で再抽出済み・全面再抽出ではない」へ更新。
  宣言数スナップショット 253/458/51/37/1（計800）→
  263/463/52/37/1（計816、V71 節追加分）、Lean ヘッダ確認を
  7.1 ドラフト表記へ、TH238 登録（診断92件）確認を追加。
  **39/39 PASS**。
- TH238 登録に伴い Lean 診断表も追随した（これをしないと
  仕様表と Lean 表の対応検査が落ちる）: `DiagCode.TH238`
  追加、`allSpecDiagCodes` 91→92、`diagToNat` 採番、
  `diag_registry_91` → `diag_registry_92`、関連定理の件数。
  `ga-lean/test_k08_round2_lean.py` も 92 件前提へ更新し
  **17/17 PASS**。Lean 4.22.0 で再コンパイルし警告なし・
  終了コード0（所要1分52.681秒、sorry/axiom 追加なし）。
- `ga-lean/GA-readiness-report-7.1.0-rc1-draft.md`: 仕様・Lean
  の SHA-256 を現行実体へ更新（仕様
  `736000bd72a25ceb641454bd7d37973700b2f34abb81826cf6024974f12de071`、
  Lean
  `24e38d3e5eaeb1e86c5b45e22018b8c6b66cbdb25e02941d5e45de99a5502877`）、
  診断92件・TH238・再コンパイル記録・test 更新済みを反映。
  判定内訳（対応あり2／部分対応8／欠落14）は不変。

## 回帰（逐次実行、すべて exit 0）

- kit: k04_round2 47/47、k04_extraction 23/23、k04_2 12/12、
  c02_two_impl 16/16（fuzz 240/240）、extractor_unify 186
  mismatch=0、contour_material 7/7、c01 10/10、
  geometry_typing 51/51、i06_i07 7/7、promotion_c06_c03 126/126、
  scope_diagnostics 43/43、ref6_a06_c10_c11 148/148、
  fail7_e16 132/132、k05_typecheck 154/154、fullpath 39/39、
  fullpath2 50/50、fullpath3 43/43、refparser 133/133、
  storage_accounting 24/24、d03_e03_shadow 0 failures、
  unintegrated 0 failures（UNINTEGRATED 3件の FAIL 行は従来どおり
  表示）、k06_round2 36/36、k06_stab 64/64、k06_when 71/71、
  e15_residual 31/31、a01_blind2_semantics agree=40/0、
  a01_blind2_compare agree=87/0 skipped=4、k08_ga_lean 39/39
- modify: test_modify 74/74、integration 23/23、integration2
  39/39、integration3 31/31、integration4 38/38、integration5
  75/75、d03_shadow_modify 78/78、storage_plan 39/39、
  k06_modify 56/56、k06_when_modify 32/32、k05_modify_api
  110/110、stackpeak 55/55、gs_errata fails=0
- ga-lean: test_k08_round2_lean 17/17、Lean 4.22.0 コンパイル
  警告なし exit 0

## 残FAIL・未完（正直表示）

- **ペア別名経由の使用部分タイ**: `val p = VerticalPair.Leftmost;
  p.Outer.AlignToGrid();` は Checker が宣言時点でペア全体として
  判定するため、Outer 一致でも TH067 のまま（誤受理はしない
  保守側）。直接チェーンと宣言時メンバー
  （`val e = ....Outer`）は解消済み。別名の遅延判定は診断位置・
  未使用別名の扱いを含む設計判断が要るため未実施。
- **Modify 直接 Program API では TH238 が出ない**。ソース経路では
  fullpath の TH238 が伝播するが、推定係数は Standalone 正規
  生成基準であり、Modify 生成（頂点ごと展開、16倍アンロール
  ループなし）の実コストとは一致しない。Modify 側の実測係数
  取得と直接API警告経路は未実施。
- select=All の上限超過時の完走自体は依然できない
  （UNINTEGRATED に FAIL 表示のまま。TH238 は警告）。
  推定式は実測当てはめで境界付近の誤警告・見逃しがあり得る。
  TH238 の診断位置は pos=0。stab 以外のグリフコード分は
  数えていない。
- K04 従来残FAILは不変: 200頂点級病理的自己交差の性能、
  曲線材料判定の float 推定と undetermined 帯、歴史的暫定抽出
  `stage2_cases.py` の残置、Standalone CapHeight 基準の複合 H
  展開、共有頂点除外の実フォント全グリフ影響未測定、
  blind2 oracle の既知欠陥記録（今回の2件は直したが全面監査
  ではない）。
- K08 残FAILは不変: Lean 全面再抽出（NormativeLaw・義務矛盾
  検査・代表点・型検査/抽出/when・stab 全面形式化）未完、
  GPOS 未再現（uharfbuzz 欠落）、部分対応行の分母・判定不一致、
  ネイティブ IA32 実機未確認等。TH238 の Lean 形式化は診断表
  登録のみで、推定式・発火条件のモデル化はしていない。
- UNINTEGRATED 3件（型検査網羅性、stab select=All 総命令数
  上限、Modify 表合成）は FAIL 行として表示され続けている。

## 変更ファイル

- `modify/generate.py`、`modify/storage_plan.py`
- `kit/patched/fullpath.py`、`kit/patched/stage4_cases.py`、
  `kit/patched/a01_a05_two_impl.py`、`kit/patched/a01_blind2.py`、
  `kit/patched/refparser.py`
- `spec/truesharp-spec-7.1.0-rc1-draft.md`
- `ga-lean/truesharp-7.1.0-rc1-lean4-all-draft.lean`、
  `ga-lean/GA-readiness-report-7.1.0-rc1-draft.md`、
  `ga-lean/test_k08_round2_lean.py`
- テスト: `kit/patched/test_k04_round2.py`、
  `test_storage_accounting.py`、`test_d03_e03_shadow.py`、
  `test_unintegrated.py`、`test_k08_ga_lean.py`、
  `test_a01_blind2_semantics.py`、`modify/test_d03_shadow_modify.py`、
  `modify/test_k06_modify.py`
- 本報告 `reports/round2-integration.md`
