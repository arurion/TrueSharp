# compiler95 残FAIL修正 系統B 報告

担当: compiler94 残FAILのうち kit/fullpath 系
「片枝に asm ブロックが無い形の一部 (合流前 CLEAR +
片枝 CLEAR 等) の合流への DEPTH 正確値証明の引き継ぎ」
(compiler90–94 の拡張) を実測し、安全に証明できる範囲で
引き継ぎを拡張して過剰拒否を縮小すること。証明できない
形は従来どおり既存診断のまま (新規診断コードなし)。

結論: 腕証明へ入口証明を伝播させ、合流前 (または腕内) の
正確値証明を、asm ブロックの無い中立な片枝と、最終 else
無しの文の skip 経路へ引き継ぐようにした。else-if 連鎖の
スカラー腕、腕内 CLEAR 後の入れ子 BAL/スカラー合流と
入れ子 no-else 均衡も同じ伝播で閉じた。GA・凍結・完了
宣言はしていない。serif 系 TH067 の緩和なし。仕様・
STATUS・統合報告・生成器・modify 系には触れていない
(仕様変更履歴95の文案を末尾に明記)。

## 候補の実測比較と選定理由

残FAIL候補を実測した:

- 合流前 CLEAR + 片枝スカラー (BAL/スカラー、
  スカラー/CLEAR、CLEAR/スカラー、連鎖のスカラー腕、
  最終 else 無し、腕内 CLEAR 後の入れ子 BAL/スカラー・
  入れ子 no-else 均衡) は全て TH108 だった。全経路が
  正確値を保つことが腕単位で証明でき、安全側過剰拒否で
  ある。安全側でない既存受理はこの候補群では見つから
  なかった (スカラー/スカラーは合流前 CLEAR の gap
  中立で既に受理され、深度は実際に保たれる)。
- return/break/continue のみの腕 (合流へ到達しない
  経路) も TH108 のままであるが、腕の非 fallthrough 性の
  判定 (無条件 exit の構文位置) が別途必要で、今回の
  入口証明伝播とは独立のクラスとして残した。
- 直前の合流だけで証明される形 (両枝 CLEAR 合流の後の
  BAL/スカラー)、外側構造の入口から証明される形
  (合流前 CLEAR の外側腕内の入れ子 BAL/スカラー合流後
  DEPTH)、スカラー腕内の入れ子均衡ブロック
  (入口証明が直前ブロック引き継ぎで証明できないため
  均衡ブロックの出口正確値が記録されていない形) は、
  今回の伝播では閉じず TH108 のまま残FAILとした。
- 呼出箇所深度集合・保持部残余の証明、保持命令列側の
  輪郭番号・twilight 頭打ち・保持側ゾーン番号、区間証明
  できない形は今回の対象外で継続する。

よって、証明可能で安全に閉じられる1クラスとして合流前
証明の片枝・skip 経路への引き継ぎを選んだ。

## 是正前の実測

fn 内 (式呼出 `var x = 1 + 2 + f();`、呼出時深度2) で:

- 合流前 CLEAR の `if { BAL } else { var a: int = 1; }`
  後の別ブロック `asm { DEPTH[]; SHC[0]; }` は TH108。
  スカラー/CLEAR、CLEAR/スカラー、連鎖 BAL/スカラー/
  CLEAR・スカラー/BAL/スカラー、no-else BAL/CLEAR、
  連鎖 no-else BAL/スカラー・スカラー/BAL、ヘッダ
  asm-free 呼出、gap asm-free 呼出、腕内 CLEAR 後の
  入れ子 BAL/スカラー・入れ子 no-else BAL、else 腕内
  CLEAR 後の入れ子 BAL/スカラー、腕スカラー接頭辞後の
  入れ子合流、入れ子 BAL/スカラー+外側スカラー、
  スカラー腕の asm-free 呼出・while スカラー・return・
  入れ子 no-else CLEAR、ループ内 CLEAR 後の
  BAL/スカラー、合流後 else 内 DEPTH、点/ゾーン/CVT
  参照、Modify keep-append 相当の glyph/prep でも
  同じだった。
- 合流へ到達する全経路は、合流前 (または腕内) の CLEAR
  で物理深度が追跡残余に戻った後、均衡ブロック・
  スカラー文・skip 経路のいずれかを通り、深度は保たれる。
  安全側過剰拒否である。

## 是正内容

`kit/patched/fullpath.py` のみ (本体、
`_asm_depth_carryover`):

