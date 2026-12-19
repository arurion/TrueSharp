# TrueSharp 7.1.0-rc1 wheel 別venvインストール実測

日付: 2026-12-19 (JST)
ユーザーの明示承認（「別venvへインストールして検証して」）を受けて実施。
rc64限定凍結版は不触（凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
照合済み）。GA・凍結・完了宣言ではない。外部公開
（PyPI等へのupload）はしていない。

## 手順と環境

現行作業場から wheel/sdist を再ビルドし（build isolationなし、
ネットワーク取得なし）、作業場外 `/tmp/ts-venv-check/` の
別venvへインストールして、作業場外のcwdから実行した。

    python3 -m pip wheel . --no-build-isolation --no-deps -w /tmp/ts-venv-check/dist
    python3 setup.py -q sdist --dist-dir /tmp/ts-venv-check/dist
    python3 -m venv --system-site-packages /tmp/ts-venv-check/venv
    /tmp/ts-venv-check/venv/bin/pip install --no-deps \
      /tmp/ts-venv-check/dist/truesharp-7.1.0rc1-py3-none-any.whl

- 環境: Python 3.12.3 / fontTools 4.46.0（system-site-packages
  経由で共有。`--no-deps` のため依存解決そのものは未実測）。
- wheel: `truesharp-7.1.0rc1-py3-none-any.whl` 650,261 bytes
  SHA-256 `fa3bc6bb56cf9d1ee48e6743dc692b1c63eb987da8a3766577594f85ab485090`
  （39ファイル、ELFマジック0件、examples同梱を確認）
- sdist: `truesharp-7.1.0rc1.tar.gz` 648,390 bytes
  SHA-256 `fb9b055b81276da30265647516a5ac9fbc5801d253f70b4453a8c8af6675faea`
- ハッシュはビルド時刻等で変わり得る。成果物は作業場外に生成し、
  同梱・pushしていない。

## 実測結果: 17/17 PASS（分母は本実測のみ）

console script `truesharp`（venv内）で、作業場外cwdから:

- `--help` exit 0、`--version` exit 0
  （`TrueSharp 7.1.0-rc1 (unfrozen draft, reference compiler)`）
- `python -m truesharp --version` exit 0
- `import truesharp` で `__version__ == "7.1.0rc1"`、
  `compile_entry` 取得、実体がvenv内site-packagesであることを確認
- examples 5件すべて exit 0、出力TTFの全体チェックサム
  `0xB1B0AFBA` 一致、かつ**作業場CLI
  （`python3 truesharp.py`）出力とバイト同一**:
  - `hello.ts` → 968 bytes
    SHA-256 `9d2643200f39f2b7356ff70b84173395e4befa2e69bff87dfb8edf9a2f4a2004`
  - `standalone-H.ts --outline-json outline-H.json` → 992 bytes
    SHA-256 `3a23d93b0e7ce3674ec3df82766f54c2e93ed7fbe628140c4f25682704616b2d`
  - `standalone-H.ts --outline-font DejaVuSans.ttf` → 992 bytes
    SHA-256 `14c6019a85e66c28f89ed0c03e736b5c418dcc2b7ee705314f080328310914ab`
  - `hint-H.ts --input-font DejaVuSans.ttf`（Modify）→ 752,812 bytes
    SHA-256 `a44655de8212ebc828373a292d1b7892f679649248b79b774a2f53856833b55c`
  - `compute.ts` → 1,172 bytes
    SHA-256 `44429d537b01aa67527b3bd0291d19c9f88fd4595f292c53f6cd723e42e75c75`
- Modify `--check` exit 0（出力ファイルなし）
- 診断経路: 型不一致ソースで exit 1、
  `bad.ts:1:14: error: TH104 TypeMismatch`＋説明・修正提案表示
- 使用法エラーで exit 2

sdistも別venv（`venv-sdist`）へ
`pip install --no-deps --no-build-isolation` でインストールし、
`truesharp --version` と `hello.ts` 実行が成功、出力は
wheel版とバイト同一だった。

したがって「wheel/sdistを別venvへインストールして
console script `truesharp` で実行できる」は、上記環境・範囲で
実測済みである。`reports/compiler2.md` /
`reports/compiler2-packaging.md` の「インストール実測未完了」は
本報告で解消した（当時の記録として残す）。

## 残FAIL・限界（解消していない）

- 依存解決は未実測: venvは `--system-site-packages`、
  installは `--no-deps` で、fontTools 4.46.0 をシステムから
  共有した。素のvenvでネットワークから `fonttools>=4.0` を
  取得する経路、Python 3.10/3.11、fontTools旧版は未検証。
- editable install（`pip install -e .`）は非対応。
  ライセンス未宣言（private前提。公開するなら要決定）。
- `--help` の使用例表記は `truesharp.py ...` のままで、
  インストール後のコマンド名 `truesharp` と表記がずれる
  （動作には影響なし。表記統一は未実施）。
- UNINTEGRATED 3件、K04性能保証なし、K05注釈なし素通り、
  K06 TH238警告（完走保証ではない）、K08矛盾不在未証明等は
  `STATUS.md` のとおり未解消。本実測はそれらを隠さない。
- 本報告追加に伴うZIP再梱包・privateリポジトリへのpushは
  未実施（実行リスクチェックの通知を受け、改めての明示承認待ち）。
  既存ZIP（SHA-256 `657ba3c0…3303`）には本報告は含まれない。
