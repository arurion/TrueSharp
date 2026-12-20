# コンパイラ第五十二弾 系統A 報告（2026-12-20）

K05残FAIL縮小。残FAIL「非exact MUL/DIV・ODD/EVEN・
ROUND/NROUND由来、両枝不一致・呼出/ジャンプ越し、
入口/呼出越しZP/RP/loop等」のうち、保持コード資源走査と
保持FDEF ID証明へ生成側（compiler41–45）と同一規則の
証明区間 `[lo, hi]` を配線し、上界だけ証明できる添字・
点番号と単点へ潰れる区間の状態値・IDを計上・確定できる
ようにした。GA・凍結・完了宣言ではない。UNINTEGRATED
3件ほか既知残FAILは未解消（FAIL表示を維持）。rc64凍結ZIP
SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を着手時・完了時に照合した。`ga-lean/`には触れて
いない（仕様編集に伴い生成表はstaleで、再生成・syncは
統合側）。STATUS.md・README・朝統合報告・ZIP・git pushは
統合担当に残す。注釈なし素通りは意図的維持のまま、serif系
TH067緩和はユーザー裁定が必要なため触れていない。

## 発見（是正前の実測）

- 生成側 `asm`／`raw` 解析は compiler41–45 で証明区間を
  持ち、上界が証明できる動的点番号・単点個数を計上・解決
  するのに、保持側の2走査（`_scan_constant_resources`
  compiler50/51/53、`_scan_fdef_ids` compiler52）は定数
  exact のみだった。規則乖離が根本原因である。
- 次はいずれも要求量0で、宣言不足のまま受理・生成されて
  いた: 両枝不一致 `PUSH 100／99` 合流の `RS`（宣言1）、
  `ODD` 由来 `RS`、`MIN(MPPEM,100)` の `RS`、
  `MIN(ROUND[0],100)` の `RCVT`（cvt 1件）、
  `MAX(MIN(NROUND[0],100),0)` の `RCVT`、非exact
  `MUL`（100×63/64、商範囲上界99）の `RS`。
  Storage/CVTは割当ベースも宣言値から決まるため、新規
  割当が保持スロット／エントリへ重なり得た。
- Zone 0側も同形だった: 両枝 `SZP2=0/1`・片枝のみ
  `SZP2=0`・`ODD` 由来 `SZP2` の `GC` 点100、単点
  `SLOOP`（`MAX(MIN(MPPEM,2),2)`）の `FLIPPT` 点群、
  未知 `loop` 消費後（`loop=1` へ戻る）の `FLIPPT` 点100、
  両枝 `RP0=100/99` の `MDRP` 間接参照はいずれも
  `maxTwilightPoints=0`・`maxZones=1` のまま出力された。
- 単点区間の `IDEF` opcode（`MAX(MIN(MPPEM,0x60),0x60)`）は
  動的扱いで他命令列のZone 0計上を全面停止し、単点区間の
  保持 `FDEF` ID 100（`MAX(MIN(MPPEM,100),100)`）は証明
  できず `maxFunctionDefs=1` のまま出力された
  （keep-appendで新規関数を足す場合は衝突しない形でも
  TH073になり得た）。

## 是正内容

- `modify/modify_proto.py` に証明区間規則 `_interval_fixed`
  （と平坦丸め `_round_value`／`_ROUND_MODES`）を追加した。
  生成側 `storage_plan._ml_interval_fixed` の複写で
  （modify_protoはstorage_planへ依存しないため複写し、
  一致は新規テストが照合する）、`ABS`／`NEG` の `-2^31`
  単点だけは `_fold_unary` に合わせて複写元より厳しく
  未証明とする。`ODD`／`EVEN` は `[0,1]`、列内setterで
  証明できた平坦丸めモード下で同点でなければ単点。
  `ROUND`／`NROUND` 自体はエンジン補償が固定されないため
  未証明のままで、クランプで上界が証明できる場合だけ
  要求量へ入る。`MPPEM` の下界0（仕様7.3.4節1項）は
  呼出側が与え、`MPS`／`GETINFO`／`GC`／`MD`／`RS`／
  `RCVT`／`DEPTH` は未証明のまま。
- 両走査のスタック要素を証明区間とし（exactは単点区間）、
  資源要求量は証明済み上界 `hi` で数え、`FDEF` ID・
  `IDEF` opcode・デルタ個数・`MINDEX` 添字等の確定が
  要る箇所は単点区間だけを確定とする（非単点IDは上界が
  証明できても確定とせず、衝突判定の誤拒否を増やさない）。
  分岐合流は区間和集合とし、深さ不一致合流は従来どおり
  捨てる。有界 `CINDEX` は候補全ての区間和集合とする。
