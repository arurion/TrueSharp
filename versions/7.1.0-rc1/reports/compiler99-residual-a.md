# コンパイラ compiler99 系統A 報告（2026-12-23）

残FAIL「必須テーブル内容の構造不正全般の残り」のうち
`OS/2` を是正した。版数ごとの宣言長は version 0 が
78B、1 が86B、2〜4 が96B、5 が100B である
（compiler98 報告の「version 1 で宣言長78Bに対し
86B」は誤りで、86B は ulCodePageRange 2欄を含む
正規長である。システムフォントの version 1・86B
11件も正規形）。`OS/2` は未判定で、生形式の空・
version 欄切断・既知版の宣言長未満は `open_input` を
受理し `modify_file` でバイト保持されたまま出力され、
再読込では未捕捉 `struct.error` となっていた。
実体化済み形の欄・panose・achVendID・optical size の
不正も全入口を素通りし保存時に未捕捉例外・黙った
正規化となった。`_check_os2_table` を新設し、全入口
（`open_input`・`plan_bases`・`make_plan`・
`apply_modify`、`modify_file` は `open_input` 経由、
`generate_payload`・`program_from_source`）で name
判定の後に既存コード `TH070`（新規診断なし）で
部分変更前に止める。正常入力バイトは不変、誤拒否は
追加していない。GA・凍結・完了宣言ではない。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示を
維持）。仕様変更履歴99・統合回帰・ZIP・pushは統合
担当が直列実施する。仕様・STATUS・統合報告・kit系・
ga-leanには触れていない。serif系TH067緩和はユーザー
裁定が必要なため触れていない。受け入れ31件は分母
分離のため統合報告側で単独実行する。

## 候補比較と選定理由

- `OS/2` は版数ごとの宣言長が固定で自己完結して
  判定でき、生形式の切断は再読込で未捕捉例外、
  実体化形は保存時に未捕捉例外・黙った正規化
  （bool→version 1／欄値1、achVendID の切り捨て・
  ゼロ埋め、optical size の丸め）になる形が実測で
  確認できたため、閉じられる範囲として選んだ。
  version 1・86B の実フォント11件は正規長であり、
  宣言長で閉じても壊れないことも実測で確認した。
- 未知版（6以上）の生形式は、将来版の欄構成を
  現行の意味論で閉じるとバイト保持出力を壊し得る
  ため既存受理を維持し残FAILとした（実体化形は
  保存自体が未捕捉例外となるため止める。name の
  format 1 生保持／実体化拒否と同形）。
- 宣言長を超える末尾バイト、版数より新しい欄の
  属性が残る実体化形（version が形式を決める）、
  予約ビット・欄幅に収まる仕様範囲外の値、
  `OS/2` 自体の欠落（必須テーブルではない）は
  内容が定まる保持形のため既存受理を維持した。
- `hhea` 他欄の実体化形不正等は残FAILとして維持
  した。

## 実測（是正前）

- 3グリフ合成フォント（version 4・96B）で生 `OS/2`
  を差し替えた形では、空・2B・67B/68B/78B/86B/95B
  切断、version 1・78B、version 0・68B、version 5・
  96B はいずれも `open_input` を受理し、
  `modify_file` でバイト保持されたまま出力された。
  出力の再読込では未捕捉 `struct.error`
  （unpack requires a buffer of …）となった。
  version 0・78B、1・86B、5・100B、末尾バイト付き、
  未知版 9 の生形式はバイト保持で内容が定まる形
  だった。
