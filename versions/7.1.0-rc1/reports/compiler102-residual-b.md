# compiler102 残FAIL修正 系統B 報告

担当: compiler101 残FAILの候補から
「`raw_pt(0).Width` 等の幾何メンバー形の一部の素通り」
を1テーマとして選び、実測で再現してから是正した。
編集は kit/patched/ 配下のみ（仕様本文・modify/・
ga-lean/ には触れていない。仕様変更履歴は統合担当）。
push・ZIP 作成なし。GA・凍結・完了宣言はしていない。
serif 系 TH067 の緩和なし。新規診断コードなし
（既存 `TH014` への正しい振分けのみ）。正常入力の
生成バイトは不変。旧期待追随なし。

結論: 根は3か所で、(1) `_chain_handle` が
PointRef/EdgeRef ヘッド（`raw_pt(...)`、
`Contour[i].Extremes.<dir>`、`Baseline`、`CapHeight`）
の後続メンバーに一致せず素通りしていたこと、
(2) `_infer` がメンバー形を未知型として返し
（全体式判定は width チェーンを疑似型 `Width` として
返し）部分式の素通り・診断化けになっていたこと、
(3) `_const_eval` がエイリアスメンバー形を未知の
動的値として `TH044` に化けさせていたことである。

## 仕様照合

- 3.2.1 節: `Tokens`、`VerticalPair`、`HorizontalBar`、
  `Contour[expr]`、`Contour[expr].Extremes` および
  `StemPair.Width` / `StemPair.Height` は中間構造であり
  単独評価は `TH014`。`Baseline`/`CapHeight` は
  `EdgeRef`、`Contour[i].Extremes.<dir>` と `raw_pt(int)`
  は `PointRef`。
- 3.6 節: セレクタ型ごとの認可メンバー・メソッドは
  表に限定され、不適合な呼び出し（具象セレクタ上の
  未知メンバー参照、中間エンティティ単独評価、
  `Selector` 直接操作、`StemPair` 抽象型上の軸固有
  メンバー、軸不整合アクセス）は `TH014`。
  PointRef/EdgeRef に認可されるのはメソッドのみで、
  `.Width` 等のメンバーはない。
- 3.4.3 節: 式内部エラーは定数性違反 `TH044` に優先
  する。文脈・権限禁止（`TH022`/`TH032`/`TH056`/
  `TH007`）の優先は従来どおり維持する。

## 実測（是正前）

- 宣言 RHS: `val q = raw_pt(0).Width;`、
  `Contour[0].Extremes.Top.Width`、`Baseline.Width`、
  `CapHeight.Height`、括弧形 `(raw_pt(0)).Width` は
  全て受理され、`var x: int = raw_pt(0).Width;` の
  ようなスカラー宣言まで受理された（使用側
  `var y: int = x + 1;` も受理）。既知メンバー名
  （Width/Height/Outer/Inner/Left/Top/Extremes 等）は
  黙って落ち、未知メンバー・メソッド名単独
  （`raw_pt(0).Foo`、`Baseline.AlignToGrid`）は抽出
  `TH004` に化けた。`VerticalPair.Leftmost.Width` 等の
  ペア系チェーンは従来どおり `TH014` で正しかった。
- 呼出形: `Baseline.Width.ConstrainTo(Tokens.W);`、
  `Contour[0].Extremes.Top.Width.AlignToGrid();` は
  生成まで届き、幅拘束・整列として扱われた
  （単独では `TH002`、Align 併用では競合 `TH068`）。
  unsafe ありの `raw_pt(0).Width.ConstrainTo(...)` も
  同じ。stab 例外左辺の `raw_pt(0).Width` /
  `Baseline.Width` も `TH014` にならなかった。
- 部分式: エイリアス `val p = VerticalPair.Leftmost;`
  の `p.Width == 1`、`p.Width + 1`、`!p.Width`、
  `p.Width()`、`p.AlignToGrid == 1`（呼出なし）は受理
  され、`if (p.Width)` は `TH107`、`cast<int>(p.Width)`
  は `TH104` に化けた。直接ヘッドも
  `Baseline.Width == Baseline.Width`、`raw_pt(0).Width
  + 1` が `TH004`、`cast<int>(raw_pt(0).Width)` が
  `TH059` だった。
