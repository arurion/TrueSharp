# compiler51 系統B（K08）: 共有なし異節・行距離64〜71 主378／曖昧98 全件裁定

GA・凍結・完了宣言なし。rc64凍結版には触れていない。仕様ファイル・`modify/`・`kit/`・
STATUS.md・README・朝統合報告・ZIP・push には触れていない（統合は親）。

## スライス選定（測定値）

compiler50で共有なし異節・距離55〜63（主356／曖昧114）が裁定済みのため、残る共有なし
異節・距離64以上 主44,254／曖昧12,245 から、近接ティア方式を継続する。距離64〜72は
主414／曖昧111（計525）で1弾の目安（概ね450〜500ペア）を超えるため、実測で
上端を71に調整した。

- 距離64〜70: 主341／曖昧89（計430）
- **距離64〜71: 主378／曖昧98（計476）← 本弾で全件裁定**
- 距離64〜72: 主414／曖昧111（計525）
- 距離64〜75: 主547／曖昧139（計686）
- 距離72以上: 主43,876／曖昧12,147

定義: 主は live must × live mustNot、曖昧は非歴史的曖昧セグメント × live
反対モダリティ条項で、いずれも表層トークン・バッククォートトークン・thEmitコードの
いずれも共有せず（`shares_no_token`）、両節インデックスが存在して異なり、行距離
64〜71。所属判定にdf閾値を使わないため、条項抽出を前提にdf非依存。節インデックス
欠落（現行仕様では0件）はスライスに入らず残余側に残る。

## 分割算術（分母を混ぜない）

- 主宇宙58,500 = チャネル2,899 + thEmit28 + gated-obj841 + gated-surface6,833 +
  同行87 + 近接194 + 距離3–6 307 + 距離7–20 318 + 距離21–34 320 + 距離35–60 334 +
  距離61以上253 + 異節距離1〜20 386 + 異節距離21〜34 363 + 異節距離35〜44 350 +
  異節距離45〜54 377 + 異節距離55〜63 356 + **異節距離64〜71 378** +
  異節距離72以上43,876
- 曖昧宇宙16,080 = チャネル1,825 + gated-surface1,100 + 同行23 + 近接53 +
  距離3–6 87 + 距離7–20 79 + 距離21–34 86 + 距離35–60 74 + 距離61以上12 +
  異節距離1〜20 74 + 異節距離21〜34 86 + 異節距離35〜44 114 + 異節距離45〜54 108 +
  異節距離55〜63 114 + **異節距離64〜71 98** + 異節距離72以上12,147
- 386 + 363 + 350 + 377 + 356 + 378 + 43,876 = 46,086、
  74 + 86 + 114 + 108 + 114 + 98 + 12,147 = 12,741
  （compiler22の `nothing_diff_section` カテゴリとペア単位・順序一致を機械検証）
- 378 + 43,876 = 44,254、98 + 12,147 = 12,245（compiler50の beyond63 残余と一致）

形状: 主は must167条項／mustNot128群、条件クラス [210,164,4,0]、節ペア58種
（最大は3.6.1–3.7の136件）。曖昧は43セグメント／69条項、条件クラス [57,41,0,0]、
種別 ambProhib45／ambPermit45／ambDuty6／ambShould2、条項モダリティ
mustNot53／must45。距離分布は新規テストにピン留め。

## 裁定結果

全476ペアを読解し、主はmustNot群ごと、曖昧はセグメントごとに、テーマ別バケットの
サブクラスタへ分けて裁定した。関与条項308件・曖昧セグメント43件すべてに要約
（DESC／AMB_DESC）を書き、根拠が全メンバーを名指しすることを機械照合した
（名指し 主378／曖昧98、欠落0）。

- **主: C0／D378**
- **曖昧: C2／D96**
- **確定矛盾: 0件（本スライス内のみ）**。義務矛盾不在は未証明のまま。

主は同一機構の両側と言えるペアが本スライスに無かった。幾何抽出義務は
スコープ・戻り値・複合代入義務と、正規命令列・不変性禁止はkerning／when／
Storage義務と、Modify保持禁止は対象指定・型注釈義務と、いずれも異なる行為・
対象で対になっている。一般不変性義務対個別の対除外など、compiler22/40〜50の
較正に従いDとした。

