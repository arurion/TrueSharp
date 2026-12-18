# C07 Phase順序 繰り上げ判定

- 日付: 2026-12-18
- 対象: 台帳 `reports/p0-final-ledger.md` C07行（反映済み／参照範囲）、
  基準 `reports/promotion-criteria.md` G1–G7
- 台帳残件: Phase3内ソース順インターリーブ、stab Continuous
  16倍アンロール（大P命令数・後方ジャンプ上限未証明）、属性生成の未統合
- 原本 `~/workspace/projects/truesharp/rc64-pre6/` 未変更
  （3ファイルのSHA-256が `reports/original-hashes.txt` と一致を再確認）。
  台帳自体は編集していない。外部出力なし。GA・凍結・完了の宣言ではない。
- 受け入れ見出しは不変: **PASS 24／参照モデル範囲7／FAIL 0／全31件**
  （`kit/harness/acceptance.py` 再実行、exit 0）。本作業の件数は算入しない。

## 結論

**C07はG1–G7を満たし、「閉」への繰り上げを提案する。**
ただし主張範囲は下記の通り限定する（G7）:
stab Continuous の完走は FreeType 総命令数上限内の頂点数までであり、
上限超過は仕様7.2(2)の定義済みランタイム停止であって完走ではない。

## 実施した実装（未統合だった部分）

属性生成と stab 16倍アンロール生成自体は `unintegrated-fix.md` で
実施済みだったため単一入口で再確認し、不足していた次を実装した。

1. **Phase3内ソース順インターリーブ**（`kit/patched/fullpath.py`）
   - 従来は Phase3 scalar断片（var/代入/compute/asm/呼出）を
     全Shiftより前に一括配置し、Shift変位は定数のみ
     （動的引数は黙って0）だった。Shift文をscalar文列内の
     `('shift', …)` ノードとしてソース順に組み込み、
     var宣言・代入・compute・if/while/for（本体・for更新）・
     asm・関数呼出とのインターリーブをそのまま生成する。
   - 動的 `px` 変位引数を一般式として評価する。EdgeRefは
     仕様5.3(3)通り変位を1回だけ評価して計画済みスクラッチ
     `s_tmp` へ格納し、最大254頂点の `SLOOP` バッチ＋`SHPIX`。
     PointRefは `pt; dx; SHPIX`（MayLeak時は `dx; pt; SWAP; SHPIX`）。
     直接asmのあるグリフでは各Shift直前に `SZPS 1; SLOOP 1` 復元列。
     定数変位は畳み込んで `PushConst32` 正規形にする
     （`1.px + 0.5.px` と `1.5.px` がバイト同一）。
   - `compute`/制御構文内のShiftは Phase3 動的変位として合法化
     （従来TH056）。静的操作（AlignToGrid/ConstrainTo/
     InterpolateBetween/Touch）はTH056のまま、`when` の
     compute/制御内配置もTH056優先のまま。
     `raw_pt` Shift の compute内無権限はTH007。
   - Checker（`kit/patched/stage4_cases.py`）も追随:
     computeブロックを解析し、静的操作のみTH056、
     無条件ShiftはDoF算入・条件付きShiftは算入しないが
     InterpolateBetween競合はTH062、同一頂点への複数Shiftは
     加算でありTH068にしない。
2. **属性生成の残差修正**: 輪郭数0の `[PreserveNativeOutlines]`
   グリフ単独では実効出力がないため `prep` 先頭 `INSTCTRL` を
   出さないよう修正（仕様5.3(1)/(7)）。
3. **stab上限の確定**（下記D節）: 後方ジャンプは構造から
   `ceil(P/16)` 回と確定し、総命令数上限の完走境界を実測した。
   `UNINTEGRATED` のstab項目文言も実測境界へ更新した
   （FAIL表示自体は残す）。

## 証拠（新規 `kit/patched/test_promotion_c07.py`、53/53、exit 0）

全ケース単一入口 `compile_source()` 経由。座標照合は
FreeType両ビルド（ftrun／ftrun2121）。

- **A. Phase順序（6件）**: ソース順を混ぜても Phase順
  trace `[2,2,3,4,6]`・正順とバイト同一、stab/when含みでも
  `[2,2,3,4,6,7]` でバイト同一。AlignToGrid正規列
  （SVTCA→MDAP[1]→SHP[1]→MDRP[0x1D]→SHP[0]）の順序確認。
- **B. Phase3インターリーブ（24件）**: 動的変位＝定数変位の座標一致、
  Shift→代入→Shift（1px→2px）と定数列の座標一致、順序入替で
  結果が変わること、compute内・if真/偽・while 3回・for本体・
  for更新、asm挟み（軸変更リークなし＋GS復元列）、
  EdgeRef引数の単回評価（副作用呼出で判別）、別名/raw_pt受信者、
  負例 TH056/TH007/TH104/TH062、DoF無条件算入/条件付き非算入、
  Storage会計一致。
