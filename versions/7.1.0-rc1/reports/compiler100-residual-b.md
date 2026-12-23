# compiler100 残FAIL修正 系統B 報告

担当: 既存FAIL 2スイートの原因特定と是正。
`kit/patched/test_fail11_group1.py` 131/132
（D06-canonical-peak div_peak=7 mod_peak=8、残FAIL
表示3件は分母外）と `kit/patched/test_promotion_e10_c08.py`
27/29（E10-modify-cast の UPEM 変換2ケースで TH073）。
compiler98 時点でも同一FAIL再現済みで本弾導入ではない。
編集は kit/fullpath 系のみ（modify 系・仕様本文・STATUS・
統合報告には触れていない）。push・ZIP 作成なし。
GA・凍結・完了宣言はしていない。serif 系 TH067 の
緩和なし。新規診断コードなし。

結論: 2件とも原因が別で、(1) はテスト期待の誤り
（仕様の正規会計に照らして期待を追随）、(2) は実装の
不整合（typed AST への最小値リテラルの出し方）を是正
した。正常入力の生成バイトは不変。

## (1) D06-canonical-peak: テスト期待の誤り

### 実測と仕様照合

- 対象は `var b: int = 100 / ppem;`（peak 実測 7）と
  `var b: int = 100 % ppem;`（同 8）。旧期待は 6/7。
- 仕様 5.2 の定量表: `opRelPeak(/) = 4`、`opRelPeak(%) = 5`
  （積載済み2オペランドの上に追加消費する高さ。総深度は
  $d_{ops\_base} + 2 + opRelPeak(op)$）。したがって式
  単体の relPeak は $2+4=6$ / $2+5=7$ で、旧期待は
  ここまでしか数えていなかった。
- しかし対象文はスカラー宣言であり、仕様 5.5.1(1) の
  正規展開は `PushConst32(slot_v); [RHS]; WS[];`、
  すなわち宛先スロットを RHS 評価前に先積みし、
  ピークは $d_{cur} + \max(w(slot_v), 1 + relPeak(RHS))$
  と明記されている（変更履歴 7.0.0-rc54 でも、スロット
  先積みによる実スタック超過を TH102 で捕捉する是正
  として明記）。$d_{cur}=0$、$w(slot_v)=1$ では
  $\max(1, 1+6)=7$ / $\max(1, 1+7)=8$ が正規値である。
- 生成列もスロット先積みであり（グリフ命令列で
  `PUSH slot; PUSH 100; MPPEM; PUSH fid; CALL; WS`）、
  会計 7/8 は実生成と一致する。条件式内
  `if (100 / ppem == 6)` のように宛先スロットが無い
  文脈では peak 6（`%` は 7）で、式 relPeak そのまま
  であることを実測で確認した。宣言・代入・複合代入・
  prep 宣言はいずれも 7/8、近傍の葉・加算・乗算の
  宣言も relPeak+1（2/3/6）で一貫する。

### 是正内容

実装は変更せず、`test_fail11_group1.py` の期待を
6/7 → 7/8 へ追随し、理由（opRelPeak と 5.5.1(1) の
スロット先積み式）をコメントに明記した。これは
期待緩和ではなく正規会計への訂正であり、TH102 の
境界判定は従来どおり厳しい側（宣言 peak は式
relPeak より 1 大きい）で不変である。分母外の
残FAIL表示3件（D06 unsafe ガード省略未実装、
E11 実行時オーバーフロー未定義、D05 FreeType 以外
未検証）はそのまま維持した。

## (2) E10-modify-cast TH073: typed AST の最小値リテラル

### 実測と原因

- 失敗は UPEM 変換そのものではなく、飽和・比較で
  最小値 $-2^{31}$ が現れる行に限られていた。
  UPEM=1000 側は `funits -1048576000/-1048576001 → px`
  （比較先 `-33554432.000000.px`）、
  `px -137438954/-137438955 → funits`（比較先
  `-2147483648.funits`）、`px -2147483648 → funits`
  （入力 `-33554432.000000.px`）の各行、UPEM=2048 側は
  `int -33554433 → px`（比較先 `-33554432.000000.px`）
  の行で、いずれも
  `TH073: glyphs[0] scalar_stmts lit 2147483648 は
  32 ビット整数でなければならない`。
  最小値が現れない変換行は全て正常だった。
- 仕様 2.6.1: 数値リテラル自体は符号を含まず、負数は
  単項演算子 `-` としてパースされ定数畳み込みされる。
  単項マイナス例外は `-` の直後（括弧を介さない）に
  内部値ちょうど 2147483648 のリテラルが続く場合に
  限り最小値を表し（`-2147483648`、`-0x80000000`、
  `-2147483648.funits`、`-33554432.0.px` 等）、
  `+2147483648`、`-(2147483648)`、`--2147483648` は
  例外対象外で TH049 である。
- fullpath `_scalar_expr` はこの形を
  `('un', '-', ('lit', 2147483648, 型))` のまま
  Modify 向け typed AST（`_scalar_stmts(typed=True)`、
  modify/source.py が Program 構築に使う）へ出して
  いた。Modify Program 形式では lit は符号付き
  32 ビット整数でなければならないため、検証側が
  形式不正として TH073 で止めた。ソース値としては
  最小値で正しく、TH073 は誤拒否である。
  単体経路（untyped）は `PCS(2147483648); NEG[]` で
  生成できていたため単体では露呈しなかった。

### 是正内容

`kit/patched/fullpath.py` の `_scalar_expr` のみ。
typed モードに限り、`-` の直後のトークンが
int / funits / px / frames リテラルで内部値が
ちょうど 2147483648 のとき、
`('lit', -2147483648, 型)` へ定数畳み込みして出す
（docstring に根拠を明記）。

