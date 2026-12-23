# compiler97 残FAIL修正 系統B 報告

担当: compiler96 残FAILのうち kit/fullpath 系で、安全側で
ない既存受理を優先して候補実測比較し、無ければ証明可能
範囲の過剰拒否縮小 (compiler90–96 の DEPTH 正確値証明
引き継ぎの続き) を1クラス選んで是正すること。証明できない
形は従来どおり既存診断のまま (新規診断コードなし)。

結論: 「return/break/continue のみの腕」を選んだ。腕直下に
無条件の return/break/continue 文がある腕は合流へ到達
しないため、その腕を合流証明で空虚に数えるよう拡張し、
CLEAR/return・連鎖の return 腕・入れ子合流の return 腕・
直前合流 CLEAR/return 後の BAL/スカラー・ループ内
CLEAR/break・CLEAR/continue の過剰拒否を縮小した。
GA・凍結・完了宣言はしていない。serif 系 TH067 の緩和
なし。仕様・STATUS・統合報告・modify 系・ga-lean には
触れていない (仕様変更履歴97の文案を末尾に明記)。
受け入れ31件には触れていない。

## 候補の実測比較と選定理由

残FAIL候補を実測した (fn 内、式呼出 `var x = 1 + 2 + f();`、
呼出時深度2、合流後の別ブロック `asm { DEPTH[]; SHC[0]; }`):

- 安全側でない既存受理は候補群で見つからなかった。
  漏れ+return 腕・return 後漏れは TH115、範囲外参照は
  既存診断、条件付き return (入れ子 if 内のみ・
  return/スカラー) は TH108、入れ子 while の break は
  TH108、while 内 CLEAR の後のループ外 DEPTH (0回反復
  経路) は TH108、break 腕の後のループ外 DEPTH は
  TH108 のままだった。ループ外 break は TH013、glyph 内
  return は TH015 の既存診断が立つ。
- return/break/continue のみの腕 (CLEAR/return、
  return/CLEAR、連鎖の return 腕、入れ子合流の return
  腕、直前合流 CLEAR/return 後 BAL/スカラー、ループ内
  CLEAR/break・CLEAR/continue・for 内 CLEAR/break) は
  全て TH108。合流へ到達する腕だけが正確値を証明して
  おり、腕の非 fallthrough 性だけが判定できれば既存の
  腕証明の再帰でそのまま証明できる安全側過剰拒否である。
- スカラー腕内入れ子均衡ブロック (合流前 CLEAR +
  BAL/スカラー腕内入れ子 no-else BAL、入れ子 BAL/BAL、
  スカラー後直接 BAL) は TH108 のまま残した。腕内均衡
  ブロックの出口正確値が記録されていないため、履歴への
  均衡効果の記録が別途必要である。
- while/for 合流への引き継ぎは、合流前 CLEAR + スカラー
  ループ後の DEPTH は既に受理され (深度は実際に保た
  れる)、合流前 CLEAR + BAL ループ後・BAL for 後・
  ループ内 CLEAR の後のループ外 DEPTH は TH108 のまま
  残した。ループ本体の均衡証明と0回反復・break 経路の
  扱いが別途必要である。
- 外側構造の入口のみ (合流前 CLEAR の外側腕内の入れ子
  BAL/スカラー合流後 DEPTH) は TH108 のまま残した。
  外側腕の入口証明の導出が別途必要である。
- 呼出箇所深度集合・保持部残余の証明、保持命令列側の
  輪郭番号・twilight 頭打ち・保持側ゾーン番号、区間証明
  できない形は今回の対象外で継続する。

よって、証明可能で安全に閉じられる1クラスとして
return/break/continue 腕を選んだ。

## 是正前の実測

fn 内で:

- `if { CLEAR } else { return 1; }` 後の DEPTH 輪郭参照は
  TH108。return/CLEAR、スカラー+return、asm 呼出+return、
  return 式の asm 呼出、BAL+return/CLEAR、連鎖
  CLEAR/return/CLEAR、入れ子合流の return 腕、直前合流
  CLEAR/return 後の BAL/スカラー・no-else BAL、ループ内
  CLEAR/break・CLEAR/continue・for 内 CLEAR/break・
  スカラー+break、glyph ループ内 CLEAR/break、点/ゾーン/
  CVT 参照、Modify keep-append 相当の fn/glyph でも同じ
  だった。
- 全経路は合流へ到達する腕で物理深度が追跡残余に戻り、
  exit 腕は合流へ到達しない。安全側過剰拒否である。
- 一方、CLEAR/BAL+return (exit 腕内の asm ブロックが
  直前ブロックで、その出口が未証明) は TH108 のままで、
  本是正でも閉じていない (下記残FAIL)。裸ブロック・
  unsafe ラッパ内の return も TH108 のままである。

## 是正内容

`kit/patched/fullpath.py` のみ (本体、
`_asm_depth_carryover` の `prove_arm` に `arm_exits` を
追加):

