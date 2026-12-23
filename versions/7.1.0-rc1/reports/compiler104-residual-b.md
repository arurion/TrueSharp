# compiler104 残FAIL修正 系統B 報告

担当: compiler103 残FAILの候補
（plain350/358診断振分け境界、幾何ヘッドを含む tape
長式の `TH022` 優先、大域 tape 前方 `.length` の
`TH044`、不適合レシーバ呼出同士比較の振分け）を
実測し、安全側でない既存受理を優先して
「関数識別子のメンバー/添字形
（`my_fn.length` 等）の素通り・診断化け」を
plain350/358 境界の1テーマとして選び、是正した。
編集は kit/patched/ 配下のみ（仕様本文・STATUS・
統合報告・modify/・ga-lean/ には触れていない。
仕様変更履歴は統合担当）。
push・ZIP 作成なし。GA・凍結・完了宣言はしていない。
serif 系 TH067 の緩和なし。新規診断コードなし
（既存 `TH058` への正しい振分けのみ）。
正常入力の生成バイトは不変。旧期待追随なし。

結論: 根は3か所で、(1) `_infer` が関数識別子ヘッドの
メンバー形を未知の幾何チェーンとして無診断で返し、
添字形も未知ヘッドとして落としていたこと、
(2) `_const_eval` が `.length` を前方大域 tape の
境界と同じ動的 int として返し、他メンバー/添字も
未知の動的値として返していたこと、
(3) 幾何呼出レシーバ判定が関数名ヘッドを未知チェーン
として抽出 `TH004` へ落としていたことである。
生成側は `.length` の長さ解決失敗を 0 としていたため、
受理形は黙って 0 として生成されていた。

## 選定理由（候補の実測比較）

- plain350/358: 裸の関数名・別名・代入・引数・返却・
  比較・算術・条件・定数文脈はいずれも既に `TH058`
  だったが、メンバー形 `my_fn.length` だけが受理され
  生成まで届く安全側でない素通りだったため選んだ。
- 幾何ヘッド tape 長（`Baseline + zz` 等）は `TH022`、
  大域 tape 前方 `.length` は `TH044`、不適合レシーバ
  呼出同士比較は `TH023` で、いずれも拒否方向の
  振分け境界であり受理はなかったため後回しにした。

## 仕様照合

- 5.5.3 節: 関数識別子を呼出 `(...)` を伴わず値または
  参照として記述した場合は `TH058`
  （例 `val f = my_fn;`、`my_fn;`）。
  `(my_fn).length` も従来から `TH058`。
- 3.3 節: `.length` は tape のみの読み取り専用
  プロパティ。スカラー `x.length` は `TH059`、幾何
  別名 `p.length` は `TH014` で従来どおり。
- 3.4.3 節: 式内部エラーは定数性違反
  `TH044`/`TH041` に優先する。
- plain350（値使用 `TH104`）と plain358（値・参照
  記述 `TH058`）の文面重なり自体の裁定は行わず、
  既存の裸形・括弧形と一致する `TH058` へ寄せた。

## 実測（是正前）

- 受理（安全側でない素通り）: compute/glyph/prep/
  トップレベル/fn 本体/複合グリフ compute の
  `var y: int = my_fn.length;`、`val` 束縛、`+1`、
  `== 0`/`== 4` 比較、代入、引数、条件、添字内
  `a[my_fn.length]` が全て受理されフォントが生成
  された。生成バイトは `var y: int = 0;` と同一
  （SHA-256 先頭16桁 `4e976eb655b062fe`）で、
  引数個数・void 関数・大文字名 `Fn.length` でも
  同じく 0 だった。
- 診断化け: `my_fn.foo`・`.Width`・`.length.length`・
  `.length()`・`my_fn[0]` は抽出 `TH004`、定数文脈
  （tokens/metrics/kerning/compose/tape 長/
  `Contour[my_fn.length]`/`raw_pt(my_fn.length)`）では
  `TH044`（compose は `TH041`）、glyph 文
  `my_fn.AlignToGrid();` は `TH004` だった。

## 是正内容

いずれも `kit/patched/fullpath.py` のみ。

- `_infer`: メンバー分岐で tape/スカラーの既存判定
  （`.length` 受理・`TH059`）の後に、関数識別子
  ヘッドを後続メンバー・呼出引数を消費して
  ヘッド位置で `TH058` とする。添字分岐でも
  スカラー/幾何ハンドルの `TH066` の後に
  関数識別子を `TH058` とする。
- `_const_eval`: メンバー/添字分岐で関数識別子
  ヘッドを `TH058` の内部エラーとして送出し、
  定数性違反 `TH044`/`TH041` に優先させる
  （伝播表は既存のまま）。
- 幾何呼出レシーバ判定（`process_call`）: 未知
  ハンドルのヘッドが関数名なら `TH004` でなく
  `TH058` とする。

