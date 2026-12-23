# コンパイラ compiler108 系統A 報告（2026-12-24）

残FAIL「`glyph_point_count` の輪郭数-2以下と lazy 形の
`maxp`・`head` 欠落時のグリフ順導出未捕捉 KeyError」を
是正した。対象限定入口（`glyph_point_count`・
`generate.extract_outline`・`generate.cap_height_ref`）が
結果の決定に必要な対象グリフ構造（輪郭数-2以下、
グリフ順の導出、対象グリフの展開）だけを、既存コード
`TH070`（新規診断なし。輪郭数とグリフ順は全入口・
`extract_outline`・`resolve_glyph` と同一文面）で止める。
対象外グリフの輪郭数-2以下、複合の 0 点・TH032、空
グリフの 0 点・TH069・cap フォールバック、非整数の
`numberOfContours` 属性、順長と `maxp.numGlyphs` の
不一致（分母は順長）、展開済み形の `head`・`loca`・
`maxp` 欠落、結果に不要なテーブルの欠落・実体 None、
WOFF 読込形・lazy 未実体化の既存受理は維持する。
正常入力バイトは不変、誤拒否は追加していない。
GA・凍結・完了宣言ではない。UNINTEGRATED 3件ほか既知
残FAILは未解消（FAIL表示を維持）。仕様変更履歴108・
統合回帰・ZIP・pushは統合担当が直列実施する。仕様・
STATUS・統合報告・kit系・ga-leanには触れていない。
serif系TH067緩和はユーザー裁定が必要なため触れていない。
受け入れ31件は分母分離のため統合報告側で単独実行する。

## 候補比較と選定理由

- 候補例の未知版 `OS/2` の生バイト保持は、将来版の
  欄構成を現行の意味論で閉じると保持出力を壊し得る、
  意味が定まる保持形であるため既存受理を維持し
  残FAILとして残した（compiler99・102〜107 の
  境界どおり）。
- `glyph_point_count` の輪郭数-2以下とグリフ順導出は、
  `extract_outline`・`cap_height_ref`・`resolve_glyph`・
  全入口側は既に TH070 としており、残るのは同入口だけの
  境界漏れだった。実測で同入口の対象グリフ展開
  （lazy/WOFF 形の `head`・`loca` 欠落等）も未捕捉例外で
  あり、`extract_outline`・`cap_height_ref` にも同じ
  展開漏れが残っていたため、対象グリフの展開不能までを
  1テーマとして同境界に揃えた。展開済み形では
  `head`・`loca`・`maxp` が無くても結果が定まるため、
  テーブル存在の一律要求はせず、実際に展開できない
  形だけを止める（compiler104・106 の「結果決定に
  必要なものだけ要求する」境界）。

## 実測（是正前）

- 3グリフ合成フォント（`.notdef`・H 4点・A 8点、
  `head.yMax=1234` と H 輪郭 ymax=1400 を区別）の
  構築形・reader 残存形・lazy 形と WOFF 読込形で測った。
  対象グリフの輪郭数-2以下は、属性形（-2・-3・-32768）
  で `glyph_point_count` が点数4を黙って受理し、未展開
  data 形（-2・-3、構築・reader・lazy 全形）で未捕捉
  IndexError/ValueError となった。data と属性のどちらか
  だけが -2以下の形も同様だった。`extract_outline`・
  `cap_height_ref`・`make_plan` は既に TH070 だった。
- グリフ順は、lazy/WOFF lazy 形の `maxp` 欠落で
  `glyph_point_count` が未捕捉 KeyError、文字列
  `glyphOrder='HA.'` では gid=1 が別グリフ A の点数8を
  黙って受理し、`None`・int の順は未捕捉 TypeError、
  非文字列要素は別文面の TH070 だった。tuple・短い順・
  余分な末尾・重複の順は分母=順長で受理されていた。
- 対象グリフの展開は、lazy/WOFF lazy 形の `head`・
  `loca` 欠落で3入口とも未捕捉 KeyError、グリフ実体が
  str/int/list/dict/object の形で未捕捉 AttributeError、
  切断 data（1バイト・headerのみ）で未捕捉 struct.error、
  破損 data で未捕捉 IndexError、`cap_height_ref` の
  複合構成先欠落で未捕捉 KeyError となった。展開済み
  構築形の `head`・`loca`・`maxp` 欠落と、lazy 形の
  同実体 None（reader から復活）は3入口とも受理された。
- 既存受理として維持した形: 対象外グリフの輪郭数-2以下
  （対象指定だけ TH070）、非整数・-1・0・過大の
  `numberOfContours` 属性、複合グリフの 0 点（構成先
  欠落を含む）・`extract_outline` の TH032・cap の展開
  ymax、空グリフ・空 data の 0 点・TH069・cap の
  `head.yMax` フォールバック、不要テーブル（cmap・
  post・hmtx 等）の欠落・実体 None、WOFF・lazy 正常形。

## 是正内容

- `modify/modify_proto.py` に `_derived_glyph_order`・
  `_glyph_contour_count_bad`・`_check_one_glyph_contours`
  を新設した（グリフ順と輪郭数は `generate` 側・
  `resolve_glyph` と同一境界・同一文面。`resolve_glyph`
  の順導出は新設ヘルパーへ寄せ、挙動は不変）。
  `generate._glyph_contour_count_bad` は判定本体を
  `modify_proto` 側へ一本化した。
