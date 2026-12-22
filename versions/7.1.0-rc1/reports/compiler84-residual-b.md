# コンパイラ第八十二弾（compiler84）系統B 報告（2026-12-23）

残FAIL修正。候補は compiler83 統合報告の残FAIL
「保持命令列側の輪郭番号の無検査」だった。実測では
安全側でない既存受理であることを確認したが、保持
命令列は fullpath を通らず走査は系統Aの
`modify/modify_proto.py` 側にあるため、本系統の編集
範囲（fullpath/生成系、`modify_proto.py` 不可触）では
是正できない。そこで同じ fullpath/生成系残FAIL
（入口スタック・入口 loop/深度に依存する raw）から
「DEPTH の入口深度依存」を選定して是正した。選定理由
は、生成側の区間証明（輪郭・点・ゾーン・CVT・RP・
個数・添字）が入口深度0という未証明前提に依存して
おり、1件の是正で全下流の証明が健全になるためで
ある。GA・凍結・完了宣言ではない。UNINTEGRATED 3件
ほか既知残FAILは未解消（FAIL表示を維持）。
`modify/modify_proto.py`（系統A）・仕様本文・
`STATUS.md`・`ga-lean/`・統合報告・ZIP・push には
触れていない（仕様変更履歴84は統合担当に残す。境界は
下記「変更履歴84に載せるべき境界」）。serif系TH067
緩和はユーザー裁定が必要なため触れていない。受け入れ
31件は触れていないため報告しない（分母分離）。

## 発見（是正前の実測）

- 候補の保持命令列側の輪郭番号: 保持 prep の
  `SHC` 輪郭 0/1/100（prep keep/glyph replace）、保持
  される非対象グリフの `SHC` 輪郭100（glyph replace）、
  保持 fpgm の FDEF 内 `SHC` 輪郭100（fpgm keep）が
  いずれも診断なく受理・出力されていた。生成側の
  `SHC` 輪郭1/100/-1 は compiler80 のとおり `TH108`
  で、この境界は維持した。保持側の是正は系統Aの
  保持コード走査（`modify_proto.py`）に属するため
  本弾では触れず、残FAILとして残す。
- DEPTH は物理スタック深度を読むが、fullpath の asm
  解析は文脈によらず追跡深度を正確値としていた。
  fn 入口では呼出側の式オペランドがフレーム下に残る。
  式呼出 `var x = 1 + 2 + f();`（呼出時深度2）の fn 内
  で次が全て診断なく受理・出力されていた:
  `DEPTH; SHC[0]`（実行時輪郭2を1輪郭グリフへ出力）、
  `DEPTH; MDAP[0]`（点2）、`DEPTH; SZP1[]`／
  `DEPTH; SHZ[0]`（ゾーン2）、`DEPTH; RCVT[]`
  （CVT 2、確保は1件分）、`DEPTH; SRP2[]` 後 `SHP[0]`、
  `PUSH 9; DEPTH; SLOOP` 後1点 `SHP[1]`（実行時個数3）、
  DELTAP 個数 `DEPTH-1`、`DEPTH` 添字の
  `CINDEX`／`MINDEX`、`MIN(DEPTH,1)` 輪郭、BYTE 形
  `DEPTH;SHC`、IF 片枝のみ CLEAR 後の `DEPTH;SHC`、
  第1ブロック `DEPTH;SRP2`・第2ブロック `SHP[0]`、
  fn 内 while/if・入れ子呼出経由の `DEPTH;SHC`。
- Modify keep-append でも、保持グリフ／保持 prep が
  残余3を残す入力で生成側 `DEPTH; SHC[0]`／
  `DEPTH; SZP1[]` が受理されていた（GS_INIT は GS を
  戻すがスタックは消さないため、実行時 DEPTH=3）。
- 入口深度を証明できる文脈（Standalone prep/グリフ、
  Modify replace prep/グリフ）の DEPTH 正確値、
  `MIN(DEPTH,0)`・`DEPTH>=0` のような区間証明できる
  使用、CLEAR 後の DEPTH は従来どおり正しく受理され
  ており、この境界は維持した。

## 是正内容

