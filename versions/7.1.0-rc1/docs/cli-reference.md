# TrueSharp CLI リファレンス

TrueSharp 7.1.0（正式版、2026-12-30宣言）。対応範囲内で既知 FAIL はなく、範囲外は診断で安全に止まります。主張は証拠の範囲内です。その参照コンパイラ CLI の全オプション・
設定ファイル・出力形式・終了コードです。入門は
[`tutorial.md`](tutorial.md)、詰まりどころとよくあるエラーへの
対処は [`faq.md`](faq.md)、
言語仕様は
[`../spec/truesharp-spec-7.1.0.md`](../spec/truesharp-spec-7.1.0.md)、
制限と残 FAIL は [`../STATUS.md`](../STATUS.md) を参照してください。
`--help` の表示も同じ内容の要約です。対応範囲は現行の単一 `glyf`／CLI／Standalone UPEM 2048 に限定し、新機能は追加しません。
CLI 正式名と値分類・終了コード・診断コードIDの意味は
診断契約面として凍結し、文言・位置の細部・CLI略記は凍結外です
（[`compatibility.md`](compatibility.md)）。完成後の保守はベストエフォートであり、不具合修正中心です。次期版の約束はありません。

## 書式

```text
truesharp [オプション] <source>
python3 truesharp.py [オプション] <source>   # 作業場から直接実行
```

- `<source>` は TrueSharp ソースファイルです。拡張子は
  `.tsharp`（長形）と `.trs`（短形）の両方が使え、同一言語・
  同一形式です。`-` で標準入力から読みます（その場合は
  `-o` が必須です。ただし `--check`／`--list-references` では
  不要です）。
- ソースは UTF-8 です（単一の UTF-8 BOM は許容され、
  無視されます。設定ファイル `truesharp.toml` と輪郭 JSON
  も同様です。二重 BOM はエラーです）。
  UTF-8 でない場合は終了コード 2 です。
- 出力は TrueType フォント（`.ttf`）です。拡張子自体は
  検査されませんが、出力名が `.otf`／`.woff`／`.woff2`／
  `.ttc`／`.otc` で終わる場合は、TrueType（`glyf`）バイトを
  書く旨の警告が出ます（CFF 輪郭の OpenType、WOFF
  コンテナ、コレクションのいずれにもなりません。終了
  コードは 0 のまま、JSON では `output_warning` と
  `warnings` に入ります。`--check`／`--list-references` は
  書かないので警告も出ません）。`-o -` も標準出力ではなく
  カレントディレクトリの `-` という名前のファイルに書き、
  同様に警告が出ます（意図した場合は `./-` と書けば警告は
  出ません）。単一ダッシュの `-output` は `--output` の
  省略形ではなく、`-o` に値 `utput` が付いた形として
  解釈され、`utput` という名前のファイルに書いて同様に
  警告が出ます（終了コードは 0 のまま、JSON では
  `output_warning` と `warnings`。明示した `-o utput` と、
  書かない `--check` では警告は出ません）。出力先を
  指定する場合は `--output <パス>`（または `-o <パス>`）と
  書いてください。
- 空ソース・コメントのみ・`prep` のみのソースは成功します
  が、`glyph(...)` 宣言が無い旨の警告が出ます（JSON では
  `warnings`。対象を `[[modify.glyphs]]` のみで指定する
  Modify 実行では出ません）。

## プロファイルの決まり方

| 条件 | プロファイル |
|---|---|
| `--input-font` あり（設定の `modify.input` を含む） | Modify |
| `--input-font` なし | Standalone |
| `--profile standalone`／`--profile modify` | 明示指定（矛盾は終了コード 2） |

`--profile` の既定は `auto` です。Standalone に
`--input-font` を渡す、Modify に入力フォントが無い、といった
矛盾は使用法エラー（終了コード 2）です。

