# コンパイラ compiler112 系統A 報告（2026-12-24）

残FAIL「prep/fpgm 以外の保持テーブルの compile
上書き/構築形」を是正した。実 TTFont の実体化済み
テーブル全般について、compile 上書き（サブクラス・
インスタンス影・プロパティ/記述子・多重継承で duck が
優先する形・正規クラス自体への差し替え・モジュール名を
偽った上書き）と compile を持つ構築形（DefaultTable で
ない実体）、属性取得（`__getattribute__`/`__getattr__`）・
辞書差し替えの上書き、生保持形（compile が
DefaultTable のもの。未知タグの DefaultTable・その
サブクラス・TTFA 等の正規生保持クラス）の data
欠落・非バイト列を、既存コード `TH070`（新規診断なし）
で全入口（`open_input`・`plan_bases`・`make_plan`・
`apply_modify`・`generate_payload`・
`program_from_source`）・部分変更前に止める。判定では
対象の compile を呼ばないため、任意コード実行・
副作用・呼ぶたびに変わる戻り値の問題は判定自体では
生じない。上書きのないサブクラス・正規クラスそのもの・
compile 同一関数の再代入・生保持 data の
bytes/bytearray・stub 形・lazy 未実体化・GlyphOrder
疑似テーブル・対象限定入口（extract_outline・
cap_height_ref・glyph_point_count）の既存受理は維持する。
正常入力バイトは不変、誤拒否は追加していない。
GA・凍結・完了宣言ではない。UNINTEGRATED 3件ほか
既知残FAILは未解消（FAIL表示を維持）。仕様変更履歴112・
統合回帰・ZIP・pushは統合担当が直列実施する。仕様・
STATUS・統合報告・kit系・ga-leanには触れていない。
serif系TH067緩和はユーザー裁定が必要なため触れていない。
受け入れ31件は分母分離のため統合報告側で単独実行する。

## 候補比較と選定理由

- compiler111 が prep/fpgm について閉じた境界
  （判定で呼ばず、fontTools そのものの振る舞いである
  ことだけを確かめる）を、保持テーブル全般へそのまま
  広げられる候補であり、残FAILの中でも「黙って壊れた
  出力・保存時未捕捉例外」が全入口で起きる形だった
  ため選んだ。未知版 `OS/2` 生バイト保持は意味が定まる
  保持形で安全側寄り、グリフ実体の compile 上書きは
  適用側が内部で glyph.compile 影を設置する経路
  （zero-contour 保存・高速 compile）との切り分けが
  必要で、今回はテーブル側を先に閉じた。
- 判定で compile を1回呼んで戻り値の型・内容を確かめる
  案は、任意コード実行と副作用を判定で起こし、状態依存
  の戻り値では保存時との一致も証明できないため
  採らなかった（compiler111 と同じ理由）。戻り値が
  たまたま正しい上書き・構築形も止まるが、実在フォントは
  正規クラス＋fontTools の compile の形しか現れず
  （下記実測）、誤拒否なしに閉じられる。
- 正規クラスは MRO 中の最初の fontTools テーブルクラス
  とし、その継承する compile と同一オブジェクトである
  ことと、関数の出自（`__module__`/`__qualname__`）が
  所有クラスと一致することを確かめる。後者は正規クラス
  自体への差し替え（monkeypatch）とモジュール名偽装を
  止めるためで、出自まで偽る形は判定材料自体の偽装として
  残FAILに残す。
- 生保持形の data 判定は compiler109 が DefaultTable
  そのものに限っていたものを、compile が DefaultTable の
  もの全般（サブクラス・TTFA/TSIV 等の正規生保持クラス）
  へ広げた。保存内容が data そのものになるためで、
  prep/fpgm/cvt の生保持・汎用サブクラスは既存の個別判定・
  文面を維持するため対象から除いた。

## 実測（是正前）

- 3グリフ合成フォント（`.notdef`・H・A）の構築形で
  測った。GSUB compile 上書き（別内容 `b'EVIL'`）・
  compile 構築形 bytes・XYZW 構築形・未知タグ生保持
  サブクラス compile 上書き・name/head/glyf compile
  インスタンス影・cvt compile 影は、plan_bases・
  make_plan・apply_modify・generate_payload・
  program_from_source の全入口を受理し、保存内容が
  走査内容と乖離した。構築形の戻り値 str/None・例外を
  投げる形、生保持サブクラスの data 欠落・str は全入口
  受理・保存時未捕捉 TypeError/AttributeError/
  RuntimeError となった。状態依存の構築形も全入口受理
  した。
