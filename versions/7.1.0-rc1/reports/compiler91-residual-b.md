# compiler91 残FAIL修正 系統B 報告

担当: compiler90 残FAILのうち kit/fullpath 系
（保持命令列側の輪郭番号証明、区間証明できない形の
過剰拒否、DEPTH 正確値など）から1クラスを選び、
実測で確認して既存診断コード（新規コードなし）で
是正すること。編集は kit 系ファイルのみ。

結論: 「先行ブロックの CLEAR による DEPTH 正確値証明の、
gap の推移的 asm-free 呼出越しの引き継ぎ」
（compiler90 が残した「gap に通常呼出がある形への引き
継ぎ」の証明可能な部分）を選定し、有効入力の過剰拒否を
是正した。保持命令列側の輪郭番号・twilight 頭打ち・
保持側ゾーン番号は modify 系の保持コード走査に属する
ため本系統では触れていない。GA・凍結・完了宣言はして
いない。serif 系 TH067 の緩和なし。仕様・STATUS・
統合報告・modify 系・ga-lean には触れていない
（仕様変更履歴91の文案を末尾に明記）。

## 是正前の実測

fn 内（式呼出 `var x = 1 + 2 + f();`、呼出時深度2）で、
直前ブロックが CLEAR していても、gap に通常呼出があると
後続ブロックの DEPTH は区間 [追跡深度, 未証明] として
扱われていた。被呼出先が asm を含まず asm を呼ぶ fn も
呼ばない（推移的 asm-free）場合でも同じだった。

- `asm { CLEAR[]; } var y: int = g();`
  `asm { DEPTH[]; SHC[0]; }`（g は `return 1;` のみ）は
  TH108。文呼出、推移的 asm-free、相互 asm-free、
  入れ子引数、短絡、while 条件/本体の呼出、if ヘッダ
  呼出で枝内 DEPTH、点/ゾーン/CVT/個数参照、除算を
  含む被呼出先も全て同じく止まっていた。Modify
  keep-append 相当（入口深度未証明）の glyph/prep でも
  同じだった。
- 推移的 asm-free な被呼出先は生成スカラーコードのみで、
  呼出/復帰は深度中立である（gap のスカラー文と同じ
  不変条件。復帰しない経路は後続ブロックへ到達しない）
  ため、CLEAR が物理深度を追跡残余へ戻した証明は保た
  れる。gap に呼出が無い形は compiler90 で既に受理され
  ていた安全側過剰拒否である。

## 是正内容

`kit/patched/fullpath.py` のみ（本体）:

- `_asm_depth_carryover` が `neutral_fns`（宣言済み fn の
  うち asm_fns 閉包——asm を含む fn と、それを直接・
  推移的に呼ぶ fn——に入らないもの。`stab_asm_stage` が
  既存の閉包計算から渡す）を受け取り、gap の通常呼出
  （メソッド呼出でない ident+'('）のうち被呼出先が
  `neutral_fns` に入るものだけを深度中立として引き
  継ぎを許すようにした。
- asm を含む/呼ぶ被呼出先、宣言済みでない名前（保持
  Modify fpgm fn・組み込み・未定義・シャドウ名）は
  従来どおり証明を切り、区間 [追跡深度, 未証明] で
  既存診断 TH108／TH025／TH109／TH105／TH115 のまま
  （新規診断コードなし。未定義は TH057、シャドウは
  TH011 の既存診断が先に立つ）。構造を出る形・
  while/for へ入る形・両枝 CLEAR 後に if を出る形も
  従来どおりである。範囲外参照（gap asm-free 呼出後の
  DEPTH+1 輪郭1、DEPTH+8 点8）も既存診断のままである。

正常入力バイト不変: Align のみ `9d2643200f39f2b7`、
fn 同一ブロック CLEAR 後 DEPTH `b82e5249674752dc`、
fn gap スカラー DEPTH（既存受理）`13540a64940ca535`、
fn gap asm-free 呼出 DEPTH なし（通常入力）
`ae201adb6caab22e`（いずれも先頭16桁、是正前実測と
一致）。引き継ぎで受理される形は
`89d8f1051c29c0d1`（是正後実測で固定）。

