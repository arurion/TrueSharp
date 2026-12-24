# コンパイラ compiler126 系統A 報告（2026-12-24）

残FAIL「他の列・辞書サブクラス上書き（`tables` 列・
cmap 辞書・`kernTables` 列・`kernTable` 辞書・
`names` 列等）」（`reports/compiler125.md`・
`reports/compiler125-residual-a.md`・
`reports/compiler125-residual-d.md` の残FAIL）を
是正した。cmap の `tables` 列・各サブテーブルの
cmap 辞書（形式14の `uvsDict` とその項目列を含む）・
kern の `kernTables` 列・形式0サブテーブルの
`kernTable` 辞書・name の `names` 列について、
判定・保存・ソース経路が実際に呼ぶメソッドの
サブクラス上書き・インスタンス影・属性取得の
上書きを新規 `_check_container_overrides` で既存
`TH070` により全入口・部分変更前に止める。判定では
対象のメソッド・記述子を呼ばず、素の値
（基底列・辞書の添字・件数・反復）だけを見る。
本判定を迂回する cmap・`uvsDict` のクラス記述子と、
生データ形で判定が見ないクラス属性だけの cmap も
同じ文面で止める。既存診断文面は不変。生バイト列形・
生データ形・未知形式 kern・欄欠落・上書きのない
サブクラス・同一メソッドの再代入・素のクラス属性の
列・辞書・共有辞書・tuple の `kernTables`・
呼ばれないメソッドの上書き・stub 形・対象限定入口の
既存受理は維持。正常入力バイト不変。旧期待追随は
なし。GA・凍結・完了宣言ではない。UNINTEGRATED
3件ほか既知残FAILは未解消（FAIL表示を維持）。
仕様変更履歴126・統合回帰・ZIP・pushは統合担当が
直列実施する。仕様・STATUS・統合報告・kit/fullpath系・
ga-lean・他系統のファイルには触れていない。
serif系TH067緩和はユーザー裁定が必要なため触れて
いない。受け入れ31件は分母分離のため統合報告側で
単独実行する。

## 候補比較と選定理由

- 候補は前弾残FAILの「他の列・辞書サブクラス
  上書き」だった。系統Dが compiler123〜125 で
  グリフ内部の `endPtsOfContours`・`flags`・
  `components`・`transform` 列を閉じ、残りは
  cmap・kern・name 配下の5容器（`tables`・cmap
  辞書・`kernTables`・`kernTable`・`names`）で
  あったため、系統A担当としてこの5容器を選んだ。
  形式14の `uvsDict` は cmap 辞書と同じテーブル・
  同じ判定/保存経路（判定は `items`、compile は
  `keys`・`__getitem__` と項目列の反復）を持つため
  「等」として同じ境界に含めた。
- メソッド集合は容器ごとに、判定・保存段
  （各テーブル compile）・ソース経路が実際に呼ぶ
  ものへ限った。呼出回数の実測では、`tables`・
  `names` は反復（判定）と `sort`・件数・反復
  （compile）、`kernTables` は反復・件数（判定・
  compile とも）、cmap 辞書は `items`（判定・
  `buildReversed`）、`keys`・`values`・
  `__getitem__`・`__contains__`（形式別 compile）、
  `__iter__`・`__len__`・`get`・`__contains__`・
  `__bool__`（ソース経路の最良 cmap 読み）、
  `kernTable` は `items`・件数（判定・compile とも）
  が呼ばれた。呼ばれないメソッド（列の
  `__getitem__`・`__bool__`・`__contains__` 等、
  `kernTables` の `sort`、`kernTable` の `keys`・
  `values`・`get`・`__iter__`・`__contains__`・
  `__bool__`・`copy`、cmap 辞書の `copy`・`pop`
  等）は内容を決めないため既存受理を維持し
  残FAILとした。`uvsDict` 項目対自体の上書きと
  キー・値要素のサブクラス上書きも残FAILとした。
- 未知版 `OS/2` 生バイト保持は compiler99 が意図
  して残した形で止める根拠が弱いため残FAILとした。
  出自・`__class__` まで偽る差し替えは判定材料
  自体を偽るもので、この境界では閉じられないため
  残FAILとした。

