# 第百七十九弾（compiler181）系統A報告: F9文書凍結

正式完成Track第3段階「文書凍結・RC・独立検証」の系統A。
基準は `docs/formal-completion-criteria.md`（修正条項優先）、
決定記録は `docs/formal-completion-decisions.md`、
前弾は `reports/compiler180.md`。
版は条件付き7.1.0、範囲は現行glyf/CLI限定、新機能なし。
状態表記は「7.1.0 RC1（正式版候補）。正式完成宣言は
本人の承認待ちであり、宣言ではない」。
正式完成・GAの宣言ではない。タグ・GitHub Release・pushは
行っていない。生成意味論・受理範囲・診断コードの意味は
本弾では変更していない。beta2成果物・rc64凍結ZIPには
触れていない。

## 実施内容

1. **仕様のdraft表記解除**:
   `spec/truesharp-spec-7.1.0-rc1-draft.md` を
   `spec/truesharp-spec-7.1.0.md` へ改名した。
   ヘッダを「正式版7.1.0仕様として固定（RC1時点。
   正式完成宣言は本人の承認待ちであり、宣言ではない）」に
   書き換え、診断契約面の凍結（診断コードIDの意味・
   終了コード・単一エラー時の発火条件・CLI正式名と値分類・
   受理範囲と生成意味論）と凍結外（診断文言・複合エラー時の
   優先順位・診断位置の細部・CLI略記）を明記した。
   変更履歴に compiler181 の項を追記し、compiler180で
   先送りされた `post` 追加名=標準名の受理境界変更
   （名前保存的正規化として受理、グリフ名重複自体は
   glyphOrder検査で `TH070`）への追随を含めた。
   言語条項の新規変更はなく、生成バイトは不変である旨も
   明記した。本文中の自己言及（「本ドラフト」、
   「7.1 未凍結ドラフト内」）は正式版仕様として自然な形に
   是正し、歴史的記述（旧履歴のドラフト表記、beta2宣言項）は
   残した。
   参照は reports/・STATUS.md・ga-lean/ を除いて更新した
   （truesharp.py、setup.py、MANIFEST.in、README、
   LIMITATIONS、docs/tutorial.md、docs/cli-reference.md、
   テストのピン）。例外は kit のGA対応テスト2件
   （`kit/patched/test_fail11_group3.py`、
   `kit/patched/test_k08_ga_lean.py`）で、ga-lean側の
   歴史的文書が旧ファイル名に言及していること自体を
   確かめる期待は歴史的記録として残し、仕様パス変数だけを
   新名へ更新した。logs/・truesharp.egg-info/・build/ の
   生成物内旧名は再生成で置き換わるため触れていない。
2. **文書最終同期**: README.md／docs/tutorial.md／
   docs/faq.md／LIMITATIONS.md／docs/release-notes.md／
   docs/compatibility.md／docs/cli-reference.md／
   docs/examples.md／examples/README.md を、対応・保証範囲と
   完成後保守方針（ベストエフォート、不具合修正中心、
   次期版の約束なし）で同期した。状態表記は全書で上記の
   RC1表記に統一した。beta2の歴史的記述
   （release-notesのbeta2宣言記録、README・LIMITATIONSの
   前版記述等）は書き換えず、現行状態の記述だけを更新した。
   release-notesにはRC1追記（beta2以後の主な変更、
   複数compose文の `TH050` 化と移行方法を含む）を追加した。
   LIMITATIONSは「対応範囲と保証範囲」の文書として冒頭を
   整え、各項目を確認した。対応・保証範囲内と主張する範囲の
   外にある既知の素通り・未検証・未証明・保証外の項目は
   消さずに残した（下記「残した制限」）。
3. **RC版番号決定の記録**:
   `docs/formal-completion-decisions.md` にRC版番号の節を
   追記した（パッケージ版 `7.1.0rc1`、表示
   「7.1.0 RC1（正式版候補）」、旧作業名7.1.0-rc1との区別、
   PEP 440で `7.1.0b2 < 7.1.0rc1 < 7.1.0`、正式版7.1.0、
   タグ・Release・宣言は本人の承認待ち）。
4. **例の機械照合**: `test_compiler181_f9_a.py` で実施した。
   examples の全ソース54件（.tsharp 52＋.trs 2）と
   輪郭JSON・設定雛形47件が、docs/examples.md の一覧リンク・
   節見出し・最初の実行コマンド、examples/README.md の一覧、
   setup.py の EXAMPLES、MANIFEST.in と機械的に一致すること、
   tutorial の例参照が解決すること、各例が文書の最初の
   コマンドで警告なしに生成できること（`--check` の
   compute.trs は生成形 `-o` に替えて生成自体を確認、
   出力は一時ディレクトリ）を確認した。
   結果は54/54件生成成功・警告なし。
5. **版番号文字列**: 文書・仕様・examples/READMEのみ更新した。
   pyproject.toml、truesharp.py の VERSION、packaging/ は
   統合担当のため変更していない（仕様パス参照の更新のみ
   truesharp.py／setup.py／MANIFEST.in で行った）。
   このため現時点では `--version` 表示とパッケージ版は
   7.1.0-beta2／7.1.0b2 のままで、文書のRC1表記とは
   統合で版を上げるまで一致しない。

