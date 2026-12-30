# TrueSharp 第百七十七弾（compiler179）C系統: F5 合算警告の確定

作業場 `~/workspace/projects/truesharp/7.1.0-rc1`。版番号は
`7.1.0-beta2` のまま。完走保証・正式完成・GA・凍結の宣言では
ない。FreeType のみを前提とし、他ラスタライザの同一挙動は
主張しない。同期・commit・push・ZIP は統合担当（本系統では
行っていない）。

## 決定: TH238 意味拡張ではなく TH239 新設

合算命令数警告は新規 **`TH239: InstructionCapRiskAggregate`**
とし、`TH238: StabAllInstructionCapRisk` の意味は従来どおり
「`stab select = All` 断片単独の推定超過」に戻した
（compiler178 で入れた「stab All グリフの合算超過でも TH238」
は TH239 へ移した）。同一グリフで断片単独も超過する場合は
`TH238` を優先し二重警告しない。`prep`／`fpgm` 単位と
stab を含まないグリフ単位の合算超過も TH239 の対象である。

根拠:

- **凍結粒度**: 凍結するのは診断コードIDの意味・終了コード・
  単一エラー時の発火条件（修正条項8・決定記録）。合算超過を
  TH238 に含めると、単一エラー時の発火条件が「断片単独」から
  「断片単独または合算」へ変わり、意味そのものの変更になる。
- **既存 TH238 の意味（stab cap risk）**: 名称・仕様5.6.2節3項の
  固定係数式・境界実測（Discrete P=184 無警告／188 警告等）は
  すべて断片単独に紐付いている。合算は成分（整列・when・
  compute・既存命令・ループ）も誤差の出所も別であり、同じ
  コードに混ぜると利用者が対処（頂点数を減らす／
  RandomSinglePoint 化、対、保持命令・反復回数を減らす）を
  区別できない。
- **版番号決定の条件**: 正式版 `7.1.0` の条件に「既存診断
  コードの意味を変えない」がある。TH239 新設はこの条件を
  満たし、意味拡張は条件に触れる。
- **診断登録表**: TH239 は未使用であり、警告帯
  （TH201〜TH239）の次番号として自然である。並行する
  Track B/F4 の `TH075`（抽出安全上限、幾何抽出フェーズ）と
  は別コード・別フェーズで衝突しない。登録総数は TH075 と
  合わせて 92→94 コードとなり、件数表記（README・
  LIMITATIONS・cli-reference・faq・tutorial・
  formal-completion-criteria・統合報告・diag_catalog・
  test_cli）を 94 へ同期した。Track B の
  `test_compiler179_f4_b.py` の「93 codes」ピンは統合時に
  94 へ追随が必要である（本系統では他系統ファイルを
  編集していない）。

## 危険側過小推定への対策方針（実装済み）

一律の安全係数は掛けない（Discrete 系は実測で安全側
1.005〜1.007 であり、一律係数は境界近傍の誤警告を増やす
だけである）。代わりに、実測で危険側と分かった成分だけを
補正した **risk 推定 `known_risk`** で TH239 を判定する。

- `stab` All Continuous 断片: 固定係数式の **+1%**
  （compiler178 実測比 0.994。今回再測: known 808,744 /
  risk 816,831 / 実測 813,501 で risk が実測を覆う）。
- `RandomSinglePoint` Continuous 断片: 分岐平均で半分に
  数えた `lerp32` 呼出4件の残り2件分を加算
  （実測比 0.743。今回再測: known 76,020 / risk 115,064 /
  実測 102,261）。k が小さい間は known 自体が安全側
  （実測比 1.35〜1.53）であり、補正で誤警告が増えるのは
  上限近傍の数%帯だけである。
- 上限不明（実行時依存ループ・未知呼出・動的 LOOPCALL 等）
  は警告コードにはせず、**明示的な unknown** として報告・
  CLI 露出する。警告化するとチューリング完全で遊ぶ用途の
  通常ループまで誤警告するためである。ただし1回分 known
  自体が上限を超えれば TH239 が出る。
- 定数境界ループの合算により、従来無警告だった重い
  `while (i < 200000) { s = s + i % 7; ... }` は
  known 300,000,046 で TH239 になる（呼出越しスロット
  非干渉の仮定があるため hi は上限不明のまま、理由
  `loop-call-slot-assumption` を明示）。

