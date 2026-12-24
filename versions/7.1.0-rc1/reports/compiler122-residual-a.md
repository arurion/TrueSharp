# コンパイラ compiler122 系統A 報告（2026-12-24）

残FAIL「cmap・kern・name・複合コンポーネント以外のテーブル
内部部品の compile 上書き」（`reports/compiler121.md`・
`reports/compiler121-residual-a.md` の残FAIL）のうち、
単純グリフの座標列（`GlyphCoordinates`）の上書き・構築形・
`_a` の形を是正した。グリフ compile は
`compileCoordinates` 経由で座標列の `copy` の戻り値を
丸め・デルタ化して書き、判定は `coordinates` の件数と
`_a` の値を走査する。copy インスタンス影（別座標を返す）・
copy を上書きするサブクラスは全入口を受理し、判定で
走査した x=100 と保存内容が乖離していた（保存・再読込で
x=999 へ化ける）。例外・str を返す影、状態依存の `_a`・
`coordinates` 記述子、`__len__`・`__getitem__`・
`__iter__`・`calcBounds`・`calcIntBounds`・`array` の
上書き、属性取得の上書き・辞書差し替えも全入口受理・
保存内容乖離か保存時未捕捉例外となっていた。形の読める
duck・点列構築形は `program_from_source` を受理し保存
内容が乖離した。`_a` が list・tuple の形は全入口受理、
`array('f')` 等 float64 でない配列は全入口受理・保存時
未捕捉 `TypeError`、`_a` 欠落・None は全入口で未捕捉
例外となっていた。判定では対象のメソッド・記述子を
呼ばず、実体が `GlyphCoordinates` であること（形が読める
duck・点列形のみ止め、形不正は既存グリフ構造診断へ委ね
文面維持）、属性取得上書き・辞書差し替えなし、保存・判定
経路が原座標列へ呼ぶメソッドが正規クラスの同一
オブジェクト・出自一致（正規クラス自体の差し替えも
止める）、`__iter__` の追加・上書きと `array`・`_a` の
クラス記述子なし、`_a` が float64 配列であることを
既存 `TH070` で確かめる。本判定を迂回するグリフ自体の
`coordinates` 記述子も同じ文面で止める。生データ形・
複合・輪郭数0・var複合・lazy未実体化・上書きなし
サブクラス・同一関数再代入・クラス属性 coordinates／
`_a`・stub・対象限定入口の既存受理は維持。正常入力
バイト不変、旧期待追随なし。GA・凍結・完了宣言では
ない。UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示を
維持）。仕様変更履歴122・統合回帰・ZIP・pushは統合担当が
直列実施する。仕様・STATUS・統合報告・kit/fullpath系・
ga-leanには触れていない。serif系TH067緩和はユーザー
裁定が必要なため触れていない。受け入れ31件は分母分離の
ため統合報告側で単独実行する。

## 候補比較と選定理由

- 候補は「GSUB 配下等の内部部品 compile 上書き」「未知版
  `OS/2` 生バイト保持」「判定/保存経路で呼ばれないメソッド
  上書き」「出自まで偽る差し替え」だった。GSUB 配下は
  部品の木が広く境界設計が要るため、内部部品の中でも
  cmap・kern サブテーブル・name レコード・複合
  コンポーネント（compiler115・119・120・121）と同型で、
  判定が走査する内容（件数・`_a` の値）と保存段が呼ぶ
  座標列 `copy` が1対1に対応する単純グリフの座標列に
  絞った。残FAILにも「座標オブジェクト等の compile
  上書き」と明記されていた。実在フォントの座標列は全て
  正規クラスそのもので `_a` は `array('d')` であるため
  （下記実測）、誤拒否なしに閉じられる。