- 既存受理として維持した形: 正規クラスそのもの、
  上書きのないサブクラス（GSUB・name・cvt・生保持）、
  compile 同一関数の再代入、生保持 data の
  bytes/bytearray（保存・再読込で保持）、TTFA 正規
  生保持 data=bytes、stub 形、lazy 未実体化、
  GlyphOrder 疑似テーブル、対象限定入口の対象外
  テーブル不正。
- システムフォント1,849ファイル（TTC 4件は読込対象外、
  残り1,845件）の全テーブルを実体化したところ、全て
  DefaultTable のサブクラスで compile の所有元は
  fontTools.ttLib.tables 配下（otBase 含む）であり、
  生保持形（所有元が DefaultTable）は現れなかった。
  fontTools の全テーブルクラス86件でも compile 関数の
  出自は所有クラスと一致した。

## 是正内容

- `modify/modify_proto.py` に `_check_table_compile` を
  追加し、`_check_table_entities` の実体型判定を
  置き換えた。判定は既に全入口に配線済みであり、
  実体化・走査で未捕捉例外になる前に行われる。実体
  None・タグキー・prep/fpgm/cvt 個別文面と優先順は
  変えていない（prep/fpgm/cvt の compile 構築形は
  個別文面、compile を持たない実体は汎用文面）。
- 正常入力バイトは不変である（合成正常入力の
  `modify_source` 出力ハッシュ
  `673015a6643118e7…`、DejaVuSans Modify Align の
  出力ハッシュ `a44655de8212…` は compiler83〜111
  と一致）。システムフォント1,849ファイル（TTC 4件は
  読込対象外、残り1,845件）を全テーブル実体化して
  本判定と `plan_bases` に通し、compiler111 の実測と
  全件一致した（本判定受理1,845件、`plan_bases` 受理
  1,844件＋TH070 1件（NotoColorEmoji）。誤拒否の追加
  なし・未捕捉例外の追加なし）。
- 旧期待追随は是正対象そのものの3件のみ
  （`modify/test_compiler109_residual_a.py` の
  DefaultTable サブクラス compile 上書き受理と
  compile 構築形受理2件を TH070 期待へ変更し、
  上書きのない生保持サブクラスの受理を1件追加。
  同スイートは174件から175件）。期待緩和はない。

## テスト

- 新規 `modify/test_compiler112_residual_a.py`
  97/97 PASS（分母は本スイート97件のみ）。
  正常形全入口5件、GSUB compile上書き全入口5件＋
  呼ばない確認1件、compile構築形 bytes 全入口5件＋
  呼ばない確認1件＋変種6件×2（TH070＋呼ばない確認）＋
  状態依存2件、インスタンス影7件、上書き変種6件＋
  記述子呼ばない確認1件＋正規差し替え1件＋偽モジュール
  1件、生保持 data 変種5件＋TTFA 2件＋受理1件、
  属性取得・辞書差し替え3件、reader 残存形12件
  （復活なし確認含む）＋lazy 2件、優先順・部分変更
  なし3件、正当な形・既存受理（保存再読込・サブクラス・
  同一関数再代入・stub・lazy・GlyphOrder・対象限定入口・
  open_input）14件、実フォント5件＋NotoColorEmoji の
  TH070 維持、出力バイト不変2件を含む。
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
  111残A 160/160、112残A 97/97（本スイート）、
  k05_modify_api 110/110、test_modify 74/74、
  integration 23/23、integration2 39/39、
  integration3 31/31、integration4 38/38、
  integration5 75/75、compiler25_dsig 37/37、
  compiler9_save_perf 34/34、
  round8_fullpath_modify_entry 27/27、k06_modify
  56/56、round4_glyph_instr_splice 31/31、
  compiler62_k05 31/31、63 30/30、64 31/31、
  65 25/25、66 41/41、67 40/40、68 75/75、
  69 56/56、70 68/68、71 69/69、72 66/66、
  73_k05a 148/148、73_k05b 54/54、74_k05a
  150/150、74_k05b 57/57、75_k05a 94/94、75_k05b
  45/45、76_k05a 102/102、76_k05b 49/49、77_k05a
  95/95、77_k05b 60/60、78_k05a 79/79、78_k05b
  81/81、79_k05a 51/51、79_k05b 68/68、80_k05a
  104/104、80_k05b 60/60、81_k05a 64/64、81_k05b
  65/65、82_k05a 54/54、82_k05b 78/78、83_k05a
  54/54、83_k05b 50/50、84_k05a 48/48、84_k05b
  36/36、85_k05a 61/61、85_k05b 35/35、86_k05a
  73/73、86_k05b 43/43、87_k05a 87/87、87_k05b
  64/64、88_k05a 96/96、88_k05b 44/44
  （79スイート全 exit 0）。

