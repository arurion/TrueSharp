# コンパイラ compiler126 系統D 報告（2026-12-24）

残FAIL「fvar の instances 等の他内部部品 compile
上書き、fvar がない avar」（`reports/compiler125.md`・
`reports/compiler125-residual-a.md` の残FAIL）を是正
した。fvar compile は axes・instances を len・反復で
読み、各 Axis の compile と axisTag、各 NamedInstance
の postscriptNameID と compile（coordinates[軸タグ]）
を呼ぶ。avar compile は最初に ttFont["fvar"].axes を
読む。判定では対象のメソッド・記述子を呼ばず、正規
クラスそのものの振る舞い（上書きなし）であることだけ
を既存 `TH070` で確かめる。生バイト列形・欄欠落・
上書きのないサブクラス・同一関数の再代入・素のクラス
属性の欄・tuple 列・共有部品・余分属性・呼ばれない
メソッドの上書き・stub 形・対象限定入口の既存受理は
維持。正常入力バイト不変。旧期待追随は1件
（`test_compiler125_residual_a.py` の fvar なし avar
受理期待を拒否へ。是正対象そのもの、期待緩和では
ない）。GA・凍結・完了宣言ではない。UNINTEGRATED
3件ほか既知残FAILは未解消（FAIL表示を維持）。仕様
変更履歴126・統合回帰・ZIP・pushは統合担当が直列
実施する。仕様・STATUS・統合報告・kit/fullpath系・
ga-leanには触れていない。serif系TH067緩和はユーザー
裁定が必要なため触れていない。受け入れ31件は分母
分離のため統合報告側で単独実行する。

## 候補比較と選定理由（他系統との分離）

- 担当候補は前弾残FAILの「fvar の instances 等の他
  内部部品 compile 上書き、fvar がない avar」だった。
  compiler125 系統Aは avar compile が軸タグを読む
  fvar axes 経路だけを閉じ、fvar 自体の内部部品と
  fvar がない avar を残FAILとしていたため、その残り
  をそのまま担当した。編集箇所は
  `modify/modify_proto.py` の新規
  `_check_fvar_internals` と avar 判定内の fvar 不在
  判定、`_check_table_entities` の呼出・docstring
  追記のみで、系統Aの compiler126 記述
  （cmap・kern・name の列/辞書域）とは重ならない
  ことを編集後に確認した。
- fvar・avar 自体は `open_input` が既存 TH070
  （非対応テーブル）で止めるが、直接 TTFont 入口
  （plan_bases 等）では正常形の既存受理が維持されて
  いるため、テーブル自体の拒否には広げず、内部部品
  の上書き・構築形と avar の対 fvar 不在だけを閉じた。
  未知版 `OS/2` 生バイト保持・gvar・cvar・sbix 等の
  他テーブル内部部品は範囲を広げすぎないため残FAIL
  とした。

## 実測（是正前）

- 3グリフ合成フォント（`.notdef`・H・A）へ付けた
  展開済み構築形で測った。NamedInstance の compile
  インスタンス影（座標 700→100 へ書き換える）、Axis
  の compile 影（maxValue 900→100）、例外を投げる
  compile 影、axes・instances 列の `__iter__` 上書き
  （空列を見せる）、coordinates 辞書の `__getitem__`
  上書き（700→100）、compile を持つ duck
  NamedInstance、Axis の maxValue プロパティ、
  NamedInstance の postscriptNameID プロパティ、fvar
  の axes プロパティは `plan_bases`・`make_plan`・
  `apply_modify`・`generate_payload`・
  `program_from_source` の全入口を受理し、保存・
  再読込で内容が化けるか保存時に未捕捉例外
  （RuntimeError・KeyError・struct.error）となった。
- fvar がない正規 avar（segments 欠落形を含む）も
  全入口を受理し、保存時に avar compile の
  ttFont["fvar"] で未捕捉 KeyError
  （`'fvar' table not found`）となった。生バイト列形
  avar は compile が fvar を読まず保存できたため
  既存受理を維持した。avar＋生バイト列形 fvar・
  axes 欠落 fvar は保存時に未捕捉 AttributeError と
  なるが、欄欠落・生保持形の既存受理と同じ境界の
  ため残FAILとした。fvar 実体 None は既存 TH070
  だった。`open_input` は fvar・avar 自体を既存
  文面で止めた。