- 腕直下 (腕自身の括弧 `{}`/`()`/`[]` 階層、文境界
  `{`/`;`/`}` の直後) に return/break/continue 文がある
  腕は、合流へ到達しないため腕証明を空虚に満たすとした。
  腕直下の文は飛び越える経路が無く、腕の全経路はその
  手前で離れるか、そこで fn/ループを離れるか、合流へ
  到達しない。exit の手前で深度をどう動かしても
  (return 式の asm 呼出を含む) 合流には持ち込まれない。
  break/continue の到達先は合流を含むループの外/再入で
  あり、その反復では合流へ到達しない (後の反復では
  合流を再び先に通る)。ループ外 break・glyph 内 return
  は TH013/TH015 の既存診断が先に立ち、出力は出ない。
- 他の腕と、最終 else 無し文の skip 経路は従来どおり
  証明が要る (連鎖 CLEAR/return 最終 else 無しは skip
  経路未証明で TH108 のまま)。条件付き exit (入れ子
  if/while/for 内、裸ブロック、unsafe/compute ラッパ内)、
  証明の無い兄弟腕 (スカラー/return、BAL/return 入口証明
  なし)、ループ外への合流引き継ぎ、exit 腕内の asm
  ブロックが直前ブロックで出口未証明な形
  (CLEAR/BAL+return) は従来どおり区間 [追跡深度, 未証明]
  で既存診断 TH108／TH025／TH109／TH105／TH115 のまま
  (新規診断コードなし。未定義は TH057、シャドウは
  TH011、漏れる腕は TH115 の既存診断が先に立つ)。
  範囲外参照 (CLEAR/return 後 DEPTH+1 輪郭1、DEPTH+8
  点8) も既存診断のままである。深度証明が通っても入口
  RP/ZP 未知により SHC が TH109 になる形 (ループ内
  break/CLEAR の SHC、両腕 return の SHC。ゾーン参照は
  受理) は入口状態側の残FAILとして維持する。

正常入力バイト不変: Align のみ `9d2643200f39f2b7`、
fn CLEAR/return DEPTH なし (通常入力) `0acc81d3ed7bd2b5`、
fn 両枝 CLEAR 後 DEPTH (compiler92 受理)
`b49cfa67631a7153`、fn ループ内 CLEAR/break DEPTH なし
(通常入力) `a72903b235e8dbce` (いずれも先頭16桁、
是正前実測と一致)。非 fallthrough 腕で受理される形は
CLEAR/return 後 DEPTH `57935b559bfd55a5`、ループ内
CLEAR/break 後 DEPTH `4912ae76caf6facf`、連鎖
CLEAR/return/CLEAR 後 DEPTH `bc8fef1ae1f6414e`
(是正後実測で固定)。

旧期待追随: `kit/patched/test_compiler93_residual_b.py`
の「else-if中間枝returnのみ; TH108」、
`test_compiler94_residual_b.py` の「入れ子内側returnのみ
枝; TH108」、`test_compiler96_residual_b.py` の「直前合流
CLEAR/return後BAL/スカラー; TH108」3件は本是正の閉じた
対象そのものだったため、最終枝/内側他枝スカラー・直前
合流スカラー/return の境界 (TH108) へ寄せた (期待緩和
ではない。受理形は新規テストで固定済み)。他に本是正で
閉じた対象の旧期待は無かった。

## テスト

新規 `kit/patched/test_compiler97_residual_b.py`
66/66 PASS。受理形 (CLEAR/return、return/CLEAR、
スカラー/asm 呼出+return、return 式 asm 呼出、
BAL+return/CLEAR、連鎖2形、入れ子合流2形、直前合流後
BAL/スカラー・no-else BAL、ループ内 break/continue・
for・スカラー+break・合流後 BAL/スカラー、glyph/prep
ループ、ループ内 return、入れ子 if/while 後 return、
ヘッダ asm 呼出2形、輪郭・点・ゾーン・CVT、break/CLEAR
ゾーン、両腕 return ゾーン、keep-append fn/glyph)、
証明を切る形 (スカラー/return、BAL/return 入口証明なし、
CLEAR/BAL+return 残FAIL、最終 else 無し skip 2形、連鎖
スカラー/return/CLEAR、条件付き return 2形、入れ子
while break、裸ブロック/unsafe 内 return 残FAIL、
ループ後 DEPTH、入れ子 while break、直前合流
スカラー/return・gap asm 呼出、範囲外維持、漏れ腕
TH115 2形、未定義 TH057、シャドウ TH011、ループ外
break TH013、glyph return TH015、break/CLEAR SHC
TH109、スカラー腕入れ子均衡・while 合流・外側入口の
残FAIL、keep-append スカラー/break)、バイト不変7件を
含む。

関連回帰 (分母は各スイート単独、受け入れ31件は触れて
いないため合算・報告しない):

