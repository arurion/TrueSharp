# compiler106 残FAIL修正 系統B 報告

担当: compiler105 残FAILの候補
（添字でない非セレクタレシーバ形・式文形の素通り、
plain350/358診断振分け境界）を実測し、安全側でない
既存受理を優先して「添字でない非セレクタレシーバの
幾何メソッド呼出文（`fv().AlignToGrid();`・
`(1).AlignToGrid();` 等）の素通り」を1テーマとして
選び、是正した。
編集は kit/patched/ 配下のみ（仕様本文・STATUS・
統合報告・modify/・ga-lean/ には触れていない。
仕様変更履歴は統合担当）。
push・ZIP 作成なし。GA・凍結・完了宣言はしていない。
serif 系 TH067 の緩和なし。新規診断コードなし
（既存 `TH014` と文脈コードへの正しい振分けのみ）。
正常入力の生成バイトは不変。
旧期待追随なし、期待緩和なし。

結論: 根は2か所で、(1) geometry_type_stage の
`parse_call` が呼出結果レシーバ（`fv().Method(...)`・
`vp.Outer().Method(...)`）を消費せず、括弧付き
レシーバも単項演算子始まり（`(-x).Method(...)`）を
認識せず、認識しても `process_call` が void 呼出結果・
括弧付き非セレクタ式を診断しなかったこと、
(2) context_geo_stage の連鎖検出が識別子直後の `.` を
要求するため、prep・複合グリフ・fn 本体でも文脈禁止が
発火しなかったことである。生成側にも該当操作は現れず、
受理形は黙って落ちる no-op として生成されていた。

## 選定理由（候補の実測比較）

- plain350/358 は拒否方向の診断振分け境界で受理は
  なかった。
- 添字でない非セレクタレシーバ形は文形で受理され
  生成まで届く安全側でない素通りだったため選んだ。
  式文形（`!fv().AlignToGrid();` 等）と演算子後置の
  裸レシーバ（`!true.AlignToGrid();`・
  `x+1.AlignToGrid();`）も素通りを確認したが、
  文形判定の拡張が別途必要なため残FAILとして残した。

## 仕様照合

- 3.6 節: セレクタ型ごとの認可メンバー表に不適合な
  呼び出しは `TH014`。void 呼出結果・括弧付き
  非セレクタ式・メンバー呼出結果はセレクタ型では
  ない（スカラー `x.AlignToGrid();`・添字結果
  `arr[0].AlignToGrid();`・when 腕の同形は従来も
  `TH014`）。括弧付きセレクタ `(Baseline).ShiftY(...)`・
  `(vp).AlignToGrid();` は従来どおり受理され生成される。
- 値文脈の既存コード（`val y = fv().AlignToGrid();` の
  `TH104`、`val y = (1).AlignToGrid();` の `TH059`、
  条件式の `TH107`）は変えず、文形のみ `TH014` とした
  （compiler105 の添字形と同じ分かれ方）。
- 文脈優先: prep/fpgm `TH022`・複合 `TH032`・
  compute/制御の静的操作 `TH056` は既存の幾何呼出と
  一致させた。非 void 呼出結果 `TH059`・未知呼出
  `TH057`・変数呼出 `TH065`・引数個数 `TH016`・
  関数識別子 `TH058`・未知ヘッド `TH010`/`TH004`・
  セレクタ基底 `TH004`・`raw_pt` `TH007`・単独の
  括弧付き tape 名 `(arr)` の `TH104` は不変。

## 実測（是正前）

- 受理（安全側でない素通り）: glyph/compute/制御/
  unsafe 内・prep・複合グリフ・fn 本体の
  `fv().AlignToGrid();`・`.ShiftX/.ShiftY/.Shift/
  .Touch/.ConstrainTo/.Width.ConstrainTo/
  .Height.ConstrainTo`（void 呼出結果。非 void の
  `my_fn().AlignToGrid();` は従来も `TH059`）、
  `(1)`・`(true)`・`(ppem)`・`(1.px)`・`(-x)`・
  `(!true)`・`(arr.length)`・`(cast<int>(1))`・
  `(1+2)` 等の括弧付き非セレクタ、`vp.Outer()`・
  `Tokens.W()` のメンバー呼出結果が全て受理され
  フォントが生成された。生成バイトは宣言のみと同一
  （例: `fv().AlignToGrid();` 追加で SHA-256 先頭16桁
  不変）で、黙って落ちる no-op だった。
- 診断化け: `fv().InterpolateBetween(raw_pt(0),
  raw_pt(1));` は不適合レシーバでなく raw_pt 引数の
  権限 `TH007`、prep/fn の `fv().ShiftX(1.px);`・
  `(1).ShiftX(1.px);` は `TH004`、compute の
  `my_fn().AlignToGrid();`・`zz().AlignToGrid();` は
  静的操作の `TH056` でなく `TH059`/`TH057`、prep・
  複合の値文脈 `val y = fv().AlignToGrid();` は
  文脈禁止でなく `TH104` だった（是正後はそれぞれ
  `TH014`/`TH022`/`TH056`/`TH022`・`TH032`）。

