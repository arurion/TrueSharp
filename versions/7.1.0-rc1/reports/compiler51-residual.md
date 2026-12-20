# コンパイラ第四十九弾 系統A 報告（2026-12-20）

K05残FAIL縮小。compiler50で「保持 Zone 0 点の
`maxTwilightPoints` 反映（実測済み・未是正）」と残された
安全側でない既存受理を再現確認し是正した。
GA・凍結・完了宣言ではない。UNINTEGRATED 3件ほか
既知残FAILは未解消（FAIL表示を維持）。rc64凍結ZIP
SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を着手時・完了時に照合した。`ga-lean/`には
触れていない（仕様編集に伴い生成表はstaleで、
再生成・syncは統合側）。ZIP・push・統合回帰・
STATUS/README/朝統合報告の更新は統合側に残す。
注釈なし素通りは意図的維持のまま、serif系TH067緩和は
ユーザー裁定が必要なため触れていない。

## 発見（是正前の実測）

- `SZP2=0`＋点100の `GC` を含む保持 `prep`／グリフ／
  `fpgm` に `maxTwilightPoints=0`・`maxZones=1` で
  整列のみを足すと、いずれも受理・生成され出力宣言は
  0/1のままだった。VMがtwilight zoneを確保しないまま
  Zone 0点100を参照し得る形であり、compiler48
  `maxZones`・50保持宣言整合と同形の出力欠落である。
  候補は解消済みでも不成立でもなかったため、次点候補
  への切替はしていない。

## 是正内容

- `modify/modify_proto.py` の定数資源走査
  `_scan_constant_resources` にZP0/1/2・RP0/1/2・
  `loop`の証明状態追跡を追加し、保持Zone 0要求量を
  数える。入口状態は仮定せず未知とし、明示`SZP*`で
  該当Zoneレジスタが0と証明でき、点番号が非負定数の
  参照だけを算入する。対象は仕様5.2節3項の直接ポップ
  引数（`MDAP`／`MIAP`／`UTP`／`MDRP`／`MIRP`／
  `MSIRP`／`GC`／`SCFS`／`ALIGNPTS`／`MD`／
  `SPVTL`／`SFVTL`／`SDPVTL`／`ISECT`）、
  `FLIPRGON`／`FLIPRGOFF`（両端定数で空でない範囲）、
  `DELTAP`の点、定数`loop`の点群（`SHP`／`SHPIX`／
  `IP`／`ALIGNRP`／`FLIPPT`、消費後は`loop=1`）、
  追跡中RPの間接参照（`MDRP`／`MIRP`／`MSIRP`／
  `ALIGNRP`のRP0、`SHP[1]`／`SHC[1]`／`SHZ[1]`／
  `IP`のRP1、`SHP[0]`／`SHC[0]`／`SHZ[0]`／`IP`の
  RP2）で、`SRP*`・`MDAP`／`MIAP`・
  `MDRP`／`MIRP`／`MSIRP`によるRP更新も追跡する。
  要求量は点番号+1を65,535で頭打ちとする。
- 分岐合流では両枝で一致する状態だけを保持し、呼出・
  ジャンプ・再定義opcodeの実行・動的デルタ個数では
  状態を未知化する。`FDEF`／`IDEF`本体は入口未知の
  新セグメントとして走査し、定義自体は外側状態を
  変えない。動的点番号、未知`loop`の点群、入口・他
  コンポーネントから持ち越される状態下の参照は
  数えない。
- 保持コードまたは適用されるPayloadの`IDEF`で再定義
  され得るopcodeは標準の意味を証明できないため
  Zone 0計上から外し、動的`IDEF`・`PUSH`系／`IDEF`
  自体の再定義がある場合は計上自体を止める（使用箇所
  の復号は残FAILのまま。Storage/CVT計上は従来どおり）。
- `apply_modify` で出力`maxTwilightPoints`を既存宣言・
  生成要求量（Payload申告）・保持要求量の最大とし、
  結果が正なら既存連動で`maxZones=2`になる。破棄
  される保持コード（`prep=replace`、対象グリフの旧
  命令）は数えない。診断追加は無い。
- 実フォントではDejaVuSansの証明できる保持要求量は
  0で宣言16以下、DejaVu系8書体いずれも要求0だった
  （実使用は入口・呼出越しの状態に依存する形で残FAIL
  側）。保持要求量の走査はDejaVuSansで約0.11秒
  （1回、ピーク走査込み）だった。

## 生成バイト

- 変化は宣言が保持Zone 0実使用より小さい形の
  `maxp.maxTwilightPoints`／`maxZones`（とチェック
  サム）のみに限定される。宣言が実態以上の正常入力は
  不変。
- 分類不変形はcompiler40/41のピンでハッシュ一致:
  Standalone単独SHP1 `a3b67c187929913b`、Alignのみ
  `9d2643200f39f2b7`、Modify既定SHP1出力
  `53c105f0ba31503a`。
- 旧期待追随: なし。

## テスト

- 新規`modify/test_compiler51_k05.py` 50/50 PASS
  （分母は本スイート50件のみ）。保持prep/glyph/fpgm
  の宣言修復、宣言以上不変、Payload申告との最大、
  破棄分不算入、入口未知・`SZP2=1`・上書き・動的
  SZP／動的点・負点・呼出後・未知loopの不算入、
  IF両枝／片枝／枝内、FDEF本体と外側状態保持、
  RP間接参照とRP更新、loop点群・SHPIX・DELTAP・
  FLIPRGON範囲、直接点参照のZone対応13形、点65534
  の頭打ち、他コンポーネント／動的／PayloadのIDEF
  再定義不算入、DejaVu宣言以下、分類不変ハッシュ
  3件を含む。
