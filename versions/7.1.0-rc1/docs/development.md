# 開発者向けメモ

TrueSharp 7.1.0（正式版、2026-12-30宣言）の作業場
（旧作業名 7.1.0-rc1）の構成・テスト・パッケージの覚書です。
完成後の保守はベストエフォート・不具合修正中心であり、
次期版の約束はありません。
現状と残 FAIL の正は [`../STATUS.md`](../STATUS.md)、
各弾の記録は `../reports/` です。利用者向けの入口は
[`../README.md`](../README.md) と [`tutorial.md`](tutorial.md) です。

## 作業場の構成

| パス | 内容 |
|---|---|
| `truesharp.py` | 参照コンパイラ CLI（単一入口 `compile_entry` の前段） |
| `cli_config.py` | `truesharp.toml` の読み取り・検証・マージ |
| `diag_catalog.py` | 診断コードの説明・修正提案・具体策 |
| `outline_input.py` | Standalone 輪郭入力（JSON／フォント借用） |
| `spec/` | 言語仕様（正式版 7.1.0） |
| `kit/` | 検証キット（`kit/patched/` が参照実装本体、`kit/harness/` が受け入れ） |
| `modify/` | Modify Profile の実装とテスト |
| `ga-lean/` | Lean 形式化ドラフトと K08 検査 |
| `examples/` | 使用例（説明は [`examples.md`](examples.md)） |
| `docs/` | 本書群（チュートリアル／CLI リファレンス等） |
| `reports/` | 各弾の報告・台帳 |
| `logs/` | 実行ログ |
| `packaging/` | パッケージ staging の置き場 |
| `test_*.py`（ルート） | CLI・輪郭入力・各弾のテスト |

前版 7.0.0-rc64 は安全中核仕様として限定凍結済みで、
凍結版 ZIP SHA-256 は
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
です。凍結版は変更せず、7.1.0-rc1 の変更はこの作業場でのみ
行います。キックオフ計画は goals files の
`TrueSharp-7.1.0-rc1-キックオフ.md` を参照してください。

## テスト

ルートの主なスイートは個別に実行します。件数は各スイートの
分母のみで、合算して見出し化しません。最新の統合回帰の
記録は `reports/compiler7.md` です。

```sh
python3 test_cli.py            # CLI（実在フォント・OTS 含む）
python3 test_outline_cli.py    # 輪郭入力（出力輪郭の一致実測含む）
python3 test_compiler4.py
python3 test_compiler5_refs.py
python3 test_compiler5_fonts.py
```

`modify/` と `kit/patched/`、`ga-lean/` にも各系統のテストが
あります。依存（実在フォント、FreeType ドライバ、OTS、
uharfbuzz 等）が欠ける環境では、該当ケースは黙って飛ばされず
FAIL として記録される設計です。

### 受け入れハーネス（31件）

round11 で rc64-revision 側の31件受け入れをこの作業場へ
移植しました（rc64 凍結版は不触）。単一入口は作業場
ルートから次です。

```sh
python3 kit/harness/acceptance.py
```

全31件（K01–K05・T01–T08・H01–H08・M01–M10。H01/H02 は
K05/K04 の再掲）を逐次実行し、`kit/results/acceptance.{json,md}`
へ分母31件で記録します。他スイートの件数をこの見出しへ
合算しません。`--only PREFIX` は部分実行で、正規結果を
上書きしません。依存（`kit/patched/ftrun`・`ftrun2121`、
監査 venv の uharfbuzz、`kit/tools/ots-build/build/ots-sanitize`、
システムフォント）が欠ければ該当ケースは FAIL として記録
されます。ZIP 同梱物は ELF を除外するため、ZIP 単体では
PASS まで実行できません。結果は31ケースの範囲の主張であり、
それを超える主張ではありません。記録は
`reports/round11-acceptance.md` です。

### 回帰からの除外

