# K05 round4: ソース経路が型注釈付き AST を出す変更

日付: 2026-12-18
対象: `kit/patched/fullpath.py`（`_scalar_stmts(typed=True)` と
UNINTEGRATED コメント）、`modify/source.py`、`modify/generate.py`
（prep 再束縛と記述更新）、新規
`modify/test_k05_round4_source_types.py`、本報告。
`spec/`・`STATUS.md` は編集していない（並行作業中のため最小限。
反映要否は統合側判断。末尾参照）。rc64 凍結版は変更していない。
外部出力はしていない。GA・完了・凍結の宣言はしない。
未完・FAIL は明記する。期待値の書き換えはしていない。

## 1. 何が変わったか

round3 残FAIL は「注釈も確定アンカーも無い単位不一致は素通りする。
閉じるには注釈必須化か、ソース経路が型注釈付き AST を出す変更
（fullpath `_scalar_stmts` への型環境伝播）が要る」だった。
本ラウンドは後者を実装した。

- `fullpath.Compiler._scalar_stmts(..., typed=False)` を追加。
  `typed=True` のときだけ、round3 の任意注釈形式で末尾要素を付ける。
  内部の計画・生成経路（`_plan_base` 等）は従来どおり
  `typed=False` で、AST も生成バイト列も不変である。
  - `decl`: 明示型注釈、無ければ初期化式の `_infer` 結果
    （型環境は type_stage のスコープ付き宣言・大域・仮引数 env・
    tape 要素型をそのまま使う）。推論できない場合は注釈なし。
  - `lit`: 単位リテラルはその単位、`true/false` は `bool`、
    非ゼロ int リテラルは `int`、`Tokens.const` は定数型、
    `tape.length` は `int`（ゼロ多相でないため値 0 でも付ける）、
    `~x` 展開の合成 `-1` は `int`、空 for 条件の合成 `1` は `bool`。
  - `tape`: 要素型。
- `modify/source.py` の `program_from_source` は prep・関数・
  グリフの全スカラー文を `typed=True` で取り、さらに
  関数 `param_types`/`return_type`（戻り型注釈なしは `void`）と
  `top_tapes` の要素型（`top_tape_decls` の elem）を伝播する。
- 注釈は `generate._validate_program` の検証後に除去した複写で
  生成されるため、生成バイト列は注釈の有無で同一である
  （テストで固定）。

これにより、ソース由来 Program はソース検証（fullpath）を通った
後も、下流で単位整合を再検査される。round3 以前は型情報が
落ちていたため、Program 構築後の改変や変換バグによる単位不一致は
検出できなかった。

### ゼロ多相の扱い

素の int リテラル `0`（`-0` の内側含む）は注釈しない。
ゼロ多相形は比較で単位型と比べられる（仕様2.6.1/3.4）ため、
`int` と注釈すると `px == 0` を検証側が TH038 で誤って弾く。
逆に `0.px`・`Tokens.const` の 0・`tape.length` の 0 は
ゼロ多相でないため型を付ける。

### prep 兄弟ブロック再宣言への対応

prep 内の兄弟ブロックで同名・異型の再宣言は合法（仕様3.7）だが、
`_scalar_stmts` はブロックを平坦化するため、検証側では prep decl が
順に現れる。round3 の検証は prep decl を大域型と競合させていたため、
型注釈付き AST では正当なソースを TH104 で誤って弾いた。
`generate._bind_decl_type` を改め、prep decl の再宣言は新しい束縛
として型を置き換える（グリフ局所 decl と同じ扱い。型不明の
再宣言は既存の大域型を消さない）。大域と同名のグリフ/関数内
decl の大域整合チェックは従来どおり残す。

代償として、直接 API で prep decl を同名・異型で重ねた場合、
以前は宣言時点で TH104 だったものが、後続の使用時点の型
（最後の宣言）で判定されるようになった。AST にブロック境界が
無い以上、兄弟再宣言と区別できないための意図的な緩和である。

## 2. 縮小した素通り範囲

新規テストの改変ケース（ソース由来 Program を構築後に改変し、
下流バグを想定）はいずれも round3 以前は素通りし、現在は診断になる。

- 大域 `funits` 変数へ `px` 代入 / 大域 `px` へ `funits` 代入: TH104
- グリフ内で `funits + px`: TH104
- `tape<px>` へ `funits` 書込み、`top tape<funits>` へ `px` 書込み: TH104
- 関数引数の単位不一致: TH104、return の単位不一致: TH017
- `dyn_shift` 変位 `funits`: TH104

注釈なし decl 経由の不一致（`var a = 100.funits; var b = a + 10.px;`）
は従来どおりソース診断 TH104 で止まり、加えて `a` の decl には
推論型 `funits` が付くため、下流でも同じ判定ができる。

## 3. テスト・回帰（逐次実行）

- 新規 `modify/test_k05_round4_source_types.py`: **27/27 PASS**
  （注釈伝播、ゼロ多相無注釈、注釈除去形と生成バイト列同一、
  untyped 内部 AST 不変、上記改変 8 件の再検査、
  prep/glyph 兄弟再宣言の受理、ソース診断、残FAIL の明示）。
- modify 回帰（全16本、終了コード0）: test_modify 74/74、
  gs_errata fails=0、stackpeak 55/55、storage_plan 39/39、
  integration 23/23・39/39・31/31・38/38・75/75、
  d03_shadow_modify 78/78、k05_modify_api 110/110、
  k05_modify_types 49/49、k05_round4_source_types 27/27、
  k06_modify 56/56、k06_when_modify 32/32、k06_round3 41/41。
- kit: test_k05_typecheck 154/154 PASS、test_fullpath 39/39、
  test_fullpath2 50/50、test_fullpath3 43/43、test_unintegrated
  終了コード0。UNINTEGRATED FAIL 行 3 件は従来どおり表示
  （成功扱いにしていない。コメントだけ実態に合わせた）。

## 残FAIL・未完

- **直接 API で注釈も確定アンカーも無い単位不一致は依然として
  素通りする。** 例: `decl a = lit 100; decl b = a + lit 10`
  （テストで意図的受理として明示）。閉じるには注釈必須化が要るが、
  従来形式の直接 API 入力を壊すため採らない。K05 は完了とは
  主張しない。ソース型検査の代替でもない。
- decl 注釈は推論が型を確定できない初期化式（未知の部分式等）
  では付かない。その束縛経由の不一致は下流では拾えない場合がある
  （ソース検証側の網羅性未証明と同根）。
- 分岐内・ループ内で新たに確定した型は分岐外へ伝播しない
  （round3 から継続。健全側の不完全さ）。
- 直接 API の関数シグネチャ未注釈時、呼出引数・戻り値の単位は
  検査しない。`hcall` 引数・結果、`raw` asm 内の単位も対象外
  （round3 から継続）。
- prep decl 再宣言の型置き換えにより、直接 API の同名・異型
  prep decl の競合は宣言時点では診断されなくなった（上記）。
- 仕様ドラフト 5.7.6.4（直接 Program API）と `modify-profile.md`
  への「ソース経路は型注釈付き AST を出す」旨の反映は未実施。
  並行作業中のため仕様ファイルには触れていない。統合時に
  入れるか判断が要る。
