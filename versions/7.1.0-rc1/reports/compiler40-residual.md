# コンパイラ第三十八弾 系統A 報告（2026-12-20）

K05残FAIL縮小。残FAIL「動的点番号 Zone 0 計上」の調査で
見つかった、定数点番号でも Zone 0 計上・出力が欠けている
安全側でない既存受理を主対象として是正した。GA・凍結・
完了宣言ではない。UNINTEGRATED 3件ほか既知残FAILは
未解消（FAIL表示を維持）。rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を照合した。`ga-lean/` と生成表には触れていない
（仕様編集に伴い生成表は stale で、再生成・sync は統合側）。
ZIP・push・統合回帰・STATUS/README/朝統合報告の更新は
統合側に残す。

## 仕様規定と再現（実測）

- 仕様5.2節3項は Zone 0 直接参照（ZP0: MDAP/MIAP/
  DELTAP1..3 の pt_i/FLIPPT/FLIPRGON/FLIPRGOFF/UTP/
  ALIGNPTS 第1ポップ/MD 第2ポップ/ISECT 線分B端点、ZP1:
  MDRP/MIRP/MSIRP/ALIGNRP/ALIGNPTS 第2ポップ/MD 第1
  ポップ/SPVTL・SFVTL・SDPVTL 第2ポップ/ISECT 線分A端点、
  ZP2: SHP/SHPIX/IP/GC/SCFS/SPVTL・SFVTL・SDPVTL 第1
  ポップ/ISECT 移動点）と RP0/RP1/RP2 間接参照
  （MDRP/MIRP/MSIRP/ALIGNRP の RP0 を ZP0 で、SHP[1]/
  SHC[1]/SHZ[1]/IP の RP1 を ZP0 で、SHP[0]/SHC[0]/
  SHZ[0]/IP の RP2 を ZP1 で）の AsmZone0 算入を規定し、
  5.2節2項は SRP0/1/2 代入と MDAP/MIAP（RP0=RP1=点）・
  MDRP/MIRP/MSIRP（RP1=旧RP0、RP2=点、MDRP/MIRP bit4・
  MSIRP[1] で RP0=点）の RP 更新を規定する。3.2.2節・
  5.2節は maxTwilightPoints への出力と 65,535 超過の
  TH109 を、5.7.8節は Modify で生成要求量と既存値の
  大きい方を書くことを規定する。
- 是正前の実測（Standalone、定数点5）:
  - GC/SCFS/FLIPRGON/ALIGNPTS/MD/DELTAP1/SPVTL/ISECT の
    Zone 0 参照は twilight 計上 0。
  - ALIGNRP（ZP1）・FLIPPT（ZP0）はループ点群が一律
    ZP2 扱いで、正しいゾーンを 0 にしても計上 0、逆に
    SZP2=0 では過剰計上していた。
  - RP 間接参照（SRP1=5 後の SHP[1] ZP0=0 等）は全て
    計上 0。RP 自体を解析状態に持っていなかった。
  - 計上できていた SHP 点5（計上6）でも Standalone の
    maxp.maxTwilightPoints は 0（fullfont が硬直）。
  - Modify は解析値が Payload へ伝播せず、GC 点100でも
    既存値 16（DejaVuSans）のままだった。
  Zone 0 点が確保されず実行時に範囲外アクセスになる
  安全側でない既存受理だった。動的点番号自体は仕様
  7.2節9項の未定義動作範囲で、今回も計上できないまま
  残FAILとして残す。

## 是正内容

- `kit/patched/fullpath.py`:
  - `_asm_analyze` へ仕様表どおりの直接参照表
    （GC/SCFS/FLIPRGON/FLIPRGOFF/ALIGNPTS/MD/SPVTL/
    SFVTL/SDPVTL/ISECT を追加）、DELTAP の pt_i
    （ポップ順 pt,arg,…）計上、ループ点群のゾーン是正
    （ALIGNRP=ZP1、FLIPPT=ZP0、他は ZP2）を入れた。
    DELTAC の CVT 番号と SHC/SHZ の輪郭/ゾーン番号は
    点として計上しない。
  - RP0/RP1/RP2 を解析状態へ追加した。ブロック内更新
    （SRP 代入、MDAP/MIAP、MDRP/MIRP/MSIRP のフラグ条件
    付き RP0、未知フラグは両結果の合流）、IF 両枝合流、
    ブロック間持ち越し、関数要約（compiler34）の成分
    追加まで配線した。入口 RP は Phase 1/2 幾何が
    MDAP/MDRP/MIRP で設定し得るため仮定せず未知とし、
    RestoreDefaultGS 後は SRP0/1/2=0 で証明する
    （直接 asm 関数呼出の出口復元含む）。Shift は仕様
    どおり RP 不変。未知 RP の間接参照は動的点番号と
    して計上できない（残FAIL）。
  - 命令フラグ（SHP[0/1]・SHC/SHZ・MDRP/MIRP bit4・
    MSIRP[1] 等）をソース asm の `[flag]` と BYTE 復号の
    双方から解析へ渡す。フラグ未知の SHP/SHC/SHZ は
    両間接参照を計上する（過剰計上は安全側）。
  - Standalone 合成へ解析 twilight 値を渡す。
- `kit/patched/fullfont.py`: `max_twilight` 引数を追加し
  maxp.maxTwilightPoints へ書く（従来 0 硬直）。maxZones
  は 2 のまま（要求 0 の仕様式 1 に対する安全側過剰で、
  分類不変バイトを変えないため残す）。
