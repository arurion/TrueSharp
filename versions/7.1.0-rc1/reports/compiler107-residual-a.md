# コンパイラ compiler107 系統A 報告（2026-12-24）

残FAIL「cmap 実体構造不正（`cmap.tables=None` 等）の
対象限定入口（`cap_height_ref`・`resolve_glyph` の
unicode 指定等）の境界」を是正した。対象限定入口
（`generate.cap_height_ref`・`modify_proto.resolve_glyph`
の unicode 指定・`source._name_to_cp`／`_resolve_gid`）が
結果の決定に必要な cmap 実体構造だけを、全入口の cmap
検査（compiler80）と同境界・ほぼ同文面の既存コード
`TH070`（新規診断なし）で止める。compiler104・106 の
境界どおり、結果に不要なもの（Unicode cmap 不在、
選択されないサブテーブルの破損、対象外コードの参照先、
形式・版数等の無関係な欄、`tables` の tuple 形、
gid/name のみ指定・`extract_outline`・
`glyph_point_count` の cmap 不要求、WOFF 読込形・lazy
未実体化）の既存受理は維持する。正常入力バイトは不変、
誤拒否は追加していない。GA・凍結・完了宣言ではない。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示を
維持）。仕様変更履歴107・統合回帰・ZIP・pushは統合担当が
直列実施する。仕様・STATUS・統合報告・kit系・ga-leanには
触れていない。serif系TH067緩和はユーザー裁定が必要な
ため触れていない。受け入れ31件は分母分離のため統合報告
側で単独実行する。

## 候補比較と選定理由

- 候補例の未知版 `OS/2` の生バイト保持は、将来版の
  欄構成を現行の意味論で閉じると保持出力を壊し得る、
  意味が定まる保持形であるため既存受理を維持し
  残FAILとして残した（compiler99・102〜106 の
  境界どおり）。
- `cmap` 実体構造不正は、全入口側は既に
  `_check_cmap_references` が TH070 としており、残る
  のは対象限定入口の境界設計だった。全入口判定を
  そのまま対象限定入口へ流用すると、結果に不要な
  非選択サブテーブル・対象外参照・`maxp`/`post` 等の
  証明まで要求し、compiler104・106 の「結果決定に
  必要なものだけ要求する」境界を壊すため、選択と
  対象対応の証明に必要な範囲だけを要求する
  `_best_unicode_cmap` を新設した。
- 選択の証明には全サブテーブルの `platformID`/
  `platEncID` が要る。読めないサブテーブル（None
  混入・文字列 platform 等）は優先 Unicode サブ
  テーブルを隠し得るため、位置や低優先・Mac のみで
  あっても TH070 とした（是正前は末尾 None 混入と
  文字列 platform が黙って受理／フォールバックした）。
  一方、選択されないサブテーブルの `cmap` 内容は
  結果に影響しないため既存受理を維持した。

## 実測（是正前）

- 3グリフ合成フォント（`.notdef`・H・A、`head.yMax=1234`
  と H 輪郭 ymax=1400 を区別）の構築形・reader 残存形・
  lazy 形と WOFF 読込形で測った。`cmap.tables` が
  None・str・int・`[None]` の形は `cap_height_ref`・
  `resolve_glyph(unicode)`・`_name_to_cp` で未捕捉
  TypeError/AttributeError、`tables={}`・選択サブ
  テーブルの `cmap=None`/`[]`・`platformID`/`platEncID`
  が文字列/None の形は Unicode cmap 不在として黙って
  `head.yMax` フォールバック（cap=1234）や TH071・
  単文字フォールバックへ落ちた。
- `cmap` 実体 None は cap が compiler104 で TH070 済み
  だったが、`resolve_glyph(unicode)`・`_name_to_cp` は
  構築形で未捕捉 KeyError、reader 残存形・WOFF 形では
  生バイト列から黙って復活して受理した（実体化の有無で
  結果が変わる）。`cmap` 欠落・実体が str/int/list/
  dict/object の形、選択サブテーブルの未展開 data
  破損（切断・空・None・削除）、lazy 生 cmap の記録数・
  offset 破損、対象コードの参照先欠落・非文字列
  （`order.index`）も未捕捉例外だった。対象コードの
  参照先 None は cap フォールバック・resolve TH071 へ
  黙って落ち、未収録と区別できなかった。
