# コンパイラ compiler97 系統A 報告（2026-12-23）

残FAIL「`name`/`OS/2`/`gasp` 等の他保持テーブル内容の
構造不正」の候補を実測比較し、保持テーブル `gasp` の
構造不正を是正した。`gasp` は未判定で、生形式の
version 7・切断・numRanges 宣言不一致・余分バイトは
`open_input` を受理し `modify_file` が `gasp` を
実体化する段で未捕捉例外となり、重複
rangeMaxPPEM は先の behavior が黙って消えていた。
`_check_gasp_table` を新設し、全入口（`open_input`・
`plan_bases`・`make_plan`・`apply_modify`、
`modify_file` は `open_input` 経由、
`generate_payload`・`program_from_source`）で kern
判定の後に既存コード `TH070`（新規診断なし）で
部分変更前に止める。正常入力バイトは不変、誤拒否は
追加していない。GA・凍結・完了宣言ではない。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示を
維持）。仕様変更履歴97・統合回帰・ZIP・pushは統合
担当が直列実施する。仕様・STATUS・統合報告・kit系・
ga-leanには触れていない。serif系TH067緩和はユーザー
裁定が必要なため触れていない。受け入れ31件は分母
分離のため統合報告側で単独実行する。

## 候補比較と選定理由

- `name` 重複レコードは両方保持され出力が定まる形、
  生 `name` の切断（10B）・count 宣言過大・文字列
  オフセット範囲外・format 2 は `modify_file` で
  バイト保持され入力の破損がそのまま残る形（再読込
  ではレコードが落ちるが、ファイル経路自体は落ちず
  黙った改変もない）。実体化形の platformID 等の
  uint16 範囲外・文字列・`names` の形不正は全入口を
  素通りし保存時に未捕捉例外となる形だった。
- `OS/2` version 9 は実体化形では保存時に未捕捉
  例外、生形式ではバイト保持され再読込で例外となる
  形だが、版数欄の意味論で閉じると将来版を壊し得る。
  生 `OS/2` の切断・空もバイト保持のまま素通りし、
  実体化形の欄範囲外は保存時例外にとどまった。
- `hhea` 他欄（ascent 等）の実体化形の範囲外・型不正
  も全入口を素通りし保存時例外となる形だが、生形式
  は長さ36B判定済みで欄は型範囲内に収まり、
  tableVersion・metricDataFormat・reserved の不正は
  保持される形だった。
- `gasp` だけが、ファイル経路自体（`modify_file` が
  gasp を実体化する）で未捕捉例外となり、重複
  rangeMaxPPEM では behavior の黙った消失まで伴い、
  正常形と区別でき実フォントにも実在しないため、
  閉じられる最重クラスとして選んだ。

## 実測（是正前）

- 3グリフ合成フォントで生 `gasp` を差し替えた形では、
  version 7・ヘッダ切断（2B）・空テーブル・
  numRanges 2でレコード1件・numRanges 0でレコード
  あり・余分バイト（末尾3B）はいずれも `open_input`
  を受理し、`modify_file` の実体化段で未捕捉
  `AssertionError`（unknown 'gasp' format / too much
  data）または `struct.error` となった。重複
  rangeMaxPPEM（100→behavior 1、100→behavior 2）は
  辞書化で先の behavior 1 が黙って消え、出力は
  1範囲へ畳まれた。範囲並び順逆は整列され内容保持、
  behavior 0xFFFF はバイト保持、version 0 で
  behavior 15 は version 1 へ再導出され意味保持、
  rangeMaxPPEM 0 は保持される形だった。
- 全テーブル実体化した構築形では、rangeMaxPPEM
  70000/-1/bool/float、behavior 99999/-1/bool/文字列、
  `gaspRange` の None・list・欠落、version 7/文字列/
  bool、テーブル None、DefaultTable の data 欠落・
  文字列が `plan_bases`・`make_plan`・
  `generate_payload`・`program_from_source` の全入口を
  受理し、保存時に未捕捉例外（struct.error・
  TypeError・AttributeError）か version の黙った
  正規化（7→0/1）となった。version 欠落・numRanges
  不一致の実体化形は compile が再導出するため出力が
  定まる形だった。

## 是正内容

- `modify/modify_proto.py` に `_check_gasp_table` を
  新設した。実体化済み形では、存在する version が
  0/1 の整数であること（欠落は compile の再導出に
  委ねて受理。numRanges は冗長欄のため問わない）、
  `gaspRange` が辞書で rangeMaxPPEM /
  rangeGaspBehavior がともに uint16 の整数（bool
  除く）であることを要求する。欠けた範囲・behavior
  は一意に定まらず、落とせば gasp 実体が消えるため
  既存 `TH070` とする。`gasp=replace` の明示置換でも
  既存内容が読めない入力は同一境界で止める（置換
  内容自体の検証は従来どおり `TH073`、正常置換は
  従来どおり反映）。
- 未実体化の lazy 入力は `gasp` を実体化せず生
  バイト列だけを見る。生判定は fontTools の展開規則
  （version 0/1、numRanges 件の対がちょうど続く形）を
  鏡写しにし、ヘッダ切断、version 不正、numRanges と
  長さの不一致（切断・余分バイト）、重複
  rangeMaxPPEM を止める。DefaultTable の生バイト列
  保持形も同じ生判定に通す（`gasp` クラスへ data
  属性を置いた形は生保持にならないため実体化形として
  判定する。data の無い DefaultTable は保持実体が
  無いため止める）。