入力フォント・ソース・輪郭入力・設定ファイルは
上書きしません。出力先がそれらと同じパスだと使用法
エラーになります。出力書き込みは一時ファイル経由で
置き換えます。`-o` 省略時の出力先は
カレントディレクトリではなく**ソースと同じディレクトリ**の
`<ソース名>.ttf` で、既存の出力ファイルは確認なしに
上書きされます。

## オプション一覧

真偽値フラグは否定形（`--no-check` 等）を持ち、設定ファイルの
`true` を CLI で上書きできます。

| オプション | 値・既定 | 説明 |
|---|---|---|
| `-h`, `--help` | — | ヘルプを表示して終了 |
| `--version` | — | 版を表示して終了 |
| `-o`, `--output` | パス。既定はソースと同じディレクトリの `<ソース名>.ttf` | 出力先。既存ファイルは上書き。標準入力時は必須（`--check` 等を除く） |
| `--config` | パス | 設定ファイルを明示指定 |
| `--no-config` | 真偽 | 設定ファイルを読まない。`--config` と併用不可 |
| `--profile` | `auto`（既定）／`standalone`／`modify` | プロファイルの明示 |
| `--input-font` | パス | Modify: 既存 TrueType フォント |
| `--outline-json` | パス | Standalone: 輪郭 JSON（仕様 1.1.2、`unitsPerEm` 2048 固定） |
| `--outline-font` | パス | Standalone: UPEM 2048 フォントから宣言グリフの輪郭だけ借用 |
| `--mode` | `keep-append`（既定）／`replace` | Modify: 既存命令を保持して追加／置換 |
| `--allow-checksum-mismatch`／`--no-...` | 真偽。既定 false | Modify: テーブルチェックサム不一致でも続行（構造破損は依然失敗） |
| `--selector-band` | 非負整数 funits、または `none` | Modify: Baseline／CapHeight 帯域半幅。既定は UPEM 比例。`none` は設定値を既定へ戻す |
| `--stab-host-time` | `forbid`（既定）／`relocate` | Modify: Storage[0]／stab の host-time 共存の扱い |
| `--auto-remove-referencing-glyphs`／`--no-...` | 真偽。既定 false | Modify replace: 参照グリフの既存命令の自動除去を明示オプトイン |
| `--list-references` | 真偽 | Modify: 出力を書かず孤立参照を全件列挙 |
| `--check`／`--no-check` | 真偽。既定 false | 生成まで行い、出力ファイルを書かない |
| `--format` | `text`（既定）／`json` | 診断・サマリの形式 |
| `-q`, `--quiet`／`--no-quiet` | 真偽。既定 false | 成功サマリを抑止（診断は表示） |
| `--verbose`／`--no-verbose` | 真偽。既定 false | 内部エラー時にトレースバック表示 |

### 空値と略記（compiler178 で規範化）

- パス系オプション（`--output`／`-o`、`--config`、
  `--input-font`、`--outline-json`、`--outline-font`）の
  空値は「CLI層では未指定」として受理します。設定ファイルの
  値を取り消すものではなく、CLI上書きだけを取り消して
  設定値（無ければ既定）へ戻ります。スクリプトの変数展開で
  空値が渡る形もこの意味です。
- 列挙・真偽・数値系オプション（`--format`、`--profile`、
  `--mode`、`--selector-band`、`--stab-host-time`、
  `--check` 等の真偽フラグ）の空値は使用法エラー
  （終了コード2）です。有効値と併記しても、順序によらず
  拒否されます。`--selector-band` の設定リセットは空値では
  なく `none` です。
- 空白のみの値は空値ではありません。字面どおりのパスとして
  扱います（`--output ' '` は空白1文字の名前のファイルへ
  書き、`--input-font ' '` はその名前のファイルを探して
  終了コード2になります）。
- オプション名の前方一致略記（`--outp` 等）は現行受理
  しますが、契約は正式名だけです。将来のオプション追加で
  略記が曖昧化した場合は使用法エラー（終了コード2）に
  なり得ます。スクリプトでは正式名を使ってください。

### Standalone 専用: `--outline-json`／`--outline-font`