- 入口スタック深度の証明可否を文脈別に分けた
  （`kit/patched/fullpath.py` の `depth_exact`、
  Modify の成分モードからの導出は入口 GS 証明と同所の
  `modify/source.py` `_entry_states` に `depth` を追加。
  `modify_proto.py` には触れていない）。Standalone
  prep/グリフと Modify replace prep/グリフは VM 初期の
  空スタックから始まるため正確値、fn 入口（呼出側
  オペランドが残る）と Modify keep-append prep/グリフ
  （保持部残余が未証明）では DEPTH を区間
  [追跡深度, 未証明] とする（raw 列の compiler43
  下界と同一規則。下界が追跡深度なのは未証明残余が
  非負のため）。
- 下流は既存の区間証明がそのまま効く。証明できない
  DEPTH 由来の輪郭番号は既存 `TH108`、点番号・RP は
  `TH025`、ゾーン番号は `TH109`、CVT 添字は `TH105`、
  loop/デルタ個数・CINDEX/MINDEX 添字は `TH115` で
  止まる（新規診断コードなし。死関数は診断しない）。
  ブロック内で全経路 CLEAR を通過すればそのブロック
  の残りでは正確値に戻り、IF 片枝のみ CLEAR では
  戻らない。状態遷移（ブロック入口・ループ合流・
  関数要約）へも同じ証明可否を通したため、第1
  ブロックで DEPTH を SRP した後の第2ブロック参照も
  止まる。
- 旧テスト期待の破れは無かった（下記テスト節）。

## 変更履歴84に載せるべき境界

- asm の `DEPTH` の正確値は入口スタック深度を証明
  できる文脈（Standalone prep/グリフ、Modify replace
  prep/グリフ）でのみ追跡深度とし、証明できない文脈
  （fn 入口、Modify keep-append prep/グリフ）では区間
  [追跡深度, 未証明] とする。ブロック内で全経路
  `CLEAR` を通過した後はそのブロックの残りで正確値に
  戻る。証明できない DEPTH 由来の輪郭番号・点番号・
  ゾーン番号・CVT 添字・RP・loop/デルタ個数・
  CINDEX/MINDEX 添字は、区間証明できない形として
  既存診断 `TH108`／`TH025`／`TH109`／`TH105`／
  `TH115` とする（新規診断コードなし。死関数は診断
  しない）。入口深度を証明できる文脈の DEPTH、
  `MIN(DEPTH,0)` 等区間証明できる使用、正常入力の
  生成バイトは不変。呼出箇所の深度集合の証明（文呼出
  のみの fn でも現行は拒否になる安全側過剰拒否）、
  先行ブロックの CLEAR の後続ブロックへの引き継ぎ、
  保持部残余が実際に0の keep-append での正確値、
  保持命令列側の輪郭番号・twilight 頭打ち・保持側
  ゾーン番号、空・複合グリフの展開後点数、区間証明
  できないが実行時は範囲内の形の過剰拒否は残FAIL
  として維持する。

## 生成バイト

- 変化は、入口深度を証明できない文脈で DEPTH の
  正確値に依存していた従来の「診断なく受理」から
  既存診断による拒否への変更のみである。
- 正常入力はバイト不変である。是正前後で実測
  ハッシュ一致: glyph `DEPTH;SHC` `29626ad42ba2f6b6`、
  glyph PUSH 後 `DEPTH` 個数1 `54a8bcd2652e1ffd`、
  prep `DEPTH;SZP1` `e65458a3390c3038`、fn
  `MIN(DEPTH,0)` 輪郭0 `e410591a4d41bf3f`、fn
  `DEPTH>=0` 個数1 `f1cc5cf8b8f7f31d`、fn CLEAR 後
  `DEPTH;SHC` `b82e5249674752dc`、fn IF 両枝 CLEAR 後
  `b49cfa67631a7153`、glyph while 内 `DEPTH;SHC`
  `4101dde2e8cbbff0`、Modify glyph replace/prep
  replace `DEPTH;SHC` `6023f57d854091c2`、Modify prep
  replace `DEPTH;SZP1` `7bd4a77ed17c77ea`、Alignのみ
  `9d2643200f39f2b7`。新規テストで固定した。

## テスト

- 新規 `modify/test_compiler84_k05b.py` 36/36 PASS
  （分母は本スイート36件のみ）。fn 入口深度不明の
  DEPTH 使用13件（輪郭・点・ゾーン2件・CVT・RP・
  loop/デルタ個数・CINDEX/MINDEX・MIN(DEPTH,1)・
  BYTE・IF 片枝 CLEAR）、文脈6件（文呼出のみ・入れ子
  呼出・while・if・ブロック跨ぎ SRP・先行 CLEAR
  ブロック）、正常形ハッシュ11件（区間証明できる
  使用・CLEAR 後・入口深度証明あり・死関数）、
  Modify 実経路6件（保持残余3の keep-append 2件、
  残余未証明の keep-append 2件、replace ハッシュ
  2件）を含む。
