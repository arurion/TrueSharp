# TrueSharp 第百七十六弾（compiler178）C系統: F5着手（総命令数の合算推定）

作業場 `~/workspace/projects/truesharp/7.1.0-rc1`。版番号は
`7.1.0-beta2` のまま。完走保証・正式完成の宣言ではない。
同期・commit・push は統合担当（本系統では行っていない）。

## 設計

FreeType `TT_RunIns` の総命令数上限 1,000,000 は実行単位
（`fpgm` トップレベル／`prep`／各グリフ）ごとに課される。
グリフ同士・`prep`・`fpgm` を跨いだ合計には上限は課され
ないため、合算は単位ごとに行い、フォント全体では最悪単位
（`worst_unit`）を報告する。全グリフを1回ずつ実行した
場合の合計 `all_glyphs_once_known` は参考値として別に持ち、
上限とは比較しない（「他グリフ分」はこの単位ごとの推定と
最悪単位報告として実装した。文字どおり全グリフ合計を上限と
比較すると、実際には完走する多グリフフォントを誤警告する）。

新規モジュール `kit/patched/ins_estimate.py`:

- バイトコード静的推定 `estimate_code`: 区間 `[lo, hi]`、
  分岐平均の点推定 `known`、上限不明の理由 `unknown` を返す。
  計数規則は `ftruncnt` INSCNT 実測で確認した
  （複数値 push は1命令、IF スキップ側と FDEF 本体は
  不算入、CALL は本体+ENDF、LOOPCALL は
  1+回数×(本体+ENDF)、SLOOP 付き命令も1命令）。
- `CALL`／定数回数 `LOOPCALL` は `fpgm` 本体を展開する。
  コンパイラ生成ヘルパは分岐平均が除算系を大きく過小推定
  するため、INSCNT 実測コスト表 `HELPER_KNOWN_COSTS`
  （代表引数の最大標本）と `lerp32_known_cost(k)`
  （stab 固定係数式の lerp 項と同一式）で `known` を置換する。
- 後方ジャンプ（実行時依存ループ）、未知 fid の CALL、動的
  回数 LOOPCALL、再帰、未定義 opcode、切れた push は
  `hi=None` + `unknown` 理由。`known` は1回分であり、
  無警告は完走保証ではない。
- `stab select = All` 断片は頂点数比例で静的走査では
  16倍アンロール1回分しか数えられないため、固定係数式
  `stab_all_estimate`（仕様5.6.2節3項）の点推定へ置換して
  合算する。`RandomSinglePoint` は頂点数に比例しないため
  静的推定で足りる。

統合:

- Standalone（`fullpath`）: グリフごとに断片別推定を合算し
  `result.resource['instruction_estimate']` へ
  `fpgm`／`prep`／全グリフ単位の報告を入れる。
- Modify（`generate`）: `Generated.instruction_estimate` へ
  同形式で入れる。モード別に既存分を合算する
  （replace は生成分のみ、keep-append は既存＋GS_INIT＋
  生成分、keep／生成分なし keep-append は既存のみ。
  `prep`／`fpgm` も同様）。対象外グリフも単位ごとに推定する。
- 警告条件の改善（既存 `TH238` の範囲）: stab All グリフで
  断片単独が上限以下でも、合算 `known` が上限を超えれば
  グリフごとに `TH238` を1件出す。警告のみで出力は生成し、
  受理範囲は狭めていない。stab を含まない単位の超過は
  現行では報告のみ（下記決定材料）。

## 誤差帯実測

`ftruncnt` INSCNT（グリフ単位、range=3）との比較。
比は推定 `known`／実測。1未満は危険側（過小推定）。

