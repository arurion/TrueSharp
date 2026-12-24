# compiler126 残FAIL修正 系統B 報告

担当: compiler125残FAILの「定数文脈のスカラー後置形の
`TH001`/`TH044` 化け」を是正した。編集は kit/patched
配下と本報告のみ（modify系・仕様・STATUS・統合報告・
ga-leanに触れていない。仕様変更履歴は統合担当、文案は
末尾）。統合・push・ZIPなし。GA・凍結・完了宣言は
していない。serif系 TH067 の緩和なし。新規診断コード
なし。正常入力の生成バイトは不変。

結論: 定数文脈（tape長・tokens・metrics・kerning・
compose・stab右辺/default/interval・when変位・
Contour[]・raw_pt）でスカラー後置形
（`Tokens.W();`・`1.Foo;`・`arr.length.Foo;`・
`1[0];` 等）が `TH001`、tape長では `TH044` に化けて
いたのを、値文脈と同じ既存 `TH065`（呼出）／
`TH059`（メンバー）／`TH066`（添字）とした。
tape長の `(e)();`（`TH044`）も括弧なし `e();` と
同じ `TH065` とした。

## 仕様照合

- 5.5.3節: 呼び出し可能でない式への呼出適用は
  `TH065: NotCallable`。
- 3.3節・2.6.1節: プリミティブ型へのメンバーアクセスは
  `TH059: UndefinedMember`（`10.foo`・`10.px.foo` の表
  と一致）、tape/Contour 以外への添字は
  `TH066: NotIndexable`。
- 3.4.3節: 式内部エラーは定数性違反 `TH044`/`TH041`
  に優先する。
- 括弧付き幾何/TokenRef 別名の後置継続は compiler125 の
  値文脈分類（呼出 `TH065`・添字 `TH066`・不適合
  メンバー `TH014`・正当なメンバー連鎖はハンドル型）に
  寄せ、幾何メソッド呼出は括弧なし形
  `e.AlignToGrid()` と同じ動的 void 形（tape長
  `TH044`）とした。void 関数結果への後置継続は
  void 値使用 `TH104`。
- 裸 cast 後置形（`cast<int>(1).Foo;`）の構文 `TH001`、
  直接セレクタ `TH022`、未知名前 `TH010`/`TH057`、
  未知トークン `TH005` の優先は不変とした。

## 実測（是正前）

- 11定数文脈（tape長・tokens const・metrics・
  kerning・compose・stab右辺・stab default・
  stab interval・when変位・Contour[]・raw_pt）で
  `Tokens.W()`・`Tokens.C()`・`1()`・`(1)()`・
  `true()`・`1.px()`・`ppem()`・`(Tokens.W)()`・
  `(1+2)()`・`f()()`・`arr.length()`・`arr[0]()` は
  呼出形、`1.Foo`・`Tokens.W.Foo`・`Tokens.C.Foo`・
  `1.px.Foo`・`ppem.Foo`・`(1).Foo`・`0x10.Foo`・
  `f().Foo`・`arr.length.Foo`・`arr[0].Foo` は
  メンバー形、`1[0]`・`Tokens.W[0]`・`f()[0]`・
  `arr[0][0]` は添字形で、いずれも tape長では
  `TH044`、他の文脈では `TH001` だった（arr が
  見えない metrics/kerning/compose の arr 形は
  名前解決 `TH010` で不変）。値文脈ではそれぞれ
  `TH065`/`TH059`/`TH066`。
- 演算子・引数・cast 内でも化けていた:
  tape長の `1 + Tokens.W()` は `TH104`、
  `Tokens.W() == 1` は `TH044`、`!Tokens.W()` は
  `TH024`、`cast<int>(1.Foo)` は `TH044`（値文脈は
  いずれも `TH065`/`TH059`）。
- 括弧付き幾何別名も同型: tape長の `(e)()`・
  `(vp)()`・`(t)()`・`(e).Foo`・`(vp).Width`・
  `(vp).Outer.Foo`・`(vp).Outer[0]` は `TH044`、
  when変位・stab右辺では `TH001`。正当な
  `(vp).Outer` も when変位・stab右辺の cast 内で
  `TH001`（括弧なし `vp.Outer` は `TH104`、tape長は
  両形とも `TH044`）。void 結果 `fv()()`・
  `fv().Foo` は tokens で `TH001`、tape長で `TH044`
  （値文脈は `TH104`）。
