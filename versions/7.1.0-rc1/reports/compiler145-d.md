# compiler145 系統D報告（診断・CLI使い勝手と性能）

beta2保守モード。能動的FAIL掘りはしていない。
compiler144までの系統D（未知フラグ・設定キー・列挙同義語・
値欠落・単一ダッシュ長形式・`-output` 警告・`_line_col`
高速化等）と重複しない範囲で、受理範囲・診断コード・
終了コード・生成バイトは不変。版番号は上げていない。
GA・凍結・完了・性能保証の宣言ではない。

編集範囲: `truesharp.py`、`cli_config.py`、`outline_input.py`、
新規 `test_compiler145_cli_d.py`、本報告のみ。
`diag_catalog.py`・`docs/`・`examples/` には触っていない
（diag_catalog はA系統の担当のため）。

## 具体ヒント改善（いずれも変更前に実測で素の文面／誤誘導を確認）

### CLI引数（truesharp.py）

- プロファイル名をフラグ化: `--standalone`/`--modify` に
  `--profile standalone|modify` を名指し。従来 `--modify`
  は編集距離で `--mode` と誤誘導、`--standalone` は
  素の文面だった。`--modify-mode`→`--mode`、
  `--hint`→`--profile modify`＋`--input-font` も同様。
- `--output-format`→診断形式は `--format`（`-o/--output`
  は出力パス）、`--input-format` は存在しない旨と
  `--format`／`--input-font`／`--outline-font` の別を
  名指し（従来は `--input-font` と誤誘導）。
- `--validate-only`/`--verify`→`--check`（従来 `--verify`
  は `--version` と誤誘導）、`--usage`/`--examples`/`--man`
  →`--help`、`--font-file` は両フォント入力を名指し
  （従来は `--profile` と誤誘導）、`--band-width`
  →`--selector-band`、`--glyph`→`[[modify.glyphs]]`。
- 存在しない設定: `--encoding`（ソース・設定・輪郭JSONは
  UTF-8）、`--locale`/`--lang`（診断は非ローカライズ）、
  `--timeout`（単一プロセス・時間制限なし）を名指し。
- 列挙同義語: `--mode merge`→`keep-append`。
- `--selector-band " none"`（前後空白）に空白なしの
  `none`、`20%` に「funitsの個数であり百分率ではない」
  （数値は推測して提案しない）、`20units` に単位なしの
  数値を名指し。
- 短縮同義語: `-i`→`--input-font`（ソースは位置引数）、
  `-n`→`--check`、`-?`→`-h/--help`。無関係な `--bogus`、
  `--format yaml`、`--selector-band twenty` は従来文面。

### 設定TOML（cli_config.py）

- `band`/`selector`（トップレベル）→`modify.selector_band`、
  `targets`/`target_glyphs`（トップレベル・`[modify]`）
  →`[[modify.glyphs]]`、`validate_only`→`check`、
  `log_level` は存在しない旨と `verbose`/`quiet` の別、
  `font_input` は両フォント入力を名指し（従来トップ
  レベルは編集距離で `output` と誤誘導、`[modify]` 側は
  `modify.input` を名指し）。
- `[modify] remove_glyphs`→
  `modify.auto_remove_referencing_glyphs`（従来は
  `glyphs` と誤誘導）。
- 列挙同義語はCLIと同水準: mode／components の `merge`
  →`keep-append`（gasp は対象外のまま）。
- 真偽値の1文字文字列 `"y"`/`"n"`/`"t"`/`"f"` に
  引用符なしの `true`/`false` を名指し（`yes`/`no` の
  素の文面は既存ピンどおり維持）。
- 引用符付き整数の `0b10100`/`0o24` に10進表記、
  `"20%"` に百分率ではない旨、`"20units"` に単位なし
  表記を名指し（`_int_hint` 経由で gid 等にも同じ）。

### 輪郭JSON（outline_input.py）

- `pos`/`point`/`coords`/`position` の `[x, y]` 対が
  `x`/`y` の代わりに来た場合、オブジェクト形を実値付きで
  名指し（`onCurve` 欠落時は推測せず `true/false` と
  明示）。従来は素の差分表示。
