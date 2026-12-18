# Modify Profile 連携 第2段（未実装部の実装）

- 日付: 2026-12-17
- 方針: GA・凍結・完了を宣言しない。原本 `rc64-pre6/` は未変更
  (SHA-256 照合済み)。acceptance 見出し PASS 24 / 参照モデル範囲7 /
  FAIL 0 は変更せず、本追加分は算入しない。

## 実装したもの (`modify/generate.py` 拡張、`kit/patched/geo.py` 小改修)

前段報告 `modify-integration.md` の「FAIL / 未実装」一覧のうち、
次の7件を実装した。

### 1. 曲線輪郭

- `extract_outline` が on/off-curve フラグ付きで輪郭を抽出する。
  曲線グリフを TH067 で止める挙動は廃止した。
- 新 op `('curve_align', 輪郭番号, 'Top'|'Bottom'|'Left'|'Right')`:
  二次ベジェを軸極値で解析し (implied on-curve 点を挿入)、
  構成頂点 = 極値セグメントの実頂点、代表点 = 最小頂点番号で
  `MDAP[1]` + `SHP[1]` 追従を生成する。同値タイで構成頂点が
  分かれる場合は TH067 (共有頂点がある場合は統合)。
- DoF 検査は geo 生成分と追加 op 分の touched を統合して行う。
  曲線グリフ 'o' で X 軸のみ拘束は TH002 になる。
- Baseline/CapHeight 帯域は `selector_band(upem)` を生成側へ渡す
  ようにした (従来 geo.py 固定値20)。

### 2. geo shift の Storage 再配置

- `('shift', ('edge',name), axis, dx)` を生成側で実装し、
  s_tmp スロットを関数スロットの後ろへ確保して
  `WS` + 254頂点バッチ `SHPIX` を生成する。既存スロット5は踏まない。
- `('shift', ('pt',ci,which), axis, dx)` も対応。

### 3. 共有ヘルパ FID 再配置

- 関数 AST を走査し、使用演算子 (`/` `%` `&` `|` `^` `<<` `>>`、
  cast) から必要な共有ヘルパを依存閉包で確定する
  (例: `signed_mod` → `tdiv_pos`)。
- ヘルパ FDEF 群を BaseFDEF から、Storage スロットを
  BaseStorage (stab 確保分の後) から再配置して生成する。
  `mod_mul_div` の `s_mmd_rem` 絶対スロット参照も書き換える。
  ユーザー関数の FID はヘルパの後ろへずらす。
- cast ヘルパ (`cast_px`/`cast_funits`) はキット実物が UPEM=2048
  前提のため、非2048 UPEM では黙って誤計算せず TH073 で止める。

### 4. when / stab

- when: `('when', 点, 軸, ppem下限, ppem上限, 変位26.6)` を生成する。
  帯域内 9..56 は DELTAP1/2/3、帯域外は MPPEM+SHPIX へ昇格し、
  警告 TH206/TH237 を `Generated.warnings` にコード順で返す。
- stab: `uses_stab` 申告を Payload へ通し、relocate 時は
  ホストスロットを割当範囲先頭に確保して生成スロットをずらす
  (従来は確保分が new_storage に含まれず重なり得た)。
  `stab_shift` は IUP 後、ホストスロット非0のとき変位する最小形。
  forbid で共存不可な場合は TH073。

### 5. Replace 生成

- 全コンポーネント Replace に対応した。ベースは全て0。
  孤立参照が証明できない実フォント (DejaVu 等) では従来どおり
  `make_plan` が TH073 で止める。コンポーネント混在は TH073。

### 6. max_stack 照合

- 生成バイトコード (prep・ユーザー関数・グリフ列) の静的
  スタックピーク推定器 `static_stack_peak` を実装した。
  CALL はヘルパ内部ピーク表値で算入する (ヘルパ本体は走査しない。
  `ashr_spec` のスタック対方式は線形走査で過大推定になるため)。
- `payload.max_stack` は固定値64ではなく静的推定値とし、
  申告上限 (既定256) を超えたら TH073 で止める。
- ftruncnt 実測との照合はテスト側で行う (下記)。

### 7. MIRP cut-in 仕様確定