- 根は `_const_eval` の primary。スカラー結果への
  後置継続（`(` / `.` / `[`）を消費せず返していた
  ため残りトークンが `TH001` になり、tape長では
  `TH001` を転送しない `_tape_validate` が定数性
  違反 `TH044` へ落としていた。
- 既に正しかった形: 括弧なし `e();`・`xi();` の
  `TH065`、`arr.Foo` の `TH059`、未知名前
  `Tokens.W(zz)` の `TH010`、未知トークン
  `Tokens.ZZ()` の `TH005`、裸 cast 後置形の
  `TH001`、直接セレクタ `Baseline()` の `TH022`、
  動的な `f()`・`fv()` 自体の tape長 `TH044`。

## 是正内容

`kit/patched/fullpath.py` のみ（`_const_eval` の
primary を包む後置継続の分類）。

- スカラー結果（リテラル・単位・bool・ppem・
  `Tokens.<name>`・`arr.length`・tape要素・スカラー
  関数結果・括弧付きスカラー）への後置継続を、
  呼出 `TH065`・添字 `TH066`・メンバー `TH059` と
  する。
- 括弧付き幾何/TokenRef 別名への後置継続を、呼出
  `TH065`・添字 `TH066`・正当なメンバー連鎖は動的
  ハンドル型・幾何メソッド呼出は括弧なし形と同じ
  動的 void 形（引数内部エラーは評価する）・
  不適合/中間/幅メンバー `TH014` とする。後続の
  後置連鎖（`(vp).Outer[0]` 等）まで分類する。
- void 関数結果への後置継続を `TH104` とする。
- 裸 cast 始まり・未知型の primary は従来どおり
  （`TH001`・既存診断のまま）。
- 旧期待追随1件: `test_compiler125_residual_b.py` の
  tape長 `(e)();` の `TH044` 期待を `TH065` へ
  （是正対象そのもの、期待緩和ではない。同
  スイート63/63）。

## 正常入力バイト不変

是正前実測と一致（生成フォント全体 SHA-256 先頭16桁）:
alignのみ `9d2643200f39f2b7`、tokens
`7387261af72cc611`、tape arr.length
`062a72810913a8ba`、kerning `a6c3436ab8d8e230`、
compose `29ca1623ec59c1df`、when `d3feb4aa43f01a0f`、
stab `9214d6cd9452e642`、`(vp).Outer` 束縛
`7387261af72cc611`、cast `4e0a3d52853e736e`。

## テスト

- 新規 `kit/patched/test_compiler126_residual_b.py`
  333/333 PASS。内訳: 11定数文脈×スカラー後置形
  271件、括弧付き幾何別名・void 結果の後置継続
  16件、括弧なし形との一致6件、演算子・引数・cast
  内の優先6件、既存エラー優先・残FAIL境界15件、
  値文脈 `(vp).Outer[0];` 受理維持1件、バイト不変
  18件（ハッシュ照合込み）。
- 関連回帰47スイート全 exit 0（UNINTEGRATED の FAIL
  表示は従来どおり）:
  test_compiler89〜125_residual_b.py 全37スイート
  （33/33、42/42、33/33、41/41、56/56、56/56、
  60/60、50/50、66/66、78/78、72/72、50/50、
  108/108、104/104、92/92、64/64、88/88、116/116、
  125/125、147/147、74/74、116/116、122/122、
  113/113、54/54、65/65、79/79、112/112、88/88、
  54/54、56/56、53/53、64/64、46/46、63/63、56/56、
  63/63）、test_fullpath.py、test_fullpath2.py、
  test_fullpath3.py、test_geometry_typing.py、
  test_k06_when.py、test_k05_typecheck.py、
  test_fail7_f05.py（56/56）、
  test_promotion_c05_f01.py、test_promotion_d01.py、
  test_e10_th074.py（4/4）。
  受け入れ31件には触れていないため合算・報告しない。
  統合回帰全体は統合担当の直列処理に委ねる。

## 変更ファイル

- `kit/patched/fullpath.py`（`_const_eval`: primary
  後置継続の消費と `TH065`/`TH059`/`TH066`/`TH014`/
  `TH104` 分類）
- `kit/patched/test_compiler126_residual_b.py`（新規）
- `kit/patched/test_compiler125_residual_b.py`
  （旧期待追随1件: tape長 `(e)();` `TH044`→`TH065`）
- `reports/compiler126-residual-b.md`（本報告）

ZIP・push は行っていない。

## 残FAIL

