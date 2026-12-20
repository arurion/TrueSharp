# コンパイラ第四十六弾 系統A 報告（2026-12-20）

K05残FAIL縮小。資源計上の対称性監査の続きとして
maxp他フィールドを照合し、安全側でない既存受理
「ModifyのmaxZones出力欠落」を発見し是正した。
GA・凍結・完了宣言ではない。UNINTEGRATED 3件ほか
既知残FAILは未解消（FAIL表示を維持）。rc64凍結ZIP
SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を着手時・完了時に照合した。`ga-lean/`には
触れていない（仕様編集に伴い生成表はstaleで、
再生成・syncは統合側）。ZIP・push・統合回帰・
STATUS/README/朝統合報告の更新は統合側に残す。

## 選定理由と調査範囲

- 指示どおり資源計上の対称性監査をmaxp他フィールド
  （maxStorage／maxStackElements／maxInstructionDefs／
  maxSizeOfInstructions／maxZones／maxPoints／
  maxContours／maxCompositePoints／
  maxCompositeContours／maxComponentElements／
  maxComponentDepth／numGlyphs）へ広げ、Standalone
  （`kit/patched/fullfont.py`＋`fullpath.py`
  `_synthesize_tables`）とModify
  （`modify/modify_proto.py` `apply_modify`）の計上と
  出力を照合した。
- Standaloneは整合: maxStorage=生成量、
  maxStackElements=max(32, peak)、maxInstructionDefs=0
  （IDEFはTH115で出ない）、maxSizeOfInstructions=
  グリフ命令列最大長（prep/fpgm不算入）、maxZones=2、
  maxTwilightPoints=解析値、maxPoints/maxContours=
  実輪郭最大（.notdef 8点2輪郭含む）、複合系・
  コンポーネント系=0（複合グリフを出さない）、
  maxFunctionDefsはcompiler47で是正済み。
- Modifyも大半は整合: maxFunctionDefs=
  max(既存値, BaseFDEF+新規)／Replaceは新規側、
  maxStorage=BaseStorage+新規（既存値以上）、
  maxStackElements=max(既存値, 合成peak)、
  maxSizeOfInstructions=全グリフ命令列の再計算
  （輪郭数0保持命令含む）、輪郭・点数系と
  maxInstructionDefsは輪郭不変のため既存値保持
  （仕様5.7.8。実態より小さい破損入力の保持は
  同節で保持可・実態合わせは任意のため残FAIL側に
  明記）、maxTwilightPoints=max(既存値, 要求量)。
- 唯一欠けていたのがmaxZonesで、既存値の素通し
  だった。

## 発見（是正前の実測）

- 仕様5.2節の式は
  `maxZones = 2 (maxTwilightPoints>0) / 1 (=0)`、
  5.7.8節は「maxStackElements、maxTwilightPoints、
  maxZones: 生成コードの要求量と既存値の大きい方
  （Keep時）」と定める。ところが`apply_modify`は
  `maxTwilightPoints = max(既存値, payload.max_twilight)`
  と上げるだけでmaxZonesを触らなかった。
- maxZones=1・maxTwilightPoints=0の小フォント入力へ
  Zone 0点100参照（`SZP2; PUSHB 100; GC`、要求101点）
  をModifyソース経路で足すと受理・生成され、出力は
  `maxTwilightPoints=101`なのに`maxZones=1`のまま
  だった。maxZones=0入力でも0のまま、既存
  maxTwilightPoints=16・maxZones=1の不整合入力も
  そのまま伝播した。VMがtwilight zoneを確保しない
  ままZone 0を参照し得る安全側でない既存受理で、
  Zone 0点（compiler40）・CVT添字（compiler46）・
  maxFunctionDefs（compiler47）と同形の計上済み
  資源の出力欠落。
- StandaloneはmaxZones=2固定で過少ではなかった
  （twilight=0でも2の安全側過剰）。

## 是正内容

- `modify/modify_proto.py`の`apply_modify`で、
  maxTwilightPoints確定直後に連動させる: 結果の
  twilightが正なら`maxZones=2`、0なら既存値を
  1..2へ正規化（`min(2, max(1, 既存値))`）。
- twilight=0で既存1・2はそのまま残すため正常な
  入力の生成バイトは不変。0や3以上の破損値は
  仕様の「常に1または2」へ直す。診断追加・
  誤拒否追加なし。直接Payload API
  （`Payload.max_twilight`明示）も同じ適用段で
  連動する。
- Standalone・直接Program APIの要求量算定は
  変更しない。

## CVT規範の本文明記

- 本弾でも行わない（義務条項数とK08生成表へ影響
  するため）。変更履歴48に判断維持を明記し、
  本文明記は生成表再生成と一体で判断する次弾
  以降の課題として残置。

## 生成バイト

- 変化は、入力maxZonesが結果twilightと不整合な形
  （twilight>0でzones!=2、twilight=0でzonesが
  1..2の外）の`maxp.maxZones`（とチェックサム）のみ
  に限定される。
- 分類不変形はcompiler40/41のピンでハッシュ一致:
  Standalone単独SHP1 `a3b67c187929913b`、Alignのみ
  `9d2643200f39f2b7`、ZP=1のGC `51dd492be1a4b661`、
  Modify既定SHP1出力 `53c105f0ba31503a`。
