# compiler30 K08（系統B）: ゲート外表層共有残余の df 17..18 帯層を全件裁定

第二十八弾・系統B。未裁定層のうち費用対効果の高い次スライスとして、
ゲート外表層共有（gated shared-surface）残余（compiler29 後
主 4,530／曖昧 761）の **df 17..18 帯層**を選び、全件裁定して
生成器（`ga-lean/extract_semantic71.py`）へ取り込んだ。
確定矛盾はこのスライス内では 0。義務矛盾不在は未証明のままである。
GA／凍結／完了宣言なし。受け入れ31件には合算していない。
rc64 凍結版は触っていない（ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
を再確認済み）。ZIP 再梱包・push・統合回帰・STATUS/README 更新は
していない（統合担当）。K05 系ファイル・仕様本文には触っていない。

開始時点の基準: 仕様 SHA-256
`24815230ff6ec536d55164aef4cf68786366e94dd28c11770992c32d00f80d68`
（compiler29 終了時点と同一）、条項 527（must 326 / mustNot 182 /
may 12 / should 6 / shouldNot 1）、曖昧セグメント 70
（ambProhib 24 / ambPermit 34 / ambDuty 5 / ambShould 7）、
マーク付きセグメント内の曖昧形式 23、ゲート外表層共有カテゴリ
主 6,833／曖昧 1,100。並行する系統Aの仕様編集でペア集合が
動く可能性は統合担当が最終確認する。

## スライスの定義と分母

主ペア **577**（分母はゲート外表層共有カテゴリ主 6,833）:

- live・非 mention・非 historical の `must × mustNot`。
- df 17..18 の表層辞書トークン（9 語）を少なくとも1つ共有する。
- df 2..16 表層トークンは共有しない。
- バッククォート対象トークンは共有しない。
- thEmit 診断コードは共有しない。
- 少なくとも片側が coded（`thEmit` または `thMention` が非空）、
  または両側ともバッククォート有り。

曖昧ペア **67**: 反対モダリティの曖昧セグメント×条項で、
両側ともバッククォート有り、df 17..18 表層トークンを共有し、
df 2..16 表層／バッククォート／thEmit を共有しないもの
（ambPermit 32／ambProhib 29／ambShould 6／ambDuty 0）。

ゲート条件の非対称はチャネル定義の非対称そのものである。主側で
両側 code-less かつ片側トークンなしのペアは overflow チャネルに
入り、曖昧側で片側トークンなしのペアは条項側の coded 有無を
問わず曖昧 overflow チャネルに入る（曖昧 overflow には coded
ゲートがない）。したがって本スライスは、compiler29 残余
（主 4,530／曖昧 761）のうち df 17..18 トークンを共有する
ペアとペア単位で一致することをテストで機械検証した。分割算術は
主 6,833 = compiler23 67 ＋ compiler26 627 ＋ compiler27 552 ＋
compiler28 552 ＋ compiler29 505 ＋ 本スライス 577 ＋ 残余 3,953、
曖昧 1,100 = 95 ＋ 0 ＋ 86 ＋ 91 ＋ 67 ＋ 67 ＋ 694。所属は
df 境界依存のままで、共有トークンが df 16→17 を跨ぐと
df 12..16 層から入り、df 18→19 を跨ぐと残余側へ移る。

選定理由と代替案の実測（compiler29 残余内）: df 17 のみ共有
主 277／曖昧 18、df 17..18 主 577／曖昧 67、df 17..19
主 577／曖昧 67（df 19 の辞書トークンは存在しない）、
df 17..20 主 608／曖昧 74、df 17..25 主 748／曖昧 80。
df 17 のみでは前弾（主 505）の半分強で1弾の裁定量として小さく、
df 17..18 は前弾・前々弾（主 552）と同規模で1弾で全件裁定できる。
eligible-df 0..1 共有は主 721／曖昧 99 のまま汎用信号のため
次層としては費用対効果が低く、共有なし同一節 1,726／391 は
共有トークン信号なし。

