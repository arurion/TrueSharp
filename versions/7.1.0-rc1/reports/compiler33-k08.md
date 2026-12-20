# compiler33 K08（系統B）: ゲート外表層共有残余の df 39..54 帯・片側トークンなし残余を全件裁定し帯を完結

第三十一弾・系統B。未裁定層のうち第一候補だった、ゲート外表層共有
（gated shared-surface）残余（compiler32 後 主 3,118／曖昧 374）の
**df 39..54 帯の片側トークンなし残余**を選び、全件裁定して生成器
（`ga-lean/extract_semantic71.py`）へ取り込んだ。これで df 39..54 帯は
完結した（主 738 = compiler32 403 ＋ compiler33 335、曖昧 303 = 303 ＋ 0）。
確定矛盾はこのスライス内では 0。義務矛盾不在は未証明のままである。
GA／凍結／完了宣言なし。受け入れ31件には合算していない。
rc64 凍結版は触っていない（ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
を再確認済み）。ZIP 再梱包・push・統合回帰・STATUS/README 更新は
していない（統合担当）。K05 系ファイル（modify/・kit/）・仕様本文には
触っていない。

開始時点の基準: 仕様 SHA-256
`8a1cb073bb2cdc7f509b329bf84aa6448c9e7facddc935b3fd1ce4ad37e4949e`
（compiler32 終了時点と同一）、条項 527（must 326 / mustNot 182 /
may 12 / should 6 / shouldNot 1）、曖昧セグメント 70
（ambProhib 24 / ambPermit 34 / ambDuty 5 / ambShould 7）、
マーク付きセグメント内の曖昧形式 23、ゲート外表層共有カテゴリ
主 6,833／曖昧 1,100。

## スライスの定義と分母

主ペア **335**（分母はゲート外表層共有カテゴリ主 6,833）:

- live・非 mention・非 historical の `must × mustNot`。
- df 39..54 の表層辞書トークン（現行仕様では `K:グリフ`
  df 54 の1語のみ。df 54 より上の辞書トークンは `J:場合`
  df 68 のみ）を共有する。
- df 2..38 表層トークンは共有しない。
- バッククォート対象トークンは共有しない。
- thEmit 診断コードは共有しない。
- **少なくとも片側がトークンなし**（バッククォート対象なし）、
  かつ**少なくとも片側が coded**（thEmit または thMention 非空）。

曖昧ペア **0**（構造的ゼロ）: 片側トークンなしの曖昧ペアは条項側の
coded 有無を問わず曖昧 overflow チャネルに入るため、曖昧側の
df 39..54 帯は compiler32 の両側バッククォート有り部分層で既に
全件だった。df 2..38／バッククォート／thEmit を共有しない
片側トークンなしグリフ共有の曖昧ペア 173 件は全て曖昧 overflow
チャネル内にあることをテストで機械確認した（adjword 信号で
裁定済みの側）。主側でも両側 code-less かつ片側トークンなしの
ペアは overflow チャネル側であり、本スライスは coded 側のある
ものだけである。したがって曖昧リストは作らず、生成器の
`amb_pairs` は常に空である。

本スライスは compiler32 残余（主 3,118／曖昧 374）のうち
df 39..54 トークンを共有するペアとペア単位で一致することを
テストで機械検証した。帯の分割算術は主 738 = compiler32 403 ＋
本スライス 335、曖昧 303 = 303 ＋ 0。全体の分割算術は
主 6,833 = compiler23 67 ＋ compiler26 627 ＋ compiler27 552 ＋
compiler28 552 ＋ compiler29 505 ＋ compiler30 577 ＋ compiler31
432 ＋ compiler32 403 ＋ 本スライス 335 ＋ 残余 2,783、曖昧 1,100 =
95 ＋ 0 ＋ 86 ＋ 91 ＋ 67 ＋ 67 ＋ 17 ＋ 303 ＋ 0 ＋ 374。所属は
df 境界依存のままで、共有トークンが df 38→39 を跨ぐと
df 19..38 層から入り、df 54→55 を跨ぐと残余側へ移る。

