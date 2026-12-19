# compiler27 K08（系統B）: ゲート外表層共有残余の df 6..8 帯層を全件裁定

第二十五弾・系統B。未裁定層のうち費用対効果の高い次スライスとして、
ゲート外表層共有（gated shared-surface）残余（compiler26 後
主 6,139／曖昧 1,005）の **df 6..8 帯層**を選び、全件裁定して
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
- df 6..8 の表層辞書トークン（round 11 の帯辞書
  `surface_band_tokens`、82 語）を少なくとも1つ共有する。
- df 2..5 表層トークンは共有しない。
- バッククォート対象トークンは共有しない。
- thEmit 診断コードは共有しない。
- 少なくとも片側が coded（`thEmit` または `thMention` が非空）、
  または両側ともバッククォート有り。

曖昧ペア **86**: 反対モダリティの曖昧セグメント×条項で、
両側ともバッククォート有り、df 6..8 表層トークンを共有し、
df 2..5 表層／バッククォート／thEmit を共有しないもの
（ambProhib 52／ambPermit 21／ambShould 8／ambDuty 5）。

ゲート条件の非対称はチャネル定義の非対称そのものである。主側で
両側 code-less かつ片側トークンなしのペアは overflow チャネルに
入り、曖昧側で片側トークンなしのペアは条項側の coded 有無を
問わず曖昧 overflow チャネルに入る（曖昧 overflow には coded
ゲートがない）。したがって本スライスは、compiler26 残余
（主 6,139／曖昧 1,005）のうち df 6..8 トークンを共有する
ペアとペア単位で一致することをテストで機械検証した。分割算術は
主 6,833 = compiler23 67 ＋ compiler26 627 ＋ 本スライス 552 ＋
残余 5,587、曖昧 1,100 = 95 ＋ 0 ＋ 86 ＋ 919。所属は df 境界
依存のままで、共有トークンが df 5→6 を跨ぐと df 2..5 層から
入り、df 8→9 を跨ぐと残余側へ移る。

選定理由と代替案の実測（compiler26 残余内）: df 6 のみ共有
主 221／曖昧 25、df 6..7 主 353／曖昧 58、df 6..8 主 552／
曖昧 86、df 6..9 主 733／曖昧 101。df 6..8 は round 11 で
既に帯辞書（`surfaceBandMask`）として Lean 行に載っており、
前弾（627）と同規模で1弾で全件裁定できる。eligible-df 0..1
共有は主 970／曖昧 125 と大きく、うち `J:送出` 共有が主 876 を
占める汎用信号のため次層としては費用対効果が低い。共有なし
同一節 1,726／391 は共有トークン信号なし。

スライス形状: 主 must 186 条項、mustNot 82 群、条件クラス
[206, 281, 60, 5]、同行 3（(8,10), (162,163), (305,306)）、
同節 21。coded 側は must のみ 207／mustNot のみ 150／両側 89／
どちらもなし 106（最後は両側バッククォート有りの部分）。
バッククォート有無 (must,mustNot) は (T,T)=258, (T,F)=178,
(F,F)=72, (F,T)=44。共有帯トークンは 58 種（最多 `J:使用` 41、
`J:双方` 36、`J:内部` 29）、複数共有 6。曖昧は 21 セグメント／
64 条項、条件クラス [42, 34, 9, 1]、同行 0、同節 1（(17,163)）、
共有帯トークン 20 種（最多 `J:共有` 17、`J:内部` 11、
`K:オフセット` 11）、複数共有 10。

## 裁定結果

compiler26 の作法で全件読解・群裁定した。主 must 186 件を
8テーマ（lex_type 24 / selector 12 / scope_decl 20 /
resource_table 36 / phase_when 18 / stack_call 35 /
stab_modify 29 / diag_helper 12）に分け、mustNot 82 群を
バケット別小群に分割、全 265 小群の根拠に全メンバー条項を
明記した。曖昧は条項メンバー 64 件を同じ8バケット（条項番号
範囲）で分け、21 セグメントを全 54 小群に分割した。テストが
正確1回被覆・例外所属・バケット分割・負例を機械検証する。

- 主 **C = 22**（同一機構の相補・協調する両側）
- 主 **D = 530**（帯トークンだけを共有する別行為・別対象）
- 曖昧 **C = 2**、**D = 84**
- **確定矛盾 = 0（このスライス内のみ）**

