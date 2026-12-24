# コンパイラ compiler121 系統A 報告（2026-12-24）

残FAIL「cmap・kern・name 以外のテーブル内部部品の compile
上書き」（`reports/compiler120.md`・
`reports/compiler120-residual-a.md` の残FAIL）のうち、
複合グリフのコンポーネント（`GlyphComponent`）の compile
上書き・構築形・欄記述子を是正した。グリフ compile は
`compileComponents` 経由で各コンポーネントの `compile` の
戻り値をそのまま書き、判定は `glyphName`・`flags`・x/y・
アンカー点・`transform` を走査する。compile インスタンス
影（別オフセットを返す）・compile を上書きするサブクラス・
compile を持つ duck 構築形は全入口を受理し、判定で走査した
x=10 と保存内容が乖離していた（保存・再読込で x=999 へ
化ける）。例外・str を返す影と compile を持たない duck
構築形、状態依存の x・`transform` プロパティ、グリフ自体の
状態依存 `components` プロパティも全入口受理・保存内容
乖離か保存時未捕捉例外となっており、`transform=None` は
判定が「なし」と読むのに compile が `hasattr` で有りと読み
保存時未捕捉例外となっていた。判定では対象の compile・
記述子を呼ばず、実体が `GlyphComponent` であること、属性
取得の上書きと辞書差し替えがないこと、compile が正規
クラスのもの（同一オブジェクト・出自一致）であること、
compile と判定が読む欄のクラス記述子と `transform=None`
がないことを既存 `TH070`（新規診断なし）で確かめる。
本判定を迂回するグリフ自体の `components` 記述子も同じ
文面で止める。正常入力バイトは不変、旧期待追随なし、
期待緩和なし。GA・凍結・完了宣言ではない。UNINTEGRATED
3件ほか既知残FAILは未解消（FAIL表示を維持）。仕様変更
履歴121・統合回帰・ZIP・pushは統合担当が直列実施する。
仕様・STATUS・統合報告・kit/fullpath系・ga-leanには触れて
いない。serif系TH067緩和はユーザー裁定が必要なため触れて
いない。受け入れ31件は分母分離のため統合報告側で単独
実行する。

## 候補比較と選定理由

- 候補は「GSUB 配下等の内部部品 compile 上書き」「未知版
  `OS/2` 生バイト保持」「判定/保存経路で呼ばれないメソッド
  上書き」「出自まで偽る差し替え」だった。GSUB 配下・座標
  オブジェクト等は範囲が広く部品ごとの境界設計が要るため、
  内部部品の中でも cmap・kern サブテーブル・name レコード
  （compiler115・119・120）と同型で、判定が走査する内容
  （参照名・flags・x/y・アンカー点・transform）と保存段が
  呼ぶコンポーネント `compile` が1対1に対応する複合グリフの
  コンポーネントに絞った。実在フォントのコンポーネントは
  全て正規クラスそのものであるため（下記実測）、誤拒否なしに
  閉じられる。
- 未知版 `OS/2` 生バイト保持は、将来版の欄構成を現行の
  意味論で閉じると保持出力を壊し得るため compiler99 が
  意図して残した形であり、止める根拠が弱い。判定/保存経路で
  呼ばれないメソッド（コンポーネントの `getComponentInfo`・
  `decompile`・`toXML`・`fromXML`・`__eq__`・`__ne__` 影・
  上書き）は実測でも保存内容が正常形と一致し乖離がないため
  止めず、既存受理を維持した。出自まで偽る差し替えは判定
  材料自体を偽るもので、この境界では閉じられないため
  残FAILとした。

## 実測（是正前）

- 複合グリフ A が H を x=10 で参照する3グリフ合成フォント
  （`.notdef`・H・A）の展開済み構築形で測った。compile
  インスタンス影（x=999 のコンポーネントとして書く）・
  compile を上書きするサブクラス・compile を持つ duck
  構築形は `plan_bases`・`make_plan`・`apply_modify`・
  `generate_payload`・`program_from_source`（別グリフ H
  指定）の全入口を受理し、保存・再読込で x が 10 から 999
  へ化けた。例外を投げる影・str を返す影・compile を持た
  ない duck 構築形は全入口受理・保存時未捕捉
  `RuntimeError`/`TypeError`/`AttributeError` となった。
- 状態依存の x プロパティ（判定時は10・保存時は999）は
  保存・再読込で x=999、状態依存の `transform` プロパティ
  （判定時0.5倍・保存時1.5倍）は保存・再読込で1.5倍、
  状態依存のグリフ `components` プロパティ（判定時は
  x=10 の列・保存時は x=999 の列）は保存・再読込で x=999
  となった。`glyphName`・`flags` プロパティ、属性取得
  上書きサブクラス、`__dict__` サブクラスも全入口受理
  された。`transform=None` は全入口受理・保存時未捕捉
  `TypeError` となった。