- 資源走査の状態は、ZPを明示 `SZP*` で証明できる可能集合
  （`{0}`／`{1}`／`{0,1}`。区間が `[0,1]` 内に収まる
  場合だけ証明し、未知・範囲外を含む値は未知として
  計上しない）、RP／loopを証明済み有限上界の最大、
  平坦丸めモードを列内setter証明分だけ追跡する。分岐
  合流は可能集合の和集合・上界の最大とし、片枝のみの
  `SZP2=0` や両枝 `0/1` でもZone 0参照を数える。
  `loop` 消費命令の後は `loop=1` へ戻るため、未知
  `loop` の消費後でも次の点群を数える（入口 `loop`
  自体は仮定しない。点群計上は追跡できている点の範囲に
  抑え、上界が大きくても走査量は増えない）。
- 入口スタック・入口ZP/RP/loop/丸めは仮定せず未知のまま。
  呼出・ジャンプ・再定義opcodeの実行で状態証明は切れる。
  診断・誤拒否の追加は無い。宣言が実態以上の正常入力では
  何も変わらない。

## 生成バイト

- 変化は、今回証明できるようになった保持添字・点番号・
  保持FDEF IDが宣言／割当ベースを超える形の
  `maxp.maxStorage`／`maxTwilightPoints`／`maxZones`／
  `maxFunctionDefs`・`cvt ` 件数（0パディング）・新規
  Storage/CVT/関数割当位置（とチェックサム）に限定される。
  宣言が実態以上の正常入力は不変。
- 分類不変形は compiler40/41 のピンでハッシュ一致:
  Standalone単独SHP1 `a3b67c187929913b`、Alignのみ
  `9d2643200f39f2b7`、Modify既定SHP1出力
  `53c105f0ba31503a`。DejaVuSansの保持要求量は
  (storage 148, cvt 254, twilight 0) で宣言
  (153, 255, 16) 以下であり、過大計上は無い。システム
  フォント1,874件（glyf付きTTF）の保持要求量も全件
  宣言以下だった。
- 旧期待追随: `modify/test_compiler53_k05.py` の3形
  （非exact MUL RS・ODD由来RS・両枝不一致RS）を残FAIL
  期待から区間上界の宣言修復期待へ追随し、同3形の単体
  zero期待は新規スイートへ移管した（62/62。理由コメント
  付き、期待緩和ではなく計上強化）。
  `modify/test_compiler51_k05.py` の片枝のみSZP2=0合流後
  GC点100も要求0から101へ追随した（50/50、同上）。

## テスト

- 新規 `modify/test_compiler54_k05.py` 64/64 PASS
  （分母は本スイート64件のみ）。保持prep/glyph/fpgmの
  両枝不一致RS・MIN(MPPEM,100) RS・MIN(ROUND,100) RCVT
  パディング・両枝SZP2 GC・loopリセットFLIPPT・単点
  クランプFDEFの宣言修復、新規大域／tokenの割当ベース
  衝突回避、単点IDEF opcodeの確定と当該opcode遮断、
  宣言以上不変、証明不能9形の残FAIL維持、区間計上の
  単体証明（storage 12形＋cvt 3形＋twilight 12形＋
  丸めモード2形）、FDEF ID単点確定／非単点残FAIL 6形、
  区間規則のstorage_plan複写一致、DejaVu要求量<=宣言、
  分類不変ハッシュ3件を含む。
- 関連回帰35スイートを逐次実行し全て exit 0（分母は各
  スイート単独、合算しない）: compiler54 64/64、
  53 62/62、52 60/60、51 50/50、50 25/25、49 26/26、
  48 19/19、47 18/18、46 30/30、45 45/45、44 54/54、
  43 52/52、42 69/69、41 53/53、40 67/67、39 33/33、
  38 46/46、k05_modify_api 110/110、k05_modify_types
  49/49、storage_plan 39/39、stackpeak 55/55、
  test_modify 74/74、integration3 31/31、gs_errata
  （fails=0）、compiler2_replace 42/42、
  d03_shadow_modify 78/78、round5_zero_contour 25/25、
  round6_k06 39/39、compiler8_cjk_perf 29/29、
  compiler9_save_perf 34/34、kit/patched/test_fullpath3
  （exit 0、UNINTEGRATEDのFAIL表示は維持）、
  kit/patched/test_storage_accounting 24/24、
  kit/patched/test_k05_typecheck（exit 0、UNINTEGRATED
  表示維持）、test_compiler4 35/35、
  test_compiler5_refs 25/25。
  受け入れ31件は統合側で実行（本報告では合算しない）。

## 仕様・文書

