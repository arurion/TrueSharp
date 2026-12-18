# TrueSharp rc64 残FAIL group1（D05・D06・E11・E15）

- 日付: 2026-12-18（作業場 `~/workspace/projects/truesharp/rc64-revision/`）
- 原本 `~/workspace/projects/truesharp/rc64-pre6/` は未変更。外部出力なし。
- GA・凍結・完了の宣言ではない。台帳 `reports/p0-final-ledger.md` は編集していない（統合は親）。
- 新規テスト `kit/patched/test_fail11_group1.py`: **132/132 PASS**（D05 15件、D06 27件、E11 42件、E15 48件。分母は本テスト内の主張ケース数で、acceptance 31件へは算入しない）。残FAIL 6件はテスト末尾に分母外で明示表示する。
- 観測は原則として単一入口 `compile_source()` 経由。値の判別は FreeType 両ビルド（`ftrun` / `ftrun2121`）の輪郭座標、ヘルパピークは `ftruncnt` maxtop、仕様文面はドラフト本文照合。

## 結論（推奨分類）

| ID | 推奨 | 根拠の要約 |
|---|---|---|
| D05 | **閉** | 停止性非保証・静的診断・VM上限の三区別を単一入口＋実機で確認（下記）。他ラスタライザ同一挙動は K09 次版送りでゲート外 |
| D06 | **閉** | ガードを共有ヘルパ内1か所へ移設し、生成長・ピーク正規値を実測へ同期。呼出側ガード列の不在と動的ゼロ除算=0を実機確認 |
| E11 | **閉** | 単位型/bool内部値域表の境界・定数TH049・cast飽和・bool正規化を実機確認。実行時算術オーバーフローは §7.2(7) 未定義であり、値の主張をしないこと自体が仕様適合 |
| E15 | **FAIL据え置き** | クランプ生成・TH025・ゼロ初期化境界は確認・修正済みだが、Modify大tapeゼロ初期化、兄弟compute同名tapeの非共有割当、unsafe内クランプ省略、tz会計に規範範囲内の残件が残る（下記） |

## D05（停止性非保証／静的診断／VM上限の区別）

仕様 §7.2(2) の文面（停止性を保証せずコンパイラに判定を要求しない、静的資源超過はコンパイル時診断、実行時依存ループはラスタライザ上限で止まり得て通常完了として扱わない）を照合した上で、実装挙動を分けて確認した。

- `while (true)` および実行時値依存ループ（`i < ppem * 100000`）は単一入口で診断なしに受理される（停止性判定をしていない）。
- 有限ループは完了し、ループ後値が座標で観測できる。
- グリフ内無限ループは FreeType 両ビルドとも pedantic（`8088`）で `err=139`、既定モード（`8008`）では `err=0` だが輪郭が完了形と異なる（内側辺x=450、完了形514）＝サイレント打ち切りであり正常完了ではないことを判別した。
- `prep` 内無限ループは両モード・両ビルドとも `err=139`。
- 静的資源超過は実行時上限とは別にコンパイル時診断: 呼出深度33で TH112、Storage総量超過で TH101、ピーク257で TH102、生成長超過で TH111。再帰は TH019 で静的に禁止されることとも区別した。
- 残件: FreeType 以外のラスタライザと総命令数上限の厳密式そのものは未検証（他ラスタライザは K09 次版送り）。

## D06（ゼロ除算ガード共有ヘルパ1か所・生成長/ピーク正規値）

### 発見した不足と修正

現状は仕様 §5.5.7 と逆で、ガードが**呼出側**（`tsc.py` の二項演算、`fullpath.py` の `_binop_tail`、`modify/generate.py` の複合代入 tail）にあり、共有ヘルパ `signed_tdiv` / `signed_mod` 本体にはゼロ除算ガードが無かった（直接呼ぶと `tdiv_pos(u, 0)` へ落ちる）。次を最小修正した。

