# compiler109 残FAIL修正 系統B 報告

担当: compiler108 残FAILの候補
（stab 例外左辺の `TH004` 化け、`vp.Outer[0]` 値使用の
素通り等）を実測し、安全側でない既存受理を優先して
「幾何/TokenRef 別名連鎖への添字 `vp.Outer[0]` の値使用の
素通り」を1テーマとして選び、是正した。
編集は kit/patched/ 配下のみ（仕様本文・STATUS・
統合報告・modify/・ga-lean/ には触れていない。
仕様変更履歴は統合担当）。
push・ZIP 作成なし。GA・凍結・完了宣言はしていない。
serif 系 TH067 の緩和なし。新規診断コードなし
（既存 `TH066` への正しい振分けのみ）。
正常入力の生成バイトは不変。
旧期待追随なし、期待緩和なし。

結論: 根は、`_infer` の幾何連鎖型付けがハンドル型
（EdgeRef 等）を返して後続の `[添字]` を消費せず、
呼び出し側が残りを無視していたことである。裸別名
`e[0]`・`vp[0]`・`t[0]` は従来から `TH066` だったが、
メンバー連鎖・括弧形を経由すると添字が黙って落ち、
添字なしの別名値と同一バイトで生成されていた。

## 選定理由（候補の実測比較）

- stab 例外左辺の `TH004` 化けは拒否方向の診断化けで
  ある一方、`vp.Outer[0]` の値使用は受理されて生成まで
  届き、添字が黙って落ちる安全側でない素通りだったため
  こちらを選んだ。

## 仕様照合

- 3.3 節: `tape`（および組み込み `Contour`）以外の式に
  対してインデックスアクセス `[...]` を行った場合は
  `TH066: NotIndexable` を送出する。
- 定数文脈では 3.4.3 節の内部エラー優先により、裸別名
  `e[0]` と同じく `TH066` が定数性違反（`TH044`）や
  型不一致（`TH104`）に優先する。
- 直接セレクタ連鎖 `VerticalPair.Leftmost.Outer[0]`・
  `Baseline[0]`・`(Baseline)[0]`・`Tokens.W[0]` の抽出
  `TH004`、不適合メンバー `vp.Width[0]` 等の `TH014`、
  未知ヘッド・未知添字の `TH010`、文脈禁止 prep/fn
  `TH022`・複合 `TH032`、裸文の `TH027`、添字レシーバ
  呼出文の `TH014`、左辺の `TH008`、幾何型注釈宣言
  `var x: EdgeRef = vp.Outer[0];` の `TH104` は既存挙動で
  不変。

## 実測（是正前）

- 受理（安全側でない素通り）: `val x = vp.Outer[0];`、
  `var x: int/bool/px/funits = vp.Outer[0];`、
  `vp.Inner[1]`・`vp.Left[0]`・`vp.Right[0]`・
  `hb.Top[0]`・`hb.Bottom[0]`・`hb.Outer[0]`、
  `(vp.Outer)[0]`・`((vp.Outer))[0]`・`(e)[0]`・
  `(vp)[0]`・`(t)[0]`、`vp.Outer[0][1]`・
  `vp.Outer[0].Width`・`vp.Outer[0].Outer`、添字
  `true`・`-1`・`1 + 1`・`my_fn()`・`arr[0]`・`1 / 0`、
  `vp.Outer[0] + 1`、`==`・`<` 比較、compute/unsafe 内が
  受理され、生成バイトは添字なしの別名値と同一だった。
- 診断化け: 定数文脈の tape 長 `tape<int, vp.Outer[0]>` は
  `TH044`、`arr[vp.Outer[0]]`・`cast<int>(vp.Outer[0])` は
  `TH104`、条件 `if (vp.Outer[0])` は `TH107`、関数引数・
  代入は `TH104` だった（裸別名 `e[0]` はいずれも
  `TH066`）。是正後は `TH066`。
- 既に拒否されていた形: 裸別名 `e[0]`・`vp[0]`・`t[0]` は
  `TH066`、直接セレクタ連鎖・`Baseline[0]` は `TH004`、
  不適合メンバーは `TH014`、prep/fn は `TH022`、複合は
  `TH032`。

