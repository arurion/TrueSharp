# compiler38 K08（系統B）: ゲート外表層共有残余の eligible-df 0..1 層を表現変更込みで全件裁定し、ゲートカテゴリを完結

第三十六弾・系統B。compiler37 で df>54 帯が完結し、ゲート外
表層共有カテゴリの残余は eligible-df 0..1 層（主721／曖昧99）
だけになっていた。この層は、df 0..1 の表層トークンが条項・
セグメント全体で1,981語あり、素朴なビットマスク表現が Lean へ
重く乗るため見送られてきた。今回はその表現変更を含めて取り組み、
有界辞書（下記167語）＋行フィールドという形で層全体を Lean へ
列挙し、全件裁定した。部分層への分割は不要だった。
ゲート残余は主0／曖昧0となり、カテゴリは列挙済みスライスへ
完全に分割された。確定矛盾0件はこのスライス内のみの主張であり、
義務矛盾不在は未証明のままである。GA・凍結・完了の宣言はしない。
rc64 凍結版は不変（ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
を再照合済み）。仕様本文・`modify/`・`kit/` には触れていない。
作業中の仕様ハッシュは開始時から不変で
`767e475df3ae2b738be6ce93aebad5582ab2d33106d77ad91e5cea5ff8a86795`
（compiler37 統合終了時点と同一）。系統Aの並行編集が統合時に
入る場合は、仕様ハッシュ行の差分として親が再生成する前提である。

## スライスの定義と分母

対象は、候補生成の外にあるゲート外表層共有カテゴリ
（主6,833／曖昧1,100）のうち、compiler23／26／27／28／29／30／
31／32／33／34／35／36／37 のいずれのスライスにも属さない残余
全体、すなわち次の直接定義とペア単位で一致する集合である
（機械検証済み）。

- 主: live な must 条項 × live な mustNot 条項で、共有する表層
  トークンが存在し、その全てが eligible df 0..1（`sdf` は
  code-less な live must/mustNot 条項のみで数える）、共有する
  バッククォートトークンなし、共有する thEmit コードなし。
  主721件（df 0 のみで共有するもの671件、df 1 を含むもの50件）。
- 曖昧: 曖昧セグメント × 対向モダリティの live 条項で同条件。
  曖昧99件（df 0 のみ74件、残り25件）。

分割算術（機械検証済み、残余0/0）:

- 主 6,833 = 67（c23）+ 627（c26）+ 552（c27）+ 552（c28）
  + 505（c29）+ 577（c30）+ 432（c31）+ 403（c32）+ 335（c33）
  + 508（c34）+ 539（c35）+ 475（c36）+ 540（c37）+ 721（c38）
- 曖昧 1,100 = 95 + 0 + 86 + 91 + 67 + 67 + 17 + 303 + 0
  + 275 + 0 + 0 + 0 + 99（同順）

形状（実測）: 主は must 67条項／mustNot 47群、条件クラス
[140, 580, 1, 0]、同行0、同節10、coded 形状は両側688／
mustのみ24／mustNotのみ9／どちらもなし0、バッククォート形状は
両側191／mustのみ281／mustNotのみ113／どちらもなし136、共有
トークン数は1個588／2個132／3個1。共有トークンは主34種／曖昧
29種のみで、支配的なのは `J:送出`（主661／曖昧56。eligible
df 0、保持条項が全て coded のため）と `K:コンパイルエラー`
（主123／曖昧13、df 0）、次点 `J:優先` 主16。曖昧は28セグメント
／71条項、ペア内訳 ambProhib 45／ambPermit 37／ambShould 14／
ambDuty 3、条件クラス [44, 55, 0, 0]、同行1、同節6。重複
セグメントは 379=380、464=465、80=81。マーク付きセグメント内の
曖昧形式は23のまま。

### 有界辞書167語（表現変更の核心）

df 0..1 表層トークン全体は1,981語あるが、対向モダリティの
ペア宇宙の両側に現れるもの（live must と live mustNot の両方、
または曖昧セグメントと対向 live 条項の両方）に限ると167語
（主側辞書65、曖昧側120、和集合167。sdf 内訳 df0: 57／
df1: 110）である。共有トークンは定義上両側に現れるので、この
有界辞書で共有トークンを一切失わない。片側のみの df 0..1
トークンは共有され得ないのでビット不要である。したがって
1,981ビットマスクではなく167ビット（既存 overflow マスク
154ビットと同程度）で済む。辞書は生成器が仕様から再生成し、
行マスクが辞書とビット単位で一致することをテストで検証した。

## 裁定結果

