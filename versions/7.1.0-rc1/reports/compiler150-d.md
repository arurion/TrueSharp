# compiler150 系統D報告（診断・CLI使い勝手と性能）

beta2保守モード。能動的FAIL掘りはしていない。
compiler149までの系統D（未知フラグ・設定キー・列挙同義語・
値欠落・`px/py`・名前提案の長さバケット等）と重複しない範囲で、
受理範囲・診断コード・終了コード・生成バイトは不変。
版番号は上げていない。
GA・凍結・完了・性能保証の宣言ではない。

編集範囲: `truesharp.py`、`cli_config.py`、`outline_input.py`、
新規 `test_compiler150_cli_d.py`、本報告のみ。
`diag_catalog.py`・`docs/`・`examples/`・README・統合報告・
STATUSには触っていない。

## 具体ヒント改善（いずれも変更前に実測で素の文面／誤誘導を確認）

### CLI引数（truesharp.py、未知フラグ231件）

- 誤誘導の差し替え: `--math`/`--mort`/`--feat`→テーブル
  （従来は `--format`）、`--variation`/`--font-version`/
  `--revision`/`--permissions`→不在／バージョンは設定不可
  （従来は `--version`）、`--export-font`/`--patch-font`→
  出力パス／Modify（従来は `--input-font`）、
  `--new-font`→standalone（従来は `--outline-font`）、
  `--code`/`--move`→ソース位置引数／出力パス（従来は
  `--mode`）、`--output-json`→`--format json`（従来は
  `--output`）、`--ignore-checksums`→
  `--allow-checksum-mismatch`（従来は正反対の
  `--no-check`）、`--referencing-glyphs`→
  `--list-references` と自動除去の別（従来は自動除去のみ）。
- 存在しない設定・別名: 対象グリフ
  `--glyph-names`/`--glyph-id`/`--glyph-ids`/`--char`/
  `--character`/`--characters`/`--chars`/`--code-point`/
  `--char-code`/`--unicode-codepoint`→
  `[[modify.glyphs]]`、メトリクス `--advance`/
  `--left-side-bearing`/`--right-side-bearing`/
  `--typo-ascender`/`--typo-descender`/`--win-ascent`/
  `--win-descent`（ソースの `metrics()`）、`--width` は
  送り幅と幅クラスの別を名指し、`--height`、
  `--font-size`/`--point-size`/`--em-size`→UPEM固定、
  テーブル `--hhea`/`--vhea`/`--vmtx`/`--gvar`/
  `--fvar`/`--avar`/`--hvar`/`--mvar`/`--stat`/
  `--meta`/`--gdef`/`--base`/`--jstf`/`--sbix`/
  `--cbdt`/`--cpal`/`--hdmx`/`--ltsh`/`--vdmx`/
  `--morx`/`--dsig`/`--ebdt`/`--eblc`（コンポーネント
  モードがあるのは fpgm/prep/cvt/glyph_instr/gasp のみ）、
  可変フォント・形式 `--variations`/
  `--named-instances`/`--instance`/`--eot`/`--pfa`/
  `--pfb`/`--ttc`/`--otc`/`--collection`/
  `--font-collection`/`--webfont`/`--svg-font`、
  メタデータ・スタイル `--manufacturer`/`--designer`/
  `--description`/`--sample-text`/`--trademark`/
  `--unique-id`/`--created`/`--creation-date`/
  `--fs-type`/`--slant`/`--small-caps`/`--all-caps`/
  `--monospace`/`--serif`/`--sans-serif`/`--language`
  （診断の言語と name テーブルの別）/`--platform`/
  `--name-id`/`--language-id`/`--script-tag`/
  `--feature-tag`、グリフ集合・レイアウト
  `--keep-glyphs`/`--drop-glyphs`/`--remove-glyphs`
  （自動除去との別）/`--delete-glyphs`/`--glyph-set`/
  `--character-set`/`--string`/`--all-glyphs`/
  `--hint-glyphs`/`--glyph-count`/`--num-glyphs`
  （件数は導出）/`--glyph-index`/`--index`（gid項目）、
  `--feature`/`--opentype-features`/`--alternates`/
  `--stylistic-sets`、ヒンティング内部
  `--instructions`/`--instruction`/`--bytecode`/
  `--glyph-instructions`（`glyph_instr`）/
  `--control-values`（`cvt`）/`--dpi`/`--resolution`/
  `--gridfit`/`--grid-fitting`/`--stem`/`--stems`/
  `--blue-zones`/`--zones`/`--delta`/`--hinted`/
  `--unhinted`/`--autohinted`/`--manual-hinting`/
  `--cleartype`/`--clear-type`/`--grayscale`/
  `--subpixel`/`--rendering`、実行・出力・入力・設定
  `--interactive`/`--prompt`/`--yes`/`--assume-yes`/
  `--non-interactive`/`--benchmark`/`--temp-dir`/
  `--tmp-dir`/`--work-dir`/`--cwd`/`--chdir`/
  `--output-path`/`--out-path`/`--result`/`--export`/
  `--save`/`--save-as`/`--write`→`-o/--output`、
  `--generate`/`--build`/`--compile`/`--create` は
  両プロファイルを名指し（推測しない）、`--inputs`/
  `--source-path`/`--script`/`--hint-source`、
  `--cfg`/`--ini`/`--config-path`/`--ignore-config`→
  `--no-config`、`--project`/`--manifest`、
  `--check-only`/`--test`/`--self-test`/`--doctor`/
  `--lint-only`/`--dryrun`→`--check`、`--inplace`、
  `--force-overwrite`/`--clobber`/`--no-clobber`、
  `--create-dirs`/`--mkdir`/`--parents`（出力
  ディレクトリは自動作成される旨。実測で確認）、
  `--copy`、診断 `--show-warnings`/`--hide-warnings`/
  `--suppress-warnings`/`--warning-level`/
  `--max-warnings`/`--diagnostic-format`/
  `--json-diagnostics`/`--diagnostics-json`/
  `--diag-format`/`--sarif`/`--xml`/`--warnings-only`/
  `--errors-only`/`--summary`/`--summary-only`/
  `--detailed`/`--brief`/`--human-readable`/
  `--message`/`--messages`/`--stderr`、参照・
  チェックサム・帯・stab `--references`/
  `--show-references`→`--list-references`、
  `--unused-glyphs`/`--unused`、`--fix-checksum`/
  `--checksum-mismatch`、`--band-size`→
  `--selector-band`、`--host`/`--coexist`/
  `--relocate`/`--forbid`、プロファイル名フラグ
  `--edit-existing`→modify、`--from-scratch`→
  standalone、テーブル操作 `--table`/`--tables`/
  `--table-tag`/`--drop-table`/`--keep-table`/
  `--remove-table`/`--strip`/`--strip-hints`/
  `--strip-tables`/`--prune`/`--normalize`/
  `--sort-glyphs`/`--sort-tables`/`--table-order`/
  `--recalculate`/`--update-checksums`/`--fix`/
  `--repair`。
