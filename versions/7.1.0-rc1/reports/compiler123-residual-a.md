# コンパイラ compiler123 系統A 報告（2026-12-24）

残FAIL「cmap・kern・name・複合コンポーネント・単純グリフ
座標列以外のテーブル内部部品の compile 上書き」
（`reports/compiler122.md`・
`reports/compiler122-residual-a.md` の残FAIL）のうち、
レイアウトテーブル GSUB・GPOS・GDEF 配下の内部部品
（otTables の木）の compile 上書き・構築形を是正した。
テーブル compile は配下の各部品の compile を再帰的に
呼び、部品は ensureDecompiled・preWrite・getConverters・
writeFormat を経て欄を書く。サブテーブルの compile
インスタンス影（mapping を書き換える）・compile を
上書きするサブクラスは全入口を受理し、保存・再読込で
置換先が A から H へ化けていた。例外を投げる compile
影、duck 構築形、preWrite・getConverters・
ensureDecompiled・writeFormat の影、mapping・
LookupList・table のプロパティ、属性取得の上書き・辞書
差し替え、converters の影・差し替え、列・辞書の上書き、
ValueRecord 欄のプロパティも全入口受理・保存内容乖離か
保存時未捕捉例外となっていた。判定では対象のメソッド・
記述子を呼ばず、配下の木の各部品が BaseTable
（ValueRecord はその欄）であること、保存・展開段が呼ぶ
メソッドが正規クラスのもの（同一オブジェクト・出自
一致）であること等だけを既存 `TH070` で確かめる。
lazy な reader 部品と `_LazyList` の未実体化要素は
実体化しない。生バイト列形・table 欠落・上書きのない
サブクラス・同一関数の再代入・素のクラス属性の table・
共有部品・余分属性・stub・対象限定入口の既存受理は
維持。正常入力バイト不変、旧期待追随なし。GA・凍結・
完了宣言ではない。UNINTEGRATED 3件ほか既知残FAILは
未解消（FAIL表示を維持）。仕様変更履歴123・統合回帰・
ZIP・pushは統合担当が直列実施する。仕様・STATUS・統合
報告・kit/fullpath系・ga-leanには触れていない。serif系
TH067緩和はユーザー裁定が必要なため触れていない。
受け入れ31件は分母分離のため統合報告側で単独実行する。

## 候補比較と選定理由

- 候補は「GSUB 配下等の内部部品 compile 上書き」
  「未知版 `OS/2` 生バイト保持」「判定/保存経路で
  呼ばれないメソッド上書き」「出自まで偽る差し替え」
  「endPts/flags 列のサブクラス上書き」だった。前弾まで
  残FAILの筆頭に挙がっていた GSUB 配下を、同じ otTables
  の木を持つ GPOS・GDEF まで含めて是正した。GPOS は
  明示 kerning の適用段も読むため、配下の上書きは保存
  内容だけでなく適用結果も化けさせ得る。木は広いが、
  部品の判定は正規クラスとの同一性で一様に閉じられ、
  実在フォントの部品は全て正規クラスそのもの・列/辞書は
  素の list/dict（lazy 形は `_LazyList`）であるため
  （下記実測）、誤拒否なしに閉じられる。BASE・STAT・
  MATH 等の他の BaseTTXConverter テーブルは範囲を
  広げすぎないため残FAILとした。
- 未知版 `OS/2` 生バイト保持は compiler99 が意図して
  残した形で止める根拠が弱い。呼ばれないメソッド
  （toXML・populateDefaults、reader のない部品の
  decompile・postRead 等）の影は実測でも保存内容が
  正常形と一致するため止めず既存受理を維持した。
  出自まで偽る差し替えと正規クラス自体の converters
  差し替えは判定材料自体を偽るもので、この境界では
  閉じられないため残FAILとした。部品位置の None・str
  等の構造不正と、タグ・欄と対応しない正規クラスの配置
  （GSUB の table が GPOS 本体等）は、compile が正規の
  振る舞いのままであるため本系統では扱わず残FAILとした
  （table 自体の欠落も compiler112 の既存受理を維持）。

## 実測（是正前）

- SingleSubst ルックアップ（H→A）を持つ GSUB を付けた
  3グリフ合成フォント（`.notdef`・H・A）の展開済み
  構築形で測った。サブテーブルの compile インスタンス影
  （mapping を H→H に書き換える）・compile 上書き
  サブクラスは `plan_bases`・`make_plan`・
  `apply_modify`・`generate_payload`・
  `program_from_source` の全入口を受理し、保存・再読込で
  置換先が A から H へ化けた。例外を投げる compile 影
  （サブテーブル・Lookup・GSUB 本体・GPOS LookupList・
  GDEF ClassDef）と duck 構築形は全入口受理・保存時
  未捕捉例外となった。
- preWrite・getConverters・ensureDecompiled・
  writeFormat の影、mapping・LookupList・table の
  プロパティ、属性取得上書きサブクラス、converters の
  インスタンス影・サブクラス差し替え（保存で mapping が
  落ちる）、SubTable 列の `__iter__` 上書き、mapping
  辞書の `items` 上書きも全入口受理・保存内容乖離か
  保存時未捕捉例外となった。table が None・duck・str の
  形も全入口受理・保存時未捕捉例外だった。
