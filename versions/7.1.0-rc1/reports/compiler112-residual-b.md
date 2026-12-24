# compiler112 残FAIL修正 系統B 報告

担当: compiler111 残FAIL候補（plain350/358 文面重なり、
K05 注釈なし素通り、型証明不能 WS[]、tz_* 最終値、
DEPTH 証明の残り等）を実測し、安全側でない既存受理を
1件選んで是正した。編集は kit/ 配下のみ（modify 系・
ga-lean・仕様・STATUS・統合報告に触れていない。
仕様変更履歴は統合担当、文案は末尾）。
push・ZIP・回帰統合なし。GA・凍結・完了宣言はしていない。
serif 系 TH067 の緩和なし。新規診断コードなし。
正常入力の生成バイトは不変。旧期待追随なし、期待緩和なし。

結論: 裸セレクタ基底への代入（`Baseline = 1;` 等）の
素通りを是正し、既存 `TH008` とした。

## 選定理由（候補実測）

- plain350/358: compiler111 実測どおり値文脈一律
  `TH058`・stab 左辺 `TH014` で受理はなく、拒否方向の
  振分け境界にとどまるため裁定は残FAIL維持。
- K05 注釈なし: 注釈なし `var x = 1.px; x = 1;`、
  大域・prep の注釈なし連鎖、cast/ppem/bool 経由等は
  いずれも `TH104`/`TH038` で素通りは見つからなかった。
- 大域 tape 前方 `.length`: 定数文脈では仕様 3.4.3 節
  どおり `TH044`、glyph/fn からは 3.7 節 4 項どおり
  可視で受理、トップレベル tape は prep 開始時ゼロ初期化
  として可視（実装コメント・既存テストと一致）。
- 不適合レシーバの幾何メソッド呼出の値文脈 `TH059` は
  3.3 節（非セレクタ型メンバー `TH059`）と 3.6 節
  （不適合呼出 `TH014`）の重なりで、既存テストも
  `TH059` を正として固定しており裁定事項として残す。
- 近傍の代入左辺を実測したところ、裸セレクタ基底への
  代入が受理され生成まで届く安全側でない素通りを
  見つけたため、これを1テーマとして選んだ。

## 仕様照合

- 5.1 節 1 項: 代入左辺は可変変数（`var`）または
  `tape` インデックス式のみ。違反は
  `TH008: InvalidLValue`（`tape.length` への代入等を
  含む）、`val` への再代入は `TH009`。
  `raw_pt(0) = 1;` 等の文脈・権限違反は
  `TH022` ＞ `TH032` ＞ `TH007` ＞ `TH008` の優先。
- 3.2.2 節: `Baseline`/`CapHeight` は `EdgeRef`、
  `VerticalPair`/`HorizontalBar`/`Contour` は中間
  エンティティで、いずれも左辺値ではない。

## 実測（是正前）

- glyph/compute 内の `Baseline = 1;`・
  `CapHeight = 1.px;`・`VerticalPair = e;`・
  `HorizontalBar = 1;`・`Contour = 1;` は全て受理され、
  右辺で変わるバイト列が生成されていた（Align のみ
  `9d2643200f39f2b7` に対し `Baseline = 1;` は
  `c71dac5c1c8c…`、生成フォント全体 SHA-256 先頭）。
  unsafe 内・if 内・for 初期化でも同じだった。
- 複合代入は `Baseline += 1;` が抽出 `TH004`、
  `VerticalPair += 1;`・`HorizontalBar += 1;`・
  `Contour += 1;` が `TH014` に化けていた。
- 根は代入左辺検証が単独識別子について `val`
  （`TH009`）・関数名・tape 本体（`TH008`）のみを見て
  おり、保護識別子であるセレクタ基底は名前解決の
  `TH010` にも当たらず素通りしたこと。
- 既に正しかった形: `(Baseline) = 1;`・
  `Baseline.Outer = 1;`・`vp.Outer = 1;`・
  `Tokens.W = 1;`・`arr.length = 1;`・`my_fn = 1;`・
  `ppem = 1;` は `TH008`、`e = 1;`・`yi = 1;` は
  `TH009`、`zz = 1;`・`Tokens = 1;`・`Width = 1;` は
  `TH010`、prep/fn は `TH022`、複合は `TH032`。

## 是正内容

`kit/patched/fullpath.py` のみ。代入左辺検証で、単独
識別子がセレクタ基底（`SELECTOR_BASES`）なら既存
`TH008` とする。文脈禁止 `TH022`/`TH032`・権限
`TH007` 等の優先、正常な `var`/`tape` 要素代入、
セレクタ操作・別名束縛の受理は不変。新規診断なし。

## 正常入力バイト不変

是正前実測と一致（生成フォント全体 SHA-256 先頭16桁）:
Align のみ `9d2643200f39f2b7`、
Baseline Align 併用 `9d2643200f39f2b7`、
var 代入 `aa19cf4cce655c36`、
tape 要素代入 `54c07a66e145fa38`。