- システムフォント1,845ファイル（ttf/otf）中 fvar・
  avar 保有は各0件で、誤拒否の追加はなかった。
  正常形は合成正常形（fvar 単独・fvar+avar v1/v2・
  tuple 列・上書きなしサブクラス等）の全入口受理と
  保存・再読込の内容保持で確認した。

## 是正内容

- `modify/modify_proto.py` に新規
  `_check_fvar_internals` を追加し、
  `_check_table_entities` から fvar で呼ぶ。実体化
  済みで正規クラス（`table__f_v_a_r`）の実体だけを
  対象とし（DefaultTable 生バイト列形・タグと対応
  しない正規クラスの配置は既存受理を維持）、判定では
  対象のメソッド・記述子を呼ばない。axes・instances
  のクラス記述子、列でない構築形と `__iter__`・
  `__len__` 上書き、各要素が Axis・NamedInstance で
  ない duck 構築形、要素の属性取得の上書き、compile
  のインスタンス影・サブクラス上書き（同一関数の
  再代入は除く）、compile が読む欄（Axis の
  axisTag・minValue・defaultValue・maxValue・flags・
  axisNameID、NamedInstance の subfamilyNameID・
  flags・postscriptNameID・coordinates）のクラス
  記述子、coordinates が辞書でない構築形と
  `__getitem__` 上書きを既存 `TH070` で確かめる。
  列・辞書は保存段が呼ぶメソッドの上書き・影と属性
  取得の上書きがないことを確かめる。
- fvar がない avar は `_check_avar_colr_cpal_internals`
  の avar 判定側で、実体化済みテーブルにも reader に
  も fvar タグがない正規 avar だけを同じ `TH070`
  （「テーブル avar はあるが対の fvar テーブルがなく
  構造として読めない」）で止める。segments 等の既存
  avar 判定の文面・優先順は変えず、その後に判定する。
  reader にある lazy fvar は compile が実体化する
  ため present とし、ここでは実体化しない。生保持形
  avar は compile が fvar を読まないため対象外とし、
  fvar 実体 None・生保持形 fvar・対応しない正規
  クラスの配置は既存判定・既存受理へ委ねる。
- 全入口（`open_input`・`plan_bases`・`make_plan`・
  `apply_modify`・`generate_payload`・
  `program_from_source`）で部分変更前に判定する
  （`open_input` は fvar・avar 自体の既存文面が先に
  立つ）。未実体化の lazy 入力は実体化せず判定を
  省く。生バイト列形・欄欠落（axes・instances・
  coordinates・要素の欄等）・上書きのないサブクラス・
  同一関数のクラス再代入・素のクラス属性の欄・tuple
  列・共有部品・余分属性・呼ばれないメソッド
  （decompile・toXML・列の `__getitem__`・
  coordinates の items 等）の上書き・stub 形・対象
  限定入口（`extract_outline`・`cap_height_ref`）の
  既存受理は維持する。
- 正常入力バイトは不変である（合成正常入力の
  `modify_source` 出力ハッシュ
  `673015a6643118e7…`、DejaVuSans Modify Align の
  出力ハッシュ `a44655de8212…` は compiler83〜125
  と一致）。システムフォントの実測は上記のとおりで、
  誤拒否の追加なし・未捕捉例外の追加なし。
- 旧期待追随は1件（上記 fvar なし avar。期待緩和
  ではない）。

## テスト

- 新規 `modify/test_compiler126_residual_d.py`
  139/139 PASS（分母は本スイート139件のみ）。
  上書き・fvar なし avar 6形×5入口=30件、その他の
  上書き・構築形26件（compile サブクラス・例外影、
  列 `__len__`・tuple 列、非列・非辞書、duck 2形、
  欄プロパティ3形、クラス属性内の上書き2形、2件目
  要素2形、`__getattribute__` 2形、列/辞書への影
  2形、segments 欠落・v2・サブクラスの fvar なし
  avar 3形）、reader 残存2件、`apply_modify` 部分
  変更なし・compile 未呼出2件、既存診断文面維持
  7件（fvar None・テーブル compile 影・avar segments
  優先順・open_input 2件を含む）、正常形10形×5入口
  =50件、既存受理維持8件、保存・再読込保持1件、
  lazy・reader のみ fvar・stub・対象限定入口6件、
  実フォント5件（plan_bases 3件＋program 2件。
  LiberationSerif の program 経路は serif系 TH067 の
  既存境界のため使わない）、出力バイト不変2件を含む。
