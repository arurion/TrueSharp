# コンパイラ compiler117 系統A 報告（2026-12-24）

残FAIL「cmap テーブル自体の補助メソッド上書き」
（`reports/compiler116.md` の残FAIL、compiler115 系統Aの
残り）を是正した。実体化済み cmap 実体について、判定・
保存・実体化経路が呼ぶ補助メソッド（`getcmap`・
`getBestCmap`・`buildReversed`・`decompile`・
`ensureDecompiled`）と `tables`・`tableVersion`
記述子の上書き（サブクラス・インスタンス影・
プロパティ/記述子・多重継承で duck が優先する形・
正規クラス自体への差し替え・モジュール名を偽った上書き・
属性取得のインスタンス影）を、既存コード `TH070`
（新規診断なし）で全入口（`open_input`・`plan_bases`・
`make_plan`・`apply_modify`・`generate_payload`・
`program_from_source`）・部分変更前に止める。判定は
新規 `_check_cmap_table_aux` を `_check_table_entities`
の cmap テーブル compile 判定直後・サブテーブル判定前に
呼び、判定自体では対象の補助メソッドを呼ばない。
正規クラス（`table__c_m_a_p`）でない実体
（DefaultTable 生バイト列形等）は、`getcmap`・
`getBestCmap`・`buildReversed`・`ensureDecompiled` を
影・クラスで提供する形だけ止める。上書きのない
サブクラス・同一関数のクラス再代入・影のない
DefaultTable 生バイト列形・stub 形・lazy 未実体化・
対象限定入口（`extract_outline`・`cap_height_ref`・
`resolve_glyph`・`glyph_point_count`。補助メソッドを
呼ばず実体構造を直接読む）の既存受理は維持する。
正常入力バイトは不変、誤拒否は追加していない。
GA・凍結・完了宣言ではない。UNINTEGRATED 3件ほか既知
残FAILは未解消（FAIL表示を維持）。仕様変更履歴117・
統合回帰・ZIP・pushは統合担当が直列実施する。仕様・
STATUS・統合報告・kit/fullpath系・ga-leanには触れて
いない。serif系TH067緩和はユーザー裁定が必要なため
触れていない。受け入れ31件は分母分離のため統合報告側で
単独実行する。

## 候補比較と選定理由

- 候補は「cmap テーブル自体の補助メソッド上書き」と
  「cmap 以外のテーブル内部部品の compile 上書き」
  だった。後者は範囲が広い（GSUB 配下・kern
  サブテーブル・座標オブジェクト・コンポーネント等）ため、
  必須テーブルで正規クラスが定まり、ソース経路が
  `font.getBestCmap()` で既知グリフ・文字別名を決める
  cmap テーブル自体を先に閉じた。他の内部部品は
  残FAILに残す。
- 補助メソッドの範囲は、判定経路（ソース経路の
  `getBestCmap` とその内部の `getcmap`、グリフ順導出の
  `buildReversed`）と実体化経路（`decompile` とその
  内部の `ensureDecompiled`）が呼ぶものに限った。
  `tables`・`tableVersion` 記述子は compile と補助
  メソッドが読む欄であり、判定が読む `__dict__` の値と
  保存時に読む値が乖離するため同じ境界に含めた
  （compiler111 の program プロパティと同型）。
  判定・保存経路で呼ばれないメソッド（`toXML`・
  `fromXML`）の上書きは既存受理を維持し残FAILとして
  明示する（テストでも受理を確認）。
- 判定で対象の補助メソッドを1回呼んで戻り値を確かめる
  案は、任意コード実行と副作用を判定で起こし、状態依存の
  戻り値では保存時との一致も証明できないため採らなかった
  （compiler111〜115 と同じ理由）。戻り値がたまたま
  正しい上書きも止まるが、実在フォントの cmap 実体は
  全て正規クラスそのものしか現れず（下記実測）、
  誤拒否なしに閉じられる。
- クラスの各メソッドは正規クラスのものと同一
  オブジェクトであることと、関数の出自
  （`__module__`/`__qualname__`）が所有クラスと一致する
  ことを確かめる。後者は正規クラス自体への差し替え
  （monkeypatch）とモジュール名偽装を止めるためで、
  出自まで偽る形は判定材料自体の偽装として残FAILに
  残す。

## 実測（是正前）

