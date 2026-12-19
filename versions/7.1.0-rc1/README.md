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
コマンドライン前段である。ソースファイルの拡張子は
`.tsharp`（長形）と `.trs`（短形）の両方を使い、CLIは
どちらも同じ言語として受け付ける（使用例では主に長形、
`examples/compute.trs` が短形）。未凍結ドラフトであり、GA・完了宣言ではない。
既知の残FAIL・限界は `STATUS.md` を参照。

    # Standalone: ソースからフォントを合成
    python3 truesharp.py examples/hello.tsharp -o hello.ttf

    # Standalone + 実輪郭（仕様1.1.2のJSON、またはUPEM 2048の
    # 既存フォントから宣言グリフの輪郭だけを借用）
    python3 truesharp.py examples/standalone-H.tsharp \
      --outline-json examples/outline-H.json -o H.ttf
    python3 truesharp.py examples/standalone-H.tsharp \
      --outline-font /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf \
      -o H.ttf

    # Modify: 既存 TrueType フォントへヒンティングを追加
    python3 truesharp.py examples/hint-H.tsharp \
      --input-font /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf \
      -o DejaVuSans-hinted.ttf

    # 検証のみ（出力ファイルを作らない）
    python3 truesharp.py examples/hint-H.tsharp \
      --input-font /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf --check

- `--input-font` があれば Modify、無ければ Standalone
  （`--profile` で明示も可）。入力フォントは上書きしない。
- 診断は `file:line:col: error: TH104 TypeMismatch` 形式で
  ソース行とキャレット付き。続けて仕様7.1節の日本語説明本文
  （`説明:`）と修正提案（`修正提案:`）を表示する。文脈で確定できる場合は具体策（`具体策:`、セレクタ/メンバー/型/unsafeフラグの did-you-mean、TH004/TH067 の代替指定、TH073 の回避策等）も表示し、JSON では `context_hint` に入る。全92コード
  網羅をテストで機械確認済み。`--format json` では診断ごとに
  `message`（説明本文）・`hint`（修正提案）・`detail`
  （Modify側の具体的理由、ある場合）を含む機械可読サマリ。
- 設定ファイル `truesharp.toml` を cwd とソースのディレクトリ
  から上方探索する（`--config PATH` で明示、`--no-config` で
  無効化）。優先順位は CLI引数 ＞ 設定ファイル ＞ 既定値。
  `[modify]` 節は仕様5.7.2の項目（input/output/mode/
  stab_host_time/components）＋CLI拡張（allow_checksum_mismatch/
  selector_band）、トップレベルは profile/output/outline_json/
  outline_font/format/check/quiet/verbose。相対パスは設定
  ファイルのディレクトリ基準。未知キー・型不正・列挙値不正は
  キー名付きで exit 2。`[[modify.glyphs]]`（仕様5.7.2/5.7.3、
  unicode/name/gid 併記可・不一致は TH072・不在は TH071）は
  対象リストとして扱う: ソース宣言は部分集合でなければ TH073、
  宣言の無い指定は空操作対象（replace では既存命令の明示除去、
  keep-append/keep では無操作）。真偽値フラグは `--no-check` 等で
  設定の true を上書きでき、`--selector-band none` で設定値を
  既定へ戻せる。replace で孤立参照が残る場合、TH073 は原因保持
  コード（参照グリフ・保持 prep/fpgm）を全件列挙し（JSON では
  `references` と貼り付け可能な `glyphs_snippet`）、
  `--list-references` で全件＋`[[modify.glyphs]]` 対象リストだけを
  出力できる（出力ファイルなし、参照が残れば exit 1）。
  `--auto-remove-referencing-glyphs`（設定
  `modify.auto_remove_referencing_glyphs`）を明示した場合に限り、
  原因が全て glyph_instr=replace の参照グリフであるときにそれらを
  空操作対象として自動除去し、除去 gid を報告する。保持 prep/fpgm
  の参照は解消できず、その場合は部分除去せず TH073。参照命令
  自体の書き換えは行わない。
  例は `examples/truesharp.toml.example`。読み取りは標準
  `tomllib`（Python 3.11+）または `tomli` バックポート
  （Python 3.10向けに条件付き依存として宣言）で行う。
  どちらも無い環境で設定ファイルがある場合は exit 2 で
  明示する（設定なし・`--no-config` なら従来どおり動く）。
- 終了コード: 0 成功（警告可）／1 コンパイル診断／
  2 使用法・I/O・設定ファイル／3 内部エラー。
- 使用例は `examples/`（hello.tsharp / hint-H.tsharp /
  compute.trs / standalone-H.tsharp）。
  CLIテストは `python3 test_cli.py`（実在フォント3書体・OTS含む。
  件数はこのスイートのみで、受け入れ31件へ合算しない）。
  輪郭入力テストは `python3 test_outline_cli.py`（出力輪郭が
  入力と一致することの実測含む）。
- Standalone の実輪郭は `--outline-json`（仕様1.1.2正規JSON、
  unitsPerEm 2048固定）か `--outline-font`（UPEM 2048の既存
  TrueTypeから宣言グリフの輪郭のみ借用。メトリクス・カーニングは
  借りず、送り幅は仕様5.2.2の補完か `metrics()` 明示による）で
  与える。UPEMが違うフォントは黙って換算せず TH070 で拒否する
  （そのフォント自体をヒントするなら Modify を使う）。
- 限界（FAILとして残す）: 輪郭入力なしの Standalone グリフ輪郭は
  参照モデルのプレースホルダであり描画された字形ではない。Modify の
  replace モードは、保持される既存命令が置換対象（fpgm/cvt、
  割当が戻る Storage）を参照しないことを静的走査で証明できた
  範囲だけ受理し、証明できない場合は TH073 で拒否する
  （仕様5.7.6.1、`reports/compiler2-replace.md`）。
  UNINTEGRATED 3件ほか `STATUS.md` の残FAILは解消していない。

## パッケージ（private、未凍結）

`pyproject.toml`／`setup.py`／`MANIFEST.in`／
`packaging/truesharp/` で wheel/sdist をローカルビルドできる
（version `7.1.0rc1`、console script `truesharp`、
`Private :: Do Not Upload`。PyPI等へ公開しない）。
作業場レイアウトを単一の真実とし、ビルド時に明示allowlist
（CLI本体・`diag_catalog.py`・`cli_config.py`・
`outline_input.py`・kit/patched閉包・modify・spec・examples）
だけを相対レイアウト保存でstagingする。ELF・テスト・ログは
同梱しない。editable install（`pip install -e .`）は対応済み:
同じallowlistを `packaging/truesharp/` へsymlink（不可なら
コピー）でstagingし、作業場ソースの編集がそのまま効く。
staging生成物はgitignore済みで、コミット・同梱しない。
依存は `fonttools>=4.46`（実測済み下限。それ未満は未検証）と
`tomli>=2.0; python_version < "3.11"`、`requires-python >=3.10`。

別venvへのインストール実測は2026-12-19に実施済み
（`reports/compiler3-venv.md`、`reports/compiler5-packaging.md`）:
wheel/sdistを作業場外のvenvへ入れて console script
`truesharp` で `--help`／examples／Modify（DejaVuSans）を
実行し、出力が作業場CLIとバイト同一であることを確認した。
素のvenv（依存込み）でも fontTools 4.69.1 を解決して動作し、
editable installでも同一出力を確認した。ただし実測は
Python 3.12.3のみで、Python 3.10/3.11実機は未検証である
（3.10向けtomli経路も未実測）。
