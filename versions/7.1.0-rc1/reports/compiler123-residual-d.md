# コンパイラ compiler123 系統D 報告（2026-12-24）

残FAIL「GSUB 配下・endPts/flags 列等の内部部品 compile
上書き」（`reports/compiler122.md`・
`reports/compiler122-residual-a.md` の残FAIL）のうち、
単純グリフの `endPtsOfContours`・`flags` 列の
サブクラス上書き、グリフ自体の同欄記述子、列要素
（int サブクラス）の演算上書きを是正した。グリフ
compile は `compileCoordinates` 経由で endPts を反復
して書き flags を `compileDeltasGreedy` で反復し、
判定は両列の件数・反復・添字を走査する。状態依存の
`__iter__` を持つ列サブクラス・状態依存の同欄記述子は
全入口を受理し、判定で走査した endPts=[3]・
flags=[1,1,1,1] と保存内容が乖離していた（保存・
再読込で endPts=[1] へ化けて座標が壊れる／flags が
全て off-curve へ化ける）。`__getitem__`・`__len__`・
`__bool__` の上書き、flags 要素の `__or__` 上書きも
全入口受理・保存内容乖離となった。判定では対象の
メソッド・記述子を呼ばず、列の反復・添字・件数が
基底列そのものの振る舞いであることだけを既存
`TH070` で確かめる。あわせて座標列判定が endPts 列
サブクラスを「読めない形」として委ね座標列判定自体を
迂回していた形も、基底クラスの素の値で点数を読むよう
寄せた（上書きメソッドは呼ばない）。欠落・件数違い等の
既存グリフ構造診断文面は不変。生データ形・複合・
輪郭数0・var複合・lazy未実体化・上書きのない列
サブクラス・同一メソッドの再代入・素のクラス属性の列・
tuple・array 形の endPts、bytes・list・tuple・array
形の flags、上書きのない int サブクラス要素、呼ばれ
ないメソッドの上書き・列へのインスタンス影・stub形・
対象限定入口の既存受理は維持。正常入力バイト不変、
旧期待追随なし。GA・凍結・完了宣言ではない。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示を
維持）。仕様変更履歴123・統合回帰・ZIP・pushは統合
担当が直列実施する。仕様・STATUS・統合報告・kit/
fullpath系・ga-leanには触れていない。serif系TH067
緩和はユーザー裁定が必要なため触れていない。受け入れ
31件は分母分離のため統合報告側で単独実行する。

## 候補比較と選定理由（系統Aとの分離）

- 担当候補は「未知版 `OS/2` 生バイト保持」「呼ばれない
  メソッド上書き」「出自まで偽る差し替え」「endPts/
  flags 列等の内部部品 compile 上書き」だった。系統Aは
  GSUB 配下担当であるため、GSUB・GPOS 等の配下部品
  には触れず、グリフ内部部品である endPts/flags 列を
  選んだ。編集箇所も `modify/modify_proto.py` のグリフ
  compile 判定域（座標列判定・`_check_glyph_compile`）
  のみで、系統Aの GSUB 判定域とは重ならないことを
  着手時・統合後の双方で確認した。
- 未知版 `OS/2` 生バイト保持は compiler99 が意図して
  残した形で止める根拠が弱く、呼ばれないメソッド
  上書きは保存内容と乖離せず、出自まで偽る差し替えは
  この境界では閉じられないため、いずれも残FAILとして
  維持した。endPts/flags 列は判定が走査する内容と
  保存段が反復する内容が1対1に対応し、実在フォントの
  endPts は全て list、flags は全て bytearray、要素は
  全て素の int であるため（下記実測）、誤拒否なしに
  閉じられる。

## 実測（是正前）

- 単純グリフ H（endPts=[3]、flags=[1,1,1,1]）を持つ
  3グリフ合成フォント（`.notdef`・H・A）の展開済み
  構築形で測った。状態依存の `__iter__`（判定中は
  正常列、後で endPts=[1]／flags=[0,0,0,0] を返す）
  を持つ endPts list サブクラス・flags bytearray／
  list サブクラスは `plan_bases`・`make_plan`・
  `apply_modify`・`generate_payload`・
  `program_from_source`（別グリフ A 指定）の全入口を
  受理し、入口によっては保存・再読込で flags が
  [0,0,0,0] へ化けた。状態依存の endPts／flags
  プロパティも全入口受理され、保存・再読込で
  endPts=[1]・座標破損／flags 全 off-curve へ化ける
  形を確認した。`__getitem__` が別値を返す endPts
  サブクラスは `program_from_source` を受理し保存
  内容が乖離した（他入口は既存構造診断 TH070）。
  flags 要素の `__or__` 上書き（0を返す int
  サブクラス）は全入口受理・保存内容が壊れた。
