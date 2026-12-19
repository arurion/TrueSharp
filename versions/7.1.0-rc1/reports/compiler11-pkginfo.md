# コンパイラ第十一弾A: sdist PKG-INFO の Requires-Dist 欠落修正（2026-12-19）

ユーザーの明示承認（警告を承知でインストール・回帰・ZIP・push
を進める）を受けて実施。GA・凍結・完了宣言ではない。
第八弾A（`reports/compiler10-sdist-venv.md`）の残 FAIL
「sdist の `PKG-INFO` に `Requires-Dist` 行が無く、PKG-INFO
だけ読む道具には依存が見えない」を修正し、メタデータ検証
テストを追加した。rc64 凍結 ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を照合した。STATUS.md / README.md は無編集（統合側）。
ZIP/push は統合側。外部公開はしていない。

## 原因（実測で特定）

現行作業場のコピーから sdist をビルドし tar 内 `PKG-INFO`
（トップレベルと `truesharp.egg-info/PKG-INFO` の両方）を
読むと、どちらにも `Requires-Dist` が無いことを再現した。
経路は legacy `setup.py sdist` でも PEP 517
`setuptools.build_meta.build_sdist` でも同じで、第八弾Aの
「legacy 経路だから」という推測は当たっていない。

切り分けとして最小プロジェクトでも実測した
（setuptools 68.1.2、Python 3.12.3）:

- pyproject.toml `[project] dependencies` のみの構成
- 同上に空の `setup.py`（`setup()` のみ）を足した構成
- `setup.py` の `install_requires` のみの構成

いずれも sdist `PKG-INFO` に `Requires-Dist` は出なかった。
つまり本プロジェクトの宣言漏れではなく、setuptools 68.1.2 の
`write_pkg_file` が `Requires-Dist` を一切書かないためである
（`Provides-Extra` は書く）。wheel `METADATA` にだけ出るのは、
wheel 変換が egg-info の `requires.txt` から再生成するためで、
こちらは従来どおり正しかった。依存解決・インストール自体は
第八弾でも成立していたが、`PKG-INFO` 単体を読む道具には
依存が見えない状態だった。

## 修正（setup.py のみ、宣言の二重化なし）

`setup.py` に `sdist` コマンドのサブクラス
`RequiresDistSdist` を追加し、リリースツリー生成後に
トップレベル `PKG-INFO` と egg-info コピー `PKG-INFO` の
ヘッダへ不足分の `Requires-Dist` を挿入する。値は
pyproject.toml へ手書きで複写せず、distribution 自身の
`install_requires` / `extras_require` から導出する
（pyproject.toml が単一の真実のまま）。setuptools は
マーカー付き依存 `tomli>=2.0; python_version < "3.11"` を
`extras_require` の `":<condition>"` キーへ移すため、その形と
実 extra の `"<extra>"` / `"<extra>:<condition>"` 形を
マーカーへ戻して展開する（wheel 変換が requires.txt から
行うのと同じ意味論）。

発行される行は wheel `METADATA` と同じ綴りである:

```
Requires-Dist: fonttools >=4.46
Requires-Dist: tomli >=2.0 ; python_version < "3.11"
```

冪等性: 既存行は意味論で照合する（`fonttools>=4.46` と
`fonttools >=4.46`、マーカー引用符の違いは同一視）ため、
将来 setuptools が自前で書くようになっても重複しない。
リリースツリーのファイルは作業場 egg-info へのハードリンク
であり得るので、書き換え前に unlink し、作業場側を汚さない
（実測でも作業場コピーの egg-info `PKG-INFO` は無変更）。
パッチ範囲は sdist リリースツリーのみで、作業場 egg-info
単体と wheel メタデータ生成は従来どおりである。

## 追加・変更ファイル

- `setup.py`: 上記 `RequiresDistSdist` と導出・整形・
  冪等パッチの補助関数。docstring に理由を明記。
- `test_compiler11_pkginfo.py`（新規）: メタデータ検証
  テスト（下記）。`MANIFEST.in` へ追加し sdist 同梱とした
  （sdist は 58 ファイル）。
