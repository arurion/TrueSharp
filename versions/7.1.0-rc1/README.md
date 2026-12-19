# TrueSharp 7.1.0-rc1 作業場

- 開始日: 2026-12-18
- 前版: 7.0.0-rc64（安全中核仕様として限定凍結、GAではない）
- 凍結版ZIP SHA-256: `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
- 凍結版は変更しない。7.1.0-rc1の変更はこの作業場でのみ行う。
- 未実装・未検証・FAILは正直に残す。GA宣言はしない。

## ディレクトリ

- `spec/` 仕様ドラフト
- `kit/` 検証キット
- `modify/` Modify Profile
- `reports/` 報告・台帳
- `logs/` 実行ログ

キックオフ計画は goals files の `TrueSharp-7.1.0-rc1-キックオフ.md` を参照。

## 受け入れハーネス（31件）

round11 で rc64-revision 側の31件受け入れをこの作業場へ移植した
（rc64凍結版は不触）。単一入口は作業場ルートから:

    python3 kit/harness/acceptance.py

全31件（K01–K05・T01–T08・H01–H08・M01–M10。H01/H02 は
K05/K04 の再掲）を逐次実行し、`kit/results/acceptance.{json,md}`
へ分母31件で記録する。他スイートの件数をこの見出しへ合算しない。
`--only PREFIX` は部分実行で、正規結果を上書きしない。
依存（`kit/patched/ftrun`・`ftrun2121`、監査venvの uharfbuzz、
`kit/tools/ots-build/build/ots-sanitize`、システムフォント）が
欠ければ該当ケースは FAIL として記録される（黙って飛ばさない）。
ZIP同梱物はELFを除外するため、ZIP単体では PASS まで実行できない。
本ハーネスの結果は GA・凍結・完了の宣言ではない。記録は
`reports/round11-acceptance.md`。

## 回帰からの除外

- `kit/patched/test_fail11_group3.py` は rc64 専用テストとして
  7.1.0-rc1 回帰から除外する（2026-12-18 ユーザー決定）。
  理由: rc64 改訂作業場の構成（`ga-lean/` の GA 報告・Lean
  ドラフト、凍結前ヘッダ期待）を検査するもので、7.1 作業場に
  その入力が無く、仕様ヘッダも 7.1.0-rc1 表記であるため。
  ファイルは削除せず、期待値も緩めていない。既定実行は理由を
  印字して SKIP し、`TS_RUN_RC64_GROUP3=1` で元の検査を実行
  できる（この作業場では入力欠落等で FAIL する。それが除外
  理由の記録であり、合格ではない）。7.1 向け GA/Lean 対応
  検査が必要になれば K08 で 7.1 入力に対して新規に書く。

## コンパイラ CLI（参照実装）

作業場ルートの `truesharp.py` が単一入口 `compile_entry` の
コマンドライン前段である。未凍結ドラフトであり、GA・完了宣言ではない。
既知の残FAIL・限界は `STATUS.md` を参照。

    # Standalone: ソースからフォントを合成
    python3 truesharp.py examples/hello.ts -o hello.ttf

    # Modify: 既存 TrueType フォントへヒンティングを追加
    python3 truesharp.py examples/hint-H.ts \
      --input-font /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf \
      -o DejaVuSans-hinted.ttf

    # 検証のみ（出力ファイルを作らない）
    python3 truesharp.py examples/hint-H.ts \
      --input-font /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf --check

- `--input-font` があれば Modify、無ければ Standalone
  （`--profile` で明示も可）。入力フォントは上書きしない。
- 診断は `file:line:col: error: TH104 TypeMismatch` 形式で
  ソース行とキャレット付き。`--format json` で機械可読サマリ。
- 終了コード: 0 成功（警告可）／1 コンパイル診断／
  2 使用法・I/O／3 内部エラー。
- 使用例は `examples/`（hello / hint-H / compute）。
  CLIテストは `python3 test_cli.py`（実在フォント3書体・OTS含む。
  件数はこのスイートのみで、受け入れ31件へ合算しない）。
- 限界（FAILとして残す）: Standalone のグリフ輪郭は参照モデルの
  プレースホルダであり描画された字形ではない。Modify の
  replace モードは対象外グリフに旧参照が残り得る場合 TH073 で
  拒否する。UNINTEGRATED 3件ほか `STATUS.md` の残FAILは解消していない。
