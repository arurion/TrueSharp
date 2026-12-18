# fullpath幾何ハンドル型付け: 軸・由来・アップキャスト・別名

- 日付: 2026-12-17
- 結論: fullpathに幾何ハンドル型付け段階（`geometry-type`）を実装した。
  静的型・具体型・固有軸・由来メタデータを別名/型注釈/アップキャストで
  保持し、メソッド可否は静的型で判定する。新規テスト51/51 PASS
  （参照モデル範囲）。受け入れ見出しは不変。
- 本結果はGA・凍結可能の宣言ではない。分類の繰り上げは行っていない。

## 1. 実装（kit/patched/fullpath.py）

パイプライン: lexical → syntax → name → **geometry-type** → type →
design → stab-asm → raw-pt → geometry → resource → phase-generation。

ハンドルは `{static, concrete, axis, origin, kind, head, members}` で保持し、
`Result.geo_handles[glyph][alias]` に
`{static, concrete, axis, origin, kind}` を公開する。

### 型階層とアップキャスト（仕様書ドラフト3.2.1）

- `PointRef`/`EdgeRef` → `Selector`、
  `VerticalStemPair`/`HorizontalStemPair` → `StemPair` → `Selector`。
- `TokenRef` はSelectorのサブタイプではない
  （`val s: Selector = Tokens.W;` はTH104）。
- アップキャストでは静的型だけが変わり、具体型・固有軸・由来・
  終端チェーン（head+members）は保持される（3.6.1）。
  例: `val s: Selector = VerticalPair.Leftmost.Outer;` は
  static=Selector / concrete=EdgeRef / axis=X /
  origin=VerticalPair.Leftmost。
- ダウンキャストはTH104
  （`val p: StemPair = ...; val q: VerticalStemPair = p;`）。
  アップキャスト済み別名の別名も静的型を引き継ぐ
  （`val t = s; t.AlignToGrid();` はTH014）。

### メンバ・メソッド可否（静的型で判定、3.6）

- `Selector`: 共通操作なし。直接メソッド・メンバアクセスともTH014。
- `StemPair`（抽象）: `.Outer`/`.Inner`/`.AlignToGrid()` のみ。
  `.Left`/`.Width` 等はTH014。
- `VerticalStemPair`: `.Outer/.Inner/.Left/.Right` → 縦EdgeRef（軸X）、
  `.Width.ConstrainTo()`。`.Top/.Height` は軸不整合でTH014。
- `HorizontalStemPair`: `.Outer/.Inner/.Top/.Bottom` → 横EdgeRef（軸Y）、
  `.Height.ConstrainTo()`。`.Left/.Width` はTH014。
- `EdgeRef`: AlignToGrid/Touch/Shift（固有軸）/ShiftX/ShiftY。
  ConstrainTo・InterpolateBetweenはTH014。
- `PointRef`: AlignToGrid/Touch/ShiftX/ShiftY/InterpolateBetween。
  `.Shift`（軸なし）はTH014。`Contour[i].Extremes.Top/Bottom` は軸Y、
  `Left/Right` は軸X、`raw_pt(n)` は軸なし（Noneを保持）。
- `Baseline`/`CapHeight`: 横EdgeRef、軸Y、由来はその名前。
- 中間実体（`VerticalPair`単体、`StemPair.Width`単体等）の束縛はTH014。
- InterpolateBetween引数は静的型がちょうどPointRefでなければTH104
  （EdgeRef・SelectorへアップキャストしたPointRefとも）。
- Shift/ShiftX/ShiftY引数がpxでなければTH104。

### 別名・保存規則（3.2）

- `val`別名・別名の別名・型注釈付き別名を解決し、生成は直接チェーンと
  バイト同一（終端チェーンで生成。別名宣言がスカラー生成へ漏れない
  よう修正済み。以前は別名の別名でPhase3断片が余分に出ていた）。
- `var`への幾何ハンドル束縛はTH054（型注釈付き含む）。
  スカラー型var/valへの幾何ハンドル初期化はTH104。
  幾何型宣言へのスカラー初期化もTH104。
- 別名への再代入はTH009。幾何ハンドルへの算術はTH104、
  比較はTH023（スカラー型推論 `_infer` が静的型を返すよう接続）。
- TokenRef: `val t: TokenRef = Tokens.W;` と
  その別名 `val u = t;` の伝播を生成まで接続。
  注釈なし `val t = Tokens.W;` はpxスカラーのままでTokenRefにならない。
- 複合グリフでは幾何型付け診断を抑止し、TH032（geometry Checker）の
  優先を維持。未知の幾何風チェーン（`Foo.Bar.AlignToGrid()`）は
  TH004をgeometry Checkerに委ねる。

## 2. テスト

新規 `kit/patched/test_geometry_typing.py`: **51/51 PASS**、終了コード0。

- 別名/別名の別名/注釈/アップキャストの受理とメタデータ保持、
  別名生成と直接チェーンのバイト同一、Phaseトレース。
- Selector/StemPair抽象でのTH014、ダウンキャストTH104、
  軸不整合メンバ（VerticalPair.Height等）TH014、
  PointRef.Shift TH014、raw_pt軸なし、Baseline軸Y。
- var TH054、スカラー↔幾何TH104、再代入TH009、算術TH104、
  Shift引数TH104、InterpolateBetween引数TH104。
- TokenRef伝播・非Selector・メソッドTH014。

回帰（いずれも参照モデル範囲、受け入れ見出しへ加算しない）:

- test_fullpath.py 39/39、test_fullpath2.py 50/50、
  test_fullpath3.py 43/43、test_refparser.py 133/133
- modify/test_integration3.py 31/31
- 受け入れ単独再実行: **PASS 24 / PASS（参照モデル範囲）7 / FAIL 0 /
  全31件**（見出し不変）

原本3ファイルのSHA-256は作業前後で不変を確認した
（spec b5f2f03b…、lean a9f56e46…、GA f95b0ec6…）。

## 3. FAIL / 未統合（正直に残す）

- 幾何別名の厳密なブロックスコープ/シャドーイングは未実装。
  環境はグリフ単位の逐次解決で、スカラー型推論用は名前大域の近似。
- 宣言・メソッド呼び出しの走査は正規表現ベース。
  文字列/コメント内や複雑な入れ子構文では誤読しうる。
- prep/fpgm文脈での幾何ハンドル診断優先（TH022優先の仕様文と、
  既存テストが期待するfn引数TH054）の不整合は未解消。
- 完全な型推論（オーバーロード、汎用tape要素推論、厳密スコープ）は
  引き続き未統合。UNINTEGRATEDの残項目もそのままFAIL表示。
- 曲線スキャンライン判定、B抽出器移植、正準Storage会計と生成割当の
  等価証明、Modify表合成、属性生成など既存FAILは不変。
