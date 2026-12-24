# コンパイラ compiler115 系統A 報告（2026-12-24）

残FAIL「テーブル内部部品の compile 上書き」のうち、必須
テーブル cmap のサブテーブルを是正した。実体化済み cmap の
全サブテーブル（形式0・2・4・6・12・13・14）について、
compile と保存・判定経路が内部で呼ぶ補助メソッド
（decompile・decompileHeader・ensureDecompiled・
isUnicode・__lt__・__getattr__、形式2の setIDDelta、
形式12/13の _computeGIDs・_IsInSameRun・_format_step）の
上書き（サブクラス・インスタンス影・プロパティ/記述子・
多重継承で duck が優先する形・正規クラス自体への差し替え・
モジュール名を偽った上書き・属性取得の上書き）を、既存
コード `TH070`（新規診断なし）で全入口（`open_input`・
`plan_bases`・`make_plan`・`apply_modify`・
`generate_payload`・`program_from_source`）・部分変更前に
止める。判定は新規 `_check_cmap_subtable_compile` を
`_check_table_entities` の cmap テーブル判定直後に呼び、
判定自体では対象の compile 等を呼ばない。形式とクラスの
不一致・tables が列でない形等の既存文面、上書きのない
サブクラス・同一関数のクラス再代入・_format_step 同値
再代入・DefaultTable 生バイト列形・stub 形・lazy
未実体化・対象限定入口（extract_outline・cap_height_ref・
glyph_point_count）の既存受理は維持する。正常入力バイトは
不変、誤拒否は追加していない。GA・凍結・完了宣言では
ない。UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示を
維持）。仕様変更履歴115・統合回帰・ZIP・pushは統合担当が
直列実施する。仕様・STATUS・統合報告・kit系・ga-leanには
触れていない。serif系TH067緩和はユーザー裁定が必要なため
触れていない。受け入れ31件は分母分離のため統合報告側で
単独実行する。

## 候補比較と選定理由

- 候補は「テーブル内部部品の compile 上書き（前弾系統Aの
  残り）」「未知版 OS/2 生バイト保持」「判定/保存経路で
  呼ばれないグリフメソッド上書き」だった。内部部品は
  範囲が広い（cmap サブテーブル・GSUB 配下・座標
  オブジェクト・コンポーネント等）ため、必須テーブルで
  判定が既にサブテーブルを列挙しており正規クラスが
  形式ごとに定まる cmap サブテーブルに絞って閉じた。
  他の内部部品は残FAILに残す。
- 呼ばれないグリフメソッド（getComponentNames・compact・
  trim・removeHinting・draw・drawPoints・toXML・fromXML・
  compileDeltasOptimal）は判定・保存経路で呼ばれず、
  本パイプライン内では保存内容の乖離・未捕捉例外を
  起こさないため、実測で乖離を確認できた cmap を先に
  閉じ、既存受理を維持して残FAILに残した（テストでも
  getComponentNames 影の受理を確認）。未知版 OS/2
  生バイト保持も残FAILに残す。
- 補助メソッドの範囲は、保存段（cmap テーブル compile の
  並べ替え __lt__・cmap 属性取得による遅延展開
  __getattr__/ensureDecompiled/decompile/
  decompileHeader・サブテーブル compile とその内部補助
  setIDDelta/_computeGIDs/_IsInSameRun/_format_step）と
  判定経路（グリフ順導出の buildReversed 経由 isUnicode）
  が実際に呼ぶものに限った。判定・保存経路で呼ばれない
  メソッド（toXML・fromXML・getEncoding・isSymbol・
  _writeCodes）の上書きは既存受理を維持し残FAILとして
  明示する（テストでも受理を確認）。
- 判定で対象の compile 等を1回呼んで戻り値を確かめる案は、
  任意コード実行と副作用を判定で起こし、状態依存の
  戻り値では保存時との一致も証明できないため採らなかった
  （compiler111〜114 と同じ理由）。戻り値がたまたま
  正しい上書きも止まるが、実在フォントのサブテーブル
  実体は全て正規クラスそのものしか現れず（下記実測）、
  誤拒否なしに閉じられる。
