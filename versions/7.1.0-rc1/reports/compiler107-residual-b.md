# compiler107 残FAIL修正 系統B 報告

担当: compiler106 残FAILの候補
（式文形の素通り、演算子後置の裸レシーバ、
prep/fn の裸 `Tokens.W.AlignToGrid();`、
plain350/358診断振分け境界等）を実測し、安全側でない
既存受理を優先して「式文の演算子被演算子位置にある
幾何メソッド呼出（`!fv().AlignToGrid();`・
`x + 1.AlignToGrid();`・`!vp.AlignToGrid();` 等）の
素通り」を1テーマとして選び、是正した。
編集は kit/patched/ 配下のみ（仕様本文・STATUS・
統合報告・modify/・ga-lean/ には触れていない。
仕様変更履歴は統合担当）。
push・ZIP 作成なし。GA・凍結・完了宣言はしていない。
serif 系 TH067 の緩和なし。新規診断コードなし
（既存 `TH014`/`TH027`/`TH059`/`TH104` と文脈コードへの
正しい振分けのみ）。
正常入力の生成バイトは不変。
旧期待追随なし、期待緩和なし。

結論: 根は、(1) geometry_type_stage の文形判定が
文頭位置（`;`/`{`/`}`/`=>` 直後）だけを文形とし、
演算子被演算子位置の幾何呼出は文形ゲート
（compiler105/106 の添字・呼出結果・括弧付き
レシーバ `TH014`）を素通りし、型検査も void 幾何呼出の
被演算子使用を見ていなかったこと、(2) リテラル
レシーバ（`1.AlignToGrid()`）を parse_call が消費して
いなかったこと、(3) context_geo_stage のレシーバ検出が
`.Method` 直前トークンだけを見るため `.Width` 終端・
リテラルレシーバ・`Tokens` 連鎖の被演算子形が
prep/fn/複合で文脈禁止を逃れていたことである。
生成側では幾何操作が黙って落ちていた
（`x + 1.AlignToGrid();` は宣言のみと同一バイト、
`!fv().AlignToGrid();` は `fv()` 呼出だけ生成）。

## 選定理由（候補の実測比較）

- plain350/358 は拒否方向の診断振分け境界で受理は
  なかった。
- prep/fn の裸 `Tokens.W.AlignToGrid();` は受理されるが
  単一形であり、式文形は非セレクタ・正常セレクタ・
  非 void 呼出結果を含む広い受理クラスだったため
  式文形を選んだ。裸 `Tokens.W` 文形は残FAILとして
  残した（被演算子形 `!Tokens.W.AlignToGrid();` の
  prep/fn/複合は本是正で文脈禁止になった）。

## 仕様照合

- 5.1 節: `ExprStmt` のトップレベルはユーザー定義
  関数呼出か幾何ルール呼出に限られ、それ以外は
  `TH027`（`!true;`・`x + 1;`・
  `vp.AlignToGrid() == true;` は従来も `TH027`）。
  正常セレクタの Align/Touch/ConstrainTo 被演算子形は
  `TH027` とした。Shift 系・InterpolateBetween
  被演算子形は従来どおり `TH014`。
- 3.6 節: 非セレクタレシーバへの幾何メソッド呼出は
  不適合な呼び出しで `TH014`（文形・
  `!x.AlignToGrid();` と一致）。非 void 呼出結果は
  文形と同じ `TH059`、裸 tape 名 `!arr.AlignToGrid();`
  は tape 値使用の `TH104`（`(arr).AlignToGrid();` と
  一致）。
- 文脈優先: prep/fpgm `TH022`・複合 `TH032`・
  compute/制御の静的操作 `TH056` は既存の幾何呼出と
  一致させた。未知呼出 `TH057`・変数呼出 `TH065`・
  引数個数 `TH016`・関数識別子 `TH058`・未知ヘッド
  `TH010`/`TH004`・`raw_pt` `TH007`・裸文形リテラル
  `1.AlignToGrid();` の `TH004`・when 腕の `TH001` は
  不変。値文脈（宣言右辺・代入・条件・引数・return・
  for ヘッダ）の既存コード（`TH024`/`TH104`/`TH059`/
  `TH107`/`TH015` 等）も不変で、被演算子判定から
  明示的に除外した。

## 実測（是正前）

- 受理（安全側でない素通り）: glyph/unsafe 内の
  `!fv().AlignToGrid();`・`!fv().ShiftX(1.px);`・
  `x + fv().AlignToGrid();`・`!arr[0].AlignToGrid();`・
  `!(1).AlignToGrid();`・`!(1).Width.ConstrainTo(...)`・
  `!true.AlignToGrid();`・`x + 1.AlignToGrid();`・
  `1 + 2.AlignToGrid();`・`-1.AlignToGrid();`・
  `!1.px.AlignToGrid();`・`!ppem.AlignToGrid();`・
  `!arr.length.AlignToGrid();`・
  `!Tokens.W().AlignToGrid();`・`!arr.AlignToGrid();`・
  `!my_fn().AlignToGrid();`（非 void）等の非セレクタ
  レシーバ被演算子形、`!vp.AlignToGrid();`・
  `x + vp.AlignToGrid();`・`!vp.Touch();`・
  `!vp.Width.ConstrainTo(Tokens.W);`・
  `(!vp.AlignToGrid());` 等の正常セレクタ被演算子形が
  受理されフォントが生成された。compute/制御の
  Shift 被演算子形（`!fv().ShiftX(1.px);` 等）も受理。
