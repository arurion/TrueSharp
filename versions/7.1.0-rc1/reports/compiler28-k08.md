# compiler28 K08（系統B）: ゲート外表層共有残余の df 9..11 帯層を全件裁定

第二十六弾・系統B。未裁定層のうち費用対効果の高い次スライスとして、
ゲート外表層共有（gated shared-surface）残余（compiler27 後
主 5,587／曖昧 919）の **df 9..11 帯層**を選び、全件裁定して
生成器（`ga-lean/extract_semantic71.py`）へ取り込んだ。
確定矛盾はこのスライス内では 0。義務矛盾不在は未証明のままである。
GA／凍結／完了宣言なし。受け入れ31件には合算していない。
rc64 凍結版は触っていない（ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
を再確認済み）。ZIP 再梱包・push・統合回帰・STATUS/README 更新は
していない（統合担当）。

## スライスの定義と分母

主ペア **552**（分母はゲート外表層共有カテゴリ主 6,833）:

- live・非 mention・非 historical の `must × mustNot`。
- df 9..11 の表層辞書トークン（37 語）を少なくとも1つ共有する。
- df 2..8 表層トークンは共有しない。
- バッククォート対象トークンは共有しない。
- thEmit 診断コードは共有しない。
- 少なくとも片側が coded（`thEmit` または `thMention` が非空）、
  または両側ともバッククォート有り。

曖昧ペア **91**: 反対モダリティの曖昧セグメント×条項で、
両側ともバッククォート有り、df 9..11 表層トークンを共有し、
df 2..8 表層／バッククォート／thEmit を共有しないもの
（ambProhib 69／ambPermit 18／ambDuty 4／ambShould 0）。

ゲート条件の非対称はチャネル定義の非対称そのものである。主側で
両側 code-less かつ片側トークンなしのペアは overflow チャネルに
入り、曖昧側で片側トークンなしのペアは条項側の coded 有無を
問わず曖昧 overflow チャネルに入る（曖昧 overflow には coded
ゲートがない）。したがって本スライスは、compiler27 残余
（主 5,587／曖昧 919）のうち df 9..11 トークンを共有する
ペアとペア単位で一致することをテストで機械検証した。分割算術は
主 6,833 = compiler23 67 ＋ compiler26 627 ＋ compiler27 552 ＋
本スライス 552 ＋ 残余 5,035、曖昧 1,100 = 95 ＋ 0 ＋ 86 ＋ 91 ＋
828。所属は df 境界依存のままで、共有トークンが df 8→9 を跨ぐと
df 6..8 層から入り、df 11→12 を跨ぐと残余側へ移る。

選定理由と代替案の実測（compiler27 残余内）: df 9 のみ共有
主 181／曖昧 15、df 9..10 主 332／曖昧 54、df 9..11 主 552／
曖昧 91、df 9..12 主 704／曖昧 110。df 9..11 は前弾（主 552）と
同規模で1弾で全件裁定できる。eligible-df 0..1 共有は主 721／
曖昧 99 のまま汎用信号のため次層としては費用対効果が低く、
共有なし同一節 1,726／391 は共有トークン信号なし。

スライス形状: 主 must 129 条項、mustNot 98 群、条件クラス
[171, 309, 67, 5]、同行 4（(117,121), (118,121), (340,339),
(374,376)）、同節 44。coded 側は must のみ 245／mustNot のみ
138／両側 78／どちらもなし 91（最後は両側バッククォート有りの
部分）。バッククォート有無 (must,mustNot) は (T,T)=247,
(T,F)=208, (F,F)=58, (F,T)=39。共有帯トークンは 29 種
（最多 `A:Phase` 63、`J:禁止` 59、`J:対象` 38）、複数共有 15。
曖昧は 17 セグメント／57 条項、条件クラス [32, 54, 0, 5]、
同行 1（(46,382)）、同節 6、共有帯トークン 13 種
（最多 `K:バイト` 23、`J:保持` 14、`J:保証` 11）、複数共有 0。

## 裁定結果

compiler27 の作法で全件読解・群裁定した。主 must 129 件を
8テーマ（lex_type 16 / selector 11 / scope_decl 11 /
resource_table 24 / phase_when 16 / stack_call 27 /
stab_modify 16 / diag_helper 8、条項番号範囲）に分け、
mustNot 98 群をバケット別小群に分割、全 292 小群の根拠に
全メンバー条項を明記した。曖昧は条項メンバー 57 件を同じ
8バケット（条項番号範囲）で分け、17 セグメントを全 46 小群に
分割した。テストが正確1回被覆・例外所属・バケット分割・
負例を機械検証する。