全件読解のうえ、mustNot 群（主47群）／曖昧セグメント（28群）
ごとに禁止行為の要約と緊張点を明記し、例外ペアを名指しした。
根拠名指しの機械照合は欠落0（主721・曖昧99とも全メンバーを
名指し、群外名指しは負例対照で棄却を確認）。

- 主: C 15 / D 706、確定矛盾0（スライス内のみ）。
  C は 0:[241]、11:[148, 301, 498, 510]、95:[301]、105:[510]、
  129:[148, 510]、169:[166]、232:[251, 261]、304:[217]、
  343:[243]、372:[41]。いずれも境界の相補関係（同一トリガー
  に対する送出義務と送出禁止が条件で切り分けられている等）で、
  矛盾ではない。
- 曖昧: C 11 / D 88、確定矛盾0（スライス内のみ）。
  C は amb12:[60]、amb16:[105]、amb18:[107]、amb20:[107]、
  amb21:[169]、amb27:[171]、amb43:[168]、amb60:[212]、
  amb61:[212, 339]、amb62:[336]。

緊張点はコード重なり（member mention × group emit 等）で機械
抽出し個別判定した。主要な D 判定: 39-61（TH104 優先連鎖は
別トリガー）、268/270/275/398 対 73（定数要求は文脈違い、
tape 動的添字は明示許容）、63 対 80/81（定数畳み込み TH049 は
PPEM 変換結果でない。79 静的 PPEM TH074 は thEmit 共有のため
本スライス外）、54-212（unsafe クランプ省略の未定義動作は
別領域）、92-520（厳密性の領域違い）、amb31-152（loca 形式
対 セレクタ表現正規化）、amb58-46（注釈領域違い）等。

## 生成器・Lean 取り込み

`ga-lean/extract_semantic71.py` に `gated_low_surface_analysis`
を追加し、有界辞書を計算して全条項・曖昧行へ
`gated_low_surface_token_mask` を注釈、主／曖昧ペア表を
チャンク分割（chunk target 100、前弾と同じ）で生成する。
Lean 側は `SClause`／`AClause` 末尾フィールド
`gatedLowSurfaceTokenMask: Nat`、辞書
`gatedLowSurfaceTokenNames`、述語 `gatedLowSurfaceConflictPair`
／`ambGatedLowSurfaceConflictPair`、ペア表
`gatedLowSurfaceCandidatePairs`／
`ambGatedLowSurfaceCandidatePairs`、合成証人、非空虚性定理
`gated_low_surface_nonvacuous`（発火・不発火の両形を含む）を
追加。既存合成リテラル61件へ末尾 `, 0` を機械追加した。
統計出力に `gatedLowSurface=721/99 gatedLowTokens=167` を追加。

生成表（仕様ハッシュ上記のまま再生成・sync 済み）:

- `ga-lean/truesharp-7.1.0-rc1-semantic71-draft.lean`:
  7,225行 → 7,617行、SHA-256
  `48bf5faf01398fadd777c44f76b1648c8403b0cdf3ca581e3a68e84b46444e3f`
- `ga-lean/truesharp-7.1.0-rc1-lean4-all-draft.lean`:
  18,977行 → 19,380行、SHA-256
  `17d9155c8286586d7b79b3b78e2ff9a489949489a63cf2b27b3314b234396f5d`
  （sync＋生成領域外ヘッダへ round 38 段落・残余0/0・宣言
  スナップショット 437/594/54/43/1 = 1129 を手編集）
- `ga-lean/truesharp-7.1.0-rc1-normative71-draft.lean`:
  1,333行、SHA-256
  `2da6da5f97686b4d84bea0db441ba0a43f88f617f8c8d778bb3c6e09ed1ca1cd`
  （不変）

semantic71 単体 Lean コンパイル: Lean 4.22.0、timeout 240秒・
仮想メモリ4GB上限で試行した。結果は下記テスト結果の項に記録
する。主 Lean 全体単一ファイルのコンパイルは未実施。

## 並行編集（系統A）への追随

作業中、仕様ハッシュは開始時から不変で、系統Aの並行編集は
まだ入っていなかった。生成表は現行仕様に一致している
（生成器・sync とも `--check` PASS）。統合時に仕様編集が
入った場合は、仕様ハッシュ行差分の再生成は親が行う前提で、
本系統では追随していない。`modify/`・`kit/`・仕様本文には
触れていない。

## 残る未裁定層

ゲート外表層共有カテゴリは完結したが、候補生成の外には
次が未裁定のまま残る（ヘッダにも明記）。