- 仕様は変更履歴54追記のみ、条項新設なし、
  MUST行300・出現423不変を実測。編集後仕様SHA-256
  `f60dce4b18babb64aa0619246fb10f646b765481d6b6e63a50547bce5b42e4a9`。系統Bの生成表は旧仕様ハッシュで
  生成されているため、統合時に再生成・syncが必要である
  （変更履歴追記のみのため条項・候補集合の変化は想定
  しないが、統合時に要確認）。CVT規範の本文明記は
  生成表再生成と一体で判断する課題として残置した。
- `modify/modify-profile.md` の compiler53 文の後に
  compiler54 追随文を追加した。

## 変更ファイル

- `modify/modify_proto.py`
- `modify/test_compiler54_k05.py`（新規）
- `modify/test_compiler53_k05.py`（旧期待追随3形、理由
  コメント付き）
- `modify/test_compiler51_k05.py`（旧期待追随1形、理由
  コメント付き）
- `spec/truesharp-spec-7.1.0-rc1-draft.md`（変更履歴54）
- `modify/modify-profile.md`（追随）
- `reports/compiler54-residual.md`（本報告）

## 残FAIL

- 上界の証明できない動的・負・65,535以上の保持点番号／
  Storage／CVT添字、`ROUND`／`NROUND` 自体由来の
  添字・点番号、深さ不一致合流・片枝のみの深さ変化・
  呼出・ジャンプ後に証明が切れる形、入口・他コンポー
  ネントから持ち越されるZP/RP/loop/丸め状態下の保持
  Zone 0参照、未知loopの最初の点群、動的IDEF以後の
  復号、IDEF再定義opcodeの使用箇所の復号・再定義
  opcode越しの添字・点番号、直接PayloadのZone 0参照／
  Storage／CVT添字（呼出側申告の範囲）。
- 非単点・動的・範囲外・同一セグメントのジャンプ後・
  呼出越し・再定義opcode越しの保持FDEF ID（新規関数が
  無い場合のその宣言不足、`keep-append` で新規関数を
  足す場合の保持 `fpgm` 証明不能FDEFはTH073）、警告付き
  保持命令列と関数本体ピーク＋呼出深度合成の保持
  スタックピーク、直接Program APIのraw CVT参照、
  CVTパディング＋TH105規範の本文明記（変更履歴45が
  唯一の記述）。
- 負の定数CVT添字と上界の証明できない動的CVT添字
  （生成側）、`MPS`／`GETINFO`／`GC`／`MD`／`RS`／
  `RCVT`由来と`MPPEM`そのもの（上界なし）の区間証明
  できない動的点番号、暗黙極値の大きさに依存する端、
  巻き戻り・中間積溢れを排除できない`ADD`／`SUB`／
  `MUL`、被除数が未証明な`DIV`・符号未証明の除数、
  証明できないRP間接参照（glyph入口RP等）のZone 0
  計上、上界が65,534を超える形の頭打ち分。
- 入口に依存する単独raw、入口未証明経路（保持prep上の
  glyph等）の単独ブロック、ws_guard / analyze_raw_accessの
  入口loop=1・入口深度前提、generate型由来解析の入口
  loop未証明形、単点クランプの無いSROUND下/同点ODD・
  EVEN（個数）、ROUND/NROUND由来個数、非exact MUL/DIVの
  正確値、CEILING溢れ域の値、証明不能推移呼出may合流、
  到達不能入れ子ブロック入口証明、tz_*最終値、注釈なし
  素通り（後方互換のため意図的維持、strict_typesあり）、
  型証明不能WS[]、保持上限超過。stackpeakは上位4要素の
  区間とwidening閾値の範囲での推定であり、丸めモードは
  追跡しない。maxZonesが要求0でも2（Standalone）と
  maxFunctionDefs下限80の安全側過剰、輪郭・点数系
  フィールドが実態より小さい破損Modify入力の保持
  （仕様5.7.8で保持可）は残る。
- UNINTEGRATED 3件はFAIL維持。GA・凍結・完了宣言なし。
  rc64凍結版は不変。

## 疑い直す条件

- 保持コードの宣言修復ではなく破損入力として診断する
  裁定が出た場合（現行はcompiler48〜53と同形に宣言を
  実態へ上げる）。
- 入口・コンポーネント跨ぎのZP/RP/loop/丸め状態（保持
  prep出口、呼出先の状態要約）を保持解析へ持ち込む
  判断が出た場合。
- IDEF再定義opcodeの使用箇所を復号して数える判断が
  出た場合（現行は再定義され得るopcodeを計上から外す）。
- 非単点FDEF IDの上界をBaseFDEF・maxFunctionDefsへ
  反映する判断が出た場合（現行は衝突判定の誤拒否を
  避けるため単点のみ確定とする）。
- CVT規範の本文明記を生成表再生成と一体で行う判断が
  出た場合。
- 輪郭・点数系フィールドの実態再計算をModifyで必須化
  する裁定が出た場合。
