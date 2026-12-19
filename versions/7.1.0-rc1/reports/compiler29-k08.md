# compiler29 K08（系統B）: ゲート外表層共有残余の df 12..16 帯層を全件裁定

第二十七弾・系統B。未裁定層のうち費用対効果の高い次スライスとして、
ゲート外表層共有（gated shared-surface）残余（compiler28 後
主 5,035／曖昧 828）の **df 12..16 帯層**を選び、全件裁定して
生成器（`ga-lean/extract_semantic71.py`）へ取り込んだ。
確定矛盾はこのスライス内では 0。義務矛盾不在は未証明のままである。
GA／凍結／完了宣言なし。受け入れ31件には合算していない。
rc64 凍結版は触っていない（ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
を再確認済み）。ZIP 再梱包・push・統合回帰・STATUS/README 更新は
していない（統合担当）。K05 系ファイルには触っていない。

## スライスの定義と分母

主ペア **505**（分母はゲート外表層共有カテゴリ主 6,833）:

- live・非 mention・非 historical の `must × mustNot`。
- df 12..16 の表層辞書トークン（18 語）を少なくとも1つ共有する。
- df 2..11 表層トークンは共有しない。
- バッククォート対象トークンは共有しない。
- thEmit 診断コードは共有しない。
- 少なくとも片側が coded（`thEmit` または `thMention` が非空）、
  または両側ともバッククォート有り。

曖昧ペア **67**: 反対モダリティの曖昧セグメント×条項で、
両側ともバッククォート有り、df 12..16 表層トークンを共有し、
df 2..11 表層／バッククォート／thEmit を共有しないもの
（ambProhib 49／ambShould 11／ambPermit 4／ambDuty 3）。

ゲート条件の非対称はチャネル定義の非対称そのものである。主側で
両側 code-less かつ片側トークンなしのペアは overflow チャネルに
入り、曖昧側で片側トークンなしのペアは条項側の coded 有無を
問わず曖昧 overflow チャネルに入る（曖昧 overflow には coded
ゲートがない）。したがって本スライスは、compiler28 残余
（主 5,035／曖昧 828）のうち df 12..16 トークンを共有する
ペアとペア単位で一致することをテストで機械検証した。分割算術は
主 6,833 = compiler23 67 ＋ compiler26 627 ＋ compiler27 552 ＋
compiler28 552 ＋ 本スライス 505 ＋ 残余 4,530、曖昧 1,100 =
95 ＋ 0 ＋ 86 ＋ 91 ＋ 67 ＋ 761。所属は df 境界依存のままで、
共有トークンが df 11→12 を跨ぐと df 9..11 層から入り、
df 16→17 を跨ぐと残余側へ移る。

選定理由と代替案の実測（compiler28 残余内）: df 12 のみ共有
主 152／曖昧 19、df 12..13 主 254／曖昧 20、df 12..14
主 327／曖昧 21、df 12..15 主 479／曖昧 50、df 12..16
主 505／曖昧 67、df 12..17 主 782／曖昧 85。df 12..14 では
前弾（主 552）の6割弱で1弾の裁定量として小さく、df 17 を
含めると主が一気に +277 増える。df 12..16 は前弾と同規模で
1弾で全件裁定できる。eligible-df 0..1 共有は主 721／
曖昧 99 のまま汎用信号のため次層としては費用対効果が低く、
共有なし同一節 1,726／391 は共有トークン信号なし。

スライス形状: 主 must 148 条項、mustNot 55 群、条件クラス
[201, 269, 16, 19]、同行 0、同節 16。coded 側は must のみ
242／mustNot のみ 112／両側 62／どちらもなし 89（最後は
両側バッククォート有りの部分）。バッククォート有無
(must,mustNot) は (T,T)=181, (T,F)=202, (F,F)=83, (F,T)=39。
共有帯トークンは 16 種（最多 `J:実装` 70、`J:診断` 59、
`N:64` 48）、複数共有 18。曖昧は 15 セグメント／49 条項、
条件クラス [37, 26, 2, 2]、同行 0、同節 0、共有帯トークン
6 種（最多 `J:宣言` 26、`J:範囲` 19、`K:スタック` 17）、
複数共有 0。

## 裁定結果

compiler28 の作法で全件読解・群裁定した。主 must 148 件を
8テーマ（lex_type 15 / selector 8 / scope_decl 16 /
resource_table 28 / phase_when 18 / stack_call 29 /
stab_modify 23 / diag_helper 11、条項番号範囲）に分け、
mustNot 55 群をバケット別小群に分割、全 220 小群の根拠に
全メンバー条項を明記した。曖昧は条項メンバー 49 件を同じ
8バケット（条項番号範囲、selector と diag_helper は空）で分け、
15 セグメントを全 39 小群に分割した。テストが正確1回被覆・
例外所属・バケット分割・負例を機械検証する。

