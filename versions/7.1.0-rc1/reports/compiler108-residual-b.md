# compiler108 残FAIL修正 系統B 報告

担当: compiler107 残FAILの候補
（prep/fn の裸 `Tokens.W.AlignToGrid();` の素通り、
stab 例外左辺の `TH004` 化け、plain350/358 境界等）を
実測し、安全側でない既存受理を優先して
「prep/fn の裸文形 `Tokens.W` 幾何メソッド呼出の素通り」
を1テーマとして選び、是正した。
編集は kit/patched/ 配下のみ（仕様本文・STATUS・
統合報告・modify/・ga-lean/ には触れていない。
仕様変更履歴は統合担当）。
push・ZIP 作成なし。GA・凍結・完了宣言はしていない。
serif 系 TH067 の緩和なし。新規診断コードなし
（既存 `TH022`/`TH032` への正しい振分けのみ）。
正常入力の生成バイトは不変。
旧期待追随なし、期待緩和なし。

結論: 根は、`context_geo_stage` の `Tokens` 連鎖検出が
被演算子位置（compiler107 の `operand_prefix_ok`）に
限られ、文頭（セグメント先頭）の裸文形を見ていなかった
ことである。連鎖走査は合法な `Tokens.W` 値使用のため
`Tokens` を除外しており、幾何呼出だけが文脈禁止を
逃れて prep/fn で黙って落ちていた（複合は従来から
`TH032`、被演算子形・括弧形は compiler107 で `TH022`）。

## 選定理由（候補の実測比較）

- plain350/358 は拒否方向の診断振分け境界で受理は
  なかった。
- stab 例外左辺の `TH004` 化けも拒否方向の診断化けで
  ある一方、裸 `Tokens` 文形は受理されて生成まで届き、
  幾何操作が黙って落ちる安全側でない素通りだったため
  こちらを選んだ。

## 仕様照合

- 5.5.4 節: prep・fpgm 関数内では幾何操作メソッド・
  頂点変位（ShiftX/ShiftY）の使用は全面的に禁止され
  `TH022: GeometricOpInPrepDisallowed` を送出する。
  `Tokens.val` の通常の px/funits 読み出しは合法。
- 複合グリフでは `TH032`、グリフ内では非セレクタ
  レシーバの `TH014`（`.Width`/`.Height` 終端連鎖は
  `TH004`）が既存挙動で、不変。
- 文脈優先: 未知引数 `Tokens.W.AlignToGrid(zz);` は
  文脈禁止が優先して prep/fn `TH022`・複合 `TH032`
  （他レシーバ・被演算子形と一致。従来は prep/fn/
  複合とも `TH010`）。値文脈（宣言右辺・代入・条件・
  for ヘッダ）の `TH059`、return の `TH015`（prep）/
  `TH021`（fn）、後続演算子形・未知メソッド・単独
  `Tokens.W;` の `TH027`、when 腕の `TH022` は不変。

## 実測（是正前）

- 受理（安全側でない素通り）: prep の
  `Tokens.W.AlignToGrid();`・`Tokens.H.Touch();`・
  `Tokens.W.ConstrainTo(Tokens.W);`・
  `Tokens.W.Width.ConstrainTo(Tokens.W);`・
  `Tokens.W.Height.ConstrainTo(Tokens.H);` 等と、fn の
  それらに加えた `Tokens.W.ShiftX(1.px);`・
  `Tokens.W.ShiftY(1.px);`・`Tokens.W.Shift(1.px, 2.px);`
  が受理され、生成フォントは空の prep と同一バイト
  （SHA-256 先頭16桁 `eadf0f3da97ae1be`）だった。
- 同根の受理: 未宣言トークン `Tokens.ZZ.AlignToGrid();`、
  `Tokens.AlignToGrid();`、
  `Tokens.W.Width.AlignToGrid();`、
  `Tokens.W.Outer.AlignToGrid();`、
  `Tokens.W.AlignToGrid.AlignToGrid();`、引数個数違い
  `Tokens.W.AlignToGrid(1);`・`Tokens.W.Touch(1);`、
  `Tokens.W.ConstrainTo(Tokens.ZZ);`・
  `Tokens.W.ConstrainTo(1);`、
  `Tokens.W.InterpolateBetween();`、if/else/while/
  素ブロック内・前後に文がある形も prep/fn で受理。
