# コンパイラ第八弾A: 現行 sdist 別 venv 実測（2026-12-19）

ユーザーの明示承認（インストール・回帰・ZIP・push）を受けて実施。
GA・凍結・完了宣言ではない。**結論は一部 FAIL**: 現行 sdist は
素の別 venv へ依存込みでインストールでき、Standalone 系と診断は
作業場 CLI とバイト同一だが、**Modify が解決された
fontTools 4.69.1 で内部エラー（exit 3）になる**。原因は特定済み
（下記）。他系統ファイルは編集していないため、修正は未実施で
残 FAIL として残す。rc64 凍結 ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を照合した。STATUS.md / README.md は無編集（統合側）。
ZIP/push は統合側。外部公開はしていない。

## 手順と環境

現行作業場のコピーから sdist をビルドし（作業場に egg-info 等の
残骸を残さない）、`--system-site-packages` なしの素の venv へ
依存込み・build isolation あり・キャッシュなしでインストール
し、作業場外 cwd から console script `truesharp` を実行した。
再現は新規テスト（ネットワーク部は明示 opt-in）:

    python3 test_compiler10_sdist_venv.py            # オフライン部のみ
    TRUESHARP_SDIST_VENV_NETWORK=1 \
      python3 test_compiler10_sdist_venv.py          # 別 venv 実測込み

- 環境: Python 3.12.3。作業場 CLI は fontTools 4.46.0、
  venv 側は依存解決で **fontTools 4.69.1**（`fonttools>=4.46`、
  上限なし宣言の現行解決結果）。
- sdist: `truesharp-7.1.0rc1.tar.gz` 724,726 bytes
  SHA-256 `cc7a359fafeb88d46df47e3b29b30ad5120bc1c1452e9adf3385cb452403ab13`
  （最終実測ラン。ハッシュはビルドごとに変わり得る）。
- examples は sdist 同梱物を取り出して使用。同一の相対引数で
  作業場 CLI（`python3 truesharp.py`）でも実行し、exit code・
  stdout・stderr・出力ファイルのバイト列を全て比較した。

## 実測結果: 30/32 PASS（分母は本スイートのみ）

オフライン部 12/12 PASS（sdist ビルド、同梱 examples、
pyproject の `fonttools>=4.46` 宣言）。ネットワーク部込みで
30/32 PASS、FAIL 2件はどちらも Modify。

PASS（venv と作業場 CLI で exit/stdout/stderr/出力バイト同一）:

- `--help` exit 0、`--version` exit 0
  （`TrueSharp 7.1.0-rc1 (unfrozen draft, reference compiler)`）、
  `python -m truesharp --version` exit 0、import 実体が venv 内
  site-packages、`__version__ == "7.1.0rc1"`、同梱 examples 確認
- `hello.tsharp` → 968 bytes
  SHA-256 `9d2643200f39f2b7356ff70b84173395e4befa2e69bff87dfb8edf9a2f4a2004`
- `compute.trs` → 1,172 bytes
  SHA-256 `44429d537b01aa67527b3bd0291d19c9f88fd4595f292c53f6cd723e42e75c75`
- `standalone-H.tsharp --outline-json outline-H.json` → 992 bytes
  SHA-256 `3a23d93b0e7ce3674ec3df82766f54c2e93ed7fbe628140c4f25682704616b2d`
- `standalone-H.tsharp --outline-font DejaVuSans.ttf` → 992 bytes
  SHA-256 `14c6019a85e66c28f89ed0c03e736b5c418dcc2b7ee705314f080328310914ab`
- `compute.trs --check` exit 0
- 診断: 型不一致ソースで exit 1（TH104、text/json とも同一）、
  使用法エラー exit 2

FAIL（2件、同一原因）:

- `hint-H.tsharp --input-font DejaVuSans.ttf`（Modify）:
  venv exit 3、出力なし。作業場 CLI は exit 0、752,812 bytes
  SHA-256 `a44655de8212ebc828373a292d1b7892f679649248b79b774a2f53856833b55c`
- 同 `--check` も venv exit 3（作業場は exit 0）

  ```
  truesharp: internal error: TypeError:
  _fast_compile_coordinates() got an unexpected keyword
  argument 'optimizeSize'
  ```

## 原因（特定済み、修正は他系統／統合側）

