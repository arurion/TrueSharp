# compiler122 残FAIL修正 系統C（CLI/入口系）

`--format json` 指定時の argparse 段使用法エラーが JSON にならず
usage テキストを stderr へ出していた不整合を是正した。
GA・凍結・完了宣言ではない。仕様変更なし、push・ZIP・統合回帰なし。

## 対象の選定

- `reports/gemini-verification-2026-12-24.md` 判定保留 C4
  （`--format json` でも不正フラグ時は usage が stderr・exit 2 で
  JSON にならない）を採用した。既存契約に照らせるためである:
  `docs/cli-reference.md` は JSON を「標準出力へ1オブジェクト」
  とし、`error` 欄を「使用法エラー・内部エラーの理由」と定める。
  実装も解析後の使用法エラー（`--selector-band -1`、設定ファイル
  不正、出力先ディレクトリ等）は JSON 要約＋`error` 欄＋exit 2 で
  出しており、argparse 段だけが同クラス（exit 2）で JSON を
  出さない、という内部不整合だった。
- 同保留の `glyph(" ")` 受理は、仕様にグリフ名の文字集合規定が
  なく、勝手に規定を作らないため対象外（判定保留のまま残す）。
- 同検証で再現した出力先ディレクトリ exit 3（C2）は compiler116
  で是正済みであることを実測確認した（exit 2、JSON 時は
  `error` 欄）。FIFO・`/dev/null` 直接指定も exit 2、
  シンボリックリンク自体の置換は既存挙動として維持を確認した。

## 実測再現（是正前）

```text
$ python3 truesharp.py --format json --bogus examples/hello.tsharp
exit 2、stdout 0 バイト、stderr 772 バイト（usage＋
"truesharp: error: unrecognized arguments: --bogus"）
```

不正な選択値・型（`--profile bogus`、`--selector-band abc`）、
source 欠落、余分な位置引数、値欠落も同様に usage テキストだった。
一方、解析後の使用法エラーは JSON だった（上記）。

## 是正（`truesharp.py` のみ）

- `ArgumentParser` サブクラス `_Parser` を追加し、`error()` を
  上書きした。argv 中の最後の `--format`（`--` より前、
  `--format=json` 形と argparse が受理する省略形 `--form` 等を
  含む）が `json` のときだけ、既存の早期使用法エラーと同じ形
  （`version`／`ok: false`／`diagnostics: []`／`config: null`／
  `error: <argparse の理由文>`）を stdout へ出し exit 2 とする。
  新規フィールド・新規診断コードなし。
- text 指定・`--format` なし・不正な format 値・値欠落は従来どおり
  usage テキストを stderr へ出す（是正前後で stderr バイト同一を
  実測）。`--help`／`--version` はエラーではないため
  `--format json` 併記でもテキスト・exit 0 のまま。
- 設定ファイルの `format = "json"` は解析時点で未読のため
  解析エラーの形を決めない（設定エラー自体が CLI `--format`
  でのみ形作られる既存境界と同一）。これは残FAILとして残す。

## 検証

- 新規 `test_compiler122_residual_c.py` 25/25 PASS。
  JSON 化12形（未知フラグ前後・`=`形・省略形・型/選択値不正・
  source 欠落・余分な位置引数・値欠落・未知短縮フラグ・
  真偽フラグへの明示値・最後の `--format` 優先）、
  テキスト維持7形、help/version、設定由来 format の残存、
  正常入力、解析後使用法エラーの不変を含む。
- 正常入力バイト不変: `examples/hello.tsharp` の出力 TTF は
  是正前後とも SHA-256
  `9d2643200f39f2b7356ff70b84173395e4befa2e69bff87dfb8edf9a2f4a2004`
  （968 バイト）で一致。text 使用法エラーの stderr もバイト同一。
- 関連回帰5スイート全 exit 0: `test_cli.py` 60/60、
  `test_outline_cli.py` 38/38、
  `modify/test_compiler116_residual_a.py` 53/53（実行のみ、
  `modify/`・`kit/` は未編集）、`test_compiler60_beta.py` 43/43、
  `test_compiler61_license.py` 23/23。旧期待追随なし。
- 編集はルート直下 `truesharp.py` と新規テストのみ。

## 残FAIL

- 設定ファイル `format = "json"` のみで未知フラグ・設定自体の
  不正（未知キー等）が起きた場合はテキストのまま
  （未読・不正な設定に解析エラーの形を決めさせるかは要裁定）。
- `glyph(" ")` 受理は判定保留のまま（文字集合規定なし）。
- その他 compiler121 報告の残FAIL（UNINTEGRATED 3件等）は不変。
