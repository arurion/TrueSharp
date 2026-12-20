# compiler35 K08（系統B）: ゲート外表層共有残余の df>54 帯・must側トークンなし部分層を全件裁定

第三十三弾・系統B。未裁定層のうち、ゲート外表層共有
（gated shared-surface）残余（compiler34 後 主 2,275／曖昧 99）の
**df>54 帯の must側トークンなし部分層**（現行仕様では
`J:場合` df 68 共有）を選び、全件裁定して生成器
（`ga-lean/extract_semantic71.py`）へ取り込んだ。確定矛盾は
このスライス内では 0。義務矛盾不在は未証明のままである。
GA／凍結／完了宣言なし。受け入れ31件には合算していない。
rc64 凍結版は触っていない（ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
を再確認済み）。ZIP 再梱包・push・統合回帰・STATUS/README 更新は
していない（統合担当）。系統A側（modify/・kit/）・仕様本文には
触っていない。

開始時点の基準: 仕様 SHA-256
`f2790951e8f6cbf52009e929ba96adf350a32434fd690baeaf961ef981f07233`
（compiler34 終了時点と同一）、条項 527（must 326 / mustNot 182 /
may 12 / should 6 / shouldNot 1）、曖昧セグメント 70
（ambProhib 24 / ambPermit 34 / ambDuty 5 / ambShould 7）、
マーク付きセグメント内の曖昧形式 23、ゲート外表層共有カテゴリ
主 6,833／曖昧 1,100。

## スライス選定（実測）

候補を compiler34 残余（主 2,275／曖昧 99）で実測した。

- eligible-df 0..1 層: 主 721／曖昧 99（df 0 のみ 671／74、
  残り 50／25）。一般形の列挙には df 0..1 表層辞書全体
  （条項・セグメントに現れる 1,981 語）と行フィールドの新設という
  表現変更が要り、大きなマスクの decide コストは前弾で25分
  timeout未完了だった semantic71 の Lean コンパイルへ直接乗る。
  裁定量も主 must 67・mustNot 47 群と群数が多いため見送った。
- `J:場合` 共有の片側トークンなし残余: 主 1,554／曖昧 0。
  バッククォート有無の組合せは must有り/mustNotなし 1,015
  （must 80・mustNot 19）、mustなし/mustNot有り 182
  （must 32・mustNot 10）、両側なし 357（must 32・mustNot 19）。
  coded 組合せは mustのみ 665／mustNotのみ 432／両側 457。
  このうち **must側トークンなし部分層**（mustなし/mustNot有り
  182 ＋ 両側なし 357 ＝ 主 539／曖昧 0）は must 32 件・
  mustNot 29 群で、ペア数539でも裁定の読み量は1弾の規模に収まる。
  取り込みは既存 `surfaceBand7Mask` と行にある `objTokenCount`・
  `thEmit`/`thMention` ゲートだけで済み、表現変更なし。
  残りの must有り/mustNotなし 1,015 も同じゲートの補集合として
  次弾で coded 組合せ等により分割できる。

以上から must側トークンなし部分層を選んだ。df>54 帯は上端を
持たないため、将来 df>54 の辞書トークンが増えても新しい残余へは
落ちずこの帯へ入る（下端 df 54→55 の境界依存のみ）。

## スライスの定義と分母

主ペア **539**（分母はゲート外表層共有カテゴリ主 6,833）:

- live・非 mention・非 historical の `must × mustNot`。
- df>54 の表層辞書トークン（現行仕様では `J:場合` df 68 の1語
  のみ）を共有する。
- df 2..54 表層トークンは共有しない。
- バッククォート対象トークンは共有しない。
- thEmit 診断コードは共有しない。
- **must側がトークンなし**（バッククォート対象を持たない。
  mustNot側は有無どちらでもよい）、かつ少なくとも片側 coded
  （thEmit または thMention 非空。両側 code-less の
  トークンなし側ペアは overflow チャネル）。

曖昧ペア **0**: 曖昧側では場合共有ペアは compiler34 の
両側バッククォート有り部分層で全件裁定済みであり、片側
トークンなしは曖昧 overflow チャネルであるため、曖昧リストは
ない。