文脈・優先は実測で不変を確認した: 文形
`my_fn.length;` は `TH027`、代入左辺は `TH008`、
compute 静的操作文 `my_fn.AlignToGrid();` は
`TH056`、同名 tape/var/仮引数宣言は `TH011`、
スカラー `x.length`・tape `arr.foo` は `TH059`、
別名 `p.length`・`Baseline.length` は `TH014`、
未知名 `zz.length` は `TH010`、`Zz.foo` は `TH004`、
`raw_pt.length` は `TH058` のまま。

## 正常入力バイト不変

是正前実測と一致（生成フォント全体の SHA-256
先頭16桁）: Align のみ `9d2643200f39f2b7`、
`arr.length` `72ef7eff931d06ea`、fn 呼出
`723bdb614dfa45d5`、tokens `arr.length`
`abde7ab18c30c00a`。

旧期待追随なし（既存テストの期待変更は不要だった）。

## テスト

- 新規 `kit/patched/test_compiler104_residual_b.py`
  64/64 PASS。内訳: `.length` 素通り16件、他
  メンバー/添字9件、定数文脈12件、優先不変15件、
  正常近傍4件、バイト不変4件（ハッシュ照合込みで
  8件）。
- 関連回帰30スイート全 exit 0（UNINTEGRATED 3件の
  FAIL 表示は従来どおり）:
  `test_compiler103_residual_b.py` 92/92、
  `test_compiler102_residual_b.py` 104/104、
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
  `test_fail11_group2.py` exit 0、
  `test_fail11_group3.py` exit 0、
  `test_promotion_c05_f01.py` exit 0、
  `test_contour_material.py` 7/7、
  `test_k06_stab.py` exit 0、`test_k06_when.py` exit 0、
  `test_compiler97_residual_b.py` 66/66、
  `test_compiler96_residual_b.py` 50/50、
  `test_compiler95_residual_b.py` 60/60、
  `test_promotion_d01.py` exit 0、
  `test_promotion_e10_c08.py` 29/29、
  `test_fail7_f05.py` 56/56、
  `test_scope_diagnostics.py` 43/43、
  `test_e15_residual.py` 31/31。
  受け入れ31件には触れていないため合算・報告しない。

## 変更ファイル

- `kit/patched/fullpath.py`（`_infer` のメンバー/添字
  分岐、`_const_eval` のメンバー/添字分岐、幾何呼出
  レシーバ判定の関数名ヘッド `TH058`）
- `kit/patched/test_compiler104_residual_b.py`（新規）
- `reports/compiler104-residual-b.md`（本報告）

ZIP・push は行っていない。

## 残FAIL

- plain350（関数識別子の値使用 `TH104`）と
  plain358（値・参照記述 `TH058`）の文面重なりの
  裁定自体は未了（本是正は既存の裸形と一致する
  `TH058` への振分けのみ）。
- 幾何メソッド呼出同士の比較内レシーバ
  （`my_fn.AlignToGrid() == ...AlignToGrid()`）は
  void 同士比較 `TH023` のままで、不適合レシーバ
  呼出同士の比較の振分けと同族の残FAIL。
- stab 例外左辺の関数名（`my_fn` / `my_fn.length`
  とも）は `TH004` のまま（仕様 5.6.2 節は非セレクタ
  型式に `TH014`。裸形も同じ化けのため本テーマの
  範囲外として維持）。
- 幾何ヘッドを含む tape 長式の `TH022` 優先、
  大域 tape 前方 `.length` の `TH044`、
  3.1 節・TH023 登録説明の文面整合は従来どおり
  残FAIL。
- UNINTEGRATED 3件ほか既知残FAILは継続する。
- GA・仕様凍結・完了宣言はしていない。rc64 凍結版と
  beta1 成果物は不変。serif 系 TH067 は緩和して
  いない。

## 統合担当への明記（仕様変更履歴への追記文案）

> compiler104（系統B）: 関数識別子のメンバー/添字形の
> 素通り・診断化けを是正した。`my_fn.length` は
> compute/glyph/prep/トップレベル/fn 本体/複合グリフ
> compute のいずれでも受理され、int 定数 0 として
> 生成されていた（`.length` は 3.3 節で tape のみの
> プロパティ、関数識別子の値・参照記述は 5.5.3 節で
> `TH058`）。`my_fn.foo`・`my_fn[0]` は抽出 `TH004`、
> 定数文脈では `TH044`/`TH041` に化けていた。型推論・
> 定数評価・幾何呼出レシーバ判定で関数識別子ヘッドを
> 既存の裸形・括弧形と一致する `TH058` とするよう
> 是正した（文形 `TH027`・代入左辺 `TH008`・compute
> 静的操作 `TH056`・同名宣言 `TH011` 等の優先は不変）。
> 新規診断コードなし。正常入力の生成バイトは不変。
> 旧期待追随なし。plain350/358 の文面重なりの裁定
> 自体、幾何メソッド呼出同士の比較内レシーバの
> 振分け、stab 例外左辺の関数名の `TH004` 等は
> 残FAILとして維持する。