- 仕様ドラフトに 5.7.7.5 節、`modify/modify-profile.md` に
  7.5 節を追加した。要点:
  - Keep+Append の生成 `ConstrainTo` は `MIRP[0x00]` (0xE0) を MUST。
    既存ヒント実行後の座標では `MIRP[0x1D]` の cut-in
    フォールバックで生成 CVT 距離が黙って無視され得るため。
  - `AlignToGrid` の `MDAP[1]`/`MDRP[0x1D]` は通常フラグのまま。
    従来の `preserve=True` 全体切替は廃止し、geo.py に
    `constrain_flags` 引数を追加して MIRP のみ分離した。
  - Replace は通常フラグ `MIRP[0x1D]`。
  - GS 初期化列の `SCVTCI` 値で cut-in を回避するのは MUST NOT。

## テスト (`modify/test_integration2.py`: 39/39 PASS)

- 曲線: DejaVu 'o' の両輪郭・4方向 curve_align で生成連携し、
  ppem13 で外輪郭上端代表点 y がグリッドに乗ることを
  ftrun / ftrun2121 両ビルドで確認。同値タイ TH067 も確認。
- shift: DejaVu 'H' Baseline を +0.5px shift し、ymin が
  0→32 (26.6) へ動くことを両ビルドで確認。
- ヘルパ: 除算・剰余・ビット演算・左右シフトを含む関数
  `calc(300)=301` を prep で CVT へ書き、左ステム幅が
  DejaVu 192→301、Noto1000 184→616 (26.6) へ変化することを
  両フォント・両ビルドで確認。依存閉包は
  {ashr_spec, bitop, shl5, tdiv_pos, signed_mod, signed_tdiv}。
  cast 非2048 は TH073。
- when: 'H' 点0を ppem8..60 で +0.5px。ppem8/32 で dx=32、
  ppem61 で dx=0、警告 TH206、非1/8刻みで [TH206, TH237]。
- stab: forbid は TH073、relocate は stab_slot=BaseStorage=153 で
  生成でき FreeType 受理。
- Replace: 既存命令なし合成フォントで生成連携し、左ステム幅が
  CVT 240 funits 相当 (実測256、丸め込み) になることを両ビルドで
  確認。混在モードは TH073。なお CVT を原距離から cut-in 以上
  離すと Replace の `MIRP[0x1D]` は原距離へフォールバックする
  ことも実測で確認した (仕様どおりの意味論)。
- max_stack: 静的推定の単体確認 (push300=300、CALL 加算)、
  ヘルパ使用プログラムの静的推定74 (ashr_spec ピーク64 + 呼出側深度)、
  ftruncnt 実測 (既存命令込み最大1043) が maxp.maxStackElements
  (1045) を下回ることを確認。生成分のみの実測分離は未実施。
- MIRP: Keep+Append 生成列に 0xE0 が入り 0xFD が入らないことを確認。

回帰: `test_modify.py` 74/74、`test_integration.py` 23/23
(曲線グリフの期待値を TH067→TH002 へ更新)、
acceptance ハーネス PASS 24 / 参照7 / FAIL 0 不変、
geo_test seed0..3 不一致0。

## FAIL / 未実装として残すもの

- フル True# ソースのパース・型検査・名前解決は未統合のまま。
  入力は tsc/geo の内部形式 (AST・ops)。
- 曲線ステム抽出の全面規範化は未実施。対応したのは曲線極値と
  直線エッジ抽出 (geo.py) の範囲で、曲線接線エクストリーマを
  含むステム対形成、複数極値・頂点番号付けの全面一致は未検証。
- stab 本体 (RNG・lerp32 補間・例外表・glitch 注入) は未実装。
  ここにあるのは申告・スロット確保・IUP 後変位の最小形のみで、
  ホストがスロットへ書いた場合の変位判別も未確認
  (FreeType 経由ではホスト書込みを再現できない)。
- 非2048 UPEM の一般化 cast ヘルパは未実装 (TH073 で停止)。
- when の EdgeRef 対象・複数区間・ソース構文からの生成は未実装。
- コンポーネント混在モードの生成は未対応 (TH073)。
- max_stack 静的推定は構造化生成列の深度中立を前提とする近似で、
  asm リークや分岐合流の厳密解析ではない。生成分のみの
  ftruncnt 実測分離も未実施 (既存命令込みの実測照合まで)。
- 座標確認は代表グリフ・代表 ppem の判別まで。全グリフ・
  全 ppem の座標一致は未検証。
