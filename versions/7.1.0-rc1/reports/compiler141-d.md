# compiler141 系統D報告（診断・CLI使い勝手と性能）

beta2保守モード。能動的FAIL掘りはしていない。
compiler140の系統D（設定TOML・誤ファイル投入・輪郭JSONへの
具体ヒント、単純グリフ輪郭借用等の高速化）と重複しない範囲で、
受理範囲・診断コード・終了コード・生成バイトは不変。
版番号は上げていない。GA・凍結・完了・性能保証の宣言ではない。

編集範囲: `truesharp.py`、`cli_config.py`、`outline_input.py`、
新規 `test_compiler141_cli_d.py`、本報告のみ。
`diag_catalog.py`・docs・examplesには触っていない。

## 具体ヒント改善

### 設定TOML（cli_config.py）

- 編集距離では届かない列挙同義語: profile `"hint"`/`"hinting"`
  （既存フォントのヒンティングは `modify`、生成は `standalone`
  と両方名指し）、format `"human"`/`"plain"` 等→`text`、
  stab_host_time `"allow"`→`relocate`・`"deny"`→`forbid`、
  mode `"overwrite"`→`replace`、gasp `"append"`→
  keep/replaceのみである旨。
- `[check] enabled = true` のようなテーブル形boolに
  `check = true or check = false` の1行形を名指し。
- `color`/`no_color`/`strict`/`warnings` キーは、改名先がある
  ように読める許容キー一覧ではなく「その設定はない」ことと
  最も近い既存設定（format/quiet/check）を明示。
- 誤ファイル投入の種別明示を拡張: GIF/JPEG/WebP/gzip/7z/RAR/
  ELF/PE/HTML・XML、`true`/`typ1`タグのフォント。
  英字マジックは裸キー（`true = ...`）と区別するガード付きで、
  キー行をバイナリと誤認しない（テストで固定）。
- 未認識の滑り（`check = "yes"`、未知キー `bogus`）は従来の
  素の文面のまま。

### 輪郭JSON（outline_input.py）

- フィールド別名 `upem`→`unitsPerEm`、`points`/`outline(s)`/
  `paths`→`contours` の提案。
- glyphsのエクスポータ配列形（`[{"name":"H",...}]`／`["H"]`）に、
  自分の先頭グリフ名を使ったキー付きオブジェクトへの変換形を提示。
- カンマ小数座標 `"10,5"` に整数funitsである旨。
- 誤ファイル種別（GIF/JPEG/gzip/ELF等）を輪郭JSON・輪郭フォント
  両入力で明示。コードはTH070のまま。

### CLI引数（truesharp.py）

- 未知フラグ同義語: `--json`→`--format json`、`--font`→
  `--input-font`/`--outline-font` の名指し（従来は編集距離で
  `--format` と誤誘導）、`--dry-run`→`--check`、
  `--silent`→`--quiet`、`--debug`→`--verbose`、
  `--color`/`--no-color`/`--strict`/`--warnings` は
  「そのオプションはない」旨、`--source`/`--output-file`/
  `--config-file` の正しい置き場所。
- 列挙同義語: `--profile hint`→`modify`、`--format human`→
  `text`、`--stab-host-time allow`→`relocate` 等。
- `--selector-band 1,000`→区切りなし表記、`0b101`/`0o17`→
  10進表記を名指し（設定側と同水準に）。
- ソースなし＋未知フラグ（`--bogus` 単独）で、従来は
  「source必須」だけだった文面に未認識オプションも併記。
- 誤ファイル投入: フォント/PNG/ZIP等をソースに渡すと種別と
  正しいオプションを明示（終了2のまま）。輪郭JSON／設定TOMLを
  ソースに渡すとTH001診断に注記で `--outline-json`／`--config`
  への誘導を付ける（コード・位置・終了1不変）。
  JSON等を `--input-font` に渡すとTH070診断に種別注記を付ける
  （detail・コード・終了1不変）。

## 性能（結果不変・旧版との交互A/B実測）

旧版は作業開始時点の3ファイルの複写。新旧を交互に実行し
中央値で比較した（このVMはCPUスロットリングでばらつきが
大きいため、範囲が重なるものはそのとおり書く）。

採用:

- `_line_col`（truesharp.py）: 診断ごとにソース全体を
  再エンコード・再分割し、接頭辞全体をデコードして改行を
  数えていた。直近ソース1件分のエンコード済みバイト列と
  分割行をキャッシュし、改行はバイト列のC実装count/rfindで
  数え、デコードは当該行の接頭辞のみにした。結果
  （line/col/text）は同一で、Unicode・CRLF・サロゲート・
  範囲外位置の等価性をテストで固定。
  約150KBソース・診断1000件: 中央値 303.2ms → 52.6ms
  （-82.6%、7回交互、各回の範囲も重ならない）。
- 空グリフ（outline_input.py）: `"contours": []` のグリフが
  一般ループの件数/範囲簿記を毎回払っていたのを短絡。
  輪郭JSON 20,000空グリフ全体ロード: 中央値 34.9ms →
  31.2ms（-10.6%、9回交互。新版側にスロットリング由来と
  見られる単発スパイクあり）。
- 結合エントリ `[[modify.glyphs]]`（cli_config.py）:
  unicode+name等の結合形が全件per-entryループだった。
  先頭エントリのキー集合で全体一括変換を1回だけ試し、
  不均一・不良リストは従来ループへフォールバックして
  診断・キー順序を完全維持。
  変換のみ（実旧ループ再現との比較）20,000件:
  unicode+name 中央値 14.3ms → 7.5ms（-47.8%）、
  unicode+gid+name 16.7ms → 8.9ms（-46.7%）。
  ただし全体ロードではtomllib解析が支配的で、
  unicode+name 中央値 458.4ms → 451.7ms（-1.5%）、
  3キー 595.5ms → 588.9ms（-1.1%）と、全体比は
  ノイズ範囲である。そのとおり記録する。

不採用:

- 複数輪郭グリフの入れ子内包表記による一括変換:
  変換のみ5,000グリフで中央値 55.6ms → 92.8ms（+66.8%）と
  遅い実測のため不採用。現行の輪郭単位fast pathのまま。
  なお当該経路の全体ロード新旧比較は中央値 449.4ms →
  484.9ms（+7.9%）だったが、各回の範囲が大きく重なり
  （旧321〜497ms／新334〜492ms）、変更点は空グリフ短絡の
  判定1回のみのためノイズと判断する。

いずれも実測であり、性能保証の宣言ではない。他書体・
他入力形状は未測定。

## テスト

- 新規 `test_compiler141_cli_d.py` **67/67 PASS**
  （上記ヒント、素の文面維持、結合/空グリフ変換の等価性と
  フォールバック診断、`_line_col` 等価性、終了コード、
  正常入力バイトのSHA-256固定: hello／standalone-H／
  modify hint-H／空／prep-only）。
- 既存の関連スイートも実行し全PASS:
  compiler131〜140 cli_d（51/26/42/32/31/43/68/58/80/82件）、
  `test_cli.py` 60/60、`test_outline_cli.py` 38/38。
  統合回帰・受け入れは統合担当の範囲。

## 申し送り

- 文書同期は必須ではない（既存記述と矛盾する変更はない）。
  任意で `docs/cli-reference.md` のエラー表（未知オプション／
  値の誤りの行）に、未知フラグ同義語ヒントと誤ファイル種別
  明示を1行足す余地がある。
- 空値CLIオプション等、compiler140までの判断待ち項目には
  触れていない。
