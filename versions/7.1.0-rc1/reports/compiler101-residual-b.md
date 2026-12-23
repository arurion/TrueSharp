# compiler101 残FAIL修正 系統B 報告

担当: compiler100 残FAILの候補3件（tape 長式内の
局所型未確定による `TH044` 化、tape／関数識別子の
値使用の定数文脈での化け、幾何メソッド呼出の void
同士比較の振分け）。まず実測で3件とも現存を確認し、
仕様 3.4 節・3.4.3 節と食い違う診断化けを是正した。
編集は kit/fullpath 系のみ（modify 系・ga-lean 系・
仕様本文・STATUS・統合報告には触れていない）。
push・ZIP 作成なし。GA・凍結・完了宣言はしていない。
serif 系 TH067 の緩和なし。新規診断コードなし
（既存コードの正しい振分けへの是正のみ）。
正常入力の生成バイトは不変。

結論: 3件とも根が別で、(1) は型環境構築の段階順序、
(2) は定数評価 primary の非第一級識別子の扱い、
(3) は型推論の全体式幾何チェーン判定の貪欲
マッチだった。いずれも `kit/patched/fullpath.py`
のみで是正した。

## 仕様照合

- 3.4 節: 幾何ハンドル型・tape・関数等の非スカラー型
  に対する比較は `TH023`、単位型とゼロ多相形でない
  スカラー整数式の比較は `TH038` を優先、表にない
  二項演算（void 式をオペランドとする演算等）は
  比較演算を除き `TH104`、比較演算の型不整合は
  `TH023`、不適合な単項演算は `TH024`。
- 3.4.3 節: コンテキスト／権限禁止を最優先とし、次に
  式内部エラー（未定義識別子、未知型、演算子型
  不整合等）を判定し、それらが無い場合に限り定数性
  違反（`TH044`、compose オフセットは `TH041`）＞
  期待型不一致（`TH104`）＞ 値域の順。式内部の演算子
  型不整合は、オペランドに動的式が含まれていても、
  その型が宣言から確定する範囲では定数性違反に
  優先し、確定する範囲には型注釈付き宣言・関数
  戻り型・tape 要素型に加え、注釈なし `var`／`val`
  の初期化式から推論される型も含む。設計空間文脈
  （tokens／metrics／kerning／compose オフセット）
  からグリフ・関数局所 tape を参照することは可視で
  ないため `TH010`（大域 tape のみ可視）。
- 3.3 節: tape 識別子を `[expr]` や `.length` を
  伴わず値式として評価することは `TH104`。
  5.5.3 節: 関数識別子を呼出なしで値として使う
  ことは `TH058`。

## (1) tape 長式内の局所型未確定による TH044 化

### 実測（是正前）

compute／glyph 直下の局所宣言を tape 長式で使う形が
全て `TH044` だった: 幾何エイリアス `p == p`
（StemPair 同型、正 `TH023`）、`p == e`、`p == 1`、
`!p`（正 `TH024`）、`p + p`・`cast<int>(p)`
（正 `TH104`）、Selector 注釈・EdgeRef・TokenRef
注釈の同型比較、px 変数 `x == 1`／`1 == x`
（正 `TH038`）、注釈なし `var x = 1.px;` と推論
連鎖 `var y = x;` の `y == 1`、bool 変数同士の
加算（正 `TH104`）・順序比較（正 `TH023`）、
`!x`（int）・`~b`／`-b`（bool）の単項（正
`TH024`）、`cast<frames>(x)`（px、正 `TH104`）。
一方 prep ルート変数（大域型表で確定）と tape
要素型（`arr[0] == 1` の `TH038` 等）は是正前から
正しく、型が合う動的式（`x`、`x + 1`、`x == 0`
ゼロ多相、bool 等価）は `TH044` が正しい形だった。

原因は段階順序である。tape 長検証（`_tape_validate`）
は scope 段階で走るが、局所型環境 `_scoped_types`
は geometry-type 段階の直前（K05-4 の
`_prebuild_scoped_types`）で初めて構築されていた
ため、検証時点では局所型が未確定で、定数評価が
演算子型不整合を拾えず定数性違反に化けた。

