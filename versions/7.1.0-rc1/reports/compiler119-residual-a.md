# コンパイラ compiler119 系統A 報告（2026-12-24）

残FAIL「cmap 以外のテーブル内部部品の compile 上書き」
（`reports/compiler118.md`・
`reports/compiler118-residual-a.md` の残FAIL）のうち、
保持テーブル kern のサブテーブル compile 上書き・
構築形・形式と正規クラスの不一致を是正した。形式0
サブテーブルの compile インスタンス影・compile を
上書きするサブクラス・compile を持つ duck 構築形は
全入口を受理し、判定で走査した `kernTable` と保存
内容が乖離していた（保存・再読込で値が -50 から
-999 へ化ける、ペアが消える）。戻り値が str・例外を
投げる compile 影と compile を持たない duck 構築形、
未知形式サブテーブルの compile 影・duck 形、形式と
正規クラスが対応しない配置も全入口受理・保存時
未捕捉例外となっていた。判定では対象の compile を
呼ばず、形式と正規クラス（形式0は
`KernTable_format_0`、未知形式は
`KernTable_format_unkown`）の一致、属性取得の上書き
なし、compile が正規クラスのもの（同一オブジェクト・
出自一致）であること、compile と判定が読む欄の
クラス記述子がないことを既存コード `TH070`（新規
診断なし）で確かめる。本判定を迂回する kern テーブル
自体の `version`・`kernTables` 記述子も同じ文面で
止める。正常入力バイトは不変、旧期待追随なし、
期待緩和なし。GA・凍結・完了宣言ではない。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示を
維持）。仕様変更履歴119・統合回帰・ZIP・pushは
統合担当が直列実施する。仕様・STATUS・統合報告・
kit/fullpath系・ga-leanには触れていない。serif系
TH067緩和はユーザー裁定が必要なため触れていない。
受け入れ31件は分母分離のため統合報告側で単独実行する。

## 候補比較と選定理由

- 候補は「cmap以外のテーブル内部部品の compile
  上書き」「未知版 `OS/2` 生バイト保持」「判定/保存
  経路で呼ばれないメソッド上書き」「出自まで偽る
  差し替え」だった。GSUB 配下・座標オブジェクト・
  コンポーネント等は範囲が広く部品ごとの境界設計が
  要るため、内部部品の中でも cmap サブテーブル
  （compiler115）と同型で、判定が走査する内容
  （`kernTable`・未知形式の `data`）と保存段が呼ぶ
  compile が1対1に対応する kern サブテーブルに絞った。
  実在フォントの kern サブテーブルは全て正規クラス
  そのものであるため（下記実測）、誤拒否なしに
  閉じられる。
- 未知版 `OS/2` 生バイト保持は、将来版の欄構成を
  現行の意味論で閉じると保持出力を壊し得るため
  compiler99 が意図して残した形であり、止める根拠が
  弱い。判定/保存経路で呼ばれないメソッド
  （kern サブテーブルの `decompile`・`toXML`・
  `fromXML` 影）は実測でも保存内容が正常形と一致し
  乖離がないため止めず、既存受理を維持した。出自
  まで偽る差し替えは判定材料自体を偽るもので、
  この境界では閉じられないため残FAILとした。

## 実測（是正前）

- 3グリフ合成フォント（`.notdef`・H・A）の展開済み
  構築形で測った。形式0サブテーブル
  （`{('H', 'A'): -50}`）の compile インスタンス影
  （別ペア値 -999 を返す）・compile を上書きする
  サブクラス（空ペアのバイト列を返す）・compile を
  持つ duck 構築形は `plan_bases`・`make_plan`・
  `apply_modify`・`generate_payload`・
  `program_from_source` の全入口を受理し、保存・
  再読込で値が -999 へ化ける／ペアが消えた。戻り値が
  str の compile 影は保存時未捕捉 `TypeError`、例外を
  投げる影は未捕捉 `RuntimeError`、compile を持たない
  duck 構築形は保存時未捕捉 `AttributeError` となった。
- 未知形式（形式2）サブテーブルの compile 影・duck
  形も全入口受理・保存時未捕捉例外となった。形式と
  正規クラスが対応しない配置（形式0クラスに
  `format=2` と `data`、未知形式クラスに `format=0`
  と `kernTable`。判定は `format` 側の欄を読み
  compile はクラス側の欄を読む）も全入口受理・保存時
  未捕捉 `AttributeError` となった。