保存高速化（`reports/compiler9-save-perf.md`）で
`modify/modify_proto.py` がグリフへ差し替える
`_fast_compile_coordinates(glyph)` が、fontTools 4.46.0 の
`Glyph.compileCoordinates(self)` 署名前提になっている。
fontTools 4.69.1 では
`compileCoordinates(self, *, optimizeSize=True, extended=True)`
に変わり、glyf テーブル compile が
`glyph.compile(..., optimizeSize=...)` 経由でキーワード引数を
渡すため TypeError になる。どの版で署名が変わったかは未実測
（4.46.0 と 4.69.1 の間）。

同じ形の差し替えが他にもあり、経路によっては同様に落ちるはず
（本実測では未発火）:

- `modify/modify_proto.py` の命令 splice 用
  `compile_coordinates`（instructionLength 32,768B 以上）
- 同 `_install_zero_contour_preservation` の `compile_preserved`
  （`optimizeSize` を受けない。4.69.1 の glyf compile は
  `glyph.compile(..., optimizeSize=...)` と呼ぶ）
- `kit/patched/fullfont.py` の Standalone splice 用
  `compile_coordinates`（命令長 32,767B 超）

切り分けとして、venv 内 site-packages のコピーだけに署名互換
（`optimizeSize`/`extended` を受ける）を入れたところ、Modify は
exit 0 となり出力は作業場 CLI とバイト同一
（上記 SHA-256 `a44655de…`）だった。つまり現時点の不整合は
署名互換の範囲で、出力バイト列そのものは fontTools 4.69.1 でも
変わらない。ただし正式修正では `optimizeSize=False`
（速度優先経路）や `extended=False`＋cubic フラグ時に stock へ
委譲する等の意味論確認が要る。本弾では作業場の他系統ファイル
を編集しない指示のため、修正は入れていない。

なお第三弾（`reports/compiler5-packaging.md`）では素 venv
fontTools 4.69.1 で Modify 確認済みだったが、それは保存高速化
より前のコードでの実測であり、現行コードには当てはまらない。

## 追加ファイル

- `test_compiler10_sdist_venv.py`（新規）: オフライン部
  （sdist ビルド・同梱・依存宣言）は常時実行。ネットワーク部
  （素 venv 作成、依存込みインストール、作業場外 cwd 実行、
  作業場 CLI とのバイト比較12ケース）は
  `TRUESHARP_SDIST_VENV_NETWORK=1` のときだけ実行し、未設定時は
  理由付き SKIP で分母に入れない（SKIP はインストール成功の
  証拠ではない）。ネットワーク部では DejaVuSans 欠落を FAIL と
  する。Modify の2ケースは現行コードで FAIL するのが正しい
  検出であり、テスト側を緩めて緑にはしていない。
  `MANIFEST.in` へは追加していない（他系統ファイルのため）。
  sdist 同梱に含めるかは統合側判断。
- `reports/compiler10-sdist-venv.md`（本書）。

回帰: `test_cli.py` 60/60 PASS、`test_compiler9_sdist.py`
14/14 PASS（分母は各スイートのみ、受け入れ31件へ合算しない）。

## 残 FAIL・未検証

- **Modify が現行依存解決（fontTools 4.69.1）で動かない**
  （上記）。修正案は差し替え関数の署名互換＋委譲意味論の確認、
  または依存上限の設定。どちらを採るかは統合側判断で、
  修正後に本テストのネットワーク部で緑化を確認すること。
- sdist の `PKG-INFO` には `Requires-Dist` 行が無い
  （legacy `setup.py sdist` 経路）。pip は pyproject から wheel
  メタデータを再生成するためインストール・依存解決は成立した
  （wheel METADATA には `Requires-Dist: fonttools>=4.46` あり）。
  PKG-INFO だけ読む道具には依存が見えない点は残る。
- Python 3.10/3.11・tomli 経路、fontTools 4.46〜4.69.1 の
  中間版、ライセンス未宣言、UNINTEGRATED 3件ほか既知残 FAIL は
  不変。`setup.py sdist` 直接実行が setuptools 非推奨経路である
  点も従来どおり。
- 実測中に /tmp（512MB tmpfs）が他系統の使用と重なって一度
  容量不足でインストールが落ちた。テスト側は sdist 対象外の
  重いディレクトリ（ga-lean/logs/reports/kit の tools 等）を
  コピーから外して軽量化済みだが、環境要因の再発はあり得る。
