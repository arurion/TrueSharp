# コンパイラ compiler98 系統A 報告（2026-12-23）

残FAIL「`name`/`OS/2` 等の他保持テーブル内容の
構造不正」のうち `name` を是正した（`OS/2` は残FAIL
として維持）。`name` は未判定で、生形式の空・ヘッダ
切断・format 2・count 宣言過大・文字列範囲が
テーブル長を超える形・format 1 の langTag 列切断/
範囲超過は `open_input` を受理し `modify_file` で
バイト保持されたまま出力され、再読込では未捕捉
`struct.error` となるか該当レコードが黙って落ちて
いた。実体化済み形の欄・文字列・件数の不正も全入口を
素通りし保存時に未捕捉例外・黙った正規化となった。
`_check_name_table` を新設し、全入口（`open_input`・
`plan_bases`・`make_plan`・`apply_modify`、
`modify_file` は `open_input` 経由、
`generate_payload`・`program_from_source`）で gasp
判定の後に既存コード `TH070`（新規診断なし）で
部分変更前に止める。正常入力バイトは不変、誤拒否は
追加していない。GA・凍結・完了宣言ではない。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示を
維持）。仕様変更履歴98・統合回帰・ZIP・pushは統合
担当が直列実施する。仕様・STATUS・統合報告・kit系・
ga-leanには触れていない。serif系TH067緩和はユーザー
裁定が必要なため触れていない。受け入れ31件は分母
分離のため統合報告側で単独実行する。

## 候補比較と選定理由

- `name` はレコード列と文字列範囲が自己完結して
  判定でき、生形式の範囲超過は再読込でレコードが
  黙って消失し、実体化形は保存時に未捕捉例外・
  黙った正規化（bool→1、int 文字列→ゼロ列、
  format 1 名乗り→format 0）になる形が実測で
  確認できたため、閉じられる範囲として選んだ。
- `OS/2` は版数ごとの欄構成が広く、生形式では
  version 1 で宣言長78Bに対し86Bの実フォントが
  11件あり（末尾8Bは保持される形）、将来版の
  版数欄の意味論で閉じると壊し得る点も残るため、
  今回は対象外とし残FAILとして維持した。
- 重複レコード・並び順逆・`stringOffset` の隙間/
  レコード列との重なり・末尾バイトは宣言どおりに
  読め内容が定まる保持形のため既存受理を維持した。

## 実測（是正前）

- 3グリフ合成フォントで生 `name` を差し替えた形では、
  空・2B/5B切断・format 2・count 100宣言・文字列
  範囲超過（length 99、長さ0で offset 999、
  stringOffset 999）・format 1 の langTag 範囲超過/
  列切断はいずれも `open_input` を受理し、
  `modify_file` でバイト保持されたまま出力された。
  出力の再読込ではヘッダ切断が未捕捉 `struct.error`、
  範囲超過レコードは黙って読み飛ばされて消えた。
  重複レコードは2件保持、並び順逆・末尾バイト・
  stringOffset の隙間/重なり・レコード0件は内容が
  定まる形だった。
- 全テーブル実体化した構築形では、`names` の
  None・文字列・辞書・tuple、レコード None・辞書、
  platformID/platEncID/langID/nameID の uint16
  範囲外・bool/float/文字列・欠落、`string` の
  None・int（123バイトのゼロ列へ化けた）・欠落・
  符号化で表せない文字列（Mac符号化で「あ」）・
  70,000B、レコード6,000件（stringOffset 超過）、
  format 属性1/2/文字列、テーブル None、
  DefaultTable の data 欠落・文字列が `make_plan`
  等の全入口を受理し、保存時に未捕捉例外
  （AttributeError・TypeError・struct.error・
  UnicodeEncodeError）か黙った正規化となった。
  `names` 欠落は空テーブルとして、`string` の
  文字列（符号化で表せる形）・bytearray、累積
  文字列3件×30,000B（末尾が65,535を超えるのみ）は
  出力が定まる形だった。

## 是正内容

- `modify/modify_proto.py` に `_check_name_table` を
  新設した。実体化済み形では、存在する format が
  0 の整数であること（実体化済み `name` は format 0
  としてのみ保存され、format 1 の langTag は保持
  できない）、`names` がレコードのリストであること
  （欠落は compile の空テーブル化に委ねて受理）、
  レコード件数で `stringOffset` が uint16 に収まる
  こと、各レコードの platformID/platEncID/langID/
  nameID が uint16 の整数（bool 除く）であること、
  `string` がバイト列か符号化で表せる文字列で
  長さが uint16 に収まること、compile の整列と
  文字列重複除去を鏡写しにした各文字列の開始
  offset が uint16 に収まることを要求する。欠けた
  レコード・文字列は一意に定まらず、落とせば名前
  実体が消えるため既存 `TH070` とする。
- 未実体化の lazy 入力は `name` を実体化せず生
  バイト列だけを見る。生判定は fontTools の展開規則
  （format 0/1、count 件のレコード列、format 1 の
  langTag 列、各文字列範囲がテーブル内に収まる形）
  を鏡写しにし、ヘッダ切断、未知 format、レコード列/
  langTag 列の切断、文字列範囲超過を止める。
  DefaultTable の生バイト列保持形も同じ生判定に
  通す（`name` クラスへ data 属性を置いた形は生
  保持にならないため実体化形として判定する。data の
  無い DefaultTable は保持実体が無いため止める）。
