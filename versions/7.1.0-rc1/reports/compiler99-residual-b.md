# compiler99 残FAIL修正 系統B 報告

担当: 定数要求文脈で void 同士の比較が TH044 に化ける
実装不整合の是正。compiler98 K08 裁定で、void 式を
オペランドとする比較演算は 3.4 節の除外句により
TH023 が正と裁定されたが、定数要求文脈では TH044 に
化けており、3.4.3 節の「式内部エラー優先」に反すると
残FAIL記録されていた。近傍 (void と非 void の比較、
非比較演算 TH104、単位型比較 TH038 優先、単項
TH024 等) が定数文脈で化けていないか実測し、同じ根の
不整合は同じ範囲で是正すること。正常入力の生成バイト
不変、新規診断コードなし。

結論: 定数評価経路 `_const_eval` の `combine_type` に、
型推論経路 `_infer` の `combine` と同じ分岐
(void／幾何ハンドル型オペランドは比較なら TH023、
それ以外の二項演算は TH104) を冒頭へ置いて是正した。
void 同士比較は全定数要求文脈で TH023 になり
(compose オフセットでも TH041 でなく TH023)、同じ根
だった void 同士算術・void×int・幾何ハンドル同型
比較／算術の TH044 化も TH104／TH023 へ是正された。
GA・凍結・完了宣言はしていない。serif 系 TH067 の
緩和なし。仕様・STATUS・統合報告・modify 系・
ga-lean には触れていない (仕様変更履歴99の文案を
末尾に明記。3.1 節・TH023 登録説明の文面整合は仕様側
の残FAILとして維持)。受け入れ31件には触れていない。

## 仕様照合

- 3.4 節 (298行): 「表にない二項演算 (…`void` 式を
  オペランドとする演算等) は、比較演算を除きすべて
  TH104 とする。比較演算の型不整合は TH023 (単位型対
  非ゼロ多相スカラー整数は TH038)」。同節の比較禁止
  列挙には幾何ハンドル型・tape・関数等の非スカラー型
  に対する比較 (TH023) も含まれる。
- 3.4.3 節: コンテキスト／権限禁止を最優先とし、次に
  式内部エラー (演算子型不整合を含む) を判定し、それら
  が存在しない場合に限り定数性違反 (TH044、compose
  オフセットは TH041) ＞ 期待型不一致 (TH104) ＞
  値域・境界の順とする。末尾の明記でも「式内部の
  演算子型不整合 (表にない二項演算 TH104、比較
  TH023／TH038、単項 TH024、認可外キャスト TH104) は、
  オペランドに動的式が含まれていても、その型が宣言
  から確定する範囲では式内部エラーとして定数性違反
  (TH044／TH041) に優先する」。
- 7.1 節診断対応表 (1800–1801行): 「表にない二項演算
  (比較を除く)・複合代入の型不整合→TH104」「比較
  演算の型不整合→TH023、ただし単位型とゼロ多相形で
  ないスカラー整数式の比較は TH038」。
- 3.1 節の「void 式を値が必要な文脈 (…比較…) で使用
  した場合は TH104」という列挙と TH023 登録説明の
  狭さは compiler98 裁定どおり文面整合の残FAILであり、
  本系統では仕様本文に触れていない。

## 是正前の実測

void 関数 `g`、`h`、int 関数 `gi` を置いて実測した。

- 本対象: `tokens { const C = g() == h(); }` は
  TH044 (正: TH023)。`!=`／`<`／`<=`／`>`／`>=` も
  同じ。metrics `advance`、kerning 右辺、tokens `val`、
  tape 長 `tape<int, g() == h()>`、when 変位引数、
  `raw_pt(g() == h())` でも TH044、compose オフセット
  `@(g() == h(), 0)` では TH041。入れ子
  `(g() == h()) == true`、`!(g() == h())`、
  `cast<bool>(g() == h())` も TH044 で、
  `1 + (g() == h())` は TH104 (内側の比較 TH023 が
  先に立つべき形)。一方 `Contour[g() == h()]` と
  stab の interval／displacement は型推論経路が拾って
  TH023 だった。
