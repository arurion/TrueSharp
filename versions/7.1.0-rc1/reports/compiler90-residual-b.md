# compiler90 残FAIL修正 系統B 報告

担当: compiler89 残FAILのうち kit/fullpath 系
（保持命令列側の輪郭番号証明、区間証明できない形の
過剰拒否、DEPTH 正確値など）から1クラスを選び、
実測で確認して既存診断コード（新規コードなし）で
是正すること。編集は kit 系ファイルのみ。

結論: 「先行ブロックの CLEAR による DEPTH 正確値証明の
後続ブロックへの引き継ぎ」（compiler84 が残した形）を
選定し、有効入力の過剰拒否を是正した。保持命令列側の
輪郭番号・twilight 頭打ち・保持側ゾーン番号は
modify 系の保持コード走査に属するため本系統では
触れていない。GA・凍結・完了宣言はしていない。
serif 系 TH067 の緩和なし。仕様・STATUS・統合報告・
modify 系・ga-lean には触れていない（仕様変更履歴90の
文案を末尾に明記）。

## 是正前の実測

fn 内（式呼出 `var x = 1 + 2 + f();`、呼出時深度2）で、
直前ブロックが CLEAR していても後続ブロックの DEPTH は
区間 [追跡深度, 未証明] として扱われていた。

- `asm { CLEAR[]; } asm { DEPTH[]; SHC[0]; }` は TH108
  （文呼出でも同じ）。点 `DEPTH[]; MDAP[0];` は TH025、
  ゾーン `DEPTH[]; SZP1[];` は TH109、CVT
  `DEPTH[]; RCVT[]; POP[];` は TH105、個数
  `PUSHB[0] 9; DEPTH[]; SLOOP[]; …` は TH115。
- gap にスカラー文がある形、同一 if/while/for 内の
  2ブロック、if/else へ入る形、両枝 CLEAR ブロックの
  後、BYTE 形 CLEAR の後、3ブロック連鎖も全て同じく
  止まっていた。Modify keep-append 相当（入口深度
  未証明）の glyph/prep でも同じだった。
- CLEAR が物理深度を追跡残余へ戻し、ブロック間の
  スカラーストリームは深度中立であるため、実行時
  DEPTH は正確に証明できる。同一ブロック内の CLEAR 後
  DEPTH は compiler84 で既に受理されていた安全側
  過剰拒否である。

## 是正内容

`kit/patched/fullpath.py` のみ:

- `_asm_stack_effect` が出口深度の正確性
  （`_asm_analyze` の depth_exact: 入口証明あり、または
  全経路 CLEAR）を返すようにし、`stab_asm_stage` が
  直前ブロックの記録へ `depth_exit` として残す
  （スタック効果が証明済み・アンダーフローなし・
  収支0の場合のみ真。漏れ・未知効果ブロックは TH115
  のままで証明に使わない）。
- `_asm_depth_carryover` が、次の条件を全て満たす場合に
  限り後続ブロックの入口深度を正確とする:
  直前ブロックの `depth_exit` が真であること、後続が
  同一構造パスか if/else へ入るだけであること
  （構造を出る形は skip／他枝／0周経路が CLEAR を
  実行していないため引き継がない。while/for へ入る形も
  2周目以降が未証明のため引き継がない。同一パスで
  ループ内の2ブロックは、その周で直前ブロックを
  通過した場合にしか後続へ到達しないため引き継ぐ）、
  ブロック間に通常呼出（メソッド呼出でない
  ident+'('）が無いこと（被呼出側が CLEAR／漏れを
  起こし得るため。幾何メソッド呼出・構造ヘッダ・
  スカラー文は深度中立、gap 内の break/continue/
  return 経路は後続へ到達しない）、
  when/stab/compose 配置でないこと。
- 条件を満たさない形は従来どおり区間
  [追跡深度, 未証明] で、既存診断 TH108／TH025／
  TH109／TH105／TH115 のまま（新規診断コードなし）。
  範囲外参照（CLEAR 後 DEPTH+1 輪郭1、DEPTH+8 点8）
  も既存診断のままである。