- 定数文脈のスカラー後置形の `TH001`/`TH044` 化けと
  tape長 `(e)();` の `TH044` は本弾で閉じた。
- 括弧なし幾何メンバー呼出形の定数文脈化けは残す:
  tape長の `e.Foo()`・`vp.Outer()`・
  `e.AlignToGrid().Foo` は `TH044`（値文脈は
  `TH014`/`TH014`/`TH104`）。幾何メソッド呼出結果の
  void 型付け（`cast<int>(e.AlignToGrid())` の
  tape長 `TH044`、値文脈 `TH104`）も同族で残す。
- 未知名前の括弧形 `(zz)();`・`(zz).Foo;` の
  when変位 `TH001`（値文脈は `TH010`）は残す。
- 近傍実測で見つけた値文脈の素通りは残す:
  `val x = (vp).Outer[0];` が受理され別名宣言のみと
  同一バイトで生成される（括弧なし `vp.Outer[0];`
  は `TH066`、定数文脈では本弾で `TH066`）。
  `_infer` 側の正当メンバー連鎖後の添字継続が
  未消費のためで、別途是正が必要。
- メンバー参照形 `Baseline.AlignToGrid().Foo;` の
  `TH027` とセレクタ `.Foo` の `TH014` の振分け自体、
  plain350/358 の文面重なり、未使用 raw_pt 束縛
  自体の権限要否は、診断自体は出ている／既存期待
  どおりのため従来どおり残す（振分け・要否の裁定は
  別途）。
- 3.1節・TH023 登録説明の文面整合、DEPTH証明の
  残り等、従来の残FAILは継続する。
- UNINTEGRATED 3件ほか既知残FAIL（K04 性能保証なし・
  他書体未測定・臨界集合完全性未証明、K05 注釈なし
  素通り・型証明不能 WS[]・tz_* 最終値・保持上限
  超過・必須テーブル内容の構造不正の残り、K06 総
  命令数上限、K08 義務矛盾不在未証明（母集団定義
  感度・定義除外規約感度・may/should方向の規約）、
  semantic71 Lean 未確認、CFF/TTC/可変フォント
  未対応、DSIG 暗号検証なし、Python 3.14 以降・
  fontTools 4.46 未満未検証）は継続する。
- GA・仕様凍結・完了宣言はしていない。rc64 凍結版と
  beta1 成果物は不変。serif系 TH067 は緩和して
  いない。

## 統合担当への明記（仕様変更履歴126への追記文案）

> compiler126（系統B）: 定数文脈のスカラー後置形の
> 診断化けを是正した（compiler125残FAIL）。tape長・
> tokens・metrics・kerning・compose・stab右辺等・
> when変位・Contour[]・raw_pt で `Tokens.W();` /
> `1.Foo;` / `arr.length.Foo;` / `1[0];` 等が
> `TH001`、tape長では `TH044` に化け、tape長の
> `(e)();` も `TH044` だった（値文脈は呼出 `TH065`・
> メンバー `TH059`・添字 `TH066`、括弧なし `e();`
> は `TH065`）。根は `_const_eval` の primary が
> スカラー結果への後置継続を消費せず返し、残りが
> `TH001` になって tape長では定数性違反へ落ちて
> いたこと。primary を包んで後置継続を分類し、
> スカラーを既存 `TH065`（5.5.3節）/`TH059`
> （3.3節・2.6.1節）/`TH066`（3.3節）、括弧付き
> 幾何/TokenRef 別名を呼出 `TH065`・添字 `TH066`・
> 正当なメンバー連鎖は動的ハンドル・幾何メソッド
> 呼出は括弧なし形と同じ動的 void 形・不適合
> メンバー `TH014`、void 関数結果への継続を
> `TH104` とした（新規診断コードなし、式内部
> エラーの定数性優先 3.4.3節、裸 cast 後置形の
> `TH001`・直接セレクタ `TH022`・未知名前
> `TH010`/`TH057`・未知トークン `TH005` の優先は
> 不変）。正常入力の生成バイトは不変。旧期待追随は
> compiler125 の tape長 `(e)();` `TH044`→`TH065`
> の1件のみ。括弧なし幾何メンバー呼出形の定数文脈
> `TH044`、未知名前括弧形の when変位 `TH001`、
> 値文脈 `(vp).Outer[0];` の素通り受理、メンバー
> 参照形の振分け自体、plain350/358 の文面重なり、
> 未使用raw_pt束縛自体の権限要否等は残FAILとして
> 維持する。