- 列挙: `--profile edit-existing`→`modify`、
  `create-new-font`/`generate-new-font`/
  `synthesize-new`→`standalone`、`automatic`/
  `auto-mode`→`auto`、`default` は既定の `auto` を
  名指し、`build-font`/`compile-font`/`make-font` は
  両プロファイルを名指し、`in-place`/`inplace` は
  modify と入力不上書きを名指し、`overwrite-font`/
  `replace-font`/`keep-font`/`append-font` は
  `--mode` の区別である旨、`--format json-document`/
  `json-output`/`json-result`/`machine-output`/
  `structured-json`/`object`→`json`、`text-output`/
  `plain-output`/`human-output`/`console-output`/
  `terminal-output`/`structured-text`→`text`、
  `both`/`all`/`readable` は両形式を名指し、
  `array`/`list`/`lines`/`line-delimited` は
  1オブジェクト形式との別を名指し、`none`/`default`/
  `auto` は既定の `text` を名指し、`--mode
  append-and-keep`/`merge-existing`/
  `append-to-existing`/`add-new`/`insert-new`/
  `combine`/`union`→`keep-append`、`both`/`none`/
  `default`/`auto` は既定の `keep-append` を名指し、
  `fresh`/`clean`/`reset`/`clear`/`drop`/`remove`/
  `delete`/`strip` は両モードを名指し（推測しない）、
  `--stab-host-time moving`/`shifting`/`move-host`/
  `shift-host`/`allow-host`→`relocate`、
  `fail-on-coexist`/`error-if-coexist`→`forbid`、
  `both`/`none`/`default`/`auto` は既定の `forbid` を
  名指し、`drop`/`remove`/`delete`/`clear`/`reset`
  は両モードを名指し。