- `kit/patched/test_compiler96_residual_b.py` 50/50、
  `test_compiler95_residual_b.py` 60/60、
  `test_compiler94_residual_b.py` 56/56、
  `test_compiler93_residual_b.py` 56/56、
  `test_compiler92_residual_b.py` 41/41、
  `test_compiler91_residual_b.py` 33/33、
  `test_compiler90_residual_b.py` 42/42、
  `test_compiler89_residual_b.py` 33/33、
  `test_fullpath.py` 39/39、`test_fullpath2.py` 50/50、
  `test_fullpath3.py` 43/43 (いずれも exit 0、
  UNINTEGRATED 3件の FAIL 表示は従来どおり)、
  `test_k05_typecheck.py` 154/154、
  `test_storage_accounting.py` 24/24、
  `test_k06_when.py` 71/71、`test_k06_stab.py` 64/64。
- TH108 を含む他の kit スイートも全 exit 0:
  `test_k04_2.py` 12/12、`test_k04_round2.py` 47/47、
  `test_promotion_c05_f01.py` 123/123、
  `test_promotion_c06_c03.py` 126/126、
  `test_ref6_e14.py` 189/189、`test_refparser.py`
  133/133。modify 系には触れていないため実行して
  いない (統合側で確認)。

## 変更ファイル

- `kit/patched/fullpath.py`
- `kit/patched/test_compiler97_residual_b.py` (新規)
- `kit/patched/test_compiler93_residual_b.py`
  (中間枝 return 1件を最終枝スカラー境界へ追随)
- `kit/patched/test_compiler94_residual_b.py`
  (入れ子内側 return 1件を内側他枝スカラー境界へ追随)
- `kit/patched/test_compiler96_residual_b.py`
  (直前合流 CLEAR/return 1件をスカラー/return 境界へ追随)
- `reports/compiler97-residual-b.md` (本報告)

ZIP・push は行っていない。受け入れ31件には触れて
いない。

## 残FAIL

- exit 腕内の asm ブロックが直前ブロックでその出口が
  未証明な形 (CLEAR/BAL+return。直前ブロックの
  depth_exit ゲートで合流証明へ入らない)、裸ブロック・
  unsafe/compute ラッパ内の無条件 exit、条件付き exit
  のみで fallthrough しないことが証明できる形 (入れ子
  if/else 両腕 exit 等)、外側構造の入口から証明される
  入口証明、スカラー腕内の入れ子均衡ブロック、
  while/for 合流への引き継ぎ (合流前 CLEAR + BAL ループ
  後の DEPTH 等)、呼出箇所の深度集合の証明、保持部
  残余が実際に0の keep-append での DEPTH 正確値、gap に
  asm を含む/呼ぶ呼出・宣言済みでない呼出がある形は
  未実施で、安全側過剰拒否として継続する。深度証明が
  通っても入口 RP/ZP 未知により SHC 等が TH109 になる
  形も入口状態側の残FAILである。
- 保持命令列側の輪郭番号・twilight 頭打ち・保持側
  ゾーン番号、区間証明できない形の過剰拒否の残り
  (`ABS(MPS)` 等)、入口 RP 未知、UNINTEGRATED 3件
  ほか既知残FAILは継続する。
- GA・仕様凍結・完了宣言はしていない。rc64 凍結版と
  beta1 成果物は不変。serif 系 TH067 は緩和して
  いない。

## 統合担当への明記 (仕様変更履歴97への追記文案)

> compiler97 (系統B): asm の `DEPTH` 正確値証明の
> 後続ブロックへの引き継ぎ (compiler90/91/92/93/94/95/96)
> は、合流へ到達しない腕を数える。従来は
> `if { CLEAR } else { return 1; }` の後の別ブロックの
> `DEPTH` 輪郭・点・ゾーン・CVT 参照が、合流へ到達する
> のは CLEAR 腕だけでも TH108／TH025／TH109／TH105／
> TH115 になる過剰拒否だった (連鎖・入れ子合流の return
> 腕、直前合流 CLEAR/return 後の均衡/スカラー合流、
> ループ内 CLEAR/break・CLEAR/continue の後のループ内
> DEPTH も同じ)。腕直下に無条件の return/break/continue
> 文がある腕は合流へ到達しないため、その手前で深度を
> どう動かしても合流の正確値を空虚に証明する。他の腕と
> 最終 else 無し文の skip 経路は従来どおり証明が要り、
> 条件付き exit、証明の無い兄弟腕、ループ外への合流
> 引き継ぎ、exit 腕内の asm ブロックが直前ブロックで
> 出口未証明な形は従来どおり区間 [追跡深度, 未証明] と
> し、範囲外参照も既存診断のままである (新規診断コード
> なし)。正常入力の生成バイトは不変。スカラー腕内入れ子
> 均衡ブロック、while/for 合流への引き継ぎ、外側構造
> 入口のみ、呼出箇所深度集合の証明と保持部残余の証明は
> 残FAILとして維持する。
