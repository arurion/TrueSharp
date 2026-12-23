# compiler93 残FAIL修正 系統B 報告

担当: compiler92 残FAILのうち kit/fullpath 系
「asm DEPTH 正確値証明の else-if 連鎖合流への引き継ぎ」
(compiler92 で対象外とした形) を実測し、安全に証明
できる範囲で引き継ぎを拡張して過剰拒否を縮小すること。
証明できない形は従来どおり既存診断のまま (新規診断
コードなし)。

結論: else-if 連鎖の全ての腕が証明ブロックで終わる形へ
DEPTH 正確値証明の引き継ぎを拡張し、有効入力の過剰
拒否を是正した。あわせて入口状態 (loop/ZP/round/RP) の
遷移も連鎖を辿るようにした (下記。これが無いと合流後
ZP 未知で DEPTH 輪郭参照が TH109 のままになる)。
GA・凍結・完了宣言はしていない。serif 系 TH067 の
緩和なし。仕様・STATUS・統合報告・生成器・modify 系には
触れていない (仕様変更履歴93の文案を末尾に明記。
modify 系テスト1件の旧期待追随が必要なため統合担当へ
明記する)。

## 是正前の実測

fn 内 (式呼出 `var x = 1 + 2 + f();`、呼出時深度2) で、
else-if 連鎖の全枝が CLEAR していても、合流後の別
ブロックの DEPTH は区間 [追跡深度, 未証明] として
扱われていた (経路モデルが連鎖を平坦化し、内側の組
だけを見ると外側 then 経路が証明を迂回するため
compiler92 は対象外としていた)。

- `if (true) { asm { CLEAR[]; } } else if (true) `
  `{ asm { CLEAR[]; } } else { asm { CLEAR[]; } }`
  `asm { DEPTH[]; SHC[0]; }` は TH108。4枝連鎖、
  gap の asm-free 呼出、条件・証明前の asm 呼出、
  while 本体内の連鎖、点/ゾーン/CVT 参照、Modify
  keep-append 相当 (入口深度未証明) の glyph/prep でも
  同じだった。
- 合流へ到達する全経路はちょうど1つの腕を実行し、
  その腕の CLEAR の後では物理深度は追跡残余に戻って
  いる。後段の腕のヘッダは、その腕か更に後段の腕を
  実行する経路でのみ評価され、どちらも CLEAR で
  証明し直す。安全側過剰拒否である。
- 深度証明だけを拡張した中間実測では、輪郭参照だけが
  TH109 のまま残った。入口状態の遷移が連鎖を辿って
  おらず (次腕入口が未知、合流が最後の組だけを合流)、
  合流後 ZP が未知になるためである。点/ゾーン/CVT
  参照は受理された。入口状態側も同じ連鎖モデルで
  是正した (下記)。

## 是正内容

`kit/patched/fullpath.py` のみ (本体):

- `_asm_depth_carryover`: 最終 else から連鎖をリンク
  ごとに辿り (各 then 枝の閉じ括弧が `else` の直前、
  `else` が次の `if` の直前)、全ての腕 (各 then 枝と
  最終 else) が compiler92 の条件を満たす場合にだけ
  合流で引き継ぐ。各腕の最後の asm ブロックが腕直下に
  あって正確値・均衡 (net 0)・対象ブロックと同一の
  追跡残余で終わり、その後に腕内 asm ブロックが無く、
  腕尾 (最終 else は合流後 gap まで) に推移的
  asm-free でない通常呼出が無く、対象が合流位置か
  そこから if/else へ入る位置にあること。
- 入口状態 (`_asm_block_entry` / `_asm_loop_segments`、
  連鎖の腕を辿る `_asm_chain_arms` を追加):
  腕から次腕へ (または asm 無し腕1つを挟んで最終 else
  へ) 進む遷移は腕の fallthrough を記録して腕入口から
  再入し、次ヘッダを適用する。最終 else を出る合流と
  途中腕から連鎖後へ出る合流は全ての前段腕の
  fallthrough も合流する (fallthrough が記録されて
  いない腕は未知として合流)。連鎖前から後段の腕・
  最終 else へ入る形とループ内ブロックの prefix は、
  連鎖頭までの gap と各ヘッダを順に辿り、前段腕の
  本体は辿らない (各腕の入口と前段腕の fallthrough を
  記録する)。これにより全枝 SLOOP2 の合流後 SHP2、
  先行 SLOOP2 の中間枝 SHP2 も受理され、ヘッダ asm
  呼出で loop が戻る形は均衡形のみ受理される。
