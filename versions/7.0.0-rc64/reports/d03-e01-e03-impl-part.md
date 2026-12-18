# D03/E01/E03 実装部分: shadow 保存・復元生成と asm WS[] 分類

- 日付: 2026-12-17
- 対象: fullpath (Standalone) と Modify 生成における shadow
  保存・復元生成、asm `WS[]` 絶対書込みの退避・復元と TH116 経路。
  基準報告は `promotion-d03-e01.md` / `unintegrated-fix.md` /
  `storage-accounting.md`。
- 原本 `~/workspace/projects/truesharp/rc64-pre6/` は未変更
  (SHA-256 3件が `original-hashes.txt` と一致を照合)。
  仕様ドラフトは触っていない (作業中に他担当の並行変更を確認)。
- 外部出力なし。GA・凍結・完了の宣言ではない。台帳は編集していない。
  受け入れ見出しへ本件のケースは算入しない
  (acceptance 単独実行: PASS 24 / 参照モデル範囲 7 / FAIL 0 / 全31件、不変)。

## 結論

不足として挙げられた4点 (Modify 側 shadow 生成、動的スロット、
TH116 経路、単一入口 + FreeType 両ビルドでの破壊/復元判別テスト)
は実装・検証した。ただし下記残 FAIL により D03/E01/E03 の
繰り上げ・閉鎖は主張しない。

## 現状確認で分かったこと

- fullpath: shadow 保存 (prep 末)・復元 (グリフ先頭) は
  unintegrated-fix で生成済みだった。ただし定数 `WS[]` の
  予約0/shadow/他フレーム/範囲外書込みは無診断で受理されていた。
- fullpath: `MPPEM[]` を含む asm で抽象解釈が IndexError で落ちる
  既存バグがあった (pops=0 の命令を定数畳み込み対象にしていた)。
  動的スロット経路の前提として修正した。
- Modify: shadow 領域の確保・計上のみで保存・復元生成が無く、
  直接 Program API の生バイト列 `WS[]` が shadow/フレームスロット
  へ書いても計画範囲内として素通りしていた。
- FreeType 両ビルドともグリフ間で Storage を prep 完了状態へ
  リセットする。A 破壊 -> B 観測のグリフ跨ぎ実行では、復元列を
  剥がした対照でも復元して見え、判別にならないことを実測した。

## 実装

### fullpath (`kit/patched/fullpath.py`)

- asm 抽象解釈に WS[] 書込み記録を追加した。定数スタック追跡・
  定数畳み込み・BYTE 復号・IF/ELSE 両枝を通して、書込みスロットが
  静的に確定すればその値、動的・不明 (MPPEM/RS 由来、未知 CALL、
  FDEF 本体、復号不能 BYTE) は未知として記録する。
  `resource['asm_ws_writes']` / `resource['asm_ws_dynamic']` に残す。
- 資源段で割当計画に対して分類し、定数スロットが予約0・shadow・
  他関数のフレーム・割当範囲外 (負・総量以上) なら `TH116` を出す。
  含有関数の自フレーム (パラメータ/ローカル/scratch/tape)、
  prep 大域、グリフ一時領域への書込みは受理する。
  Dead 関数の asm は出力されないため分類しない (資源段の除外)。
- 動的スロットは TH116 にせず、既存の全大域 shadow バックアップ
  (asm がある場合 prep 大域数ぶん確保、prep 末保存・グリフ先頭復元)
  で受ける。
- `UNINTEGRATED` の該当項目を残 FAIL の実態に合わせて書き換えた。

### Modify (`modify/storage_plan.py`, `modify/generate.py`, `modify/source.py`)

- 計画に `shadow_targets` [(大域スロット, shadow スロット)] と
  `has_asm` を追加した。確保量・領域順は従来通り (会計不変)。
- 生成: prep 本体・prep_call の後 (prep 末) に保存列、生成グリフ列の
  先頭に復元列を出す。Keep+Append では復元列は既存グリフ命令の後に
  置かれるため、既存命令による大域破壊からも生成列を守る。
  使用スロット集合へ大域・shadow を記録し、計画範囲照合を通す。
- `prep=keep` では生成 prep (大域初期化 + shadow 保存) が書出されず
  復元列が未保存 shadow を大域へ書いてしまうため、shadow 対象が
  ある場合は TH073 で止める。
- 直接 Program API の生バイト列解析 `analyze_raw_ws()` /
  `collect_raw_ws()` を storage_plan に追加した (定数スタック追跡、
  ADD/SUB 等の畳み込み、IF/ELSE 合流、SLOOP/DELTAP 個数、FDEF 本体・
  未知呼出は未知)。生成前に分類し、予約0・stab ホスト・shadow・
  他フレーム・割当範囲外は `TH116`、既存スロット
  [0, BaseStorage) への書込みは従来通り Modify 競合 `TH073`
  (生成後照合) とする。動的スロットは全大域バックアップで受ける。
- ソース経路の asm `WS[]` は従来通り再配置不能 `TH073`。
  スロット0のように Standalone では TH116 になる場合も、Modify では
  絶対参照そのものの TH073 を先行させる (ソース中のスロット番号は
  Standalone 配置のもので、オフセット配置では意味を持たないため。
  他の致命診断がある場合はそちらを優先する)。この優先順位は
  既存テスト `test_integration4.py` の期待を保つための実装判断で、
  仕様文面での明示は未確認である。

## 検証 (`kit/patched/test_d03_e03_shadow.py`、42/42 PASS + 残 FAIL 3件印字)

単一入口は fullpath `compile_source`、Modify `modify_generated` /
`modify_source`。FreeType は `ftrun` / `ftrun2121` 両ビルド。

