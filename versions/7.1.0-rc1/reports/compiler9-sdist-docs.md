# コンパイラ第七弾（部分）sdist docs 同梱報告（2026-12-19）

GA・凍結・完了宣言ではない。第六弾 D の残FAIL
「sdist 同梱 README 単体では docs リンク先が無い」
（`reports/compiler8.md` D節、`reports/compiler8-docs.md`）への
対処のみ。UNINTEGRATED 3件ほか既知残FAILは未解消。
rc64 凍結版には触れていない。ZIP/push は統合側。

## 変更ファイル

- `MANIFEST.in`: `docs/tutorial.md`・`docs/cli-reference.md`・
  `docs/examples.md`・`docs/development.md`・
  `examples/README.md` を追加。あわせて、リンク切れが他にも
  あったため `STATUS.md` も追加した（README が3箇所、docs が
  計4箇所から相対リンクしており、docs だけ足しても
  `../STATUS.md` 等が sdist 内で切れたままになる。STATUS は
  残FAIL台帳そのもので、同梱 README が「現状の正」と指す先
  なので、リンクを消すより同梱する側に倒した）。新規テスト
  `test_compiler9_sdist.py` も、既存 `test_cli.py` 等と同様に
  参照用として同梱対象に入れた。冒頭コメントを新方針
  （docs/STATUS は sdist のみ、wheel allowlist は広げない）に
  更新。
- `setup.py`（wheel allowlist）: **無変更**。wheel は実行物
  のみ、という従来方針を維持する。
- `test_compiler9_sdist.py`（新規）: 下記。
- `docs/development.md`: 「docs は allowlist 対象外、入れる
  場合は両方へ追加し別 venv 実測をやり直すこと」という旧記述
  を現状（sdist のみ同梱、wheel には入れない、リンク照合は
  新規テスト）に更新。
- `STATUS.md`: 末尾に第七弾（sdist docs 同梱分）の節を追記。
  第六弾節の「MANIFEST.in には入れない判断」は当時の記録
  として残し、本節で上書きしたことを明示。
- `reports/compiler9-sdist-docs.md`（本書）。

## テスト（`test_compiler9_sdist.py`、14/14 PASS）

作業場を一時ディレクトリへコピーしてからビルドするので、
作業場に egg-info/build の残骸を残さない。ネットワーク不要。

1. `setup.py sdist` で sdist を実際にビルド
   （`truesharp-7.1.0rc1.tar.gz`、setuptools 68.1.2 /
   Python 3.12。`python -m build` は本環境に無いため
   setup.py 経由。setuptools 欠落時は skip でなく FAIL）。
2. tar 一覧で docs 4件・`examples/README.md`・`STATUS.md`・
   `README.md` の同梱を確認。
3. tar 内の README・docs 4件・`examples/README.md` 本文から
   相対リンクを全て抽出し（コードフェンス除外、外部 URL は
   除外＝現状ゼロ件）、リンク元ディレクトリ基準で解決して
   sdist 内ファイルと機械照合。**51件全て解決、リンク切れ
   0件**。アンカー（`#...`）は剥がしてファイル存在のみ
   照合し、アンカー先見出しの妥当性は未検証。
4. sdist を展開し、`pip wheel --no-build-isolation --no-deps
   --no-index` で wheel 再構築がオフラインで通ることを確認
   （`truesharp-7.1.0rc1-py3-none-any.whl`、39ファイル）。
   wheel に `docs/`・`STATUS.md`・`examples/README.md` が
   混入していないこと、`truesharp/cli.py`・`__main__.py`・
   spec が入っていることも照合。

変異確認: MANIFEST.in から docs・examples/README・STATUS の
行を外したコピーで同テストを回すと 7/14 PASS・exit 1 となり、
README の docs/STATUS リンク切れ16件を検出する（修正前状態
で実際に落ちることを確認済み）。

回帰: `test_cli.py` 60/60 PASS（exit 0）。分母は各スイート
のみで、受け入れ31件とは合算しない。

## 残FAIL・未検証

- 別 venv への sdist インストール実測は本弾では行っていない
  （指示どおり。既存実測は `reports/compiler3-venv.md`・
  `reports/compiler5-packaging.md`。ただしそれらは docs 同梱
  前の sdist での実測であり、docs 追加は実行時ファイルに
  触れないとはいえ、現行 sdist そのものの venv 実測は
  未実施として残る）。
- リンクのアンカー先見出し妥当性、docs 本文中のコマンド例
  の再実行は未検証（第六弾 D の確認範囲のまま）。
- Python 3.10/3.11・tomli 経路未検証、ライセンス未宣言、
  UNINTEGRATED 3件ほか既知残FAILは不変。sdist/wheel の
  外部公開はしていない（private 前提）。
- `setup.py sdist` 直接実行は setuptools の非推奨経路で
  ある（本環境に `build` モジュールが無いため採用。将来
  setuptools がこの経路を落としたらテスト側のビルド方法
  更新が要る）。
