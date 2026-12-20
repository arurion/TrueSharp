# compiler37 K08（系統B）: ゲート外表層共有残余の df>54 帯・mustNot側coded残余を全件裁定し帯を完結

第三十五弾・系統B。未裁定層のうち、ゲート外表層共有
（gated shared-surface）残余（compiler36 後 主 1,261／曖昧 99）の
**mustNot側 coded「場合」残余**（現行仕様では `J:場合` df 68 共有）を
全件裁定して生成器（`ga-lean/extract_semantic71.py`）へ取り込み、
df>54 帯を完結させた。eligible-df0..1層 主721/曖昧99 は見送り。
確定矛盾はこのスライス内では 0。義務矛盾不在は未証明のままである。
GA／凍結／完了宣言なし。受け入れ31件には合算していない。
rc64 凍結版は触っていない（ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
を再確認済み）。ZIP 再梱包・push・統合回帰・STATUS/README 更新は
していない（統合担当）。系統A側（仕様本文・modify/・kit/）には
触っていない。

開始時点の基準: 仕様 SHA-256
`0e9a42036a40cf3dc30bddaa32dfc012d2127a725c146f021587b430f3fe2b56`
（compiler36 終了時点と同一）、条項 527（must 326 / mustNot 182 /
may 12 / should 6 / shouldNot 1）、曖昧セグメント 70
（ambProhib 24 / ambPermit 34 / ambDuty 5 / ambShould 7）、
マーク付きセグメント内の曖昧形式 23、ゲート外表層共有カテゴリ
主 6,833／曖昧 1,100。

## スライスの定義と分母

主ペア **540**（分母はゲート外表層共有カテゴリ主 6,833）:

- live・非 mention・非 historical の `must × mustNot`。
- df>54 の表層辞書トークン（現行仕様では `J:場合` df 68 の1語
  のみ）を共有する。
- df 2..54 表層トークンは共有しない。
- バッククォート対象トークンは共有しない。
- thEmit 診断コードは共有しない。
- **must側がバッククォート有り**（coded / code-less どちらも可）、
  **mustNot側がトークンなし かつ coded**
  （thEmit または thMention 非空）。coded 内訳は
  coded mustNotのみ 234 ＋ 両側 coded 306。

曖昧ペア **0**: 曖昧側では場合共有ペアは compiler34 の
両側バッククォート有り部分層で全件裁定済みであり、片側
トークンなしは曖昧 overflow チャネルであるため、曖昧リストは
ない。

本スライスは compiler36 残余（主 1,261／曖昧 99）のうち
df>54 トークンを共有するペアの mustNot側 coded 部分と
ペア単位で一致することをテストで機械検証した。帯の分割算術は
must有り/mustNotなし場合残余 主 1,015 = compiler36 475 ＋
本スライス 540、曖昧 0 = 0 ＋ 0。df>54 帯全体は
主 2,062 = compiler34 508 ＋ compiler35 539 ＋ compiler36 475 ＋
本スライス 540、曖昧 275 = 275 ＋ 0 ＋ 0 ＋ 0 で完結する。
全体の分割算術は
主 6,833 = compiler23 67 ＋ compiler26 627 ＋ compiler27 552 ＋
compiler28 552 ＋ compiler29 505 ＋ compiler30 577 ＋ compiler31
432 ＋ compiler32 403 ＋ compiler33 335 ＋ compiler34 508 ＋
compiler35 539 ＋ compiler36 475 ＋ 本スライス 540 ＋ 残余 721、
曖昧 1,100 =
95 ＋ 0 ＋ 86 ＋ 91 ＋ 67 ＋ 67 ＋ 17 ＋ 303 ＋ 0 ＋ 275 ＋ 0 ＋ 0 ＋ 0 ＋ 99。
所属は下端の df 境界依存のまま（共有トークンが df 54→55 を
跨ぐと df 39..54 層から入る。帯に上端はない）。

eligible-df0..1層 主721/曖昧99（df 0 のみ 671/74、残り 50/25）は
今回も見送った。一般形の列挙には df 0..1 表層辞書全体
（条項・セグメントに現れる 1,981 語）と行フィールドの新設という
表現変更が要り、大きなマスクの decide コストは semantic71 の
Lean コンパイル未完了状況へ直接乗るためである。

スライス形状: 主 must 80 条項、mustNot 8 群、条件クラス
[0, 0, 427, 113]、同行 0、同節 16。coded 側は mustのみ 0／
mustNotのみ 234／両側 306／どちらもなし 0。バッククォート形状は
must有り・mustNotなし 540。共有帯トークンは `J:場合` 540 のみ、
`K:グリフ` も共有するペア 0、複数共有（全共有トークン基準）10
（いずれも `J:場合` に eligible-df0..1 トークン1語が加わる形）。
重複セグメント 123=124、192=193、237=238、379=380、464=465 を
含む（件数はセグメント単位）。