- 上書きのないサブクラス、同一関数の compile 再代入、素の
  クラス属性の欄、`components` tuple、クラス属性の
  `components` 列、アンカー形・`transform` 0.5倍・float x、
  `getComponentInfo`・`decompile`・`__eq__` のみの上書きは
  全入口受理・保存内容が正常形と一致した（呼ばれない
  メソッド）。
- システムフォント1,845ファイル（ttf/otf）中 glyf 保有
  1,844件の全グリフを展開したところ、複合グリフ658,303件・
  コンポーネント1,160,574件は全て `GlyphComponent` そのもの
  だった。是正後に全1,844件で `_check_glyph_compile` を
  実行し、拒否0件を確認した。

## 是正内容

- `modify/modify_proto.py` に
  `_check_glyph_component_compile` を新設し、
  `_check_glyph_compile` 内でグリフ compile・補助メソッド
  判定の直後に全入口（`open_input`・`plan_bases`・
  `make_plan`・`apply_modify`・`generate_payload`・
  `program_from_source`）で部分変更前に判定する。対象は
  輪郭数-1（素の値。輪郭数自体が記述子の形も対象列が読める
  範囲で含む）のグリフの全コンポーネントで、実体が
  `GlyphComponent` のインスタンスであること（欄の形が
  読める duck 構築形だけを止める）、属性取得
  （`__getattribute__`/`__getattr__`）の上書きと辞書
  差し替えがないこと、compile のインスタンス影がなく
  クラスの compile が正規クラスのもの（同一オブジェクト）
  で関数の出自（`__module__`/`__qualname__`）が正規クラスと
  一致すること（正規クラス自体への差し替えも止める）、
  compile と判定が読む欄（`glyphName`・`flags`・`x`・`y`・
  `firstPt`・`secondPt`・`transform`）のクラス記述子が
  ないこと、`transform=None` でないことを既存 `TH070` で
  確かめる。本判定を迂回するグリフ自体の `components`
  記述子も同じ文面で止める（複合でない素の輪郭数では単純
  グリフの空列プロパティ等の既存受理を維持する）。判定では
  対象の compile・記述子を呼ばない（テストで未呼出を確認）。
- 欄欠落・範囲外・参照名不正・`components` が列でない/空・
  単純/輪郭数0/var複合（輪郭数-2以下）・生データ形・
  scale 系フラグと `transform=None` の併存等は既存の
  グリフ構造判定（compiler87・88）の文面・優先順を保つ
  ため本判定では除き、そちらへ委ねる（参照名ZZZ・
  `flags=70000`・`x=40000`・`components` None/空・duck 欄
  不正・`transform` 範囲外・scale フラグのみ・単純グリフに
  components・輪郭数-2の既存文面をテストで維持確認）。
  クラス属性の `components` 列（素の列）内のコンポーネント
  も判定対象とする。
- 未実体化の lazy 入力は glyf を実体化せず判定を省く
  （ファイル由来のコンポーネントに Python 上書きは生じ
  ない）。生データ形・上書きのないサブクラス・同一関数の
  クラス再代入・素のクラス属性の欄・`components` tuple・
  クラス属性の `components` 列・アンカー形・float x・
  予約 flags ビット・stub 形・対象限定入口
  （`extract_outline`・`cap_height_ref`）の既存受理は
  維持する。
- 正常入力バイトは不変である（合成正常入力の
  `modify_source` 出力ハッシュ
  `673015a6643118e7…`、DejaVuSans Modify Align の
  出力ハッシュ `a44655de8212…` は compiler83〜120
  と一致）。システムフォントの実測は上記のとおりで、
  誤拒否の追加なし・未捕捉例外の追加なし。
- 旧期待追随はなし。期待緩和はない。

## テスト

- 新規 `modify/test_compiler121_residual_a.py`
  144/144 PASS（分母は本スイート144件のみ）。
  上書き・構築形の全入口5件×5入口=25件、その他の
  上書き・構築形20件（例外影・str影、duck 4形、2件目・
  アンカー2件目、属性取得2形、欄プロパティ6形、
  `transform=None`、クラス属性列内の影、辞書サブクラス、
  出自偽装）、reader 残存1件、正規クラス差し替え1件、
  `apply_modify` 部分変更なし・compile 未呼出2件、
  既存グリフ構造診断文面維持12件、正常形14形×5入口=70件、
  生データ形・lazy・stub・対象限定入口6件、実フォント
  5件（複合展開 plan_bases 3件＋program 2件。
  LiberationSerif の program 経路は serif 系 TH067 の
  既存境界のため使わない）、出力バイト不変2件を含む。