- 3グリフ合成フォント（`.notdef`・H・A、cmap は形式4と
  形式12）の展開済み構築形で測った。`getBestCmap` 影
  （例外を投げる・文字列を返す）は `plan_bases`・
  `make_plan`・`apply_modify`・`generate_payload` を
  受理し、`program_from_source` では未捕捉
  `RuntimeError`/`TypeError` となった。対応を入れ替える
  `getBestCmap` 影・サブクラス上書きも全入口受理された。
  `getcmap` 影（`None` を返す）は全入口受理され、
  cmap にある文字リテラル宣言が `TH071` へ化けた。
  `buildReversed`・`decompile`・`ensureDecompiled` 影も
  全入口受理された。`tables` プロパティ（`[]` を返す）は
  全入口受理され、保存すると cmap を欠いた内容になった
  （判定は `__dict__` の実サブテーブル列を見ていた）。
  `tableVersion` プロパティも全入口受理された。
  DefaultTable 生バイト列形への `getBestCmap` 影・
  duck クラスも全入口受理され、ソース経路だけがその
  戻り値で決まった。属性取得（`__getattr__`）サブクラスは
  compiler112 のテーブル判定で既に `TH070` だった。
- 既存受理として維持した形: 正規クラスそのもの、
  上書きのないサブクラス、同一関数のクラス再代入、
  影のない DefaultTable 生バイト列形、stub 形、lazy
  未実体化、対象限定入口の既存受理、判定・保存経路で
  呼ばれないメソッド（`toXML`・`fromXML`）の影。
  なお影のない DefaultTable 生バイト列形は
  `program_from_source` で従来どおり未捕捉
  `AttributeError`（`getBestCmap` が無い）であり、
  本系統では変えていない（残FAILに明記）。
- システムフォント1,849ファイル（TTC 4件は読込対象外、
  残り1,845件）の cmap を実体化したところ、全1,845件の
  cmap 実体が正規クラスそのものであった。

## 是正内容

- `modify/modify_proto.py` に `_check_cmap_table_aux` を
  新設し、`_check_table_entities` の cmap テーブル
  compile 判定（compiler112）の直後・サブテーブル判定
  （compiler115）の前に呼ぶ。generate.py・source.py は
  `_check_table_entities` 経由で同一判定を通るため
  変更していない。必須テーブル・テーブル実体・テーブル
  compile・cmap 構造の既存文面と優先順は変えていない
  （cmap compile 影と補助メソッド影が併存する場合は
  compile 文面が先に立ち、補助メソッド影とサブテーブル
  compile 影が併存する場合は補助メソッド文面が先に立つ。
  `tables` が tuple の形等の既存文面は維持する）。
- 正常入力バイトは不変である（合成正常入力の
  `modify_source` 出力ハッシュ
  `673015a6643118e7…`、DejaVuSans Modify Align の
  出力ハッシュ `a44655de8212…` は compiler83〜115
  と一致）。システムフォント1,849ファイル（TTC 4件は
  読込対象外、残り1,845件）を cmap 実体化して本判定と
  `plan_bases` に通し、compiler115 の実測と全件一致した
  （本判定受理1,845件・全 cmap 実体が正規クラスそのもの、
  `plan_bases` 受理1,844件＋`TH070` 1件
  （NotoColorEmoji）。誤拒否の追加なし・未捕捉例外の
  追加なし）。
- 旧期待追随はなし。期待緩和はない。

## テスト

- 新規 `modify/test_compiler117_residual_a.py`
  73/73 PASS（分母は本スイート73件のみ）。
  正常形全入口5件、`getBestCmap` 影全入口5件＋呼ばない
  確認1件、補助メソッド影4件＋欄記述子2件、上書き変種
  13件＋記述子・状態依存の呼ばない確認2件＋正規クラス
  差し替え2件、reader残存形3件×2（`TH070`＋復活なし
  確認）＋lazy 2件、生形影・duck 2件×2、優先順・
  既存文面・部分変更なし6件、正当な形・既存受理
  （サブクラス・同一関数再代入・生バイト列形・
  呼ばれないメソッド影2件・保存再読込・stub 2件・
  対象限定入口4件・open_input）14件、実フォント5件＋
  NotoColorEmoji の `TH070` 維持、出力バイト不変2件を
  含む。
