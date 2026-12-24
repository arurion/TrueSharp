# コンパイラ compiler120 系統A 報告（2026-12-24）

残FAIL「cmap・kern 以外のテーブル内部部品の compile
上書き」（`reports/compiler119.md`・
`reports/compiler119-residual-a.md` の残FAIL）のうち、
保持テーブル name のレコード（`NameRecord`）の
`toBytes`・`getEncoding`・`__lt__` 上書き・構築形・
欄記述子を是正した。name テーブル compile は `names` を
整列（`__lt__`、内部で `toBytes`）し、各レコードの
`toBytes`（内部で `getEncoding`）の戻り値を文字列実体
として書き、ID 欄と `offset`/`length` は `sstruct.pack`
がレコードの `__dict__` から直接読む。bytes 文字列
レコードの `toBytes` インスタンス影（別文字列を返す）・
`toBytes` を上書きするサブクラス・`toBytes` を持つ
duck 構築形は全入口を受理し、判定で走査した `string` と
保存内容が乖離していた（保存・再読込で Hello が EVIL へ
化ける）。例外を投げる影と `toBytes` を持たない duck
構築形、`__lt__` 上書きサブクラス（例外・逆順整列）、
`getEncoding` 影・上書き、ID 欄のクラス属性・
プロパティ（保存時未捕捉 `KeyError`）、`offset`/
`length` プロパティ（保存時未捕捉 `AttributeError`）、
`__dict__` サブクラス（`platformID` が化ける）、状態依存
の `names` プロパティも全入口受理・保存内容乖離か保存時
未捕捉例外となっていた。str 文字列では判定自体が対象の
`toBytes` を呼んでいた。判定では対象のメソッド・記述子
を呼ばず、実体が `NameRecord` であること、属性取得の
上書きと辞書差し替えがないこと、`toBytes`・
`getEncoding`・`__lt__` が正規クラスのもの（同一
オブジェクト・出自一致）であること、compile と判定が
読む欄のクラス記述子と ID 欄のクラス属性だけの形が
ないことを既存コード `TH070`（新規診断なし）で確かめる。
本判定を迂回する name テーブル自体の `names`・`format`
記述子も同じ文面で止める。判定側の文字列長測定も対象の
`toBytes` を呼ばず正規の符号化規則で直接測る形へ改めた。
正常入力バイトは不変、旧期待追随なし、期待緩和なし。
GA・凍結・完了宣言ではない。UNINTEGRATED 3件ほか既知
残FAILは未解消（FAIL表示を維持）。仕様変更履歴120・
統合回帰・ZIP・pushは統合担当が直列実施する。仕様・
STATUS・統合報告・kit/fullpath系・ga-leanには触れて
いない。serif系TH067緩和はユーザー裁定が必要なため
触れていない。受け入れ31件は分母分離のため統合報告側で
単独実行する。

## 候補比較と選定理由

- 候補は「cmap・kern 以外のテーブル内部部品の compile
  上書き（GSUB 配下等）」「未知版 `OS/2` 生バイト保持」
  「判定/保存経路で呼ばれないメソッド上書き」「出自
  まで偽る差し替え」だった。GSUB 配下・座標
  オブジェクト・コンポーネント等は範囲が広く部品ごとの
  境界設計が要るため、内部部品の中でも cmap・kern
  サブテーブル（compiler115・119）と同型で、判定が走査
  する内容（レコード欄・`string`）と保存段が呼ぶ
  `toBytes`・`__lt__`・`getEncoding` が1対1に対応する
  name レコードに絞った。実在フォントの name レコードは
  全て正規クラスそのものであるため（下記実測）、誤拒否
  なしに閉じられる。
- 未知版 `OS/2` 生バイト保持は、将来版の欄構成を現行の
  意味論で閉じると保持出力を壊し得るため compiler99 が
  意図して残した形であり、止める根拠が弱い。判定/保存
  経路で呼ばれないメソッド（name レコードの
  `toUnicode`・`toStr`・`isUnicode`・`toXML`・
  `fromXML`・`__eq__` 影・上書き）は実測でも保存内容が
  正常形と一致し乖離がないため止めず、既存受理を維持
  した。出自まで偽る差し替えは判定材料自体を偽るもので、
  この境界では閉じられないため残FAILとした。

## 実測（是正前）

- 3グリフ合成フォント（`.notdef`・H・A）の展開済み
  構築形で測った。bytes 文字列レコード
  （platformID=3・nameID=1・`string=b'Hello'`）の
  `toBytes` インスタンス影（EVIL の UTF-16BE を返す）・
  `toBytes` を上書きするサブクラス・`toBytes` を持つ
  duck 構築形は `plan_bases`・`make_plan`・
  `apply_modify`・`generate_payload`・
  `program_from_source` の全入口を受理し、保存・再読込
  で文字列が EVIL へ化けた。例外を投げる `toBytes` 影と
  `toBytes` を持たない duck 構築形は全入口受理・保存時
  未捕捉 `RuntimeError`/`AttributeError` となった。