- 上書きのない列サブクラス、tuple・array 形の
  endPts、bytes・tuple・array 形の flags は全入口
  受理・保存内容が正常形と一致した。ただし上書きの
  ない endPts サブクラスでは座標列判定が「endPts が
  読めない形」として委ねるため、座標列 copy 影が
  座標列判定を迂回する形も確認した。
- システムフォント1,845ファイル（ttf/otf）中 glyf
  保有1,844件の全グリフを展開したところ、単純グリフ
  1,151,585件の endPts は全て list、flags は全て
  bytearray、endPts 要素2,267,719件は全て素の int
  だった。是正後に全1,844件で `_check_glyph_compile`
  を実行し、拒否0件を確認した。

## 是正内容

- `modify/modify_proto.py` に
  `_check_glyph_contour_sequences_compile` を新設し、
  `_check_glyph_compile` 内でグリフ compile・補助
  メソッド判定、コンポーネント判定、座標列判定の直後に
  全入口（`open_input`・`plan_bases`・`make_plan`・
  `apply_modify`・`generate_payload`・
  `program_from_source`）で部分変更前に判定する。
  対象は輪郭数正（素の値。輪郭数自体が記述子の形も
  対象が読める範囲で含む）のグリフの
  `endPtsOfContours`・`flags` で、グリフ自体の同欄
  記述子がないこと、列サブクラスの `__iter__`・
  `__getitem__`・`__len__` が基底列（endPts は
  list・tuple・array、flags は bytes・bytearray・
  list・tuple・array）のもの（同一オブジェクト）で
  `__bool__` の追加がないこと、list・tuple 要素の
  int サブクラスが判定・保存の呼ぶ演算
  （`__index__`・`__or__`・`__ror__`・`__and__`・
  `__rand__`・`__eq__`・`__ne__`・`__lt__`・
  `__le__`・`__gt__`・`__ge__`・`__add__`・
  `__radd__`）を上書きしていないことを既存 `TH070`
  で確かめる。判定では対象のメソッド・記述子を呼ばない
  （テストで `__iter__` 未呼出を確認）。
- 座標列判定（`_check_glyph_coordinates_compile`）の
  点数読みは、endPts が列サブクラスの場合も基底
  クラスの `__getitem__`・`__len__` で素の値を読む
  ようにした（上書きメソッドは呼ばない）。これにより
  上書きのない endPts サブクラス＋座標列 copy 影の
  迂回も閉じた。
- 欠落・None・str・件数違い・bool要素・符号化ビット・
  複合／輪郭数0への列付着・var複合等は既存のグリフ
  構造判定（compiler87・88）の文面・優先順を保つため
  本判定では除き、そちらへ委ねる（上記15形の既存文面
  をテストで維持確認。endPts 件数違い1形は loca 区間
  診断が先行する既存文面のまま）。クラス属性の列も
  判定対象とする。
- 未実体化の lazy 入力は glyf を実体化せず判定を省く
  （ファイル由来の列に Python 上書きは生じない）。
  生データ形・上書きのない列サブクラス・同一メソッドの
  再代入・素のクラス属性の列・tuple・array 形の
  endPts、bytes・list・tuple・array 形の flags、
  上書きのない int サブクラス要素、呼ばれないメソッド
  （`__contains__`・`__reversed__`・`append` 等）の
  上書き、列へのインスタンス影（特殊メソッドは型で
  解決され影は呼ばれない）、複合・輪郭数0の同欄
  プロパティ空列、stub形・対象限定入口
  （`extract_outline`・`cap_height_ref`）の既存受理は
  維持する。
- 正常入力バイトは不変である（合成正常入力の
  `modify_source` 出力ハッシュ
  `673015a6643118e7…`、DejaVuSans Modify Align の
  出力ハッシュ `a44655de8212…` は compiler83〜122
  と一致）。システムフォントの実測は上記のとおりで、
  誤拒否の追加なし・未捕捉例外の追加なし。
- 旧期待追随はなし。期待緩和はない。

## テスト

- 新規 `modify/test_compiler123_residual_d.py`
  124/124 PASS（分母は本スイート124件のみ）。
  上書き・記述子の全入口5形×5入口=25件、その他の
  上書き16件（`__getitem__`・`__len__`・`__bool__`、
  tuple・bytes・array 列、要素演算上書き4形、クラス
  属性列内の上書き、別グリフの上書き、上書きなし
  endPts サブクラス＋copy影の迂回閉塞）、reader
  残存1件、`apply_modify` 部分変更なし・`__iter__`
  未呼出2件、既存グリフ構造診断文面維持15件、正常形
  10形×5入口=50件、複合・輪郭数0プロパティ空列2件、
  生データ形・lazy・stub・対象限定入口6件、実フォント
  5件（単純展開 plan_bases 3件＋program 2件。
  LiberationSerif の program 経路は serif系 TH067 の
  既存境界のため使わない）、出力バイト不変2件を含む。
