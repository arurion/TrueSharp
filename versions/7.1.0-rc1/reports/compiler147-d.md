# compiler147 系統D報告（診断・CLI使い勝手と性能）

beta2保守モード。能動的FAIL掘りはしていない。
compiler146までの系統D（未知フラグ・設定キー・列挙同義語・
値欠落・`dx/dy`・`_caret_line` 高速化等）と重複しない範囲で、
受理範囲・診断コード・終了コード・生成バイトは不変。
版番号は上げていない。
GA・凍結・完了・性能保証の宣言ではない。

編集範囲: `truesharp.py`、`cli_config.py`、`outline_input.py`、
新規 `test_compiler147_cli_d.py`、本報告のみ。
`diag_catalog.py`・`docs/`・`examples/`・README・統合報告・
STATUSには触っていない。

## 具体ヒント改善（いずれも変更前に実測で素の文面／誤誘導を確認）

### CLI引数（truesharp.py）

- フォント形式の指定: `--font-format`（従来は編集距離で
  `--format` と誤誘導）、`--output-type`（同 `--output`）、
  `--flavor`/`--flavour`/`--ttf`/`--otf`/`--woff`/`--woff2`/
  `--variable`（従来は素の文面）に、出力は常にTrueType
  バイトである旨（`.otf`/`.woff` 等の出力名でもTrueType
  バイトで警告）を名指し。
- 誤誘導の差し替え: `--font-input`→両フォント入力の別
  （従来は `--output`）、`--units`→UPEM 2048固定と
  `--selector-band`（従来は `--quiet`）、`--log-file`→
  ログファイルなし（従来は `--profile`）、`--errors`→
  診断は消せない（従来は `--verbose`）、
  `--ignore-checksum`→`--allow-checksum-mismatch`
  （従来は `--no-check`）。
- 存在しない設定: `--log`/`--log-level`/`--report`/
  `--diagnostics`、`--autohint`/`--hinting`/
  `--no-hinting`/`--drop-hints`/`--keep-hints`
  （既存命令の扱いは `--mode`）、`--gasp`
  （`[modify.components]` のモード）、`--ppem`/`--size`/
  `--scale`、`--rename`/`--copyright`/`--author`、
  `--source-file`（位置引数）、`--stdout`
  （`-o -` は `-` という名前のファイル）、
  `--refs`/`--orphans`→`--list-references`、
  `--checksum-fix`/`--fix-checksums`。
- 列挙の誤誘導抑制: `--profile standard`（従来は
  `standalone` を提案）/`custom`（同 `auto`）に
  プロファイルの別を名指し、`--format text-json`/
  `json-text`（同 `text`）に一方の形式を、
  `--format compact`/`minified` にcompact形式なしを、
  `--stab-host-time replace`（同 `relocate`）に
  replaceは `--mode` の値である旨を名指し。
  `--format pretty-text`→`text`、`structured`→`json`。
- `--selector-band 20rem`/`20mm` 等（rem/ex/ch/mm/cm/in/
  pc/vh/vw）にfunitsでありその単位ではない旨
  （数値は推測して提案しない）、`1e3` に指数なしの
  1000を名指し。
- 無関係な `--bogus`、`--format yaml`、`--mode preserve`
  は従来文面。

### 設定TOML（cli_config.py）

- 存在しない設定をトップレベル・`[modify]` 両方で
  名指し（共有ヘルパー `_absent_setting_hint`）:
  `font_format`（従来は `format` と誤誘導）/
  `output_type`/`flavor`/`flavour`/`ttf`/`otf`/`woff`/
  `woff2`/`variable`、`units`（従来は `quiet` と誤誘導）、
  `log`/`log_file`（同 `profile`）/`report`/
  `diagnostics`/`errors`（同 `verbose`）、`autohint`/
  `hinting`、`gasp`（`[modify.components]` 行き）、
  `ppem`/`size`/`scale`、`rename`/`copyright`/`author`、
  `encoding`/`locale`/`lang`/`timeout`（CLI側は既に
  名指ししていた群）。
- `validate`/`verify`→`check`、`emit`→`output`、
  `output_format`（従来は `output` と誤誘導）→診断形式は
  `format`、`input_format`（同 `format`）は存在しない旨、
  `source_file` は位置引数である旨（いずれも両水準、
  水準に応じた文面）。
- 列挙はCLIと同水準: profile `standard`/`custom`、
  format `text-json`/`compact`/`pretty-text`/
  `structured`、stab_host_time `replace`。
- 引用符付き整数の `"20rem"` 等にfunitsでありその単位
  ではない旨、`"1e3"` に指数なし表記（`_int_hint` 経由で
  gid等にも同じ）。

### 輪郭JSON（outline_input.py）

- `px`/`py`（ピクセル／点座標）や `x1`/`y1`/`x2`/`y2`
  （三次セグメントの番号付き座標）が `x`/`y` の代わり／
  傍らに来た場合、従来は編集距離で「did you mean 'x'?」と
  改名を提案しており、そのまま改名すると値が黙って
  再解釈された。提案を止め（`dx/dy` と同じ扱い）、
  funitsの x/y への変換／各点が別頂点であり三次は
  二次へ変換する旨を名指し。
