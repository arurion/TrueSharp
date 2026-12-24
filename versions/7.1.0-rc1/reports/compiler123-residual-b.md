# compiler123 残FAIL修正 系統B 報告

担当: compiler122残FAILの「メンバー参照形の振分け」
「未使用raw_pt束縛自体の権限要否」「plain350/358文面重なり」
のうち、メンバー参照形を選んで近傍実測した。編集は
kit/patched 配下と本報告のみ（modify系・仕様・STATUS・
統合報告・ga-leanに触れていない。仕様変更履歴は統合
担当、文案は末尾）。統合・push・ZIPなし。GA・凍結・
完了宣言はしていない。serif系 TH067 の緩和なし。
新規診断コードなし。正常入力の生成バイトは不変。

結論: メンバー参照形そのもの（`Baseline.AlignToGrid().Foo;`
`TH027` とセレクタ `.Foo` の `TH014`）は診断が出ていたが、
近傍の関数呼出結果への後置継続で素通り受理が見つかったため、
そちらを是正した。未使用 fn 本体の `fv().Foo;` 等と
スカラー結果への後置呼出・添字が受理され、裸の呼出と同一の
生成バイトが出ていたのを既存 `TH027` / `TH065` / `TH066`
とした（glyph では従来 `TH004` に化けていた形も同コードへ）。

## 仕様照合

- 5.1節: ExprStmt として合法なのは最上位のユーザー関数呼出と
  幾何副作用呼出のみ。副作用のない式文は
  `TH027: InvalidExpressionStatement`。void 呼出結果への
  メンバー参照文は括弧形 `(fv()).Foo;` と幾何 void の
  `Baseline.AlignToGrid().Foo;` が既に `TH027`。
- 5.5.3節: 呼び出し可能でない式への呼出適用は
  `TH065: NotCallable`。3.3節: `tape`（および `Contour`）
  以外への添字は `TH066: NotIndexable`。
- 3.3節: プリミティブ・非セレクタ型へのメンバーアクセスは
  `TH059`（`my_fn().Foo;` は従来どおり）、void の値使用は
  `TH104` / 条件 `TH107`（従来どおり）。

## 実測（是正前）

- 未使用 fn 本体（`fpgm { fn fv() { } fn g() { ... } }`、
  g 未呼出）: `fv().Foo;`・`fv().Foo();`・`fv().Foo.Bar;`・
  `fv().length;`・`fv()[0];`・`fv()();`・
  `fv().AlignToGrid;`（呼出なし）・if/while 本体内はすべて
  受理され、生成フォントは align のみと同一
  （968バイト、SHA-256先頭16桁 `9d2643200f39f2b7`）。
  同じ形は glyph/compute/prep で `TH004`、when腕で `TH014`、
  括弧形 `(fv()).Foo;` は fn でも `TH027`、g を呼ぶと
  `TH004` だった。glyph の `fv()().AlignToGrid();` は
  文脈によらず受理されていた。
- スカラー結果の後置: 未使用 fn 本体の `my_fn()();`・
  `my_fn()[0];`・`val x = my_fn()();`・`return my_fn()();`・
  引数 `fvi(my_fn()[0])`・`val x = 1();` / `1[0];` /
  `ppem();` / `(1)();` / `(my_fn())[0];` / `my_fn()() + 1;`
  も受理され同一バイト。glyph/compute/prep では `TH004`。
- 根は2つ。type_stage の式文検査が「関数名 + `(`」で始まる
  文を後続によらず合法な呼出文として免除し、`_infer` が
  void 結果へのメンバー/添字継続を診断なしに消費していた
  こと（文形は geometry_type_stage が診断する前提だったが、
  同段はグリフ本体しか走査しない）。もう1つは `_infer` の
  primary がスカラー結果への `(` / `[` 継続を消費せず、
  呼出側が残りを黙って落としていたこと。
- 既に正しかった形: `my_fn().Foo;` の `TH059`、void 値使用
  `TH104`・条件 `TH107`、幾何メソッド継続の `TH022`（fn）/
  `TH014`（glyph）、引数個数 `TH016`・名前 `TH010`、
  when腕 `TH014`、`Tokens.W()` 値の `TH104`、未使用
  raw_pt 束縛の受理（既存期待）。

## 是正内容

`kit/patched/fullpath.py` のみ（type_stage の式文検査と
`_infer` の primary）。

- void 関数呼出文に後置継続（`.member` / `[index]` /
  `(call)`）が続く場合は既存 `TH027` とする。継続内部で
  既に診断済み（幾何メソッド `TH022`/`TH014`、引数個数
  `TH016`、名前 `TH010`）の場合はそのコードを維持する。
  これにより glyph/compute/prep/for更新部の `fv().Foo;` も
  旧 `TH004` から括弧形・幾何 void と同じ `TH027` へ揃った。
- スカラー結果への呼出継続は `TH065`、添字継続は `TH066`
  とし、後続の後置連鎖まで消費する。`Tokens.W()` / `W[0]`
  の既存 `TH104` は維持する。
- 旧期待追随4件（是正対象そのもの、期待緩和ではない）:
  compiler105 の値文脈 `val y = 1[0].AlignToGrid();` と
  `val y = my_fn()[0].AlignToGrid();` を `TH004`→`TH066`、
  compiler106 の `fv().Foo();` と compiler117 の
  `fv().Foo;` を `TH004`→`TH027`。

## 正常入力バイト不変