| ケース | known | 実測 | 比 | 備考 |
|---|---:|---:|---:|---|
| align のみ P=120 | 144 | 144 | 1.000 | 直線列は厳密 |
| All Discrete P=120 | 653,744 | 649,489 | 1.007 | |
| All Discrete P=180 | 977,804 | 973,112 | 1.005 | |
| All Continuous k=10 P=64, t=3 | 945,688 | 926,946 | 1.020 | |
| All Continuous k=10^9+7 P=16, t=k/3 | 808,744 | 813,501 | **0.994** | 危険側 −0.6% |
| RSP Discrete P=120 | 20,026 | 11,912 | 1.681 | ヘルパ実測コストが安全側 |
| RSP Continuous k=10 P=120, t=3 | 40,748 | 30,283 | 1.346 | |
| RSP Continuous k=10^9+7 P=120 | 76,020 | 102,261 | **0.743** | 危険側 −26% |
| All Disc P=120 + when | 656,745 | 652,490 | 1.007 | when 分は厳密 |
| All Disc P=120 + compute 除算 | 657,072 | 653,373 | 1.006 | compute 分単独では過小 |
| All Disc P=120 + 重い while | 655,250 | 46,087 で err=139 | — | 後方ジャンプ上限で先に停止。`hi=None`, unknown=`loop-backjump` 等。無警告だが完走しない実例 |
| 複数グリフ A stab P=120 / B align P=400 | A 653,744 / B 424 | A 649,489 / B 424 | 1.007 / 1.000 | 最悪単位 A、参考合計 654,168 |
| Modify replace 既存30,000+stab P=180 | 977,607 | 972,896 | 1.005 | 既存分は除去され合算に入らない。警告なし |
| Modify keep-append 同上 | 1,007,636 | 1,000,001 で err=139 | — | 既存30,000+GS_INIT を合算し `TH238`。断片単独 977,600 は上限以下 |
| Modify 既存 prep 100 / fpgm トップ | 100 / 12 | 100 / 12 | 1.000 | keep-append 時 |

危険側ケースを正直に残す: All Continuous 大 k で −0.6%、
RSP Continuous 大 k で −26%、実行時依存ループは上限不明で
無警告のまま止まり得る。逆に RSP Discrete／Continuous
小 k は +35〜68% の安全側過大推定で、上限近傍では
完走するプログラムへの誤警告があり得る。

FreeType 前提の実測: 上限到達を FreeType 2.12.1
（仕様実測、`ftrun2121`／`ftruncnt`）に加え、システム
FreeType 2.13.2 でも確認した（stab All Discrete P=184 は
pedantic err=0、P=192 は pedantic err=139／default err=0
で途中打ち切り）。検証範囲はこの2版であり、他
ラスタライザの同一挙動は主張しない。

## 警告／エラー方針の決定材料

現行実装は A。B は不採用を推奨、C は凍結前の決定事項。

- A（実装済み）: `TH238` 警告のまま、stab All グリフの
  合算 `known > 1,000,000` で警告。出力は生成する。
  受理範囲を狭めず必須3用途を壊さない（チューリング完全で
  遊ぶ用途のループは上限不明として警告もエラーも増やさない。
  既存フォント改造で保持分が既に上限超でも作業は止まらない）。
  弱点は誤警告（RSP 系の安全側過大）と見逃し
  （大 k 過小、ループ上限不明）。
- B（エラー化）: 推定超過を致命診断にする案。他
  ラスタライザでは完走し得ること、ppem 分岐・ホスト時刻の
  最悪側推定であること、既存保持分だけで上限超のフォントの
  無関係な改造まで止めることから、必須3用途を壊す。
  修正条項9の確認条件に照らして不採用を推奨する。
- C（診断コード新設）: `TH238` の意味は従来「stab All
  断片単独推定の超過」であり、合算への条件拡張は意味の
  拡張に当たる。版番号決定の条件「既存診断コードの意味を
  変えない」を厳密に取るなら、凍結前に次のどちらかを
  決める必要がある。
  1. `TH238` を「stab All 起因の総命令数上限リスク」
     （断片＋合算）と再定義して受け入れる（名称
     `StabAllInstructionCapRisk` の範囲内という整理）。
  2. `TH238` は断片単独のままに戻し、合算超過・stab を
     含まない単位（prep／compute／既存命令）の超過へ
     新規警告コードを割り当てる。候補は未使用の
     **`TH239`（案: `InstructionCapRiskAggregate`）**。
     stab を含まない単位の超過を警告化するなら、現行
     `TH238` の名称では意味が合わないため新設が妥当。
  本系統では勝手に新設せず、A の形で実装して材料として
  報告する。閾値は `known > 上限` を推奨する
  （`hi > 上限` はヘルパ分岐上限の爆発で誤警告が多く、
  `lo > 上限` は合算分岐を見逃す。安全側マージン
  例えば 0.98 倍は境界近傍の誤警告と引き換えであり、
  実測コーパスが増えるまで入れない）。

