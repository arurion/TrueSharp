# E09 短絡／MayLeakAsm合流 TH115 繰り上げ判定

- 対象: 台帳 `p0-final-ledger.md` E09（参照範囲）。台帳自体は編集していない。
- 基準: `promotion-criteria.md` G1–G7。
- 原本（rc64-pre6）未変更（SHA-256 3件一致）。外部出力なし。
  GA・凍結・完了の宣言ではない。受け入れ見出し
  PASS 24／参照モデル範囲 7／FAIL 0／全31件は不変で、本作業の
  件数は見出しへ算入しない。

## 残件への対処

台帳残件は「BYTE／動的CALL／ループ命令はMayLeakAsm未知で診断しない。
GS状態復元列の完全形は未統合」だった。`unintegrated-fix.md` で
実施済みだった分（BYTE復号、定数SLOOP／DELTAP、IF／ELSE合流、
42B RestoreDefaultGS生成）は単一入口テストで再確認し、未実施だった
未知効果は次の通り仕様で一意化して実装と一致させた。

### 判定規則（仕様ドラフト5.1節「asmブロックのスタック効果の一意化」）

文レベル `asm` ブロックは、静的に確定する純増減0かつ
アンダーフローなしの場合のみ受理する。リーク・アンダーフローに
加え、効果が静的に確定しない場合も `TH115` とし、未知として
生成を継続したり未定義動作へ逃がしたりしない。確定しない場合:

1. 復号不能な `BYTE` 列（切り詰め・予約オペコード）。復号可能な
   列は命令列として解析し、定数ループ／デルタは解決する。
2. 絶対 `CALL`／`LOOPCALL`（定数Function ID・定数回数でも宛先
   署名はソースから確定しない。従来の「共有ヘルパIDと同一視して
   既知効果」は、ヘルパ未出力でも受理する不整合があったため廃止。
   関数呼出は言語レベルの名前呼出を用いる）。
3. `SLOOP`（`Const(k), k>=1` のみ確定）／`DELTAP`／`DELTAC`
   （`Const(n), n>=0` のみ確定）の非定数・範囲外回数。
   `SHPIX` のポップ数は `loop+1`（従来実装の固定2は誤りで修正）、
   他のループ命令（`SHP`／`IP`／`ALIGNRP`／`FLIPPT`／`SHC`／
   `SHZ`）は `loop`。
4. `IF`／`ELSE`／`EIF` 不対応、分岐合流深度不一致。
5. `JMPR`／`JROT`／`JROF`、`FDEF`／`ENDF`／`IDEF`、`DEBUG`、
   `GETVARIATION`。
6. 非定数添字の `CINDEX`／`MINDEX`。

唯一の例外は Modify Profile の絶対 `CALL`／`LOOPCALL` で、
資源算定では未知として扱いプロファイル検証で `TH073` 停止する
（5.7.7.2節、従来通り。`TH116` 優先は不変）。`CLEAR[]` 自体の
深度効果と動的 `WS[]` 着地等、深度確定後の実行時破壊は7.2節の
未定義動作のままである（E03側の残件でありE09範囲外）。

仕様側は5.1節に上記を明記し、5.2節リセット規則・7.1節TH115表・
7.2節1項／5項へ例外を追記した。実装側は `kit/patched/fullpath.py`
の抽象解釈が未知理由を記録し、`stab_asm_stage` が
Modify-call以外の未知を `TH115` とする。あわせて不足していた
固定効果（`EVEN`／`ODD`／`SCFS`／`GPV`／`GFV` 等）とBYTE復号
（`SHC`／`SHZ`／`FLIPPT`／`DEBUG` 等）、接尾辞付き命令名
（`SHP0` 等）の正規化、致命診断時も `asm_effects` を公開する
修正、コメント／文字列内 `asm {` へのGS復元誤発行の修正を行った。
`UNINTEGRATED` から asm未知効果の項目を削除した（残4件）。

### GS復元完全形

42B `RestoreDefaultGS`（SVTCA[1]／RTG／FLIPON／SZPS 1／SLOOP 1／
SDB 9／SDS 3／SMD 64／SCVTCI 68／SSWCI 0／SSW 0／SRP0-2 0／
SCANCTRL 0／SCANTYPE 0、仕様5.5.3節8項と同一）を、グリフ
Phase 3出口（直接asm時、preserve時は直後にscan再発行7B）、
prep末尾（直接asm時）、直接asmを含むfpgm関数の入口／出口
（早期return経路含む共有エピローグ）で単一入口から確認した。

## テスト（分母付き）

- 新規 `kit/patched/test_promotion_e09.py`: **82/82 PASS、0 FAIL、
  exit 0**。内訳: 既知効果受理20、リーク／アンダーフロー6、
  未知効果TH115 31、コメント内asm無視1、ピーク境界
  255／256受理・257でTH102の3、短絡（実機両版で右辺評価を
  判別4、右辺リーク／未知／均衡×`&&`／`||` 6）、GS復元8、
  Modify（CALL／LOOPCALLはTH073、動的SLOOPはTH115）3。
- `test_unintegrated.py`: 32/32 PASS（旧期待3件をE09判定へ更新。
  UNINTEGRATED明示FAILは残4件で成功扱いにしない）。
- `test_fullpath2.py` 50/50、`test_fullpath3.py` 43/43。
- `test_d03_e03_shadow.py`: exit 0、残FAIL 1件印字
  （動的WS着地、E03範囲で従来通り）。
- acceptance: PASS 24／参照7／FAIL 0／全31件、exit 0。
- 並行作業中の `when` 構文変更に起因すると思われる
  `test_fullpath.py`（phase-scrambled TH001）と
  `modify/test_integration4.py`（plain-scalar TH001）の失敗が
  本作業の回帰時点で残っていた。E09対象経路（asm／短絡／GS／
  Modify CALL）とは無関係だが、FAILとして明示する。

## G1–G7判定

| 条件 | 判定 | 根拠 |
|---|---|---|
| G1 規範の閉じ | 満たす | 5.1節に受理条件と未知効果の列挙・例外を確定。5.2／7.1／7.2と同期 |
| G2 単一入口 | 満たす | `compile_source()`／Modify `program_from_source` 経由で全ケース送出・生成 |
| G3 覆盖の型 | 満たす | 正例・負例・境界（ピーク256／257、回数0／負）・敵対的（分岐内未知、コメント内asm、BYTE内CALL） |
| G4 独立した裏付け | 満たす | 短絡右辺評価とGS生成列をFreeType両版で実行判別。診断はコード一致で照合 |
| G5 範囲内残FAILなし | 満たす | 台帳残件（BYTE／動的CALL／ループ未知、GS完全形）は診断一意化と42B確認で解消。動的WS着地UBはE03範囲 |
| G6 最新回帰での緑 | 満たす（対象範囲） | 新規82/82、unintegrated 32/32、fullpath2/3、acceptance緑。上記when起因の2件は対象外FAILとして明示 |
| G7 主張範囲の一致 | 満たす | 主張は「文レベルasm効果の確定／TH115診断とGS復元配置」に限定。MayLeakAsm式のリーク許容・オペランド保護の一般意味論は主張しない（リークはTH115で拒否する側に一意化） |

**結論: E09はG1–G7を満たし、「閉」への繰り上げを提案する。**
分類変更自体は台帳側で行う（本書では台帳を編集していない）。
凍結ゲート全体は閉じておらず、GA・凍結は宣言しない。
