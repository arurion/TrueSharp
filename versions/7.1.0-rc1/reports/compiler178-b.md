# compiler178 系統B: F3境界確定と診断化け是正

正式完成Track第1段階。根拠は
`docs/formal-completion-decisions.md` F3節、
`reports/compiler177-c.md`（台帳21件・公開経路11件・
診断化け4件 P6〜P9）、`docs/formal-completion-criteria.md`
修正条項9。版番号は 7.1.0-beta2 のまま、新機能追加なし、
正式完成宣言はしていない。診断コードIDの意味は変えていない。
同期・commit・push は統合担当が行うため本系統ではしていない。
TH050／TH068／床除算には触れていない。

## 結論

- P6・P7（診断化け）はコードで是正し、定数文脈でも
  値文脈と同じ診断コードになることを実測・テストで固定した。
- P8（振分け）・P9（形作り境界）は現行の文脈差・境界を
  規範として確定し、仕様・LIMITATIONS・CLIリファレンスに
  明記してテストで固定した（挙動変更なし）。
- 境界確定（asm unsafe境界、未使用 raw_pt、strict_types
  既定化なし、直接Program APIは内部APIで信頼境界外）を
  README・LIMITATIONS・仕様で一致させた。
- 必須3用途の代表例は CLI で全て exit 0・生成あり
  （受け入れ31件の分母には混ぜていない）。
- 固定コーパス（差分・変異ファズ）は本弾では構築して
  いない（次弾）。F3ゲートは未了である。

## 是正4件の内容と実測

実測は `fullpath.compile_source`（ソース経路）と CLI
（P9・必須3用途）。定数文脈は tape長・when変位・stab右辺・
Contour[]・raw_pt の5文脈＋値文脈で確認した。

### P6 括弧なし幾何メンバー呼出形の定数文脈化け（コード是正）

是正前: tape長等の `e.Foo()`・`vp.Outer()` が `TH044`
（値文脈 `TH014`）、`cast<int>(e.AlignToGrid())` が
`TH044`、`e.AlignToGrid().Foo` が tape長 `TH044`・
when/stab/Contour/raw_pt `TH001`（値文脈はいずれも
`TH104`）。

根: `kit/patched/fullpath.py` の `_const_eval` が、
括弧なし幾何メンバー呼出を未知型の動的値として返し、
括弧付き幾何メソッド呼出も未知型にしていたため、
不適合メンバーが定数性違反へ、void 使用が定数性違反／
残りトークンの `TH001` へ化けていた。

是正: ヘッドが幾何／TokenRef 別名に解決する場合、
不適合メンバー・不適合なレシーバ／メソッド対
（`e.Foo()`、`vp.Outer()`、`vp.Width()`、
`vp.Foo.AlignToGrid()`、`t.AlignToGrid()`、
`vp.ShiftX(1.px)`、`e.ConstrainTo(Tokens.W)` 等）を
既存 `TH014` とし、正当な幾何メソッド呼出を void 型付け
した。これにより cast・演算子・引数・後置継続での
void 使用は void 関数結果と同じ `TH104`（比較 `TH023`、
単項 `TH024`）となり、式内部エラーが定数性違反に優先する
（仕様3.4.3節）。裸の正当な呼出自体は動的式のままで、
tape長等では従来どおり `TH044`、文としては合法である。
括弧付き形（`(e).Foo()`、`(e).AlignToGrid().Foo` 等）も
同じ分類にした。引数内部エラー（`e.Foo(zz)` の `TH010`）
の優先は不変。未知ヘッド（`zz.Foo()` の `TH010`）も不変。

是正後実測: 上記全形が5定数文脈＋値文脈で同一コード
（`TH014`／`TH104`）。正常入力バイト不変は align
`9d2643200f39f2b7`、tokens `7387261af72cc611`
（SHA-256先頭16桁、compiler126実測と一致）で確認した。

### P7 未知名前の括弧形の TH001 化け（コード是正）

是正前: when変位・stab右辺・Contour[]・raw_pt の
`cast<px>((zz)())`・`(zz).Foo` が `TH001`
（値文脈・tape長は `TH010`）。

是正: `_const_eval` で、括弧付き未知名前への後置継続を
既存 `TH010`（未定義名前）とした。`TH010` の転送を
tape長検証と定数式チェックへ追加した。

