# K05 round3: Modify 直接 API スカラー AST の単位型注釈・検査

日付: 2026-12-18
対象: `modify/generate.py`（型注釈の受理・検査・正規化）、
新規 `modify/test_k05_modify_types.py`、本報告。
`spec/`・`kit/patched/fullpath.py`・`STATUS.md` は編集していない
（反映要否は統合側判断。末尾参照）。rc64 凍結版は変更していない。
GA・完了・凍結の宣言はしない。未完・FAIL は明記する。
期待値の書き換えはしていない。

## 1. 判定: AST 拡張は後方互換に可能

round2 残FAIL は「スカラー AST に単位型情報が無く、単位不一致が
素通りする」だった。拡張可否を生産者・消費者で確認した。

- 生産者: ソース経路 `modify/source.py` は fullpath の
  `_scalar_stmts` が落とした AST をそのまま渡す。単位リテラル・
  `true/false`・`tape.length`・`Tokens.const` はすべて素の
  `('lit', 値)` になり、decl/tape/関数シグネチャの型も落ちる。
  したがって注釈を必須化するとソース経路 Program と従来の直接
  API 入力を壊す。必須化は不可。
- 消費者: 計画（`storage_plan`）・生成（`_GenComp`/`tsc`）・
  ガード（`ws_guard`）はいずれも位置参照で、束縛位置への末尾
  要素追加自体は概ね素通りする。ただし `top_tapes` の
  `(名前, 長さ)` unpack のように壊れる箇所もあるため、注釈を
  下流へ流さず、検証後に除去した複写で計画・生成する形にした。
  これにより注釈の有無で生成バイト列は同一になり、呼出側
  Program も変更されない（テストで固定）。

結論: **任意注釈 + 型が確定するノードからの推論**が後方互換な
拡張形である。型不明はワイルドカードとして素通りさせる。
注釈なし `lit` を `int` と決め付けないのは、上記のとおり
ソース経路の単位リテラル等が素の `lit` になるためであり、
決め付けると正当なソース Program を誤って弾く。

## 2. 注釈形式

型名は `'int'/'bool'/'funits'/'px'/'frames'`（仕様3.1）。
`None` は型不明として許容する。

| 位置 | 従来形式 | 注釈形式 |
|---|---|---|
| 変数宣言 | `('decl', 名前, 式)` | `('decl', 名前, 式, 型)` |
| リテラル | `('lit', 値)` | `('lit', 値, 型)` |
| tape 宣言 | `('tape', 名前, 長さ)` | `('tape', 名前, 長さ, 要素型)` |
| 大域 tape | `top_tapes` の `(名前, 長さ)` | `(名前, 長さ, 要素型)` |
| 関数 | `dict(params, body)` | `dict(params, body, param_types=[型\|None...], return_type=型\|'void'\|None)` |

`assign` への注釈は付けない（型は decl 側の束縛で決まる）。
未知の型名は TH051、型名でない注釈・`param_types` 長不一致等は
TH073。`bool` 注釈リテラルの値は 0/1 のみ（TH104）。

## 3. 検査内容

`_validate_program` の AST 検証が型を返す形になり、注釈と
確定アンカーから仕様3.4/3.5 の範囲を検査する。

- 確定アンカー: `cast2` の対象型（入力型明示時は入力側も照合。
  従来形式 `ity` 省略は生成段の振分けどおり px 変換=funits 入力、
  funits 変換=px 入力）、旧 `cast` 形式（cpx/cfu/cpxi/cinp）の
  入出力型、`rcvt`=px（Tokens.val の実行時評価、仕様3.2.1-3）、
  `ppem`=int、比較・論理・`!` の結果 bool。
- 演算表（仕様3.4）: 加減は同型のみ、単位×int・単位/int・
  単位%単位/int・単位/単位=int、ビット演算・シフトは int のみ、
  bool への算術・順序比較・単項適用の禁止。不明オペランドは
  正当な補完で結果型が一意に定まる場合だけ伝播する。
  診断は原則 TH104、比較 TH023、単位型対 int 式比較 TH038
  （注釈なし `lit 0` は型不明のためゼロ多相として受理）、
  単項 TH024。