## 裁定結果

前弾までの作法で全件読解・群裁定した。主 must 80 件を
8テーマ（lex_type 9 / selector 3 / scope_decl 11 /
resource_table 23 / phase_when 14 / stack_call 12 /
stab_modify 7 / diag_helper 1、条項番号範囲）に分け、mustNot 8 群を
バケット別小群に分割した。全小群・例外の根拠文が全メンバー条項を
名指しすることを機械照合した（主 名指し 540／欠落 0。テストが
正確1回被覆・例外所属・バケット分割・負例も機械検証する）。

- 主 **C = 4**（同一機構の相補・協調する両側）
- 主 **D = 536**（帯トークン `J:場合` だけを共有する
  別行為・別対象。うち10件は eligible-df0..1 トークン1語も共有）
- 曖昧 **0 ペア**
- **確定矛盾 = 0（このスライス内のみ）**

主 C の内訳: 使用部分単位の同点判定 122 と 141 curve_extreme
成分統合・413 左辺セレクタ抽出（非一意が TH067 になる
セレクタ抽出機構そのもの）、247 MayLeak オペランド保護
ローワリングと 212 静的に確定しない asm 効果の TH115
（既知 may-leak の相補処理）、78 TH070 非対応 UPEM と
496 輪郭項目欠落・不正・重複の TH004/TH067 化禁止
（診断分類の相補境界、発火条件は別。301 TH004 空和集合は
この群に含まれない）。

緊張点として個別確認し D としたもの（多くは相手が本スライス
外にある）: 121/123/124 同点候補と 164 SHP バッチ分割、
166 TH055 拘束なし基準点、301 セレクタ拘束算入/TH004、
326 when 頂点競合の順次加算、374 複合セレクタ TH032 は
下流・別のセレクタ診断で、追加キー選択・使用メンバー一致での
TH067・未使用側使用を認めるものではない。122 使用部分判定は
df 2..54 トークン共有、88/93 候補同一性と 133/144/146/151
厳密判定は must側トークンなしで群外。141 走査順依存と
246/251/261 決定論的スタック成分解析（`成分` も共有）、
166/301/326/374 は成分統合を走査順依存にしない。212 未知効果の
生成継続・未定義動作逃避と 252/254/259 決定論的スタック深度
解析、362 リーク配慮の引数配置、456 参照グリフ自動除去、
464/465 注釈欠落 TH104、500 範囲外 `point_index` の符号対応
PUSH 出力（未定義動作、`未定義動作` も共有）は別の機構・
インデックス領域で、確定しない asm 効果を未知のまま継続したり
未定義動作へ逃がしたりするものではない（198 は `未知` も共有）。
300 TH068 優先時の TH002 報告と 71/228/398/500 の他コード
診断優先順位（398/500 は `優先` も共有）、122 同点判定、
164 バッチ分割、166 TH055、301 TH004 は TH002 併記を要求せず、
157 TH068 停止の相手は must側トークンなしで群外。413 例外
アーム黙落と 164/307 バッチ分割、329 DELTAP 例外ペア
バッチ（`例外` も共有）、374 TH032 は stab 例外アームを
落とすものではない。496 輪郭項目の診断化けと 122 同点判定、
374 TH032、464/465 注釈欠落 TH104（`欠落` も共有）は別の
欠落領域である。

## 生成器・Lean 取り込み

- `ga-lean/extract_semantic71.py`:
  `gated_band7_mustnot_coded_surface_analysis` を追加し
  `generate()` へ配線。Lean 述語
  `gatedBand7MustNotCodedSurfaceConflictPair`（既存
  `surfaceBand7Mask` と `objTokenCount`・coded ゲートのみ、
  新規辞書・行フィールドなし）、チャンク分割ペア表
  `gatedBand7MustNotCodedSurfaceCandidatePairs`（既存
  `subset_block` 機構、live must 条項で分割。チャンク目標は
  前弾と同じ100。チャンク分割は証明形式のみを変える）、
  合成非空虚性定理
  `gated_band7_mustnot_coded_surface_nonvacuous` を追加
  （code-less must／coded mustNot で発火、両側 coded でも発火、
  must トークンなし→compiler35 述語、mustNot バッククォート
  有り→compiler34 述語、mustNot code-less→overflow／
  coded must なら compiler36 述語、df 2..54 各帯・thEmit・
  rare トークン共有で不発火、を含む）。
  帯判定は既存の `surfaceOverflowTokenMask` と
  `surfaceBand7Mask` の AND、df 2..54 非共有は
  `surfaceTokenMask`／`surfaceBandMask`〜`surfaceBand6Mask`
  との AND=0、must側バッククォート有り・mustNot側トークン
  なしは `objTokenCount`、mustNot側 coded は mustNot側
  `thEmit`/`thMention` 非空で判定する（must側 coded は不問）。
  ヘッダと統計出力に `gatedBand7MustNotCodedSurface=540/0`
  と残余を反映。取り込みはマスク／信号部分集合の定義追加
  として行ってあり、仕様最終状態で統合担当が再生成・sync
  できる。