## 仕様・文書（統合担当への明記）

- 仕様変更履歴112に、実 TTFont の実体化済みテーブル
  全般について、compile 上書き（サブクラス・
  インスタンス影・プロパティ/記述子・多重継承・正規
  クラス自体への差し替え・モジュール名偽装）と
  compile を持つ構築形（DefaultTable でない実体）、
  属性取得・辞書差し替えの上書き、生保持形の data
  欠落・非バイト列が既存コード `TH070`（新規診断なし）
  で全入口・部分変更前に止まることを明記すること。
  従来は全入口受理され保存内容が走査内容と乖離するか
  保存時未捕捉例外となったこと、判定では対象の compile
  を呼ばず正規クラスが継承する fontTools の compile
  そのものであることと関数の出自だけを確かめること、
  上書きのないサブクラス・正規クラスそのもの・同一関数
  再代入・生保持 data の bytes/bytearray・stub 形・
  lazy 未実体化・GlyphOrder 疑似テーブル・対象限定入口・
  実体 None 等の既存文面と優先順の既存受理は維持する
  こと、グリフ実体の compile 上書き・テーブル内部部品の
  compile 上書き・補助メソッド上書き・タグと対応しない
  正規クラスの配置・出自まで偽る差し替えが残FAILである
  こと、正常入力バイト不変、旧期待追随は是正対象そのもの
  3件のみであることも併記すること。

## 変更ファイル

- `modify/modify_proto.py`（`_check_table_compile` 追加、
  `_check_table_entities` の実体型判定の置き換えと
  説明追記）
- `modify/test_compiler112_residual_a.py`（新規）
- `modify/test_compiler109_residual_a.py`（旧期待追随3件＋
  上書きなし生保持サブクラス受理1件追加）
- `reports/compiler112-residual-a.md`（本報告）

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
  定まる保持形、グリフ実体の compile 上書き、
  テーブル内部の部品（cmap サブテーブル・GSUB 配下等）の
  compile 上書き、compile が内部で呼ぶ補助メソッドの
  上書き、タグと対応しない正規クラスの配置、
  program_from_source におけるグリフ program の乖離形
  （グリフ構造判定なしの既存境界）、判定材料自体
  （font.tables・グリフ実体・正規クラスへの出自まで
  偽る差し替え等）の属性取得を偽る形、prep/fpgm/cvt
  以外で内容欄が欠けた `DefaultTable` サブクラス実体の
  内容）、導出グリフ順長と `maxp.numGlyphs` の不一致
  自体（全入口側は既に TH070。対象限定入口では分母を
  グリフ順長とした）、後方ジャンプ越し保持状態、
  上界証明不能な動的添字/点番号、非単点 FDEF ID、
  CVT 規範の本文明記、注釈なし素通り（意図的維持）、
  UNINTEGRATED 3件。
- GA・凍結・完了宣言なし。rc64凍結版は不変。

## 仕様変更履歴112 追記文案

実 TTFont の実体化済みテーブル全般について、compile
上書き（サブクラス・インスタンス影・プロパティ/記述子・
多重継承で duck が優先する形・正規クラス自体への
差し替え・モジュール名を偽った上書き）と compile を
持つ構築形（DefaultTable でない実体）、属性取得・辞書
差し替えの上書き、生保持形（compile が DefaultTable の
もの）の data 欠落・非バイト列が、既存コード `TH070`
（新規診断なし）で全入口・部分変更前に止まる。従来は
全入口受理され、保存内容が走査内容と乖離するか保存時
未捕捉例外となった。判定では対象の compile を呼ばず、
正規クラス（MRO 中の最初の fontTools テーブルクラス）が
継承する fontTools の compile そのものであることと
関数の出自だけを確かめる。上書きのないサブクラス・
正規クラスそのもの・compile 同一関数の再代入・生保持
data の bytes/bytearray・stub 形・lazy 未実体化・
GlyphOrder 疑似テーブル・対象限定入口・実体 None 等の
既存文面と優先順の既存受理は維持する。グリフ実体の
compile 上書き・テーブル内部部品の compile 上書き・
補助メソッド上書き・タグと対応しない正規クラスの配置・
出自まで偽る差し替えは残FAILである。正常入力バイトは
不変、旧期待追随は是正対象そのもの3件のみ。
