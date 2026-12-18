# K05 残: Modify 直接 generate.Program API の型・整合検証（round2）

日付: 2026-12-18
対象: `modify/generate.py`（検証追加と生成側の小修正）、
新規 `modify/test_k05_modify_api.py`、本報告。
`spec/`・`kit/patched/fullpath.py` は編集していない（要更新点は
末尾に報告）。rc64 凍結版は変更していない。GA・完了の宣言は
しない。未完・FAIL は明記する。

## 1. 問題の実測

直接 `generate.Program` API はソース型検査を通らず、従来の検証は
when 区間・軸、stab 辞書、`stab_host_time` の形だけだった。
Program の全フィールドへ不正入力を渡すプローブ約175件で、
以下を確認した（修正前）。

- **黙って誤生成**: 未知 op（`ignore_dof` 時は完全無視）、
  `constrain` の次元不一致（`Leftmost`+`Height` でも Width 拘束を
  生成）、空/重複点リスト（重複 `shift_pts` は二重変位）、
  `align_pair`/`constrain_pts` の outer/inner 重なり、interp の
  参照重複、重複グリフ（後が前を上書き）、cvt の文字列/float/
  int16 範囲外、`max_stack` 過大（ピーク検査迂回）、warnings への
  致命コード混入、metrics/kerning の範囲外 gid・値・重複ペア
  （`generate_payload` 単体では素通り）、関数呼出/prep_call の
  引数数不一致（スタック不整合）、戻り値なし関数の値使用、
  値 return と落下経路の混在、未宣言 var/assign（スロットを
  暗黙割当）、`lit` int32 範囲外（PushConst32 が剰余化）、
  `rcvt` 範囲外（既存 CVT を読む）、認可外 `cast2` 組合せ
  （恒等変換として素通り）、`un` の `~`/`+`（NOT として生成）、
  prep 内 `return`/`dyn_shift`、fn 内/入れ子 `tape` 宣言、
  `raw` 文字列（黙って脱落）、hcall ヘルパ未生成のまま
  スタンドアロン FID を CALL（既存 FDEF と衝突し得る）。
- **生例外**: glyphs/ops/cvt の型違い（AttributeError/TypeError）、
  op の引数不足・余分（IndexError/ValueError）、未知セレクタ方向
  （KeyError）、`curve_align` 方向不正（誤って TH067）、
  関数定義の欠落キー（KeyError）、未知文/式・演算子（ValueError）、
  ループ外 break（TypeError）、prep_call の大きな引数
  （`P()` の ValueError）、hcall 1引数ヘルパ（IndexError）。

## 2. 実施した検証（`modify/generate.py`）

`generate_payload` 入口で `_validate_config` / `_validate_program`
を計画段より前に実行し、不正入力を `GenerateError` の診断へ倒す。
原則 TH073、仕様に固有コードがあるものはそのコード
（cvt int16 範囲外 TH063、metrics/kerning gid 範囲外 TH071、
unicode 範囲外 TH071、tape 宣言位置 TH045、cast 対象型未知
TH051、cast 未認可組合せ TH104、stab 既存の TH052/TH053）。

- Program/GlyphProgram/ModifyConfig の型と未知フィールド、
  `unicode_cp` 型・範囲・重複、`ignore_dof`/`uses_stab` の bool、
  `max_stack` 1..256、warnings は TH2xx のみ。
- cvt は int16 整数列。metrics/kerning は形・gid 範囲・値域・
  kerning 重複ペア。top_tapes は名前・長さ 1..65534。
- ops は既知種別のみ・引数個数厳密・対象/方向/次元整合
  （constrain 次元はセレクタ軸と一致必須）・点リスト非空/重複なし・
  outer/inner 非重複・interp 3点相異・相対 CVT 索引範囲。
  異なる cp が同一 gid へ写る重複も生成段で TH073。
  `align raw` 点はグリフ点範囲外を TH073 とする（仕様の raw_pt
  範囲外未定義動作は Modify 直接 API では採らない判断）。
- 関数定義の形（params/body 必須・未知キー・引数名重複）、
  ヘルパ名/内部スコープ名（`main`/`global`/`glyph:<n>`）との衝突、
  呼出・prep_call の引数数一致、戻り値の有無（値 return と
  returnvoid の混在、全経路値 return でない値関数、void 関数の
  値使用、void 関数の prep_call CVT 書込み）を診断化。
  void 関数の `exprpop` 呼出は正当として許容する。
