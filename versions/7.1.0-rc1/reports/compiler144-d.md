# compiler144 系統D報告（診断・CLI使い勝手と性能）

beta2保守モード。能動的FAIL掘りはしていない。
compiler143までの系統D（未知フラグ・設定キー・列挙同義語・
値欠落・ディレクトリ指定・`offCurve`・`-o -` 警告・
`//` 位置寄せ高速化等）と重複しない範囲で、受理範囲・
診断コード・終了コード・生成バイトは不変。版番号は
上げていない。GA・凍結・完了・性能保証の宣言ではない。

編集範囲: `truesharp.py`、`cli_config.py`、`outline_input.py`、
新規 `test_compiler144_cli_d.py`、本報告のみ。
`diag_catalog.py`・`docs/`・`examples/` には触っていない
（diag_catalog は並行系統が同弾で更新済み）。

## 具体ヒント改善（いずれも変更前に実測で素の文面／誤誘導を確認）

### CLI引数（truesharp.py）

- 単一ダッシュの長形式: `-format`/`-config`/`-check`/
  `-verbose`/`-profile`/`-quiet`/`-version`/`-mode`/
  `-input-font`/`-outline-json`/`-outline-font`/
  `-selector-band`/`-stab-host-time`/`-list-references`/
  `-no-config` に「長形式はダッシュ2つ」と名指し。
  従来は素の文面で、`-quiet` は `-q` に食われて
  `-uiet` と表示されていた。`--` の後のトークンは
  ソースファイルとして名指ししない。
- `-output` は `-o`＋値 `utput` として受理されるため、
  意図した出力パスが第2位置引数になって「ソースは
  1つだけ」と誤誘導していた。そのエラーに名指しを
  追加し、成功した場合（ファイル `utput` を書いた
  場合）も既存の出力名警告の仕組みで警告する
  （JSONでは `output_warning` と `warnings`、終了0・
  バイト不変）。明示した `-o utput` と、書かない
  `--check` では警告なし。
- コロン値 `--format:json`/`--output:out.ttf` 等
  （既知オプションのみ）に `--format json` /
  `--format=json` の形を名指し。従来は捕捉名が既知
  オプションそのもののため提案が一切出なかった。
- 未知フラグ同義語: `--out-file`→`-o/--output`
  （従来は編集距離で `--profile` と誤誘導）、
  `--toml`→`--config PATH`。
- 値オプションと `--list-references` の `--no-...` 形
  （`--no-output`/`--no-format`/`--no-profile`/
  `--no-input-font`/`--no-outline-json`/
  `--no-outline-font`/`--no-mode`/`--no-selector-band`/
  `--no-stab-host-time`/`--no-list-references`）に
  「否定形はない」と代替を名指し。従来は編集距離で
  肯定形そのものが提案され、消したいものを
  付け直す誘導になっていた。`--no-selector-band` は
  `--selector-band none` を名指しする。
- 曖昧な省略形 `--o`（compiler143の `--out` と同文面）、
  `--c`（`--config` はファイル、`--check` は検証のみ）、
  `--a`（`--allow-checksum-mismatch` と
  `--auto-remove-referencing-glyphs` の別）を名指し。
- 列挙同義語: `--profile edit`/`patch`→`modify`、
  `auto-detect`/`detect`→`auto`、`--mode append-only`
  →`keep-append`、`--stab-host-time error`/`fail`/
  `reject`→`forbid`。
- `--format ndjson`/`jsonl`/`json-lines`: 従来は編集
  距離で `json` が提案されていたが、NDJSONは別形式
  なので「NDJSON形式はない、`json` は1オブジェクト」
  と名指しに差し替え。
- `--selector-band null`/`nil`→`none`、`off` は既定
  帯域とも幅0とも読めるため両表記（`none`／`0`）を
  名指しして推測しない。
- 短縮同義語: `-c`→`--config`、`-p`→`--profile`、
  `-m`→`--mode`、`-f` は format と font の両義のため
  両方を名指し。無関係な `--bogus`、`--format yaml`、
  `--selector-band inf` は従来文面のまま。

### 設定TOML（cli_config.py）

- `out_file`/`output_path`/`out_path`（トップレベルと
  `[modify]`）に `output`／`modify.output` を名指し
  （従来 `out_file` は編集距離で `profile` と誤誘導、
  `[modify]` 側は素の文面）。
- `band_width`/`bandwidth`→`modify.selector_band`、
  `auto_remove`/`remove_referencing_glyphs`→
  `modify.auto_remove_referencing_glyphs`
  （トップレベル・`[modify]` 両方。従来は素の文面）。
