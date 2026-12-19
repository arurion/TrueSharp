# コンパイラ第三弾: パッケージング是正と素venv/editable実測（2026-12-19）

ユーザーの明示承認（実行リスク警告を承知でインストール・回帰・
ZIP・pushを進める）を受けて実施。GA・凍結・完了宣言ではない。
UNINTEGRATED 3件ほか既知の残FAILは未解消のまま。

## 変更

1. `--help` epilogの使用例を `truesharp.py examples/...` から
   インストール後のコマンド名 `truesharp examples/...` へ是正
   （作業場直接実行の案内はREADME側に残す）。
2. Python/依存範囲の是正:
   - `fonttools>=4.0` → `fonttools>=4.46`（実測済み下限。
     それ未満は未検証）。
   - `tomli>=2.0; python_version < "3.11"` を条件付き依存に追加し、
     `cli_config.py` が `tomllib` 不在時に `tomli` へ
     フォールバックするようにした（同一API）。これで
     `requires-python >=3.10` と設定ファイル読み取りが整合する。
     どちらも無い場合は従来どおり明示エラー（exit 2）。
3. editable install対応: `setup.py` に `editable_wheel` /
   `develop` フックを追加し、wheel stagingと同じallowlistを
   `packaging/truesharp/` へsymlink（不可ならコピー）でstaging
   する。staging生成物は `.gitignore` へ追加し、ZIP梱包
   スクリプト（`logs/package_compiler.py`）でも除外する。
   コピーフォールバック時は編集が自動追随しない旨を明記。

## 実測（分母は本実測のみ、受け入れ31件へ合算しない）

- wheel再ビルド: 39ファイル、METADATAに
  `Requires-Python: >=3.10`、`fonttools>=4.46`、
  `tomli>=2.0; python_version < "3.11"` を確認。
- 素のvenv（`--system-site-packages`なし、依存込み）へwheelを
  インストール: fontTools **4.69.1** を解決。作業場外cwdで
  console script `truesharp` により `--help`（使用例が
  `truesharp examples/...` 表記）／`--version`／
  hello.tsharp／compute.trs／standalone-H（outline-json）／
  hint-H Modify（DejaVuSans）／`--check`／診断exit 1／
  使用法エラーexit 2／`python -m truesharp`／設定ファイル
  （`truesharp.toml`）読み取りを確認。hello出力は作業場CLIと
  バイト同一、`python -m` 出力も同一。
- editable install（別venv、`pip install -e .`）:
  `packaging/truesharp/` へsymlink stagingされ、console script
  でhello出力が素venv版とバイト同一。`truesharp.cli.__file__`
  が作業場内を指すことを確認（編集がそのまま効く）。

## 回帰（逐次、分母は各スイートのみ）

- `test_cli.py` 60/60 PASS
- `test_outline_cli.py` 38/38 PASS
- 受け入れハーネス PASS 31 / FAIL 0 / 全31件

## 残FAIL（正直に残す）

- 実測はPython 3.12.3のみ。Python 3.10/3.11実機、3.10での
  tomli経路は未検証（現環境に当該Pythonがない）。
- fontToolsは4.46.0（作業場）と4.69.1（素venv解決）のみ実測。
  4.46未満は依存宣言で除外したが、間の版は未実測。
- ライセンス未宣言（private前提）。外部公開していない。
- UNINTEGRATED 3件ほか既知残FAILは未解消。