### 是正内容

`compile()` で、無言の型環境事前構築
`_prebuild_scoped_types(toks)` を design 段階の後・
scope 段階の前にも行うようにした（geometry-type
前の既存の事前構築はそのまま）。事前構築は注釈
型・初期化式からの推論型（ソース順で連鎖解決）・
幾何エイリアスの静的型・関数仮引数型を、宣言位置と
スコープ終端付きで登録する既存機構であり、新しい
型判定は追加していない。design 文脈（tokens／
metrics／kerning／compose）を先に済ませるため、
局所型が設計空間へ漏れることはなく、局所名の
design 参照は不可視のまま `TH010` であることを
実測で固定した。前方参照・終了した兄弟ブロックの
同名参照はスコープ範囲外のため型が確定せず、
従来どおり `TH044` のままである（下記残FAIL）。

## (2) tape／関数識別子の値使用の定数文脈での化け

### 実測（是正前）

大域 tape `arr` と void 関数 `g`／`h`、int 関数
`gi` を置いて実測した。`tokens { const C = arr == arr; }`
は `TH044`（正 `TH104`）で、`arr != arr`、`arr + 1`、
裸の `arr`、`!arr`、`cast<int>(arr)`、`arr == 1`、
`arr.length == arr`、`arr[0] == arr` も同じ。
metrics／raw_pt／when／Contour／stab interval／
tape 長でも `TH044`、compose オフセットでは
`TH041` に化けた。関数側は `g == g` が tokens／
metrics／compose で `TH010`（正 `TH058`）、
raw_pt／when／tape 長では `TH044` で、`g + 1`、裸の
`g`、`!g`、`cast<int>(g)`、`gi == gi`、`g() == g`
も同じだった。非定数文脈では従来どおり
`TH104`／`TH058` で、局所 tape の design 参照
`TH010`、未宣言名 `TH010`、`arr.length` の受理、
px 要素 `arr[0] == 1` の `TH038` は正しかった。

原因は定数評価 `_const_eval` の primary が、裸の
tape／関数識別子を未知型の動的参照として返して
いたことと、design 文脈の事前走査が関数名を
未定義名として `TH010` にしていたことである。

### 是正内容

- `_const_eval` の primary で、呼出・添字・メンバー
  を伴わない裸の識別子が関数名なら `TH058`、可視
  tape（スコープ付き／大域レジストリで解決する
  もの、parse 段階で検証されるトップレベル tape 長
  のためにトップレベル tape 名も含む）なら `TH104`
  を式内部エラーとして送出する。局所 tape は
  design 文脈では解決しないため `TH010` のまま
  であり、`arr.length` と tape 要素アクセスは
  従来どおりである。
- `_constexpr_check` の design 事前走査では関数名を
  未定義扱いせず定数評価へ渡し、伝播表へ `TH058`
  を加えた。tape 長検証 `_tape_validate` の伝播表
  へも `TH058` と、幾何文脈禁止 `TH022`（tape 長の
  幾何メソッド比較が `TH044` でなく `TH022` に
  なる。tokens／raw_pt／when の既存振分けと一致）
  を加えた。

## (3) 幾何メソッド呼出の void 同士比較の振分け

### 実測（是正前）

`var b: bool = VerticalPair.Leftmost.AlignToGrid()
== HorizontalBar.Middle.AlignToGrid();` は `TH104`
（正 `TH023`）で、`!=`、代入、条件式
`if (VM == HM)`（正 `TH023`、是正前 `TH107`）、
ShiftX／Touch／エイリアス `p.AlignToGrid()` の
void との比較、`VM == g()` も同じだった。一方
`VM == 1`、`g() == VM`、括弧形 `(VM) == (HM)` は
是正前から `TH023` で、定数文脈では文脈禁止
`TH022` が先行していた（tape 長だけ `TH044`）。
算術 `VM + HM`・`VM && HM` は `TH104`、単独の
void 初期化は `TH104`、条件単独 `if (VM)` は
`TH107` で正しかった。