必須3用途の実例（`turing-sieve.trs`／`hint-ppem.tsharp`＋
DejaVuSans Modify／`modify-capitals.tsharp`＋同 Modify）を
CLI 実行し、いずれも終了コード0・TH238/TH239 なしを確認
した。完走保証は宣言しない（`completion_guaranteed: false`
を報告・CLI 要約に明示）。

## 定数境界ループ推定

`kit/patched/ins_estimate.py` に、初期値・境界・刻みが
すべて定数で、反復変数（Storage スロット）への書込みが
刻み1件だけと証明できる後方ジャンプループの照合を入れた。
境界の定数式（大きな境界の 26.6 固定小数点 MUL 列を含む）、
降順・入れ子に対応する。実測照合（ftruncnt INSCNT）:
for10 known 250 = 実測 250、降順 250 = 250、入れ子
1,950 = 1,950。証明できないループ（境界が実行時値、
continue/break の疑い、刻み以外の書込みの疑い）は従来どおり
hi=None + `loop-backjump` 等の理由で上限不明のままである。

あわせて実フォント形の計数を直した: 多値 push 直後の
CALL/LOOPCALL（末尾が fid／(回数, fid)）と、fpgm の
fid 列 push＋FDEF 並びの抽出。これにより DejaVu／FreeFont
系グリフの unknown は標本で 0 件になった。

## CLI 露出

- JSON 要約に `instruction_estimate`（cap、最悪単位と
  known/risk/unknown 理由、上限超過・risk超過・上限不明の
  単位名と件数、`completion_guaranteed: false`）を常時入れる。
- テキスト成功要約に1行出す
  （`instruction estimate: worst unit ... known=... risk=...
  cap=1000000 per execution unit (FreeType; no completion
  guarantee...)`、`--quiet` では出ない）。
- TH238/TH239 は通常の警告診断として出て、**終了コードは
  変えない**（警告のみ・出力生成）。CLI テストで固定した。

## 実フォント誤差帯実測（分母明記）

システムフォント8書体、単純グリフ（複合でない）・命令あり
グリフから等間隔標本200件／書体、ppem 16、ftruncnt INSCNT
実測との比（known/実測）。prep/fpgm は各1単位。

| 書体 | グリフ数 | 単純・命令あり | 標本 | 比 min | 中央値 | max | hi不明 | 実測最大 | prep known/実測 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| DejaVuSans | 6,253 | 1,007 | 200 | 0.717 | 1.000 | 1.226 | 0/200 | 171 | 334/2,575（unknown-call） |
| DejaVuSerif | 3,528 | 320 | 200 | 0.725 | 1.000 | 1.243 | 0/200 | 112 | 331/2,575（同上） |
| LiberationSans | 2,620 | 1,484 | 200 | 0.299 | 0.544 | 1.000 | 130/200 | 183 | 217/849（同上） |
| LiberationSerif | 2,602 | 1,546 | 200 | 0.280 | 0.493 | 1.000 | 129/200 | 187 | 212/892（同上） |
| FreeSans | 8,536 | 4,587 | 200 | 0.909 | 0.974 | 1.072 | 0/200 | 1,607 | 103/117 |
| FreeSerif | 13,477 | 7,850 | 200 | 0.913 | 0.962 | 1.034 | 0/200 | 2,091 | 283/540 |
| NotoSans | 3,317 | 1,819 | 200 | 0.008 | 0.030 | 0.229 | 200/200 | 6,225 | 873/4,748（loopcall-dynamic） |
| fonts-japanese-gothic | 12,728 | 12,723 | 200 | 0.184 | 0.292 | 0.803 | 200/200 | 433 | 6/6 |

fpgm トップレベルは8書体とも known = 実測（9/8/72/72/44/
44/280/16）。正直な残り: 積んだ引数列から連続して
CALL/LOOPCALL する形（Noto・日本語ゴシック・Liberation の
一部と各書体 prep）では fid／回数を静的に辿れず、known は
大きく過小だが hi は上限不明として明示される。標本の実測
最大は 6,225 で上限の1%未満であり、この形の単位が上限
近傍にあるフォントでは TH239 が見逃し得る（残 FAIL）。
複合グリフは成分実行分が別単位として数えられるため標本
分母から外した（合算報告ではグリフ単位のままである）。

