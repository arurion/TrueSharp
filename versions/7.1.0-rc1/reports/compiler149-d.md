# compiler149 系統D報告（診断・CLI使い勝手と性能）

beta2保守モード。能動的FAIL掘りはしていない。
compiler148までの系統D（未知フラグ・設定キー・列挙同義語・
値欠落・`px/py`・名前提案の長さバケット等）と重複しない範囲で、
受理範囲・診断コード・終了コード・生成バイトは不変。
版番号は上げていない。
GA・凍結・完了・性能保証の宣言ではない。

編集範囲: `truesharp.py`、`cli_config.py`、`outline_input.py`、
新規 `test_compiler149_cli_d.py`、本報告のみ。
`diag_catalog.py`・`docs/`・`examples/`・README・統合報告・
STATUSには触っていない。

## 具体ヒント改善（いずれも変更前に実測で素の文面／誤誘導を確認）

### CLI引数（truesharp.py）

- 誤誘導の差し替え: `--skip-check`→チェックを切るフラグは
  ない（従来は正反対の `--check`）、`--source-font`→
  両フォント入力の別（従来は `--outline-font`）、
  `--output-name`→出力パスとフォント名の別（従来は
  `--output`）、`--sort`→不在（従来は `--format`）、
  `--order`/`--modified`/`--gasp-mode`→不在／
  `[modify.components]`（従来は `--mode`）、`--prefix`/
  `--filter`→不在／`[[modify.glyphs]]`（従来は
  `--profile`）、`--selection`→同（従来は
  `--selector-band`）。
- 存在しない設定・別名: 対象グリフ
  `--glyph-name`/`--unicode`/`--codepoint`/`--gid`→
  `[[modify.glyphs]]`、メトリクス `--advance-width`/
  `--lsb`/`--rsb`/`--line-gap`/`--line-height`/
  `--baseline`/`--capheight`/`--xheight`（ソースの
  `metrics()`）、コンポーネント `--fpgm`/`--prep`/
  `--cvt`/`--component`/`--components-mode`→
  `[modify.components]`、`--hinting-mode`/
  `--instruction-mode` は `--mode` と
  `[modify.components]` の別を名指し（推測しない）、
  `--band-half-width`→`--selector-band`、`--host-time`→
  `--stab-host-time`、`--no-validate`/`--validate-font`/
  `--ignore-errors`、`--list-glyphs`/`--dump`/
  `--inspect`/`--info`/`--about`/`--license`、テーブル
  `--os2`/`--head`/`--name-table`/`--post`/`--cmap`/
  `--maxp`/`--hmtx`/`--glyf`/`--loca`/`--kern`/
  `--gpos`/`--gsub`（コンポーネントモードがあるのは
  fpgm/prep/cvt/glyph_instr/gasp のみ）、可変フォント・
  形式 `--variable-font`/`--instances`/`--axes`/`--axis`/
  `--designspace`/`--ufo`/`--opentype`/`--truetype`/
  `--cff`/`--type1`/`--postscript`/`--svg`/`--colr`/
  `--bitmap`/`--color-font`/`--emoji`、フォント入力
  `--glyphs-file`/`--target-font`/`--donor-font`/
  `--reference-font`→両入力の別、`--metrics-font`/
  `--copy-metrics`/`--copy-kerning`（輪郭のみ借用）、
  `--remove-hints`/`--clear-hints`→`--mode replace`、
  `--deterministic`/`--reproducible`/`--timestamp`/
  `--seed`、メタデータ・スタイル `--font-name`/
  `--subfamily`/`--italic`/`--bold`/`--oblique`/
  `--condensed`/`--expanded`/`--width-class`/
  `--weight-class`/`--vendor`/`--vendor-id`/
  `--author-name`/`--embedding`/`--panose`/
  `--unicode-range`/`--codepage`/`--code-page`、
  `--install`/`--uninstall`/`--preview`/`--render`/
  `--sample`、グリフ集合・順序 `--glyph-order`/
  `--reorder`/`--rename-glyphs`/`--suffix`/`--exclude`/
  `--exclude-glyphs`/`--include-glyphs`/`--only`/
  `--range`/`--subset-file`/`--unicodes`/`--text-file`→
  `[[modify.glyphs]]`、レイアウト `--layout-features`/
  `--ligature`/`--substitution`/`--positioning`/
  `--anchors`、一括・JSON `--batch`/`--recursive`/
  `--glob`（ソースは1件）/`--compress`/`--compression`/
  `--minify`/`--pretty`/`--indent`/`--sort-keys`/
  `--yaml`。
