# compiler126 残FAIL修正 系統C（CLI/Modify未捕捉例外系）

compiler125残FAIL「Modify経路の巨大 `gid` の文面生成・
JSON要約変換の未捕捉例外」を是正した。16進・8進・2進で
書かれた `[[modify.glyphs]]` の巨大 `gid` は解析できるが
Pythonの整数文字列変換上限を超えるため、Modifyの範囲外
`TH071` の文面生成（`gid={gid!r}`）が診断成立前に
`ValueError` となり、テキストでは内部エラーexit 3、
JSONでは要約 `config_glyphs` の整数変換でも同じ例外が
未捕捉トレースバック＋exit 1となっていた。CLI層で
既存診断・要約へ寄せ、通常の範囲外 `gid` と同じ
`TH071` exit 1とした。設定層で上限を課す形は採らず、
standaloneでの不活性な既存受理と診断クラス・診断優先順を
維持した。
GA・凍結・完了宣言ではない。仕様変更なし、push・ZIP・
統合報告更新・統合回帰なし。serif系TH067の緩和なし。
編集はCLI系ファイル（ルート直下 `truesharp.py`）と
新規テスト・本報告のみ。新規診断コード・新規JSON
フィールドなし。

## 実測再現（是正前）

入力フォントはDejaVuSans、ソースは `examples/hint-H.tsharp`。

```text
$ cat c.toml
[[modify.glyphs]]
gid = 0xffff...5000桁...
$ python3 truesharp.py hint.tsharp --config c.toml \
    --input-font DejaVuSans.ttf -o out.ttf
exit 3、internal error: ValueError: Exceeds the limit
(4300 digits) for integer string conversion
（name／unicode併記、2件目が巨大gid、--list-references
 でも同型。--verbose ではトレースバック）

$ python3 truesharp.py hint.tsharp --config c.toml \
    --input-font DejaVuSans.ttf --format json -o out.ttf
exit 1、未捕捉トレースバック
（modify側 resolve_glyph の文面生成 ValueError を
 内部エラーとして報告する段で、JSON要約 config_glyphs
 の json.dumps が同じ ValueError で落ちる二重形。
 format = "json" 宣言・--check でも同型）

$ cat c.toml        # 先行診断がある場合もJSON要約で落ちる
format = "json"
[[modify.glyphs]]
gid = 0xffff...5000桁...
$ python3 truesharp.py hint.tsharp --config c.toml \
    --input-font corrupt.ttf -o out.ttf
exit 1、未捕捉トレースバック（本来は TH070。
 ソース診断 TH057 が先行する場合も同型）

$ python3 truesharp.py hello.tsharp --config c.toml --check
exit 0（standaloneでは不活性で受理。compiler125で固定）
$ cat c2.toml       # 通常の範囲外は既存どおり
[[modify.glyphs]]
gid = 99999
exit 1、TH071 gid=99999 が範囲外（JSONでも config_glyphs
に整数 99999 がそのまま入る）
```

近傍実測では、巨大 `selector_band` のModify受理、
入力フォント欠落の使用法エラーexit 2（JSON含む）、
破損入力フォントの `TH070` とソース診断が通常の範囲外
`gid` より先行すること、変換上限未満の巨大 `gid`
（16進3000桁・12000ビット）は10進全文の `TH071` 文面と
整数の要約echoで正常に報告されることを確認した。

## 是正

- `truesharp.py` のみ。変換不能な整数（`str()` が変換上限で
  失敗するもの）を判定する `_huge_int_placeholder()` を
  追加し、compiler125の設定エラー文面と同じ
  `<int with N bits>` プレースホルダへ落とす。通常の整数は
  従来どおりそのまま描画される。
- JSON要約の `config_glyphs` echoは、変換不能な `gid` だけを
  プレースホルダ文字列に置き換えてから要約へ入れる
  （`_summary_config_glyphs()`）。Modifyへ渡す対象リスト
  自体は変更せず、通常エントリのechoはバイト同一である。
  これにより先行診断（`TH070`・ソース診断等）のJSON報告も
  要約変換で置き換わらなくなった。
- Modify実行が整数文字列変換の `ValueError` で落ち、
  設定対象に変換不能な `gid` がある場合は、通常の範囲外
  `gid` と同じ形（テキスト文面・説明・修正提案・具体策、
  JSON診断エントリ）で既存 `TH071`
  `gid=<int with N bits> が範囲外` exit 1として報告する。
  報告段で写像するため、コンパイル前に `gid` を先回り
  検査する形と違い、破損入力フォントの `TH070`・ソース
  診断・先行する対象エントリの診断という優先順は通常の
  範囲外 `gid` と同一に保たれる。変換不能な `gid` が複数
  ある場合はModifyが到達した最初のもの（先行エントリは
  解決済みか自前のTH診断で止まっている）が文面になる。
- 設定層（`cli_config.py`）には上限を課していない。
  standaloneの既存受理、Modifyの `TH071` 診断クラス、
  巨大 `selector_band` のModify受理は不変である。
  `--verbose` でも内部エラー扱いにはならずトレース
  バックは出ない（診断exit 1）。

## 検証

- 新規 `test_compiler126_residual_c.py` 22/22 PASS。
  巨大16進 `gid` のテキスト／CLI json／宣言json／
  `--check`／`--list-references`／`--verbose`、
  2進・8進形、name／unicode併記、2件目が巨大 `gid`、
  先行する通常範囲外 `gid` の優先、破損入力 `TH070`・
  ソース診断 `TH057` の優先（いずれもJSON要約含む）、
  入力フォント欠落exit 2、設定内 `[modify] input` 経由、
  standalone受理維持、変換上限未満の巨大 `gid` の
  全文文面・整数echo不変、通常 `gid = 99999` の形不変、
  巨大 `selector_band` 受理維持、通常Modify成功の要約
  echo、正常入力バイト不変を含む。
- 正常入力バイト不変: `examples/hello.tsharp` の出力TTFは
  是正前後ともSHA-256
  `9d2643200f39f2b7356ff70b84173395e4befa2e69bff87dfb8edf9a2f4a2004`
  （968バイト）で一致。通常の範囲外 `gid` の文面・
  JSON要約も是正前と同一をテストで固定した。
  旧期待追随なし（是正対象の旧期待は無かった）。
- 関連回帰6スイート全exit 0: `test_cli.py` 60/60、
  `test_outline_cli.py` 38/38、
  `test_compiler122_residual_c.py` 25/25、
  `test_compiler123_residual_c.py` 43/43、
  `test_compiler124_residual_c.py` 45/45、
  `test_compiler125_residual_c.py` 49/49。

## 残FAIL

- Modify直接API（CLI経由でない `resolve_glyph`・
  `glyph_point_count` 等へ巨大 `gid` を直接渡す形）は、
  modify側の文面生成で同じ `ValueError` になる形が残る。
  本系統の編集範囲（CLI系ファイル）の外であり、CLIの
  終了コード契約としては是正済みだが、直接APIの診断化は
  modify系統の裁定・作業が要る。
- 生成側post名の正規化形そのもの（`glyph(" ")` のpost名が
  `' '` で `uni0020` でない等、kit側生成経路）は
  compiler123〜125の判定どおり未解消。正常入力の生成
  バイト変更を伴うため本系統では触れていない。
- 宣言自体が確定しない設定の中の `format = "json"` を
  推測で形作る境界はcompiler122〜125のまま未解消
  （別の裁定が要る）。
- その他compiler125報告の残FAIL（UNINTEGRATED 3件、
  serif系TH067等）は不変。
