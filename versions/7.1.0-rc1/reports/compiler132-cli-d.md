# compiler132 系統D（申し送り処理・CLI使い勝手）

beta2保守モード。能動的FAIL掘りはせず、compiler131の
申し送り5件を処理した。編集は `truesharp.py`、
`docs/faq.md`、`docs/cli-reference.md` と新規
`test_compiler132_cli_d.py` のみ。系統Aの
`diag_catalog.py` は不触（Aは同ファイルのみ編集と
報告しており重複なし）。`cli_config.py` /
`outline_input.py` も今回変更なし。版番号は上げて
いない。GA・凍結・完了宣言ではない。push・ZIP・
統合回帰はしていない。

## 申し送り5件の処理

### 1. CapHeight/Baseline帯域外診断に帯域値・実測座標

抽出層は帯域 `[y0-band, y0+band]` を知っているが、
診断オブジェクト（コード＋位置のみ）とModify経路の
「ソース診断 TH004 (pos=N)」への圧縮で詳細が落ちて
いた。表示層（`truesharp.py` の `_band_diagnostic`）で
同じ入力（輪郭／入力フォント）と同じ候補辺定義
（extraction）から再導出し、帯域空のBaseline/CapHeight
TH004にだけ実測を付ける。

- テキスト: `実測:` 行。帯域（中心±半幅・範囲・中心の
  由来）、最も近い水平候補辺の平均Y（下側／上側と
  帯域からの距離）、グリフY範囲、次の一手。
  例（Liberation Serif E単独宣言、--outline-font）:
  「CapHeight 帯域は y=1400±20（[1380, 1420] funits、
  中心は自動 .notdef の ymax 1400（輪郭のある H の
  宣言が無いため））。帯域に最も近い水平候補辺の
  平均Yは 下側 1341（帯域下限より 39 funits 下）…。
  H を宣言して輪郭を与えると中心はその ymax に
  なります（Standalone の帯域半幅は 20 funits 固定で、
  --selector-band は Modify 専用です）」。
- Modifyでは中心の由来（入力フォント H の展開後 ymax／
  head.yMax）と、最も近い辺が入る `--selector-band`
  値（他の辺も加わり得る注意付き）を出す。
  例（Noto Sans x）: 帯域 [704, 724]、下側 536、
  `--selector-band 178 以上`。
- JSON: `diagnostics[].selector_band`
  （selector/glyph/center_y/half_width/band/reference/
  horizontal_candidate_edges/nearest_edge_mean_y_below/
  above/glyph_y_min/max）。
- 誤帰属防止: 位置のトークンが Baseline/CapHeight で
  ない、帯域内に候補辺がある、複合グリフ、輪郭なし等
  では注記を出さない（VerticalPair TH004で実測なしを
  テスト固定）。水平候補辺自体が無い場合は「帯域を
  広げても候補は生まれない」と言う。別名
  `val b = Baseline` でも出る。注記側の失敗は診断を
  置き換えず注記なしに落ちる。

### 2. 出力拡張子 .otf でもTrueTypeバイトを書く件への警告

- 実際に書いた場合のみ警告する。テキストは stderr へ
  `truesharp: warning: output path ... ends in .otf, but
  TrueSharp writes TrueType (glyf) bytes, not
  CFF-flavoured OpenType; ...`（`--quiet` でも抑止
  しない）。JSONは診断コードを捏造せず
  `output_warning` フィールドに同文を入れる。
- `.OTF` 大文字も対象。Standalone/Modify両経路。
  `--check`／`--list-references` は書かないので無警告。
- **stderrが増えるのはこの場合のみ**（従来無言だった
  .otf出力）。終了コード0・生成バイトは不変
  （hello .otf と .ttf がバイト同一をテスト固定）。
  .otf以外の拡張子は従来どおり検査しない。

### 3. --list-references件数事前表示

- テキスト列挙の2行目に要約行を追加:
  `summary: 2588 referencing-glyph chunk(s), 0 retained
  prep/fpgm chunk(s); removable 2588, not-removable 0;
  categories (chunks): cvt=166, fpgm=2588; pasteable
  target-list entries: 2589; total listing: 10523
  line(s) including this summary`（Noto Sans実測。
  従来10522行＋要約1行で、列挙本体は不変をdiff確認）。
