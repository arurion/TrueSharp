# compiler47 系統B（K08）: 共有なし異節・行距離21〜34 主363／曖昧86 全件裁定

GA・凍結・完了宣言なし。rc64凍結版には触れていない。仕様ファイル・`modify/`・`kit/`・
STATUS.md・README・朝統合報告・ZIP・push には触れていない（統合は親）。

## スライス選定（測定値）

compiler46で共有なし異節・距離1〜20（主386／曖昧74）が裁定済みのため、残る共有なし
異節・距離21以上 主45,700／曖昧12,667 から、近接ティア方式を継続する。

- **距離21〜34: 主363／曖昧86（計449）← 本弾で全件裁定**
- 距離35〜60のみ: 主989／曖昧291（計1,280）
- 距離35以上: 主45,337／曖昧12,581

距離21〜34は1弾の目安（概ね400ペア前後）に収まり、上端34はcompiler43の距離34境界と
一致する。定義: 主は live must × live mustNot、曖昧は非歴史的曖昧セグメント × live
反対モダリティ条項で、いずれも表層トークン・バッククォートトークン・thEmitコードの
いずれも共有せず（`shares_no_token`）、両節インデックスが存在して異なり、行距離
21〜34。所属判定にdf閾値を使わないため、条項抽出を前提にdf非依存。節インデックス
欠落（現行仕様では0件）はスライスに入らず残余側に残る。

## 分割算術（分母を混ぜない）

- 主宇宙58,500 = チャネル2,899 + thEmit28 + gated-obj841 + gated-surface6,833 +
  同行87 + 近接194 + 距離3–6 307 + 距離7–20 318 + 距離21–34 320 + 距離35–60 334 +
  距離61以上253 + 異節距離1〜20 386 + **異節距離21〜34 363** + 異節距離35以上45,337
- 曖昧宇宙16,080 = チャネル1,825 + gated-surface1,100 + 同行23 + 近接53 +
  距離3–6 87 + 距離7–20 79 + 距離21–34 86 + 距離35–60 74 + 距離61以上12 +
  異節距離1〜20 74 + **異節距離21〜34 86** + 異節距離35以上12,581
- 386 + 363 + 45,337 = 46,086、74 + 86 + 12,581 = 12,741（compiler22の
  `nothing_diff_section` カテゴリとペア単位・順序一致を機械検証）
- 363 + 45,337 = 45,700、86 + 12,581 = 12,667（compiler46の beyond20 残余と一致）

形状: 主は must168条項／mustNot126群、条件クラス [210,146,5,2]、節ペア68種
（最大は3.6–3.6.1の49件）。曖昧は36セグメント／55条項、条件クラス [60,26,0,0]、
種別 ambProhib45／ambPermit32／ambDuty8／ambShould1、条項モダリティ must45／
mustNot41。距離分布は新規テストにピン留め。

## 裁定結果

全449ペアを読解し、主はmustNot群ごと、曖昧はセグメントごとに、テーマ別バケットの
サブクラスタへ分けて裁定した。関与条項305件・曖昧セグメント36件すべてに要約
（DESC／AMB_DESC）を書き、根拠が全メンバーを名指しすることを機械照合した
（名指し 主363／曖昧86、欠落0）。

- **主: C5／D358**
- **曖昧: C1／D85**
- **確定矛盾: 0件（本スライス内のみ）**。義務矛盾不在は未証明のまま。

C（同一機構の相補・協調側）:

- 主 318×305: PreserveNativeOutlines時の丸め吸着・最小距離スナップ抑止と、
  Phase 2のMDAP/MDRP/MIRPフラグ選択（preserve時0x00）義務
- 主 444×440、444×441、445×440、445×441: メタデータ／UPEMの固定値上書き禁止と、
  非対応UPEMを黙って2048として処理せずTH070で止める義務
- 曖昧 amb12×68: ゼロ多相形が単位期待型を満たす規定（代入への非適用は変更しないと
  明記）と、スカラー0の単位型変数への代入禁止

Dは異なる行為・対象のペア、および一般不変性義務対個別の対除外など、
compiler22/40〜46の較正に従う。

## 機械検証

新規テスト `ga-lean/test_compiler47_k08.py`（15チェック、全PASS）:

- スライス定義（live・反対モダリティ・共有なし・異節・距離21〜34、チャネルおよび
  同行・同一節全ティア・異節距離1〜20と互いに素）、条項527／曖昧70・モダリティ数不変
- 分割算術（上記）と、compiler22カテゴリとのペア単位・順序一致
- 形状ピン（距離分布・条件クラス・節ペア・種別）
- Leanマスク述語と `shares_no_token` の等価性: 両宇宙全体
  （主58,500／曖昧16,080）で不一致0
- Leanペア表（チャンク目標25）とPythonティアのペア単位・順序一致
- 裁定カバレッジ: DESCキー＝関与305条項、AMB_DESCキー＝36セグメント、バケットが
  must168／曖昧側55条項を分割、名指し欠落0、C/Dスナップショット
- 負の対照5件（群落とし・群外C・バケット除去・曖昧セグメント落とし・群外曖昧C）を
  すべて棄却
- 合成対照（距離21・34は内・距離20は異節近接・距離35と節欠落は残余・同行は別ティア・
  歴史的セグメント不発・ambProhib対must等）
