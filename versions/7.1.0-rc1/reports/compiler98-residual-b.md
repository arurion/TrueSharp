# compiler98 残FAIL修正 系統B 報告

担当: asm の DEPTH 正確値証明の引き継ぎ残り
(スカラー腕内入れ子均衡ブロックの入口証明、
while/for 合流への引き継ぎ、CLEAR/BAL+return 等) の
うち、安全に証明できる形を実測で選び、過剰拒否
(TH108 等) を解消すること。安全側でない受理を新たに
生まないこと (範囲外参照は既存診断のまま)。正常入力
の生成バイト不変、新規診断コードなし。証明できない
形は残FAILとして明記すること。

結論: 「均衡ブロックの入口証明」と「CLEAR/BAL+return」
の2形を選んだ。履歴に均衡効果 (既知・下溢れなし・
net 0) を記録し、入口が証明された腕の均衡ブロックと、
exit 腕内に直前ブロックがある合流を数えるよう拡張
して、合流前 CLEAR + BAL/BAL、スカラー腕内入れ子
no-else BAL、入れ子 BAL/BAL、スカラー後直接 BAL、
CLEAR/BAL+return・BAL+break/continue 等の過剰拒否を
縮小した。GA・凍結・完了宣言はしていない。serif 系
TH067 の緩和なし。仕様・STATUS・統合報告・modify 系・
ga-lean には触れていない (仕様変更履歴98の文案を
末尾に明記)。受け入れ31件には触れていない。

## 候補の実測比較と選定理由

残FAIL候補を実測した (fn 内、式呼出
`var x = 1 + 2 + f();`、呼出時深度2、合流後の別
ブロック `asm { DEPTH[]; SHC[0]; }`):

- 安全側でない既存受理は候補群で見つからなかった。
  漏れ+return 腕は TH115、範囲外参照は既存診断、
  入口証明なし BAL/BAL・スカラー/BAL+return・
  BAL/BAL+return、条件付き return (入れ子 if 内のみ・
  BAL+条件付き return)、入れ子両腕 return、裸
  ブロック・unsafe ラッパ内 BAL+return、while/for
  合流後の DEPTH、外側腕内入れ子 BAL/BAL 後の DEPTH、
  合流前 CLEAR + ループ内 BAL/BAL は TH108 のまま
  だった。下溢れ均衡形 (POP+PUSH) と入れ子漏れは
  TH115。
- スカラー腕内入れ子均衡ブロック (合流前 CLEAR +
  BAL/スカラー腕内入れ子 no-else BAL、入れ子
  BAL/BAL、スカラー後直接 BAL) と、さらに単純な
  合流前 CLEAR + BAL/BAL は全て TH108。均衡
  ブロックの入口は証明されているのに、兄弟腕の
  ブロックがソース順で割り込むため出口正確値が
  記録されず、腕証明が均衡効果を知らなかった。
  履歴へ均衡効果を記録すれば既存の腕証明の再帰で
  そのまま証明できる安全側過剰拒否である。
- CLEAR/BAL+return (スカラー+BAL+return、連鎖・
  入れ子の BAL+return、ループ内 BAL+break/continue、
  for 内 BAL+break、while 内 BAL 後 return) は全て
  TH108。compiler97 は exit 腕を数えるが、直前
  ブロックがその腕内の均衡ブロックで出口未証明の
  ため合流証明自体が走らなかった。全腕が合流を
  証明する条件はそのままで、直前ブロックの出口
  証明だけが余分な門である。
- while/for 合流への引き継ぎ (合流前 CLEAR + BAL
  ループ/for 後の DEPTH、ループ内 CLEAR の後の
  ループ外 DEPTH、合流前 CLEAR + ループ内 BAL/BAL)
  は TH108 のまま残した。ループ本体の均衡証明と
  0回反復・break 経路・再入時の入口証明が別途
  必要である。
- 外側構造の入口のみ (合流前 CLEAR の外側腕内の
  入れ子 BAL/BAL 合流後 DEPTH) は TH108 のまま
  残した。外側腕の入口証明の導出が別途必要である。