- 上書きのないサブクラスは全入口受理・保存内容が
  正常形と一致した。`decompile` 影のみの形も保存
  内容が正常形と一致した（呼ばれないメソッド）。
- システムフォント1,849ファイル（TTC 4件は読込対象外、
  残り1,845件）中 kern 保有は12件で、サブテーブルは
  全て `KernTable_format_0` そのもの・形式0だった
  （DejaVuSans 系4件・LiberationSans 系4件・
  LiberationSerif 系4件）。是正後に全1,845件で本判定と
  `_check_table_entities` を実行し、拒否0件を確認した。

## 是正内容

- `modify/modify_proto.py` に
  `_check_kern_subtable_compile` を新設し、
  `_check_table_entities` 内で kern テーブル compile
  判定（compiler112）の直後に全入口（`open_input`・
  `plan_bases`・`make_plan`・`apply_modify`・
  `generate_payload`・`program_from_source`）で
  部分変更前に判定する。対象は実体化済み kern
  （`table__k_e_r_n`）の全サブテーブルで、形式が
  読める形について、形式と正規クラスの一致、属性
  取得（`__getattribute__`/`__getattr__`）の上書き
  なし、compile のインスタンス影なし・クラスの
  compile が正規クラスのもの（同一オブジェクト）で
  関数の出自（`__module__`/`__qualname__`）が正規
  クラスと一致すること（正規クラス自体への差し替えも
  止める）、compile と判定が読む欄（`format`・
  `apple`・`coverage`・`tupleIndex`・`kernTable`、
  未知形式は `format`・`data`）のクラス記述子が
  ないことを既存 `TH070` で確かめる。本判定を迂回
  する kern テーブル自体の `version`・`kernTables`
  記述子も同じ文面で止める。判定では対象の compile・
  記述子を呼ばない（テストで未呼出を確認）。
- 形式不正・`kernTables` が列でない形は既存の kern
  判定（compiler96）の文面・優先順を保つため本判定
  では除き、そちらへ委ねる（`EXTRA` ペア・
  `kernTables` None・`format` 文字列・`format` なし・
  サブテーブルが int の既存文面をテストで維持確認）。
  形式0の `format` は正規クラスのクラス属性である
  ため、インスタンス辞書になくてもクラス属性の素の
  値で形式を決める。クラス属性の `kernTables`
  （素の列）内のサブテーブルも判定対象とする。
- 未実体化の lazy 入力は kern を実体化せず判定を
  省く（ファイル由来のサブテーブルに Python 上書きは
  生じない）。`DefaultTable` 生バイト列形・上書きの
  ないサブクラス・同一関数のクラス再代入・tuple の
  `kernTables`・空 `kernTables`・Apple 形式・未知
  形式のバイト保持・stub 形・対象限定入口
  （`extract_outline`・`cap_height_ref`）の既存受理は
  維持する。明示 kerning の正常 kern への反映も
  従来どおりである。
- 正常入力バイトは不変である（合成正常入力の
  `modify_source` 出力ハッシュ
  `673015a6643118e7…`、DejaVuSans Modify Align の
  出力ハッシュ `a44655de8212…` は compiler83〜118
  と一致）。システムフォントの実測は上記のとおりで、
  誤拒否の追加なし・未捕捉例外の追加なし。
- 旧期待追随はなし。期待緩和はない。

## テスト

- 新規 `modify/test_compiler119_residual_a.py`
  125/125 PASS（分母は本スイート125件のみ）。
  compile 上書き・構築形の全入口5件×5入口=25件、
  その他の上書き・構築形17件（例外・str 影、duck
  2形、未知形式サブクラス、不一致、2件目、属性取得
  2形、欄プロパティ4形、出自偽装、`version`・
  `kernTables` プロパティ、クラス属性列内の影）、
  reader 残存1件、正規クラス差し替え2件、
  `apply_modify` 部分変更なし・compile 未呼出2件、
  既存 kern 診断文面維持5件、正常形12形×5入口=60件、
  明示 kerning 反映1件、生バイト列形・lazy・stub・
  対象限定入口5件、実フォント5件（kern 実体化
  plan_bases 3件＋program 2件。LiberationSerif の
  program 経路は serif 系 TH067 の既存境界のため
  使わない）、出力バイト不変2件を含む。
