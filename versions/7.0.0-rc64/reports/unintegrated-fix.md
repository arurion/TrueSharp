# fullpath UNINTEGRATED残件 実装報告

対象: `kit/patched/fullpath.py`, `kit/patched/fullfont.py`,
新規 `kit/patched/test_unintegrated.py`（32件）。
原本（rc64-pre6）変更なし。外部出力なし。GA/凍結宣言なし。
受け入れ見出しは不変: **PASS 24 / PASS（参照モデル範囲）7 / FAIL 0 / 全31件**
（acceptance.py単独再実行、exit 0）。本作業の件数は見出しに加算しない。

## 実装したもの

1. **属性生成 `[Render]` / `[PreserveNativeOutlines]`**
   - Render 5パラメータ（GridFit/Grayscale/SymmetricGridFit/ClearType/
     PreserveClearTypeV40）→ gasp Version 1 raw table
     （fontToolsのv0格下げを回避）。省略時 0x000F、指定時は未指定=false。
   - 重複 TH039、未知/非boolパラメータ TH030、未知属性 TH001。
   - PreserveClearTypeV40=true で prep頭 INSTCTRL 抑制。
     実効ヒントがある場合は prep頭に `PUSHB[1] 4,3; INSTCTRL` 生成。
   - PreserveNativeOutlines: Phase1 `SVTCA[0]` + SCANCTRL 0x07FF /
     SCANTYPE 4（7B）、Align は MDAP[0]、MDRP/MIRP フラグ 0x00
     （非preserveは MDAP[1] / 0x1D）。
2. **GS復元・shadow保存/復元**
   - RestoreDefaultGS 42B を生成: glyph Phase3 直接asm後、
     prep asm後、asm含むfpgm関数の入口/出口。
   - preserve glyphで直接asm/到達可能asm関数がある場合、復元後に
     scan設定を再発行。
   - shadow数 = prep大域数に修正。prep末で保存列、glyph頭で復元列を生成。
3. **asm動的命令のスタック効果（抽象解釈）**
   - 定数スタック追跡、算術の定数畳み込み、DUP/SWAP/ROLL/CINDEX/MINDEX/DEPTH。
   - SLOOP定数→SHP/IP/ALIGNRP/FLIPPT、DELTAP/DELTAC定数個数、
     CALL/LOOPCALL（既知共有ヘルパ宛・定数）、FDEF本体スキップ、
     IF/ELSE分岐合流（深さ不一致は MayLeak=unknown）。
   - BYTE列を復号（PUSHB/PUSHW/NPUSHB/NPUSHW即値、MDRP/MIRP等の
     フラグ変種、DELTAP/C）。復号不能は unknown のまま。
   - 既存テスト期待値を1件更新: `BYTE 0xB0,1,0x21` は
     MayLeak ではなく既知効果 (0,1,True)。
4. **stab select=All 16倍アンロール・ループ**
   - 従来の点ごとフィールド変数（Storage O(P)）を廃止。
     D_s / D_{s+1} 用に2本の並行RNG状態を保持し、消費順序
     （点ごとにX→Y）を保ったまま16点アンロール＋剰余ガードの
     ループで生成。後方ジャンプ ceil(P/16)、コード量・Storage は
     Pに対してO(1)（stab変数は固定20個）。
   - RNG更新は共有ヘルパ schrage 呼び出し（インライン展開すると
     ループ本体が TH111 を超えるため）。
   - 例外の振幅/軸マスクは点番号比較で選択（例外数に比例）。
   - 既存テスト期待値を1件更新: stab変数 14+16 → 固定20。
   - Continuous実機照合（FreeType両版、t=-1..5）は従来通り一致。
5. **曲線輪郭の保持**
   - fullfont が二次ベジェ off-curve 点を qCurveTo で保持
     （連続off-curve間の暗示on-curve中点を挿入）。
     従来は lineTo 平坦化だった。hint_prog=None の不具合も修正。

## テスト結果（参照モデル範囲）

- test_unintegrated.py: 32/32 PASS（属性・preserve・shadow/GS・
  asm動的・stab O(1)・曲線保持）
- test_fullpath.py 39/39、test_fullpath2.py 50/50、
  test_fullpath3.py 43/43、test_geometry_typing.py 51/51、
  test_storage_accounting.py 24/24、test_scope_diagnostics.py 43/43、
  test_refparser.py 133/133（いずれも exit 0）
- acceptance.py: PASS 24 / 参照モデル範囲 7 / FAIL 0 / 全31件（不変）
- 原本3ファイル SHA-256 不変を確認。

## 残る FAIL（UNINTEGRATED、5件）

1. 型推論の全体（スカラ＋幾何ハンドル部分集合の外）。
   オーバーロード解決は仕様に無く、tape要素型は明示型なので
   旧文言は是正済みだが、完全な型検査とは主張しない。
2. stab select=All の総命令数上限（約100万）: ループ生成は
   実装したが、非常に大きいPでの上限内完了は未証明。
   あわせてセレクタ抽出がPに対して超線形（P=100で約15秒、
   P=400は50秒超）で、大P実用性は FAIL のまま。
3. asm: オペランドが静的定数でない場合（動的CALL/LOOPCALL先・
   個数、復号不能BYTE列）は MayLeakAsm unknown。
4. asm WS[] 絶対スロット／Modify BaseStorage オフセットの
   正準Storage会計（Standalone計画のみ。shadow保存/復元は生成済み）。
5. fullpathからのModify Profile表合成（Standalone合成のみ）。

上記により凍結ゲートは閉じておらず、GA/凍結は宣言しない。
