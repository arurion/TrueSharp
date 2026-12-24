# コンパイラ compiler124 系統A 報告（2026-12-24）

残FAIL「GSUB・GPOS・GDEF 以外の BaseTTXConverter
配下の内部部品 compile 上書き」（`reports/compiler123.md`・
`reports/compiler123-residual-a.md` の残FAIL）のうち、
同じ otTables の木を持つ BASE・JSTF・MATH・STAT・
HVAR・VVAR・MVAR 配下の内部部品の compile 上書き・
構築形を是正した。テーブル compile は配下の各部品の
compile を再帰的に呼び、部品は ensureDecompiled・
preWrite・getConverters・writeFormat を経て欄を書く。
BASE の BaseCoord・STAT の AxisRecord・JSTF の
ExtenderGlyph・HVAR の VarData・MVAR の
MetricsValueRecord・MATH の MathValueRecord の compile
インスタンス影（欄を書き換える）は全入口を受理し、
保存・再読込で内容が化けていた。判定では対象の
メソッド・記述子を呼ばず、compiler123 の
`_check_layout_table_internals` の同じ境界（配下の木の
各部品が BaseTable であること、保存・展開段が呼ぶ
メソッドが正規クラスのもの（同一オブジェクト・出自
一致）であること等）を上記7タグへ拡張した。lazy な
reader 部品と `_LazyList` の未実体化要素は実体化
しない。本判定を迂回するテーブル自体の `table`
記述子も同じ文面で止める。既存診断文面は不変。
生バイト列形・table 欠落・上書きのないサブクラス・
同一関数の再代入・素のクラス属性の table・共有部品・
余分属性・呼ばれないメソッドの影・stub・対象限定
入口の既存受理は維持。正常入力バイト不変、旧期待
追随なし。GA・凍結・完了宣言ではない。UNINTEGRATED
3件ほか既知残FAILは未解消（FAIL表示を維持）。仕様
変更履歴124・統合回帰・ZIP・pushは統合担当が直列
実施する。仕様・STATUS・統合報告・kit/fullpath系・
ga-leanには触れていない。serif系TH067緩和はユーザー
裁定が必要なため触れていない。受け入れ31件は分母
分離のため統合報告側で単独実行する。

## 候補比較と選定理由

- 候補は「BASE・STAT・MATH 等の他内部部品 compile
  上書き」「未知版 `OS/2` 生バイト保持」だった。
  前弾の残FAIL筆頭であり、GSUB・GPOS・GDEF と同じ
  otTables の木・同じ compile 再帰を持つ BASE・JSTF・
  MATH・STAT・HVAR・VVAR・MVAR を選んだ。判定材料は
  正規クラスとの同一性で一様に閉じられ、
  DeltaSetIndexMap・VarIdxMap の mapping、MATH の
  Coverage glyphs 等の高水準欄は既存境界に含まれる。
  実在フォントの部品は正規クラスそのもの・列/辞書は
  素の list/dict であるため、誤拒否なしに閉じられる
  （下記実測。ただしシステムフォントに実在するのは
  MATH のみで、他6タグは合成正常形の保存・再読込と
  全入口受理で確認した）。
- 未知版 `OS/2` 生バイト保持は compiler99 が意図して
  残した形で止める根拠が弱いため残FAILとした。
  TSIC・ankr 等の AAT 系（ankr・bsln・cidg・feat・
  gcid・lcar・mort・morx・opbd・prop）は実在フォント
  での確認材料がなく、avar は compile が segments
  から table を再構築する別経路、COLR は
  BaseTTXConverter でないため、いずれも範囲を
  広げすぎないよう残FAILとした。呼ばれないメソッド
  の影は保存内容が正常形と一致するため止めず既存受理
  を維持した。出自まで偽る差し替えと正規クラス自体の
  converters 差し替えは判定材料自体を偽るもので、
  この境界では閉じられないため残FAILとした。部品
  位置の None・str 等の構造不正と、タグ・欄と対応
  しない正規クラスの配置は、compile が正規の振る舞い
  のままであるため本系統では扱わず残FAILとした
  （table 自体の欠落も compiler112 の既存受理を維持）。