- クラスの各メソッドは正規クラスが継承するものと同一
  オブジェクトであることと、関数の出自
  （`__module__`/`__qualname__`）が所有クラスと一致する
  ことを確かめる。後者は正規クラス自体への差し替え
  （monkeypatch）とモジュール名偽装を止めるためで、
  出自まで偽る形は判定材料自体の偽装として残FAILに
  残す。

## 実測（是正前）

- 3グリフ合成フォント（`.notdef`・H・A、cmap は形式4と
  形式12）の展開済み構築形で測った。形式4 compile 影
  （H/A の対応を入れ替えて返す）・compile を上書きする
  サブクラスは plan_bases・make_plan・apply_modify・
  generate_payload・program_from_source の全入口を
  受理し、保存内容が走査した cmap 辞書と乖離した
  （保存ハッシュが正常形と不一致）。戻り値が str・例外を
  投げる compile 影も全入口受理・保存時未捕捉例外
  （TypeError・RuntimeError）となった。生データ形の
  decompile・ensureDecompiled 影（別対応を設定）も
  全入口受理・保存内容乖離となった。isUnicode 影も
  全入口受理した（保存内容は不変だがグリフ順導出の
  前提が偽れる）。
- 既存受理として維持した形: 正規クラスそのもの、上書きの
  ないサブクラス、同一関数のクラス再代入、_format_step
  同値再代入、DefaultTable 生バイト列形、stub 形、lazy
  未実体化、形式とクラスの不一致・tables tuple の既存
  文面、対象限定入口の既存受理、判定・保存経路で呼ば
  れないメソッド（toXML 等）の影。
- システムフォント1,849ファイル（TTC 4件は読込対象外、
  残り1,845件）の cmap を実体化したところ、全
  4,416サブテーブルが正規クラスそのものであった
  （形式0が11件・形式4が3,687件・形式6が22件・形式12が
  695件・形式14が1件。形式2・13はシステムフォントに
  現れなかった）。

## 是正内容

- `modify/modify_proto.py` に `_check_cmap_subtable_compile`
  を新設し、`_check_table_entities` の cmap テーブル判定
  （compiler112 のテーブル compile 判定）の直後に呼ぶ。
  generate.py・source.py は `_check_table_entities` 経由で
  同一判定を通るため変更していない。必須テーブル・
  テーブル実体・テーブル compile・cmap 構造の既存文面と
  優先順は変えていない（cmap テーブル compile 影と
  サブテーブル compile 影が併存する場合はテーブル文面が
  先に立ち、形式とクラスの不一致・tables が列でない形は
  既存の cmap 判定へ委ねる）。
- 正常入力バイトは不変である（合成正常入力の
  `modify_source` 出力ハッシュ
  `673015a6643118e7…`、DejaVuSans Modify Align の
  出力ハッシュ `a44655de8212…` は compiler83〜114
  と一致）。システムフォント1,849ファイル（TTC 4件は
  読込対象外、残り1,845件）を cmap 実体化して本判定と
  `plan_bases` に通し、compiler114 の実測と全件一致した
  （本判定受理1,845件・全4,416サブテーブルが正規クラス
  そのもの、`plan_bases` 受理1,844件＋TH070 1件
  （NotoColorEmoji）。誤拒否の追加なし・未捕捉例外の
  追加なし）。
- 旧期待追随はなし。期待緩和はない。

## テスト

- 新規 `modify/test_compiler115_residual_a.py`
  89/89 PASS（分母は本スイート89件のみ）。
  正常形全入口5件、compile 影全入口5件＋呼ばない確認
  1件、補助メソッド影6件＋形式12補助・刻み3件＋形式2
  setIDDelta 1件、全形式（0・2・4・6・12・13・14）
  compile 影7件、上書き変種13件＋記述子・状態依存の
  呼ばない確認2件＋2番目サブテーブル1件＋正規クラス
  差し替え2件、生データ形全入口5件＋reader残存形
  3件×2（TH070＋復活なし確認）＋lazy 2件、優先順・
  既存文面・部分変更なし6件、正当な形・既存受理
  （サブクラス・同一関数再代入・刻み同値再代入・生
  バイト列形・呼ばれないメソッド影4件・グリフ
  getComponentNames 影・保存再読込・stub 2件・対象限定
  入口3件・open_input）16件、実フォント5件＋
  NotoColorEmoji の TH070 維持、出力バイト不変2件を
  含む。