- `__lt__` 上書きサブクラスは例外形が保存時未捕捉
  `RuntimeError`、逆順形が保存・再読込でレコード順が
  逆転した。`getEncoding` 影・上書き（str 文字列）は
  符号化が判定の想定（UTF-16BE）と変わり保存文字列が
  化けた。ID 欄のクラス属性のみ・`platformID`
  プロパティは保存時未捕捉 `KeyError`、`offset`/
  `length` プロパティは保存時未捕捉 `AttributeError`、
  `__dict__` サブクラスは保存・再読込で `platformID` が
  3 から 1 へ化け、状態依存の `names` プロパティは判定
  と保存で別レコード列になった。str 文字列＋`toBytes` 影
  では判定自体が影を呼んでいた（入口ごとに呼出を確認）。
- 上書きのないサブクラス、クラス属性の `names` 列・
  `string`、plain クラス `platformID`＋辞書値、
  `toUnicode` 等・`__eq__` のみの上書きは全入口受理・
  保存内容が正常形と一致した（呼ばれないメソッド）。
- システムフォント1,849ファイル（TTC 4件は読込対象外、
  残り1,845件）は全件 name 保有で、レコード31,125件は
  全て `NameRecord` そのものだった。是正後に全1,845件で
  name を実体化して本判定と `_check_table_entities` を
  実行し、拒否0件を確認した。

## 是正内容

- `modify/modify_proto.py` に
  `_check_name_record_compile` を新設し、
  `_check_table_entities` 内で name テーブル compile
  判定（compiler112）の直後に全入口（`open_input`・
  `plan_bases`・`make_plan`・`apply_modify`・
  `generate_payload`・`program_from_source`）で
  部分変更前に判定する。対象は実体化済み name
  （`table__n_a_m_e`）の全レコードで、実体が
  `NameRecord` のインスタンスであること（欄の形が読める
  duck 構築形だけを止める）、属性取得
  （`__getattribute__`/`__getattr__`）の上書きと辞書
  差し替えがないこと、`toBytes`・`getEncoding`・
  `__lt__` のインスタンス影がなくクラスの各メソッドが
  正規クラスのもの（同一オブジェクト）で関数の出自
  （`__module__`/`__qualname__`）が正規クラスと一致
  すること（正規クラス自体への差し替えも止める）、
  compile と判定が読む欄（`platformID`・`platEncID`・
  `langID`・`nameID`・`string`・`offset`・`length`）の
  クラス記述子がなく、ID 欄がクラス属性だけにあり
  `__dict__` にない形でないことを既存 `TH070` で
  確かめる。本判定を迂回する name テーブル自体の
  `names`・`format` 記述子も同じ文面で止める。判定では
  対象のメソッド・記述子を呼ばない（テストで未呼出を
  確認）。
- 判定側 `_check_name_materialized` の str 文字列の長さ
  測定は、対象レコードの `toBytes` を呼ぶ形から正規の
  符号化規則（`getEncoding`）で直接測る形へ改めた
  （正規レコードでは結果同一。`getEncoding` 上書き形は
  本判定が先に止める）。既存の符号化不可診断文面は不変。
- 欄欠落・範囲外・`names` が列でない形等は既存の name
  判定（compiler98）の文面・優先順を保つため本判定では
  除き、そちらへ委ねる（`platformID=70000`・`names`
  None/tuple・レコード None・`string` int・`format=1`・
  duck 欄不正の既存文面をテストで維持確認）。クラス
  属性の `names` 列（素の列）内のレコードも判定対象と
  する。
- 未実体化の lazy 入力は name を実体化せず判定を省く
  （ファイル由来のレコードに Python 上書きは生じない）。
  `DefaultTable` 生バイト列形・`names` 欠落・上書きの
  ないサブクラス・同一関数のクラス再代入・クラス属性の
  `names` 列・`string`・plain クラス ID 欄＋辞書値・
  stub 形・対象限定入口（`extract_outline`・
  `cap_height_ref`）の既存受理は維持する。
- 正常入力バイトは不変である（合成正常入力の
  `modify_source` 出力ハッシュ
  `673015a6643118e7…`、DejaVuSans Modify Align の
  出力ハッシュ `a44655de8212…` は compiler83〜119
  と一致）。システムフォントの実測は上記のとおりで、
  誤拒否の追加なし・未捕捉例外の追加なし。
- 旧期待追随はなし。期待緩和はない。

## テスト

- 新規 `modify/test_compiler120_residual_a.py`
  150/150 PASS（分母は本スイート150件のみ）。
  上書き・構築形の全入口5件×5入口=25件、その他の
  上書き・構築形19件（例外影、duck 2形、`getEncoding`
  影・上書き、`__lt__` 影・逆順、2件目、属性取得2形、
  欄プロパティ・クラス属性5形、`format` プロパティ、
  クラス属性列内の影、辞書サブクラス、出自偽装）、
  reader 残存1件、正規クラス差し替え3件、
  `apply_modify` 部分変更なし・`toBytes` 未呼出2件、
  既存 name 診断文面維持8件、正常形16形×5入口=80件、
  生バイト列形・lazy・stub・対象限定入口5件、実フォント
  5件（name 実体化 plan_bases 3件＋program 2件。
  LiberationSerif の program 経路は serif 系 TH067 の
  既存境界のため使わない）、出力バイト不変2件を含む。