- `ga-lean/test_compiler37_k08.py` 新規、**23/23 PASS**
  （スライス定義、条項527・曖昧70不変、分割算術、帯分割
  算術と帯完結算術、compiler36 残余とのペア単位一致、
  残余構成、形状、Lean ペア表の一致と順序、バケット、
  裁定の正確1回被覆と根拠文の全メンバー名指し（欠落0）、
  C/D スナップショット、ヘッダ、合成主対照と陰性対照
  （df 2..5／df 6..8／df 9..11／df 12..16／df 17..18／
  df 19..38／df 39..54 共有の除外、must側トークンなし・
  mustNot側バッククォート有り・mustNot側 code-less・
  共有 thEmit の除外、両側 coded の発火、曖昧リストなしを
  含む）、生成器／sync `--check`）。
  上記 23/23 は並行仕様編集（下記）前の実行で、生成器2件
  （semantic71・normative71）・sync の `--check` PASS を
  含む。
- 生成表を再生成し sync 済み（並行仕様編集前の仕様状態）:
  - semantic71: 7,225 行、SHA-256
    `d60fa3517347e8664f4956e9ed15dce3daf032beda31bb2b7ab22c8ffdd0bf64`
  - normative71: 1,333 行、SHA-256
    `729eb1b6ac23f15fddf705d9ec7f2fdb44988633a0fe49b5ae39ce8773068736`
    （本系統では再生成していない。差分なし）
  - 主 Lean: 18,977 行、SHA-256
    `cd253476d1421f33e865526448693dec5b5f90125a58e17bc6058b3232ade33f`
    （ヘッダ段落・宣言スナップショット 423/587/54/43/1=1108
    更新を含む）
- Lean コンパイル: semantic71 単体（7,225 行、SHA-256
  `d60fa351…bf64` 版）を Lean 4.22.0
  （`~/workspace/tools/lean/lean-4.22.0-linux/bin/lean`）で
  timeout 240 秒・仮想メモリ上限 4GB（`ulimit -v`）付きで
  試行したが、240 秒で timeout（exit 124、出力なし）となり
  未完了。したがって現行版のコンパイル成功は未確認である
  （前弾までは600秒 timeout 未完了・未実施）。統合担当が
  余裕のある環境で再実施すること。主 Lean 単一ファイル
  全体コンパイルも未実施のまま。

## 並行編集（系統A）への追随

作業中に系統Aが仕様を編集した。仕様 SHA-256 は
`0e9a42036a40cf3dc30bddaa32dfc012d2127a725c146f021587b430f3fe2b56`
から `767e475df3ae2b738be6ce93aebad5582ab2d33106d77ad91e5cea5ff8a86795`
へ変わった。条項数 527・曖昧セグメント 70・マーク付き
セグメント内の曖昧形式 23・帯トークンと sdf（`J:場合` 68、
`K:グリフ` 54）・本スライスのペア集合は編集前後で機械的に
同一（新規0／消滅0、順序含む。編集前に生成した Lean ペア表
リテラルと編集後の Python スライスが一致）であることを
確認した。したがって追随裁定は不要だった。生成表の差分は
仕様ハッシュ行のみであることも機械確認した
（semantic71 生成結果と現行表の diff はハッシュ行1行のみ）。
指示どおり生成表の再生成は統合側に残したため、現時点では
生成器2件の `--check` は stale（仕様ハッシュ行のみ）で、
sync `--check` は PASS（埋め込み表同士は一致）。統合担当は
仕様最終状態で再生成・sync し、主 Lean ハッシュと
lean_split ピンを追随させること（宣言数・行数は
ハッシュ行差分では変わらない見込みだが実測で確認すること）。
仕様本文は本系統では編集していない。

## 残る未裁定層