## 変更ファイル一覧

- 仕様: `spec/truesharp-spec-7.1.0-rc1-draft.md` →
  `spec/truesharp-spec-7.1.0.md`（改名＋ヘッダ＋変更履歴）
- 文書: `README.md`、`LIMITATIONS.md`、`docs/tutorial.md`、
  `docs/faq.md`、`docs/release-notes.md`、
  `docs/compatibility.md`、`docs/cli-reference.md`、
  `docs/examples.md`、`examples/README.md`、
  `docs/formal-completion-decisions.md`
- 仕様パス参照: `truesharp.py`、`setup.py`、`MANIFEST.in`
- テスト（新規）: `test_compiler181_f9_a.py`
- テスト（仕様パス・新文面へのピン追随、期待緩和なし）:
  `test_cli.py`、`test_compiler9_sdist.py`、
  `test_compiler11_pkginfo.py`（README表題ピン）、
  `test_compiler60_beta.py`（見出し・状態文面ピン）、
  `test_compiler134_cli_d.py`、`test_compiler178_f2_a.py`、
  `test_compiler178_f3_b.py`（仕様パス＋README表題ピン）、
  `test_compiler178_f5_c.py`、`test_compiler178_integration.py`、
  `test_compiler179_f3_a.py`（README表題ピン）、
  `test_compiler179_f4_b.py`、`test_compiler179_f5_c.py`、
  `test_compiler179_integration.py`、
  `kit/patched/test_fail11_group1.py`、
  `kit/patched/test_fail11_group3.py`、
  `kit/patched/test_k08_ga_drivers_b.py`、
  `kit/patched/test_k06_round7.py`、
  `kit/patched/test_k08_ga_lean.py`、
  `kit/patched/test_compiler127_k06_stab_cap.py`、
  `kit/patched/test_compiler127_residual_b.py`、
  `modify/test_gs_errata.py`
- 報告: `reports/compiler181-a.md`（本書）

## テスト結果

- `test_compiler181_f9_a.py`: **834/834 PASS**
  （例54ソース＋47輪郭/設定の照合、54/54生成警告なしを含む）
- 既存ピンの追随確認（いずれも exit 0）:
  test_compiler60_beta 46/46、test_compiler61_license 23/23、
  test_compiler177_docs_d 47/47、
  test_compiler178_integration 16/16、
  test_compiler179_integration 18/18、
  test_compiler180_integration 21/21、
  test_compiler178_f2_a 86/86、test_compiler178_f3_b 250/250、
  test_compiler178_f5_c 26 PASS、test_compiler179_f4_b 50 PASS、
  test_compiler179_f5_c 23 PASS、test_compiler134_cli_d 32/32、
  kit/patched/test_fail11_group1 132/132
  （残FAIL 3件の明記は従来どおり）、
  kit/patched/test_compiler127_k06_stab_cap 16 PASS、
  kit/patched/test_compiler127_residual_b 49/49、
  kit/patched/test_k06_round7 34/34、
  modify/test_gs_errata fails=0、test_cli 60/60、
  test_compiler9_sdist 14/14（wheel内仕様パス新名を確認）、
  test_compiler11_pkginfo 21/21
- 本体回帰全件・受け入れ31件は統合で実行する想定であり、
  本系統では実行していない。

## 残した制限（正直に残す）

LIMITATIONS の各項目は確認のうえ残した。主なもの:
型検査網羅性未証明（`asm` 単位型・型証明不能 `WS[]` は
`unsafe` 境界として保証外、直接Program API注釈なし素通りは
内部API・信頼境界外）、K04性能保証なし・臨界集合完全性
未証明、K06完走保証なし（`TH238`／`TH239` は警告のみ）、
K08義務矛盾不在未証明、Lean未完（隔離・凍結、非保証）、
CFF／TTC／WOFF／可変フォント未対応（`TH070`）、
複合グリフ幾何操作 `TH032`、DSIG暗号検証なし、
保持テーブル内部破損の忠実保持形はOTS通過を主張しない、
実フォント10秒超過級の性能既知制限、Python 3.14以降・
fontTools 4.46未満／4.70以降は主張外。
これらは対応・保証範囲内と主張する範囲の外として明記した
ものであり、消していない。

## 未検証事項・統合への申し送り

- `--version`／pyproject の版上げ（7.1.0rc1）は統合担当。
  版上げ時は test_cli の版表示ピン、test_compiler11_pkginfo の
  `Version == "7.1.0b2"` ピン、test_compiler178_f5_c／
  test_compiler179_f5_c の version-still-beta2 ピンの追随が要る。
- 本体回帰全件（compiler180時点399スイート＋本弾追加分）と
  受け入れ31件は未実行。ga-lean凍結290件は分母分離のまま。
  kit のGA対応テストは仕様ハッシュ等の歴史的期待を含むため、
  凍結分母側の扱いは統合で確認すること。
- 独立検証（F10）と正式完成宣言・タグ・GitHub Release は
  本弾の範囲外であり、本人の承認待ち。
- 例の生成確認は DejaVu Sans 入力のModify例2件を含む
  この環境での実測であり、他書体・他OSは未検証。
