# compiler116 残FAIL修正 系統B 報告

担当: Gemini独立検証（2026-12-24、再現1件目）で再現した
幾何メソッド連鎖呼出の黙った脱落を是正した。編集は
kit/fullpath系と本報告のみ（CLI/modify系・仕様・統合報告・
生成表に触れていない。仕様変更履歴は統合担当、文案は
末尾）。push・ZIP・回帰統合なし。GA・凍結・完了宣言は
していない。serif系 TH067 の緩和なし。新規診断コード
なし。正常入力の生成バイトは不変。期待緩和なし。

結論: `Baseline.AlignToGrid().ShiftX(1);` の素通り受理を
是正し、既存 `TH014` とした。同じ根の括弧形・被演算子形・
compute内連鎖の `TH004` 化け、ConstrainTo先頭連鎖の
`TH005` 化け（生成まで届いていた）、引数・cast・添字位置
の `TH059` 化けも是正した。

## 仕様照合

- 3.1節: 幾何操作メソッド（AlignToGrid / ConstrainTo /
  InterpolateBetween / Touch / Shift / ShiftX / ShiftY）の
  適用結果は内部型 `void` であり、値が必要な文脈での
  使用は `TH104`（条件式 `TH107`、比較は3.4節の除外句に
  より `TH023`）。
- 3.6節: セレクタ型ごとの認可メンバー表に不適合な呼出は
  `TH014: InapplicableSelectorMethod`。voidはセレクタ型
  ではないため、void結果へのメソッド呼出は `TH014`
  （void呼出結果 `fv().AlignToGrid();` の compiler106
  是正と同じ振分け）。文脈優先は prep/fpgm `TH022`、
  複合グリフ `TH032`、compute/制御の静的操作 `TH056`、
  when腕の非変位操作 `TH014`。

## 実測（是正前）

- 再現: `glyph("H") { VerticalPair.Leftmost.AlignToGrid();
  Baseline.AlignToGrid().ShiftX(1); }` は exit 0 で受理
  され、出力は ShiftX なし版とバイト同一（SHA-256 先頭
  `a2a4f73a4b88`）。単独の `Baseline.ShiftX(1);` は
  `TH104`。是正後は CLI でも exit 1・`TH014` で出力
  ファイルは作られず、ShiftX なし版は従来どおり
  exit 0・同ハッシュ。
- 先頭が AlignToGrid / Touch（無引数）の連鎖は、第二呼出
  （AlignToGrid / Touch / Shift / ShiftX / ShiftY /
  ConstrainTo / 未知の Foo）を問わず受理され黙って
  落ちていた。別名・Contour・unsafe raw_pt レシーバ、
  三重連鎖、`.Outer.AlignToGrid()`、`.Width.ConstrainTo()`
  経由、`[0].AlignToGrid()` 経由も同型だった。
- 先頭が Shift系 / InterpolateBetween の連鎖は `TH004`
  に化けていた。ConstrainTo 先頭の連鎖
  （`Width.ConstrainTo(Tokens.W).AlignToGrid();`）は
  生成段の `TH005` に化け、診断がありながら font_bytes
  が生成されていた。括弧形
  `(Baseline.AlignToGrid()).ShiftX(1.px);`、被演算子形
  `!Baseline.AlignToGrid().ShiftX(1.px);`、compute内の
  Shift連鎖も `TH004` だった。
- 根は geometry_type_stage の parse_call が最初の幾何
  メソッド呼出で戻り、継続（`.ShiftX(1)` 等）を主走査が
  トークン単位で読み飛ばしていたこと。括弧形はレシーバ
  内に幾何呼出を含むのにセレクタ頭として素通りし、
  raw_pt 形は _chain_handle の貪欲な添字パターンが
  PointRef を返していた。
- 値文脈（宣言・代入・条件・幾何引数）は単独voidと
  同じ `TH104` / `TH107` だったが、関数引数・cast・
  添字位置では連鎖残余が _infer の型付けから漏れ、
  外側の呼出結果への未定義メンバーとして `TH059` に
  化けていた（単独voidは `TH104`）。
- 既に正しかった形: prep/fn `TH022`、複合 `TH032`、
  computeの Align先頭 `TH056`、when腕 Align連鎖
  `TH014`、when腕 Shift連鎖 `TH001`、メンバー参照形
  `Baseline.AlignToGrid().Foo;`・添字参照形 `[0];` は
  `TH027`、未知ヘッド `TH004`、raw_pt unsafeなし
  `TH007`。

## 是正内容

`kit/patched/fullpath.py` のみ。

- parse_call が void結果への継続（`.Member` /
  `.Member(args)` / `[index]` の連なり）を消費し、最初の
  継続呼出のメンバー名を返す。process_call は文形・
  被演算子形の連鎖呼出を既存 `TH014` とする
  （compute/制御で静的操作が継続する形は文脈優先
  `TH056`、fv().AlignToGrid() の同文脈と同じ）。
  継続がメンバー/添字参照のみの形は従来の `TH027` の
  まま。文の終わりで判定するため、比較被演算子形
  （`... == true;` の `TH027`）や代入・宣言等の値文脈
  （`TH104`）には触れない。
- 括弧付きvoidレシーバ（レシーバ内に幾何呼出を含む形）
  も文形・被演算子形で `TH014` とする。正常な括弧付き
  セレクタ `(Baseline).AlignToGrid();` は幾何呼出区間を
  含まないため不変。未知ヘッドは `TH004`、raw_pt
  unsafeなしは頭位置の `TH007` が優先する。
