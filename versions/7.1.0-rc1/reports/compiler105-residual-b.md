# compiler105 残FAIL修正 系統B 報告

担当: compiler104 残FAILの候補
（plain350/358診断振分け境界、不適合レシーバ呼出同士
比較の振分け、幾何ヘッドを含む tape 長式の `TH022`
優先、大域 tape 前方 `.length` の `TH044`、DEPTH証明の
残り）を実測し、安全側でない既存受理を優先して
「添字形レシーバの幾何メソッド呼出文
（`arr[0].AlignToGrid();` 等）の素通り」を
1テーマとして選び、是正した。
編集は kit/patched/ 配下のみ（仕様本文・STATUS・
統合報告・modify/・ga-lean/ には触れていない。
仕様変更履歴は統合担当）。
push・ZIP 作成なし。GA・凍結・完了宣言はしていない。
serif 系 TH067 の緩和なし。新規診断コードなし
（既存 `TH014`/`TH058` と文脈コードへの正しい
振分けのみ）。正常入力の生成バイトは不変。
旧期待追随なし、期待緩和なし。

結論: 根は2か所で、(1) geometry_type_stage の
`parse_call` がレシーバとして識別子＋メンバー連鎖
（`Contour[..]`・`raw_pt(..)` を除く）しか認識せず、
添字形レシーバの幾何メソッド呼出文を丸ごと
読み飛ばしていたこと、(2) context_geo_stage の
連鎖検出が識別子直後の `.` を要求するため、
prep・複合グリフでも文脈禁止が発火しなかった
ことである。生成側にも該当操作は現れず、受理形は
黙って落ちる no-op として生成されていた。

## 選定理由（候補の実測比較）

- plain350/358・不適合レシーバ呼出同士比較
  （`my_fn.AlignToGrid() == ...AlignToGrid()` の
  `TH023`）・幾何ヘッド tape 長（`Baseline + zz` 等の
  `TH022`）・大域 tape 前方 `.length`（定数文脈の
  `TH044`）はいずれも拒否方向の振分け境界・過剰拒否で
  受理はなかった。
- 隣接する幾何メソッド呼出のレシーバ形を網羅実測した
  ところ、添字形レシーバだけが文形で受理され生成まで
  届く安全側でない素通りだったため選んだ。

## 仕様照合

- 3.6 節: セレクタ型ごとの認可メンバー表に不適合な
  呼び出しは `TH014`。添字結果はセレクタ型ではない
  （tape 要素はスカラー。スカラー `x.AlignToGrid();`
  と when 腕の `arr[0].ShiftX(1.px);` は従来も `TH014`）。
- 3.3 節: tape・`Contour` 以外への添字は `TH066`。
  値文脈の既存コード（`val y = x[0].AlignToGrid();`
  の `TH066`、`arr[0]` 形の `TH059`、`1[0]` 形の
  `TH004`）は変えず、文形のみ `TH014` とした
  （`x.AlignToGrid();` 文形 `TH014`／値形 `TH059` の
  既存の分かれ方と一致）。
- 5.5.3 節: 関数識別子ヘッド `my_fn[0].AlignToGrid();`
  は compiler104 と一致する `TH058`。
- 文脈優先: prep/fpgm `TH022`・複合 `TH032`・
  compute/制御の静的操作 `TH056`・fn 本体 `TH045` は
  既存の幾何呼出と一致させた。未知ヘッド `TH010`・
  セレクタ基底添字 `Baseline[0]` 等の `TH004`・
  `raw_pt(0)[0]` の `TH007`（unsafe 時 `TH004`）は不変。

## 実測（是正前）

- 受理（安全側でない素通り）: glyph/compute/制御/
  unsafe 内・prep・複合グリフの
  `arr[0].AlignToGrid();`・`.ShiftX/.ShiftY/.Shift/
  .Touch/.ConstrainTo/.Width.ConstrainTo/
  .Height.ConstrainTo` と、`x[0]`・`my_fn[0]`・
  `1[0]`・`1.px[0]`・`true[0]`・`Tokens.W[0]`・
  `ppem[0]`・幾何別名 `[0]`・`vp.Outer[0]`・
  `arr[0][0]`・`(arr[0])`・`my_fn()[0]`・`fv()[0]`
  形が全て受理されフォントが生成された。生成バイトは
  tape 宣言のみと同一（SHA-256 先頭16桁
  `3072ed54c8650886`）で、大域 tape でも同じく
  no-op だった。`arr[my_fn()]` 形は添字式だけが
  生成に残った。
- 診断化け: `arr[0].InterpolateBetween(raw_pt(0),
  raw_pt(1));` は不適合レシーバでなく raw_pt 引数の
  権限 `TH007` だった（是正後は `TH014`）。
  `vp.Outer[0].AlignToGrid()` は値形でも受理されて
  いた（是正後は `TH014`。値としての `vp.Outer[0]`
  自体の素通りは残FAIL）。

## 是正内容

いずれも `kit/patched/fullpath.py` のみ。

- `parse_call`: レシーバの添字セグメントを消費する
  ようにした（呼出結果への添字 `my_fn()[0]`、
  リテラルヘッド `1[0]`、括弧付き `(arr[0])` 含む）。
  添字を伴わない呼出結果レシーバ `my_fn().AlignToGrid()`
  の扱いは不変。