原因は型推論 `_infer` の全体式幾何チェーン判定で、
メソッド引数パターン `(.*)` が貪欲なため
`AlignToGrid() == AlignToGrid()` 全体を単一の void
呼出とみなし、宣言型不一致として `TH104` に
なっていたことである（右辺が `)` で終わる形だけ
化け、リテラル終わり・括弧形は化けなかった）。
あわせて `raw_pt(0).AlignToGrid()` と
`Contour[i].Extremes.<dir>.AlignToGrid()` の
レシーバ形は部分式として void 型付けされておらず、
同士の比較が `TH104`／`TH056`／`TH004` だった。

### 是正内容

- 全体式幾何チェーン判定は、最上位（括弧・添字の
  外）に演算子がある式には適用しない。引数内の
  演算子は入れ子として従来どおり全体式判定を
  妨げない。
- `_infer` の primary で、`raw_pt(...)` 直後の
  幾何メソッド呼出と、`Contour[i].Extremes.<dir>`
  （PointRef）およびその幾何メソッド呼出（void）を
  部分式として型付けする。その他のメンバー形
  （`.Width` 等）は従来の扱いのままである。

## 正常入力バイト不変

是正前実測と一致（生成フォント全体の SHA-256
先頭16桁）: Align のみ `9d2643200f39f2b7`、
tokens const bool 比較 `9d2643200f39f2b7`、
tape 長定数式 `71e60287da6cdd08`、tape 局所使用
`3cdd1932e01a9958`、幾何エイリアス
`9d2643200f39f2b7`、prep void 呼出文
`cfef2350f78106c5`、arr.length tokens
`abde7ab18c30c00a`。

旧期待追随は是正対象そのもののみ:
`test_compiler99_residual_b.py` の旧残FAIL境界3件
（tape 長 `p == p` `TH044`→`TH023`、tokens
`arr == arr` `TH044`→`TH104`、tokens `g == g`
`TH010`→`TH058`）と同ファイル冒頭の残FAIL記述。
期待緩和はない。

## テスト

- 新規 `kit/patched/test_compiler101_residual_b.py`
  108/108 PASS。内訳: tape 長局所型24件＋型適合
  動的 `TH044` 不変4件＋`arr.length` 受理＋design
  漏れなし2件、tape 値使用 tokens 10件・関数値
  使用 tokens 10件・各定数文脈15件・近傍不変6件、
  幾何 void 比較等19件、残FAIL境界3件、バイト
  不変7件（ハッシュ照合込み）。
- 関連回帰（いずれも exit 0、UNINTEGRATED 3件の
  FAIL 表示は従来どおり）:
  `test_compiler99_residual_b.py` 72/72、
  `test_compiler100_residual_b.py` 50/50、
  `test_compiler98_residual_b.py` exit 0、
  `test_k05_typecheck.py` exit 0、
  `test_ref6_e14.py` exit 0、
  `test_ref6_e12_e13.py` exit 0、
  `test_ref6_residual_fix.py` 39/39、
  `test_fullpath.py`／`test_fullpath2.py`／
  `test_fullpath3.py` exit 0、`test_refparser.py`
  exit 0、`test_fail11_group1.py` exit 0（分母外の
  残FAIL表示は維持）、`test_fail11_group2.py`
  106/106、`test_fail7_e16.py` 132/132、
  `test_geometry_typing.py` 51/51、
  `test_promotion_c05_f01.py` 123/123、
  `test_promotion_d01.py` exit 0、
  `test_promotion_e10_c08.py` exit 0。
  受け入れ31件には触れていないため合算・報告
  しない。

## 変更ファイル

- `kit/patched/fullpath.py`（型環境事前構築の前倒し、
  定数評価の非第一級識別子、design 事前走査と
  伝播表、全体式幾何チェーン判定の最上位演算子
  ガード、raw_pt／Contour レシーバの部分式型付け）
- `kit/patched/test_compiler99_residual_b.py`
  （旧残FAIL境界3件の期待追随＋冒頭記述）