- 未知版 `OS/2` 生バイト保持は、将来版の欄構成を現行の
  意味論で閉じると保持出力を壊し得るため compiler99 が
  意図して残した形であり、止める根拠が弱い。原座標列へ
  呼ばれないメソッド（`toInt`・`absoluteToRelative`・
  `translate`・`scale`・`transform`・`append`・
  `extend`・`__setitem__`・`__eq__` 等の影・上書き）は
  実測でも保存内容が正常形と一致し乖離がないため止めず、
  既存受理を維持した（`toInt`・`absoluteToRelative` は
  copy の戻り値である正規クラスへ呼ばれる）。出自まで
  偽る差し替えは判定材料自体を偽るもので、この境界では
  閉じられないため残FAILとした。

## 実測（是正前）

- 単純グリフ H（x=100..900）を持つ3グリフ合成フォント
  （`.notdef`・H・A）の展開済み構築形で測った。copy
  インスタンス影（x=999..1799 の座標列を返す）・copy を
  上書きするサブクラスは `plan_bases`・`make_plan`・
  `apply_modify`・`generate_payload`・
  `program_from_source`（別グリフ A 指定）の全入口を
  受理し、保存・再読込で x が 100 から 999 へ化けた。
  例外を投げる影・str を返す影は全入口受理・保存時
  未捕捉 `RuntimeError`/`AttributeError` となった。
- 状態依存の `_a` プロパティ、状態依存のグリフ
  `coordinates` プロパティ、`__len__`・`__getitem__`・
  `__iter__`・`calcBounds`・`calcIntBounds`・`array` の
  上書き、属性取得上書きサブクラス、`__dict__`
  サブクラスも全入口受理された。形の読める duck 構築形
  （`_a` あり）と点列 list 構築形は `program_from_source`
  を受理し、保存・再読込で x=999 へ化けるか保存時
  未捕捉例外となった（他入口は既存グリフ構造診断の
  TH070）。`_a` が list（別座標）・tuple の形は全入口
  受理・保存内容が判定の想定と乖離し、`array('f')` は
  全入口受理・保存時未捕捉 `TypeError`、`_a` 欠落・
  None は全入口で未捕捉 `AttributeError`/`TypeError`
  となった。`_a` 配列サブクラス（`__getitem__` 上書き）
  は `apply_modify` で未捕捉 `TypeError`、他入口は受理
  された。
- 上書きのないサブクラス、同一関数の copy 再代入、素の
  クラス属性の coordinates・`_a`、float 座標、
  `toInt` 等の影・上書きのみは全入口受理・保存内容が
  正常形と一致した（原座標列へ呼ばれないメソッド）。
- システムフォント1,845ファイル（ttf/otf）中 glyf 保有
  1,844件の全グリフを展開したところ、単純グリフ
  1,151,585件・点52,933,281件の座標列は全て
  `GlyphCoordinates` そのもので `_a` は全て
  `array('d')` だった。是正後に全1,844件で
  `_check_glyph_compile` を実行し、拒否0件を確認した。

## 是正内容

- `modify/modify_proto.py` に
  `_check_glyph_coordinates_compile` を新設し、
  `_check_glyph_compile` 内でグリフ compile・補助
  メソッド判定とコンポーネント判定の直後に全入口
  （`open_input`・`plan_bases`・`make_plan`・
  `apply_modify`・`generate_payload`・
  `program_from_source`）で部分変更前に判定する。対象は
  輪郭数正（素の値。輪郭数自体が記述子の形も対象が
  読める範囲で含む）のグリフの `coordinates` で、実体が
  `GlyphCoordinates` のインスタンスであること（形の
  読める duck・点列構築形だけを止める）、属性取得
  （`__getattribute__`/`__getattr__`）の上書きと辞書
  差し替えがないこと、保存・判定経路が原座標列へ呼ぶ
  `copy`・`__len__`・`__getitem__`・`calcBounds`・
  `calcIntBounds` のインスタンス影がなくクラスの各
  メソッドが正規クラスのもの（同一オブジェクト）で
  関数の出自（`__module__`/`__qualname__`）が正規
  クラスと一致すること（正規クラス自体への差し替えも
  止める）、`__iter__` の追加・上書きと `array`・`_a`
  のクラス記述子がないこと、`_a` が欠落でなく float64
  配列（`array('d')` そのもの）であることを既存
  `TH070` で確かめる。本判定を迂回するグリフ自体の
  `coordinates` 記述子も同じ文面で止める（単純でない
  素の輪郭数では複合・輪郭数0の空列プロパティ等の
  既存受理を維持する）。判定では対象のメソッド・記述子
  を呼ばない（テストで未呼出を確認）。通常形
  （正規クラスそのもの・辞書が `_a` のみ・float64
  配列）は正規クラスの出自確認だけで素早く通し、判定
  費用を増やさない。