- 腕の証明 (`prove_arm`) に入口証明を持たせた。腕は
  従来の (a) 腕直下の正確値・均衡ブロック、(b) 腕直下の
  if/else (または else-if 連鎖) の全腕の再帰証明、に
  加え、(c) 入口が証明済みで asm ブロックが全く無く
  腕全体が中立 (推移的 asm-free でない通常呼出が無い)
  場合にも腕出口の正確値を証明する。スカラー文・
  メソッド呼出・asm-free 呼出は深度を動かさず、
  return/break/continue 経路は合流へ到達しない。
- 文の証明 (`prove_statement`) は全腕の証明に加え、
  最終 else が無い場合は入口証明と全ヘッダ中立で
  skip 経路も証明することを要求する (`statement_arms`
  を最終 else 無し対応にした)。各腕の入口証明には、
  その腕へ到達する経路で評価されるヘッダの中立性も
  要る (asm 呼出ヘッダの後のスカラー腕は動いた深度を
  保つだけであり、後続ヘッダは先行腕に影響しないため
  先行スカラー腕+後続 asm 呼出ヘッダの CLEAR 腕は
  受理される)。
- 文の入口証明 (`prove_before`) は、文と同じ構造階層の
  直前の直接正確値・均衡ブロック (同一追跡残余、間に
  asm ブロック無し、gap 中立)、または入れ子文では
  外側腕の入口証明を中立で asm の無い腕接頭辞越しに
  運んだものに限る。直前の合流だけで証明される形と
  外側構造の入口から証明される形は数えない。
- 合流前証明が無い形 (未証明 BAL を含む)、非中立の
  ヘッダ/gap/スカラー腕/BAL 尾、証明ブロックと文の間の
  asm ブロック、while/for へ入る形・ループを出る合流は
  従来どおり区間 [追跡深度, 未証明] で既存診断
  TH108／TH025／TH109／TH105／TH115 のまま (新規診断
  コードなし。未定義は TH057、シャドウは TH011 の既存
  診断が先に立つ)。範囲外参照 (合流前 CLEAR +
  BAL/スカラー後の DEPTH+1 輪郭1、DEPTH+8 点8) も
  既存診断のままである。

正常入力バイト不変: Align のみ `9d2643200f39f2b7`、
fn 合流前 CLEAR スカラー/スカラー DEPTH (既存受理)
`9c618c4692706f1a`、fn 合流前 CLEAR BAL/スカラー
DEPTH なし (通常入力) `01cb3e1dd90aacd0`、fn 両枝
CLEAR 後 DEPTH (compiler92 受理) `b49cfa67631a7153`、
fn 入れ子 else 全枝 CLEAR 後 DEPTH (compiler94 受理)
`77e8d328f9b8137c` (いずれも先頭16桁、是正前実測と
一致)。合流前証明で受理される形は `7b3011fc5b547583`
(是正後実測で固定)。

旧期待追随: `kit/patched/test_compiler92_residual_b.py`
の「then/else 証明後入れ子 asm; DEPTH は TH108」2件、
`test_compiler93_residual_b.py` の「else-if 中間枝証明後
入れ子 asm; DEPTH は TH108」1件、
`test_compiler94_residual_b.py` の「合流前 CLEAR +
内側スカラー枝; DEPTH は TH108」1件は本是正の閉じた
対象そのものだったため、入れ子ヘッダ asm 呼出・内側
スカラー枝 asm 呼出の境界 (TH108) へ寄せた (期待緩和
ではない。受理形は新規テストで固定済み)。

## テスト

新規 `kit/patched/test_compiler95_residual_b.py`
60/60 PASS。受理形 (BAL/スカラー、スカラー/CLEAR、
CLEAR/スカラー、連鎖スカラー腕2形、no-else BAL/CLEAR、
連鎖 no-else 2形、ヘッダ/gap asm-free 呼出、先行
スカラー腕+後続 asm 呼出ヘッダ、腕内 CLEAR 入れ子
BAL/スカラー・no-else BAL、else 腕内 CLEAR 入れ子、
腕スカラー接頭辞入れ子、入れ子+外側スカラー、
スカラー腕 asm-free 呼出/while/return/入れ子 no-else
CLEAR、ループ内 CLEAR、gap asm-free、合流後 else 内、
輪郭・点・ゾーン・CVT、keep-append glyph/prep)、
証明を切る形 (合流前証明なし・未証明 BAL、ヘッダ
asm 呼出3形+連鎖 no-else、スカラー腕/gap/BAL 尾/
CLEAR 尾 asm 呼出、腕内入れ子 asm 呼出・ヘッダ呼出、
介在合流・直前合流のみ、外側腕内合流、while 内・
while へ入る形、連鎖 no-else 証明なし、スカラー腕
入れ子 BAL、未定義 TH057、シャドウ TH011、範囲外
維持、keep-append 証明なし)、バイト不変6件を含む。

