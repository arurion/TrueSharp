# E16残件（asm内部識別子・大文字未宣言名・文法サブセット外）

- 日付: 2026-12-18
- 対象: E16残件3件のみ（`reports/fail11-next.md`／`fail11-group2.md`）。
- GA・凍結宣言はしていない。原本 `~/workspace/projects/truesharp/rc64-pre6/`
  3ファイルSHA-256一致（未変更）。新規テストはacceptance31件へ算入しない。
- 台帳はE16行のみ更新（集計は親担当）。

## 結論

E16は**閉**。残件3件を仕様裁定＋実装修正＋単一入口テストで詰めた。
新規 `kit/patched/test_fail7_e16.py`: **132/132 PASS**
（修正前は60/130、raw_pt裸使用2件追加後132件）。
acceptance単独実行: **PASS 31 / 参照モデル範囲0 / FAIL 0 / 全31件**、exit 0。

## 発見した穴（修正前プローブ）

1. **大文字未宣言名の素通り**: スカラー位置の大文字未宣言名が診断なしで
   受理されていた（`prep { var y = Foo; }`、`var y = Foo;`、
   fn `return Foo;`、glyph/compute内、`val e = Foo;`、代入左辺、
   条件式、ForInit、添字式、引数、`ShiftX(Foo)`、`raw_pt(Foo)` は
   `TH044`、`Contour[Foo]` は `TH014`、宣言前参照・自己初期化・
   ブロック後参照も素通り）。呼出 `Foo()` とメンバー連鎖
   `prep { var y = Foo.Bar; }` は生成段階の例外由来で幾何 `TH004`。
   保護識別子の裸使用（`Width`／`AlignToGrid`／`RawPoints`／`All`／
   `PointRef`／`Render`／`length`）も素通り、`Tokens` 裸使用は `TH004`。
   輪郭数0グリフの `Foo.Bar.AlignToGrid();` も素通り（抽出が走らない）。
2. **asm標準ニモニック欠落**: OpenType標準ニモニック30種
   （`SPVTL`／`SFVTL`／`SDPVTL`／`SHC`／`SHZ`／`MSIRP`／`SPVFS`／
   `SFVFS`／`GPV`／`GFV`／`SFVTPV`／`ISECT`／`RTHG`／`SROUND`／
   `ROFF`／`RUTG`／`RDTG`／`SANGW`／`AA`／`FLIPPT`／`FLIPRGON`／
   `FLIPRGOFF`／`GETINFO`／`IDEF`／`ROLL`／`DEBUG`／
   `GETVARIATION` 等）が未知ニモニック `TH001` になっていた。
   フラグ付き命令の `SVTCA[];`／`SVTCA;` は仕様文面（空`[]`は
   `TH001`）に反してフラグ0として受理されていた。
   一方、未知・小文字ニモニック、変数名・予約語のニモニック位置、
   識別子引数は既に `TH001` で、同名ユーザー宣言との干渉もなかった
   （「スコープ検査なし」は実態として正しい設計だったが未明記）。
3. **文法サブセット外**: tokens/metrics/kerning/composeオフセット/
   属性/stab列挙/unsafeフラグ/型位置/tape長/when範囲は既に診断が
   統合されていた（プローブで全件確認）。単一入口テストで固定した。
   裸 `raw_pt`（グリフ内）はCheckerパーサ由来の `TH001` が
   本来の診断を覆っていた。

## 仕様裁定（ドラフトへ反映）

- §3.7へ「未宣言名・保護識別子の位置分類（E16、rc64確定）」を追加。
  大文字・小文字は分類根拠にしない。値位置は `TH010`、呼出位置は
  `TH057`、グリフ内未知セレクタ連鎖先頭は `TH004`（幾何フェーズ、
  輪郭数0でも素通り禁止、`TH032`／`TH056`／`TH014` 局所優先維持）、
  グリフ外連鎖は `TH010`（幾何風連鎖・既知基底は `TH022` 優先）、
  保護識別子（メンバー・メソッド・フラグ・列挙子・幾何型名・裸
  `Tokens`）の値使用は `TH010`（本来位置では `TH012`／`TH001`／
  `TH051`／`TH005` 等を優先）、裸 `raw_pt` はグリフ内 `TH058`・
  グリフ外 `TH022`。本体走査外の文法位置でも名前解決を省略しない。