- 裸の EdgeRef ヘッド: `Baseline == CapHeight` が
  `TH023` でなく `TH004`、`Baseline + 1` が `TH104`
  でなく `TH004`、`!Baseline` が `TH024` でなく
  `TH004` だった（宣言 RHS の `val q = Baseline;` と
  `if (Baseline)` の `TH107` は従来どおり）。
- tape 長式: `tape<int, p.Width>`、`p.Foo`、
  `p.Outer == p.Outer` が式内部エラー
  （`TH014`/`TH023`）でなく `TH044` だった
  （裸の `p == p` は compiler101 で `TH023` 済み）。

## 是正内容

いずれも `kit/patched/fullpath.py` のみ。

- `_chain_handle`: `Contour[i]`（後続メンバー込み）、
  `Baseline`/`CapHeight`、`raw_pt(...)` の各ヘッドで
  後続メンバーを `_apply_geo_members` へ渡す。
  PointRef/EdgeRef へのメンバーはいずれも `TH014`、
  `Contour[i]` 単独・`.Extremes` 単独は中間
  エンティティ、未知方向・`.Width` 等は `TH014`。
  これで宣言 RHS・メソッド呼出レシーバ・stab 例外
  左辺が同じ振分けになる。宣言 RHS の `TH014` は
  チェーン先頭位置で出し、unsafe(RawPoints) なしの
  `raw_pt` ヘッドでは従来どおり `TH007` が優先する。
- `_infer`: `raw_pt(...)`・`Contour[i]`・識別子
  チェーンのメンバー形を消費し、不適合メンバー・
  width/中間チェーンの値使用・メソッド名単独・
  非メソッド呼出をチェーン先頭位置で `TH014` とする
  （未知ヘッドは従来どおり名前解決側に委ねる）。
  裸の `Baseline`/`CapHeight` を `EdgeRef` と型付けし、
  裸の `VerticalPair`/`HorizontalBar`/`Contour` は
  `TH014`。全体式幾何チェーン判定は width チェーンを
  疑似型として返さず部分式解析へ落とす
  （`if (p.Width)` が `TH107` でなく `TH014`）。
  幾何環境がまだ無い段階ではスコープ型表の静的型で
  メンバー適用可否を決める（前方参照・終了した兄弟
  ブロックは解決せず従来境界のまま）。
- `_const_eval`: エイリアスメンバー形を静的型で
  型付けし（有効ハンドルはその型の動的値、不適合・
  width・中間は `TH014`）、`_tape_validate` と
  `_constexpr_check` の伝播表へ `TH014` を加えた。
  呼出形の既存扱いは変えていない。

文脈・権限優先は実測で不変を確認した: tokens/prep/
fn は `TH022`、compose・複合グリフは `TH032`、
compute 内の静的操作文は `TH056`、unsafe なしの
`raw_pt` は `TH007`、when 内は `TH014`。
InterpolateBetween 引数の不適合メンバーは引数型
不一致 `TH104` のままである。

## 正常入力バイト不変

是正前実測と一致（生成フォント全体の SHA-256
先頭16桁）: Align のみ `9d2643200f39f2b7`、
unsafe raw_pt Align `cf2cc46a3bca8d10`、
val 別名 raw_pt / Baseline `9d2643200f39f2b7`、
Baseline.Align + Align `9d2643200f39f2b7`。
正常近傍（`val q = raw_pt(0)` / ContourTop /
Baseline / VP.Outer、HB.Height.ConstrainTo、
VP.Width.ConstrainTo(TokenRef 別名)、ContourTop
ShiftY、stab 例外 Baseline）の受理も固定した。

旧期待追随なし（既存テストの期待変更は不要だった）。

## テスト

- 新規 `kit/patched/test_compiler102_residual_b.py`
  104/104 PASS。内訳: 宣言 RHS メンバー形24件＋
  スカラー宣言5件、部分式21件＋引数3件、裸
  Baseline/CapHeight 6件、呼出形8件、tape 長
  エイリアス6件、文脈・権限優先不変11件、正常近傍
  10件、バイト不変5件（ハッシュ照合込みで10件）。
