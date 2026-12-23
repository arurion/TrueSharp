# compiler92 残FAIL修正 系統B 報告

担当: compiler91 残FAILのうち kit/fullpath 系
（区間証明できない形の過剰拒否、呼出箇所深度集合の
証明、両枝 CLEAR 後に if を出る形の DEPTH 引き継ぎ、
入口 RP 未知）から1クラスを選び、実測で確認して
既存診断コード（新規コードなし）で是正すること。
編集は kit 系ファイルのみ。

結論: 「両枝 CLEAR 後に if を出る形の DEPTH 正確値
証明の引き継ぎ」（compiler91 が残した構造を出る形の
うち、合流へ到達する全経路が証明ブロックを通る
if/else 合流）を選定し、有効入力の過剰拒否を是正
した。安全側でない既存受理は今回の実測範囲では
見つからなかった（下記の else-if 平坦化による迂回は
是正案の検討中に実測で見つけ、対象外として塞いだ）。
GA・凍結・完了宣言はしていない。serif 系 TH067 の
緩和なし。仕様・STATUS・統合報告・modify 系・
ga-lean には触れていない（仕様変更履歴92の文案を
末尾に明記）。

## 是正前の実測

fn 内（式呼出 `var x = 1 + 2 + f();`、呼出時深度2）で、
if/else の両枝が CLEAR していても、合流後の別ブロック
の DEPTH は区間 [追跡深度, 未証明] として扱われて
いた（直前ブロックは else 枝のもので、構造を出る
引き継ぎが一律に切れていたため）。

- `if (true) { asm { CLEAR[]; } } else { asm { CLEAR[]; } }`
  `asm { DEPTH[]; SHC[0]; }` は TH108。gap の asm-free
  呼出、合流後に if/else へ入る形、while 本体内の合流、
  点/ゾーン/CVT/個数参照、両枝 CLEAR の反復、Modify
  keep-append 相当（入口深度未証明）の glyph/prep でも
  同じだった。
- 合流へ到達する全経路はどちらかの枝の CLEAR を実行
  しており、物理深度は追跡残余に戻っている。枝の
  証明ブロックより前の呼出（条件式の asm 呼出、else
  枝内の証明前 asm 呼出）も CLEAR の後では深度に
  影響しない。安全側過剰拒否である。
- 検討中の実測で、else-if 連鎖は経路モデルが平坦化
  される（`else if` の then 枝が外側と同階層の経路に
  なる）ため、内側の組だけを見ると外側 then 経路
  （CLEAR なしでも合流へ到達する）が証明を迂回する
  ことを確認した。else-if 連鎖は対象外とし、外側
  then がスカラーのみの形・全枝 CLEAR の形とも
  TH108 のままであることをテストで固定した。

## 是正内容

`kit/patched/fullpath.py` のみ（本体）:

- ブロックごとの履歴（body・構造経路・span・正確値
  均衡出口か・最終追跡深度）を状態レコードへ記録し
  （符号化不能ブロックは証明なしとして記録）、
  `_asm_depth_carryover` が合流引き継ぎを判定する
  ようにした。引き継ぐのは次の全てを満たす場合のみ:
  直前ブロックが else 枝の最後の asm ブロックで、
  then 枝の最後の asm ブロックが枝直下にあり正確値・
  均衡（net 0）・対象ブロックと同一の追跡残余で
  終わり、両枝とも証明ブロックの後に asm ブロックが
  無く、対象ブロックが合流位置かそこから if/else へ
  入る位置にあり、両枝の証明後尾と合流後 gap に
  推移的 asm-free でない通常呼出が無いこと
  （compiler91 の中立性と同じ）。
- 片枝のみ CLEAR、else-if 連鎖、入れ子合流のみ
  （枝直下の証明ブロックなし）、証明後の枝内 asm
  ブロック、while/for へ入る形、ループを出る合流、
  gap/枝尾の asm を含む呼出は従来どおり区間
  [追跡深度, 未証明] で既存診断 TH108／TH025／
  TH109／TH105／TH115 のまま（新規診断コードなし。
  未定義は TH057、シャドウは TH011 の既存診断が先に
  立つ）。範囲外参照（両枝 CLEAR 後の DEPTH+1 輪郭1、
  DEPTH+8 点8）も既存診断のままである。then 枝で
  CLEAR 後に RP2=100 を設定する形は、深度証明が
  通ったうえで RP 参照として TH025 になる（受理には
  ならない）。

正常入力バイト不変: Align のみ `9d2643200f39f2b7`、
fn 同一ブロック CLEAR 後 DEPTH `b82e5249674752dc`、
fn gap スカラー DEPTH（既存受理）`13540a64940ca535`、
fn gap asm-free 呼出 DEPTH なし（通常入力）
`ae201adb6caab22e`（いずれも先頭16桁、是正前実測と
一致）。両枝合流で受理される形は
`b49cfa67631a7153`（是正後実測で固定）。