- 同じ根 (同型行への落下): `g() + h()`、`g() - h()`、
  `g() * h()`、`g() / h()`、`g() % h()`、`g() * 1`、
  `1 * g()` は定数文脈で TH044 (正: TH104。
  `(g() + h()) == 1` は TH023 に化けていた)。幾何
  ハンドル同型も同じで、`raw_pt(p == p)` (StemPair)、
  EdgeRef／Selector／TokenRef 同型、`raw_pt(p + p)`、
  `raw_pt(p * 1)`、when 変位の `p == p` は TH044
  (正: TH023／TH104)。原因は `_const_eval` の
  `combine_type` が型の異なる比較しか TH023 とせず、
  同型比較は bool を返し、同型算術はその型を返し、
  `void * int` は int オペランド行で void を返した
  ため、式内部エラーとして拾われず定数性違反に化けた
  ことである。型推論経路 `_infer` の `combine` には
  void／幾何ハンドル型の明示分岐があり、非定数文脈
  では正しかった。
- 近傍で化けていなかったもの (是正前から正しく、
  是正後も不変): void と非 void の比較
  (`g() == 1`、`1 == g()`、`g() == true`、
  `g() == 1.px`、`g() == 0`、`g() == gi()` は TH023)、
  単位型対非ゼロ多相スカラー (`1.px == 5`、`5 == 1.px`
  は TH038 優先)、ゼロ多相比較 `1.px == 0` の受理、
  bool 順序比較・bool 対 int・異なる単位型同士
  (TH023)、単項 `!g()`／`~g()`／`-g()`／`+g()`
  (TH024)、`g() && h()`／`g() & h()` (TH104)、
  `cast<int>(g())` (TH104)、動的式のみの定数要求
  (`tokens { const C = gi(); }` は TH044 のまま)。

## 是正内容

`kit/patched/fullpath.py` のみ (`_const_eval` 内
`combine_type` の冒頭):

- どちらかのオペランド型が幾何ハンドル型
  (`GEO_TYPES`: Selector／PointRef／EdgeRef／
  StemPair／VerticalStemPair／HorizontalStemPair／
  TokenRef) または `void` のとき、比較演算子なら
  TH023、それ以外の二項演算子なら TH104 を送出する。
  `_infer` の `combine` と同一の分岐であり、未知型
  (None) は従来どおり診断しない。
- これにより定数要求文脈でも式内部エラーが定数性
  違反 (TH044／TH041) に優先する。`_constexpr_check`
  と tape 長検証は既に TH023／TH104 を内部エラー
  として拾うため、呼び出し側の変更はない。新規診断
  コードなし。

正常入力バイト不変: Align のみ `9d2643200f39f2b7`、
tokens const bool 比較 `9d2643200f39f2b7`、tokens
ゼロ多相＋metrics `f1cac70ebdf399ce`、prep void
呼出文 `cfef2350f78106c5`、tape 長定数式
`71e60287da6cdd08` (いずれも先頭16桁、是正前実測と
一致)。

旧期待追随: なし。本対象 (定数文脈の void 同士比較
TH044 等) を期待する旧テストは見つからず、追随は
不要だった。期待緩和もない。

## テスト

新規 `kit/patched/test_compiler99_residual_b.py`
72/72 PASS。本対象 (tokens const の比較6演算子、
metrics／kerning／tokens val／tape 長／compose／
when 変位／raw_pt／Contour／stab interval・
displacement、入れ子4形)、同じ根 (void 算術7形＋
入れ子、metrics／tape 長の void 算術、幾何ハンドル
同型比較4種・同型算術・when 変位)、近傍不変
(void 対非 void 6形、TH038 優先2形、bool／単位型
比較3形、単項4形、&&／&／キャスト、ゼロ多相受理、
動的のみ TH044、非定数文脈2形)、残FAIL境界3形、
バイト不変5件 (ハッシュ照合込み) を含む。

関連回帰 (分母は各スイート単独、受け入れ31件は
触れていないため合算・報告しない):

- `kit/patched/test_k05_typecheck.py` 154/154、
  `test_ref6_e14.py` 189/189、`test_fullpath.py`
  39/39、`test_fullpath2.py` 50/50、`test_fullpath3.py`
  43/43 (いずれも exit 0、UNINTEGRATED 3件の FAIL
  表示は従来どおり)、`test_compiler98_residual_b.py`
  78/78、`test_refparser.py` 133/133。
