# K06残り round2: select=All総命令数上限とContinuous Storage算定（7.1.0-rc1）

日付: 2026-12-18
所有範囲: `kit/patched/fullpath.py` の stab 関連と新規テスト
`kit/patched/test_k06_round2.py` のみ。spec は編集せず提案を本書に記す。
`modify/` は編集していない。rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
は不変を確認した。GA・完了・凍結の宣言はしていない。K06完了とも
主張しない（残FAILは末尾）。

## 判断の要約

1. **select=All の実行命令数は意味論上 O(P) で、O(1)化はできない。**
   全頂点が毎回2個の乱数消費と2軸変位を要する以上、生成コード量と
   Storage は O(1) でも実行命令数は頂点数に比例する。よって上限は
   「規範的診断化」で扱う: stab断片単独の推定実行命令数が FreeType
   総命令数上限 1,000,000 を超える場合に **TH238（警告）** を出す。
   致命診断（TH114等）にはしない。理由は後述。
2. ただし現行生成には上限を不必要に早く踏む欠陥があった（boolean
   演算への bitop ヘルパ呼出）。これを直し、仕様5.6.2(3)の実測完走
   境界まで回復した。
3. **Continuous Storage算定は一律20スロットへ O(1)化した。**
   生成は並行RNGで20変数しか使わず、旧 `max(20, 16+4P)` は
   ダミー名による水増しだった。現行spec文面（5.6.2(8) MUST）とは
   意図的に乖離する。spec改訂提案を後述する。

## 発見: boolean演算がbitopヘルパを呼んでいた

`_stab_fragment` の `disp_assign` の巨大振幅ガードが
`B('|', 比較, 比較)`、例外区間判定 `exc_cond` が `B('&', 比較, 比較)`
であり、0/1の論理演算に31段アンロールの `bitop` 共有ヘルパ
（実行約1,900命令）を頂点・軸・フィールドごとに呼んでいた。
論理 `or`/`and` へ置換した（意味論不変、モデル照合は新規テスト）。

実測（`ftruncnt` INSCNT、矩形分割輪郭＋AlignToGrid込み、
`default = 0.5.px`、pedantic。Pは4の倍数のみ測定）:

| 条件 | 修正前 | 修正後 |
|---|---|---|
| Discrete k=10 傾き | 約11,092命令/点（P84=935,574完走、P100でerr=139） | 約7,228命令/点（P136=988,538完走、P140でerr=139） |
| Continuous k=10 r=0 | 約22,012命令/点（P36完走、P52でerr=139） | P68=999,068完走 |
| Continuous k=10 r=5 | 未測定（r=0より重い） | P52=962,928完走、P56でerr=139 |
| Continuous k=10^9+7 r≈k/2 | 未測定 | P16=816,837完走、P20でerr=139 |

修正後の境界は仕様5.6.2(3)の実測値（Discrete 138、Continuous
r=5で54、r=0で68、k=10^9+7で19）と整合する。つまり仕様の実測値は
bitop浪費のない生成を前提としており、fullpath側がそれより早く
打ち切られていた。なお上限到達時のINSCNTは `count=1000001` で、
上限はちょうど1,000,000命令であることを確認した。

## TH238: 上限の規範的診断化

### なぜ警告か（致命にしない理由）

- 1M上限は OpenType 規格の上限ではなく FreeType 実装上限であり、
  仕様7.2(2)も実行時停止として扱う。他ラスタライザでは完走し得る。
- 現行仕様は多頂点に RandomSinglePoint を「推奨」するのみで、
  select=All の部分変位（FT_LOAD_DEFAULTでの途中打ち切り）は
  受理済み挙動である。致命化は破壊的変更になる。
- 総実行命令数は stab 以外のグリフコード（compute のループ等、
  静的に確定しないものを含む）にも依存するため、stab単独の推定で
  致命判定すると「完走し得るプログラムの誤拒否」と「stab以外で
  超過するプログラムの見逃し」が両方残る。警告なら前者は許容でき、
  後者は残FAILとして明示できる。
