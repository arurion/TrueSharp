# 第6段階 TH002/TH068優先とConstExpr対応表

- 対象: `spec/truesharp-spec-7.0.0-rc64-draft.md`
- 原本: 変更なし（SHA-256 `b5f2f03be27de075a6ba2476d7d8b14ce1c79fcef1b05d903e7941ebdb1cd34e`）
- ドラフトSHA-256: `3d8c3f8aa4fca29b46c363618c4ac8f9c769f6be3147399aeb4ccc0258599812`
- 外部出力: なし
- GA・凍結宣言: しない

## 確定内容

1. **TH002/TH068同時成立優先（5.3節、7.1節）**
   - 同一グリフ内では輪郭・軸の一致を問わず `TH068` を優先し、そのグリフについて `TH002` を報告しない。理由は、拘束競合下では拘束集合が一意でなくDoF算定を確定できないため。
   - 同一グリフ内の複数 `TH068` は、競合を成立させた後出操作のソース位置順で最初の1件。
   - 異なるグリフ間ではグリフ宣言のソース順を優先（先行グリフの `TH002` が後続グリフの `TH068` より先）。
   - `unsafe(IgnoreDof)` は `TH002` のみ免除し、`TH068` は通常どおり送出。

2. **ConstExpr文脈×値域診断完全対応表（3.4.3節）**
   - ConstExpr要求文脈を14行で列挙し、表外への拡張を禁止した。
   - 文脈: tokens val／const、metrics advance／lsb／rsb、kerning、compose @(x,y)、tape長N、Contour[expr]、raw_pt、when変位、stab interval／inject_bytecode_glitch／displacement。
   - 各行に期待型、定数性違反（TH044、composeのみTH041）、型不一致TH104、値域診断（TH031／TH052／TH063／TH108、または「なし」）を一意に定めた。
   - 値域診断なしの文脈（tokens const、raw_pt、when変位、inject、displacement）は、型内部値域超過が式内部 `TH049` として先行すること、raw_pt範囲外はDoF無効＋未定義動作であることを明記。
   - 隣接する非ConstExpr文脈として、MatchRange（TH001／TH049／警告TH235）とtape要素インデックス（定数範囲外のみTH025、動的へTH044禁止）を明記。
   - 7.1節共通診断対応表の「対象規則の値域診断（…等）」という非一意記述を、本表参照へ置換した。

## FAIL／要検証として残すもの

- 本表と優先規則に対する参照パーサ／フルコンパイラ実装と受け入れテスト（複数エラー入力で最初の致命的診断が一致すること）は未実施。**FAIL／要検証**。
- 文面確定は実装・受け入れ合格を意味しない。GA・凍結可能とは主張しない。
