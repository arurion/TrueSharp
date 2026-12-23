# compiler94 残FAIL修正 系統B 報告

担当: compiler93 残FAILのうち kit/fullpath 系
「入れ子 `else { if ... }` 形の合流への DEPTH 正確値
証明の引き継ぎ」(compiler90–93 の拡張) を実測し、安全に
証明できる範囲で引き継ぎを拡張して過剰拒否を縮小する
こと。証明できない形は従来どおり既存診断のまま (新規
診断コードなし)。

結論: 腕の証明を再帰化し、腕直下の if/else (または
else-if 連鎖) の全腕が再帰的に証明する入れ子合流を
越えて DEPTH 正確値証明を引き継ぐようにした。入れ子
then 腕・二重入れ子・else-if 腕内の入れ子合流のみの腕も
同じ再帰で閉じた。入口状態 (loop/ZP/round/RP) は入れ子
合流でも既に正しく合流していたため是正していない
(下記実測)。GA・凍結・完了宣言はしていない。serif 系
TH067 の緩和なし。仕様・STATUS・統合報告・生成器・
modify 系には触れていない (仕様変更履歴94の文案を末尾に
明記)。

## 是正前の実測

fn 内 (式呼出 `var x = 1 + 2 + f();`、呼出時深度2) で、
入れ子合流の全枝が CLEAR していても、合流後の別
ブロックの DEPTH は区間 [追跡深度, 未証明] として
扱われていた (外側 else 腕に腕直下の証明ブロックが無く、
内側合流だけでは外側 then 経路が証明を迂回するため
compiler92/93 は対象外としていた)。

- `if (true) { asm { CLEAR[]; } } else { if (true) `
  `{ asm { CLEAR[]; } } else { asm { CLEAR[]; } } }`
  `asm { DEPTH[]; SHC[0]; }` は TH108。入れ子 then 腕
  (`if { if { CLEAR } else { CLEAR } } else { CLEAR }`)、
  二重入れ子 else、else-if 中間枝の入れ子合流のみの腕、
  点/ゾーン参照、while 本体内の入れ子合流、合流後 if 内
  DEPTH、Modify keep-append 相当 (入口深度未証明) の
  glyph/prep でも同じだった。
- 合流へ到達する全経路は外側 then 腕か内側のどちらかの
  腕を実行し、その腕の CLEAR の後では物理深度は追跡
  残余に戻っている。内側ヘッダは内側のどちらかの腕を
  実行する経路でのみ評価され、どちらも CLEAR で証明し
  直す。安全側過剰拒否である。
- 入口状態は是正前から入れ子合流を正しく合流していた:
  glyph で全枝 SLOOP2 の入れ子 else 合流後の SHP2 は
  受理、SHP1 リーク形は TH115、入れ子 then 腕・二重
  入れ子・else-if 腕内入れ子・while 本体内でも同じ
  だった (compiler93 の else-if 連鎖と違い、経路モデルが
  入れ子を平坦化しないため)。よって是正は深度証明だけ
  である。

## 是正内容

`kit/patched/fullpath.py` のみ (本体、`_asm_depth_carryover`):

- 腕の証明 (`prove_arm`) を再帰化した。腕は次のどちらかで
  腕出口の正確値を証明する: (a) compiler92/93 の直接条件
  (腕直下の最後の asm ブロックが正確値・均衡で対象と
  同一の追跡残余で終わり、その後に腕内 asm ブロックが
  無く、腕尾に推移的 asm-free でない通常呼出が無い)、
  または (b) 腕直下の if/else 文 (または else-if 連鎖) の
  全腕が再帰的に証明し、その合流後に腕内 asm ブロックが
  無く、合流から腕尾までに推移的 asm-free でない通常
  呼出が無い。腕直下の文は腕の全 fallthrough 経路で
  到達し (手前の return/break/continue は合流へ到達
  しない)、while/for や when/stab/compose の中の文は
  腕直下ではないため数えない。ヘッダは腕が証明し直す
  前に評価されるため問題にならない。証明は腕パスと
  腕スパンでメモ化し、再帰は腕パスが伸びる方向にだけ
  進む。
