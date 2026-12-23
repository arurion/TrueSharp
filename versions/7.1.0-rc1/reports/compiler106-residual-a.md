# コンパイラ compiler106 系統A 報告（2026-12-24）

残FAIL「`glyph_point_count` の `glyf` 欠落・実体 None」を
是正した。対象限定入口 `glyph_point_count` が結果の決定に
必要な `glyf`（対象グリフの辞書項目を含む）の欠落・実体
None を、全入口の必須テーブル判定と同一文面の既存コード
`TH070`（新規診断なし。compiler104 の `extract_outline`・
`cap_height_ref` と同境界）で、実体化で None が置き換わる
前に止める。診断優先順は `extract_outline` と同じく
`glyf` TH070 が gid TH071（compiler105）より先であり、
結果に不要なテーブル（`cmap`・`maxp`・`head`・`post` 等）
の欠落・実体 None と WOFF 読込形・lazy 未実体化・空グリフ
0点の既存受理は維持する。正常入力バイトは不変、誤拒否は
追加していない。GA・凍結・完了宣言ではない。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示を
維持）。仕様変更履歴106・統合回帰・ZIP・pushは統合担当が
直列実施する。仕様・STATUS・統合報告・kit系・ga-leanには
触れていない。serif系TH067緩和はユーザー裁定が必要な
ため触れていない。受け入れ31件は分母分離のため統合報告
側で単独実行する。

## 候補比較と選定理由

- 候補例の未知版 `OS/2` の生バイト保持は、将来版の
  欄構成を現行の意味論で閉じると保持出力を壊し得る、
  意味が定まる保持形であるため既存受理を維持し
  残FAILとして残した（compiler99・102〜105 の
  境界どおり）。
- `cmap.tables=None` 等の cmap 実体構造不正は、全入口側は
  既に `_check_cmap_references` が TH070 としており、残る
  のは対象限定入口（`cap_height_ref`・`resolve_glyph` の
  unicode 指定等）の境界設計（結果決定に不要な cmap 内容
  まで要求するか、H 不在フォールバックへ黙って落とす形を
  どう閉じるか）を伴う別項目として残FAILに維持した
  （compiler105 の引き継ぎどおり）。
- `glyph_point_count` の `glyf` 欠落・実体 None は、
  compiler104 で `extract_outline`・`cap_height_ref` に
  適用した「結果の決定に必要なテーブルだけを要求し、
  不要なテーブルの欠落・実体 None は既存受理を維持する」
  境界がそのまま当てはまり、reader 残存の実体 None が
  黙って復活して受理される安全側でない既存受理だった
  ため今回の対象とした。実測で同入口の対象グリフ辞書
  欠落・実体 None も未捕捉例外だったため、同じ `glyf`
  構造不正として一括して閉じた。

## 実測（是正前）

- 3グリフ合成フォント（`.notdef`・H・A）の構築形・
  reader 残存形・lazy 形で測った。`glyf` 欠落は全形で
  未捕捉 KeyError、`glyf` 実体 None は構築形で未捕捉
  KeyError、reader 残存形・lazy 形では生バイト列から
  黙って復活して点数4を受理した（実体化の有無で結果が
  変わる。compiler102〜104 と同形）。WOFF 読込形
  （実体化済み・lazy）でも正常形は受理、`glyf` 欠落は
  未捕捉 KeyError、`glyf` 実体 None は復活して受理で、
  sfnt 形と同一だった。
- 対象グリフの辞書欠落（`glyf.glyphs` から H 削除・
  `glyphs={}`）は未捕捉 KeyError、`glyphs=None` は未捕捉
  TypeError、対象グリフ実体 None は未捕捉 AttributeError、
  `glyf` 実体が str・int・list・dict の形も未捕捉例外
  だった（`extract_outline` はいずれも既に TH070）。
  `tables` 削除・`tables=None`・`tables={}` も未捕捉
  例外だった。
- 不要なテーブルの欠落・実体 None は従来どおり受理
  された（構築形の `cmap`・`maxp`・`head`・`post`・
  `hmtx`・`loca`・`hhea`・`name`・`OS/2` 欠落と
  `cmap`・`GSUB` 等の実体 None、lazy 形の `cmap`・
  `post` 欠落、空グリフ0点）。これらは既存受理として
  維持した。lazy 形の `maxp`・`head` 欠落はグリフ順
  導出で未捕捉 KeyError のままで、本弾の `glyf` 項目とは
  別の既存残FAILとして下記に残す。
