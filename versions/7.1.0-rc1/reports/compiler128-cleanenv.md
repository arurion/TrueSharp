# compiler128 クリーン環境検証（beta2 G5）

素の venv（`--system-site-packages` なし）へ wheel／sdist を
依存込みでインストールし、console script `truesharp` で
examples・診断／使用法エラーの終了コード・`--version`・
`--help` を確認した記録。beta2 宣言ではない。GA・凍結・
完了宣言でもない。PyPI 等へは出していない
（ローカル／private インストールのみ）。

再現: `python3 logs/compiler128-cleanenv.py`
（結果 `logs/compiler128-cleanenv.json`、成果物
`logs/compiler128-dist/`）。

## 環境・成果物

- ビルド／実行 Python 3.12.3。venv 内 fontTools は
  依存解決で 4.69.1（`fonttools>=4.46`）。
  Python 3.10／3.11 の再実測は本弾では行っていない
  （過去実測の記録は README／リリースノート参照。
  3.14 以降・fontTools 4.46 未満は未検証のまま）。
- `truesharp-7.1.0b2.tar.gz` 1,192,286 バイト、
  SHA-256
  `9127ef2e1b6b0582539c7856c61dd059b789e868cd8e25dffd7c07ad8cbbde59`。
- `truesharp-7.1.0b2-py3-none-any.whl` 1,094,582 バイト、
  SHA-256
  `22df8c0c17a865cd4e860617454e86d26b4da299487fc52f9ffc9bd21e26e2f8`。
- wheel 43 エントリ、sdist 74 エントリ。両方に
  `LIMITATIONS.md` 同梱を確認（wheel は
  `truesharp/LIMITATIONS.md`、インストール後パッケージ内
  12,899 バイトも確認）。wheel に ELF／logs は無い。
  sdist に examples・仕様同梱を確認。

## 結果: 42/42 PASS（wheel 21件＋sdist 21件）

各 venv で次を確認した（wheel／sdist 両方）。

- `pip install`（依存込み、キャッシュなし）成功、
  fontTools 4.69.1 が入る。console script が存在する。
- `--version` 終了コード0:
  `TrueSharp 7.1.0-beta2 (practical beta, reference
  compiler; beta2 in preparation, not yet declared; not GA)`。
- `--help` 終了コード0（beta2 準備中・未宣言の表示）。
- examples: `hello.tsharp`（Standalone）、
  `standalone-H.tsharp`＋`outline-H.json`、
  `compute.trs --check`、`hint-H.tsharp`＋
  DejaVuSans（Modify）すべて終了コード0で出力生成
  （`--check` は出力なし）。
- 設定ファイル: `truesharp.toml` の `output` 指定が
  発見・反映され、指定先へ出力された。
- 診断エラー: 未収録グリフ宣言＋Modify は終了コード1、
  `TH071` 診断、traceback なし、出力ファイルなし。
- 使用法エラー: 不正フラグ・未知設定キーは終了コード2、
  traceback なし。ソース欠落も終了コード2で
  traceback なし。

## 発見・修正（fontTools 4.69.1 互換）

初回実行は 38/42 で、Modify 例と診断ケースが
fontTools 4.69.1 で内部エラー（終了コード3）になった。
依存上限で逃げず、コード側を両版対応にした。

1. `fontTools.ttLib.tables.otConverters._LazyList`／
   `_MissingItem` が 4.69.1 で削除され、lazy 繰り返し欄は
   `fontTools.misc.lazyTools.LazyList`（未実体化要素は
   `read_item` callable）へ移った。`modify/modify_proto.py`
   の import と lazy 欄判定を両形式対応にし、未実体化要素は
   呼ばず、正規 `read_item` 形以外は従来どおり `TH070` と
   する。影（`__getitem__` 等のインスタンス上書き）判定は
   維持した。
2. `Glyph.decompileVarComponents`／
   `compileVarComponents`／`isVarComposite` が 4.69.1 の
   `Glyph` から消え、補助メソッド上書き判定が
   `KeyError` で落ちた。判定対象を「現行 fontTools の
   `Glyph` に存在するメソッド」に一般化し、新規
   `_getCoordinates`／`compileDeltasForSpeed` も対象へ
   追加した。インスタンス影の判定は存在しないメソッドに
   ついても従来どおり行う。
3. `modify/test_compiler123_residual_a.py` の lazy 欄期待を
   両形式（`_LazyList`／`LazyList`／plain list）対応へ
   追随した（是正対象そのもの）。
4. あわせて `truesharp.py --help` 説明文の旧版表示
   （7.1.0-rc1）を beta2 準備中表示へ揃えた。

修正後、Modify 例の出力は fontTools 4.46.0（システム）と
4.69.1（venv）でバイト同一だった（DejaVuSans hint-H、
SHA-256
`a44655de8212ebc828373a292d1b7892f679649248b79b774a2f53856833b55c`）。
正常入力バイト不変の主張はこの実測範囲内である。

## 残制限

- 実測は Python 3.12.3×fontTools 4.69.1（クリーン環境）と
  システム Python 3.12.3×fontTools 4.46.0（回帰・スイープ）
  の範囲。Python 3.14 以降、fontTools 4.46 未満、
  将来の fontTools での内部 API 変更は未検証。
- beta2 宣言・タグ・Release は行っていない。
  Apache-2.0 遡及適用は未決定のまま。