## 是正内容

いずれも `kit/patched/fullpath.py` のみ。

- `parse_call`: 呼出セグメントを後続が添字 `[` の
  場合だけでなくメンバー `.` の場合も消費するように
  した（`fv().Method(...)`・`vp.Outer().Method(...)`。
  単独呼出文 `fv();` は後続メンバーがないため消費
  しない）。括弧付きレシーバの内側が単項演算子
  （`-`/`!`/`~`/`+`）で始まる形も認識する。
- `process_call`: 文形（文頭位置）の void 呼出結果・
  括弧付き非セレクタ・メンバー呼出結果レシーバを
  `TH014` とする。非 void 呼出結果・未知呼出・変数
  呼出・引数個数不一致・関数識別子・未知ヘッド・
  セレクタ基底・`raw_pt`・単独括弧付き tape 名は
  従来診断のまま。呼出結果への添字
  `my_fn()[0].AlignToGrid();` の compiler105 `TH014`
  は戻り値型によらず維持した。
- `context_geo_stage`: 同形の幾何呼出を文脈禁止
  `TH022`（prep/fpgm）・`TH032`（複合グリフ）として
  検出する。未知の括弧付きヘッド `(zz)` は `TH010`
  のまま、非 void 呼出結果・未知呼出・変数呼出も
  従来コードのまま（本体内の宣言名・fn 引数を
  既知集合として区別する）。

文脈・優先は実測で確認した: compute 静的操作
`TH056`、compute/制御の Shift 形・unsafe・when は
`TH014`、prep/fn `TH022`、複合 `TH032`、値文脈は
`TH104`/`TH059`/`TH107`/`TH014` のまま。

## 正常入力バイト不変

是正前実測と一致（生成フォント全体の SHA-256
先頭16桁）: Align のみ `9d2643200f39f2b7`、
`fv();` 文 `ddd06c978a5b26c8`、`my_fn();` 文
`10ab983f98820b62`、`(Baseline).ShiftY(1.px);`
`fd99cf3e73a6047f`（括弧なしと同一）、
`unsafe (raw_pt(0)).AlignToGrid();`
`cf2cc46a3bca8d10`、prep `fv();` `69a021af27030524`。

旧期待追随なし（既存テストの期待変更は不要だった）。

## テスト

- 新規 `kit/patched/test_compiler106_residual_b.py`
  116/116 PASS。内訳: void/メンバー呼出結果12件、
  括弧付き非セレクタ17件、文脈優先31件、優先不変
  27件、値文脈不変7件、正常近傍10件、バイト不変
  6件（ハッシュ照合込みで12件）。
- 関連回帰21スイート全 exit 0（UNINTEGRATED 3件の
  FAIL 表示は従来どおり）:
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

- `kit/patched/fullpath.py`（`parse_call` の呼出結果・
  単項演算子始まり括弧レシーバ消費、`process_call` の
  文形非セレクタレシーバ `TH014`、`context_geo_stage`
  の同形文脈検出）
- `kit/patched/test_compiler106_residual_b.py`（新規）
- `reports/compiler106-residual-b.md`（本報告）

ZIP・push は行っていない。

## 残FAIL

- 式文形 `!fv().AlignToGrid();`・
  `!arr[0].AlignToGrid();`・`!(1).AlignToGrid();` と、
  演算子後置の裸レシーバ `!true.AlignToGrid();`・
  `x+1.AlignToGrid();`・`1+2.AlignToGrid();`・
  `-1.AlignToGrid();`、prep/fn の裸
  `Tokens.W.AlignToGrid();` の素通りは残FAILとして
  維持する。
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

> compiler106（系統B）: 添字でない非セレクタレシーバの
> 幾何メソッド呼出文の素通りを是正した。
> `fv().AlignToGrid();`（void 呼出結果）・
> `(1).AlignToGrid();` 等の括弧付き非セレクタ式・
> `vp.Outer().AlignToGrid();` 等のメンバー呼出結果は
> glyph/compute/prep/複合グリフ/fn 本体のいずれでも
> 受理され、黙って落ちる no-op として生成されていた
> （セレクタ型ではなく、3.6 節で不適合な呼び出しは
> `TH014`。`fv().InterpolateBetween` 形は `TH007`、
> prep の Shift 形は `TH004` に化けていた）。幾何呼出
> レシーバ解析と文脈検出で呼出結果・括弧付きレシーバを
> 消費し、文形を `TH014`、prep・複合を
> `TH022`/`TH032` とするよう是正した（compute 静的
> 操作 `TH056`・when `TH014`・非 void 呼出結果
> `TH059`・未知呼出 `TH057`・変数呼出 `TH065`・
> 引数個数 `TH016`・関数識別子 `TH058`・未知ヘッド
> `TH010`・括弧付きセレクタの受理・値文脈の既存
> コード等の優先は不変）。新規診断コードなし。
> 正常入力の生成バイトは不変。旧期待追随なし。
> 式文形（`!fv().AlignToGrid();` 等）・演算子後置の
> 裸レシーバ・stab 例外左辺の `TH004` 化け等は
> 残FAILとして維持する。