旧期待追随: `kit/patched/test_compiler91_residual_b.py`
の「両枝 CLEAR; 後 DEPTH は TH108」1件は本是正の
閉じた対象そのものだったため、else-if 連鎖の境界
（TH108）へ寄せた（期待緩和ではない。両枝形の受理は
新規テストで固定済み）。

## テスト

新規 `kit/patched/test_compiler92_residual_b.py`
41/41 PASS。受理形（両枝 CLEAR、gap/枝尾 asm-free
呼出、証明前・条件の asm 呼出、合流後 if/else 内、
while 本体内合流、輪郭・点・ゾーン・CVT・個数、
後続均衡ブロック、入れ子合流+均衡、両枝 CLEAR 反復、
then return、keep-append 相当 glyph/prep）、証明を
切る形（片枝のみ、else-if 全枝/外側スカラー、入れ子
合流のみ、gap/枝尾 asm 呼出、証明後入れ子 asm、
while 内 DEPTH、ループ後合流、未定義 TH057、
シャドウ TH011、範囲外維持、RP2=100 の TH025、
keep-append 片枝）、バイト不変5件を含む。

関連回帰（分母は各スイート単独、受け入れ31件は
触れていないため合算・報告しない）:

- `kit/patched/test_compiler91_residual_b.py` 33/33、
  `test_compiler90_residual_b.py` 42/42、
  `test_compiler89_residual_b.py` 33/33、
  `test_fullpath.py` 39/39、`test_fullpath2.py` 50/50、
  `test_fullpath3.py` 43/43（いずれも exit 0、
  UNINTEGRATED 3件の FAIL 表示は従来どおり）、
  `test_k05_typecheck.py` 154/154、
  `test_storage_accounting.py` 24/24、
  `test_k06_when.py` 71/71、`test_k06_stab.py` 64/64。
- `modify/test_compiler80_k05b.py` 60/60、81_k05b
  65/65、82_k05b 78/78、83_k05b 50/50、84_k05b
  36/36、85_k05b 35/35、86_k05b 43/43、87_k05b
  64/64、88_k05b 44/44（全て exit 0）。

## 変更ファイル

- `kit/patched/fullpath.py`
- `kit/patched/test_compiler92_residual_b.py`（新規）
- `kit/patched/test_compiler91_residual_b.py`
  （両枝 CLEAR の境界1件を else-if 連鎖へ追随）
- `reports/compiler92-residual-b.md`（本報告）

## 残FAIL

- else-if 連鎖の合流、片枝に asm ブロックが無い形
  （合流前 CLEAR + 片枝 CLEAR 等）、入れ子合流のみで
  枝直下の証明ブロックが無い形、呼出箇所の深度集合の
  証明（文呼出のみの fn でも CLEAR なしでは
  `DEPTH;SHC` は TH108 のまま）、保持部残余が実際に
  0の keep-append での DEPTH 正確値、gap に asm を
  含む/呼ぶ呼出・宣言済みでない呼出がある形、
  while/for へ入る形・ループを出る合流への引き継ぎは
  未実施で、安全側過剰拒否として継続する。
- 保持命令列側の輪郭番号・twilight 頭打ち・保持側
  ゾーン番号、区間証明できない形の過剰拒否の残り
  （`ABS(MPS)` 等）、入口 RP 未知、UNINTEGRATED 3件
  ほか既知残FAILは継続する。
- GA・仕様凍結・完了宣言はしていない。rc64 凍結版と
  beta1 成果物は不変。serif 系 TH067 は緩和して
  いない。

## 統合担当への明記（仕様変更履歴92への追記文案）

> compiler92（系統B）: asm の `DEPTH` 正確値証明の
> 後続ブロックへの引き継ぎ（compiler90/91）は、
> if/else の両枝がそれぞれ枝直下の正確値・均衡な
> asm ブロック（典型的には `CLEAR`）で終わる合流を
> 越えても行う。従来は構造を出る引き継ぎが一律に
> 切れ、両枝が `CLEAR` していても合流後の別ブロック
> の `DEPTH` 輪郭・点・ゾーン・CVT・個数参照が
> TH108／TH025／TH109／TH105／TH115 になる過剰拒否
> だった。引き継ぎは、両枝の証明ブロックが同一の
> 追跡残余で終わり、その後に枝内 asm ブロックが
> 無く、枝尾と合流後 gap に推移的 asm-free でない
> 通常呼出が無く、対象が合流位置かそこから if/else
> へ入る位置にある場合に限る。片枝のみの証明、
> else-if 連鎖、while/for へ入る形・ループを出る
> 合流は従来どおり区間 [追跡深度, 未証明] とし、
> 範囲外参照も既存診断のままである（新規診断コード
> なし）。正常入力の生成バイトは不変。呼出箇所深度
> 集合の証明と保持部残余の証明は残FAILとして維持
> する。
