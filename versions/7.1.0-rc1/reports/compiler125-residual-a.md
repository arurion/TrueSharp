# コンパイラ compiler125 系統A 報告（2026-12-24）

残FAIL「TSIC・ankr 等の AAT 系・avar の segments
経路・COLR 等の他内部部品 compile 上書き」
（`reports/compiler124.md`・
`reports/compiler124-residual-a.md` の残FAIL）を
是正した。BaseTTXConverter の残り TSIC・ankr・bsln・
cidg・feat・gcid・lcar・mort・morx・opbd・prop 配下の
内部部品（otTables の木）は compiler123/124 の
`_check_layout_table_internals` の同じ境界へ拡張し、
segments から table を再構築する avar、BaseTTXConverter
でない COLR、その対の CPAL は新規
`_check_avar_colr_cpal_internals` で同じ境界に寄せた。
判定では対象のメソッド・記述子を呼ばず、lazy な
reader 部品と `_LazyList` の未実体化要素は実体化
しない。本判定を迂回するテーブル自体の `table`・
`segments`・`ColorLayers` 等の記述子も同じ文面で
止める。既存診断文面は不変。生バイト列形・欄欠落・
上書きのないサブクラス・同一関数の再代入・素のクラス
属性の欄・共有部品・余分属性・呼ばれないメソッドの
影・stub・対象限定入口の既存受理は維持。正常入力
バイト不変。旧期待追随は1件
（`test_compiler124_residual_a.py` の TSIC compile 影
受理期待を拒否へ。是正対象そのもの、期待緩和では
ない）。GA・凍結・完了宣言ではない。UNINTEGRATED
3件ほか既知残FAILは未解消（FAIL表示を維持）。仕様
変更履歴125・統合回帰・ZIP・pushは統合担当が直列
実施する。仕様・STATUS・統合報告・kit/fullpath系・
ga-leanには触れていない。serif系TH067緩和はユーザー
裁定が必要なため触れていない。受け入れ31件は分母
分離のため統合報告側で単独実行する。

## 候補比較と選定理由

- 候補は前弾残FAIL筆頭の「TSIC・ankr 等の AAT 系」
  「avar の segments 経路」「COLR 等」だった。
  BaseTTXConverter 全22タグのうち未対応は
  TSIC・AAT系10タグと avar の12タグで、AAT系は
  GSUB 等と同じ otTables の木・同じ compile 再帰を
  持つため既存境界をそのまま拡張でき、判定材料は
  正規クラスとの同一性で一様に閉じられる。
  avar は compile が segments から AxisSegmentMap を
  再構築し Version・AxisCount を上書きする別経路で、
  v2 の VarIdxMap・VarStore だけが table の木から
  書かれるため、上書き・未書込の欄を除いて同じ木の
  判定へ渡す形にした。COLR は v0 の ColorLayers
  経路と table の木経路の二形があり、CPAL はその対で
  palettes・Color の内部部品を持つため「COLR 等」と
  して同じ系統で閉じた。
- 未知版 `OS/2` 生バイト保持は compiler99 が意図して
  残した形で止める根拠が弱いため残FAILとした。
  fvar 自体の内部部品は、avar compile が軸タグを読む
  axes 経路だけを本系統で閉じ、instances 等は
  残FAILとした（fvar がない avar も欄欠落の既存受理と
  同じ境界で残FAIL）。呼ばれないメソッドの影は保存
  内容が正常形と一致するため止めず既存受理を維持
  した。出自まで偽る差し替えと正規クラス自体の
  converters 差し替えは判定材料自体を偽るもので、
  この境界では閉じられないため残FAILとした。部品
  位置の None・str 等の構造不正と、タグ・欄と対応
  しない正規クラスの配置は、compile が正規の振る舞い
  のままであるため本系統では扱わず残FAILとした。

## 実測（是正前）

