# compiler114 残FAIL修正 系統B 報告

担当: compiler113 残FAIL候補（`post` 正規化後名の衝突、
`glyph("あ")` と `glyph("uni3042")` の併存が受理される
形）を実測し、安全側でない既存受理であることを確認した
うえで是正した。編集は kit/ 配下と本報告のみ（modify 系・
ga-lean・仕様・STATUS・統合報告に触れていない。
仕様変更履歴は統合担当、文案は末尾）。
push・ZIP・回帰統合なし。GA・凍結・完了宣言はしていない。
serif 系 TH067 の緩和なし。新規診断コードなし。
正常入力の生成バイトは不変。旧期待追随なし、期待緩和なし。

結論: `post` 正規化後名の衝突の素通りを是正し、
既存 `TH050` とした。

## 仕様照合

- 5.2.7 節: 許容文字集合 `[A-Za-z0-9._-]` 外の文字を含む
  グリフ名は、単一コードポイントなら `uniXXXX` / `uXXXXX`、
  複数列なら許容区間を保持し非許容 1 文字ごとに展開して
  `_` で連結する。正規化後の `post` グリフ名が他グリフの
  `post` 名と重複衝突した場合（例: `"あ"` と開発用名
  `"uni3042"` の併存、または `"U+0000"` と
  `"U_uni002B_0000"` の併存）は
  `TH050: DuplicateDeclaration`。
- 別実装 `a01_blind2` は既に post 衝突を `TH050` として
  おり、fullpath 側だけが遅れていた。

## 実測（是正前）

- `glyph("あ")` + `glyph("uni3042")` は受理され生成まで
  届いていた（生成フォント全体 SHA-256 先頭
  `1ea8feada08c2dd9`、逆順 `2e749c2d1406248a`）。
  生成フォントのグリフ順は
  `['.notdef', 'uni3042', 'uni3042.2']` で、後出が
  生成側で黙って `uni3042.2` へ改名されていた。
- 同型の受理は他にもあった: `U+0000`/`U_uni002B_0000`、
  `a+b`/`a_uni002B_b`、空白/`uni0020`、`+`/`uni002B`、
  `あいう`/`uni3042_uni3044_uni3046`、
  `myGlyph+99`/`myGlyph_uni002B_99`、非 BMP
  U+10000/`u10000`、`é`/`uni00E9`、`a b`/`a_uni0020_b`、
  エスケープ表記（`A`/`\u{41}`、`あ`/`\u{3042}`、
  `a+b`/`a\u{2B}b`、`.notdef`/`\u{2E}notdef`）、
  cmap 対象外の U+FFFF/`uniFFFF`・U+10FFFF/`u10FFFF`。
  非隣接・unsafe 付き・compose/metrics/kerning 参照付き
  でも受理されていた。
- 根は宣言段に post 名の重複検査がなく、元名の完全一致
  重複（`TH050`）と Unicode 写像重複（`TH040`）しか
  見ていなかったこと。
- 既に正しかった形: 同名重複・空名重複は `TH050`、
  空名単独は `TH043`、`acute`/`´` の写像重複は `TH040`、
  衝突しない単独名・併存（`あ`/`uni3043`、`A`/`uni0041`
  等）は受理。

## 是正内容

`kit/patched/fullpath.py` のみ。宣言段
（`_glyph_decl_stage`）で復号後の名前を既存
`_post_name` で正規化し、宣言同士で post 名が一致した
後出を既存 `TH050` とする。新規診断なし。

- エスケープ表記で復号後が同じ名前になる形も post 名が
  一致するため `TH050`。
- 元名完全一致の重複は従来どおり構造解析の `TH050`
  のみで、二重診断しない。
- 自動合成 `.notdef` は種にしないため `".notdef"` 単独
  宣言は従来どおり合法で、2 件目が同じ post 名へ
  正規化される場合だけ衝突する。
- 優先順位は既存の重複宣言と同じ（name 相）: 本文の
  名前解決 `TH010` とは位置順（1 件目の本文誤りは
  `TH010`、2 件目の本文誤りは `TH050`）、`TH043` /
  `TH040` より先（64 バイト名重複が従来 `TH050` だった
  のと同じ）。

