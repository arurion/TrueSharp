# D03/E01: Modify BaseStorage オフセット付き正規 Storage 単一割当計画の接続

- 日付: 2026-12-17
- 対象: D03/E01 残件のうち Modify BaseStorage オフセット付き正規
  Storage 計画接続。基準は `promotion-criteria.md` の G1–G7。
- 原本 `~/workspace/projects/truesharp/rc64-pre6/` は未変更
  （仕様・GA・Lean の SHA-256 が `original-hashes.txt` と一致を照合）。
- 外部出力なし。GA・凍結・完了の宣言ではない。台帳は編集していない。
- 受け入れ見出しへ本件のケースは算入しない。
- 範囲外として明記するもの: `ftruncnt32`、asm `WS[]` 絶対書込みの
  退避・復元生成。いずれも本件では実装していない（下記残件）。

## 結論（G 判定）

**D03・E01 とも参照範囲のまま。繰り上げ提案はしない。**
Modify 側の計画接続自体は実装・検証できたが、D03 は範囲外残件
（asm `WS[]` 退避・復元、`ftruncnt32`）が G5 を塞ぎ、E01 は
TH101/TH113 優先順位の未規範化など G1/G5 の不足が残る。

| 条件 | D03 | E01 | 根拠・不足 |
|---|---|---|---|
| G1 規範の閉じ | 不足 | 不足 | 領域順・予約二重確保禁止・グリフ重ね・フレーム干渉は仕様ドラフト §5.2 で確定している。ただし TH101（§5.2(6): BaseStorage 込み総量）と TH113（§5.7.7.2: オフセット総量）の優先順位は仕様文面に無く、本実装の解釈（後述）である。stab エフェメラル量と shadow 対象範囲もプロファイル間で完全には一致していない |
| G2 単一入口 | 満たす | 満たす | Modify ソース連携入口 `modify_source()` と生成入口 `modify_generated()`/`generate_payload()` の両方が単一計画を消費する。孤立チェッカではない |
| G3 覆盖の型 | ほぼ満たす | 満たす | 正例（代表プログラム）、負例（計画外 tape・未定義呼出・再帰 TH019・大域 tape 同名再宣言・既存スロットへの asm WS/RS）、境界±1（TH101/TH113）、敵対的（Dead 関数、兄弟/連鎖フレーム、グリフ重ね）を含む。asm `WS[]` の意味論ケースは範囲外 |
| G4 独立した裏付け | 満たす（代表範囲） | 満たす（代表範囲） | 実フォント DejaVuSans（BaseStorage=153）と NotoSans-Regular（UPEM1000、BaseStorage=252）で生成し、FreeType 両ビルド（`ftrun`/`ftrun2121`）で座標判別した。境界ケースはコンパイル時受理/診断の確認であり、実機実行ではない |
| G5 範囲内残 FAIL なし | **満たさない** | **満たさない** | D03: asm `WS[]` 退避・復元生成と `ftruncnt32` が未完（本件範囲外として明記）。shadow は領域確保・計上のみで保存・復元生成が無い。E01: fullpath 側の致命診断済みプログラムでの旧式総量表示が残る（本件では fullpath を変更していない）。直接 Program API の Dead 関数は出力・割当対象のまま（ソース経路では除外）。stab 会計が Standalone と一致しない |
| G6 最新回帰での緑 | 部分的 | 部分的 | 対象テストは直近逐次実行で緑（下記）。ただし Modify ソース連携 `test_integration4.py` は 31 PASS の後に compose ケースで TH104 例外終了（終了コード1）しており、Modify 回帰全体が緑とは言えない。この失敗は fullpath の診断段で起きており、本件の変更箇所ではないが、切り分け以上の主張はしない |
| G7 主張範囲の一致 | 満たす | 満たす | 「Modify 生成経路が単一計画を消費する代表範囲で確認」とし、D03/E01 全体の閉鎖は主張しない |

## 実装

### 単一割当計画（新規 `modify/storage_plan.py`）

`build_plan()` が BaseStorage オフセット付きで正規領域順の計画を1つ作る:

1. 既存 `[0, BaseStorage)` は保持し、新規割当は踏まない。
2. 予約: `BaseStorage == 0` のときだけ新規1。`BaseStorage > 0` では
   既存スロット0が予約を兼ね、二重に確保しない（§5.2）。
3. stab ホスト時間（relocate 時）: 割当範囲先頭に専用1（§5.7.7.4(4)）。
   `BaseStorage == 0` では予約スロット0を使うため確保しない。
4. prep 大域変数。
5. prep scratch（呼出引数 spill プール。需要量は fullpath の
   `_scratch_demand` と同一式）+ shadow（asm がある場合、大域数ぶん。
   fullpath 計画と同一規則。保存・復元生成は未実装で、確保・計上のみ）。
6. 大域 tape（トップレベル + prep 内）。
7. グリフ共有エフェメラル: 全グリフ最大へ重ねる。各グリフ内は
   ローカル → scratch → shift 一時 → stab 変数/フィールド → tape。
   stab 確保量は Modify 生成の実使用量（固定16 + Continuous 時
   フィールドテープ `4*P`）に合わせた。fullpath 側 stab
   （基礎14 + Continuous フィールド16）とは生成方式が異なるため
   数値は一致しない。