主 C の集中箇所: 単発の対（418×7、8×10、23/209×24、
305/329×130、510×143、510×150、100/160/305×163、261×212、
6×220、160/305×306、341×344、23×350、6×444、6×445、
301×447）と上限の対 263/525×2。曖昧 C は 262/365×67
（既知の共有ヘルパ呼出深度会計と、既存 FDEF の CALL を
Standalone ヘルパと同一視できない境界）。

緊張点として個別確認し D としたもの: 204 の asm 内部予約語
緩和は識別子トークンの字句受理であり、保護識別子の宣言
（22/24/350）や prep/fpgm 内幾何（267）を許可しない。
309/310/331 の変位量一時スロット格納はメタオブジェクトの
実行時メモリ格納（33）ではない。162 の主境界=.Outer 定義は
127 の「.Outer を常に左境界としてはならない」に触れない
（127 とのペアは本スライスにない）。299 の両軸 touched 検証は
競合拘束の上書き（86）を要求しない。286 の Format 12 和集合は
BMP 範囲が U+0000..U+FFFE と明記され U+FFFF 格納（284）を
含まない（286×284 は本スライスにない）。415 の stab 確保量
両プロファイル固定は Standalone 固定値の Modify 適用
（7/220/444/445）ではない。506 の静的資源超過診断は
80/81 の範囲外解析による TH074/TH049 送出ではない。
54 の unsafe クランプ省略と 335/336 の未知スロットガード
定義済み挙動は、通常コードの隣接スロットアクセス（50）を
許可しない（50 とのペアは本スライスにない）。曖昧 27 の
グリフ直下再代入・stab 両形式の直交受理は保護識別子宣言
（24）や拘束上書き（86）を許可しない。曖昧 66/67 は
ambProhib の不能読み（型最終値追跡不能／既存 FDEF CALL
同一視不能）であり許可ではない。

## 生成器・Lean 取り込み

- `ga-lean/extract_semantic71.py`: `gated_band_surface_analysis`
  を追加し `generate()` へ配線。Lean 述語
  `gatedBandSurfaceConflictPair` /
  `ambGatedBandSurfaceConflictPair`、チャンク分割ペア表
  `gatedBandSurfaceCandidatePairs` /
  `ambGatedBandSurfaceCandidatePairs`（既存 `subset_block`
  機構、主は live must 条項・曖昧はセグメントで分割）、
  合成非空虚性定理 `gated_band_surface_nonvacuous` /
  `amb_gated_band_surface_nonvacuous` を追加。帯判定は既存の
  `surfaceOverflowTokenMask` と `surfaceBandMask` の AND で
  行い、df 2..5 非共有は `surfaceTokenMask` の AND=0 で判定
  する。ヘッダと統計出力に `gatedBandSurface=552/86` と残余を
  反映。
- `ga-lean/test_compiler27_k08.py` 新規、**20/20 PASS**
  （スライス定義、分割算術、compiler26 残余とのペア単位一致、
  残余構成、形状、Lean ペア表の一致と順序、バケット、裁定の
  正確1回被覆、C/D スナップショット、ヘッダ、合成主／曖昧
  対照と陰性対照、生成器／sync `--check`）。
- 生成表を再生成し sync 済み:
  - semantic71: 2,545 行、SHA-256
    `2ec3b33c515ca2af4fb733bf76843b3dd342945212eed9688adeaa926e395bbd`
  - normative71: 1,333 行、SHA-256
    `53e38e110d00278a5b11b045c967d167a7941d8a816f260fee4ad45acef2dad4`
    （系統A編集に伴う再生成。差分は仕様ハッシュ行のみ）
  - 主 Lean: 14,187 行、SHA-256
    `3d0bb221d1e0ce87c1b960e8390f76513508eefb287f24d45b9bae8c612a5609`
    （ヘッダ段落・宣言スナップショット 330/533/54/43/1=961
    更新を含む）
  - `extract_semantic71.py --check` PASS、`sync_generated_into_main.py
    --check` PASS。
