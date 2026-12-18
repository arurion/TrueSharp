# 残FAIL group2: E16 / F05

GA・凍結宣言はしていない。原本3ファイルのSHA-256は記録値と一致（未変更）。
台帳 `reports/p0-final-ledger.md` は編集していない（統合は親）。
本作業のケースは acceptance 31件へ算入しない。

## 結論（推奨分類）

| ID | 推奨分類 | 根拠 | 残FAIL |
|---|---|---|---|
| E16 | 反映済み／**FAIL**（残件を狭めた） | スコープ・可視性・return・unsafe継承境界を単一入口 `compile_source` で69件検証し全PASS。下記3件の実バグを修正 | `asm`内部識別子のスコープ検査なし、大文字開始の未宣言名は `TH010` でなく幾何段階 `TH004`、fullpath文法サブセット外の名前解決は未統合 |
| F05 | 反映済み／**FAIL**（残件を狭めた） | `raw_pt`文脈表14件＋点ごと・輪郭ごと・軸ごとDoF 23件を単一入口で検証し全PASS。輪郭単位判定と範囲外点の非算入を実装 | 幾何操作が一切ないグリフ（空・computeのみ・ブロック内のみ`IgnoreDof`）はCheckerの `geo_used` ゲートで `TH002` にならない。輪郭数0グリフの `raw_pt` 静的操作は表の `TH069` にならない。`InterpolateBetween` の `raw_pt` 対象軸は基準点共通拘束軸でなくChecker軸 |

どちらも「閉」にはしない。残FAILはテスト末尾にもFAIL行として明記した
（分母には含めない）。

## 発見した穴と修正（`kit/patched/fullpath.py` 最小差分のみ）

他担当ファイル（`stage4_cases.py` 等）と仕様ドラフトは編集していない。
仕様ドラフトは並行編集中だったため、表の文面是正案は下に残すに留めた。

1. **prep/top可視性の逆転（E16）**: トップレベル宣言は後続 `prep`
   グローバルを見え（`var y = g; prep { var g = 1; }` が素通り）、
   逆に先行 `prep` グローバルを見えなかった
   （`prep { var g = 1; } var y = g;` が `TH010`）。
   `var y = g; var g = 1;`（トップレベル前方参照）も素通りしていた。
   → `scope_stage` で prep/top 直下宣言をソース順の単一逐次名前空間
   として扱うよう修正。トップレベル `tape` は初期化式がなく
   prep開始時ゼロ初期化のため全域可視のまま。fn/グリフは従来どおり
   全グローバル可視。同名再宣言は後出側で `TH011`。
2. **変数呼出 `TH065` の位置依存（E16）**: 式文では `TH065` だが、
   初期化式・return・引数内の `x()`（変数・仮引数・`tape`・幾何
   エイリアス）は素通り／`TH057`／`TH004` になっていた。
   → `_resolve` の `note_call` で可視変数・グローバル・`tape` の
   呼出を全位置で `TH065` とし、呼出グラフ辺は作らない。
   `t[0]()` 形式も同様。関数名と同名宣言がある場合は宣言の
   `TH011` がフェーズ順で優先する。
   あわせて `_root_decls` が `for` 初期化部変数を大域と誤認して
   いた点を修正（括弧深度も見る）。ループ後 `g()` は `TH057`。
3. **DoFが軸全体判定だった（F05）**: Checkerはグリフ全体で軸が
   拘束されれば足りるとしていたため、2輪郭のうち片方だけ拘束、
   軸が輪郭間で割れた拘束、範囲外 `raw_pt(99)`／`raw_pt(-1)` の
   `AlignToGrid` がすべて素通りしていた。
   → `geometry_stage` に `_DofChecker`（Checkerサブクラス）を置き、
   実際にTouchされる点・軸を記録して輪郭×軸で再判定し、不足時に
   `TH002` を追加する。Align/Touch/ConstrainToは代表点＋`SHP`
   追従点、ConstrainToは外側・内側両エッジの構成頂点へ展開する
   （Baseline和集合が複数輪郭に跨るケースで確認）。Shiftは点ごと
   記録で、条件付き（`anchor=False`）・`when`・`stab` は算入しない。
   Checkerの `TH002` は取り消さない。複合グリフ、グリフ宣言
   `unsafe(IgnoreDof)`、セレクタ抽出失敗（`TH004`/`TH067`）は
   既存判定のまま。ブロック内のみの `IgnoreDof` は免除にならない
   ことを確認した。

## 仕様ドラフト現状（未編集・是正案）

- §3.7末尾「スコープ・return・unsafe継承の共通規則」と
  §5.6.1レキシカル継承・§4.2は、字面だけ読むと「compute・制御構文を
  越えて継承しない」vs「内部のすべてのブロックへ継承」で衝突して
  見える。実装と他節（§5.3 DoF算入例 `compute { unsafe(RawPoints) }`、
  §5.4/§5.6.2配置規則）からは、**フラグ自体はレキシカルに継承され、
  静的幾何操作・when・stabの配置可否が文脈で別に決まる**のが正。
  §3.7側へその一文を足すのが望ましい。
- §7.1 `raw_pt` と DoF 算定表は存在するが3行が曖昧:
  (a) `compute`／制御構文内行は、静的操作 `TH056` と無条件Shiftの
  DoF算入・条件付き/`when` Shiftの非算入・権限なしShiftの `TH007`
  を分けて書くべき。(b) 範囲外インデックス行「既存の定数・範囲
  診断を優先」は§3.2.2（静的エラーとせずDoF無効＋未定義動作）と
  食い違う。(c) 輪郭数0行の `TH069` は現行実装では
  compute/asm/when/stab のみに発火し、`raw_pt` 静的操作単独では
  発火しない。表か実装のどちらかを寄せる必要がある（本作業では
  FAILとして残した）。

## テスト

- 新規 `kit/patched/test_fail11_group2.py`: **106/106 PASS**
  （E16: スコープ24・呼出9・return18・unsafe継承18、
  F05: `raw_pt`文脈14・DoF 23）。全件 `compile_source` 経由。
  残FAIL 5項目は末尾にFAIL行で明記（分母外）。
- 回帰（逐次実行）: test_scope_diagnostics 43/43、
  test_fullpath2 50/50、test_fullpath3 43/43、
  test_geometry_typing 51/51、test_storage_accounting 24/24、
  test_refparser 133/133、test_promotion_near6 27/27、
  test_promotion_e10_c08 29/29、test_i06_i07_single_entry 7/7。
- 既存FAIL（本変更範囲外、並行作業域とみられる）:
  test_fullpath 37/39（複合グリフ `TH028` vs `TH032` 優先）、
  test_promotion_d01 125/130（metrics/kerning/compose/`TH058` 系。
  本変更で `name-for-var-leak` は是正され124→125）、
  test_promotion_c06_c03 20/126（同 `TH028` 優先）。
  これらを緑とは主張しない。

## 変更ファイル

- `kit/patched/fullpath.py`（上記3点＋`_root_decls` 括弧深度。
  作業開始時点からの差分のみ）
- `kit/patched/test_fail11_group2.py`（新規）
- `reports/fail11-group2.md`（本書）
