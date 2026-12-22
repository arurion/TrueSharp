# コンパイラ第七十三弾 系統B 報告（2026-12-22）

残FAIL縮小。Standalone asm の「上界65,534超の
有界動的CVT添字の頭打ち」（compiler46 残FAIL、
compiler74 系統B が残したもの）を実測し、安全側で
ない既存受理を是正した。GA・凍結・完了宣言では
ない。UNINTEGRATED 3件ほか既知残FAILは未解消
（FAIL表示を維持）。rc64凍結ZIP SHA-256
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

- compiler46 は定数・有界動的CVT添字の要求量まで
  `cvt ` テーブルを0パディングしたが、有界動的
  添字の上界が65,534を超える場合は65,535件で
  頭打ち・無診断だった。compiler74 は負・無界・
  下界未証明を `TH105` 化したが、この頭打ち分は
  残FAILとして維持していた。実測では次が全て
  診断なく受理され、65,535件（添字0..65,534）の
  `cvt ` テーブル付きで出力された: グリフの
  `MIN(MPPEM,65535); RCVT`、上界65,544の
  compiler74頭打ち形、クランプ[0,65535]の
  `MIN(MAX(MPS,0),65535); RCVT`、負でない
  `WCVTP`／`WCVTF`・`MIAP`／`MIRP`・
  `DELTAC1`（いずれも区間[0,65535]）、asm IF
  片枝・IF合流[0,65535]、prep・到達可能関数の
  同形。実行時に添字が65,535以上を取れば範囲外
  CVT参照のままだった。
- 定数添字65,535以上と区間単点65,535は従来から
  `TH105` であり、動的形だけが頭打ちで素通り
  していた。上界65,534ちょうどの動的形
  （`MIN(MPPEM,65534)`）は65,535件で受理されて
  おり、この境界は維持した。死関数の asm は
  出力されないため計上されておらず、この境界も
  維持した。

## 是正内容

- `kit/patched/fullpath.py` の asm 抽象解析
  （`_asm_analyze` の `cvt_ref`）で、添字区間が
  [0, 65,534] に収まると証明できる参照だけを
  通し（要求量は従来どおり上界+1件のパディング）、
  上界が65,534を超える有界動的添字は compiler74
  の証明できない形と同じ記録経路（`cvt_bad`）へ
  回した。`resource_stage` が到達可能な
  prep／グリフ／関数のものだけを既存のCVT確保
  診断 `TH105` で止める（新規診断コードなし。
  死関数は診断しない）。対象は `RCVT`、
  `WCVTP`／`WCVTF`、`MIAP`／`MIRP`、
  `DELTAC1..3` で、asm IF両枝は収集リストを
  共有する。tokens がある場合や定数65,534の
  要求（65,535件）と併存する場合も、動的側の
  超過は頭打ちに紛れず `TH105` になる。
- スタック効果が確定しないブロック（入口不足・
  絶対CALL・DELTAC個数動的など）は従来どおり
  `TH115` が立ち、本検査では記録しない。静的
  禁止WS/RSの `TH116` は資源フェーズの優先順位
  により従来どおり優先する。
- Modifyソース経路は触れていない。検証経路
  （`asm_call_unknown`）では計上も記録もせず、
  絶対CVT参照は従来どおり `TH073` で止まる
  （区間[0,65535]の `RCVT`・`MIAP` で実測）。
  Modify生成側 raw は compiler73 系統B で既に
  出力件数範囲外を `TH073` としているため、
  頭打ちは Standalone 側だけに残っていた。
- Zone 0点（twilight）の上界頭打ちは別残FAIL
  として維持し、触れていない（`zone0_ref` の
  65,535頭打ちは不変）。
- 旧期待の変更は、`modify/test_compiler46_k05.py`
  と `modify/test_compiler74_k05b.py` が残FAIL
  として固定していた頭打ち受理各1件のみで、これは
  本弾で閉じる対象そのものである（両件を `TH105`
  へ更新し、理由を明記した）。それ以外の旧テスト
  期待変更は不要だった（関連回帰で確認）。
  緩和はしていない。

## 生成バイト

- 変化は、上界65,534超の有界動的 Standalone asm
  CVT添字の従来の「65,535件で頭打ちパディング
  され診断なく受理」から `TH105` 拒否への変更
  のみである（受理範囲の縮小はこの頭打ち形のみ）。
- 正常入力はバイト不変である。是正前後で実測
  ハッシュ一致: Standalone単独SHP1
  `a3b67c187929913b`、Alignのみ
  `9d2643200f39f2b7`、`RCVT[0]`
  `9320a952cb3b1b75`、有界[0,5] `RCVT`
  `ae549e13ed5a8a6f`、区間[0,65534] `RCVT`
  `3372fbc1b86282d6`、定数65534 `RCVT`
  `e983abefd095a5b7`、死関数の区間[0,65535]
  `RCVT` を含む形（Alignのみと一致）、Modify
  既定SHP1出力 `53c105f0ba31503a`。新規テストで
  固定した。

