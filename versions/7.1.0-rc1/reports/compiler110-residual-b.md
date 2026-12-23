# compiler110 残FAIL修正 系統B 報告

担当: compiler109 残FAILの候補
（stab 例外左辺の `TH004` 化け、plain350/358 境界等）を
実測し、安全側でない既存受理を含む
「stab 例外左辺の非具象ターゲット検証」を1テーマとして
選び、是正した。
編集は kit/patched/ 配下のみ（仕様本文・STATUS・
統合報告・modify/・ga-lean/ には触れていない。
仕様変更履歴は統合担当）。
push・ZIP 作成なし。GA・凍結・完了宣言はしていない。
serif 系 TH067 の緩和なし。新規診断コードなし
（既存 `TH014` への正しい振分けのみ）。
正常入力の生成バイトは不変。
旧期待追随なし、期待緩和なし。

結論: 根は2つある。非セレクタ型式・関数名・幾何メソッド
結果の左辺は `_chain_handle` がハンドルを返せず、
`_parse_stab` が一律に抽出 `TH004` としていたこと。
さらに `raw_pt(0).AlignToGrid()` 形は `_chain_handle` の
raw_pt パターンが `.AlignToGrid()` を添字テキストへ貪欲に
吸収して PointRef と判定したため、RawPoints 付きで受理
され、例外が生成段で黙って落ちて例外なしと同一バイトに
なっていた（安全側でない素通り）。

## 仕様照合

- 5.6.2 節 6 項: `exceptions` 左辺は具象変位ターゲット
  セレクタ（`EdgeRef` 型および `PointRef` 型）のみに限定
  される。`StemPair` 等の抽象型・`TokenRef`・トポロジー
  中間エンティティ・幾何操作メソッド適用結果（void 式
  含む）・非セレクタ型式（スカラー値・`tape`・関数等）は
  `TH007` より優先して `TH014: InapplicableSelectorMethod`。
  構文・未定義識別子エラー（`TH005` 未知トークン／
  `TH004` 存在しないセレクタ／`TH059` 等）を除いた左辺
  検証の優先は `TH014` ＞ `TH007` ＞ `TH044` ＞ `TH104`。
  左辺セレクタの抽出は通常手順で、候補なしは `TH004`、
  一意に決まらない場合は `TH067`、例外アームを黙って
  落としてはならない。

## 実測（是正前）

- 診断化け（`TH004`、仕様は `TH014`）: スカラー変数
  `xi`/`xb`/`xp`、`val sc`、`arr[0]`・`arr.length`、
  関数名 `my_fn`/`fv`、呼出 `my_fn()`/`fvi(1)`、
  リテラル `1`/`1.px`/`true`、`ppem`、括弧形 `(xi)`・
  `(-1)`・`(xi + 1)`・`(cast<int>(1))`、メンバー形
  `xi.Foo`・`arr.Foo`・`my_fn.Foo`・`ppem.Width`、
  幾何メソッド結果 `e.AlignToGrid()`・
  `vp.Outer.ShiftX(1.px)`・`vp.AlignToGrid()`・
  `Baseline.Touch()`・`Contour[0].Extremes.Top.AlignToGrid()`
  等。`tape` 本体 `arr` のみ `TH104` だった
  （`TH014` ＞ `TH104` の優先にも反する）。
- 受理（安全側でない素通り）: `raw_pt(0).AlignToGrid()`・
  `.Touch()`・`.ShiftX(1.px)`・`.Foo()`・
  `.AlignToGrid(1)`・`(raw_pt(0)).AlignToGrid()` が
  RawPoints 付きで受理され、生成バイトは例外なしと同一
  （例外が黙って落ちた）。RawPoints なしでは `TH007` に
  化けていた（仕様は `TH014` ＞ `TH007`）。
- 既に正しかった形: 中間エンティティ `vp`・
  `VerticalPair.Leftmost`・`Contour[0]`、`TokenRef`
  `Tokens.W`/`t`、`vp.Width` 等は `TH014`、
  `raw_pt(0)` 単独の RawPoints 欠如は `TH007`、
  未知名前 `zz`・型名 `StemPair`/`Selector` は `TH010`、
  `Tokens.W.Width` は `TH005`、未知大文字連鎖 `Foo.Bar`
  （存在しないセレクタ基底）は `TH004`。

## 是正内容