関連回帰 (分母は各スイート単独、受け入れ31件は
触れていないため合算・報告しない):

- `kit/patched/test_compiler94_residual_b.py` 56/56、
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
- `modify/test_compiler85_k05b.py` 35/35、86_k05b
  43/43、87_k05b 64/64、88_k05b 44/44、
  `modify/test_compiler94_residual_a.py` 109/109
  (全て exit 0)。modify 系に本是正で閉じた対象の
  旧期待は無かった。

## 変更ファイル

- `kit/patched/fullpath.py`
- `kit/patched/test_compiler95_residual_b.py` (新規)
- `kit/patched/test_compiler92_residual_b.py`
  (証明後入れ子 asm 2件を入れ子ヘッダ asm 呼出境界へ
  追随)
- `kit/patched/test_compiler93_residual_b.py`
  (中間枝証明後入れ子 asm 1件を同境界へ追随)
- `kit/patched/test_compiler94_residual_b.py`
  (合流前 CLEAR + 内側スカラー枝1件を内側スカラー枝
  asm 呼出境界へ追随)
- `reports/compiler95-residual-b.md` (本報告)

ZIP・push は行っていない。受け入れ31件には触れて
いない。

## 残FAIL

- return/break/continue のみの腕 (合流へ到達しない
  経路) を証明に数える形、直前の合流だけで証明される
  入口証明、外側構造の入口から証明される入口証明、
  スカラー腕内の入れ子均衡ブロック (入口証明が直前
  ブロック引き継ぎで証明できず出口正確値が記録されて
  いない形)、呼出箇所の深度集合の証明 (文呼出のみの
  fn でも CLEAR なしでは `DEPTH;SHC` は TH108 のまま)、
  保持部残余が実際に0の keep-append での DEPTH
  正確値、gap に asm を含む/呼ぶ呼出・宣言済みでない
  呼出がある形、while/for へ入る形・ループを出る
  合流への引き継ぎは未実施で、安全側過剰拒否として
  継続する。深度証明が通っても入口 RP/ZP 未知により
  SHC 等が TH109 になる形 (入れ子スカラー/CLEAR +
  外側スカラー後の SHC) も入口状態側の残FAILである。
- 保持命令列側の輪郭番号・twilight 頭打ち・保持側
  ゾーン番号、区間証明できない形の過剰拒否の残り
  (`ABS(MPS)` 等)、入口 RP 未知、UNINTEGRATED 3件
  ほか既知残FAILは継続する。
- GA・仕様凍結・完了宣言はしていない。rc64 凍結版と
  beta1 成果物は不変。serif 系 TH067 は緩和して
  いない。

## 統合担当への明記 (仕様変更履歴95への追記文案)

> compiler95 (系統B): asm の `DEPTH` 正確値証明の
> 後続ブロックへの引き継ぎ (compiler90/91/92/93/94) は、
> 合流前 (または腕内) の正確値証明を、asm ブロックの
> 無い中立な片枝と、最終 else 無しの文の skip 経路へも
> 行う。従来は合流前 `CLEAR` の後の
> `if { BAL } else { var a: int = 1; }` のように
> スカラー腕に証明ブロックが無い形や最終 else 無しの
> 文では、全経路が正確値を保っていても合流後の別
> ブロックの `DEPTH` 輪郭・点・ゾーン・CVT・個数参照が
> TH108／TH025／TH109／TH105／TH115 になる過剰拒否
> だった。入口証明は、文と同じ構造階層の直前の直接
> 正確値・均衡ブロック (同一追跡残余、間に asm
> ブロック無し、gap 中立)、または入れ子文では外側腕の
> 入口証明を中立で asm の無い腕接頭辞越しに運んだものに
> 限り、各腕ではその腕へ到達する経路で評価される
> ヘッダの中立性も要る。合流前証明が無い形、非中立の
> ヘッダ/gap/スカラー腕、直前の合流だけ・外側構造の
> 入口だけから証明される形、while/for へ入る形・
> ループを出る合流は従来どおり区間 [追跡深度, 未証明]
> とし、範囲外参照も既存診断のままである (新規診断
> コードなし)。正常入力の生成バイトは不変。
> return/break/continue のみの腕、呼出箇所深度集合の
> 証明と保持部残余の証明は残FAILとして維持する。
