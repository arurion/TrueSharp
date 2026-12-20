# compiler40 K08（系統B）: 共有なし同一節・行距離1–2層 主194／曖昧53を全件裁定し、compiler22同行層 主87／曖昧23とともにLean列挙

第三十八弾・系統B。compiler39 で thEmit共有とマーク付き
曖昧形式が完結し、残る未裁定層のうち共有なし同一節
（主1,726／曖昧391）を、compiler22 同行層で使った近接
信号である行距離で切り分けた次層（同一節・行距離1–2、
主194／曖昧53）を全件裁定して生成器へ取り込んだ。
あわせて、compiler38 の gatedLow マスクにより共有なし
述語が Lean 表現可能になったため、compiler22 同行層
（主87／曖昧23、裁定済み）の Lean 列挙も実施し、残FAIL
「compiler22同行スライスLean列挙未実施」を解消した。
確定矛盾0件はこのスライス内のみの主張であり、義務矛盾
不在は未証明のままである。GA・凍結・完了の宣言はしない。
rc64 凍結版は不変（ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
を再照合済み）。仕様本文・`modify/`・`kit/` には触れて
いない。

作業開始時の仕様ハッシュは compiler39 統合終了時点と
同一の
`e928153ffeef211c9cf8f5da022a70aed132be69f9e0fc69a2f103e36aab26cb`
だった。作業中に系統Aの並行編集が入り、仕様ハッシュは
`68748cba5cb08a9319939d918de45d3744ad96948f902f8b7b987041d336247d`
へ移った。生成表は現行仕様で再生成・sync済みで、本
スライス外の生成差分は仕様ハッシュ行のみ、条項527・
曖昧70・全ペア集合は機械的に同一であることを作業前
生成表との差分で確認した。統合時に仕様編集がさらに
入る場合は、仕様ハッシュ行差分の再生成は統合担当が
行う前提で、ペア集合への影響は新規テストがピンする
集合との機械照合で検出される。

## スライスの選定理由（実測数）

共有なし同一節カテゴリ（主1,726／曖昧391）は節
3.6.1（主1,058／曖昧270）と5.2（主327／曖昧37）に
集中し、そのままでは1弾分の裁定量を超える。行距離で
切ると距離1のみ主75／曖昧29、距離1–2で主194／
曖昧53（計247ペア）、距離1–3で主244／曖昧86。
距離1–2は数百ペア以下に収まり、隣接行帯を両側とも
取り切るためこれを選んだ。残る距離3以上は主1,532／
曖昧338。may/shouldペアリング（may×mustNot 1,980、
should×mustNot 900、うち共有あり424／202）は共有
トークン側の緊張判定が重く、素のマーカーなし義務と
マーク付き曖昧形式の独立義務ペアリングは母集団定義
自体が未確定のため、今回は近接層を優先した。

## スライスの定義と分母

対象は compiler22 外部分割の nothing_same_section
カテゴリのうち行距離1–2の部分である。主は live な
must 条項 × live な mustNot 条項で、表層トークン・
バッククォートトークン・thEmitコードのいずれも共有
せず、同一節で、行距離が1または2のペア194件
（must 65／mustNot 77群、距離1:75／2:119、条件クラス
[125,66,3,0]、節は3.6.1:137、5.2:12、3.3:8、3.7:7、
他30）。曖昧側は曖昧セグメント×対向モダリティ条項
53件（セグメント21／条項39、距離1:29／2:24、条件
クラス[36,17,0,0]、種別 ambDuty 25／ambPermit 19／
ambProhib 8／ambShould 1、節3.6.1:34）。所属判定に
df閾値を使わないため、条項抽出を前提にdf独立である。

分割算術（機械検証済み）:

- 主宇宙 58,500 = チャネル 2,899 + thEmit 28 +
  gated-obj 841 + gated-surface 6,833 + 共有なし同行
  87 + 共有なし近接（距離1–2）194 + 共有なし同一節
  遠方（距離3以上）1,532 + 共有なし異節 46,086
- 曖昧宇宙 16,080 = チャネル 1,825 + gated-surface
  1,100 + 共有なし同行 23 + 共有なし近接 53 +
  共有なし同一節遠方 338 + 共有なし異節 12,741
- 近接＋遠方 = compiler22 同一節カテゴリ
  主1,726／曖昧391と一致し、カテゴリとのペア単位
  一致も機械検証済み。