8. 統一フレーム空間: ユーザー関数 + 参照ヘルパを呼出元連鎖の
   最長路で干渉割当する。同時に生きるフレームは重ならず、兄弟呼出は
   共有する。ヘルパ依存閉包（`signed_tdiv -> tdiv_pos` 等）込み。

計画段で止めるもの: 再帰呼出 TH019、未定義呼出先 TH073、
大域 tape と同名のグリフ/関数 tape 再宣言 TH073、
tape 長範囲外（0 または 65535 以上）TH073、長さ宣言不一致 TH073。

### 生成経路の計画消費（`modify/generate.py`）

- 従来の「ベース0空転で申告 → 実ベース再生成」は廃止した。
  `plan_bases()`（`modify/modify_proto.py` から切り出し）で
  BaseFDEF/BaseCVT/BaseStorage/stab スロットを先に確定し、
  計画を作ってから1回だけ生成する。
- スカラー生成 `_GenComp` は計画の `slot_map`/`tape_map`/
  scratch プールだけを消費する。計画外の名前・tape・scratch 要求は
  逐次割当へ逃がさず TH073 で止める。prep 大域はグリフ・関数からも
  同一スロットを参照する（従来はスコープ別スロットで、prep で書いた
  大域をグリフが読めなかった）。
- 共有ヘルパは計画フレーム位置へ再配置する（従来はヘルパ先行の
  逐次割当）。shift 一時と stab 領域は計画エフェメラル内へ移した
  （従来は関数スロット後ろの逐次確保、stab は `64 + 10*P` の過大確保）。
- tape 初期化のカウンタ用スロット確保を廃止した（計画外スロットを
  作らないため、スタック上カウンタのループに変更。長さ16以下は展開）。
  これにより単一 tape の境界が正規会計と一致する。
- 宣言と実生成の照合: 実使用スロット集合（変数・tape・scratch・
  ヘルパフレーム・shift・stab）と、生成バイトコード中の定数確定
  `WS[]`/`RS[]` 即値スロット（`scan_storage_slots()`、PushConst32 の
  ADD 形式含む）を計画範囲 `[BaseStorage, 総量)` と照合し、
  範囲外・予約スロット0への不正参照は TH073 で止める。
  `Generated.storage_plan` と `Generated.used_slots` に申告と実使用を残す。
- `maxp.maxStorage` は計画総量と厳密一致する（Keep+Append では
  `BaseStorage + new_storage`、Replace では `new_storage`）。

### TH101 / TH113 境界

仕様文面では TH101（BaseStorage 込み総量）と TH113（オフセット総量）が
重なるため、本実装では次の優先順位を採った。**この優先順位自体は
仕様ドラフトへ未反映であり、規範化が必要である（G1 不足）。**

- プログラム自体（BaseStorage=0 相当の総量）が 65535 超過 → `TH101`
- オフセット配置でのみ総量が 65535 超過 → `TH113`
- 総量 65535 ちょうどはどちらも受理する。

ソース経路では fullpath が先に Standalone 総量で TH101 を判定するため、
Modify 段の TH101 は主に直接 Program API で到達する。

### ソース経路の Dead 関数（`modify/source.py`）

到達可能な関数だけを出力・割当対象にした（従来は全関数を渡していた）。
Dead 関数のヘルパ需要も計画に入らない。直接 Program API では
`functions` 宣言自体が出力指定であるため、Dead でも出力・割当する
（この非対称は残件として明記する）。

### 変更ファイルと競合注意

- 新規: `modify/storage_plan.py`、`modify/test_storage_plan.py`、
  本報告 `reports/promotion-d03-e01.md`
- 変更: `modify/generate.py`（計画消費・照合・tape 初期化）、
  `modify/modify_proto.py`（`plan_bases()` 切り出しのみ）、
  `modify/source.py`（Dead 関数除外のみ）
- `kit/patched/fullpath.py` は本件では変更していない。
  作業中に同ファイルと仕様ドラフトへ他担当の並行変更が入っているのを
  確認したため、仕様ドラフトへの TH101/TH113 優先順位の反映は
  競合回避のため行っていない。`generate.py`/`source.py` を触る
  他担当とは競合しうる。

## 検証（`modify/test_storage_plan.py`、39/39 PASS）

