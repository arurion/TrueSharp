# compiler34 K08（系統B）: ゲート外表層共有残余の df>54 帯・両側バッククォート有り部分層を全件裁定

第三十二弾・系統B。未裁定層のうち、ゲート外表層共有
（gated shared-surface）残余（compiler33 後 主 2,783／曖昧 374）の
**df>54 帯の両側バッククォート有り部分層**（現行仕様では
`J:場合` df 68 共有）を選び、全件裁定して生成器
（`ga-lean/extract_semantic71.py`）へ取り込んだ。確定矛盾は
このスライス内では 0。義務矛盾不在は未証明のままである。
GA／凍結／完了宣言なし。受け入れ31件には合算していない。
rc64 凍結版は触っていない（ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
を再確認済み）。ZIP 再梱包・push・統合回帰・STATUS/README 更新は
していない（統合担当）。K05 系ファイル（modify/・kit/）・仕様本文には
触っていない。

開始時点の基準: 仕様 SHA-256
`3d62690c433b933f33ec7100edbb1a0de729aef311d3eea78097de1541dc3e6d`
（compiler33 終了時点と同一）、条項 527（must 326 / mustNot 182 /
may 12 / should 6 / shouldNot 1）、曖昧セグメント 70
（ambProhib 24 / ambPermit 34 / ambDuty 5 / ambShould 7）、
マーク付きセグメント内の曖昧形式 23、ゲート外表層共有カテゴリ
主 6,833／曖昧 1,100。

## スライス選定（実測）

候補2案を compiler33 残余（主 2,783／曖昧 374）で実測した。

- eligible-df 0..1 層: 主 721／曖昧 99（df 0 のみ 671／74、
  残り 50／25）。共有トークンは53語のみだが、一般形の列挙には
  df 0..1 表層辞書全体（条項・セグメントに現れる 1,981 語）と
  行フィールドの新設という表現変更が要る。大きなマスクの
  decide コストは、前弾で OOM kill された semantic71 の
  Lean コンパイルへ直接乗る。裁定量も主 must 67・mustNot 47 群、
  曖昧 28 セグメント・条項71と群数が多い。
- `J:場合` 共有残余: 主 2,062／曖昧 275。両側バッククォート
  有り部分は主 508／曖昧 275（計783）、片側トークンなし残余は
  主 1,554／曖昧 0（主は全件少なくとも片側 coded、曖昧の
  片側トークンなしは曖昧 overflow チャネル側）。両側
  バッククォート有り部分は主 mustNot 10 群・曖昧 10 セグメント
  しかなく、ペア数783でも裁定の読み量は1弾の規模に収まる。
  取り込みは既存 overflow マスク内の新マスク
  `surfaceBand7Mask`（df>54、上端なし）と行にある
  `objTokenCount` ゲートだけで済み、表現変更なし。

以上から後者を選んだ。df>54 帯は上端を持たないため、将来
df>54 の辞書トークンが増えても新しい残余へは落ちずこの帯へ
入る（下端 df 54→55 の境界依存のみ）。

## スライスの定義と分母

主ペア **508**（分母はゲート外表層共有カテゴリ主 6,833）:

- live・非 mention・非 historical の `must × mustNot`。
- df>54 の表層辞書トークン（現行仕様では `J:場合` df 68 の1語
  のみ）を共有する。
- df 2..54 表層トークンは共有しない。
- バッククォート対象トークンは共有しない。
- thEmit 診断コードは共有しない。
- **両側がバッククォート有り**（バッククォート対象を持つ）。

曖昧ペア **275**: 非 historical セグメント × live 反対モダリティ
条項で同条件。曖昧側では場合共有ペアは全件両側バッククォート
有りであり（片側トークンなしは曖昧 overflow チャネル）、
本スライスが曖昧 df>54 帯の全件である。