スライス形状: 主 must 129 条項、mustNot 52 群、条件クラス
[172, 304, 83, 18]、同行 0、同節 33。coded 側は must のみ
159／mustNot のみ 202／両側 106／どちらもなし 110（最後は
両側バッククォート有りの部分）。バッククォート有無
(must,mustNot) は (T,T)=272, (T,F)=128, (F,F)=82, (F,T)=95。
共有帯トークンは 9 種全てが出現（最多 `J:同一` 185、
`J:一致` 83、`K:ブロック` 83）、複数共有 14。曖昧は
14 セグメント／37 条項、条件クラス [23, 38, 6, 0]、同行 0、
同節 1（(22,179)）、共有帯トークン 7 種（最多 `K:ブロック` 34、
`J:同一` 14、`J:頂点` 9）、複数共有 1。

## 裁定結果

compiler29 の作法で全件読解・群裁定した。主 must 129 件を
8テーマ（lex_type 13 / selector 12 / scope_decl 14 /
resource_table 26 / phase_when 17 / stack_call 19 /
stab_modify 19 / diag_helper 9、条項番号範囲）に分け、
mustNot 52 群をバケット別小群に分割、全 219 小群の根拠に
全メンバー条項を明記した。曖昧は条項メンバー 37 件を同じ
8バケット（条項番号範囲、diag_helper は空）で分け、
14 セグメントを全 38 小群に分割した。テストが正確1回被覆・
例外所属・バケット分割・負例を機械検証する。

- 主 **C = 30**（同一機構の相補・協調する両側）
- 主 **D = 547**（帯トークンだけを共有する別行為・別対象）
- 曖昧 **C = 3**、**D = 64**
- **確定矛盾 = 0（このスライス内のみ）**

主 C の集中箇所: セレクタ同一性・同点機構（90 候補同一性、
91 所属区間／ベジェ片集合が異なる候補の別保持、117/118
同一物理ステム統合、132 最適化結果の数学的定義一致、
161 傾斜エッジ同一規則の各々と同点候補の未使用側禁止
123/124 の対、160 構成頂点定義と 121 同一構成候補の
1候補化の対）、スロット割当の非重複機構（237/238 スクラッチ
互いに素・347 フレームスロット非重複と 424 tape 非共有割当／
tz 代替禁止の対、347 と 417 stab 確保量重ね禁止の対）、
単発の対（78/437 Modify UPEM の診断／保持と 7 Standalone
2048 黙った換算禁止、78 と 444/445 メタデータ上書き禁止、
58/67 ゼロ多相性境界と 59 比較型禁止、47 兄弟 tape 非共有
再宣言・283 重複 Unicode TH040 と 197 重複宣言 TH050、
205 WhenArm ブロック構文と 304 when 配置 TH056、
100 代表点定義と 306 ゼロ非代表点エッジの SLOOP/SHP 禁止、
323 when 配置制限と 372 prep/fpgm 幾何 TH022、
201 幾何操作配置制限と 382 複合幾何禁止、
504 診断登録表／本文一致と 503 予約 TH114 禁止）。
曖昧 C は 197×23（トップレベルブロック重複宣言 TH050 と
兄弟 compute tape 再宣言許可の境界）、417/424×41
（stab 確保量重ね禁止・tape 非共有割当と、相互排他な
フレームチェーン間スロット共有の境界）。

緊張点として個別確認し D としたもの: 117/118 の同一ステム
候補統合は退化した同一基準点拘束（169）でも競合拘束の
上書き（86）でもない。326 の同一頂点への when 変位の
順次加算は同点候補の追加キー選択（121）でも
AlignToGrid 統合省略（159）でも拘束上書き（86）でもない。
整数ビット義務 66/391/393/526 は bool 演算（61）を
許可しない。470/471 の Graphics State 初期化と 352 の
MayLeak オペランド保護は非0/1値の通常意味論への影響
（82）でもガード省略の波及（387）でもない。405-407 の
stab 規則の Modify への同一適用は Standalone 固定値の
適用（220/419/420）でも保持 GPOS/GSUB の変更（226）でも
Phantom Points 算入（447）でもない。曖昧 11/22/48 は
ambProhib の制限／不能読み（宣言引数外の文字列、
同名関数宣言 TH011、TH238 完走保証不能）であり許可ではない。
曖昧 27/28 の stab/when/asm メンバーの構文受理は
その誤配置を許可しない。曖昧 31 の同一意味論下の
loca 形式選択は stab/tape 割当の重ね（417/424）ではない。

