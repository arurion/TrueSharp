# コンパイラ compiler114 系統A 報告（2026-12-24）

残FAIL「compile が内部で呼ぶグリフ補助メソッドの上書き」を
是正した。実体化済み glyf の全グリフ（グリフ順が定まる場合は
順内）について、compile・保存・判定経路が内部で呼ぶ補助
メソッド14件（expand・decompileComponents・
decompileVarComponents・decompileCoordinates・
decompileCoordinatesRaw・isComposite・isVarComposite・
recalcBounds・tryRecalcBoundsComposite・getCoordinates・
compileVarComponents・compileDeltasGreedy・getMaxpValues・
getCompositeMaxpValues）の上書き（サブクラス・インスタンス影・
プロパティ/記述子・多重継承で duck が優先する形・Glyph
自体への差し替え・モジュール名を偽った上書き）を、既存コード
`TH070`（新規診断なし）で全入口（`open_input`・`plan_bases`・
`make_plan`・`apply_modify`・`generate_payload`・
`program_from_source`）・部分変更前に止める。判定は
compiler113 の `_check_glyph_compile` を拡張して行い、判定
自体では対象の補助メソッドを呼ばない。内部影は compile 系
3件だけであり補助メソッドの内部設置はないため、補助
メソッドの影は例外なく止める。上書きのないサブクラス・
同一関数のクラス再代入・内部影・stub 形・lazy 未実体化・
余分な glyf 辞書項目の既存文面・対象限定入口
（extract_outline・cap_height_ref・glyph_point_count）の
既存受理は維持する。正常入力バイトは不変、誤拒否は
追加していない。GA・凍結・完了宣言ではない。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示を
維持）。仕様変更履歴114・統合回帰・ZIP・pushは統合担当が
直列実施する。仕様・STATUS・統合報告・kit系・ga-leanには
触れていない。serif系TH067緩和はユーザー裁定が必要なため
触れていない。受け入れ31件は分母分離のため統合報告側で
単独実行する。

## 候補比較と選定理由

- 候補は「テーブル内部部品の compile 上書き」と「補助
  メソッド上書き」だった。内部部品は実測で cmap サブ
  テーブルの compile 影が全入口受理・保存内容乖離、
  coordinates.copy 影が全入口受理・保存時未捕捉例外と
  なることを確認したが、対象の列挙範囲（cmap サブ
  テーブル・GSUB 配下・座標オブジェクト・コンポーネント等）
  が広く、部品ごとの正規クラス判定を一括で閉じるには
  範囲が大きいため、今回は compiler113 の境界をそのまま
  広げられるグリフ補助メソッドを先に閉じた。内部部品は
  残FAILに残す。
- 補助メソッドの範囲は、compile・保存（glyf/maxp の
  compile）・本プロジェクトの判定/生成経路が実際に呼ぶ
  ものに限った。判定・保存経路で呼ばれないメソッド
  （getComponentNames・compact・trim・removeHinting・
  draw・drawPoints・toXML・fromXML・
  compileDeltasOptimal）の上書きは既存受理を維持し
  残FAILとして明示する（テストでも受理を確認）。
- 判定で補助メソッドを1回呼んで戻り値を確かめる案は、
  任意コード実行と副作用を判定で起こし、状態依存の
  戻り値では保存時との一致も証明できないため採らなかった
  （compiler111〜113 と同じ理由）。戻り値がたまたま
  正しい上書きも止まるが、実在フォントのグリフ実体は
  全て Glyph そのものしか現れず（下記実測）、誤拒否なしに
  閉じられる。
- クラスの各メソッドは Glyph のものと同一オブジェクトで
  あることと、関数の出自（`__module__`/`__qualname__`）が
  Glyph と一致することを確かめる。後者は Glyph 自体への
  差し替え（monkeypatch）とモジュール名偽装を止めるため
  で、出自まで偽る形は判定材料自体の偽装として残FAILに
  残す。

## 実測（是正前）

- 3グリフ合成フォント（`.notdef`・H・A）の展開済み
  構築形で測った。recalcBounds 影（bounds 改変）・
  compileDeltasGreedy 影（別バイト列）・getCoordinates 影
  （別座標）・getMaxpValues 影は plan_bases・make_plan・
  apply_modify・generate_payload・program_from_source の
  全入口を受理し、保存内容が走査内容と乖離した
  （保存ハッシュが正常形と不一致）。
  isVarComposite 影は全入口受理・保存時未捕捉
  AttributeError、isComposite・expand の影（別戻り・
  例外）は4入口で入口内未捕捉例外、program_from_source
  では受理・保存時未捕捉例外となった。サブクラス上書き
  （isComposite・compileDeltasGreedy）・Glyph 自体への
  isComposite 差し替えも同じだった。
- 既存受理として維持した形: Glyph そのもの、上書きのない
  サブクラス、同一関数のクラス再代入、内部影（輪郭数0
  保持・高速 compileCoordinates・命令長 splice）、stub
  形、lazy 未実体化、余分な glyf 辞書項目の既存文面、
  対象限定入口の既存受理、判定・保存経路で呼ばれない
  メソッド（getComponentNames・draw）の影。
- システムフォント1,849ファイル（TTC 4件は読込対象外、
  残り1,845件）の glyf を実体化したところ、全
  1,830,636グリフが Glyph そのものであった
  （compiler113 実測と一致）。

## 是正内容

- `modify/modify_proto.py` の `_check_glyph_compile` の
  判定メソッド一覧へ補助メソッド14件を追加し、docstring
  （同関数と `_check_table_entities`）へ compiler114 の
  実測・境界を追記した。generate.py・source.py は
  `_check_table_entities` 経由で同一判定を通るため変更
  していない。必須テーブル・テーブル実体・compile 系の
  既存文面と優先順は変えていない（compile 影と補助
  メソッド影が併存する場合は compile 文面が先に立つ）。
  グリフ順が定まる場合は順内のグリフだけを判定し、
  余分項目は compiler93 の既存文面を保つ。
