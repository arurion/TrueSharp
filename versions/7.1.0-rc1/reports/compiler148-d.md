# compiler148 系統D報告（診断・CLI使い勝手と性能）

beta2保守モード。能動的FAIL掘りはしていない。
compiler147までの系統D（未知フラグ・設定キー・列挙同義語・
値欠落・`px/py`・名前提案の長さバケット等）と重複しない範囲で、
受理範囲・診断コード・終了コード・生成バイトは不変。
版番号は上げていない。
GA・凍結・完了・性能保証の宣言ではない。

編集範囲: `truesharp.py`、`cli_config.py`、`outline_input.py`、
新規 `test_compiler148_cli_d.py`、本報告のみ。
`diag_catalog.py`・`docs/`・`examples/`・README・統合報告・
STATUSには触っていない。

## 具体ヒント改善（いずれも変更前に実測で素の文面／誤誘導を確認）

### CLI引数（truesharp.py）

- 誤誘導の差し替え: `--host-font`→両フォント入力の別
  （従来は `--outline-font`）、`--outlines`→両輪郭入力の別
  （従来は `--outline-json`）、`--outline-file`/
  `--outline-path`→同（従来は `--outline-font`）、
  `--json-output`→`--format json`（従来は `--output`）、
  `--cache`/`--no-cache`→キャッシュなし（従来は
  `--check`/`--no-check`）、`--version-name`→名前設定なし
  （従来は `--version`）、`--map-file`→ソースマップなし
  （従来は `--profile`）、`--extension`/`--precision`/
  `--epsilon`→不在（従来は `--version`）、`--module`→
  不在と `--mode`（従来は `--mode` への改名提案）。
- 存在しない設定・別名: `--base-font`/`--existing-font`/
  `--original-font`/`--template-font`/`--font-path`→
  両フォント入力の別、`--glyphs-json`→`--outline-json`、
  `--error-format`/`--message-format`/`--plain`/
  `--machine-readable`→`--format`、`--verbosity`
  （従来は `--verbose` 提案）/`--trace`/`--progress`/
  `--stats`/`--timing`、`--warnings-as-errors`/
  `--max-errors`/`--continue-on-error`/`--fail-fast`、
  `--parallel`/`--threads`（単一プロセス）、`--options`→
  `--config`、`--family-name`/`--full-name`/
  `--postscript-name`/`--style`/`--weight`、
  `--ascender`/`--descender`/`--cap-height`/`--x-height`
  （メトリクスはソースの `metrics()`）、`--kerning`/
  `--ligatures`/`--features`、`--include`/`--plugin`、
  `--glyph-list`/`--codepoints`/`--charset`/`--coverage`→
  `[[modify.glyphs]]`、`--allow-missing`/
  `--ignore-missing`/`--fallback-font`、`--merge`→
  `--mode keep-append`、`--convert`/`--extract`、短縮形
  `-d`→`--verbose`。
- 列挙: `--profile modify-existing`/`hinting-existing`/
  `patch-existing`→`modify`、`create-font`/
  `generate-font`→`standalone`、`build`/`compile` は
  両プロファイルともビルドするため区別を名指し（推測
  しない）、`--format machine-readable`→`json`、
  `human-readable`→`text`、`json-pretty`→`json`、
  `plain-text-json` は両形式を名指し、`verbose`/`quiet`
  はフラグであり形式ではない旨、`--mode append-keep`→
  `keep-append`、`overwrite-all`→`replace`、
  `--stab-host-time coexist`/`coexistence`→`relocate`、
  `warn`/`warning` に警告のみのモードがない旨を名指し。
- `--selector-band 20fu` に単位なしの数値（fu は funits
  の略記）、`20vmin`/`20vmax`/`20svw`/`20svh`/`20q`/
  `20cap`/`20ic`/`20lh`/`20rlh` に funits でありその
  単位ではない旨（数値は推測して提案しない）。
- 無関係な `--bogus`、`--format yaml`、`--mode preserve`、
  `--stab-host-time keep` は従来文面。

### 設定TOML（cli_config.py）

- 存在しない設定をトップレベル・`[modify]` 両方で
  名指し（共有ヘルパー `_absent_setting_hint`）:
  `trace`/`progress`/`stats`/`timing`、
  `warnings_as_errors`/`max_errors`/
  `continue_on_error`/`fail_fast`、`parallel`/`threads`、
  `cache`（トップレベルは従来 `check` と誤誘導）、
  `options`/`config_path`（`--config PATH` で選ぶ）、
  `family_name`/`full_name`/`postscript_name`/
  `version_name`/`style`/`weight`、`ascender`/
  `descender`/`cap_height`/`x_height`（ソースの
  `metrics()`）、`kerning`/`ligatures`/`features`、
  `include`/`plugin`/`extension`、`module`（`[modify]`
  では従来 `mode` と誤誘導）、`map_file`/`source_map`、
  `precision`/`epsilon`、`glyph_list`/`codepoints`
  （`[modify]` では従来 `components` と誤誘導）/
  `charset`/`coverage`、`allow_missing`/
  `ignore_missing`、`merge`/`convert`/`extract`。
