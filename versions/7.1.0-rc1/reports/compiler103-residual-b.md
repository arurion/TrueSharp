# compiler103 残FAIL修正 系統B 報告

担当: compiler102 残FAILの候補から
「tape 長式内の未宣言名・前方参照・終了した兄弟
ブロックの同名参照の `TH044` 維持」を1テーマとして
選び、実測で再現してから是正した。
編集は kit/patched/ 配下のみ（仕様本文・modify/・
ga-lean/ には触れていない。仕様変更履歴は統合担当）。
push・ZIP 作成なし。GA・凍結・完了宣言はしていない。
serif 系 TH067 の緩和なし。新規診断コードなし
（既存 `TH010`/`TH011` への正しい振分けのみ）。
正常入力の生成バイトは不変。

結論: 根は2か所で、(1) `_scope_walk` が tape 宣言を
丸ごと読み飛ばし、長さ式の名前解決を
`ident.length` の兄弟ブロック参照だけに限っていた
こと、(2) トップレベル tape が parse 時（token 値・
tape 登録の成立前）に長さ検証されていたことである。

## 仕様照合

- 3.7 節 E16 item 6: 本体走査の外にある文法位置
  （`tape` 長を含む）でも名前解決を省略してはならない。
- 3.4.3 節: ConstExpr 要求文脈では文脈・権限禁止と
  式内部エラー（未定義識別子等）が定数性違反
  `TH044` に先行する。他の ConstExpr 文脈
  （tokens/metrics/kerning/compose/`Contour[expr]`/
  `raw_pt(expr)`）の未宣言名は実測でも全て `TH010`。
- 3.7 節: 可視開始は宣言完了位置（`;` 直後）で、
  宣言前参照・自己参照・ブロック終了後参照は
  `TH010`。兄弟ブロックの tape `.length` 参照は
  既に従来実装でも `TH010` だった。
- 3.3 節: tape 宣言の診断優先は要素型・スコープ
  （`TH051`＞`TH022`＞`TH045`＞`TH054`/`TH103`）＞
  長さ式。重複・保護名は `TH011`（3.7 節 item 1・2）。

## 実測（是正前）

- 未宣言名: `tape<int, zz> a;` は prep／トップレベル／
  glyph／compute のいずれでも `TH044`。大文字 `Zz`、
  `zz + 1`、`zz == zz`、`cast<int>(zz)`、`zz.length`、
  `zz[0]`、`zz.Width`、`Foo.Bar`、保護識別子 `Width`、
  裸の `Tokens`、`void` も全て `TH044` だった。
- 不可視名: 前方参照（`tape<int, x> a; var x: int = 3;`、
  px 版の `x == 1` 比較形）、終了した兄弟ブロックの
  同名 var 参照、自己名 `tape<int, a> a;`、前方 tape の
  `.length`・裸・要素、兄弟 tape の裸・要素も `TH044`
  （兄弟 tape の `.length` だけ従来から `TH010`）。
  prep 内の前方大域参照も `TH044`。
- トップレベル tape の過剰拒否: 正しい
  `tokens { const C = 4; } tape<int, Tokens.C> a;` と
  `tape<int, 4> arr; tape<int, arr.length> b;` が
  `TH044` で拒否されていた（prep/compute 内の同形は
  受理）。tokens ブロックが後方でも他文脈では受理。
- トップレベル tape の素通り（安全側でない受理）:
  保護名 `tape<int, 4> Width;`・`tape<int, 4> Tokens;`
  と同名2件 `tape<int, 4> a; tape<int, 5> a;` が
  受理されフォントが生成されていた（prep 内の同形は
  `TH011`）。

## 是正内容

いずれも `kit/patched/fullpath.py` のみ。