- 列挙同義語はCLIと同水準: profile `edit`/`patch`/
  `auto-detect`、format `ndjson` 系（`json` 提案の
  差し替え含む）、mode／components の `append-only`
  （gasp は「keep/replaceのみ」）、stab_host_time
  `error`/`fail`/`reject`。
- `selector_band = "off"` に「キー削除で既定、0で
  幅0」、`"null"`/`"nil"` に `none` と同じ
  キー削除の案内。

### 輪郭JSON（outline_input.py）

- `kind: "line"`/`"offcurve"` 等（`type` と同じ
  エクスポータ欄の別名）が `onCurve` の代わりに来た
  場合、対応する `"onCurve": true/false` を名指し
  （従来は素の差分表示）。未知の種類は従来文面。
- `smooth` が `onCurve` の代わりに来た場合、曲線上か
  どうかを言っていない旨と明示を名指し。推測して
  `true` にはしない（輪郭が黙って変わるため）。
- `onCurve: "on-curve"`/`"off-curve"`/`"line"`/
  `"curve"` 等、種類名そのものが値に来た場合に
  `true`/`false` を名指し。
- 配列頂点 `[x, y, 1]`/`[x, y, 0]` にオブジェクト形を
  実値付きで名指し（`[x, y, true]` はcompiler140
  済み）。`[x, y]` は onCurve 省略不可である旨付き。
  コードはTH070のまま。

不採用:

- `--profile build`/`compile` の同義語: 両プロファイル
  とも「ビルド」であり、どちらかへの誘導は誤誘導の
  危険があるため入れていない（従来文面）。
- `--stab-host-time ignore`/`keep`: compiler143の
  判断どおり両義のため入れていない。
- 空値CLIオプション（`--output=` 等）: compiler140
  までの判断待ち項目のため触れていない。

## 性能（結果不変・旧版複写との交互A/B実測）

`_line_col`（truesharp.py）: キャッシュ済みソースでも
診断ごとに先頭から改行を数え直していた
（`raw.count`/`rfind` が位置までの全接頭辞を走査）。
診断は概ね位置の昇順に来るため、直前の
（位置・行・行頭）をキャッシュに保持し、前方位置では
そこからの改行だけを数えるよう変更。後方位置は従来の
全走査。戻り値（行・列・行テキスト）は同一。

旧版は作業開始時点の `truesharp.py` の複写。新旧を
交互に7回実行し中央値で比較。約598KB・20,000行の
ソースに位置2,000件を与えた。結果の同一性は各ケースで
戻り値列のSHA-256（先頭16桁）一致を確認した。

| 形 | 旧 中央値 | 新 中央値 | 結果 |
|---|---|---|---|
| 昇順2,000件（診断の通常形） | 348.66ms | 4.15ms | 同一 |
| 末尾同一位置2,000件 | 680.92ms | 4.00ms | 同一 |
| ランダム順2,000件 | 344.77ms | 240.47ms | 同一 |
| 降順2,000件（全走査へ落下） | 338.98ms | 344.00ms | 同一 |
| 冷えた状態で末尾1件 | 1.11ms | 1.13ms | 同一 |

降順は前段判定の分だけ僅かに遅い（+1.5%、ノイズ範囲）
ことをそのとおり記録する。等価性は別途、空・CRLF・
CRのみ・日本語・絵文字・タブ・末尾改行なし等12種の
ソース×ランダム順／昇順／降順の位置列28,800件で
新旧比較し不一致0を確認した（テスト内でも旧
アルゴリズム再現と16,500件照合）。

なお大ソースで診断が多い場合の支配項は依然として
diag_catalog 側 `contextual_hint` のソース全体走査
（compiler143申し送り）であり、今回の短縮は位置導出
のみである。いずれも実測であり、性能保証の宣言では
ない。他入力形状は未測定。

## テスト

- 新規 `test_compiler144_cli_d.py` **70/70 PASS**
  （上記ヒント、素の文面維持、`-output` 警告の
  テキスト／JSON／`-o utput`・`--check` 無警告、
  `_line_col` 等価性16,500件、終了コード、正常入力
  バイトのSHA-256固定: hello／standalone-H／
  modify hint-H／空）。
- 既存の関連スイートも実行し全PASS:
  compiler131〜143 cli_d（51/26/42/32/31/43/68/58/80/
  82/67/80/61件）、`test_cli.py` 60/60、
  `test_outline_cli.py` 38/38。
  統合回帰・受け入れは統合担当の範囲。

## 申し送り

- `-output` 警告は docs 未同期（本弾は docs に触らない
  指定のため）。任意で `docs/cli-reference.md` の
  出力名警告へ1行足す余地がある。
- TH001等の表示残費用は diag 側 `contextual_hint` の
  ソース全体走査（compiler143申し送りのまま）。
- 空値CLIオプション等、compiler140までの判断待ち
  項目には触れていない。
