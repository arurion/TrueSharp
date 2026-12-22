# コンパイラ第七十九弾 系統B 報告（2026-12-22）

残FAIL修正。CVT／twilight規範の実装側の穴のうち、
ゾーン番号オペランド（`SZP0`／`SZP1`／`SZP2`／`SZPS`
がポップするゾーン番号と、`SHZ` がポップするシフト
対象ゾーン番号）の値域未証明を実測し、安全側でない
既存受理を是正した。GA・凍結・完了宣言ではない。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示を
維持）。rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
と beta1 成果物ZIP SHA-256
`db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
の不変を照合した（beta1 ZIPは上書きしていない）。
`modify/modify_proto.py` 系（系統A）・仕様本文・
`STATUS.md`・生成器・`ga-lean/`・統合報告・ZIP・push
には触れていない（仕様変更履歴は統合担当に残す）。
serif系TH067緩和はユーザー裁定が必要なため触れて
いない。受け入れ31件は触れていないため報告しない
（分母分離）。

## 発見（是正前の実測）

- ゾーンは 0（twilight）と 1（グリフ）のみで、
  `SZP*` のそれ以外の値は命令セット上エラーである。
  しかし従来は証明できないオペランドを追跡ZP
  レジスタの未知化として扱うだけで、次が全て診断
  なく受理・出力されていた: 定数 `SZP0=2`・
  `SZP1=-1`・`SZPS=2`、無界 `SZP2=MPPEM`（後続
  `SHP[1]` 点5は twilight 6点計上されるが、MPPEM>1
  ではゾーン選択自体が実行時エラーで計上では
  覆えない）、下界未証明 `SZP0=MIN(MPS,1)`、区間
  [-1,0]、`MAX(MPPEM,0)`、`MIN(MPPEM,2)`、GC／RCVT
  由来、IF合流0/2、BYTE経由。`SHZ` のシフト対象
  ゾーンも同様で、ゾーン2・-1・MPPEM・下界未証明
  形（RP証明済みでも）が受理されていた。prep・
  到達可能関数の同形、Modifyソース経路の同形
  （既存 maxTwilightPoints=16 のまま出力）も受理
  されていた。
- 区間[0,1]内と証明できるオペランドは従来から
  正しく受理されており、この境界は維持した:
  定数0/1、`MIN(MPPEM,1)`（値自体は未知で後続参照は
  未知ゾーンとして twilight 計上）、クランプ[0,1]、
  比較結果、IF合流0/1、単点区間、`SHZ` ゾーン0/1・
  `MIN(MPPEM,1)`・クランプ。死関数のasmは出力
  されないため診断されておらず、この境界も維持
  した。`SHC` の輪郭番号はゾーン番号ではないため
  本弾の対象外とし、輪郭100の既存受理は残FAIL
  として維持した。

## 是正内容

- `kit/patched/fullpath.py` の `_asm_analyze` に
  `zone_ref` を新設し、`SZP0`／`SZP1`／`SZP2`／
  `SZPS` と `SHZ` のポップしたゾーン番号オペランド
  の証明区間が[0,1]内であることを要求する
  （compiler74 CVT・77 Zone 0直接・78 RP間接の
  区間証明境界をゾーン番号へ広げるもの）。証明
  できないオペランドは `zone_bad` として記録し
  （asm IF両枝で共有）、`stab_asm_stage` が
  スタック効果の確定したブロックについて収集し、
  `resource_stage` が到達可能な prep／グリフ／関数
  について既存のゾーン／twilight診断 `TH109` で
  止める（新規診断コードなし。死関数は診断しない。
  Zone 0点未証明と同じ `TH109` 報告に合流し、
  先行するブロックを報告する）。
- 値自体が証明できない[0,1]区間オペランドでは
  ZPレジスタは未知のままとし、後続参照の twilight
  計上は従来どおり維持する（受理範囲の縮小は
  [0,1]証明できないゾーン番号のみ。Standalone・
  Modify両経路）。
- 診断優先順位は compiler77/78 と同じ規律である。
  スタック効果が確定しないブロック（漏れ・入口
  不足・絶対CALL）は従来どおり `TH115` が先に立ち、
  静的禁止WS/RSの `TH116` とCVT添字未証明の
  `TH105` は資源フェーズの優先順位により `TH109`
  に優先する。twilight超過と重なる場合も `TH109`
  である。
- Modifyソース経路は同じ解析を通るため、直接参照
  と同様に `TH109` で止まる（実測。既存
  maxTwilightPoints が要求を上回る場合でも、存在
  しないゾーンの選択は確保量で覆えないため止まる）。
- 旧期待の変更は、残FAILとして固定されていた
  証明できないゾーン番号の受理1件のみで、これは
  本弾で閉じる対象そのものである（compiler30 の
  「ZP動的値計上」`MPPEM[]; SZP2[];` を、未知
  ゾーン計上の意図を保つ証明可能形
  `MIN(MPPEM,1)` へ置き換え計上6点不変を確認し、
  旧形は計上6点維持のまま `TH109` であることを
  追加確認した）。それ以外の旧テスト期待変更は
  不要だった（関連回帰で確認）。緩和はしていない。

## 生成バイト

- 変化は、区間[0,1]内と証明できないゾーン番号
  オペランドの従来の「診断なく受理」から `TH109`
  拒否への変更のみである。
- 正常入力はバイト不変である。是正前後で実測
  ハッシュ一致: `SZP2=0` SHP点5
  `44285c2f35da3029`、`SZPS=1`
  `cb876cdc3748bae7`、`SZP2=MIN(MPPEM,1)` GC点5
  `d17439367915bebd`、`SZP0=`クランプ[0,1]
  `3700dbf4614dcfc9`、`SZP0=`比較結果
  `d6d90f3e6a9523c0`、`SZP0=`IF合流0/1
  `47bb0c59094f2912`、`SHZ` ゾーン0
  `82b1b0ebc3591c9f`、`SHZ` ゾーン1
  `93d7197fd0b8617b`、`SHZ` ゾーン`MIN(MPPEM,1)`
  `6cd0517b19d5410f`、Alignのみ
  `9d2643200f39f2b7`、Modify `SZP0=MIN(MPPEM,1)`
  `1c2dd0822a66c079`、Modify `SHZ` ゾーン1
  `692e76004f6f641a`。新規テストで固定した。

## テスト

- 新規`modify/test_compiler79_k05b.py` 68/68 PASS
  （分母は本スイート68件のみ）。証明不能形23件
  （SZP定数2/-1・無界・下界未証明・区間[-1,0]・
  上界2・GC/RCVT/ABS由来・IF合流/片枝・BYTE、
  SHZゾーン2/-1/無界/下界未証明/BYTE/RP未知重複）、
  文脈8件（prep SZP/SHZ・到達/推移関数・言語if・
  while・第2ブロック・死関数無診断）、正常形と
  境界14件（定数・MINクランプ未知ゾーン計上・
  クランプ・比較・IF合流・単点・SHZゾーン0/1/
  MIN/クランプ・SHC輪郭残FAIL維持）、優先順位
  6件（TH115維持3件・TH116/TH105優先・twilight
  超過TH109）、Modify `TH109`／境界受理5件、
  分類不変ハッシュ12件を含む。
- 関連回帰は `modify/test_compiler*_k05*.py`
  70スイートを4並列実行し、初回は69スイート
  exit 0、残り1スイート（compiler30）の失敗は
  上記旧期待1件のみだった。旧期待更新後に
  compiler30 を再実行し 53/53 PASS（分母は単独）。
  70スイートには並行系統Aの79系統Aも含みexit 0
  だった。追加23スイートも全てexit 0:
  k05_modify_api、k05_modify_types、storage_plan、
  stackpeak、test_modify、integration、
  integration2、integration3、integration4、
  integration5、gs_errata、compiler2_replace、
  d03_shadow_modify、round5_zero_contour、
  round6_k06、kit/patched/test_fullpath3
  （UNINTEGRATEDのFAIL表示は維持）、
  kit/patched/test_storage_accounting、
  kit/patched/test_k05_typecheck
  （UNINTEGRATED表示維持）、test_compiler4、
  test_compiler5_refs、test_compiler60_beta、
  test_compiler61_license、test_cli。

## 変更ファイル

- `kit/patched/fullpath.py`
- `modify/test_compiler79_k05b.py`（新規）
- `modify/test_compiler30_k05.py`（旧期待1件を
  証明可能形へ置換＋`TH109` 追加確認のみ）
- `reports/compiler79-residual-b.md`（本報告）

## 残FAIL

- `SHC` 輪郭番号の値域（負・無界・輪郭数超過。
  グリフ輪郭数は文脈依存で、prep／関数では確定
  しないため本弾では触れていない）、保持命令列
  （Modify既存命令列）の twilight 要求65,535
  頭打ちと保持側ゾーン番号、直接Payloadの
  ゾーン番号（呼出側申告の範囲）。
- `ABS(MPS)` 等実行時は[0,1]内でも区間証明
  できない形の安全側過剰拒否、証明済み条件で
  到達しない枝のゾーン番号等は受理されない
  （ガード挿入や候補集合解析への拡張は未実施）。
- 区間証明自体の残り、入口スタック・入口loop/
  深度に依存するraw、後方ジャンプ越しの保持
  添字・点番号・FDEF ID、呼出・再定義opcode越し
  の状態、twilight／ゾーン番号規範の本文明記
  （本弾の `TH109` 境界も本文未明記で、統合側の
  仕様追随が要る）。
- 必須テーブル内容の構造不正全般、注釈なし
  素通り（後方互換のため意図的維持、
  strict_typesあり）、型証明不能WS[]、tz_*最終値、
  保持上限超過、stackpeakの推定範囲、maxZones
  要求0でも2（Standalone）とmaxFunctionDefs
  下限80の安全側過剰等、compiler78残FAILのうち
  本弾で触れていないもの全般。
- UNINTEGRATED 3件はFAIL維持。GA・凍結・完了
  宣言なし。rc64凍結版は不変。

## 疑い直す条件

- 動的ゾーン番号へ生成時ガード（クランプ）を
  挿入する境界へ変える判断が出た場合（現行は
  WS/RSと違いガードせず診断する）。
- `SHC` 輪郭番号も文脈ごとの輪郭数で診断へ
  寄せる判断が出た場合（現行は対象外）。
- 保持命令列側のゾーン番号・twilight頭打ちも
  診断へ寄せる判断が出た場合（現行は計上の
  頭打ちのみで、既存命令列の超過は診断しない）。
- twilight／ゾーン番号規範の本文明記を生成表
  再生成と一体で行う判断が出た場合。
- 死関数のasmも診断する境界へ変える判断が
  出た場合（現行は出力されないため無診断・
  無計上）。