- `test_compiler10_sdist_venv.py`: オフライン部の依存宣言
  チェックを強化し、pyproject 宣言に加えて `PKG-INFO` の
  `Requires-Dist` 2行（fonttools / tomli+マーカー）を必須
  とした。件数は変えていない（オフライン 12件、ネットワーク
  部込み 32件のまま）。
- `reports/compiler11-pkginfo.md`（本書）。

## メタデータ検証テスト: 21/21 PASS

`python3 test_compiler11_pkginfo.py`（オフライン、作業場の
使い捨てコピーからビルド）:

- legacy `setup.py sdist` と PEP 517 `build_sdist` の両経路で
  sdist をビルド（同一ツリーで2回ビルドするため、重複蓄積が
  あれば検出する）。両経路ともトップレベル／egg-info 両方の
  `PKG-INFO` が `Requires-Dist` ちょうど2件・重複なしで、
  pyproject.toml の宣言と意味論一致。
- identity フィールド（Metadata-Version 2.1、Name、
  Version 7.1.0rc1、Requires-Python >=3.10、
  `Private :: Do Not Upload`、Description-Content-Type と
  README 本文ペイロード）がパッチ後も無傷。
- 展開した legacy sdist からオフラインで wheel 再構築し、
  wheel `METADATA` の `Requires-Dist` が sdist `PKG-INFO` と
  同一集合・各1件であること（パッチ済み egg-info が wheel 側
  で二重化しないこと）、console script entry point が
  sdist/wheel 両方に残ることを確認。
- pyproject.toml の依存宣言自体を期待値へ固定し、宣言変更
  時にテスト側も意図的に更新させる（ドリフト検出）。

陰性対照: コピー側で `sdist` パッチ登録だけを外して同テスト
を実行すると 16/21 で、FAIL 5件はちょうど両経路×両
`PKG-INFO` の `Requires-Dist` 欠落と wheel との不一致だった。
つまり本テストは修正前の欠陥を正しく検出する。

## 回帰（分母は各スイートのみ、受け入れ31件へ合算しない）

- `test_compiler11_pkginfo.py` 21/21 PASS（上記）。
- `test_compiler10_sdist_venv.py` ネットワーク部込み
  **32/32 PASS**: 素の別 venv へ依存込み・build isolation
  ありでインストールし fontTools 4.69.1 を解決、console
  script の全12ケースが作業場 CLI と exit/stdout/stderr/
  出力バイト同一（Modify 含む）。このランの sdist は
  `truesharp-7.1.0rc1.tar.gz` 741,907 bytes、SHA-256
  `a23fe1ea93668502cc3c074519d08f288711968011e5997b80ea14acb706af1f`
  （ハッシュはビルドごとに変わり得る）。
- `test_compiler9_sdist.py` 14/14 PASS（sdist 同梱 docs
  リンク51件解決、wheel は実行物のみ、の不変を確認）。
- `test_cli.py` は1回目 59/60（FAIL 行を捕捉できていない）、
  再実行で 60/60 PASS。1回目の実行時刻帯に他系統が
  `modify/generate.py` を編集中だったため、原因は断定しない。
  統合回帰で再確認されたい。

## 残 FAIL・未検証

- 本件（sdist `PKG-INFO` の `Requires-Dist` 欠落）は解消。
  ただし sdist をビルドした setuptools は 68.1.2 のみ実測。
  将来版が自前で `Requires-Dist` を書く場合の冪等性は
  意味論照合の設計と同一ツリー再ビルドで担保しているが、
  実物の将来版 setuptools での sdist ビルドは未実測
  （ネットワーク部の build isolation は wheel ビルド側のみで、
  sdist 生成側ではない）。
- 本プロジェクトに optional-dependencies（extra）が無いため、
  extra マーカー付き `Requires-Dist` の発行経路は実メタデータ
  では未検証（コードは形を処理するが、フィクスチャは無い）。
- 作業場 egg-info 単体の `PKG-INFO` は従来どおり
  `Requires-Dist` 無し（wheel 変換が requires.txt から
  再生成するため実害は確認していない）。ここも揃えるかは
  統合側判断。
- Python 3.10/3.11・tomli 経路、fontTools 中間版、
  ライセンス未宣言、UNINTEGRATED 3件ほか既知残 FAIL は不変。