選定理由と代替案の実測（compiler32 残余内）: 本スライス
主 335／曖昧 0 は既存マスク（`surfaceBand6Mask`）と行に既にある
`objTokenCount`・thEmit/thMention ゲートだけで取り込め、
グリフ帯を閉じられる。`J:場合`（df 68）共有は主 2,093／曖昧 275
で、その両側バッククォート有り部分だけでも主 508／曖昧 275
（計 783）と1弾の規模を超え、さらなる分割が要る。
eligible-df 0..1 層（共有トークンが全て eligible-df 0..1）は
主 721／曖昧 99（df 0 のみ 671／74、残り 50／25）で信号は
具体的だが、Lean の条項行は df 0..1 表層辞書を持たない
（条項・セグメントに現れる df 0..1 表層トークンは 1,981 語）ため、
列挙には辞書と行フィールドの新設という表現変更が要る。
本スライスは計 335 ペア、distinct メンバーは must 65・mustNot
23 群で、1弾で全件裁定できる規模である。eligible 層と場合帯は
独立の弾として切り分けるのが費用対効果に適う。

スライス形状: 主 must 65 条項、mustNot 23 群、条件クラス
[118, 183, 33, 1]、同行 0、同節 8。coded 側は must のみ
182／mustNot のみ 79／両側 74／どちらもなし 0。バッククォート
有り側は must のみ 229／mustNot のみ 62／両側 0／どちらもなし
44。共有帯トークンは `K:グリフ` 335 のみ、`J:場合` も共有する
ペア 31、複数共有（全共有トークン基準）51。重複セグメント
192=193、405=406=407、470=471 を含む（件数はセグメント単位）。

## 裁定結果

compiler32 の作法で全件読解・群裁定した。主 must 65 件を
8テーマ（lex_type 6 / selector 1 / scope_decl 8 /
resource_table 15 / phase_when 11 / stack_call 11 /
stab_modify 12 / diag_helper 1、条項番号範囲）に分け、
mustNot 23 群をバケット別小群に分割、全 95 小群の根拠に
全メンバー条項を明記した。テストが正確1回被覆・例外所属・
バケット分割・負例を機械検証する。

- 主 **C = 13**（同一機構の相補・協調する両側）
- 主 **D = 322**（帯トークン `K:グリフ` だけを共有する
  別行為・別対象）
- 曖昧 **なし（0）**
- **確定矛盾 = 0（このスライス内のみ）**

主 C の集中箇所: 輪郭欠陥時の診断抑制機構（11 輪郭項目の
欠落・不正・重複グリフへの幾何／資源診断の推測送出禁止と、
8 `contours` 必須、263／264 資源上限、297 空白グリフ TH069、
299 DoF 検証 TH002 の対）、unsafe フラグ継承境界（184 関数／
グリフ境界を越えた自動継承禁止と 396 stab 配置・397 stab
配置優先順位の対）、セレクタ文脈境界（186 輪郭数0グリフの
未知セレクタ連鎖素通り禁止と 268 トップレベルセレクタ TH022・
374 複合セレクタ TH032 の対）、単発の対（283 Unicode 重複
マッピング TH040 と 284 U+FFFF cmap 禁止、396 stab 単純
グリフ限定配置と 376 複合グリフ輪郭点への暗黙アクセス禁止、
263／264 命令長・maxp 会計と 486 輪郭数0グリフ命令の
不算入の対）。

緊張点として個別確認し D としたもの: 43 tape 宣言スコープは
44 とバッククォートトークン（compute/prep/tape）を共有するため
本スライス内に無く、299 DoF 義務は 86 TH068 と `J:双方`/`J:完全`、
300 TH068 優先と `J:輪郭` を共有するためスライス外。200／395
レキシカル unsafe 継承と 184、367 計算結果の観測可能性と 368
受け入れテスト誠実性、469 長さ会計の区別と 227／486 は
両側 code-less かつ片側トークンなしで overflow チャネル側。
283 Unicode 重複は 197 重複宣言と `J:同一` を共有しスライス外。
268 は mustNot 双子 267 と同一セグメントでバッククォート・
thEmit 共有。324 when 診断優先順位は 304 とバッククォート共有。
201／323 配置の相手は compiler32 スライスか共有トークンペア。
374 複合 TH032 は 376 と `J:複合`、382 とバッククォート共有。
405–407 stab Modify 規則（同一セグメント3件）は 417 stab
確保量重ねと `J:同一`/`J:生成` 共有でスライス外。297 空白
グリフ TH069 は 486 と df 2..38 トークン共有。311／312／371
Graphics State 復元と 343 シャドウ大域の復元列不変は別の
復元機構で `K:グリフ` のみ共有。37／244／347 非重複割当と
227／417、100 代表点と 447 Phantom 除外は compiler32
スライス側。415 stab 会計は 227 と `tape` 共有。278／279／282
cmap・.notdef・GlyphID は 284 とバッククォート共有。

## 生成器・Lean 取り込み

