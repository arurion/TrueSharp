# コンパイラ第四十四弾 系統A 報告（2026-12-20）

K05残FAIL縮小。残FAIL調査で安全側でない
既存受理として「asm CVT参照の計上漏れ」を
発見し是正した。GA・凍結・完了宣言ではない。
UNINTEGRATED 3件ほか既知残FAILは未解消
（FAIL表示を維持）。rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を着手時・完了時に照合した。`ga-lean/`
には触れていない（仕様編集に伴い生成表は
stale で、再生成・sync は統合側）。ZIP・push・
統合回帰・STATUS/README/朝統合報告の更新は
統合側に残す。

## 選定理由と調査範囲

- 残FAIL候補のうち、SROUND 下/同点 ODD・EVEN と
  ROUND/NROUND 個数はエンジン補償量・丸め値が
  文面で一意化されておらず閉じない。注釈なし
  素通りは後方互換のため意図的維持、serif
  TH067 緩和はユーザー裁定必須で触れない。
  入口・測定値の仮定追加（MPS 等への下界）も
  文面根拠がなく行わない。
- 資源計上の対称性を点検したところ、Zone 0 点
  （compiler40/41 で maxTwilightPoints へ計上）、
  既知 WS[]/RS[] スロット（割当外は TH116）、
  CALL/FDEF（TH115）はいずれも確保または診断
  されるのに、CVT 添字だけが確保も診断も
  されていなかった。

## 発見（是正前の実測）

- `cvt ` テーブルへは tokens の登録分しか
  出力されなかった。定数 `RCVT[100]` は
  tokens 無し（cvt テーブル自体が無いフォント）
  でも codes=[] で受理・生成され、VM が
  範囲外の CVT を読み得た。`WCVTP[100]`・
  `MIAP`/`MIRP` の cvt100・`DELTAC1` の
  cvt100・BYTE 形式・prep/fpgm 関数内・
  有界動的添字（`MAX(MIN(MPPEM,5),0)` の
  RCVT）も同様に計上 0 だった。
- tokens 1件で `RCVT[1]` も cvt 1件のまま
  受理されていた。

## 是正内容

- `kit/patched/fullpath.py` の asm 抽象解析
  （`_asm_analyze`）へ CVT 添字参照の収集を
  追加した。対象は RCVT（添字は第1ポップ）、
  WCVTP/WCVTF（スタック [添字, 値] で添字は
  第2ポップ）、MIAP/MIRP（スタック [点, cvt]
  で添字は第1ポップ）、DELTAC1..3（ペア
  (arg, cvt) の cvt 側。DELTAP の点とは別）。
  asm IF 両枝は Zone 0 と同じく収集リストを
  共有し、両枝の最大を取る。
- 定数（区間単点を含む effval）添字は添字+1 件、
  有界動的添字は上界+1 件を要求量とする。
  上界のみの要求は 65,535 で頭打ちとし診断
  しない（twilight の上界のみ要求と同裁定。
  動的超過は未定義動作範囲のまま）。負の
  定数添字と上界の証明できない動的添字は
  計上できず残FAIL（Zone 0 の負・無界と
  同扱い）。
- `stab_asm_stage` がブロックごとに要求量を
  記録し、`resource_stage` が prep/グリフ/
  到達可能関数の最大を `resource['asm_cvt']`
  とする（死関数の asm は計上しない。
  twilight と同形）。定数添字 65,535 以上は
  要求量が 65,535 件を超えるため TH105
  （tokens 超過と同じ資源診断。添字 65,534 は
  65,535 件で受理）。
- `generate` が tokens エントリの後ろを
  要求量まで 0 エントリでパディングする
  （tokens の添字・値は不変。0 はスケーリング
  後も 0）。要求が tokens 件数以下なら
  パディングなし。
- Modify ソース経路は計上しない。絶対 CVT
  参照は従来どおり TH073 で止まり、既存
  BaseCVT は本プログラムの割当ではないため
  である（検証モード `asm_call_unknown` で
  収集を止める）。直接 Program API の raw は
  出力指定そのものなのでパディングしない
  （compiler40 の max_twilight と同裁定）。
  誤拒否の追加は TH105 の定数添字 65,535
  以上のみで、これは確保不能な要求量に対する
  既存資源診断である。TH115 維持形・受理形は
  テストで固定した。

## 生成バイト

- 変化は、asm CVT 要求が tokens 件数を超える
  形の `cvt ` テーブル（0 パディング分と
  チェックサム）のみに限定される。
- 分類不変形は compiler40/41 のピンでハッシュ
  一致: Standalone 単独SHP1 `a3b67c187929913b`、
  Alignのみ `9d2643200f39f2b7`、ZP=1 の GC
  `51dd492be1a4b661`、Modify既定SHP1出力
  `53c105f0ba31503a`。
- 旧期待追随: なし。

## テスト

- 新規 `modify/test_compiler46_k05.py` 30/30 PASS
  （分母は本スイート30件のみ）。定数添字の
  全参照命令9形・パディング値・MIAP の
  twilight/CVT 両計上・文脈5形（prep/到達可能
  関数/死関数/言語 if/asm IF）・tokens 関係
  2形・動的添字5形（有界/単点/無界残FAIL/
  負残FAIL/頭打ち）・上限2形（65534 受理/
  65535 TH105）・Modify TH073・分類不変
  ハッシュ4件を含む。
