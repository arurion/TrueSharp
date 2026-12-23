# compiler96 残FAIL修正 系統B 報告

担当: compiler95 残FAILのうち kit/fullpath 系で、安全側で
ない既存受理を優先して候補実測比較し、無ければ証明可能
範囲の過剰拒否縮小 (compiler90–95 の DEPTH 正確値証明
引き継ぎの続き) を1クラス選んで是正すること。証明できない
形は従来どおり既存診断のまま (新規診断コードなし)。

結論: 「直前の合流だけで証明される入口証明」を選んだ。
文の入口証明へ、同じ構造階層の直前の if/else 文 (else-if
連鎖含む) の合流が再帰的に証明する正確値を加え、合流が
連鎖する形 (合流→BAL/スカラー合流、3・4合流連鎖、合流後
no-else、腕内合流連鎖等) の過剰拒否を縮小した。GA・凍結・
完了宣言はしていない。serif 系 TH067 の緩和なし。仕様・
STATUS・統合報告・modify 系・ga-lean には触れていない
(仕様変更履歴96の文案を末尾に明記)。受け入れ31件には
触れていない。

## 候補の実測比較と選定理由

残FAIL候補を実測した (fn 内、式呼出 `var x = 1 + 2 + f();`、
呼出時深度2、合流後の別ブロック `asm { DEPTH[]; SHC[0]; }`):

- 安全側でない既存受理は候補群で見つからなかった。
  漏れる腕 (CLEAR/漏れ、合流前 CLEAR + BAL/漏れ、直前合流
  CLEAR/漏れ) は TH115、範囲外参照は既存診断、while 内
  CLEAR の後のループ外 DEPTH (0回反復経路) は TH108、
  break 腕の後のループ外 DEPTH は TH108 のままだった。
- return/break/continue のみの腕 (CLEAR/return、
  return/CLEAR、連鎖の return 腕、ループ内 CLEAR/break・
  CLEAR/continue) は全て TH108。腕の非 fallthrough 性と
  break/continue の到達先 (ループ再入) の判定が別途必要で、
  独立のクラスとして残した。
- 直前の合流だけで証明される形 (CLEAR/CLEAR 合流の後の
  BAL/スカラー、合流前 CLEAR + CLEAR/スカラー合流の後の
  BAL/スカラー、3合流連鎖、合流後 no-else BAL、腕内合流
  連鎖) は全て TH108。全経路が正確値を保つことが既存の
  腕証明の再帰でそのまま証明でき、安全側過剰拒否である。
- 外側構造の入口のみ (合流前 CLEAR の外側腕内の入れ子
  BAL/スカラー合流後 DEPTH、else 腕形、スカラー接頭辞形)
  は TH108 のまま残した。外側腕の入口証明の導出
  (外側ヘッダ中立性を含む) が別途必要である。
- スカラー腕内入れ子均衡ブロック (合流前 CLEAR +
  BAL/スカラー腕内入れ子 no-else BAL、入れ子 BAL/BAL、
  スカラー後直接 BAL) は TH108 のまま残した。腕内均衡
  ブロックの出口正確値が記録されていない (ブロック解析
  順序では入口未証明) ため、履歴への均衡効果の記録が
  別途必要である。
- while/for 合流への引き継ぎは、合流前 CLEAR + スカラー
  ループ後の DEPTH と for 形は既に受理され (深度は実際に
  保たれる)、合流前 CLEAR + BAL ループ後は TH108 のまま
  残した。ループ本体の均衡証明が別途必要である。
- 呼出箇所深度集合・保持部残余の証明、保持命令列側の
  輪郭番号・twilight 頭打ち・保持側ゾーン番号、区間証明
  できない形は今回の対象外で継続する。

よって、証明可能で安全に閉じられる1クラスとして直前合流
の入口証明を選んだ。

## 是正前の実測

fn 内で:

- `if { CLEAR } else { CLEAR } if { BAL } else { var a: int = 1; }`
  後の DEPTH 輪郭参照は TH108。合流前 CLEAR + 介在合流
  CLEAR/スカラー後の BAL/スカラー、3合流連鎖、合流後
  no-else BAL/CLEAR、連鎖合流後の BAL/スカラー、直前
  no-else BAL 合流後の BAL/スカラー、直前入れ子合流腕後、
  gap asm-free 呼出・gap スカラー、後段ヘッダ asm-free
  呼出、腕内合流連鎖 (then/else)、ループ内合流連鎖、
  合流連鎖後 if 腕内 DEPTH、点/ゾーン/CVT 参照、
  Modify keep-append 相当の glyph/prep でも同じだった。
