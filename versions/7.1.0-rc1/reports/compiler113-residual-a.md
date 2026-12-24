# コンパイラ compiler113 系統A 報告（2026-12-24）

残FAIL「グリフ実体の compile 上書き」を是正した。
実体化済み glyf の全グリフ（グリフ順が定まる場合は順内）
について、compile・compileCoordinates・
compileComponents の上書き（サブクラス・インスタンス影・
プロパティ/記述子・多重継承で duck が優先する形・Glyph
自体への差し替え・モジュール名を偽った上書き）と compile
を持つ構築形（Glyph でない実体）、属性取得
（`__getattribute__`/`__getattr__`）・辞書差し替えの
上書きを、既存コード `TH070`（新規診断なし）で全入口
（`open_input`・`plan_bases`・`make_plan`・
`apply_modify`・`generate_payload`・
`program_from_source`）・部分変更前に止める。判定は
`_check_table_entities` 内で glyf テーブル判定の直後に
行い、loca 区間判定が compile 長を測る前に止めるため、
判定自体では対象の compile を呼ばない。適用・保存段が
設置する内部影（輪郭数0保持・命令長 splice・高速
compileCoordinates）は識別子と対の保持データで認め、
再計画・再適用の既存受理を保つ。上書きのない
サブクラス・同一関数のクラス再代入・stub 形・lazy
未実体化・余分な glyf 辞書項目の既存文面・対象限定入口
（extract_outline・cap_height_ref・glyph_point_count）の
既存受理は維持する。正常入力バイトは不変、誤拒否は
追加していない。GA・凍結・完了宣言ではない。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示を
維持）。仕様変更履歴113・統合回帰・ZIP・pushは統合担当が
直列実施する。仕様・STATUS・統合報告・kit系・ga-leanには
触れていない。serif系TH067緩和はユーザー裁定が必要なため
触れていない。受け入れ31件は分母分離のため統合報告側で
単独実行する。

## 候補比較と選定理由

- compiler111・112 が prep/fpgm・保持テーブル全般について
  閉じた境界（判定で呼ばず、fontTools そのものの振る舞い
  であることだけを確かめる）を、グリフ実体へそのまま
  広げられる候補であり、残FAILの中でも「黙って壊れた
  出力・保存時未捕捉例外」が全入口で起きる形だったため
  選んだ。未知版 `OS/2` 生バイト保持は意味が定まる保持形
  で安全側寄り、テーブル内部部品の compile 上書きと
  補助メソッド上書きは対象の列挙範囲が広く、今回は
  グリフ実体を先に閉じた。
- 適用側が内部で設置する compile 影（輪郭数0保持・命令長
  splice・高速 compileCoordinates）との切り分けが
  compiler112 時点の懸念だったが、設置箇所は3箇所に
  限られ、内部影へ識別子を付け対の保持データ
  （`_ts_zero_contour_raw`・`_ts_instr_splice`・高速展開
  関数の同一性）で認めることで、再計画・再適用を壊さず
  閉じられた。識別子を文字列で偽った形・対の保持データが
  無い形は内部設置と認めない。識別子そのものを偽る形は
  判定材料自体の偽装として残FAILに残す。
- 判定で compile を1回呼んで戻り値の型・内容を確かめる
  案は、任意コード実行と副作用を判定で起こし、状態依存
  の戻り値では保存時との一致も証明できないため
  採らなかった（compiler111・112 と同じ理由）。loca
  区間判定（`_constructed_glyph_lengths`）が compile 長を
  測るため、判定はそれより前（`_check_table_entities`
  内）に置いた。戻り値がたまたま正しい上書き・構築形も
  止まるが、実在フォントのグリフ実体は全て Glyph そのもの
  しか現れず（下記実測）、誤拒否なしに閉じられる。
