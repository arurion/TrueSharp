# TrueSharp rc64 E15残件（fail7）

- 日付: 2026-12-18（作業場 `~/workspace/projects/truesharp/rc64-revision/`）
- 対象: E15残件4件のみ（Modify大tapeゼロ初期化のtz階層化、兄弟compute同名tapeの非共有割当・TH101会計、unsafe内クランプ省略、tzのresource会計）。
- 原本 `~/workspace/projects/truesharp/rc64-pre6/` 未変更（3ファイルSHA-256照合OK）。外部出力なし。
- GA・凍結・完了の宣言ではない。新規テスト件数はacceptance31件へ算入しない。
- 台帳はE15行のみ「閉」へ更新した。集計（全体/P1）は親の最終集計に委ね、ここでは変更していない。

## 結論

E15は**閉**。残件4件を仕様ドラフト・単一入口（fullpath）・Modify経由（source/generate/storage_plan）の全経路で解消し、新規 `kit/patched/test_e15_residual.py` **31/31 PASS**（残FAIL 0件を分母外表示）で確認した。既存E15 48件（`test_fail11_group1.py` 132/132）も維持している。

作業中に追加で発見した同種の不整合として、単一入口のグリフtapeゼロ初期化が全長インライン展開（大Nで命令長肥大・TH111化し得る）だった点も、仕様3.3どおりグリフ開始時一括のtz階層へ是正した。

## 残件ごとの修正

### 1. Modify大tapeゼロ初期化がtz階層でない

- `modify/generate.py`: 後方ジャンプ・ループ初期化を廃止。N≤16はインライン、N>16は `tz_0..tz_k` 階層呼出（0バックジャンプ）の正規列にした。tz段はBaseFDEFオフセット込みFIDで生成し、段間呼出もそのFIDを使う（連続配置を仮定しない）。
- `_program_helpers` が大域tape（top/prep）とグリフtapeの最長Nから必要段のみを参照ヘルパへ入れ、`new_functions`（TH110/TH113・maxFunctionDefs）へ算入する。`HELPER_DEPS`/`HELPER_PEAK`（カーソル上+2、引数1・戻り値1）/`helper_frame_size`（funcStorage 0）へtzを登録し、静的スタックピーク推定にも算入した。
- 単一入口側もグリフtape初期化をtz階層・グリフ開始時一括へ統一した（上記追加発見）。
- 証拠: Modify経由でprep tape 5000＋兄弟グリフtape 3000×2を生成し、helpers=`tz_0..tz_8`、new_functions=9、fpgm長196B（116+10×8）、両FreeTypeビルドでゼロ初期化と末尾要素を座標判別（err=0、pt3 +64）。ループ列なら後方ジャンプ上限に当たる規模である。

### 2. 兄弟compute同名tapeの非共有割当・TH101会計不一致

- 根本原因はtape同一性が名前だけだったこと。`fullpath._scalar_stmts` が文脈（prep/top/glyph/fn）と字句スコープを持ち、非大域tape宣言の出現ごとに `name#occ` へ改名して参照・`.length` をその出現へ解決するよう変更した。大域tapeは平名のままなのでグリフ/fnからの参照と一致する。重なるスコープの再宣言は従来どおりTH011。
- `_context_info`（fullpath）と `storage_plan.context_info`（Modify）のtape重複除去を廃止し、宣言出現ごとに長さを合算する。Modify計画は `tape_allocs`（scope→出現順の全割当）を保持し、初期化は出現ごとに個別baseへ行う。直接Program APIの同名重複宣言も総和確保し、アクセスは出現順マーカーで解決する。
- 証拠: 兄弟40000×2はTH111でなく**TH101**（storage 80001）、32767×2はstorage 65535で受理、32767+32768はTH101。長さ違い（4と7）では `.length` が宣言ごとに7を返し、第二tapeは第一の書込みと独立にゼロであることを両ビルドで判別。Modify経由でも40000×2はTH101、割当base差は3000（非共有）を確認。

### 3. unsafe内クランプ省略未実装

- 字句的unsafe深さを翻訳状態に持ち、tread/twrite/tcompoundのASTノードへフラグを載せた。生成側（fullpath `_FullComp`、tsc `Comp`、Modify `_GenComp`）はunsafe時にクランプ列 `PUSHB 0; MAX; PushConst32(N-1); MIN` を省略する。
- 適用範囲: unsafeブロック内（内側の制御構文含む）、グリフunsafe修飾子（フラグ有無とも）、prep内、fn本体内。呼出先関数は呼出側unsafeを継承しない（fn翻訳は新規状態）。unsafeを抜けた後のアクセスはSafe列に戻る。
- 証拠: 読/書/複合の3アクセスでSafeはクランプ列3件・unsafeは0件、バイト長差は列長×3と一致。範囲内unsafeアクセスの値は両ビルドで判別。範囲外unsafeアクセスは7.2(6)未定義のため値を主張していない。Modify経由でもSafe 2件・unsafe 0件を確認。
- 仕様ドラフト3.3共通規則の「省略は証明できる場合に限る」に、unsafe内は証明の有無にかかわらず省略必須である旨の例外を明記した（従来文面は3.3正規列と矛盾していた）。

