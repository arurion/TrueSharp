# compiler117 残FAIL修正 系統B 報告

担当: compiler116残FAILの「void同士比較文形の `TH004` 化け」
と「メンバー参照形の診断振分け」のうち、安全側でない形を
実測で選んで是正した。編集は kit/fullpath系と本報告のみ
（CLI/modify系・仕様・統合報告・生成表に触れていない。
仕様変更履歴は統合担当、文案は末尾）。push・ZIP・回帰統合
なし。GA・凍結・完了宣言はしていない。serif系 TH067 の
緩和なし。新規診断コードなし。正常入力の生成バイトは
不変。期待緩和なし。

結論: メンバー参照形 `Baseline.AlignToGrid().Foo;` は
`TH027` で診断自体は出ていたが、void同士比較文形の実測で
素通り受理が見つかったため、そちらを選んだ。
`Baseline.AlignToGrid() == fv();` が受理され生成バイトまで
出ていたのを既存 `TH027` とし、同じ根の `TH004` / `TH005`
化けも是正した。

## 仕様照合

- 3.1節: 幾何操作メソッドの適用結果は内部型 `void`。
  値が必要な文脈での使用は `TH104`（条件式 `TH107`、
  比較は3.4節の除外句により `TH023`）。
- 5.1節: `ExprStmt` として記述可能なのはトップレベルが
  ユーザー定義関数呼出または副作用を持つ幾何ルール呼出
  であるものに限定され、副作用を伴わない式文は
  `TH027: InvalidExpressionStatement`。void幾何呼出を
  被演算子とする比較・算術・論理式はトップレベル幾何呼出
  ではないため文形では `TH027`（既存の
  `Baseline.AlignToGrid() == true;` の `TH027` と同じ
  振分け）。宣言・条件等の値文脈の比較は従来どおり
  `TH023` で、文脈優先（prep/fn `TH022`、複合 `TH032`、
  compute/制御の静的操作 `TH056`、when腕 `TH001`）も不変。

## 実測（是正前）

- 再現: `glyph("A") { VerticalPair.Leftmost.AlignToGrid();
  HorizontalBar.Middle.AlignToGrid();
  Baseline.AlignToGrid() == fv(); }`（fvはvoid関数）は
  受理され font_bytes が生成された。是正後は CLI でも
  exit 1・`TH027` で出力ファイルは作られず、比較なし版は
  従来どおり exit 0・同ハッシュ（`9d2643200f39f2b7`）。
- AlignToGrid/Touch 先頭の比較文形は、相手がユーザー関数
  呼出（void/int/bool戻り値）、括弧付き・否定付き呼出、
  cast のいずれでも受理された。演算子も `==` に限らず
  `+ - * && || & | < > != <= >=` すべて同型。別名
  レシーバ、`(Baseline)` 括弧レシーバ、unsafeブロック内、
  連鎖・メンバー経由（`.ShiftX(1.px) == fv();`、
  `.Foo == fv();`）も受理された。raw_pt の Align比較文形
  （unsafe時 `raw_pt(0).AlignToGrid() == true;`）と
  `raw_pt(0).AlignToGrid().Foo;` も受理されていた。
- void同士比較文形（`Align == Align`、`Align != Touch`、
  `Align < Align`）と Shift系先頭の比較文形
  （`ShiftY(1.px) == fv();` 等）は geometry Checker の
  `TH004`（UndefinedSelector）に化けていた。
  ConstrainTo先頭の比較文形は生成段の `TH005` に化け、
  診断がありながら font_bytes が生成されていた。
  `true == ShiftY(1.px);`、`!ShiftY(1.px);`、
  `x + ShiftY(1.px);` も `TH004` だった
  （Align形は `TH027`）。
