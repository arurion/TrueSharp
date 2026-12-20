# compiler53 系統B（K08）: 共有なし異節・行距離80〜86 主336／曖昧113 全件裁定

GA・凍結・完了宣言なし。rc64凍結版には触れていない（凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574` の不変を照合）。
仕様ファイル・`modify/`・`kit/`・STATUS.md・README・朝統合報告・ZIP・push には
触れていない（統合は親）。

## スライス選定（測定値）

compiler52で共有なし異節・距離72〜79（主349／曖昧90）が裁定済みのため、残る共有なし
異節・距離80以上 主43,527／曖昧12,057 から、近接ティア方式を継続する。距離80〜87は
主375／曖昧123（計498）で1弾の目安（概ね450〜500ペア）の上限に寄るため、実測で
上端を86に調整した。

- 距離80〜85: 主273／曖昧102（計375）
- **距離80〜86: 主336／曖昧113（計449）← 本弾で全件裁定**
- 距離80〜87: 主375／曖昧123（計498）
- 距離80〜88: 主401／曖昧134（計535）
- 距離87以上: 主43,191／曖昧11,944

定義: 主は live must × live mustNot、曖昧は非歴史的曖昧セグメント × live
反対モダリティ条項で、いずれも表層トークン・バッククォートトークン・thEmitコードの
いずれも共有せず（`shares_no_token`）、両節インデックスが存在して異なり、行距離
80〜86。所属判定にdf閾値を使わないため、条項抽出を前提にdf非依存。節インデックス
欠落（現行仕様では0件）はスライスに入らず残余側に残る。

## 分割算術（分母を混ぜない）

- 主宇宙58,500 = チャネル2,899 + thEmit28 + gated-obj841 + gated-surface6,833 +
  同行87 + 近接194 + 距離3–6 307 + 距離7–20 318 + 距離21–34 320 + 距離35–60 334 +
  距離61以上253 + 異節距離1〜20 386 + 異節距離21〜34 363 + 異節距離35〜44 350 +
  異節距離45〜54 377 + 異節距離55〜63 356 + 異節距離64〜71 378 +
  異節距離72〜79 349 + **異節距離80〜86 336** + 異節距離87以上43,191
- 曖昧宇宙16,080 = チャネル1,825 + gated-surface1,100 + 同行23 + 近接53 +
  距離3–6 87 + 距離7–20 79 + 距離21–34 86 + 距離35–60 74 + 距離61以上12 +
  異節距離1〜20 74 + 異節距離21〜34 86 + 異節距離35〜44 114 + 異節距離45〜54 108 +
  異節距離55〜63 114 + 異節距離64〜71 98 + 異節距離72〜79 90 +
  **異節距離80〜86 113** + 異節距離87以上11,944
- 386 + 363 + 350 + 377 + 356 + 378 + 349 + 336 + 43,191 = 46,086、
  74 + 86 + 114 + 108 + 114 + 98 + 90 + 113 + 11,944 = 12,741
  （compiler22の `nothing_diff_section` カテゴリとペア単位・順序一致を機械検証）
- 336 + 43,191 = 43,527、113 + 11,944 = 12,057（compiler52の beyond79 残余と一致）

形状: 主は must143条項／mustNot120群、条件クラス [178,157,1,0]、節ペア60種
（最大は3.5–3.6.1の39件）。曖昧は40セグメント／78条項、条件クラス [80,32,1,0]、
種別 ambProhib54／ambPermit43／ambDuty16、条項モダリティ mustNot59／must54。
距離分布は新規テストにピン留め。

## 裁定結果

全449ペアを読解し、主はmustNot群ごと、曖昧はセグメントごとに、テーマ別バケットの
サブクラスタへ分けて裁定した。関与条項275件・曖昧セグメント40件すべてに要約
（DESC／AMB_DESC）を書き、根拠が全メンバーを名指しすることを機械照合した
（名指し 主336／曖昧113、欠落0）。

- **主: C2／D334**
- **曖昧: C0／D113**
- **確定矛盾: 0件（本スライス内のみ）**。義務矛盾不在は未証明のまま。

C（同一機構の相補・協調側）:

- 主 467×442、468×442: 既存コードの参照先を変更してはならない禁止と、
  再構築テーブルの意味論的等価義務（Modify保持機構の両側。compiler41の
  444/445×442、compiler52の467/468×446と同較正）

それ以外は同一機構の両側と言えるペアが本スライスに無かった。幾何抽出禁止は
明示cast・void戻り義務と、厳密性・閾値凍結禁止はDead関数／prep・cast義務と、
Modify保持禁止はオプション優先順位・型注釈・再計算義務と、いずれも異なる行為・
対象で対になっている。一般不変性義務対個別の対除外など、compiler22/40〜52の
較正に従いDとした。曖昧も同一機構の両側は無かった（amb43の循環辺定義は
compiler41の対である再帰禁止ではなくStorage／複合禁止と、amb51の解決不能競合
TH073はcompiler41の対であるオプション優先順位ではなく実行順序義務と対になって
いるためD）。

## 機械検証

新規テスト `ga-lean/test_compiler53_k08.py`（15チェック、全PASS）:

- スライス定義（live・反対モダリティ・共有なし・異節・距離80〜86、チャネルおよび
  同行・同一節全ティア・異節距離1〜20・異節距離21〜34・異節距離35〜44・
  異節距離45〜54・異節距離55〜63・異節距離64〜71・異節距離72〜79と互いに素）、
  条項527／曖昧70・モダリティ数不変
- 分割算術（上記）と、compiler22カテゴリとのペア単位・順序一致
- 形状ピン（距離分布・条件クラス・節ペア・種別）
- Leanマスク述語と `shares_no_token` の等価性: 両宇宙全体
  （主58,500／曖昧16,080）で不一致0
- Leanペア表（チャンク目標25）とPythonティアのペア単位・順序一致
- 裁定カバレッジ: DESCキー＝関与275条項、AMB_DESCキー＝40セグメント、バケットが
  must143／曖昧側78条項を分割、名指し欠落0、C/Dスナップショット
- 負の対照5件（群落とし・群外C・バケット除去・曖昧セグメント落とし・群外曖昧C）を
  すべて棄却
- 合成対照（距離80・86は内・距離79は異節72〜79・距離87と節欠落は残余・同行は別ティア・
  歴史的セグメント不発・ambProhib対must等）
- 生成器2件・sync の `--check` PASS（自分の時点。統合時に再確認すること）

## 生成器取り込み

`ga-lean/extract_semantic71.py`:

- `share_nothing_near_analysis` に `diff_8086` ティアを追加。返却キーは
  `main_diff_8086`／`amb_diff_8086`／`main_diff_section_beyond86`／
  `amb_diff_section_beyond86`。既存の `main_diff_section`／`amb_diff_section`
  （46,086／12,741）、`main_diff_section_beyond20`／`amb_diff_section_beyond20`
  （45,700／12,667）、`main_diff_section_beyond34`／`amb_diff_section_beyond34`
  （45,337／12,581）、`main_diff_section_beyond44`／`amb_diff_section_beyond44`
  （44,987／12,467）、`main_diff_section_beyond54`／`amb_diff_section_beyond54`
  （44,610／12,359）、`main_diff_section_beyond63`／`amb_diff_section_beyond63`
  （44,254／12,245）、`main_diff_section_beyond71`／`amb_diff_section_beyond71`
  （43,876／12,147）、`main_diff_section_beyond79`／`amb_diff_section_beyond79`
  （43,527／12,057）は合計の意味を維持。
- `generate()` に分割assert追加（diff_8086 + beyond86 = beyond79、
  near20 + diff_2134 + diff_3544 + diff_4554 + diff_5563 + diff_6471 + diff_7279 +
  diff_8086 + beyond86 = compiler22カテゴリ、主・曖昧）。
- Lean述語 `shareNothingDiff8086ConflictPair`／
  `ambShareNothingDiff8086ConflictPair`、ペア表
  `shareNothingDiff8086CandidatePairs`／
  `ambShareNothingDiff8086CandidatePairs`（チャンク目標25）、非空虚性定理
  `share_nothing_diff_8086_nonvacuous`／
  `amb_share_nothing_diff_8086_nonvacuous`（他ティアとの互いに素性、距離79・87・
  同節・同行・共有トークン等の不発を含む）。
- 統計ラベル `shareNothingDiff8086=336/113`。

生成表の再生成・sync済み。生成器2件・sync `--check` はすべてPASS
（自分の時点。系統Aの仕様編集と競合し得るため統合時に再確認すること）。

| ファイル | 行数（前→後） | SHA-256（後） |
|---|---|---|
| semantic71 | 15,032 → 15,666 | `f4a7e64a6f0d46b631cb43649eb7dc2bfa6af0be8bd47723b58773831527cfca` |
| normative71 | 1,333 → 1,333 | `61c857a975f391bad2782998107ee176f0a1fbb508ef4e98dcdcf43769e1b851` |
| lean4-all（主） | 26,913 → 27,555 | `1e063836ef1a7365c6d33207e54a80e4a3eb0ad184a85ced151690be9cf5b3d0` |

主Leanヘッダ（GENERATED領域外）にround 53段落を追加し、宣言スナップショットを
778/682/54/44/1 = 1,559 から 804/688/54/44/1 = 1,591 へ実測更新した
（theorem +26／def +6）。

既存テストのピン追随（実測値のみ、期待緩和なし）:

- `test_compiler10_lean_split.py`: 主行数27,555・SHA、semantic宣言834、
  globals763、skeleton・level名数
- `test_k08_round5_lean_spec.py`: 宣言スナップショット804/688/54/44/1 = 1,591

## 仕様ハッシュの並行移動

作業開始時の仕様SHA-256は
`2880c9525f25f2c7fce958e34ca7abc18d1b2a065d035d704f5e2781ae192c3d`。
回帰実行中に系統Aの並行編集で
`0b6d13e60b335f0ceb622f0ed49f38b4b2a0cc370c0bf325abedfa8126483113` へ移動したため、
生成表を再生成・syncした。条項527／曖昧70、モダリティ数、全ペア集合（本スライス
336/113、既存ティア、分割カテゴリ）は機械的に不変。統合時に仕様がさらに動いていれば、
ペア集合の移動を機械再確認すること（生成器2件・sync `--check` の再確認も含む）。

## テスト結果

- 新規 `test_compiler53_k08.py`: 15チェック全PASS
- K08関連回帰51スイート（compiler10、compiler12〜24、compiler26〜53、
  round10・11・12・2・2_partial8・5・6・7・9）: 初回実行では実行中の系統A仕様編集
  による生成表staleで compiler34以降がFAIL（compiler10・12〜33はPASS）。
  再生成・sync後に compiler10・34〜53とround系9スイート（計30スイート）を再実行し、
  全PASSを確認した（51スイート全体の単一実行はしていない）
- 既知のstale／環境FAIL（round3 lean・harfbuzz、round4 semantic・gpos）は
  本弾では実行せず、触れていない
- 統合回帰は親が実行する。受け入れ31件の分母は合算していない

## Lean試行

semantic71単体（15,666行）をLean 4.22.0、timeout 60秒・仮想メモリ上限4GBで試行し、
timeout（exit 124）で未完了。**コンパイル成功は未確認**。主Lean全体の単一ファイル
コンパイルは未実施。

## 残る未裁定層

- 共有なし異節・行距離87以上: **主43,191／曖昧11,944**（分母は異節層
  主46,086／曖昧12,741の残余。次スライス候補は距離87〜95の主317／曖昧139、
  または距離87〜96の主351／曖昧147）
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
- `ga-lean/test_compiler53_k08.py`（新規）
- `ga-lean/test_compiler10_lean_split.py`、`ga-lean/test_k08_round5_lean_spec.py`
  （実測ピン追随のみ）
- `reports/compiler53-k08.md`（本報告）

ZIP作成・push・統合回帰・STATUS/README更新は行っていない。