- `modify/generate.py`: `Program.max_twilight`（既定 0）
  を追加し、検証（0..65535 の整数、bool 不可、TH073）と
  追加属性検査へ配線、Payload.max_twilight へ渡す。
  直接 API の raw は出力指定そのものなので既定 0 のまま、
  明示指定時のみ反映する（compiler38/39 の raw 裁定と
  同形）。
- `modify/source.py`: ソース経路が fullpath 解析値
  `resource['twilight']` を Program.max_twilight へ入れる。
  適用段は従来どおり既存値との大きい方を書く。
- 分類変化は、要求量が 65,535 を超える形が TH109 になる
  ことのみ（点 65,534 は要求 65,535 で受理、点 65,535 は
  要求 65,536 で TH109 をテストで固定）。誤拒否は増えて
  いない。入口状態は仮定していない。

## 生成バイト

- 変化は Zone 0 要求が正になる形の maxp.
  maxTwilightPoints（とチェックサム）のみ。命令列は
  不変。例: Standalone SHP 点5は計上6が maxp 0→6、
  Modify GC 点100は maxTwilightPoints 16→101、要求6の
  Modify は既存16を保持して不変。
- 分類不変形はハッシュ一致: Standalone 単独SHP1
  `a3b67c187929913b`、Alignのみ `9d2643200f39f2b7`、
  ZP=1 の GC `51dd492be1a4b661`、Modify既定SHP1出力
  `53c105f0ba31503a`。
- compiler35 の ZP2_0_point5 ピンは twilight 要求6が
  maxp へ出る是正そのもので変わり、理由コメント付きで
  `11109fb6518a2034` へ追随した（旧 `e15822ebd9e7ad8c`
  は maxp が 0 のままだった）。

## テスト

- 新規 `modify/test_compiler40_k05.py` 67/67 PASS
  （分母は本スイート67件のみ）。直接参照27形・非計上
  5形・RP間接16形・ブロック跨ぎ/呼出出口復元・prep/
  到達可能関数/Dead関数・TH109境界・Modify伝播・直接
  API検証・分類不変ハッシュ4件を含む。残FAIL形
  （動的点番号、片枝のみ SRP の合流）も固定した。
- 旧期待追随（理由コメント付き）:
  `test_compiler35_k05.py` の ZP2_0_point5 ハッシュ
  1件のみ。
- 関連回帰を逐次実行し全て exit 0（分母は各スイート
  単独、合算しない）: compiler40 67/67、39 33/33、
  38 46/46、37 56/56、36 44/44、35 52/52、34 44/44、
  33 56/56、32 56/56、31 65/65、30 52/52、29 60/60、
  28 42/42、k05_modify_api 110/110、k05_modify_types
  49/49、k06_when_modify 33/33、k06_modify 56/56、
  round11 45/45、round12 45/45、integration 23/23、
  integration2 39/39、integration3 31/31、
  integration4 38/38、integration5 75/75、
  d03_shadow_modify 78/78、round4_glyph_instr_splice
  31/31、storage_plan 39/39、gs_errata fails=0、
  test_modify 74/74、test_stackpeak 55/55、
  round8_fullpath_modify_entry 27/27、
  compiler8_unintegrated 31/31、phase_test・
  kit test_k06_when/test_k06_stab/test_k05_typecheck・
  test_unintegrated（kit/patched 内で実行）は exit 0
  （UNINTEGRATED 3件の FAIL 表示は維持）。
  受け入れは PASS 31 / FAIL 0 / 全31件（分母は31件
  のみ、他スイートと合算しない。kit/results は更新済み）。

## 仕様・文書

- 仕様は変更履歴39追記のみ、条項新設なし、MUST行
  300・出現423不変を実測。編集後仕様SHA-256
  `68748cba5cb08a9319939d918de45d3744ad96948f902f8b7b987041d336247d`。
  系統Bの生成表は旧仕様ハッシュで生成されているため、
  統合時に再生成・sync が必要である。
- `modify/modify-profile.md` の compiler39 文の後に
  compiler40 追随文を追加。

## 変更ファイル

- `kit/patched/fullpath.py`
- `kit/patched/fullfont.py`
- `modify/generate.py`
- `modify/source.py`
- `modify/test_compiler40_k05.py`（新規）
- `modify/test_compiler35_k05.py`（旧期待追随1件）
- `spec/truesharp-spec-7.1.0-rc1-draft.md`（変更履歴39）
- `modify/modify-profile.md`（追随文）
- `reports/compiler40-residual.md`（本報告）
- `kit/results/acceptance.{json,md}`（受け入れ実行で更新）

## 残FAIL

- 入口に依存する単独raw（tsc入口未知）、入口未証明
  経路（保持prep上のglyph等）の単独ブロック、
  SROUND下/同点ODD・EVEN、ROUND/NROUND由来個数、
  非exact MUL/DIV、証明不能推移呼出may合流、
  到達不能入れ子ブロック入口証明、動的点番号と証明
  できないRP間接参照（入口RP・片枝のみSRPの合流等）の
  Zone0計上、tz_*最終値、注釈なし素通り（後方互換の
  ため意図的維持、strict_typesあり）、型証明不能WS[]、
  保持上限超過。maxZones が要求0でも2である点は仕様式
  に対する安全側過剰として残る。
- UNINTEGRATED 3件はFAIL維持。GA・凍結・完了宣言
  なし。rc64凍結版は不変。
