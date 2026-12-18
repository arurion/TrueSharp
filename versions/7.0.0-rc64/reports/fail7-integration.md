# TrueSharp rc64 統合是正（E15/E16/F05閉後の逐次再実行回帰4件）

- 日付: 2026-12-18（作業場 `~/workspace/projects/truesharp/rc64-revision/`）
- 対象: `test_promotion_c05_f01` 113/123、`test_promotion_c06_c03` 122/126、
  `test_promotion_d01` 128/130、`modify/test_integration4`（kerning TH033で停止）。
- 原本 `~/workspace/projects/truesharp/rc64-pre6/` 3ファイルSHA-256照合OK（未変更）。
  外部出力なし。GA・凍結・完了の宣言ではない。
- 台帳集計は親が行う（本書では台帳を変更していない）。
- 前提（仕様ドラフト§5.3）: 有輪郭単純グリフは全輪郭・両軸の拘束が必須で
  未拘束は `TH002`。例外は複合グリフ・自動合成 `.notdef`・グリフ宣言
  `unsafe(IgnoreDof)` のみ。幾何操作の有無は検証の前提ではない。

## 結論

4テスト全緑（UNINTEGRATED印字は別扱いのまま成功に数えていない）。

- `test_promotion_c05_f01.py`: **123/123 PASS**（exit 0）
- `test_promotion_c06_c03.py`: **126/126 PASS**（exit 0）
- `test_promotion_d01.py`: **130/130 PASS**（exit 0）
- `modify/test_integration4.py`: **38/38 PASS**（exit 0、負例4件追加で34→38件）
- acceptance単独実行: **PASS 31 / PASS（参照モデル範囲）0 / FAIL 0 / 全31件**、exit 0

切り分けは「実装バグ2件＋テスト入力陳腐化＋期待値が現行仕様と矛盾する2件」。
期待値を書き換えたのは後者2件のみで、理由は下記4節に明記する。

## 1. 実装バグ: `Tokens.const` 添字が幾何側で解決されない（C05-rawpt-tokenconst-index）

- 症状: `raw_pt(Tokens.N)`（`const N = 0`）＋ `HorizontalBar` が `TH002`。
  仕様§5.3 DoF算定では `PointRef.AlignToGrid()`（raw_pt）は両軸算入であり、
  リテラル `raw_pt(0)` では受理される。`Contour[Tokens.N]` も同症状だった。
- 原因: 幾何Checker（`stage4_cases.Checker`）がグリフ宣言テキストだけを受け取り、
  `Tokens.const` の値を知らないため、非リテラル添字を diagged プレースホルダ
  （拘束算入なし）にしていた。生成側は既に定数解決していた。
- 修正: `Checker(const_tokens=...)` を追加し、`Contour[i]`／`raw_pt(i)` の
  ConstExpr添字で `Tokens.const`（int）をリテラルと同一に解決する。
  `fullpath.geometry_stage` が design段階で確定した const int トークン値を渡す。
  `Tokens.val` は動的であり渡さない（従来どおり `TH044`）。
- 確認: raw_pt token／式（`Tokens.N - 1`）／Contour token は受理、
  token版とリテラル版の生成バイト列は一致、範囲外 token添字は DoF無効で
  `TH002`、`Tokens.val` 添字は `TH044` のまま。

## 2. 実装バグ: Modifyで kerning/metrics/compose 名がフォント内グリフで解決されない

- 症状: `pair("H","A")`（Hのみ宣言、Aは入力フォント内）が `TH033`。
  同じく compose の `A`／`Acute` コンポーネントも未宣言のため `TH028` になる
  状態だった（kerningで停止していたため未到達）。
- 裁定（仕様§5.7.3に8項を追加、§7.1へ同期）: Modify Profileでは
  `kerning`／`metrics`／`compose` のグリフ名は、ソース宣言だけでなく
  入力フォント内グリフ（post名＋cmap文字）でも解決する。対象として
  未宣言であることは不在ではない。ソースにもフォントにも無い名前だけ
  `TH033`／`TH042`／`TH028`。Standaloneは従来どおり宣言＋`.notdef`のみ。
- 修正: `fullpath.Compiler(known_glyph_names=...)` を追加し、TH028判定
  （`_glyph_decl_stage`）と TH033／TH042判定（`design_stage`）の存在集合へ
  合流。`modify/source.py` が入力フォントの GlyphOrder＋cmap文字を渡す。
  あわせて、フォント内未宣言グリフへの明示 `metrics` でも補完値
  （advance/lsb導出）が得られるよう `design_stage` の補完対象へ追加した。
- 確認: integration4の kerning（HarfBuzzで -300 が一回だけ）・compose一致
  無操作が通り、追加した負例（不在名の TH033／TH042／TH028）と
  フォント内未宣言グリフへの metrics 適用も PASS。

## 3. テスト入力陳腐化: 補助グリフの空本体・自己参照 compose・TH068構文

いずれも期待コードは不変で、入力側を仕様に合う形へ直した。

- **c06 pure-compute/comment/string/compose-valid（TH002）**:
  `expect()` が自動宣言するコンポーネント `glyph("A") {}` は有輪郭単純
  グリフの空本体であり、§5.3どおり `TH002` が正しい。コンポーネントは
  被験対象でない補助グリフなので、自動宣言へ宣言 `unsafe(IgnoreDof)` を
  付与した。TH032系の全ケースも同じ補助宣言を使うが、期待は不変で全件PASS。
- **d01 KerningDecl／CompositionStmt（TH002）**: 同型。ペア相手 `B`、
  コンポーネント `B`／`C` は存在性のための補助グリフであり、空本体の
  `TH002` が文法受理の判定を覆っていた。補助グリフへ `IgnoreDof` を付与。
