# compiler124 残FAIL修正 系統B 報告

担当: compiler123残FAILの「メンバー参照形の振分け」
「plain350/358文面重なり」「未使用raw_pt束縛自体の権限要否」
のうち、メンバー参照形を選んで近傍実測した。編集は
kit/patched 配下と本報告のみ（modify系・仕様・STATUS・
統合報告・ga-leanに触れていない。仕様変更履歴は統合
担当、文案は末尾）。統合・push・ZIPなし。GA・凍結・
完了宣言はしていない。serif系 TH067 の緩和なし。
新規診断コードなし。正常入力の生成バイトは不変。

結論: メンバー参照形そのもの（`Baseline.AlignToGrid().Foo;`
`TH027` とセレクタ `.Foo` の `TH014`）は診断が出ていたが、
近傍の `Tokens.<name>` メンバー参照で素通り受理が見つかった
ため、そちらを是正した。未使用 fn 本体の値文脈で未宣言
トークン参照が受理され、宣言済みトークンへの呼出・添字も
未使用 fn 本体では受理・glyph では `TH004` 化けだったのを
既存 `TH005` / `TH065` / `TH066` とした。

## 仕様照合

- 3.2.2節・5.6.2節5項: `Tokens.ident` の未宣言・後方参照は
  `TH005: UndefinedToken`。5.2.1節: 宣言されていない
  トークンの参照は `TH005`。
- 5.2.1節: `Tokens.val_ident` は通常の式中では実行時
  `px` 型、`Tokens.const_ident` はその型のスカラー。
  5.5.3節: 呼び出し可能でない式への呼出適用は
  `TH065: NotCallable`。3.3節: `tape`（および `Contour`）
  以外への添字は `TH066: NotIndexable`。括弧形
  `(Tokens.W)()` / `(Tokens.W)[0]` は既に `TH065`/`TH066`。
- 文形 `Tokens.W();` / fn の `Tokens.zz;` の `TH027`、
  幾何連鎖文 `Tokens.zz.AlignToGrid();` の `TH014`（glyph）/
  `TH022`（fn・prep）/ `TH056`（compute）/ `TH032`（複合）、
  `Tokens.W.Foo` の `TH059` は既存優先として維持した。

## 実測（是正前）

- 未使用 fn 本体（`fpgm { fn g() { ... } }`、g 未呼出）:
  `val x = Tokens.zz;`・`val x: px = Tokens.zz;`・
  `val x = Tokens.zz + 1.px;`・引数 `f(Tokens.zz);`・
  `if (Tokens.zz > 0.px)`・`return Tokens.zz;`・
  `val x = Tokens.zz.Foo;` / `.Width` / `.AlignToGrid();`・
  `val x = Tokens.zz();` / `Tokens.zz[0];`・for 本体内は
  すべて受理され、生成フォントは align のみ／トークン宣言
  のみと同一（968バイト、SHA-256先頭16桁
  `9d2643200f39f2b7`／`7387261af72cc611`）。tokens
  ブロック自体が無い `val x = Tokens.W;` も受理。
  同じ形は glyph/prep/compute/トップレベル/呼出あり fn で
  `TH005` だった。
- 宣言済みトークン後置: 未使用 fn 本体の
  `val x = Tokens.W();`・`Tokens.W[0];`・`Tokens.C();`・
  `Tokens.C[0];`・`Tokens.W().Foo;` 等は受理され同一
  バイト。glyph では `TH004`（抽出）に化けていた。
  括弧形 `(Tokens.W)()` / `(Tokens.W)[0]` は fn・glyph
  とも `TH065` / `TH066`、`Tokens.W.Foo` は `TH059`。
- 根は `_infer` の primary 2箇所。`Tokens.<name>` が
  未宣言でも無診断で unknown を返し、`TH005` を出す段が
  未使用 fn 本体では走らなかったことと、compiler123 で
  入れたスカラー後置呼出/添字の `TH065`/`TH066` 判定から
  `Tokens` 始まりの primary が除外されていたこと
  （当時の注記は「既存 `TH104` を維持」だったが、正常な
  funits トークンでは glyph `TH004`・未使用 fn 受理が
  実測だった）。
- 既に正しかった形: 文形・幾何連鎖文の上記優先、
  `ConstrainTo(Tokens.zz)`・glyph の
  `val t: TokenRef = Tokens.zz;`・tokens 内前方/自己参照の
  `TH005`、`Tokens.W.Foo` の `TH059`、未使用 raw_pt
  束縛の受理（既存期待）。

## 是正内容

`kit/patched/fullpath.py` のみ（`_infer` の primary）。

- 未宣言 `Tokens.<name>` は既存 `TH005` を
  `Tokens` の位置で出す。名前解決フェーズのため、未使用
  fn 本体で型エラーや幾何文脈禁止と併存する場合は glyph
  側の既存挙動（`TH005` 優先）に揃う（是正前 fn の
  `val a: int = true; val x = Tokens.zz;` は `TH104`、
  幾何文併存は `TH022` だった）。