- 旧期待追随: なし。

## テスト

- 新規`modify/test_compiler48_k05.py` 19/19 PASS
  （分母は本スイート19件のみ）。Modifyマトリクス
  11形（zones/twi入力×要求有無、破損値0/5含む）・
  直接Payload連動・Standalone zones/twiと他
  フィールド整合・Modify他フィールド保持/再計算・
  分類不変ハッシュ4件を含む。
- 関連回帰を逐次実行し全てexit 0（分母は各
  スイート単独、合算しない）: compiler48 19/19、
  47 18/18、46 30/30、45 45/45、44 54/54、
  43 52/52、42 69/69、41 53/53、40 67/67、
  39 33/33、38 46/46、k05_modify_api 110/110、
  k05_modify_types 49/49、storage_plan 39/39、
  stackpeak 55/55、test_modify 74/74、
  integration3 31/31、gs_errata（fails=0）、
  compiler2_replace 42/42、d03_shadow_modify
  78/78、round5_zero_contour 25/25、
  round6_k06 39/39、kit/patched/test_fullpath3
  （exit 0、UNINTEGRATEDのFAIL表示は維持）、
  kit/patched/test_storage_accounting 24/24、
  kit/patched/test_k05_typecheck（exit 0、
  UNINTEGRATED表示維持）。
  受け入れ31件は統合側で実行（本報告では合算
  しない）。

## 仕様・文書

- 仕様は変更履歴48追記のみ、条項新設なし、
  MUST行300・出現423不変を実測。編集後仕様
  SHA-256
  `163fb9c1d1f3b64e7276d56cedc27fe75dd8b9e78263dbaee5b2595e74317970`。
  系統Bの生成表は旧仕様ハッシュで生成されて
  いるため、統合時に再生成・syncが必要である
  （変更履歴追記のみのため条項・候補集合の
  変化は想定しないが、統合時に要確認）。
- `modify/modify-profile.md`のcompiler47文の後に
  compiler48追随文を追加。

## 変更ファイル

- `modify/modify_proto.py`
- `modify/test_compiler48_k05.py`（新規）
- `spec/truesharp-spec-7.1.0-rc1-draft.md`（変更履歴48）
- `modify/modify-profile.md`（追随文）
- `reports/compiler48-residual.md`（本報告）

## STATUS/README追随文案（統合側用）

- STATUS 第四十六弾・系統A: 「K05残FAIL縮小
  （ModifyのmaxZones出力欠落の是正。maxp他
  フィールドの対称性監査で、Modifyが
  maxTwilightPointsを上げてもmaxZonesを素通し
  しており、maxZones=1入力へZone 0要求101点を
  足してもmaxZones=1のまま受理・生成されていた
  安全側でない既存受理を、結果twilight>0で
  maxZones=2・=0で1..2正規化へ是正。正常入力は
  バイト不変、診断・誤拒否追加なし。19/19、
  旧期待追随なし、分類不変形ハッシュ一致）」
- README残FAIL一覧への追記は不要（型検査の
  素通り項の範囲は不変）。

## 残FAIL

- 負の定数CVT添字と上界の証明できない動的
  CVT添字（計上不能、未定義動作範囲）、
  直接Program APIのraw CVT参照（出力指定
  そのものとしてパディングなし）、CVT
  パディング＋TH105規範の本文明記（変更履歴
  45が唯一の記述）。
- `MPS`／`GETINFO`／`GC`／`MD`／`RS`／
  `RCVT`由来と`MPPEM`そのもの（上界なし）の
  区間証明できない動的点番号、暗黙極値の
  大きさに依存する端、巻き戻り・中間積溢れを
  排除できない`ADD`／`SUB`／`MUL`、被除数が
  未証明な`DIV`・符号未証明の除数、証明
  できないRP間接参照（glyph入口RP、glyphの
  片枝のみSRP合流等）のZone 0計上、上界が
  65,534を超える形の頭打ち分。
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
  maxZonesが要求0でも2（Standalone）、
  maxFunctionDefsが要求80以下でも80である点は
  仕様式に対する安全側過剰として残る。
  輪郭・点数系フィールド（maxPoints等）が
  実態より小さい破損Modify入力は、仕様5.7.8で
  既存値保持可・実態合わせは任意のため保持の
  まま残る。
- UNINTEGRATED 3件はFAIL維持。GA・凍結・
  完了宣言なし。rc64凍結版は不変。

## 疑い直す条件

- maxZonesの安全側過剰（Standalone要求0でも2）を
  仕様式どおりの正確値へ寄せる裁定が出た場合
  （生成バイトとハッシュピンの追随が必要）。
- 輪郭・点数系フィールドの実態再計算をModifyで
  必須化する裁定が出た場合（複合グリフの
  平坦化点数・深さ計算と破損入力のバイト変化が
  伴う）。
- CVT規範の本文明記を生成表再生成と一体で
  行う判断が出た場合。
- 負・無界CVT添字の実行時挙動が文面で
  一意化され、ガード挿入や診断へ寄せられる
  ようになった場合。