- 最終 else 無し (全偽経路が未証明で合流へ到達)、
  証明ブロックの無い腕 (外側・中間・最終 else の
  スカラーのみ、return のみ)、入れ子 `else { if ... }`
  形、入れ子合流のみの腕、証明後の腕内 asm ブロック、
  while/for へ入る形、ループを出る合流、gap/腕尾の
  asm を含む呼出は従来どおり区間 [追跡深度, 未証明]
  で既存診断 TH108／TH025／TH109／TH105／TH115 のまま
  (新規診断コードなし。未定義は TH057、シャドウは
  TH011 の既存診断が先に立つ)。範囲外参照 (全枝 CLEAR
  後の DEPTH+1 輪郭1、DEPTH+8 点8) も既存診断のまま
  である。中間枝で CLEAR 後に RP2=100 を設定する形は、
  深度証明が通ったうえで RP 参照として TH025 になる
  (受理にはならない)。

正常入力バイト不変: Align のみ `9d2643200f39f2b7`、
fn 同一ブロック CLEAR 後 DEPTH `b82e5249674752dc`、
fn gap スカラー DEPTH (既存受理) `13540a64940ca535`、
fn 両枝 CLEAR 後 DEPTH (compiler92 受理)
`b49cfa67631a7153`、fn else-if 全枝 CLEAR で DEPTH
なし (通常入力) `4b57faa707a39a67` (いずれも先頭
16桁、是正前実測と一致)。else-if 合流で受理される
形は `82d5e3ecbea2a3cb` (是正後実測で固定)。

旧期待追随: `kit/patched/test_compiler91_residual_b.py`
と `test_compiler92_residual_b.py` の「else-if 全枝
CLEAR; 後 DEPTH は TH108」各1件は本是正の閉じた対象
そのものだったため、中間枝スカラーの境界 (TH108) へ
寄せた (期待緩和ではない。全枝形の受理は新規テストで
固定済み)。
**統合担当への明記**: `modify/test_compiler32_k05.py`
の「elseif_asm全枝SLOOP2_SHP2_TH109」1件も閉じた対象
そのもの (else-if 枝 asm の入口未モデルで合流後 ZP
未知、compiler78 追記) で、現在は受理 `[]` になる
(55/56 PASS、失敗はこの1件のみ。SHP1 リーク形の
TH115 と枝不一致形の TH115 は維持)。編集範囲の指示
により modify 系には触れていないため、統合時にこの
1件の期待を `[]` へ追随し、compiler78 追記の記述を
更新すること。

## テスト

新規 `kit/patched/test_compiler93_residual_b.py`
56/56 PASS。受理形 (else-if 3枝/4枝 CLEAR、gap/腕尾
asm-free 呼出、条件・証明前 asm 呼出、全枝均衡、
入れ子合流+均衡腕、合流後 if/else/else-if 内、while/
for 本体内連鎖、連鎖2回、中間枝 return、輪郭・点・
ゾーン・CVT・個数、if/else 内連鎖の内側合流、全枝
SLOOP2 合流 SHP2、先行 SLOOP2 中間枝 SHP2、ヘッダ
asm 呼出後の中間枝 SHP1、keep-append glyph/prep)、
証明を切る形 (外側/中間/最終 else スカラー、最終
else 無し、入れ子 else 形、入れ子合流のみ腕、gap/
各腕尾 asm 呼出、証明後入れ子 asm、while 内 DEPTH、
ループ後合流、未定義 TH057、シャドウ TH011、範囲外
維持、RP2=100 の TH025、外側 DEPTH、中間枝 return
のみ、SHP1 リーク TH115、外側 Shift 尾の合流 SHP2
TH115、keep-append 中間枝スカラー)、バイト不変6件を
含む。