## 実測（是正前）

- DejaVuSans へ付けた展開済み構築形と実 MATH で
  測った。BASE の BaseCoord・STAT の AxisRecord・
  JSTF の ExtenderGlyph・HVAR の VarData・MVAR の
  MetricsValueRecord・MATH の MathValueRecord の
  compile インスタンス影（欄を書き換える）は
  `plan_bases`・`make_plan`・`apply_modify`・
  `generate_payload`・`program_from_source` の全入口を
  受理し、保存・再読込で Coordinate 0→777・
  AxisOrdering 0→9・ExtenderGlyph H→A・VarData Item
  10→99・VarIdx 0→5・AxisHeight.Value 642→9999 へ
  化けた。
- システムフォント1,845ファイル（ttf/otf）中、上記
  7タグを持つのは MATH 2件（DejaVuSans・
  NotoSansMath）のみで、BASE・JSTF・STAT・HVAR・
  VVAR・MVAR は0件だった。MATH 2件について lazy 形
  （テーブル実体化のみ）と lazy 展開形
  （ensureDecompiled 後）の両方で是正後の判定を実行
  し、誤拒否0件を確認した。他6タグは合成正常形
  （BASE は VarStore 付き v1.1、STAT は AxisValue
  付き、HVAR は DeltaSetIndexMap 列 mapping と
  VarIdxMap 辞書 mapping の両形）の全入口受理と
  保存・再読込の内容保持で確認した。

## 是正内容

- `modify/modify_proto.py` の `_check_table_entities`
  内で `_check_layout_table_internals` を呼ぶタグ集合を
  GSUB・GPOS・GDEF から BASE・JSTF・MATH・STAT・
  HVAR・VVAR・MVAR まで拡張し、同関数と
  `_check_table_entities` の docstring に compiler124
  の実測・境界・残FAILを追記した。判定本体の境界は
  compiler123 と同一である: 実体化済みテーブル
  （BaseTTXConverter）の `table` 配下の木を、辞書・列の
  素の値だけを見て走査し（記述子・上書きメソッドは
  呼ばず、reader 部品の配下と `_LazyList` の未実体化
  要素は展開しない）、各部品について実体が BaseTable
  であること、属性取得（`__getattribute__`/
  `__getattr__`）の上書きと辞書差し替えがないこと、
  保存段が呼ぶ compile・ensureDecompiled・
  getConverters・writeFormat・`__getattr__` と正規
  クラスが持つ preWrite・補助メソッド
  （`_getClassRanges`・`getEntryFormat` 等）の
  インスタンス影がなくクラスの各メソッドが正規クラスが
  継承するもの（同一オブジェクト）で関数の出自
  （`__module__`/`__qualname__`）が所有クラスと一致
  すること（正規クラス自体への差し替えも止める）、正規
  クラスにない preWrite の追加がないこと、converters・
  convertersByName の影・差し替えがないこと、compile・
  preWrite・判定が読む欄（converter 欄と mapping・
  glyphs・classDefs 等の高水準欄、reader・font・
  table・Format）のクラス記述子と辞書にない欄の素の
  クラス属性がないことを既存 `TH070` で確かめる。
  reader を持つ lazy 部品は展開段が呼ぶ decompile・
  readFormat・postRead（追加含む）も同じ境界とし、
  reader が `OTTableReader` そのもの・font が TTFont
  であることまで確かめる。木の中の列・辞書は保存段が
  呼ぶ `__iter__`・`__len__`・`__getitem__`（辞書は
  `items`・`keys`・`values`・`get`・`__contains__` も）
  の上書き・影と属性取得の上書きがないことを確かめる。
  `_LazyList` は正規クラスそのもの・実体化材料
  （reader・font・conv・pos・recordSize）の形・実体化
  済み要素だけを確かめる。本判定を迂回するテーブル
  自体の `table` 記述子も同じ文面で止める。判定では
  対象のメソッド・記述子を呼ばない（テストで未呼出を
  確認）。全入口（`open_input`・`plan_bases`・
  `make_plan`・`apply_modify`・`generate_payload`・
  `program_from_source`）で部分変更前に判定する。