- 欠落・None・str・件数違い・NaN・デルタ超過・
  endPts／flags 不整合・複合／輪郭数0への coordinates
  付着・var複合等は既存のグリフ構造判定
  （compiler87・88）の文面・優先順を保つため本判定では
  除き、そちらへ委ねる（上記14形の既存文面をテストで
  維持確認）。クラス属性の `coordinates` 内の座標列も
  判定対象とする。
- 未実体化の lazy 入力は glyf を実体化せず判定を省く
  （ファイル由来の座標列に Python 上書きは生じない）。
  生データ形・上書きのないサブクラス・同一関数のクラス
  再代入・素のクラス属性の coordinates・`_a`・float
  座標・座標列への余分属性・stub 形・対象限定入口
  （`extract_outline`・`cap_height_ref`）の既存受理は
  維持する。
- 正常入力バイトは不変である（合成正常入力の
  `modify_source` 出力ハッシュ
  `673015a6643118e7…`、DejaVuSans Modify Align の
  出力ハッシュ `a44655de8212…` は compiler83〜121
  と一致）。システムフォントの実測は上記のとおりで、
  誤拒否の追加なし・未捕捉例外の追加なし。
- 旧期待追随はなし。期待緩和はない。

## テスト

- 新規 `modify/test_compiler122_residual_a.py`
  126/126 PASS（分母は本スイート126件のみ）。
  上書き・構築形の全入口5件×5入口=25件、その他の
  上書き・構築形24件（例外影・str影、duck クラス・
  点列 tuple、`__len__`・`__getitem__`・`__iter__`・
  `calcBounds`・`calcIntBounds` 上書き、calcBounds 影、
  array・状態依存 `_a` プロパティ、`_a` list・tuple・
  `array('f')`・配列サブクラス・欠落・None、属性取得
  2形、辞書サブクラス、出自偽装、クラス属性
  coordinates 内の影、別グリフの影）、reader 残存1件、
  正規クラス差し替え1件、`apply_modify` 部分変更なし・
  copy 未呼出2件、既存グリフ構造診断文面維持14件、
  正常形9形×5入口=45件、複合 coordinates プロパティ
  空列1件、生データ形・lazy・stub・対象限定入口6件、
  実フォント5件（単純展開 plan_bases 3件＋program
  2件。LiberationSerif の program 経路は serif 系
  TH067 の既存境界のため使わない）、出力バイト不変
  2件を含む。
- 関連回帰は下記のとおり実行し全て PASS（分母は
  各スイート単独、合算しない。UNINTEGRATED の FAIL
  表示は維持）:
  `modify/test_compiler85_k05b.py` 35/35、
  86k05b 43/43、87k05b 64/64、88k05a 96/96、
  88k05b 44/44、113残A 87/87、114残A 92/92、
  115残A 89/89、119残A 125/125、120残A 150/150、
  121残A 144/144、k05_modify_api 110/110、
  test_modify 74/74、integration 23/23、
  integration4 38/38、integration5 75/75
  （16スイート全 exit 0）。

## 仕様・文書（統合担当への明記）