- `kit/patched/test_compiler101_residual_b.py`（新規）
- `reports/compiler101-residual-b.md`（本報告）

ZIP・push は行っていない。

## 残FAIL

- tape 長式内の未宣言名・前方参照・終了した兄弟
  ブロックの同名参照は `TH044` のままである
  （例: `tape<int, zz == zz>`、宣言前 `x == 1`）。
  3.7 節の名前解決分類では `TH010` が候補だが、
  既存 `test_fail7_e16.py` の tape-len-cap
  （`tape<int, Foo> t;` は `TH044`）という期待が
  あり、本系統の候補（局所型が宣言から確定する
  範囲の式内部エラー）とは別問題のため触れて
  いない。仕様側で tape 長の未宣言名の振分けを
  確定する場合は、期待追随とあわせて別途是正
  されたい。
- `raw_pt(0).Width` 等、幾何メンバー形の一部は
  従来どおり素通りする形が残る（本系統では
  メソッド呼出形のみ型付けした）。
- 3.1 節の「void 式を値が必要な文脈（…比較…）で
  使用した場合は TH104」という列挙と TH023 登録
  説明の狭さは、compiler98 裁定どおり文面整合の
  残FAILとして維持する（仕様本文には触れていない。
  提案文面は下記の変更履歴文案に含めた範囲のみで、
  3.1 節自体の改訂は統合・仕様担当の判断に委ねる）。
- UNINTEGRATED 3件ほか既知残FAILは継続する。
- GA・仕様凍結・完了宣言はしていない。rc64 凍結版と
  beta1 成果物は不変。serif 系 TH067 は緩和して
  いない。

## 統合担当への明記（仕様変更履歴への追記文案）

> compiler101（系統B）: compiler99 残FAILの3件を
> 是正した。(1) tape 長式内の局所型未確定による
> `TH044` 化: tape 長検証は scope 段階で走るが局所
> 型環境の構築が geometry-type 段階直前だったため、
> `tape<int, p == p>`（局所 StemPair エイリアス同型
> 比較）や px 局所変数 `x == 1` 等、型が宣言から
> 確定する式内部エラー（3.4.3 節で定数性違反に
> 優先）が `TH044` になっていた。無言の型環境
> 事前構築を design 段階の後・scope 段階の前にも
> 行い、`TH023`／`TH038`／`TH104`／`TH024` へ
> 是正した（design 文脈への局所型の漏れなし。
> 型が合う動的式は従来どおり `TH044`）。(2)
> tape／関数識別子の値使用の定数文脈での化け:
> 定数評価が裸の tape／関数識別子を未知型の動的
> 参照として返していたため、`tokens { const C =
> arr == arr; }` が `TH044`（compose では `TH041`）、
> `g == g` が `TH010`／`TH044` になっていた。裸の
> 関数識別子は `TH058`（5.5.3 節）、`[expr]`／
> `.length` を伴わない可視 tape 識別子は `TH104`
> （3.3 節）の式内部エラーとして送出するよう是正
> した（局所 tape の design 参照は不可視のまま
> `TH010`、`arr.length`・要素アクセスは不変）。
> (3) 幾何メソッド呼出の void 同士比較: 型推論の
> 全体式幾何チェーン判定の引数パターンが貪欲で
> `AlignToGrid() == AlignToGrid()` 全体を単一の
> void 呼出とみなし `TH104` になっていたため、
> 最上位演算子のある式には適用しないよう是正し、
> 比較は 3.4 節どおり `TH023` になった
> （`raw_pt(...)`／`Contour[i].Extremes.<dir>`
> レシーバのメソッド呼出形も void 部分式として
> 型付け。定数文脈では文脈禁止 `TH022` が先行し、
> tape 長でも `TH044` でなく `TH022`）。新規診断
> コードなし。正常入力の生成バイトは不変。旧期待
> 追随は compiler99 テストの旧残FAIL境界3件のみ。
> tape 長式内の未宣言名・前方参照の `TH044`、
> 3.1 節・TH023 登録説明の文面整合は残FAILとして
> 維持する。
