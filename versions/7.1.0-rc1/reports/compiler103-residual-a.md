# コンパイラ compiler103 系統A 報告（2026-12-24）

残FAIL「任意テーブルの実体 None の残り」を是正した。
任意テーブル（`DSIG`・`GDEF`・`GSUB`・`GPOS`・`prep`・
`fpgm`・`cvt `・`FFTM` 等、個別判定済みを除く全タグ）の
実体 None を、全入口（`open_input`・`plan_bases`・
`make_plan`・`apply_modify`、`modify_file` は
`open_input` 経由、`generate_payload`・
`program_from_source`）で既存コード `TH070`
（新規診断なし）で部分変更前に止める。正常入力バイトは
不変、誤拒否は追加していない。GA・凍結・完了宣言では
ない。UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示を
維持）。仕様変更履歴103・統合回帰・ZIP・pushは統合担当が
直列実施する。仕様・STATUS・統合報告・kit系・ga-leanには
触れていない。serif系TH067緩和はユーザー裁定が必要なため
触れていない。受け入れ31件は分母分離のため統合報告側で
単独実行する。

## 候補比較と選定理由

- 候補例の未知版 `OS/2` の生バイト保持は、将来版の欄構成を
  現行の意味論で閉じると保持出力を壊し得る、意味が定まる
  保持形であるため既存受理を維持し残FAILとして残した
  （compiler99・102 の境界どおり）。
- `cap_height_ref` の `cmap`・`glyf` 欠落時の未捕捉
  KeyError は実測で再現した（下記）が、対象限定入口の
  既存受理境界（`extract_outline` の `cmap` 欠落受理、
  WOFF 読込形受理）と一体で扱うべきものであり、本弾は
  全入口で保存時未捕捉例外・黙った復活になる任意
  テーブル実体 None を優先した。`cap_height_ref` 側は
  残FAILとして維持する。
- compiler102 が必須テーブルの実体 None を全入口化したが、
  任意テーブルの実体 None が残っていた。欠けた実体は他の
  テーブルから一意に定まらず、落とせば保持テーブルが
  黙って消え、reader の生バイト列から黙って復活させる形は
  実体化の有無で結果が変わるため、必須テーブル
  （compiler102）・kern〜hhea（compiler96〜100）と同じ
  `TH070` で止めるのが境界として一貫する。

## 実測（是正前）

- 3グリフ合成フォントの構築形で任意タグ28種
  （`DSIG`・`GDEF`・`GSUB`・`GPOS`・`prep`・`fpgm`・
  `cvt `・`FFTM`・`BASE`・`JSTF`・`MATH`・`hdmx`・
  `LTSH`・`VDMX`・`PCLT`・`EBDT`・`CBDT`・`sbix`・
  `COLR`・`CPAL`・`avar`・`fvar`・`gvar`・`HVAR`・
  `STAT`・`meta`・未知 `XYZW`・`zzzz`）の実体 None
  （`font.tables[tag] = None`）を測った。`GSUB`・`GPOS`・
  `GDEF`・`FFTM` 等の大半は全入口
  （`plan_bases`・`make_plan`・`apply_modify`・
  `generate_payload`・`program_from_source`）を受理し、
  保存時に未捕捉 AttributeError となった。`prep`・
  `fpgm` は `plan_bases`・`make_plan`・`apply_modify`・
  `generate_payload` が未捕捉 KeyError、`cvt ` は
  `apply_modify` のみ受理で他は未捕捉 KeyError、`DSIG` は
  `make_plan`・`apply_modify`・`generate_payload` が
  未捕捉 KeyError で `plan_bases`・`program_from_source`
  は受理した。
- DejaVuSans の reader 残存形・lazy 形では、`GSUB`・
  `GPOS`・`GDEF`・`FFTM` の None は None のまま
  `plan_bases`・`make_plan` を受理し、`prep`・`fpgm`・
  `cvt ` の None は入口内で生バイト列から黙って復活して
  受理された（構築形では未捕捉 KeyError。実体化の有無で
  結果が変わる）。`DSIG` の None は lazy 形で
  `plan_bases` 受理・`make_plan` 未捕捉 KeyError だった。
- 個別判定済みの `kern`・`gasp`・`name`・`OS/2`・
  `hhea`・`vhea` の実体 None は従来どおり全入口 TH070
  だった（compiler96〜100）。
- 正常形（任意テーブル実体あり・lazy 未実体化）は全入口
  受理・保存可だった。`cap_height_ref` は `cmap`・`glyf`
  欠落・実体 None で未捕捉 KeyError、`head`・`post` 欠落
  では H の輪郭から 1400 を返した（残FAILとして維持）。

## 是正内容

- `modify/modify_proto.py` に `_check_table_entities` を
  新設した。`tables` 辞書の値が None のタグを挿入順に
  見て「テーブル {tag} の実体が None で構造として
  読めない」の既存 `TH070`（新規診断なし）で止める。
  必須テーブル（compiler102）と `kern`・`gasp`・`name`・
  `OS/2`・`hhea`・`vhea`（compiler96〜100）は既存文面を
  維持するため本判定では除く（そちらの判定が同じ入口群で
  TH070 とする）。