## 正常入力バイト不変

是正前実測と一致（生成フォント全体 SHA-256 先頭16桁）:
`"A"` のみ `9d2643200f39f2b7`、
`"あ"` のみ `12fd606b3cc55f33`、
`"uni3042"` のみ `601af820cf1b9723`、
`"あ"`+`"A"` `742e94db04b7e29e`、
`.notdef`+`"A"` `eaedaff025cdc004`、
`"a+b"` のみ `d1c83be08b8b8bf4`。

旧期待追随なし（是正対象の旧期待は無かった）。
期待緩和なし。

## テスト

- 新規 `kit/patched/test_compiler114_residual_b.py`
  65/65 PASS。内訳: 衝突23件（対18件・非隣接・unsafe・
  参照3件）、優先順位5件、近傍不変25件、バイト不変
  12件（ハッシュ照合込み）。
- 関連回帰28スイート全 exit 0（UNINTEGRATED 3件の
  FAIL 表示は従来どおり）:
  test_compiler113_residual_b.py 54/54、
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
  test_k06_stab.py／test_scope_diagnostics.py（43/43）、
  test_a01_blind2_semantics.py（agree=40 disagree=0）
  exit 0。test_a01_blind2_compare.py／
  test_a01_blind_compare.py は並行作業の競合下で
  長時間化したため本弾では未完（統合回帰で確認が要る。
  blind2 側は従来から post 衝突を `TH050` としており、
  本是正はそちらへ寄せる方向）。受け入れ31件には
  触れていないため合算・報告しない。

## 変更ファイル

- `kit/patched/fullpath.py`（宣言段に post 正規化後名の
  衝突検査を追加し既存 `TH050` とする）
- `kit/patched/test_compiler114_residual_b.py`（新規）
- `reports/compiler114-residual-b.md`（本報告）

ZIP・push は行っていない。

## 残FAIL

- `post` 正規化後名の衝突（宣言同士）の素通りは
  本弾で閉じた。
- 対象は宣言同士のみ。Modify の既知グリフ名
  （`known_glyph_names`、入力フォント側の post 名・
  cmap 文字）との照合は本弾の範囲外で未変更
  （宣言が既存グリフを指す Modify の意味論と切り分けが
  要るため、素通りとは主張しない）。
- 生成側 post 名の正規化形そのものは従来どおりで
  仕様の正規化とは一致しない場合がある（例: `"a+b"`
  単独は格納名も `a+b`、`"あい"` は `_3042_3044` 形）。
  仕様正規化では衝突しないが生成側の改名で衝突する形
  （例: `"あい"` と `"_3042_3044"`）は後出が `.2`
  付きへ黙って改名されるまま残る。正常入力バイトを
  変えるため本弾では触れていない。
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

## 統合担当への明記（仕様変更履歴114への追記文案）

> compiler114（系統B）: `post` 正規化後名の衝突の
> 素通りを是正した。`glyph("あ")` と
> `glyph("uni3042")` の併存が受理され生成まで届いて
> おり、生成側で後出が `uni3042.2` へ黙って改名されて
> いた（5.2.7 節の正規化後 `post` 名の重複衝突は
> `TH050: DuplicateDeclaration`）。`U+0000` /
> `U_uni002B_0000`、`a+b` / `a_uni002B_b`、エスケープ
> 表記で復号後が同じ名前になる形等も同型だった。
> 宣言段に post 名の重複検査がなく元名完全一致と
> Unicode 写像重複しか見ていなかったため、宣言段で
> 正規化後 post 名の一致を既存 `TH050` とした
> （元名完全一致の二重診断なし、`.notdef` 単独宣言は
> 合法のまま、優先順位は既存の重複宣言と同じ、
> 新規診断コードなし）。正常入力の生成バイトは不変。
> 旧期待追随なし。Modify の既知グリフ名との照合と
> 生成側 post 名の正規化形そのもの、plain350/358 の
> 文面重なり等は残FAILとして維持する。
