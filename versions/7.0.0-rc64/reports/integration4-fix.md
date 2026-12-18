# integration4 asm-call FAIL 解消報告

対象: `modify/test_integration4.py` の `asm-call` 1件
（33/34、期待 `TH073` に対し `TH115`）。原本（rc64-pre6）変更なし。
外部出力なし。GA・凍結宣言なし。

## 事象

テスト入力は glyph 内
`unsafe(AllowStackGlitch) { asm { PUSHB[0] 0; CALL[]; } }`。
Modify ソース連携は絶対参照命令 `CALL` を再配置不能として
プロファイル検証フェーズで `TH073` 停止する設計だが、実際は
fullpath 検証が先に `TH115: StackMergeMismatch` を送出していた。

原因は asm 動的命令のスタック効果解析（抽象解釈）が、定数
Function ID 0 を検証キットの共有ヘルパ表で `tdiv_pos`
（引数2個）と同一視し、引数不足のアンダーフロー＋戻り値
リークを既知効果として `TH115` にしたこと。

## 判定: 期待 `TH073` が仕様どおり、`TH115` 先行は不当

- 診断フェーズ順（仕様ドラフト 7.1節）は資源算定
  （`TH115`）→プロファイル検証（`TH073`）であり、順序自体は
  `TH115` 先行が原則。ただし `TH115` の導出前提が Modify では
  成立しない。
- Function ID 割当（5.5.3節5項）では到達可能ユーザー関数が
  0 から連番、共有ヘルパはその直後。ヘルパ ID は固定値では
  なく、参照されたヘルパのみ出力される。ID 0 = `tdiv_pos`
  という対応は検証キット実物の規約であって仕様の規範ではない。
- Modify Profile では既存 FDEF 群が低位 ID を占め、新規分は
  `BaseFDEF`（既存最大ID+1）以降に置かれる（5.7節）。
  絶対 `CALL 0` の宛先は既存フォント側関数であり、その署名
  （引数数・戻り値）はソース側では確定できない。
- したがって Modify 文脈では絶対 `CALL`／`LOOPCALL` の
  スタック効果は `MayLeakAsm` 未知として扱うのが正しく、
  資源算定で診断せず、プロファイル検証で絶対参照自体を
  `TH073` 停止する。テスト期待値を書き換えるのではなく、
  解析側の前提を是正した。

なお `WS`／`BYTE` 等、宛先署名に依存せず効果が確定する命令の
不均衡は従来どおり資源算定で `TH115` が先行してよい。
今回の変更は `CALL`／`LOOPCALL`（`BYTE` 列内に復号される
ものを含む）に限る。

## 修正

- `kit/patched/fullpath.py`: `Compiler(..., asm_call_unknown=False)`
  を追加。真のとき `_asm_analyze` は `CALL`／`LOOPCALL` の
  Function ID（と `LOOPCALL` 個数）を消費した上で効果未知
  （`known=False`）とし、ヘルパ署名を仮定しない。
  Standalone 既定は従来どおり（キット規約のヘルパ表で解決）。
- `modify/source.py`: fullpath 検証時に `asm_call_unknown=True`
  を渡す。絶対参照の `TH073` 停止は従来どおり
  `_check_asm_relocatable` が担う。
- `modify/modify-profile.md` §12: 上記判定を明記
  （ヘルパ署名を仮定して `TH115` を先行させない）。

## テスト結果

- `modify/test_integration4.py`: **34/34 PASS、0 FAIL、exit 0**
  （`asm-call` は `TH073`、asm-ws／asm-byte も従来どおり）。
- 回帰: `kit/patched/test_unintegrated.py` exit 0
  （Standalone の `asm-call-helper` 既知効果判定は不変。
  UNINTEGRATED 明示 FAIL 5件は従来どおり成功扱いにしない）、
  `kit/patched/test_fullpath3.py` exit 0、
  `modify/test_integration5.py` 70/70 PASS。
- 原本3ファイルの SHA-256 は記録値と一致（未変更）。

## 残る FAIL・留保

- Standalone でも、ユーザー関数が存在するプログラムでは
  絶対 `CALL` の ID がヘルパ表とずれるため、現行の
  ヘルパ署名仮定はキット規約の範囲を出ない。仕様として
  絶対 `CALL` の宛先解決規則（割当後の ID 対応で解決するか、
  未知とするか）は未確定であり、参照範囲のまま残す。
- 受け入れ見出し・P0 分類は変更していない。凍結ゲートは
  閉じておらず、GA・凍結宣言はしない。
