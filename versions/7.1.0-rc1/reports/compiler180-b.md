# 第百七十八弾（compiler180）Track B: F8 互換性・動作環境

正式完成Track第2段階。基準は
`docs/formal-completion-criteria.md`（修正条項優先）の F8、
決定は `docs/formal-completion-decisions.md` の F8
最小対応環境。版番号は `7.1.0-beta2` のまま上げていない。
正式完成・GA・凍結の宣言ではない。

## 結論

- 決定済み検証組合せ 6 件すべてで、クリーン環境
  （素の venv へ wheel + 指定 fontTools 版をインストール、
  作業場外 cwd）代表実行 **各組合せ 10/10**（分母は
  組合せごとに分離。合算見出しにしない）。
- 出力（hello／compute／hint-H Modify／設定ファイル経由）は
  6 組合せすべてでバイト同一。
- **Python 3.13 は主張へ追加する。** 根拠は下記
  「3.13 判断」。主張範囲は Python 3.10〜3.13、
  fontTools 実測点 4.46.0／4.65.0／4.69.1、検証組合せ
  6 件に限定。全組合せは主張しない。
- メタデータ上限を主張範囲と一致させた
  （`requires-python = ">=3.10,<3.14"`、
  `fonttools>=4.46,<4.70`、tomli 条件は維持）。
  wheel METADATA への反映を確認済み。
- 互換性方針・非推奨化手順・対応環境を
  `docs/compatibility.md` に新設した。beta 期間中は
  互換保証なしであることも明記した。

## 実測対象と取得方法

並行 Track A が作業場コアを修正中のため、実測対象は
Git HEAD のスナップショットとした。

- 対象コミット:
  `ad31b97d5a9734028d4e903ca1bc51e175a8d35b`
  （compiler179 draft、2026-12-30）
- 取得: `git -C ~/workspace/projects/TrueSharp archive HEAD
  versions/7.1.0-rc1` を展開し、そのツリーから
  `pip wheel --no-deps` で wheel をビルド。
  wheel: `truesharp-7.1.0b2-py3-none-any.whl`、
  SHA-256
  `ed7100ab0137ba6793f84390565ad4c611aba7c8f7af4ce40a6ecc50b5560979`。
  この時点の pyproject は上限なし（旧メタデータ）であり、
  上限追加は実測後に行った（下記）。
- Python 3.10／3.11／3.13 は VM に無いため公開配布物から
  取得した。pip で `uv` 0.14.0 を scratch venv へ入れ、
  `uv python install 3.10 3.11 3.13` で
  python-build-standalone の 3.10.22／3.11.18／3.13.18 を
  取得（compiler60 と同じ方式・同じパッチ版）。
  Python 3.12 はシステムの 3.12.3 を使用。
- fontTools 各版（4.46.0／4.65.0／4.69.1）は PyPI から
  `fonttools==<版>` で固定インストール。ネットワーク取得は
  公開配布ソース（PyPI／python-build-standalone）のみ。
- Python 3.10 の venv では wheel メタデータの条件付き依存で
  `tomli` 2.5.0 が解決され、`tomllib` が無いことを確認した
  うえで設定ファイル実行を通した（tomli 経路の実測）。
- 作業場所の注記: 当初 `/tmp` で開始したが、`/tmp`
  （tmpfs 512MB）が満杯になり venv 作成が失敗したため、
  scratch 一式を `~/.cache/ts180/` へ移して再実行した。
  代表実行の cwd はいずれも作業場外である。失敗した
  初回試行は実測結果に含めていない（環境要因であり、
  組合せの FAIL ではない。再実行で全組合せを最初から
  測り直した）。
- 実測 OS は Linux x86_64 のみ。他 OS は主張しない。
  Modify 入力フォントは
  `/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf`。

## 代表実行（各組合せ 10 件）

各組合せで次 10 件を行い、終了コードと出力を確認した。
必須 3 用途（チューリング完全で遊ぶ／ヒンティングを
楽にする／既存フォントを改造する）を含む。

1. env-install: 素の venv へ wheel + 指定 fontTools 版を
   インストールし、Python パッチ版・fontTools 版・
   truesharp 版（7.1.0b2）が一致すること。3.10 は
   `tomllib` 不在と `tomli` 存在も確認。
