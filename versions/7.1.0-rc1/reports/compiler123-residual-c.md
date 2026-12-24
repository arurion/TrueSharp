# compiler123 残FAIL修正 系統C（CLI系）

設定ファイルの `format = "json"` のみが形式指定である場合に、
argparse段の使用法エラーがJSONにならずusageテキストを
stderrへ出していた不整合を是正した。あわせて `glyph(" ")`
受理の扱いを仕様根拠で確定した（受理が正しく、是正対象は
生成側post名の正規化残FAILのみ）。
GA・凍結・完了宣言ではない。仕様変更なし、push・ZIP・
統合回帰なし。編集はルート直下 `truesharp.py` と新規テスト・
本報告のみ（`cli_config.py`・`diag_catalog.py` は未編集）。

## 実測再現（是正前）

```text
$ cat truesharp.toml
format = "json"
$ python3 truesharp.py --bogus hello.tsharp
exit 2、stdout 0バイト、stderr usageテキスト
$ python3 truesharp.py hello.tsharp --selector-band -1
exit 2、stdout JSON要約（error欄、configは設定パス）
```

同一の設定・同一の終了コード2クラスで、解析後の使用法
エラーだけがJSONだった。明示 `--config`・cwd探索・
ソースディレクトリ探索のいずれでも、source欠落・不正な
選択値/型・余分な位置引数等でも同様だった。

## 是正（`truesharp.py` のみ）

- `_Parser.error()` が、エラー発生時に限り有効な形式を
  判定する形にした（通常実行・`--help`／`--version` では
  設定ファイルを追加で読まない）。優先順位は通常どおり
  CLI ＞ 設定 ＞ 既定text:
  - CLI `--format` の試行があればそれが決める（jsonなら
    JSON・`config: null`、text／不正値／値欠落は従来どおり
    usageテキスト。compiler122の挙動を維持）。
  - CLI指定が無ければ、明示 `--config`（最後の指定）または
    探索（cwd上方→ソースディレクトリ上方、標準入力は
    cwdのみ）で決まる設定ファイルを読み、`format = "json"`
    なら解析後の使用法エラーと同じJSON要約
    （`ok: false`・`diagnostics: []`・`error`欄に理由）を
    stdoutへ出してexit 2とする。`config`欄には実際に読んだ
    設定ファイルの絶対パスを入れる（解析後エラーと同じ。
    新規フィールド・新規診断コードなし）。
  - `--no-config`（省略形 `--no-co` 含む）、`--config` との
    併用、明示設定が不存在・空値の場合は探索へ
    フォールバックせずusageテキストのまま。
- 境界として、**全体が検証を通る設定ファイルだけ**が
  解析エラーを形作る。未知キー・TOML構文エラー・
  `format` 列挙値不正など不正な設定の `format` は効力を持たず
  テキストのままである。これは設定読込エラー自体が
  CLI `--format` でのみ形作られる既存境界と同一で、
  不正な設定を部分的に信頼すると（未知キーならJSON、
  構文エラーならテキスト等）同クラスが割れるためである。
  判定中の読込失敗は使用法エラー（exit 2）を内部エラー
  （exit 3）へ化けさせず、テキストへ落とす。
- argv走査はargparseの見え方を写す: 一意に解決する省略形
  （`--con` 等）は有効、曖昧な省略形（`--c`）は解決しない。
  オプション値は付属形・`=`形・次トークン（オプションらしく
  見えるものは消費しない、`-` と負数は値）として消費し、
  パスらしい値をsourceと取り違えない。未知オプションは
  次トークンを消費せず（argparseが位置引数として扱うため）、
  `--` 以後は位置引数として扱う。エラー対象トークンより
  後ろも走査するのはcompiler122の `--format` 扱いと同じ。
- `--help`／`--version` はエラーではないため設定が
  jsonでもテキスト・exit 0のまま。終了コード契約
  （0成功/警告、1診断、2使用法・IO、3内部エラー）は不変。

## `glyph(" ")` の判定

受理は仕様どおりで、拒否への是正はしない。根拠:
仕様5.2.5節3項は単一文字のグリフ名を該当コードポイントへ
バインドすると定めており（`glyph(" ")` はU+0020）、
5.2.7節は空白を含む許容集合外の文字を持つグリフ名の
post名変換を定めている。つまり文字集合規定は存在し、
空白は変換対象として明示されている。実測でも
`glyph(" ")` はexit 0で `cmap` U+0020へ結び付き、
`glyph("space")` との併存は同一コードポイントで `TH040`、
`glyph("uni0020")` との併存はpost名衝突で `TH050` となる。

残る欠陥は生成側post名が `uni0020` でなく `' '` のまま
格納される点で、これはcompiler114/115以来の
「生成側post名の正規化形そのもの」残FAIL（kit側生成経路）
であり、本系統の編集範囲外のため残FAILとして維持する。
CLI層で `glyph(" ")` だけを弾く・出力を書き換えるのは
直接APIとの不整合を生むため行わない。新規テストでは
受理・U+0020結合・`TH040`／`TH050` を固定し、post名の
現行値は期待として固定していない。

## 検証

- 新規 `test_compiler123_residual_c.py` 43/43 PASS。
  設定由来JSON化19形（明示／cwd探索／ソース探索／上方探索・
  source欠落・未知フラグ前後・余分な位置引数・選択値/型不正・
  値欠落・未知短縮フラグ・真偽フラグ明示値・省略形・
  最後の `--config` 優先・`-qo` 値消費・標準入力・
  `--` 以後・曖昧省略形・解析後エラーとの形一致）、
  テキスト維持17形（CLI text/不正値/値欠落の優先、
  `--no-config`・省略形・併用、明示text/不存在/空値、
  最後の `--config`、値とsourceの取り違え防止、
  text設定・設定なし、不正設定3形、CLI json＋不正設定）、
  help/version、正常入力、`glyph(" ")` 3件を含む。
- 正常入力バイト不変: `examples/hello.tsharp` の出力TTFは
  是正前後ともSHA-256
  `9d2643200f39f2b7356ff70b84173395e4befa2e69bff87dfb8edf9a2f4a2004`
  （968バイト）で一致（設定json経由の出力も同一）。
  テキスト維持ケースのstderrも是正前後でバイト同一を実測
  （未知フラグ772バイト・SHA-256先頭 `277901ff452f0904`、
  不正format値811バイト・`fbef49986ee8e5e6`）。
- 関連回帰5スイート全exit 0: `test_cli.py` 60/60、
  `test_outline_cli.py` 38/38、
  `modify/test_compiler116_residual_a.py` 53/53（実行のみ、
  `modify/` は未編集）、`test_compiler60_beta.py` 43/43、
  `test_compiler61_license.py` 23/23。
- 旧期待追随が1件必要（統合担当）:
  `test_compiler122_residual_c.py` の
  「config format=json + unknown flag stays text」は本是正の
  対象そのもので、現在はJSONを出すため同スイートは
  24/25（この1件のみFAIL）。期待緩和ではなく、残FAILとして
  記録されていた挙動の是正に伴う追随である。本系統の
  編集範囲外のためここでは変更していない。

## 残FAIL

- 不正な設定ファイル（未知キー・構文エラー等）の中の
  `format = "json"` は解析エラー・設定エラーとも形作らない
  （上記の境界。変えるなら裁定が要る）。
- 生成側post名の正規化形そのもの（`glyph(" ")` のpost名が
  `' '` で `uni0020` でない等、kit側）。
- その他compiler122報告の残FAIL（UNINTEGRATED 3件等）は不変。