- `_tape_length_name_scan`（新規）: 長さ式の識別子を
  名前解決し、不可視名をその位置で `TH010` とする。
  可視名は ConstExpr 検査へ委ねる（動的 `TH044`、
  fn 値 `TH058`、tape 値 `TH104`、別名メンバー
  `TH014`、演算子内部エラー等は不変）。呼出頭は
  `TH057`/`TH065`、`Tokens.<name>` は `TH005`、
  `cast<T>` 型位置は `TH051`/`TH104` の既存所有のまま。
  幾何ヘッド（セレクタ基底・`raw_pt`）を含む長さ式は
  文脈禁止 `TH022` の優先を保つため走査しない。
  要素型・スコープ診断が長さより先に止まる形
  （`_tape_length_reached`）でも走査しない。
- `_scope_walk`: tape 宣言で上記走査を行う
  （従来の `ident.length` 兄弟参照限定の走査を置換）。
  宣言名が保護名・可視名と重なる場合は `TH011` の
  優先を保つため走査を止める。
- `_revalidate_top_tapes`（新規）: トップレベル tape の
  長さ診断を design 後・scope 段階で再実行し、
  parse 時の暫定診断（tape 位置の長さ系コード）を
  置換する。可視性は宣言のテキスト位置における
  prep/top 順序可視性（トップレベル tape 自身は
  全体で可視）。解決した長さで tape 登録を更新する
  ため `Tokens.const` 長・`.length` 長が受理され、
  重複・保護名は `TH011` になる。

文脈・優先は実測で不変を確認した: fn/if/unsafe 内は
`TH045`、未知要素型は `TH051`、prep 幾何要素は
`TH022`、glyph 幾何要素は `TH054`、入れ子要素は
`TH103`、重複名＋未宣言長は `TH011`、`Baseline`・
`Baseline.Width`・`Contour[zz]`・`raw_pt(zz)` 長は
`TH022`、`Tokens.zz` 長は `TH005`、未宣言呼出長は
`TH057`、可視変数呼出長は `TH065`、fn 名長は
`TH058`。可視名の `TH044`/`TH104`/`TH038`/`TH014`/
`TH023` も不変。

## 正常入力バイト不変

是正前実測と一致（生成フォント全体の SHA-256
先頭16桁）: Align のみ `9d2643200f39f2b7`、
トップレベル／prep tape リテラル長
`abde7ab18c30c00a`、compute `arr.length` 長
`ddb3792ff1209d20`、compute `Tokens.const` 長
`4ba69fe1ef23ebe6`、トップレベル tape 使用
`79f3a8514e657961`。新規受理のトップレベル
`Tokens.C` 長はリテラル長と同一バイト
（`abde7ab18c30c00a`）。

## 旧期待追随（統合担当へ）

是正対象そのものの旧期待8件が `TH044` から
`TH010` へ変わる。編集範囲の制約により本系統では
既存テストを編集していないため、統合時に以下だけ
追随が必要（期待緩和ではない）:

- `kit/patched/test_compiler101_residual_b.py` 3件
  （残FAIL tape長 未宣言 `zz == zz`／前方参照 x px／
  兄弟ブロック x px）
- `kit/patched/test_fail7_e16.py` 1件
  （`tape-len-cap`: `tape<int, Foo> t;`）
- `kit/patched/test_ref6_e14.py` 2件
  （`r08-tape-self-length`／`r08-tape-forward-length`）
- `kit/patched/test_ref6_residual_fix.py` 2件
  （`e14-self-tape-length-th044`／
  `e14-forward-tape-length-th044`）

## テスト

- 新規 `kit/patched/test_compiler103_residual_b.py`
  92/92 PASS。内訳: 未宣言20件、不可視14件、
  トップレベル過剰拒否4件＋重複5件、優先不変20件、
  可視名11件、正常近傍4件、バイト不変7件
  （ハッシュ照合込みで14件）。