- 関連回帰は下記のとおり実行し全て PASS（分母は
  各スイート単独、合算しない。UNINTEGRATED の FAIL
  表示は維持）:
  `modify/test_compiler123_residual_a.py` 137/137、
  123残D 124/124、124残A 159/159、124残D 117/117、
  125残A 222/222、125残D 129/129、
  k05_modify_api 110/110、test_modify 74/74、
  integration 23/23、integration4 38/38、
  integration5 75/75、round8_fullpath 27/27
  （12スイート全 exit 0）。

## 仕様・文書（統合担当への明記）

- 仕様変更履歴126に、fvar 配下の内部部品
  （axes・instances 列、Axis・NamedInstance の
  compile・欄記述子・属性取得、coordinates 辞書）の
  上書き・構築形と、fvar がない正規 avar が全入口で
  既存 `TH070` となること、判定では対象のメソッド・
  記述子を呼ばず正規クラスそのものの振る舞いである
  ことだけを確かめること、reader にある lazy fvar は
  実体化せず present とし生保持形 avar は対象外で
  あることを明記すること。従来は全入口受理され保存
  内容が化けるか保存時に未捕捉例外となったこと、
  既存診断文面（open_input の非対応テーブル、fvar
  実体 None、avar segments 等）は不変であること、
  生バイト列形・欄欠落・上書きのないサブクラス・同一
  関数の再代入・素のクラス属性の欄・tuple 列・共有
  部品・余分属性・呼ばれないメソッドの上書き・stub
  形・対象限定入口の既存受理は維持すること、正常
  入力バイト不変、旧期待追随1件（fvar なし avar、
  是正対象そのもの）も併記すること。

## 変更ファイル

- `modify/modify_proto.py`
  （新規 `_check_fvar_internals` と fvar 呼出、avar
  判定内へ fvar 不在判定を追加、NamedInstance の
  import、`_check_avar_colr_cpal_internals` と
  `_check_table_entities` の docstring 追記。
  cmap・kern・name 等の系統A担当域には触れていない）
- `modify/test_compiler126_residual_d.py`（新規）
- `modify/test_compiler125_residual_a.py`
  （fvar なし avar の旧期待追随1件）
- `reports/compiler126-residual-d.md`（本報告）

## 残FAIL

- 必須テーブル内容の構造不正全般の残り（未知版 `OS/2`
  の生バイト保持、fvar・avar 以外のテーブル内部部品
  （gvar・cvar・sbix・CBDT/EBDT・SVG 等）の compile
  上書き、fvar の欄欠落（axes・instances・
  coordinates・要素の欄）と avar＋生保持形 fvar・
  axes 欠落 fvar、欄の値の型/範囲・coordinates の
  軸キー欠落等の部品位置の構造不正、判定/保存経路で
  呼ばれないメソッドの上書き、タグ・欄と対応しない
  正規クラスの配置、str・float 等のサブクラス上書き、
  出自まで偽る差し替え等の判定材料自体を偽るもの、
  生成側 post 名の正規化形そのもの、Modify 既知
  グリフ名との post 名照合等）。
- 既知残FAIL（UNINTEGRATED 3件、K04/K05/K06/K08 の
  未解消分、serif系TH067緩和の裁定待ち等）は本系統
  では触れていない。
- GA・凍結・完了宣言なし。rc64凍結版は不変。
  beta1成果物ZIPは不変（本系統では作成・上書きして
  いない）。

## 仕様変更履歴126 追記文案

fvar 配下の内部部品（axes・instances 列の
__iter__・__len__、Axis・NamedInstance の compile・
属性取得・compile が読む欄の記述子、coordinates
辞書の __getitem__）の上書き・構築形（duck・非列・
非辞書）と、fvar がない正規 avar は全入口で既存
TH070 となる。判定では対象のメソッド・記述子を
呼ばず、正規クラスそのものの振る舞いであることだけを
確かめる。reader にある lazy fvar は実体化せず
present とし、compile が fvar を読まない生保持形
avar は対象外である。従来は全入口受理され、保存・
再読込で内容が化けるか保存時に未捕捉例外となった。
既存診断文面は不変である。生バイト列形・欄欠落・
上書きのないサブクラス・同一関数の再代入・素の
クラス属性の欄・tuple 列・共有部品・余分属性・
呼ばれないメソッドの上書き・stub 形・対象限定入口の
既存受理は維持する。正常入力バイトは不変、旧期待
追随は fvar なし avar の1件のみ（是正対象そのもの）。