- 3グリフ合成フォントへ付けた展開済み構築形で測った。
  TSIC の TSICRecord・ankr の AnchorPoint・bsln の
  Baseline・cidg/gcid の Mapping 部品・feat の
  FeatureName・lcar の LigCaretDistances・mort/morx の
  MorphChain・opbd の OpticalBoundsDeltas・prop の
  GlyphProperties の compile インスタンス影（欄を
  書き換える）は `plan_bases`・`make_plan`・
  `apply_modify`・`generate_payload`・
  `program_from_source` の全入口を受理し、保存・
  再読込で CVTValueArray 10→999・XCoordinate 10→777・
  DefaultBaseline 0→5・Mapping の入替・FeatureType
  1→9・DivisionPoint 100→999・DefaultFlags
  0→0x80000000・Left 1→99・DefaultProperties 0→9 へ
  化けた。
- avar（fvar 併存）は segments 辞書の `__getitem__`・
  内側辞書の `items`・segments プロパティの上書きが
  全入口を受理し 0.5 の対応先が 0.25→0.9 へ化け、
  v2 の VarStore 配下 VarData の compile 影も Item
  10→99 へ化けた。segments 外側辞書の `items` 影は
  compile が読まないため保存内容は正常形と一致した
  （既存受理を維持）。AxisSegmentMap の compile 影も
  segments からの再構築で上書きされ呼ばれなかった
  （既存受理を維持）。
- COLR は ColorLayers 辞書の `items`・層列の
  `__iter__`・LayerRecord の name プロパティ・duck 層・
  ColorLayers プロパティ・`_toOTTable` 影・table の木の
  LayerRecord compile 影が全入口を受理し、保存・
  再読込で層グリフ A→H・PaletteIndex 1→2 へ化けた。
  CPAL は palettes 列の `__iter__`・
  `_compileColorRecords` 影・Color の欄プロパティが
  全入口を受理し保存色が化けた。
- システムフォント1,845ファイル（ttf/otf）中、本系統
  14タグ（TSIC・AAT系10・avar・COLR・CPAL）を持つ
  ものは0件で、誤拒否の追加はなかった。正常形は
  合成正常形（11タグ単独・avar v1/v2+fvar・COLR
  v0/table v0/v1（ClipList 含む）・CPAL v0/v1・全タグ
  併存）の全入口受理と保存・再読込の内容保持で
  確認した。

## 是正内容

- `modify/modify_proto.py` の `_check_table_entities`
  内で `_check_layout_table_internals` を呼ぶタグ集合を
  TSIC・ankr・bsln・cidg・feat・gcid・lcar・mort・
  morx・opbd・prop まで拡張し、同関数と
  `_check_table_entities` の docstring に compiler125
  の実測・境界・残FAILを追記した。判定本体の境界は
  compiler123/124 と同一である: 実体化済みテーブル
  （BaseTTXConverter）の `table` 配下の木を、辞書・列の
  素の値だけを見て走査し（記述子・上書きメソッドは
  呼ばず、reader 部品の配下と `_LazyList` の未実体化
  要素は展開しない）、各部品について実体が BaseTable
  であること、属性取得の上書きと辞書差し替えがない
  こと、保存段が呼ぶ compile・ensureDecompiled・
  getConverters・writeFormat・`__getattr__` と正規
  クラスが持つ preWrite・補助メソッドのインスタンス影が
  なくクラスの各メソッドが正規クラスが継承するもの
  （同一オブジェクト・出自一致）であること、正規
  クラスにない preWrite の追加がないこと、
  converters・convertersByName の影・差し替えがない
  こと、欄のクラス記述子と辞書にない欄の素のクラス
  属性がないことを既存 `TH070` で確かめる。reader を
  持つ lazy 部品は decompile・readFormat・postRead も
  同じ境界とし、木の中の列・辞書は保存段が呼ぶ
  メソッドの上書き・影がないことを確かめる。本判定を
  迂回するテーブル自体の `table` 記述子も同じ文面で
  止める。あわせて、preWrite・avar compile 等の欄代入・
  Format 削除で呼ばれる `__setattr__`・`__delattr__` の
  クラス上書き（正規クラスにない追加を含む）も同じ
  境界で止めるようにした（インスタンス影は型経由で
  呼ばれないため除く）。
