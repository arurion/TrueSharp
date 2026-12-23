# コンパイラ compiler102 系統A 報告（2026-12-24）

残FAIL「必須テーブル内容の構造不正全般の残り」から、必須
テーブル（`head`・`maxp`・`hhea`・`hmtx`・`cmap`・
`glyf`・`loca`・`post`）の欠落・実体 None の入口不整合を
是正した。全入口（`open_input`・`plan_bases`・
`make_plan`・`apply_modify`、`modify_file` は `open_input`
経由、`generate_payload`・`program_from_source`）で既存
コード `TH070`（新規診断なし）で部分変更前に止める。
正常入力バイトは不変、誤拒否は追加していない。
GA・凍結・完了宣言ではない。UNINTEGRATED 3件ほか既知
残FAILは未解消（FAIL表示を維持）。仕様変更履歴102・
統合回帰・ZIP・pushは統合担当が直列実施する。仕様・
STATUS・統合報告・kit系・ga-leanには触れていない。
serif系TH067緩和はユーザー裁定が必要なため触れていない。
受け入れ31件は分母分離のため統合報告側で単独実行する。

## 候補比較と選定理由

- 候補例の未知版 `OS/2` の生バイト保持は、将来版の欄構成を
  現行の意味論で閉じると保持出力を壊し得る、意味が定まる
  保持形であるため既存受理を維持し残FAILとして残した
  （compiler99 の境界どおり）。
- 代わりに必須テーブル欠落・実体 None の入口不整合を
  実測で選んだ。compiler66 が `open_input`・`make_plan`・
  `apply_modify`、compiler101 がメトリクステーブル対を
  全入口化したが、`cmap` 欠落の `plan_bases` 受理と
  `cmap`・`glyf` 欠落の `program_from_source` 未捕捉
  例外、`hmtx` 実体 None の全入口受理が残っていた。
  仕様（modify-profile 5.7.1節）は Modify 入力に必須
  テーブルを要求しており、欠落・実体 None の受理の明示は
  ない。欠けた内容・実体は他のテーブルから一意に定まらず
  修復できないため、compiler66・101 と同じ `TH070` で
  止めるのが境界として一貫する。
- `extract_outline` の対象限定受理（`cmap` 欠落でも輪郭は
  読める）は維持した。`cap_height_ref` の `cmap`・`glyf`
  欠落時の未捕捉 KeyError は本テーマの入口範囲外として
  残FAILに明記する。

## 実測（是正前）

- 3グリフ合成フォントの構築形・reader 残存形・lazy 形で、
  `cmap` 欠落は `plan_bases` を受理した（`open_input`・
  `make_plan`・`apply_modify`・`generate_payload` は
  TH070、`program_from_source` は未捕捉 KeyError）。
  `glyf` 欠落は `program_from_source` が未捕捉 KeyError
  だった（他入口は TH070）。受理形を保存すると `cmap` を
  欠いた出力が黙って生成された（黙った正規化・壊れた
  出力）。
- 必須テーブルの実体が明示的に None の形
  （`font.tables[tag] = None`）は、`hmtx` では全入口
  （`plan_bases`・`make_plan`・`apply_modify`・
  `generate_payload`・`program_from_source`）を受理し
  保存時に未捕捉 AttributeError となり、`glyf` では
  `generate_payload`・`program_from_source` が未捕捉
  KeyError となった。reader が残る `cmap`・`hmtx` の
  None も全入口を受理し保存時に未捕捉 AttributeError と
  なった（実体化される `head` 等は入口内で None が
  置き換わり受理されていた）。他の必須テーブルの None は
  入口ごとに文面の異なる TH070 だった。`kern`・`gasp`・
  `name`・`OS/2`・`hhea` の実体 None は compiler96〜100
  で TH070 済みだった。
- 正常形（必須テーブル全てあり・lazy 未実体化）は全入口
  受理・保存可だった。

## 是正内容

- `modify/modify_proto.py` の `_check_required_tables`
  （compiler66）に実体 None 判定を加えた。欠落は従来文面
  「必須テーブル {tag} がない」、実体 None は「必須
  テーブル {tag} の実体が None で構造として読めない」で、
  いずれも既存 `TH070` である。従来 TH070 だった実体
  None 形（`head`・`maxp`・`hhea`・`cmap`・`loca`・
  `post` の構築形等）は文面のみ統一されコードは不変。
- 判定は `open_input`・`make_plan`・`apply_modify` では
  従来位置の全判定、`plan_bases`・`generate_payload`・
  `program_from_source` では実体 None だけを入口直後に
  （実体化で None が置き換わる前に捕捉し、`make_plan`
  側と同一境界にする。`plan_bases` はモード検証の後）、
  欠落を含む全判定をメトリクステーブル対判定
  （compiler101）の直後に行う。既存構造診断・対判定が
  先に立つ優先順は変えず、`hhea`・`hmtx` 欠落の対文面も
  従来どおりである（`cmap` 欠落＋`vhea` のみでは
  plan/generate/program は対文面、make/apply は必須文面）。
- lazy 未実体化（`tables` に項目が無い形）は実体化せず
  受理し、stub 辞書形（値 None が存在を表す形）・
  `vhea`・`vmtx` 両方なし・`extract_outline` の対象限定
  受理は維持する。