| 区分 | 内容 | 結果 |
|---|---|---|
| fullpath TH116 | 予約0・shadow・範囲外999・負・定数畳み込みで shadow・BYTE 復号で予約・prep 内予約・フレーム範囲外 | 全て TH116 |
| fullpath 受理 | 大域・グリフ一時・自フレーム (パラメータ/ローカル)・Dead 関数内・動的 (MPPEM-15) | 全て受理、shadow=1 |
| fullpath 判別 | 定数 WS[] 破壊と動的 WS[] 破壊 (ppem16 で slot1=g) の両方で、生成破壊列+生成 B 列を同一ロードへ連結した永続 Storage 模擬で pt3x が対照 (復元剥離) より +64 (両ビルド)。グリフ跨ぎ A->B は対照でも復元して見える (FT リセット) ことも記録 | PASS |
| Modify 計画・生成 | DejaVu (BaseStorage=153) で g=153/shadow=154、保存列が prep 末、復元列が全生成グリフ先頭、使用スロットに両者を含む | PASS |
| Modify 判別 | 定数 WS[] (slot153) 破壊・動的 WS[] (ppem32 で MPPEM+121=153) 破壊・ソース経路 (asm あり+グリフ大域書込み) のいずれも、破壊列+生成列連結で対照より pt3x +64 (ソース経路は IUP 補間込み +83)、両ビルド | PASS |
| Modify 分類 | shadow・予約0・範囲外9999・他フレーム157 は TH116、既存スロット5 は TH073、自フレーム157 は受理、prep=keep+shadow は TH073、ソース asm WS[] (slot1/slot0 とも) は TH073 | PASS |
| raw 解析単体 | 定数畳み込み (200-47=153)、動的は未知、IF/ELSE 両枝の書込み列挙、SHPIX は書込みなし | PASS |

判別方法の注意: 連結模擬は「生成された破壊列」と「生成された
観測グリフ列」を同一グリフプログラムとして 1 回の FT ロードで
実行するもので、永続 Storage ラスタライザでのグリフ跨ぎを模擬する。
FreeType 実機のグリフ跨ぎそのものでは FT のリセットと判別できない。

## 回帰 (逐次実行、いずれも終了コード0)

- `kit/patched/test_d03_e03_shadow.py` 42/42 (残 FAIL 3件は印字のみ)
- `kit/patched/test_unintegrated.py` 32/32、
  `test_storage_accounting.py` 24/24、`test_promotion_e02.py` 緑、
  `test_fullpath.py` 39/39、`test_fullpath2.py` 50/50、
  `test_fullpath3.py` 43/43
- `modify/test_storage_plan.py` 39/39、`test_modify.py` 74/74、
  `test_integration.py` 23/23、`test_integration2.py` 39/39、
  `test_integration3.py` 31/31、`test_integration4.py` 34/34、
  `test_integration5.py` 75/75
- acceptance ハーネス単独実行: PASS 24 / 参照モデル範囲 7 /
  FAIL 0 / 全31件 (不変)

## 残る FAIL・未検証・不足 (正直表示)

- **動的 WS[] が実行時に禁止スロットへ着地する場合は防げない。**
  実測: fullpath 動的破壊 (MPPEM-15) は ppem17 で shadow 自身
  (slot2) を 99 で上書きし、復元列がそれを大域へ伝播した
  (pt3x 復元あり75 / 対照139)。仕様 §5.5.1 の「未知書込みは
  全グローバルをバックアップ」と「予約/shadow/他フレーム/範囲外は
  TH116」の関係 (動的スロットに実行時ガードが要るか、静的に
  証明できない時点で TH116 か) は仕様ドラフト担当との調整が要る。
- **大域 tape スロットは shadow 対象外。** asm があっても shadow は
  prep スカラー大域数ぶんだけで、大域 tape への定数 WS[] 破壊は
  復元されない (実測: shadow=1、global_tape=4)。
- **asm 無しのグリフ大域書込みは shadow 対象外** (shadow=0)。
  §5.5.1 のグリフ大域書込み一時性保証より狭い。shadow 確保条件を
  広げると正規会計 (E02 境界テスト等) が変わるため、本件では
  既存会計規則を維持した。対象拡大は会計規範化とセットで要判断。
- Modify ソース経路の asm WS[] は TH073 のままで、再配置付きで
  受理する経路は無い。TH116/TH073 優先順位も実装判断であり
  仕様文面の明示は未確認。
- Modify で生成指定の無い既存グリフが大域を破壊した場合、復元は
  次に生成グリフが描かれる時点になる (対象外グリフへ復元列は
  入れていない)。
- FDEF 本体・未知 CALL 先の内部書込みは未知として全大域
  バックアップに倒すが、内部の定数禁止書込みは分類していない。
- `ftruncnt32` 欠落、TH101/TH113 優先順位の未規範化、stab 会計の
  プロファイル間不一致など、promotion-d03-e01.md の他残件は不変。
- 参照モデル範囲であり、完全な型検査・全診断・他ラスタライザの
  保証ではない。P0 台帳の分類は本件では変更していない。

## 変更ファイル

- 変更: `kit/patched/fullpath.py` (WS[] 記録・TH116 分類・
  MPPEM 落ち修正・UNINTEGRATED 文言)、
  `modify/storage_plan.py` (shadow_targets・raw WS 解析・TH116 定数)、
  `modify/generate.py` (保存・復元生成・TH116 分類・prep=keep 停止)、
  `modify/source.py` (TH073/TH116 優先順位のみ)
- 新規: `kit/patched/test_d03_e03_shadow.py`、本報告
- 仕様ドラフト・台帳・既存テスト期待値は変更していない。
  `generate.py` / `fullpath.py` / `source.py` を触る他担当とは
  競合しうるため、統合時に再確認が要る。
