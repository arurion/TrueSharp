# compiler31 K08（系統B）: ゲート外表層共有残余の df 19..38 帯層を全件裁定

第二十九弾・系統B。未裁定層のうち費用対効果の高い次スライスとして、
ゲート外表層共有（gated shared-surface）残余（compiler30 後
主 3,953／曖昧 694）の **df 19..38 帯層**を選び、全件裁定して
生成器（`ga-lean/extract_semantic71.py`）へ取り込んだ。
確定矛盾はこのスライス内では 0。義務矛盾不在は未証明のままである。
GA／凍結／完了宣言なし。受け入れ31件には合算していない。
rc64 凍結版は触っていない（ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
を再確認済み）。ZIP 再梱包・push・統合回帰・STATUS/README 更新は
していない（統合担当）。K05 系ファイル・仕様本文には触っていない。

開始時点の基準: 仕様 SHA-256
`f1a5c5c2a564cd9df5c336b75c6dabc856dfc30bd7a9bad5ec7ea51f66ce5467`
（compiler30 終了時点と同一、本系統の作業中も不変を確認）、
条項 527（must 326 / mustNot 182 / may 12 / should 6 /
shouldNot 1）、曖昧セグメント 70（ambProhib 24 / ambPermit 34 /
ambDuty 5 / ambShould 7）、マーク付きセグメント内の曖昧形式 23、
ゲート外表層共有カテゴリ主 6,833／曖昧 1,100。作業中に並行する
系統Aが仕様を編集した（下記「並行編集への追随」）。

## スライスの定義と分母

主ペア **432**（分母はゲート外表層共有カテゴリ主 6,833）:

- live・非 mention・非 historical の `must × mustNot`。
- df 19..38 の表層辞書トークン（6 語）を少なくとも1つ共有する。
- df 2..18 表層トークンは共有しない。
- バッククォート対象トークンは共有しない。
- thEmit 診断コードは共有しない。
- 少なくとも片側が coded（`thEmit` または `thMention` が非空）、
  または両側ともバッククォート有り。

曖昧ペア **17**: 反対モダリティの曖昧セグメント×条項で、
両側ともバッククォート有り、df 19..38 表層トークンを共有し、
df 2..18 表層／バッククォート／thEmit を共有しないもの
（ambPermit 9／ambProhib 6／ambShould 2／ambDuty 0）。

帯トークンは `K:スロット`（df 20）、`J:生成`（25）、`A:text`・
`J:以下`（34）、`K:コンパイラ`（36）、`J:出力`（38）の6語。
`A:text` は大半が LaTeX の `\text{...}` 組版由来の表層信号である。

ゲート条件の非対称はチャネル定義の非対称そのものである。主側で
両側 code-less かつ片側トークンなしのペアは overflow チャネルに
入り、曖昧側で片側トークンなしのペアは条項側の coded 有無を
問わず曖昧 overflow チャネルに入る（曖昧 overflow には coded
ゲートがない）。したがって本スライスは、compiler30 残余
（主 3,953／曖昧 694）のうち df 19..38 トークンを共有する
ペアとペア単位で一致することをテストで機械検証した。分割算術は
主 6,833 = compiler23 67 ＋ compiler26 627 ＋ compiler27 552 ＋
compiler28 552 ＋ compiler29 505 ＋ compiler30 577 ＋ 本スライス
432 ＋ 残余 3,521、曖昧 1,100 = 95 ＋ 0 ＋ 86 ＋ 91 ＋ 67 ＋ 67 ＋
17 ＋ 677。所属は df 境界依存のままで、共有トークンが
df 18→19 を跨ぐと df 17..18 層から入り、df 38→39 を跨ぐと
残余側へ移る。

選定理由と代替案の実測（compiler30 残余内）: df 19..20
主 31／曖昧 7、df 19..25 主 171／曖昧 13、df 19..34
主 263／曖昧 17、df 19..36 主 331／曖昧 17、df 19..38
主 432／曖昧 17、df 19..54 主 1,170／曖昧 320。df 38 より
上の辞書トークンは `K:グリフ`（df 54）と `J:場合`（df 68）
のみで、次トークンを含めると1弾の裁定量（前弾まで主
505〜577）が2倍超になる。df 19..38 は同規模に近く1弾で
全件裁定できる。eligible-df 0..1 共有は主 721／曖昧 99 の
まま汎用信号のため次層としては費用対効果が低く、共有なし
同一節 1,726／391 は共有トークン信号なし。