- 束縛・代入: decl 注釈と初期化型、assign と束縛型の照合。
  型不明スロット（変数・tape 要素）は確定した書込み型で
  型付けし、以後の不一致を診断する。大域スロットの型は
  prep/関数/グリフ文脈で共有する（大域と同名のグリフ・関数内
  decl は計画意味論どおり大域書込みとして検査）。局所 decl の
  再宣言は新しい束縛として型を置き換える（兄弟ブロックの同名
  再宣言が平坦化されたソース AST を誤って競合させないため。
  グリフ tape の同名再宣言も出現ごとの別割当として同様）。
  分岐内で新たに確定した型は分岐外へ漏らさない（健全側）。
- 文脈期待型: 条件式 bool（TH107）、`dyn_shift` 変位 px、
  tape 添字 int、tape 書込み・複合代入結果と要素型（仕様3.8）、
  呼出引数と注釈仮引数型、`return` と注釈戻り型（TH017）、
  注釈戻り型 `void` と本体 return 形の整合（TH021）、
  `prep_call` の CVT 書込みは funits、bool 仮引数への生値は 0/1。
- 関数シグネチャは注釈時のみ固定する。呼出・return から推論して
  固定はしない（直接 API の関数は生整数ルーチンとして単位を
  跨いで使われ得るため）。`hcall` 共有ヘルパも生整数ルーチン
  として型を固定しない。

## 4. テスト・回帰

- 新規 `modify/test_k05_modify_types.py`: **49/49 PASS**
  （注釈検査、推論検査、注釈有無で生成バイト列同一、呼出側
  Program 不変、型付きソース経路 Program の受理、残FAIL の
  意図的受理の明示）。
- 既存 `modify/test_k05_modify_api.py`: 110/110 PASS（不変）。
- kit `test_k05_typecheck.py`: 154/154 PASS、UNINTEGRATED
  FAIL 行 3 件は従来どおり表示（成功扱いにしていない）。
- modify 回帰（逐次実行、全14本終了コード0）: test_modify
  74/74、gs_errata fails=0、stackpeak 55/55、storage_plan
  39/39、integration 23/23・39/39・31/31・38/38・75/75、
  d03_shadow_modify 78/78、k05_modify_api 110/110、
  k05_modify_types 49/49、k06_modify 56/56、
  k06_when_modify 32/32。

## 残FAIL・未完

- **注釈も確定アンカーも無い単位不一致は依然として素通りする。**
  例: `decl a = lit 100; decl b = a + lit 10` は a が funits で
  10 が px のつもりでも情報が無く検査不能（テストで意図的受理
  として明示）。ソース型検査の代替にはならず、K05 は完了とは
  主張しない。閉じるには注釈必須化（従来形式・ソース経路を
  壊す）か、ソース経路が型注釈付き AST を出す変更
  （fullpath `_scalar_stmts` への型環境伝播）が要る。
- 分岐内・ループ内で新たに確定した型は外へ伝播しないため、
  分岐を跨ぐ不一致の一部は拾えない（健全側の不完全さ）。
- 関数シグネチャ未注釈時、呼出引数・戻り値の単位は検査しない。
  `hcall` 引数・結果、`raw` asm 内の単位も対象外。
- `kit/patched/fullpath.py` の UNINTEGRATED 文面「Modify direct
  generate.Program API bypasses source type checking」は、注釈・
  推論範囲の検査が入った分だけ実態とずれている。ただし上記
  残FAIL があるため FAIL 行自体は維持すべきで、文面更新は
  fullpath 担当側の判断に委ねる（本作業では未実施）。
- 仕様ドラフト 5.7.6.4（直接 Program API）と `modify-profile.md`
  への注釈形式の反映は未実施。API 形式は `generate.Program` の
  docstring と本報告に記録した。統合時に仕様へ入れるか判断が要る。
