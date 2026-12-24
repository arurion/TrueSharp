# compiler125 残FAIL修正 系統C（CLI/生成側）

設定ファイルの内容・CLIパス・輪郭JSONの内容で決まる例外が、
終了コード契約（2 使用法・I/O・設定、3 内部エラーは
`--verbose` 時のみトレースバック）の外へ未捕捉トレース
バック＋exit 1（輪郭JSONは内部エラーexit 3）として漏れて
いた不整合を是正した。生成側post名の正規化形そのものと、
宣言自体が確定しない設定中の `format` を推測で形作る
境界は、裁定・正常入力バイト変更を伴うため残FAILとして
明示し、無理に決めていない。
GA・凍結・完了宣言ではない。仕様変更なし、push・ZIP・
統合報告更新・統合回帰なし。serif系TH067の緩和なし。
編集はCLI系ファイル（ルート直下 `cli_config.py`・
`truesharp.py`・`outline_input.py`）と新規テスト・
本報告のみ。新規診断コード・新規JSONフィールドなし。

## 実測再現（是正前）

いずれも設定・パス・輪郭入力の内容だけで決まる形である。

```text
$ printf 'format = "json"\n\xff\xfe\n' > c.toml
$ python3 truesharp.py a.tsharp --config c.toml
exit 1、UnicodeDecodeError トレースバック
（--format json でも同じ。解析エラー --bogus は
 従来どおりusageテキストexit 2）

$ cat c.toml        # 深いネスト／巨大10進整数でも同型
format = "json"
x = [[[[...500段...]]]]
$ python3 truesharp.py a.tsharp --config c.toml
exit 1、RecursionError トレースバック
（x = 999...5000桁... は ValueError トレースバック）

$ cat c.toml        # TOMLとしては解析できる意味検証失敗
format = "json"
output = "a\u0000b.ttf"        # 存在しない ~user／
                               # シンボリックリンクループでも同型
$ python3 truesharp.py a.tsharp --config c.toml
exit 1、ValueError: embedded null byte トレースバック
（compiler124の境界では宣言JSONで形作られるはずの
 設定エラー自体が報告できていなかった）

$ cat c.toml        # 巨大16進整数は解析できるが
output = 0xffff...5000桁...
$ python3 truesharp.py a.tsharp --config c.toml
exit 1、型エラーの文面生成 repr() が整数文字列変換上限で
ValueError トレースバック（quiet／unicode／components／
modify節／リスト内包でも同型）

$ ln -s loop loop
$ python3 truesharp.py a.tsharp --no-config -o loop/x.ttf
exit 1、RuntimeError: Symlink loop トレースバック
（--input-font loop/...、ソース loop/a.tsharp の
 設定探索でも同型。--check では -o を無視してexit 0、
 --no-config のソース読込はexit 2だった）

$ cat o.json        # 輪郭JSONの巨大整数
{"unitsPerEm": 999...5000桁..., "glyphs": {}}
$ python3 truesharp.py a.tsharp --outline-json o.json --check
exit 3、internal error: ValueError（TH070でない）
```

## 是正

- `cli_config.load()`: `tomllib` が包まずに漏らす
  `UnicodeDecodeError`（非UTF-8）・`RecursionError`
  （深いネスト）・`ValueError`（整数文字列変換上限等）を
  既存の `ConfigError` へ写像した。設定パス値の解決
  （埋め込みNUL・存在しない `~user`・シンボリックリンク
  ループ、相対・絶対の両形）と設定ファイル自体の
  パス解決の失敗も、キー名付きの `ConfigError` とした。
  絶対パス値の綴りは従来どおり保持し、解決可能性だけを
  確かめる。型・列挙エラーの文面は通常値では従来の
  `repr` のままバイト同一で、`repr` 自体が失敗する値
  （巨大16進整数等）だけ `<int with N bits>` 等の
  プレースホルダへ落とす。
- `truesharp.py`: 出力先／入力フォント／ソース／輪郭入力の
  同一パス比較で `resolve()` が失敗する形（リンク
  ループ等）を使用法エラーexit 2とした（`--check` は
  従来どおり `-o` を無視）。設定探索の開始点が解決
  できない形（削除済みcwd・ソースパスのリンクループ）は
  その側だけ探索なしとし、他方（cwd／ソース側）の探索と
  後段のソース読込エラー報告を従来どおり行う。
  JSON要約の `config` 欄のパス解決失敗で報告自体を
  置き換えないようにした。
