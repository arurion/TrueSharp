# compiler36 K08（系統B）: ゲート外表層共有残余の df>54 帯・coded mustのみ部分層を全件裁定

第三十四弾・系統B。未裁定層のうち、ゲート外表層共有
（gated shared-surface）残余（compiler35 後 主 1,736／曖昧 99）の
**df>54 帯・must有り/mustNotなし「場合」残余の coded mustのみ
部分層**（現行仕様では `J:場合` df 68 共有）を選び、全件裁定して
生成器（`ga-lean/extract_semantic71.py`）へ取り込んだ。確定矛盾は
このスライス内では 0。義務矛盾不在は未証明のままである。
GA／凍結／完了宣言なし。受け入れ31件には合算していない。
rc64 凍結版は触っていない（ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
を再確認済み）。ZIP 再梱包・push・統合回帰・STATUS/README 更新は
していない（統合担当）。系統A側（modify/・kit/）・仕様本文には
触っていない。

開始時点の基準: 仕様 SHA-256
`15f3281d36f97b60ea53cfe58f6db113bde6eee6f6958c89025b1290e170f5dd`
（compiler35 終了時点と同一）、条項 527（must 326 / mustNot 182 /
may 12 / should 6 / shouldNot 1）、曖昧セグメント 70
（ambProhib 24 / ambPermit 34 / ambDuty 5 / ambShould 7）、
マーク付きセグメント内の曖昧形式 23、ゲート外表層共有カテゴリ
主 6,833／曖昧 1,100。

## スライス選定（実測）

候補を compiler35 残余（主 1,736／曖昧 99）で実測した。

- eligible-df 0..1 層: 主 721／曖昧 99（df 0 のみ 671／74、
  残り 50／25）。一般形の列挙には df 0..1 表層辞書全体
  （条項・セグメントに現れる 1,981 語）と行フィールドの新設という
  表現変更が要り、大きなマスクの decide コストは前弾で600秒
  timeout未完了だった semantic71 の Lean コンパイルへ直接乗る。
  表現変更が Lean 未完了状況をさらに重くするため、今回も見送った。
- must有り/mustNotなし「場合」残余: 主 1,015／曖昧 0
  （must 80・mustNot 19）。coded 組合せは coded mustのみ 475
  （must 46・mustNot 11）、coded mustNotのみ 234、両側 coded 306
  で、mustNot側 coded の残余は 540（mustNot 8 群）。このうち
  **coded mustのみ部分層 主 475／曖昧 0** はペア数・群数とも
  1弾の規模に収まり、取り込みは既存 `surfaceBand7Mask` と行にある
  `objTokenCount`・`thEmit`/`thMention` ゲートだけで済み、
  表現変更なし。残りの mustNot側 coded 540 も同じゲートの補集合
  として次弾でそのまま裁定できる。

以上から coded mustのみ部分層を選んだ。df>54 帯は上端を
持たないため、将来 df>54 の辞書トークンが増えても新しい残余へは
落ちずこの帯へ入る（下端 df 54→55 の境界依存のみ）。

## スライスの定義と分母

主ペア **475**（分母はゲート外表層共有カテゴリ主 6,833）:

- live・非 mention・非 historical の `must × mustNot`。
- df>54 の表層辞書トークン（現行仕様では `J:場合` df 68 の1語
  のみ）を共有する。
- df 2..54 表層トークンは共有しない。
- バッククォート対象トークンは共有しない。
- thEmit 診断コードは共有しない。
- **must側がバッククォート有りかつ coded**（thEmit または
  thMention 非空）、**mustNot側がトークンなしかつ code-less**
  （thEmit・thMention とも空）。

曖昧ペア **0**: 曖昧側では場合共有ペアは compiler34 の
両側バッククォート有り部分層で全件裁定済みであり、片側
トークンなしは曖昧 overflow チャネルであるため、曖昧リストは
ない。

本スライスは compiler35 残余（主 1,736／曖昧 99）のうち
df>54 トークンを共有するペアの coded mustのみ部分と
ペア単位で一致することをテストで機械検証した。帯の分割算術は
must有り/mustNotなし場合残余 主 1,015 = 本スライス 475 ＋
mustNot側 coded 残余 540（coded mustNotのみ 234 ＋ 両側 coded
306）、曖昧 0 = 0 ＋ 0。全体の分割算術は
主 6,833 = compiler23 67 ＋ compiler26 627 ＋ compiler27 552 ＋
compiler28 552 ＋ compiler29 505 ＋ compiler30 577 ＋ compiler31
432 ＋ compiler32 403 ＋ compiler33 335 ＋ compiler34 508 ＋
compiler35 539 ＋ 本スライス 475 ＋ 残余 1,261、曖昧 1,100 =
95 ＋ 0 ＋ 86 ＋ 91 ＋ 67 ＋ 67 ＋ 17 ＋ 303 ＋ 0 ＋ 275 ＋ 0 ＋ 0 ＋ 99。
所属は下端の df 境界依存のまま（共有トークンが df 54→55 を
跨ぐと df 39..54 層から入る）。

