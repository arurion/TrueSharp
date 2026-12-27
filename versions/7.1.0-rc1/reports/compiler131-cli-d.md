# compiler131 系統D（診断・CLI使い勝手）

beta2保守モード。実使用で踏みやすい場面（設定ファイルと
輪郭入力の書き間違い）について、診断が「規則は言うが直し方を
言わない」箇所を、編集範囲 `cli_config.py` / `outline_input.py`
と新規 `test_compiler131_cli_d.py` のみで改善した。
`truesharp.py` / `diag_catalog.py` は不触（申し送りは末尾）。
版番号は上げていない。GA・凍結・完了宣言ではない。

## 見つけた摩擦と対処

### 設定ファイル（cli_config.py、終了コード2のまま）

- 列挙値の近接ミスに候補提示が無かった:
  `mode = "keep_append"`（CLIフラグ式の下線）、`format = "JSON"`、
  `format = " json "`、`profile = "modfy"`、`mode = "keep"`。
  大小・`_`/`-`・前後空白・一意な接頭辞・一文字違いを認識して
  `did you mean 'keep-append'?` 等を付ける。無関係な値
  （`format = "yaml"`）には候補を付けず従来文面のまま。
  `gasp = "keep-append"` は候補でなく「gasp supports only
  keep/replace」と理由を言う。列挙キーの型違い
  （`profile = 123`）も選択肢を列挙するようになった。
- 引用符付き・型違いスカラに具体策が無かった:
  `check = "true"` → `write true without quotes`、`check = 1` →
  `write true`、`selector_band = "20"` / `20.0`、
  `gid = "42"`、`unicode = "H"` → `write unicode = 72 (0x48)`、
  `unicode = "U+0048"` も同様。範囲外・サロゲートは
  `code points run 0..0x10FFFF, excluding surrogates
  0xD800..0xDFFF` を付記。なお `check = "yes"` の文面は
  test_compiler125 が完全一致で固定しているため意図的に
  従来どおり（true/false は既に文面にある）。
- キーの置き場所違いの案内が片方向だった:
  `[modify]` 内の `profile` / `outline-json` / `check` 等は
  「トップレベルキー（[modify] 見出しの前）」と案内。
  `[Modify]` は「表名は小文字 [modify]」。トップレベルの
  `input_font` は従来 edit distance で誤って `outline_font` を
  提案していたが、「[modify] の modify.input」と正しく案内。
  トップレベルの `stab-host-time`（ハイフン式）も
  `modify.stab_host_time` へ案内。`[modify.components]` 内の
  `mode` は `modify.mode` へ。`[[modify.glyphs]]` の
  `codepoint` / `char` / `glyph_name` 等の別名は
  `unicode` / `name` を提案（edit distance では出ない）。
- `[modify.glyphs]` 単一テーブルは「二重括弧
  [[modify.glyphs]] を各エントリに」と明示。空配列は
  「消すかエントリを足す」。`[output]` テーブル形式は
  「plain string, not a table」。
- UTF-8 BOM付き設定（Windowsエディタ）が
  `invalid TOML: Invalid statement (at line 1, column 1)` で
  弾かれていた。ソースと同様に単一BOMを許容する
  （`declared_format` も同じ経路で、形式宣言による
  エラー整形も一致）。二重BOMは従来どおりエラー。
  受理範囲の拡大はこのBOMのみ。

### 輪郭入力（outline_input.py、THコード・終了コード1のまま）

- フィールド集合エラーが「got [...]」だけで、不足と余分を
  利用者が目で差分していた。`missing: unitsPerEm;
  unexpected: 'units_per_em' (did you mean 'unitsPerEm'?)` の
  ように両側を名指しする（トップレベル・グリフ項目・頂点）。
  `advance` のような余分項目も名指しされる。
- 頂点エラーに位置が無かった（数千頂点のJSONで特定不能）。
  `at contour 0 point 0: x must be an integer (funits), got
  float 10.5; round or rescale in the exporter...` のように
  輪郭/頂点番号と、浮動小数座標・`onCurve: 1`・
  `onCurve: "true"`・`on_curve` といった書き手側の典型形
  ごとの直し方を言う。座標の int16 超過（TH063）にも
  輪郭/頂点番号、個数超過には実数（輪郭数・点数）を付記。