## 是正内容

いずれも `kit/patched/fullpath.py` のみ。

- `_geo_alias_chain_head` を追加: 式が幾何/TokenRef 別名
  連鎖（括弧付き含む）そのものである場合にヘッドを返す。
  直接セレクタ連鎖・Contour/raw_pt 形・未知ヘッドは対象外
  とし、従来の抽出 `TH004` 等を保つ。別名束縛の記録前は
  スコープ型表の静的型で判定する。
- `_infer` の `primary`: 幾何型の結果に後続添字があり
  別名連鎖である場合、`TH066` として添字と後続の
  メンバー/添字/呼出連鎖を消費する（添字内の未知名前は
  名前解決の先行フェーズで `TH010` のまま）。
- `_const_eval`: 別名連鎖・括弧別名への後続添字を内部
  エラー `TH066` とする。

## 正常入力バイト不変

是正前実測と一致（生成フォント全体の SHA-256
先頭16桁）: Align のみ `9d2643200f39f2b7`、
`val x = vp.Outer;` `3072ed54c8650886`、
`val x = arr[0];` `cc6a143865ae31b1`、
`val x = arr.length;` `8e84d5fd0bb01e80`。

旧期待追随なし（既存テストの期待変更は不要だった。
条件・引数・代入・定数文脈の `TH107`/`TH104`/`TH044` →
`TH066` は拒否方向の内部エラー優先への是正で、既存期待
にはなかった）。

## テスト

- 新規 `kit/patched/test_compiler109_residual_b.py`
  74/74 PASS。内訳: 別名連鎖・括弧別名への添字25件、
  値文脈の変種15件、優先・近傍不変19件、正常近傍7件、
  バイト不変4件（ハッシュ照合込みで8件）。
- 関連回帰24スイート全 exit 0（UNINTEGRATED 3件の
  FAIL 表示は従来どおり）:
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
  `test_k06_stab.py`／`test_k06_round9.py`（17/17）／
  `test_k06_round10.py`（31/31、kit/patched 内で実行）／
  `test_scope_diagnostics.py`（43/43）exit 0。
  受け入れ31件には触れていないため合算・報告しない。

## 変更ファイル

- `kit/patched/fullpath.py`（`_geo_alias_chain_head` 追加、
  `_infer` primary と `_const_eval` の後続添字 `TH066` 化）
- `kit/patched/test_compiler109_residual_b.py`（新規）
- `reports/compiler109-residual-b.md`（本報告）

ZIP・push は行っていない。

## 残FAIL

- stab 例外左辺の非セレクタ型式・関数名の `TH004`
  化け（仕様 5.6.2 節は `TH014`）は従来どおり残FAIL。
  `vp.Outer[0]` 値使用の素通りは本弾で閉じた。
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

> compiler109（系統B）: 幾何/TokenRef 別名連鎖への添字
> `vp.Outer[0]` の値使用の素通りを是正した。
> `val x = vp.Outer[0];` や注釈付き宣言・比較・演算、
> `(vp.Outer)[0]`・`(e)[0]` 等の括弧形、`[0][1]`・
> `[0].Width` 等が受理され、添字が黙って落ちて添字なしの
> 別名値と同一バイトで生成されていた（3.3 節の
> `TH066: NotIndexable`。裸別名 `e[0]` は従来から
> `TH066`、定数文脈では `TH044`/`TH104` に化けていた）。
> `_infer` の幾何連鎖型付けが後続添字を消費していなかった
> ため、別名連鎖（括弧付き含む）への後続添字を `TH066`
> とし、`_const_eval` も内部エラー優先で `TH066` とした
> （直接セレクタ連鎖の抽出 `TH004`・不適合メンバーの
> `TH014`・文脈禁止 `TH022`/`TH032` 等の優先は不変）。
> 新規診断コードなし。正常入力の生成バイトは不変。
> 旧期待追随なし。stab 例外左辺の `TH004` 化け等は
> 残FAILとして維持する。