- `process_call`: 文形（文頭位置）の添字レシーバを
  `TH014`、関数識別子ヘッドを `TH058` とする。
  値文脈では発火せず既存コードを維持する。
  セレクタ基底・`raw_pt`・裸 `Tokens`・未知ヘッドは
  従来診断のまま。
- `context_geo_stage`: 添字レシーバの幾何呼出を
  文脈禁止 `TH022`（prep/fpgm/トップレベル）・
  `TH032`（複合グリフ）として検出する。
- `_chain_handle` の `Contour[..]` 正規表現の貪欲
  マッチを是正し、`Contour[0].Extremes.Top[0]` 形が
  中間エンティティに化けず従来の `TH004` のままに
  なるようにした。

文脈・優先は実測で不変を確認した: compute 静的操作
`TH056`、when `TH014`、prep `TH022`、複合 `TH032`、
fn `TH045`、未知 `zz[0]`・`Tokens[0]` は `TH010`、
未定義呼出 `zz()[0]` は `TH057`、`Baseline[0]`・
`VerticalPair.Leftmost[0]`・`ContourTop[0]` は
`TH004`、`raw_pt(0)[0]` は `TH007`/`TH004`、
`my_fn().AlignToGrid()` は `TH059`、
`(my_fn()).AlignToGrid()` は `TH058`、値文脈は
`TH059`/`TH066`/`TH058`/`TH004`、比較内は `TH023`
のまま。

## 正常入力バイト不変

是正前実測と一致（生成フォント全体の SHA-256
先頭16桁）: Align のみ `9d2643200f39f2b7`、
tape 宣言のみ `3072ed54c8650886`、大域 tape のみ
`412b8c8a0d0ceb00`、`arr.length` `72ef7eff931d06ea`。

旧期待追随なし（既存テストの期待変更は不要だった）。

## テスト

- 新規 `kit/patched/test_compiler105_residual_b.py`
  88/88 PASS。内訳: 添字レシーバ文形31件、関数
  ヘッド3件、文脈優先14件、優先不変16件、値文脈
  不変8件、正常近傍8件、バイト不変4件（ハッシュ
  照合込みで8件）。
- 関連回帰12スイート全 exit 0（UNINTEGRATED 3件の
  FAIL 表示は従来どおり）:
  `test_compiler104_residual_b.py` 64/64、
  `test_compiler103_residual_b.py` 92/92、
  `test_compiler102_residual_b.py` 104/104、
  `test_compiler101_residual_b.py` 108/108、
  `test_compiler100_residual_b.py` 50/50、
  `test_compiler99_residual_b.py` 72/72、
  `test_compiler98_residual_b.py` 78/78、
  `test_geometry_typing.py` exit 0、
  `test_k05_typecheck.py` exit 0、
  `test_fullpath.py`／`test_fullpath2.py`／
  `test_fullpath3.py` exit 0。
  受け入れ31件には触れていないため合算・報告しない。

## 変更ファイル

- `kit/patched/fullpath.py`（`parse_call` の添字
  セグメント消費、`process_call` の文形添字
  レシーバ `TH014`/`TH058`、`context_geo_stage` の
  添字レシーバ文脈検出、`_chain_handle` の
  `Contour[..]` 正規表現）
- `kit/patched/test_compiler105_residual_b.py`（新規）
- `reports/compiler105-residual-b.md`（本報告）

ZIP・push は行っていない。

## 残FAIL

- 添字でない非セレクタレシーバ形
  `fv().AlignToGrid();`（void 呼出結果）・
  `(1).AlignToGrid();`・`!true.AlignToGrid();`・
  `x+1.AlignToGrid();` と、式文形
  `!arr[0].AlignToGrid();`・
  `arr[0].AlignToGrid() == arr[0].AlignToGrid();`
  の素通りは残FAILとして維持する。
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

> compiler105（系統B）: 添字形レシーバの幾何メソッド
> 呼出文の素通りを是正した。`arr[0].AlignToGrid();`
> 等は glyph/compute/prep/複合グリフのいずれでも
> 受理され、黙って落ちる no-op として生成されていた
> （生成バイトは tape 宣言のみと同一。添字結果は
> セレクタ型ではなく、3.6 節で不適合な呼び出しは
> `TH014`）。`x[0]`・`1[0]`・`Tokens.W[0]`・
> 別名 `[0]`・`(arr[0])`・`my_fn()[0]` 形も同様で、
> `my_fn[0]` 形は `TH058`、`arr[0].InterpolateBetween`
> 形は `TH007` に化けていた。幾何呼出レシーバ解析と
> 文脈検出で添字セグメントを消費し、文形を
> `TH014`（関数ヘッドは `TH058`）、prep・複合を
> `TH022`/`TH032` とするよう是正した（compute 静的
> 操作 `TH056`・when `TH014`・未知ヘッド `TH010`・
> セレクタ基底添字 `TH004`・値文脈の既存コード等の
> 優先は不変）。新規診断コードなし。正常入力の
> 生成バイトは不変。旧期待追随なし。添字でない
> 非セレクタレシーバ形（`fv().AlignToGrid();` 等）・
> 式文形・stab 例外左辺の `TH004` 化け等は残FAIL
> として維持する。