- 主 **C = 47**（同一機構の相補・協調する両側）
- 主 **D = 505**（帯トークンだけを共有する別行為・別対象）
- 曖昧 **C = 2**、**D = 89**
- **確定矛盾 = 0（このスライス内のみ）**

主 C の集中箇所: セレクタ同点・候補クラスタ
（101/108/109/114/121/129/140/141/152/413/497 ×
117/118/122/132/148/510 の相補対）、オーバーフロー定義済み
挙動の正規ヘルパ 363/393/410/520/524×83、未対応入力の
TH070 義務 78/440/441/513×4、単発の対（228×2、437×220、
446×226、228×229、335/336/340×339、1×358、374×376、
384×387）。曖昧 C は 382/383×46（複合グリフ内の純粋計算
合法と、直接幾何禁止・compose 前幾何 TH032 の境界）。

緊張点として個別確認し D としたもの: must 側の禁止条項
（1 再帰、268 トップレベル幾何、317 スナップ抑止）が
`J:禁止` だけを共有して mustNot 群に入っても、その禁止行為を
許可しない。35/498 の輪郭インデックス定数性は動的 tape
インデックスへの TH044 送出（73）でも tape インデックスの
定数化でもない。446 の Modify 保持は署名付き DSIG の保持
（429）ではない。384/403 の除算／stab ガードは未知スロット
ガード（337）ではなく、403 は呼出側除算ガード（385）でも
ない。曖昧 48/49/53/54/55/66/67 は ambProhib の不能読み
（TH238 完走保証不能／DSIG 数確定不能／埋め込み命令解釈不能／
keep-append ID 証明不能／除去原因混在／型最終値追跡不能／
既存 FDEF CALL 同一視不能）であり許可ではない。曖昧 41 の
相互排他チェーン間スロット共有はメタオブジェクト格納（33）
でも Phantom Points 算入（447）でもない。曖昧 60 の
Storage スロットを書かないことが証明できる raw asm は
Continuous 変位場の Storage 保持（416）ではない。

## 生成器・Lean 取り込み

- `ga-lean/extract_semantic71.py`: `SURFACE_BAND2_DF_MAX = 11`、
  df 9..11 辞書 `surface_band2_tokens`（37 語）、
  `gated_band2_surface_analysis` を追加し `generate()` へ配線。
  Lean 述語 `gatedBand2SurfaceConflictPair` /
  `ambGatedBand2SurfaceConflictPair`、マスク
  `surfaceBand2Mask`、チャンク分割ペア表
  `gatedBand2SurfaceCandidatePairs` /
  `ambGatedBand2SurfaceCandidatePairs`（既存 `subset_block`
  機構、主は live must 条項・曖昧はセグメントで分割）、
  合成非空虚性定理 `gated_band2_surface_nonvacuous` /
  `amb_gated_band2_surface_nonvacuous` を追加。帯判定は既存の
  `surfaceOverflowTokenMask` と `surfaceBand2Mask` の AND で
  行い、df 2..5 非共有は `surfaceTokenMask` の AND=0、
  df 6..8 非共有は `surfaceBandMask` との AND=0 で判定する。
  ヘッダと統計出力に `gatedBand2Surface=552/91` と残余を反映。
- `ga-lean/test_compiler28_k08.py` 新規、**22/22 PASS**
  （スライス定義、分割算術、compiler27 残余とのペア単位一致、
  残余構成、形状、Lean ペア表の一致と順序、バケット、裁定の
  正確1回被覆、C/D スナップショット、ヘッダ、合成主／曖昧
  対照と陰性対照（df 2..5／df 6..8 共有の除外を含む）、
  生成器／sync `--check`）。
- 生成表を再生成し sync 済み:
  - semantic71: 2,901 行、SHA-256
    `e7353e657b0202e1952b1b377456795c1a9cbab1901d325f0d5a0aa2fcbcf698`
  - normative71: 1,333 行、SHA-256
    `6ff3ef8375570ec2647fe3c01896b58db785571d4fba8b9abade784c5f78a794`
    （系統A編集に伴う再生成。差分は仕様ハッシュ行のみ）
  - 主 Lean: 14,551 行、SHA-256
    `0aafa99cc95963601a94f8cf9b3b906c3e6474b5af61c5061885a158ba886c37`
    （ヘッダ段落・宣言スナップショット 339/540/54/43/1=977
    更新を含む）
  - `extract_semantic71.py --check` PASS、`sync_generated_into_main.py
    --check` PASS。