- 関連回帰（UNINTEGRATED 3件の FAIL 表示は従来どおり）:
  `test_compiler102_residual_b.py` 104/104、
  `test_compiler100_residual_b.py` 50/50、
  `test_compiler99_residual_b.py` 72/72、
  `test_compiler98_residual_b.py` 78/78、
  `test_geometry_typing.py` exit 0、
  `test_k05_typecheck.py` exit 0、
  `test_fullpath.py` exit 0、`test_fullpath2.py` 50/50、
  `test_fullpath3.py` 43/43、
  `test_ref6_e12_e13.py` 278/278、`test_refparser.py`
  133/133、`test_fail11_group1.py` 132/132、
  `test_fail11_group2.py` 106/106、
  `test_fail11_group3.py` exit 0、
  `test_promotion_c05_f01.py` 123/123、
  `test_contour_material.py` 7/7、
  `test_k06_stab.py` 64/64、`test_k06_when.py` 71/71、
  `test_compiler97_residual_b.py` 66/66、
  `test_compiler96_residual_b.py` 50/50、
  `test_compiler95_residual_b.py` 60/60、
  `test_promotion_d01.py` 130/130、
  `test_promotion_e10_c08.py` 29/29、
  `test_fail7_f05.py` 56/56、
  `test_scope_diagnostics.py` 43/43、
  `test_e15_residual.py` 31/31。
  上記旧期待8件を含む4スイートはその分だけ FAIL
  （`test_compiler101_residual_b.py` 105/108、
  `test_fail7_e16.py` 131/132、`test_ref6_e14.py`
  187/189、`test_ref6_residual_fix.py` 37/39）。
  受け入れ31件には触れていないため合算・報告しない。

## 変更ファイル

- `kit/patched/fullpath.py`（`_tape_length_reached`・
  `_tape_length_name_scan`・`_revalidate_top_tapes`
  新規、`_scope_walk` の tape 長走査置換、
  トップレベル tape span の保持）
- `kit/patched/test_compiler103_residual_b.py`（新規）
- `reports/compiler103-residual-b.md`（本報告）

ZIP・push は行っていない。

## 残FAIL

- 幾何ヘッドを含む長さ式（`Baseline + zz`、
  `Contour[zz]`、`raw_pt(zz)`）は文脈禁止 `TH022`
  優先のままで、未宣言名の `TH010` にはならない
  （tokens 文脈では `TH010` になる形があり、
  優先順位の裁定が要るため触れていない）。
- 大域 tape の前方 `.length`
  （`tape<int, arr.length> b; tape<int, 4> arr;`、
  glyph からテキスト後方の prep tape の `.length`）は
  大域名が可視のため `TH044` のまま。tokens 定数が
  トップレベル tape の `.length` に依存し、その長さが
  `Tokens.const` 依存の形も `TH044` のまま
  （design 段階では長さ未解決）。
- 不適合レシーバのメソッド呼出同士の比較の振分け、
  plain350/358 の診断振分け境界、3.1 節・TH023
  登録説明の文面整合は従来どおり残FAIL。
- UNINTEGRATED 3件ほか既知残FAILは継続する。
- GA・仕様凍結・完了宣言はしていない。rc64 凍結版と
  beta1 成果物は不変。serif 系 TH067 は緩和して
  いない。

## 統合担当への明記（仕様変更履歴への追記文案）

> compiler103（系統B）: tape 長式内の未宣言名・
> 前方参照・終了した兄弟ブロックの同名参照が
> 定数性違反 `TH044` に化けていたのを是正した。
> `tape<int, zz> a;` は prep／トップレベル／glyph／
> compute のいずれでも `TH044` で、他の ConstExpr
> 文脈の未宣言名 `TH010` と食い違い、自己参照・
> `zz.length`・保護識別子・裸の `Tokens` も同じ
> だった。あわせてトップレベル tape は parse 時に
> 長さ検証されていたため正しい `Tokens.const` 長・
> `arr.length` 長が `TH044` で過剰拒否され、重複・
> 保護名のトップレベル tape が受理されていた。
> 長さ式の名前解決を行い不可視名は 3.7 節・3.4.3 節
> どおり `TH010` とし、トップレベル tape は design
> 後に順序可視性で再検証するよう是正した
> （要素型・スコープ・重複名・文脈禁止の優先は
> 不変）。新規診断コードなし。正常入力の生成
> バイトは不変。旧期待追随は是正対象そのもの8件
> （`TH044`→`TH010`）のみ。幾何ヘッドを含む長さ式の
> `TH022` 優先、大域 tape の前方 `.length` の
> `TH044` 等は残FAILとして維持する。