- 輪郭が `{"points": [...]}`／`{"vertices": [...]}` の
  包みの場合、輪郭自体がリストである旨と包みの除去を
  名指し。
- アイテムが `components` のみの場合、複合グリフは
  ソースの `compose` で定義する旨を名指し。
- 配列頂点 `[x, y, "true"]` にオブジェクト形を実値付き、
  `[x, y, null]` に onCurve 省略・null 不可である旨付き
  で名指し。コードはTH070のまま。
- 座標文字列 `"0b101"`/`"0o17"` に10進表記、`"20%"` に
  funits であり百分率ではない旨を名指し。
- `onCurve: "t"`/`"f"`/`"y"`/`"n"` に `true`/`false`
  を名指し。

不採用:

- `--profile merge`: Modify とも読めるが、mode の
  `merge` と違いプロファイル選択としては両義性が
  残るため入れていない（従来文面）。
- `--selector-band 20%` 等の百分率を数値へ変換する
  提案: 何に対する百分率か不明なため、単位の名指し
  のみに留めた。
- `-s`/`-d`/`-t`: source/standalone、debug/dir、
  text/target と両義のため入れていない。
- 空値CLIオプション（`--output=` 等）: compiler140
  までの判断待ち項目のため触れていない。

## 性能（結果不変・旧版複写との交互A/B実測）

`_glyph_name_suggestions`（truesharp.py、輪郭JSONの
無視アイテムと欠落宣言グリフの対応提案）: 非large経路
（積が10,000以下）では全ペアで数字除去の `re.sub` を
2回実行し、長さ・quick_ratio の下限判定の前に
`SequenceMatcher` を構築していた（90×90で約275ms）。
名前ごとに数字除去形・数字有無・長さ・文字数カウントを
1回だけ事前計算し、quick_ratio の下限はカウントから
厳密に導出するよう変更した（difflib の matches は
文字ごとの min の合計、比率は `2.0*matches/(len_a+len_b)`
であり、下限で落ちるペアは SequenceMatcher を構築
しない）。スコア・閾値・生存ペアの `ratio()`・large
経路は不変で、戻り値は同一。

旧版は作業開始時点の `truesharp.py` の複写。新旧を
交互に7回実行し中央値で比較。結果の同一性は各ケースで
戻り値のJSONのSHA-256（先頭16桁）一致を確認した。

| 形 | 旧 中央値 | 新 中央値 | 結果 |
|---|---|---|---|
| 類似名 90×90 | 275.25ms | 180.23ms | 同一 |
| 数字違いのみ 90×90（uniXXXX系） | 132.20ms | 76.35ms | 同一 |
| 無関係名 90×90 | 124.45ms | 18.43ms | 同一 |
| 小規模 10×10 | 1.98ms | 1.72ms | 同一 |
| large経路 2000×2000 | 9.32ms | 8.84ms | 同一 |

等価性は別途、同点・数字違い・区切り・大小文字・
重複・空名を含むランダム名プール400件＋構造化
30/90/150件で新旧比較し不一致0を確認した（テスト内
でも旧アルゴリズム再現と303件照合）。類似名90×90の
残費用は生存ペアの `ratio()` 自体であり、そこは
触っていない。いずれも実測であり、性能保証の宣言では
ない。他入力形状は未測定。

## テスト

- 新規 `test_compiler145_cli_d.py` **69/69 PASS**
  （上記ヒント、素の文面維持、提案等価性303件、
  終了コード、正常入力バイトのSHA-256固定: hello／
  standalone-H／modify hint-H／空）。
- 既存の関連スイートも実行し全PASS:
  compiler131/133/134/136/137/140〜144 cli_d
  （51/42/32/43/68/82/67/80/61/70件）、
  `test_cli.py` 60/60、`test_outline_cli.py` 38/38。
  統合回帰・受け入れは統合担当の範囲。

## 申し送り

- TH001等の表示残費用は diag 側 `contextual_hint` の
  ソース全体走査（compiler143/144申し送りのまま）。
- 空値CLIオプション等、compiler140までの判断待ち
  項目には触れていない。