- 点種別欄の別名 `segmentType`/`pointType`/`segment`/
  `curveType`（従来は素の差分表示）に対応する
  `"onCurve": true/false` を名指し。種別語
  `cubic`/`quadratic`/`anchor`/`control` は曲線上か
  どうかを言っていない旨と明示を名指し（`type` 欄でも
  `onCurve` の値でも。推測して真偽にはしない）。
- 座標文字列 `"10rem"`/`"10mm"` 等にfunitsでありその
  単位ではない旨、`"1e3"` に指数なし表記を名指し。
- 配列頂点 `[x, y, "enabled"]`/`[x, y, "off-curve"]` 等に
  オブジェクト形を実値付きで名指し（オブジェクト形の
  `enabled` はcompiler146済みで配列形が遅れていた）。
  4要素 `[x, y, z, onCurve]` に輪郭は2Dで第4要素の
  置き場がない旨を名指し。コードはTH070のまま。
- アイテムの `glyphName` はグリフ名がアイテムのキーで
  ある旨、`codepoint` は輪郭JSONに含まれない旨を名指し。
  `name`/`unicode`/`components` のみで `contours` が
  ないアイテムにも同じ名指し（従来は `contours` がある
  場合のみ）。
- 輪郭が `{"nodes": [...]}` の包み、または
  `{"points": [...], "closed": true}` の場合、包みと
  closedフラグの除去を名指し（輪郭は始点へ閉じる）。
- `glyphs` 配列アイテムの `glyphName` をキーへの移動
  案内に使う（従来は `name` のみで汎用文面）。

不採用:

- `--mode preserve`/`retain` 等の同義語: compiler143/146の
  判断どおり両義（保持のみか追加もか）のため入れていない
  （従来文面、テストで固定）。
- `20rem` 等の相対・物理単位を数値へ変換する提案:
  何に対する単位か不明なため、単位の名指しのみ。
- `control`/`anchor` を `onCurve: false/true` へ誘導する
  こと: エクスポータにより意味が割れるため明示の名指し
  に留めた。
- 空値CLIオプション（`--output=` 等）: compiler140までの
  判断待ち項目のため触れていない。

## 性能（結果不変・旧版複写との交互A/B実測）

1. `_glyph_name_suggestions`（truesharp.py、輪郭JSONの
   無視アイテムと欠落宣言グリフの対応提案）の非large
   経路: 全ペアを走査していた。類似綴り（ratio 0.8以上）
   には長さが [2/3, 3/2] の範囲内であることが必要で、
   範囲外のペアは大小文字・区切りだけの一致でしか
   スコアを持ち得ないため、長さバケット＋正規化名
   インデックスで候補を絞り、欠落リスト順に訪れるよう
   変更した。行とスコアは全ペア走査と同一。
2. `_glyphs_snippet`（同、`[[modify.glyphs]]` 貼り付け
   リスト）: gidごとに2回の append を、2行文字列の
   内包表記へ変更した。結合結果は同一。

旧版は作業開始時点の `truesharp.py` の複写。新旧を交互に
15回実行し中央値で比較した。並行負荷で壁時計が大きく
振れたため、計時はプロセスCPU時間（`time.process_time`）
である。結果の同一性は各ケースで戻り値のJSONの
SHA-256（先頭16桁）一致を確認した。

| 形 | 旧 中央値 | 新 中央値 | 結果 |
|---|---|---|---|
| 類似名 長さばらつき 90×90 | 27.676ms | 25.207ms | 同一 |
| 類似名 同長 90×90 | 69.165ms | 71.125ms | 同一 |
| 無関係名 90×90 | 17.621ms | 17.913ms | 同一 |
| 小規模 10×10 | 2.823ms | 2.815ms | 同一 |
| large経路 2000×2000 | 8.989ms | 9.004ms | 同一 |
| スニペット 10,000 gid | 1.869ms | 1.517ms | 同一 |
| スニペット 20 gid | 0.006ms | 0.006ms | 同一 |

長さがばらつく形とスニペットで速く、同長・無関係名では
バケット構築分だけ同等〜僅かに遅い範囲（残費用は生存
ペアの `ratio()` 自体であり、そこは触っていない）。
等価性は別途、名前提案は同点・数字違い・区切り・大小
文字・重複・空名・長さ窓外の区切り一致・large経路を含む
503件、スニペットは重複・順序違いを含む200件で旧
アルゴリズム（テスト内再現）と照合し不一致0を確認した。
いずれも実測であり、性能保証の宣言ではない。
他入力形状は未測定。

## テスト

- 新規 `test_compiler147_cli_d.py` **100/100 PASS**
  （上記ヒント、素の文面維持、名前提案等価性503件、
  スニペット等価性200件、終了コード、正常入力バイトの
  SHA-256固定: hello／standalone-H／modify hint-H／空）。
- 既存の関連スイートも実行し全PASS:
  compiler142〜146 cli_d（80/61/70/69/80件）、
  `test_cli.py` 60/60、`test_outline_cli.py` 38/38。
  統合回帰・受け入れは統合担当の範囲。

## 申し送り

- TH001等の表示残費用は diag 側 `contextual_hint` の
  ソース全体走査（compiler143〜146申し送りのまま）。
- 空値CLIオプション等、compiler140までの判断待ち
  項目には触れていない。
