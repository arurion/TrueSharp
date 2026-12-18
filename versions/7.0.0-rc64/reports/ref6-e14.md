# E14（P1・参照範囲）ConstExpr14行・診断対応表の実ソース検証

- 日付: 2026-12-18
- 対象: 台帳 `reports/p0-final-ledger.md` E14行
  「診断対応表とConstExpr14行対応表を一意化し、参照パーサでConstExpr30件を確認／
  実ソース式からの定数性・型推論は未実装」。
- GA・凍結宣言はしていない。原本 `~/workspace/projects/truesharp/rc64-pre6/`
  3ファイルSHA-256一致（未変更）。台帳・ZIPは編集していない。
  新規テストはacceptance31件へ算入しない。

## 結論

ConstExpr14行（仕様§3.4.3）と診断対応表（§7.1）の対象範囲は、
参照パーサの表判定ではなく単一入口 `compile_source` へ実ソース式を
通す形で検証できるようになった。新規
`kit/patched/test_ref6_e14.py`: **186/186 PASS**（exit 0）。
各行について正常な定数式（観測可能な行はCVT・metrics・kerning・
Storage総量の値まで）、動的式（TH044、composeのみTH041）、
型不一致（TH104）、値域診断（TH031／TH052／TH063／TH108、なしの行は
その旨）を確認した。acceptance単独実行は
**PASS 31 / 参照モデル範囲0 / FAIL 0 / 全31件**、exit 0（算入なし）。

ただし下記の残件3件と、スカラー＋幾何ハンドル部分集合を超える
フル型推論（K05次版送り）は未実装のままである。E14の分類繰り上げは
親判定とし、本書では「閉」と主張しない。

## 発見した実バグ（修正前プローブ、仕様根拠で修正）

1. **ConstExpr評価が演算子の型検査を迂回していた**（§3.4・§3.4.3）。
   `tokens { val X = 2.funits * 3.funits; }`、`2.funits + 3.px`、
   ビット演算・シフトへの単位型、`1.funits == 1.px`（TH023のはず）、
   `1.funits == (1 - 1)`（TH038）、`true < false`（TH023）、
   `-true`／`!1`／`~1.funits`（TH024）がすべて受理されていた。
   通常式の型推論 `_infer` は表通りだったため、ConstExpr経路だけが
   緩かった。
2. **認可外キャストの内部エラーが定数性違反に化けていた**。
   `cast<frames>(1.px)` はTH104のはずがTH044になっていた
   （`_constexpr_check` の内部エラー一覧にTH104等がなかった）。
3. **`ident.length` が定数として扱われていなかった**（§3.4.3帰納的定義3）。
   全文脈でTH044だった。あわせて `t[0]`（tape要素、動的式）が
   TH001になっていた（TH044のはず）。
4. **ゼロ多相の過剰適用**。畳み込み結果がゼロの式（`1 - 1`）や
   `Tokens.const` のゼロ参照まで単位型期待を満たしていた一方、
   `when` 変位の `0` はTH104で文脈間不一致だった。
5. **複合代入の型判定が右辺型だけを見ていた**（§3.4・§7.1診断対応表）。
   `var y: funits; y *= 2;` がTH104（合法のはず）、
   `y *= 2.funits;` と `y /= 2.funits;` が受理（TH104のはず）、
   `bool` への `&=` が受理されていた。tape要素の複合代入も同様。
6. **単位型 `% int` がTH104だった**（§3.4表は `funits /,% int → funits`
   を認可）。通常式・複合代入の双方。

## 仕様裁定（ドラフトへ反映）

- §3.4.3へ「ゼロ多相形と `ident.length` の扱い（E14、rc64確定）」を追加。
  ConstExprの期待型検査では式全体が2.6.1節のゼロ多相形の場合に限り
  単位型期待を満たす（`compose @(0, 0)` 等の既存慣用を維持）。
  計算ゼロ・`Tokens.const` ゼロ参照は通常の `int` でTH104。
  変数初期化・代入へのゼロ多相性非適用（§3.4.2）は不変。
  `ident.length` は宣言が使用より前にあり可視なtapeのみ定数とし、
  自己長さ式・宣言前参照は定数とみなさない。
  動的オペランドを含む式内部の演算子型不整合は、型が宣言から
  確定する範囲で定数性違反に優先する旨を明記した。