- 新規 `_check_avar_colr_cpal_internals` を追加し、
  `_check_table_entities` から avar・COLR・CPAL で
  呼ぶ。正規クラスの実体だけを対象とし
  （DefaultTable 生バイト列形・タグと対応しない正規
  クラスの配置は既存受理を維持）、判定では対象の
  メソッド・記述子を呼ばない。avar は segments・
  majorVersion・minorVersion・table の記述子、実体の
  `__setattr__` 上書き、segments が辞書でない構築形と
  `__getitem__` 上書き、内側対応辞書が辞書でない
  構築形と `items`・`__len__` 上書き、table の木
  （compile が上書きする Version・AxisCount・
  AxisSegmentMap と、版1以下では書かれない
  VarIdxMap・VarStore を除く。記述子は代入を飲み込み
  得るため除かない）の同じ木判定、root の reader
  残存、compile が軸タグを読む実体化済み fvar の
  axes 列・Axis の axisTag 記述子を確かめる。COLR は
  table がある形では table の木だけを同じ判定で
  確かめ（version・ColorLayers・`_toOTTable` は
  呼ばれないため除く）、table がない形では
  `_toOTTable`・version・ColorLayers の記述子、
  ColorLayers 辞書の `items` 上書き、層列の
  `__iter__`・`__len__` 上書き、層が LayerRecord で
  ない duck 構築形と name・colorID 記述子を確かめる。
  CPAL は compile が呼ぶ `_compile*` 補助メソッド、
  version・numPaletteEntries・palettes の記述子、
  palettes・各パレット列の `__iter__`・`__len__`
  上書き、色が Color でない duck 構築形と欄の
  サブクラス再定義、版1以上で読む paletteTypes・
  paletteLabels・paletteEntryLabels の記述子と列
  上書き・NO_NAME_ID の差し替えを確かめる。列・辞書は
  保存段が呼ぶメソッドの上書き・影と属性取得の
  上書きがないことを確かめる。全入口（`open_input`・
  `plan_bases`・`make_plan`・`apply_modify`・
  `generate_payload`・`program_from_source`）で部分
  変更前に判定する。
- 既存診断（実体 None・テーブル compile 上書き・生保持
  data 欠落）の文面・優先順は変えない（テストで維持
  確認）。未実体化の lazy 入力は対象テーブルを実体化
  せず判定を省く。生バイト列形・欄欠落・上書きのない
  サブクラス・同一関数のクラス再代入・素のクラス
  属性の欄・共有部品・余分属性・呼ばれないメソッドの
  影・stub 形・対象限定入口（`extract_outline`・
  `cap_height_ref`）の既存受理は維持する。
- 正常入力バイトは不変である（合成正常入力の
  `modify_source` 出力ハッシュ
  `673015a6643118e7…`、DejaVuSans Modify Align の
  出力ハッシュ `a44655de8212…` は compiler83〜124 と
  一致）。システムフォントの実測は上記のとおりで、
  誤拒否の追加なし・未捕捉例外の追加なし。
- 旧期待追随は1件（上記 TSIC compile 影。期待緩和では
  ない）。

## テスト

- 新規 `modify/test_compiler125_residual_a.py`
  222/222 PASS（分母は本スイート222件のみ）。
  AAT系11タグの compile 影×5入口=55件、その他の
  上書き・構築形35件（ankr/bsln/cidg の辞書 items、
  feat Settings サブクラス、mort 列 __iter__、prop 欄
  プロパティ、TSIC table プロパティ、ankr duck・
  __setattr__・reader decompile 影、avar segments
  __getitem__/内側 items/プロパティ・table プロパティ・
  v2 VarData 影・root reader・実体 __setattr__・fvar
  axes/axisTag・非辞書2形、COLR items・層列 __iter__・
  LayerRecord プロパティ・duck 層・_toOTTable 影・
  ColorLayers/table プロパティ・table LayerRecord 影、
  CPAL palettes __iter__・補助メソッド影・Color
  プロパティ・duck 色・paletteTypes 列・NO_NAME_ID 影）、
  `apply_modify` 部分変更なし・compile 未呼出2件、
  既存診断文面維持4件、正常形19形×5入口=95件
  （11タグ単独・avar v1/v2・COLR 3形・CPAL 2形・
  全タグ併存）、既存受理維持21件、保存・再読込保持
  1件、lazy・stub・対象限定入口5件、実フォント2件、
  出力バイト不変2件を含む。