- `--selector-band 20khz`/`20mhz`/`20ghz`/`20min`/
  `20sec`/`20msec`/`20us`/`20ns`/`20kg`/`20lb`/
  `20oz`/`20km`/`20ft`/`20yd`/`20mi`/`20ml`/`20db`/
  `20rpm`/`20fps`/`20h`/`20g`/`20m`/`20l`/`20x` 等に
  funits でありその単位ではない旨（数値は推測して
  提案しない）、`1/2` は分数、`20-30` は範囲、
  `20:2` は比であり単一の整数幅である旨、`zero` は
  `0` を名指し。
- 無関係な `--bogus`、`--format yaml`、`--mode
  preserve`/`retain`、`--stab-host-time keep`/
  `ignore`、`--selector-band twenty` は従来文面。

### 設定TOML（cli_config.py）

- 存在しない設定をトップレベル・`[modify]` 両方で
  名指し（共有ヘルパー `_absent_setting_hint` に上記
  CLI と同水準の230件を追加。`output_path`/
  `references` は水準別の既存文面のまま）:
  対象グリフ・メトリクス・テーブル・可変フォント・
  形式・メタデータ・スタイル・グリフ集合・レイアウト・
  ヒンティング内部・実行・出力・入力・設定・診断・
  参照・チェックサム・帯・stab・プロファイル・
  テーブル操作の各設定。トップレベルでは
  `math`/`mort`/`feat`/`diag_format`（従来 `format` と
  誤誘導）/`export_font`/`new_font`（同
  `outline_font`）/`check_mode`（同 `check`）、
  `[modify]` では `glyph_names`/`glyph_id`（同
  `glyphs`）/`code_point`（同 `components`）/
  `inputs`（同 `input`）/`code`/`move`（同 `mode`）/
  `referencing_glyphs`/`checksum_mismatch`（同
  opt-in／チェックサムキー）が誤誘導だった。
  `remove_glyphs` は `[modify]` の既存 opt-in 文面を
  優先し、トップレベルだけ具体化した。
- `[modify.components]`: `morx`/`mort`/`feat`/`dsig`/
  `hvar`/`mvar` にコンポーネントモードがない旨
  （従来は許可一覧のみ）。
- `[[modify.glyphs]]` 項目: メトリクス
  （`advance`/`width`/`lsb`/`rsb`/`advance_width`/
  `left_side_bearing`/`right_side_bearing`/
  `advanceWidth`）・`kerning`/`anchors`・
  `components`/`layer`/`master` 系・表示／エディタ／
  メタデータ・`hint`/`instructions`・輪郭欄
  （`outline`/`contours`/`points`/`x`/`y`/`onCurve`）
  は属する場所を名指し（従来は許可一覧のみ）。
  報告するキーはソート順の先頭未知キーで、従来の
  `_unknown` と同じ優先順位。
- 列挙はCLIと同水準。加えてコンポーネントの
  `append-and-keep`/`merge-existing` 等→
  `keep-append`、gasp の `append-new`/`keep-existing`/
  `merge-in`/`append-merge`/`append-and-keep` 等は
  gasp に keep-append がない旨（従来は素の文面）、
  gasp の `fresh` 系も同様。`json-doc`/`automatic`/
  `auto-mode`/`default`（profile）は設定側では既に
  改名提案が出ていたため触れていない。`none` は
  既存のキー除去案内のまま。
- 引用符付き整数の `"20khz"`/`"20kg"` 等に funits で
  ありその単位ではない旨、`"1/2"`/`"20-30"`/`"20:2"`
  に単一整数である旨、`"zero"` に `0` を名指し
  （`_int_hint` 経由で gid 等にも同じ）。

### 輪郭JSON（outline_input.py）

- トップレベル: 件数（`glyphCount`/`numGlyphs`/
  `contourCount`/`pointCount`、導出される旨）、
  メトリクス（`advanceWidths`/`ascender`/`descender`/
  `capHeight`/`xHeight`/`metrics`）、単位・尺度
  （`emSize`/`ppem`/`dpi`/`resolution`/`scale`/
  `transform`/`matrix`、UPEM固定で再尺度しない旨）、
  `hinting`/`instructions`/`hints`（ソース由来）、
  メタデータ・名前一覧（`font`/`family`/`schema`/
  `spec`/`comment`/`notes`/`description`/`designer`/
  `manufacturer`/`createdAt`/`updatedAt`/
  `sourceFile`/`sourceFont`/`inputFont`/`outlineFont`/
  `names`/`glyphIds`/`glyphMap`/`charMap`）、
  `kerningPairs`/`ligatures`/`tables` も名指し
  （従来は汎用の除去案内のみ）。