- 全テーブル実体化した構築形では、version の
  9/6/-1・bool（version 1 へ化けた）・float・文字列・
  欠落、version 5 で optical size 欠落、
  usWeightClass の70000・bool（1へ化けた）・float、
  xAvgCharWidth の±40000、ulUnicodeRange1 の
  2^32・-1、fsSelection 70000、sTypoAscender の
  文字列・欠落、ulCodePageRange1 2^32、sxHeight
  40000、usDefaultChar 70000、achVendID の3文字
  （ゼロ埋め）・5文字（切り捨て）・int・非ASCII・
  欠落、panose の None・バイト列・欠落・欄300・
  bool・欄欠落、optical size の6.03（6.05へ丸め）・
  4000・文字列・bool（1.0へ化けた）・-1、テーブル
  None が `make_plan` 等の全入口を受理し、保存時に
  未捕捉例外（struct.error・TTLibError・
  AttributeError・TypeError・KeyError・
  UnicodeEncodeError）か黙った正規化となった。
  achVendID の4バイト列・bytearray・NUL入り4文字、
  optical size の整数・逆転した上下、version 0/1 で
  新欄属性が残る形、`OS/2` 無しは出力が定まる形
  だった。

## 是正内容

- `modify/modify_proto.py` に `_check_os2_table` を
  新設した。実体化済み形では、version が0〜5の整数
  （bool 除く）であること、版数に応じた各欄
  （int16欄・uint16欄・uint32欄、version 1以上の
  ulCodePageRange 2欄、version 2以上の sxHeight・
  sCapHeight・usDefaultChar・usBreakChar・
  usMaxContext）が存在し欄幅に収まる整数（bool
  除く）であること、version 5 の optical size 2欄が
  存在し20分の1刻みの uint16 で表せる数値（bool・
  NaN・inf 除く）であること、panose の10欄が存在し
  uint8 に収まる整数（bool 除く）であること、
  achVendID が4文字の ASCII 文字列か4バイト列で
  あることを要求する。欠けた欄は一意に定まらず、
  落とせば OS/2 実体が消えるため既存 `TH070` とする。
- 未実体化の lazy 入力は `OS/2` を実体化せず生
  バイト列だけを見る。生判定は fontTools の展開規則
  （版数ごとの宣言長78/86/96/100B）を鏡写しにし、
  version 欄切断と既知版の宣言長未満を止める。
  DefaultTable の生バイト列保持形も同じ生判定に
  通す（`OS/2` クラスへ data 属性を置いた形は生
  保持にならないため実体化形として判定する。data の
  無い DefaultTable は保持実体が無いため止める）。
- 判定は全入口で name 判定の後に行い、既存構造診断
  （metrics 余分項目等）が先に立つ優先順は変えない。
  `make_plan` 後に壊された形や `make_plan` を経ない
  直接 `apply_modify` でも部分変更前に止める。
  `OS/2` 無し、宣言長を超える末尾バイト、未知版の
  生バイト保持、版数より新しい欄の属性残存、予約
  ビット・欄幅内の仕様範囲外値、achVendID の
  4バイト列・bytearray・NUL入り4文字、optical size
  の整数・逆転、`extract_outline`・`cap_height_ref`
  の対象限定受理は維持する。実体化前に fontTools が
  落とした末尾バイトは実体化形と区別できないため
  残FAILとする。
- 正常入力バイトは不変である（合成正常入力の
  `modify_source` 出力ハッシュ `673015a6643118e7…`、
  DejaVuSans Modify Align の出力ハッシュ
  `a44655de8212…` は compiler83〜98 と一致）。
  システムフォント1,849ファイル（TTC 4件は読込対象外、
  残り1,845件は全件 `OS/2` 持ちで version 1・86B が
  11件、version 3・96B が13件、version 4・96B が
  1,821件と全件厳密長）を lazy で本判定に通し、
  誤拒否0件だった（判定で `OS/2` は実体化しない）。
- 旧期待追随は無い（既存テストに `OS/2` 構造不正の
  受理期待は無かった。期待緩和ではない）。

## テスト

- 新規 `modify/test_compiler99_residual_a.py` 206/206
  PASS（分母は本スイート206件のみ）。実体化済み不正
  39形×直接3入口 `TH070`、apply_modify 拒否時の
  テーブル集合・グリフ順・欄不変、reader 残存形、
  generate/program 同一境界3形×2入口、生不正8形の
  open_input・modify_file 出力なし、正常14形×直接
  3入口（OS/2 無し・version 0〜5・achVendID 各形・
  予約ビット・境界値含む）、生正常9形の open_input
  受理・未実体化、modify_file バイト保持3形
  （version 1・末尾バイト・未知版）、lazy 未実体化、
  stub 5件、extract/cap 既存受理、metrics 診断優先、
  実フォント5件（DejaVuSans・LiberationSerif・
  DejaVuSansMono・NotoMono・Sazanami、全件 `OS/2`
  持ち）の本判定・plan_bases 受理、出力バイト不変
  2件を含む。