- 腕内均衡2ブロック (スカラー+BAL+BAL、入れ子
  no-else BAL+BAL) は TH108 のまま残した。均衡の
  連鎖を腕証明で数える拡張が別途必要である。
- 呼出箇所深度集合・保持部残余の証明、保持命令列側
  の輪郭番号・twilight 頭打ち・保持側ゾーン番号、
  区間証明できない形は今回の対象外で継続する。

よって、証明可能で安全に閉じられる形として均衡
ブロックの入口証明と CLEAR/BAL+return を選んだ
(共通の原因は、均衡ブロックの出口正確値が記録
されず、合流証明が直前ブロックの出口証明を門に
していたことである)。

## 是正前の実測

fn 内で:

- 合流前 CLEAR + BAL/BAL、BAL/スカラー腕入れ子
  no-else BAL、入れ子 BAL/BAL、スカラー後直接 BAL、
  連鎖 BAL/BAL/BAL・BAL/スカラー/BAL・
  スカラー/BAL/BAL・最終 else 無し BAL/BAL、直前
  合流 CLEAR/CLEAR 後 BAL/BAL、ループ内
  CLEAR/BAL+break 後 BAL/BAL は TH108。
- CLEAR/BAL+return、スカラー+BAL+return、
  BAL+スカラー+return、BAL+asm 呼出+return、
  ヘッダ asm 呼出 CLEAR/BAL+return、連鎖・入れ子の
  BAL+return、ループ内 BAL+break/continue、for 内
  BAL+break、while 内 BAL 後 return、CLEAR/BAL+
  return 後の BAL/スカラー・no-else BAL・BAL/BAL、
  点/ゾーン/CVT 参照、Modify keep-append 相当の
  fn/glyph でも同じだった。
- 全経路は合流へ到達する腕で物理深度が追跡残余に
  戻り、exit 腕は合流へ到達しない。安全側過剰拒否
  である。
- 一方、入口証明なし BAL/BAL、asm 呼出ヘッダ/
  前置/後置/gap の均衡腕、直前合流 CLEAR/スカラー
  後 BAL/BAL は TH108 のままで、本是正でも閉じて
  いない (下記残FAIL)。

## 是正内容

`kit/patched/fullpath.py` のみ (本体、
`_asm_depth_carryover` と履歴記録):

- ブロック履歴に均衡効果 (既知・下溢れなし・net 0)
  を追加した (未符号化ブロックは均衡でない)。
- 入口が証明された腕 (ヘッダ中立、compiler95) は、
  最後の直接ブロックが同一追跡残余の均衡ブロックで、
  腕内に先行 asm ブロックが無く、前置と後置が中立で、
  腕内に後続 asm ブロックが無いとき、正確値を証明
  する。均衡ブロックは証明済み外側入口を保ち、
  入れ子文の入口証明にもなる (前置が中立・asm 無し
  の場合)。
- 合流証明は、直前ブロックが文の内側にあればその
  出口証明を要求しない。全腕が合流を証明する条件
  (直接正確値/入口証明均衡ブロック、入れ子合流、
  入口証明スカラー腕、非 fallthrough 腕) はそのまま
  で、直前ブロックの効果は証明する腕を通してしか
  合流へ届かない。漏れるブロックは TH115 のまま
  である。同一経路の直接引き継ぎは従来どおり直前
  ブロックの出口証明を要求する。
- 入口証明の無い均衡腕、asm 呼出ヘッダ/前置/後置/
  gap、腕内均衡2ブロック、while/for 合流への
  引き継ぎ、外側構造入口のみ、条件付き exit のみで
  fallthrough しない形 (入れ子両腕 exit、裸
  ブロック・unsafe ラッパ内 exit) は従来どおり区間
  [追跡深度, 未証明] で既存診断
  TH108／TH025／TH109／TH105／TH115 のまま
  (新規診断コードなし。未定義は TH057、シャドウは
  TH011、漏れる・下溢れる腕は TH115 の既存診断が
  先に立つ)。範囲外参照 (DEPTH+1 輪郭1、DEPTH+8
  点8、DEPTH+2 ゾーン2) も既存診断のままである。