関連回帰 (分母は各スイート単独、受け入れ31件は
触れていないため合算・報告しない):

- `kit/patched/test_compiler92_residual_b.py` 41/41、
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
  32_k05 55/56 (失敗は上記の閉じた対象1件のみ)、
  33_k05 56/56、34_k05 44/44、35_k05 52/52、
  36_k05 44/44、37_k05 56/56、38_k05 46/46。
- `modify/test_compiler80_k05b.py` 60/60、81_k05b
  65/65、82_k05b 78/78、83_k05b 50/50、84_k05b
  36/36、85_k05b 35/35、86_k05b 43/43、87_k05b
  64/64、88_k05b 44/44 (全て exit 0)。

## 変更ファイル

- `kit/patched/fullpath.py`
- `kit/patched/test_compiler93_residual_b.py` (新規)
- `kit/patched/test_compiler91_residual_b.py`
  (else-if 全枝 CLEAR の境界1件を中間枝スカラーへ追随)
- `kit/patched/test_compiler92_residual_b.py` (同上)
- `reports/compiler93-residual-b.md` (本報告)

ZIP・push は行っていない。受け入れ31件には触れて
いない。

## 残FAIL

- 入れ子 `else { if ... }` 形の合流、片枝に asm
  ブロックが無い形の一部 (合流前 CLEAR + 片枝 CLEAR
  等)、入れ子合流のみで腕直下の証明ブロックが無い形、
  return/break/continue のみの腕 (合流へ到達しない
  経路) を証明に数える形、呼出箇所の深度集合の証明
  (文呼出のみの fn でも CLEAR なしでは `DEPTH;SHC` は
  TH108 のまま)、保持部残余が実際に0の keep-append
  での DEPTH 正確値、gap に asm を含む/呼ぶ呼出・
  宣言済みでない呼出がある形、while/for へ入る形・
  ループを出る合流への引き継ぎは未実施で、安全側
  過剰拒否として継続する。
- 保持命令列側の輪郭番号・twilight 頭打ち・保持側
  ゾーン番号、区間証明できない形の過剰拒否の残り
  (`ABS(MPS)` 等)、入口 RP 未知、UNINTEGRATED 3件
  ほか既知残FAILは継続する。
- GA・仕様凍結・完了宣言はしていない。rc64 凍結版と
  beta1 成果物は不変。serif 系 TH067 は緩和して
  いない。

## 統合担当への明記 (仕様変更履歴93への追記文案)

> compiler93 (系統B): asm の `DEPTH` 正確値証明の
> 後続ブロックへの引き継ぎ (compiler90/91/92) は、
> else-if 連鎖の全ての腕がそれぞれ腕直下の正確値・
> 均衡な asm ブロック (典型的には `CLEAR`) で終わる
> 合流を越えても行う。従来は経路モデルの平坦化により
> 連鎖が対象外で、全枝が `CLEAR` していても合流後の
> 別ブロックの `DEPTH` 輪郭・点・ゾーン・CVT・個数
> 参照が TH108／TH025／TH109／TH105／TH115 になる
> 過剰拒否だった。引き継ぎは、全腕の証明ブロックが
> 同一の追跡残余で終わり、その後に腕内 asm ブロック
> が無く、腕尾と合流後 gap に推移的 asm-free でない
> 通常呼出が無く、対象が合流位置かそこから if/else
> へ入る位置にある場合に限る。入口状態 (loop/ZP/
> round/RP) の遷移も連鎖の全腕を辿って合流する。
> 最終 else 無しの連鎖、証明ブロックの無い腕、
> 入れ子 `else { if ... }` 形、while/for へ入る形・
> ループを出る合流は従来どおり区間 [追跡深度, 未証明]
> とし、範囲外参照も既存診断のままである (新規診断
> コードなし)。正常入力の生成バイトは不変。呼出箇所
> 深度集合の証明と保持部残余の証明は残FAILとして
> 維持する。
