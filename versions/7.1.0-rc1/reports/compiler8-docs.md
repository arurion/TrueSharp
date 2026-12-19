# コンパイラ第六弾D ドキュメント整備報告（2026-12-19）

GA・凍結・完了宣言ではない。UNINTEGRATED 3件ほか既知残FAILは
未解消で、本弾はドキュメントのみ。コード変更は行っていない
（ZIP/push は統合側）。

## 変更ファイル

- `README.md`（全面書き換え）: 初見ユーザー向けに再構成。
  状態バナー（未凍結・GA/凍結/完了宣言ではない・ライセンス
  未宣言・private）、Standalone/Modify の2プロファイル表、
  インストール（直接実行／venv／editable、要件と未検証範囲）、
  クイックスタート4例、`.tsharp`/`.trs`、最小ソース、
  設定ファイル要約と replace の保守性、診断例と終了コード表、
  制限・残FAILの正直な要約（プレースホルダ輪郭、Modify
  対応範囲、性能、型検査素通り、stab 完走保証なし、K08
  未証明、UNINTEGRATED 3件、受け入れ31件の範囲、rc64
  記録のみ欠陥）、ドキュメント索引、作業場情報
  （rc64 凍結版 SHA-256・不触方針は維持）。
- `docs/tutorial.md`（新規）: 準備→Standalone→実輪郭
  （`--outline-json` 仕様1.1.2要点／`--outline-font` 借用範囲）
  →Modify（keep-append）→replace と孤立参照の進め方
  （`--list-references`→`[[modify.glyphs]]`→自動除去
  オプトイン）→`compute.trs` の読み方→設定ファイル→
  診断の読み方（実測した TH004 出力を掲載、頻出コード表）
  →次に読むもの。
- `docs/cli-reference.md`（新規）: 書式、プロファイル判定、
  全オプション表（真偽値の否定形含む）、Standalone/Modify
  専用オプションの条件、対応入力範囲、`--check` の実生成性、
  設定ファイルの探索・優先順位・相対パス・全項目
  （トップレベル／`[modify]`／`[modify.components]`／
  `[[modify.glyphs]]`）、テキスト/JSON 出力フィールド、
  終了コード、使用例。JSON スキーマの安定性は保証しない旨を
  明記。
- `docs/examples.md`（新規）: `examples/` 全6ファイルの説明と
  実行コマンド、注意点（プレースホルダ、UPEM 2048、入力
  不上書き等）。
- `examples/README.md`（新規）: examples 内の索引。
  `docs/examples.md` へ誘導。
- `docs/development.md`（新規）: 旧 README にあった開発者向け
  情報を移設・整理。作業場構成、主なテストスイート、
  受け入れハーネス31件（分母・依存欠落時 FAIL・ZIP 単体では
  PASS 不可）、`test_fail11_group3.py` 除外理由、パッケージ
  allowlist と別 venv 実測記録、ドキュメント執筆の約束。
- `reports/compiler8-docs.md`（本書）。

コード（`truesharp.py` 等）・仕様・STATUS・examples 本体は
無変更。

## 根拠・確認

- 既存 README、`--help` 実出力、`cli_config.py` のスキーマ
  冒頭、`truesharp.py` の JSON フィールド生成箇所、仕様
  1.1.2／4.1–4.4／5.7.1／6.1、`STATUS.md` 残FAIL節、
  `reports/compiler7.md`（最新統合・残FAIL）を読み合わせて
  記述した。誇張表現（GA・完了・保証の拡大）は入れていない。
- 実測したコマンド（作業場ルート、出力は `/tmp` へ）:
  `--version`、`hello.tsharp` 合成（968 bytes）、
  `standalone-H.tsharp --outline-json outline-H.json`（992 bytes）、
  `hint-H.tsharp --input-font DejaVuSans.ttf` Modify
  （752,812 bytes）、`compute.trs --check`、壊したソースの
  TH004 診断（テキスト／`--format json`、exit 1）、
  `hello.tsharp --format json` 成功サマリ。チュートリアルの
  診断出力はこの実測どおり。バイト数は環境依存のため
  本文では固定値として書いていない。
- `--outline-font`、標準入力、replace／`--list-references`、
  設定ファイル経由の例は本弾では再実行しておらず、
  `--help`・旧 README・既存報告（compiler7 等）で確認済みの
  経路として掲載した。
- 文書内リンクは相対パスを列挙して目視確認した
  （README／docs／examples/README 間、STATUS・spec・
  examples 実ファイルへの参照）。

## 残FAIL・統合側への申し送り

- `docs/` と `examples/README.md` は現行パッケージ allowlist
  （`setup.py`）と `MANIFEST.in` の対象外。wheel/sdist には
  入らない（作業場／ZIP 側の文書）。入れる場合は両方へ追加し、
  別 venv 実測のやり直しが必要。その旨は
  `docs/development.md` にも明記した。コード変更最小限の
  指示のため本弾では allowlist に触れていない。
- README の `docs/...` リンクはリポジトリ／作業場前提。
  sdist 同梱の README 単体ではリンク先が無い。
- ドキュメント整備は残FAILを1件も解消しない:
  UNINTEGRATED 3件、K04 性能、K05 注釈なし素通り、
  K06 完走保証なし、K08 義務矛盾不在未証明・オーバーフロー
  残件、参照命令の自動書き換え未実装、CFF/可変フォント
  未対応、Python 3.10/3.11・tomli 経路未検証、ライセンス
  未宣言。rc64 凍結版は不変。
- ZIP 再梱包・push は統合側。梱包時は `docs/` と
  `examples/README.md` の同梱可否を確認すること
  （STATUS の同梱物記録は第二弾時点のもので、本弾の追加分は
  未反映）。