本スライスは compiler34 残余（主 2,275／曖昧 99）のうち
df>54 トークンを共有するペアの must側トークンなし部分と
ペア単位で一致することをテストで機械検証した。帯の分割算術は
主 1,554 = 本スライス 539 ＋ must有り/mustNotなし残余 1,015、
曖昧 0 = 0 ＋ 0。全体の分割算術は
主 6,833 = compiler23 67 ＋ compiler26 627 ＋ compiler27 552 ＋
compiler28 552 ＋ compiler29 505 ＋ compiler30 577 ＋ compiler31
432 ＋ compiler32 403 ＋ compiler33 335 ＋ compiler34 508 ＋
本スライス 539 ＋ 残余 1,736、曖昧 1,100 =
95 ＋ 0 ＋ 86 ＋ 91 ＋ 67 ＋ 67 ＋ 17 ＋ 303 ＋ 0 ＋ 275 ＋ 0 ＋ 99。
所属は下端の df 境界依存のまま（共有トークンが df 54→55 を
跨ぐと df 39..54 層から入る）。

スライス形状: 主 must 32 条項、mustNot 29 群、条件クラス
[0, 0, 491, 48]、同行 0、同節 48。coded 側は must のみ
190／mustNot のみ 198／両側 151／どちらもなし 0。
バッククォート形状は両側なし 357／mustなし・mustNot有り 182。
共有帯トークンは `J:場合` 539 のみ、`K:グリフ` も共有する
ペア 0、複数共有（全共有トークン基準）38。重複セグメント
123=124、133=134、146=147、433=434、448=449、477=478、
491=492 を含む（件数はセグメント単位）。

## 裁定結果

前弾までの作法で全件読解・群裁定した。主 must 32 件を
7テーマ（lex_type 4 / selector 11 / resource_table 2 /
phase_when 1 / stack_call 2 / stab_modify 7 / diag_helper 5、
条項番号範囲。scope_decl 範囲は本スライスでは空）に分け、
mustNot 29 群をバケット別小群に分割した。全小群・例外の
根拠文が全メンバー条項を名指しすることを機械照合した
（主 名指し 539／欠落 0。テストが正確1回被覆・例外所属・
バケット分割・負例も機械検証する）。

- 主 **C = 54**（同一機構の相補・協調する両側）
- 主 **D = 485**（帯トークン `J:場合` だけを共有する
  別行為・別対象）
- 曖昧 **0 ペア**
- **確定矛盾 = 0（このスライス内のみ）**

主 C の内訳: セレクタ抽出境界（88/93 候補辺・重複頂点閉包、
133/144/146/151 厳密判定・undetermined 処理、161 傾斜
エッジ同一規則と 121 同点処理・141 走査順非依存、
88/93/133/144/146/151 と 123/124 使用メンバー一致時の
TH067 非発火・413 左辺セレクタ TH004/TH067、148/510
TH067 曖昧停止と 97 候補切り詰め禁止・134 浮動小数点
近似結論変更禁止・496 輪郭項目欠落等の診断分類、
510 と 123/124）、算術ガード境界（390 Safe モード
シフトガード・394 ±1 除算早期返却と 212 TH115 未知効果
継続禁止）、循環境界（167 TH064 と 357 複数循環の順序
安定）、診断境界（513 TH070 と 496）、致命的エラー境界
（157/167/276/448/449/498/510/513 のエラー停止・診断
送出と 501 致命的エラー時の出力生成禁止）、TH073 境界
（448/449 参照無さ証明不能 TH073 停止と 507 prep/glyf
エラー結果の通常完了扱い禁止）。

