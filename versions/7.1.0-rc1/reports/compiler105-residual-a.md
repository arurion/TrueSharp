# コンパイラ compiler105 系統A 報告（2026-12-24）

残FAIL「`extract_outline` の範囲外 gid 未捕捉
IndexError・負 gid 受理」を是正した。直接 gid を受ける
全入口（`extract_outline`・委譲する `extract_contours`・
`resolve_glyph`・`glyph_point_count`）で、非整数
（bool 含む）・負・グリフ数以上の gid を、仕様5.7.3-5
「gid は `0 <= gid < maxp.numGlyphs` の範囲でなければ
ならない。範囲外は `TH071`」の既存コード `TH071`
（GlyphMappingNotFound、新規診断なし。`config.glyphs`・
`GlyphProgram` の gid 判定と同形）で止める。原則
TH070 ではなく TH071 を採ったのは、仕様が gid 範囲外へ
明示的に割り当てた既存の特化コードであり、
`resolve_glyph` の従来の範囲外・負判定も同コード・
同文面（`gid={gid!r} が範囲外`）だったためである。
範囲の分母は索引に使う導出グリフ順の長さであり
（`resolve_glyph` の従来判定と同一）、
`extract_outline` の `maxp`・`cmap` 等不要テーブル
欠落・実体 None と WOFF 読込形の既存受理は維持する。
正常入力バイトは不変、誤拒否は追加していない。
GA・凍結・完了宣言ではない。UNINTEGRATED 3件ほか
既知残FAILは未解消（FAIL表示を維持）。仕様変更
履歴105・統合回帰・ZIP・pushは統合担当が直列実施
する。仕様・STATUS・統合報告・kit系・ga-leanには
触れていない。serif系TH067緩和はユーザー裁定が
必要なため触れていない。受け入れ31件は分母分離の
ため統合報告側で単独実行する。

## 候補比較と選定理由

- 候補例の未知版 `OS/2` の生バイト保持は、将来版の
  欄構成を現行の意味論で閉じると保持出力を壊し得る、
  意味が定まる保持形であるため既存受理を維持し
  残FAILとして残した（compiler99・102・103・104 の
  境界どおり）。
- `cmap.tables=None` 等の cmap 実体構造不正は実測で
  `cap_height_ref` の未捕捉 TypeError（`tables` が
  str・int・`[None]` の形、属性削除形も未捕捉例外、
  `tables={}`・サブテーブル `cmap=None` は H 不在
  フォールバックへ黙って落ちる形）を確認したが、
  全入口側は既に `_check_cmap_references` が TH070 と
  しており、残るのは対象限定入口の境界設計
  （結果決定に不要な cmap 内容まで要求するか）を
  伴う別項目として残FAILに維持した。
- `extract_outline` の gid は、負 gid が別グリフを
  黙って返す安全側でない既存受理であり、仕様が
  診断コードまで定めているため今回の対象とした。
  実測で同形が `resolve_glyph`（bool/float 受理・
  str 未捕捉）と `glyph_point_count`（負 gid 受理・
  範囲外未捕捉）にもあったため、直接 gid 入口を
  一括して閉じた。

## 実測（是正前）

- 3グリフ合成フォント（`.notdef`・H・A）で測った。
  `extract_outline` は gid=3・99・-4 で未捕捉
  IndexError、gid=-1・-2・-3 は負添字で A・H・
  `.notdef` の輪郭を黙って返し、gid=True/False は
  H/`.notdef` として受理、gid=1.0・'1'・None は
  未捕捉 TypeError だった。`extract_contours` も
  委譲先で同形だった。
- `resolve_glyph` は範囲外・負こそ既存 TH071 だったが、
  gid=True・1.0 をそのまま戻り値として返し
  （`True`・`1.0` が返る）、gid='1' は比較で未捕捉
  TypeError だった。
- `glyph_point_count` は gid=3 で未捕捉 IndexError、
  gid=-1 で末尾グリフ A の点数4を黙って返し、
  gid=True 受理、gid=1.0・'1'・None は未捕捉
  TypeError だった。
- 内部呼出側（生成段の `_resolve_gp` 経由）は
  `config.glyphs`・`GlyphProgram` の gid 検証と
  `resolve_glyph` の範囲判定で既に有効 gid しか
  渡らないため、本判定は正常経路の結果を変えない。

## 是正内容

- `modify/generate.py` の `extract_outline` は、生 post
  判定・`glyf` 必須判定（compiler104）の後、導出
  グリフ順に対して gid の型（`_is_int`、bool 除外）と
  範囲 `0 <= gid < len(order)` を判定し、違反は
  `TH071`「gid={gid!r} が範囲外」とする。
  `extract_contours` は委譲で同判定になる。診断
  優先順は `glyf` 欠落・実体 None の TH070 が先で、
  不要テーブル（`cmap`・`maxp`・`head`・`post`）
  欠落時の既存受理と、その場合の gid 判定の有効性、
  WOFF 読込形（実体化済み・lazy）の既存受理、
  IntEnum 等 int 派生 gid の既存受理は維持する。
- `modify/modify_proto.py` の `resolve_glyph` は gid の
  型判定を追加し（範囲外・負の従来 TH071・文面は
  維持、文面は `!r` 化のみで整数では同一）、
  `glyph_point_count` は同じ型・範囲判定を新設した。