- ゲート外表層共有残余 主 **721** / 曖昧 **99**。正確には
  eligible-df0..1層のみ（df 2..54 辞書トークンも df>54
  トークンも共有せず、eligible-df0..1 表層トークンだけを
  共有するペア。df 0 のみ 主671/曖昧74）。Lean 列挙には
  df 0..1 表層辞書 1,981 語と行フィールドの新設が要る。
  df>54 帯は完結した。次候補は eligible 層の表現変更を
  伴う取り込みの費用対効果見極め、または別カテゴリ
  （共有なし同一節等）への移行。
- 共有なし同一節 主 1,726 / 曖昧 391。
- 共有なし異節 主 46,086 / 曖昧 12,741（現行仕様実測）。
- thEmit 共有主 28（カテゴリとして）。
- 素のマーカーなし義務。
- マーク付きセグメント内の曖昧形式 23。
- may/should ペアリング。
- compiler22 同行スライスの Lean 列挙は未実施。
- compiler23／26／27／28／29／30／31／32／33／34／35／36／37
  スライスは df 境界依存のまま（34〜37 は下端のみ）。
- Lean 主単一ファイル全体コンパイル未実施。
- 義務矛盾不在は未証明。

## テスト結果（K08 系のみ。統合回帰は未実施）

K08 回帰を逐次実行した。並行仕様編集前は新規
compiler37 23/23（生成器2件・sync `--check` PASS 含む）。
回帰全体では round6 18/18、round7 22/22、round9 18/18、
compiler12〜17 各 12/12、compiler18 11/11、compiler19 10/10、
compiler20 11/11、compiler34 25/25、compiler35 22/22 が緑。
ヘッダ成長で走査幅（20000字）不足になった
round10/11/12・compiler21/22/23/24/26/27/28/29/30/31/32/33 の
ヘッダ検査は走査幅を 26000 字へ広げて解消した（期待の緩和
ではない）。その後の再実行では上記各スイートとも残る FAIL は
並行仕様編集による生成器 `--check` stale（仕様ハッシュ行
のみ）の1件だけである（round10 28/29、round11 26/27、
round12 18/19、compiler21 16/17、compiler22 13/14、
compiler23 11/12、compiler24 12/13、compiler26 14/15、
compiler27 19/20、compiler28 21/22、compiler29 23/24、
compiler30 25/26、compiler31 27/28、compiler32 29/30、
compiler33 21/22、compiler36 22/23、compiler37 22/23。
いずれも他検査は全て PASS）。lean_split はピン追随後に
PASS（decls 899+46+343、衝突0）。round5 は 19/20 で、
残る FAIL は生成表の仕様 SHA 埋め込み stale のみ。
統合側の再生成・sync 後に全件緑になる見込みだが、
本系統では未確認として残す。
（既存テストのピン追随は実測値への追随のみ: ヘッダ残余
1261/99→721/99、ヘッダ走査幅 20000→26000、
lean_split の行数・SHA・宣言数・private 数・globals 数・
スケルトン数、round5 の宣言スナップショット。
期待の緩和ではない。compiler36 の歴史的算術・残余計算は
不変。）

## 変更ファイル

- `ga-lean/extract_semantic71.py`（生成器取り込み）
- `ga-lean/test_compiler37_k08.py`（新規）
- `ga-lean/truesharp-7.1.0-rc1-semantic71-draft.lean`（再生成）
- `ga-lean/truesharp-7.1.0-rc1-lean4-all-draft.lean`（sync＋
  ヘッダ段落・宣言スナップショット更新）
- 既存テストのピン追随: `test_compiler23_k08.py`、
  `test_compiler24_k08.py`、`test_compiler26_k08.py`、
  `test_compiler27_k08.py`、`test_compiler28_k08.py`、
  `test_compiler29_k08.py`、`test_compiler30_k08.py`、
  `test_compiler31_k08.py`、`test_compiler32_k08.py`、
  `test_compiler33_k08.py`、`test_compiler34_k08.py`、
  `test_compiler35_k08.py`、`test_compiler36_k08.py`
  （ヘッダ残余 1261/99→721/99。compiler36 の歴史的算術・
  残余計算は不変）、
  `test_k08_round10_k08.py`、`test_k08_round11_k08.py`、
  `test_k08_round12_k08.py`、`test_compiler21_k08.py`、
  `test_compiler22_k08.py`（ヘッダ走査幅 20000→26000。
  compiler23/24/26〜33 は残余ピンと走査幅の両方）、
  `test_compiler10_lean_split.py`（行数・SHA・宣言数・
  private 数・globals 数・スケルトン数）、
  `test_k08_round5_lean_spec.py`（宣言スナップショット）
- 本報告 `reports/compiler37-k08.md`