- `glyph_point_count` は、glyf 欠落・実体 None
  （compiler106）の後にグリフ順導出、gid 範囲
  （compiler105・TH071）、対象グリフの辞書欠落・
  輪郭数-2以下・展開の順で判定し、結果決定に必要な
  構造不正を既存 `TH070` で止める。診断優先順は
  `extract_outline` と同じである。
- `generate.extract_outline`・`generate.cap_height_ref`
  は、対象グリフの glyf 実体化・展開・座標取得の失敗を
  同じ文面の既存 `TH070` とする。複合の TH032、空輪郭の
  TH069、H 不在・空輪郭の cap フォールバックは不変で
  ある。
- 正常入力バイトは不変である（合成正常入力の
  `modify_source` 出力ハッシュ
  `673015a6643118e7…`、DejaVuSans Modify Align の
  出力ハッシュ `a44655de8212…` は compiler83〜107
  と一致）。システムフォント1,849ファイル（TTC 4件は
  読込対象外、残り1,845件）を lazy で
  `glyph_point_count(gid=1)`・`extract_outline(gid=1)`・
  `cap_height_ref`・`resolve_glyph(gid=1)` に通し、
  是正前後で全件の結果（値・診断コード）が一致した
  （point 受理1,844件＋TH070 1件、extract 受理119件＋
  TH069 1,721件＋TH032 4件＋TH070 1件、cap・resolve
  受理1,845件。誤拒否の追加なし・未捕捉例外の追加なし）。
- 旧期待追随はない。既存テストに本判定で落ちる
  受理期待は無かった（関連回帰全て PASS）。

## テスト

- 新規 `modify/test_compiler108_residual_a.py`
  111/111 PASS（分母は本スイート111件のみ）。
  正常5形（構築・reader・lazy・WOFF・WOFF lazy）、
  輪郭数属性-2/-3/-32768、data-2/-3（3形）、data/属性
  不一致2形、extract・cap・make_plan の既存 TH070、
  対象外グリフの既存受理と対象指定 TH070、非整数等の
  属性既存受理7形、lazy/WOFF lazy の maxp 欠落、
  glyphOrder 不正6形と resolve 維持、tuple・短い順・
  余分な末尾・重複の既存受理、診断優先順3件、
  lazy/WOFF lazy の head・loca 欠落×3入口、構築形の
  head・loca・maxp 欠落既存受理、lazy 実体 None 既存
  受理、グリフ実体不正5形＋extract・cap、切断・破損
  data 3形×3入口、空 data・複合（正常・構成先欠落）・
  空グリフの既存境界、不要テーブルの欠落・実体 None
  既存受理、実フォント5件（DejaVuSans・
  LiberationSerif・DejaVuSansMono・NotoMono・
  Sazanami）の point・extract・cap 受理、
  NotoColorEmoji の TH070 維持、出力バイト不変2件を
  含む。
- 関連回帰は下記のとおり実行し全て PASS（分母は
  各スイート単独、合算しない）:
  `modify/test_compiler89_residual_a.py` 73/73、
  90残A 93/93、91残A 81/81、92残A 68/68、93残A
  77/77、94残A 109/109、95残A 71/71、96残A
  110/110、97残A 123/123、98残A 153/153、99残A
  206/206、100残A 286/286、101残A 90/90、102残A
  113/113、103残A 111/111、104残A 92/92、105残A
  90/90、106残A 62/62、107残A 209/209、
  108残A 111/111（本スイート）、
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
  （74スイート全 PASS）。

## 仕様・文書（統合担当への明記）

- 仕様変更履歴108に、対象限定入口
  （`glyph_point_count`・`extract_outline`・
  `cap_height_ref`）が結果の決定に必要な対象グリフ構造
  （`glyph_point_count` の輪郭数-2以下・グリフ順導出
  不能、3入口の対象グリフ展開不能。lazy/WOFF 形で展開に
  要る `head`・`loca` 欠落、グリフ実体不正、切断・破損
  data、cap の複合構成先欠落を含む）が既存コード
  `TH070`（新規診断なし、全入口・他入口と同境界）になる
  ことを明記すること。従来は属性形の黙った受理、文字列
  グリフ順での別グリフ点数の黙った受理、未捕捉例外が
  あったこと、対象外グリフ・複合・空グリフ・展開済み形の
  `head`・`loca`・`maxp` 欠落・不要テーブル等の既存受理、
  正常入力バイト不変、旧期待追随なしも併記すること。

## 変更ファイル

- `modify/modify_proto.py`（`_derived_glyph_order`・
  `_glyph_contour_count_bad`・`_check_one_glyph_contours`
  新設、`resolve_glyph` の順導出をヘルパーへ寄せ、
  `glyph_point_count` の輪郭数・順導出・展開判定）
- `modify/generate.py`（輪郭数判定本体の一本化、
  `extract_outline`・`cap_height_ref` の展開判定）
- `modify/test_compiler108_residual_a.py`（新規）
- `reports/compiler108-residual-a.md`（本報告）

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
  定まる保持形）、導出グリフ順長と `maxp.numGlyphs` の
  不一致自体（全入口側は既に TH070。対象限定入口では
  分母をグリフ順長とした）、後方ジャンプ越し保持状態、
  上界証明不能な動的添字/点番号、非単点 FDEF ID、
  CVT 規範の本文明記、注釈なし素通り（意図的維持）、
  UNINTEGRATED 3件。
- GA・凍結・完了宣言なし。rc64凍結版は不変。