- 判定は `open_input`（必須判定の直後。本経路は lazy の
  ため通常は無操作）・`plan_bases`・`generate_payload`・
  `program_from_source`（必須実体 None 判定の直後）・
  `make_plan`・`apply_modify`（必須実体 None 判定の後、
  DSIG 判定の前。`DSIG` の None が DSIG 判定で未捕捉
  KeyError になっていたため）で行い、実体化で None が
  置き換わる前に捕捉する。必須実体 None と任意実体 None
  の複合形では全入口で必須文面が先に立つ。
- lazy 未実体化（`tables` に項目が無い形）は実体化せず
  受理し、stub 辞書形（値 None が存在を表す形）・
  `extract_outline`・`cap_height_ref` の対象限定受理は
  維持する。
- 正常入力バイトは不変である（合成正常入力の
  `modify_source` 出力ハッシュ `673015a6643118e7…`、
  DejaVuSans Modify Align の出力ハッシュ
  `a44655de8212…` は compiler83〜102 と一致）。
  システムフォント1,849ファイル（TTC 4件は読込対象外、
  残り1,845件）を lazy で本判定に通し全件受理した
  （必須判定と合わせると1,844件受理、拒否は `glyf`・
  `loca` を持たない NotoColorEmoji 1件のみで、従来から
  TH070 の非対応形。誤拒否の追加ではない。判定で
  テーブルは実体化しない）。
- 旧期待追随はない。既存テストに本判定で落ちる受理期待は
  無かった（関連回帰全て PASS）。

## テスト

- 新規 `modify/test_compiler103_residual_a.py` 111/111
  PASS（分母は本スイート111件のみ）。任意代表12タグ
  （DSIG・GDEF・GSUB・GPOS・prep・fpgm・cvt・FFTM・
  BASE・hdmx・vmtx・未知XYZW）×直接5入口、
  apply_modify 拒否時のテーブル集合・グリフ順不変、
  DejaVuSans reader 残存形2タグ×3入口（拒否で復活なし
  を含む）・lazy 形2タグ×2入口、複合形の優先順6件、
  既存個別文面4件、正常形×直接5入口、lazy 未実体化、
  stub 4件、extract/cap 既存受理3件、open_input 正常形、
  実フォント5件（DejaVuSans・LiberationSerif・
  DejaVuSansMono・NotoMono・Sazanami）の本判定・
  plan_bases 受理、NotoColorEmoji の従来 TH070、
  出力バイト不変2件を含む。
- 関連回帰は下記のとおり実行し全て PASS（分母は各
  スイート単独、合算しない）:
  `modify/test_compiler89_residual_a.py` 73/73、
  90残A 93/93、91残A 81/81、92残A 68/68、93残A
  77/77、94残A 109/109、95残A 71/71、96残A 110/110、
  97残A 123/123、98残A 153/153、99残A 206/206、
  100残A 286/286、101残A 90/90、102残A 113/113、
  103残A 111/111（本スイート）、k05_modify_api 110/110、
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
  84_k05a 48/48（53スイート全 exit 0）。

## 仕様・文書（統合担当への明記）

- 仕様変更履歴103に、任意テーブル（個別判定済みの必須
  テーブルと kern・gasp・name・OS/2・hhea/vhea を除く
  全タグ）の実体 None が全入口（open_input・plan_bases・
  make_plan・apply_modify、generate_payload・
  program_from_source）で既存コード `TH070`
  （新規診断なし）になることを明記すること。従来は
  GSUB 等が全入口を受理し保存時に未捕捉例外、prep 等は
  構築形で未捕捉 KeyError・reader 残存形で黙って復活、
  DSIG は一部入口で未捕捉 KeyError だったこと、既存
  個別文面・必須文面の優先、lazy 未実体化・stub 辞書形・
  extract_outline・cap_height_ref の既存受理、正常入力
  バイト不変、旧期待追随なしも併記すること。

## 変更ファイル

- `modify/modify_proto.py`
- `modify/generate.py`・`modify/source.py`
  （入口への判定追加のみ。判定は `modify_proto`
  側で共通）
- `modify/test_compiler103_residual_a.py`（新規）
- `reports/compiler103-residual-a.md`（本報告）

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
  caret 0/0 等の意味が定まる保持形）、
  `cap_height_ref` の `cmap`・`glyf` 欠落・実体 None 時と
  `extract_outline` の `glyf` 欠落・実体 None 時の
  未捕捉 KeyError
  （対象限定入口）、後方ジャンプ越し保持状態、
  上界証明不能な動的添字/点番号、非単点 FDEF ID、
  CVT 規範の本文明記、注釈なし素通り（意図的維持）、
  UNINTEGRATED 3件。
- GA・凍結・完了宣言なし。rc64凍結版は不変。