- どちらも省略すると、グリフ輪郭は参照モデルの
  プレースホルダになります（描画された字形ではありません）。
- `--outline-json` は仕様 1.1.2 の正規 JSON です。
  `unitsPerEm` は 2048 固定、未知フィールドは `TH070`、
  宣言グリフの輪郭項目欠落は `TH071`、重複・不一致は
  `TH072` です。空白グリフは `"contours": []` と明示します。
  単一の UTF-8 BOM は許容されます。宣言に無い余分な項目は
  仕様どおり無視されますが、タイプミスに気づけるよう
  JSON サマリの `outline.ignored_glyphs` とテキスト成功
  サマリの `note:` 行に名前が出ます。宣言済み単純グリフで
  輪郭項目が無いものは `outline.missing_glyphs` と
  テキストのエラー注記に全件出ます（どちらも空なら
  フィールド自体が出ません）。余分な項目と欠落項目に
  大文字小文字・区切りだけの違いや綴りの近い組が
  唯一の最良一致としてある場合は、読み替え提案が
  テキストの `note: possible rename(s):` 行と JSON の
  `outline.glyph_name_suggestions` に出ます（提案のみで
  自動では読み替えません。提案が無ければフィールド自体が
  出ません）。
- `--outline-font` は UPEM 2048 の既存 TrueType フォントから
  宣言グリフの輪郭のみを借ります。メトリクス・カーニングは
  借りません。UPEM が違うフォントは換算せず `TH070` です。
- 両者の併用、Modify との組み合わせは使用法エラーです。

### Modify 専用: モードと参照

- `--mode keep-append`（既定）: 既存命令を保持して追加します。
- `--mode replace`: 置換します。ただし保持される既存命令が
  置換対象（fpgm／cvt、割当が戻る Storage）を参照しないことを
  静的走査で証明できた範囲だけ受理し、証明できない場合は
  `TH073` で拒否します。prep 初期化副作用への依存は証明範囲外
  です。コンポーネント別モードは設定ファイルでのみ指定
  できます（後述）。
- `--list-references`: 出力ファイルを書かず、replace で
  孤立する保持コードを全件列挙し、設定へ貼れる
  `[[modify.glyphs]]` 対象リストも出します。テキストでは
  列挙の前に件数の要約行（参照グリフ／保持 prep・fpgm の
  内訳、除去可／不可、カテゴリ別件数、貼り付けリストの
  件数、総行数）が出るので、実フォントで数千件・1万行超に
  なる規模を先に知ることができます。参照が残れば
  終了コード 1、無ければ 0 です。Modify 専用で、この指定時は
  自動除去は行われません（列挙が目的のため）。
- `--auto-remove-referencing-glyphs`: 明示した場合に限り、
  原因が全て glyph 命令 replace の参照グリフであるときに
  それらを空操作対象として自動除去し、除去 gid を報告します
  （テキストでは件数の注記、JSON では `auto_removed_gids`）。
  保持 prep／fpgm の参照は解消できず、その場合は部分除去せず
  `TH073` です。参照命令自体の書き換えは行いません
  （未実装）。到達不能な参照も対象になる保守的な判定です。
  glyph 命令が replace でない実行や `--list-references`
  と併せて CLI で指定した場合は除去されず、効いていない
  旨の警告が出ます（終了コード・生成バイトは不変）。
- `--selector-band`: Baseline／CapHeight の帯域半幅
  （funits）です。既定は UPEM 比例
  （`max(1, floor(UPEM/100 + 0.5))`。UPEM 2048 で 20）。
  負数は使用法エラーです。Modify 専用で、Standalone の
  帯域半幅は 20 funits 固定です（Standalone 実行へ CLI で
  指定すると、効いていない旨の警告が出ます）。帯域内に水平候補辺が
  無くて `TH004` になる場合は、診断に帯域
  （中心・半幅・中心の由来）と最も近い水平候補辺の平均Y・
  グリフのY範囲が実測として付きます（テキストの `実測:`
  行、JSON の `diagnostics[].selector_band`）。