緊張点として個別確認し D としたもの（多くは相手が本スライス
外にある）: 157 TH068 停止と 86 重複静的拘束 TH068／
冪等エイリアス TH203 禁止は thEmit TH068 共有、300
TH068 優先とも df 2..54 トークン共有でスライス外。
148/510 TH067 停止と 121 同点・141 走査順・413 左辺
セレクタ・497 ヒューリスティック選択禁止は df 2..54
トークン共有でスライス外。88/93 候補定義と 97 切り詰め
禁止、133/146 厳密判定と 134/147（同一セグメント）も
df 2..54 共有でスライス外。316 と 318、164/307 と
163/306、179 と 178、293 と 272 は df 2..54 または
バッククォート共有でスライス外。498 輪郭インデックス
TH044 優先と 73 tape インデックス TH044 禁止・50 動的
添字隣接アクセス禁止は別のインデックス領域。510
（選択で結果が変わる場合の TH067）と 123/124（使用
メンバー一致時は TH067 としない）は条件が排他的で矛盾
ではない。148（undetermined の TH067）と 496（輪郭項目
欠落等を TH067 へ化けさせない）は発火条件が異なる。
致命的エラー義務と 491/492 失敗時原子性は、部分出力を
認めるものではなく原子性機構は別（前弾までの読み）。
77 UPEM 除算オーバーフロー防止は 212 の未知効果処理とは
別機構。516 算術リファレンス一致・523 解像度変換は
相手の禁止を認めない。

## 生成器・Lean 取り込み

- `ga-lean/extract_semantic71.py`:
  `gated_band7_must_tokenless_surface_analysis` を追加し
  `generate()` へ配線。Lean 述語
  `gatedBand7MustTokenlessSurfaceConflictPair`（既存
  `surfaceBand7Mask` と `objTokenCount`・coded ゲートのみ、
  新規辞書・行フィールドなし）、チャンク分割ペア表
  `gatedBand7MustTokenlessSurfaceCandidatePairs`（既存
  `subset_block` 機構、live must 条項で分割。チャンク目標は
  前弾と同じ100: semantic71 の Lean コンパイルが前弾で
  25分 timeout 未完了だったため。チャンク分割は証明形式
  のみを変える）、合成非空虚性定理
  `gated_band7_must_tokenless_surface_nonvacuous` を追加。
  帯判定は既存の `surfaceOverflowTokenMask` と
  `surfaceBand7Mask` の AND、df 2..54 非共有は
  `surfaceTokenMask`／`surfaceBandMask`〜`surfaceBand6Mask`
  との AND=0、must側トークンなしは `objTokenCount = 0`、
  coded は `thEmit`/`thMention` 非空の OR で判定する。
  ヘッダと統計出力に `gatedBand7MustTokenlessSurface=539/0`
  と残余を反映。取り込みはマスク／信号部分集合の定義追加
  として行ってあり、仕様最終状態で統合担当が再生成・sync
  できる。
- `ga-lean/test_compiler35_k08.py` 新規、**22/22 PASS**
  （スライス定義、条項527・曖昧70不変、分割算術、帯分割
  算術、compiler34 残余とのペア単位一致、残余構成、形状、
  Lean ペア表の一致と順序、バケット、裁定の正確1回被覆と
  根拠文の全メンバー名指し（欠落0）、C/D スナップショット、
  ヘッダ、合成主対照と陰性対照（df 2..5／df 6..8／
  df 9..11／df 12..16／df 17..18／df 19..38／df 39..54
  共有の除外、must側バッククォート有り・両側 code-less・
  共有 thEmit の除外、曖昧リストなしを含む）、
  生成器／sync `--check`）。
- 生成表を再生成し sync 済み（下記「並行編集への追随」の
  系統A仕様編集後の再生成。差分は両表とも仕様ハッシュ行
  のみ）:
  - semantic71: 6,303 行、SHA-256
    `7e850716efb8bfd6ad5f4a115848ae9f3c58ab07a5e76f3e65f025902f187d21`
  - normative71: 1,333 行、SHA-256
    `0d5bc09c83190cc249dfdf4290421c9abb546ca4e86420d87b6e2c0caef63c49`
    （差分は仕様ハッシュ行のみ）
  - 主 Lean: 18,030 行、SHA-256
    `ef87085a2c42693dc8d0a873bf2a7025e29d9e283eff8aeacc7b6dd0058fb25f`
    （ヘッダ段落・宣言スナップショット 406/581/54/43/1=1085
    更新を含む）
  - `extract_semantic71.py --check` PASS、`sync_generated_into_main.py
    --check` PASS。