- 関連回帰は下記のとおり実行し全て PASS（分母は各
  スイート単独、合算しない）:
  `modify/test_compiler89_residual_a.py` 73/73、
  90残A 93/93、91残A 81/81、92残A 68/68、93残A
  77/77、94残A 109/109、95残A 71/71、96残A 110/110、
  97残A 123/123、98残A 153/153、99残A 206/206
  （本スイート）、k05_modify_api 110/110、
  test_modify 74/74、integration 23/23、
  integration3 31/31、integration4 38/38、
  round8_fullpath 27/27、compiler25_dsig 37/37、
  compiler9_save_perf 34/34、compiler49_k05 26/26
  （20スイート全 exit 0）。

## 仕様・文書（統合担当への明記）

- 仕様変更履歴99に、`OS/2` テーブルの構造不正
  （実体化済み version の欠落・未知版・bool/float/
  文字列、各欄の欄幅範囲外・bool/float/文字列・
  欠落、version 5 optical size の欠落・bool・
  NaN/inf・20分の1刻み外、panose の欠落・型不正・
  欄の uint8 範囲外等、achVendID の欠落・型不正・
  4文字/4バイトでない形・非ASCII、テーブル None・
  DefaultTable の data 欠落/型不正、生 `OS/2` の
  version 欄切断・既知版宣言長未満）が全入口
  （open_input・plan_bases・make_plan・apply_modify、
  generate_payload・program_from_source）で既存
  コード `TH070`（新規診断なし）になることを明記
  すること。版数ごとの宣言長は version 0 が78B、
  1 が86B、2〜4 が96B、5 が100B であり、version 1・
  86B は正規長であることも併記すること（compiler98
  報告の宣言長78Bの記述は誤り）。`OS/2` 無し、末尾
  バイト、未知版の生バイト保持、版数より新しい欄の
  属性残存、予約ビット・欄幅内の仕様範囲外値、
  achVendID の4バイト列・NUL入り4文字、optical size
  の整数・逆転、lazy 未実体化・extract_outline・
  cap_height_ref の既存受理、既存構造診断の優先、
  正常入力バイト不変も併記すること。
- 旧期待追随が無いことも併記すること。

## 変更ファイル

- `modify/modify_proto.py`
- `modify/generate.py`・`modify/source.py`
  （入口への判定追加のみ。判定は `modify_proto`
  側で共通）
- `modify/test_compiler99_residual_a.py`（新規）
- `reports/compiler99-residual-a.md`（本報告）

## 残FAIL

- 未知版（6以上）`OS/2` の生バイト保持（将来版の
  欄構成）、実体化前に落ちた末尾バイトのように
  実体化形と区別できない形、`hhea` 他欄の実体化形
  不正、必須テーブル内容の構造不正全般の残り、
  実体化前に落ちた format 1 langTag のように
  実体化形と区別できない形、再導出名と一致する
  内部名の形式3.0への変更形（正規の形式3.0と
  区別できず名前も保持される既存受理）、宣言を
  消し切った WOFF 由来形・`sfntVersion` を対応値へ
  書き換えた形、生 `post` の欄・内容そのものが
  落ちた構築形、予約フラグビット・scale 0・特異な
  2x2・OVERLAP 両立て等の意味が定まる保持形、
  パディング配分の範囲内で境界をずらした形、区間が
  偶然有効な別グリフとして読める形、後方ジャンプ
  越し保持状態、上界証明不能な動的添字/点番号、
  非単点 FDEF ID、CVT 規範の本文明記、注釈なし
  素通り（意図的維持）、UNINTEGRATED 3件。
- GA・凍結・完了宣言なし。rc64凍結版は不変。
