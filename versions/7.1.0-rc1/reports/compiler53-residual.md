# コンパイラ第五十一弾 系統A 報告（2026-12-20）

K05残FAIL縮小。残FAIL「動的・負・65,535以上の保持点番号・
Storage/CVT添字」の証明可能な部分集合として、保持コード
定数資源走査の証明範囲を保持 FDEF ID 証明（compiler52）と
同等へ拡大した。GA・凍結・完了宣言ではない。UNINTEGRATED
3件ほか既知残FAILは未解消（FAIL表示を維持）。rc64凍結ZIP
SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を着手時・完了時に照合した。`ga-lean/`には触れて
いない（仕様編集に伴い生成表はstaleで、再生成・syncは
統合側）。STATUS.md・README・朝統合報告・ZIP・git pushは
統合担当に残す。注釈なし素通りは意図的維持のまま、serif系
TH067緩和はユーザー裁定が必要なため触れていない。

## 発見（是正前の実測）

- 保持コードの定数資源走査 `_scan_constant_resources`
  （compiler50 Storage/CVT/IDEF・compiler51 Zone 0 点）の
  定数畳み込みが `ADD`／`SUB`／`MAX`／`MIN`・`ABS`／`NEG`
  のみに限られ、分岐合流でも stack を捨てていた。一方
  compiler52 の保持 FDEF ID 証明は exact `MUL`／`DIV`・
  `FLOOR`／`CEILING`・比較／論理・`NOT`・両枝一致合流まで
  証明できる。2つの定数スタック模擬の規則乖離が根本原因で
  ある。
- exact `MUL` 由来の添字・点番号が宣言へ反映されなかった:
  `PUSH 100,64; MUL; RS`（RS[100]）を含む保持 `prep` に
  `maxStorage=1`、両枝 `PUSH 100` の `RS` に宣言1、
  `MUL` 由来 `RCVT[100]` に `cvt ` 1件、`SZP2=0`＋`MUL`
  由来 `GC` 点100 に `maxTwilightPoints=0`・`maxZones=1`
  のいずれも受理・生成され、宣言不足のまま出力された
  （対照形の `ADD` 由来 RS[100] は `maxStorage=101` へ
  上がっていた）。Storage/CVT は割当ベース
  （BaseStorage/BaseCVT）も宣言値から決まるため、新規割当
  が保持スロット／エントリへ重なり得た。
- `SZP`／`SLOOP`／`SRP` の値も同じ畳み込み不足で証明
  できず（`MUL` 由来 `SZP2=0`・`SLOOP=2`・`SRP0=100` の
  Zone 0 参照が数えられなかった）、計算で決まる `IDEF`
  opcode（`PUSH 0x60,64; MUL; IDEF`）は動的扱いで
  `idef_dynamic=True` となり、他命令列の Zone 0 計上を
  全面停止していた。

## 是正内容

- `modify/modify_proto.py` に定数畳み込みを
  `_fold_binary`／`_fold_unary`（と対象 opcode 集合
  `_BINARY_FOLD_OPS`／`_UNARY_FOLD_OPS`）として一本化し、
  `_scan_fdef_ids`（compiler52）と
  `_scan_constant_resources`（compiler50/51）の両走査で
  共用した。規則は compiler52 と同一で、`MUL`／`DIV` は
  26.6 固定小数で数学的に exact な場合だけ畳み、ADD/SUB の
  int32 溢れ・CEILING 溢れ域・0除算は未知化する。
  `ODD`／`EVEN`・`ROUND`／`NROUND` は丸め状態・エンジン
  補償に依存するため畳まない。
- 資源走査の分岐合流（IF/ELSE/EIF）で、ZP/RP/loop 状態に
  加えて stack も両枝一致分だけ保持するようにした
  （深さが両枝で一致する場合だけ要素ごとに合流し、不一致
  なら深さ自体が未知として捨てる。FDEF ID 証明の合流と
  同形）。両枝で同じ添字・点番号を積む形、両枝の計算結果
  が一致する形、分岐前に積んだ添字を分岐後に使う形、
  入れ子分岐を数えられるようになった。