- 内部呼出側は無く（`glyph_point_count` の呼出はテスト
  のみ）、本判定は生成経路の結果を変えない。

## 是正内容

- `modify/modify_proto.py` の `glyph_point_count` は、
  グリフ順導出・実体化による復活より前に `glyf` の
  実体 None（「必須テーブル glyf の実体が None で構造と
  して読めない」）と欠落（「必須テーブル glyf がない」）
  を既存 `TH070`（新規診断なし、全入口の必須テーブル
  判定・`generate._require_table` と同一文面）で止める。
  gid 判定（compiler105 の TH071）後は、対象グリフの
  辞書項目が無い・実体 None・`glyf.glyphs` が辞書でない
  形を `extract_outline` と同一文面の TH070
  （「glyf にグリフ {name!r} がなく構造として読めない」）
  とする。診断優先順は `glyf` TH070 が gid TH071 より
  先で、`extract_outline` と一致させた（従来は `glyf`
  欠落でも先に gid TH071 だった）。
- 正常入力バイトは不変である（合成正常入力の
  `modify_source` 出力ハッシュ
  `673015a6643118e7…`、DejaVuSans Modify Align の
  出力ハッシュ `a44655de8212…` は compiler83〜105
  と一致）。システムフォント1,849ファイル（TTC 4件は
  読込対象外、残り1,845件）を lazy で
  `glyph_point_count(font, 1)` に通し、是正前は受理
  1,844件＋未捕捉 KeyError 1件（`glyf` を持たない
  NotoColorEmoji）、是正後は受理1,844件＋TH070 1件
  （同 NotoColorEmoji）で、誤拒否の追加なし・未捕捉
  例外0件だった。
- 旧期待追随はない。既存テストに本判定で落ちる
  受理期待は無かった（関連回帰全て PASS）。

## テスト

- 新規 `modify/test_compiler106_residual_a.py`
  62/62 PASS（分母は本スイート62件のみ）。
  `glyf` 欠落・実体 None（構築形・reader 残存形・
  lazy 形、拒否で復活なしを含む）、正常形3形の
  gid=0・1・2 点数、対象グリフ辞書欠落・実体 None・
  `glyphs=None`/`{}`・`glyf` 実体 str/int/list/dict、
  `tables` 削除・None・{}、診断優先順（`glyf` TH070
  先行、正常形 gid TH071 維持）、不要テーブルの既存
  受理（欠落6件・実体 None 5件・lazy 欠落2件・空
  グリフ0点）、WOFF 正常形・欠落・実体 None
  （実体化済み・lazy、復活なしを含む）、実フォント5件
  （DejaVuSans・LiberationSerif・DejaVuSansMono・
  NotoMono・Sazanami）の H 点数受理、NotoColorEmoji の
  TH070、出力バイト不変2件を含む。
- 関連回帰は下記のとおり実行し全て PASS（分母は
  各スイート単独、合算しない）:
  `modify/test_compiler89_residual_a.py` 73/73、
  90残A 93/93、91残A 81/81、92残A 68/68、93残A
  77/77、94残A 109/109、95残A 71/71、96残A
  110/110、97残A 123/123、98残A 153/153、99残A
  206/206、100残A 286/286、101残A 90/90、102残A
  113/113、103残A 111/111、104残A 92/92、105残A
  90/90、106残A 62/62（本スイート）、k05_modify_api
  110/110、test_modify 74/74、integration 23/23、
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
  （72スイート全 PASS）。

## 仕様・文書（統合担当への明記）

- 仕様変更履歴106に、対象限定入口 `glyph_point_count`
  が結果の決定に必要な `glyf`（対象グリフの辞書項目を
  含む）の欠落・実体 None が既存コード `TH070`
  （新規診断なし、全入口の必須テーブル判定と同一文面）
  になることを明記すること。従来は未捕捉 KeyError 等、
  reader 残存の実体 None は黙って復活して受理された
  こと、診断優先順は `glyf` TH070 が gid TH071 より
  先であること、不要なテーブルの欠落・実体 None・
  WOFF 読込形・lazy 未実体化・空グリフ0点の既存受理、
  正常入力バイト不変、旧期待追随なしも併記すること。

## 変更ファイル

- `modify/modify_proto.py`（`glyph_point_count` の
  `glyf` 欠落・実体 None・対象グリフ辞書欠落判定追加
  のみ）
- `modify/test_compiler106_residual_a.py`（新規）
- `reports/compiler106-residual-a.md`（本報告）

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
  保持形）、`glyph_point_count` の輪郭数-2以下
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