スライス形状: 主 must 46 条項、mustNot 11 群、条件クラス
[0, 0, 456, 19]、同行 0、同節 19。coded 側は mustのみ 475／
mustNotのみ 0／両側 0／どちらもなし 0。バッククォート形状は
must有り・mustNotなし 475。共有帯トークンは `J:場合` 475 のみ、
`K:グリフ` も共有するペア 0、複数共有（全共有トークン基準）0。
重複セグメント 192=193、237=238、379=380、464=465、491=492 を
含む（件数はセグメント単位）。

## 裁定結果

前弾までの作法で全件読解・群裁定した。主 must 46 件を
8テーマ（lex_type 5 / selector 1 / scope_decl 5 /
resource_table 14 / phase_when 7 / stack_call 8 / stab_modify 5 /
diag_helper 1、条項番号範囲）に分け、mustNot 11 群をバケット別
小群に分割した。全小群・例外の根拠文が全メンバー条項を名指し
することを機械照合した（主 名指し 475／欠落 0。テストが正確1回
被覆・例外所属・バケット分割・負例も機械検証する）。

- 主 **C = 32**（同一機構の相補・協調する両側）
- 主 **D = 443**（帯トークン `J:場合` だけを共有する
  別行為・別対象）
- 曖昧 **0 ペア**
- **確定矛盾 = 0（このスライス内のみ）**

主 C の内訳: 正規配置境界（228 Storage 上限診断・237/238
スクラッチスロット互いに素割当と 223 列挙外配置変更禁止。
いずれも 5.2 節の正規割当手順の一部）、致命的エラー境界
（28/39/70/78/166/198/218/228/241/251/252/261/262/263/264/
277/288/301/324/349/374/379/380/398/464/465/475 の致命的診断
送出・診断優先順位・エラー停止義務と 501 致命的エラー時の
出力生成禁止、326 TH203 警告＋順次加算・404 TH238 警告は
同規則の警告のみ境界）。

緊張点として個別確認し D としたもの（多くは相手が本スライス
外にある）: 50 動的添字隣接アクセス禁止と 70 tape 要素アクセス
の定数文脈 TH044、237/238 `arr[idx]` 用スクラッチ、500 範囲外
`point_index` の符号対応 PUSH 出力（未定義動作）は別の
インデックス領域で、黙った隣接アクセスを認めるものではない。
97 候補切り詰め禁止・134 浮動小数点近似結論変更禁止・147
推定値の近さによる undetermined 禁止と 166 TH055・301
セレクタ拘束算入/TH004・326 when 頂点競合・374 TH032 は
下流のセレクタ義務で切り詰め・近似を認めず、厳密判定の相手
133/146/151 と TH067 の相手 148/510 は df 2..54 共有または
must側トークンなしでスライス外。223 配置自由と 192/193/239
Dead 関数除外、307/329 バッチ分割、311/312/364/371
RestoreDefaultGS 挿入、362 引数逆順配置、410 lerp32 ヘルパ
呼出は規定された生成規則で列挙外の配置選択ではない。333
未知書き込みの S・診断安定と 246 決定論的 fpgm 解析、
251/252/261 決定論的スタック深度、362 リーク/CLEAR 伝播は
区間解析で Unknown 分類を変えるものではない。357 複数循環時
TH019 位置安定と 39/71/214/324/398/500 診断優先順位、246
トポロジカル順解析、326 ソース順順次加算は走査順・宣言順で
位置を変えるものではなく、167 TH064 の相手はスライス外。
491/492 失敗時原子性と 78/218/475 等のエラー停止義務は
部分出力を認めるものではなく原子性機構は別（前弾までの読み）。
497 ヒューリスティック候補選択禁止と 166/301/326/374 は
候補を恣意的に選ぶものではなく、148/510 はスライス外。

## 生成器・Lean 取り込み

- `ga-lean/extract_semantic71.py`:
  `gated_band7_must_coded_only_surface_analysis` を追加し
  `generate()` へ配線。Lean 述語
  `gatedBand7MustCodedOnlySurfaceConflictPair`（既存
  `surfaceBand7Mask` と `objTokenCount`・coded ゲートのみ、
  新規辞書・行フィールドなし）、チャンク分割ペア表
  `gatedBand7MustCodedOnlySurfaceCandidatePairs`（既存
  `subset_block` 機構、live must 条項で分割。チャンク目標は
  前弾と同じ100: semantic71 の Lean コンパイルが前弾で
  600秒 timeout 未完了だったため。チャンク分割は証明形式
  のみを変える）、合成非空虚性定理
  `gated_band7_must_coded_only_surface_nonvacuous` を追加。
  帯判定は既存の `surfaceOverflowTokenMask` と
  `surfaceBand7Mask` の AND、df 2..54 非共有は
  `surfaceTokenMask`／`surfaceBandMask`〜`surfaceBand6Mask`
  との AND=0、must側バッククォート有り・mustNot側トークン
  なしは `objTokenCount`、coded mustのみは must側
  `thEmit`/`thMention` 非空かつ mustNot側両方空で判定する。
  ヘッダと統計出力に `gatedBand7MustCodedOnlySurface=475/0`
  と残余を反映。取り込みはマスク／信号部分集合の定義追加
  として行ってあり、仕様最終状態で統合担当が再生成・sync
  できる。
