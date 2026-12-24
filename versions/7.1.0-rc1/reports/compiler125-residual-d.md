# コンパイラ compiler125 系統D 報告（2026-12-24）

残FAIL「他の列・辞書サブクラス上書き」（`transform` 列・
`tables` 列・cmap 辞書・`kernTables` 列・`kernTable`
辞書・`names` 列等、`reports/compiler124.md`・
`reports/compiler124-residual-d.md` の残FAIL）のうち、
複合グリフのコンポーネント `transform` 列（外側と各行）
のサブクラス上書きを是正した。判定・保存段
（`GlyphComponent.compile`）は transform と各行を反復
して走査・書き、平坦化・bbox は `transform[0][1]` 等の
添字で読み、座標変換（`GlyphCoordinates.transform`）は
`t[0][0]` 等の添字で読む。反復では `[[0.5,0],[0,0.5]]`
を見せ素の値が `[[0.25,0],[0,0.25]]` である状態依存の
`__iter__` サブクラス（外側・行とも）、素の値が空列
なのに `__iter__` で正常な行列を見せるサブクラス、
`__getitem__` 上書き（外側・行とも）は全入口を受理し、
保存内容が走査内容と乖離した。判定では対象のメソッドを
呼ばず、列の反復・添字が基底列そのものの振る舞いで
あることだけを既存 `TH070` で確かめる。素の値が空・
1行・範囲外でも上書きが反復で正常な行列を捏造し得る
ため除かない。`__len__`・`__bool__` は外側では呼ばれず
行では `list(row)` の長さヒントとしてのみ呼ばれて内容を
決めないため、呼ばれないメソッド上書きとして既存受理を
維持する。欠落・`None`・列でない形・行が列でない形・
var複合等の既存診断文面は不変。生データ形・上書きの
ない列サブクラス・同一メソッドの再代入・素のクラス
属性の transform・tuple 形・array 行・range/dict 行・
呼ばれないメソッドの上書き・列へのインスタンス影・
stub形・対象限定入口の既存受理は維持。正常入力バイト
不変、旧期待追随なし。GA・凍結・完了宣言ではない。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示を
維持）。仕様変更履歴125・統合回帰・ZIP・pushは統合
担当が直列実施する。仕様・STATUS・統合報告・kit/
fullpath系・ga-leanには触れていない。serif系TH067
緩和はユーザー裁定が必要なため触れていない。受け入れ
31件は分母分離のため統合報告側で単独実行する。

## 候補比較と選定理由（系統Aとの分離）

- 担当候補は「他の列・辞書サブクラス上書き」
  （`transform` 列・`tables` 列・cmap 辞書・
  `kernTables` 列・`kernTable` 辞書・`names` 列等）
  だった。系統Aは TSIC・AAT系・avar segments・
  COLR・CPAL 配下の内部部品担当
  （`_check_layout_table_internals`・
  `_check_avar_colr_cpal_internals` 域）であるため、
  それらには触れず、グリフ内部部品である transform 列
  を選んだ。編集箇所も `modify/modify_proto.py` の
  グリフコンポーネント判定域
  （`_check_glyph_component_compile` 内の transform
  判定と `_check_glyph_compile` の docstring・呼出
  コメント）のみで、系統Aの compiler125 記述
  （同ファイル前半のレイアウト・avar・COLR 域）とは
  重ならないことを着手時・編集後の双方で確認した。
- transform 列は判定が反復で走査する行列と保存段が
  反復で書く行列、平坦化・bbox・座標変換が添字で読む
  行列が1対1に対応し、実在フォントの transform は
  外側・行とも全て list であるため（下記実測）、
  誤拒否なしに閉じられる。tables 列・cmap 辞書等の
  他の列・辞書は範囲を広げすぎないため残FAILとした。
  要素（数値サブクラス）の演算上書きも残FAILとした。

## 実測（是正前）

- 複合グリフ A が H を参照する3グリフ合成フォント
  （`.notdef`・H・A）の展開済み構築形で測った。
  反復では `[[0.5,0],[0,0.5]]` を返し素の値が
  `[[0.25,0],[0,0.25]]` である状態依存の `__iter__`
  list サブクラスは外側・行とも `plan_bases`・
  `make_plan`・`apply_modify`・`generate_payload`・
  `program_from_source`（別グリフ H 指定）の全入口を
  受理した。判定の反復回数（`make_plan` で外側4回）を
  超えた時点で素の値へ切り替わる形では、保存・再読込
  で 0.25 の行列へ化けた。素の値が空列なのに
  `__iter__` で正常な行列を見せるサブクラス、
  `__getitem__` 上書き（外側・行とも）も全入口受理
  された。