- **c05 compose系6件（TH026）**: `glyph("A") { compose("A" ...); }` は
  自己参照であり、長さ1の循環として `TH026` が正しい。被験診断
  （TH041／TH104／TH032）を分離するため、コンポーネントを `B` とし
  `unsafe(IgnoreDof) glyph("B") {}` を補助宣言する形（`GC()`）へ統一した。
  通過していた compose-032-041 も同じ理由で統一した。
- **c05 F01-068-beats-002（TH002）**: 入力の Align＋Shift は Phase 2静的
  拘束＋Phase 3変位であり合法で、`TH068` は成立しない（静的拘束対Shiftは
  競合でない）。真の静的競合 Align vs `Width.ConstrainTo(Tokens.W)` へ
  入力を替え、Y未拘束で `TH002` も同時成立する形にした。結果は `TH068`。
  先行グリフ `TH002` が後続 `TH068` に勝つ対照ケースも同じ入力へ替えた
  （従来は後続に `TH068` 自体が無く、名前どおりの対照になっていなかった）。

## 4. 期待値が現行仕様と矛盾していた2件（理由明記のうえ是正）

- **F01-empty-composite-069**: 輪郭数0の複合グリフ内 `compute` は §5.3/F05
  で合法化済み（複合は `TH069` 対象外、純粋compute合法）。旧入力は
  コンポーネント `B` 未宣言のため名前フェーズ `TH028` が正しく出ていた。
  `B` を宣言し両輪郭空として、受理（`[]`）を期待する
  `empty-composite-compute-ok` へ改めた。
- **F01-empty-compute-geo-069**: 空グリフ内 `compute { 静的幾何操作 }` は
  同一構文で文脈禁止 `TH056` が `TH069` に優先する（§5.3局所優先:
  `TH032`／`TH056`／`TH014` ＞ `TH069` ＞ `TH007`）。期待を `TH056` とし
  `empty-compute-geo-056-beats-069` へ改めた。

## 5. 優先順位の仕様裁定（ドラフトへ明記）

- **TH068 ＞ TH002**: 既存§5.3・§7.1どおり（同一グリフ内は輪郭・軸を問わず
  `TH068`、異なるグリフ間は宣言順）。実装の抑制も既存で、今回の不整合は
  テスト入力側（3節）だった。
- **TH069**: 既存§5.3どおり文脈禁止優先・複合対象外。§7.1の局所優先
  記述へも同期した（従来§7.1には TH069 の優先が無かった）。
- **TH026（compose循環）と TH032等**: §5.5.6(3)へ裁定を追加し§7.1へ同期。
  `TH026` は型検査フェーズ、位置は循環を閉じる `compose` 文の先頭。
  名前フェーズの `TH028`／`TH050` が優先。別構文間はソース位置順
  （compose前の `TH032` は `TH026` に勝ち、後の `TH032` は負ける）。
  同一 `compose` 文内ではオフセット幾何式の文脈禁止 `TH032` が局所優先で
  `TH026` に勝つが、定数性 `TH041`・型 `TH104` は勝たない（循環は
  コンポーネント名グラフだけで決まりオフセット評価に依存しないため）。
  値域 `TH063` は資源フェーズで `TH026` が先行。自己参照も `TH026`。
  現行実装の挙動はこの裁定と一致しており、プローブ5件で確認した
  （実装変更なし）。

## 変更ファイル

- 実装: `kit/patched/stage4_cases.py`（Checker const token添字解決）、
  `kit/patched/fullpath.py`（`known_glyph_names`、const token引渡し、
  metrics補完対象）、`modify/source.py`（入力フォント名集合の引渡し）
- 仕様: `spec/truesharp-spec-7.0.0-rc64-draft.md`
  （§5.5.6(3) TH026優先、§5.7.3(8) Modify名前解決、§7.1局所優先同期）
- テスト: `kit/patched/test_promotion_c05_f01.py`、
  `kit/patched/test_promotion_c06_c03.py`、`kit/patched/test_promotion_d01.py`
  （入力陳腐化是正＋4節の2件）、`modify/test_integration4.py`（負例4件追加）
- 本報告: `reports/fail7-integration.md`（台帳は未変更）

## 回帰（逐次実行、acceptanceへ算入なし）

- 対象4件: 上記結論のとおり全緑（UNINTEGRATED印字は成功扱いにしていない）。
- acceptance単独: PASS 31／参照0／FAIL 0／全31件、exit 0。
- 既存: test_fullpath／2／3、test_fail7_f05 56/56、test_fail7_e16 132/132、
  test_e15_residual 31/31、test_promotion_c07、test_promotion_near6、
  test_scope_diagnostics 43/43、test_geometry_typing、test_refparser 133/133、
  test_storage_accounting 24/24 はいずれも exit 0。
- Modify: test_modify 74/74、test_integration 23/23、test_integration2 39/39、
  test_integration3 exit 0、test_integration5 75/75。

## FAILとして残すもの（正直表示）

- 本回帰4件の残FAILはない。
- UNINTEGRATED印字（asm識別子スコープ、動的Shift生成、fullpathからの
  Modify表合成、型推論範囲、stab完了上限）は従来どおり未統合であり、
  緑とは主張しない。
- `known_glyph_names` の cmap文字は best cmap 由来であり、複数cmapで
  写像が割れる場合の曖昧判定（TH072）は対象グリフ指定側の規則であり、
  kerning等の名前解決では現行の `_resolve_gid` の解決に委ねている。