- 関連回帰は下記のとおり実行し全て PASS（分母は
  各スイート単独、合算しない。UNINTEGRATED の FAIL
  表示は維持）:
  `modify/test_compiler98_residual_a.py` 153/153、
  119残A 125/125、118残A 33/33、117残A 73/73、
  115残A 89/89、112残A 97/97、111残A 160/160、
  k05_modify_api 110/110、test_modify 74/74、
  integration 23/23、integration4 38/38、
  integration5 75/75（12スイート全 exit 0）。

## 仕様・文書（統合担当への明記）

- 仕様変更履歴120に、name レコードの `toBytes`・
  `getEncoding`・`__lt__` 上書き（インスタンス影・
  サブクラス・正規クラス自体への差し替え）・構築形
  （duck 形）・欄記述子・ID 欄のクラス属性だけの形・
  辞書差し替えが全入口で既存 `TH070` となること、判定
  では対象のメソッド・記述子を呼ばず正規クラスの
  メソッドそのもの（同一オブジェクト・出自一致）で
  あることだけを確かめること、属性取得の上書きと
  compile・判定が読む欄のクラス記述子、本判定を迂回
  する name テーブル自体の `names`・`format` 記述子も
  同じ文面で止めること、判定側の文字列長測定も対象の
  `toBytes` を呼ばず正規の符号化規則で直接測ることを
  明記すること。従来は全入口受理され保存内容が走査内容と
  乖離した／保存時未捕捉例外となり、str 文字列では判定
  自体が対象の `toBytes` を呼んでいたこと、欄欠落・
  範囲外等の既存 name 診断文面は不変であること、lazy
  未実体化・生バイト列形・上書きのないサブクラス・同一
  関数の再代入・クラス属性の `names` 列・`string`・
  stub 形・対象限定入口の既存受理は維持すること、正常
  入力バイト不変、旧期待追随なしも併記すること。

## 変更ファイル

- `modify/modify_proto.py`
  （`_check_name_record_compile` 新設、
  `_check_table_entities` からの呼出と docstring 追記、
  `_check_name_materialized` の文字列長測定を対象
  `toBytes` 非呼出へ変更、name 正規クラスの import）
- `modify/test_compiler120_residual_a.py`（新規）
- `reports/compiler120-residual-a.md`（本報告）

## 残FAIL

- 必須テーブル内容の構造不正全般の残り（未知版
  `OS/2` の生バイト保持、cmap・kern・name 以外の
  テーブル内部部品（GSUB 配下・座標オブジェクト・
  コンポーネント等）の compile 上書き、判定/保存経路で
  呼ばれないメソッド（name レコードの `toUnicode`・
  `toStr`・`isUnicode`・`toXML`・`fromXML`・`__eq__`、
  kern・cmap サブテーブルの `decompile`・`toXML`・
  `fromXML` 等）の上書き、正規クラスでない cmap 実体の
  `decompile` 上書き、`tables` 列・cmap 辞書・
  `kernTables` 列・`kernTable` 辞書・`names` 列の
  サブクラス上書き、出自まで偽る差し替え等の判定材料
  自体を偽るもの、タグと対応しない正規クラスの配置、
  生成側 post 名の正規化形そのもの、Modify 既知グリフ
  名との post 名照合等）。
- 既知残FAIL（UNINTEGRATED 3件、K04/K05/K06/K08 の
  未解消分、serif系TH067緩和の裁定待ち等）は本系統
  では触れていない。
- GA・凍結・完了宣言なし。rc64凍結版は不変。

## 仕様変更履歴120 追記文案

name レコードの toBytes・getEncoding・__lt__ 上書き
（インスタンス影・サブクラス・正規クラス自体への
差し替え）・構築形（duck 形）・属性取得の上書き・辞書
差し替え・compile と判定が読む欄（platformID・
platEncID・langID・nameID・string・offset・length）の
クラス記述子・ID 欄のクラス属性だけの形は全入口で既存
TH070 となる。判定では対象のメソッド・記述子を呼ばず、
正規クラスのメソッドそのもの（同一オブジェクト・出自
一致）であることだけを確かめる。本判定を迂回する name
テーブル自体の names・format 記述子も同じ文面で止める。
判定側の文字列長測定も対象の toBytes を呼ばず正規の
符号化規則で直接測る。従来は全入口受理され、保存内容が
判定で走査したレコード欄・string と乖離した／保存時
未捕捉例外となり、str 文字列では判定自体が対象の
toBytes を呼んでいた。欄欠落・範囲外等の既存 name 診断
文面は不変である。lazy 未実体化・DefaultTable 生バイト
列形・names 欠落・上書きのないサブクラス・同一関数の
クラス再代入・クラス属性の names 列・string・stub 形・
対象限定入口の既存受理は維持する。正常入力バイトは
不変、旧期待追随なし。