- `kit/patched/vthelpers.py`: 両ヘルパの最外側に `B == 0 → res = 0` ガードを1か所ずつ追加。
- `kit/patched/tsc.py`、`kit/patched/fullpath.py`（`_binop_tail`）、`modify/generate.py`（複合代入 tail）: 呼出側ガード列 `DUP; IF; CALL; ELSE; POP; POP; 0; EIF` を除去し、`PUSH fid; CALL` のみにした。
- これによりヘルパ実長が各 +14 B 変わるため、正規値を実測へ同期した: `signed_tdiv` 381→**395 B**、`signed_mod` 376→**390 B**、全ヘルパ合計 19,783→**19,811 B**、幅調整のスロット参照数 51→**53**（両ヘルパ）。同期先は仕様ドラフト §5.2 表・§7.3.5 合計・幅調整脚注、GAドラフト合計、`kit/patched/helper_size_audit.py`（B=0 入力も追加）、`kit/patched/a01_a05_layout.py`、`kit/patched/a01_blind2.py` の `HELPER_SIZE`、`kit/patched/test_a05_e06_boundary.py` の `CANON`。
- ピーク正規値は不変: `peak_internal` 6/7、`opRelPeak(/)=4`、`opRelPeak(%)=5`。単一入口の `resource['peak']` は除算のみで6、剰余のみで7。`ftruncnt` 実測 maxtop は B=0 入力を含め signed_tdiv 最大6、signed_mod 最大6（上限7以内）、全て `err=0`。

### テスト証拠

- 定数ゼロ除数（`100 / 0`、`100 % 0`、`100 / (1 - 1)`、短絡内 `false && (1 / 0 == 0)`）は TH106 で、実行時ガードへ委ねない。
- 動的ゼロ除数（`ppem - 16`）では `/`・`%`・複合代入・tape複合代入とも結果0を両ビルド座標で判別。
- ゼロ方向丸め、剰余符号、LO/LO=1、100/LO=0、100%LO=100、LO/-1 飽和 HI、LO%-1=0 を実機確認。
- 生成グリフ列に呼出側ガード列が無く、両 fid への裸 `CALL` があること、ヘルパ本体の最外側が B==0 ガードであることを構造照合。
- 正規生成長: 除算+剰余プログラムの `fpgm` 長 3384 B = `tdiv_pos` 2599 + 395 + 390 で、`resource['fpgm_len']` と一致。
- 残件: `unsafe` 内でもガードは保持される（省略していない）。§7.2(3) の未定義動作範囲内であり生成長・ピーク正規値は変わらないが、正規の unsafe 列そのものとは一致しない。

## E11（単位型/bool内部値域・実行時オーバーフロー）

仕様 §3.5.1 末尾の内部値域表（int/funits/frames は符号付き32ビット、px は26.6生値で表面値 -33554432.0〜33554431.984375 px、bool は0/1のみ）を照合し、次を確認した。コード修正は不要だった。

- リテラル境界: int/funits/frames の最大・最小受理と最大+1の TH049、px 最大・最小受理と 33554432.0.px の TH049。
- 定数畳み込みオーバーフローは型を問わず TH049（加算・乗算・単項マイナス・左シフト）、シフト量範囲外は TH061、LO/-1 定数除算は TH106、LO%-1 は0に畳まれる。
- bool/単位型の型規則: bool算術 TH104、bool順序比較・bool対int比較 TH023、単位混在・単位同士乗算・不正cast TH104、不正単項 TH024。
- bool内部値の正規化を実機判別: `cast<bool>`（負数→1、0→0）、比較・論理演算、`tape<bool>` 格納/読戻しが全て0/1。
- 動的 cast 出力オーバーフローは飽和する: `cast<px>(int)` の上下飽和、`cast<px>(funits)`（ppem64で HI funits→px最大値）、`cast<funits>(px最大値)`→HI funits。`cast<int>(px)` のゼロ方向丸めも確認。
- 動的算術オーバーフロー（`ppem + HI`、単位型版）はコンパイル時診断されず受理される。結果は §7.2(7) 未定義動作のため、テストでは値を主張しない（飽和でもラップでもないことの区別が要点）。32-bit `FT_Long` のラップ挙動は未検証として残す。

## E15（tape診断/添字クランプ/ゼロ初期化境界）

### 発見した不足と修正

1. **定数添字 TH025 の穴**: 読取りは単独リテラル（`t[4]`、`t[-1]`）しか判定しておらず、`t[2 + 2]`、`t[(4)]`、`t[t.length]`、`t[Tokens.I]`（定数4）は受理されていた。書込み・複合代入（`t[4] = 1`、`t[4] &= 1`）は定数範囲も添字型（`t[true] = 1`）も未判定だった。添字内の定数畳み込みエラー（`t[1 / 0]` の TH106、`t[HI + 1]` の TH049）も読取り側で漏れていた。
   - `kit/patched/fullpath.py` に `_tape_index_const()` を追加し、ConstExpr 形式（リテラル、Tokens.const、`ident.length`、定数演算、非ppem cast。`val` 変数は仕様どおり動的扱い）で定数添字を評価して TH025 を判定。読取り側の畳み込みエラー送出と、書込み・複合代入側の添字型 TH104＋TH025 を追加（複合代入演算子は `&=` 等全種へ拡大）。