- これにより Storage/CVT 添字（WS/RS・RCVT/WCVTP/MIAP/
  DELTAC 等）・Zone 0 点番号・`SZP`／`SLOOP`／`SRP` 値・
  `IDEF` opcode が同じ規則で確定する。`IDEF` opcode が
  確定すれば、他命令列の Zone 0 計上は全面停止ではなく
  当該 opcode の遮断だけになる（再定義された opcode 自体の
  使用箇所は従来どおり数えない）。
- 入口スタック・入口 ZP/RP/loop は仮定せず未知のまま。
  診断・誤拒否の追加は無い。宣言が実態以上の正常入力では
  何も変わらない。

## 生成バイト

- 変化は、今回証明できるようになった保持添字・点番号が
  宣言／割当ベースを超える形の `maxp.maxStorage`／
  `maxTwilightPoints`／`maxZones`・`cvt ` 件数
  （0パディング）・新規 Storage/CVT 割当位置（と
  チェックサム）に限定される。宣言が実態以上の正常入力は
  不変。
- 分類不変形は compiler40/41 のピンでハッシュ一致:
  Standalone単独SHP1 `a3b67c187929913b`、Alignのみ
  `9d2643200f39f2b7`、Modify既定SHP1出力
  `53c105f0ba31503a`。DejaVuSans の保持要求量は
  (storage 148, cvt 254, twilight 0) で宣言
  (153, 255, 16) 以下であり、過大計上は無い。
- 旧期待追随: 0件。

## テスト

- 新規 `modify/test_compiler53_k05.py` 65/65 PASS
  （分母は本スイート65件のみ）。保持 prep/glyph/fpgm の
  MUL由来RS・両枝一致RS・分岐前PUSH RS の宣言修復、
  MUL由来RCVT のパディング、MUL由来GC点・SZP2/SLOOP/
  SRP0 の twilight 修復、新規大域／token の割当ベース
  衝突回避、計算IDEF opcode の確定と当該 opcode 遮断、
  宣言以上不変、証明不能6形の残FAIL維持、畳み込み・
  分岐合流の単体証明18形＋CVT 5形＋twilight 3形＋
  証明不能8形、IDEF/FDEF 規則一致、畳み込み境界3件、
  DejaVu 要求量<=宣言、分類不変ハッシュ3件を含む。
- 関連回帰34スイートを逐次実行し全て exit 0（分母は各
  スイート単独、合算しない）: compiler53 65/65、
  52 60/60、51 50/50、50 25/25、49 26/26、48 19/19、
  47 18/18、46 30/30、45 45/45、44 54/54、43 52/52、
  42 69/69、41 53/53、40 67/67、39 33/33、38 46/46、
  k05_modify_api 110/110、k05_modify_types 49/49、
  storage_plan 39/39、stackpeak 55/55、test_modify
  74/74、integration3 31/31、gs_errata（fails=0）、
  compiler2_replace 42/42、d03_shadow_modify 78/78、
  round5_zero_contour 25/25、round6_k06 39/39、
  compiler8_cjk_perf 29/29、compiler9_save_perf 34/34、
  kit/patched/test_fullpath3（exit 0、UNINTEGRATEDの
  FAIL表示は維持）、kit/patched/test_storage_accounting
  24/24、kit/patched/test_k05_typecheck（exit 0、
  UNINTEGRATED表示維持）、test_compiler4 35/35、
  test_compiler5_refs 25/25。
  受け入れ31件は統合側で実行（本報告では合算しない）。

## 仕様・文書

- 仕様は変更履歴53追記のみ、条項新設なし、
  MUST行300・出現423不変を実測。編集後仕様
  SHA-256
  `0b6d13e60b335f0ceb622f0ed49f38b4b2a0cc370c0bf325abedfa8126483113`。
  系統Bの生成表は旧仕様ハッシュで生成されているため、
  統合時に再生成・syncが必要である（変更履歴追記のみの
  ため条項・候補集合の変化は想定しないが、統合時に
  要確認）。CVT規範の本文明記は生成表再生成と一体で
  判断する課題として残置した。
- `modify/modify-profile.md` の compiler52 文の後に
  compiler53 追随文を追加した。

## 変更ファイル