本スライスは compiler33 残余（主 2,783／曖昧 374）のうち
df>54 トークンを共有するペアの両側バッククォート有り部分と
ペア単位で一致することをテストで機械検証した。帯の分割算術は
主 2,062 = 本スライス 508 ＋ 片側トークンなし残余 1,554、
曖昧 275 = 275 ＋ 0。全体の分割算術は
主 6,833 = compiler23 67 ＋ compiler26 627 ＋ compiler27 552 ＋
compiler28 552 ＋ compiler29 505 ＋ compiler30 577 ＋ compiler31
432 ＋ compiler32 403 ＋ compiler33 335 ＋ 本スライス 508 ＋
残余 2,275、曖昧 1,100 =
95 ＋ 0 ＋ 86 ＋ 91 ＋ 67 ＋ 67 ＋ 17 ＋ 303 ＋ 0 ＋ 275 ＋ 99。
所属は下端の df 境界依存のまま（共有トークンが df 54→55 を
跨ぐと df 39..54 層から入る）。

スライス形状: 主 must 80 条項、mustNot 10 群、条件クラス
[0, 0, 425, 83]、同行 0、同節 7。coded 側は must のみ
168／mustNot のみ 77／両側 142／どちらもなし 121。共有帯
トークンは `J:場合` 508 のみ、`K:グリフ` も共有するペア 0、
複数共有（全共有トークン基準）75。曖昧は 10 セグメント
（ambProhib 236／ambPermit 22／ambDuty 9／ambShould 8）・
条項 89、条項側 coded 153、複数共有 3。重複セグメント
192=193、237=238、379=380、464=465 を含む（件数は
セグメント単位）。

## 裁定結果

前弾までの作法で全件読解・群裁定した。主 must 80 件を
8テーマ（lex_type 9 / selector 3 / scope_decl 11 /
resource_table 23 / phase_when 14 / stack_call 12 /
stab_modify 7 / diag_helper 1、条項番号範囲）に分け、
mustNot 10 群をバケット別小群に分割し、曖昧条項 89 件も
同じ8テーマ（11/5/12/24/16/12/7/2）で曖昧 10 セグメントを
分割した。全小群・例外の根拠文が全メンバー条項を名指しする
ことを機械照合した（主 名指し 508／欠落 0、曖昧 名指し
275／欠落 0。テストが正確1回被覆・例外所属・バケット分割・
負例も機械検証する）。

- 主 **C = 3**（同一機構の相補・協調する両側）
- 主 **D = 505**（帯トークン `J:場合` だけを共有する
  別行為・別対象）
- 曖昧 **C = 3 / D = 272**
- **確定矛盾 = 0（このスライス内のみ）**

主 C: 247 MayLeakAsm ローワリング（スタック順序破壊防止）と
82 unsafe/asm 非0/1値の通常意味論への影響禁止、316
`[PreserveNativeOutlines]` コード生成調整と 318 MDRP/MIRP
丸め・最小距離ビットゼロ、475 stab・既存 maxStorage 共存
TH073 停止と 507 prep/glyf エラー結果の通常完了扱い禁止。
曖昧 C: 475 TH073 停止と amb 54/55/57 keep-append/replace
TH073 不能読みの対（3件）。

緊張点として個別確認し D としたもの（多くは相手が本スライス
外にある）: 70/71 tape 要素アクセス動的式・TH044 優先順位と
73 動的インデックス TH044 禁止は `tape` バッククォート共有で
スライス外、39 tape 長 TH044・398 stab interval TH044・500
point_index TH044 は tape インデックス以外の定数要求文脈。
364 fpgm asm GS リーク根絶と 82 は `asm` 共有でスライス外、
214 unsafe RawPoints 優先・259/261 asm 深度追跡は通常意味論
への影響を認めない。122 同点判定・326 TH203 when 警告と 86
重複静的拘束 TH068／冪等エイリアス TH203 禁止は
`.Inner`/`.Outer` 共有・thEmit TH203 共有でスライス外、
166 基準点拘束・301 輪郭拘束算入は静的拘束の重複ではない。
164/307 SHP バッチ分割と 163/306 非代表点数0の
SLOOP/SHP 出力禁止は `SLOOP`/`SHP` 共有でスライス外。
179 void 暗黙 return と 178 戻り値整合性 TH021 は `return`
共有、293 isFixedPitch ゼロ幅算入と 272 ゼロ幅 TH201 抑制は
`metrics` 共有でスライス外。317（318 の must 双子）は
df 2..54 トークン共有で前層。337 Unknown 分類不変は
区間解析で分類を変えるメンバーなし。amb 12 ゼロ多相形・
amb 23 兄弟 tape 再宣言・amb 31 loca 形式選択・amb 32
schrage リーフ版・amb 38 グリフ名長 TH043 は相手の禁止を
免除しない。amb 57 に対する 456 自動除去、amb 64/66 に
対する 464/465 注釈必須は `glyph_instr`/`decl`
バッククォート共有でスライス外。