- 関連回帰を逐次実行し全てexit 0（分母は各スイート
  単独、合算しない）: compiler51 50/50、50 25/25、
  49 26/26、48 19/19、47 18/18、46 30/30、
  45 45/45、44 54/54、43 52/52、42 69/69、
  41 53/53、40 67/67、39 33/33、38 46/46、
  k05_modify_api 110/110、k05_modify_types 49/49、
  storage_plan 39/39、stackpeak 55/55、
  test_modify 74/74、integration3 31/31、
  gs_errata（fails=0）、compiler2_replace 42/42、
  d03_shadow_modify 78/78、round5_zero_contour
  25/25、round6_k06 39/39、compiler8_cjk_perf
  29/29、compiler9_save_perf 34/34、
  kit/patched/test_fullpath3（43/43、exit 0、
  UNINTEGRATEDのFAIL表示は維持）、
  kit/patched/test_storage_accounting 24/24、
  kit/patched/test_k05_typecheck（154/154、
  exit 0、UNINTEGRATED表示維持）。
  受け入れ31件は統合側で実行（本報告では合算
  しない）。

## 仕様・文書

- 仕様は変更履歴51追記のみ、条項新設なし、
  MUST行300・出現423不変を実測。編集後仕様
  SHA-256
  `019cbbd646b54698413e23beaa620db7e8dc51b8c4ab1370683d334d00658243`。
  系統Bの生成表は旧仕様ハッシュで生成されて
  いるため、統合時に再生成・syncが必要である
  （変更履歴追記のみのため条項・候補集合の
  変化は想定しないが、統合時に要確認）。
- `modify/modify-profile.md`のcompiler50文の後に
  compiler51追随文を追加。

## 変更ファイル

- `modify/modify_proto.py`
- `modify/test_compiler51_k05.py`（新規）
- `spec/truesharp-spec-7.1.0-rc1-draft.md`（変更履歴51）
- `modify/modify-profile.md`（追随文）
- `reports/compiler51-residual.md`（本報告）

## STATUS/README追随文案（統合側用）

- STATUS 第四十九弾・系統A: 「K05残FAIL縮小
  （保持Zone 0点のmaxTwilightPoints反映是正。
  SZP2=0＋GC点100を含む保持prep/glyph/fpgmに
  maxTwilightPoints=0・maxZones=1でも宣言0/1のまま
  受理・生成されていた形を、保持命令列内で明示SZP*に
  よりZone=0と定数点番号が証明できる範囲だけ数えて
  出力宣言を実態まで上げるよう是正。入口状態は仮定
  せず、証明が切れる形・動的点番号・IDEF再定義され
  得るopcodeは数えない。宣言が実態以上の正常入力は
  バイト不変、診断追加なし。50/50、旧期待追随なし、
  分類不変形ハッシュ一致。入口・呼出越し状態下の
  保持Zone 0参照等は残FAIL）」
- README残FAIL一覧への追記は不要（型検査の
  素通り項の範囲は不変）。

## 残FAIL

- 入口・他コンポーネントから持ち越されるZP/RP/loop
  状態下の保持Zone 0参照（保持prep出口上のグリフ、
  呼出先で設定されるZone等）、動的・負・65,535以上
  の保持点番号、分岐合流・呼出・ジャンプ後に証明が
  切れる形、未知loopの点群、IDEF再定義opcodeの
  使用箇所の復号、直接PayloadのZone 0参照（呼出側
  申告`max_twilight`の範囲）。
- 動的・負・65,535以上の定数Storage/CVT添字、
  警告付き保持命令列と関数本体ピーク＋呼出深度合成の
  保持スタックピーク、直接PayloadのStorage/CVT添字
  （呼出側申告の範囲）、直接Program APIのraw CVT
  参照、CVTパディング＋TH105規範の本文明記（変更履歴
  45が唯一の記述）。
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
  証明できない保持FDEF ID（動的ID等）の
  maxFunctionDefs反映も残る（確定IDのみ反映。
  新規関数がある場合は従来どおりTH073で止まる）。
- UNINTEGRATED 3件はFAIL維持。GA・凍結・
  完了宣言なし。rc64凍結版は不変。

## 疑い直す条件

- 保持コードの宣言修復ではなく破損入力として
  診断する裁定が出た場合（現行はcompiler48〜50と
  同形に宣言を実態へ上げる）。
- 入口・コンポーネント跨ぎのZP/RP/loop状態（保持
  prep出口、呼出先の状態要約）を保持解析へ持ち込む
  判断が出た場合。
- IDEF再定義opcodeの使用箇所を復号して数える判断が
  出た場合（現行は再定義され得るopcodeを計上から
  外す）。
- 輪郭・点数系フィールドの実態再計算をModifyで
  必須化する裁定が出た場合（複合グリフの
  平坦化点数・深さ計算と破損入力のバイト変化が
  伴う）。
- CVT規範の本文明記を生成表再生成と一体で
  行う判断が出た場合。
- 負・無界CVT添字の実行時挙動が文面で
  一意化され、ガード挿入や診断へ寄せられる
  ようになった場合。