- `--stab-host-time forbid`（既定）は Storage[0]／stab の
  host-time 共存を拒否し、`relocate` は移設して共存させます。
- `--allow-checksum-mismatch` は、チェックサム不一致のみで
  構造が読める入力の続行を許可します。出力チェックサムは
  再計算されます。構造として読めない入力は依然 `TH070` です。

Modify の対応入力は、`glyf`／`loca` と必須テーブルを持つ
単体 TrueType フォント（UPEM 16〜16384）です。CFF／CFF2、
TTC、WOFF／WOFF2、可変フォント（`fvar` の有無によらず
バリエーションテーブルを持つものを含む）は `TH070` で
止まります。カラー／SVG グリフへの幾何操作、複合グリフへの
幾何操作（`TH032`）、輪郭編集、グリフ追加・削除・並べ替えは
未対応です。

### `--check`

検証のみで出力ファイルを書きません。Standalone は合成まで、
Modify は一時ファイルへの実生成まで行って捨てるので、
通常実行より弱い検査ではありません。成功時は
`ok: <ソース> (<プロファイル>, check only, N bytes would be written)`
と表示します。

## 設定ファイル `truesharp.toml`

### 探索と優先順位

- `--config PATH` があればそれを使います（無ければ終了
  コード 2）。`--no-config` なら読みません。両者の併用は
  使用法エラーです。
- どちらも無い場合は、カレントディレクトリから上方へ、
  次にソースのディレクトリから上方へ `truesharp.toml` を
  探索し、最初に見つかったものを使います。標準入力の場合は
  カレントディレクトリ側のみです。
- 優先順位は **CLI 引数 ＞ 設定ファイル ＞ 既定値** です。
  真偽値は `--no-...` で、帯域は `--selector-band none` で
  設定値を上書き／既定へ戻せます。
- 設定内の相対パスは、設定ファイルのディレクトリ基準で
  解決されます。
- 読み取りは標準 `tomllib`（Python 3.11+）または `tomli`
  バックポート（3.10 向けに条件付き依存として宣言）です。
  どちらも無い環境で設定ファイルがある場合は終了コード 2 で
  明示します（設定なし・`--no-config` なら動きます）。
  3.10.22 実機の `tomli` 経路は実測済みです
  （`reports/compiler60-beta.md`）。
- 未知キー・型不正・列挙値不正は、キー名と候補（did-you-mean
  含む）付きで終了コード 2 です。黙って無視されません。
  構文ミス（引用符なし・`True`/`yes` 等の真偽値表記・裸の
  パス・文の後のゴミ・ヘッダの閉じ不足等）や意味側の取り
  違え（`selector_band = "none"` は CLI 専用表記、`name = 65`
  は `unicode = 65` 等）にも具体ヒントが付きます。非文字列・
  空の列挙値、空のパス、日時をパスに書いた形、真偽値の
  数値・文字列表記（`1.0`・`"1"`・`2`）、引用符付き整数表記
  （`"20px"`・`"0x14"`・`"20.0"`・`"2_0"`）、負の
  `selector_band`／`gid`（負の表記を候補として提案し直す
  ことはしません）、`uni0041`／`&#x41;`／グリフ名で書いた
  コードポイント、`[[modify.glyphs]]` の非テーブル要素、
  空白入り・裸のキー、設定と同行したテーブルヘッダ、
  `check = tru`／`truee`、裸の列挙値のタイプミス
  （`profile = standalon`）、閉じていない文字列・配列、
  空のテーブルヘッダ、先行ゼロ付き整数等も、直し方を
  名指しします（判別できない形は通常の文面のままです）。
  輪郭 JSON 側も `TRUE`/`yes`・`;`/`=` 区切り・TOML の
  誤投入に加え、どの階層でもスカラー／`null` が来た場合の
  期待する形、添字をキーにした輪郭、`null` の輪郭・頂点、
  `unitsPerEm` の `"2,048"`／`true`、単位・16進接頭辞付き
  文字列座標、`onCurve` の `"1"`／`1.0`、重複キー、不正な
  文字列エスケープ、ZIP／XML／TrueSharp ソースの誤投入、
  裸の `true` ファイル（フォントバイナリと誤認しません）に
  ヒントが付きます。輪郭フォント側も ZIP／XML／テキスト
  ファイルを名指しします（診断コードは `TH070`／`TH072` の
  まま）。受理範囲・終了コードは変わりません。
