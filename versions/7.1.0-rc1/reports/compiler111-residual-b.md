# compiler111 残FAIL修正 系統B 報告

担当: compiler110 残FAIL「Tokens.ZZ 左辺の既存 TH014」と
plain350/358 文面重なり周辺を、stab 例外左辺等で未知の
Tokens メンバー・未知大文字連鎖が現状どの診断になるか
仕様と照合して実測し、食い違う診断化けを是正した。
編集は kit/patched/ 配下のみ（modify 系・ga-lean・仕様本文・
生成表・STATUS・統合報告には触れていない。
仕様変更履歴は統合担当、文案は末尾）。
push・ZIP・回帰統合なし。GA・凍結・完了宣言はしていない。
serif 系 TH067 の緩和なし。新規診断コードなし。
正常入力の生成バイトは不変。
旧期待追随は是正対象そのものの4件のみ、期待緩和なし。

結論: Tokens.ZZ 左辺は TH014 でなく未知トークン TH005 が
正しく、あわせて宣言済みトークンの後続形の TH005 誤標識と
添字なし Contour 形の TH004 化けを TH014 へ是正した。
plain350/358 の重なりは拒否方向の振分け境界にとどまり、
受理・素通りはなく、裁定自体は残FAILとして維持する。

## 仕様照合

- 3.2.2 節 1 項: 中間エンティティ単独評価は TH014
  （Tokens 名前空間に対する未知トークン参照は
  TH005: UndefinedToken）。Contour に対するインデックス
  なしアクセス（Contour.Extremes 等）や呼出形式 Contour(0)
  も TH014。
- 5.6.2 節 6 項: exceptions 左辺は具象変位ターゲット
  （EdgeRef / PointRef）のみに限定され、TokenRef・
  トポロジー中間エンティティ・非セレクタ型式は TH014。
  構文・未定義識別子エラー（TH005 未知トークン／TH004
  存在しないセレクタ／TH059 等）を除いた左辺検証の優先は
  TH014 ＞ TH007 ＞ TH044 ＞ TH104。候補なし抽出は TH004、
  一意に決まらない場合は TH067。
- E16（3.7 節）: グリフ内でメンバーアクセスを伴う未知の
  大文字開始チェーン先頭（Foo.Bar）はセレクタ基底が閉じた
  集合に存在しない経路として TH004。Tokens.ident の
  未宣言・後方参照は TH005。raw_pt 裸使用はグリフ内 TH058。
- plain350 は 5.5.3 節冒頭（関数識別子を呼出位置以外で
  値として使用した場合は TH104）、plain358 は 5.5.3 節
  3 項（呼出を伴わず値または参照として記述した場合は
  TH058）で、対象が重なる。

## 実測（是正前）

- 診断化け1: stab 左辺 Tokens.ZZ・(Tokens.ZZ)・
  ((Tokens.ZZ))・tokens ブロックなしの Tokens.W は
  宣言済み Tokens.W と同じ TH014 だった。根は
  _chain_handle が Tokens.<name> を宣言有無によらず
  token_candidate とし、_parse_stab が一律 TH014 とした
  こと。Tokens.ZZ.Width 等の後続形は既に TH005 だった。
- 診断化け2: 宣言済みトークンの後続形 Tokens.W.Width・
  .Foo・.Outer・.AlignToGrid()・.Foo()・()・[0]・
  .Width.ConstrainTo(Tokens.W) は TH005 で、宣言済み
  トークンを未定義と誤標識していた（値文脈では TH059、
  文形では TH014。stab 左辺の既知非セレクタ形 xi.Foo・
  xi() は compiler110 で TH014）。
- 診断化け3: Contour.Extremes・Contour.Extremes.Top・
  Contour.Foo・Contour(0)（括弧形含む）は抽出 TH004 で、
  値文脈の TH014 と食い違っていた。
- 既に正しかった形: 未知大文字連鎖 Foo.Bar・
  Foo.Bar.Baz・Foo.Outer・Foo.AlignToGrid() は TH004、
  Foo 単独・foo.Bar・zz.Outer は TH010、Foo() は TH057、
  既知基底の未知メンバー VerticalPair.Foo・
  HorizontalBar.Foo・Baseline.Foo・Contour[0].Foo は
  TH014、宣言済み Tokens.W/C 単独は TH014、Tokens 単独・
  Tokens[0]・Tokens() は TH010、Contour[9].Extremes.Top
  は TH108。
- plain350/358: 関数識別子の値文脈（val f = my_fn、
  my_fn; 文、var x: int = my_fn、代入、引数 fvi(my_fn)、
  比較 my_fn == my_fn、算術、括弧形、my_fn.length /
  .foo / [0]、prep、fn return、tokens const、tape 長、
  compose オフセット、ConstrainTo 引数、stab 右辺）は
  一律 TH058 で受理はなかった。stab 例外左辺の my_fn・
  fv・(my_fn)・my_fn.Foo は 5.6.2 節 6 項の特定規則で
  TH014、tape 識別子の値使用は 3.3 節どおり TH104。
  raw_pt 裸形の stab 左辺は TH058（E16）で、関数名左辺
  TH014 との境界が残る。

## 是正内容

いずれも kit/patched/fullpath.py のみ。

- _stab_lhs_base_diag を追加: 左辺（括弧形含む）が
  Tokens.<name> 形なら、未宣言は TH005、宣言済みで
  後続メンバー/呼出/添字を伴う形は TH014 を返す
  （宣言済み単独形は従来の token_candidate TH014）。
  Contour の添字なしメンバー形・呼出形は TH014 を返す
  （Contour[i]... 形と裸の Contour は従来どおり）。