## 生成器・Lean 取り込み

- `ga-lean/extract_semantic71.py`: `gated_band7_surface_analysis`
  を追加し `generate()` へ配線。df>54 帯辞書
  `surface_band7_tokens`（`codeless_analysis`、df 2..5 辞書と
  band〜band6 と合わせて df>=2 の全辞書トークンを分割）、
  Lean 述語 `gatedBand7SurfaceConflictPair` /
  `ambGatedBand7SurfaceConflictPair`（既存 overflow マスク内の
  新マスク `surfaceBand7Mask` と `objTokenCount` ゲートのみ、
  新規辞書・行フィールドなし）、チャンク分割ペア表
  `gatedBand7SurfaceCandidatePairs` /
  `ambGatedBand7SurfaceCandidatePairs`（既存 `subset_block`
  機構、主は live must 条項・曖昧はセグメントで分割。
  チャンク目標は前弾の150より小さい100: semantic71 の
  Lean コンパイルが前弾で OOM kill・未完了だったため。
  チャンク分割は証明形式のみを変える）、合成非空虚性定理
  `gated_band7_surface_nonvacuous` /
  `amb_gated_band7_surface_nonvacuous` を追加。帯判定は
  既存の `surfaceOverflowTokenMask` と `surfaceBand7Mask` の
  AND、df 2..54 非共有は `surfaceTokenMask`／
  `surfaceBandMask`〜`surfaceBand6Mask` との AND=0、
  両側バッククォート有りは `objTokenCount != 0` の AND で
  判定する。ヘッダと統計出力に
  `gatedBand7Surface=508/275` と残余を反映。取り込みは
  マスク／信号部分集合の定義追加として行ってあり、仕様
  最終状態で統合担当が再生成・sync できる。
- `ga-lean/test_compiler34_k08.py` 新規、**25/25 PASS**
  （スライス定義、条項527・曖昧70不変、分割算術、帯分割
  算術、compiler33 残余とのペア単位一致、残余構成、形状、
  Lean ペア表の一致と順序、バケット、裁定の正確1回被覆と
  根拠文の全メンバー名指し（欠落0）、C/D スナップショット、
  ヘッダ、合成主・曖昧対照と陰性対照（df 2..5／df 6..8／
  df 9..11／df 12..16／df 17..18／df 19..38／df 39..54
  共有の除外、片側トークンなし・共有バッククォート・
  共有 thEmit の除外を含む）、生成器／sync `--check`）。
- 生成表を再生成し sync 済み（下記「並行編集への追随」の
  系統A仕様編集後の再生成。差分は両表とも仕様ハッシュ行
  のみ）:
  - semantic71: 5,871 行、SHA-256
    `382aca9e82c186af0eeaa9b70759f1f6461972723a8f71e5703a4a4d7261a2bc`
  - normative71: 1,333 行、SHA-256
    `513d5576268b3296fac92241eb3249622ba7b4c3de20c6fa426cc0333833a98a`
    （差分は仕様ハッシュ行のみ）
  - 主 Lean: 17,583 行、SHA-256
    `bb82002eb0e3c82fafd1fd6ed17d60e26c643b71be6c460932888b1fd8e989f2`
    （ヘッダ段落・宣言スナップショット 397/578/54/43/1=1073
    更新を含む）
  - `extract_semantic71.py --check` PASS、`sync_generated_into_main.py
    --check` PASS。
- Lean コンパイル: semantic71 単体（5,871 行、SHA-256
  `382aca9e…a2bc` 版）の Lean 4.22.0 `-j1` コンパイルは
  **未完了**。チャンク目標100で試行したが、25分
  （timeout 1500秒）で打ち切り exit 124、出力なし。
  途中経過では約17分時点で RSS 約1.95GB まで増え、
  OOM kill には至らなかったが、完了は確認できていない。
  したがって現行版のコンパイル成功は未確認であり、統合
  担当がメモリ・時間に余裕のある時点で再実施すること。
  主 Lean 単一ファイル全体コンパイルも未実施のまま。

## 並行編集（系統A）への追随