是正前実測と一致（生成フォント全体 SHA-256 先頭16桁）:
alignのみ・未使用 fn `fv();`・fn `val x = my_fn();`
`9d2643200f39f2b7`、glyph `fv();` `fcb4f59c5cbc001d`、
glyph `my_fn();` `e32c8b0d6705e884`、tape要素
`2762bc70ffa2d294`、when腕 Shift `3fd8f6b95c8d17da`、
for更新部 `fv()` `22a7387adafcda99`。

## テスト

- 新規 `kit/patched/test_compiler123_residual_b.py`
  63/63 PASS。内訳: void後置継続の是正17件、スカラー
  後置呼出/添字の是正14件、既存エラー優先・文脈優先16件、
  バイト不変16件（ハッシュ照合込み）。
- 関連回帰44スイート全 exit 0（UNINTEGRATED の FAIL
  表示は従来どおり）:
  test_compiler89〜123_residual_b.py 全35スイート
  （33/33、42/42、33/33、41/41、56/56、56/56、60/60、
  50/50、66/66、78/78、72/72、50/50、108/108、
  104/104、92/92、64/64、88/88、116/116、125/125、
  147/147、74/74、116/116、122/122、113/113、54/54、
  65/65、79/79、112/112、88/88、54/54、56/56、53/53、
  64/64、46/46、63/63）、test_geometry_typing.py、
  test_fullpath.py、test_fullpath2.py、test_fullpath3.py、
  test_k06_when.py、test_k05_typecheck.py、
  test_fail7_f05.py、test_promotion_c05_f01.py、
  test_promotion_d01.py。
  受け入れ31件には触れていないため合算・報告しない。
  統合回帰全体は統合担当の直列処理に委ねる。

## 変更ファイル

- `kit/patched/fullpath.py`（type_stage: void 呼出文の
  後置継続 `TH027`、`_infer`: スカラー後置呼出 `TH065`・
  添字 `TH066`）
- `kit/patched/test_compiler123_residual_b.py`（新規）
- `kit/patched/test_compiler105_residual_b.py`、
  `test_compiler106_residual_b.py`、
  `test_compiler117_residual_b.py`（旧期待追随計4件）
- `reports/compiler123-residual-b.md`（本報告）

ZIP・push は行っていない。

## 残FAIL

- 関数呼出結果への後置継続の素通り（未使用 fn 本体の
  `fv().Foo;` 等、スカラー後置呼出・添字、glyph の
  `fv()().AlignToGrid();` 受理と `TH004` 化け）は本弾で
  閉じた。
- メンバー参照形 `Baseline.AlignToGrid().Foo;` の `TH027`
  とセレクタ `.Foo` の `TH014` の振分け自体、plain350/358
  の文面重なり、未使用 raw_pt 束縛自体の権限要否は、
  診断自体は出ている／既存期待どおりのため従来どおり残す
  （振分け・要否の裁定は別途）。
- 3.1節・TH023 登録説明の文面整合、DEPTH証明の残り等、
  従来の残FAILは継続する。
- UNINTEGRATED 3件ほか既知残FAIL（K04 性能保証なし・
  他書体未測定・臨界集合完全性未証明、K05 注釈なし
  素通り・型証明不能 WS[]・tz_* 最終値・保持上限超過・
  必須テーブル内容の構造不正の残り、K06 総命令数上限、
  K08 義務矛盾不在未証明（母集団定義感度・定義除外規約
  感度・may/should方向の規約）、semantic71 Lean 未確認、
  CFF/TTC/可変フォント未対応、DSIG 暗号検証なし、
  Python 3.14 以降・fontTools 4.46 未満未検証）は継続する。
- GA・仕様凍結・完了宣言はしていない。rc64 凍結版と
  beta1 成果物は不変。serif系 TH067 は緩和していない。

## 統合担当への明記（仕様変更履歴123への追記文案）

> compiler123（系統B）: 関数呼出結果への後置継続の素通り
> 受理を是正した（compiler122残FAILのメンバー参照形・
> 未使用raw_pt束縛・plain350/358 のうちメンバー参照形の
> 近傍実測で発見）。未使用 fn 本体の `fv().Foo;` /
> `fv()[0];` / `fv()();` 等と、スカラー結果への後置呼出・
> 添字（`val x = my_fn()();` / `my_fn()[0];` / `1();` 等）
> が受理され裸の呼出と同一バイトで生成されていた
> （glyph では `TH004` 化け、glyph の
> `fv()().AlignToGrid();` も受理）。type_stage の式文検査が
> 「関数名 + `(`」で始まる文を後続によらず免除し `_infer`
> が void 継続を無診断で消費していたこと（文形の診断先
> geometry_type_stage はグリフ本体しか走査しない）と、
> `_infer` がスカラー結果への `(` / `[` 継続を消費せず
> 残りを落としていたことが根。void 呼出文の後置継続を
> 括弧形・幾何 void と同じ既存 `TH027`（5.1節）、スカラー
> 後置呼出を `TH065`（5.5.3節）、添字を `TH066`（3.3節）
> とした（新規診断コードなし、幾何メソッド `TH022`/
> `TH014`・引数個数 `TH016`・名前 `TH010`・when腕
> `TH014`・`Tokens.W()` の `TH104` の優先は不変）。
> 正常入力の生成バイトは不変。旧期待追随は
> compiler105/106/117 の `TH004` 期待4件を
> `TH066` / `TH027` へ。メンバー参照形の振分け自体、
> plain350/358 の文面重なり、未使用raw_pt束縛自体の
> 権限要否等は残FAILとして維持する。
