# 第百七十八弾（compiler180）Track C: F6 Lean隔離の最終確認

正式完成Track、F6（仕様整合性とLean）の最終確認。
基準は `docs/formal-completion-criteria.md` 修正条項5、
方針は `docs/formal-completion-decisions.md` F6節。
版番号は7.1.0-beta2のまま。正式完成・GA・凍結の宣言ではない。
Leanの回復（コンパイル確認）は行っていない（隔離・凍結が
決定済みのため）。push・ZIP・全回帰は行っていない。

## 1. 配布物除外（実ビルドで確認）

並行Track Aが作業場コアを修正中のため、GitHubリポジトリ側
（読み取りのみ）のGit HEAD `ad31b97`（compiler179 draft）の
スナップショットを `/tmp` へ展開してビルドした。
`setup.py`・`MANIFEST.in`・`pyproject.toml`・
`ga-lean/README.md`・`docs/formal-completion-decisions.md` は
作業場現行とHEADで同一であることを事前に照合した。
ビルドはオフライン（`pip wheel --no-build-isolation --no-deps`
と `setup.py sdist`、Python 3.12.3 / setuptools 68.1.2）。

| 成果物 | 件数 | SHA-256 |
|---|---|---|
| `truesharp-7.1.0b2-py3-none-any.whl` | 139エントリ | `32f955af59bb86ed5ad812e49cabcfa24498ffbe2ce350f5974eaf726ddf177d` |
| `truesharp-7.1.0b2.tar.gz`（sdist） | 174エントリ | `a005fabf14db598958efb355c86bd1242a869180f2f7f9af2101e750b9983284` |

- 両成果物とも全エントリ一覧を確認し、`ga-lean` 配下・
  `.lean` ファイル・K08裁定テスト（`_k08`／`k08_` を含む名前）
  は **0件**だった。wheelに `test_*.py` は0件、sdistの
  テストはCLI／sdist参照用6件（`test_cli.py` 等）のみで
  K08系は含まれない。
- `setup.py` のallowlist（`PATCHED_MODULES` 17・
  `MODIFY_MODULES` 5・`EXAMPLES` 101・`CLI_MODULES` 3＋
  cli/spec/release-notes/LIMITATIONS＝STAGED 130件）に
  lean／k08／ga-leanは無く、本文にも `ga-lean`・`.lean` の
  言及が無い。wheel 139件＝STAGED 130＋
  `packaging/truesharp/__init__.py`・`__main__.py`＋dist-info 7件
  と一致する。
- `MANIFEST.in` のincludeは77行・156ファイルで、
  lean／k08／ga-lean配下は0件（コメント中の
  「ga-lean … stays out」の言及のみ）。
  `pyproject.toml` にleanの言及は無い（本Trackでは未編集）。
- 結論: 配布物除外は現行のままで成立しており、
  `setup.py`／`MANIFEST.in` の修正は不要だった。

## 2. 非保証明記（全文検索で確認）

確認対象: `ga-lean/README.md`、`LIMITATIONS.md`、`README.md`、
`docs/release-notes.md`、`docs/formal-completion-decisions.md`、
`docs/formal-completion-criteria.md`（修正条項5）。

- 一致している点: 全文書で「義務矛盾の不在は未証明」
  （decisionsでは「主張しない」）、「Leanは選択した抽象モデルと
  抽出表の内部整合性検査にとどまり、仕様全体の形式化や
  end-to-end証明ではない／未完」、「semantic71現行版の
  Leanコンパイル確認は未完」が書かれている。
  過大主張（「不在を証明」「矛盾はない」「end-to-end証明済み」
  等）は上記文書の全文検索で見つからなかった。
- 食い違い・欠け（是正案。README.mdとLIMITATIONS.mdは
  並行Track A／統合の所有範囲のため本Trackでは編集していない）:
  1. `README.md`・`LIMITATIONS.md`・`docs/release-notes.md` には
     「非保証・主張対象外の参考資産として隔離・凍結」
     「正式版配布物に含めない」「仕様編集への追随は行わない」
     の明記が無い（`隔離`／`非保証`／`主張対象外` の検索で
     3文書とも0件）。未証明・未完の記述だけでは、正式完成Trackで
     決まった隔離方針が読み取れない。
     是正案: 各文書のLean記述へ次の一文を足す。
     「正式完成基準の修正条項5により、Leanは正式版の必須
     ゲートから外れ、非保証・主張対象外の参考資産として
     隔離・凍結されています（`ga-lean/README.md`）。
     正式版配布物には含めず、仕様編集への追随も行いません。」
     （release-notesはsdist同梱文書で `ga-lean/` 自体は
     同梱されないため、パス参照は作業場・リポジトリ側の
     案内である旨を添えるか、参照を落とす。）
  2. `LIMITATIONS.md` の「semantic71単体のLeanコンパイルは
     未確認（環境に `lean` コマンドが無い）、主Lean全体の
     単一ファイル化も未完」は、`ga-lean/README.md` の
     「主Lean単一ファイル・semantic71とも現行版のコンパイルは
     確認していない」と力点がずれる（単一ファイル化の未完と
     コンパイル未確認の区別）。過大主張ではないが、
     是正案としてga-lean側の文面へ寄せる。
  3. `LIMITATIONS.md` 冒頭の「7.1.0-beta2版・最終版／以後は
     保守モード」と `README.md` の保守モード表記は、
     正式完成Track採用後の現状とずれている（F6に限らない
     文書凍結側の課題。統合で扱う想定）。