- `ga-lean/test_compiler36_k08.py` 新規、**23/23 PASS**
  （スライス定義、条項527・曖昧70不変、分割算術、帯分割
  算術、compiler35 残余とのペア単位一致、残余構成、形状、
  Lean ペア表の一致と順序、バケット、裁定の正確1回被覆と
  根拠文の全メンバー名指し（欠落0）、C/D スナップショット、
  ヘッダ、合成主対照と陰性対照（df 2..5／df 6..8／
  df 9..11／df 12..16／df 17..18／df 19..38／df 39..54
  共有の除外、must側トークンなし・mustNot側バッククォート
  有り・must側 code-less・mustNot側 coded・共有 thEmit の
  除外、曖昧リストなしを含む）、生成器／sync `--check`）。
- 生成表を再生成し sync 済み（下記「並行編集への追随」の
  系統A仕様編集後の再生成。差分は両表とも仕様ハッシュ行
  のみ）:
  - semantic71: 6,744 行、SHA-256
    `a97c58e9a6be7b6b61f432946670230c1543af00d5aa0d6032f9c8f3dc6f4354`
  - normative71: 1,333 行、SHA-256
    `729eb1b6ac23f15fddf705d9ec7f2fdb44988633a0fe49b5ae39ce8773068736`
    （差分は仕様ハッシュ行のみ）
  - 主 Lean: 18,484 行、SHA-256
    `9d4874768470e234b9c9a4206f4f0b9a839ebabebc28b06ff00c0a20400dcafa`
    （ヘッダ段落・宣言スナップショット 414/584/54/43/1=1096
    更新を含む）
  - `extract_semantic71.py --check` PASS、`sync_generated_into_main.py
    --check` PASS。
- Lean コンパイル: semantic71 単体（6,744 行、SHA-256
  `a97c58e9…4354` 版）のコンパイルは**未実施**。この作業
  セッションでは `lean` バイナリが PATH 上になく配置も
  見つからなかったため試行できなかった。したがって現行版の
  コンパイル成功は未確認であり（前弾は600秒 timeout で
  未完了）、統合担当が lean のある環境で再実施すること。
  主 Lean 単一ファイル全体コンパイルも未実施のまま。

## 並行編集（系統A）への追随

作業中に系統Aが仕様を編集した。仕様 SHA-256 は
`15f3281d36f97b60ea53cfe58f6db113bde6eee6f6958c89025b1290e170f5dd`
から `0e9a42036a40cf3dc30bddaa32dfc012d2127a725c146f021587b430f3fe2b56`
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

- ゲート外表層共有残余 主 **1,261** / 曖昧 **99**。正確には
  df 2..54 辞書トークンを共有せず、両側バッククォート有りでも
  must側トークンなしでも coded mustのみでもない df>54 共有
  ペア。内訳は mustNot側 coded 場合共有残余 主 540／曖昧 0
  （coded mustNotのみ 234 ＋ 両側 coded 306。mustNot 8 群）と
  eligible-df 0..1 層 主 721／曖昧 99（df 0 のみ 671／74。
  Lean 列挙には df 0..1 表層辞書 1,981 語と行フィールドの
  新設が要る）。次候補は mustNot側 coded 残余 540/0 の全件
  裁定（これで df>54 帯が完結）、または eligible 層の表現変更を
  伴う取り込みの費用対効果見極め。
- 共有なし同一節 主 1,726 / 曖昧 391。
- 共有なし異節 主 46,086 / 曖昧 12,741（現行仕様実測）。
- thEmit 共有主 28（カテゴリとして）。
- 素のマーカーなし義務。
- マーク付きセグメント内の曖昧形式 23。
- may/should ペアリング。
- compiler22 同行スライスの Lean 列挙は未実施。
- compiler23／26／27／28／29／30／31／32／33／34／35／36 スライスは
  df 境界依存のまま（34・35・36 は下端のみ）。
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
compiler34 25/25、compiler35 22/22、compiler36 23/23、
lean_split PASS、round5 20/20。
（既存テストのピン追随は実測値への追随のみ: ヘッダ残余
1736/99→1261/99、lean_split の行数・SHA・宣言数・
private 数・globals 数・スケルトン数、round5 の宣言
スナップショットとヘッダ走査幅。期待の緩和ではない。
compiler35 の歴史的算術・残余計算は不変。）

## 変更ファイル

- `ga-lean/extract_semantic71.py`（生成器取り込み）
- `ga-lean/test_compiler36_k08.py`（新規）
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
  `test_compiler33_k08.py`、`test_compiler34_k08.py`、
  `test_compiler35_k08.py`（ヘッダ残余 1736/99→1261/99。
  compiler35 の歴史的算術・残余計算は不変）、
  `test_compiler10_lean_split.py`（行数・SHA・宣言数・
  private 数・globals 数・スケルトン数）、
  `test_k08_round5_lean_spec.py`（宣言スナップショット・
  ヘッダ走査幅）
- 本報告 `reports/compiler36-k08.md`