- アイテム: メトリクス（`leftSideBearing`/
  `rightSideBearing`/`advanceHeight`/
  `verticalAdvance`/`ascender`/`descender`/
  `capHeight`/`xHeight`）、`codePoint`/`char`/
  `character`、境界（`boundingBox`/`xMin`/`xMax`/
  `yMin`/`yMax`/`xmin`/`xmax`/`ymin`/`ymax`、導出
  される旨）、複合（`composite`/`baseGlyph`/
  `references`、compose で定義する旨）、変換・巻き
  方向（`transform`/`matrix`/`scale`/`rotate`/
  `translate`/`skew`/`flip`/`mirror`/`reverse`/
  `winding`/`fillRule`/`evenOdd`/`closed`/`open`/
  `startPoint`/`endPoint`/`originX`/`originY`/
  `phantomPoints`）、`hinting` も名指し。
- 頂点: 真偽値の種別欄 `anchor`/`control`/`cusp`/
  `inflection`/`extreme`/`bezier`/`spline`/
  `implicit`/`explicit`/`phantom`/`interpolated`/
  `touch`/`hinted`/`unhinted` は曲線上かどうかを
  言っていない旨と明示を名指し（`corner` と同じ。
  `anchor`/`control` を真偽へ誘導はしない）。種別語
  `bezier`/`spline`/`arc`/`circle`/`ellipse`/`rect`/
  `polygon`/`polyline`/`lineto`/`curveto`/`quadto`/
  `moveto`/`closepath`/`horizontal`/`vertical`/
  `hline`/`vline`/`hvline`/`vhline`/`implicit`/
  `explicit`/`phantom`/`interpolated`/`touch`/
  `hinted`/`unhinted` も同様（`type` 欄でも
  `onCurve` の値でも。配列頂点 `[x, y, "bezier"]`
  等の部分集合も）。
- 座標文字列 `"10khz"`/`"10kg"`/`"10m"` 等に funits
  でありその単位ではない旨、`"1/2"`/`"10-20"`/
  `"10:2"` に単一整数である旨、`"zero"` に `0` を
  名指し。
- 輪郭が `{"paths": [...]}`/`{"outlines": [...]}`/
  `{"shapes": [...]}`/`{"list": [...]}`/
  `{"array": [...]}`/`{"value": [...]}`/
  `{"values": [...]}`/`{"content": [...]}`/
  `{"body": [...]}`/`{"contours": [...]}` の包み
  （`closed` 付き含む）の場合、包みの除去を名指し。
  `{"path": "M0 0 ..."}`/`outline`/`commands`/`data`
  の SVG パス文字列は頂点への変換を名指し。

不採用:

- `--mode preserve`/`retain`、`--stab-host-time keep`/
  `ignore` 等の同義語: compiler143〜149の判断どおり
  両義のため入れていない（従来文面、テストで固定）。
  `fresh`/`drop` 系は両モードの名指しに留めた。
- `--format yaml` への具体ヒント: compiler148で従来
  文面と固定したため入れていない（`--xml`/`--sarif`
  は診断形式の不在として名指しした）。
- `anchor`/`control` の真偽値欄を `onCurve` の真偽へ
  誘導すること: エクスポータにより意味が割れるため
  明示の名指しに留めた（compiler147〜149と同じ）。
- 数詞 `twenty` 等: `zero` 以外は開いた集合になるため
  入れていない（従来文面、テストで固定）。
- 短縮形の追加: compiler149の判断どおり意味が割れる
  ため入れていない。
- 空値CLIオプション（`--output=` 等）: compiler140までの
  判断待ち項目のため触れていない。

## 性能（結果不変・旧版複写との交互A/B実測）

1. `_references_hint`（truesharp.py、TH073の次手案内）:
   グリフ件数・removable gid・解消不可件数／種別を
   3走査で集めていた。1走査に融合した（removable の
   順序・種別集合・文面は同一）。
2. `_print_reference_listing`（同、`--list-references`
   一覧）: removable gid を本文走査の後に再走査して
   いた。本文走査内で集めるよう変更した（出力は同一）。
3. `_glyph_name_suggestions` の `unique_best`（同）:
   `max()` と勝者リストで2走査していた。最良値・
   勝者・同点フラグを1走査で追うよう変更した
   （同点・空行の例外含め同一）。
4. `_fast_contour`（outline_input.py、輪郭変換）:
   非正準の欄順は値タプルを作って添字で引く汎用形
   だった。5つの欄順それぞれの内包表記で値を直接
   束縛するよう変更した（落とす頂点は同一で、短い
   結果は従来どおり None）。