- _infer は void結果への継続を消費して void式として
  型付けする。値文脈の引数・cast・添字は単独voidと
  同じ `TH104`、比較は `TH023` になる。文形の診断は
  geometry_type_stage 側の `TH014` が担い、ここでは
  診断を出さない。
- 第一呼出自体のエラーは従来どおり先に立つ: 不適合
  `TH014`、引数個数 `TH016`、引数型 `TH104`、トークン
  `TH036` / `TH005`、raw_pt `TH007`、未知ヘッド
  `TH004`、第二引数の未知名前 `TH010`（name相）。
  ctx span で競合診断を消さないため、これらの優先は
  位置・相の通常順序で保たれる。
- 旧期待追随は1件のみ:
  test_compiler106_residual_b.py の比較 fv().Align
  （`var y: bool = fv().AlignToGrid() == true;`）を
  `TH104` から `TH023` へ。単独void比較
  （`fv() == true`、`Baseline.AlignToGrid() == true`）と
  同じ3.4節の振分けであり、従来の `TH104` は連鎖残余が
  型付けから漏れた化けだった。期待緩和ではない。

## 正常入力バイト不変

是正前実測と一致（生成フォント全体 SHA-256 先頭16桁）:
align のみ `9d2643200f39f2b7`、H+Baseline
`a2a4f73a4b8842ee`、Shift追加 `fd99cf3e73a6047f`、
括弧セレクタ `9d2643200f39f2b7`、when腕 Shift
`3fd8f6b95c8d17da`、compute内 Shift
`780f94c93e23bcf0`、ConstrainTo `30801bf58948c3ca`、
別名経由 `9d2643200f39f2b7`。

## テスト

- 新規 `kit/patched/test_compiler116_residual_b.py`
  112/112 PASS。内訳: Gemini再現2件、先頭6形×第二7形
  の連鎖42件、InterpolateBetween/ConstrainTo先頭・
  別名・Contour・raw_pt・三重・メンバー/添字経由10件、
  括弧形・被演算子形7件、文脈優先10件、値文脈13件、
  既存エラー優先10件、バイト不変16件（ハッシュ照合
  込み）。
- 関連回帰33スイート全 exit 0（UNINTEGRATED の FAIL
  表示は従来どおり）:
  test_compiler89〜115_residual_b.py 全27スイート
  （33/33、42/42、33/33、41/41、56/56、56/56、60/60、
  50/50、66/66、78/78、72/72、50/50、108/108、
  104/104、92/92、64/64、88/88、116/116、125/125、
  147/147、74/74、116/116、122/122、113/113、54/54、
  65/65、79/79）、test_geometry_typing.py 51/51、
  test_fullpath.py 39/39、test_fullpath2.py 50/50、
  test_fullpath3.py 43/43、test_k06_when.py 71/71、
  test_k05_typecheck.py 154/154。
  受け入れ31件には触れていないため合算・報告しない。
  統合回帰全体は統合担当の直列処理に委ねる。

## 変更ファイル

- `kit/patched/fullpath.py`（parse_call の継続消費、
  process_call の連鎖/括弧voidレシーバ `TH014`、
  _infer の void継続の型付け）
- `kit/patched/test_compiler116_residual_b.py`（新規）
- `kit/patched/test_compiler106_residual_b.py`
  （旧期待追随1件、TH104 -> TH023）
- `reports/compiler116-residual-b.md`（本報告）

ZIP・push は行っていない。

## 残FAIL

- 幾何メソッド連鎖呼出の黙った脱落（文形・被演算子形・
  括弧形・compute内）と、同じ根の `TH004` / `TH005` /
  `TH059` 化けは本弾で閉じた。
- メンバー参照形 `Baseline.AlignToGrid().Foo;` の
  `TH027` とセレクタ `.Foo` の `TH014` の振分け、
  void同士比較文形の `TH004`、when腕 Shift連鎖の
  `TH001`、二重括弧形 `((Baseline.AlignToGrid()))`
  の `TH001` は、診断自体は出ており素通りではない
  ため従来どおり残す（振分けの裁定は別途）。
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

## 統合担当への明記（仕様変更履歴116への追記文案）

> compiler116（系統B）: 幾何メソッド連鎖呼出の黙った
> 脱落の素通りを是正した（Gemini独立検証の再現）。
> `Baseline.AlignToGrid().ShiftX(1);` が受理され出力が
> ShiftX なし版とバイト同一だった。AlignToGrid/Touch
> 先頭の連鎖は第二呼出を問わず黙って落ち、Shift系・
> InterpolateBetween 先頭は `TH004`、ConstrainTo 先頭は
> 生成段の `TH005`（font_bytes 生成あり）、括弧形・
> 被演算子形・compute内連鎖は `TH004`、引数・cast・
> 添字位置は `TH059` に化けていた。parse_call が最初の
> 幾何メソッドで戻り継続を読み飛ばしていたため、継続を
> 消費して文形・被演算子形を既存 `TH014`（compute/制御
> の静的継続は `TH056`）とし、括弧付きvoidレシーバも
> `TH014`、_infer では void継続を void式として型付け
> して値文脈を単独voidと同じ `TH104` / 比較 `TH023` と
> した（新規診断コードなし、文脈優先と第一呼出の
> エラー優先は不変、メンバー参照形 `TH027` は従来
> どおり）。正常入力の生成バイトは不変。旧期待追随は
> compiler106 テストの比較 fv().Align 1件
> （`TH104` -> `TH023`）のみ。メンバー参照形の振分け、
> void同士比較文形 `TH004`、plain350/358 の文面重なり
> 等は残FAILとして維持する。