- 輪郭でない形への文面が誤っていた: 輪郭がオブジェクトだと
  「empty contour is a schema violation」と言っていたが、
  「contour 0 must be a list of vertices, got object」に修正。
  頂点が配列 `[0,0,true]` ならオブジェクト形を提示。
  `glyphs` が配列なら名前キーオブジェクトの例を提示。
  `unitsPerEm: "2048"` / `2048.0` は換算の話でなく
  「write 2048 without quotes / decimal point」。
  空ファイルは `outline JSON is malformed: file is empty`。
- 入力の取り違え: フォントを `--outline-json` に渡すと
  「not valid UTF-8」、JSONを `--outline-font` に渡すと
  `sfnt version b'{"un'` としか出なかった。どちらも
  もう一方のフラグを名指しする。空の輪郭フォントも明示。
- 複合グリフへの輪郭項目（TH072）と、post名/cmap不一致の
  曖昧解決（TH072）に次の一手を付記。
- 無視・欠落グリフの可視化: 余分なJSON項目は仕様どおり
  無視するが、サマリ情報に `ignored_glyphs` として名前を
  載せる（`spcae` のようなタイプミスが、宣言グリフの
  TH071 だけでは見えなかった）。宣言済み単純グリフで
  輪郭項目が無いものは `missing_glyphs` に全件載る
  （TH071 のJSONサマリにも出るので、1件直して再実行の
  繰り返しが減る）。どちらも空ならフィールド自体を出さず、
  正常時のサマリ形状は不変。
- 輪郭JSONの単一UTF-8 BOMを許容（受理拡大はこれと設定BOMのみ）。

## 契約の維持

- 正常入力の生成バイト不変: 変更前後で
  standalone-H（輪郭JSON）`3a23d93b…`、hello `9d264320…`、
  DejaVuSans Modify hint-H `a44655de…` が SHA-256 一致
  （cmp でも同一）。BOM付き輪郭JSON・余分項目付き輪郭JSONも
  通常版とバイト同一をテストで固定。
- 終了コード契約不変: 設定エラー2、輪郭 TH070/TH063/TH072
  および欠落 TH071 は1（CLI経由で固定）。
- diag_catalog の文脈ヒントがキーにする部分文字列
  （`unitsPerEm`、`outline JSON is malformed`）は維持。
  既存メッセージは原則として接頭辞を保ち、具体策を末尾に
  付加する形にした。
- 意味論・診断コード・受理条件（BOM除く）は不変。
  座標の丸め・換算、onCurve 省略の受理などはしていない。

## テスト

- 新規 `test_compiler131_cli_d.py`: **51/51 PASS**
  （設定の列挙/スカラ/配置/BOM、輪郭のフィールド/頂点/
  取り違え/サマリ、CLI終了コードとバイト同一）。
- 関連既存スイート全て PASS:
  test_cli 60/60、test_outline_cli 38/38、
  compiler122 25/25、123 43/43、124 45/45、125 49/49、
  126 22/22、compiler130_realuse_a 17/17。
  （125 の `quiet = "yes"` 完全一致ピンは上記のとおり維持。）

## 申し送り（範囲外のため未実施）

- 系統A（truesharp.py）: テキスト形式では
  `ignored_glyphs` が利用者に見えない（JSONサマリのみ）。
  成功サマリへの1行注記（例: `note: ignored outline items
  for undeclared glyphs: spcae`）を検討されたい。
  同様に、設定で profile=standalone なのに [modify] input が
  ある等の「効いていない設定」は、merge() の戻り値に
  警告経路が無く本系統では出せない。
- 文書系: faq / cli-reference への BOM 許容と
  `ignored_glyphs` / `missing_glyphs` サマリ項目の追記。
- 仕様変更履歴への追記要否は統合判断（言語条項・診断
  コード・生成意味論は不変、診断文面とBOM許容のみ）。