- 列挙: `--profile hint-font`/`hint-existing`/
  `patch-font`/`edit-font`→`modify`、`synthesize-font`/
  `generate-new`/`create-new`→`standalone`、
  `--format json-object`→`json`、`text-plain`→`text`、
  `plain-json`/`diagnostic`/`diagnostics` は両形式を
  名指し、`nd-json` は NDJSON がない旨（従来は `json`
  への改名提案で、フレーミングが違う）、`--mode
  append-new`/`keep-existing`/`merge-in`/
  `append-merge`→`keep-append`、`replace-existing`/
  `overwrite-existing`/`replace-instructions`→
  `replace`、`--stab-host-time move-aside`/
  `shift-aside`/`allow-coexist`/`coexist-allow`→
  `relocate`、`forbid-coexist`/`reject-coexist`/
  `error-on-coexist`→`forbid`。
- `--selector-band 20deg`/`20rad`/`20s`/`20ms`/`20hz`/
  `20dpi`/`20fr` 等に funits でありその単位ではない旨
  （数値は推測して提案しない）、`true`/`false`/`yes`/
  `no`/`on` に整数か `none` である旨。
- 無関係な `--bogus`、`--format yaml`、`--mode preserve`、
  `--stab-host-time keep` は従来文面。

### 設定TOML（cli_config.py）

- 存在しない設定をトップレベル・`[modify]` 両方で
  名指し（共有ヘルパー `_absent_setting_hint` に上記
  CLI と同水準の項目を追加）: 対象グリフ・メトリクス・
  テーブル・可変フォント・形式・メタデータ・スタイル・
  グリフ集合・レイアウト・一括の各設定。トップレベルでは
  `skip_check`（従来 `check` と誤誘導）/`reproducible`
  （同 `profile`）/`sort`（同 `format`）/`prefix`
  （同 `profile`）/`color_font`（同 `outline_font`）、
  `[modify]` では `glyph_name`（同 `glyphs`）/
  `codepoint`（同 `components`）/`list_glyphs`/
  `inspect`（同 `input`）/`glyf`/`gpos`（同 `glyphs`）/
  `modified`/`order`（同 `mode`）/`condensed`/`compress`
  （同 `components`）が誤誘導だった。
- 水準別の文面: `fpgm`/`prep`/`cvt`/`gasp_mode`/
  `component`/`components_mode`→`[modify.components]`
  （`[modify]` の `gasp_mode`/`components_mode` は従来
  `mode`/`components` と誤誘導）、`band_half_width`→
  `modify.selector_band`、`host_time`→
  `modify.stab_host_time`（`[modify]` では従来
  `stab_host_time` と誤誘導に近い提案のみ）、
  `source_font`/`target_font`/`donor_font`/
  `reference_font`→両フォント入力の別（トップレベルは
  従来 `outline_font` と誤誘導）、`glyphs_file`
  （`[modify]`、従来 `glyphs` と誤誘導）、
  `metrics_font`、`output_name`（両水準とも従来
  `output` と誤誘導で、フォント名の意図を潰していた）。
- `[modify.components]`: `cff`/`cff2`/`colr`/`cpal`/
  `sbix`/`cbdt`/`ebdt`/`eblc`/`svg`/`meta`/`stat`/
  `gdef`/`base`/`jstf`/`math`/`vhea`/`vmtx`/`vert`/
  `vrt2`/`ltsh`/`vdmx` にコンポーネントモードがない旨
  （従来は許可一覧のみ）。
- 列挙はCLIと同水準。加えてコンポーネントの
  `append-new`→`keep-append`、`replace-existing`→
  `replace`（gasp 含む）。
- 引用符付き整数の `"20deg"`/`"20hz"` 等に funits で
  ありその単位ではない旨（`_int_hint` 経由で gid 等にも
  同じ）。

### 輪郭JSON（outline_input.py）

- 既に存在するフィールドへの改名提案を止めた
  （`_field_detail`）: `unitsPerEm` の傍らの `units`、
  `contours` の傍らの `outline`/`points`/`coords`/
  `color`（編集距離で `contours` と提案）、`x` の傍らの
  `X` 等。改名しても重複するだけで、対象フィールドが
  欠けている場合の提案（`X` のみの頂点、`points` のみの
  アイテム）は従来どおり。
- トップレベル: `glyphNames` は従来、編集距離で
  「did you mean 'glyphs'?」と改名を提案しており、そのまま
  改名するとグリフ項目が置き換わった。提案を止め、除去を
  名指し。メタデータ（`version`/`format`/`name`/
  `familyName`/`fontName`/`metadata`/`source`/
  `generator`/`created`/`modified`/`copyright`/
  `license`/`author`/`vendor`/`order`）、
  `kerning`/`anchors`/`layers`/`masters`/`components`/
  `cmap`/`post`/`head`/`OS2`、`advanceWidth` も名指し
  （従来は汎用の除去案内のみ）。