- スカラー後置呼出/添字判定の `Tokens` 除外を撤去し、
  宣言済みトークンへの呼出継続を `TH065`、添字継続を
  `TH066` とした（後続の後置連鎖まで消費、括弧形と一致）。
- 旧期待追随1件（是正対象そのもの、期待緩和ではない）:
  compiler109 の glyph `val x = Tokens.W[0];` を
  `TH004`→`TH066`。

## 正常入力バイト不変

是正前実測と一致（生成フォント全体 SHA-256 先頭16桁）:
alignのみ `9d2643200f39f2b7`、fn `val x: px = Tokens.W;`
`7387261af72cc611`、glyph 同 `774fb07c38fc507c`、
fn `val y = Tokens.C + 1;` `7387261af72cc611`、
呼出あり `return Tokens.W;` `9fbb1f847c8261c2`、
glyph `val t: TokenRef = Tokens.W;` `7387261af72cc611`。

## テスト

- 新規 `kit/patched/test_compiler124_residual_b.py`
  56/56 PASS。内訳: 未宣言トークンの是正16件、宣言済み
  トークン後置呼出/添字の是正12件、既存エラー優先・
  文脈優先16件、バイト不変12件（ハッシュ照合込み）。
- 関連回帰45スイート全 exit 0（UNINTEGRATED の FAIL
  表示は従来どおり）:
  test_compiler89〜124_residual_b.py 全36スイート
  （33/33、42/42、33/33、41/41、56/56、56/56、60/60、
  50/50、66/66、78/78、72/72、50/50、108/108、
  104/104、92/92、64/64、88/88、116/116、125/125、
  147/147、74/74、116/116、122/122、113/113、54/54、
  65/65、79/79、112/112、88/88、54/54、56/56、53/53、
  64/64、46/46、63/63、56/56）、test_geometry_typing.py、
  test_fullpath.py、test_fullpath2.py、test_fullpath3.py、
  test_k06_when.py、test_k05_typecheck.py、
  test_fail7_f05.py、test_promotion_c05_f01.py、
  test_promotion_d01.py。
  受け入れ31件には触れていないため合算・報告しない。
  統合回帰全体は統合担当の直列処理に委ねる。

## 変更ファイル

- `kit/patched/fullpath.py`（`_infer`: 未宣言
  `Tokens.<name>` の `TH005`、宣言済みトークン後置
  呼出 `TH065`・添字 `TH066`）
- `kit/patched/test_compiler124_residual_b.py`（新規）
- `kit/patched/test_compiler109_residual_b.py`
  （旧期待追随1件）
- `reports/compiler124-residual-b.md`（本報告）

ZIP・push は行っていない。

## 残FAIL

- `Tokens.<name>` メンバー参照の素通り（未使用 fn 本体の
  未宣言トークン受理、宣言済みトークン後置呼出/添字の
  受理と glyph `TH004` 化け）は本弾で閉じた。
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

## 統合担当への明記（仕様変更履歴124への追記文案）

> compiler124（系統B）: `Tokens.<name>` メンバー参照の
> 素通り受理を是正した（compiler123残FAILのメンバー参照形・
> plain350/358・未使用raw_pt束縛のうちメンバー参照形の
> 近傍実測で発見）。未使用 fn 本体の値文脈で未宣言トークン
> 参照（`val x = Tokens.zz;` / return / 引数 / 条件 /
> `.Foo` / `()` / `[0]` 等、tokens ブロック自体が無い
> 場合も含む）が受理され裸のグリフと同一バイトで生成
> されていた（glyph/prep/compute/トップレベル/呼出あり fn
> では `TH005`）。宣言済みトークンへの呼出・添字
> （`val x = Tokens.W();` / `Tokens.W[0];`）も未使用 fn
> 本体では受理され、glyph では抽出 `TH004` に化けていた
> （括弧形 `(Tokens.W)()` は既に `TH065`）。根は `_infer`
> の primary が未宣言 `Tokens.<name>` を無診断で unknown
> とし `TH005` を出す段が未使用 fn 本体で走らなかったこと
> と、スカラー後置呼出/添字判定から `Tokens` 始まりが
> 除外されていたこと。未宣言トークンを既存 `TH005`
> （3.2.2節・5.6.2節5項）、宣言済みトークン後置呼出を
> `TH065`（5.5.3節）、添字を `TH066`（3.3節）とした
> （新規診断コードなし、文形 `TH027`・幾何連鎖文
> `TH014`/`TH022`/`TH056`/`TH032`・`Tokens.W.Foo` の
> `TH059` の優先は不変）。正常入力の生成バイトは不変。
> 旧期待追随は compiler109 の `Tokens.W[0]` の `TH004`
> 期待1件を `TH066` へ。メンバー参照形の振分け自体、
> plain350/358 の文面重なり、未使用raw_pt束縛自体の
> 権限要否等は残FAILとして維持する。