- 呼出回数の実測では、外側は反復（入口により1〜7回）と
  `apply_modify` の添字2回、行は反復と添字1回・
  `__len__`（`list(row)` の長さヒント）が呼ばれた。
  外側の `__len__`・`__bool__` と行の `__bool__` は
  呼ばれず、例外を投げる形でも全入口受理・保存内容は
  正常形と一致した。行の `__len__` が嘘の値を返しても
  内容は反復で決まり、保存時に未捕捉例外とは
  ならなかった。
- 上書きのない列サブクラス・tuple 形・array 行・
  range 行・dict 行は全入口受理・保存内容が正常形と
  一致した。transform が str・array（外側）等の列で
  ない形は既存構造診断 TH070（`program_from_source`
  の既存受理を含む）だった。
- システムフォント1,845ファイル（ttf/otf）中 glyf
  保有1,844件の全グリフを展開したところ、コンポー
  ネント総数1,160,574件中 transform 保有は108,044件で、
  外側・行とも全て list、要素は float 220,644件・
  int 211,532件だった。是正後に全1,844件で
  `_check_glyph_compile` を実行し、拒否0件を確認した。

## 是正内容

- `modify/modify_proto.py` の
  `_check_glyph_component_compile` 内で、既存の
  transform=None 判定の直後に、全入口（`open_input`・
  `plan_bases`・`make_plan`・`apply_modify`・
  `generate_payload`・`program_from_source`）で部分
  変更前に判定する。対象は輪郭数-1（素の値。輪郭数
  自体が記述子の形も対象列が読める範囲で含む）の
  グリフの各コンポーネントの `transform` で、外側と
  素の値（基底列の添字・件数）で読める各行について、
  列サブクラスの `__iter__`・`__getitem__` が基底列
  （list・tuple）のもの（同一オブジェクト）である
  ことを既存 `TH070` で確かめる。素の値が空・1行・
  範囲外・3行目でも上書きが有無・内容を捏造し得る
  ため除かない。判定では対象のメソッドを呼ばない
  （テストで `__iter__` 未呼出を確認）。
- 欠落・None・str・dict・array（外側）・行が列でない
  形（array・range・dict 等）・var複合・輪郭数の形
  不正・参照名・オフセット・scale フラグ等の既存
  グリフ構造診断（compiler87・88・121）の文面・
  優先順を保つため本判定では除き、そちらへ委ねる
  （上記12形の既存文面をテストで維持確認。輪郭数-2へ
  `__iter__` 上書き transform が付いた形、単純グリフ
  付着 components 内の上書きも既存文面のまま）。
  クラス属性の transform も判定対象とする。
- 未実体化の lazy 入力は glyf を実体化せず判定を省く
  （ファイル由来の列に Python 上書きは生じない）。
  生データ形・上書きのない列サブクラス・同一メソッド
  の再代入・素のクラス属性の transform・tuple 形・
  array 行・range/dict 行、内容を決めない
  `__len__`・`__bool__` と呼ばれないメソッド
  （`__contains__`・`__reversed__`・`append`・
  `extend` 等）の上書き、列へのインスタンス影（特殊
  メソッドは型で解決され影は呼ばれない）、stub形・
  対象限定入口（`extract_outline`・`cap_height_ref`）
  の既存受理は維持する。
- 正常入力バイトは不変である（合成正常入力の
  `modify_source` 出力ハッシュ
  `673015a6643118e7…`、DejaVuSans Modify Align の
  出力ハッシュ `a44655de8212…` は compiler83〜124
  と一致）。システムフォントの実測は上記のとおりで、
  誤拒否の追加なし・未捕捉例外の追加なし。
- 旧期待追随はなし。期待緩和はない。

## テスト

- 新規 `modify/test_compiler125_residual_d.py`
  129/129 PASS（分母は本スイート129件のみ）。
  上書き5形×5入口=25件、その他の上書き14件（tuple
  外側・行4形、空行・1行・範囲外・3行目の捏造、
  クラス属性 transform 内の上書き2形、2件目
  コンポーネント・アンカー・別グリフ・輪郭数記述子
  併存）、reader 残存1件、`apply_modify` 部分変更
  なし・`__iter__` 未呼出2件、既存診断文面維持12件、
  正常形12形×5入口=60件、range/dict 行2件、
  生データ形・lazy・stub・対象限定入口6件、実
  フォント5件（複合展開 plan_bases 3件＋program 2件。
  transform 保有389件の NotoSansMono 系を含む。
  LiberationSerif の program 経路は serif系 TH067 の
  既存境界のため使わない）、出力バイト不変2件を含む。
