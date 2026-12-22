# コンパイラ第七十一弾 系統B 報告（2026-12-22）

残FAIL縮小。生成側「負の定数CVT添字と上界の証明できない
動的CVT添字」を実測し、安全側でない既存受理を是正した。
GA・凍結・完了宣言ではない。UNINTEGRATED 3件ほか既知
残FAILは未解消（FAIL表示を維持）。rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
と beta1 成果物ZIP SHA-256
`db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
の不変を照合した（beta1 ZIPは上書きしていない）。
`modify/modify_proto.py`・`modify/source.py`・仕様・
`ga-lean/`・`kit/`・`STATUS.md`・`README.md`・ZIP・push
には触れていない（仕様変更履歴は統合担当に残す）。
serif系TH067緩和はユーザー裁定が必要なため触れていない。
受け入れ31件は触れていないため報告しない（分母分離）。

## 発見（是正前の実測）

- 相対CVT索引（`rcvt` 式・`constrain`/`constrain_pts`・
  `prep_call`）は既に `_validate_program` が負・範囲外を
  `TH073` で止めていた（証拠として新規テストにも固定）。
- 一方、raw命令列の絶対CVT添字は未検査だった。直接
  Program API の `('raw', bytes)` で、cvtテーブル無し
  （出力0件）の合成フォントに対して次が全て診断なく
  受理され、範囲外CVT参照命令列が出力された:
  prep の `PUSHW -1; RCVT`、`PUSHB 100; RCVT`、
  `MPPEM; RCVT`（上界証明不能）、有界でも出力件数を
  超える `MAX(MIN(MPPEM,5),0); RCVT`、グリフの負
  `WCVTP`・負 `MIAP`・範囲外 `MIRP[100]`・負/動的
  `DELTAC`、関数の範囲外 `WCVTF[100]`、入口スタック
  不足の `RCVT`、asm IF片枝の負 `RCVT`。
- Modifyソース経路でも、`RCVT`/`WCVTP`/`WCVTF` は
  再配置不能として `TH073` で止まるが、`MIAP`/`MIRP`/
  `DELTAC` は asm に書け、負 `MIAP[-1]`・範囲外
  `MIRP[100]`・動的 `DELTAC`（添字 `MPPEM`）が
  cvtテーブル無しの出力へ素通りした。
- 範囲内と証明できる形（既存cvt1件で `RCVT[0]`）は
  従来どおり受理されていたため、本弾でも維持した。

## 是正内容

- `modify/storage_plan.py` の raw 解析
  （`analyze_raw_access` の定数＋証明区間スタック追跡）を
  共通化し、`analyze_raw_cvt` / `collect_raw_cvt` を
  新設した。対象は `RCVT`（添字は第1ポップ）、
  `WCVTP`/`WCVTF`（スタック `[添字, 値]` で添字は
  第2ポップ）、`MIAP`/`MIRP`（スタック `[点, cvt]` で
  添字は第1ポップ）、`DELTAC1..3`（ペア `(arg, cvt)` の
  cvt側。個数が単点確定しない場合は証明不能として記録）。
  呼出・ジャンプ・FDEF/IDEF・切断push・未知opcodeも
  証明不能として記録する（生成経路では計画段の迂回
  `TH073` が先に止める）。WS/RS解析の戻り値は不変である。
- `modify/generate.py` に `_check_raw_cvt_refs` を新設し、
  計画段（静的禁止WS/RSの `TH116`・迂回 `TH073`）と
  `TH101`/`TH113` の後、生成の前に、prep・グリフ・関数
  （死関数も出力されるため含む）の全raw CVT添字区間が
  出力CVT件数の範囲 `[0, 件数)` に収まると証明できる
  参照だけを通し、証明できない参照を既存コード
  `TH073` で止める（新規診断コードなし）。
- 出力CVT件数はモードで決まる: keep-append は
  BaseCVT（既存件数と保持実使用要求量の大きい方）＋
  生成エントリ数、replace は生成エントリ数、keep は
  既存件数と保持実使用要求量（適用段のパディングと
  同じ対象グリフ除外）の大きい方である。
- パディングで計上する形は採らなかった。直接API rawは
  出力指定そのものである従来裁定（compiler40/46）と、
  `cvt=keep` では生成エントリ自体が競合 `TH073` になる
  ためである。Standalone asm の計上（compiler46）とは
  境界が異なる。
- 旧期待追随は無し（関連回帰全exit 0で、旧テストの
  期待変更は不要だった）。緩和はしていない。

## 生成バイト

- 変化は、負・範囲外・上界/下界証明不能な raw CVT添字の
  従来の「診断なく受理され範囲外参照命令列が出力」から
  `TH073` 拒否への変更のみである（受理範囲の縮小はこの
  証明できない形のみ。範囲内と証明できる正常入力は
  不変で、既存cvt1件で `RCVT[0]` のprepバイト
  `b0004521` の不変を新規テストで固定した）。
- 分類不変形はcompiler40/41のピンでハッシュ一致:
  Standalone単独SHP1 `a3b67c187929913b`、Alignのみ
  `9d2643200f39f2b7`、Modify既定SHP1出力
  `53c105f0ba31503a`。

## テスト

- 新規`modify/test_compiler73_k05b.py` 54/54 PASS
  （分母は本スイート54件のみ）。区間解析単体15件
  （全参照命令の添字位置・有界/無界・DELTACペアと
  個数0/不明・IF両枝合流・CINDEX由来・入口不足・
  WS/RS射影不変）、是正前の受理形15件（prep/グリフ/
  関数の負・範囲外・無界・有界超過・下界証明不能・
  言語if内・asm IF片枝）、Modifyソース経路 asm
  `MIAP`/`MIRP`/`DELTAC` 3件、正常形とモード別境界
  （keep-append/replace/keep、保持パディング込み、
  DELTAC個数0/範囲内ペア）14件、相対索引の従来
  `TH073` 3件、静的禁止WSの `TH116` 優先1件、
  分類不変ハッシュ3件を含む。
- 関連回帰56スイートを逐次実行した（分母は各スイート
  単独、合算しない。受け入れ31件は統合側）:
  compiler73_k05b 54/54、compiler73_k05a、72、71、70、
  69、68、67、66、65、64、63、62、59、58、57、56、55、
  54、53、52、51、50、49、48、47、46、45、44、43、42、
  41、40、39、38（いずれも `modify/test_compiler*_k05.py`。
  73は系統A/Bの2スイート）、k05_modify_api、
  k05_modify_types、storage_plan、stackpeak、test_modify、
  integration、integration2、integration3、gs_errata、
  compiler2_replace、d03_shadow_modify、
  round5_zero_contour、round6_k06、
  kit/patched/test_fullpath3（UNINTEGRATEDのFAIL表示は
  維持）、kit/patched/test_storage_accounting、
  kit/patched/test_k05_typecheck（UNINTEGRATED表示維持）、
  test_compiler4、test_compiler5_refs、
  test_compiler60_beta、test_compiler61_license、test_cli。
  初回実行では compiler71 のみ exit 1（66/69）だったが、
  これは並行系統Aの `maxp` 生長検査が版数検査より先に
  同じ `TH070`（メッセージ違い）で止めたためで、本系統の
  変更とは無関係だった。系統A側で直された後に再実行し
  69/69 PASS を確認したため、56スイート全て exit 0 である。
  最終状態でも compiler73_k05b・storage_plan・
  compiler46・compiler50・compiler72 を再実行し全て
  exit 0 を確認した。

## 変更ファイル

- `modify/generate.py`
- `modify/storage_plan.py`
- `modify/test_compiler73_k05b.py`（新規）
- `reports/compiler73-residual-b.md`（本報告）

## 残FAIL

- 区間解析で証明できない raw CVT添字は一律 `TH073` に
  なるため、`RS[]` 由来・動的 `CINDEX`/`MINDEX` 由来・
  証明済み条件で到達しない枝の添字・個数が単点確定
  しない `DELTAC` 等、実行時は範囲内でも証明できない
  形は受理されない（安全側の過剰拒否。ガード挿入や
  候補集合解析への拡張は未実施）。
- 入口スタック・入口loop/深度に依存する raw、後方
  ジャンプ越しの保持添字・点番号・FDEF ID、非単点・
  動的・範囲外オフセットのジャンプ、命令境界でない
  着地、構造（FDEF/IDEF/IF対応）を跨ぐ着地、呼出・
  再定義opcode越しの状態、入口・他コンポーネントから
  持ち越されるZP/RP/loop/丸め状態下の保持Zone 0参照、
  未知loopの最初の点群、動的IDEF以後の復号、IDEF
  再定義opcodeの使用箇所の復号、直接Payloadの
  Zone 0参照／Storage／CVT添字（呼出側申告の範囲）。
- 上界の証明できない動的・負・65,535以上の保持点番号／
  Storage添字（保持側）、`ROUND`／`NROUND`自体由来の
  添字・点番号、深さ不一致合流・片枝のみの深さ変化
  （条件が証明できない場合）で証明が切れる形。
- 非単点・動的・範囲外・呼出越し・再定義opcode越しの
  保持FDEF ID、警告付き保持命令列と関数本体ピーク＋
  呼出深度合成の保持スタックピーク、CVTパディング＋
  TH105規範の本文明記（変更履歴45が唯一の記述）、
  Standalone asm の負・無界CVT添字（fullpath側、
  compiler46の残FAIL。本弾は生成側のみ）。
- `MPS`／`GETINFO`／`GC`／`MD`／`RS`／`RCVT`由来と
  `MPPEM`そのもの（上界なし）の区間証明できない動的
  点番号、暗黙極値の大きさに依存する端、巻き戻り・
  中間積溢れを排除できない`ADD`／`SUB`／`MUL`、被除数が
  未証明な`DIV`・符号未証明の除数、証明できないRP
  間接参照のZone 0計上、上界が65,534を超える形の
  頭打ち分。
- 必須テーブル内容の構造不正全般（個別是正済みの範囲を
  除く）、グリフ順が読めない形、先行点の無いアンカー・
  範囲外点番号・循環・欠落コンポーネント・var複合・
  切断グリフヘッダ・非整数座標の実態、平坦化点数上限
  超過、タイト実態のint16超過分、bbox属性の無い展開済み
  グリフ、設計値メトリクス系（対象外）等、compiler72
  残FAILのうち本弾で触れていないもの全般。
- 注釈なし素通り（後方互換のため意図的維持、
  strict_typesあり）、型証明不能WS[]、保持上限超過、
  stackpeakの推定範囲、maxZones要求0でも2
  （Standalone）とmaxFunctionDefs下限80の安全側過剰。
- UNINTEGRATED 3件はFAIL維持。GA・凍結・完了宣言なし。
  rc64凍結版は不変。

## 疑い直す条件

- raw CVT添字をパディングで計上する境界へ変える判断が
  出た場合（現行は直接API rawが出力指定そのものである
  ため証明できない添字を `TH073` とする）。
- Modifyソース経路で絶対CVT参照（`MIAP`/`MIRP`/
  `DELTAC` 含む）の再配置が実装され、BaseCVT込みの
  要求量計上が必要になった場合。
- 動的CVT添字へ生成時ガード（クランプ/no-op）を挿入
  する境界へ変える判断が出た場合（現行はWS/RSと違い
  ガードせず診断する）。
- CVT規範の本文明記を生成表再生成と一体で行う判断が
  出た場合。