- `outline_input.load_outline_json()`: `json.loads` の
  `ValueError`（巨大整数）・`RecursionError` を既存の
  輪郭入力診断 `TH070` へ写像した（非UTF-8・構文エラー
  の既存 `TH070` と同クラス）。
- 形作りの境界はcompiler122〜124のまま変えていない。
  文書として解析できない設定（非UTF-8・深いネスト・
  巨大10進整数・構文エラー）は宣言が確定しないため
  何も形作らず、読込エラーはテキストexit 2、解析エラーも
  usageテキストexit 2である（CLI `--format json` は
  読込エラーを従来どおりJSONで形作り、`config` 欄に
  そのファイルの絶対パスが入る）。TOMLとして解析でき
  `format = "json"` を宣言する設定の意味検証失敗
  （NUL入りパス・巨大16進整数の型不正等）は、読込・
  解析の両経路とも同じJSON要約で形作られる。
  `--help`／`--version` は不正な探索設定があっても
  テキスト・exit 0のままである。

## 検証

- 新規 `test_compiler125_residual_c.py` 49/49 PASS。
  解析不能設定4形×（読込テキスト・CLI json・解析
  テキスト）、探索設定の非UTF-8とhelp、宣言JSONの
  意味検証失敗4形×両経路、テキスト維持の意味検証
  失敗9形、巨大整数の既存受理2形（standaloneで不活性な
  `selector_band`／`gid`）、CLIパス解決7形（出力・
  入力のリンクループ、JSON形、`--check` 無視、ソース
  ループの探索／`--no-config` 一致、削除済みcwd）、
  輪郭JSON 3形（巨大整数2種・深いネスト、いずれも
  `TH070` exit 1）、同一パス保護・通常文面の不変、
  正常入力、`glyph(" ")` 受理を含む。
- 正常入力バイト不変: `examples/hello.tsharp` の出力TTFは
  是正前後ともSHA-256
  `9d2643200f39f2b7356ff70b84173395e4befa2e69bff87dfb8edf9a2f4a2004`
  （968バイト）で一致。通常の未知キー・型不正の設定
  エラー文面も是正前とバイト同一をテストで固定した。
  旧期待追随なし（是正対象の旧期待は無かった）。
- 関連回帰7スイート全exit 0: `test_cli.py` 60/60、
  `test_outline_cli.py` 38/38（輪郭修正後に再実行して
  同結果）、`test_compiler122_residual_c.py` 25/25、
  `test_compiler123_residual_c.py` 43/43、
  `test_compiler124_residual_c.py` 45/45、
  `test_compiler60_beta.py` 43/43、
  `test_compiler61_license.py` 23/23。
  `modify/test_compiler116_residual_a.py`（実行のみ）は
  並行作業の負荷下で100秒で未完のため本弾では数えない
  （出力先ディレクトリ拒否exit 2と通常 `--check` は
  単体で確認済み。統合回帰で確認が要る）。

## 残FAIL

- 生成側post名の正規化形そのもの（`glyph(" ")` のpost名が
  `' '` で `uni0020` でない、`"あい"` が `_3042_3044` 等、
  kit側生成経路）。仕様形へ寄せると衝突しない正常入力の
  生成バイトが変わるため、本系統では触れていない。
  `glyph(" ")` の受理・U+0020結合は仕様どおりで、
  CLI層で弾く・出力を書き換えることはしない
  （compiler123の判定を維持）。
- 宣言自体が確定しない設定（TOML構文エラー・重複キー・
  非UTF-8・深いネスト・読込不可等）の中の
  `format = "json"` は、解析エラー・設定エラーとも
  形作らない（上記の境界。推測で形作るかは別の裁定が
  要る）。本弾ではその設定エラー自体が契約どおり
  exit 2で報告されることだけを是正した。
- Modify経路の巨大 `gid`（例: `[[modify.glyphs]]` の
  巨大16進 `gid`）は、standaloneでは不活性で受理される
  一方、Modifyでは範囲外 `TH071` の文面生成（modify側）と
  JSON要約 `config_glyphs` の整数変換で未捕捉例外に
  なる形が残る。設定層で一律に上限を課すとstandaloneの
  既存受理と `TH071` の診断クラスが変わるため、本弾では
  決めず残FAILとして明示する。
- その他compiler124報告の残FAIL（UNINTEGRATED 3件、
  serif系TH067等）は不変。