- 根は type_stage の TH027 免除が「幾何メソッド名を含み
  `)` で終わる文」全体に掛かっていたこと。相手が
  リテラル・名前の形は `)` で終わらないため `TH027` に
  なっていたが、相手が呼出で終わる形は免除され、他の
  段でも診断されず生成まで届いていた。
- 既に正しかった形: 宣言・条件・代入・引数の void比較
  `TH023`、`fv() == Align;` 文形 `TH023`（関数呼出文の
  型検査経路）、prep/fn `TH022`、複合 `TH032`、computeの
  Align比較 `TH056`、when腕 `TH001`、ForUpdateの Shift
  比較 `TH023`、メンバー参照形 `TH027` / `fv().Foo;`
  `TH004`。

## 是正内容

`kit/patched/fullpath.py` のみ（type_stage の式文判定）。

- TH027 免除を「受信チェーン（頭・括弧付きレシーバ・
  呼出結果に `.member` / `.member(args)` / `[index]`
  区間が続き、最後の区間が幾何メソッド呼出で終わる）
  ちょうど」の文形だけに狭めた。被演算子形は相手に
  よらず既存 `TH027` になる（`Align == true;` と一致）。
  geometry相の `TH004` / `TH068` はこの時点で未記録の
  ため、相の優先で `TH027` が立つ。
- 文内に既に致命診断が記録されている形は免除を維持し
  従来コードを保つ: 文脈優先 `TH022` / `TH032` /
  `TH056`、連鎖呼出 `TH014`、不適合 `TH014`、引数個数
  `TH016`、引数型 `TH104`、相手側の `TH016` / `TH010` /
  `TH057`、raw_pt unsafeなし `TH007`、構文 `TH001`、
  ForUpdate比較 `TH023`、未知ヘッド連鎖 `TH004` 等。
  未知ヘッドの単独文形（`Foo.Bar.AlignToGrid();`）は
  免除文形そのものなので `TH004` のまま。
- raw_pt 頭の文は、幾何メソッドを含む場合は上記判定に
  従う（従来は無条件に素通りし、unsafe時の Align比較・
  メンバー経由が受理されていた）。幾何メソッドを含ま
  ない raw_pt 文形の扱いは不変。
- 旧期待追随は1件のみ:
  test_compiler107_residual_b.py の `!Baseline.ShiftY;`
  を `TH004` から `TH027` へ。`!Baseline.AlignToGrid;`
  と同じ void幾何被演算子の式文であり、従来の `TH004`
  は免除漏れによる化けだった。期待緩和ではない。

## 正常入力バイト不変

是正前実測と一致（生成フォント全体 SHA-256 先頭16桁）:
align のみ `9d2643200f39f2b7`、H+Baseline
`a2a4f73a4b8842ee`、Shift追加 `fd99cf3e73a6047f`、
括弧セレクタ `9d2643200f39f2b7`、when腕 Shift
`3fd8f6b95c8d17da`、compute内 Shift
`780f94c93e23bcf0`、ConstrainTo `30801bf58948c3ca`、
別名経由 `9d2643200f39f2b7`。

## テスト

- 新規 `kit/patched/test_compiler117_residual_b.py`
  88/88 PASS。内訳: 受理是正26件（相手・演算子・
  レシーバ形・raw_pt形）、化け是正14件、既存振分け
  不変9件、文脈優先7件、既存エラー優先14件、
  バイト不変16件（ハッシュ照合込み）と正常文形2件。
- 関連回帰37スイート全 exit 0（UNINTEGRATED の FAIL
  表示は従来どおり）:
  test_compiler89〜116_residual_b.py 全28スイート
  （33/33、42/42、33/33、41/41、56/56、56/56、60/60、
  50/50、66/66、78/78、72/72、50/50、108/108、
  104/104、92/92、64/64、88/88、116/116、125/125、
  147/147、74/74、116/116、122/122、113/113、54/54、
  65/65、79/79、112/112）、test_geometry_typing.py
  51/51、test_fullpath.py 39/39、test_fullpath2.py
  50/50、test_fullpath3.py 43/43、test_k06_when.py
  71/71、test_k05_typecheck.py 154/154、
  test_fail7_f05.py 56/56、test_promotion_c05_f01.py
  123/123、test_promotion_d01.py 130/130。
  受け入れ31件には触れていないため合算・報告しない。
  統合回帰全体は統合担当の直列処理に委ねる。