- 仕様変更履歴122に、単純グリフの座標列の copy 等
  （copy・__len__・__getitem__・calcBounds・
  calcIntBounds）の上書き（インスタンス影・サブクラス・
  正規クラス自体への差し替え）・構築形（duck・点列形）・
  属性取得の上書き・辞書差し替え・__iter__ の追加・
  上書きと array・_a のクラス記述子・_a が float64
  配列でない形（list・tuple・array('f') 等・欠落・
  None）が全入口で既存 `TH070` となること、判定では
  対象のメソッド・記述子を呼ばず正規クラスのメソッド
  そのもの（同一オブジェクト・出自一致）であることと
  _a が array('d') そのものであることだけを確かめる
  こと、本判定を迂回するグリフ自体の coordinates
  記述子も同じ文面で止めることを明記すること。従来は
  全入口受理され保存内容が走査内容と乖離した／保存時・
  入口内の未捕捉例外となったこと、欠落・件数違い等の
  既存グリフ構造診断文面は不変であること、生データ形・
  複合・輪郭数0・var複合・lazy 未実体化・上書きのない
  サブクラス・同一関数の再代入・素のクラス属性の
  coordinates・_a・float 座標・stub 形・対象限定入口の
  既存受理は維持すること、正常入力バイト不変、旧期待
  追随なしも併記すること。

## 変更ファイル

- `modify/modify_proto.py`
  （`_check_glyph_coordinates_compile` 新設、
  `_check_glyph_compile` からの呼出と docstring 追記、
  `_check_table_entities` の docstring・呼出コメント
  追記）
- `modify/test_compiler122_residual_a.py`（新規）
- `reports/compiler122-residual-a.md`（本報告）

## 残FAIL

- 必須テーブル内容の構造不正全般の残り（未知版
  `OS/2` の生バイト保持、cmap・kern・name・複合
  コンポーネント・単純グリフ座標列以外のテーブル内部
  部品（GSUB 配下・endPts／flags 列等）の compile
  上書き、判定/保存経路で呼ばれないメソッド（座標列の
  `toInt`・`absoluteToRelative`・`translate`・
  `scale`・`transform`・`append`・`extend`・
  `__setitem__`・`__eq__` 等、コンポーネントの
  `getComponentInfo`・`decompile`・`toXML`・`fromXML`・
  `__eq__`・`__ne__`、name レコードの `toUnicode` 等、
  kern・cmap サブテーブルの `decompile`・`toXML`・
  `fromXML` 等）の上書き、正規クラスでない cmap 実体の
  `decompile` 上書き、`tables` 列・cmap 辞書・
  `kernTables` 列・`kernTable` 辞書・`names` 列・
  `components` 列・`transform` 列・`endPtsOfContours`
  列・`flags` 列のサブクラス上書き、出自まで偽る
  差し替え等の判定材料自体を偽るもの、タグと対応しない
  正規クラスの配置、生成側 post 名の正規化形そのもの、
  Modify 既知グリフ名との post 名照合等）。
- 既知残FAIL（UNINTEGRATED 3件、K04/K05/K06/K08 の
  未解消分、serif系TH067緩和の裁定待ち等）は本系統
  では触れていない。
- GA・凍結・完了宣言なし。rc64凍結版は不変。

## 仕様変更履歴122 追記文案

単純グリフの座標列の copy 等（copy・__len__・
__getitem__・calcBounds・calcIntBounds）の上書き
（インスタンス影・サブクラス・正規クラス自体への
差し替え）・構築形（duck・点列形）・属性取得の上書き・
辞書差し替え・__iter__ の追加・上書きと array・_a の
クラス記述子・_a が float64 配列でない形（list・
tuple・array('f') 等・欠落・None）は全入口で既存
TH070 となる。判定では対象のメソッド・記述子を呼ばず、
正規クラスのメソッドそのもの（同一オブジェクト・出自
一致）であることと _a が array('d') そのものである
ことだけを確かめる。本判定を迂回するグリフ自体の
coordinates 記述子も同じ文面で止める。従来は全入口
受理され、保存内容が判定で走査した件数・座標値と乖離
した／保存時・入口内の未捕捉例外となった。欠落・件数
違い等の既存グリフ構造診断文面は不変である。生データ
形・複合・輪郭数0・var複合・lazy 未実体化・上書きの
ないサブクラス・同一関数のクラス再代入・素のクラス
属性の coordinates・_a・float 座標・stub 形・対象限定
入口の既存受理は維持する。正常入力バイトは不変、
旧期待追随なし。