2. help: `truesharp --help` 終了コード 0。
3. version: `truesharp --version` 終了コード 0、
   `7.1.0-beta2` 表示。
4. hello-standalone: `examples/hello.tsharp` → `.ttf`。
5. compute-turing: `examples/compute.trs`（tape + 関数 +
   ループ）→ `.ttf`。
6. hint-H-modify: `examples/hint-H.tsharp` +
   `--input-font DejaVuSans.ttf`（Modify）→ `.ttf`。
7. diagnostic-exit1: 未定義セレクタのソースで
   `TH004` 診断、終了コード 1、出力ファイルなし。
8. usage-exit2: `--format=`（列挙系空値）で終了コード 2。
9. config-file: `truesharp.toml`（`output` 指定）のみで
   hello を実行し、設定経由の出力が直接実行と
   バイト同一。3.10 は tomli 経路。
10. python-m-truesharp: `python -m truesharp` で
    compute を `--check`、終了コード 0。

## 組合せ別結果（分母分離）

| Python | fontTools | 結果（この組合せの分母） | 備考 |
|---|---|---|---|
| 3.10.22 | 4.46.0 | 10/10 | tomli 2.5.0 経路 |
| 3.10.22 | 4.65.0 | 10/10 | tomli 2.5.0 経路 |
| 3.11.18 | 4.69.1 | 10/10 | |
| 3.12.3 | 4.46.0 | 10/10 | |
| 3.12.3 | 4.69.1 | 10/10 | |
| 3.13.18 | 4.69.1 | 10/10 | 同条件実測（下記） |

失敗した組合せはない。期待を緩めた項目もない。

出力 SHA-256（6 組合せすべてで同一）:

- hello／設定ファイル経由:
  `9d2643200f39f2b7356ff70b84173395e4befa2e69bff87dfb8edf9a2f4a2004`
- compute:
  `44429d537b01aa67527b3bd0291d19c9f88fd4595f292c53f6cd723e42e75c75`
- hint-H Modify:
  `a44655de8212ebc828373a292d1b7892f679649248b79b774a2f53856833b55c`

未実測の組合せ（3.11+4.46.0、3.13+4.65.0 等）と
未実測の版（Python 3.14 以降、fontTools 4.46 未満・
4.70 以降、実測点以外の fontTools 版そのもの）は
主張に含めない。

## 3.13 判断

**追加可。** 決定記録の条件は「3.13 は第2段階で
3.10〜3.12 と同条件の実測が済んだ場合に限り主張へ
加える」である。compiler180 で 3.13.18 + fontTools
4.69.1 の組合せを、他組合せと同一の手順
（素の venv、作業場外 cwd、代表実行 10 件）で測り、
10/10 かつ出力バイトが他 5 組合せと同一だった。
従来の「Modify 1 ケースのみ」から同条件実測へ
格上げできたため、主張範囲を Python 3.10〜3.13 とする。

留保: 3.13 の実測組合せは 4.69.1 との 1 件のみ、
実測パッチ点は 3.13.18 のみである。主張はその範囲に
限る（全組合せ・全パッチ版の主張ではない）。

## メタデータ上限

`pyproject.toml` を次のとおり変更した（版番号不変）。

- `requires-python = ">=3.10,<3.14"`
  （3.13 主張追加のため上限は `<3.14`。3.14 以降は主張外）
- `fonttools>=4.46,<4.70`
  （実測点 4.46.0〜4.69.1 の外枠。4.70 以降は主張外）
- `tomli>=2.0; python_version < "3.11"` は維持。

根拠と留保: 上限は主張外の版を機械的に弾くための
外枠であり、範囲内のすべての版・組合せを実測した
主張ではない。例えば fontTools 4.50 や 4.69.2（仮）は
メタデータ上は入るが実測点ではなく、主張には含めない。
この区別は `docs/compatibility.md` に明記した。
上限を引き上げる場合は新しい実測組合せを追加してから
行う。

反映確認: HEAD スナップショットのコピーへ変更後
pyproject.toml を置いて wheel をビルドし
（`/tmp/ts180-meta/`、wheel SHA-256
`5c9f9deeb9167c54952a4495e23a87c90243e4c9e778e498ef38f3d5cce80aa3`）、
METADATA に次が出ることを確認した。

