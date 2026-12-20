# コンパイラ第四十八弾 系統A 報告（2026-12-20）

K05残FAIL縮小。資源計上の対称性監査を保持コードの
実使用へ広げ、安全側でない既存受理「宣言が保持実使用
より小さい破損入力の素通し」を発見し是正した。
GA・凍結・完了宣言ではない。UNINTEGRATED 3件ほか
既知残FAILは未解消（FAIL表示を維持）。rc64凍結ZIP
SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を着手時・完了時に照合した。`ga-lean/`には
触れていない（仕様編集に伴い生成表はstaleで、
再生成・syncは統合側）。ZIP・push・統合回帰・
STATUS/README/朝統合報告の更新は統合側に残す。

## 選定理由と調査範囲

- 指示どおり資源計上の対称性監査の続きとして、
  compiler40 Zone 0・46 CVT・47 `maxFunctionDefs`・
  48 `maxZones`・49 keep分岐と同形の欠落を、
  `maxp` 他フィールド（`maxStorage`／
  `maxStackElements`／`maxInstructionDefs`／
  `maxSizeOfInstructions`／`maxTwilightPoints`）と
  `cvt ` 件数の Standalone/Modify・keep/keep-append/
  replace 各経路で照合した。
- Standalone は生成要求量が出力へ反映され、
  `maxSizeOfInstructions` は Modify でも全グリフ
  再計算済みだった。欠けていたのは Modify で保持
  コードの実使用が宣言を超える場合の整合であり、
  宣言だけでなく割当ベース（`BaseStorage`／
  `BaseCVT`）も宣言値から決まるため、新規割当が
  保持スロット／エントリへ重なり得た。
- 保持 Zone 0 点の `maxTwilightPoints` 反映も
  同形で実測できた（下記）が、ZP/RP 状態解析が
  要るため本弾では是正せず残FAILに明記する。
- CVT規範の本文明記は義務条項数とK08生成表へ
  影響するため本弾でも行わず、変更履歴50に明記して
  生成表再生成と一体で判断する課題として残置。

## 発見（是正前の実測）

- `RS[100]` を含む保持 `prep` に `maxStorage=1`
  （宣言0でも同様）で整列のみを足すと受理・生成
  され、出力も `maxStorage=1` のままだった。
  保持グリフ内 `RS[100]` でも同じ。新規大域を
  足す場合も割当は宣言値の後ろから始まるため、
  新規スロットが保持スロット100へ重なり得た。
- `RCVT[100]` を含む保持 `prep` に `cvt ` 1件
  またはテーブル無しで受理・生成され、出力の
  `cvt ` 件数は1件／無しのまま範囲外参照が残った。
  既存 `cvt ` 1件＋保持 `RCVT[1]`＋新規 token
  では、token が添字1へ入り込み保持参照先を
  上書きした（保持側は範囲外だった添字が生成値に
  化ける）。
- `IDEF` 1件を含む保持 `prep` に
  `maxInstructionDefs=0` で受理・生成され、宣言は
  0のままだった。直接 Payload の `fpgm` 内
  `IDEF` も同様で、Payload には IDEF 数の申告
  フィールド自体が無い。
- ピーク50の保持 `prep`／グリフに
  `maxStackElements=1` で受理・生成され、宣言は
  1のままだった（既存部ピークは既存宣言側に
  寄せる前提が破損入力では崩れる）。
- 保持 Zone 0 点100参照（`SZP2=0`＋`GC`）に
  `maxTwilightPoints=0`・`maxZones=1` でも
  受理・生成され、宣言は0/1のままだった
  （本弾では未是正、残FAIL）。

## 是正内容

- `modify/modify_proto.py` に定数スタック模擬
  `_scan_constant_resources` と保持集計
  `_retained_resource_requirements` を追加。
  `WS`／`RS`・`RCVT`／`WCVTP`／`WCVTF`／
  `MIAP`／`MIRP`（`[point, cvt]` で cvt が頂上）／
  `DELTAC`（`(arg, cvt)` 組＋件数）の定数添字、
  `IDEF` 個数、警告なし保持命令列の頂上ピーク
  （命令長が宣言を超える場合のみ stackpeak で
  数える性能ゲート付き）だけを数える。呼出・
  loop・ジャンプ・分岐合流・予約 opcode 以後は
  未知化／打ち切りで、過小側にのみ倒す。
  `FDEF`／`IDEF` 本体は入口未知の新セグメント
  として走査する。
- `plan_bases` で `BaseStorage`／`BaseCVT` を
  保持定数実使用まで上げる（計画段は対象グリフ
  未確定のため全グリフを保持候補として保守的に
  数える。宣言が実態以上の正常入力では不変）。
  `stab` 共存判定も実態ベースになり、宣言0でも
  保持 Storage 使用があれば従来の `TH073` 条件に
  入る。`modify/source.py` の TH116 用ベース
  算定も同一化した。
- `apply_modify` で変更前の保持要求を数え、
  出力 `maxStorage`／`maxStackElements`／
  `maxInstructionDefs` を実態まで上げ、`cvt ` は
  保持定数参照まで 0 パディングする
  （`cvt=keep` でも宣言修復としてパディングし、
  `cvt=replace` では保持 CVT 参照自体が従来どおり
  孤立参照 `TH073`）。keep-append の新規 CVT
  エントリは `BaseCVT` 位置へ置く。Payload 側の
  Storage/CVT 添字は呼出側申告の範囲として
  数えず、申告欄の無い `IDEF` だけ適用分を数える。