- 主 **C = 14**（同一機構の相補・協調する両側）
- 主 **D = 491**（帯トークンだけを共有する別行為・別対象）
- 曖昧 **C = 2**、**D = 65**
- **確定矛盾 = 0（このスライス内のみ）**

主 C の集中箇所: 物理上限の黙った切り捨て禁止（2）に対する
上限機構（241 呼出深度 TH112、245 正準スタック会計、
251/252 無界スタック TH102 とその CLEAR 経路境界、307/329
全点／全ペアを上限内に保つバッチ分割、311/312/370/371
Graphics State／シャドウ復元ピークの TH102 算入）、単発の対
（151×109 undetermined 帯処理と走査順絞り込み禁止、
506×232 静的確定資源超過の診断拒否と正準算定上限以下への
診断禁止、425/426×429 未対応 Modify 診断停止の見出しと
署名付き DSIG 禁止（DSIG はそのリスト項目））。曖昧 C は
241/245×67（既知ヘルパ呼出深度・正準資源会計と、既存 FDEF
CALL を Standalone ヘルパと同一視できない境界）。

緊張点として個別確認し D としたもの: 405-407 の stab 規則の
Modify への同一適用は Standalone 固定値の適用（220/419/420）
でも保持 GPOS/GSUB の変更（226）でも Phantom Points 算入
（447）でもない。252 の CLEAR 経路で即座に TH102 としない
ことは 256 超ピークの TH102 と後続の無界成長検知を残し、
経路依存深度を残すこと（211）ではない。省略時の既定
（54 unsafe クランプ省略、165 軸推定、199 Render 既定、
395 unsafe フラグ継承）は onCurve 省略を on-curve とみなす
こと（10）でも AlignToGrid 統合省略（159）・名前解決省略
（187）・ゼロ幅例外条件の免除（272）でもない。151 の有限な
精密化下限は推測決定（109）でも範囲外解析による
TH074/TH049 送出（80/81）でもない。曖昧 61 の型証明可能な
WS[] 入り raw はゼロ辺への SLOOP/SHP 出力（306）ではない。
曖昧 29 の TH045 検出のための TapeDecl 構文受理はトップレベル
幾何（267）を許可しない。曖昧 11/22/53/66/67 は ambProhib の
制限／不能読み（宣言引数外の文字列、同名関数宣言 TH011、
解釈不能な埋め込み命令 TH070、型最終値追跡不能、既存 FDEF
CALL 同一視不能）であり許可ではない。

## 生成器・Lean 取り込み

- `ga-lean/extract_semantic71.py`: `SURFACE_BAND3_DF_MAX = 16`、
  df 12..16 辞書 `surface_band3_tokens`（18 語）、
  `gated_band3_surface_analysis` を追加し `generate()` へ配線。
  Lean 述語 `gatedBand3SurfaceConflictPair` /
  `ambGatedBand3SurfaceConflictPair`、マスク
  `surfaceBand3Mask`、チャンク分割ペア表
  `gatedBand3SurfaceCandidatePairs` /
  `ambGatedBand3SurfaceCandidatePairs`（既存 `subset_block`
  機構、主は live must 条項・曖昧はセグメントで分割）、
  合成非空虚性定理 `gated_band3_surface_nonvacuous` /
  `amb_gated_band3_surface_nonvacuous` を追加。帯判定は既存の
  `surfaceOverflowTokenMask` と `surfaceBand3Mask` の AND で
  行い、df 2..5 非共有は `surfaceTokenMask` の AND=0、
  df 6..8 非共有は `surfaceBandMask` との AND=0、df 9..11
  非共有は `surfaceBand2Mask` との AND=0 で判定する。
  ヘッダと統計出力に `gatedBand3Surface=505/67` と残余を反映。
- `ga-lean/test_compiler29_k08.py` 新規、**24/24 PASS**
  （スライス定義、条項527・曖昧70不変、分割算術、compiler28
  残余とのペア単位一致、残余構成、形状、Lean ペア表の一致と
  順序、バケット、裁定の正確1回被覆、C/D スナップショット、
  ヘッダ、合成主／曖昧対照と陰性対照（df 2..5／df 6..8／
  df 9..11 共有の除外を含む）、生成器／sync `--check`）。
- 生成表を再生成し sync 済み:
  - semantic71: 3,304 行、SHA-256
    `94d393a9f83c742b92a3ad82ce7e0342f539475c8873aac60c07d44800cffc00`
  - normative71: 1,333 行、SHA-256
    `6bd225bdeae3b7ce7442d79ddeeaabba20c38800f58d672c7684368d8d8717bf`
    （系統A編集に伴う再生成。差分は仕様ハッシュ行のみ）
  - 主 Lean: 14,963 行、SHA-256
    `f1a59971b0fccc7d94ba3468e98e0e4de1c9e057e9ffbb213d817e81a060ca1c`
    （ヘッダ段落・宣言スナップショット 348/547/54/43/1=993
    更新を含む）
  - `extract_semantic71.py --check` PASS、`sync_generated_into_main.py
    --check` PASS。