- Lean コンパイル: semantic71 単体（2,901 行）を Lean 4.22.0
  `-j1` で実施し、exit 0・警告なし（実時間 14 分 19 秒）。
  主 Lean 単一ファイル全体コンパイルは未実施のまま。

## 並行編集（系統A）への追随

作業中に系統Aが仕様を編集した。仕様 SHA-256 は
`462fc07e756fa8a344f2f2bb17351a982aafa21cfdc39d06e58a6af821098f42`
から `1e6670b894a360b48db08188b560a18c7b8d3a00d37a17f7109cc35af3c05687`
へ変わった。差分は規範本文より後の変更履歴への1行追加
（K05 compiler28 の固定効果表是正の記録）のみ。仕様本文は
本系統では編集していない。

- 条項数は不変: 527（must 326 / mustNot 182 / may 12 /
  should 6 / shouldNot 1）、曖昧セグメント 70（ambProhib 24 /
  ambPermit 34 / ambDuty 5 / ambShould 7）、マーク付き
  セグメント内の曖昧形式 23。条項・セグメント本文は編集前後で
  機械的に同一。
- 全チャネル・全スライス・分割計数が不変で、本スライスの
  ペア集合は編集前後で機械的に同一（主 新規0／消滅0、曖昧
  新規0／消滅0）。生成表の差分は本スライス追加分を除き
  仕様ハッシュ行のみ（normative71 はハッシュ行のみ、
  semantic71 の削除行はハッシュ行と残余計数・帯説明の
  置換のみ）。したがって追随裁定は不要だった。
  期待の緩和はしていない。
- 既存テストのピンは実測へ追随させた（compiler23/24/26/27 の
  ヘッダ残余 5587/919→5035/828、round6/7/9/10 のヘッダ窓
  17000→18000、lean_split の行数・SHA・宣言数・private 数・
  globals 数・スケルトン数、round5 の宣言スナップショット）。

## 残る未裁定層

- ゲート外表層共有残余 主 **5,035** / 曖昧 **828**。正確には
  df 2..11 辞書トークンを共有しないペア。共有トークンの
  eligible-df 構成: 主は全 df>11 が 4,104、df>11 と
  eligible-df 0..1 の混在 210、全 eligible-df 0..1 が 721。
  曖昧は 708 / 21 / 99。eligible df は code-less 条項のみで
  数え、df0 トークンは coded 条項にのみ現れる。この構成は
  テストで固定した。
- 共有なし同一節 主 1,726 / 曖昧 391。
- 共有なし異節 主 46,086 / 曖昧 12,741（現行仕様実測）。
- thEmit 共有主 28（カテゴリとして）。
- 素のマーカーなし義務。
- マーク付きセグメント内の曖昧形式 23。
- may/should ペアリング。
- compiler22 同行スライスの Lean 列挙は未実施。
- compiler23／26／27／28 スライスは df 境界依存のまま。
- Lean 主単一ファイル全体コンパイル未実施。
- 義務矛盾不在は未証明。

## テスト結果（K08 系のみ。統合回帰は未実施）

全て緑（逐次実行）: round6 18/18、round7 22/22、round9 18/18、
round10 29/29、round11 27/27、round12 19/19、compiler12〜17
各 12/12、compiler18 11/11、compiler19 10/10、compiler20
11/11、compiler21 17/17、compiler22 14/14、compiler23 12/12、
compiler24 13/13、compiler26 15/15、compiler27 20/20、
compiler28 22/22、lean_split PASS、round5 20/20。

## 変更ファイル

- `ga-lean/extract_semantic71.py`（生成器取り込み）
- `ga-lean/test_compiler28_k08.py`（新規）
- `ga-lean/truesharp-7.1.0-rc1-semantic71-draft.lean`（再生成）
- `ga-lean/truesharp-7.1.0-rc1-normative71-draft.lean`（再生成、
  差分は仕様ハッシュ行のみ）
- `ga-lean/truesharp-7.1.0-rc1-lean4-all-draft.lean`（sync＋
  ヘッダ段落・宣言スナップショット更新）
- 既存テストのピン追随: `test_compiler23_k08.py`、
  `test_compiler24_k08.py`、`test_compiler26_k08.py`、
  `test_compiler27_k08.py`、`test_k08_round6_k08.py`、
  `test_k08_round7_k08.py`、`test_k08_round9_k08.py`、
  `test_k08_round10_k08.py`、`test_compiler10_lean_split.py`、
  `test_k08_round5_lean_spec.py`
- 本報告 `reports/compiler28-k08.md`