- 関連回帰は下記のとおり実行し全て PASS（分母は
  各スイート単独、合算しない。UNINTEGRATED の FAIL 表示は
  維持）:
  `modify/test_compiler89_residual_a.py` 73/73、
  90残A 93/93、91残A 81/81、92残A 68/68、93残A
  77/77、94残A 109/109、95残A 71/71、96残A
  110/110、97残A 123/123、98残A 153/153、99残A
  206/206、100残A 286/286、101残A 90/90、102残A
  113/113、103残A 111/111、104残A 92/92、105残A
  90/90、106残A 62/62、107残A 209/209、108残A
  111/111、109残A 175/175、110残A 163/163、
  111残A 160/160、112残A 97/97、113残A 87/87、
  114残A 92/92、115残A 89/89（本スイート）、
  k05_modify_api 110/110、test_modify 74/74、
  integration 23/23、integration2 39/39、
  integration3 31/31、integration4 38/38、
  integration5 75/75、compiler25_dsig 37/37、
  compiler9_save_perf 34/34、
  round8_fullpath_modify_entry 27/27、k06_modify
  56/56、round4_glyph_instr_splice 31/31、
  round5_zero_contour 25/25、compiler2_replace
  42/42、round6_k06 39/39、compiler62_k05 31/31、
  63 30/30、64 31/31、65 25/25、66 41/41、
  67 40/40、68 75/75、69 56/56、70 68/68、
  71 69/69、72 66/66、73_k05a 148/148、73_k05b
  54/54、74_k05a 150/150、74_k05b 57/57、75_k05a
  94/94、75_k05b 45/45、76_k05a 102/102、76_k05b
  49/49、77_k05a 95/95、77_k05b 60/60、78_k05a
  79/79、78_k05b 81/81、79_k05a 51/51、79_k05b
  68/68、80_k05a 104/104、80_k05b 60/60、81_k05a
  64/64、81_k05b 65/65、82_k05a 54/54、82_k05b
  78/78、83_k05a 54/54、83_k05b 50/50、84_k05a
  48/48、84_k05b 36/36、85_k05a 61/61、85_k05b
  35/35、86_k05a 73/73、86_k05b 43/43、87_k05a
  87/87、87_k05b 64/64、88_k05a 96/96、88_k05b
  44/44（85スイート全 exit 0）。

## 仕様・文書（統合担当への明記）

- 仕様変更履歴115に、実体化済み cmap のサブテーブル
  （形式0・2・4・6・12・13・14）について、compile と
  保存・判定経路が内部で呼ぶ補助メソッド（decompile・
  decompileHeader・ensureDecompiled・isUnicode・
  __lt__・__getattr__、形式2の setIDDelta、形式12/13の
  _computeGIDs・_IsInSameRun・_format_step）の上書き
  （サブクラス・インスタンス影・プロパティ/記述子・
  多重継承・正規クラス自体への差し替え・モジュール名
  偽装・属性取得の上書き）が既存コード `TH070`
  （新規診断なし）で全入口・部分変更前に止まることを
  明記すること。従来は全入口受理され保存内容が走査内容と
  乖離するか、保存時の未捕捉例外となったこと、判定では
  対象の compile 等を呼ばず正規クラスが継承するメソッド
  そのものであることと関数の出自だけを確かめること、
  形式とクラスの不一致等の既存文面・上書きのない
  サブクラス・同一関数再代入・刻み同値再代入・生バイト
  列形・stub 形・lazy 未実体化・対象限定入口・判定/保存
  経路で呼ばれないメソッド上書きの既存受理は維持する
  こと、cmap テーブル自体の補助メソッド上書き・cmap
  以外のテーブル内部部品の compile 上書き・出自まで偽る
  差し替えが残FAILであること、正常入力バイト不変、
  旧期待追随なしも併記すること。

## 変更ファイル

- `modify/modify_proto.py`（`_check_cmap_subtable_compile`
  新設、`_check_table_entities` への呼出と docstring 追記）