作業中に系統Aが仕様を編集した。仕様 SHA-256 は
`3d62690c433b933f33ec7100edbb1a0de729aef311d3eea78097de1541dc3e6d`
から `f2790951e8f6cbf52009e929ba96adf350a32434fd690baeaf961ef981f07233`
へ変わった。条項数 527・曖昧セグメント 70・マーク付き
セグメント内の曖昧形式 23・帯トークンと sdf（`J:場合` 68、
`K:グリフ` 54）・全チャネル／全スライス計数は不変で、
本スライスのペア集合は編集前後で機械的に同一（新規0／
消滅0、順序含む。編集前に生成した Lean ペア表リテラルと
編集後の Python スライスが一致）であることを確認した。
したがって追随裁定は不要だった。生成表（semantic71・
normative71）を再生成し sync し直した（差分は両表とも
仕様ハッシュ行のみ）。期待の緩和はしていない。仕様本文は
本系統では編集していない。統合担当は最終時点で仕様
ハッシュとペア集合を再確認し、仕様最終状態で最終再生成・
sync を行うこと。

## 残る未裁定層

- ゲート外表層共有残余 主 **2,275** / 曖昧 **99**。正確には
  df 2..54 辞書トークンを共有せず、df>54 トークン共有かつ
  両側バッククォート有りでもないペア。内訳は片側
  トークンなし場合共有残余 主 1,554／曖昧 0（主は全件
  少なくとも片側 coded。coded 組合せは must のみ 665／
  mustNot のみ 432／両側 457、バッククォート有り側は
  must のみ 1,015／mustNot のみ 182／どちらもなし 357）と
  eligible-df 0..1 層 主 721／曖昧 99（df 0 のみ 671／74、
  残り 50／25。Lean 列挙には df 0..1 表層辞書 1,981 語と
  行フィールドの新設が要る）。次候補は片側トークンなし
  場合残余の coded 組合せ等による分割、または eligible
  層の表現変更を伴う取り込みの費用対効果見極め。
- 共有なし同一節 主 1,726 / 曖昧 391。
- 共有なし異節 主 46,086 / 曖昧 12,741（現行仕様実測）。
- thEmit 共有主 28（カテゴリとして）。
- 素のマーカーなし義務。
- マーク付きセグメント内の曖昧形式 23。
- may/should ペアリング。
- compiler22 同行スライスの Lean 列挙は未実施。
- compiler23／26／27／28／29／30／31／32／33／34 スライスは
  df 境界依存のまま（34 は下端のみ）。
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
compiler34 25/25、lean_split PASS、round5 20/20。
（既存テストのピン追随は実測値への追随のみ: ヘッダ残余
2783/374→2275/99、round11／12 の main ヘッダ窓
20000→24000（ヘッダ伸長）、lean_split の行数・SHA・宣言数・
private 数・globals 数・スケルトン数、round5 の宣言
スナップショット。期待の緩和ではない。）

## 変更ファイル

- `ga-lean/extract_semantic71.py`（生成器取り込み）
- `ga-lean/test_compiler34_k08.py`（新規）
- `ga-lean/truesharp-7.1.0-rc1-semantic71-draft.lean`（再生成）
- `ga-lean/truesharp-7.1.0-rc1-normative71-draft.lean`（再生成、
  差分は仕様ハッシュ行のみ）
- `ga-lean/truesharp-7.1.0-rc1-lean4-all-draft.lean`（sync＋
  ヘッダ段落・宣言スナップショット更新）
- 既存テストのピン追随: `test_compiler23_k08.py`、
  `test_compiler24_k08.py`、`test_compiler26_k08.py`、
  `test_compiler27_k08.py`、`test_compiler28_k08.py`、
  `test_compiler29_k08.py`、`test_compiler30_k08.py`、
  `test_compiler31_k08.py`、`test_compiler32_k08.py`、
  `test_compiler33_k08.py`（ヘッダ残余 2783/374→2275/99。
  compiler33 の歴史的算術・残余計算は不変）、
  `test_k08_round11_k08.py`、`test_k08_round12_k08.py`
  （main ヘッダ窓 20000→24000）、
  `test_compiler10_lean_split.py`（行数・SHA・宣言数・
  private 数・globals 数・スケルトン数）、
  `test_k08_round5_lean_spec.py`（宣言スナップショット）
- 本報告 `reports/compiler34-k08.md`