## テスト

- 新規 `test_compiler179_f5_c.py`: **23 PASS / 0 FAIL**
  （登録表94・TH075 との分離、多値 push 計数、定数境界
  ループ実測一致3件、不明ループ、重い定数ループ TH239、
  TH238/TH239 振分け、RSP/stab Continuous risk 補正の
  実測被覆、CLI テキスト/JSON・終了コード0、必須3用途
  誤警告なし、実フォント3書体標本、版番号）。
- 追随: `test_compiler178_f5_c.py` 26/26（合算警告の
  TH238→TH239、重い定数ループの推定化、文面）、
  `test_cli.py` 60/60（94コード）、
  `kit/patched/test_compiler127_k06_stab_cap.py` 16/16
  （178 残りの文面固定1件も解消）。
- 既存関連: k06 round2/7/8（Standalone）、modify k06
  round3/7/8、refparser、compiler178 f2 86/86・f4 31/31、
  compiler176 examples 139/139 は全て exit 0。
- 本系統と無関係の FAIL: `test_compiler178_f3_b.py` が
  247/250（when 変位の TH104/TH010 期待に対し TH001。
  並行 F3 系統の変更起因と見られ、本系統の編集範囲外）。

## 編集ファイル一覧

- 所有: `kit/patched/ins_estimate.py`（定数境界ループ、
  多値 push 計数、fid スタック抽出、known_risk、
  aggregate_report の risk/unknown 単位）、
  `truesharp.py`（CLI 表示のみ）、
  `test_compiler179_f5_c.py`（新規）、本報告。
- 共有（最小限）: `kit/patched/fullpath.py`（TH239 発火・
  risk 補正・prep/fpgm 警告）、`modify/generate.py`
  （同 Modify 側）、`kit/patched/refparser.py`（TH239 を
  警告フェーズへ）、`diag_catalog.py`（TH239 登録・
  TH238 ヒント復元・94件）、
  `spec/truesharp-spec-7.1.0-rc1-draft.md`（7.1 登録表・
  警告一覧・5.6.2節3項・7.2節2項）、`README.md`、
  `LIMITATIONS.md`、`docs/faq.md`、`docs/release-notes.md`、
  `docs/cli-reference.md`、`docs/tutorial.md`、
  `docs/formal-completion-criteria.md`、
  `docs/TrueSharp-7.1-統合報告.md`（いずれも TH239 文面と
  94コード件数）、`test_compiler178_f5_c.py`・`test_cli.py`・
  `kit/patched/test_compiler127_k06_stab_cap.py`（期待追随）。
- 統合報告本文・決定記録・スナップショットは編集していない
  （統合報告は件数1箇所のみ）。

## F5 ゲートの進捗と残り

進んだこと: 合算警告コードの確定（TH239）と TH238 の意味
保全、CLI 露出、定数境界ループ推定、実フォント誤差帯
（8書体・分母明記）、危険側成分への targeted 補正と
上限不明の明示、必須3用途の誤警告なし確認。

残り（残 FAIL・既知制限）:

1. 積んだ引数列からの連続 CALL/LOOPCALL（Noto 等）と
   prep 内呼出の fid／回数解決。known 過小のまま hi 不明
   で明示されるが、上限近傍では TH239 が見逃し得る。
2. ヘルパ known コストは大オペランド最大標本のため、
   小さい値の除算・剰余ループでは known が実測の数倍に
   なり、TH239 の誤警告があり得る（for100div: known
   147,446 / 実測 17,431）。警告文面は risk としてある。
3. 直接 Payload 経路（`modify_proto`）には警告チャネルが
   無く合算推定を入れていない（178 から継続）。
4. Modify で対象外全グリフを推定する性能の大規模フォント
   実測（未測定、178 から継続）。
5. Track B の `test_compiler179_f4_b.py` の登録件数ピン
   93→94 の追随（統合時）。
6. 仕様変更箇所への K08 裁定の引き継ぎ不可は決定記録の
   F6 方針どおり（変更箇所の裁定済み主張は引き継がない）。

完走保証・正式完成の宣言は行っていない。