- `modify/modify_proto.py`
- `modify/test_compiler53_k05.py`（新規）
- `spec/truesharp-spec-7.1.0-rc1-draft.md`（変更履歴53）
- `modify/modify-profile.md`（追随）
- `reports/compiler53-residual.md`（本報告）

## 残FAIL

- 動的・負・65,535以上の保持点番号／Storage／CVT 添字、
  非 exact `MUL`／`DIV`・`ODD`／`EVEN`・`ROUND`／
  `NROUND` 由来の添字・点番号、両枝不一致・深さ不一致
  合流・片枝のみ・呼出・ジャンプ後に証明が切れる形、
  未知 loop の点群、入口・他コンポーネントから持ち越さ
  れる ZP/RP/loop 状態下の保持 Zone 0 参照、動的 IDEF
  以後の復号、IDEF 再定義 opcode の使用箇所の復号・
  再定義 opcode 越しの添字・点番号、直接 Payload の
  Zone 0 参照／Storage／CVT 添字（呼出側申告の範囲）。
- 動的・範囲外・同一セグメントのジャンプ後・呼出越し・
  再定義 opcode 越しの保持 FDEF ID（新規関数が無い場合の
  その宣言不足、`keep-append` で新規関数を足す場合の保持
  `fpgm` 証明不能 FDEF は TH073）、警告付き保持命令列と
  関数本体ピーク＋呼出深度合成の保持スタックピーク、
  直接 Program API の raw CVT 参照、CVTパディング＋
  TH105規範の本文明記（変更履歴45が唯一の記述）。
- 負の定数CVT添字と上界の証明できない動的CVT添字
  （生成側）、`MPS`／`GETINFO`／`GC`／`MD`／`RS`／
  `RCVT`由来と`MPPEM`そのもの（上界なし）の区間証明
  できない動的点番号、暗黙極値の大きさに依存する端、
  巻き戻り・中間積溢れを排除できない`ADD`／`SUB`／
  `MUL`、被除数が未証明な`DIV`・符号未証明の除数、
  証明できないRP間接参照（glyph入口RP、glyphの
  片枝のみSRP合流等）のZone 0計上、上界が65,534を
  超える形の頭打ち分。
- 入口に依存する単独raw、入口未証明経路
  （保持prep上のglyph等）の単独ブロック、
  ws_guard / analyze_raw_accessの入口
  loop=1・入口深度前提、generate型由来解析の
  入口loop未証明形、単点クランプの無い
  SROUND下/同点ODD・EVEN（個数）、
  ROUND/NROUND由来個数、非exact MUL/DIVの
  正確値、CEILING溢れ域の値、証明不能推移
  呼出may合流、到達不能入れ子ブロック入口
  証明、tz_*最終値、注釈なし素通り（後方
  互換のため意図的維持、strict_typesあり）、
  型証明不能WS[]、保持上限超過。stackpeakは
  上位4要素の区間とwidening閾値の範囲での
  推定であり、丸めモードは追跡しない。
  maxZonesが要求0でも2（Standalone）と
  maxFunctionDefs下限80の安全側過剰、輪郭・
  点数系フィールドが実態より小さい破損Modify
  入力の保持（仕様5.7.8で保持可）は残る。
- UNINTEGRATED 3件はFAIL維持。GA・凍結・
  完了宣言なし。rc64凍結版は不変。

## 疑い直す条件

- 保持コードの宣言修復ではなく破損入力として診断する
  裁定が出た場合（現行はcompiler48〜52と同形に宣言を
  実態へ上げる）。
- 入口・コンポーネント跨ぎのZP/RP/loop状態（保持
  prep出口、呼出先の状態要約）を保持解析へ持ち込む
  判断が出た場合。
- IDEF再定義opcodeの使用箇所を復号して数える判断が
  出た場合（現行は再定義され得るopcodeを計上から
  外す）。
- 非 exact MUL/DIV・ODD/EVEN・ROUND/NROUND 由来値を
  区間・丸め状態追跡で数える判断が出た場合（現行は
  exact な定数だけを数える）。
- CVT規範の本文明記を生成表再生成と一体で行う判断が
  出た場合。
- 輪郭・点数系フィールドの実態再計算をModifyで必須化
  する裁定が出た場合。