- 関連回帰は下記のとおり実行し全て PASS（分母は
  各スイート単独、合算しない。UNINTEGRATED の FAIL
  表示は維持）:
  `modify/test_compiler96_residual_a.py` 110/110、
  111残A 160/160、112残A 97/97、115残A 89/89、
  117残A 73/73、118残A 33/33、
  k05_modify_api 110/110、test_modify 74/74、
  integration 23/23、integration4 38/38、
  integration5 75/75（11スイート全 exit 0）。

## 仕様・文書（統合担当への明記）

- 仕様変更履歴119に、kern サブテーブルの compile
  上書き（インスタンス影・サブクラス・正規クラス
  自体への差し替え）・compile 構築形（duck 形）・
  形式と正規クラスの不一致が全入口で既存 `TH070`
  となること、判定では対象の compile を呼ばず正規
  クラスの compile そのもの（同一オブジェクト・
  出自一致）であることだけを確かめること、属性取得
  と compile・判定が読む欄のクラス記述子、本判定を
  迂回する kern テーブル自体の `version`・
  `kernTables` 記述子も同じ文面で止めることを明記
  すること。従来は全入口受理され保存内容が走査内容と
  乖離した／保存時未捕捉例外となったこと、形式不正・
  `kernTables` が列でない形の既存 kern 診断文面は
  不変であること、lazy 未実体化・生バイト列形・
  上書きのないサブクラス・同一関数の再代入・stub 形・
  対象限定入口の既存受理は維持すること、正常入力
  バイト不変、旧期待追随なしも併記すること。

## 変更ファイル

- `modify/modify_proto.py`
  （`_check_kern_subtable_compile` 新設、
  `_check_table_entities` からの呼出と docstring 追記、
  kern 正規クラスの import）
- `modify/test_compiler119_residual_a.py`（新規）
- `reports/compiler119-residual-a.md`（本報告）

## 残FAIL

- 必須テーブル内容の構造不正全般の残り（未知版
  `OS/2` の生バイト保持、cmap・kern 以外のテーブル
  内部部品（GSUB 配下・座標オブジェクト・
  コンポーネント等）の compile 上書き、判定/保存
  経路で呼ばれないメソッド（kern・cmap サブ
  テーブルの `decompile`・`toXML`・`fromXML` 等）の
  上書き、正規クラスでない cmap 実体の `decompile`
  上書き、`tables` 列・cmap 辞書・`kernTables` 列・
  `kernTable` 辞書のサブクラス上書き、出自まで偽る
  差し替え等の判定材料自体を偽るもの、タグと対応
  しない正規クラスの配置、生成側 post 名の正規化形
  そのもの、Modify 既知グリフ名との post 名照合等）。
- 既知残FAIL（UNINTEGRATED 3件、K04/K05/K06/K08 の
  未解消分、serif系TH067緩和の裁定待ち等）は本系統
  では触れていない。
- GA・凍結・完了宣言なし。rc64凍結版は不変。

## 仕様変更履歴119 追記文案

kern サブテーブルの compile 上書き（インスタンス影・
サブクラス・正規クラス自体への差し替え）・compile
構築形（duck 形）・形式と正規クラス（形式0は
KernTable_format_0、未知形式は
KernTable_format_unkown）の不一致は全入口で既存
TH070 となる。判定では対象の compile を呼ばず、正規
クラスの compile そのもの（同一オブジェクト・出自
一致）であることだけを確かめる。属性取得の上書きと、
compile・判定が読む欄（format・apple・coverage・
tupleIndex・kernTable、未知形式は format・data）の
クラス記述子、本判定を迂回する kern テーブル自体の
version・kernTables 記述子も同じ文面で止める。従来は
全入口受理され、保存内容が判定で走査した kernTable・
data と乖離した／保存時未捕捉例外となった。形式
不正・kernTables が列でない形の既存 kern 診断文面は
不変である。lazy 未実体化・DefaultTable 生バイト列形・
上書きのないサブクラス・同一関数のクラス再代入・
stub 形・対象限定入口の既存受理は維持する。正常入力
バイトは不変、旧期待追随なし。