- 括弧形 `-(2147483648)` は直後トークンが `(` の
  ため畳まず、二重マイナス・`+` 形・二項演算の右辺
  `1 - 2147483648` も畳まない。これらは従来どおり
  ソース診断 TH049 が Modify 経路でも先行する
  （typed AST 構築前に致命診断で止まる）ことを
  実測で確認した。`(-2147483648)`（括弧内側で例外
  成立）や `2147483647 + -2147483648` の右辺単項は
  畳んで受理される。
- untyped（単体 plan/生成）は従来 AST のままで、
  生成バイトは不変（下記ハッシュ）。Modify 側で
  新たに受理されるのは従来 TH073 で誤拒否していた
  入力だけであり、既に受理されていた入力の
  Modify 出力は変わらない（畳む形は従来エラー）。
- modify 系ファイルには触れていない。新規診断
  コードなし。

## 正常入力バイト不変

単体生成（グリフ＋prep＋fpgm 連結の SHA-256 先頭16桁、
是正前実測と一致）: Align のみ `304af7e3db5174d3`、
`var b = 100 / ppem` `7b0e6815a0b83125`、
`var b = 100 % ppem` `9bf3d74f859c41e8`、
`var x = -2147483648` `48e4689e4f3d1f21`、
小さい負数3型 `8a49de6612dac793`、
`cast<px>(500.funits)` `5cc1d1fde5c2e6dd`。

## テスト

- 新規 `kit/patched/test_compiler100_residual_b.py`
  50/50 PASS。内訳: peak 対照13件（宣言・代入・
  複合代入・prep の 7/8、条件式内の 6/7、葉・加算・
  乗算の宣言 +1、TH102 境界 k=254 受理 / k=255
  TH102）、単体最小値リテラル診断11件、バイト不変
  6件、Modify 本対象3件（UPEM=1000 飽和負側・
  px 最小値入力、UPEM=2048 飽和負側）、Modify 各型・
  各文脈11件（int/funits/frames/px 宣言、16進、
  空白、括弧内側、二項右辺単項、cast 入力、比較、
  prep＋fn 戻り/引数）、Modify 例外対象外6件
  （全て TH049 で TH073 に化けないこと）。
- 対象スイート最終結果: `test_fail11_group1.py`
  132/132 PASS（exit 0、分母外の残FAIL表示3件は
  維持）。`test_promotion_e10_c08.py` 29/29 PASS
  （exit 0、E10-modify-cast-upem1000 n=19・
  upem2048 n=7 とも bad=[]）。
- 関連回帰（いずれも exit 0、UNINTEGRATED 3件の
  FAIL 表示は従来どおり）:
  `test_compiler99_residual_b.py` 72/72、
  `test_ref6_e12_e13.py` 278/278（最小値リテラル
  境界を含む）、`test_fullpath.py` 39/39、
  `test_fullpath2.py` 50/50、`test_fullpath3.py` 43/43、
  `test_refparser.py` 133/133、
  `test_k05_typecheck.py` 154/154、
  `test_fail11_group2.py` 106/106、
  modify 側 typed AST 消費者
  `modify/test_k05_round4_source_types.py` 27/27
  （実行のみ、modify 系は未編集）。

## 変更ファイル

- `kit/patched/fullpath.py`（typed AST の最小値
  リテラル畳み込み＋docstring）
- `kit/patched/test_fail11_group1.py`（D06-canonical-peak
  期待 6/7 → 7/8、根拠コメント）
- `kit/patched/test_compiler100_residual_b.py`（新規）
- `reports/compiler100-residual-b.md`（本報告）

ZIP・push は行っていない。受け入れ31件には触れて
いない。

## 残FAIL

- `test_fail11_group1.py` 分母外の残FAIL表示3件
  （D06 unsafe 内ゼロ除算ガード省略未実装、
  E11 実行時算術オーバーフローの未定義動作、
  D05 FreeType 以外のラスタライザ・総命令数上限式
  未検証）は維持する。
- UNINTEGRATED 3件ほか既知残FAILは継続する。
- GA・仕様凍結・完了宣言はしていない。rc64 凍結版と
  beta1 成果物は不変。serif 系 TH067 は緩和して
  いない。

## 統合担当への明記（仕様変更履歴への追記文案）

> compiler100（系統B）: 既存FAIL 2スイートを是正した。
> (1) `test_fail11_group1.py` D06-canonical-peak は
> テスト期待の誤りで、`var b: int = 100 / ppem;` の
> 正規 peak は opRelPeak(/)=4 による式 relPeak 6 に
> 5.5.1(1) の宛先スロット先積み（`PushConst32(slot_v);
> [RHS]; WS[];`、ピーク $d_{cur} + \max(w(slot_v),
> 1 + relPeak(RHS))$）の +1 を加えた 7（`%` は 8）が
> 正しく、期待を根拠コメント付きで追随した
> （実装・TH102 境界は不変）。(2)
> `test_promotion_e10_c08.py` E10-modify-cast の
> TH073 は cast ではなく最小値リテラルの出し方が
> 原因で、単項マイナス例外（2.6.1）の
> `-2147483648` 等が `('un', '-', ('lit', 2147483648))`
> のまま Modify 向け typed AST へ出て、lit の
> 32 ビット整数検証で形式不正 TH073 になっていた。
> typed モードに限り `-` 直後の内部値 2147483648
> リテラルを `('lit', -2147483648, 型)` へ畳むよう
> 是正した（新規診断コードなし。括弧形・二重
> マイナス等は従来どおり TH049、単体生成バイトは
> 不変）。
