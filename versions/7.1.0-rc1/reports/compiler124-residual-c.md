# compiler124 残FAIL修正 系統C（CLI系）

不正な設定ファイルの中の `format = "json"` が解析エラー・
設定エラーとも形作らない境界（compiler122/123残FAIL）を
是正した。生成側post名の正規化形はkit側生成経路のため
本系統の編集範囲外として残FAILに維持する。
GA・凍結・完了宣言ではない。仕様変更なし、push・ZIP・
統合報告更新・統合回帰なし。serif系TH067の緩和なし。
編集はルート直下 `truesharp.py`・`cli_config.py` と
新規テスト・本報告のみ。

## 実測再現（是正前）

```text
$ cat c.toml
format = "json"
unknown_key = 1
$ python3 truesharp.py a.tsharp --config c.toml
exit 2、stdout 0バイト、stderrテキスト（unknown key）
$ python3 truesharp.py a.tsharp --config c.toml --bogus
exit 2、stdout 0バイト、stderr usageテキスト772バイト
```

同じ `format = "json"` 宣言でも、ファイル全体が検証を
通れば両経路ともJSON要約（`ok: false`・`diagnostics: []`・
`error`欄・`config`欄に絶対パス）であり、無関係な1キーの
意味検証失敗だけで宣言ごと無効化されていた。型不正・
列挙値不正・`[modify]`／`[[modify.glyphs]]` 不正でも同様。

## 是正（`cli_config.py`・`truesharp.py`）

- 境界を「全体が検証を通る設定だけ」から「**宣言自体が
  一意に確定する設定**」へ移した。`cli_config.declared_format()`
  が、TOMLとして解析できる文書のトップレベル `format` が
  ちょうど `"text"`／`"json"` の場合にだけその値を返し、
  それ以外（TOML構文エラー・重複キー、読込不可・非UTF-8、
  TOMLパーサ不在、`format` 欠落・ネスト・非文字列・列挙外・
  空白付き、コメントや文字列中の見せかけ）は `None` で
  何も形作らない。構文として読めないファイルの宣言を
  正規表現等で推測することはしない。
- 信頼するのはエラー報告の**形だけ**である。他の設定値は
  全体が検証を通るまで一切適用されず、不正な設定の
  `output`／`check` 等が効くことはない（新規テストで固定）。
  新規フィールド・新規診断コードなし、終了コード契約
  （0成功/警告、1診断、2使用法・IO・設定、3内部エラー）不変。
- 適用は2経路で同一にした:
  - argparse段（`_Parser.error()` → `_parse_error_shape()`）:
    明示 `--config`・探索（cwd上方→ソースディレクトリ上方）
    のいずれでも、宣言が `"json"` なら従来のJSON要約を
    stdoutへ出してexit 2、`config`欄は読んだファイルの
    絶対パス。
  - 設定読込段（`main()` の `ConfigError`）: CLI `--format`
    未指定で宣言が `"json"` なら、設定エラー自体を同じ
    JSON要約で出す。あわせて、設定がエラーの主題である
    以上、要約の `config`欄には読込失敗時もそのファイルの
    絶対パスを入れる（CLI `--format json` で形作る場合も
    同じ。argparse段でCLIだけが形作る場合は従来どおり
    `config: null`）。
- 優先順位は従来どおり CLI ＞ 設定 ＞ 既定text。
  CLI `--format text`／不正値／値欠落、`--no-config`、
  明示設定の不存在・空値ではテキストのまま。
  `--help`／`--version` はエラーではないため、不正な
  探索設定があってもテキスト・exit 0のまま（設定を読まない）。

## 検証

- 新規 `test_compiler124_residual_c.py` 45/45 PASS。
  宣言JSON化17形（意味検証失敗6種×読込/解析の両経路、
  探索設定の読込・解析・source欠落、省略形 `--con`、
  不正値の非適用）、テキスト維持18形（宣言が疑わしい
  9種×両経路）、優先順位5形（CLI text両経路・CLI不正値・
  `--no-config`、CLI json＋構文エラー設定の読込JSON化と
  解析段 `config: null` 維持）、help/version、正常入力を含む。
- 正常入力バイト不変: `examples/hello.tsharp` の出力TTFは
  是正前後ともSHA-256
  `9d2643200f39f2b7356ff70b84173395e4befa2e69bff87dfb8edf9a2f4a2004`
  （968バイト）で一致（有効な設定json経由の出力も同一）。
  テキスト維持ケースのstderrも是正前後でバイト同一を実測
  （構文エラー設定＋未知フラグ772バイト・SHA-256先頭
  `277901ff452f0904`）。
- 関連回帰6スイート全exit 0: `test_cli.py` 60/60、
  `test_outline_cli.py` 38/38、
  `test_compiler122_residual_c.py` 25/25、
  `modify/test_compiler116_residual_a.py` 53/53（実行のみ、
  `modify/` は未編集）、`test_compiler60_beta.py` 43/43、
  `test_compiler61_license.py` 23/23。
- 旧期待追随が1件必要（統合担当）:
  `test_compiler123_residual_c.py` の
  「invalid config (unknown key) stays text」は本是正の
  対象そのもので、現在はJSONを出すため同スイートは
  42/43（この1件のみFAIL）。期待緩和ではなく、残FAILとして
  記録されていた挙動の是正に伴う追随である。同スイートの
  構文エラー・列挙値不正のテキスト維持はそのまま通る。
  本系統の編集範囲外のためここでは変更していない。

## 残FAIL

- TOML構文エラー（重複キー含む）・読込不可など、宣言自体が
  確定しない設定の中の `format = "json"` は解析エラー・
  設定エラーとも形作らない（上記の境界。推測で形作るかは
  別の裁定が要る）。
- 生成側post名の正規化形そのもの（`glyph(" ")` のpost名が
  `' '` で `uni0020` でない等、kit側）。
- その他compiler123報告の残FAIL（UNINTEGRATED 3件、
  serif系TH067等）は不変。
