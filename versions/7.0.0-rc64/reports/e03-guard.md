# E03 動的 WS[]/RS[] 生成時ガード（第23段階）

- 日付: 2026-12-18
- 対象: E03（shadow/TH116 Storage 書込み保護）の残件
  「動的 WS が禁止スロットへ着地する場合は保証対象外・未定義で防げない」
- 結論: **生成時ガードで安全側に定義し、G1–G7 を満たすため E03 を
  「閉」へ繰り上げる。** P0 は閉56／参照範囲4／FAIL残1、
  全体は閉63／参照10／FAIL11／次版送り12。
  参照範囲 P0 の残りは A01・D03・I06・I07。
  凍結ゲートは閉じていない。GA・凍結・完了宣言はしない。

## 設計（安定性優先・一意化）

未知（動的）スロットの `WS[]` を一律拒否する案は、現在受理され
正しく動く G／文脈所有スロットへの動的書込みまで壊すため採らない。
代わりに、出力される未知 `WS[]`／未知 `RS[]` の各出現を生成時に
正規ガード列へ置換する（仕様ドラフト §5.5.1「生成時ガード」項）。

- 許可集合は、採用した割当のもとで当該文脈の既知 `WS[]` が許可
  されるスロット集合（G と文脈所有非スクラッチスロットの和集合）を、
  最大連続半開区間 `[lo, hi)` の昇順列として表す。
  prep は G のみ、グリフは G＋当該グリフのエフェメラル所有域
  （スクラッチ・stab 確保・shift 一時を除く）、関数は G＋自フレーム
  所有域（自スクラッチを除く）。
- 未知 `WS[]`（入口 `[..., slot, value]`）: 許可区間が空なら
  `POP[]; POP[];`、そうでなければ `SWAP[]; PUSHB[0] 0;` ＋区間毎に
  `PushConst32(lo); PUSHB[0] 3; CINDEX[]; LTEQ[]; PUSHB[0] 3;
  CINDEX[]; PushConst32(hi); LT[]; AND[]; OR[];` ＋
  `IF[]; SWAP[]; WS[]; ELSE[]; POP[]; POP[]; EIF[];`。
  許可着地は書込みをそのまま実行し、禁止着地（予約・ホスト時間・
  シャドウ・他フレーム・スクラッチ・文脈非所有・既存スロット・
  範囲外・負値）は定義済み no-op。純効果は両分岐とも −2。
- 未知 `RS[]`（入口 `[..., slot]`）:
  `DUP[]; PushConst32(S_total); LT[]; SWAP[]; DUP[]; PUSHB[0] 0;
  LT[]; NOT[]; ROLL[]; AND[]; IF[]; RS[]; ELSE[]; POP[];
  PUSHB[0] 0; EIF[];`。範囲内は現在値、範囲外・負値は 0。純効果 0。
  （従来「未知 RS 範囲外は未定義」だった点も同時に定義済みにした。）
- ガードは Storage スロットを追加確保せず、割当不動点・S・R を
  変えない。グリフ文脈の未知 WS は従来どおり L=G（許可着地し得る
  ため）。区間解析で範囲を絞れても Unknown 分類は変えない。
- 資源算定は一意化した: 未知 WS のガード peak は入口深度
  （slot＋value 含む）+5、未知 RS は入口深度（slot 含む）+3
  （境界値 32768 以上の PushConst32 展開込みの正規値）。
  ガード列の実バイト長は命令長算入に含める。
- 既知 WS/RS は置換せずバイト同一。既知禁止は従来どおり TH116
  （ガードで回避しない）。Modify ソース経路の asm WS/RS は従来
  どおり絶対参照 TH073（静的禁止は TH116 優先）で、ガードで
  再配置可能にしない。
- ガードを迂回し得る制御命令（絶対 CALL/LOOPCALL、FDEF/IDEF/ENDF、
  相対ジャンプ JMPR/JROT/JROF、DEBUG、GETVARIATION、未知・予約
  opcode、切断 push、IF/EIF 不対応）は Standalone では TH115
  （E09 既存）、Modify 直接 Program API では TH073 として止める。
  静的禁止 WS/RS と併存する場合は TH116 が優先する。
- 既存フォント側ネイティブ命令は書き換えない（Keep+Append では
  GS 初期化＋復元列が生成列を守る従来構造のまま）。
  CLEAR による呼出側スタック破壊、動的 CVT 索引、動的 Zone
  ポイント番号は E03 の対象外で、従来規定（§7.2）のまま明示した。

## 実装

- 新規 `kit/patched/ws_guard.py`: 区間統合、WS/RS 正規ガード列、
  定数スタック追跡による raw バイト列書換え（既知スロットは
  バイト同一、合流で定数が割れたスロット・追跡喪失後は未知として
  ガード）、迂回命令の GuardError 拒否、AST raw ノード変換。
- `kit/patched/fullpath.py`: 割当計画へ文脈別許可区間
  （prep／グリフ毎／関数毎）を追加し、生成時に prep・グリフ
  （index 単位）・関数の raw をガード。未知 WS/RS の peak 会計
  （+5/+3）を抽象解析へ追加。UNINTEGRATED から動的 WS 項を除去
  （残り3件: 型推論範囲、stab select=All 総命令数上限、
  Modify 表合成）。Modify 検証モード（絶対 CALL を TH073 で止める
  経路）ではガード例外で診断を覆わない。