- 関連回帰（いずれも exit 0、UNINTEGRATED 3件の
  FAIL 表示は従来どおり）:
  `test_compiler101_residual_b.py` 108/108、
  `test_compiler100_residual_b.py` 50/50、
  `test_compiler99_residual_b.py` 72/72、
  `test_compiler98_residual_b.py` 78/78、
  `test_geometry_typing.py` exit 0、
  `test_k05_typecheck.py` exit 0、
  `test_fullpath.py`／`test_fullpath2.py`／
  `test_fullpath3.py` exit 0、
  `test_ref6_e14.py` 189/189、
  `test_ref6_e12_e13.py` 278/278、
  `test_ref6_residual_fix.py` 39/39、
  `test_refparser.py` 133/133、
  `test_fail7_e16.py` 132/132、
  `test_fail11_group1.py` 132/132、
  `test_fail11_group2.py` 106/106、
  `test_fail11_group3.py` exit 0、
  `test_promotion_c05_f01.py` 123/123、
  `test_contour_material.py` 7/7、
  `test_k06_stab.py` 64/64、`test_k06_when.py` 71/71、
  `test_compiler97_residual_b.py` 66/66、
  `test_compiler96_residual_b.py` 50/50、
  `test_compiler95_residual_b.py` 60/60、
  `test_promotion_d01.py` 130/130、
  `test_promotion_e10_c08.py` 29/29、
  `test_fail7_f05.py` 56/56。
  受け入れ31件には触れていないため合算・報告しない。

## 変更ファイル

- `kit/patched/fullpath.py`（`_chain_handle` の
  PointRef/EdgeRef ヘッド後続メンバー、`_infer` の
  メンバー形消費と裸ヘッド型付け・全体式 width
  ガード、`_const_eval` のエイリアスメンバー型付けと
  `TH014` 伝播、宣言 RHS 診断位置）
- `kit/patched/test_compiler102_residual_b.py`（新規）
- `reports/compiler102-residual-b.md`（本報告）

ZIP・push は行っていない。

## 残FAIL

- 不適合レシーバのメソッド呼出同士の比較
  （compute 内 `Baseline.Width.AlignToGrid()
  == HorizontalBar.Middle.AlignToGrid()` 等）は、
  有効形の void 同士比較 `TH023`（compiler101）と
  同じ位置順序で `TH023` のままである
  （`TH056`/`TH014` ではない）。呼出形のレシーバ
  適用可否を比較の型付けより優先させるかは
  優先順位の裁定が要るため触れていない。
- InterpolateBetween / ConstrainTo 引数内の不適合
  メンバーは引数型不一致側の振分け（`TH104`、
  raw_pt 権限なしでは `TH007`）のままである。
- tape 長式内の未宣言名・前方参照・終了した兄弟
  ブロックの同名参照の `TH044` 維持、
  plain350/358 の診断振分け境界、3.1 節・TH023
  登録説明の文面整合は従来どおり残FAIL。
- UNINTEGRATED 3件ほか既知残FAILは継続する。
- GA・仕様凍結・完了宣言はしていない。rc64 凍結版と
  beta1 成果物は不変。serif 系 TH067 は緩和して
  いない。

## 統合担当への明記（仕様変更履歴への追記文案）

> compiler102（系統B）: `raw_pt(0).Width` 等の幾何
> メンバー形の一部の素通りを是正した。PointRef/EdgeRef
> ヘッド（`raw_pt(...)`、`Contour[i].Extremes.<dir>`、
> `Baseline`、`CapHeight`）の後続メンバーがチェーン
> 解決で一致せず、`val q = raw_pt(0).Width;` や
> スカラー宣言 `var x: int = Baseline.Width;` が受理
> され、未知メンバーは抽出 `TH004` に化け、
> `Baseline.Width.ConstrainTo(...)` 等の呼出形は生成
> まで届いて幅拘束として扱われていた。エイリアス
> 経由も `p.Width == 1` 等が部分式として素通りし、
> 裸の `Baseline == CapHeight` は `TH023` でなく
> `TH004`、tape 長の `p.Width` / `p.Outer == p.Outer`
> は式内部エラーでなく `TH044` だった。チェーン解決・
> 型推論・定数評価でメンバー形を静的型に照らして
> 消費し、不適合メンバー・width/中間エンティティの
> 値使用は 3.2.1/3.6 節どおり `TH014`、裸の
> Baseline/CapHeight は EdgeRef として型付けするよう
> 是正した（文脈・権限優先 TH022/TH032/TH056/TH007
> は不変）。新規診断コードなし。正常入力の生成
> バイトは不変。旧期待追随なし。不適合レシーバの
> メソッド呼出同士の比較の振分け、tape 長式内の
> 未宣言名の `TH044` 等は残FAILとして維持する。