## 生成器・Lean 取り込み

- `ga-lean/extract_semantic71.py`: `SURFACE_BAND4_DF_MAX = 18`、
  df 17..18 辞書 `surface_band4_tokens`（9 語）、
  `gated_band4_surface_analysis` を追加し `generate()` へ配線。
  Lean 述語 `gatedBand4SurfaceConflictPair` /
  `ambGatedBand4SurfaceConflictPair`、マスク
  `surfaceBand4Mask`、チャンク分割ペア表
  `gatedBand4SurfaceCandidatePairs` /
  `ambGatedBand4SurfaceCandidatePairs`（既存 `subset_block`
  機構、主は live must 条項・曖昧はセグメントで分割）、
  合成非空虚性定理 `gated_band4_surface_nonvacuous` /
  `amb_gated_band4_surface_nonvacuous` を追加。帯判定は既存の
  `surfaceOverflowTokenMask` と `surfaceBand4Mask` の AND で
  行い、df 2..5 非共有は `surfaceTokenMask` の AND=0、
  df 6..8 非共有は `surfaceBandMask` との AND=0、df 9..11
  非共有は `surfaceBand2Mask` との AND=0、df 12..16 非共有は
  `surfaceBand3Mask` との AND=0 で判定する。
  ヘッダと統計出力に `gatedBand4Surface=577/67` と残余を反映。
- `ga-lean/test_compiler30_k08.py` 新規、**26/26 PASS**
  （スライス定義、条項527・曖昧70不変、分割算術、compiler29
  残余とのペア単位一致、残余構成、形状、Lean ペア表の一致と
  順序、バケット、裁定の正確1回被覆、C/D スナップショット、
  ヘッダ、合成主／曖昧対照と陰性対照（df 2..5／df 6..8／
  df 9..11／df 12..16 共有の除外を含む）、生成器／sync `--check`）。
- 生成表を再生成し sync 済み:
  - semantic71: 3,755 行、SHA-256
    `b6a0b38183918a29fe43d1e755238f7a5514d7803feaedc420a52713c4098d9c`
  - normative71: 1,333 行、SHA-256
    `0685a9e863075c47cb5ab7f446b16d1c6588468826012053fba163d45dc81039`
    （系統A編集に伴う再生成。差分は仕様ハッシュ行のみ）
  - 主 Lean: 15,422 行、SHA-256
    `b3ec028d2189b8ccdf48bcb49b5128cb80c2c1803b27cede3d1a4dbf6c98f02f`
    （ヘッダ段落・宣言スナップショット 357/554/54/43/1=1009
    更新を含む）
  - `extract_semantic71.py --check` PASS、`sync_generated_into_main.py
    --check` PASS。
  - 生成表の差分は本スライス追加分と残余計数・マスク説明の
    置換のみ（削除行は残余計数 4530/761・df 2..16 表記・
    マスク説明の各行のみであることを diff で確認）。
- Lean コンパイル: semantic71 単体（3,755 行）を Lean 4.22.0
  `-j1` で実施し、exit 0・警告なし（実時間 18 分 51 秒）。
  主 Lean 単一ファイル全体コンパイルは未実施のまま。

## 並行編集（系統A）への追随

作業中に系統Aが仕様を編集した。仕様 SHA-256 は
`24815230ff6ec536d55164aef4cf68786366e94dd28c11770992c32d00f80d68`
から `f1a5c5c2a564cd9df5c336b75c6dabc856dfc30bd7a9bad5ec7ea51f66ce5467`
へ変わった。差分は規範本文より後の変更履歴への1項目追加
（K05 compiler30 の MayLeakAsm 過剰近似と asm ブロック間状態の
是正の記録）のみであることを、生成表の再生成差分が
normative71・semantic71 とも仕様ハッシュ行のみであることで
機械確認した。仕様本文は本系統では編集していない。