- スカラー AST: 文/式種別・引数個数・演算子集合、`lit` int32、
  未宣言 var/assign（decl 先行必須。大域は prep decl が可視）、
  関数名/tape 名の変数使用、tape 未宣言参照・宣言位置
  （prep/グリフ直下のみ TH045）、`rcvt` 索引範囲、`cast` 種別、
  `cast2` の仕様3.5認可表、hcall ヘルパ名・引数数、
  break/continue のループ内限定、return/returnvoid の関数内限定、
  dyn_shift のグリフ内限定・点集合、`raw` は bytes のみ。
  AST ノードは tuple、文リスト・呼出引数は list を要求する
  （下流走査がその形を前提とし、tuple 文リストは従来も壊れていた）。
- 循環参照・過深い AST の `RecursionError` は TH073 へ変換する。
- 生成側の小修正: hcall ヘルパを依存閉包へ入れ（従来は未生成
  FID を呼んでいた）、hcall 1引数でも生成できるようにした。
  prep_call 引数は PushConst32 で積み int32 全域を受け付ける
  （従来生成できていた範囲のバイト列は不変）。
  `curve_extreme` の方向/輪郭型を診断化した。
  stab 例外内の重複点、stab_shift 負点・適用先なしも診断化。

互換性への影響（従来素通りしていた入力が診断になる）:
暗黙割当の var/assign、未知フィールド付与、`max_stack` >256、
cvt int16 範囲外、TH2xx 以外の warnings、重複グリフ/kerning、
ヘルパ同名関数、入れ子 tape、関数外 return、void 関数の値使用、
tuple 文リスト等。Shift の軸が固有軸と異なる指定は仕様3.6で
認可されるため引き続き受理する。kerning 自己ペア、void 関数の
落下終了、空 raw bytes も受理する。

## 3. テスト・回帰

- 新規 `modify/test_k05_modify_api.py`: **110/110 PASS**
  （正当形式の対照、ソース経路 Program の受理、各カテゴリの
  診断コード固定、循環参照 AST）。
- プローブ約175件の再実行: 診断169件、受理6件（基本形と
  上記の意図的受理のみ）。生例外は残っていない。
- modify 回帰（逐次実行、全て終了コード0）:
  test_modify 74/74、gs_errata、stackpeak 55/55、
  storage_plan 39/39、integration 23/23・39/39・31/31・
  38/38・75/75、d03_shadow_modify 78/78、k06_modify 56/56、
  k06_when_modify 32/32。
- kit 側の一部: test_k05_typecheck 終了コード0（UNINTEGRATED
  FAIL 行印字は従来どおり）、test_e03_guard 失敗0。
- **他系統 FAIL（再実行で再現確認済み）**:
  `kit/patched/test_d03_e03_shadow.py` が
  `fp-stab-continuous-accounting-p4/p8` の2件 FAIL（終了コード1）。
  fullpath 側 stab 資源算定のケースで、本作業の変更範囲
  （modify/generate.py）とは別系統。並行作業中の fullpath 変更と
  整合していない可能性があるため、担当側での確認が必要。
  期待値は書き換えていない。

## 残FAIL・未完

- **スカラーの単位型は検査できない。** 直接 API の AST には
  int/funits/px/frames/bool の型情報が無いため、単位不一致の
  演算・代入・Shift 引数・tape 要素型等は依然として素通りする。
  ソース型検査の代替にはならない。K05 は完了とは主張しない。
- prep 内の入れ子 decl は計画意味論どおり大域として扱われ、
  分岐外からの参照も通る。for 初期化 decl はループ後も可視。
  グリフ decl が大域名と同名の場合は大域スロットへ書く
  （既存の計画意味論のまま、診断化していない）。
- 重複 gid（別 cp が同一グリフへ写る）の診断は入れたが、
  DejaVu の best cmap に別名 cp が無く、テストフィクスチャで
  固定できていない。
- raw asm バイト列の中身は本検証の対象外（既存のガード・
  TH116/TH073 機構に委ねる）。
- `kit/patched/fullpath.py` の UNINTEGRATED 文面
  「Modify direct generate.Program API bypasses source type
  checking」は、型・整合検証が入った分だけ実態とずれている。
  ただし単位型の素通りが残るため FAIL 行自体は維持すべきで、
  文面更新は fullpath 担当側の判断に委ねる（本作業では
  編集禁止のため未実施）。