- クラスの各メソッドは Glyph のものと同一オブジェクトで
  あることと、関数の出自（`__module__`/`__qualname__`）が
  Glyph と一致することを確かめる。後者は Glyph 自体への
  差し替え（monkeypatch）とモジュール名偽装を止めるため
  で、出自まで偽る形は判定材料自体の偽装として残FAILに
  残す。

## 実測（是正前）

- 3グリフ合成フォント（`.notdef`・H・A）の展開済み
  構築形で測った。H の compile インスタンス影（別内容
  `b'EVIL'`）・compileCoordinates 影・
  compileComponents 影、compile を上書きする Glyph
  サブクラス、compile を持つ構築形（Glyph でない実体）は
  plan_bases・make_plan・apply_modify・
  generate_payload・program_from_source の全入口を
  受理し、保存内容が走査した輪郭と乖離した。戻り値が
  str・例外を投げる形、状態依存の影も全入口受理し、
  保存時未捕捉 TypeError/RuntimeError となった。生データ
  形の compile 影は計画・生成系では生データ併存の既存
  TH070 で止まっていたが、program_from_source では受理
  され保存内容が乖離した。
- 既存受理として維持した形: Glyph そのもの、上書きのない
  サブクラス、同一関数のクラス再代入、内部影（輪郭数0
  保持・高速 compileCoordinates・命令長 splice）、stub
  形、lazy 未実体化、余分な glyf 辞書項目の既存文面、
  対象限定入口の対象外グリフ不正。
- システムフォント1,849ファイル（TTC 4件は読込対象外、
  残り1,845件）の glyf を実体化したところ、全
  1,830,636グリフが Glyph そのものであった。

## 是正内容

- `modify/modify_proto.py` に `_check_glyph_compile` と
  `_is_internal_glyph_compile` を追加し、
  `_check_table_entities` の glyf テーブル判定直後に
  配線した。内部影の設置箇所（輪郭数0保持・命令長
  splice）へ識別子を付ける変更も同ファイル内である。
  generate.py・source.py は `_check_table_entities`
  経由で同一判定を通るため変更していない。必須
  テーブル・テーブル実体の既存文面と優先順は変えて
  いない。グリフ順が定まる場合は順内のグリフだけを
  判定し、余分項目は compiler93 の既存文面を保つ。
- 正常入力バイトは不変である（合成正常入力の
  `modify_source` 出力ハッシュ
  `673015a6643118e7…`、DejaVuSans Modify Align の
  出力ハッシュ `a44655de8212…` は compiler83〜112
  と一致）。システムフォント1,849ファイル（TTC 4件は
  読込対象外、残り1,845件）を glyf 実体化して本判定と
  `plan_bases` に通し、compiler112 の実測と全件一致した
  （本判定受理1,845件・全1,830,636グリフが Glyph
  そのもの、`plan_bases` 受理1,844件＋TH070 1件
  （NotoColorEmoji）。誤拒否の追加なし・未捕捉例外の
  追加なし）。
- 旧期待追随はなし。期待緩和はない。

## テスト

- 新規 `modify/test_compiler113_residual_a.py`
  87/87 PASS（分母は本スイート87件のみ）。
  正常形全入口5件、compile影全入口5件＋呼ばない確認1件、
  compileCoordinates影全入口5件、サブクラス上書き全入口
  5件、compile構築形全入口5件＋呼ばない確認1件、
  上書き変種13件＋記述子呼ばない確認1件＋非対象グリフ
  2件＋Glyph差し替え2件、属性取得・辞書差し替え3件、
  内部影偽装2件、生データ形全入口5件＋reader残存形
  3件×2（TH070＋復活なし確認）＋lazy 2件、優先順・
  部分変更なし4件、正当な形・既存受理（サブクラス・
  同一関数再代入・内部影3件・保存再読込・stub・
  対象限定入口・open_input）13件、実フォント5件＋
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
  111残A 160/160、112残A 97/97、113残A 87/87
  （本スイート）、k05_modify_api 110/110、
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
  44/44（83スイート全 exit 0）。

