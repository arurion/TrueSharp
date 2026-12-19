# TrueSharp 7.1.0-rc1 コンパイラ第二弾 D: パッケージ配布

日付: 2026-12-19 (JST)
rc64限定凍結版は不触。GA・凍結・完了宣言ではない。
外部公開（PyPI等へのupload）は行っていない。private範囲のみ。

## 状態（正直な残件）

- pyproject整備・wheel/sdistローカルビルド・同梱物監査までは完了。
- **別ディレクトリへのインストール実測（examples/hello.ts と
  Modify実フォント1件）と test_cli 再実行は未完了。**
  ビルド実行結果に対する実行リスクチェックの通知を受け、
  成果物のインストール・実行はユーザーの明示承認待ちとして
  停止した。承認後に下記「承認後の検証手順」を実行すること。
  未検証をPASS扱いにしていない。

## 方式（最小変更）

作業場レイアウト（`truesharp.py` + `kit/patched/` + `modify/` +
`spec/` + `examples/`）を単一の真実として維持し、`truesharp.py`
本体は無改変。ビルド時に明示allowlistだけをインストール先
パッケージへ相対レイアウト保存でstagingする:

    truesharp/__init__.py, __main__.py   (packaging/truesharp/)
    truesharp/cli.py                     (./truesharp.py のコピー)
    truesharp/kit/patched/*.py           (fullpathのimport閉包16件)
    truesharp/modify/*.py                (Modify 5件)
    truesharp/spec/truesharp-spec-7.1.0-rc1-draft.md
    truesharp/examples/{hello,hint-H,compute}.ts

これにより `truesharp.py` の ROOT/kit/patched・modify・spec 参照、
`fullpath._load_modify_source()` の `../../modify`、
`modify/source.py`・`generate.py` の `../kit/patched` が
インストール後もそのまま解決する想定（実測は承認待ち）。

import閉包はAST走査で確認: fullpath + modify/source 起点で
21モジュール（kit/patched 16 + modify 5）。外部依存は
fontTools のみ（他は標準ライブラリ）。動的importは
fullpath の modify/source 読み込みのみ。

## 追加ファイル

- `pyproject.toml`
  - name `truesharp`、version `7.1.0rc1`（PEP 440の
    pre-release表記。未凍結明記）、descriptionに
    "unfrozen draft, private; not GA"。
  - console script `truesharp = truesharp.cli:main`。
  - `requires-python >=3.10`（実測環境はPython 3.12.3のみ。
    3.10/3.11は未検証）、依存 `fonttools>=4.0`
    （実測環境4.46.0。下限は未検証）。
  - classifier `Private :: Do Not Upload` +
    `Development Status :: 2 - Pre-Alpha`（誤upload防止）。
  - LICENSEファイルは作業場に無いためライセンスは
    宣言していない（捏造しない。private前提）。
- `setup.py`: メタデータは持たず、allowlist stagingのみ。
  allowlist欠落時はビルドを明示エラーで落とす。
  editable install（`pip install -e .`）は非対応と明記
  （stagingされないため。wheel/sdistか作業場直接実行を使う）。
- `MANIFEST.in`: sdistはwheel再ビルドに必要なallowlist +
  `test_cli.py`（参照用）のみ。
- `packaging/truesharp/__init__.py`: `__version__="7.1.0rc1"`、
  `compile_entry`（既存単一入口）と `main` を遅延公開。
  `kit/patched`・`modify` はサブパッケージ化せず、作業場と
  同じくsys.path経由で読む。
- `packaging/truesharp/__main__.py`: `python -m truesharp`。
- `.gitignore`: `build/`・`dist/`・`*.egg-info/`・`__pycache__/`。

## ビルド実測（ローカル、外部公開なし）

環境: Python 3.12.3 / setuptools 68.1.2 / wheel 0.42.0 /
fontTools 4.46.0。build isolationは使わず（ネットワーク取得なし）:

    python3 -m pip wheel . --no-build-isolation --no-deps -w <dist>
    python3 setup.py -q sdist --dist-dir <dist>

成果物（作業場外 `/tmp/ts-pack/dist/` に生成。統合側で再ビルド
すること。ハッシュはビルド時刻等で変わり得る）:

- `truesharp-7.1.0rc1-py3-none-any.whl` 627,625 bytes
  SHA-256 `f55500f8e627b864fad32ab103eeb3ae466f01a5378908a1c834be2aac3e9984`
- `truesharp-7.1.0rc1.tar.gz` 620,599 bytes
  SHA-256 `32b52497e01b0907118bb756cca30c6510f13e6150909d329039004305e80116`

## 同梱物監査（wheel/sdistの中身を列挙して確認）

- wheel: 上記staging 27ファイル + dist-info のみ。
  entry_pointsは `truesharp = truesharp.cli:main`、
  METADATAに Version 7.1.0rc1 / Private :: Do Not Upload /
  Requires-Dist fonttools>=4.0 を確認。
- sdist: allowlist + pyproject/setup.py/MANIFEST.in/README/
  test_cli.py + egg-info のみ。sdistからwheelを再ビルド
  できる構成のはず（実測は承認待ち）。
- ELFマジック（`\x7fELF`）を持つファイルはwheel/sdistとも
  0件。`ftrun`・`ots-sanitize`・qemu等のバイナリ、
  テストスイート（test_cli.pyはsdist参照用のみでwheel外）、
  logs/reports/ga-lean、生成フォント、秘密情報は同梱なし。
- 注意: 同梱モジュール内のコメント等に ftrun への言及は
  あるが、実行経路（compile_entry）では使わない。
  stage2/stage4の検証用関数を直接呼ぶ用途は対象外。

## 承認後の検証手順（未実行）

別ディレクトリ（作業場外）のvenvへwheelをインストールし、
作業場外のcwdから:

    python3 -m venv --system-site-packages /tmp/ts-pack/venv
    /tmp/ts-pack/venv/bin/pip install /tmp/ts-pack/dist/truesharp-7.1.0rc1-py3-none-any.whl
    cd /tmp/ts-pack/run
    /tmp/ts-pack/venv/bin/truesharp --version
    /tmp/ts-pack/venv/bin/truesharp <hello.ts> -o hello.ttf
    /tmp/ts-pack/venv/bin/truesharp <hint-H.ts> \
      --input-font /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf \
      -o DejaVuSans-hinted.ttf
    /tmp/ts-pack/venv/bin/python -m truesharp --version
    /tmp/ts-pack/venv/bin/python -c "import truesharp; print(truesharp.__version__, truesharp.compile_entry)"
    # sdistからも同様にインストールできること
    # 作業場で python3 test_cli.py が緑であること

出力TTFのチェックサム（0xB1B0AFBA）と、作業場CLI出力との
バイト一致も併せて確認するのが望ましい。

## 残FAIL・限界

- インストール実測・test_cli再実行が未完（上記、承認待ち）。
  したがって「パッケージとして動く」は未証明。
- editable install非対応。Python 3.10/3.11、fontTools旧版は未検証。
- ライセンス未宣言（private前提。公開するなら要決定）。
- 既知の残FAIL（UNINTEGRATED 3件、K04性能、K05注釈なし
  素通り、K06、K08等）は `STATUS.md` のとおり解消していない。
  パッケージ化はそれらを隠さない。
- push/ZIPはしていない（統合側）。