- **C. 属性生成（15件）**: Render省略時 gasp `0x000F`・空指定時
  `0x0000`・部分指定時未指定=false・表バイト列、
  PreserveClearTypeV40 で gasp不変＋INSTCTRL抑止、
  重複TH039／重複・未知・非boolパラメータTH030／未知属性TH001、
  PreserveNativeOutlines の Phase1 SCANCTRL/SCANTYPE・
  MDAP[0]/MDRP[0x00]・asm後GS復元に続くscan再発行・
  空輪郭で無出力・重複TH001。
- **D. stab Continuous 16倍アンロール（8件）**:
  - コード量はPに対してO(1): P=32で8503B、P=96で8631B
    （差128B、Alignバッチ分）。Storageは正規会計
    `max(20,16+4P)` 通り P=32→184、P=96→440（差256=4×64）。
  - 後方ジャンプ: グリフ命令列を復号し後方ジャンプは
    16倍ループのバックエッジ1本のみ、共有ヘルパ
    （schrage/lerp32等）にジャンプ命令なし。よって後方
    ジャンプ回数は `ceil(P/16)` 回で確定し、保守上限
    `min(100×ng, 100+10×(npts-1))` に対して完走可能な
    全Pで十分小さい。
  - 総命令数上限（約100万）が実効境界: interval=10、
    default=0.5.px、両ビルドとも r=5（t=5）で P=52完走／
    P=56で pedantic err=139、r=0（t=0）で P=68完走／
    P=72で err=139。P=80は pedantic err=139、defaultは
    err=0（仕様7.2(2)の途中打ち切り）。仕様5.6.2(3)の
    目安（Continuous k=10で約54）と整合する。
    上限超過の完走は主張しない（FAIL正直表示）。

## G1–G7判定

| 条件 | 判定 | 根拠 |
|---|---|---|
| G1 規範の閉じ | 満たす | Phase順・Phase3ソース順・Shift正規列は仕様5.3、属性は4.1.1/5.3.1、stabアンロールと二重上限は5.6.2(3)、上限超過時の停止は7.2(2)に確定済み |
| G2 単一入口 | 満たす | 新規53件すべて `compile_source()` 経由で生成・診断 |
| G3 覆盖の型 | 満たす | 正例・負例（TH001/007/030/039/056/062/104/002）・境界（P=52/68完走、80停止、空輪郭）・敵対的（順序入替、asm軸リーク、引数副作用、条件分岐） |
| G4 独立した裏付け | 満たす | FreeType両ビルドで座標・err判別。後方ジャンプは命令列復号による構造確認 |
| G5 範囲内残FAILなし | 満たす（範囲限定） | 残るのは総命令数上限超過時の完走不可のみで、これは仕様定義済み停止であり未実装・未証明ではない。主張は上限内完走＋上限外停止に限定 |
| G6 最新回帰の緑 | 満たす | 下記逐次回帰すべてexit 0 |
| G7 主張範囲の一致 | 満たす | 「大Pでも完走」とは書かない。完走境界P≤52（r=5/k=10）・P≤68（r=0）を明記 |

## 回帰（逐次実行、すべてexit 0）

- `test_promotion_c07.py` 53/53
- `test_fullpath.py` 39/39、`test_fullpath2.py` 50/50、
  `test_fullpath3.py` 43/43、`test_geometry_typing.py` 51/51
- `test_unintegrated.py` 失敗0（属性・stab O(1)含む）
- `test_promotion_c05_f01.py` 123/123、
  `test_promotion_c06_c03.py` 126/126、
  `test_promotion_e10_c08.py` 29/29、`test_promotion_near6.py` 27/27
- `test_storage_accounting.py` 24/24、`test_scope_diagnostics.py` 43/43
- `test_d03_e03_shadow.py` 失敗0（残FAIL1件は動的WS着地で従来通り）
- `modify/test_integration4.py` 34/34
- `kit/harness/acceptance.py` PASS 24／参照7／FAIL 0／全31件（不変）

注記: 作業中に並行作業（文法検証）の途中状態で
`test_fullpath.py`／`test_promotion_c05_f01.py` が一時的に
赤くなったが、最終再実行では上記の通り緑。C05テスト末尾の
「dynamic Shift displacement generation」未統合表示は
本作業で解消済みのため stale（親統合時に更新推奨）。

## 変更ファイル

- `kit/patched/fullpath.py`（Phase3 Shift統合、TH056/TH007範囲、
  when配置優先、定数畳み込み、空白preserve INSTCTRL、
  UNINTEGRATED文言）
- `kit/patched/stage4_cases.py`（Checkerのcompute解析、
  Shift加算・DoF条件付き非算入）
- `kit/patched/test_promotion_c07.py`（新規53件）
- 本報告。台帳は未編集（親が統合）。