- TH238 は仕様7.1で予約済み未登録の警告コードであり、7.1で登録
  するのが自然な置き場である（rc64では送出禁止だった）。

### 推定式（`fullpath.stab_all_estimate`）

ホスト時刻 t についての最悪ケース（Continuous k≥2 では r_t≈k/2、
両 lerp32 重みが大きい場合）で、stab断片単独の実行命令数を推定し、
1,000,000 超過で TH238 をグリフごとに1件出す。係数は上記INSCNT
実測への当てはめ（傾き誤差は数%以内、厳密値ではない）:

- 軸・フィールドあたり advance+変位: 通常振幅 3,650命令
  （schrage＋signed_mod(u-1,|amp|+1)＋signed_mod(u,2)）、
  振幅0（法1の高速パス）または巨大振幅（剰余省略）2,450命令。
- lerp32（軸あたり、Continuous k≥2）:
  `700 + 300*bitlen(k) + 1600*max(0, bitlen(k)-25)`。
  bitlen>25 の項は mod_mul_div の半減が tdiv_pos の DIV 高速パス
  （u≤33,554,431）から外れる分。k=2〜10^9+7 の実測傾きで検証した。
- 基礎分: フィールドあたり 5,600命令（seedのbitop、s/r除算、宣言）。
- 例外区間: 選択比較として20命令/区間/点。区間内の点は例外振幅・
  軸マスクに応じた軸コスト差を加減する。
- Discrete（および Continuous k=1）は1フィールド、Continuous
  k≥2 は2フィールド＋軸あたり lerp32。

境界での対応（新規テストで両FreeTypeビルド照合済み）:
Discrete P136無警告・err=0／P140 TH238・err=139、Continuous k=10
P52無警告・r=5でerr=0／P56 TH238・err=139、k=10^9+7 P16無警告・
err=0／P20 TH238・err=139、RandomSinglePoint P200無警告、
振幅0 Discrete P200無警告／P212 TH238。警告時も `ok=True` で
フォントは生成される。致命診断がある場合は生成自体を行わないため
TH238は出ない。

限界（明示する）: 推定は stab断片単独であり、同一グリフの
align/when/compute/IUP は上乗せされる。無警告は完走保証ではない。
逆に推定の数%の誤差により、境界付近では完走するプログラムに
警告が出る／打ち切られるプログラムに警告が出ないことがあり得る。
診断位置は pos=0（生成段で stab 位置を引き回していない。TH203と
同じ扱い）。

## Continuous Storage算定のO(1)化

`_plan_base` の stab確保量を stepping/select によらず一律20とした。
生成が使うのは20個の名前付き変数ちょうどであり、旧算定の超過分は
生成が参照しないダミー名 `__stab_field#i` で計画されていた。
この水増しはグリフ共有エフェメラル領域とフレーム配置を 4P だけ
ずらし、TH101判定にも入っていた。実測: Continuous の総Storageは
P=20/52/200 でいずれも60（Discreteは39）、`stab_slots={'A': 20}`、
`storage_match=True`。

副作用として、Continuous stab を持つフォントの Storage レイアウト
（maxStorage、後続領域のスロット番号）が変わる。asm の絶対スロット
参照や、旧ダミー領域への WS[] の TH116 分類（旧: stabスクラッチ
として禁止 → 新: 配置次第でフレーム等の分類）も変わり得る。
7.1未凍結ドラフト内での変更として提案するが、互換性影響は
spec改訂時に明記すべきである。

## spec改訂提案（spec未編集）

1. **5.6.2(3)**: 実測境界の注記に加え、TH238 の発火条件を規範化する。
   「コンパイラは、select=All の stab断片単独の推定実行命令数
   （上記推定式を係数表として固定）が 1,000,000 を超える場合、
   警告 TH238 を送出しなければならない。推定はホスト時刻最悪
   ケースとし、stab以外のコードは含まない。無警告は完走を保証
   しない」旨。係数を仕様に固定するか、実装定義の推定として
   発火条件だけを規範化するかは要判断（前者は診断の決定論性を
   保つが、生成最適化のたびに係数改訂が要る）。