正常入力バイト不変: Align のみ `9d2643200f39f2b7`、
glyph DEPTH 輪郭0 `29626ad42ba2f6b6`、fn 同一ブロック
CLEAR 後 DEPTH `b82e5249674752dc`、fn MIN(DEPTH,0)
`e410591a4d41bf3f`（いずれも先頭16桁、是正前実測と
一致）。引き継ぎで受理される別ブロック形は同一
ブロック形と生成バイトが一致する
（`b82e5249674752dc`、両枝 CLEAR 形
`b49cfa67631a7153`）。

## テスト

新規 `kit/patched/test_compiler90_residual_b.py`
42/42 PASS。受理形（輪郭・点・ゾーン・CVT・個数・
DELTAP・CINDEX・MIN(DEPTH,1)・BYTE 形 CLEAR・両枝
CLEAR・連鎖・SRP 経由、if/else へ入る形、同一
if/while/for 内、keep-append 相当 glyph/prep）、
引き継がない形（if 内 CLEAR 後、then→else、
while へ入る／while 内 CLEAR 後、片枝 CLEAR、
gap 通常呼出・短絡呼出、CLEAR なし対照、範囲外維持、
CALL／漏れブロック後 TH115）、バイト不変6件を含む。

関連回帰（分母は各スイート単独、受け入れ31件は
触れていないため合算・報告しない）:

- `kit/patched/test_compiler89_residual_b.py` 33/33、
  `test_fullpath.py` 39/39、`test_fullpath2.py` 50/50、
  `test_fullpath3.py` 43/43（いずれも exit 0、
  UNINTEGRATED 3件の FAIL 表示は従来どおり）、
  `test_k05_typecheck.py` 154/154、
  `test_storage_accounting.py` 24/24、
  `test_k06_when.py` 71/71、`test_k06_stab.py` 64/64。
- `modify/test_compiler80_k05b.py` 60/60、81_k05b
  65/65、82_k05b 78/78、83_k05b 50/50、85_k05b 35/35
  （全て exit 0）。
- `modify/test_compiler84_k05b.py` は 35/36。FAIL 1件は
  旧残FAIL期待「先行 CLEAR ブロック後 DEPTH は TH108
  （過剰拒否）」で、本是正で受理されるようになった
  閉じた対象そのものである。編集範囲外（modify 系）の
  ため本系統では更新していない。統合時にこの1件の
  期待を「受理」へ追随すること（過剰拒否の解消であり
  期待緩和ではない。引き継がない形の TH108 等は新規
  テストで固定済み）。

## 変更ファイル

- `kit/patched/fullpath.py`
- `kit/patched/test_compiler90_residual_b.py`（新規）
- `reports/compiler90-residual-b.md`（本報告）

## 残FAIL

- 呼出箇所の深度集合の証明（文呼出のみの fn でも
  CLEAR なしでは `DEPTH;SHC` は TH108 のまま）、
  保持部残余が実際に0の keep-append での DEPTH
  正確値、gap に通常呼出がある形・while/for へ入る形・
  構造を出る形への引き継ぎは未実施で、安全側過剰
  拒否として継続する。
- 保持命令列側の輪郭番号・twilight 頭打ち・保持側
  ゾーン番号、区間証明できない形の過剰拒否の残り
  （`ABS(MPS)` 等）、入口 RP 未知、UNINTEGRATED 3件
  ほか既知残FAILは継続する。
- GA・仕様凍結・完了宣言はしていない。rc64 凍結版は
  不変。serif 系 TH067 は緩和していない。

## 統合担当への明記（仕様変更履歴90への追記文案）

> compiler90（系統B）: asm の `DEPTH` 正確値証明は、
> 直前ブロックの出口深度が正確（入口証明あり、または
> 全経路 `CLEAR`）でスタック効果が証明済み・収支0で
> あり、後続ブロックが同一構造パスか if/else へ入る
> だけであり、ブロック間に通常呼出が無い場合に、
> 後続ブロックへ引き継ぐ。従来は同一ブロック内の
> `CLEAR` 後でしか正確値に戻らず、別ブロックの
> `DEPTH` 輪郭・点・ゾーン・CVT・個数参照が
> TH108／TH025／TH109／TH105／TH115 になる過剰拒否
> だった。構造を出る形・while/for へ入る形・gap に
> 通常呼出がある形は従来どおり区間
> [追跡深度, 未証明] とし、範囲外参照も既存診断の
> ままである（新規診断コードなし）。正常入力の生成
> バイトは不変。呼出箇所深度集合の証明と保持部残余の
> 証明は残FAILとして維持する。