- 要約行に `[[modify.glyphs]]` の文字列を入れない:
  貼り付けスニペットを最初の出現から抽出する既存
  テスト（test_compiler5_refs）が実際に壊れたため、
  `pasteable target-list entries` と言い換えた。
- JSON: サマリと診断に `glyph_reference_count` /
  `removable_reference_count` /
  `not_removable_reference_count` を追加
  （`--list-references` で参照なしでも0で出る）。
- 走査自体の前に件数は分からない（件数は生成時の
  走査結果であり、二重走査はコストと乖離の元になる
  ためしていない）。「事前」は列挙本体の前、という
  意味である。

### 4. テキスト形式 ignored_glyphs 表示

- 成功時（`--quiet` でない場合）: ok行に続けて
  `note: ignored outline item(s) for undeclared
  glyph(s): spcae (spec 1.1.2(4); check for a mistyped
  glyph name)` を標準出力へ。
- エラー時（TH071等）: 診断に続けて ignored と
  missing の両注記を stderr へ（`spcae` と `space`
  の取り違えが1回で見える）。
- 名前は10件まで表示し、残りは件数とJSON参照を出す。
  空なら何も出さず、正常時のテキスト形状は不変。

### 5. faq/cli-referenceへのBOM・サマリ項目追記

- 両文書: 単一UTF-8 BOM許容（ソース／設定／輪郭JSON、
  二重BOMはエラー）、`ignored_glyphs` /
  `missing_glyphs`（JSONとテキスト注記）。
- cli-reference: `output_warning`、参照件数内訳
  フィールド、`selector_band` 診断フィールド、
  `--list-references` 要約行、帯域実測と
  Standalone帯域固定。
- faq: .otf警告、帯域外TH004の実測の読み方
  （H未宣言時の .notdef 中心の例）、要約行、
  `--selector-band` がModify専用であること。

## 契約の維持

- 終了コード契約不変: 帯域TH004は1、.otf警告は0、
  `--list-references` は参照あり1／なし0、ignoredは0、
  missing TH071は1（いずれもテスト固定）。
- 診断コード不変（新規コードなし。.otf警告は
  THコードを持たないCLI警告として分離）。
- 正常入力の生成バイト不変: 変更前後で hello
  `9d264320…`、standalone-H（輪郭JSON）`ef754e1d…`、
  DejaVuSans Modify hint-H `a44655de…` がSHA-256一致。
  .otf出力・余分項目付き輪郭JSONも通常版とバイト
  同一をテスト固定。
- stderr/stdoutが増えるのは上記の新規注記・警告・
  要約行のみで、いずれも該当条件のときだけ出る。

## テスト

- 新規 `test_compiler132_cli_d.py`: **26/26 PASS**
  （帯域のStandalone/Modify/実フォント/誤帰属防止、
  .otf警告、参照件数要約、ignored/missing注記、
  文書追記、バイト同一）。
- 関連既存スイート全てPASS: test_cli 60/60、
  test_outline_cli 38/38、compiler131_cli_d 51/51、
  compiler131_realuse_a 26/26、compiler130_realuse_a
  17/17、compiler5_refs 25/25、compiler122 25/25、
  123 43/43、124 45/45、125 49/49、126 22/22。
- 実行中に他系統が `modify/modify_proto.py` を編集中で
  一時的にIndentationErrorとなり新規テストが2件
  落ちた回があったが、編集完了後の再実行で26/26。
  本系統の変更とは無関係。

## 残課題・申し送り

- 位置を持たないModify TH004（生成段の
  「セレクタ未定義: Baseline」等）には帯域実測が
  付かない。位置付き診断（幾何段）では付く。
- TH002（未拘束自由度。曲線オーバーシュート等）は
  帯域外診断ではないため実測注記なし。帯域内の
  候補辺で抽出が成功している場合は誤帰属防止で
  意図的に出していない。
- .woff/.woff2/.ttc 等の拡張子は従来どおり無警告
  （申し送り範囲は .otf のみ）。
- 効いていない設定（profile=standaloneなのに
  [modify] inputがある等）への警告経路は未実施のまま
  （compiler131系統D申し送りの残り。merge() の
  戻り値に警告経路が無い）。
- 仕様変更履歴への追記要否は統合判断（言語条項・
  診断コード・生成意味論は不変、診断提示と警告のみ）。