- 関連回帰は下記のとおり実行し全て PASS（分母は
  各スイート単独、合算しない。UNINTEGRATED の FAIL
  表示は維持）:
  `modify/test_compiler85_k05b.py` 35/35、
  86k05b 43/43、87k05b 64/64、88k05a 96/96、
  88k05b 44/44、113残A 87/87、114残A 92/92、
  115残A 89/89、119残A 125/125、120残A 150/150、
  121残A 144/144、122残A 126/126、
  k05_modify_api 110/110、test_modify 74/74、
  integration 23/23、integration4 38/38、
  integration5 75/75
  （17スイート全 exit 0）。

## 仕様・文書（統合担当への明記）

- 仕様変更履歴123に、単純グリフの endPtsOfContours・
  flags 列のサブクラス上書き（`__iter__`・
  `__getitem__`・`__len__`・`__bool__` 追加）、
  グリフ自体の同欄記述子、列要素（int サブクラス）の
  演算上書きが全入口で既存 `TH070` となること、判定
  では対象のメソッド・記述子を呼ばず基底列そのものの
  振る舞いであることだけを確かめること、座標列判定の
  点数読みが endPts 列サブクラスでも基底クラスの素の
  値で行われ座標列判定の迂回が閉じたことを明記する
  こと。従来は全入口受理され保存内容が走査内容と
  乖離したこと、欠落・件数違い等の既存グリフ構造診断
  文面は不変であること、生データ形・複合・輪郭数0・
  var複合・lazy未実体化・上書きのない列サブクラス・
  同一メソッドの再代入・素のクラス属性の列・
  tuple・array 形の endPts、bytes・list・tuple・
  array 形の flags、上書きのない int サブクラス要素・
  呼ばれないメソッドの上書き・列へのインスタンス影・
  stub形・対象限定入口の既存受理は維持すること、
  正常入力バイト不変、旧期待追随なしも併記すること。

## 変更ファイル

- `modify/modify_proto.py`
  （`_check_glyph_contour_sequences_compile` 新設、
  `_check_glyph_compile` からの呼出と docstring 追記、
  `_check_glyph_coordinates_compile` の endPts 点数
  読みを基底クラス経由へ。GSUB 関連域には触れて
  いない）
- `modify/test_compiler123_residual_d.py`（新規）
- `reports/compiler123-residual-d.md`（本報告）

## 残FAIL

- 必須テーブル内容の構造不正全般の残り（未知版
  `OS/2` の生バイト保持、GSUB 配下等の他のテーブル
  内部部品（系統A担当分を除く）の compile 上書き、
  `components` 列・`transform` 列・`tables` 列・
  cmap 辞書・`kernTables` 列・`kernTable` 辞書・
  `names` 列等の他の列・辞書サブクラス上書き、判定/
  保存経路で呼ばれないメソッド（endPts/flags 列の
  `__contains__`・`__reversed__`・`append` 等を含む）
  の上書き、出自・`__class__` まで偽る差し替え等の
  判定材料自体を偽るもの、タグと対応しない正規
  クラスの配置、生成側 post 名の正規化形そのもの、
  Modify 既知グリフ名との post 名照合等）。
- 既知残FAIL（UNINTEGRATED 3件、K04/K05/K06/K08 の
  未解消分、serif系TH067緩和の裁定待ち等）は本系統
  では触れていない。
- GA・凍結・完了宣言なし。rc64凍結版は不変。
  beta1成果物ZIPは不変（本系統では作成・上書きして
  いない）。

## 仕様変更履歴123 追記文案

単純グリフの endPtsOfContours・flags 列のサブクラス
上書き（__iter__・__getitem__・__len__・__bool__
追加）、グリフ自体の同欄記述子、列要素（int
サブクラス）の演算上書きは全入口で既存 TH070 となる。
判定では対象のメソッド・記述子を呼ばず、基底列
そのものの振る舞いであることだけを確かめる。座標列
判定の点数読みは endPts 列サブクラスでも基底クラスの
素の値で行われ、座標列判定の迂回は閉じた。従来は
全入口受理され、保存内容が判定で走査した輪郭・
on-curve と乖離した。欠落・件数違い等の既存グリフ
構造診断文面は不変である。生データ形・複合・輪郭数0・
var複合・lazy未実体化・上書きのない列サブクラス・
同一メソッドの再代入・素のクラス属性の列・tuple・
array 形の endPts、bytes・list・tuple・array 形の
flags、上書きのない int サブクラス要素・呼ばれない
メソッドの上書き・列へのインスタンス影・stub形・
対象限定入口の既存受理は維持する。正常入力バイトは
不変、旧期待追随なし。