- `ga-lean/extract_semantic71.py`: `gated_band6_tokenless_surface_analysis`
  を追加し `generate()` へ配線。Lean 述語
  `gatedBand6TokenlessSurfaceConflictPair`（既存 `surfaceBand6Mask`
  と `objTokenCount`・thEmit/thMention ゲートのみ、新規マスク・
  辞書・行フィールドなし）、チャンク分割ペア表
  `gatedBand6TokenlessSurfaceCandidatePairs`（既存 `subset_block`
  機構、主のみ・live must 条項で分割。チャンク目標は既定400で
  なく150: 335件では既定だと liveMusts×liveMustNots 全フィルタが
  単一 decide になり、semantic71 の Lean コンパイルが2回
  OOM kill（27分10秒・21分39秒、exit 137）されたため。
  チャンク分割は証明形式のみを変える）、合成非空虚性定理
  `gated_band6_tokenless_surface_nonvacuous` を追加。帯判定は
  既存の `surfaceOverflowTokenMask` と `surfaceBand6Mask` の AND、
  df 2..38 非共有は `surfaceTokenMask`／`surfaceBandMask`〜
  `surfaceBand5Mask` との AND=0、片側トークンなしは
  `objTokenCount == 0` の OR、coded 側は thEmit/thMention 非空の
  OR で判定する。曖昧リストは作らない（構造的 0）。
  ヘッダと統計出力に `gatedBand6TokenlessSurface=335/0` と
  帯完結・残余を反映。取り込みはマスク／信号部分集合の定義追加
  として行ってあり、仕様最終状態で統合担当が再生成・sync できる。
- `ga-lean/test_compiler33_k08.py` 新規、**22/22 PASS**
  （スライス定義、曖昧構造的 0 と overflow チャネル所属 173 件、
  条項527・曖昧70不変、分割算術、帯分割算術、compiler32 残余
  とのペア単位一致、残余構成、形状、Lean ペア表の一致と順序、
  バケット、裁定の正確1回被覆、C/D スナップショット、ヘッダ、
  合成主対照と陰性対照（df 2..5／df 6..8／df 9..11／
  df 12..16／df 17..18／df 19..38 共有の除外、両側
  バッククォート有り・両側 code-less トークンなしの除外を
  含む）、合成曖昧構造的 0、生成器／sync `--check`）。
- 生成表を再生成し sync 済み（下記「並行編集への追随」の
  系統A仕様編集後の再生成。差分は両表とも仕様ハッシュ行のみ）:
  - semantic71: 5,160 行、SHA-256
    `7ee549b5a92072cb9d6b2ac248a2a6c0ddf516c80758a1e22eaa45411c2bc870`
  - normative71: 1,333 行、SHA-256
    `60007ba56422f22b6dfa3f02d1748bf3e7177e6c62bdf367cc0ec3364dee37e8`
    （差分は仕様ハッシュ行のみ）
  - 主 Lean: 16,857 行、SHA-256
    `346b5c91a2543108b96bf5f01d58d9eeec9f1eec9c0d95c346ab04f729bd6017`
    （ヘッダ段落・宣言スナップショット 381/571/54/43/1=1050
    更新を含む）
  - `extract_semantic71.py --check` PASS、`sync_generated_into_main.py
    --check` PASS。
- Lean コンパイル: semantic71 単体（5,160 行、SHA-256
  `7ee549b5…c870` 版）の Lean 4.22.0 `-j1` コンパイルは
  **未完了**。経緯: チャンク目標400（単一 decide）版で2回
  OOM kill（実時間27分10秒・21分39秒、exit 137。2回目は
  系統A仕様編集後の再生成版で差分は仕様ハッシュ行のみ）。
  チャンク目標150（3チャンク）へ分割した現行版で3回目を
  実施したが、約8分時点でランタイム再起動により中断され
  結果は得られていない（ログ空、プロセス消滅を確認）。
  したがって現行版のコンパイル成功は未確認であり、統合担当が
  メモリに余裕のある時点で再実施すること。主 Lean 単一
  ファイル全体コンパイルも未実施のまま。

## 並行編集（系統A）への追随