- Lean コンパイル: semantic71 単体（6,303 行、SHA-256
  `7e850716…7d21` 版）の Lean 4.22.0 `-j1`
  コンパイルは**未完了**。時間上限600秒（10分）で試行し
  timeout 打ち切り exit 124、出力なし（前弾は25分でも
  未完了）。したがって現行版のコンパイル成功は未確認
  であり、統合担当がメモリ・時間に余裕のある時点で
  再実施すること。主 Lean 単一ファイル全体コンパイルも
  未実施のまま。

## 並行編集（系統A）への追随

作業中に系統Aが仕様を編集した。仕様 SHA-256 は
`f2790951e8f6cbf52009e929ba96adf350a32434fd690baeaf961ef981f07233`
から `15f3281d36f97b60ea53cfe58f6db113bde6eee6f6958c89025b1290e170f5dd`
へ変わった。条項数 527・曖昧セグメント 70・マーク付き
セグメント内の曖昧形式 23・帯トークンと sdf（`J:場合` 68、
`K:グリフ` 54）・本スライスのペア集合は編集前後で機械的に
同一（新規0／消滅0、順序含む。編集前に生成した Lean ペア表
リテラルと編集後の Python スライスが一致）であることを
確認した。したがって追随裁定は不要だった。生成表
（semantic71・normative71）を再生成し sync し直した（差分は
両表とも仕様ハッシュ行のみ）。期待の緩和はしていない。
仕様本文は本系統では編集していない。統合担当は最終時点で
仕様ハッシュとペア集合を再確認し、仕様最終状態で最終
再生成・sync を行うこと。

## 残る未裁定層

- ゲート外表層共有残余 主 **1,736** / 曖昧 **99**。正確には
  df 2..54 辞書トークンを共有せず、両側バッククォート有りでも
  must側トークンなしでもない df>54 共有ペア。内訳は
  must有り/mustNotなし場合共有残余 主 1,015／曖昧 0
  （主は全件少なくとも片側 coded。must 80・mustNot 19）と
  eligible-df 0..1 層 主 721／曖昧 99（df 0 のみ 671／74。
  Lean 列挙には df 0..1 表層辞書 1,981 語と行フィールドの
  新設が要る）。次候補は must有り/mustNotなし残余の coded
  組合せ等による分割（coded mustのみ等の部分層は主500前後）、
  または eligible 層の表現変更を伴う取り込みの費用対効果
  見極め。
- 共有なし同一節 主 1,726 / 曖昧 391。
- 共有なし異節 主 46,086 / 曖昧 12,741（現行仕様実測）。
- thEmit 共有主 28（カテゴリとして）。
- 素のマーカーなし義務。
- マーク付きセグメント内の曖昧形式 23。
- may/should ペアリング。
- compiler22 同行スライスの Lean 列挙は未実施。
- compiler23／26／27／28／29／30／31／32／33／34／35 スライスは
  df 境界依存のまま（34・35 は下端のみ）。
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
compiler34 25/25、compiler35 22/22、lean_split PASS、
round5 20/20。
（既存テストのピン追随は実測値への追随のみ: ヘッダ残余
2275/99→1736/99、lean_split の行数・SHA・宣言数・
private 数・globals 数・スケルトン数、round5 の宣言
スナップショット。期待の緩和ではない。）

## 変更ファイル

- `ga-lean/extract_semantic71.py`（生成器取り込み）
- `ga-lean/test_compiler35_k08.py`（新規）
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
  `test_compiler33_k08.py`、`test_compiler34_k08.py`
  （ヘッダ残余 2275/99→1736/99。compiler34 の歴史的算術・
  残余計算は不変）、`test_compiler10_lean_split.py`
  （行数・SHA・宣言数・private 数・globals 数・
  スケルトン数）、`test_k08_round5_lean_spec.py`
  （宣言スナップショット）
- 本報告 `reports/compiler35-k08.md`