旧期待追随なし（是正対象の旧期待は無かった）。
期待緩和なし。

## テスト

- 新規 `kit/patched/test_compiler112_residual_b.py`
  113/113 PASS。内訳: 裸基底代入25件、複合代入25件、
  文脈・配置24件、近傍不変21件、正常近傍10件、
  バイト不変4件（ハッシュ照合込みで8件）。
- 関連回帰25スイート全 exit 0（UNINTEGRATED 3件の
  FAIL 表示は従来どおり）:
  test_compiler111_residual_b.py 122/122、
  test_compiler110_residual_b.py 116/116、
  test_compiler109_residual_b.py 74/74、
  test_compiler108_residual_b.py 147/147、
  test_compiler107_residual_b.py 125/125、
  test_compiler106_residual_b.py 116/116、
  test_compiler105_residual_b.py 88/88、
  test_compiler104_residual_b.py 64/64、
  test_compiler103_residual_b.py 92/92、
  test_compiler102_residual_b.py 104/104、
  test_compiler101_residual_b.py 108/108、
  test_compiler100_residual_b.py 50/50、
  test_compiler99_residual_b.py 72/72、
  test_compiler98_residual_b.py 78/78、
  test_compiler97_residual_b.py 66/66、
  test_compiler96_residual_b.py 50/50、
  test_compiler95_residual_b.py 60/60、
  test_geometry_typing.py／test_k05_typecheck.py／
  test_fullpath.py／test_fullpath2.py／
  test_fullpath3.py／test_k06_when.py／
  test_k06_stab.py／test_scope_diagnostics.py（43/43）
  exit 0。受け入れ31件には触れていないため
  合算・報告しない。

## 変更ファイル

- `kit/patched/fullpath.py`（代入左辺の裸セレクタ基底
  `TH008` 化）
- `kit/patched/test_compiler112_residual_b.py`（新規）
- `reports/compiler112-residual-b.md`（本報告）

ZIP・push は行っていない。

## 残FAIL

- 裸セレクタ基底への代入の素通りは本弾で閉じた。
- plain350（関数識別子の値使用 `TH104`）と plain358
  （値・参照記述 `TH058`）の文面重なりの裁定自体、
  raw_pt 裸形 stab 左辺 `TH058` と関数名左辺 `TH014`
  の境界、不適合レシーバのメソッド呼出同士の比較・
  値文脈幾何メソッドの `TH059`/`TH014` 振分け、幾何
  ヘッドを含む tape 長式の `TH022` 優先、大域 tape
  前方 `.length` の `TH044`、DEPTH 証明の残り
  （return/break/continue のみの腕、外側入口、腕内
  入れ子均衡、while/for 合流、呼出箇所深度集合等）、
  3.1 節・TH023 登録説明の文面整合は従来どおり残FAIL。
- UNINTEGRATED 3件ほか既知残FAIL（K04 性能保証なし・
  他書体未測定・臨界集合完全性未証明、K05 注釈なし
  素通り・型証明不能 WS[]・tz_* 最終値・保持上限超過・
  必須テーブル内容の構造不正の残り、K06 総命令数上限、
  K08 義務矛盾不在未証明・未裁定層、semantic71 Lean
  未確認、CFF/TTC/可変フォント未対応、DSIG 暗号検証
  なし、Python 3.14 以降・fontTools 4.46 未満未検証）
  は継続する。
- GA・仕様凍結・完了宣言はしていない。rc64 凍結版と
  beta1 成果物は不変。serif 系 TH067 は緩和して
  いない。

## 統合担当への明記（仕様変更履歴112への追記文案）

> compiler112（系統B）: 裸セレクタ基底への代入の
> 素通りを是正した。glyph/compute 内の
> `Baseline = 1;` / `CapHeight = 1.px;` /
> `VerticalPair = e;` / `HorizontalBar = 1;` /
> `Contour = 1;` が受理され右辺で変わるバイト列が
> 生成されており、複合代入は `Baseline += 1;` が抽出
> `TH004`、他基底が `TH014` に化けていた（5.1 節
> 1 項の左辺は `var` / `tape` 要素のみで違反は
> `TH008: InvalidLValue`）。代入左辺検証が単独識別子
> について `val`・関数名・tape 本体のみを見ており、
> 保護識別子のセレクタ基底が名前解決 `TH010` にも
> 当たらず素通りしていたため、単独のセレクタ基底
> 左辺を既存 `TH008` とした（文脈禁止 `TH022`/`TH032`
> 等の優先、正常な代入・セレクタ操作の受理は不変、
> 新規診断コードなし）。正常入力の生成バイトは不変。
> 旧期待追随なし。plain350/358 の文面重なり等は
> 残FAILとして維持する。