- 関連回帰は下記のとおり実行し全て PASS（分母は
  各スイート単独、合算しない。UNINTEGRATED の FAIL
  表示は維持）:
  `modify/test_compiler96_residual_a.py` 110/110、
  103残A 111/111、109残A 175/175、112残A 97/97、
  115残A 89/89、119残A 125/125、120残A 150/150、
  121残A 144/144、122残A 126/126、123残A 137/137、
  124残A 159/159、123残D 124/124、124残D 117/117、
  k05_modify_api 110/110、test_modify 74/74、
  integration 23/23・integration4 38/38・
  integration5 75/75・round8_fullpath 27/27
  （19スイート全 exit 0）。

## 仕様・文書（統合担当への明記）

- 仕様変更履歴125に、TSIC・ankr・bsln・cidg・feat・
  gcid・lcar・mort・morx・opbd・prop 配下の内部部品の
  compile・ensureDecompiled・getConverters・
  writeFormat・`__getattr__`・preWrite 等の上書き
  （インスタンス影・サブクラス・正規クラス自体への
  差し替え・preWrite 追加）・構築形（duck・table の
  None/duck/str・reader 構築形）・属性取得の上書き・
  辞書差し替え・converters/convertersByName の
  差し替え・欄のクラス記述子とクラス属性だけの欄・
  列/辞書の上書き・`__setattr__`/`__delattr__` の
  クラス上書きが全入口で既存 `TH070` となること、
  avar の segments 経路（segments・内側対応辞書の
  上書き・構築形、segments/majorVersion/minorVersion/
  table 記述子、実体 `__setattr__`、table の木のうち
  compile が上書き・未書込の欄を除く部分、root reader
  残存、fvar axes 経路）と COLR（table の木、または
  ColorLayers・層列・LayerRecord・`_toOTTable`）・
  CPAL（palettes・パレット列・Color・`_compile*`
  補助メソッド、版1以上の補助欄と NO_NAME_ID）の
  上書き・構築形も全入口で既存 `TH070` となること、
  判定では対象のメソッド・記述子を呼ばず正規クラスの
  メソッドそのもの（同一オブジェクト・出自一致）で
  あることだけを確かめること、reader 部品は
  decompile・readFormat・postRead も同じ境界で実体化
  しないこと、`_LazyList` は実体化材料の形と実体化
  済み要素だけを確かめ未実体化要素は展開しないこと、
  本判定を迂回するテーブル自体の table 等の記述子も
  同じ文面で止めることを明記すること。従来は全入口
  受理され保存・再読込で内容が化けたこと、既存診断
  文面は不変であること、生バイト列形・欄欠落・
  上書きのないサブクラス・同一関数の再代入・素の
  クラス属性の欄・共有部品・余分属性・呼ばれない
  メソッドの影・stub 形・対象限定入口の既存受理は
  維持すること、正常入力バイト不変、旧期待追随1件
  （TSIC compile 影、是正対象そのもの）も併記する
  こと。

## 変更ファイル

- `modify/modify_proto.py`
  （`_check_table_entities` の
  `_check_layout_table_internals` 呼出タグ集合を
  TSIC・AAT系へ拡張、同関数へ root 差し替え・
  skip_root_fields・`__setattr__`/`__delattr__` 判定を
  追加、新規 `_check_avar_colr_cpal_internals` と
  avar/COLR/CPAL 呼出、docstring 追記）
- `modify/test_compiler125_residual_a.py`（新規）
- `modify/test_compiler124_residual_a.py`
  （TSIC compile 影の旧期待追随1件）
- `reports/compiler125-residual-a.md`（本報告）

