# compiler26 K08（系統B）: ゲート外表層共有の df 2..5 層を全件裁定

第二十四弾・系統B。未裁定層のうち費用対効果の高い次スライスとして、
ゲート外表層共有（gated shared-surface）残余の **df 2..5 層**を選び、
全件裁定して生成器（`ga-lean/extract_semantic71.py`）へ取り込んだ。
確定矛盾はこのスライス内では 0。義務矛盾不在は未証明のままである。
GA／凍結／完了宣言なし。受け入れ31件には合算していない。
rc64 凍結版は触っていない（ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
を再確認済み）。ZIP 再梱包・push・統合回帰はしていない（統合担当）。

## スライスの定義と分母

主ペア **627**（分母はゲート外表層共有カテゴリ主 6,833）:

- live・非 mention・非 historical の `must × mustNot`。
- df 2..5 の表層辞書トークンを少なくとも1つ共有する。
- バッククォート対象トークンは共有しない。
- thEmit 診断コードは共有しない。
- 少なくとも片側が coded（`thEmit` または `thMention` が非空）。

曖昧ペア **0**: 反対モダリティの曖昧セグメント×条項で df 2..5
表層トークンを共有し、バッククォート／thEmit を共有せず、既存の
曖昧チャネルにも compiler23 曖昧ゲートスライスにも含まれないもの。
空であることは構成による（トークンなし側は weak-surface チャネル、
両側バッククォートは compiler23 曖昧スライスへ入る。条項側の coded
有無はどちらの曖昧経路もゲートしない）。ハードコードではなく
生成器が実測して 0 を出す。

選定理由: df 2..5 は表層辞書の「特異」層であり、このスライス完了で
df 2..5 共有の全宇宙が分割される。主側でバッククォート／thEmit を
共有せず df 2..5 表層トークンを共有するペアは、surface チャネル 292
＋ compiler23 スライス 67 ＋ 本スライス 627 にペア単位で機械的に
分割されることをテストで検証した。ただし所属は df 境界依存のままで、
共有トークンが df 5→6 を跨ぐとペアは残余側へ移る。

代替案の実測: thEmit 共有主 28（大半は既裁定）、共有なし同一節
1,726/391（共有トークン信号なし）、df>5 の信号部分集合 約630/200
（汎用トークン中心で残余が汚くなる）。

スライス形状: must 195 条項、mustNot 122 群、条件クラス
[182, 327, 103, 15]、同行 10、同節 58。coded 側は must のみ 310 /
mustNot のみ 183 / 両側 134。バッククォート有無 (must,mustNot) は
(T,F)=235, (T,T)=226, (F,F)=96, (F,T)=70。共有 df 2..5 トークンは
145 種（最多 `J:直接` 38、`N:16` 27、`K:エラー` 24）、複数共有 52。

## 裁定結果

compiler24 の作法で全件読解・群裁定した。must 195 件を8テーマ
（lex_type 28 / selector 18 / scope_decl 22 / resource_table 38 /
phase_when 24 / stack_call 30 / stab_modify 24 / diag_helper 11）に
分け、mustNot 122 群をバケット別小群に分割、全 288 小群の根拠に
全メンバー条項を明記した。テストが正確1回被覆・例外所属・バケット
分割・負例を機械検証する。

- **C = 60**（同一機構の相補・協調する両側）
- **D = 567**（表層トークンだけを共有する別行為・別対象）
- **確定矛盾 = 0（このスライス内のみ）**

C の集中箇所: selector の同点／被覆境界、正準リソース境界、
dead-function スコープ、型／比較表、単発の対（49×50、71×72、
120×95、151×11、307×130、354×173、338×339、370×344、39×267、
201×372、412×413、237/238×417、198×422/423、464/465×463、
297×486、501 に対する致命的エラー送出など）。

緊張点として個別確認し D としたもの: 456 の明示 opt-in 自動除去は
429 の署名付き DSIG 保持／無言除去を許可しない。215 の幾何 ExprStmt
呼出はトークン／メトリクス／カーニングや複合グリフ内の幾何を許可
しない。86 の制約上書禁止はどのメンバー義務も要求しない（157×86 は
TH068 共有で th_emit 側）。272 のゼロ幅 TH201 例外は43メンバー義務の
どれも要求しない。424 の tz ゼロ初期化は 0 後方ジャンプ helper 義務で
代替されない。229 の判定不変性は正準ピーク会計義務で変動を許可
されない。

## 生成器・Lean 取り込み

- `ga-lean/extract_semantic71.py`: `gated_coded_surface_analysis` を
  追加し `generate()` へ配線。曖昧被覆集合は既存曖昧チャネル ∪
  compiler23 曖昧ゲートペア。Lean 述語 `gatedCodedSurfaceConflictPair`、
  チャンク分割ペア表 `gatedCodedSurfaceCandidatePairs`（既存
  `subset_block` 機構、live must 条項で分割）、合成非空虚性定理
  `gated_coded_surface_nonvacuous` を追加。ヘッダと統計出力に
  `gatedCodedSurface=627/0` と残余を反映。
- `ga-lean/test_compiler26_k08.py` 新規、**15/15 PASS**（スライス定義、
  分割算術、df 2..5 層分割、残余構成、形状、Lean ペア表の一致と順序、
  バケット、裁定の正確1回被覆、C/D スナップショット、ヘッダ、合成
  主／曖昧対照、負例、生成器／sync `--check`）。
