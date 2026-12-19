# TrueSharp 7.1.0-rc1 参照コンパイラ CLI

日付: 2026-12-19 (JST)
rc64限定凍結版は不触（凍結ZIP SHA-256 `95c88a35…6574` 照合済み）。
GA・凍結・完了宣言ではない。未凍結ドラフトの利便性向上である。

## 現状棚卸し（着手時点）

- 単一入口は既存: `kit/patched/fullpath.compile_entry`
  （standalone → `Result.font_bytes`、modify → `modify/source`
  へ遅延委譲しファイル書き出し）。
- 無かったもの: コマンドライン、ソースファイル入力、診断の
  人間可読表示（位置・名前・キャレット）、終了コード規約、
  使用例、実在フォントでのCLI経由実用検証。
- 診断オブジェクトは code/pos(byte offset)/phase のみで
  メッセージを持たない。名前は仕様ドラフトから抽出する。

## 実装

- `truesharp.py`（作業場ルート、実行可能）
  - `truesharp.py SOURCE.ts [-o OUT.ttf] [--input-font FONT]
    [--profile auto|standalone|modify] [--mode keep-append|replace]
    [--allow-checksum-mismatch] [--selector-band N]
    [--stab-host-time forbid|relocate] [--check]
    [--format text|json] [-q] [--verbose] [--version] [--help]`
  - `--input-font` 有無で Modify/Standalone 自動判定。
    ソース `-` で stdin。出力既定は `<stem>.ttf`。
  - 入力フォント・ソースファイルの上書きは拒否（exit 2）。
    Standalone 出力は原子的書き込み。Modify は既存経路の
    原子的書き込みをそのまま使う。
  - `--check` は実生成経路を通し、出力ファイルを作らない
    （Modify は一時ファイルへ生成して破棄）。
  - 診断表示: `file:line:col: error: TH104 TypeMismatch [type]`
    ＋ソース行＋キャレット。警告は warning 表示で exit 0。
  - 終了コード: 0 成功（警告可）／1 コンパイル診断・Modify
    プロファイルエラー／2 使用法・I/O／3 内部エラー
    （`--verbose` でトレースバック）。
  - `--format json`: ok/profile/diagnostics/bytes 等の1オブジェクト。
- `examples/hello.ts`（Standalone）、`examples/hint-H.ts`
  （Modify）、`examples/compute.ts`（tape/関数/ループ）。
- `test_cli.py`: CLIテスト31件（下記）。
- README に CLI 節を追加。

## 実在フォント実用検証（test_cli.py 内）

- DejaVuSans（UPEM 2048）、NotoSans-Regular（UPEM 1000）、
  LiberationSans-Regular の3書体へ `hint-H.ts` を Modify 適用:
  全て exit 0、チェックサム正常（0xB1B0AFBA）、UPEM・グリフ順・
  cmap 保持を確認。
- DejaVu 出力は OTS（ots-sanitize 9.2.0）受理。
- compute 例（tape/関数/prep/while）の Modify 生成成功。
- 非フォント入力は TH070 で exit 1（クラッシュしない）。
- replace モードで一部グリフのみ対象は、旧参照残存の恐れから
  TH073 で拒否されることを確認（安全側の既存挙動。利便性上の
  制約として明記する）。

## テスト・回帰

- `test_cli.py` **31/31 PASS**（分母はこのスイートのみ。
  受け入れ31件へ合算しない）。
- 主要回帰（逐次、全て exit 0）: test_cli、test_fullpath、
  test_k05_typecheck、modify/test_integration4（38/38）、
  modify/test_modify（74/74）。
  UNINTEGRATED 3件の FAIL 行表示は継続し、成功扱いにしていない。

## 残FAIL・限界（解消していない）

- Standalone のグリフ輪郭は参照モデルのプレースホルダであり、
  描画された字形ではない。「便利なコンパイラ」として実用なのは
  主に Modify 経路（既存フォントへのヒンティング追加）である。
- UNINTEGRATED 3件（型検査網羅性・直接API注釈なし素通り、
  stab select=All 上限超過時の完走不可、Modify表合成の実装未統合）。
- K04性能保証なし、K05注釈なし素通り、K06 TH238は警告であり
  完走保証ではない、K08矛盾不在未証明・未再現2行・
  ネイティブIA32未確認（`STATUS.md` 参照）。
- 診断メッセージ本文は無い（コード＋名前＋位置まで）。
  仕様節への誘導や修正提案は未実装。
- 設定ファイル、複数ソース、増分ビルド、パッケージ配布
  （pip 等）は未実装。依存は Python 3 + fontTools。