## 実測（是正前）

- 3グリフ合成フォント（`.notdef`・H・A、cmap は
  形式4・12、name レコード6件）へ形式0 kern
  ペア `(H, A)=-50` を付けた展開済み構築形で
  測った。反復では正常な列を見せ素の値が空列で
  ある `tables`・`kernTables`・`names` の
  `__iter__` サブクラスは `plan_bases`・
  `make_plan`・`apply_modify`・
  `generate_payload`・`program_from_source` の
  全入口を受理し、保存・再読込でサブテーブル・
  レコードが消えた（ヘッダ件数は素の値の件数で
  書かれる）。`sort` で列を消す `tables`・`names`
  も全入口受理・保存で空になり、件数だけ正常に
  見せる `__len__` サブクラスは保存・再読込で
  ヘッダ件数と実体が合わず未捕捉 `struct.error`
  となった（`tables`・`kernTables`）。
- cmap 辞書は `items` では正常な対応を見せ素の値が
  A/H 入替である形が全入口受理・保存で入替わり、
  `values`・`__getitem__` を化けさせる形も保存で
  入替わった。`items`・`sort` のインスタンス影、
  列・辞書の `__getattribute__` で `sort`・`items`
  を化けさせる形、サブテーブル自体の cmap
  記述子（判定は `__dict__` の正常な辞書を見て
  compile・ソース経路は記述子の入替辞書を読む）も
  全入口受理・保存内容乖離となった。例外を投げる
  `__iter__`・`items` 上書きは全入口で未捕捉
  例外となった。
- `kernTable` は `items` のインスタンス影・
  クラス属性の辞書の `items` 上書きで保存値が
  -50 から -999 へ化け、クラス属性の `names`・
  `kernTables` 列の `__iter__` 上書き（素の値は
  正常な列、反復は空）も全入口受理・保存で消える
  か未捕捉例外となった。形式14の `uvsDict` は
  `keys` 上書きで保存時未捕捉 `KeyError`、
  `__getitem__`・項目列 `__iter__` 上書きで
  保存内容が化けた（`(0x48, 'H')` が
  `(0x41, 'A')` へ）。
- システムフォント1,845ファイル（ttf/otf）で
  cmap・kern・name を実体化して測ったところ、
  cmap 保有1,845件（cmap 辞書4,416件、形式14
  `uvsDict` 1件）、kern 保有12件（`kernTable`
  12件）、name 保有1,845件で、`tables`・
  `kernTables`・`names` は全て素の `list`、cmap
  辞書・`uvsDict`・`kernTable` は全て素の `dict`
  であった。是正後に全1,845件で本判定を実行し、
  拒否0件・未捕捉例外0件を確認した。

## 是正内容

- `modify/modify_proto.py` に新規
  `_check_container_overrides` を追加し、
  `_check_table_entities` 内で cmap 補助・
  サブテーブル判定（compiler117・115）、kern
  サブテーブル判定（compiler119）、name レコード
  判定（compiler120）の直後に全入口
  （`open_input`・`plan_bases`・`make_plan`・
  `apply_modify`・`generate_payload`・
  `program_from_source`）で部分変更前に判定する。
  正規クラス（`table__c_m_a_p`・`table__k_e_r_n`・
  `table__n_a_m_e`）の実体だけを対象とし、
  DefaultTable 生バイト列形・タグと対応しない
  正規クラスの配置は既存受理を維持する。
- 境界は次のとおり。`tables`・`names` 列は
  `__iter__`・`__len__`・`sort`、`kernTables` 列
  （tuple 形を含む）は `__iter__`・`__len__`、
  cmap 辞書は `items`・`keys`・`values`・`get`・
  `__iter__`・`__len__`・`__getitem__`・
  `__contains__` と基底にない `__bool__` の追加、
  `uvsDict` は `items`・`keys`・`__getitem__` と
  その項目列の `__iter__`、`kernTable` 辞書は
  `items`・`__len__` について、インスタンス影が
  なくクラスの各メソッドが基底列・辞書のもの
  （同一オブジェクト）で、属性取得
  （`__getattribute__`/`__getattr__`）の上書きが
  ないことを既存 `TH070` で確かめる。素の値が空
  でも上書きが有無・内容を捏造し得るため除かない。
  判定では対象のメソッド・記述子を呼ばない
  （テストで `__iter__` 未呼出を確認）。