- アイテム: `masters` は `layer` 系と同じく含まれない旨、
  2つ目の輪郭フィールド（`outline`/`outlines`/`points`/
  `paths`/`segments`/`nodes`/`shape`/`coords`/
  `coordinates`）は既に `contours` がある旨、`height` は
  輪郭から導出される旨、表示（`color`/`fill`/`stroke`/
  `opacity`）・エディタ状態（`visible`/`locked`）・
  メタデータ（`note`/`comment`/`id`/`index`/`order`/
  `group`/`groups`/`tags`/`category`/`script`/
  `language`）・`direction`/`vertical`/`horizontal`/
  `origin`/`phantom`・`hint`/`hints`/`instructions`
  （ソース由来）も名指し（従来は汎用の除去案内／
  `color` は `contours` への改名提案）。
- 頂点: `w`/`depth` に輪郭は2Dで置き場がない旨
  （`z` と同じ。従来は汎用の除去案内のみ）、
  `pressure`/`tilt`/`angle`/`radius` は含まれない旨。
  真偽値の種別欄 `tangent`/`endpoint`/`start`/`end`/
  `close`/`closed`/`sharp`/`round` は曲線上かどうかを
  言っていない旨と明示を名指し（`corner` と同じ）。
  真偽値の役割欄 `controlPoint`/`isControl`/`offPoint`
  が真なら `"onCurve": false`、`anchorPoint`/`isAnchor`/
  `onPoint`/`linePoint` が真なら `"onCurve": true` を
  名指しし、偽の場合と `handle`/`curvePoint` は明示を
  名指し（推測して真偽にはしない）。種別欄
  `nodeType`/`ptype`/`role` は `type` と同じく読む。
  種別語 `closed`/`sharp`/`round`/`cusp`/`inflection`/
  `extreme`/`point`/`node`/`vertex`/`segment`/`path`/
  `contour` は曲線上かどうかを言っていない旨と明示を
  名指し（`type` 欄でも `onCurve` の値でも。`start`/`end`
  も `onCurve` の値で。`onCurve: "qcurve"` は `true` を
  名指し）。
- 座標文字列 `"10deg"`/`"10hz"` 等に funits でありその
  単位ではない旨を名指し。
- 輪郭が `{"data": [...]}`/`{"items": [...]}`/
  `{"children": [...]}`/`{"elements": [...]}`/
  `{"geometry": [...]}`/`{"commands": [...]}` の包み
  （`closed` 付き含む）の場合、包みの除去を名指し。
  `{"d": "M0 0 ..."}`/`pathData`/`svg` の SVG パス文字列は
  頂点への変換を名指し。
- 配列頂点 `[x, y, "start"]` 等の種別語にオブジェクト形と
  明示を名指し、`[x, y, "move"]` は `true` を名指し。
  コードはTH070のまま。

不採用:

- `--mode preserve`/`retain`、`--stab-host-time keep`/
  `ignore` 等の同義語: compiler143〜148の判断どおり
  両義のため入れていない（従来文面、テストで固定）。
- `--format yaml` への具体ヒント: compiler148で従来
  文面と固定したため入れていない。
- `sharp`/`round`/`handle` を `onCurve: true` へ誘導する
  こと: エクスポータにより意味が割れるため明示の名指しに
  留めた（compiler147/148の `anchor`/`control`/`corner`
  と同じ）。役割欄の偽値も同様。
- 短縮形 `-a`/`-b`/`-e`/`-g`/`-k`/`-x` 等: auto/append、
  band/backup、export/encoding、glyph、keep、extract の
  ように意味が割れるため入れていない（実測ではいずれも
  素の文面）。
- 空値CLIオプション（`--output=` 等）: compiler140までの
  判断待ち項目のため触れていない。

## 性能（結果不変・旧版複写との交互A/B実測）

1. `_reference_counts`（truesharp.py、参照一覧・要約の
   件数集計）: removable な参照辞書のリストを作ってから
   gid を取り直していた。gid のリストを直接集め、
   カテゴリが最大1件のリストでは `sorted(set(...))` を
   省くよう変更した（1件以下は既にソート済み重複なしと
   同一。カテゴリの挿入順も同一）。
2. `_glyphs_snippet`（同、貼り付け用対象リスト）:
   gid ごとにヘッダ付き文字列を作っていた。ヘッダは
   区切りとして join するよう変更した（空リスト含め
   同一文字列）。
3. `_caret_line`（同、診断のキャレット）: 非ASCII行で
   文字ごとに `unicodedata` を2回呼んでいた。文字の
   セル幅はプロセス内で不変のため、上限付きキャッシュ
   （4096文字）で引くよう変更した。タブ幅は列依存のため
   キャッシュしない。ASCII行は従来どおり。