- 既存診断（実体 None・テーブル compile 上書き・生保持
  data 欠落）の文面・優先順は変えない（テストで維持
  確認）。未実体化の lazy 入力は対象テーブルを実体化
  せず判定を省く。生バイト列形・table 欠落・上書きの
  ないサブクラス・同一関数のクラス再代入・素のクラス
  属性の table・共有部品・余分属性・呼ばれないメソッド
  の影・stub 形・対象限定入口（`extract_outline`・
  `cap_height_ref`）の既存受理は維持する。
- 正常入力バイトは不変である（合成正常入力の
  `modify_source` 出力ハッシュ
  `673015a6643118e7…`、DejaVuSans Modify Align の
  出力ハッシュ `a44655de8212…` は compiler83〜123 と
  一致）。システムフォントの実測は上記のとおりで、
  誤拒否の追加なし・未捕捉例外の追加なし。
- 旧期待追随はなし。期待緩和はない。

## テスト

- 新規 `modify/test_compiler124_residual_a.py`
  159/159 PASS（分母は本スイート159件のみ）。
  7タグの compile 影×5入口=35件、その他の上書き・
  構築形16件（BASE compile サブクラス、STAT 欄
  プロパティ、JSTF duck、MATH table None/duck/str、
  HVAR mapping プロパティ・列 `__iter__` 上書き、VVAR
  preWrite 影、MVAR converters 影、STAT table
  プロパティ、属性取得上書き、出自偽装、reader
  構築形・decompile 影、BASE 本体 compile 影）、
  reader 残存1件、正規クラス差し替え1件、
  `apply_modify` 部分変更なし・compile 未呼出2件、
  既存診断文面維持3件、正常形16形×5入口=80件
  （7タグ単独・7タグ併存・VarIdxMap 辞書 mapping
  含む）、残FAIL維持2件、保存・再読込保持1件、
  lazy・stub・対象限定入口6件、実フォント6件
  （DejaVuSans・NotoSansMath の展開済み MATH、
  DejaVuSans の program・lazy MATH 展開）、出力
  バイト不変2件を含む。
- 関連回帰は下記のとおり実行し全て PASS（分母は
  各スイート単独、合算しない。UNINTEGRATED の FAIL
  表示は維持）:
  `modify/test_compiler96_residual_a.py` 110/110、
  103残A 111/111、109残A 175/175、112残A 97/97、
  115残A 89/89、119残A 125/125、120残A 150/150、
  121残A 144/144、122残A 126/126、123残A 137/137、
  123残D 124/124、k05_modify_api 110/110、
  test_modify・integration・integration4・
  integration5・round8_fullpath は各 exit 0
  （17スイート全 exit 0）。

## 仕様・文書（統合担当への明記）

- 仕様変更履歴124に、BASE・JSTF・MATH・STAT・
  HVAR・VVAR・MVAR 配下の内部部品の compile・
  ensureDecompiled・getConverters・writeFormat・
  `__getattr__`・preWrite 等の上書き（インスタンス影・
  サブクラス・正規クラス自体への差し替え・preWrite
  追加）・構築形（duck・table の None/duck/str・reader
  構築形）・属性取得の上書き・辞書差し替え・
  converters/convertersByName の差し替え・欄のクラス
  記述子とクラス属性だけの欄・列/辞書の上書きが
  全入口で既存 `TH070` となること、判定では対象の
  メソッド・記述子を呼ばず正規クラスのメソッドそのもの
  （同一オブジェクト・出自一致）であることだけを
  確かめること、reader 部品は decompile・readFormat・
  postRead も同じ境界で実体化しないこと、`_LazyList`
  は実体化材料の形と実体化済み要素だけを確かめ未実体化
  要素は展開しないこと、本判定を迂回するテーブル自体の
  table 記述子も同じ文面で止めることを明記すること。
  従来は全入口受理され保存・再読込で内容が化けたこと、
  既存診断文面は不変であること、生バイト列形・table
  欠落・上書きのないサブクラス・同一関数の再代入・素の
  クラス属性の table・共有部品・余分属性・呼ばれない
  メソッドの影・stub 形・対象限定入口の既存受理は維持
  すること、正常入力バイト不変、旧期待追随なしも併記
  すること。