- 共有トークンなし同一節ペア 主1,726／曖昧391
- 共有トークンなし異節ペア 主46,086／曖昧12,741
- thEmit 共有ペア 主28
- 素のマーカーなし義務（plain marker-less する/とする duties）
- マーク付きセグメント内の曖昧形式23
- may/should ペアリング
- compiler22 同行スライスの Lean 列挙は未実施
- 本スライス含め df 境界依存（df 1→2 の境界。辞書は仕様から
  再生成される）
- Lean 主単一ファイル全体コンパイル未実施
- 義務矛盾不在は未証明

## テスト結果（K08 系のみ。統合回帰は未実施）

新規 `ga-lean/test_compiler38_k08.py` は 17/17 PASS
（スライス定義721/99・辞書167対1,981・マスクビット一致・
チャネル／前スライスと素、分割算術と残余0/0、compiler37
残余とのペア単位一致、形状、Lean ペア表一致（順序含む）・
述語・辞書・行フィールド・非空虚性定理の存在、バケット分割、
裁定カバレッジと名指し欠落0、C/D スナップショット、ヘッダ検査、
合成対照、負例対照、生成器・sync `--check` PASS を含む）。

K08 回帰を逐次実行した。compiler12〜20・21・22・23・24・
26〜37 は全て緑（各スイート全件 PASS）。round6 18/18、
round7 22/22、round9 18/18、round10 29/29、round11 27/27、
round12 19/19、round5 20/20、round2 17/17、lean_split は
ピン追随後に PASS（decls 899+46+368、衝突0）。

表現変更（行フィールド追加）とヘッダ成長に伴い、既存テストの
行正規表現（round4/6/7/9）へ末尾フィールド分を追随させ、
ヘッダ走査幅（round2/6/7/9/10）を広げ、ヘッダ残余ピン
（compiler23/24/26〜37）を 721/99 → 0/0（after compiler38、
assertion は `"fully partitioned" in lean_head`）へ、lean_split
の行数・SHA・宣言数・private 数・subname 数・globals 数・
スケルトン数、round5 の宣言スナップショットを実測値へ追随
させた。いずれも実測値への追随のみで、期待の緩和ではない。
各スライスの歴史的算術・残余計算は不変。

既存の stale FAIL（本弾以前から。行対応自体は今回の追随で
PASS に戻った）: round4 semantic 12/16（条項数524等の旧ピン
4件）、round3 lean 13/16（crossRefs 466等の旧ピン3件、
lean=spec で一致）、round3 harfbuzz／round4 gpos は
uharfbuzz 未導入による環境 FAIL。これらは本系統では触って
いない。

semantic71 単体 Lean コンパイル（7,617行、Lean 4.22.0、
timeout 240秒・仮想メモリ4GB上限）: 試行したが240秒で
timeout（exit 124）となり未完了。コンパイル成功は未確認である
（compiler37 時点の7,225行版でも同条件で未完了だった）。
主 Lean 全体単一ファイルのコンパイルも未実施。

## 変更ファイル

- `ga-lean/extract_semantic71.py`（生成器取り込み）
- `ga-lean/test_compiler38_k08.py`（新規）
- `ga-lean/truesharp-7.1.0-rc1-semantic71-draft.lean`（再生成）
- `ga-lean/truesharp-7.1.0-rc1-lean4-all-draft.lean`（sync＋
  ヘッダ段落・宣言スナップショット更新）
- 既存テストのピン追随: `test_compiler10_lean_split.py`
  （行数・SHA・宣言数・private 数・subname 数・globals 数・
  スケルトン数）、`test_k08_round5_lean_spec.py`（宣言
  スナップショット）、`test_k08_round4_semantic.py`・
  `test_k08_round6_k08.py`・`test_k08_round7_k08.py`・
  `test_k08_round9_k08.py`（行正規表現へ末尾フィールド追随、
  round6/7/9 はヘッダ走査幅も）、`test_k08_round2_lean.py`・
  `test_k08_round10_k08.py`（ヘッダ走査幅）、
  `test_compiler23_k08.py`、`test_compiler24_k08.py`、
  `test_compiler26_k08.py`、`test_compiler27_k08.py`、
  `test_compiler28_k08.py`、`test_compiler29_k08.py`、
  `test_compiler30_k08.py`、`test_compiler31_k08.py`、
  `test_compiler32_k08.py`、`test_compiler33_k08.py`、
  `test_compiler34_k08.py`、`test_compiler35_k08.py`、
  `test_compiler36_k08.py`、`test_compiler37_k08.py`
  （ヘッダ残余 721/99→0/0。歴史的算術・残余計算は不変）
- 本報告 `reports/compiler38-k08.md`

ZIP 再梱包・push・統合回帰・STATUS/README 更新は行っていない
（統合担当）。