いずれも `kit/patched/fullpath.py` のみ。

- `_stab_lhs_nonselector` を追加: 左辺が既知の非セレクタ形
  （スカラー/tape/関数名・呼出結果・リテラル・`ppem`・
  幾何メソッド結果、括弧形含む）である場合に真を返す。
  `raw_pt(...)` の後続メンバー形はここで捕捉する
  （括弧付き `(raw_pt(0)).Method()` 含む）。未知名前・
  未知大文字連鎖・`Tokens.*`・添字形 `e[0]` 等・
  `Contour.Extremes.Top` は対象外とし、従来の
  `TH010`/`TH057`/`TH016`/`TH005`/`TH004` を保つ。
  関数呼出の引数個数不一致は `TH016` の優先を保つ。
- `_parse_stab`: 非セレクタ形を `TH014` として左辺を
  拒否する（`TH007`・右辺の `TH044`/`TH104` より優先。
  配置 `TH047`・文脈禁止 `TH022`/`TH032`/`TH046` の
  優先は不変）。

## 正常入力バイト不変

是正前実測と一致（生成フォント全体の SHA-256
先頭16桁）: Align のみ `9d2643200f39f2b7`、
stab 例外なし `462c6485d1f2a3da`、
辺例外 `6fe5f95a1289a550`、別名例外 `1beb387912978b8d`、
raw_pt 例外 `845c30c6e3425b82`、
Baseline 例外 `1e057acd32ec90ec`、
Contour 例外 `edcc4ad9a4ddcca8`。

旧期待追随なし（既存テストの期待変更は不要だった）。

## テスト

- 新規 `kit/patched/test_compiler110_residual_b.py`
  116/116 PASS。内訳: 非セレクタ型式・関数名27件、
  幾何メソッド結果21件、優先・文脈10件、近傍不変33件、
  正常近傍11件、バイト不変7件（ハッシュ照合込みで14件）。
- 関連回帰30スイート全 exit 0（UNINTEGRATED 3件の
  FAIL 表示は従来どおり）:
  `test_compiler109_residual_b.py` 74/74、
  `test_compiler108_residual_b.py` 147/147、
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
  `test_k06_round10.py`／`test_scope_diagnostics.py`／
  `test_fail11_group2.py`／`test_ref6_a06_c10_c11.py`／
  `test_ref6_e14.py`／`test_promotion_d01.py`／
  `test_k06_round2.py` exit 0。
  受け入れ31件には触れていないため合算・報告しない。

## 変更ファイル

- `kit/patched/fullpath.py`（`_stab_lhs_nonselector` 追加、
  `_parse_stab` の非セレクタ左辺 `TH014` 化）
- `kit/patched/test_compiler110_residual_b.py`（新規）
- `reports/compiler110-residual-b.md`（本報告）

ZIP・push は行っていない。

## 残FAIL

- stab 例外左辺の `TH004` 化けは本弾で閉じた。
  `Tokens.ZZ` 左辺の既存 `TH014`（未知トークン `TH005`
  でない点）は従来どおり残FAIL。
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

> compiler110（系統B）: stab 例外左辺の非具象ターゲット
> 検証を是正した。スカラー変数・`tape`・関数名・呼出結果・
> リテラル・幾何メソッド結果（`e.AlignToGrid()` 等）を
> 左辺に指定すると抽出 `TH004`（`tape` 本体のみ `TH104`）
> に化けており、さらに `raw_pt(0).AlignToGrid()` 形は
> RawPoints 付きで受理され例外が黙って落ちて例外なしと
> 同一バイトで生成されていた（5.6.2 節 6 項の
> `TH014: InapplicableSelectorMethod`、`TH014` ＞ `TH007` ＞
> `TH044` ＞ `TH104`）。左辺が既知の非セレクタ形である
> 場合を `_parse_stab` で `TH014` とした（未知名前の
> `TH010`、未知大文字連鎖 `Foo.Bar` の存在しないセレクタ
> 基底 `TH004`、`Tokens.W.Width` の `TH005`、添字形・
> 文脈禁止 `TH022`/`TH032`/`TH046`/`TH047` 等の優先は
> 不変、新規診断コードなし）。正常入力の生成バイトは
> 不変。旧期待追随なし。`Tokens.ZZ` 左辺の既存 `TH014`
> 等は残FAILとして維持する。