- 正常入力バイトは不変である（合成正常入力の
  `modify_source` 出力ハッシュ `673015a6643118e7…`、
  DejaVuSans Modify Align の出力ハッシュ
  `a44655de8212…` は compiler83〜101 と一致）。
  システムフォント1,849ファイル（TTC 4件は読込対象外、
  残り1,845件）を lazy で本判定に通し、1,844件が受理、
  拒否は `glyf`・`loca` を持たない NotoColorEmoji 1件
  のみだった。同書体は従来から `open_input`・
  `make_plan`・`plan_bases` で TH070 の非対応形であり、
  誤拒否の追加ではない（判定で必須テーブルは実体化
  しない）。
- 旧期待追随はない。既存テストに本判定で落ちる受理期待は
  無かった（関連回帰全て PASS）。実体 None の文面統一は
  強化方向の文面変更であり、コード `TH070` は不変。

## テスト

- 新規 `modify/test_compiler102_residual_a.py` 113/113
  PASS（分母は本スイート113件のみ）。欠落3形×直接5入口、
  実体 None 8形×直接5入口、apply_modify 拒否時の
  テーブル集合・グリフ順不変、reader 残存形5形×3入口、
  lazy 欠落2形×3入口、lazy 実体 None 3件、ファイル入口
  2形の open_input・modify_file 出力なし、既存優先順
  5件、正常形×直接5入口、lazy 未実体化、stub 4件、
  extract/cap 既存受理、実フォント5件
  （DejaVuSans・LiberationSerif・DejaVuSansMono・
  NotoMono・Sazanami）の本判定・plan_bases 受理、
  NotoColorEmoji の従来 TH070、出力バイト不変2件を含む。
- 関連回帰は下記のとおり実行し全て PASS（分母は各
  スイート単独、合算しない）:
  `modify/test_compiler89_residual_a.py` 73/73、
  90残A 93/93、91残A 81/81、92残A 68/68、93残A
  77/77、94残A 109/109、95残A 71/71、96残A 110/110、
  97残A 123/123、98残A 153/153、99残A 206/206、
  100残A 286/286、101残A 90/90、102残A 113/113
  （本スイート）、k05_modify_api 110/110、
  test_modify 74/74、integration 23/23、
  integration3 31/31、integration4 38/38、
  round8_fullpath 27/27、compiler25_dsig 37/37、
  compiler9_save_perf 34/34、compiler62_k05 31/31、
  63 30/30、64 31/31、65 25/25、66 41/41、67 40/40、
  68 75/75、69 56/56、70 68/68、71 69/69、72 66/66、
  73_k05a 148/148、73_k05b 54/54、74_k05a 150/150、
  74_k05b 57/57、75_k05a 94/94、75_k05b 45/45、
  76_k05a 102/102、76_k05b 49/49、77_k05a 95/95、
  77_k05b 60/60、78_k05a 79/79、78_k05b 81/81、
  79_k05a 51/51、79_k05b 68/68、80_k05a 104/104、
  81_k05a 64/64、82_k05a 54/54、83_k05a 54/54、
  84_k05a 48/48（52スイート全 exit 0）。

## 仕様・文書（統合担当への明記）

- 仕様変更履歴102に、必須テーブル（head・maxp・hhea・
  hmtx・cmap・glyf・loca・post）の欠落・実体 None が
  全入口（open_input・plan_bases・make_plan・
  apply_modify、generate_payload・program_from_source）
  で既存コード `TH070`（新規診断なし）になることを
  明記すること。従来は cmap 欠落を plan_bases が受理し、
  cmap・glyf 欠落で program_from_source が未捕捉
  KeyError、hmtx 実体 None を全入口が受理し保存時に
  未捕捉例外、glyf 実体 None で generate_payload・
  program_from_source が未捕捉 KeyError だったこと、
  実体 None の文面統一（コード不変）、既存構造診断・
  対判定の優先、lazy 未実体化・stub 辞書形・
  extract_outline の既存受理、正常入力バイト不変、
  旧期待追随なしも併記すること。

## 変更ファイル

- `modify/modify_proto.py`
- `modify/generate.py`・`modify/source.py`
  （入口への判定追加のみ。判定は `modify_proto`
  側で共通）
- `modify/test_compiler102_residual_a.py`（新規）
- `reports/compiler102-residual-a.md`（本報告）

## 残FAIL

- 必須テーブル内容の構造不正全般の残り（未知版
  `OS/2` の生バイト保持、実体化前に落ちた末尾
  バイト、実体化前に落ちた format 1 langTag のように
  実体化形と区別できない形、再導出名と一致する
  内部名の形式3.0への変更形（正規の形式3.0と
  区別できず名前も保持される既存受理）、宣言を
  消し切った WOFF 由来形・`sfntVersion` を対応値へ
  書き換えた形、生 `post` の欄・内容そのものが
  落ちた構築形、予約フラグビット・scale 0・特異な
  2x2・OVERLAP 両立て等の意味が定まる保持形、
  パディング配分の範囲内で境界をずらした形、区間が
  偶然有効な別グリフとして読める形、予約欄非ゼロ・
  caret 0/0 等の意味が定まる保持形）、任意テーブルの
  実体 None の残り（`DSIG`・`GDEF`・`GSUB`・`GPOS`・
  `prep`・`fpgm`・`cvt `・`FFTM` 等は入口により受理・
  未捕捉例外が残る）、`cap_height_ref` の `cmap`・
  `glyf` 欠落時の未捕捉 KeyError、後方ジャンプ
  越し保持状態、上界証明不能な動的添字/点番号、
  非単点 FDEF ID、CVT 規範の本文明記、注釈なし
  素通り（意図的維持）、UNINTEGRATED 3件。
- GA・凍結・完了宣言なし。rc64凍結版は不変。