是正後実測: `(zz)()`・`(zz).Foo`・`((zz))()`・
`(zz).Foo()`・`(zz.Foo)()`・`(zz[0])()` が全6文脈で
`TH010`。境界不変: `zz()` は `TH057`、`zz.Foo`／
`zz.Foo()` は `TH010`、`(xi)()`・`(e)()`・`(vp)()` は
`TH065`。

### P8 メンバー参照形の振分け（規範化、挙動変更なし）

`Baseline.AlignToGrid().Foo;` は void 幾何呼出結果への
メンバー参照文であり合法な式文でないため `TH027`、
`VerticalPair.Leftmost.Foo;` はセレクタ上の未知メンバー
として `TH014`、という文脈差を規範として確定した
（値文脈では前者 `TH104`、後者 `TH014`。仕様5.1節・
3.9節、LIMITATIONS）。統一はしない。診断はいずれも
出ており素通りではない。

### P9 設定 format の形作り境界（規範化、挙動変更なし）

設定 `format` がエラー報告の形を決めるのは宣言自体が
一意に確定する場合（TOMLとして解析できトップレベル値が
ちょうど `"text"`／`"json"`）だけとし、重複キー等の
構文エラーで宣言が確定しない場合は推測で JSON 化せず
テキストエラー（終了コード2）とする現行を規範として
確定した（`docs/cli-reference.md`、LIMITATIONS）。

CLI実測: 重複キー `format = "json"` ×2 はテキスト
exit 2（標準出力なし）、宣言確定＋未知キーは JSON
exit 2、正常 `format = "json"` は JSON exit 0、
重複キーでも CLI `--format json` 指定時は JSON exit 2。

## 境界文書の変更箇所

- `README.md` 公開API段落: 直接Program APIは信頼境界外、
  `strict_types` は明示オプトインで既定化しない、ソース内
  asm の単位型・型証明不能 `WS[]` は unsafe境界で型保証
  対象外（生成時ガード・既知禁止 `TH116` 維持）、
  `compute` 内未使用 `raw_pt` 束縛は変位時に `TH007`。
- `LIMITATIONS.md` 型検査（K05）節: 境界確定と
  振分け・形作り境界の確定を明記し、是正済みの化けを
  既知残形から外した。残形は 3.1節・TH023 文面整合と
  plain350／358 裁定のみとした。
- `spec/truesharp-spec-7.1.0-rc1-draft.md`:
  3.9節末尾に境界確定と P6〜P8 の診断割当、5.1節に
  P8 の文脈差、5.7.6.4節末尾に直接Program APIの
  信頼境界外と `strict_types` 既定化なしを追記した。
- `docs/cli-reference.md` トップレベル項目の後に
  P9 の形作り境界と優先順位（CLI ＞ 設定 ＞ 既定）を追記した。

境界の現行挙動もテストで固定した: 未知スロット `WS[]` と
GPV由来 `WS[]` はガード付き受理、既知禁止スロットは
`TH116`、`compute` 内未使用 `raw_pt` 束縛は受理・変位は
`TH007`、グリフ直下束縛は従来規則どおり `TH007`、
unsafe 付き変位は受理、ソース単位不一致は `TH104`。

## 必須3用途の確認結果

CLI（`--no-config`、受け入れ31件とは別に数える）:

- 必須1（チューリング完全で遊ぶ）: `examples/turing-sieve.trs`、
  `examples/compute.trs` とも exit 0・生成あり。
- 必須2（ヒンティングを楽にする）: `examples/hint-ppem.tsharp`
  （`--outline-json examples/outline-H.json`）exit 0・生成あり。
- 必須3（既存フォントを改造する）:
  `examples/modify-capitals.tsharp` を DejaVuSans.ttf へ
  Modify し exit 0・生成あり。
- 参考: `examples/hello.tsharp` exit 0・生成あり。

fail-closed化・是正で必須3用途を壊していないことを
上記範囲で確認した。全例の網羅確認ではない。

## テスト件数

- 新規 `test_compiler178_f3_b.py`: 250/250 PASS
  （P6 括弧なし・括弧付き×6文脈、正例、引数優先、
  P7×6文脈と境界、P8、境界挙動、バイト不変、P9 CLI、
  必須3用途、文書一致、版番号）。