スライス形状: 主 must 123 条項、mustNot 28 群、条件クラス
[100, 238, 81, 13]、同行 0、同節 22。coded 側は must のみ
180／mustNot のみ 125／両側 49／どちらもなし 78（最後は
両側バッククォート有りの部分）。バッククォート有無
(must,mustNot) は (T,T)=174, (T,F)=135, (F,T)=43, (F,F)=80。
共有帯トークンは 6 種全てが出現（最多 `J:生成` 140、
`J:出力` 120、`K:コンパイラ` 83、`A:text` 66、`K:スロット`
31、`J:以下` 29）、複数共有 32。曖昧は 6 セグメント／
11 条項、条件クラス [5, 11, 1, 0]、同行 0、同節 1
（(48,414)）、共有帯トークン 3 種（`K:スロット` 7、
`J:生成` 6、`A:text` 4）、複数共有 0。

## 裁定結果

compiler30 の作法で全件読解・群裁定した。主 must 123 件を
8テーマ（lex_type 14 / selector 1 / scope_decl 10 /
resource_table 31 / phase_when 16 / stack_call 21 /
stab_modify 22 / diag_helper 8、条項番号範囲）に分け、
mustNot 28 群をバケット別小群に分割、全 121 小群の根拠に
全メンバー条項を明記した。曖昧は条項メンバー 11 件を同じ
8バケット（条項番号範囲、selector・scope_decl・stack_call・
diag_helper は空）で分け、6 セグメントを全 14 小群に分割した。
テストが正確1回被覆・例外所属・バケット分割・負例を機械検証する。

- 主 **C = 15**（同一機構の相補・協調する両側）
- 主 **D = 417**（帯トークンだけを共有する別行為・別対象）
- 曖昧 **C = 0**、**D = 17**
- **確定矛盾 = 0（このスライス内のみ）**

主 C の集中箇所: セレクタ曖昧性機構（148 選択に影響する
undetermined 対は TH067、と同区間候補対禁止 102・同点候補
未使用側禁止 123/124 の対）、スロット非重複割当機構
（237/238・351 スクラッチ互いに素と 332 シャドウスロット割当
の各々と大域／グリフ tape スロット重ね禁止 227 の対、
332/351 と 417 stab 確保量重ね禁止の対）、stab 機構
（405-407 stab 規則の Modify 同一適用・414 glitch 命令列生成と
416 Continuous 変位場 Storage 保持禁止の対）、単発の対
（352 MayLeak オペランド保護生成と 212 効果未確定時の未知継続
禁止、525 使用時のみヘルパ FDEF 出力と 234 Dead 関数出力禁止）。
曖昧 C は空である（このスライス内に同一機構の両側に当たる
セグメント×条項の対はない）。

緊張点として個別確認し D としたもの: 414 の glitch 生成
（AllowStackGlitch 必須）は非0/1値の通常意味論への影響
（82）でも通常コードでの非0/1生成（84）でもなく、
select=All の完走保証でもない（曖昧 48 は ambProhib の
不能読み TH238）。51/52 の動的添字クランプ列生成は同点候補
選択（123/124）でも未知継続（212）でもない。237/238 の
スクラッチ互いに素は隣接スロットアクセス（50）でも
パス依存スタック深度（211）でも再帰（358）でもない。
352 の MayLeak オペランド保護は asm 前後のシャドウ退避・
復元（344）ではない。曖昧 23 の兄弟 tape 再宣言許可は
SHPIX 変位のインラインプッシュ（330）を許可しない。
曖昧 35 の空白グリフ送り幅既定は 306/330 と `A:text`
組版信号だけを共有する。曖昧 41 の相互排他フレームチェーン
間スロット共有は TH201 ゼロ幅例外条件（272）の免除でも
インラインプッシュでもない。曖昧 60/61 の raw asm 証明
追跡・型付き may-write 弱化は tape／stab スロットの重ね
（227/417）でもインラインプッシュでもない。490/493 の
アトミックリネーム・確定前検証は DSIG 署名の保持（429）
ではない。297 の TH069 診断は上限超過・壊れたフォントの
黙った出力（233/427/428）ではない。