- 関連回帰は下記のとおり実行し全て PASS（分母は
  各スイート単独、合算しない。UNINTEGRATED の FAIL
  表示は維持）:
  `modify/test_compiler87_k05b.py` 64/64、
  88k05a 96/96、88k05b 44/44、113残A 87/87、
  114残A 92/92、115残A 89/89、119残A 125/125、
  120残A 150/150、121残A 144/144、122残A 126/126、
  123残A 137/137、123残D 124/124、124残D 117/117、
  k05_modify_api 110/110、test_modify 74/74、
  integration 23/23、integration4 38/38、
  integration5 75/75
  （18スイート全 exit 0）。

## 仕様・文書（統合担当への明記）

- 仕様変更履歴125に、複合グリフのコンポーネント
  transform 列（外側と各行）のサブクラス上書き
  （`__iter__`・`__getitem__`）が全入口で既存
  `TH070` となること、判定では対象のメソッドを
  呼ばず基底列そのものの振る舞いであることだけを
  確かめること、素の値が空・1行・範囲外でも上書きが
  正常な行列を捏造し得るため除かないことを明記する
  こと。従来は全入口受理され保存内容が走査内容と
  乖離したこと、欠落・None・列でない形・行が列でない
  形・var複合等の既存診断文面は不変であること、
  内容を決めない `__len__`・`__bool__` 上書きを含む
  生データ形・上書きのない列サブクラス・同一メソッド
  の再代入・素のクラス属性の transform・tuple 形・
  array/range/dict 行・呼ばれないメソッドの上書き・
  列へのインスタンス影・stub形・対象限定入口の既存
  受理は維持すること、正常入力バイト不変、旧期待
  追随なしも併記すること。

## 変更ファイル

- `modify/modify_proto.py`
  （`_check_glyph_component_compile` 内へ transform 列
  サブクラス上書き判定を追加、`_check_glyph_compile`
  の docstring へ compiler125 系統D 段落を追記、呼出
  コメント追随。レイアウト・avar・COLR 等の系統A
  担当域には触れていない）
- `modify/test_compiler125_residual_d.py`（新規）
- `reports/compiler125-residual-d.md`（本報告）

## 残FAIL

- 必須テーブル内容の構造不正全般の残り（未知版 `OS/2`
  の生バイト保持、系統A担当分を除く他の内部部品
  compile 上書き、`tables` 列・cmap 辞書・
  `kernTables` 列・`kernTable` 辞書・`names` 列等の
  他の列・辞書サブクラス上書き、transform 要素
  （数値サブクラス）の演算上書き、行が列でない形
  （array・range・dict 等）の上書き、判定/保存経路で
  呼ばれないメソッド（transform 列の `__len__`・
  `__bool__`・`__contains__`・`__reversed__`・
  `append` 等を含む）の上書き、出自・`__class__`
  まで偽る差し替え等の判定材料自体を偽るもの、タグと
  対応しない正規クラスの配置、生成側 post 名の
  正規化形そのもの、Modify 既知グリフ名との post 名
  照合等）。
- 既知残FAIL（UNINTEGRATED 3件、K04/K05/K06/K08 の
  未解消分、serif系TH067緩和の裁定待ち等）は本系統
  では触れていない。
- GA・凍結・完了宣言なし。rc64凍結版は不変。
  beta1成果物ZIPは不変（本系統では作成・上書きして
  いない）。

## 仕様変更履歴125 追記文案

複合グリフのコンポーネント transform 列（外側と各行）
のサブクラス上書き（__iter__・__getitem__）は全入口で
既存 TH070 となる。判定では対象のメソッドを呼ばず、
基底列そのものの振る舞いであることだけを確かめる。
素の値が空・1行・範囲外でも上書きが反復で正常な行列を
捏造し得るため除かない。従来は全入口受理され、保存
内容が判定で走査した行列と乖離した。欠落・None・列で
ない形・行が列でない形・var複合等の既存診断文面は
不変である。内容を決めない __len__・__bool__ 上書きを
含む生データ形・上書きのない列サブクラス・同一
メソッドの再代入・素のクラス属性の transform・tuple
形・array/range/dict 行・呼ばれないメソッドの上書き・
列へのインスタンス影・stub形・対象限定入口の既存受理
は維持する。正常入力バイトは不変、旧期待追随なし。