- Lean コンパイル: semantic71 単体（2,545 行）を Lean 4.22.0
  `-j1` で実施し、exit 0・警告なし（実時間 11 分 8 秒）。
  初回コンパイルで、チャンク数 2 の場合の `subset_block`
  証明生成バグ（単一ステップ calc の後続タクティクが calc
  継続として読まれる。compiler26 の gated-coded ブロックにも
  同じ形があり、compiler26 では Lean コンパイル未実施だった
  ため未検出）を検出し、生成器側で 2 チャンク時は項証明に
  切り替えて修正・再生成したうえで再コンパイルした。
  主 Lean 単一ファイル全体コンパイルは未実施のまま。

## 並行編集（系統A）への追随

作業中に系統Aが仕様を編集した。仕様 SHA-256 は
`484e24501661ff0a13fca927d2dc2ae1a7bcebda6a68d122ce40ae63397aae1f`
から `462fc07e756fa8a344f2f2bb17351a982aafa21cfdc39d06e58a6af821098f42`
へ変わった。仕様本文は本系統では編集していない。

- 条項数は不変: 527（must 326 / mustNot 182 / may 12 /
  should 6 / shouldNot 1）、曖昧セグメント 70（ambProhib 24 /
  ambPermit 34 / ambDuty 5 / ambShould 7）、マーク付き
  セグメント内の曖昧形式 23。
- 全チャネル・全スライス・分割計数が不変で、本スライスの
  ペア集合は編集前後で機械的に同一（主 新規0／消滅0、曖昧
  新規0／消滅0）。生成表の差分は本スライス追加分を除き
  仕様ハッシュ行のみ。したがって追随裁定は不要だった。
  期待の緩和はしていない。
- 既存テストのピンは実測へ追随させた（compiler23/24/26 の
  ヘッダ残余 6139/1005→5587/919、lean_split の行数・SHA・
  宣言数・private 数・globals 数・スケルトン数、round5 の
  宣言スナップショットとヘッダ窓拡大）。

## 残る未裁定層

- ゲート外表層共有残余 主 **5,587** / 曖昧 **919**。正確には
  df 2..8 辞書トークンを共有しないペア。共有トークンの
  eligible-df 構成: 主は全 df>8 が 4,634、df>8 と
  eligible-df 0..1 の混在 232、全 eligible-df 0..1 が 721。
  曖昧は 797 / 23 / 99。eligible df は code-less 条項のみで
  数え、df0 トークンは coded 条項にのみ現れる。この構成は
  テストで固定した。
- 共有なし同一節 主 1,726 / 曖昧 391。
- 共有なし異節 主 46,086 / 曖昧 12,741（現行仕様実測）。
- thEmit 共有主 28（カテゴリとして）。
- 素のマーカーなし義務。
- マーク付きセグメント内の曖昧形式 23。
- may/should ペアリング。
- compiler22 同行スライスの Lean 列挙は未実施。
- compiler23／26／27 スライスは df 境界依存のまま。
- Lean 主単一ファイル全体コンパイル未実施。
- 義務矛盾不在は未証明。

## テスト結果（K08 系のみ。統合回帰は未実施）

全て緑（逐次実行）: round6 18/18、round7 22/22、round9 18/18、
round10 29/29、round11 27/27、round12 19/19、compiler12〜17
各 12/12、compiler18 11/11、compiler19 10/10、compiler20
11/11、compiler21 17/17、compiler22 14/14、compiler23 12/12、
compiler24 13/13、compiler26 15/15、compiler27 20/20、
lean_split PASS、round5 20/20。

## 変更ファイル

- `ga-lean/extract_semantic71.py`（生成器取り込み）
- `ga-lean/test_compiler27_k08.py`（新規）
- `ga-lean/truesharp-7.1.0-rc1-semantic71-draft.lean`（再生成）
- `ga-lean/truesharp-7.1.0-rc1-normative71-draft.lean`（再生成、
  差分は仕様ハッシュ行のみ）
- `ga-lean/truesharp-7.1.0-rc1-lean4-all-draft.lean`（sync＋
  ヘッダ段落・宣言スナップショット更新）
- 既存テストのピン追随: `test_compiler23_k08.py`、
  `test_compiler24_k08.py`、`test_compiler26_k08.py`、
  `test_compiler10_lean_split.py`、
  `test_k08_round5_lean_spec.py`
- 本報告 `reports/compiler27-k08.md`