- フォント入力の別名を両水準で名指し（水準に応じた
  文面）: `base_font`/`host_font`/`existing_font`/
  `original_font`/`template_font`（トップレベルは従来
  `outline_font` と誤誘導）、`fallback_font`
  （`[modify]`）。`outlines`（従来 `outline_json` と
  誤誘導）/`glyphs_json`（`[modify]` では従来 `glyphs`
  と誤誘導）/`outline_file`（`[modify]`）、
  `error_format`（従来 `format` と誤誘導）/
  `message_format`/`json_output`/`plain`/
  `machine_readable` も両水準。
- `[modify.components]`: `stab` は `modify.stab_host_time`
  である旨、`glyph`/`glyphs` は `glyph_instr` である旨
  （従来は編集距離の提案のみ）、`storage`/`twilight`/
  `cvar`/`fvar`/`gvar`/`avar`/`hdmx`/`bytecode` に
  コンポーネントモードがない旨（従来は許可一覧のみ）。
- 列挙はCLIと同水準。加えてコンポーネントの
  `overwrite`→`replace`（`modify.mode` は既に名指し
  していた）、`gasp = "merge"` に keep-append モードが
  ない旨、`append-keep` は keep-append を持つ選択肢
  すべてで名指し。
- 引用符付き整数の `"20fu"` に単位なし表記、`"20vmin"`
  等に funits でありその単位ではない旨（`_int_hint`
  経由で gid 等にも同じ）。

### 輪郭JSON（outline_input.py）

- 頂点の `z`（`x`/`y`/`onCurve` の傍らでも代わりでも）に
  輪郭は2Dで置き場がない旨（従来は汎用の除去案内のみ。
  4要素配列形は compiler147 済みでオブジェクト形が
  遅れていた）。
- `off`（真偽値）は `offCurve` と同じく反転した
  `"onCurve"` を実値付きで名指し。`curve`/`corner`
  （真偽値）と `flag`/`flags` は曲線上かどうかを言って
  いない旨と明示を名指し（`curve` は従来、編集距離で
  「did you mean 'onCurve'?」と改名を提案しており、
  そのまま改名すると値が黙って再解釈された。提案も
  止めた）。
- 種別語 `corner`/`smooth`/`tangent`/`endpoint`/
  `start`/`end`/`close` は曲線上かどうかを言っていない
  旨と明示を名指し（`type` 欄でも。`corner`/`smooth`/
  `tangent`/`endpoint`/`close` は `onCurve` の値でも。
  推測して真偽にはしない）。`onCurve: "move"` は
  `true` を名指し（`type` 欄では既にそう読んでいた）。
- 座標文字列 `"10fu"` に単位なし表記、`"10vmin"` 等に
  funits でありその単位ではない旨を名指し。
- アイテムの `bbox`/`bounds` は輪郭から導出される旨、
  `gid` はアイテムのキーがグリフ名である旨、`layer`/
  `layers`/`master` は含まれない旨を名指し
  （`contours` がある場合もない場合も。従来は汎用の
  除去案内／無言）。
- 輪郭が `{"outline": [...]}`/`{"contour": [...]}`/
  `{"shape": [...]}`/`{"coords": [...]}`/
  `{"coordinates": [...]}` の包み（`closed` 付き含む）
  の場合、包みの除去を名指し。
- トップレベルの `glyphOrder` は従来、編集距離で
  「did you mean 'glyphs'?」と改名を提案しており、
  そのまま改名するとグリフ項目が置き換わった。提案を
  止め、除去を名指し。
- 配列頂点 `[x, y, "corner"]` 等の種別語に
  オブジェクト形と明示を名指し。5要素以上の配列にも
  4要素形と同じく輪郭は2Dである旨を名指し。
  コードはTH070のまま。

不採用:

- `--mode preserve`/`retain`、`--stab-host-time keep`/
  `ignore` 等の同義語: compiler143/144/146/147の判断
  どおり両義のため入れていない（従来文面、テストで
  固定）。
- `corner`/`smooth` を `onCurve: true` へ誘導すること:
  エクスポータにより意味が割れるため明示の名指しに
  留めた（compiler147の `anchor`/`control` と同じ）。
- 短縮形 `-s`/`-t`/`-r`/`-w`/`-u` 等: silent/source、
  test/target、refs/replace のように意味が割れるため
  入れていない（`-d` のみ）。
- 空値CLIオプション（`--output=` 等）: compiler140までの
  判断待ち項目のため触れていない。

## 性能（結果不変・旧版複写との交互A/B実測）

1. `_font_glyph_contours`（truesharp.py、帯診断等が使う
   フォント輪郭取得）: 点ごとに座標とフラグを添字で
   引いていた。座標列とフラグ列のスライスを zip する
   形へ変更した。範囲外の終端点（`getCoordinates` が
   作らない形）は従来の添字ループのまま残し、
   `IndexError` も同一。
