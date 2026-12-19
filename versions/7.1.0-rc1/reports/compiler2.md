# TrueSharp 7.1.0-rc1 コンパイラ第二弾 統合報告

日付: 2026-12-19 (JST)
rc64限定凍結版は不触（凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
照合済み）。GA・凍結・完了宣言ではない。未凍結ドラフトの
利便性向上である。外部公開（PyPI等へのupload）はしていない。

## 4系統の統合内容

- A Standalone輪郭入力（`reports/compiler2-standalone.md`）:
  `outline_input.py` 新規。`--outline-json`（仕様1.1.2正規JSON、
  UPEM 2048固定）と `--outline-font`（UPEM 2048の既存TrueTypeから
  宣言グリフの輪郭のみ借用）。例 `examples/standalone-H.ts`＋
  `examples/outline-H.json`。
- B Modify replace緩和（`reports/compiler2-replace.md`）:
  保持命令が置換対象を参照しないことの静的証明を実装し、
  証明できた範囲だけTH073を緩和（仕様5.7.6.1の範囲内）。
  従来判定の穴2件（keep-append対象の旧命令、保持fpgm内CVT参照）
  も塞いだ。
- C 診断本文・修正提案＋設定ファイル
  （`reports/compiler2-diag-config.md`）: `diag_catalog.py`
  （仕様7.1節92コード全件の本文・名称・hint、機械照合済み）と
  `cli_config.py`（`truesharp.toml` 探索・検証・マージ、
  CLI＞設定＞既定）。例 `examples/truesharp.toml.example`。
- D パッケージ配布（`reports/compiler2-packaging.md`）:
  `pyproject.toml`／`setup.py`（allowlist staging）／
  `MANIFEST.in`／`packaging/truesharp/`。console script
  `truesharp`、version `7.1.0rc1`（未凍結・private明記、
  `Private :: Do Not Upload`）。

## 統合時の追加作業

- `setup.py` allowlistへ新モジュール
  （`diag_catalog.py`・`cli_config.py`・`outline_input.py`、
  パッケージルートへstaging）と新examples
  （`standalone-H.ts`・`outline-H.json`・
  `truesharp.toml.example`）を追加。`MANIFEST.in` も同期
  （参照用に `test_outline_cli.py` も追加）。
- wheel/sdistを再ビルドした（ローカル、外部公開なし）:
  - `truesharp-7.1.0rc1-py3-none-any.whl` 649,804 bytes
    SHA-256 `6258d4115e5563d825d13537a77b11835ba56a303ccf0aa92cfac156000836e2`
  - `truesharp-7.1.0rc1.tar.gz` 647,548 bytes
    SHA-256 `0430e138847c3d906da5da199166e8eb98c2d3f7a09be578cd6d0a329797cf2a`
  （ハッシュはビルド時刻等で変わり得る。成果物は作業場外に生成し、
  同梱・pushしていない。）

## 未完了（正直な残件）: wheelインストール実測

**別venvへインストールして console script `truesharp` で
hello／standalone-H outline／Modify実フォントを実行し、
作業場CLIと出力一致を確認する実測は未完了である。**
ビルド成果物のインストール・実行に対する実行リスクチェックの
通知を受け、ユーザーの明示承認（この成果物をインストールして
実行することへの承認）が確認できるまで停止した。
したがって「パッケージとしてインストールして動く」は未証明であり、
PASS扱いにしていない。承認後の手順は
`reports/compiler2-packaging.md` の「承認後の検証手順」に
standalone-H outline を加えたものになる。

## 主要回帰（統合時、逐次実行、全てexit 0）

分母は各スイートのみ。受け入れ31件へ合算しない。
UNINTEGRATED 3件のFAIL行表示は継続し、成功扱いにしていない。

- `test_cli.py` 56/56 PASS
- `test_outline_cli.py` 38/38 PASS
- `kit/patched/test_fullpath.py` 39/39 PASS
- `kit/patched/test_k05_typecheck.py` 154/154 PASS
- `modify/test_modify.py` 74/74 PASS
- `modify/test_integration4.py` 38/38 PASS
- `modify/test_compiler2_replace.py` 42/42 PASS
- 受け入れハーネス `kit/harness/acceptance.py`:
  **PASS 31 / FAIL 0 / 全31件**（分母は本ハーネスの31件のみ。
  H01/H02はK05/K04の再掲。記録は `kit/results/acceptance.{json,md}`）

これは上記範囲の主張であり、GA・凍結・完了の宣言ではない。

## 残FAIL・限界（解消していない）

- wheelインストール実測が未完（上記）。editable install非対応。
  Python 3.10/3.11、fontTools旧版は未検証。ライセンス未宣言
  （private前提）。
- A: 借りるのは輪郭のみ（メトリクス・カーニングは借りない）。
  UPEM 2048以外のフォントからは借りられない（TH070）。
  輪郭入力なしのStandaloneはプレースホルダのまま。
- B: 素の実フォントで一部グリフだけのreplaceは依然TH073
  （保持側に参照が実際に残るため）。prep置換の初期化副作用への
  依存は証明範囲外で描画が変わり得る。到達不能参照でもTH073。
  参照の自動書き換えは未実装。
- C: `[[modify.glyphs]]` 未対応（明示拒否）。設定の真偽値trueを
  CLIでfalseに戻せない。hintはコード単位の定型文。
- UNINTEGRATED 3件、K04性能保証なし、K05注釈なし素通り、
  K06 TH238警告、K08矛盾不在未証明等は `STATUS.md` のとおり
  未解消。本第二弾はそれらを隠さない。