- 本Trackで是正した点: `ga-lean/README.md` に
  「義務矛盾の不在は未証明であり、主張しない」を明示し、
  下記4の非引き継ぎと分母の実数を追記した。
  `docs/formal-completion-decisions.md` F6節にも下記3・4を追記した。

## 3. 回帰分母分離（実数で確認）

- 作業場直下 `test_*.py` は確認開始時208件
  （本Trackの新規テスト追加後は209件）、
  `ga-lean/test_*.py` は297件。単純なファイル件数は
  分母表記（本体396・ga-lean 290）とは一致しない。
  分母はファイル総数ではなく、回帰ランナーのスイート一覧で
  定義されているためである。
- 実体: `logs/compiler179-suites.txt` は396行で
  `ga-lean` を含む行は0件。内訳は作業場直下207件
  （compiler179時点。差1件は別分母の
  `test_compiler179_integration.py`）＋`modify/` 143件＋
  `kit/patched/` 45件＋`kit/harness/acceptance.py` 1件。
  ランナー `logs/run_compiler179_regression.py` はこの一覧だけを
  実行し、ga-leanを本体分母に混ぜていない。
- ga-lean側は `logs/compiler178-suites-galean-frozen.txt` の
  290件が凍結分母で、全件 `ga-lean/` 配下、実ファイルとして
  存在する。`ga-lean/test_*.py` 実ファイル297件との差7件は
  `test_k08_round2_*`〜`test_k08_round5_*` の旧round系で、
  compiler176／177の統合一覧（675／677件、ga-lean 290件）にも
  入っておらず、分母外であることが一覧同士の照合で確認できる。
  ただし「なぜ分母外か」の明記は文書側に無かったため、
  `ga-lean/README.md` に実数と差の内訳を追記した。
- `reports/compiler179.md` と統合報告
  （`docs/TrueSharp-7.1-統合報告.md`）の「本体396・
  ga-lean 290・分母分離」表記は、上記一覧の実数と一致する。
- 未確認: `logs/` はGitHubリポジトリ側では未追跡のため、
  スイート一覧そのものは配布物・リポジトリだけでは再現できない。
  分母の正をどこに置くか（追跡ファイル化するか）は統合判断。

## 4. 仕様変更への追随なし

- 一般則は明記済みだった: decisions F6節
  「第1段階で仕様条項を変更した場合は、変更箇所について
  裁定済み主張をそのまま引き継がない」、
  `reports/compiler178.md`・`reports/compiler179.md` の
  「K08裁定はbeta2時点仕様に対するもので、変更箇所へは
  引き継がない」。
- ただし変更箇所の具体名（TH050化・TH075／TH239新設）は
  その文に列挙されていなかったため、本Trackで
  `ga-lean/README.md` と decisions F6節へ
  「複数compose文の `TH050` 化（compiler178）、安全上限の
  `TH075` 新設と合算推定の `TH239` 新設（compiler179）に
  ついて、裁定済み主張をそのまま引き継がない／
  K08裁定済み・Lean追随済みとは主張しない」と明記した。
- Lean資産自体（`ga-lean/*.lean` 3件）への追随編集は
  行っていない。仕様変更箇所へLean側が追随していないことは、
  隔離方針どおりであり、主張にも含めていない。

## 成果物

- 本報告 `reports/compiler180-c.md`。
- 新規回帰 `test_compiler180_f6_c.py`（58/58 PASS、
  ネットワーク・ビルド不要）: setup.py／MANIFEST.in／
  pyproject.tomlのallowlistにlean／k08が無いこと、
  ga-lean/READMEとdecisions F6節の非保証明記、
  生きている文書に過大主張が無いこと、分母分離
  （直下にK08／Leanテストが無い、ga-lean実ファイル290件以上、
  compiler179報告の396／290表記）、TH050／TH075／TH239の
  非引き継ぎ明記を固定する。
  なお `logs/` のスイート一覧は未追跡のためテストでは
  参照していない（上記3の未確認事項）。
- 編集: `ga-lean/README.md`、`docs/formal-completion-decisions.md`
  （F6節のみ）。`setup.py`／`MANIFEST.in` は修正不要のため未編集。
  コア実装・`LIMITATIONS.md`・`README.md`・`pyproject.toml` は
  触っていない。

## 残り・未確認

- README.md／LIMITATIONS.md／docs/release-notes.md への
  隔離・非保証の一文追加（上記2の是正案）は統合／所有Track側。
- スイート一覧（分母の正）の追跡ファイル化の要否は統合判断。
- Leanコンパイル確認は行っていない（隔離・凍結の決定どおり。
  回復は本人が選ぶ場合のみ1〜2弾上限）。
- K08義務矛盾不在は未証明のまま主張しない。
  感度確認の残りも主張外のままである。