- 引き継ぐ合流は、前ブロックと対象ブロックの共通接頭辞
  の直下の文 (内側から順に試す) で、対象がそこから
  if/else へ入る位置にあり、合流から対象までの gap
  (入るヘッダ含む) に推移的 asm-free でない通常呼出が
  無く、合流と対象の間に asm ブロックが無い場合に限る。
  文の腕は最終 else から連鎖を辿って集める (compiler93
  の連鎖モデルをそのまま使う)。ループを出る合流は最初に
  出る要素が while/for のため一致しない。
- 最終 else 無し (内側連鎖の最終 else 無し含む)、証明の
  無い腕 (外側・内側のスカラーのみ、return のみ)、
  while/for 内の合流のみの腕、else 無し if 内の合流のみの
  腕、合流後の腕内 asm ブロック、while/for へ入る形、
  ループを出る合流、gap/腕尾の asm を含む呼出は従来
  どおり区間 [追跡深度, 未証明] で既存診断 TH108／
  TH025／TH109／TH105／TH115 のまま (新規診断コード
  なし。未定義は TH057、シャドウは TH011 の既存診断が
  先に立つ)。範囲外参照 (全枝 CLEAR 後の DEPTH+1
  輪郭1、DEPTH+8 点8) も既存診断のままである。内側枝で
  CLEAR 後に RP2=100 を設定する形は、深度証明が通った
  うえで RP 参照として TH025 になる (受理にはならない)。
  合流前 CLEAR + 内側スカラー枝のような片枝に asm
  ブロックが無い形は今回も証明に数えず TH108 のまま
  である (残FAIL)。

正常入力バイト不変: Align のみ `9d2643200f39f2b7`、
fn 同一ブロック CLEAR 後 DEPTH `b82e5249674752dc`、
fn 両枝 CLEAR 後 DEPTH (compiler92 受理)
`b49cfa67631a7153`、fn else-if 全枝 CLEAR 後 DEPTH
(compiler93 受理) `82d5e3ecbea2a3cb`、fn 入れ子 else
全枝 CLEAR で DEPTH なし (通常入力) `a188bee0561e18c5`
(いずれも先頭16桁、是正前実測と一致)。入れ子合流で
受理される形は `77e8d328f9b8137c` (是正後実測で固定)。

旧期待追随: `kit/patched/test_compiler93_residual_b.py`
の「入れ子else形全枝CLEAR; DEPTH は TH108」と
「else-if入れ子合流のみ腕; DEPTH は TH108」の2件、
`test_compiler92_residual_b.py` の「入れ子両枝CLEAR
のみ; 外側合流DEPTH は TH108」1件は本是正の閉じた対象
そのものだったため、内側スカラー枝の境界 (TH108) へ
寄せた (期待緩和ではない。全枝形の受理は新規テストで
固定済み)。

## テスト

新規 `kit/patched/test_compiler94_residual_b.py`
56/56 PASS。受理形 (入れ子 else/then、二重入れ子、
両腕入れ子、else 内連鎖、else-if 中間枝・両端の入れ子
合流、gap/内側枝尾/合流後腕尾 asm-free 呼出、条件・
証明前 asm 呼出、合流後均衡腕、合流後 if/else 内、
while/for 本体内、入れ子合流2回、輪郭・点・ゾーン・
CVT、if 内入れ子合流の内側 DEPTH、while 内 break 枝、
全枝 SLOOP2 合流 SHP2、keep-append glyph/prep)、
証明を切る形 (外側/内側スカラー、内側 else 無し・連鎖
最終 else 無し、while 内・else 無し if 内の合流のみ、
合流後均衡 if、内側 return のみ、合流前 CLEAR + 内側
スカラー、gap/内側枝尾/合流後腕尾 asm 呼出、合流後
else 内 DEPTH で then 内 asm 呼出、while 内 DEPTH、
ループ後合流、未定義 TH057、シャドウ TH011、範囲外
維持、RP2=100 の TH025、外側 DEPTH、SHP1 リーク
TH115、keep-append 内側スカラー)、バイト不変6件を
含む。