2. **tz ヘルパの過剰生成**: tape長17でも `tz_0..tz_11` 全段（226 B）を生成していた。仕様 §3.3 は必要段のみ（`k = floor(log2(N/16))`）。
   - `kit/patched/tsc.py` の `tz_fpgm(kmax=11)` を段数指定可能にし、`fullpath.py` は最大 tape の k までだけ生成するよう変更。N=17→116 B、N=32/33→126 B、N=65534→226 B。

### テスト証拠

- 宣言診断: 長さ0/65535 TH031、動的長さ TH044、単位型長さ TH104、要素型 void TH051・入れ子 tape TH103、fn内/if内宣言 TH045、`.length` 代入 TH008。
- 添字診断: 上記修正分を含む読/書/複合の TH025・TH104・TH106・TH049、動的添字と `val` 添字の受理、`.length` 値の実機確認。
- クランプ: 動的添字の読取り上下飽和、書込み上下飽和（隣接 tape 不変）、複合代入クランプを両ビルド座標で判別。生成列に正規クランプ列 `PUSHB 0; MAX; PushConst32(N-1); MIN` が読/書の2か所あることを照合。
- ゼロ初期化境界: N=1/16 はインライン（fpgm 0 B）、N=17/32/33/65534 は tz 段数どおりの fpgm 長。兄弟 compute 再入場で0を読むこと、prep tape の初期値0と宣言後書込みの可視性を実機確認。Storage 境界（65534受理・総量65535、+1で TH101）も確認。

### 残FAIL（FAIL据え置きの理由）

- Modify Profile の大 tape ゼロ初期化は `modify/generate.py` の後方ジャンプ・ループであり、`tz_0..tz_k` 階層ではない。大 N ではラスタライザ後方ジャンプ上限に当たり得る。
- 兄弟 compute の同名 tape はスロット再利用であり、§3.3 の非共有割当（tapeLen 合算）と Storage/TH101 会計が一致しない（例: 40000×2 は TH101 でなく TH111 になる）。
- `unsafe` 内のクランプ省略は未実装で安全側クランプを保持する（未定義動作範囲内だが正規列・ピーク会計と不一致）。
- tz ヘルパが `resource` の helpers/depth/function_count 会計から漏れている（深度寄与は最大12で単独では TH112 に届かないが、報告値は不完全）。

## 変更ファイル

- 新規: `kit/patched/test_fail11_group1.py`（132件）、本報告 `reports/fail11-group1.md`
- 実装: `kit/patched/vthelpers.py`（ガード内蔵）、`kit/patched/tsc.py`（呼出側ガード除去、`tz_fpgm(kmax)`）、`kit/patched/fullpath.py`（`_binop_tail` ガード除去、`_tape_index_const`＋TH025/TH104、tz必要段生成）、`modify/generate.py`（複合代入 tail ガード除去）
- 正規値同期: `spec/truesharp-spec-7.0.0-rc64-draft.md`、`ga-lean/GA-readiness-report-rc64-draft.md`、`kit/patched/helper_size_audit.py`、`kit/patched/a01_a05_layout.py`、`kit/patched/a01_blind2.py`、`kit/patched/test_a05_e06_boundary.py`

## 回帰

- `test_fail11_group1.py` 132/132 PASS（exit 0、残FAIL 6件は分母外表示）
- `helper_size_audit.py` 12行 FAIL 0（合計 19811 = 仕様値）、`test_a05_e06_boundary.py` 100/100、`test_i06_i07_single_entry.py` 7/7、`test_promotion_near6.py` 27/27、`test_e03_guard.py` 0 failures、`test_d03_e03_shadow.py` 0 failures、`test_tsc_arg_order.py` PASS、stage2 T03/T04 PASS
- Modify: `test_modify.py` 74/74、`test_stackpeak.py` 55/55、`test_storage_plan.py` 39/39
- `test_fullpath.py` は 37/39（geo-composite / geo-composite-alias が TH028 対 TH032 期待）。当方変更（除算ガード・tape添字・tz段数）とは無関係の複合グリフ診断であり、並行作業側の状態とみられるため当方では触っていない。統合時に親で再確認を推奨する。
- acceptance 31件ハーネス自体は未実行（見出しへ算入しない。代表 T03/T04 のみ単体確認）。