## 残FAIL

- 必須テーブル内容の構造不正全般の残り（未知版 `OS/2`
  の生バイト保持、cmap・kern・name・複合コンポーネント・
  単純グリフ座標列・GSUB/GPOS/GDEF・BASE/JSTF/MATH/
  STAT/HVAR/VVAR/MVAR・TSIC/AAT系・avar・COLR/CPAL
  以外のテーブル内部部品（fvar の instances 等・
  gvar・cvar・sbix・CBDT/EBDT・SVG 等）の compile
  上書き、fvar がない avar、判定/保存経路で呼ばれ
  ないメソッドの上書き、上記配下の部品位置の None・
  str 等の構造不正と欄欠落、タグ・欄と対応しない
  正規クラスの配置、str・int・float 等のサブクラス
  上書き、正規クラス自体の converters 差し替え、
  `tables` 列・cmap 辞書・`kernTables` 列・
  `kernTable` 辞書・`names` 列・`transform` 列・
  `endPtsOfContours` 列・`flags` 列のサブクラス上書き、
  出自まで偽る差し替え等の判定材料自体を偽るもの、
  生成側 post 名の正規化形そのもの、Modify 既知グリフ
  名との post 名照合等）。
- 既知残FAIL（UNINTEGRATED 3件、K04/K05/K06/K08 の
  未解消分、serif系TH067緩和の裁定待ち等）は本系統
  では触れていない。
- GA・凍結・完了宣言なし。rc64凍結版は不変。

## 仕様変更履歴125 追記文案

TSIC・ankr・bsln・cidg・feat・gcid・lcar・mort・
morx・opbd・prop 配下の内部部品の compile・
ensureDecompiled・getConverters・writeFormat・
__getattr__・preWrite 等の上書き（インスタンス影・
サブクラス・正規クラス自体への差し替え・preWrite
追加）・構築形（duck・table の None/duck/str・reader
構築形）・属性取得の上書き・辞書差し替え・
converters/convertersByName の差し替え・欄のクラス
記述子とクラス属性だけの欄・列/辞書の上書き・
__setattr__/__delattr__ のクラス上書きは全入口で既存
TH070 となる。avar の segments 経路（segments・内側
対応辞書の上書き・構築形、segments・majorVersion・
minorVersion・table の記述子、実体の __setattr__
上書き、table の木のうち compile が上書きする
Version・AxisCount・AxisSegmentMap と版1以下で
書かれない VarIdxMap・VarStore を除く部分、root の
reader 残存、compile が軸タグを読む実体化済み fvar の
axes 列・axisTag 記述子）、COLR（table がある形では
table の木、ない形では _toOTTable・version・
ColorLayers の記述子、ColorLayers 辞書・層列の
上書き、LayerRecord でない duck 層と name・colorID
記述子）、CPAL（_compile* 補助メソッド、version・
numPaletteEntries・palettes の記述子、palettes・
パレット列の上書き、Color でない duck 色と欄の
サブクラス再定義、版1以上の paletteTypes・
paletteLabels・paletteEntryLabels と NO_NAME_ID の
差し替え）の上書き・構築形も全入口で既存 TH070 と
なる。判定では対象のメソッド・記述子を呼ばず、正規
クラスのメソッドそのもの（同一オブジェクト・出自
一致）であることだけを確かめる。reader 部品は
decompile・readFormat・postRead も同じ境界とし
実体化しない。_LazyList は実体化材料の形と実体化済み
要素だけを確かめ、未実体化要素は展開しない。本判定を
迂回するテーブル自体の table 等の記述子も同じ文面で
止める。従来は全入口受理され、保存・再読込で内容が
化けた。既存診断文面は不変である。生バイト列形・
欄欠落・上書きのないサブクラス・同一関数のクラス
再代入・素のクラス属性の欄・共有部品・余分属性・
呼ばれないメソッドの影・stub 形・対象限定入口の
既存受理は維持する。正常入力バイトは不変、旧期待
追随は TSIC compile 影の1件のみ（是正対象そのもの）。