- 既存関連: `kit/patched/test_compiler89〜127_residual_b.py`
  全39スイート全件 PASS（各スイートの全件数と一致。
  compiler126 は旧期待追随4件を是正後のコードへ更新済み）。
- `kit/patched/test_geometry_typing.py` 51/51、
  `test_k05_typecheck.py` 154/154、`test_k06_when.py` 71/71、
  `test_compiler177_docs_d.py` 47/47、いずれも exit 0。
- CLI系関連: `test_cli.py` 60/60、
  `test_compiler124_residual_c.py` 45/45、
  `test_compiler125_residual_c.py` 49/49、
  `test_compiler126_residual_c.py` 22/22、いずれも exit 0。

旧期待追随は `kit/patched/test_compiler126_residual_b.py`
の残FAIL固定4件（tape長 `e.Foo()`・`vp.Outer()`・
`e.AlignToGrid().Foo`、when `(zz)()`）を是正後の
`TH014`／`TH014`／`TH104`／`TH010` へ更新したもののみで、
期待緩和ではない。

## 編集ファイル一覧

- `kit/patched/fullpath.py`（`_const_eval` の幾何メンバー
  呼出分類・void型付け・括弧付き未知名前 `TH010`、
  `TH010` 転送2箇所。共有ファイルのため局所編集のみ。
  並行する他系統の編集とは別箇所）
- `kit/patched/test_compiler126_residual_b.py`（旧期待追随4件）
- `test_compiler178_f3_b.py`（新規）
- `README.md`（公開API段落）
- `LIMITATIONS.md`（K05節）
- `spec/truesharp-spec-7.1.0-rc1-draft.md`（3.9節・5.1節・
  5.7.6.4節への追記）
- `docs/cli-reference.md`（format形作り境界）
- `reports/compiler178-b.md`（本報告）

統合報告・スナップショット・決定記録は編集していない。

## F3ゲートの進捗と残り

- 公開経路11件のうち、診断化け・振分け・形作り境界4件
  （P6〜P9）は本弾で是正／規範化した。unsafe境界2件
  （P2・P3）と未使用 `raw_pt`（P5）は境界確定を文書化した。
  直接Program API（I1〜I10）は内部API・信頼境界外として
  文書で確定し、`strict_types` は既定化しない。
- 残り: 固定差分・変異ファズコーパス（P1、compiler177-c案
  3,752件）は本弾では構築しておらず未実施である。
  したがって F3ゲートは閉じていない。網羅性は未証明のまま
  であり、主張は代表形実測の範囲に限る。
- コーパスでの再発検出の評価: P6・P7 は、差分コーパスA
  （後置継続）の一次式に幾何別名・未知名前の括弧形を含め、
  文脈に tape長・when変位・stab を含めれば対象形に入る。
  ただし受理／拒否だけの判定では化けの再発
  （`TH044`／`TH001` への逆戻り、いずれも拒否）は
  検出できないため、期待診断コードまで固定する必要がある。
  P8 は式文がコーパスの文脈に入る場合のみ検出でき、
  P9 はソースコーパスの対象外で CLI 設定側の固定ケースが
  別途要る。

## 残FAIL

- 固定コーパス未実施（上記）。F3ゲート未了。
- 近傍の未是正形（本弾の対象4件の外、診断自体は出る）:
  `zz.AlignToGrid().Foo` の when/stab/Contour/raw_pt
  `TH001`（値文脈 `TH010`）、幾何メソッド呼出の引数個数・
  引数型の定数文脈化け（`e.AlignToGrid(1)` の `TH044`、
  値文脈 `TH016`。`e.ShiftX(1)` の `TH044`、値文脈
  `TH104`）、Contour[] 文脈の `e.AlignToGrid()()` が
  `TH014`（他文脈・値文脈 `TH104`）。
- 台帳の文書・裁定のみ2件（P10 3.1節・TH023 文面整合、
  P11 plain350／358）は本弾では扱っていない。
- 型検査網羅性未証明、直接API側の既知制限（信頼境界外と
  して確定済み）等、従来の残制限は継続する。
- GA・凍結・正式完成の宣言はしていない。