- prep/fn/複合の受理: `!1.AlignToGrid();`・
  `x + 1.AlignToGrid();`・
  `!(1).Width.ConstrainTo(Tokens.W);`・
  `!Tokens.W.AlignToGrid();`・
  `!my_fn().AlignToGrid();` が受理されていた。
  あわせて文脈検出の同根の漏れとして
  `fv().Width.ConstrainTo(Tokens.W);`・
  `(1).Width.ConstrainTo(Tokens.W);`・
  `1.AlignToGrid();` の文形も prep/fn で受理されていた
  （glyph では `TH014`/`TH004`、複合では一部 `TH032`）。
- 診断化け: 正常セレクタ連鎖の被演算子形
  `!VerticalPair.Leftmost.AlignToGrid();`・
  `!Baseline.AlignToGrid();`・
  `unsafe { x + raw_pt(0).AlignToGrid(); }` は `TH004`、
  `((vp.AlignToGrid()));` は `TH001`、
  `!fv().InterpolateBetween(raw_pt(0), raw_pt(1));` は
  不適合レシーバでなく raw_pt 引数の `TH007` だった
  （是正後はそれぞれ `TH027`/`TH027`/`TH014`）。

## 是正内容

いずれも `kit/patched/fullpath.py` のみ。

- geometry_type_stage 呼出走査: 幾何呼出が式文の
  演算子被演算子位置にあるか判定する。直前の
  `;`/`{`/`}`/`=>` からの区間が単純な式接頭辞で
  （代入・宣言・制御/return 先頭・呼出括弧を含まない）、
  区間開始が括弧内（for ヘッダ）でなく、呼出が文を
  終える（後続演算子形は既存 `TH027`/`TH014` のまま）
  場合のみ被演算子形とする。
- `process_call`: 被演算子形の非セレクタレシーバ
  （void 呼出結果・添字・括弧付き・メンバー呼出結果・
  裸リテラル/キーワード/`arr.length`/`Tokens.W` 等）を
  文形と同じ `TH014`、非 void 呼出結果を `TH059`、
  裸 tape 名を `TH104` とする。正常セレクタの
  Align/Touch/ConstrainTo 被演算子形は、引数診断が
  ない場合に限り `TH027` とする（`!vp.AlignToGrid(1);`
  の `TH016` 等は不変）。
- `parse_call`: リテラルレシーバ
  `1.AlignToGrid()`・`1.px.AlignToGrid()` を消費する
  （裸文形の `TH004` は不変、単位リテラル単独は
  消費しない）。
- `context_geo_stage`: レシーバ終端の `.Width`/
  `.Height` を剥がして判定し、リテラルレシーバも
  文脈禁止 `TH022`（prep/fpgm）・`TH032`（複合）と
  する（文形の同根漏れも閉じた）。`Tokens` 連鎖は
  被演算子形のみ文脈禁止とし、非 void 呼出結果
  被演算子形は `TH059` とする。未知ヘッド・未知呼出・
  変数呼出・引数個数等の従来コードは不変。

文脈・優先は実測で確認した: compute/制御の静的操作
`TH056`、compute/制御の Shift 被演算子形・unsafe は
`TH014`（正常セレクタは `TH027`）、prep/fn `TH022`、
複合 `TH032`、when 腕 `TH001`、値文脈は既存コードの
まま。

## 正常入力バイト不変

是正前実測と一致（生成フォント全体の SHA-256
先頭16桁）: Align のみ `9d2643200f39f2b7`、
`fv();` 文 `ddd06c978a5b26c8`、`my_fn();` 文
`10ab983f98820b62`、`(Baseline).ShiftY(1.px);`
`fd99cf3e73a6047f`（括弧なしと同一）、
`unsafe (raw_pt(0)).AlignToGrid();`
`cf2cc46a3bca8d10`、prep `fv();` `69a021af27030524`。

旧期待追随なし（既存テストの期待変更は不要だった。
正常セレクタ連鎖被演算子形の `TH004`→`TH027`・
`((vp.AlignToGrid()));` の `TH001`→`TH027` は
拒否方向の診断振分け是正で、既存期待にはなかった）。

## テスト

- 新規 `kit/patched/test_compiler107_residual_b.py`
  125/125 PASS。内訳: 非セレクタ被演算子形29件、
  正常セレクタ被演算子形10件、文脈優先26件、
  優先不変25件、値文脈不変12件、正常近傍11件、
  バイト不変6件（ハッシュ照合込みで12件）。