- 上書きのないサブクラス、同一関数の compile 再代入、
  素のクラス属性の table、共有サブテーブル、余分属性、
  toXML・populateDefaults・decompile・postRead の影のみ、
  生バイト列形、table 欠落、LookupType のインスタンス影
  のみは全入口受理・保存内容が正常形と一致した。
- システムフォント1,845ファイル（ttf/otf）中 GSUB
  1,762件・GPOS 1,764件・GDEF 1,798件について、lazy 形
  （テーブル実体化のみ）と lazy 展開形
  （ensureDecompiled 後。繰り返し欄は `_LazyList` の
  まま残る）の両方で是正後の判定を実行し、誤拒否0件を
  確認した（lazy 形・lazy 展開形とも拒否0件）。展開済み DejaVuSans の
  GPOS は部品10,903件で、型単位判定の再利用により
  判定は約0.05秒である。

## 是正内容

- `modify/modify_proto.py` に
  `_check_layout_table_internals` を新設し、
  `_check_table_entities` 内で GSUB・GPOS・GDEF の
  テーブル compile 判定の直後に全入口（`open_input`・
  `plan_bases`・`make_plan`・`apply_modify`・
  `generate_payload`・`program_from_source`）で部分
  変更前に判定する。実体化済みテーブル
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
  convertersByName の影・差し替えがないこと、
  LookupType のクラス値が正規クラスと一致すること、
  compile・preWrite・判定が読む欄（converter 欄と
  mapping・glyphs・classDefs 等の高水準欄、reader・
  font・table・Format）のクラス記述子と辞書にない欄の
  素のクラス属性がないことを既存 `TH070` で確かめる。
  reader を持つ lazy 部品は展開段が呼ぶ decompile・
  readFormat・postRead（追加含む）も同じ境界とし、
  reader が `OTTableReader` そのもの・font が TTFont
  であることまで確かめる。BaseTable でない ValueRecord
  は保存段が getattr で読む欄の記述子・クラス属性だけの
  欄と属性取得の上書きがないことを確かめ、device 欄の
  部品も走査する。木の中の列・辞書は保存段が呼ぶ
  `__iter__`・`__len__`・`__getitem__`（辞書は
  `items`・`keys`・`values`・`get`・`__contains__` も）
  の上書き・影と属性取得の上書きがないことを確かめる。
  `_LazyList` は正規クラスそのもの・実体化材料
  （reader・font・conv・pos・recordSize）の形・実体化
  済み要素だけを確かめる。本判定を迂回するテーブル
  自体の `table` 記述子も同じ文面で止める。判定では
  対象のメソッド・記述子を呼ばない（テストで未呼出を
  確認）。
- 既存診断（実体 None・テーブル compile 上書き・生保持
  data 欠落）の文面・優先順は変えない（テストで維持
  確認）。未実体化の lazy 入力は GSUB 等を実体化せず
  判定を省く。生バイト列形・table 欠落・上書きのない
  サブクラス・同一関数のクラス再代入・素のクラス属性の
  table・共有部品・余分属性・呼ばれないメソッドの影・
  stub 形・対象限定入口（`extract_outline`・
  `cap_height_ref`）の既存受理は維持する。
- 正常入力バイトは不変である（合成正常入力の
  `modify_source` 出力ハッシュ
  `673015a6643118e7…`、DejaVuSans Modify Align の
  出力ハッシュ `a44655de8212…` は compiler83〜122 と
  一致）。システムフォントの実測は上記のとおりで、
  誤拒否の追加なし・未捕捉例外の追加なし。
- 旧期待追随はなし。期待緩和はない。

## テスト

- 新規 `modify/test_compiler123_residual_a.py`
  137/137 PASS（分母は本スイート137件のみ）。
  上書き・構築形の全入口5件×5入口=25件、その他の
  上書き・構築形29件（compile 影の変種、preWrite 影・
  追加、getConverters・ensureDecompiled・writeFormat
  影、属性取得2形、辞書サブクラス、出自偽装、converters
  等の影、LookupType 差し替え、LookupList
  プロパティ・クラス属性のみ、列・辞書上書き、GPOS・
  GDEF の compile 影、ValueRecord 欄プロパティ、table
  None・duck・str、reader 構築形4件）、reader 残存1件、
  lazy 部品3件、lazy `_LazyList` 4件、正規クラス
  差し替え1件、`apply_modify` 部分変更なし・compile
  未呼出2件、既存診断文面維持3件、正常形11形×5入口=
  55件、残FAIL維持1件、保存・再読込保持1件、生データ
  形・lazy・stub・対象限定入口5件、実フォント5件
  （展開済み plan_bases 3件＋program 2件。
  LiberationSerif の program 経路は serif 系 TH067 の
  既存境界のため使わない）、出力バイト不変2件を含む。