- TH044 を含む他の kit スイート:
  `test_fail11_group2.py` 106/106、`test_fail7_e16.py`
  132/132、`test_promotion_c05_f01.py` 123/123、
  `test_promotion_d01.py` 130/130、
  `test_ref6_e12_e13.py` 278/278、
  `test_ref6_residual_fix.py` 39/39 (いずれも exit 0)。
  一方 `test_fail11_group1.py` は 131/132 (FAIL は
  D06-canonical-peak、int 除算／剰余のピーク値)、
  `test_promotion_e10_c08.py` は 27/29 (FAIL は
  E10-modify-cast の UPEM 変換) で exit 1 だった。
  いずれも本是正の分岐条件 (void／幾何ハンドル型
  オペランドの二項演算) に当たらない形であり、本是正
  によるものではないと判断するが、並行系統の作業中
  の可能性も含め統合側で確認されたい。modify 系には
  触れていない。

## 変更ファイル

- `kit/patched/fullpath.py`
- `kit/patched/test_compiler99_residual_b.py` (新規)
- `reports/compiler99-residual-b.md` (本報告)

ZIP・push は行っていない。受け入れ31件には触れて
いない。

## 残FAIL

- tape 長式内では局所幾何エイリアス・局所変数の型が
  tape 検証時点で未確定のため、式内部エラーが TH044
  に化ける形が残る (`tape<int, p == p>` の幾何同型
  比較だけでなく、`p == e`、`p == 1`、`!p`、px 変数
  `x == 1` の TH038、bool 変数同士の加算 TH104 も
  TH044)。これは段階順序 (型環境の構築前に tape 長を
  検証する) の問題で、`combine_type` の根とは別で
  あるため本系統では触れていない。void 関数呼出は
  戻り型が大域に確定するため tape 長でも是正済み。
- tape 識別子・関数識別子の値使用は定数文脈で
  TH044／TH010 に化ける (`tokens { const C = arr == arr; }`
  は TH044、`g == g` は TH010。非定数文脈では
  TH104／TH058)。`_const_eval` の primary が非第一級
  値を未知型・動的として返す根であり、本系統の対象外
  として継続する。
- 幾何メソッド呼出の void 同士比較は、定数文脈では
  コンテキスト禁止 TH022 が先行し、非定数文脈の
  `var b: bool = VerticalPair.Leftmost.AlignToGrid()
  == HorizontalBar.Middle.AlignToGrid();` は TH104
  (比較の TH023 ではない)。本系統では触れていない。
- 3.1 節の文脈列挙と TH023 登録説明の文面整合は
  仕様側の残FAILとして維持する (仕様本文には触れて
  いない)。
- UNINTEGRATED 3件ほか既知残FAILは継続する。
- GA・仕様凍結・完了宣言はしていない。rc64 凍結版と
  beta1 成果物は不変。serif 系 TH067 は緩和して
  いない。

## 統合担当への明記 (仕様変更履歴99への追記文案)

> compiler99 (系統B): 定数要求文脈で void 同士の比較
> が TH044 (compose オフセットでは TH041) に化ける
> 実装不整合を是正した。void 式をオペランドとする
> 比較演算は 3.4 節の除外句により TH023 であり、
> 3.4.3 節により式内部エラーとして定数性違反
> TH044／TH041 に優先するが、定数評価経路は同型比較
> を bool とみなしていたため、`tokens { const C =
> g() == h(); }` 等が TH044 になっていた。定数評価の
> 演算子型判定に型推論側と同じ分岐 (void／幾何
> ハンドル型オペランドは比較 TH023、それ以外の二項
> 演算 TH104) を置き、同じ根だった void 同士算術・
> void×int・幾何ハンドル同型比較／算術の TH044 化も
> 是正した (新規診断コードなし)。void と非 void の
> 比較、単位型対非ゼロ多相スカラーの TH038 優先、
> 単項 TH024 等は従来どおりである。正常入力の生成
> バイトは不変で、旧期待追随はない。tape 長式内の
> 局所型未確定による TH044 化、tape／関数識別子の
> 値使用の定数文脈での化け、3.1 節・TH023 登録説明の
> 文面整合は残FAILとして維持する。