- 既存受理として維持した形: 空 `tables=[]`・空辞書・
  Mac/symbol・形式14のみ（cap フォールバック・resolve
  TH071・`_name_to_cp` 単文字。compiler85・86）、最良
  サブテーブルに H が無く低優先にある形（H 不在）、
  低優先・Mac・形式14サブテーブルの `cmap` 破損、
  対象外コードの参照先不正（cap・対象解決では受理、
  そのコード指定だけ TH070）、形式99・`tableVersion`
  文字列・`cmap.data` 併存・`tables` tuple・文字列
  キー追加、gid/name のみ指定・`extract_outline`・
  `glyph_point_count` の cmap 欠落・実体 None・
  `tables=None`、WOFF・lazy 正常形。
- `DefaultTable` 生 cmap（全入口が受理する構築形）は
  是正前は対象限定入口で未捕捉 AttributeError だった。
  展開して読める形は受理し、読めない形は TH070 とした。
- 非整数・範囲外の `unicode_cp` は float が受理され
  str が未捕捉 ValueError だったため、gid
  （compiler105）と同形に TH071 とした。

## 是正内容

- `modify/modify_proto.py` に `_best_unicode_cmap` を
  新設した。cmap の存在・実体 None（全入口の必須
  テーブル判定と同一文面。reader からの復活前に止める）、
  サブテーブル列であること、全サブテーブルの
  `platformID`/`platEncID`（uint16 の整数）、選択された
  サブテーブルの `cmap` が辞書であることを既存 `TH070`
  で止め、最良 Unicode cmap 辞書または不在の None を
  返す。lazy 未実体化は通常どおり実体化して読み、
  `DefaultTable` 生バイト列は展開して読む。
- `resolve_glyph` の unicode 指定は、対象コードが
  辞書に無ければ従来どおり TH071、参照先が文字列で
  ない・グリフ順に無ければ TH070 と区別する。
  グリフ順導出が構造不正でできない形も未捕捉例外で
  なく TH070 とした（`generate._derived_glyph_order`
  と同文面）。gid/name のみの指定は cmap を要求しない。
  診断優先順は gid・name・`unicode_cp` 形の TH071 が
  cmap TH070 より先である（従来の分岐順を維持）。
- `generate.cap_height_ref` は `_best_unicode_cmap` を
  経由し、H の対応が存在して参照先が文字列でない形を
  TH070 とする（H 不在フォールバックへ黙って落とさ
  ない）。生 post 判定・cmap 必須判定の優先順は不変。
- `source._name_to_cp` は同経由とし、一致項目のキーが
  符号位置として読めない形と、一致が無く非文字列の
  参照先がある形（不在を証明できない）を TH070 とする。
  一致が読める形では対象外項目の破損は受理を維持する。
  `source._resolve_gid` のグリフ順導出失敗も TH070 と
  した。`program_from_source` の `getBestCmap()` は
  全入口判定済みのためそのままである。
- 正常入力バイトは不変である（合成正常入力の
  `modify_source` 出力ハッシュ
  `673015a6643118e7…`、DejaVuSans Modify Align の
  出力ハッシュ `a44655de8212…` は compiler83〜106
  と一致）。システムフォント1,849ファイル（TTC 4件は
  読込対象外、残り1,845件）を lazy で
  `cap_height_ref`・`resolve_glyph(unicode_cp=0x48)`・
  `resolve_glyph(gid=1)` に通し、是正前後で全件の
  結果（値・診断コード）が一致した（cap 受理1,845件、
  resolveU 受理368件＋TH071 1,477件、gid 受理1,845件。
  誤拒否の追加なし・未捕捉例外の追加なし）。
- 旧期待追随はない。既存テストに本判定で落ちる
  受理期待は無かった（関連回帰全て PASS）。

## テスト