## 仕様・文書（統合担当への明記）

- 仕様変更履歴113に、実体化済み glyf のグリフ実体に
  ついて、compile・compileCoordinates・
  compileComponents の上書き（サブクラス・インスタンス
  影・プロパティ/記述子・多重継承・Glyph 自体への
  差し替え・モジュール名偽装）と compile を持つ構築形
  （Glyph でない実体）、属性取得・辞書差し替えの上書きが
  既存コード `TH070`（新規診断なし）で全入口・部分変更
  前に止まることを明記すること。従来は全入口受理され
  保存内容が走査内容と乖離するか保存時未捕捉例外と
  なったこと（生データ形は program_from_source のみ
  受理）、判定では対象の compile を呼ばず Glyph の
  メソッドそのものであることと関数の出自だけを確かめる
  こと、内部影（輪郭数0保持・命令長 splice・高速
  compileCoordinates）・上書きのないサブクラス・同一関数
  再代入・stub 形・lazy 未実体化・余分項目の既存文面・
  対象限定入口の既存受理は維持すること、補助メソッド
  上書き・テーブル内部部品の compile 上書き・出自や
  識別子まで偽る差し替えが残FAILであること、正常入力
  バイト不変、旧期待追随なしも併記すること。

## 変更ファイル

- `modify/modify_proto.py`（`_check_glyph_compile`・
  `_is_internal_glyph_compile` 追加、`_check_table_entities`
  への配線、内部影設置箇所への識別子追加）
- `modify/test_compiler113_residual_a.py`（新規）
- `reports/compiler113-residual-a.md`（本報告）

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
  GSUB 配下等）の compile 上書き、compile が内部で呼ぶ
  補助メソッド（expand・recalcBounds・isComposite 等）の
  上書き、タグと対応しない正規クラスの配置、
  program_from_source におけるグリフ program の乖離形
  （グリフ構造判定なしの既存境界）、判定材料自体
  （font.tables・グリフ実体・正規クラスや Glyph への
  出自まで偽る差し替え・内部影識別子の偽装等）の属性取得を
  偽る形、prep/fpgm/cvt 以外で内容欄が欠けた
  `DefaultTable` サブクラス実体の内容）、導出グリフ順長と
  `maxp.numGlyphs` の不一致自体（全入口側は既に TH070。
  対象限定入口では分母をグリフ順長とした）、後方ジャンプ
  越し保持状態、上界証明不能な動的添字/点番号、非単点
  FDEF ID、CVT 規範の本文明記、注釈なし素通り（意図的
  維持）、UNINTEGRATED 3件。
- GA・凍結・完了宣言なし。rc64凍結版は不変。

## 仕様変更履歴113 追記文案

実体化済み glyf のグリフ実体について、compile・
compileCoordinates・compileComponents の上書き
（サブクラス・インスタンス影・プロパティ/記述子・
多重継承で duck が優先する形・Glyph 自体への差し替え・
モジュール名を偽った上書き）と compile を持つ構築形
（Glyph でない実体）、属性取得・辞書差し替えの上書きが、
既存コード `TH070`（新規診断なし）で全入口・部分変更前に
止まる。従来は全入口受理され、保存内容が走査内容と乖離
するか保存時未捕捉例外となった（生データ形の compile 影は
program_from_source のみ受理）。判定では対象の compile を
呼ばず、Glyph のメソッドそのもの（同一オブジェクト）で
あることと関数の出自だけを確かめる。適用・保存段が設置
する内部影（輪郭数0保持・命令長 splice・高速
compileCoordinates）・上書きのないサブクラス・同一関数の
クラス再代入・stub 形・lazy 未実体化・余分な glyf 辞書
項目の既存文面・対象限定入口の既存受理は維持する。
補助メソッド上書き・テーブル内部部品の compile 上書き・
出自や識別子まで偽る差し替えは残FAILである。正常入力
バイトは不変、旧期待追随なし。