## 実装（`kit/patched/fullpath.py` 最小差分）

- `_const_eval` を型付き評価へ書き換え: 演算子型付けは `_infer`／
  §3.4表と同一規則（TH104／TH023／TH038／TH024）、ゼロ多相形を
  内部疑似型で追跡、動的参照（変数・`ppem`・tape要素・関数呼出）は
  非定数のまま宣言型を保持して内部エラーを定数性より先に判定。
  `ident.length` は宣言位置より後の使用でのみ定数解決。
  キャスト・単項マイナスの畳み込みオーバーフローTH049も追加。
- `_constexpr_check`／`_tape_validate` の内部エラー一覧へ
  TH104／TH023／TH038／TH024／TH059を追加。ゼロ多相は「形」限定へ。
  `_when_disp` も同じゼロ多相形規則へ統一し、再lexした引数トークンへ
  ソース位置を付与（`ident.length` の可視判定のため）。
- tape宣言の長さ・要素型マップを `_refresh_tape_decls` へ統一し、
  design前・design後・type_stageで更新（トップレベルtape含む、
  同名兄弟宣言は出現ごとに保持）。注釈付きスカラー宣言型を
  design前に先行登録し、設計空間文脈でも動的オペランドの内部
  型エラーを判定できるようにした。
- `_infer` の `%` 規則修正（単位型 `% int`）、複合代入は
  `_compound_ok` で基底演算の表適合＋結果型＝左辺型を判定
  （スカラー・tape要素の双方）。

## テスト・回帰

- 新規 `test_ref6_e14.py`: **186/186 PASS**（全件 `compile_source`
  単一入口。14行×正常／動的／型／値域、内部エラー・畳み込みエラー、
  ゼロ多相形vs計算ゼロ、優先順位
  文脈＞内部＞定数性＞期待型＞値域、診断対応表の代表行、
  型推論の到達範囲（宣言・代入・複合代入・条件・return・引数・
  tape要素・Tokens）、残件3件は分母外に印字）。
- 回帰（いずれもexit 0）: test_refparser 133/133、
  test_e10_th074 4/4、test_e15_residual 31/31、
  test_fail7_e16 132/132、test_fail11_group1 132/132、
  test_fail11_group2 106/106、test_scope_diagnostics 43/43、
  test_geometry_typing・test_fullpath・test_fullpath2・
  test_fullpath3・test_promotion_near6（既存の未統合FAIL印字のみ）、
  test_promotion_e10_c08 29/29、test_storage_accounting 24/24。
- acceptance: PASS 31／参照0／FAIL 0／全31件、exit 0（算入なし）。
- 原本3ファイルSHA-256一致。

## 残件（未実装として正直に残す）

1. 兄弟ブロックで宣言された同名tapeの `.length` 可視性は
   スコープ検査しておらず受理される（宣言位置の前後だけで判定）。
2. 注釈なし `var`（型推論で決まる型）の動的オペランドを含む
   内部型エラーは、設計空間文脈ではTH104でなくTH044になる
   （注釈付き宣言・関数戻り型・tape要素型ではTH104を判定済み）。
3. 長さが `Tokens.const` で書かれたtapeの `.length` を
   設計空間文脈（metrics等）で使うとTH044になる
   （design後の文脈では解決する）。
4. スカラー＋幾何ハンドル部分集合を超えるフル型推論・全診断の
   完全検証はK05次版送りのまま。本テストの合格はその範囲を
   主張しない。

## 変更ファイル

- `spec/truesharp-spec-7.0.0-rc64-draft.md`（§3.4.3裁定1段落）
- `kit/patched/fullpath.py`（上記4点）
- `kit/patched/test_ref6_e14.py`（新規）
- `reports/ref6-e14.md`（本書）