- §3.7 unsafe継承の字面衝突を是正（group2是正案）: フラグ自体は
  レキシカルに継承され、静的幾何操作・when・stabの配置可否は
  文脈で別に決まる。呼出先・グリフ境界は越えない。
- §4.4へ「asm内部識別子の分類」を追加: ニモニックのみでユーザー名を
  参照・宣言しない、識別子引数・変数名ニモニックは `TH001`
  （構文フェーズ、`TH048` より優先、Dead関数内でも省略なし）、
  標準表全ニモニック受理（スタック効果未確定は `TH115` 等で別判定）。
  フラグ付き命令の `[]`・省略は `TH001`（フラグ0へ暗黙補完しない）。
- §7.1診断対応表へ上記6行を追加。

## 実装（`kit/patched/fullpath.py` 最小差分）

- `SELECTOR_BASES` 定数を追加し、`_scope_walk` の識別子判定を
  位置分類へ書き換え（既知基底は幾何段階へ、`Tokens` 裸は `TH010`、
  裸 `raw_pt` はグリフ内 `TH058`、保護識別子の値使用は `TH010`、
  グリフ内未知大文字連鎖先頭は `TH004` を送出して輪郭数0も覆う、
  それ以外の未宣言名は大文字でも `TH010`）。
  `unsafe(...)` フラグ位置と `stab` 列挙値位置は従来どおり除外。
- `_resolve` の呼出解決: 未宣言の大文字呼出も `TH057`
  （保護識別子の呼出はスコープ／文脈段階が所有）。
- `_ASM_OPS` へ標準ニモニック30種とフラグ上限
  （`SPVTL`／`SFVTL`／`SDPVTL`／`SHC`／`SHZ`／`MSIRP`）を追加。
  フラグ付き命令は明示 `[n]` 必須（`[]`・省略は `TH001`）。
- 幾何段階: Checker由来 `TH001`（構文段階通過後のパーササブセット
  拒否）が同グリフ内の既存致命診断を覆わないようした。
- 陳腐化した残FAIL印字を是正: `test_scope_diagnostics.py` の
  unintegrated行、`test_fail11_group2.py` 末尾のE16残件部分
  （F05残件はそのまま残した）。

## テスト・回帰

- 新規 `test_fail7_e16.py`: **132/132 PASS**（全件 `compile_source`
  単一入口。値位置20・連鎖/呼出10・宣言済み大文字7・保護識別子16・
  asm識別子/標準ニモニック49・文法サブセット外位置23・
  unsafe継承/配置2、その他）。
- 回帰: test_fail11_group2 106/106、test_scope_diagnostics 43/43、
  test_fullpath 39/39、test_fullpath2 50/50、test_fullpath3 43/43、
  test_geometry_typing 51/51、test_refparser 133/133、
  test_storage_accounting 24/24。
- acceptance: PASS 31／参照0／FAIL 0／全31件、exit 0（算入なし）。
- 並行作業中の他項目域の既存FAIL（本変更範囲外、緑とは主張しない）:
  test_promotion_c05_f01 113/123（DoF `TH002`・compose自己参照
  `TH026` 系）、test_promotion_c06_c03 122/126（`TH002` 系）、
  test_promotion_d01 128/130（`TH002` 系）。いずれもF05等の
  並行編集中の領域で、本作業の差分（スコープ位置分類・asm表）は
  関与していない。統合時に親が再実行して判定すること。

## 変更ファイル

- `spec/truesharp-spec-7.0.0-rc64-draft.md`（§3.7・§4.4・§7.1）
- `kit/patched/fullpath.py`（上記4点）
- `kit/patched/test_fail7_e16.py`（新規）
- `kit/patched/test_scope_diagnostics.py`／`test_fail11_group2.py`
  （陳腐化したE16残FAIL印字のみ）
- `reports/p0-final-ledger.md`（E16行のみ「閉」へ。集計は未更新）
- `reports/fail7-e16.md`（本書）