- 真偽フラグへの値付け（`--check=false` 等）・2つ目の
  ソース・`--` の後のオプション・`--selector-band` の
  小数／16進／単位付き等の値にも、書いた形に合わせた
  案内が付きます（使用法エラー、終了コード 2 のまま）。
- 単一の UTF-8 BOM（Windows エディタ等）は許容されます。
- 明示した Standalone（`--profile standalone` または設定の
  `profile = "standalone"`）の下では `[modify]` 設定は効かず、
  効いていないキーを名指しする警告が出ます（テキストは
  標準エラー、JSON は `warnings`。終了コード・生成バイトは
  不変）。`auto` のまま `[modify]` だけがある場合は警告は
  出ません（Modify 実行と共用する設定のためです）。一方、
  Modify 専用オプション（`--mode`／`--selector-band`／
  `--stab-host-time`／`--allow-checksum-mismatch`／
  `--auto-remove-referencing-glyphs`、`--no-...` 形と
  `--selector-band none` を含む）を CLI で指定して
  Standalone になった場合は、明示・`auto` を問わず
  警告が出ます（設定由来の値は対象外です）。

雛形は
[`../examples/truesharp.toml.example`](../examples/truesharp.toml.example)
にあります。

### トップレベル項目

| キー | 型・値 | 対応する CLI |
|---|---|---|
| `profile` | `"auto"`／`"standalone"`／`"modify"` | `--profile` |
| `output` | 文字列（パス） | `-o`。Modify では `modify.output` が優先 |
| `outline_json` | 文字列（パス） | `--outline-json` |
| `outline_font` | 文字列（パス） | `--outline-font` |
| `format` | `"text"`／`"json"` | `--format` |
| `check` | 真偽値 | `--check` |
| `quiet` | 真偽値 | `--quiet` |
| `verbose` | 真偽値 | `--verbose` |

設定ファイルの `format` がエラー報告の形を決めるのは、
宣言自体が一意に確定する場合だけです。すなわち TOML
として解析できる文書のトップレベル `format` がちょうど
`"text"`／`"json"` の場合に限ります（他の意味検証が
失敗していても、その宣言で形だけを決め、他の設定値は
適用しません）。重複キー等の TOML 構文エラー、読込不可、
非 UTF-8、`format` の欠落・ネスト・非文字列・列挙外・
空白付きなど、宣言が確定しない場合は推測で JSON 化
せず、テキストエラー（終了コード 2）とします。優先順位は
CLI `--format` ＞ 設定 `format` ＞ 既定 `text` です。

### `[modify]` 項目

仕様 5.7.2 の項目に、CLI 拡張を加えたものです。

| キー | 型・値 | 説明 |
|---|---|---|
| `input` | 文字列（パス） | 入力フォント。あると Modify になる |
| `output` | 文字列（パス） | 出力先。トップレベル `output` より優先 |
| `mode` | `"keep-append"`／`"replace"` | 既存命令の扱い |
| `stab_host_time` | `"forbid"`／`"relocate"` | Storage[0]／stab 共存 |
| `allow_checksum_mismatch` | 真偽値 | CLI 拡張。チェックサム不一致の許可 |
| `selector_band` | 非負整数（funits） | CLI 拡張。帯域半幅 |
| `auto_remove_referencing_glyphs` | 真偽値 | 参照グリフ自動除去のオプトイン |

### `[modify.components]`

コンポーネント別モード上書きです。省略したものは `mode` に
従います（`gasp` のみ既定 `keep`）。

| キー | 値 |
|---|---|
| `fpgm`／`prep`／`cvt`／`glyph_instr` | `"keep"`／`"replace"`／`"keep-append"` |
| `gasp` | `"keep"`／`"replace"` |