作業中に系統Aが仕様を編集した。仕様 SHA-256 は
`8a1cb073bb2cdc7f509b329bf84aa6448c9e7facddc935b3fd1ce4ad37e4949e`
から `3d62690c433b933f33ec7100edbb1a0de729aef311d3eea78097de1541dc3e6d`
へ変わった。条項数 527・曖昧セグメント 70・マーク付き
セグメント内の曖昧形式 23・帯トークンと sdf（`K:グリフ`
54、`J:場合` 68）・全チャネル／全スライス計数は不変で、
本スライスのペア集合は編集前後で機械的に同一（新規0／
消滅0、順序含む）であることを確認した。したがって追随裁定は
不要だった。生成表（semantic71・normative71）を再生成し sync
し直した（差分は両表とも仕様ハッシュ行のみ）。期待の緩和は
していない。仕様本文は本系統では編集していない。統合担当は
最終時点で仕様ハッシュとペア集合を再確認し、仕様最終状態で
最終再生成・sync を行うこと。

## 残る未裁定層

- ゲート外表層共有残余 主 **2,783** / 曖昧 **374**。正確には
  df 2..54 辞書トークンを共有しないペア。共有トークンの
  eligible-df 構成: 主は全 df>54 が 1,939、df>54 と
  eligible-df 0..1 の混在 123、全 eligible-df 0..1 が 721。
  曖昧は 272 / 3 / 99。eligible df は code-less 条項のみで
  数え、df0 トークンは coded 条項にのみ現れる。この構成は
  テストで固定した。残余内訳として、グリフ共有 主 0／曖昧 0
  （帯完結）、`J:場合` 共有 主 2,062／曖昧 275（両側
  バッククォート有り部分は主 508／曖昧 275）、eligible-df 0..1
  層 主 721／曖昧 99（df 0 のみ 671／74、残り 50／25。Lean
  列挙には df 0..1 表層辞書 1,981 語と行フィールドの新設が
  要る）。次候補は eligible-df 0..1 層の表現変更を伴う
  取り込みか、`J:場合` 帯の分割（両側バッククォート有り
  783 件のさらなる分割を含む）の費用対効果見極め。
- 共有なし同一節 主 1,726 / 曖昧 391。
- 共有なし異節 主 46,086 / 曖昧 12,741（現行仕様実測）。
- thEmit 共有主 28（カテゴリとして）。
- 素のマーカーなし義務。
- マーク付きセグメント内の曖昧形式 23。
- may/should ペアリング。
- compiler22 同行スライスの Lean 列挙は未実施。
- compiler23／26／27／28／29／30／31／32／33 スライスは
  df 境界依存のまま。
- Lean 主単一ファイル全体コンパイル未実施。
- 義務矛盾不在は未証明。

## テスト結果（K08 系のみ。統合回帰は未実施）

全て緑（逐次実行）: round6 18/18、round7 22/22、round9 18/18、
round10 29/29、round11 27/27、round12 19/19、compiler12〜17
各 12/12、compiler18 11/11、compiler19 10/10、compiler20
11/11、compiler21 17/17、compiler22 14/14、compiler23 12/12、
compiler24 13/13、compiler26 15/15、compiler27 20/20、
compiler28 22/22、compiler29 24/24、compiler30 26/26、
compiler31 28/28、compiler32 30/30、compiler33 22/22、
lean_split PASS、round5 20/20。
（既存テストのピン追随は実測値への追随のみ: ヘッダ残余
3118/374→2783/374、compiler26／27 の lean_head 窓
16000→20000（ヘッダ伸長）、lean_split の行数・SHA・宣言数・
private 数・globals 数・スケルトン数、round5 の宣言
スナップショット。期待の緩和ではない。）

## 変更ファイル

- `ga-lean/extract_semantic71.py`（生成器取り込み）
- `ga-lean/test_compiler33_k08.py`（新規）
- `ga-lean/truesharp-7.1.0-rc1-semantic71-draft.lean`（再生成）
- `ga-lean/truesharp-7.1.0-rc1-normative71-draft.lean`（再生成、
  差分は仕様ハッシュ行のみ）
- `ga-lean/truesharp-7.1.0-rc1-lean4-all-draft.lean`（sync＋
  ヘッダ段落・宣言スナップショット更新）
- 既存テストのピン追随: `test_compiler23_k08.py`、
  `test_compiler24_k08.py`、`test_compiler26_k08.py`、
  `test_compiler27_k08.py`、`test_compiler28_k08.py`、
  `test_compiler29_k08.py`、`test_compiler30_k08.py`、
  `test_compiler31_k08.py`、`test_compiler32_k08.py`
  （ヘッダ残余 3118/374→2783/374。compiler32 の歴史的算術・
  残余計算は不変）、`test_compiler10_lean_split.py`
  （行数・SHA・宣言数・private 数・globals 数・スケルトン数）、
  `test_k08_round5_lean_spec.py`（宣言スナップショット）
- 本報告 `reports/compiler33-k08.md`
