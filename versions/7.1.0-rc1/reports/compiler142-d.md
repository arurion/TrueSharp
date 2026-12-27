# compiler142 系統D報告（診断・CLI使い勝手と性能）

beta2保守モード。能動的FAIL掘りはしていない。
compiler141の系統D（列挙同義語・誤ファイル種別・未知フラグ
同義語、_line_colキャッシュ等の高速化）と重複しない範囲で、
受理範囲・診断コード・終了コード・生成バイトは不変。
版番号は上げていない。GA・凍結・完了・性能保証の宣言ではない。

編集範囲: `truesharp.py`、`cli_config.py`、`outline_input.py`、
新規 `test_compiler142_cli_d.py`、本報告のみ。
`diag_catalog.py`・docs・examplesには触っていない。

## 具体ヒント改善

### 設定TOML（cli_config.py）

- 発明されたセクションヘッダ: `[standalone]`/`[settings]`/
  `[truesharp]` 等のテーブル形未知トップキーに「トップレベル
  設定はヘッダなし（[modify]より前）、テーブルは [modify]・
  [modify.components]・[[modify.glyphs]] のみ」と名指し。
  従来は許容キー一覧のみで、ヘッダ下の設定が宙に浮く理由が
  分からなかった。`[modify.settings]` 等の発明サブテーブルも
  同様に「設定は [modify] 直下」と名指し。スカラーの未知キー
  （`bogus = 1`、`standalone = true`）は従来文面のまま。
- 列挙同義語: profile `"generate"`/`"synthesis"`/`"create"`→
  `standalone`（modifyとの対比付き）、format `"machine"`→
  `json`、stab_host_time `"move"`/`"shift"`→`relocate`。
- 空白入り単位: `selector_band = "20 funits"`/`"20 px"` に
  単位なし表記を名指し（従来は素の型文面）。

### 輪郭JSON（outline_input.py）

- 頂点の追加フィールド（`type`/`smooth` 等のエクスポータ欄）に
  「頂点は x/y/onCurve のみ、追加フィールドを除去」と名指し
  （項目・トップレベルには既にあり、頂点だけなかった）。
  フィールド欠落時は従来の差分表示のみ。
- 空白入り単位: 座標 `"10 funits"` と unitsPerEm
  `"2048 funits"` に単位なし表記を名指し。コードはTH070のまま。

### CLI引数（truesharp.py）

- 未知フラグ同義語: `--dest`/`--destination`/`--target`/
  `--outfile`→`-o/--output`、`--infile`/`--input-file`→
  ソース位置引数と `--input-font` の名指し（従来は編集距離で
  `--profile` と誤誘導）、`--src`/`--file`→位置引数（同誤誘導）、
  `--band`→`--selector-band`、`--checksum`→
  `--allow-checksum-mismatch`（従来は `--check` と誤誘導）、
  `--glyphs`/`--components`→設定の `[[modify.glyphs]]`/
  `[modify.components]`、`--validate`/`--lint`→`--check`、
  `--force`/`--overwrite`/`--backup`/`--jobs`/`--watch` は
  「そのオプションはない」旨と実挙動。
- 短縮同義語: `-v`→`--verbose`、`-V`→`--version`（互いの
  名指し付き）、`-j`→なし旨。大文字小文字反転（`-Q`→`-q`）は
  従来どおり、無関係な `-x` は素の文面のまま。
- 値欠落: `--output`/`--profile`/`--format` 等、値必須
  オプション10種すべてに値の形（`give auto, standalone, or
  modify` 等）を名指し。従来は `expected one argument` のみ。
- 列挙同義語: `--profile generate`→`standalone`、
  `--format machine`→`json`、`--stab-host-time move`→
  `relocate`。`--format yaml` 等の無関係値は素の文面のまま。
- `--selector-band -5` に「0以上、または none で既定」と
  具体策（設定側と同水準に）。`--selector-band "20 funits"`
  の空白入り単位も名指し。
- ディレクトリ指定: ソース／`--config`／`--input-font`／
  輪郭入力にディレクトリを渡すと「ディレクトリである」旨と
  ファイル自体の指定を名指し（従来は生のerrno文面や
  「is not a file」のみ）。終了2のまま。
- 空グリフ名（輪郭JSONの `""` キー）の ignored note が
  空白表示だったのを `''` と明示。JSON要約は不変。

## 性能（結果不変・旧版との交互A/B実測）

