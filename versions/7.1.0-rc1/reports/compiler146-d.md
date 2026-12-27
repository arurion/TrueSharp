# compiler146 系統D報告（診断・CLI使い勝手と性能）

beta2保守モード。能動的FAIL掘りはしていない。
compiler145までの系統D（未知フラグ・設定キー・列挙同義語・
値欠落・プロファイル名フラグ・`pos` 対・
`_glyph_name_suggestions` 事前計算等）と重複しない範囲で、
受理範囲・診断コード・終了コード・生成バイトは不変。
版番号は上げていない。
GA・凍結・完了・性能保証の宣言ではない。

編集範囲: `truesharp.py`、`cli_config.py`、`outline_input.py`、
新規 `test_compiler146_cli_d.py`、本報告のみ。
`diag_catalog.py`・`docs/`・`examples/`・README・統合報告・
STATUSには触っていない。

## 具体ヒント改善（いずれも変更前に実測で素の文面／誤誘導を確認）

### CLI引数（truesharp.py）

- 存在しない設定: `--optimize`/`--optimise`/`--subset`
  （対象グリフは `[[modify.glyphs]]`）、`--upem`/
  `--units-per-em`（Standaloneの unitsPerEm は2048固定）、
  `--family`/`--name` を名指し。従来は素の文面。
- `--output-font`→`-o/--output`（従来は編集距離で
  `--input-font` と誤誘導）、`--no-write`→`--check`
  （従来は `--no-quiet` と誤誘導）、`--text`→
  `--format text`、`--emit`→`-o/--output`、
  `--in-place` は存在せず入力フォント・ソースは
  上書きされない旨を名指し。
- モード値をフラグ化: `--keep`/`--append`→
  `--mode keep-append`（`--keep` は部品別 keep が
  `[modify.components]` である旨も）、`--replace`→
  `--mode replace`。短縮形 `-l`→`--list-references`。
- 曖昧な省略形 `--outline` に、`--outline-json` は
  輪郭JSON、`--outline-font` はUPEM-2048フォントから
  借用、と候補の別を名指し（従来は候補一覧のみ）。
- 列挙同義語: `--profile new-font`/`from-scratch`→
  `standalone`、`existing`/`existing-font`→`modify`、
  `--format pretty-json`→`json`。`--format pretty` は
  pretty text とも pretty JSON とも読めるため両形式を
  名指しして推測しない。
- `--selector-band 20pt` に単位なしの数値（設定側は
  既に名指ししていた）、`20em` に「funitsの個数であり
  emではない」（数値は推測して提案しない。emは
  UPEM 2048では2048 funits）。
- 無関係な `--bogus`、`--format yaml` は従来文面。

### 設定TOML（cli_config.py）

- 存在しない設定をトップレベル・`[modify]` 両方で
  名指し（共有ヘルパー `_absent_setting_hint` で両表の
  文面を一致させた）: `force`/`overwrite`（出力は常に
  置換）、`watch`、`jobs`、`optimize`/`optimise`、
  `subset`、`config_file`（`--config PATH` で選ぶ）、
  `upem`/`units_per_em`（2048固定）、`family`/`name`、
  `in_place`、`references`（`--list-references` は
  CLIフラグ）。従来は両水準とも許可一覧のみの素の文面で、
  CLI側だけが不在を名指ししていた群。
- `no_write`→`check`（`[modify]` 側はトップレベルで
  ある旨）、`keep`/`append`/`replace`→
  `mode = "keep-append"`/`"replace"`（トップレベルは
  `[modify]` 内である旨も）。
- 真偽値キー化: `standalone = true`→
  `profile = "standalone"`、`text = true`→
  `format = "text"`。`[standalone]` ヘッダは
  compiler142の文面のまま。
- 列挙同義語はCLIと同水準: profile `new-font`/
  `from-scratch`/`existing`/`existing-font`、format
  `pretty-json`→`json`、`pretty` は両形式を名指し。
- 引用符付き整数の `"20em"` に funits であり em では
  ない旨（`_int_hint` 経由で gid 等にも同じ）。

### 輪郭JSON（outline_input.py）

- `dx`/`dy`（差分）や `cx`/`cy`（制御点）が `x`/`y` の
  代わりに来た場合、従来は編集距離で「did you mean
  'x'?」と改名を提案しており、そのまま改名すると点が
  黙って移動した。提案を止め（`offCurve` と同じ扱い）、
  絶対座標への変換／制御点は `onCurve: false` の
  別頂点である旨を名指し。`left`/`top`（箱の辺）も
  原点からの x/y である旨を名指し。