- クラス属性の列・辞書（`names`・`kernTables`・
  `kernTable` の既存受理形と、compile・ソース
  経路が `getattr` で読む cmap・`uvsDict`・
  `tables`）も対象とし、本判定を迂回する cmap・
  `uvsDict` のクラス記述子（データ記述子は
  インスタンス辞書より優先して読まれるため辞書の
  値より先に確かめる）と、生データ形で判定が見
  ないクラス属性だけの cmap も同じ文面で止める
  （`tables`・`kernTables`・`names`・`kernTable`
  の記述子は compiler117・119・120 が既に止める）。
- 既存診断（列/辞書でない形・data と cmap 辞書の
  併存・形式とクラスの不一致・未知形式 kern 等）
  の文面・優先順は変えない（テストで維持確認）。
  未実体化の lazy 入力は対象テーブルを実体化せず
  判定を省く。生バイト列形・生データ形・欄欠落・
  上書きのないサブクラス・同一メソッドの再代入・
  素のクラス属性の列・辞書・共有辞書・tuple の
  `kernTables`・呼ばれないメソッドの上書き・
  stub 形・対象限定入口（`extract_outline`・
  `cap_height_ref`）の既存受理は維持する。
- 正常入力バイトは不変である（合成正常入力の
  `modify_source` 出力ハッシュ
  `673015a6643118e7…`、DejaVuSans Modify Align の
  出力ハッシュ `a44655de8212…` は compiler83〜125
  と一致）。システムフォントの実測は上記のとおり
  で、誤拒否の追加なし・未捕捉例外の追加なし。
- 旧期待追随はなし。期待緩和はない。

## テスト

- 新規 `modify/test_compiler126_residual_a.py`
  140/140 PASS（分母は本スイート140件のみ）。
  状態依存上書き5形×5入口=25件、その他の上書き
  32件（`tables`/`kernTables`/`names` の
  `__len__`・`sort`・tuple `__iter__`・空列捏造、
  cmap 辞書8メソッド、`uvsDict` 3メソッド・項目列
  `__iter__`、影3形、属性取得2形、cmap 記述子・
  生データ形クラス属性 cmap、クラス属性列・辞書
  3形、2件目サブテーブル2形）、reader 残存1件、
  `apply_modify` 部分変更なし・`__iter__` 未呼出
  2件、既存診断文面維持7件、正常形12形×5入口=
  60件（通常・上書きなしサブクラス・同一メソッド
  再代入・呼ばれないメソッド上書き・
  `kernTables` sort 上書き・tuple・共有辞書・
  クラス属性・`names`/`kern` 欠落・未知形式 kern・
  `uvsDict` 通常形）、保存・再読込保持1件、
  生データ形・生バイト列形・lazy・stub・対象限定
  入口7件、実フォント3件、出力バイト不変2件を
  含む。
- 関連回帰は下記のとおり実行し全て PASS（分母は
  各スイート単独、合算しない。UNINTEGRATED の
  FAIL 表示は維持）:
  `modify/test_compiler80_k05a.py` 104/104、
  80k05b 60/60、96残A 110/110、98残A 153/153、
  104残A 92/92、107残A 209/209、115残A 89/89、
  117残A 73/73、118残A 33/33、119残A 125/125、
  120残A 150/150、123残A 137/137、124残A 159/159、
  125残A 222/222、125残D 129/129、126残D 139/139、
  k05_modify_api 110/110、test_modify 74/74、
  integration 23/23・integration4 38/38・
  integration5 75/75・round8_fullpath 27/27
  （22スイート全 exit 0）。

## 仕様・文書（統合担当への明記）