関連回帰 (分母は各スイート単独、受け入れ31件は
触れていないため合算・報告しない):

- `kit/patched/test_compiler93_residual_b.py` 56/56、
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
- `modify/test_compiler30_k05.py` 53/53、31_k05 65/65、
  32_k05 56/56、33_k05 56/56、34_k05 44/44、35_k05
  52/52、36_k05 44/44、37_k05 56/56、38_k05 46/46。
- `modify/test_compiler80_k05b.py` 60/60、81_k05b
  65/65、82_k05b 78/78、83_k05b 50/50、84_k05b
  36/36、85_k05b 35/35、86_k05b 43/43、87_k05b
  64/64、88_k05b 44/44 (全て exit 0)。modify 系に
  本是正で閉じた対象の旧期待は無かった。

## 変更ファイル

- `kit/patched/fullpath.py`
- `kit/patched/test_compiler94_residual_b.py` (新規)
- `kit/patched/test_compiler93_residual_b.py`
  (入れ子 else 形・入れ子合流のみ腕の2件を内側
  スカラー境界へ追随)
- `kit/patched/test_compiler92_residual_b.py`
  (入れ子両枝 CLEAR のみ1件を内側スカラー境界へ追随)
- `reports/compiler94-residual-b.md` (本報告)

ZIP・push は行っていない。受け入れ31件には触れて
いない。

## 残FAIL

- 片枝に asm ブロックが無い形の一部 (合流前 CLEAR +
  片枝 CLEAR 等)、return/break/continue のみの腕
  (合流へ到達しない経路) を証明に数える形、呼出箇所の
  深度集合の証明 (文呼出のみの fn でも CLEAR なしでは
  `DEPTH;SHC` は TH108 のまま)、保持部残余が実際に0の
  keep-append での DEPTH 正確値、gap に asm を含む/呼ぶ
  呼出・宣言済みでない呼出がある形、while/for へ入る形・
  ループを出る合流への引き継ぎは未実施で、安全側
  過剰拒否として継続する。
- 保持命令列側の輪郭番号・twilight 頭打ち・保持側
  ゾーン番号、区間証明できない形の過剰拒否の残り
  (`ABS(MPS)` 等)、入口 RP 未知、UNINTEGRATED 3件
  ほか既知残FAILは継続する。
- GA・仕様凍結・完了宣言はしていない。rc64 凍結版と
  beta1 成果物は不変。serif 系 TH067 は緩和して
  いない。

## 統合担当への明記 (仕様変更履歴94への追記文案)

> compiler94 (系統B): asm の `DEPTH` 正確値証明の
> 後続ブロックへの引き継ぎ (compiler90/91/92/93) は、
> 腕直下の if/else (または else-if 連鎖) の全腕が
> 再帰的に証明する入れ子合流を越えても行う。従来は
> `else { if ... }` 形のように腕直下の証明ブロックが
> 無い腕が対象外で、全枝が `CLEAR` していても合流後の
> 別ブロックの `DEPTH` 輪郭・点・ゾーン・CVT・個数
> 参照が TH108／TH025／TH109／TH105／TH115 になる
> 過剰拒否だった。引き継ぎは、入れ子合流の後に腕内
> asm ブロックが無く、腕尾と合流後 gap に推移的
> asm-free でない通常呼出が無く、対象が合流位置か
> そこから if/else へ入る位置にある場合に限る。
> while/for や when/stab/compose の中の合流は腕直下では
> ないため数えない。最終 else 無しの文、証明の無い腕、
> while/for へ入る形・ループを出る合流は従来どおり
> 区間 [追跡深度, 未証明] とし、範囲外参照も既存診断の
> ままである (新規診断コードなし)。正常入力の生成
> バイトは不変。片枝に asm ブロックが無い形の一部、
> 呼出箇所深度集合の証明と保持部残余の証明は残FAIL
> として維持する。