- 関連回帰は下記のとおり実行し全て PASS（分母は
  各スイート単独、合算しない。UNINTEGRATED の FAIL 表示は
  維持）:
  `modify/test_compiler115_residual_a.py` 89/89、
  107残A 209/209、112残A 97/97、
  compiler80_k05a 104/104、85_k05a 61/61、
  86_k05a 73/73、k05_modify_api 110/110、
  test_modify 74/74、integration 23/23、
  integration5 75/75（10スイート全 exit 0）。

## 仕様・文書（統合担当への明記）

- 仕様変更履歴117に、実体化済み cmap 実体について、
  補助メソッド（`getcmap`・`getBestCmap`・
  `buildReversed`・`decompile`・`ensureDecompiled`）と
  `tables`・`tableVersion` 記述子の上書き
  （サブクラス・インスタンス影・プロパティ/記述子・
  多重継承・正規クラス自体への差し替え・モジュール名
  偽装・属性取得のインスタンス影）が既存コード `TH070`
  （新規診断なし）で全入口・部分変更前に止まること、
  正規クラスでない実体は補助メソッドを提供する形だけ
  止まることを明記すること。従来は全入口受理され
  ソース経路の未捕捉例外・`TH071` 化け・保存内容乖離と
  なったこと、判定では対象の補助メソッドを呼ばず
  正規クラスのメソッドそのものであることと関数の出自
  だけを確かめること、上書きのないサブクラス・同一関数
  再代入・影のない生バイト列形・stub 形・lazy
  未実体化・対象限定入口・判定/保存経路で呼ばれない
  メソッド上書きの既存受理は維持すること、cmap 以外の
  テーブル内部部品の compile 上書き・出自まで偽る
  差し替えが残FAILであること、正常入力バイト不変、
  旧期待追随なしも併記すること。

## 変更ファイル

- `modify/modify_proto.py`（`_check_cmap_table_aux`
  新設、`_check_table_entities` への呼出と docstring 追記、
  `_check_cmap_subtable_compile` の残FAIL記述更新）
- `modify/test_compiler117_residual_a.py`（新規）
- `reports/compiler117-residual-a.md`（本報告）

## 残FAIL

- 必須テーブル内容の構造不正全般の残り（未知版
  `OS/2` の生バイト保持、cmap 以外のテーブル内部部品
  （GSUB 配下・kern サブテーブル・座標オブジェクト・
  コンポーネント等）の compile 上書き、判定/保存経路で
  呼ばれないメソッド（cmap の `toXML`・`fromXML` 等）の
  上書き、正規クラスでない cmap 実体の `decompile`
  上書き、影のない DefaultTable 生バイト列形 cmap の
  `program_from_source` 未捕捉 `AttributeError`、
  `tables` 列・cmap 辞書のサブクラス上書き、出自まで
  偽る差し替え等の判定材料自体を偽るもの、タグと
  対応しない正規クラスの配置、生成側 post 名の正規化形
  そのもの、Modify 既知グリフ名との post 名照合等）。
- 既知残FAIL（UNINTEGRATED 3件、K04/K05/K06/K08 の
  未解消分、serif系TH067緩和の裁定待ち等）は本系統では
  触れていない。
- GA・凍結・完了宣言なし。rc64凍結版は不変。

## 仕様変更履歴117 追記文案

実体化済み cmap 実体の補助メソッド（getcmap・
getBestCmap・buildReversed・decompile・
ensureDecompiled）と tables・tableVersion 記述子の
上書き（サブクラス・インスタンス影・プロパティ/記述子・
多重継承・正規クラス自体への差し替え・モジュール名
偽装・属性取得のインスタンス影）は、既存コード TH070
（新規診断なし）で全入口・部分変更前に止まる。
正規クラスでない実体（DefaultTable 生バイト列形等）は
補助メソッドを提供する形だけ止まる。従来は全入口受理
され、ソース経路の未捕捉例外・TH071 化け・保存内容
乖離となった。判定では対象の補助メソッドを呼ばず、
正規クラスのメソッドそのものであることと関数の出自
だけを確かめる。上書きのないサブクラス・同一関数の
クラス再代入・影のない生バイト列形・stub 形・lazy
未実体化・対象限定入口・判定/保存経路で呼ばれない
メソッド（toXML・fromXML）上書きの既存受理は維持する。
cmap 以外のテーブル内部部品の compile 上書き、出自まで
偽る差し替えは残FAILである。正常入力バイトは不変、
旧期待追随なし。