- 仕様変更履歴126に、cmap の `tables` 列・cmap
  辞書（形式14の `uvsDict` とその項目列を含む）・
  `kernTables` 列・`kernTable` 辞書・`names` 列の
  サブクラス上書き（判定・保存・ソース経路が呼ぶ
  メソッド。容器ごとの集合は上記境界のとおり）・
  インスタンス影・属性取得の上書き、cmap・
  `uvsDict` のクラス記述子と生データ形のクラス
  属性だけの cmap が全入口で既存 `TH070` となる
  こと、判定では対象のメソッド・記述子を呼ばず
  基底列・辞書そのものの振る舞いであることだけを
  確かめること、素の値が空でも除かないことを
  明記すること。従来は全入口受理され保存内容が
  走査内容と乖離したか保存時・入口内で未捕捉例外
  となったこと、既存診断文面は不変であること、
  生バイト列形・生データ形・欄欠落・上書きのない
  サブクラス・同一メソッドの再代入・素のクラス
  属性の列・辞書・共有辞書・tuple の `kernTables`・
  呼ばれないメソッドの上書き・stub 形・対象限定
  入口の既存受理は維持すること、正常入力バイト
  不変、旧期待追随なしも併記すること。

## 変更ファイル

- `modify/modify_proto.py`
  （新規 `_check_container_overrides`、
  `_check_table_entities` の docstring へ
  compiler126 系統A 段落を追記、cmap・kern・name
  の呼出3件とコメント）
- `modify/test_compiler126_residual_a.py`（新規）
- `reports/compiler126-residual-a.md`（本報告）

## 残FAIL

- 必須テーブル内容の構造不正全般の残り（未知版
  `OS/2` の生バイト保持、fvar・avar・cmap・kern・
  name・グリフ内部部品以外のテーブル内部部品
  （gvar・cvar・sbix・CBDT/EBDT・SVG 等）の
  compile 上書き、判定/保存経路で呼ばれない
  メソッドの上書き（列の `__getitem__`・
  `__bool__`・`__contains__`・`__reversed__`・
  `append` 等、`kernTables` の `sort`、
  `kernTable` の `keys`・`values`・`get`・
  `__iter__`・`__contains__`・`__bool__`・`copy`、
  cmap 辞書の `copy`・`pop` 等を含む）、
  `uvsDict` 項目対自体の上書き、要素（キー・値・
  str・int・float 等）のサブクラス上書き、部品
  位置の構造不正と欄欠落、タグ・欄と対応しない
  正規クラスの配置、正規クラス自体の converters
  差し替え、出自・`__class__` まで偽る差し替え等
  の判定材料自体を偽るもの、生成側 post 名の
  正規化形そのもの、Modify 既知グリフ名との post
  名照合等）。
- 既知残FAIL（UNINTEGRATED 3件、K04/K05/K06/K08 の
  未解消分、serif系TH067緩和の裁定待ち等）は本系統
  では触れていない。
- GA・凍結・完了宣言なし。rc64凍結版は不変。
  beta1成果物ZIPは不変（本系統では作成・上書きして
  いない）。

## 仕様変更履歴126 追記文案

cmap の tables 列・cmap 辞書（形式14の uvsDict と
その項目列を含む）・kernTables 列・kernTable 辞書・
names 列のサブクラス上書き（判定・保存・ソース経路が
呼ぶメソッド）・インスタンス影・属性取得の上書き、
cmap・uvsDict のクラス記述子と生データ形のクラス
属性だけの cmap は全入口で既存 TH070 となる。判定
では対象のメソッド・記述子を呼ばず、基底列・辞書
そのものの振る舞いであることだけを確かめる。素の値が
空でも上書きが有無・内容を捏造し得るため除かない。
従来は全入口受理され、保存内容が判定で走査した内容と
乖離したか保存時・入口内で未捕捉例外となった。既存
診断文面は不変である。生バイト列形・生データ形・
欄欠落・上書きのないサブクラス・同一メソッドの
再代入・素のクラス属性の列・辞書・共有辞書・tuple の
kernTables・呼ばれないメソッドの上書き・stub 形・
対象限定入口の既存受理は維持する。正常入力バイトは
不変、旧期待追随なし。