## 生成器・Lean 取り込み

- `ga-lean/extract_semantic71.py`: `SURFACE_BAND5_DF_MAX = 38`、
  df 19..38 辞書 `surface_band5_tokens`（6 語）、
  `gated_band5_surface_analysis` を追加し `generate()` へ配線。
  Lean 述語 `gatedBand5SurfaceConflictPair` /
  `ambGatedBand5SurfaceConflictPair`、マスク
  `surfaceBand5Mask`、チャンク分割ペア表
  `gatedBand5SurfaceCandidatePairs` /
  `ambGatedBand5SurfaceCandidatePairs`（既存 `subset_block`
  機構、主は live must 条項・曖昧はセグメントで分割）、
  合成非空虚性定理 `gated_band5_surface_nonvacuous` /
  `amb_gated_band5_surface_nonvacuous` を追加。帯判定は既存の
  `surfaceOverflowTokenMask` と `surfaceBand5Mask` の AND で
  行い、df 2..5 非共有は `surfaceTokenMask` の AND=0、
  df 6..8 非共有は `surfaceBandMask` との AND=0、df 9..11
  非共有は `surfaceBand2Mask` との AND=0、df 12..16 非共有は
  `surfaceBand3Mask` との AND=0、df 17..18 非共有は
  `surfaceBand4Mask` との AND=0 で判定する。
  ヘッダと統計出力に `gatedBand5Surface=432/17` と残余を反映。
- `ga-lean/test_compiler31_k08.py` 新規、**28/28 PASS**
  （スライス定義、条項527・曖昧70不変、分割算術、compiler30
  残余とのペア単位一致、残余構成、形状、Lean ペア表の一致と
  順序、バケット、裁定の正確1回被覆、C/D スナップショット、
  ヘッダ、合成主／曖昧対照と陰性対照（df 2..5／df 6..8／
  df 9..11／df 12..16／df 17..18 共有の除外を含む）、
  生成器／sync `--check`）。
- 生成表を再生成し sync 済み:
  - semantic71: 4,254 行、SHA-256
    `69a24bfb1b4b49aeb84eca4ddf732544c93dff73dc4b9d56b01a9cdf95bb4f76`
    （系統A仕様編集後の再生成。差分は仕様ハッシュ行のみ）
  - normative71: 1,333 行、SHA-256
    `a6d1d3e36e668f2d4db632e6e8d372f1c0aac24dc82c4214322158191cf7c48f`
    （系統A仕様編集後の再生成。差分は仕様ハッシュ行のみ）
  - 主 Lean: 15,930 行、SHA-256
    `03028029bc57675b90117b2cb4a873076103ca85c21429c218ec7a697636b9e0`
    （ヘッダ段落・宣言スナップショット 366/561/54/43/1=1025
    更新を含む）
  - `extract_semantic71.py --check` PASS、`sync_generated_into_main.py
    --check` PASS。
  - 生成表の差分は本スライス追加分と残余計数・マスク説明の
    置換のみ（削除行は残余計数 3953/694・df 2..18 表記・
    マスク説明の各行のみであることを diff で確認）。
- Lean コンパイル: semantic71 単体（4,254 行、系統A仕様編集前
  SHA-256 `21843ca6…ae4f` 版）を Lean 4.22.0 `-j1` で実施し、
  exit 0・警告なし（実時間 24 分 23 秒）。系統A仕様編集後の
  再生成版（SHA-256 `69a24bfb…4f76`）との差分は仕様ハッシュ行
  のみであることを diff で確認したが、再生成版そのものの
  再コンパイルは未実施である。主 Lean 単一ファイル全体
  コンパイルも未実施のまま。

## 並行編集（系統A）への追随

作業中に系統Aが仕様を編集した。仕様 SHA-256 は
`f1a5c5c2a564cd9df5c336b75c6dabc856dfc30bd7a9bad5ec7ea51f66ce5467`
から `a8492a2c8af2ad724e03ef7222da8ef21f78dca7e44d1603c3a2d75a31a1077f`
へ変わった。条項数 527・曖昧セグメント 70・マーク付き
セグメント内の曖昧形式 23・帯トークンと sdf・全チャネル／
全スライス計数は不変で、本スライスのペア集合は編集前後で
機械的に同一（主 新規0／消滅0、曖昧 新規0／消滅0）である
ことを確認した。したがって追随裁定は不要だった。
生成表（semantic71・normative71）を再生成し sync し直した
（差分は両表とも仕様ハッシュ行のみ）。期待の緩和はしていない。
仕様本文は本系統では編集していない。統合担当は最終時点で
仕様ハッシュとペア集合を再確認すること。