- 全経路は直前合流で物理深度が追跡残余に戻った後、
  均衡ブロック・スカラー文・skip 経路のいずれかを通り、
  深度は保たれる。安全側過剰拒否である。

## 是正内容

`kit/patched/fullpath.py` のみ (本体、
`_asm_depth_carryover` の `prove_before`):

- 文の入口証明に直前合流を追加した。同じ構造階層
  (parent_path) の直前に直接ある if/else 文 (else-if
  連鎖含む) の合流が、既存の腕証明 (`prove_statement`) で
  同じ追跡残余の正確値を再帰的に証明し、合流と文の間に
  asm ブロックが無く gap が中立 (推移的 asm-free でない
  通常呼出が無い、compiler91 中立性) な場合に、文の入口は
  証明済みとする。その文自身の入口証明も同じ方法で得る
  ため合流は連鎖する (位置は単調に前へ進むため再帰は
  終了する。合流連鎖で前段を繰り返し証明しないよう
  `prove_before` をメモ化した)。
- 文へ到達する全経路は、同じ構造実行の中で直前合流を
  先に通っている。gap 内の break/continue/return 経路は
  その反復では文へ到達せず、後の反復では直前合流を
  再び先に通るため、残余が文入口の物理深度である。
- 直前合流が証明しない形 (入口証明の無い BAL/スカラー
  合流、スカラー腕の前の asm 呼出ヘッダ、入口証明の無い
  no-else 合流)、非中立 gap、合流と文の間の asm
  ブロック、while/for や when/stab/compose 内の合流
  (parent_path 直下の第一要素がその構造になるため一致
  しない)、外側構造の入口だけから証明される形は従来
  どおり区間 [追跡深度, 未証明] で既存診断
  TH108／TH025／TH109／TH105／TH115 のまま (新規診断
  コードなし。未定義は TH057、シャドウは TH011、漏れる
  腕は TH115 の既存診断が先に立つ)。範囲外参照
  (合流連鎖後 DEPTH+1 輪郭1、DEPTH+8 点8) も既存診断
  のままである。

正常入力バイト不変: Align のみ `9d2643200f39f2b7`、
fn 合流連鎖 DEPTH なし (通常入力) `a4ebab75801d606b`、
fn 両枝 CLEAR 後 DEPTH (compiler92 受理)
`b49cfa67631a7153`、fn 合流前 CLEAR BAL/スカラー後
DEPTH (compiler95 受理) `7b3011fc5b547583`、fn
CLEAR/return DEPTH なし (通常入力) `0acc81d3ed7bd2b5`
(いずれも先頭16桁、是正前実測と一致)。直前合流で
受理される形は `3edb903de575027c` (是正後実測で固定)。

旧期待追随: `kit/patched/test_compiler95_residual_b.py`
の「介在合流 CLEAR/スカラー後 BAL/スカラー; TH108」
「直前合流 CLEAR/CLEAR 後 BAL/スカラー; TH108」2件と、
`test_compiler94_residual_b.py` の「入れ子合流後均衡
if 無else; TH108」1件は本是正の閉じた対象そのもの
だったため、合流間 gap asm 呼出・後段ヘッダ asm 呼出・
if 無else ヘッダ asm 呼出の境界 (TH108) へ寄せた
(期待緩和ではない。受理形は新規テストで固定済み)。
他に本是正で閉じた対象の旧期待は無かった。

## テスト

新規 `kit/patched/test_compiler96_residual_b.py`
50/50 PASS。受理形 (直前合流後 BAL/スカラー、介在合流、
3・4合流連鎖、合流後 no-else BAL/CLEAR、連鎖合流後、
直前 no-else 合流後、直前入れ子合流腕後、gap asm-free
呼出・gap スカラー、後段ヘッダ asm-free 呼出、腕内合流
連鎖3形、ループ内合流連鎖、合流連鎖後 if 腕内、輪郭・
点・ゾーン・CVT、keep-append glyph/prep)、証明を切る形
(直前合流入口証明なし、直前合流ヘッダ asm 呼出、gap
asm 呼出、後段ヘッダ/スカラー腕 asm 呼出、介在 asm
ヘッダ合流、while 内合流・合流後 while 内 DEPTH、
no-else 入口証明なし2形、腕内合流・他腕スカラー、
return 腕・外側入口・スカラー腕入れ子均衡の残FAIL、
未定義 TH057、シャドウ TH011、漏れ腕 TH115、範囲外
維持、keep-append 入口証明なし)、バイト不変6件を含む。