- `modify/test_compiler115_residual_a.py`（新規）
- `reports/compiler115-residual-a.md`（本報告）

## 残FAIL

- 必須テーブル内容の構造不正全般の残り（未知版
  `OS/2` の生バイト保持、実体化前に落ちた末尾
  バイト、実体化前に落ちた format 1 langTag の
  ように実体化形と区別できない形、再導出名と
  一致する内部名の形式3.0への変更形（正規の
  形式3.0と区別できず名前も保持される既存受理）、
  宣言を消し切った WOFF 由来形・`sfntVersion` を
  対応値へ書き換えた形、生 `post` の欄・内容
  そのものが落ちた構築形、予約フラグビット・
  scale 0・特異な2x2・OVERLAP 両立て等の意味が
  定まる保持形、パディング配分の範囲内で境界を
  ずらした形、区間が偶然有効な別グリフとして
  読める形、予約欄非ゼロ・caret 0/0 等の意味が
  定まる保持形、cmap テーブル自体の補助メソッド
  （getcmap・getBestCmap・buildReversed・
  ensureDecompiled 等）の上書き、cmap 以外のテーブル
  内部の部品（GSUB 配下・kern サブテーブル・座標
  オブジェクト・コンポーネント等）の compile 上書き、
  cmap サブテーブルの判定・保存経路で呼ばれない
  メソッド（toXML・fromXML・getEncoding・isSymbol・
  _writeCodes）の上書き、tables 列・cmap 辞書の
  サブクラス上書き、判定・保存経路で呼ばれないグリフ
  メソッド（getComponentNames・compact・trim・
  removeHinting・draw・drawPoints・toXML・fromXML・
  compileDeltasOptimal）の上書き、タグと対応しない
  正規クラスの配置、program_from_source におけるグリフ
  program の乖離形（グリフ構造判定なしの既存境界）、
  判定材料自体（font.tables・グリフ実体・正規クラスや
  Glyph への出自まで偽る差し替え・内部影識別子の偽装等）の
  属性取得を偽る形、prep/fpgm/cvt 以外で内容欄が欠けた
  `DefaultTable` サブクラス実体の内容）、導出グリフ順長と
  `maxp.numGlyphs` の不一致自体（全入口側は既に TH070。
  対象限定入口では分母をグリフ順長とした）、後方ジャンプ
  越し保持状態、上界証明不能な動的添字/点番号、非単点
  FDEF ID、CVT 規範の本文明記、注釈なし素通り（意図的
  維持）、UNINTEGRATED 3件。
- GA・凍結・完了宣言なし。rc64凍結版は不変。

## 仕様変更履歴115 追記文案

実体化済み cmap のサブテーブル（形式0・2・4・6・12・13・
14）について、compile と保存・判定経路が内部で呼ぶ補助
メソッド（decompile・decompileHeader・ensureDecompiled・
isUnicode・__lt__・__getattr__、形式2の setIDDelta、
形式12/13の _computeGIDs・_IsInSameRun・_format_step）の
上書き（サブクラス・インスタンス影・プロパティ/記述子・
多重継承で duck が優先する形・正規クラス自体への差し替え・
モジュール名を偽った上書き・属性取得の上書き）が、既存
コード `TH070`（新規診断なし）で全入口・部分変更前に
止まる。従来は全入口受理され保存内容が走査内容と乖離する
か、保存時の未捕捉例外となった。判定では対象の compile 等を
呼ばず、正規クラスが継承するメソッドそのもの（同一
オブジェクト）であることと関数の出自だけを確かめる。
形式とクラスの不一致・tables が列でない形等の既存文面・
上書きのないサブクラス・同一関数のクラス再代入・
_format_step 同値再代入・DefaultTable 生バイト列形・
stub 形・lazy 未実体化・対象限定入口・判定/保存経路で
呼ばれないメソッド上書きの既存受理は維持する。cmap
テーブル自体の補助メソッド上書き・cmap 以外のテーブル
内部部品の compile 上書き・出自まで偽る差し替えは残FAILで
ある。正常入力バイトは不変、旧期待追随なし。