Lean列挙の可否: compiler22 時点では「行はdf帯
トークンマスクしか持たず共有なし述語を再現できない」
ため未実施だった。compiler38 で gatedLow マスクが
入った現在は、specific/generic/rare が全バッククォート
トークンを分割し、surface/overflow マスクが eligible-df
2以上の表層トークンを、gatedLow マスクが対向モダリティ
宇宙の両側に現れる eligible-df 0–1 表層トークンを
覆う。共有トークンは定義上両側に現れるため、3マスク
の合併で対向ペアの共有表層トークンは全て検出できる。
マスク述語と `shares_no_token` の等価性を両宇宙全体
（主58,500／曖昧16,080ペア）で機械検証し、不一致
0件だった。表現変更は不要である。

## 裁定結果

主は mustNot 群（77群）ごとに禁止行為の要約と相補
ペアを名指しし、曖昧はセグメント（21件）ごとに
要約と相補ペアを名指しした。根拠名指しの機械照合は
欠落0（主194ペア・曖昧53ペア全てを名指し、群外・
誤条項の負例対照で棄却を確認）。C/D の較正は
compiler22 に従った（対形成対その除外基準はC、閾値
凍結対対形成・候補辺定義対厳密性/材料禁止はD）。

- 主: C 52 / D 142、確定矛盾0（スライス内のみ）。
  C は主に3.6.1幾何手順の内部（構成頂点完全性対
  統合/切り詰め境界94/95/97/104、最小・同点選択対
  TH067境界108/109/121/123/124/126、ov量119、
  固定許容誤差下の厳密化142/143/145/149/150）と、
  5.2正規生成・スタック解析（222/229/234/258の5件）、
  tape宣言規律40、零値境界60/61、定数性境界72、
  一意性197、Canonical列295、操作粒度320、
  プロファイル分離422/423、stab割当479、決定論
  511/514である。D は代表点定義対対除外、閾値凍結
  115/116、宣言スコープ対tapeパラメータ44/46、
  戻り値義務対名前解決禁止185–187等、隣接するが
  別行為の組である。
- 曖昧: C 8 / D 45、確定矛盾0（スライス内のみ）。
  C はリテラル規律5×28、対形成の重なり量対ov膨張
  禁止16×119、厳密中点代表対精密化19×147、兄弟
  tape再宣言対シャドーイング規則23×182、サブ
  テーブル順序変更対配置不変30×222、正規上限下の
  内部版対判定不変32×229、型証明境界対注釈診断
  62×461・63×461。方向判定定義（曖昧14/15）と
  HorizontalBar.Middle定義（曖昧17）対近傍の
  厳密性/除外/同点禁止はDとした。どの義務も対向
  禁止行為を要求せず、どの曖昧な読みも相手条項を
  免除しない。

## 生成器・Lean 取り込み

`ga-lean/extract_semantic71.py` に
`share_nothing_near_analysis` を追加した。生成時に
近接＋遠方＝同一節カテゴリ、同行＝同行カテゴリ、
異節＝異節カテゴリの件数一致を assert し、将来の
チャネル／語彙変更で等価性が崩れれば生成が落ちる。
Lean 側は述語 `shareNothingNearConflictPair` /
`shareNothingSameLineConflictPair` /
`ambShareNothingNearConflictPair` /
`ambShareNothingSameLineConflictPair`、ペア表
`shareNothingNearCandidatePairs`（194）/
`ambShareNothingNearCandidatePairs`（53）/
`shareNothingSameLineCandidatePairs`（87）/
`ambShareNothingSameLineCandidatePairs`（23）
（チャンク target 25、compiler39 の10と
compiler34–38 の100の間）、非空虚性定理
`share_nothing_nonvacuous` /
`amb_share_nothing_nonvacuous` を追加。統計出力に
`shareNothingNear=194/53 shareNothingSameLine=87/23`
を追加。生成ヘッダの同行層「NOT enumerated in Lean」
記述は round 40 列挙へ更新した。

生成表（現行仕様で再生成・sync済み）:

- `ga-lean/truesharp-7.1.0-rc1-semantic71-draft.lean`:
  7,814行 → 8,430行、SHA-256
  `eb0c03ce3b204c088d1e4590ff935b549bab2cdcff9c07fdb2041756a714d2b1`
- `ga-lean/truesharp-7.1.0-rc1-normative71-draft.lean`:
  1,333行、SHA-256
  `666684f52783a8c203bb69c32a7424bbbc84d78a20f6071ddd85aff03a68e572`
  （差分は仕様ハッシュ行のみ）