### 4. tzのresource会計漏れ

- 計画段で参照tz段を確定する: 大域tapeと実効グリフ（有輪郭/複合）tapeの最長N>16から `tz_0..tz_k`。輪郭数0グリフのtapeは命令列を出さないため参照に数えない（仕様5.2参照表どおり）。
- `resource` の `helpers`・`depth`（tz_k+1、根の最大値として算入しユーザー呼出連鎖へ加算しない）・`function_count`（TH110判定含む）・`peak`（初期化ピーク3、N≤16インラインは2/3、Safe/unsafeアクセス列ピークの下限）へ算入し、`tz_k`/`tz_helpers` も報告する。生成側のtz段数も同じ計画値を消費するので会計と実生成が一致する。
- 証拠: N=16（tzなし・depth0・function_count0・peak2）、17（tz_0・depth1・fc1・peak3・fpgm116B）、32（depth2・fc2）、65534（tz_0..tz_11・depth12・fc12・peak3・fpgm226B）、グリフtape1000（depth6・fc6・fpgm166B・グリフ命令167B）、輪郭数0（TH069・tz参照なし）、ユーザー32段連鎖＋大tapeでdepth32（44にしない）。
- 既存 `test_storage_accounting.py` の helpers期待値がtz漏れを前提にしていたため、仕様根拠でtz_0..tz_11込みへ是正した（24/24）。

## 仕様ドラフト変更

- 3.3共通規則: unsafe内クランプ省略の例外を明記（上記3）。
- 5.7.0(4): Modifyでもtape規則（非共有割当・tz階層・Safe/unsafeクランプ）が同一であり、tz段はBaseFDEFオフセットの新規関数としてTH110/TH113・maxFunctionDefs・深度・ピークへ算入する旨を明記。
- それ以外の規範（3.3正規列・5.2参照表/定量表・深度の根）は既に規定済みで、実装を文面へ合わせた。

## 変更ファイル

- 実装: `kit/patched/fullpath.py`（tape出現改名・字句unsafe・tz計画会計・グリフtz一括初期化・クランプ省略）、`kit/patched/tsc.py`（クランプ省略・`tz_fpgm(base)`・`tz_k_for`）、`modify/generate.py`（tz階層生成・出現別初期化・クランプ省略・直接API出現解決）、`modify/storage_plan.py`（非共有合算・`tape_allocs`・tz保持）、`modify/source.py`（文脈/glyph unsafeの引渡し）
- 仕様: `spec/truesharp-spec-7.0.0-rc64-draft.md`（2箇所の明記）
- テスト: 新規 `kit/patched/test_e15_residual.py`（31件）、`kit/patched/test_fail11_group1.py`（E15残FAIL表示を解消済みへ更新。D06のゼロ除算ガード省略のみ残FAILとして分離）、`kit/patched/test_storage_accounting.py`（helpers期待値へtz算入）
- 台帳: `reports/p0-final-ledger.md` のE15行のみ「閉」へ更新（集計は未変更）
- 本報告: `reports/fail7-e15.md`

## テスト・回帰（逐次実行、acceptanceへ算入なし）

- `test_e15_residual.py`: **31/31 PASS**（exit 0、残FAIL 0）
- `test_fail11_group1.py`: 132/132 PASS（残FAIL表示はD06/E11/D05の3件のみ。E15分は解消）
- `test_storage_accounting.py`: 24/24、`test_fullpath.py`: exit 0（UNINTEGRATED残3件のFAIL行印字は成功扱いにしない）、`test_e03_guard.py`: 0 failures、`test_d03_e03_shadow.py`: 0 failures、`test_promotion_near6.py`: exit 0（同上UNINTEGRATED表示）、`test_i06_i07_single_entry.py`: 7/7、`helper_size_audit.py`: 12行0 FAIL、`test_a05_e06_boundary.py`: 100/100
- Modify: `test_storage_plan.py` 39/39、`test_modify.py` 74/74、`test_d03_shadow_modify.py` 78/78、`test_stackpeak.py` 55/55、`test_integration.py` 23/23
- acceptance単独実行: **PASS 31 / PASS（参照モデル範囲）0 / FAIL 0 / 全31件**、終了コード0。不変。

## FAILとして残すもの（正直表示）

- E15自体の残FAILはない。
- `modify/test_integration4.py` はkerningケースで `TH033`（pair("H","A")のAが宣言グリフにない）となり終了コード1。これは当方変更範囲（tape/unsafe/tz）外の既存・並行作業側の状態とみられるため触っていない。統合時に親で再確認を推奨する。
- unsafe内ゼロ除算ガード省略はD06側の残件であり、E15では扱っていない（Safeガード保持は7.2未定義範囲内）。
- 直接Program APIで分岐内tape宣言を同名重複させた場合の出現解決は生成走査順であり、字句スコープの代替にはならない。ソース経路は字句解決が正である。
