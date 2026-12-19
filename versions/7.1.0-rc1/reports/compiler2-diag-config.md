# TrueSharp 7.1.0-rc1 コンパイラ第二弾 C: 診断メッセージ本文・修正提案＋設定ファイル

日付: 2026-12-19 (JST)
rc64限定凍結版は不触（凍結ZIP SHA-256 `95c88a35…6574` 照合済み）。
GA・凍結・完了宣言ではない。未凍結ドラフトの利便性向上である。
push/ZIPはしていない。

## 診断メッセージ本文・修正提案

- 新規 `diag_catalog.py`:
  - 本文（日本語説明）は仕様ドラフト§7.1登録表（7.1.1〜7.1.3）の
    説明列を実行時に抽出する。仕様文面とCLI表示が黙って乖離しない。
    Markdown/LaTeX記号（バッククォート、`$`、`\le`等）のみ除去・置換し、
    文面自体は変えていない。
  - 名称と修正提案（hint）は同ファイルに92件分を内蔵。仕様ドラフトが
    無い配置でも名称＋hintは表示され、本文だけ空になる（欠落を
    捏造で埋めない）。
  - hintは全コードに付けた（資源超過系は「減らす/分割して上限内へ」
    等の対処、警告系は「警告のみ・出力生成」の明記を含む）。
- 機械確認（`test_cli.py` 内、仕様表を独立に正規表現抽出して照合）:
  仕様表 **92コード** ＝ 内蔵名称92 ＝ 本文92 ＝ hint92、名称不一致0、
  空の本文/hint 0。**欠落なし。**
  - `TH114` は仕様上「将来用に予約された未登録コード」で表に無く、
    本文/hintも無い（送出禁止コードなので正しい）。
  - `TH099/TH100/TH199/TH200/TH299` は範囲表記の端点で個別コード
    ではないため対象外。
  - カタログ外コードが万一来た場合は本文/hintを空（JSONでは null）
    としてコード＋位置の表示を継続し、クラッシュしない。
- 表示（text/json両方、全経路）:
  - Standalone診断: 従来の `file:line:col: error: TH104 TypeMismatch
    [type]`＋ソース行＋キャレットの後に `説明:` / `修正提案:` 行。
  - Modify警告・Modify例外（TH070/TH073等）: 1行目（具体的理由付き）
    の後に同じく説明/修正提案行。
  - JSON: 診断ごとに `message`（説明本文）・`hint`（修正提案）を追加。
    Modify例外の具体的理由は従来 `message` に入っていたが、
    本文と区別するため `detail` へ移した（破壊的変更として明記）。
  - サマリに `config`（読んだ設定ファイルの絶対パス、無ければ null）と、
    components指定時のみ `components` を追加。

## 設定ファイル

- 新規 `cli_config.py`（検証・マージ）＋ `examples/truesharp.toml.example`。
- 探索: `--config PATH` 明示、無指定時は `truesharp.toml` を
  cwd → ソースのディレクトリの順に上方探索（最初に見つかった1件）。
  `--no-config` で無効化。`--config` と `--no-config` の併用は exit 2。
- 優先順位: **CLI引数 ＞ 設定ファイル ＞ 既定値**（全項目で統一。
  argparse既定値を None 化して「CLIで指定されたか」を判定）。
  真偽値項目（check/quiet/verbose/allow_checksum_mismatch）は
  CLIで true にする方向のみ上書き可能で、設定の true をCLIで
  false に戻す手段は `--no-config` のみ（限界として明記）。
- スキーマ:
  - トップレベル: `profile` / `output` / `outline_json` /
    `outline_font` / `format` / `check` / `quiet` / `verbose`
  - `[modify]`（仕様5.7.2準拠＋CLI拡張）: `input` / `output` /
    `mode` / `stab_host_time` / `components.*`（5.7.2）、
    `allow_checksum_mismatch` / `selector_band`（CLI拡張。
    ModifyConfigの既存項目に対応し、下流へそのまま渡る）
  - `output` は CLI `-o` ＞ `[modify] output`（Modify時のみ）＞
    トップレベル `output`。`[modify]` 節は明示 standalone では
    不活性（inputがあってもエラーにしない。CLI `--input-font`＋
    standalone の従来エラーは維持）。
  - 相対パス（input/output/outline_*）は設定ファイルの
    ディレクトリ基準で解決する。
  - `[[modify.glyphs]]`（5.7.2）は本CLI未対応（対象グリフは
    ソース宣言で指定）。黙って無視せず exit 2 で明示拒否する。
    **残FAIL/未対応として残す。**
- 検証: 未知キー（「did you mean」候補・`[modify]` へ移すべき旨の
  誘導付き）、型不正（`selector_band = true` の bool も拒否）、
  列挙値不正（componentsの gasp は keep/replace のみ等）、
  TOML構文エラー、設定ファイル不在はすべてキー名・期待値付きで
  **exit 2**。設定ファイル自体が不正な場合のエラー形式は
  CLI `--format` のみに従う（設定内の format は読めないため）。
- 依存追加なし: 標準 `tomllib`（Python 3.11+）のみ。
  **tomllib が無い環境（Python < 3.11）**では、設定ファイルが
  存在/指定された場合に「Python 3.11+ が必要。`--no-config` か
  新しいPythonで」と exit 2 で明示する。設定なし・`--no-config`
  なら従来どおり動く（他経路のPython要件は別途従来どおり）。

## truesharp.py の差分

本体は最小差分に留めた: 診断名抽出（旧 `_diag_names`）を
カタログ参照へ置換、診断表示3経路へ説明/hint行とJSON項目追加、
`--config/--no-config` 追加と既定値None化、設定マージ呼び出し
（本体は `cli_config.merge`）。並行作業の `--outline-json/
--outline-font` とも競合なく共存し、設定ファイルからも
指定できるようにした。

## テスト

- `test_cli.py` **56/56 PASS**（従来31件＋新規25件。分母はこの
  スイートのみで、受け入れ31件へ合算しない）。
  新規内訳: カタログ92コード網羅の機械照合、tomllib不在時の
  明示エラー、診断text/jsonの本文＋hint、設定探索（cwd／ソース
  ディレクトリ上方）、CLI優先（output/format/mode）、相対パス解決、
  check=true、不正設定10種の exit 2、`--config` 不在・併用、
  `--no-config`、standaloneでの `[modify]` 不活性、設定のみで
  Modify実行（replace→TH073の message/hint/detail、CLI上書きで
  成功、components反映）、outline_json配線。
- 実在フォント3書体・OTS等の既存検証も全て緑のまま。

## 残FAIL・限界（解消していない）

- `[[modify.glyphs]]` 未対応（上記のとおり明示拒否）。
- 設定の真偽値 true をCLIで false に戻せない（`--no-config` のみ）。
- ソースファイル自体は設定ファイルで指定できない（位置引数必須）。
- hintはコード単位の定型文であり、発生箇所の具体値（期待型・
  実際の型等）を埋め込んだ提案ではない。診断オブジェクトが
  code/pos/phaseしか持たない現状の制約による。
- UNINTEGRATED 3件、K04性能保証なし、K05注釈なし素通り、
  K06 TH238は警告であり完走保証ではない、K08矛盾不在未証明等
  （`STATUS.md`）は本作業でも解消していない。