正常入力バイト不変: Align のみ `9d2643200f39f2b7`、
fn CLEAR/BAL+return DEPTH なし (通常入力)
`86492f385e191613`、fn 合流前 CLEAR BAL/BAL DEPTH
なし (通常入力) `d72c08de727f0c8c`、fn CLEAR/return
後 DEPTH (compiler97 受理) `57935b559bfd55a5`、
fn 合流前 CLEAR BAL/スカラー後 DEPTH (compiler95
受理) `7b3011fc5b547583` (いずれも先頭16桁、是正前
実測と一致)。本是正で受理される形は
CLEAR/BAL+return 後 DEPTH `00f8da04c153689d`、
合流前 CLEAR BAL/BAL 後 DEPTH `3382e3be333c6259`、
合流前 CLEAR BAL/スカラー腕入れ子 no-else BAL 後
DEPTH `31fa988c23074c33` (是正後実測で固定)。

旧期待追随: `kit/patched/test_compiler97_residual_b.py`
の「CLEAR/BAL+return直前出口未証明; TH108」と
「合流前CLEAR スカラー腕入れ子no-else BAL; TH108」、
`test_compiler96_residual_b.py` と
`test_compiler95_residual_b.py` の同名の入れ子均衡
1件ずつ、計4件は本是正の閉じた対象そのものだった
ため、スカラー/BAL+return 入口証明なし・合流前証明
なしの境界 (TH108) へ寄せた (期待緩和ではない。
受理形は新規テストで固定済み)。他に本是正で閉じた
対象の旧期待は無かった。

## テスト

新規 `kit/patched/test_compiler98_residual_b.py`
78/78 PASS。受理形 (CLEAR/BAL+return 系18件:
スカラー前後・asm 呼出・ヘッダ asm 呼出・連鎖・
入れ子・ループ break/continue・for・while 後 return・
直前合流後 BAL/スカラー・no-else BAL・BAL/BAL・
点・ゾーン・CVT・両腕 BAL+return ゾーン、均衡入口
証明系15件: BAL/BAL、スカラー腕入れ子 no-else BAL・
入れ子 BAL/BAL・直接 BAL、連鎖3形・最終 else 無し、
直前合流後 BAL/BAL、BAL 後入れ子文、asm 無し呼出
前置/ヘッダ/gap、ループ内直前合流後 BAL/BAL、
入れ子後スカラー)、証明を切る形 (スカラー/BAL+
return・BAL/BAL+return・BAL/BAL 入口証明なし、
CLEAR/BAL fallthrough、条件付き return、漏れ
TH115、入口証明なし入れ子均衡、asm 呼出ヘッダ/
前置/後置/gap 5形、入れ子ヘッダ/後 asm 呼出、
腕内均衡2ブロック残FAIL 2形、下溢れ・入れ子漏れ
TH115、直前合流 CLEAR/スカラー後 BAL/BAL、外側
入口・ループ内 BAL/BAL・while/for 合流・入れ子
両腕 return・裸ブロック/unsafe 内 BAL+return の
残FAIL、範囲外維持3形、未定義 TH057、シャドウ
TH011、ループ後 DEPTH、keep-append 入口証明なし)、
keep-append 受理3件、バイト不変8件を含む。

関連回帰 (分母は各スイート単独、受け入れ31件は
触れていないため合算・報告しない):

- `kit/patched/test_compiler97_residual_b.py` 66/66、
  `test_compiler96_residual_b.py` 50/50、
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
- `kit/patched/test_compiler98_residual_b.py` (新規)
- `kit/patched/test_compiler97_residual_b.py`
  (CLEAR/BAL+return 1件と入れ子均衡1件を入口証明
  なし境界へ追随)