## テスト

- 新規`modify/test_compiler75_k05b.py` 45/45 PASS
  （分母は本スイート45件のみ）。上界超過形15件
  （区間[0,65535]・[0,65544]・クランプ・有界同士
  の和[0,80000]・[65535,65540]・全参照命令・
  DELTAC第2ペア・IF片枝/合流・tokensあり・
  定数65534併存）、文脈8件（prep・到達/推移/
  prep到達関数・言語if・while・第2ブロック・
  死関数無診断）、正常形と境界9件（区間/クランプ
  [0,65534]・定数65534/65535・単点65535・
  `RCVT[0]`・有界[0,5]・DELTAC有界ペア・
  tokens範囲内）、優先順位4件（TH115×3・
  TH116）、Modify `TH073` 維持2件、分類不変
  ハッシュ7件を含む。
- 関連回帰59スイートを逐次実行し全て exit 0
  （分母は各スイート単独、合算しない。受け入れ
  31件は統合側）: compiler75_k05b 45/45、
  compiler74_k05a 150/150、compiler74_k05b
  57/57、compiler73_k05a 148/148、compiler73_k05b
  54/54、72、71、70、69、68、67、66、65、64、
  63、62、59、58、57、56、55、54、53、52、51、
  50、49、48、47、46（30/30）、45、44、43、42、
  41、40、39、38（いずれも
  `modify/test_compiler*_k05.py`）、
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
- `modify/test_compiler75_k05b.py`（新規）
- `modify/test_compiler46_k05.py`（頭打ち固定
  1件を `TH105` へ更新＋冒頭追記のみ）
- `modify/test_compiler74_k05b.py`（頭打ち固定
  1件を `TH105` へ更新＋冒頭追記のみ）
- `reports/compiler75-residual-b.md`（本報告）

## 残FAIL

- Zone 0点の上界65,534超の頭打ち（twilight
  要求65,535点で頭打ち・無診断）、負・無界、
  上界の証明できない動的点番号、`MPS`／
  `GETINFO`／`GC`／`MD`／`RS`／`RCVT`由来と
  `MPPEM` そのものの区間証明できない動的点番号、
  暗黙極値の大きさに依存する端、巻き戻り・
  中間積溢れを排除できない `ADD`／`SUB`／`MUL`、
  被除数が未証明な `DIV`・符号未証明の除数、
  証明できないRP間接参照の Zone 0計上。
- 区間解析で証明できない添字は一律 `TH105` に
  なるため、`ABS(MPS)` のように実行時はほぼ
  非負でも証明できない形、証明済み条件で
  到達しない枝の添字、入口スタック由来の添字
  等、実行時は範囲内でも証明できない形は受理
  されない（安全側の過剰拒否。ガード挿入や
  候補集合解析への拡張は未実施）。
- 入口スタック・入口loop/深度に依存する raw、
  後方ジャンプ越しの保持添字・点番号・FDEF ID、
  呼出・再定義opcode越しの状態、直接Payloadの
  Zone 0参照／Storage／CVT添字（呼出側申告の
  範囲）、CVTパディング＋TH105規範の本文明記
  （変更履歴45が唯一の記述。本弾の `TH105`
  境界も本文未明記で、統合側の仕様追随が要る）。
- 必須テーブル内容の構造不正全般、注釈なし
  素通り（後方互換のため意図的維持、
  strict_typesあり）、型証明不能WS[]、tz_*最終値、
  保持上限超過、stackpeakの推定範囲、maxZones
  要求0でも2（Standalone）とmaxFunctionDefs
  下限80の安全側過剰等、compiler74残FAILのうち
  本弾で触れていないもの全般。
- UNINTEGRATED 3件はFAIL維持。GA・凍結・完了
  宣言なし。rc64凍結版は不変。

## 疑い直す条件

- 動的CVT添字へ生成時ガード（クランプ/no-op）
  を挿入する境界へ変える判断が出た場合（現行は
  WS/RSと違いガードせず診断する）。
- Zone 0点の上界頭打ちも診断へ寄せる判断が
  出た場合（現行は compiler41 の裁定で頭打ち・
  無診断。本弾はCVT側のみ）。
- CVT規範の本文明記を生成表再生成と一体で行う
  判断が出た場合。
- 死関数の asm も診断する境界へ変える判断が
  出た場合（現行は出力されないため無診断・
  無計上）。
