# コンパイラ第七十四弾 系統B 報告（2026-12-22）

残FAIL縮小。Zone 0点（twilight points）の
「上界65,534超の有界動的点番号の頭打ち」
（compiler41 残FAIL、compiler75 系統B が
「別残FAILとして維持」と明記したもの）を実測し、
安全側でない既存受理を是正した。GA・凍結・完了
宣言ではない。UNINTEGRATED 3件ほか既知残FAILは
未解消（FAIL表示を維持）。rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
と beta1 成果物ZIP SHA-256
`db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
の不変を照合した（beta1 ZIPは上書きしていない）。
`modify/modify_proto.py`・`modify/source.py`・
`modify/generate.py`・`modify/storage_plan.py`・
仕様・`ga-lean/`・`STATUS.md`・`README.md`・ZIP・
push には触れていない（仕様変更履歴は統合担当に
残す）。serif系TH067緩和はユーザー裁定が必要な
ため触れていない。受け入れ31件は触れていない
ため報告しない（分母分離）。

## 発見（是正前の実測）

- compiler41 は上界が証明できる動的 Zone 0 点を
  その上界で twilight 計上したが、上界が65,534を
  超える場合は65,535点で頭打ち・無診断だった。
  実測では次が全て診断なく受理され、
  maxTwilightPoints=65,535（点0..65,534）付きで
  出力された: グリフの `MIN(MPPEM,65535)` を
  ZP2=0 の `GC` 点とする形、上界70,000の
  compiler41頭打ち形、クランプ[0,65535]、
  下界未証明 `MIN(MPS,65535)`、有界同士の和
  [0,80000]、区間[65535,65540]、`MDAP`／`MIAP`／
  `SHP`／`SHPIX`／`FLIPPT`／`DELTAP1` の同形、
  RP上界65,535経由の `SHP[1]`／`ALIGNRP`、
  未知ゾーン、asm IF片枝・IF合流、prep・到達
  可能関数の同形。実行時に点番号が65,535以上を
  取れば確保されていない Zone 0 点への範囲外
  アクセスのままだった。Modifyソース経路でも
  同形が maxTwilightPoints=65,535 で出力された。
- 定数点65,535以上と区間単点65,535は従来から
  `TH109` であり、動的形だけが頭打ちで素通り
  していた。上界65,534ちょうどの動的形
  （`MIN(MPPEM,65534)`）は65,535点で受理されて
  おり、この境界は維持した。死関数の asm は
  出力されないため計上されておらず、この境界も
  維持した。ZP=1 の同形は非計上で受理されており、
  これも維持した。

## 是正内容

- `kit/patched/fullpath.py` の asm 抽象解析
  （`_asm_analyze` の `zone0_ref`）で、上界のみの
  要求を65,535で頭打ちせず上界+1のまま計上する
  ようにした。要求は定数点と同じ経路で
  `resource_stage` へ流れ、上界が65,534を超える
  有界動的点は到達可能な prep／グリフ／関数に
  ついて既存の twilight 確保診断 `TH109` で止まる
  （新規診断コードなし。死関数は診断しない）。
  対象は直接参照（`GC`／`MDAP`／`MIAP`／`SHP`／
  `SHPIX`／`FLIPPT`／`DELTAP` 等の `_pt_zone`・
  ループ系計上）と RP上界経由の間接参照で、
  asm IF両枝は計上リストを共有する。定数65,534の
  要求（65,535点）と併存する場合も、動的側の
  超過は頭打ちに紛れず `TH109` になる。
- 診断優先順位は定数点の既存規律どおりである。
  静的禁止WS/RSの `TH116` は資源フェーズの
  優先順位により `TH109` に優先し、`TH109` は
  同一ブロックの入口不足・絶対CALL・漏れの
  `TH115` より先に立つ（定数点65,535でも実測
  どおり同じ順位。CVT側 compiler74/75 の
  TH115ゲートとは異なる既存規律を維持した）。
- 未知ゾーン（ZPが0か証明できない）の有界点は
  従来どおり安全側に計上するため、上界超過形は
  `TH109` になる（実行時ゾーンが1なら安全側の
  過剰拒否）。下界未証明でも上界が65,534を超え
  れば確保で覆えないため `TH109` になるが、
  上界が範囲内の負・無界・下界未証明は本弾の
  対象外で残FAILのままである。
- Modifyソース経路は同じ解析を通るため、定数点と
  同様に `TH109` で止まる（実測。CVT側の `TH073`
  とは異なり、twilight 要求は Modify でも生成側の
  確保量であり、従来から定数点超過は `TH109`
  だった）。保持命令列（`modify/modify_proto.py`
  の `_scan_constant_resources`）の twilight 要求
  65,535頭打ちは編集範囲外のため残FAILとして
  維持し、触れていない。
- 旧期待の変更は、`modify/test_compiler41_k05.py`
  が残FAILとして固定していた頭打ち受理1件のみで、
  これは本弾で閉じる対象そのものである（同件を
  `TH109` へ更新し、理由を明記した）。それ以外の
  旧テスト期待変更は不要だった（関連回帰で確認）。
  緩和はしていない。

## 生成バイト

- 変化は、上界65,534超の有界動的 Zone 0 点の
  従来の「65,535点で頭打ち計上され診断なく受理」
  から `TH109` 拒否への変更のみである（受理範囲
  の縮小はこの頭打ち形のみ。Standalone・Modify
  両経路）。
- 正常入力はバイト不変である。是正前後で実測
  ハッシュ一致: Standalone単独SHP1
  `a3b67c187929913b`、Alignのみ
  `9d2643200f39f2b7`、区間[0,65534] `GC`
  `485e7f3eef938019`、定数65534 `GC`
  `72829b93f49d0562`、有界[0,5] `GC`
  `53ff8e1e469c6985`、RP上界65534 `SHP`
  `cca47f8be0e232c2`、ZP=1区間[0,65535] `GC`
  `ff198c7ab2ff42f4`、死関数の区間[0,65535] `GC`
  を含む形（Alignのみと一致）、Modify既定SHP1
  出力 `53c105f0ba31503a`。新規テストで固定した。

## テスト

- 新規`modify/test_compiler76_k05b.py` 50/50 PASS
  （分母は本スイート50件のみ）。上界超過形18件
  （区間[0,65535]・[0,70000]・クランプ・下界
  未証明・有界同士の和[0,80000]・[65535,65540]・
  直接参照6命令・RP上界経由2件・未知ゾーン・
  IF片枝/合流・定数65534併存）、文脈8件（prep・
  到達/推移/prep到達関数・言語if・while・
  第2ブロック・死関数無診断）、正常形と境界・
  残FAIL維持10件（区間/クランプ/RP上界/定数
  65534・定数/単点65535・有界[0,5]・ZP=1非計上・
  負/無界計上0）、優先順位4件（TH109>TH115×3・
  TH116>TH109）、Modify `TH109`／境界受理2件、
  分類不変ハッシュ8件を含む。
- 関連回帰61スイートを逐次実行し全て exit 0
  （分母は各スイート単独、合算しない。受け入れ
  31件は統合側）: compiler76_k05b 50/50、
  compiler75_k05b 45/45、compiler75_k05a 94/94、
  compiler74_k05a 150/150、compiler74_k05b
  57/57、compiler73_k05a 148/148、compiler73_k05b
  54/54、72、71、70、69、68、67、66、65、64、
  63、62、59、58、57、56、55、54、53、52、51、
  50、49、48、47、46（30/30）、45、44、43、42、
  41（53/53）、40、39、38（いずれも
  `modify/test_compiler*_k05*.py`）、
  k05_modify_api、k05_modify_types、
  storage_plan、stackpeak、test_modify、
  integration、integration2、integration3、
  gs_errata、compiler2_replace、
  d03_shadow_modify、round5_zero_contour、
  round6_k06、kit/patched/test_fullpath3
  （UNINTEGRATEDのFAIL表示は維持）、
  kit/patched/test_storage_accounting、
  kit/patched/test_k05_typecheck
  （UNINTEGRATED表示維持）、test_compiler4、
  test_compiler5_refs、test_compiler60_beta、
  test_compiler61_license、test_cli。
  並行系統Aの編集途中の失敗は出なかった。

## 変更ファイル

- `kit/patched/fullpath.py`
- `modify/test_compiler76_k05b.py`（新規）
- `modify/test_compiler41_k05.py`（頭打ち固定
  1件を `TH109` へ更新＋冒頭追記のみ）
- `reports/compiler76-residual-b.md`（本報告）

## 残FAIL

- Zone 0点の負・無界、上界の証明できない動的
  点番号、`MPS`／`GETINFO`／`GC`／`MD`／`RS`／
  `RCVT`由来と `MPPEM` そのものの区間証明
  できない動的点番号、暗黙極値の大きさに依存
  する端、巻き戻り・中間積溢れを排除できない
  `ADD`／`SUB`／`MUL`、被除数が未証明な `DIV`・
  符号未証明の除数、証明できないRP間接参照の
  Zone 0計上。
- 保持命令列（Modify既存命令列）の twilight
  要求65,535頭打ち（`modify_proto` 側
  `_scan_constant_resources` の `record`。
  上界65,534超の有界動的点を含む既存命令列は
  65,535点で頭打ち計上のまま。編集範囲外のため
  本弾では触れていない）、直接Payloadの Zone 0
  参照／Storage／CVT添字（呼出側申告の範囲）。
- 未知ゾーンの上界超過形は実行時ゾーンが1でも
  `TH109` になる安全側の過剰拒否、証明済み条件で
  到達しない枝の点番号等、実行時は範囲内でも
  証明できない形は受理されない（ガード挿入や
  候補集合解析への拡張は未実施）。
- 入口スタック・入口loop/深度に依存する raw、
  後方ジャンプ越しの保持添字・点番号・FDEF ID、
  呼出・再定義opcode越しの状態、twilight計上＋
  TH109境界の本文明記（本弾の `TH109` 境界も
  本文未明記で、統合側の仕様追随が要る。
  compiler41 の「動的超過は7.2節9項の未定義
  動作」という旧裁定記述との整合も統合側）。
- 必須テーブル内容の構造不正全般、注釈なし
  素通り（後方互換のため意図的維持、
  strict_typesあり）、型証明不能WS[]、tz_*最終値、
  保持上限超過、stackpeakの推定範囲、maxZones
  要求0でも2（Standalone）とmaxFunctionDefs
  下限80の安全側過剰等、compiler75残FAILのうち
  本弾で触れていないもの全般。
- UNINTEGRATED 3件はFAIL維持。GA・凍結・完了
  宣言なし。rc64凍結版は不変。

## 疑い直す条件

- 動的 Zone 0 点へ生成時ガード（クランプ/no-op）
  を挿入する境界へ変える判断が出た場合（現行は
  WS/RSと違いガードせず診断する）。
- 保持命令列側の twilight 頭打ちも診断へ寄せる
  判断が出た場合（現行は計上の頭打ちのみで、
  既存命令列の超過は診断しない）。
- twilight規範の本文明記を生成表再生成と一体で
  行う判断が出た場合。
- 死関数の asm も診断する境界へ変える判断が
  出た場合（現行は出力されないため無診断・
  無計上）。
