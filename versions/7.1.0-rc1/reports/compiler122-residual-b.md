# compiler122 残FAIL修正 系統B 報告

担当: compiler121残FAILの「メンバー参照形の診断振分け」
「when腕Shift連鎖呼出TH001」「plain350/358文面重なり」
「未使用raw_pt束縛自体の権限要否」のうち、
when腕Shift連鎖呼出の診断化けを選んで是正した。編集は
kit/patched 配下と本報告のみ（modify系・仕様・STATUS・
統合報告・ga-leanに触れていない。仕様変更履歴は統合
担当、文案は末尾）。統合・push・ZIPなし。GA・凍結・
完了宣言はしていない。serif系 TH067 の緩和なし。
新規診断コードなし。正常入力の生成バイトは不変。

結論: 近傍実測（メンバー継続・括弧・raw_pt別名の
スコープ漏れ・引数経由・for条件等）では素通り受理は
見つからなかったが、when腕
`VerticalPair.Leftmost.Inner.ShiftX(0.5.px).ShiftX(0.5.px);`
の `TH001` 化け自体を既存 `TH014` へ是正した。

## 仕様照合

- 4.4節: `WhenAction ::= PostfixExpr | "{" { PostfixExpr
  ";" } "}"`。連鎖呼出は構文上正しい PostfixExpr で、
  構文エラー `TH001` ではない。
- 3.1節・3.6節: 幾何操作メソッドの結果は内部無値
  `void` で、その結果へのさらなる呼出は不適合メソッド
  `TH014: InapplicableSelectorMethod`（compiler116で
  compute/グリフ直下の連鎖は `TH014` に是正済み）。
- 5.4節: 合法配置された WhenAction 内の幾何変位以外の
  操作は `TH014`（配置違反は `TH022`＞`TH032`＞
  `TH056` が先行、6.3節）。

## 実測（是正前）

- when腕 Shift連鎖（セミコロン/カンマ終端・ブロック腕・
  括弧/二重括弧レシーバ・`.Foo()`/`.Foo.Bar()`/Align
  継続・添字呼出継続・三連鎖・空白入り）はすべて
  `TH001`。同じ連鎖は compute/グリフ直下で `TH014`、
  メンバー継続 `.Foo;` は when腕でも `TH014`、
  Align/Touch 先頭連鎖も when腕で `TH014` だった。
  all_diagnostics には幾何型段階の `TH014` が既にあり、
  字句段階扱いの `TH001` が優先して覆っていた。
- 根は cast_stage の when変位検査が使う `_GEO_RE` の
  arg 捕捉が文末 `);` に錨止めされ、連鎖継続
  `).ShiftX(0.5.px` まで第一呼出の引数に飲み込んで
  変位検査（`_when_disp`）が `TH001` を出していたこと。
- 既に正しかった形: メンバー継続 `TH014`、裸の `()`
  継続・引数個数違い・演算子継続の `TH001`、単独変位の
  動的引数 `TH044`・型違い `TH104`・未知名前 `TH010`、
  compute内when配置 `TH056`、複合 `TH032`、raw_pt連鎖
  権限なしの `TH007`（グリフ/computeと同型）。

## 是正内容

`kit/patched/fullpath.py` のみ（cast_stage の
when変位検査）。

- 後置継続（`.Method(...)` / `[..]`、括弧レシーバの
  閉じ括弧越し含む）が続く場合は、第一呼出の括弧釣合
  の取れた引数だけを変位検査する。文字列内の括弧は
  数えない。
- これにより連鎖呼出は幾何型段階の既存 `TH014` が
  表に出る。第一引数の動的 `TH044`・型 `TH104`・
  未知名前 `TH010`（第一・第二引数とも）の優先は不変。
- 裸の `()` 継続・引数個数違い・演算子継続の `TH001`、
  配置 `TH056`・複合 `TH032`、raw_pt連鎖の `TH007`
  （権限なし）/ `TH014`（`unsafe(RawPoints)` 付き）は
  不変。
- 旧期待追随: compiler116/118/119/120/121 の
  when連鎖 `TH001` 期待6件を `TH014` へ追随した
  （本是正対象そのもの。期待緩和ではない）。

## 正常入力バイト不変

是正前実測と一致（生成フォント全体 SHA-256 先頭16桁）:
alignのみ `9d2643200f39f2b7`、when腕 Shift
`3fd8f6b95c8d17da`（カンマ終端・括弧レシーバ・
括弧引数・式引数も同値）、whenブロック二変位
`8ca282765754b98b`、compute Shift `9d79eb94a82c7fbf`、
unsafe(RawPoints) when raw変位 `cdc91044750c29d3`。

## テスト