## 文書の一致

`LIMITATIONS.md`（K06節）、`README.md`（2箇所）、
`docs/faq.md`、`docs/release-notes.md`、`diag_catalog.py`
の `TH238` ヒント、仕様 5.6.2節3項・7.1.3節 `TH238` 行・
7.2節2項を、合算推定・誤差帯・完走保証なし・FreeType
検証範囲 2.12.1／2.13.2・他ラスタライザ同一挙動は
主張しない、で一致させた。完走保証なしの現行明記は維持。

## テスト

- 新規 `test_compiler178_f5_c.py`: **26 PASS / 0 FAIL**
  （計数規則、合算単位、Standalone 合算警告／無警告、
  RSP 区間、重いループ unknown、複数グリフ、INSCNT 照合
  2件（危険側記録含む）、Modify replace／keep-append／
  対象外グリフ、文書一致、配布登録、版番号）。
- 既存関連:
  - `kit/patched/test_k06_round2.py`: 36/36 PASS
  - `kit/patched/test_k06_round7.py`: 34/34 PASS
  - `kit/patched/test_k06_round8.py`: 25/25 PASS
  - `modify/test_k06_round3.py`: 41/41 PASS
  - `modify/test_k06_round7.py`: 16/16 PASS
  - `modify/test_k06_round8.py`: 10/10 PASS
  - `kit/patched/test_compiler127_k06_stab_cap.py`:
    **13 PASS / 3 FAIL**。FAIL はいずれも旧文面の固定
    （`spec-closure-wording`、`diag-catalog-message`、
    `docs-closure-wording`）で、合算推定導入に伴う仕様・
    文書文面の変更が原因。挙動ケース（断片超過警告、
    重い compute で無警告、Modify 境界等）は全て PASS。
    期待緩和はせず、統合時に新文面へ追随させる必要がある
    ものとして残す。

## 編集ファイル一覧

- 新規: `kit/patched/ins_estimate.py`、
  `test_compiler178_f5_c.py`、`reports/compiler178-c.md`
- 実装: `kit/patched/fullpath.py`（import、stab 推定記録、
  グリフ合算、`TH238` 条件、resource 報告、旧コメント是正）、
  `modify/generate.py`（import、`Generated` 欄、stab 推定
  受け渡し、生成部品列、合算関数、警告条件、旧 docstring 是正）
- 配布: `setup.py`、`MANIFEST.in`（`ins_estimate` 登録）
- 文書: `LIMITATIONS.md`、`README.md`、`docs/faq.md`、
  `docs/release-notes.md`、`diag_catalog.py`、
  `spec/truesharp-spec-7.1.0-rc1-draft.md`
- 統合報告・スナップショット・決定記録は編集していない。

## F5 ゲートの進捗と残り

進んだこと: 既存命令・他グリフ分を含む実行単位ごとの
合算推定（両プロファイル）、誤差帯の代表実測、合算超過時の
警告条件改善、FreeType 前提の文書一致。これで F5 の
「合算推定と上限超過時の扱い」は警告方針 A として実装・
実測まで進んだ。

残り:

1. `TH238` 意味拡張の受け入れか `TH239` 新設かの決定
   （上記 C）。stab を含まない単位の超過を警告化するかも
   同時に決める。
2. CLI 表示への露出（現行は内部 API の報告のみ。
   `--format json` 等へ出すかは未決定）。
3. 直接 Payload 経路（`modify_proto`）には警告チャネルが
   無く合算推定を入れていない。
4. 定数境界 `for` 等、反復回数が静的に分かるループの
   推定（現行は上限不明）。既存 CALL 多用ヒントの
   実フォントコーパスでの誤差帯追加実測。
5. Modify で対象外全グリフを推定する性能の大規模
   フォント実測（未測定）。
6. 仕様変更に伴う K08 裁定・Lean 隔離側への追随要否の
   確認（決定記録の F6 方針どおり、変更箇所の裁定済み
   主張はそのまま引き継がない）。
7. `test_compiler127_k06_stab_cap.py` の文面固定3件の
   追随（統合時）。

残 FAIL: 上記 compiler127 文面3件のみ（本系統の変更に
起因する意図的な文面変更）。新規テストと他の関連テストは
全件 PASS。