- 関連回帰は下記のとおり実行し全て PASS（分母は
  各スイート単独、合算しない。UNINTEGRATED の FAIL
  表示は維持）:
  `modify/test_compiler87_k05b.py` 64/64、
  88k05a 96/96、88k05b 44/44、112残A 97/97、
  113残A 87/87、114残A 92/92、115残A 89/89、
  117残A 73/73、118残A 33/33、119残A 125/125、
  120残A 150/150、k05_modify_api 110/110、
  test_modify 74/74、integration 23/23、
  integration4 38/38、integration5 75/75
  （16スイート全 exit 0）。

## 仕様・文書（統合担当への明記）

- 仕様変更履歴121に、複合グリフのコンポーネントの compile
  上書き（インスタンス影・サブクラス・正規クラス自体への
  差し替え）・構築形（duck 形）・属性取得の上書き・辞書
  差し替え・compile と判定が読む欄（glyphName・flags・x・
  y・firstPt・secondPt・transform）のクラス記述子・
  transform=None が全入口で既存 `TH070` となること、判定
  では対象の compile・記述子を呼ばず正規クラスの compile
  そのもの（同一オブジェクト・出自一致）であることだけを
  確かめること、本判定を迂回するグリフ自体の components
  記述子も同じ文面で止めることを明記すること。従来は
  全入口受理され保存内容が走査内容と乖離した／保存時
  未捕捉例外となったこと、欄欠落・範囲外等の既存グリフ
  構造診断文面は不変であること、生データ形・単純・輪郭数0・
  var複合・lazy 未実体化・上書きのないサブクラス・同一
  関数の再代入・素のクラス属性の欄・components tuple・
  クラス属性の components 列・stub 形・対象限定入口の
  既存受理は維持すること、正常入力バイト不変、旧期待
  追随なしも併記すること。

## 変更ファイル

- `modify/modify_proto.py`
  （`_check_glyph_component_compile` 新設、
  `_check_glyph_compile` からの呼出と docstring 追記、
  `_check_table_entities` の docstring・呼出コメント追記、
  `GlyphComponent` の import）
- `modify/test_compiler121_residual_a.py`（新規）
- `reports/compiler121-residual-a.md`（本報告）

## 残FAIL

- 必須テーブル内容の構造不正全般の残り（未知版
  `OS/2` の生バイト保持、cmap・kern・name・複合
  コンポーネント以外のテーブル内部部品（GSUB 配下・座標
  オブジェクト等）の compile 上書き、判定/保存経路で
  呼ばれないメソッド（コンポーネントの
  `getComponentInfo`・`decompile`・`toXML`・`fromXML`・
  `__eq__`・`__ne__`、name レコードの `toUnicode` 等、
  kern・cmap サブテーブルの `decompile`・`toXML`・
  `fromXML` 等）の上書き、正規クラスでない cmap 実体の
  `decompile` 上書き、`tables` 列・cmap 辞書・
  `kernTables` 列・`kernTable` 辞書・`names` 列・
  `components` 列・`transform` 列のサブクラス上書き、
  出自まで偽る差し替え等の判定材料自体を偽るもの、タグと
  対応しない正規クラスの配置、生成側 post 名の正規化形
  そのもの、Modify 既知グリフ名との post 名照合等）。
- 既知残FAIL（UNINTEGRATED 3件、K04/K05/K06/K08 の
  未解消分、serif系TH067緩和の裁定待ち等）は本系統
  では触れていない。
- GA・凍結・完了宣言なし。rc64凍結版は不変。

## 仕様変更履歴121 追記文案

複合グリフのコンポーネントの compile 上書き
（インスタンス影・サブクラス・正規クラス自体への
差し替え）・構築形（duck 形）・属性取得の上書き・辞書
差し替え・compile と判定が読む欄（glyphName・flags・x・
y・firstPt・secondPt・transform）のクラス記述子・
transform=None は全入口で既存 TH070 となる。判定では
対象の compile・記述子を呼ばず、正規クラスの compile
そのもの（同一オブジェクト・出自一致）であることだけを
確かめる。本判定を迂回するグリフ自体の components
記述子も同じ文面で止める。従来は全入口受理され、保存
内容が判定で走査した参照名・flags・x/y・アンカー点・
transform と乖離した／保存時未捕捉例外となった。欄欠落・
範囲外等の既存グリフ構造診断文面は不変である。生データ
形・単純・輪郭数0・var複合・lazy 未実体化・上書きのない
サブクラス・同一関数のクラス再代入・素のクラス属性の欄・
components tuple・クラス属性の components 列・stub 形・
対象限定入口の既存受理は維持する。正常入力バイトは
不変、旧期待追随なし。