5. `cli_config._unknown` と outline `_field_detail`:
   ループ不変の正規化キーを許可名／未知キーごとに
   再計算していた。ホイストした（提案・順序は同一）。

旧版は作業開始時点の複写。新旧を交互に実行し中央値で
比較した。並行負荷で壁時計が大きく振れるため、計時は
プロセスCPU時間（`time.process_time`）である。結果の
同一性は各ケースで戻り値の repr の SHA-256（先頭16桁）
一致を確認した。

| 形 | 旧 中央値 | 新 中央値 | 結果 |
|---|---|---|---|
| 参照ヒント 2,588件 | 0.459ms | 0.410ms | 同一 |
| 参照ヒント 少件数（貼り付け） | 0.008ms | 0.007ms | 同一 |
| 参照一覧 2,588件 | 3.325ms | 3.242ms | 同一 |
| 参照件数 2,588件（不変） | 1.569ms | 1.565ms | 同一 |
| 名前提案 大規模正規化 3,000×3,000 | 12.924ms | 9.822ms | 同一 |
| 名前提案 90×90 | 27.047ms | 26.925ms | 同一 |
| 名前提案 20×20 | 5.094ms | 5.104ms | 同一 |
| 輪郭変換 正準順 10,000頂点 | 3.068ms | 3.080ms | 同一 |
| 輪郭変換 y/x/onCurve 10,000頂点 | 5.081ms | 4.164ms | 同一 |
| 輪郭変換 onCurve/x/y 10,000頂点 | 4.872ms | 4.064ms | 同一 |
| 輪郭変換 onCurve/y/x 10,000頂点 | 4.829ms | 4.032ms | 同一 |
| 輪郭変換 x/onCurve/y 10,000頂点 | 4.973ms | 4.132ms | 同一 |
| 輪郭変換 y/onCurve/x 10,000頂点 | 4.905ms | 4.121ms | 同一 |
| 輪郭変換 順序違い・範囲外含む | 4.919ms | 4.134ms | 同一 |
| 設定 `_unknown` ×200 | 9.421ms | 7.969ms | 同一 |
| 輪郭 `_field_detail` 未知23件 | 0.189ms | 0.183ms | 同一 |
| 輪郭 `_field_detail` 未知1件 | 0.010ms | 0.011ms | 同一 |

悪化／同等の形も正直に記録する。名前提案20×20と
正準順の輪郭変換（不変経路）は同等〜僅かに遅い範囲で、
`_field_detail` 未知1件も同等である。等価性は別途、
参照件数／ヒント／一覧はカテゴリ重複・欠落・tuple等を
含む500件、輪郭変換は全欄順・型違い・範囲外・混在順を
含む600件、名前提案は同点・数字のみ・不変条件200件、
`_unknown`/`_field_detail` は300件で旧アルゴリズムと
照合し不一致0を確認した。

なお次の形も試したが勝たなかったため戻した。いずれも
実測であり、性能保証の宣言ではない。他入力形状は
未測定。

- `_reference_counts` の1走査融合（removable・カテゴリ・
  グリフ件数）: 参照2,588件で旧1.487ms対新1.566msと
  遅かった。removable だけ内包表記に残す形
  （1.542ms）も、カテゴリだけ融合する形（1.535ms）も
  勝たなかったため、compiler149の形に戻した。
  `_references_hint` と一覧表示の融合は上表のとおり
  勝ったため残した。

## テスト

- 新規 `test_compiler150_cli_d.py` **392/392 PASS**
  （上記ヒント、素の文面維持、参照件数／ヒント／一覧
  等価性500件、名前提案の同点・数字のみ・不変条件
  200件、輪郭変換等価性600件、`_unknown`/
  `_field_detail` 等価性300件、終了コード、正常入力
  バイトのSHA-256固定:
  hello／standalone-H／modify hint-H／空）。
- 既存の関連スイートも実行し全PASS:
  compiler142〜149 cli_d（80/61/70/69/80/100/164/245件）、
  `test_cli.py` 60/60、`test_outline_cli.py` 38/38。
  統合回帰・受け入れは統合担当の範囲。

## 申し送り

- TH001等の表示残費用は diag 側 `contextual_hint` の
  ソース全体走査（compiler143〜149申し送りのまま）。
- 空値CLIオプション等、compiler140までの判断待ち
  項目には触れていない。