- 生成器2件・sync の `--check` PASS

## 生成器取り込み

`ga-lean/extract_semantic71.py`:

- `share_nothing_near_analysis` に `diff_2134` ティアを追加。返却キーは
  `main_diff_2134`／`amb_diff_2134`／`main_diff_section_beyond34`／
  `amb_diff_section_beyond34`。既存の `main_diff_section`／`amb_diff_section`
  （46,086／12,741）と `main_diff_section_beyond20`／`amb_diff_section_beyond20`
  （45,700／12,667）は合計の意味を維持。
- `generate()` に分割assert追加（diff_2134 + beyond34 = beyond20、
  near20 + diff_2134 + beyond34 = compiler22カテゴリ、主・曖昧）。
- Lean述語 `shareNothingDiff2134ConflictPair`／
  `ambShareNothingDiff2134ConflictPair`、ペア表
  `shareNothingDiff2134CandidatePairs`／
  `ambShareNothingDiff2134CandidatePairs`（チャンク目標25）、非空虚性定理
  `share_nothing_diff_2134_nonvacuous`／
  `amb_share_nothing_diff_2134_nonvacuous`（他ティアとの互いに素性、距離20・35・
  同節・同行・共有トークン等の不発を含む）。
- 統計ラベル `shareNothingDiff2134=363/86`。

生成表の再生成・sync済み。生成器2件・sync `--check` はすべてPASS。

| ファイル | 行数（前→後） | SHA-256（後） |
|---|---|---|
| semantic71 | 11,392 → 11,967 | `04bf33e4315413ea668d8bbb158b5fe37fce813dca117e4d648d21f2bd6c4053` |
| normative71 | 1,333 → 1,333 | `1300915e8846172585fb57717032517b3b71427e93be315db94a4fc9a4a302c3` |
| lean4-all（主） | 23,225 → 23,808 | `9d7129c54bb1be69927d0f69ba74e60f9cdd67ca25150394748f0e771b415a9e` |

主Leanヘッダ（GENERATED領域外）にround 47段落を追加し、宣言スナップショットを
619/646/54/44/1 = 1,364 から 645/652/54/44/1 = 1,396 へ実測更新した。

既存テストのピン追随（実測値のみ、期待緩和なし）:

- `test_compiler10_lean_split.py`: 主行数23,808・SHA、semantic宣言639、
  globals505、skeleton・level名数
- `test_k08_round5_lean_spec.py`: 宣言スナップショット645/652/54/44/1 = 1,396、
  ヘッダ窓27,000 → 28,000
- ヘッダ窓26,000 → 27,000（semanticヘッダの「NOT established」が26,115文字目へ移動）:
  `test_compiler21〜24,26〜44_k08.py`、`test_k08_round10/11/12_k08.py`（主ヘッダ窓も
  同様）、`test_k08_round6/7/9_k08.py`（主ヘッダ窓）

## 仕様ハッシュの並行移動

作業開始時の仕様SHA-256は
`e86065e4585bd560d8e6ff2d86fd54f0e8e361df4883e4bfe617b73ecfa25f35`。
作業中に系統Aの並行編集で
`774b01b2a5ec9d1bacbfd9e5626f3a1ac4953e071fa0bc04af107a1177496ada` へ移動したため、
生成表を再生成・syncした。条項527／曖昧70、モダリティ数、全ペア集合（本スライス
363/86、既存ティア、分割カテゴリ）は機械的に不変で、生成差分は仕様ハッシュ行のみ。
統合時に仕様がさらに動いていれば、ペア集合の移動を機械再確認すること。

## テスト結果

- 新規 `test_compiler47_k08.py`: 15チェック全PASS
- K08関連回帰45スイート（compiler10、compiler12〜24、compiler26〜47、
  round10・11・12・2・2_partial8・5・6・7・9）: 全PASS
  （回帰途中で系統Aの仕様編集が入り一度stale FAILとなったため、再生成・syncと
  ヘッダ窓ピン追随の後に全件再実行して確認）
- 既知のstale／環境FAIL（round3 lean・harfbuzz、round4 semantic・gpos）は
  本弾では実行せず、触れていない
- 統合回帰は親が実行する

## Lean試行

semantic71単体（11,967行）をLean 4.22.0、timeout 90秒・仮想メモリ上限4GBで試行し、
timeout（exit 124）で未完了。**コンパイル成功は未確認**。主Lean全体の単一ファイル
コンパイルは未実施。

## 残る未裁定層

- 共有なし異節・行距離35以上: **主45,337／曖昧12,581**（分母は異節層
  主46,086／曖昧12,741の残余。次スライス候補は距離35〜60の主989／曖昧291を
  さらに割る形）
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
- `ga-lean/test_compiler47_k08.py`（新規）
- `ga-lean/test_compiler10_lean_split.py`、`ga-lean/test_k08_round5_lean_spec.py`、
  `ga-lean/test_compiler21〜24,26〜44_k08.py`、`ga-lean/test_k08_round6/7/9/10/11/12_k08.py`
  （実測ピン追随のみ）
- `reports/compiler47-k08.md`（本報告）

ZIP作成・push・統合回帰・STATUS/README更新は行っていない。