### `[[modify.glyphs]]`

対象グリフのリストです（仕様 5.7.2／5.7.3）。

```toml
[[modify.glyphs]]
unicode = 0x48
name = "H"          # 併記した場合は全指定が一致しなければならない
[[modify.glyphs]]
name = ".notdef"
# gid = 36          # gid 指定も可
```

- 各エントリは `unicode`／`name`／`gid` のいずれか以上を
  持ちます。併記した指定同士が食い違うと `TH072`、対象が
  入力フォントに無いと `TH071` です。重複は除去されます。
- リストがある場合、それが対象リストになります。ソース宣言は
  その部分集合でなければならず、外れると `TH073` です。
- 宣言の無い指定グリフは空操作対象です。`replace` では
  既存命令の明示除去、`keep-append`／`keep` では無操作に
  なります。`--list-references` が出す貼り付け用リストは
  この形です。

## 出力形式

### テキスト（既定）

- 成功: `ok: <ソース> -> <出力> (<プロファイル>, N bytes)`
  を標準出力へ1行。`--quiet` で抑止できます。輪郭入力の
  余分な項目（`ignored_glyphs`）がある場合は続けて
  `note:` 行が出ます（`--quiet` で抑止）。CLI 警告
  （出力名の拡張子、グリフ宣言なし、効いていない設定・
  オプション）は
  標準エラーへ出て、`--quiet` でも抑止されません。
- 診断: 標準エラーへ
  `ファイル:行:列: error: TH004 UndefinedSelector [geometry]`
  形式で、ソース行・キャレット・`説明:`（仕様 7.1 節の本文）・
  `修正提案:`・`具体策:`（文脈で確定できる場合）を続けます。
  Modify 側の診断は位置を持たない場合があり、その場合は
  理由文に続けて説明・提案・具体策を表示します。
  `Baseline.ShiftX` 等の軸の紛らわしい `TH002` と、
  輪郭入力なし Standalone の `space` compute／空本体の
  `TH002` には、理由を説明する `注記:` 行が付きます
  （JSON では `diagnostics[].cli_note`。診断コード自体は
  変わりません）。`7 // 2`／`x //= 2` のような床除算の
  つもりの `//` は行コメントのため行の残りがコメント化
  しますが、形が一意に判別できる場合は診断位置
  （ヘッダ・ソース行・キャレット）を無実の次行ではなく
  原因の `//` 自体へ寄せ、`注記:` 行にパーサの元の
  報告位置を残します（除算は `/`、複合代入は
  `x /= 2;`。コメント本文全体が飲み込まれたコード末尾
  そのもの（`7 // y; }`、`7 // y + 1; }` のような式右辺・
  呼び出し／添字／メンバー／括弧形を含む）や、後続コード
  の無い EOF 報告の形も寄せます。セミコロンなしでも、
  複合式・数値・複合代入で閉じ括弧で終わる末尾
  （`7 // y + 1 }`、EOF の `7 // 2 }`、`x //= 2 }`）は
  寄せます。比較・論理・ビット・シフト演算子や単項
  `!`／`~` を含む末尾、セミコロン前の閉じ括弧
  （`max(3, 7 // y); }`）、閉じ括弧が続く引数カンマ継続、
  条件式の開き括弧末尾（`if (7 // y > 1) {`）も寄せます。
  裸の識別子でセミコロンなし（`7 // y }`）や
  閉じ括弧のない裸の EOF 末尾（`7 // 2`）、散文コメント等、
  通常コメントと区別できない形は寄せず報告位置のままです。
  文字列内・ブロックコメント内の
  `//2` や継続後の無関係なエラーでは具体策は出ません）。
  位置を持たない `Baseline`／`CapHeight`
  帯域外 `TH004` でも `実測:` 行が付きます（候補が複数
  ある場合は原因を断定せず候補ごとの実測を一覧します。
  テキストは先頭10件まで）。
  `TH073` の孤立参照では、原因保持コードの全件列挙と
  貼り付け可能な対象リスト（件数が多い場合は
  `--list-references` への誘導）を含みます。