- 関連回帰を逐次実行し全て exit 0（分母は各
  スイート単独、合算しない）: compiler46
  30/30、45 45/45、44 54/54、43 52/52、
  42 69/69、41 53/53、40 67/67、39 33/33、
  38 46/46、25 30/30、k05_modify_api 110/110、
  k05_modify_types 49/49、storage_plan 39/39、
  stackpeak 55/55、test_modify 74/74、
  integration3 31/31、gs_errata（fails=0）、
  compiler2_replace 42/42、d03_shadow_modify
  78/78、kit/patched/test_fullpath3（exit 0、
  UNINTEGRATED の FAIL 表示は維持）。
  受け入れ31件は統合側で実行（本報告では
  合算しない）。

## 仕様・文書

- 仕様は変更履歴45追記のみ、条項新設なし、
  MUST行300・出現423不変を実測。編集後仕様
  SHA-256
  `e86065e4585bd560d8e6ff2d86fd54f0e8e361df4883e4bfe617b73ecfa25f35`。
  系統Bの生成表は旧仕様ハッシュで生成されて
  いるため、統合時に再生成・sync が必要である
  （変更履歴追記のみのため条項・候補集合の
  変化は想定しないが、統合時に要確認）。
- なお本是正の規範（asm CVT 要求のパディングと
  TH105）は現行仕様本文に条項が無く、変更履歴
  45 が唯一の記述である。本文条項（5.2.1節等）
  への明記は MUST 数と K08 生成表に影響する
  ため本弾では行わず、統合側の判断に残す。
- `modify/modify-profile.md` の compiler45 文の
  後に compiler46 追随文を追加。

## 変更ファイル

- `kit/patched/fullpath.py`
- `modify/test_compiler46_k05.py`（新規）
- `spec/truesharp-spec-7.1.0-rc1-draft.md`（変更履歴45）
- `modify/modify-profile.md`（追随文）
- `reports/compiler46-residual.md`（本報告）

## STATUS/README 追随文案（統合側用）

- STATUS 第四十四弾・系統A: 「K05残FAIL縮小
  （asm CVT参照の計上漏れ是正。定数RCVT[100]が
  cvtテーブル無しのフォントでも無計上で受理
  されていた安全側でない既存受理を、Zone 0
  計上と同形に定数・有界動的添字の要求量まで
  cvtテーブルを0パディングする形で是正し、
  定数添字65535以上はTH105。ModifyはTH073
  維持、直接API rawはパディングなし。
  30/30、旧期待追随なし、分類不変形ハッシュ
  一致）」
- README 残FAIL一覧への追記は不要（型検査の
  素通り項の範囲は不変）。

## 残FAIL

- 負の定数 CVT 添字と上界の証明できない動的
  CVT 添字（計上不能、未定義動作範囲）、
  直接 Program API の raw CVT 参照（出力指定
  そのものとしてパディングなし）。
- `MPS`／`GETINFO`／`GC`／`MD`／`RS`／`RCVT`
  由来と `MPPEM` そのもの（上界なし）の
  区間証明できない動的点番号、暗黙極値の
  大きさに依存する端、巻き戻り・中間積溢れを
  排除できない `ADD`／`SUB`／`MUL`、被除数が
  未証明な `DIV`・符号未証明の除数、証明
  できない RP 間接参照（glyph 入口 RP、glyph の
  片枝のみ SRP 合流等）の Zone 0 計上、上界が
  65,534 を超える形の頭打ち分。
- 入口に依存する単独 raw、入口未証明経路
  （保持 prep 上の glyph 等）の単独ブロック、
  ws_guard / analyze_raw_access の入口 loop=1・
  入口深度前提、generate 型由来解析の入口 loop
  未証明形、単点クランプの無い SROUND 下/同点
  ODD・EVEN（個数）、ROUND/NROUND 由来個数、
  非 exact MUL/DIV の正確値、CEILING 溢れ域
  の値、証明不能推移呼出 may 合流、到達不能
  入れ子ブロック入口証明、tz_*最終値、注釈
  なし素通り（後方互換のため意図的維持、
  strict_types あり）、型証明不能 WS[]、
  保持上限超過。stackpeak は上位4要素の区間と
  widening 閾値の範囲での推定であり、丸め
  モードは追跡しない。maxZones が要求0でも2で
  ある点は仕様式に対する安全側過剰として残る。
- UNINTEGRATED 3件はFAIL維持。GA・凍結・
  完了宣言なし。rc64凍結版は不変。

## 疑い直す条件

- asm CVT 添字が tokens のみを指す前提へ仕様が
  変わり、範囲外添字を TH073/TH115 等で診断
  する裁定が出た場合（パディングではなく拒否
  へ寄せる場合）。
- Modify ソース経路で絶対 CVT 参照の再配置が
  実装され、BaseCVT 込みの要求量計上が必要に
  なった場合。
- 負・無界 CVT 添字の実行時挙動が文面で
  一意化され、ガード挿入や診断へ寄せられる
  ようになった場合。
- MUL/DIV 丸め・super-rounding の丸め値が
  文面で一意化された場合（従来の疑い直す条件）。