| 区分 | 内容 | 結果 |
|---|---|---|
| 計画単体 | 領域順・サイズ（予約0/stab0/大域2/scratch1/shadow2/大域tape4/グリフ一時11/フレーム22、新規42・総量195・standalone43）、グリフ重ね（合計でなく最大）、フレーム干渉（兄弟共有・連鎖・ヘルパ後置）、BaseStorage=0 予約1、stab relocate 先頭確保、再帰 TH019・未定義呼出 TH073・tape 同名再宣言 TH073・tape 長 65535 TH073 | PASS |
| 代表プログラム | prep 大域2 + scratch1 + shadow2 + 大域 tape4 + グリフ一時1 + フレーム22 = 新規32、総量185。申告=実生成、使用スロット最小153・最大184、バイトコード即値スロット全て計画範囲内、`maxStorage=185` 厳密一致、チェックサム一致 | PASS |
| 実フォント両ビルド | DejaVuSans で大域/tape/フレーム経由の条件分岐により pt3 が両ビルドとも +64（26.6）。NotoSans-Regular（BaseStorage=252、総量284、`maxStorage=284`）も両ビルド受理 | PASS |
| グリフ重ね実行 | tape 長20 の初期化+合計（190）で pt3 +64（両ビルド）。2グリフの tape は同一エフェメラル基底を共有し最大22で数える | PASS |
| ソース経路 | Dead 関数（ローカル30 + 除算ヘルパ需要）は出力・割当・ヘルパのいずれにも入らず、prep 大域共有で pt3 +64（両ビルド） | PASS |
| 敵対的 | asm 生バイト列の既存スロット5への WS/RS は TH073、未宣言 tape 参照は TH073 | PASS |
| TH113 境界±1 | Keep+Append（BaseStorage=153）: 大域 tape 65381 + 大域1 で総量65535受理（書出し後 `maxStorage=65535`）、tape 65382 で TH113 | PASS |
| TH101 境界±1 | Replace（合成フォント、BaseStorage=0）: 予約1+大域1+tape 65533 で総量65535受理、tape 65534 で TH101。Keep+Append でもプログラム自体が超過すれば TH101 | PASS |

境界ケースの受理はコンパイル時判定の確認である。大容量 tape の
初期化ループは要素数ぶんの後方ジャンプを伴うため、境界付近の
プログラムが FreeType の後方ジャンプ上限内で実行できることは
確認していない（下記残件）。

## 回帰（逐次実行）

- `modify/test_storage_plan.py` 39/39（終了コード0）
- `modify/test_modify.py` 74/74、`modify/test_integration.py` 23/23、
  `modify/test_integration2.py` 39/39、`modify/test_integration3.py` 31/31、
  `modify/test_integration5.py` 75/75、`modify/test_stackpeak.py` 55/55、
  `kit/patched/test_storage_accounting.py` 24/24（いずれも終了コード0）
- `modify/test_integration4.py` は 31 PASS の後に compose ケースで
  `TH104` 例外終了（終了コード1）。失敗箇所は fullpath の診断段
  （`program_from_source` の致命診断）であり、本件の変更箇所ではない。
  ただし「Modify 回帰全体が緑」とは主張しない（G6 部分的）。

## 残る FAIL・未検証・不足（正直表示）

- **asm `WS[]` 絶対書込みの退避・復元生成は未実装**（本件範囲外）。
  定数確定の既存スロット参照は TH073 で止めるが、動的に計算された
  スロットへの書込みは `scan_storage_slots()` では検出できない。
  ソース経路では asm の WS/RS 自体が TH073 で止まるが、直接 Program
  API の生バイト列はこの限りではない。
- **`ftruncnt32` は欠落のまま**（本件範囲外）。D03 の実測ピーク裏付けは
  既存 `ftruncnt` の範囲にとどまる。
- shadow は領域確保・計上のみで、prep 終了時の保存とグリフ先頭の
  復元生成が無い。対象も asm がある場合の大域変数のみで、
  グリフから書く大域 tape や asm 無しのグローバル書込みは対象外
  （fullpath 計画と同一規則だが、仕様 §5.5.1 の保証範囲より狭い）。
- TH101/TH113 優先順位は実装解釈であり、仕様ドラフトへの反映が
  必要である。反映先は §5.2(6) と §5.7.7.2 のどちらか、または
  診断優先チェーンへの追加が考えられる。
- stab エフェメラル量が Modify（固定16 + Continuous `4*P`）と
  Standalone（基礎14 + フィールド16）で一致しない。境界付近では
  プロファイル間で受理可否が変わりうる。生成方式の統一か、
  会計値の規範化が必要である。
- 直接 Program API の Dead 関数は出力・割当対象のままである
  （ソース経路では除外済み）。API 意味論として宣言=出力指定と
  解釈しているが、仕様の Dead 除外 MUST との関係は未整理である。
- 大容量 tape 初期化ループの後方ジャンプ数が要素数に比例する。
  prep では FreeType の後方ジャンプ上限（最大300回）に当たるため、
  境界付近で受理されたプログラムが実機で初期化を完了できる保証は無い。
  fullpath 側の tz ヘルパ方式への統一が未実施である。
- fullpath 側の致命診断済みプログラムでの旧式総量表示は残る
  （E01 台帳残件。本件では fullpath を変更していない）。
- prep 内ローカル変数は大域領域へ入る（fullpath 計画と同一）。
  領域合計は変わらないが、§5.2 の (a) 大域 / (b) ローカル+scratch の
  内訳とは一致しない場合がある。
- 参照モデル範囲であり、完全な型検査・全診断・他ラスタライザの
  保証ではない。P0 台帳の分類は本件では変更していない。
