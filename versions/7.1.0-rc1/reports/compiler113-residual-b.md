# compiler113 残FAIL修正 系統B 報告

担当: compiler112 残FAIL候補（plain350/358 文面重なり、
stab 例外左辺まわりの残り、その他 kit/fullpath 系の
素通り）を実測し、安全側でない既存受理を1件選んで
是正した。編集は kit/ 配下と本報告のみ（modify 系・
ga-lean・仕様・STATUS・統合報告に触れていない。
仕様変更履歴は統合担当、文案は末尾）。
push・ZIP・回帰統合なし。GA・凍結・完了宣言はしていない。
serif 系 TH067 の緩和なし。新規診断コードなし。
正常入力の生成バイトは不変。旧期待追随なし、期待緩和なし。

結論: 空グリフ名 `glyph("")` の素通りを是正し、
既存 `TH043` とした。

## 選定理由（候補実測）

- plain350/358: compiler111/112 実測どおり値文脈一律
  `TH058`・stab 左辺 `TH014` で受理はなく、拒否方向の
  振分け境界にとどまるため裁定は残FAIL維持。
- stab 例外左辺: `Baseline`/`CapHeight`/`e`/`vp.Outer`/
  `raw_pt(0)`/`Contour[0].Extremes.Top` の受理は
  EdgeRef/PointRef として仕様どおりで、他形は
  `TH014`/`TH058`/`TH010` 等で素通りは見つからなかった。
- 代入左辺・宣言・文形・条件・呼出の近傍（保護識別子の
  再宣言、複合・連鎖代入、裸式文、条件型、fn/tokens/
  prep の宣言形等）も既存診断で塞がっていた。
- グリフ宣言まわりを実測したところ、空グリフ名が受理
  され生成まで届く安全側でない素通りを見つけたため、
  これを1テーマとして選んだ。

## 仕様照合

- 5.2.7 節: ソース上の元グリフ名および `post` 正規化後
  ASCII 名の双方で、バイト長が空文字列（0 バイト）または
  63 バイト超過なら `TH043: InvalidGlyphNameLength`。
- 5.2.5 節 2 項: 同一グリフ名の重複宣言は `TH050`。

## 実測（是正前）

- `glyph("") { Align... }` は受理され生成されていた
  （単独 `d372ac726673bfb4`、`"A"` 併用
  `3b527470e00d7dc0`、生成フォント全体 SHA-256 先頭）。
  unsafe 付き・他グリフ併用でも同じだった。
- 空名を2回宣言しても受理された。合成名
  `glyph0`/`glyph1` に化けて重複 `TH050` に当たらず、
  `glyph("glyph0")` と空名の併存も素通りした。
- `compose("")` は空名グリフが宣言済みでも `TH028`
  だった（宣言側だけ合成名に化けていたため）。
- 根は構造解析が空文字列のグリフ名を falsy として
  合成名 `glyph{連番}` へ置換しており、既存の `TH043`
  長さ検査（`not decoded`）に空名が届かなかったこと。
- 既に正しかった形: 64/100 バイト名・非 ASCII 9 文字名
  は `TH043`、63 バイト名・非 ASCII 8 文字名・空白名・
  `"a+b"` 名・`.notdef` は受理、名前なし・識別子名・
  文字列2個等の宣言形は `TH001`、宣言なしの
  `metrics("")`/`compose("")`/`pair("", ...)` は
  `TH042`/`TH028`/`TH033`、同名重複は `TH050`。

## 是正内容

`kit/patched/fullpath.py` のみ。明示された空名は空の
まま保持し、既存 `TH043` 検査に届かせる（名前自体が
ない形の合成名置換は文法 `TH001` 済みのため従来どおり
残す）。空名重複は `TH050`、本文の名前解決 `TH010` 等の
既存優先、正常なグリフ宣言の受理は不変。新規診断なし。

## 正常入力バイト不変

是正前実測と一致（生成フォント全体 SHA-256 先頭16桁）:
`"A"` のみ `9d2643200f39f2b7`、
63 バイト名 `fce46cece3437c82`、
空白名 `c23996d1e214eae2`、
`.notdef`+`"A"` `eaedaff025cdc004`。

旧期待追随なし（是正対象の旧期待は無かった）。
期待緩和なし。

## テスト

- 新規 `kit/patched/test_compiler113_residual_b.py`
  54/54 PASS。内訳: 空名・併用・重複・参照24件、
  本文優先2件、近傍不変20件、バイト不変4件
  （ハッシュ照合込みで8件）。
- 関連回帰26スイート全 exit 0（UNINTEGRATED 3件の
  FAIL 表示は従来どおり）:
  test_compiler112_residual_b.py 113/113、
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

- `kit/patched/fullpath.py`（空グリフ名を合成名へ
  置換せず既存 `TH043` 検査へ届かせる）
- `kit/patched/test_compiler113_residual_b.py`（新規）
- `reports/compiler113-residual-b.md`（本報告）

ZIP・push は行っていない。

## 残FAIL

- 空グリフ名の素通りは本弾で閉じた。
- 実測中に見つけた近傍の素通り1件は1テーマの範囲外
  として残す: `post` 正規化後名の衝突
  （`glyph("あ")` と `glyph("uni3042")` の併存）が
  5.2.7 節の `TH050` にならず受理・生成される。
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

## 統合担当への明記（仕様変更履歴113への追記文案）

> compiler113（系統B）: 空グリフ名の素通りを是正した。
> `glyph("") { ... }` が受理され生成まで届いており、
> 空名の重複宣言も合成名 `glyph0`/`glyph1` に化けて
> `TH050` に当たらず、`compose("")` は空名グリフが
> 宣言済みでも `TH028` だった（5.2.7 節のグリフ名
> バイト長 0 は `TH043: InvalidGlyphNameLength`）。
> 構造解析が空文字列のグリフ名を falsy として合成名へ
> 置換し、既存の `TH043` 長さ検査に空名が届いて
> いなかったため、明示された空名を空のまま保持して
> 既存検査に届かせた（空名重複は `TH050`、本文の
> 名前解決等の既存優先、正常な宣言の受理は不変、
> 新規診断コードなし）。正常入力の生成バイトは不変。
> 旧期待追随なし。`post` 正規化後名の衝突
> （`glyph("あ")` と `glyph("uni3042")`）の受理と
> plain350/358 の文面重なり等は残FAILとして維持する。