- 生成表を再生成し sync 済み:
  - semantic71: 2,242 行、SHA-256
    `d905e2f2429bd6d264ee1817ab81aec6e6b94402392d52a121a251ac18f4a8ee`
  - normative71: 1,333 行、SHA-256
    `3e6b8a8b8a8f8ba6dbca4eadf1dd86f9804988283d1a0426775caf74c31ac9f8`
  - 主 Lean: 13,875 行、SHA-256
    `ae413c21a41b3583990073f1bc412936aedf9727295ccfb4c04e141da0948b6b`
  - `extract_semantic71.py --check` PASS、`sync_generated_into_main.py
    --check` PASS。
- **Lean コンパイルは実施していない**（semantic71 単体でも過去実績で
  競合下約24分30秒。主 Lean 単一ファイル全体コンパイルは未実施のまま）。

## 並行編集（系統A）への追随

作業中に系統Aが仕様を編集した。仕様 SHA-256 は
`a80601521c78782452538b043b2061454ad568872a52e5cd11bd25aade3c9e04`
から `484e24501661ff0a13fca927d2dc2ae1a7bcebda6a68d122ce40ae63397aae1f`
へ変わった（K05 WS[] may-write 証明スコープ周りの曖昧セグメント
61/62 文面変更とみられる）。仕様本文は本系統では編集していない。

- 条項数は不変: 527（must 326 / mustNot 182 / may 12 / should 6 /
  shouldNot 1）、曖昧セグメント 70（ambProhib 24 / ambPermit 34 /
  ambDuty 5 / ambShould 7）、マーク付きセグメント内の曖昧形式 23。
- 本スライス主 627 はペア集合・メンバーとも不変。裁定はそのまま有効。
- 曖昧側の移動: weak-surface 217→212、rare 18→19、compiler23
  曖昧ゲート 89→95、曖昧チャネル合計 1,829→1,825、ゲート外表層
  カテゴリ 1,094→1,100、共有なし異節 曖昧 12,743→12,741。
  ゲート残余曖昧は 1,100−95−0=1,005 で不変。
- 移動ペアの裁定: weak-surface から compiler23 曖昧ゲートへ移った
  (62,49) (62,54) (62,356) (62,391) (62,524) は従来 D のまま。
  新規 (61,73)（共有 `J:動的`）は D（may-write 追跡と動的テープ
  添字 TH044 禁止は別行為）。rare 新規 (62,260)（共有 GFV/GPV）は
  D（型証明不能 WS[] 断片と `P_asm` 定義）。
- 既存テストのピンは実測へ追随させ、移動を黙って吸収せず注記した
  （round9/10/11/12、compiler21/22/23/24、lean_split、round5。
  ヘッダ窓の拡大、宣言スナップショット 321/527/54/43/1=946、
  候補コード17件（compiler25 DSIG の TH070 追加）を含む）。

## 残る未裁定層

- ゲート外表層共有残余 主 **6,139** / 曖昧 **1,005**。正確には
  df 2..5 辞書トークンを共有しないペア（「df>5 のみ」ではない）。
  共有トークンの eligible-df 構成: 主は全 df>5 が 5,169、df>5 と
  eligible-df 0..1 の混在 249、全 eligible-df 0..1 が 721。曖昧は
  880 / 26 / 99。eligible df は code-less 条項のみで数え、df0
  トークンは coded 条項にのみ現れる。この構成はテストで固定した。
- 共有なし同一節 主 1,726 / 曖昧 391。
- 共有なし異節 主 46,086 / 曖昧 12,741（現行仕様実測）。
- thEmit 共有主 28（カテゴリとして）。
- 素のマーカーなし義務。
- マーク付きセグメント内の曖昧形式 23。
- may/should ペアリング。
- compiler22 同行スライスの Lean 列挙は未実施。
- compiler23／26 スライスは df 境界依存のまま。
- Lean 主単一ファイル全体コンパイル未実施。
- 義務矛盾不在は未証明。

## テスト結果（K08 系のみ。統合回帰は未実施）

全て緑: round6 18/18、round7 22/22、round9 18/18、round10 29/29、
round11 27/27、round12 19/19、compiler12〜17 各 12/12、compiler18
11/11、compiler19 10/10、compiler20 11/11、compiler21 17/17、
compiler22 14/14、compiler23 12/12、compiler24 13/13、
compiler26 15/15、lean_split PASS、round5 20/20。

## 変更ファイル

- `ga-lean/extract_semantic71.py`（生成器取り込み）
- `ga-lean/test_compiler26_k08.py`（新規）
- `ga-lean/truesharp-7.1.0-rc1-semantic71-draft.lean`（再生成）
- `ga-lean/truesharp-7.1.0-rc1-normative71-draft.lean`（再生成）
- `ga-lean/truesharp-7.1.0-rc1-lean4-all-draft.lean`（sync＋ヘッダ段落・宣言スナップショット更新）
- 既存テストのピン追随: `test_k08_round9_k08.py`、`test_k08_round10_k08.py`、
  `test_k08_round11_k08.py`、`test_k08_round12_k08.py`、
  `test_compiler21_k08.py`、`test_compiler22_k08.py`、
  `test_compiler23_k08.py`、`test_compiler24_k08.py`、
  `test_compiler10_lean_split.py`、`test_k08_round5_lean_spec.py`
- 本報告 `reports/compiler26-k08.md`