- 診断化け: prep の `Tokens.W.ShiftX(1.px);` 等
  Shift 系のみ `TH004` だった（`fv().ShiftX(1.px);`・
  `1.ShiftX(1.px);` 等の他レシーバは prep `TH022`）。
  是正後は `TH022`。
- 既に拒否されていた形: 被演算子形
  `!Tokens.W.AlignToGrid();`・括弧形
  `(Tokens.W).AlignToGrid();` は prep/fn `TH022`、
  複合の裸文形は `TH032`、グリフ内は `TH014`/`TH004`、
  compute は `TH056`/`TH014`。

## 是正内容

いずれも `kit/patched/fullpath.py` のみ。

- `context_geo_stage`: `Tokens` 連鎖検出の位置条件に
  文頭（セグメント先頭 `i == 0`）を加えた。連鎖末尾が
  幾何操作メソッドで、呼出が文を終える
  （`call_ends_segment`）場合のみ文脈禁止
  `TH022`（prep/fn）・`TH032`（複合）とする。
  値文脈は `operand_prefix_ok` と
  `call_ends_segment` により従来どおり対象外で、
  for ヘッダ更新部（セグメント先頭でも文を終えない）
  の `TH059` も不変。

## 正常入力バイト不変

是正前実測と一致（生成フォント全体の SHA-256
先頭16桁）: Align のみ `9d2643200f39f2b7`、
prep `fv();` `1c66bfc3997633f0`、prep 空
`eadf0f3da97ae1be`、prep `val y = Tokens.W;`
`638f0945562e905c`、prep
`if (Tokens.W == Tokens.W) { fv(); }`
`5ab99e590a78398e`。

旧期待追随なし（既存テストの期待変更は不要だった。
未知引数の `TH010`→`TH022`/`TH032` と prep Shift 系の
`TH004`→`TH022` は拒否方向の文脈優先への是正で、
既存期待にはなかった）。

## テスト

- 新規 `kit/patched/test_compiler108_residual_b.py`
  147/147 PASS。内訳: 裸文形全メソッド40件
  （prep/fn × Tokens.W/H × 10メソッド）、連鎖・引数・
  配置の変種42件、複合12件、グリフ内不変10件、
  優先・値文脈不変26件、正常近傍7件、バイト不変
  5件（ハッシュ照合込みで10件）。
- 関連回帰23スイート全 exit 0（UNINTEGRATED 3件の
  FAIL 表示は従来どおり）:
  `test_compiler107_residual_b.py` 125/125、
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
  `test_k06_round10.py`（31/31）／
  `test_scope_diagnostics.py` exit 0。
  受け入れ31件には触れていないため合算・報告しない。

## 変更ファイル

- `kit/patched/fullpath.py`（`context_geo_stage` の
  `Tokens` 連鎖検出に文頭位置を追加）
- `kit/patched/test_compiler108_residual_b.py`（新規）
- `reports/compiler108-residual-b.md`（本報告）

ZIP・push は行っていない。

## 残FAIL

- stab 例外左辺の非セレクタ型式・関数名の `TH004`
  化け（仕様 5.6.2 節は `TH014`）、`vp.Outer[0]` の
  値使用自体の素通りは従来どおり残FAIL。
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

> compiler108（系統B）: prep/fn の裸文形
> `Tokens.W.AlignToGrid();` の素通りを是正した。
> prep の Align/Touch/ConstrainTo 系と fn のそれらに
> 加えた Shift 系、未宣言トークン `Tokens.ZZ`・
> `Tokens.AlignToGrid()`・連鎖変種・引数個数違い等が
> 受理され、幾何操作が黙って落ちて空の prep と同一
> バイトで生成されていた（5.5.4 節の文脈禁止
> `TH022`。prep の Shift 系のみ `TH004` に化けていた）。
> `context_geo_stage` の `Tokens` 連鎖検出が被演算子
> 位置のみに限られていたため、文頭位置を加えて
> prep/fn を `TH022`、複合を `TH032` とするよう
> 是正した（未知引数は文脈禁止優先、値文脈の
> `TH059`・return・後続演算子形 `TH027`・
> `Tokens.W` 値読みの合法性等の優先は不変）。
> 新規診断コードなし。正常入力の生成バイトは不変。
> 旧期待追随なし。stab 例外左辺の `TH004` 化け等は
> 残FAILとして維持する。