- 関連回帰21スイート全 exit 0（UNINTEGRATED 3件の
  FAIL 表示は従来どおり）:
  `test_compiler106_residual_b.py` 116/116、
  `test_compiler105_residual_b.py` 88/88、
  `test_compiler104_residual_b.py` 64/64、
  `test_compiler103_residual_b.py` 92/92、
  `test_compiler102_residual_b.py` 104/104、
  `test_compiler101_residual_b.py` 108/108、
  `test_compiler100_residual_b.py` 50/50、
  `test_compiler99_residual_b.py` 72/72、
  `test_compiler98_residual_b.py` 78/78、
  `test_compiler97_residual_b.py` 66/66、
  `test_compiler96_residual_b.py` 50/50、
  `test_compiler95_residual_b.py` 60/60、
  `test_geometry_typing.py`／`test_k05_typecheck.py`／
  `test_fullpath.py`／`test_fullpath2.py`／
  `test_fullpath3.py`／`test_k06_when.py`／
  `test_k06_stab.py`／`test_k06_round9.py`／
  `test_k06_round10.py`／`test_scope_diagnostics.py`
  exit 0。
  受け入れ31件には触れていないため合算・報告しない。

## 変更ファイル

- `kit/patched/fullpath.py`（被演算子位置判定、
  `process_call` の被演算子形 `TH014`/`TH059`/`TH104`/
  `TH027`、`parse_call` のリテラルレシーバ消費、
  `context_geo_stage` の `.Width` 終端・リテラル・
  `Tokens` 被演算子連鎖・非 void 被演算子検出）
- `kit/patched/test_compiler107_residual_b.py`（新規）
- `reports/compiler107-residual-b.md`（本報告）

ZIP・push は行っていない。

## 残FAIL

- prep/fn の裸文形 `Tokens.W.AlignToGrid();` の素通りは
  残FAILとして維持する（被演算子形は是正済み）。
- `vp.Outer[0]` の値使用自体の素通り、stab 例外
  左辺の非セレクタ型式・関数名の `TH004` 化け
  （仕様 5.6.2 節は `TH014`）は従来どおり残FAIL。
- plain350（関数識別子の値使用 `TH104`）と
  plain358（値・参照記述 `TH058`）の文面重なりの
  裁定自体、不適合レシーバのメソッド呼出同士の
  比較の振分け、幾何ヘッドを含む tape 長式の
  `TH022` 優先、大域 tape 前方 `.length` の
  `TH044`、DEPTH証明の残り、3.1 節・TH023 登録
  説明の文面整合は従来どおり残FAIL。
- UNINTEGRATED 3件ほか既知残FAILは継続する。
- GA・仕様凍結・完了宣言はしていない。rc64 凍結版と
  beta1 成果物は不変。serif 系 TH067 は緩和して
  いない。

## 統合担当への明記（仕様変更履歴への追記文案）

> compiler107（系統B）: 式文の演算子被演算子位置にある
> 幾何メソッド呼出の素通りを是正した。
> `!fv().AlignToGrid();`・`x + 1.AlignToGrid();`・
> `!arr[0].AlignToGrid();`・`!(1).AlignToGrid();`・
> `!true.AlignToGrid();` 等の非セレクタレシーバ形と
> `!vp.AlignToGrid();`・`x + vp.Touch();` 等の正常
> セレクタ形は glyph/compute/制御/unsafe 内で受理され、
> 幾何操作が黙って落ちて生成されていた（5.1 節
> ExprStmt のトップレベル制限、3.6 節の不適合呼出
> `TH014`）。prep/fn/複合でも `!1.AlignToGrid();`・
> `!(1).Width.ConstrainTo(...)`・
> `!Tokens.W.AlignToGrid();`・`!my_fn().AlignToGrid();`
> が受理され、文形の `fv().Width.ConstrainTo(...);`・
> `1.AlignToGrid();` も prep/fn で文脈禁止を逃れていた。
> 被演算子位置判定と文脈検出（`.Width` 終端・リテラル
> レシーバ・`Tokens` 被演算子連鎖）で、非セレクタ形を
> `TH014`（非 void 呼出結果 `TH059`・裸 tape 名
> `TH104`）、正常セレクタの Align/Touch/ConstrainTo
> 被演算子形を `TH027`、prep・複合を `TH022`/`TH032`
> とするよう是正した（compute 静的操作 `TH056`・
> when 腕 `TH001`・未知呼出 `TH057`・変数呼出 `TH065`・
> 引数個数 `TH016`・関数識別子 `TH058`・未知ヘッド
> `TH010`/`TH004`・裸文形リテラルの `TH004`・値文脈の
> 既存コード等の優先は不変）。新規診断コードなし。
> 正常入力の生成バイトは不変。旧期待追随なし。
> prep/fn の裸文形 `Tokens.W.AlignToGrid();`・stab 例外
> 左辺の `TH004` 化け等は残FAILとして維持する。