- 警告のみの場合は出力を生成し、終了コードは 0 です。
  致命的エラーは最初に確定した1件で止まり、出力は生成
  されません。

### JSON（`--format json`）

標準出力へ1オブジェクトを出します（診断もここに入ります）。
このスキーマの項目細部は診断契約面の凍結外であり、互換版で
変わり得ます（終了コードと診断コードIDの意味は凍結範囲です）。
主なフィールドは次のとおりです（条件により出ないものが
あります）。

| フィールド | 内容 |
|---|---|
| `version` | 版文字列 |
| `ok` | 成功したか |
| `diagnostics` | 診断の配列（下記） |
| `config` | 使った設定ファイルの絶対パス。無ければ `null` |
| `profile` | `standalone`／`modify` |
| `source` | ソースパス（標準入力は `<stdin>`） |
| `output` | 出力パス（`--check` 等では出ない場合あり） |
| `glyphs` | Standalone: 生成グリフ名の配列 |
| `outline` | Standalone で輪郭入力を使った場合の要約（`kind`／`path`／`glyphs`、余分な項目があれば `ignored_glyphs`、宣言グリフの項目欠落があれば `missing_glyphs`、読み替え提案があれば `glyph_name_suggestions`） |
| `output_warning` | 出力名が `.otf`／`.woff`／`.woff2`／`.ttc`／`.otc` で TrueType バイトを書いた場合、`-o -` で `-` という名前のファイルに書いた場合、または `-output`（`-o`＋値 `utput`）で `utput` という名前のファイルに書いた場合のみ |
| `warnings` | CLI 警告の配列（出力名の拡張子、グリフ宣言なし、効いていない設定・オプション。ある場合のみ） |
| `input_font`／`mode` | Modify: 入力フォントとモード |
| `glyph_gids`／`target_gids` | Modify: グリフ名→gid、対象 gid 列 |
| `components`／`config_glyphs` | 設定で指定された場合のみ |
| `helpers` | Modify: 使われた共有ヘルパ |
| `auto_removed_gids`／`auto_removed_count` | 自動除去した場合のみ |
| `references`／`reference_count`／`glyphs_snippet` | 孤立参照がある場合 |
| `glyph_reference_count`／`removable_reference_count`／`not_removable_reference_count` | 孤立参照の内訳（`--list-references` では参照なしでも 0 で出る） |
| `bytes` | 出力バイト数（`--check` では書かれるはずだった数） |
| `instruction_estimate` | 成功時。実行単位ごとの総命令数合算推定の要約（`cap`／最悪単位 `worst_unit`・`worst_known`・`worst_known_risk`・`worst_unknown`、上限超過・risk超過・上限不明の単位名と件数、`completion_guaranteed: false`）。テキスト成功要約にも1行出る。`TH238`／`TH239` 警告で終了コードは変わらない |
| `error` | 使用法エラー・内部エラーの理由 |

診断1件のフィールドは次のとおりです。

| フィールド | 内容 |
|---|---|
| `code`／`name` | 例: `TH004`／`UndefinedSelector` |
| `severity` | `error`／`warning` |
| `phase` | 診断フェーズ（位置を持つ診断等） |
| `line`／`column` | 1始まりの位置（ある場合。`//` 床除算形では原因の `//` へ寄せた位置） |
| `reported_line`／`reported_column` | 診断位置を寄せた実行でのみ出る、パーサの元の報告位置（`//` 床除算形等） |
| `message` | 説明本文（仕様 7.1 節）。無い場合は `null` |
| `hint` | 修正提案。無い場合は `null` |
| `context_hint` | 文脈依存の具体策（ある場合） |
| `detail` | Modify 側の具体的理由（ある場合） |
| `references`／`reference_count`／`target_gids`／`glyphs_snippet` | `TH073` 孤立参照の場合（内訳の `glyph_reference_count` 等も付く） |
| `selector_band` | Baseline／CapHeight 帯域外の `TH004` の場合（帯域・中心の由来・最も近い水平候補辺の平均Y・グリフY範囲。位置なしで候補が複数ある場合は `ambiguous: true`・`candidate_count`・`candidates`（候補ごとの同項目）） |
| `cli_note` | 軸の紛らわしい `TH002`（`Baseline.ShiftX` 等）と輪郭入力なし Standalone の compute のみ／空本体 `TH002` の理由説明、`//` 床除算形で診断位置を寄せた旨と元の報告位置（ある場合） |