- 判定は全入口で kern 判定の後に行い、既存構造診断
  （metrics 余分項目等）が先に立つ優先順は変えない。
  `make_plan` 後に壊された形や `make_plan` を経ない
  直接 `apply_modify` でも部分変更前に止める。
  rangeMaxPPEM の並び順、behavior の予約ビット、
  version と behavior ビットの不整合、rangeMaxPPEM 0、
  空の範囲列、実体化形の version 欠落・numRanges
  冗長欄、`extract_outline`・`cap_height_ref` の
  対象限定受理は維持する。
- 正常入力バイトは不変である（合成正常入力の
  `modify_source` 出力ハッシュ `673015a6643118e7…`、
  DejaVuSans Modify Align の出力ハッシュ
  `a44655de8212…` は compiler83〜96 と一致）。
  システムフォント1,849ファイル（TTC 4件は読込対象外、
  残り1,845件中 `gasp` 持ち1,691件は全件 version
  0/1・長さ整合・重複なし）を lazy で本判定に通し、
  誤拒否0件だった（判定で `gasp` は実体化しない）。
- 旧期待追随は無い（既存テストに `gasp` 構造不正の
  受理期待は無かった。期待緩和ではない）。

## テスト

- 新規 `modify/test_compiler97_residual_a.py` 123/123
  PASS（分母は本スイート123件のみ）。実体化済み不正
  17形×直接3入口 `TH070`、apply_modify 拒否時の
  テーブル集合・グリフ順・範囲不変、reader 残存形、
  generate/program 同一境界3形×2入口、gasp=replace
  でも既存不正は `TH070`、生不正8形の open_input・
  modify_file 出力なし、正常9形×直接3入口（予約
  ビット・並び順逆・空・version 欠落・numRanges
  冗長欄含む）、gasp=replace 正常置換、生正常7形の
  open_input 受理・未実体化、modify_file バイト保持・
  並び順逆の範囲保持、lazy 未実体化、stub 4件、
  extract/cap 既存受理、metrics 診断優先、実フォント
  5件（DejaVuSans・LiberationSerif・DejaVuSansMono・
  NotoMono・Sazanami、全件 `gasp` 持ち）の本判定・
  plan_bases 受理、出力バイト不変2件を含む。
- 関連回帰は下記のとおり実行し全て PASS（分母は各
  スイート単独、合算しない）:
  `modify/test_compiler89_residual_a.py` 73/73、
  90残A 93/93、91残A 81/81、92残A 68/68、93残A
  77/77、94残A 109/109、95残A 71/71、96残A 110/110、
  97残A 123/123（本スイート）、k05_modify_api 110/110、
  test_modify 74/74、integration 23/23、integration3
  31/31、integration4 38/38、round8_fullpath 27/27、
  compiler25_dsig 37/37、compiler9_save_perf 34/34、
  compiler49_k05 26/26（18スイート全 PASS）。

## 仕様・文書（統合担当への明記）

- 仕様変更履歴97に、`gasp` テーブルの構造不正
  （実体化済み rangeMaxPPEM / rangeGaspBehavior の
  uint16 範囲外・bool/float/文字列、gaspRange の
  欠落・None・list、version が 0/1 でない形、テーブル
  None・DefaultTable の data 欠落/型不正、生 `gasp`
  のヘッダ切断・version 不正・numRanges と長さの
  不一致・重複 rangeMaxPPEM）が全入口
  （open_input・plan_bases・make_plan・apply_modify、
  generate_payload・program_from_source）で既存
  コード `TH070`（新規診断なし）になることを明記
  すること。rangeMaxPPEM の並び順、behavior の予約
  ビット、version と behavior の不整合、
  rangeMaxPPEM 0、空の範囲列、実体化形の version
  欠落・numRanges 冗長欄、lazy 未実体化・
  extract_outline・cap_height_ref の既存受理、既存
  構造診断の優先、gasp=replace でも既存の読めない
  内容は同一境界で止まること、正常入力バイト不変も
  併記すること。
- 旧期待追随が無いことも併記すること。

## 変更ファイル

- `modify/modify_proto.py`
- `modify/generate.py`・`modify/source.py`
  （入口への判定追加のみ。判定は `modify_proto`
  側で共通）
- `modify/test_compiler97_residual_a.py`（新規）
- `reports/compiler97-residual-a.md`（本報告）

## 残FAIL

- 再導出名と一致する内部名の形式3.0への変更形
  （正規の形式3.0と区別できず名前も保持される既存
  受理）、宣言を消し切った WOFF 由来形・
  `sfntVersion` を対応値へ書き換えた形、生 `post` の
  欄・内容そのものが落ちた構築形、予約フラグ
  ビット・scale 0・特異な2x2・OVERLAP 両立て等の
  意味が定まる保持形、パディング配分の範囲内で
  境界をずらした形、区間が偶然有効な別グリフとして
  読める形、`name`/`OS/2` 等の他保持テーブル内容の
  構造不正（生形式の切断・宣言不一致のバイト保持、
  実体化形の欄範囲外・型不正）、`hhea` 他欄の
  実体化形不正、必須テーブル内容の構造不正全般の
  残り、後方ジャンプ越し保持状態、上界証明不能な
  動的添字/点番号、非単点 FDEF ID、CVT 規範の
  本文明記、注釈なし素通り（意図的維持）、
  UNINTEGRATED 3件。
- GA・凍結・完了宣言なし。rc64凍結版は不変。