## 変更ファイル

- `modify/modify_proto.py`
  （`_check_table_entities` の
  `_check_layout_table_internals` 呼出タグ集合を
  BASE・JSTF・MATH・STAT・HVAR・VVAR・MVAR へ拡張、
  両関数の docstring 追記）
- `modify/test_compiler124_residual_a.py`（新規）
- `reports/compiler124-residual-a.md`（本報告）

## 残FAIL

- 必須テーブル内容の構造不正全般の残り（未知版 `OS/2`
  の生バイト保持、cmap・kern・name・複合コンポーネント・
  単純グリフ座標列・GSUB/GPOS/GDEF・BASE/JSTF/MATH/
  STAT/HVAR/VVAR/MVAR 配下以外のテーブル内部部品
  （TSIC・ankr 等の AAT 系・avar の segments 経路・
  COLR 等）の compile 上書き、判定/保存経路で呼ばれ
  ないメソッドの上書き、上記配下の部品位置の None・
  str 等の構造不正と table 欠落、タグ・欄と対応しない
  正規クラスの配置、str・int 等のサブクラス上書き、
  正規クラス自体の converters 差し替え、`tables` 列・
  cmap 辞書・`kernTables` 列・`kernTable` 辞書・
  `names` 列・`components` 列・`transform` 列・
  `endPtsOfContours` 列・`flags` 列のサブクラス上書き、
  出自まで偽る差し替え等の判定材料自体を偽るもの、
  生成側 post 名の正規化形そのもの、Modify 既知グリフ
  名との post 名照合等）。
- 既知残FAIL（UNINTEGRATED 3件、K04/K05/K06/K08 の
  未解消分、serif系TH067緩和の裁定待ち等）は本系統
  では触れていない。
- GA・凍結・完了宣言なし。rc64凍結版は不変。

## 仕様変更履歴124 追記文案

BASE・JSTF・MATH・STAT・HVAR・VVAR・MVAR 配下の
内部部品の compile・ensureDecompiled・getConverters・
writeFormat・__getattr__・preWrite 等の上書き
（インスタンス影・サブクラス・正規クラス自体への
差し替え・preWrite 追加）・構築形（duck・table の
None/duck/str・reader 構築形）・属性取得の上書き・
辞書差し替え・converters/convertersByName の
差し替え・欄のクラス記述子とクラス属性だけの欄・
列/辞書の上書きは全入口で既存 TH070 となる。判定では
対象のメソッド・記述子を呼ばず、正規クラスのメソッド
そのもの（同一オブジェクト・出自一致）であることだけを
確かめる。reader 部品は decompile・readFormat・
postRead も同じ境界とし実体化しない。_LazyList は
実体化材料の形と実体化済み要素だけを確かめ、未実体化
要素は展開しない。本判定を迂回するテーブル自体の
table 記述子も同じ文面で止める。従来は全入口受理され、
保存・再読込で内容が化けた。既存診断文面は不変である。
生バイト列形・table 欠落・上書きのないサブクラス・
同一関数のクラス再代入・素のクラス属性の table・共有
部品・余分属性・呼ばれないメソッドの影・stub 形・
対象限定入口の既存受理は維持する。正常入力バイトは
不変、旧期待追随なし。