関連回帰 (分母は各スイート単独、受け入れ31件は触れて
いないため合算・報告しない):

- `kit/patched/test_compiler95_residual_b.py` 60/60、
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
- `kit/patched/test_compiler96_residual_b.py` (新規)
- `kit/patched/test_compiler95_residual_b.py`
  (介在合流・直前合流2件を gap/ヘッダ asm 呼出境界へ
  追随)
- `kit/patched/test_compiler94_residual_b.py`
  (入れ子合流後均衡 if 無else 1件をヘッダ asm 呼出境界へ
  追随)
- `reports/compiler96-residual-b.md` (本報告)

ZIP・push は行っていない。受け入れ31件には触れて
いない。

## 残FAIL

- return/break/continue のみの腕 (合流へ到達しない
  経路) を証明に数える形、外側構造の入口から証明される
  入口証明、スカラー腕内の入れ子均衡ブロック (入口証明
  が直前ブロック引き継ぎで証明できず出口正確値が記録
  されていない形)、while/for 合流への引き継ぎ (合流前
  CLEAR + BAL ループ後の DEPTH 等)、呼出箇所の深度集合
  の証明 (文呼出のみの fn でも CLEAR なしでは
  `DEPTH;SHC` は TH108 のまま)、保持部残余が実際に0の
  keep-append での DEPTH 正確値、gap に asm を含む/呼ぶ
  呼出・宣言済みでない呼出がある形は未実施で、安全側
  過剰拒否として継続する。深度証明が通っても入口
  RP/ZP 未知により SHC 等が TH109 になる形も入口状態側
  の残FAILである。
- 保持命令列側の輪郭番号・twilight 頭打ち・保持側
  ゾーン番号、区間証明できない形の過剰拒否の残り
  (`ABS(MPS)` 等)、入口 RP 未知、UNINTEGRATED 3件
  ほか既知残FAILは継続する。
- GA・仕様凍結・完了宣言はしていない。rc64 凍結版と
  beta1 成果物は不変。serif 系 TH067 は緩和して
  いない。

## 統合担当への明記 (仕様変更履歴96への追記文案)

> compiler96 (系統B): asm の `DEPTH` 正確値証明の
> 後続ブロックへの引き継ぎ (compiler90/91/92/93/94/95)
> は、文の入口証明を直前の合流からも得る。従来は
> `if { CLEAR } else { CLEAR }` の合流の後の
> `if { BAL } else { var a: int = 1; }` のように、直前
> 合流が正確値を証明していても、文の入口証明が直前の
> 直接正確値・均衡ブロックか外側腕の入口証明の運搬だけ
> だったため、全経路が正確値を保っていても合流後の別
> ブロックの `DEPTH` 輪郭・点・ゾーン・CVT・個数参照が
> TH108／TH025／TH109／TH105／TH115 になる過剰拒否
> だった。入口証明は、文と同じ構造階層の直前に直接ある
> if/else 文 (else-if 連鎖含む) の合流が再帰的に証明する
> 正確値 (その文自身の入口証明も同じ方法で得るため合流
> は連鎖する) で、合流と文の間に asm ブロックが無く gap
> が中立な場合にも得られる。直前合流が証明しない形
> (入口証明の無い BAL/スカラー合流、スカラー腕の前の
> asm 呼出ヘッダ)、非中立 gap、while/for 内の合流、
> 外側構造の入口だけから証明される形は従来どおり区間
> [追跡深度, 未証明] とし、範囲外参照も既存診断のまま
> である (新規診断コードなし)。正常入力の生成バイトは
> 不変。return/break/continue のみの腕、スカラー腕内
> 入れ子均衡ブロック、while/for 合流への引き継ぎ、呼出
> 箇所深度集合の証明と保持部残余の証明は残FAILとして
> 維持する。