C（同一機構の相補・協調側）:

- 曖昧 amb67×448、amb67×449: 絶対CALL/LOOPCALL IDを既存FDEFと同一視できず
  MayLeakAsmとして扱いプロファイル検証でTH073停止する規定と、参照の無さを
  証明できない場合のTH073停止義務（Modify keep-appendで証明できない
  同一性・参照を推測せず止める、同一の診断境界の両側）

## 機械検証

新規テスト `ga-lean/test_compiler51_k08.py`（15チェック、全PASS）:

- スライス定義（live・反対モダリティ・共有なし・異節・距離64〜71、チャネルおよび
  同行・同一節全ティア・異節距離1〜20・異節距離21〜34・異節距離35〜44・
  異節距離45〜54・異節距離55〜63と互いに素）、条項527／曖昧70・モダリティ数不変
- 分割算術（上記）と、compiler22カテゴリとのペア単位・順序一致
- 形状ピン（距離分布・条件クラス・節ペア・種別）
- Leanマスク述語と `shares_no_token` の等価性: 両宇宙全体
  （主58,500／曖昧16,080）で不一致0
- Leanペア表（チャンク目標25）とPythonティアのペア単位・順序一致
- 裁定カバレッジ: DESCキー＝関与308条項、AMB_DESCキー＝43セグメント、バケットが
  must167／曖昧側69条項を分割、名指し欠落0、C/Dスナップショット
- 負の対照5件（群落とし・群外C・バケット除去・曖昧セグメント落とし・群外曖昧C）を
  すべて棄却
- 合成対照（距離64・71は内・距離63は異節55〜63・距離72と節欠落は残余・同行は別ティア・
  歴史的セグメント不発・ambProhib対must等）
- 生成器2件・sync の `--check` PASS（自分の時点。統合時に再確認すること）

## 生成器取り込み

`ga-lean/extract_semantic71.py`:

- `share_nothing_near_analysis` に `diff_6471` ティアを追加。返却キーは
  `main_diff_6471`／`amb_diff_6471`／`main_diff_section_beyond71`／
  `amb_diff_section_beyond71`。既存の `main_diff_section`／`amb_diff_section`
  （46,086／12,741）、`main_diff_section_beyond20`／`amb_diff_section_beyond20`
  （45,700／12,667）、`main_diff_section_beyond34`／`amb_diff_section_beyond34`
  （45,337／12,581）、`main_diff_section_beyond44`／`amb_diff_section_beyond44`
  （44,987／12,467）、`main_diff_section_beyond54`／`amb_diff_section_beyond54`
  （44,610／12,359）、`main_diff_section_beyond63`／`amb_diff_section_beyond63`
  （44,254／12,245）は合計の意味を維持。
- `generate()` に分割assert追加（diff_6471 + beyond71 = beyond63、
  near20 + diff_2134 + diff_3544 + diff_4554 + diff_5563 + diff_6471 + beyond71 =
  compiler22カテゴリ、主・曖昧）。
- Lean述語 `shareNothingDiff6471ConflictPair`／
  `ambShareNothingDiff6471ConflictPair`、ペア表
  `shareNothingDiff6471CandidatePairs`／
  `ambShareNothingDiff6471CandidatePairs`（チャンク目標25）、非空虚性定理
  `share_nothing_diff_6471_nonvacuous`／
  `amb_share_nothing_diff_6471_nonvacuous`（他ティアとの互いに素性、距離63・72・
  同節・同行・共有トークン等の不発を含む）。
- 統計ラベル `shareNothingDiff6471=378/98`。

生成表の再生成・sync済み。生成器2件・sync `--check` はすべてPASS
（自分の時点。系統Aの仕様編集と競合し得るため統合時に再確認すること）。

| ファイル | 行数（前→後） | SHA-256（後） |
|---|---|---|
| semantic71 | 13,790 → 14,420 | `986ebd7677e591f04e934e9dcf72f6c1f0e0f02204e5b678a9e4e2723e83e540` |
| normative71 | 1,333 → 1,333 | `184db06d1f0a8a5e0b38d3f977532a0781b40eda5447db3998a0d811e5793542` |
| lean4-all（主） | 25,655 → 26,293 | `7a072daaa8d6617f6cf1e823a2802d8e97ee829943c27a1509e11b5e9e60710c` |