- 配列頂点 `[x, y, 2]`/`[x, y, -1]` にオブジェクト形を
  実値付きで名指し（0/1以外は真偽として推測しない）。
  コードはTH070のまま。
- `onCurve: "enabled"`/`"disabled"` に `true`/`false`
  を名指し（設定側の真偽値文字列と同水準）。
- 座標文字列 `"10em"` に funits であり em ではない旨、
  `"10 units"` に単位なし表記を名指し。
- アイテムの `name` はグリフ名がアイテムのキーである旨、
  `unicode`/`anchors`/`kerning` は輪郭JSONに含まれない
  旨を名指し（従来は汎用の除去案内のみ）。
- 輪郭が `{"segments": [...]}`／`{"path": [...]}` の
  包みの場合、包みの除去を名指し（compiler145の
  points/vertices と同形）。

不採用:

- `--format pretty`／`format = "pretty"` を一方へ
  誘導すること: 両義のため両形式の名指しに留めた。
- `20em` 等の em を数値へ変換する提案: 何に対する
  em か（UPEM基準か）不明なため、単位の名指しのみ。
- `--mode preserve`／`stab_host_time` の
  `keep`/`ignore`: compiler143/144の判断どおり
  両義のため入れていない（従来文面）。
- 空値CLIオプション（`--output=` 等）: compiler140
  までの判断待ち項目のため触れていない。

## 性能（結果不変・旧版複写との交互A/B実測）

1. `_caret_line`（truesharp.py、診断のキャレット行）:
   文字ごとに `unicodedata.combining` と
   `east_asian_width` を呼んでいた。タブなしASCIIの
   接頭辞は全文字1セルで確定するため、C速度の
   `isascii` 判定で即答するよう変更した。タブ・結合
   文字・全角を含む形は従来の走査のまま。戻り値は同一。
2. `_similar_path_hint`（同、打ち間違いファイル名の
   候補提案）: ディレクトリ全件に `get_close_matches`
   を掛けていた。比率0.8には長さが名前の [2/3, 3/2] の
   範囲内であることが必要（real_quick_ratio の下限）
   なので、範囲外を difflib の前に落とすよう変更した。
   順序・結果は同一。

旧版は作業開始時点の `truesharp.py` の複写。新旧を
交互に7回実行し中央値で比較。結果の同一性は各ケースで
戻り値のJSONのSHA-256（先頭16桁）一致を確認した。

| 形 | 旧 中央値 | 新 中央値 | 結果 |
|---|---|---|---|
| キャレット ASCII 5,000文字 | 0.732ms | 0.006ms | 同一 |
| キャレット ASCII 2,000文字行×190列 | 47.217ms | 0.278ms | 同一 |
| キャレット ASCII 短行 | 0.005ms | 0.003ms | 同一 |
| キャレット 日本語＋タブ | 0.005ms | 0.005ms | 同一 |
| 類似パス 8,001件ディレクトリ・候補あり | 19.161ms | 16.149ms | 同一 |
| 類似パス 8,001件・候補なし | 25.426ms | 23.162ms | 同一 |

等価性は別途、キャレットはタブ・結合文字・全角・
制御文字・空・列の範囲外を含む7,134件、類似パスは
長さのばらつく400件ディレクトリへの68件の探りで
旧アルゴリズム（テスト内再現）と照合し不一致0を
確認した。

なお `_reference_counts` の単一走査化も試したが、
2,588件の参照で旧1.662ms対新1.720msと勝たなかった
ため戻した（内包表記の方が速い）。いずれも実測であり、
性能保証の宣言ではない。他入力形状は未測定。

## テスト

- 新規 `test_compiler146_cli_d.py` **80/80 PASS**
  （上記ヒント、素の文面維持、キャレット等価性
  7,134件、類似パス等価性68件、終了コード、正常入力
  バイトのSHA-256固定: hello／standalone-H／
  modify hint-H／空）。
- 既存の関連スイートも実行し全PASS:
  compiler142〜145 cli_d（80/61/70/69件）、
  `test_cli.py` 60/60、`test_outline_cli.py` 38/38。
  統合回帰・受け入れは統合担当の範囲。

## 申し送り

- TH001等の表示残費用は diag 側 `contextual_hint` の
  ソース全体走査（compiler143〜145申し送りのまま）。
- 空値CLIオプション等、compiler140までの判断待ち
  項目には触れていない。