旧期待追随: `kit/patched/test_compiler90_residual_b.py`
の gap 通常呼出・gap 短絡呼出の2件は、被呼出先が
asm-free で本是正の閉じた対象そのものだったため、
asm を含む被呼出先へ寄せて TH108 の境界を維持した
（期待緩和ではない。asm-free 形の受理は新規テストで
固定済み）。

## テスト

新規 `kit/patched/test_compiler91_residual_b.py`
33/33 PASS。受理形（式/文呼出、推移的・相互 asm-free、
入れ子引数、短絡、while 条件/本体、if ヘッダ、輪郭・
点・ゾーン・CVT・個数、除算含む被呼出先、
keep-append 相当 glyph/prep）、証明を切る形（asm 含む・
推移的 asm・asm CLEAR・混在、未定義 TH057、シャドウ
TH011、CLEAR なし対照、if 内 CLEAR 後、while 内
DEPTH、両枝 CLEAR 後、範囲外維持、keep-append asm
含む）、バイト不変5件を含む。

関連回帰（分母は各スイート単独、受け入れ31件は
触れていないため合算・報告しない）:

- `kit/patched/test_compiler90_residual_b.py` 42/42、
  `test_compiler89_residual_b.py` 33/33、
  `test_fullpath.py` 39/39、`test_fullpath2.py` 50/50、
  `test_fullpath3.py` 43/43（いずれも exit 0、
  UNINTEGRATED 3件の FAIL 表示は従来どおり）、
  `test_k05_typecheck.py` 154/154、
  `test_storage_accounting.py` 24/24、
  `test_k06_when.py` 71/71、`test_k06_stab.py` 64/64。
- `modify/test_compiler80_k05b.py` 60/60、81_k05b
  65/65、82_k05b 78/78、83_k05b 50/50、84_k05b
  36/36、85_k05b 35/35（全て exit 0）。

## 変更ファイル

- `kit/patched/fullpath.py`
- `kit/patched/test_compiler91_residual_b.py`（新規）
- `kit/patched/test_compiler90_residual_b.py`
  （gap 呼出2件の被呼出先を asm 含む形へ追随）
- `reports/compiler91-residual-b.md`（本報告）

## 残FAIL

- 呼出箇所の深度集合の証明（文呼出のみの fn でも
  CLEAR なしでは `DEPTH;SHC` は TH108 のまま）、
  保持部残余が実際に0の keep-append での DEPTH
  正確値、gap に asm を含む/呼ぶ呼出・宣言済みでない
  呼出がある形、while/for へ入る形・構造を出る形
  （両枝 CLEAR 後に if を出る形を含む）への引き継ぎは
  未実施で、安全側過剰拒否として継続する。
- 保持命令列側の輪郭番号・twilight 頭打ち・保持側
  ゾーン番号、区間証明できない形の過剰拒否の残り
  （`ABS(MPS)` 等）、入口 RP 未知、UNINTEGRATED 3件
  ほか既知残FAILは継続する。
- GA・仕様凍結・完了宣言はしていない。rc64 凍結版は
  不変。serif 系 TH067 は緩和していない。

## 統合担当への明記（仕様変更履歴91への追記文案）

> compiler91（系統B）: asm の `DEPTH` 正確値証明の
> 後続ブロックへの引き継ぎ（compiler90）は、ブロック
> 間の通常呼出のうち、被呼出先が宣言済みで推移的に
> asm-free（asm を含まず、asm を含む fn を直接・推移的に
> 呼ばない）な fn への呼出を深度中立として許す。
> 従来は gap に通常呼出があると一律に証明が切れ、
> asm-free な被呼出先でも別ブロックの `DEPTH` 輪郭・
> 点・ゾーン・CVT・個数参照が TH108／TH025／TH109／
> TH105／TH115 になる過剰拒否だった。asm を含む/呼ぶ
> 被呼出先と宣言済みでない名前への呼出、構造を出る形・
> while/for へ入る形は従来どおり区間
> [追跡深度, 未証明] とし、範囲外参照も既存診断の
> ままである（新規診断コードなし）。正常入力の生成
> バイトは不変。呼出箇所深度集合の証明と保持部残余の
> 証明は残FAILとして維持する。