- `kit/patched/test_compiler96_residual_b.py`
  (入れ子均衡1件を合流前証明なし境界へ追随)
- `kit/patched/test_compiler95_residual_b.py`
  (入れ子均衡1件を合流前証明なし境界へ追随)
- `reports/compiler98-residual-b.md` (本報告)

ZIP・push は行っていない。受け入れ31件には触れて
いない。

## 残FAIL

- 腕内均衡2ブロックの連鎖 (スカラー+BAL+BAL、
  入れ子 no-else BAL+BAL)、while/for 合流への
  引き継ぎ (合流前 CLEAR + BAL ループ/for 後の
  DEPTH、合流前 CLEAR + ループ内 BAL/BAL、ループ内
  CLEAR の後のループ外 DEPTH)、外側構造の入口から
  証明される入口証明 (外側腕内入れ子 BAL/BAL 合流
  後 DEPTH)、条件付き exit のみで fallthrough
  しないことが証明できる形 (入れ子 if/else 両腕
  exit 等)、裸ブロック・unsafe/compute ラッパ内の
  無条件 exit、呼出箇所の深度集合の証明、保持部
  残余が実際に0の keep-append での DEPTH 正確値、
  gap に asm を含む/呼ぶ呼出・宣言済みでない呼出が
  ある形は未実施で、安全側過剰拒否として継続する。
  深度証明が通っても入口 RP/ZP 未知により SHC 等が
  TH109 になる形も入口状態側の残FAILである。
- 保持命令列側の輪郭番号・twilight 頭打ち・保持側
  ゾーン番号、区間証明できない形の過剰拒否の残り
  (`ABS(MPS)` 等)、入口 RP 未知、UNINTEGRATED 3件
  ほか既知残FAILは継続する。
- GA・仕様凍結・完了宣言はしていない。rc64 凍結版と
  beta1 成果物は不変。serif 系 TH067 は緩和して
  いない。

## 統合担当への明記 (仕様変更履歴98への追記文案)

> compiler98 (系統B): asm の `DEPTH` 正確値証明の
> 後続ブロックへの引き継ぎ (compiler90/91/92/93/94/
> 95/96/97) は、均衡ブロックの入口証明と exit 腕内の
> 直前ブロックを数える。従来は合流前 CLEAR +
> `if { BAL } else { BAL }` の後の別ブロックの
> `DEPTH` 輪郭・点・ゾーン・CVT 参照が、両腕とも
> 入口証明のある均衡ブロックでも TH108／TH025／
> TH109／TH105／TH115 になる過剰拒否だった
> (スカラー腕内入れ子 no-else BAL、入れ子 BAL/BAL、
> スカラー後直接 BAL も同じ)。均衡効果 (既知・
> 下溢れなし・net 0) を履歴に記録し、入口が証明
> された腕の最後の直接均衡ブロック (腕内先行 asm
> なし、前置・後置中立、後続 asm なし) が正確値を
> 証明する。また `if { CLEAR } else { BAL; return 1; }`
> の後の `DEPTH` も、直前ブロックが exit 腕内の
> 均衡ブロックで出口未証明のため TH108 だった
> (連鎖・入れ子の BAL+return、ループ内 BAL+break/
> continue も同じ)。合流証明は直前ブロックが文の
> 内側にあればその出口証明を要求せず、全腕が合流を
> 証明する条件はそのままである。同一経路の直接
> 引き継ぎは従来どおり直前ブロックの出口証明を
> 要求し、入口証明の無い均衡腕、asm 呼出ヘッダ/
> 前置/後置/gap、腕内均衡2ブロック、while/for
> 合流への引き継ぎ、外側構造入口のみ、条件付き
> exit のみで fallthrough しない形は従来どおり区間
> [追跡深度, 未証明] とし、範囲外参照も既存診断の
> ままである (新規診断コードなし)。正常入力の生成
> バイトは不変。呼出箇所深度集合の証明と保持部残余
> の証明は残FAILとして維持する。