- 関連回帰は下記のとおり実行し全て PASS（分母は
  各スイート単独、合算しない。UNINTEGRATED の FAIL
  表示は維持）:
  `modify/test_compiler96_residual_a.py` 110/110、
  103残A 111/111、109残A 175/175、112残A 97/97、
  115残A 89/89、119残A 125/125、120残A 150/150、
  121残A 144/144、122残A 126/126、
  k05_modify_api 110/110、test_modify 74/74、
  integration 23/23、integration4 38/38、
  integration5 75/75、round8_fullpath 27/27
  （15スイート全 exit 0）。

## 仕様・文書（統合担当への明記）

- 仕様変更履歴123に、GSUB・GPOS・GDEF 配下の内部部品
  の compile・ensureDecompiled・getConverters・
  writeFormat・`__getattr__`・preWrite 等の上書き
  （インスタンス影・サブクラス・正規クラス自体への
  差し替え・preWrite 追加）・構築形（duck・table の
  None/duck/str・reader 構築形）・属性取得の上書き・
  辞書差し替え・converters/convertersByName・
  LookupType の差し替え・欄のクラス記述子とクラス属性
  だけの欄・列/辞書の上書き・ValueRecord 欄の記述子が
  全入口で既存 `TH070` となること、判定では対象の
  メソッド・記述子を呼ばず正規クラスのメソッドそのもの
  （同一オブジェクト・出自一致）であることだけを
  確かめること、reader 部品は decompile・readFormat・
  postRead も同じ境界で実体化しないこと、`_LazyList`
  は実体化材料の形と実体化済み要素だけを確かめ未実体化
  要素は展開しないこと、本判定を迂回するテーブル自体の
  table 記述子も同じ文面で止めることを明記すること。
  従来は全入口受理され保存内容が化けた／保存時未捕捉
  例外となったこと、既存診断文面は不変であること、
  生バイト列形・table 欠落・上書きのないサブクラス・
  同一関数の再代入・素のクラス属性の table・共有部品・
  余分属性・呼ばれないメソッドの影・stub 形・対象限定
  入口の既存受理は維持すること、正常入力バイト不変、
  旧期待追随なしも併記すること。

## 変更ファイル

- `modify/modify_proto.py`
  （`_check_layout_table_internals` 新設、
  `_check_table_entities` からの呼出と docstring 追記、
  otBase・otConverters の import 追加）
- `modify/test_compiler123_residual_a.py`（新規）
- `reports/compiler123-residual-a.md`（本報告）

## 残FAIL

- 必須テーブル内容の構造不正全般の残り（未知版 `OS/2`
  の生バイト保持、cmap・kern・name・複合コンポーネント・
  単純グリフ座標列・GSUB/GPOS/GDEF 配下以外のテーブル
  内部部品（BASE・STAT・MATH 等の BaseTTXConverter
  配下、endPts/flags 列等）の compile 上書き、判定/保存
  経路で呼ばれないメソッドの上書き、GSUB/GPOS/GDEF
  配下の部品位置の None・str 等の構造不正と table 欠落、
  タグ・欄と対応しない正規クラスの配置、str・int 等の
  サブクラス上書き、正規クラス自体の converters
  差し替え、`tables` 列・cmap 辞書・`kernTables` 列・
  `kernTable` 辞書・`names` 列・`components` 列・
  `transform` 列・`endPtsOfContours` 列・`flags` 列の
  サブクラス上書き、出自まで偽る差し替え等の判定材料
  自体を偽るもの、生成側 post 名の正規化形そのもの、
  Modify 既知グリフ名との post 名照合等）。
- 既知残FAIL（UNINTEGRATED 3件、K04/K05/K06/K08 の
  未解消分、serif系TH067緩和の裁定待ち等）は本系統
  では触れていない。
- GA・凍結・完了宣言なし。rc64凍結版は不変。

## 仕様変更履歴123 追記文案

GSUB・GPOS・GDEF 配下の内部部品の compile・
ensureDecompiled・getConverters・writeFormat・
__getattr__・preWrite 等の上書き（インスタンス影・
サブクラス・正規クラス自体への差し替え・preWrite 追加）・
構築形（duck・table の None/duck/str・reader 構築形）・
属性取得の上書き・辞書差し替え・converters/
convertersByName・LookupType の差し替え・欄のクラス
記述子とクラス属性だけの欄・列/辞書の上書き・
ValueRecord 欄の記述子は全入口で既存 TH070 となる。
判定では対象のメソッド・記述子を呼ばず、正規クラスの
メソッドそのもの（同一オブジェクト・出自一致）である
ことだけを確かめる。reader 部品は decompile・
readFormat・postRead も同じ境界とし実体化しない。
_LazyList は実体化材料の形と実体化済み要素だけを
確かめ、未実体化要素は展開しない。本判定を迂回する
テーブル自体の table 記述子も同じ文面で止める。従来は
全入口受理され、保存・再読込で内容が化けた／保存時
未捕捉例外となった。既存診断文面は不変である。
生バイト列形・table 欠落・上書きのないサブクラス・
同一関数のクラス再代入・素のクラス属性の table・共有
部品・余分属性・呼ばれないメソッドの影・stub 形・
対象限定入口の既存受理は維持する。正常入力バイトは
不変、旧期待追随なし。