- 判定は全入口で gasp 判定の後に行い、既存構造診断
  （metrics 余分項目等）が先に立つ優先順は変えない。
  `make_plan` 後に壊された形や `make_plan` を経ない
  直接 `apply_modify` でも部分変更前に止める。
  重複レコード、並び順逆、`stringOffset` の隙間/
  重なり、末尾バイト、レコード0件（stringOffset が
  範囲外でも読む文字列が無い形）、正常な format 1
  のバイト保持、実体化形の `names` 欠落・format 0
  明示・符号化で表せる文字列としての `string`、
  `extract_outline`・`cap_height_ref` の対象限定
  受理は維持する。実体化前に fontTools が落とした
  format 1 の langTag は実体化形と区別できないため
  残FAILとする。
- 正常入力バイトは不変である（合成正常入力の
  `modify_source` 出力ハッシュ `673015a6643118e7…`、
  DejaVuSans Modify Align の出力ハッシュ
  `a44655de8212…` は compiler83〜97 と一致）。
  システムフォント1,849ファイル（TTC 4件は読込対象外、
  残り1,845件は全件 `name` 持ち・format 0 で、うち
  33件に末尾1バイト）を lazy で本判定に通し、
  誤拒否0件だった（判定で `name` は実体化しない）。
- 旧期待追随は無い（既存テストに `name` 構造不正の
  受理期待は無かった。期待緩和ではない）。

## テスト

- 新規 `modify/test_compiler98_residual_a.py` 153/153
  PASS（分母は本スイート153件のみ）。実体化済み不正
  24形×直接3入口 `TH070`、apply_modify 拒否時の
  テーブル集合・グリフ順・レコード不変、reader
  残存形、generate/program 同一境界3形×2入口、
  生不正10形の open_input・modify_file 出力なし、
  正常10形×直接3入口（重複・並び順逆・names 欠落・
  文字列 string・累積文字列含む）、生正常9形の
  open_input 受理・未実体化、modify_file バイト保持
  （format 1 の langTag 含む）・重複2件保持、lazy
  未実体化、stub 5件、境界2件（レコード5,460件・
  文字列長65,535B）、extract/cap 既存受理、metrics
  診断優先、実フォント5件（DejaVuSans・
  LiberationSerif・DejaVuSansMono・NotoMono・
  Sazanami、全件 `name` 持ち）の本判定・plan_bases
  受理、出力バイト不変2件を含む。
- 関連回帰は下記のとおり実行し全て PASS（分母は各
  スイート単独、合算しない）:
  `modify/test_compiler89_residual_a.py` 73/73、
  90残A 93/93、91残A 81/81、92残A 68/68、93残A
  77/77、94残A 109/109、95残A 71/71、96残A 110/110、
  97残A 123/123、98残A 153/153（本スイート）、
  k05_modify_api 110/110、test_modify 74/74、
  integration 23/23、integration3 31/31、
  integration4 38/38、round8_fullpath 27/27、
  compiler25_dsig 37/37、compiler9_save_perf 34/34、
  compiler49_k05 26/26（19スイート全 exit 0）。

## 仕様・文書（統合担当への明記）

- 仕様変更履歴98に、`name` テーブルの構造不正
  （実体化済み names の形不正、レコード欄の uint16
  範囲外・bool/float/文字列・欠落、string の型不正・
  符号化不可・長さ超過、件数による stringOffset
  超過、重複除去後の文字列 offset 超過、format 0
  でない名乗り、テーブル None・DefaultTable の
  data 欠落/型不正、生 `name` のヘッダ切断・未知
  format・レコード列/langTag 列切断・文字列範囲
  超過）が全入口（open_input・plan_bases・
  make_plan・apply_modify、generate_payload・
  program_from_source）で既存コード `TH070`
  （新規診断なし）になることを明記すること。重複
  レコード、並び順逆、stringOffset の隙間/重なり、
  末尾バイト、レコード0件、正常な format 1 の
  バイト保持、実体化形の names 欠落・format 0
  明示・符号化で表せる文字列 string、lazy
  未実体化・extract_outline・cap_height_ref の
  既存受理、既存構造診断の優先、正常入力バイト
  不変も併記すること。`OS/2` は残FAILとして残る
  ことも併記すること。
- 旧期待追随が無いことも併記すること。

## 変更ファイル

- `modify/modify_proto.py`
- `modify/generate.py`・`modify/source.py`
  （入口への判定追加のみ。判定は `modify_proto`
  側で共通）
- `modify/test_compiler98_residual_a.py`（新規）
- `reports/compiler98-residual-a.md`（本報告）

## 残FAIL

- `OS/2` 等の他保持テーブル内容の構造不正（生形式の
  切断・宣言不一致のバイト保持、実体化形の欄範囲外・
  型不正、version 1 で末尾8Bを持つ実フォント形・
  将来版の版数欄）、実体化前に落ちた format 1
  langTag のように実体化形と区別できない形、
  再導出名と一致する内部名の形式3.0への変更形
  （正規の形式3.0と区別できず名前も保持される既存
  受理）、宣言を消し切った WOFF 由来形・
  `sfntVersion` を対応値へ書き換えた形、生 `post` の
  欄・内容そのものが落ちた構築形、予約フラグ
  ビット・scale 0・特異な2x2・OVERLAP 両立て等の
  意味が定まる保持形、パディング配分の範囲内で
  境界をずらした形、区間が偶然有効な別グリフとして
  読める形、`hhea` 他欄の実体化形不正、必須テーブル
  内容の構造不正全般の残り、後方ジャンプ越し保持
  状態、上界証明不能な動的添字/点番号、非単点
  FDEF ID、CVT 規範の本文明記、注釈なし素通り
  （意図的維持）、UNINTEGRATED 3件。
- GA・凍結・完了宣言なし。rc64凍結版は不変。