- 新規 `kit/patched/test_compiler122_residual_b.py`
  46/46 PASS。内訳: 診断是正12件、既存エラー優先・
  文脈優先16件、バイト不変18件（ハッシュ照合込み）。
- 関連回帰42スイート全 exit 0（UNINTEGRATED の FAIL
  表示は従来どおり）:
  test_compiler89〜121_residual_b.py 全33スイート
  （33/33、42/42、33/33、41/41、56/56、56/56、60/60、
  50/50、66/66、78/78、72/72、50/50、108/108、
  104/104、92/92、64/64、88/88、116/116、125/125、
  147/147、74/74、116/116、122/122、113/113、54/54、
  65/65、79/79、112/112、88/88、54/54、56/56、53/53、
  64/64）、test_geometry_typing.py、test_fullpath.py、
  test_fullpath2.py、test_fullpath3.py、test_k06_when.py、
  test_k05_typecheck.py、test_fail7_f05.py、
  test_promotion_c05_f01.py、test_promotion_d01.py。
  受け入れ31件には触れていないため合算・報告しない。
  統合回帰全体は統合担当の直列処理に委ねる。

## 変更ファイル

- `kit/patched/fullpath.py`（cast_stage: when変位検査で
  連鎖継続を切り離し第一引数だけを検査）
- `kit/patched/test_compiler122_residual_b.py`（新規）
- `kit/patched/test_compiler116_residual_b.py`、
  `test_compiler118_residual_b.py`、
  `test_compiler119_residual_b.py`、
  `test_compiler120_residual_b.py`、
  `test_compiler121_residual_b.py`（when連鎖期待
  `TH001`→`TH014`、計6件）
- `reports/compiler122-residual-b.md`（本報告）

ZIP・push は行っていない。

## 残FAIL

- when腕Shift連鎖呼出の `TH001` 化けは本弾で閉じた
  （`TH014`、raw_pt連鎖の権限なしは従来どおり
  `TH007`）。
- メンバー参照形 `Baseline.AlignToGrid().Foo;` の
  `TH027` とセレクタ `.Foo` の `TH014` の振分け、
  plain350/358 の文面重なり、未使用 raw_pt 束縛自体の
  権限要否は、診断自体は出ており素通りではないため
  従来どおり残す（振分け・要否の裁定は別途）。
- 3.1節・TH023 登録説明の文面整合、DEPTH証明の残り等、
  従来の残FAILは継続する。
- UNINTEGRATED 3件ほか既知残FAIL（K04 性能保証なし・
  他書体未測定・臨界集合完全性未証明、K05 注釈なし
  素通り・型証明不能 WS[]・tz_* 最終値・保持上限超過・
  必須テーブル内容の構造不正の残り、K06 総命令数上限、
  K08 義務矛盾不在未証明・判定不能6件・分類境界統一
  未了、semantic71 Lean 未確認、CFF/TTC/可変フォント
  未対応、DSIG 暗号検証なし、Python 3.14 以降・
  fontTools 4.46 未満未検証）は継続する。
- GA・仕様凍結・完了宣言はしていない。rc64 凍結版と
  beta1 成果物は不変。serif系 TH067 は緩和していない。

## 統合担当への明記（仕様変更履歴122への追記文案）

> compiler122（系統B）: when腕Shift連鎖呼出の
> `TH001` 化けを是正した（compiler121残FAILの
> メンバー参照形・when腕Shift連鎖・plain350/358・
> 未使用raw_pt束縛のうち when腕Shift連鎖を選択）。
> when腕 `VerticalPair.Leftmost.Inner.ShiftX(0.5.px)
> .ShiftX(0.5.px);` は `TH001` だったが、WhenAction は
> PostfixExpr で連鎖呼出は構文上正しく、幾何操作結果
> （void）への継続呼出は compute/グリフ直下と同じ
> `TH014` が正しい。cast_stage の when変位検査が使う
> `_GEO_RE` の arg 捕捉が文末 `);` に錨止めされ連鎖
> 継続まで引数に飲み込み、変位検査の `TH001` が幾何型
> 段階の `TH014` を覆っていた。後置継続が続く場合は
> 第一呼出の括弧釣合の取れた引数だけを変位検査する
> ようにし、既存 `TH014` とした（新規診断コードなし、
> 第一引数の `TH044`/`TH104`・名前 `TH010`・配置
> `TH056`・複合 `TH032`・raw_pt連鎖の `TH007` の優先は
> 不変、裸の `()` 継続・引数個数違いの `TH001` も不変）。
> 正常入力の生成バイトは不変。旧期待追随は
> compiler116/118/119/120/121 の when連鎖 `TH001`
> 期待6件を `TH014` へ。メンバー参照形の振分け、
> plain350/358 の文面重なり、未使用raw_pt束縛自体の
> 権限要否等は残FAILとして維持する。