主Leanヘッダ（GENERATED領域外）にround 51段落を追加し、宣言スナップショットを
726/670/54/44/1 = 1,495 から 753/676/54/44/1 = 1,528 へ実測更新した。

既存テストのピン追随（実測値のみ、期待緩和なし）:

- `test_compiler10_lean_split.py`: 主行数26,293・SHA、semantic宣言771、
  globals681、skeleton・level名数
- `test_k08_round5_lean_spec.py`: 宣言スナップショット753/676/54/44/1 = 1,528、
  主ヘッダ窓28,000→30,000（「still NOT a full re-extraction」は27,870文字目から
  始まり旧28,000窓に収まらなくなったため。compiler50のsemanticヘッダ窓追随と同種）

## 仕様ハッシュの並行移動

作業開始時の仕様SHA-256は
`c696fb03ca4b9cb09d980e416de160e4afc30802f680a815ebfd4dc6ec6046ab`。
回帰実行中に系統Aの並行編集で
`019cbbd646b54698413e23beaa620db7e8dc51b8c4ab1370683d334d00658243` へ移動したため、
生成表を再生成・syncした。条項527／曖昧70、モダリティ数、全ペア集合（本スライス
378/98、既存ティア、分割カテゴリ）は機械的に不変。統合時に仕様がさらに動いていれば、
ペア集合の移動を機械再確認すること（生成器2件・sync `--check` の再確認も含む）。

## テスト結果

- 新規 `test_compiler51_k08.py`: 15チェック全PASS
- K08関連回帰49スイート（compiler10、compiler12〜24、compiler26〜51、
  round10・11・12・2・2_partial8・5・6・7・9）: 初回実行では実行中の系統A仕様編集
  による生成表staleで round7・round9 の2スイートのみFAIL（他47スイートPASS）。
  再生成・sync後に失敗2スイートと compiler51・compiler50・compiler10・round5 を
  再実行し、全PASSを確認した（49スイート全体の再実行はしていない）
- 既知のstale／環境FAIL（round3 lean・harfbuzz、round4 semantic・gpos）は
  本弾では実行せず、触れていない
- 統合回帰は親が実行する。受け入れ31件の分母は合算していない

## Lean試行

semantic71単体（14,420行）をLean 4.22.0、timeout 60秒・仮想メモリ上限4GBで試行し、
timeout（exit 124）で未完了。**コンパイル成功は未確認**。主Lean全体の単一ファイル
コンパイルは未実施。

## 残る未裁定層

- 共有なし異節・行距離72以上: **主43,876／曖昧12,147**（分母は異節層
  主46,086／曖昧12,741の残余。次スライス候補は距離72〜80の主400／曖昧99）
- 素のマーカーなし義務
- マーク付き曖昧形式の独立義務としてのペアリング
- may/shouldペアリング（may×mustNot 1,980・should×mustNot 900、
  うちトークン共有あり424／202。compiler45報告の値、本弾では再測定なし）
- 既存スライスのdf境界依存（本スライス自体はdf非依存）
- Lean主単一ファイル全体コンパイル未実施、semantic71単体も成功未確認
- 義務矛盾不在は未証明（確定矛盾0件は本スライス内のみ）

## 変更ファイル

- `ga-lean/extract_semantic71.py`（生成器取り込み）
- `ga-lean/truesharp-7.1.0-rc1-semantic71-draft.lean`（再生成）
- `ga-lean/truesharp-7.1.0-rc1-normative71-draft.lean`（仕様ハッシュ行のみ再生成）
- `ga-lean/truesharp-7.1.0-rc1-lean4-all-draft.lean`（sync＋ヘッダ段落・スナップショット）
- `ga-lean/test_compiler51_k08.py`（新規）
- `ga-lean/test_compiler10_lean_split.py`、`ga-lean/test_k08_round5_lean_spec.py`
  （実測ピン追随のみ）
- `reports/compiler51-k08.md`（本報告）

ZIP作成・push・統合回帰・STATUS/README更新は行っていない。