- 新規 `modify/test_compiler107_residual_a.py`
  209/209 PASS（分母は本スイート209件のみ）。
  正常3形、cmap 欠落・実体 None（3形×3入口、復活なし
  を含む）、実体 str/int/list/dict/object、`tables`
  None/str/int/{}/削除/[None]/[str]・末尾 None 混入、
  選択サブテーブル `cmap` None/str/list/int/削除・
  未展開 data 破損4形、platform 欄不正7形、対象参照先
  None/int/bool/欠落名・対象外参照先、Unicode cmap
  不在4形の既存境界、選択意味論（最良に H 無し・
  H->A）、非選択破損・無関係欄の既存受理11形、cmap
  不要求入口の既存受理、`DefaultTable` 生 cmap 正常・
  破損3形、lazy 生 cmap 記録破損2形・版数99受理、
  WOFF 正常・破損（実体化済み・lazy）、`unicode_cp`
  形5件と診断優先順3件、`_name_to_cp` キー不正、
  全入口 TH070、実フォント5件（DejaVuSans・
  LiberationSerif・DejaVuSansMono・NotoMono・
  Sazanami）の cap・resolveU 受理、NotoColorEmoji の
  フォールバック・TH071 維持、出力バイト不変2件を含む。
- 関連回帰は下記のとおり実行し全て PASS（分母は
  各スイート単独、合算しない）:
  `modify/test_compiler89_residual_a.py` 73/73、
  90残A 93/93、91残A 81/81、92残A 68/68、93残A
  77/77、94残A 109/109、95残A 71/71、96残A
  110/110、97残A 123/123、98残A 153/153、99残A
  206/206、100残A 286/286、101残A 90/90、102残A
  113/113、103残A 111/111、104残A 92/92、105残A
  90/90、106残A 62/62、107残A 209/209（本スイート）、
  k05_modify_api 110/110、test_modify 74/74、
  integration 23/23、integration2 39/39、
  integration3 31/31、integration4 38/38、
  integration5 75/75、k06_modify 56/56、
  round8_fullpath_modify_entry 27/27、
  compiler25_dsig 37/37、compiler9_save_perf
  34/34、compiler62_k05 31/31、63 30/30、64
  31/31、65 25/25、66 41/41、67 40/40、68 75/75、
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
  （73スイート全 PASS）。

## 仕様・文書（統合担当への明記）

- 仕様変更履歴107に、対象限定入口
  （`cap_height_ref`・`resolve_glyph` の unicode 指定・
  `_name_to_cp`）が結果の決定に必要な cmap 実体構造
  （`cmap.tables=None`・`tables={}`・選択サブテーブルの
  `cmap=None`・platform 欄不正・cmap 欠落・実体 None・
  対象参照先欠落等）が既存コード `TH070`（新規診断
  なし、全入口の cmap 検査と同境界）になることを
  明記すること。従来は未捕捉例外、H 不在フォール
  バックや TH071 への黙った落下、reader からの黙った
  復活があったこと、Unicode cmap 不在の既存境界
  （cap フォールバック・resolve TH071）、選択されない
  サブテーブル・対象外コード・無関係な欄・gid/name
  のみ指定等の既存受理、非整数・範囲外 `unicode_cp`
  の TH071、正常入力バイト不変、旧期待追随なしも
  併記すること。

## 変更ファイル

- `modify/modify_proto.py`（`_best_unicode_cmap` 新設、
  `resolve_glyph` の unicode 分岐・グリフ順導出判定、
  cmap 検査 docstring の残FAIL記述更新）
- `modify/generate.py`（`cap_height_ref` の cmap 取得
  経路と H 参照先判定）
- `modify/source.py`（`_name_to_cp`・`_resolve_gid` の
  同境界化、`program_from_source` の注記）
- `modify/test_compiler107_residual_a.py`（新規）
- `reports/compiler107-residual-a.md`（本報告）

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
  定まる保持形）、`glyph_point_count` の輪郭数-2以下
  （-2 は未捕捉 NotImplementedError、-3 は0点の
  黙った受理。`extract_outline` は既に TH070）と
  lazy 形の `maxp`・`head` 欠落時のグリフ順導出
  未捕捉 KeyError（対象限定入口の別項目）、
  導出グリフ順長と `maxp.numGlyphs` の不一致自体
  （全入口側は既に TH070。対象限定入口では分母を
  グリフ順長とした）、後方ジャンプ越し保持状態、
  上界証明不能な動的添字/点番号、非単点 FDEF ID、
  CVT 規範の本文明記、注釈なし素通り（意図的維持）、
  UNINTEGRATED 3件。
- GA・凍結・完了宣言なし。rc64凍結版は不変。