- _parse_stab: 上記分類を既存の非セレクタ TH014・
  抽出 TH004 より先に適用する。TH005 は名前解決
  フェーズのため compute 配置 TH046・AllowCorruptor
  欠如 TH047 より先立つ（zz の TH010、従来の
  Tokens.ZZ.Width TH005 と同じ順序）。prep/fn の TH022・
  複合の TH032、Contour 形の TH047 優先は不変。

## 正常入力バイト不変

compiler110 実測と一致（生成フォント全体の SHA-256
先頭16桁）: Align のみ 9d2643200f39f2b7、
stab 例外なし 462c6485d1f2a3da、
辺例外 6fe5f95a1289a550、別名例外 1beb387912978b8d、
raw_pt 例外 845c30c6e3425b82、
Baseline 例外 1e057acd32ec90ec、
Contour 例外 edcc4ad9a4ddcca8。

旧期待追随は compiler110 テストの是正対象4件のみ
（Tokens.ZZ TH014→TH005、Tokens.W.Width・
Tokens.W.AlignToGrid() TH005→TH014、
Contour.Extremes.Top TH004→TH014。同テストの説明文も
追随）。期待緩和なし。

## テスト

- 新規 kit/patched/test_compiler111_residual_b.py
  122/122 PASS。内訳: 未知トークン15件、宣言済み
  トークン13件、添字なし Contour 8件、近傍不変27件、
  優先・文脈11件、plain350/358 実測25件、正常近傍
  8件、バイト不変7件（ハッシュ照合込みで14件）。
- 関連回帰30スイート全 exit 0（UNINTEGRATED 3件の
  FAIL 表示は従来どおり）:
  test_compiler110_residual_b.py 116/116（旧期待追随後）、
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
  test_k06_stab.py／test_k06_round9.py／
  test_k06_round10.py／test_scope_diagnostics.py／
  test_fail11_group2.py／test_ref6_a06_c10_c11.py／
  test_ref6_e14.py／test_promotion_d01.py／
  test_k06_round2.py exit 0。
  受け入れ31件には触れていないため合算・報告しない。

## 変更ファイル

- kit/patched/fullpath.py（_stab_lhs_base_diag 追加、
  _parse_stab の Tokens/Contour 基底左辺分類）
- kit/patched/test_compiler111_residual_b.py（新規）
- kit/patched/test_compiler110_residual_b.py
  （是正対象4件の旧期待追随と説明文）
- reports/compiler111-residual-b.md（本報告）

ZIP・push は行っていない。

## 残FAIL

- Tokens.ZZ 左辺の既存 TH014 は本弾で閉じた。
- plain350（関数識別子の値使用 TH104）と plain358
  （値・参照記述 TH058）の文面重なりの裁定自体は
  残FAIL。実測では値文脈は一律 TH058、stab 左辺は
  TH014 で受理はなく、重なりは拒否方向の振分け境界に
  とどまる。どちらへ寄せるかは仕様裁定が必要で、
  本弾では変更していない。raw_pt 裸形の stab 左辺
  TH058（E16）と関数名左辺 TH014（5.6.2 節 6 項）の
  境界も同じく裁定事項として残る。
- 不適合レシーバのメソッド呼出同士の比較の振分け、
  幾何ヘッドを含む tape 長式の TH022 優先、大域 tape
  前方 .length の TH044、DEPTH証明の残り、3.1 節・
  TH023 登録説明の文面整合は従来どおり残FAIL。
- UNINTEGRATED 3件ほか既知残FAILは継続する。
- GA・仕様凍結・完了宣言はしていない。rc64 凍結版と
  beta1 成果物は不変。serif 系 TH067 は緩和して
  いない。

## 統合担当への明記（仕様変更履歴111への追記文案）

> compiler111（系統B）: stab 例外左辺の未知 Tokens
> メンバーとセレクタ基底形の診断を是正した。
> Tokens.ZZ 等の未宣言トークンを左辺に指定すると
> 宣言済みトークンと同じ TH014 になっており（3.2.2 節
> 1 項・5.6.2 節 6 項の未定義識別子 TH005: UndefinedToken
> が正しい）、宣言済みトークンの後続形
> Tokens.W.Width / .AlignToGrid() 等は TH005 と
> 誤標識され、添字なし Contour 形
> Contour.Extremes.Top / Contour.Foo / Contour(0) は
> 抽出 TH004 に化けていた（3.2.2 節の TH014）。
> _parse_stab で左辺を分類し、Tokens.<未宣言> を
> TH005、宣言済みトークンの後続形と添字なし Contour
> 形を TH014 とした（括弧形含む。未知大文字連鎖
> Foo.Bar の存在しないセレクタ基底 TH004、宣言済み
> トークン単独の TH014、文脈禁止 TH022/TH032・配置
> TH047 等の優先は不変、新規診断コードなし）。
> 正常入力の生成バイトは不変。旧期待追随は
> compiler110 テストの是正対象4件のみ。plain350
> （関数識別子の値使用 TH104）と plain358（値・参照
> 記述 TH058）の文面重なりは、実測では値文脈一律
> TH058・stab 左辺 TH014 で受理がなく拒否方向の
> 振分け境界にとどまるため、裁定自体は残FAILとして
> 維持する。