- `ga-lean/truesharp-7.1.0-rc1-lean4-all-draft.lean`:
  19,589行 → 20,219行、SHA-256
  `f67bffb88cc104eea37d8caddb291fef62d0180fe1afc0c601c69c4494c0a37a`
  （sync＋生成領域外ヘッダへ round 40 段落・宣言
  スナップショット 474/610/54/44/1 = 1183 を手編集）

semantic71 単体 Lean コンパイル: 下記テスト結果の
項に記録する。主 Lean 全体単一ファイルのコンパイル
は未実施。

## 残る未裁定層

- 共有トークンなし同一節・行距離3以上 主1,532／曖昧338
- 共有トークンなし異節ペア 主46,086／曖昧12,741
- 素のマーカーなし義務（plain marker-less する/とする duties）
- マーク付き曖昧形式を独立義務として対向条項全体と
  ペアリングする層
- may/should ペアリング（may×mustNot 1,980・
  should×mustNot 900、うちトークン共有あり424／202）
- df 境界依存（既存スライス。本スライスは df 閾値を
  使わない）
- Lean 主単一ファイル全体コンパイル未実施
- 義務矛盾不在は未証明

compiler22同行スライスのLean列挙は本弾で実施済み
となり、残FAILから外れた。

## テスト結果（K08 系のみ。統合回帰は未実施）

新規 `ga-lean/test_compiler40_k08.py` は 18/18 PASS
（近接スライス定義194/53・同行87/23、分割算術と
宇宙合計、compiler22分割カテゴリとのペア単位一致、
形状、マスク述語と shares_no_token の両宇宙等価性
（不一致0）、Leanペア表4件の一致（順序含む）・述語・
定理の存在、バケット分割、裁定カバレッジと名指し
欠落0、C/D スナップショット、ヘッダ検査、合成対照、
負例対照、生成器2件・sync `--check` PASS を含む）。

K08 回帰を逐次実行した。compiler10（lean_split、
ピン追随後）・12〜24・26〜40 は全て緑（各スイート
全件 PASS）。round10 29/29、round11 27/27、
round12 19/19、round2 17/17、round2_partial8 12/12、
round5 20/20（宣言スナップショット・head幅追随後）、
round6 18/18、round7 22/22、round9 18/18。

表現追加に伴い、lean_split の行数・SHA・宣言数
（semantic 380→426）・private数（76→80）・globals数
（189→233）・スケルトン数、round5 の宣言
スナップショット（1141→1183）と head 幅
（24000→26000）、compiler22 のヘッダ検査
（「NOT enumerated in Lean」→同行Lean列挙の確認）を
実測値へ追随させた。いずれも実測値への追随のみで、
期待の緩和ではない。各スライスの歴史的算術・残余
計算は不変。

既存の stale／環境 FAIL（本弾以前から。compiler39
報告と同一）: round4 semantic 12/16、round3 lean
13/16、round3 harfbuzz／round4 gpos は uharfbuzz
未導入による環境 FAIL。これらは本系統では触って
いない。

semantic71 単体 Lean コンパイル（8,430行、Lean
4.22.0、`~/workspace/tools/lean/lean-4.22.0-linux/bin/lean`、
timeout 180秒・仮想メモリ4GB上限、新規スライスの
チャンク target は25）: 試行したが180秒で timeout
（exit 124）となり未完了。コンパイル成功は未確認
である（compiler39 時点の7,814行版でも360秒で
未完了だった）。主 Lean 全体単一ファイルの
コンパイルも未実施。

## 変更ファイル

- `ga-lean/extract_semantic71.py`（生成器取り込み）
- `ga-lean/test_compiler40_k08.py`（新規）
- `ga-lean/truesharp-7.1.0-rc1-semantic71-draft.lean`（再生成）
- `ga-lean/truesharp-7.1.0-rc1-normative71-draft.lean`
  （再生成、仕様ハッシュ行のみ）
- `ga-lean/truesharp-7.1.0-rc1-lean4-all-draft.lean`
  （sync＋ヘッダ段落・宣言スナップショット更新）
- 既存テストのピン追随: `test_compiler10_lean_split.py`
  （行数・SHA・宣言数・private数・globals数・
  スケルトン数）、`test_k08_round5_lean_spec.py`
  （宣言スナップショット・head幅）、
  `test_compiler22_k08.py`（ヘッダ検査）
- 本報告 `reports/compiler40-k08.md`

ZIP 再梱包・push・統合回帰・STATUS/README 更新は行って
いない（統合担当）。