2. **5.6.2(8)**: 確保量を「stepping/selectによらず20スロット」へ
   書き換える。ただし Modify Profile の現行生成は Continuous
   select=All でフィールドテープ 4P を実際に使うため、Modify側は
   算定だけでは変えられず、並行RNG生成への置換が前提になる
   （下記残FAIL）。両プロファイルで確保量を揃える現行文面を
   維持するなら、Modify生成の置換と同時改訂が必須。
3. **7.1**: TH238 を警告として登録（名称案
   `StabAllInstructionCapRisk`）、警告フェーズ表へ追加、
   「TH238は予約・未登録」の記述を更新。あわせて
   `kit/patched/refparser.py` の CODE_PHASE 警告リストへ TH238 を
   追加する（現行fullpathは phase='warning' を明示して回避して
   いる。refparserは所有外のため未編集）。
4. 既存テストの期待値更新（所有外のため未編集、下記FAIL）:
   `test_storage_accounting.py` stab-vars-counted（32→20）、
   `test_d03_e03_shadow.py` fp-stab-continuous-accounting-p4/p8、
   `test_unintegrated.py` stab-all-storage-canonical。
   `kit/patched/a01_blind2.py` の同等算定も要追随。

## テスト・回帰

新規 `kit/patched/test_k06_round2.py`: **36/36 PASS**
（推定式単体、Storage平坦性、TH238境界、グリフごと発火、致命時の
抑制、両FreeTypeビルドでの err=0/139 対応とINSCNT推定近接5%以内、
select=All意味論の参照モデル照合 t≠0・例外別名込み）。

関連回帰（逐次実行）:

- 緑: test_k06_stab 64/64、test_k06_when 71/71、test_fullpath 39/39、
  test_fullpath2 50/50、test_fullpath3 43/43、test_refparser 133/133、
  test_e15_residual 31/31、test_fail7_e16 132/132、
  modify/test_k06_modify 56/56、modify/test_k06_when_modify 32/32、
  modify/test_storage_plan 39/39。
- **FAIL（想定内・所有外テストの旧算定期待値）**:
  test_storage_accounting 23/24（stab-vars-counted）、
  test_unintegrated 1件（stab-all-storage-canonical、60 vs 60で
  平坦化そのものが不一致理由）、test_d03_e03_shadow 2件
  （fp-stab-continuous-accounting-p4/p8）。いずれも新算定20への
  期待値更新で解消する性質のもので、生成・Storage照合自体は
  `storage_match=True` のままである。所有範囲外のため未修正であり、
  FAILとして残す。

## 残FAIL・未完

- select=All の上限超過時の完走自体は依然できない（UNINTEGRATEDに
  FAIL表示のまま。TH238は警告であり完走させるものではない）。
- Modify Profile は未追随: `modify/storage_plan.py` の確保量は
  `max(20, 16+4P)` のまま、Continuous select=All 生成はフィールド
  テープ 4P 実使用・頂点ごと展開（コード量O(P)）のまま、直接
  Program API では TH238 も出ない。ソース経路では fullpath の
  TH238 が伝播するが、推定はStandalone正規生成基準でありModify
  生成の実コストとは一致しない。所有外のため未実施。
- 推定式は実測当てはめで、境界付近の誤警告・見逃しがあり得る。
  stab以外のグリフコード分は数えていない。
- TH238 の診断位置は pos=0 で、stabブロック位置を指さない。
- refparser CODE_PHASE への TH238 登録は未実施（fullpath側で
  phase明示により回避中）。
- v40インタプリタ、ppem変更時のstab座標は未検証（従来どおり）。
- 既存UNINTEGRATED 3件はFAIL表示のまま。

K06は本ラウンドで「上限の規範的診断化＋Storage算定O(1)化」を
実装したが、完了とは主張しない。
