# 厳密ブロックスコープ／シャドーイングと prep/fpgm TH022・TH054 優先

GA・凍結宣言はしていない。原本3ファイルのSHA-256は記録値と一致（未変更）。
acceptance見出し PASS 24／参照モデル範囲7／FAIL 0／全31件は不変
（本作業のケースは見出しへ加算しない）。

## 発見した穴（修正前）

fullpathは以下をすべて素通りしていた（診断なしで受理）。

- `prep`グローバルの内側ブロック再宣言、仮引数の本体再宣言、
  同一ブロック重複、関数名と同名グローバル、保護識別子宣言
- ブロック終了後の参照、自己初期化 `var x = x;`、宣言前参照、
  `for`終了後のForInit変数参照
- `prep`/`fpgm`内の幾何型注釈（`var p: PointRef;` 等）、
  `tape<PointRef, N>`、グリフ／`compute`の初期化なし `var p: PointRef;`
- `tape`の関数内・制御ブロック内宣言（`TH045`未送出）
- `fpgm`仮引数・戻り値の幾何型は `TH054` を送出していたが、
  仕様5.5.4(2)はコンテキスト禁止 `TH022` の優先を定めている

## 仕様確定（ドラフト）

- 3.7節に「厳密ブロックスコープ・シャドーイング確定規則（rc64）」を追加。
  1. 同一ブロック／外側スコープ／`prep`グローバル／関数名／
     トップレベル宣言／保護識別子との同名宣言は `TH011`。
     仮引数同士・仮引数によるシャドーイングも `TH011`。
     `tokens`内トークン名のみ隔離され例外。
  2. 可視開始は宣言完了位置。自己参照・宣言前参照・ブロック後参照・
     `for`後参照は `TH010`。外側同名がある再宣言は `TH011` を優先。
  3. 兄弟ブロックでの同名再宣言は合法。ForInitスコープは
     条件・更新・本体のみ。
  4. `prep`グローバル／トップレベル宣言は `fpgm`・グリフ／`compute`
     からブロック出現順によらず可視。`prep`内部は宣言完了後から可視。
  5. Dead関数でもスコープ・型・tape宣言スコープ検査を省略しない。
- 5.5.4(2)に文脈別優先表を追加。
  未知型・`void` の `TH051` が最優先。`prep`/`fpgm`/トップレベルでは
  `var`/`val`/`tape`要素/仮引数/戻り値の幾何型はすべて `TH022`
  （`TH054`・`TH045`・`TH103`より優先）。グリフ／`compute`では
  `var`・`tape`要素の幾何型は `TH054`、`val`幾何型注釈は
  不変エイリアスとして合法。非幾何要素の不正位置tapeは `TH045`。

## 実装（kit/patched/fullpath.py）

- `scope_stage()` を新設し、parse後・name stage前に実行。
  レキシカルフレーム走査で宣言完了位置（`;`）まで名前を登録せず、
  ForInitスコープ範囲、兄弟ブロック解放、トップレベル名前空間
  （prepグローバル＋トップレベル宣言＋関数名）、保護識別子
  （2.5.2節全件）を判定する。
- 型注釈判定 `_geo_type_diag()` で上記優先表を一元化。
  `fpgm`署名の幾何型は `TH054`→`TH022` へ是正。
  トップレベル `tape` 要素幾何型も `TH022`。
- `tape`宣言位置判定を追加（prep/glyph/compute直下のみ合法、
  それ以外 `TH045`、幾何要素は文脈診断を優先）。
- UNINTEGRATEDから「strict scoping」を外した。

## 既存テストの是正（仕様と矛盾していた期待値）

- test_fullpath `name-shadow-ok`（関数名と同名グローバルを合法としていた）
  → `TH011` 期待へ改名・是正。
- test_fullpath `type-geo-fn-param` `TH054`→`TH022`。
- test_fullpath 複合グリフ別名 `var e: EdgeRef`→`val e: EdgeRef`
  （合法エイリアス経由で `TH032` を検証する意図を維持）。
- test_storage_accounting Dead関数内 `tape`（`TH045`対象）
  → 通常ローカルへ変更し、Dead内tapeは新規テストで `TH045` を確認。

## テスト

- 新規 `kit/patched/test_scope_diagnostics.py`: **43/43 PASS**
  （シャドーイング12、視認性12、tapeスコープ4、幾何型優先15）。
- 回帰: test_fullpath 39/39、test_fullpath2 50/50、
  test_fullpath3 43/43、test_geometry_typing 51/51、
  test_storage_accounting 24/24、test_refparser 133/133。
- acceptance単独再実行: PASS 24／参照モデル範囲7／FAIL 0／全31件、exit 0。
- modify test_integration3: 31/31 PASS。

## 残FAIL

- `asm { ... }` 内部識別子はスコープ検査対象外（命令名と区別する
  構文解析が未統合）。
- 大文字開始の未宣言名はセレクタ基底として幾何段階（`TH004`等）へ
  委ねており、`TH010`にはしていない。
- fullpath文法サブセット外（属性引数、compose詳細等）の名前解決は
  未統合。参照モデル範囲であり、通常PASSへは繰り上げない。