- 関連回帰は `modify/test_compiler*_k05.py` と
  `modify/test_compiler*_k05b.py` の67スイート
  （系統Aの k05a 系と本弾新規を除く）を実行し、
  全て exit 0（旧期待の破れなし）。追加18スイートも
  全て exit 0: k05_modify_api、k05_modify_types、
  test_modify、integration、integration2、
  integration3、integration4、integration5、
  gs_errata、compiler2_replace、round5_zero_contour、
  kit/patched/test_fullpath3（UNINTEGRATED の FAIL
  表示は維持）、kit/patched/test_k05_typecheck
  （UNINTEGRATED 表示維持）、test_compiler4、
  test_compiler5_refs、test_compiler60_beta、
  test_compiler61_license、test_cli。

## 変更ファイル

- `kit/patched/fullpath.py`
- `modify/source.py`（`_entry_states` へ入口深度証明
  `depth` を追加する小変更のみ）
- `modify/test_compiler84_k05b.py`（新規）
- `reports/compiler84-residual-b.md`（本報告）

## 残FAIL

- 保持命令列側の輪郭番号（保持 prep/非対象グリフ/
  保持 fpgm FDEF 内の `SHC` 輪郭100等が診断なく受理
  される実測あり）は系統Aの保持コード走査の範囲で
  本弾では未是正。twilight 頭打ち・保持側ゾーン番号
  も同様。
- 呼出箇所の深度集合を証明して fn 内 DEPTH 正確値を
  通す形は未実施で、文呼出のみ（実行時深度0）の fn
  でも `DEPTH;SHC` は `TH108` になる（安全側過剰
  拒否）。先行ブロックの CLEAR を後続ブロックへ
  引き継ぐ形、保持部残余が実際に0の keep-append で
  DEPTH 正確値を通す形も未実施で、同様に過剰拒否に
  なる。区間証明できないが実行時は範囲内の形
  （`MIN(DEPTH,1)` が実行時0の場合等）も受理されない。
- 空・複合グリフの展開後点数はこの段で確定せず、
  ゾーン1の点参照は証明不能として扱う（実際は
  `TH069`／`TH071` が先に立つ）、直接 Payload の
  点番号（呼出側申告の範囲）。
- Phase 1/2 幾何が Phase 3 前に RP を上書きする形の
  モデル化、証明済み入口 RP の正確な値、証明できない
  prep/fn 入口、状態追跡が未知へ落ちる遷移越しの
  入口値、後方ジャンプ・呼出・再定義 opcode 越しの
  状態、twilight／ゾーン番号／輪郭番号／点番号規範の
  本文明記（本弾の DEPTH 境界も本文未明記で、統合側
  の仕様追随が要る）。
- 必須テーブル内容の構造不正全般、注釈なし素通り
  （後方互換のため意図的維持、strict_types あり）、
  型証明不能 WS[]、tz_* 最終値、保持上限超過、
  stackpeak の推定範囲、maxZones 要求0でも2
  （Standalone）と maxFunctionDefs 下限80の安全側過剰
  等、compiler83 残FAILのうち本弾で触れていないもの
  全般。
- UNINTEGRATED 3件は FAIL 維持。GA・凍結・完了宣言
  なし。rc64 凍結版は不変。

## 疑い直す条件

- 呼出箇所ごとの深度集合（文呼出のみ・式呼出の深度
  上限）を証明して fn 内 DEPTH 正確値を通す判断が
  出た場合（現行は fn 入口を一律未証明とする）。
- 保持部残余を保持コード走査で証明して keep-append
  の DEPTH 正確値を通す判断が出た場合（現行は成分
  モードだけで決める）。
- 先行ブロックの CLEAR（全経路）を後続ブロックの
  入口深度証明へ引き継ぐ判断が出た場合（現行は
  ブロック内のみ）。
- 保持命令列側・直接 Payload 側の輪郭番号も診断へ
  寄せる判断が出た場合（現行は系統A範囲で未是正）。
- 動的添字へ生成時ガード（クランプ）を挿入する境界
  へ変える判断が出た場合（現行は診断する）。
- 死関数の asm も診断する境界へ変える判断が出た
  場合（現行は出力されないため無診断・無計上）。