## 残る未裁定層

- ゲート外表層共有残余 主 **3,521** / 曖昧 **677**。正確には
  df 2..38 辞書トークンを共有しないペア。共有トークンの
  eligible-df 構成: 主は全 df>38 が 2,633、df>38 と
  eligible-df 0..1 の混在 167、全 eligible-df 0..1 が 721。
  曖昧は 561 / 17 / 99。eligible df は code-less 条項のみで
  数え、df0 トークンは coded 条項にのみ現れる。この構成は
  テストで固定した。残る辞書トークンは df 54（`K:グリフ`）と
  df 68（`J:場合`）のみで、次帯はこの2語か eligible-df 0..1
  層（主 721／曖昧 99）の費用対効果の見極めが要る
  （df 19..54 は主 1,170／曖昧 320、df 19..68 は
  主 3,232／曖昧 595 が本スライス選定時の実測）。
- 共有なし同一節 主 1,726 / 曖昧 391。
- 共有なし異節 主 46,086 / 曖昧 12,741（現行仕様実測）。
- thEmit 共有主 28（カテゴリとして）。
- 素のマーカーなし義務。
- マーク付きセグメント内の曖昧形式 23。
- may/should ペアリング。
- compiler22 同行スライスの Lean 列挙は未実施。
- compiler23／26／27／28／29／30／31 スライスは df 境界依存のまま。
- Lean 主単一ファイル全体コンパイル未実施。
- 義務矛盾不在は未証明。

## テスト結果（K08 系のみ。統合回帰は未実施）

全て緑（逐次実行）: round6 18/18、round7 22/22、round9 18/18、
round10 29/29、round11 27/27、round12 19/19、compiler12〜17
各 12/12、compiler18 11/11、compiler19 10/10、compiler20
11/11、compiler21 17/17、compiler22 14/14、compiler23 12/12、
compiler24 13/13、compiler26 15/15、compiler27 20/20、
compiler28 22/22、compiler29 24/24、compiler30 26/26、
compiler31 28/28、lean_split PASS、round5 20/20。
（ヘッダ伸長に伴い round5/6/7/9/10 の主 Lean ヘッダ参照範囲と
round10/11/12・compiler21〜24 の semantic71 ヘッダ参照範囲を
実測へ広げた。期待の緩和ではない。）

## 変更ファイル

- `ga-lean/extract_semantic71.py`（生成器取り込み）
- `ga-lean/test_compiler31_k08.py`（新規）
- `ga-lean/truesharp-7.1.0-rc1-semantic71-draft.lean`（再生成）
- `ga-lean/truesharp-7.1.0-rc1-normative71-draft.lean`（再生成、
  差分は仕様ハッシュ行のみ）
- `ga-lean/truesharp-7.1.0-rc1-lean4-all-draft.lean`（sync＋
  ヘッダ段落・宣言スナップショット更新）
- 既存テストのピン追随: `test_compiler23_k08.py`、
  `test_compiler24_k08.py`、`test_compiler26_k08.py`、
  `test_compiler27_k08.py`、`test_compiler28_k08.py`、
  `test_compiler29_k08.py`、`test_compiler30_k08.py`
  （ヘッダ残余 3953/694→3521/677）、
  `test_compiler10_lean_split.py`（行数・SHA・宣言数・private 数・
  globals 数・スケルトン数）、`test_k08_round5_lean_spec.py`
  （宣言スナップショット・ヘッダ参照範囲）、
  `test_k08_round6_k08.py`、`test_k08_round7_k08.py`、
  `test_k08_round9_k08.py`、`test_k08_round10_k08.py`、
  `test_k08_round11_k08.py`、`test_k08_round12_k08.py`、
  `test_compiler21_k08.py`、`test_compiler22_k08.py`
  （ヘッダ参照範囲）
- 本報告 `reports/compiler31-k08.md`