## 変更ファイル

- `kit/patched/fullpath.py`（type_stage の TH027 免除の
  狭窄: 幾何呼出文形の判定と既記録診断の維持）
- `kit/patched/test_compiler117_residual_b.py`（新規）
- `kit/patched/test_compiler107_residual_b.py`
  （旧期待追随1件、TH004 -> TH027）
- `reports/compiler117-residual-b.md`（本報告）

ZIP・push は行っていない。

## 残FAIL

- void幾何呼出を被演算子とする式文の素通り受理
  （比較・算術・論理、raw_pt形含む）と、同じ根の
  void同士比較文形・Shift比較文形の `TH004` 化け、
  ConstrainTo比較文形の `TH005` 化け（生成あり）は
  本弾で閉じた。
- メンバー参照形 `Baseline.AlignToGrid().Foo;` の
  `TH027` とセレクタ `.Foo` の `TH014`、`fv().Foo;` の
  `TH004` の振分け、when腕 Shift連鎖の `TH001`、
  二重括弧形 `((Baseline.AlignToGrid()))` の `TH001`
  は、診断自体は出ており素通りではないため従来どおり
  残す（振分けの裁定は別途）。
- plain350/358 の文面重なり、3.1節・TH023 登録説明の
  文面整合、DEPTH証明の残り等、従来の残FAILは継続
  する。
- UNINTEGRATED 3件ほか既知残FAIL（K04 性能保証なし・
  他書体未測定・臨界集合完全性未証明、K05 注釈なし
  素通り・型証明不能 WS[]・tz_* 最終値・保持上限超過・
  必須テーブル内容の構造不正の残り、K06 総命令数上限、
  K08 義務矛盾不在未証明・未裁定層、semantic71 Lean
  未確認、CFF/TTC/可変フォント未対応、DSIG 暗号検証
  なし、Python 3.14 以降・fontTools 4.46 未満未検証）
  は継続する。
- GA・仕様凍結・完了宣言はしていない。rc64 凍結版と
  beta1 成果物は不変。serif系 TH067 は緩和していない。

## 統合担当への明記（仕様変更履歴117への追記文案）

> compiler117（系統B）: void幾何呼出を被演算子とする
> 式文の素通り受理と診断化けを是正した（compiler116
> 残FAILの void同士比較文形の実測で発見）。
> `Baseline.AlignToGrid() == fv();` が受理され生成
> バイトまで出ていた。AlignToGrid/Touch 先頭は相手が
> 呼出・cast で終わる比較・算術・論理式文を問わず
> 受理され、void同士比較文形と Shift系先頭の比較文形
> は `TH004`、ConstrainTo先頭は生成段の `TH005`
> （font_bytes 生成あり）に化けていた。type_stage の
> TH027 免除が「幾何メソッド名を含み `)` で終わる文」
> 全体に掛かっていたため、免除を幾何呼出で終わる
> 受信チェーンちょうどの文形に狭め、被演算子形を
> 既存 `TH027`（`Align == true;` 文形と一致、値文脈の
> 比較 `TH023` は不変）とした（新規診断コードなし、
> 文脈優先と既存エラー優先は文内の既記録診断で維持、
> メンバー参照形の振分けは従来どおり）。正常入力の
> 生成バイトは不変。旧期待追随は compiler107 テストの
> `!Baseline.ShiftY;` 1件（`TH004` -> `TH027`）のみ。
> メンバー参照形の振分け、plain350/358 の文面重なり
> 等は残FAILとして維持する。