- 実フォント走査コストは DejaVuSans 0.079秒／
  Sazanami 0.05秒（1回）で、宣言が実態以上
  （DejaVu 保持要求 storage148/cvt254 対宣言
  153/255）では何も変わらないことを実測した。

## 生成バイト

- 変化は宣言が保持実使用より小さい形のベース・
  宣言・`cvt ` パディング（とチェックサム）のみに
  限定される。宣言が実態以上の正常入力は不変。
- 分類不変形はcompiler40/41のピンでハッシュ一致:
  Standalone単独SHP1 `a3b67c187929913b`、Alignのみ
  `9d2643200f39f2b7`、Modify既定SHP1出力
  `53c105f0ba31503a`。
- 旧期待追随: なし。

## テスト

- 新規`modify/test_compiler50_k05.py` 25/25 PASS
  （分母は本スイート25件のみ）。保持 Storage
  （RS/WS・グリフ・新規割当の非重なり・宣言以上
  不変・動的添字残FAIL・stab TH073）、CVT
  （RCVT/MIRP/DELTAC・テーブル無し・keep・
  token 非侵入・正常不変）、IDEF（保持1/2件・
  宣言以上不変・Payload・置換時TH073維持）、
  スタックピーク（prep/グリフ・宣言以上不変）、
  分類不変ハッシュ3件を含む。
- 関連回帰を逐次実行し全てexit 0（分母は各
  スイート単独、合算しない）: compiler50 25/25、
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

- 仕様は変更履歴50追記のみ、条項新設なし、
  MUST行300・出現423不変を実測。編集後仕様
  SHA-256
  `c696fb03ca4b9cb09d980e416de160e4afc30802f680a815ebfd4dc6ec6046ab`。
  系統Bの生成表は旧仕様ハッシュで生成されて
  いるため、統合時に再生成・syncが必要である
  （変更履歴追記のみのため条項・候補集合の
  変化は想定しないが、統合時に要確認）。
- `modify/modify-profile.md`のcompiler49文の後に
  compiler50追随文を追加。

## 変更ファイル

- `modify/modify_proto.py`
- `modify/source.py`（TH116用ベース算定の同一化）
- `modify/test_compiler50_k05.py`（新規）
- `spec/truesharp-spec-7.1.0-rc1-draft.md`（変更履歴50）
- `modify/modify-profile.md`（追随文）
- `reports/compiler50-residual.md`（本報告）

## STATUS/README追随文案（統合側用）

- STATUS 第四十八弾・系統A: 「K05残FAIL縮小
  （保持コード実使用に対する宣言・ベース整合是正。
  資源計上の対称性監査を保持コードへ広げ、保持
  RS[100]にmaxStorage=1、保持RCVT[100]にcvt 1件／
  無し、保持IDEFにmaxInstructionDefs=0、保持
  ピーク50にmaxStackElements=1といった宣言不足の
  破損入力が素通しされ、新規割当が保持スロット／
  エントリへ重なり得た形を、定数添字・IDEF個数・
  警告なしピークで証明できる範囲だけBaseStorage／
  BaseCVTと出力宣言・cvtパディングを実態まで
  上げるよう是正。宣言が実態以上の正常入力は
  バイト不変、診断追加なし。25/25、旧期待追随
  なし、分類不変形ハッシュ一致。保持Zone 0点の
  maxTwilightPoints反映等は残FAIL）」
- README残FAIL一覧への追記は不要（型検査の
  素通り項の範囲は不変）。

## 残FAIL

- 動的・負・65,535以上の定数 Storage/CVT 添字
  （計上不能）、保持 Zone 0 点の
  `maxTwilightPoints`／`maxZones` 反映
  （実測済み: 点100参照に宣言0/1が素通し。
  ZP/RP 状態解析が要る）、警告付き保持命令列と
  関数本体ピーク＋呼出深度合成の保持スタック
  ピーク、他コンポーネントで定義された `IDEF`
  opcode の使用箇所の復号、直接 Payload の
  Storage/CVT 添字（呼出側申告の範囲）、
  直接 Program API の raw CVT 参照、CVT
  パディング＋TH105規範の本文明記（変更履歴
  45が唯一の記述）。
- 負の定数CVT添字と上界の証明できない動的
  CVT添字（生成側）、`MPS`／`GETINFO`／`GC`／
  `MD`／`RS`／`RCVT`由来と`MPPEM`そのもの
  （上界なし）の区間証明できない動的点番号、
  暗黙極値の大きさに依存する端、巻き戻り・
  中間積溢れを排除できない`ADD`／`SUB`／`MUL`、
  被除数が未証明な`DIV`・符号未証明の除数、証明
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
  診断する裁定が出た場合（現行はcompiler48/49と
  同形に宣言・ベースを実態へ上げる）。
- 保持 Zone 0 点解析（ZP/RP 状態を保持命令列へ
  持ち込む解析）を入れる判断が出た場合。
- 輪郭・点数系フィールドの実態再計算をModifyで
  必須化する裁定が出た場合（複合グリフの
  平坦化点数・深さ計算と破損入力のバイト変化が
  伴う）。
- CVT規範の本文明記を生成表再生成と一体で
  行う判断が出た場合。
- 負・無界CVT添字の実行時挙動が文面で
  一意化され、ガード挿入や診断へ寄せられる
  ようになった場合。