```text
Name: truesharp
Version: 7.1.0b2
Requires-Python: <3.14,>=3.10
Requires-Dist: fonttools<4.70,>=4.46
Requires-Dist: tomli>=2.0; python_version < "3.11"
```

（順序は setuptools の正規化による。）

## 文書化

`docs/compatibility.md` を新設した。内容:

- 本書は正式完成・GA・凍結宣言ではなく、beta 期間中は
  互換保証なしであること。
- 正式版 7.1.0（条件付き決定）での互換性方針:
  ソース言語の受理範囲と生成意味論、CLI 正式名と
  値分類、設定キーと優先順位、診断コード ID の意味・
  終了コード・単一エラー発火条件（ID 再利用禁止、
  欠番維持）。バイト同一性は保証しない。
- 凍結しないもの: 文言、複合エラー優先順位、診断位置の
  細部、CLI 略記（決定記録の凍結粒度どおり）。
- fail-closed 化（素通り閉鎖）の例外扱いと、
  リリースノート列挙義務。
- 非推奨化手順: 宣言（本書＋リリースノート、代替・
  移行方法・廃止予定版）→ 警告期間（少なくとも次の
  互換版 1 つ、警告は終了コード不変）→ 廃止は
  メジャー版のみ → 全版リリースノート列挙。
  対応環境の縮小も互換性破壊として同手順。
- 対応環境の主張範囲・実測 6 組合せ表・メタデータ上限の
  外枠としての位置づけ・他 OS 未主張。
- 完成後保守はベストエフォート、次期版の約束なし。

## 新規回帰

`test_compiler180_f8_b.py`: ネットワーク不要。
pyproject の上限（版番号不変、requires-python と
fonttools 依存の境界値の許容／拒否、tomli 条件維持）、
`docs/compatibility.md` の不変条件（beta 保証なし、
凍結粒度、実測 6 組合せ行、主張外の明記、非推奨化手順、
ベストエフォート、過大主張の不在）、本報告の記録
（対象コミット、出力ハッシュ、METADATA 行）を固定する。
件数は本スイートのみの分母であり、受け入れ 31 件や
組合せ別 10 件とは合算しない。

## 統合担当への申し送り（所有範囲外のため未編集）

- README.md: 環境記述 2 か所（「Python:
  `requires-python >=3.10`…3.13.18 は Modify 1ケースのみ」
  とインストール節）が旧主張のまま。3.10〜3.13 主張、
  上限 `<3.14` / `fonttools>=4.46,<4.70`、
  `docs/compatibility.md` への案内へ更新が必要。
- 同様の旧記述: `docs/release-notes.md` 動作環境節、
  `docs/tutorial.md` 前提条件、`docs/faq.md`、
  `docs/development.md`、`LIMITATIONS.md`（Track A/C
  所有）。いずれも「3.13.18 は Modify 1ケースのみ」と
  上限なし依存の表記が残る。
- `MANIFEST.in`（Track C 所有）: `docs/compatibility.md`
  が sdist 同梱リストに無い。追加が必要。
- 旧ピンのテストが上限追加で FAIL する見込み
  （期待緩和ではなく新主張への追随として更新が必要）:
  `test_compiler60_beta.py`（`requires-python = ">=3.10"`
  完全一致）、`test_compiler10_sdist_venv.py` と
  `test_compiler11_pkginfo.py`（`"fonttools>=4.46"`
  完全一致）。
- 本実測は HEAD（compiler179）時点のコードに対する
  ものである。Track A のコア修正統合後、生成意味論や
  CLI に触れる変更が入った場合は、少なくとも代表
  組合せでの再実測か、変更が環境主張に影響しないことの
  確認が統合時に必要。

## 残り・未主張

- F8 のうち本 Track が閉じたのは環境実測・メタデータ・
  互換性／非推奨化文書である。F8 ゲート全体の判定は
  統合と第3段階（文書凍結・RC）で行う。
- 他 OS、未実測組合せ、実測点以外の版は主張しない。
- 正式完成・GA・凍結は宣言していない。