診断コードは仕様 7.1 節の全94コード分の説明・提案を同梱し、
網羅をテストで機械確認しています。ただし全診断の発火条件の
完全性は保証範囲外です。

## 終了コード

| コード | 意味 |
|---|---|
| 0 | 成功（警告可）。`--list-references` で参照が無い場合も 0 |
| 1 | コンパイル診断（致命的 `THxxx`）／Modify プロファイルエラー。`--list-references` で参照が残る場合も 1 |
| 2 | 使用法・I/O・設定ファイルのエラー |
| 3 | 内部エラー（`--verbose` でトレースバック） |

警告のみの場合は出力が生成され、終了コードは 0 です。
`--list-references` の終了コード 1 は生成の失敗ではなく
「孤立参照が残っている」という結果です。スクリプトで
警告の有無まで判定する場合は `--format json` の
`diagnostics` の `severity` を見てください。

### 使用法エラー（終了コード 2）の典型例

ソース言語の診断（終了コード 1）とは別に、次のような
CLI 側の問題は終了コード 2 になります。理由は
`truesharp: error: ...` の1行で表示され、`--format json` では
`error` フィールドに入ります。

| 状況 | 例 |
|---|---|
| ソース・入力フォント・輪郭入力・設定ファイルが読めない | パスの誤り（同ディレクトリに近い名前があれば `did you mean ...?` 付き）、権限、UTF-8 でないソース。ディレクトリを指定した場合は「not found」ではなく `is not a file` |
| 未知のオプション／値の誤り | `--bogus`、`--mode` の列挙値違い（`keep_append` のような近い綴りは `did you mean 'keep-append'?` 付き）、`--selector-band` の負数、大文字小文字を間違えた短縮形（`-Q` → `-q` の提案付き）。値必須オプションの値欠落は値の形を、ファイル必須の場所へのディレクトリ指定はその旨を名指しします |
| プロファイルとオプションの矛盾 | `--profile standalone` と `--input-font` の併用、`--profile modify` で入力フォントなし、`--outline-json` と `--outline-font` の併用、輪郭入力と Modify の組み合わせ |
| 標準入力で出力先が無い | `-` に対して `-o` なし（`--check`／`--list-references` を除く） |
| 出力先が入力と同じパス | ソース／入力フォント／輪郭入力／設定ファイルと同一の `-o` |
| 設定ファイルの不正 | 未知キー（did-you-mean 付き）、型不正、列挙値不正、`--config` と `--no-config` の併用、指定した `--config` が無い |

意図しない動作（Standalone のはずが Modify になる、出力先が
違う等）の場合は、上方探索で拾われた `truesharp.toml` を
疑ってください。使われた設定ファイルは `--format json` の
`config` フィールドで確認でき、`--no-config` で切り分け
できます。対処の詳細は [`faq.md`](faq.md) を参照してください。

## 使用例

```sh
truesharp examples/hello.tsharp -o hello.ttf
truesharp examples/standalone-H.tsharp --outline-json examples/outline-H.json -o H.ttf
truesharp examples/standalone-H.tsharp --outline-font DejaVuSans.ttf -o H.ttf
truesharp examples/hint-H.tsharp --input-font DejaVuSans.ttf -o DejaVuSans-hinted.ttf
truesharp examples/hint-H.tsharp --input-font DejaVuSans.ttf --check
cat prog.trs | truesharp - -o prog.ttf
```