旧版は作業開始時点の3ファイルの複写。新旧を交互に実行し
中央値で比較した。結果の同一性は各ケースで出力の
SHA-256（先頭16桁）一致を確認した。

採用:

- `_glyph_name_suggestions`（truesharp.py）: ignored×missing
  が10,000超のとき、大小・区切り違いペアだけを出す意図の
  サイズガードが残した二重ループ自体が二次だった
  （5000×5000で約1.75秒）。missing側を正規化名で索引化し、
  さらに rival 集合の逆引き索引を1回だけ構築するよう変更。
  提案結果は同一（旧アルゴリズム再現との等価性をテストで
  固定）。
  - 5000×5000（uniXXXX系、提案392件）: 中央値
    1754.1ms → 13.9ms（-99.2%、7回交互）。
  - 3000×3000（大小違い全件一致＋混在、提案3001件）:
    中央値 1058.2ms → 16.7ms（-98.4%、7回交互）。
- `_floor_div_comment_position`（truesharp.py）: `//` を
  一つも含まないソースでは diag_catalog 側の判定も拡張側も
  必ず None だが、両者ともソース全体を走査してから結論して
  いた。`//` 不在時の早期returnと、拡張側の splitlines を
  `_line_col` のキャッシュ再利用に変更。結果は同一
  （原因形で寄るケース・散文コメント・コメントなしを
  テストで固定）。
  - 約143KB・`//`なしソース、TH001位置20回: 中央値
    752.8ms → 0.9ms（7回交互）。
  - 同規模で `//` コメント多数／原因形ありの場合は
    diag_catalog 側の全行マスク処理が支配的で、中央値
    1526.4ms → 1525.0ms（コメント多数）、735.1ms →
    731.2ms（原因形）と同等である。そのとおり記録する。

不採用:

- 輪郭頂点変換の条件削減（キー三つ組のタプル比較・
  type連鎖・加算による範囲判定）: 変換のみ5000グリフ
  3輪郭×20点で中央値 137.5ms → 155.2ms（+12.9%）と
  遅い実測のため不採用。
- グリフ全体の平坦変換＋境界分割: 同条件で 136.4ms と
  現行と同等（ノイズ範囲）のため不採用。
- 多輪郭グリフの入れ子内包による一括変換: 3輪郭×20点
  189.1ms → 200.3ms、2輪郭×12点 85.7ms → 108.2ms と
  遅く、4輪郭×30点 593.0ms → 486.6ms と形で割れるため
  不採用（compiler141の結論と整合）。
- 設定 `[[modify.glyphs]]` 変換の追加最適化: 結合エントリ
  20,000件の全体ロード中央値491.0msのうち tomllib 解析が
  452.3msを占め、変換側の削減は全体比ノイズ範囲のため
  見送り。
- 輪郭フォント借用の変換条件削減: DejaVuSansから3000
  グリフ借用で中央値471.8ms、内訳は fontTools の glyf
  展開（getCoordinates/extend）が支配的で、編集範囲内の
  変換削減は全体比が小さく、範囲検査を外す形はTH063診断を
  変える危険があるため不採用。

いずれも実測であり、性能保証の宣言ではない。他書体・
他入力形状は未測定。

## テスト

- 新規 `test_compiler142_cli_d.py` **80/80 PASS**
  （上記ヒント、素の文面維持、提案等価性（旧アルゴリズム
  再現との比較）、`//` 位置寄せの同一性、終了コード、
  正常入力バイトのSHA-256固定: hello／standalone-H／
  modify hint-H／空／prep-only）。
- 既存の関連スイートも実行し全PASS:
  compiler131〜141 cli_d（51/26/42/32/31/43/68/58/80/82/67件）、
  residual_c 122〜126（25/43/45/49/22件）、
  `test_cli.py` 60/60、`test_outline_cli.py` 38/38。
  統合回帰・受け入れは統合担当の範囲。

## 申し送り

- 文書同期は必須ではない（既存記述と矛盾する変更はない）。
  任意で `docs/cli-reference.md` のエラー表（未知オプション／
  値の誤りの行）に、値欠落時の値形状ヒントとディレクトリ
  指定の名指しを1行足す余地がある。
- `//` コメントを含む大ソースでのTH001表示は依然として
  diag_catalog 側の全行マスク処理が支配的（約143KBで
  1回あたり約37ms）。高速化するなら diag_catalog 側で
  報告行近傍だけをマスクする形が本筋だが、他系統の範囲
  のため触れていない。
- 空値CLIオプション等、compiler140までの判断待ち項目には
  触れていない。