2. `_summary_config_glyphs`（同、JSON要約の
   `config_glyphs` echo）: 項目ごとに巨大整数
   プレースホルダ判定を呼んでいた。プレースホルダは
   10進表記が整数→文字列変換上限を超える gid でしか
   生じないため、全 gid がその範囲に収まるリストは
   素の複写で返すよう変更した。範囲外 gid を含む形は
   従来ループのまま。
3. `load_outline_json`（outline_input.py）の
   whole-contour 高速経路: 正準順 `x`/`y`/`onCurve` の
   輪郭だけが1回の内包表記で変換され、順序が一様に
   入れ替わった輪郭（`y` 先行、`onCurve` 先行等）は
   全頂点が頂点ごとのループに落ちていた。先頭頂点の
   順序で列位置を決め、同じ whole-contour 変換を通す
   よう変更した（`_fast_contour` に集約し、単一輪郭
   グリフ経路と一般ループの両方から使う）。順序が
   混在する輪郭・不正な頂点は従来どおり頂点ごとの
   ループへ落ち、文面とエラー優先順位は同一。

旧版は作業開始時点の複写（輪郭JSONは旧モジュール、
他は旧アルゴリズムの再現）。新旧を交互に実行し
中央値で比較した。並行負荷で壁時計が大きく振れるため、
計時はプロセスCPU時間（`time.process_time`）である。
結果の同一性は各ケースで戻り値のJSONのSHA-256
（先頭16桁）一致を確認した。

| 形 | 旧 中央値 | 新 中央値 | 結果 |
|---|---|---|---|
| 輪郭取得 DejaVu 2,000グリフ | 135.746ms | 113.940ms | 同一 |
| 輪郭取得 DejaVu 100グリフ | 2.160ms | 1.359ms | 同一 |
| 要約 echo 10,000 unicode項目 | 1.503ms | 0.631ms | 同一 |
| 要約 echo 10,000 gid項目 | 2.068ms | 1.306ms | 同一 |
| 要約 echo 20 gid項目 | 0.005ms | 0.004ms | 同一 |
| 輪郭JSON 正準順 200グリフ×50点 | 14.875ms | 14.529ms | 同一 |
| 輪郭JSON 順序違い y,x,on 200×50 | 22.352ms | 17.143ms | 同一 |
| 輪郭JSON 順序違い on,y,x 200×50 | 22.660ms | 18.986ms | 同一 |
| 輪郭JSON 順序違い 200×3輪郭×50点 | 76.081ms | 65.709ms | 同一 |
| 輪郭JSON 順序混在 200×50 | 22.815ms | 23.426ms | 同一 |
| 輪郭JSON 小規模順序違い 10×10 | 0.212ms | 0.177ms | 同一 |
| 輪郭JSON 順序違い・末尾不正 | 25.632ms | 21.238ms | 同一（文面も） |

順序混在の輪郭では、whole-contour 試行が外れて
頂点ごとのループへ落ちる分だけ僅かに遅い範囲である。
等価性は別途、輪郭取得はランダムな偽グリフ・欠落・
空・範囲外終端・DejaVu先頭500グリフを含む804件、
要約 echo は巨大 gid・真偽値 gid 等を含む210件、
輪郭JSONは6通りの順序×（正常・末尾不正・範囲外・
範囲外＋スキーマ不正）×輪郭数1/2と順序混在の49件で、
正準順の結果／文面と照合し不一致0を確認した。

なお次の形も試したが勝たなかった／意味が変わるため
戻した。いずれも実測であり、性能保証の宣言ではない。
他入力形状は未測定。

- `_reference_counts`／`_references_hint` の単一走査化:
  参照2,588件で旧1.625ms対新1.657ms／旧0.369ms対
  新0.360msと安定して勝たなかった（compiler146の
  判断と同じ）。
- `_print_reference_listing` の本文構築を extend／
  ブロック結合へ変える形: 旧1.25〜1.29ms対
  1.61〜1.70msと遅かった。
- `cli_config._normalized_key` の正規表現化:
  16,000キーで旧23.7ms対新18.9msと速かったが、
  ASCII前提の正規表現では `äB`→`ä_b` のような
  Unicode大文字の境界が変わり、提案先が変わり得る
  ため入れていない。
- 順序違い輪郭の列抽出（転置）／添字汎用形:
  5,000点で3.4〜3.7msと、採用した列位置形
  （約2.0ms）より遅かった。

## テスト

- 新規 `test_compiler148_cli_d.py` **164/164 PASS**
  （上記ヒント、素の文面維持、輪郭取得等価性804件、
  要約 echo 等価性210件、輪郭順序等価性49件、終了
  コード、正常入力バイトのSHA-256固定:
  hello／standalone-H／modify hint-H／空）。
- 既存の関連スイートも実行し全PASS:
  compiler142〜147 cli_d（80/61/70/69/80/100件）、
  `test_cli.py` 60/60、`test_outline_cli.py` 38/38。
  統合回帰・受け入れは統合担当の範囲。

## 申し送り

- TH001等の表示残費用は diag 側 `contextual_hint` の
  ソース全体走査（compiler143〜147申し送りのまま）。
- 空値CLIオプション等、compiler140までの判断待ち
  項目には触れていない。