- `modify/storage_plan.py`: `StoragePlan.ws_guard_intervals` を追加
  （ws_prohibition の許可集合と一致する区間）。迂回 raw を
  TH073 で拒否（静的禁止の TH116 が先に止まる順序を維持）。
- `modify/generate.py`: 計画区間で prep・グリフ・関数の raw を
  ガードして生成（呼出側 Program は変更しない）。
- 仕様ドラフト §5.5.1（未知 WS/RS 項の置換＋生成時ガード項新設）、
  E09 段落（動的 WS 着地を未定義から除外）、§7.2 5項（生成前停止と
  ガード定義の明記）。GA ドラフトに動的 WS の旧記述はなかった。

## 検証（分母明示・受け入れ31件へ算入なし）

新規 `kit/patched/test_e03_guard.py` **77/77 PASS**（終了コード0）:

- 単体: WS ガード区間 空/単一/複数/境界40000/hi=65535/隣接統合 ×
  スロット境界・負値・巨大値、RS ガード total 0/1/10/40002/65535、
  周囲スタック保存と純効果、rewrite の既知同一・動的ガード・
  合流未知ガード・迂回10種拒否。
- fullpath 単一入口: 許可区間と `_classify_asm_access` の
  全スロット（−1..total+1）× 4文脈一致。FreeType 両ビルド判別で
  G 着地（許可＋復元）、shadow/予約0/範囲外/負値着地（no-op、
  ガードなし対照では破壊が伝播）、BYTE 内動的 WS、IF 両枝動的 WS、
  prep 動的 WS（許可着地は prep 確定値、禁止着地は no-op）、
  未知 RS 範囲外 0。ガード peak の TH102 境界（入口251+5=256 受理、
  254+5=259 は TH102）。既知 WS バイト同一・既知禁止 TH116 不変。
- Modify 直接 API: G 着地、shadow/既存/予約/範囲外/負値着地
  no-op（両ビルド判別、shadow はガードなし対照付き）、未知 RS
  範囲外 0、関数文脈区間（自フレーム含む・範囲外含まない）、
  raw CALL/FDEF/ジャンプ TH073、静的禁止併存では TH116 優先、
  既知 WS バイト同一・既知禁止 TH116 不変。

既存 `test_d03_e03_shadow.py` の残 FAIL（動的 WS の shadow 着地）は
PASS 化し、**80件・残 FAIL 0**。

逐次回帰（すべて終了コード0）:

- test_e03_guard 77/77、test_d03_e03_shadow 80件残FAIL0、
  test_promotion_e09 82/82、test_storage_accounting 24/24、
  test_fullpath 39/39・test_fullpath2 50/50・test_fullpath3 43/43
  （UNINTEGRATED 残3件の FAIL 行印字あり、終了コード0）、
  test_unintegrated 終了コード0（同上）、
  test_i06_i07_single_entry 7/7。
- Modify: test_d03_shadow_modify 78/78、test_storage_plan 39/39、
  test_stackpeak 55/55、test_modify 74/74、integration 23/23、
  integration2 39/39、integration3 31/31、integration4 34/34、
  integration5 75/75。
- acceptance 単独実行: **PASS 31／参照モデル範囲 0／FAIL 0／全31件**
  （見出し不変、本件ケースは算入なし）。
- 原本3ファイル SHA-256 不変:
  仕様 `b5f2f03b…`、Lean `a9f56e46…`、GA `f95b0ec6…`。

## G1–G7 判定

- G1 規範閉包: 許可区間・正規ガード列・no-op/0 意味論・peak/長さ
  算入・診断（TH116/TH115/TH073 と優先順位）を §5.5.1 に一意化。
  実装依存の選択は残っていない。CLEAR 等は対象外として明示。
- G2 単一入口: fullpath `compile_source()` と Modify
  `modify_generated()` 直接 API の両経路で通過。
- G3 網羅: 正例・負例・境界・敵対例（迂回命令、合流未知、BYTE、
  巨大/負スロット、境界値32768超、TH102 境界）を上記のとおり確認。
- G4 独立裏付け: FreeType 両ビルドでの破壊/対照判別と厳密
  スタックモデル。自己整合のみではない。
- G5 範囲内残 FAIL: なし（旧残 FAIL は PASS 化、未知 RS 範囲外も
  定義済み）。範囲外残件は UNINTEGRATED 3件として分離明示。
- G6 最新逐次回帰: 上記のとおり緑。分母は各スイート毎に明示し、
  受け入れ31件へ混ぜていない。
- G7 主張範囲: 本報告の主張は E03 の動的着地定義に限る。
  I06 は D03（ftruncnt32 ネイティブ i386 未確認）が残るため
  参照範囲のまま。凍結ゲートは閉じていない。

## 台帳反映

- E03: 参照範囲 → 閉（分類「反映済み／実装済み／テスト済み」）。
- P0: 閉55／参照5／FAIL1 → **閉56／参照4／FAIL1**
  （参照残: A01・D03・I06・I07）。
- 全体96件: 閉62／参照11／FAIL11／次版送り12 →
  **閉63／参照10／FAIL11／次版送り12**。
- 96行・ID 重複なしを機械照合（K群10件は次版送り）。
