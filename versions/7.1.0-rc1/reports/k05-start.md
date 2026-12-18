# K05 フル型検査 着手報告（7.1.0-rc1）

日付: 2026-12-18
対象: `kit/patched/fullpath.py`（単一入口 `compile_source`）
rc64凍結版は変更していない（凍結ZIP SHA-256 `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574` 不変確認）。
GA宣言はしていない。未完・FAILは明記する。

## 棚卸し（現行の未統合範囲）

`UNINTEGRATED` 3件のうち型関連は「full type inference beyond scalar +
geometric-handle subset」の1件。ただし実測（スカラ約1,500ケース、
幾何・文脈約200ケース、棚卸しプローブ）では、未統合と明示されていない
範囲でも型エラーが素通りする箇所が複数あった。型推論中核 `_infer`
自体はスカラ演算表・比較・cast・tape要素・引数・戻りを概ね正しく
検査しており、穴は主に「式が現れる位置の網羅」と「型環境の平坦さ」
にあった。

確認した素通り（修正前は全て `codes=[]` で生成）:

1. 式文の関数呼出は引数を型検査しない（`f(1.px)`、void引数、内部式）。
2. `for` 条件式が無検査（非bool、内部の型・定数エラー）。
3. ゼロ多相が算術・複合代入へ過剰適用（`1.px + 0`、`true + 0`、
   `x += 0`、`x /= 0` が素通り。仕様§3.4.2ではゼロ多相は比較のみ）。
4. 同名・異型の別スコープ宣言で型環境が漏れる（兄弟ブロック・別関数・
   別グリフ・tape同名。素通りと誤検出の両方、順序依存）。
5. 注釈なし宣言への `void` 初期化が素通り。
6. `AlignToGrid(引数)` の個数・型・内部式（`1/0` まで）が無検査。
   `Touch(引数)` も同型。
7. `when` アームの非変位アクションがリテラル／`Tokens.W` だと素通り
   （期待 TH014）。
8. `TokenRef` 別名が `Shift` 引数に漏れる（仕様§3.2.1の伝播限定に反する）。
9. 幾何エイリアスへの添字 `e[0]` が素通り／誤コード（期待 TH066）。

健全だった範囲: 二項演算表（全型ペア）、単項、初期化・代入・複合代入
（ゼロ多相以外）、値文脈の引数・戻り、`if`/`while` 条件、cast表、
tape要素・添字、関数型・val/tape宣言、stab値、compute文脈、幾何一般。

## 実装した修正

`kit/patched/fullpath.py` に上記1–9を修正し、新規
`kit/patched/test_k05_typecheck.py` **69/69 PASS**。

- 式文fn呼出・forヘッダ（条件TH107、init/update含む）へ `_infer` 適用。
- ゼロ多相を比較とConstExpr期待型のみに限定
  （`combine`／`_const_eval.combine_type`／`_compound_ok`）。
  `unit*0` は合法のまま、`x/=0` 等は TH106。
- 位置ベースのスコープ付き型環境 `_scoped_types`
  （fn引数＋var/val宣言、波括弧スコープ終端、最新宣言優先）。
- 注釈なしvoid初期化 TH104、AlignToGrid/Touch引数 TH016＋内部式検査、
  when非変位 TH014、TokenRef別名Shift TH104、幾何別名添字 TH066。

期待値更新1件: `test_fullpath3.py` の `type-infer-zero-poly-arith`
（`10.funits + 0` を合法としていた）は仕様§3.4.2と矛盾する素通り
そのもののため、理由コメント付きで TH104 へ更新した。それ以外の
期待値は変更していない。

## 回帰

逐次実行で全て終了コード0: 新規69/69、fullpath/2/3、geometry_typing、
scope_diagnostics、promotion各件、ref6各件、refparser、e03/e10/e15、
fail7 e16/f05、i06_i07、storage、unintegrated、extractor、d03_shadow、
a05、c01/c02、contour、modify＋integration1–5＋gs_errata、
a01_blind2_compare。

未実行・既存FAIL:
- `test_fail11_group1/group3` は旧仕様ファイル名参照でFileNotFound
  （本変更と無関係の既存不整合、未修正）。
- a01盲検系の残りとqemu系は重いため関連回帰から除外（未実行）。

## 残FAIL（K05未完）

- tape要素型と幾何別名envはスコープ横断で平坦なまま（兄弟tape／
  別グリフ同名別名は型を共有し得る）。prep/top大域を宣言ブロック外で
  使う場合は平坦表へフォールバックする。
- 既存 `UNINTEGRATED` 3件（型推論の残り、stab select=All上限、
  Modify表合成）は従来通りFAIL表示。なお `UNINTEGRATED` は診断に
  結び付いておらず、docstringの「FAIL扱い」主張と実態がずれている点も
  未修正。
- 仕様判断待ち: `EdgeRef.ShiftX/ShiftY` 両軸認可（仕様表）対実装の
  TH002拒否、`.Touch` の認可表不在、ConstExpr呼出引数内部エラーの
  TH044化（§3.4.3優先順位違反、fatalではある）。

K05は着手・第一弾完了であり、完了とは主張しない。