- 条項数は不変: 527（must 326 / mustNot 182 / may 12 /
  should 6 / shouldNot 1）、曖昧セグメント 70（ambProhib 24 /
  ambPermit 34 / ambDuty 5 / ambShould 7）、マーク付き
  セグメント内の曖昧形式 23。条項・セグメント本文、sdf、
  全チャネル・全スライス・分割計数は不変で、本スライスの
  ペア集合は編集前後で機械的に同一（主 新規0／消滅0、曖昧
  新規0／消滅0）。したがって追随裁定は不要だった。
  期待の緩和はしていない。
- 生成表を再生成し sync し直した（差分は仕様ハッシュ行のみ）。
  既存テストのピンは実測へ追随させた（lean_split の主 Lean
  SHA）。

## 残る未裁定層

- ゲート外表層共有残余 主 **3,953** / 曖昧 **694**。正確には
  df 2..18 辞書トークンを共有しないペア。共有トークンの
  eligible-df 構成: 主は全 df>18 が 3,059、df>18 と
  eligible-df 0..1 の混在 173、全 eligible-df 0..1 が 721。
  曖昧は 578 / 17 / 99。eligible df は code-less 条項のみで
  数え、df0 トークンは coded 条項にのみ現れる。この構成は
  テストで固定した。残る辞書トークンは df 20（`K:スロット`）、
  25（`J:生成`）、34（`A:text`・`J:以下`）、36
  （`K:コンパイラ`）、38（`J:出力`）、54（`K:グリフ`）、
  68（`J:場合`）のみで、次帯は df 20.. の幅の見極めが要る
  （df 20 のみで主 +31、df 20..25 で主 +171 は本スライス
  選定時の実測からの差分）。
- 共有なし同一節 主 1,726 / 曖昧 391。
- 共有なし異節 主 46,086 / 曖昧 12,741（現行仕様実測）。
- thEmit 共有主 28（カテゴリとして）。
- 素のマーカーなし義務。
- マーク付きセグメント内の曖昧形式 23。
- may/should ペアリング。
- compiler22 同行スライスの Lean 列挙は未実施。
- compiler23／26／27／28／29／30 スライスは df 境界依存のまま。
- Lean 主単一ファイル全体コンパイル未実施。
- 義務矛盾不在は未証明。

## テスト結果（K08 系のみ。統合回帰は未実施）

全て緑（逐次実行）: round6 18/18、round7 22/22、round9 18/18、
round10 29/29、round11 27/27、round12 19/19、compiler12〜17
各 12/12、compiler18 11/11、compiler19 10/10、compiler20
11/11、compiler21 17/17、compiler22 14/14、compiler23 12/12、
compiler24 13/13、compiler26 15/15、compiler27 20/20、
compiler28 22/22、compiler29 24/24、compiler30 26/26、
lean_split PASS、round5 20/20。

## 変更ファイル

- `ga-lean/extract_semantic71.py`（生成器取り込み）
- `ga-lean/test_compiler30_k08.py`（新規）
- `ga-lean/truesharp-7.1.0-rc1-semantic71-draft.lean`（再生成）
- `ga-lean/truesharp-7.1.0-rc1-normative71-draft.lean`（再生成、
  差分は仕様ハッシュ行のみ）
- `ga-lean/truesharp-7.1.0-rc1-lean4-all-draft.lean`（sync＋
  ヘッダ段落・宣言スナップショット更新）
- 既存テストのピン追随: `test_compiler23_k08.py`、
  `test_compiler24_k08.py`、`test_compiler26_k08.py`、
  `test_compiler27_k08.py`、`test_compiler28_k08.py`、
  `test_compiler29_k08.py`（ヘッダ残余 4530/761→3953/694）、
  `test_compiler10_lean_split.py`（行数・SHA・宣言数・private 数・
  globals 数・スケルトン数）、`test_k08_round5_lean_spec.py`
  （宣言スナップショット）
- 本報告 `reports/compiler30-k08.md`