4. `cli_config.load` の `[[modify.glyphs]]` 変換:
   異種混在リスト（単一キーと複合エントリの混在等）は
   全体走査3本がすべて外れてから項目ごとのループに
   落ちていた。先頭8件で全体走査が必ず外れることが
   確定する形は走査を省き、複合エントリは項目ループ内で
   直接変換するよう変更した（正準キー順も同一。不正な
   エントリは従来の一般経路が同じ文面・同じ位置で
   報告する）。同種リストは従来の全体走査のまま。

旧版は作業開始時点の複写。新旧を交互に実行し中央値で
比較した。並行負荷で壁時計が大きく振れるため、計時は
プロセスCPU時間（`time.process_time`）である。結果の
同一性は各ケースで戻り値の repr の SHA-256（先頭16桁）
一致を確認した。設定読み込みは TOML パースが大半を占める
ため、差は検証部分に対してのものである。

| 形 | 旧 中央値 | 新 中央値 | 結果 |
|---|---|---|---|
| 参照件数 2,588件 | 1.556ms | 1.419ms | 同一 |
| 参照件数 20件 | 0.014ms | 0.014ms | 同一 |
| 対象リスト 5,000 gid | 0.974ms | 0.852ms | 同一 |
| 対象リスト 20 gid | 0.010ms | 0.009ms | 同一 |
| キャレット 日本語・同字反復 5,000字 | 0.650ms | 0.484ms | 同一 |
| キャレット 日本語・全字相異 5,000字 | 0.656ms | 0.817ms | 同一 |
| キャレット ASCII 5,000字 | 0.002ms | 0.002ms | 同一 |
| 設定 異種混在 10,000項目 | 124.898ms | 120.776ms | 同一 |
| 設定 複合異種混在 10,000項目 | 222.767ms | 195.068ms | 同一 |
| 設定 unicodeのみ 10,000項目 | 107.562ms | 107.437ms | 同一 |
| 設定 複合同種 10,000項目 | 156.908ms | 159.585ms | 同一 |

悪化した形も正直に記録する。キャレットは全字相異の
行ではキャッシュ参照の分だけ遅い範囲である（同字反復・
複数診断での再利用が勝つ形）。設定の複合同種リストは
先頭サンプル判定の分だけ僅かに遅い範囲で、unicodeのみ
は同等である。等価性は別途、参照件数はカテゴリ重複・
欠落・tuple・gid欠落等を含む500件、対象リストは300件、
キャレットはタブ・結合文字・全角を含む1,200件、設定
グリフは異種混在・不正値・未知キーを含む300件で旧版／
旧アルゴリズムと照合し不一致0を確認した。

なお次の形も試したが勝たなかったため戻した。いずれも
実測であり、性能保証の宣言ではない。他入力形状は
未測定。

- `_line_col` の行頭プレフィックスを `isascii()` で
  判定してデコードを省く形: ASCII長行2,000位置で
  旧28.672ms対新34.069ms、日本語長行で旧165.343ms対
  新182.086msと遅かった（スライス複写が支配的で、
  走査が増えるだけだった）。正規表現で非ASCIIバイトを
  探す形はさらに遅かった。
- `_references_hint` のリスト構築を件数・集合に変える形:
  参照2,588件で旧0.438ms対新0.457msと勝たなかった
  （compiler148の単一走査化と同じ判断）。
- `_glyph_name_suggestions` の正規化・数字除去を
  `str.translate` 化する形: 5,000名で旧5.755ms対
  新9.966ms／旧7.755ms対新8.642msと遅かった。
- 設定グリフの全体走査を汎用ループへ置き換える形:
  同種リストの内包表記に勝たなかったため、同種は
  従来走査を残し異種混在だけを対象にした。

## テスト

- 新規 `test_compiler149_cli_d.py` **245/245 PASS**
  （上記ヒント、素の文面維持、参照件数等価性500件、
  対象リスト等価性300件、キャレット等価性1,200件、
  設定グリフ等価性200件＋不正診断2件、終了コード、
  正常入力バイトのSHA-256固定:
  hello／standalone-H／modify hint-H／空）。
- 既存の関連スイートも実行し全PASS:
  compiler142〜148 cli_d（80/61/70/69/80/100/164件）、
  `test_cli.py` 60/60、`test_outline_cli.py` 38/38。
  統合回帰・受け入れは統合担当の範囲。

## 申し送り

- TH001等の表示残費用は diag 側 `contextual_hint` の
  ソース全体走査（compiler143〜148申し送りのまま）。
- 空値CLIオプション等、compiler140までの判断待ち
  項目には触れていない。