`kit/patched/test_fail11_group3.py` は rc64 専用テストとして
7.1.0-rc1 回帰から除外します（2026-12-18 ユーザー決定）。
理由は、rc64 改訂作業場の構成（`ga-lean/` の GA 報告・Lean
ドラフト、凍結前ヘッダ期待）を検査するもので、7.1 作業場に
その入力が無く、仕様ヘッダも 7.1.0-rc1 表記であるためです。
ファイルは削除せず、期待値も緩めていません。既定実行は理由を
印字して SKIP し、`TS_RUN_RC64_GROUP3=1` で元の検査を実行
できます（この作業場では入力欠落等で FAIL します。それが
除外理由の記録であり、合格ではありません）。7.1 向け
GA/Lean 対応検査が必要になれば K08 で 7.1 入力に対して
新規に書きます。

## パッケージ（GitHub Release のみ）

`pyproject.toml`／`setup.py`／`MANIFEST.in`／
`packaging/truesharp/` で wheel/sdist をローカルビルド
できます（version `7.1.0`、console script `truesharp`、
`Private :: Do Not Upload`。PyPI 等へは公開せず、配布は
タグ `v7.1.0` の GitHub Release のみです）。

作業場レイアウトを単一の真実とし、ビルド時に明示 allowlist
（CLI 本体・`diag_catalog.py`・`cli_config.py`・
`outline_input.py`・kit/patched 閉包・modify・spec・examples）
だけを相対レイアウト保存で staging します。ELF・ログは
wheel に同梱しません。`docs/`・`examples/README.md`・
`STATUS.md` は sdist（`MANIFEST.in`）にだけ同梱し、wheel
allowlist には入れません（wheel は実行物のみ、という方針は
維持。同梱 README／docs の相対リンクが sdist 内で全て解決
することは `test_compiler9_sdist.py` が機械照合します）。

editable install（`pip install -e .`）は対応済みで、同じ
allowlist を `packaging/truesharp/` へ symlink（不可なら
コピー）で staging し、作業場ソースの編集がそのまま効きます。
staging 生成物は gitignore 済みで、コミット・同梱しません。
依存は `fonttools>=4.46,<4.70`（実測点 4.46.0／4.65.0／
4.69.1。範囲外は主張外）と
`tomli>=2.0; python_version < "3.11"`、
`requires-python >=3.10,<3.14` です。対応環境の主張範囲は
[`compatibility.md`](compatibility.md) が正です。

別 venv へのインストール実測は 2026-12-19 に実施済みです
（`reports/compiler3-venv.md`、`reports/compiler5-packaging.md`）。
wheel/sdist を作業場外の venv へ入れて console script
`truesharp` で `--help`／examples／Modify（DejaVuSans）を
実行し、出力が作業場 CLI とバイト同一であることを確認
しました。素の venv（依存込み）でも fontTools 4.69.1 を
解決して動作し、editable install でも同一出力を確認して
います。2026-12-20 には Python 3.10.22／3.11.18／3.12.3 の
素の venv へ wheel を依存込みで入れて examples・Modify・
設定ファイル（3.10 は tomli 経路）・終了コードまで実測し、
出力が3版でバイト同一であることを確認しました。sdist は
3.10.22 で確認しました（`reports/compiler60-beta.md`）。
2026-12-30 には6組合せ（Python 3.10.22／3.11.18／3.12.3／
3.13.18 × fontTools 4.46.0／4.65.0／4.69.1 の決定済み
組合せ）でクリーン環境実測し、代表実行10件が全組合せで
通り出力はバイト同一でした（`reports/compiler180-b.md`）。
3.14 以降は主張外です。
公開 API は CLI とソース言語のみで、Modify 直接
`generate.Program` API 等の Python 内部モジュールは内部 API
です（`strict_types=True` は実験的扱い）。

## ドキュメントを書くときの約束

- 誇張しない。主張は証拠の範囲内に置く。未実装・未検証・
  FAIL はそのまま書く。
- テスト件数は分母を明示し、他スイートと合算しない。
- 「説明がある」「列挙できる」と「保証されている」を
  混同しない。主張は証拠の範囲内に置く。
- 例のコマンドは、実行確認した経路か、既存の報告・`--help`
  で確認済みの経路だけを載せる。バイト数など環境依存の値は
  固定値として書かない。