- 正常入力バイトは不変である（合成正常入力の
  `modify_source` 出力ハッシュ
  `673015a6643118e7…`、DejaVuSans Modify Align の
  出力ハッシュ `a44655de8212…` は compiler83〜104
  と一致）。システムフォント1,849ファイル（TTC 4件は
  読込対象外、残り1,845件）を lazy で測り、
  `extract_outline(font, 1)` は受理119件・既存診断
  （TH069 輪郭数0 1,721件・TH032 複合4件・TH070 1件は
  `glyf` を持たない NotoColorEmoji の従来非対応形）で
  compiler104 と同一分布、誤拒否の追加なしだった。
  同1,845件で `extract_outline` の gid=-1・gid=グリフ数
  は TH071 1,844件＋TH070 1件（NotoColorEmoji、
  `glyf` 欠落が先）、`resolve_glyph` の gid=-1・
  gid=True は全件 TH071・gid=1 は全件受理、
  `glyph_point_count` の gid=-1 は全件 TH071・gid=1 は
  受理1,844件＋未捕捉 KeyError 1件（NotoColorEmoji の
  `glyf` 欠落。本弾の gid 項目とは別の既存残FAIL
  として下記に残す）だった。
- 旧期待追随はない。既存テストに本判定で落ちる
  受理期待は無かった（関連回帰全て PASS）。

## テスト

- 新規 `modify/test_compiler105_residual_a.py`
  90/90 PASS（分母は本スイート90件のみ）。
  `extract_outline` の範囲外・負 gid（構築形・
  reader 残存形・lazy 形×6値）、非整数 gid 8形、
  境界 gid 0・1・2 と IntEnum の受理と輪郭一致、
  `extract_contours` 6形＋受理、`resolve_glyph`
  7形＋受理・不一致 TH072 維持・指定空 TH071 維持、
  `glyph_point_count` 7形＋受理、診断優先順
  （`glyf` 欠落・実体 None の TH070 先行、不要
  テーブル欠落の既存受理＋gid 判定有効）、WOFF
  実体化済み・lazy の受理と TH071、実フォント5件
  （DejaVuSans・LiberationSerif・DejaVuSansMono・
  NotoMono・Sazanami）の H 受理と境界 TH071、
  NotoColorEmoji の TH070 先行、出力バイト不変2件を
  含む。
- 関連回帰は下記のとおり実行し全て PASS（分母は
  各スイート単独、合算しない）:
  `modify/test_compiler89_residual_a.py` 73/73、
  90残A 93/93、91残A 81/81、92残A 68/68、93残A
  77/77、94残A 109/109、95残A 71/71、96残A
  110/110、97残A 123/123、98残A 153/153、99残A
  206/206、100残A 286/286、101残A 90/90、102残A
  113/113、103残A 111/111、104残A 92/92、105残A
  90/90（本スイート）、k05_modify_api 110/110、
  test_modify 74/74、integration 23/23、
  integration2 39/39、integration3 31/31、
  integration4 38/38、integration5 75/75、
  k06_modify 56/56、round8_fullpath 27/27、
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
  （71スイート全 PASS）。

## 仕様・文書（統合担当への明記）

- 仕様変更履歴105に、直接 gid 入口
  （`extract_outline`・`extract_contours`・
  `resolve_glyph`・`glyph_point_count`）の範囲外・
  負・非整数（bool 含む）gid が、仕様5.7.3-5 の既存
  コード `TH071`（新規診断なし）になることを明記する
  こと。従来は未捕捉 IndexError/TypeError、負 gid・
  bool/float の黙った受理（別グリフの輪郭・点数、
  `True`・`1.0` の戻り値）だったこと、範囲の分母は
  導出グリフ順の長さであること、`extract_outline`
  では `glyf` 欠落 TH070 が先立つこと、不要テーブル
  欠落・WOFF 読込形・int 派生 gid の既存受理、
  正常入力バイト不変、旧期待追随なしも併記すること。

## 変更ファイル

- `modify/generate.py`（`extract_outline` の gid
  型・範囲判定追加のみ）
- `modify/modify_proto.py`（`resolve_glyph` の gid
  型判定追加、`glyph_point_count` の gid 型・範囲
  判定新設のみ）
- `modify/test_compiler105_residual_a.py`（新規）
- `reports/compiler105-residual-a.md`（本報告）

## 残FAIL

- 必須テーブル内容の構造不正全般の残り（未知版
  `OS/2` の生バイト保持、実体化前に落ちた末尾
  バイト、実体化前に落ちた format 1 langTag の
  ように実体化形と区別できない形、再導出名と
  一致する内部名の形式3.0への変更形（正規の
  形式3.0と区別できず名前も保持される既存受理）、
  宣言を消し切った WOFF 由来形・`sfntVersion` を
  対応値へ書き換えた形、生 `post` の欄・内容
  そのものが落ちた構築形、`cmap` 実体そのものの
  構造不正（`cmap.tables` が None・str・int・
  `[None]` の形で `cap_height_ref` が未捕捉例外、
  `tables={}`・サブテーブル `cmap=None` が H 不在
  フォールバックへ黙って落ちる形。全入口側は既に
  TH070）、予約フラグビット・scale 0・特異な2x2・
  OVERLAP 両立て等の意味が定まる保持形、
  パディング配分の範囲内で境界をずらした形、
  区間が偶然有効な別グリフとして読める形、
  予約欄非ゼロ・caret 0/0 等の意味が定まる
  保持形）、`glyph_point_count` の `glyf` 欠落・
  実体 None（未捕捉 KeyError・reader からの復活。
  compiler104 の対象限定入口と同形の別項目）、
  導出グリフ順長と `maxp.numGlyphs` の不一致自体
  （全入口側は既に TH070。対象限定入口では分母を
  グリフ順長とした）、後方ジャンプ越し保持状態、
  上界証明不能な動的添字/点番号、非単点 FDEF ID、
  CVT 規範の本文明記、注釈なし素通り（意図的維持）、
  UNINTEGRATED 3件。
- GA・凍結・完了宣言なし。rc64凍結版は不変。