- 正常入力バイトは不変である（合成正常入力の
  `modify_source` 出力ハッシュ
  `673015a6643118e7…`、DejaVuSans Modify Align の
  出力ハッシュ `a44655de8212…` は compiler83〜113
  と一致）。システムフォント1,849ファイル（TTC 4件は
  読込対象外、残り1,845件）を glyf 実体化して本判定と
  `plan_bases` に通し、compiler113 の実測と全件一致した
  （本判定受理1,845件・全1,830,636グリフが Glyph
  そのもの、`plan_bases` 受理1,844件＋TH070 1件
  （NotoColorEmoji）。誤拒否の追加なし・未捕捉例外の
  追加なし）。
- 旧期待追随はなし。期待緩和はない。

## テスト

- 新規 `modify/test_compiler114_residual_a.py`
  92/92 PASS（分母は本スイート92件のみ）。
  正常形全入口5件、代表補助メソッド4件
  （isComposite・recalcBounds・compileDeltasGreedy・
  expand）影全入口20件＋呼ばない確認1件、残り補助
  メソッド10件影10件、上書き変種10件＋記述子・状態依存の
  呼ばない確認2件＋非対象グリフ2件＋Glyph差し替え2件、
  生データ形全入口5件＋reader残存形3件×2（TH070＋復活
  なし確認）＋lazy 2件、優先順・部分変更なし5件、
  正当な形・既存受理（サブクラス・同一関数再代入・
  内部影3件・呼ばれないメソッド影2件・保存再読込・
  stub 2件・対象限定入口3件・open_input）15件、
  実フォント5件＋NotoColorEmoji の TH070 維持、
  出力バイト不変2件を含む。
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
  114残A 92/92（本スイート）、k05_modify_api 110/110、
  test_modify 74/74、integration 23/23、
  integration2 39/39、integration3 31/31、
  integration4 38/38、integration5 75/75、
  compiler25_dsig 37/37、compiler9_save_perf 34/34、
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
  44/44（84スイート全 exit 0）。

## 仕様・文書（統合担当への明記）

- 仕様変更履歴114に、実体化済み glyf のグリフ実体に
  ついて、compile・保存・判定経路が内部で呼ぶ補助
  メソッド14件（expand・decompileComponents・
  decompileVarComponents・decompileCoordinates・
  decompileCoordinatesRaw・isComposite・isVarComposite・
  recalcBounds・tryRecalcBoundsComposite・getCoordinates・
  compileVarComponents・compileDeltasGreedy・
  getMaxpValues・getCompositeMaxpValues）の上書き
  （サブクラス・インスタンス影・プロパティ/記述子・
  多重継承・Glyph 自体への差し替え・モジュール名偽装）が
  既存コード `TH070`（新規診断なし）で全入口・部分変更
  前に止まることを明記すること。従来は全入口受理され
  保存内容が走査内容と乖離するか、入口内・保存時の
  未捕捉例外となったこと、判定では対象の補助メソッドを
  呼ばず Glyph のメソッドそのものであることと関数の出自
  だけを確かめること、内部影（輪郭数0保持・命令長
  splice・高速 compileCoordinates）・上書きのない
  サブクラス・同一関数再代入・stub 形・lazy 未実体化・
  余分項目の既存文面・対象限定入口・判定/保存経路で
  呼ばれないメソッド上書きの既存受理は維持すること、
  テーブル内部部品の compile 上書き・出自まで偽る
  差し替えが残FAILであること、正常入力バイト不変、
  旧期待追随なしも併記すること。

## 変更ファイル

- `modify/modify_proto.py`（`_check_glyph_compile` の
  判定メソッド一覧へ補助メソッド14件追加、docstring 追記）
- `modify/test_compiler114_residual_a.py`（新規）
- `reports/compiler114-residual-a.md`（本報告）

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
  定まる保持形、テーブル内部の部品（cmap サブテーブル・
  GSUB 配下・座標オブジェクト・コンポーネント等）の
  compile 上書き、判定・保存経路で呼ばれないグリフ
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

## 仕様変更履歴114 追記文案

実体化済み glyf のグリフ実体について、compile・保存・
判定経路が内部で呼ぶ補助メソッド14件（expand・
decompileComponents・decompileVarComponents・
decompileCoordinates・decompileCoordinatesRaw・
isComposite・isVarComposite・recalcBounds・
tryRecalcBoundsComposite・getCoordinates・
compileVarComponents・compileDeltasGreedy・
getMaxpValues・getCompositeMaxpValues）の上書き
（サブクラス・インスタンス影・プロパティ/記述子・
多重継承で duck が優先する形・Glyph 自体への差し替え・
モジュール名を偽った上書き）が、既存コード `TH070`
（新規診断なし）で全入口・部分変更前に止まる。従来は
全入口受理され保存内容が走査内容と乖離するか、入口内・
保存時の未捕捉例外となった。判定では対象の補助メソッドを
呼ばず、Glyph のメソッドそのもの（同一オブジェクト）で
あることと関数の出自だけを確かめる。適用・保存段が設置
する内部影（輪郭数0保持・命令長 splice・高速
compileCoordinates）・上書きのないサブクラス・同一関数の
クラス再代入・stub 形・lazy 未実体化・余分な glyf 辞書
項目の既存文面・対象限定入口・判定/保存経路で呼ばれない
メソッド上書きの既存受理は維持する。テーブル内部部品の
compile 上書き・出自まで偽る差し替えは残FAILである。
正常入力バイトは不変、旧期待追随なし。