- Lean コンパイル: semantic71 単体（3,304 行）を Lean 4.22.0
  `-j1` で実施し、exit 0・警告なし（実時間 18 分 05 秒）。
  主 Lean 単一ファイル全体コンパイルは未実施のまま。

## 並行編集（系統A）への追随

作業中に系統Aが仕様を編集した。仕様 SHA-256 は
`1e6670b894a360b48db08188b560a18c7b8d3a00d37a17f7109cc35af3c05687`
から `24815230ff6ec536d55164aef4cf68786366e94dd28c11770992c32d00f80d68`
へ変わった。差分は規範本文より後の変更履歴への1行追加
（K05 compiler29 の MayLeakAsm 表欠落是正の記録）のみ。
仕様本文は本系統では編集していない。

- 条項数は不変: 527（must 326 / mustNot 182 / may 12 /
  should 6 / shouldNot 1）、曖昧セグメント 70（ambProhib 24 /
  ambPermit 34 / ambDuty 5 / ambShould 7）、マーク付き
  セグメント内の曖昧形式 23。条項・セグメント本文は編集前後で
  機械的に同一、sdf も同一。
- 全チャネル・全スライス・分割計数が不変で、本スライスの
  ペア集合は編集前後で機械的に同一（主 新規0／消滅0、曖昧
  新規0／消滅0。他スライス・全チャネルも同様に新規0／消滅0を
  機械確認）。生成表の差分は本スライス追加分を除き
  仕様ハッシュ行のみ（normative71・semantic71 とも）。
  したがって追随裁定は不要だった。期待の緩和はしていない。
- 既存テストのピンは実測へ追随させた（compiler23/24/26/27/28 の
  ヘッダ残余 5035/828→4530/761、round10/11/12・compiler21/22 の
  ヘッダ窓 12000→14000、lean_split の行数・SHA・宣言数・private 数・
  globals 数・スケルトン数、round5 の宣言スナップショット）。

## 残る未裁定層

- ゲート外表層共有残余 主 **4,530** / 曖昧 **761**。正確には
  df 2..16 辞書トークンを共有しないペア。共有トークンの
  eligible-df 構成: 主は全 df>16 が 3,620、df>16 と
  eligible-df 0..1 の混在 189、全 eligible-df 0..1 が 721。
  曖昧は 641 / 21 / 99。eligible df は code-less 条項のみで
  数え、df0 トークンは coded 条項にのみ現れる。この構成は
  テストで固定した。次帯は df 17..（df 17 のみで主 +277 と
  跳ねるため、帯幅の見極めが要る）。
- 共有なし同一節 主 1,726 / 曖昧 391。
- 共有なし異節 主 46,086 / 曖昧 12,741（現行仕様実測）。
- thEmit 共有主 28（カテゴリとして）。
- 素のマーカーなし義務。
- マーク付きセグメント内の曖昧形式 23。
- may/should ペアリング。
- compiler22 同行スライスの Lean 列挙は未実施。
- compiler23／26／27／28／29 スライスは df 境界依存のまま。
- Lean 主単一ファイル全体コンパイル未実施。
- 義務矛盾不在は未証明。

## テスト結果（K08 系のみ。統合回帰は未実施）

全て緑（逐次実行）: round6 18/18、round7 22/22、round9 18/18、
round10 29/29、round11 27/27、round12 19/19、compiler12〜17
各 12/12、compiler18 11/11、compiler19 10/10、compiler20
11/11、compiler21 17/17、compiler22 14/14、compiler23 12/12、
compiler24 13/13、compiler26 15/15、compiler27 20/20、
compiler28 22/22、compiler29 24/24、lean_split PASS、
round5 20/20。

## 変更ファイル

- `ga-lean/extract_semantic71.py`（生成器取り込み）
- `ga-lean/test_compiler29_k08.py`（新規）
- `ga-lean/truesharp-7.1.0-rc1-semantic71-draft.lean`（再生成）
- `ga-lean/truesharp-7.1.0-rc1-normative71-draft.lean`（再生成、
  差分は仕様ハッシュ行のみ）
- `ga-lean/truesharp-7.1.0-rc1-lean4-all-draft.lean`（sync＋
  ヘッダ段落・宣言スナップショット更新）
- 既存テストのピン追随: `test_compiler23_k08.py`、
  `test_compiler24_k08.py`、`test_compiler26_k08.py`、
  `test_compiler27_k08.py`、`test_compiler28_k08.py`、
  `test_k08_round10_k08.py`、`test_k08_round11_k08.py`、
  `test_k08_round12_k08.py`、`test_compiler21_k08.py`、
  `test_compiler22_k08.py`、`test_compiler10_lean_split.py`、
  `test_k08_round5_lean_spec.py`
- 本報告 `reports/compiler29-k08.md`
