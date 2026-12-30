# compiler182 Track B: Gemini敵対的テスト AT-11〜AT-20 実行とトリアージ

日付: 2026-12-30
対象: TrueSharp 7.1.0 RC1（`truesharp.py`、版表示 `TrueSharp 7.1.0 RC1`）
定義: `reports/gemini-independent-verification-2026-12-30.md` AT-11〜AT-20 表
回帰テスト: `test_compiler182_at_b.py`（公開CLIサブプロセスのみ。
内部APIで PASS/FAIL を決めない。入力フォントは fontTools
FontBuilder＋生 sfnt テーブル手術（チェックサム再計算）で合成、
AT-19 のみ実フォント DejaVuSans）
環境: Linux x86_64、Python 3.12.3、fontTools 4.46.0、
OTS `kit/tools/ots-build/build/ots-sanitize`（9.2.0）、
FreeType は kit 内既存手段 `kit/patched/ftrun`
（静的リンク、版数はバイナリから表示されず未確認。
引数 `font ppem interp(35) flags(8088) gid...`、`err=0` を確認）、
DejaVuSans `/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf`。

コード修正はしていない（統合担当が直列）。LIMITATIONS.md・docs/・
統合報告・他系統ファイルは編集していない。push・ZIP・全回帰なし。

## 結果表（AT各件）

「出力」は出力ファイル有無、「例外」は未捕捉例外／トレースバック／
終了コード3の有無、「破損」は黙った破損出力（受理されたのに
OTS／FreeType で落ちる出力）の有無。

| 番号 | 入力（合成内容） | 終了コード | 診断コード | 出力 | 例外 | 破損 | 判定 |
|---|---|---|---|---|---|---|---|
| AT-11 | `truesharp.toml` 4種: 不正UTF-8／`format=["json"]`／`format=123`／重複キー（`--no-config` なし） | 全て2 | なし（テキストエラー） | なし | なし | なし | PASS |
| AT-12 | `--format json`＋制御文字・引用符・バックスラッシュ／5000文字識別子＋制御文字／Unicode＋制御文字 | 全て1 | TH001 | なし | なし | なし（stdout は `json.loads` 可、生制御文字0） | PASS |
| AT-13 | `--output` に入力へのシンボリックリンク／`./dir/../in.ttf` | 両方2 | なし（`output must differ from --input-font`） | 入力不変（SHA256一致、リンク intact） | なし | なし | PASS |
| AT-14 | 空値オプション＋BOM/CRLF/NULソース | 下記 | 下記 | 下記 | なし | なし | PASS（文書化仕様どおり） |
| AT-15 | sfnt 1.0偽装＋`CFF2`（glyfあり／glyf・locaなし） | 両方1 | TH070 | なし、入力不変 | なし | なし | PASS |
| AT-16 | `fpgm` 関数0↔1循環CALL＋`prep` からCALL、`--mode replace` | 0 | なし | あり、OTS PASS、FreeType H err=0 | なし（1.7秒、無限再帰なし） | なし | PASS |
| AT-17 | 極小maxp（maxFunctionDefs=0, maxStorage=0, maxStackElements=1, maxTwilightPoints=0, maxZones=1）＋関数・tape・twilight(Zone0点3)使用ソース、`keep-append` | 0 | なし | あり、OTS PASS、FreeType H ppem8/16/48 err=0 | なし | なし | PASS |
| AT-18 | 非対象グリフ Aacute 自己参照循環複合（対象H正常）／H空・.notdefのみ | 両方1 | TH070／TH069 | なし、入力不変 | なし | なし | PASS（安全停止） |
| AT-19 | DejaVuSans＋`examples/modify-capitals.tsharp` | keep-append 0／replace素 1／replace成分指定 0 | なし／TH073／なし | あり・なし・あり | なし | なし（OTS PASS、FreeType H/I/E/L ppem8/12/16/48 全err=0） | PASS（replace素は仕様どおり安全停止、下記） |
| AT-20 | 4000頂点×10グリフ＋日本語/空白パス | 完走0／上限1／密ジグザグ単独は360秒超で未終了 | なし／TH075／なし | あり／なし／なし | なし（ハング級遅延） | なし（OTS PASS、FreeType 10グリフ err=0） | FAIL（密ジグザグで TH075 が実用時間内に発火しない） |

### AT-14 詳細

空値の扱いは compiler178 で規範化済み（`docs/cli-reference.md`
「空値と略記」）であり、Gemini表の「exit 2等」はこの決着を指す。
実測は文書と完全一致した:

- パス系 `--output=`／`--input-font=`／`--config=`:
  「CLI層では未指定」として受理（exit 0）。`--output=` は
  CLI上書き取消しで既定 `<stem>.ttf` へ書き、`--input-font=` は
  Modify入力取消しで Standalone になり、`--config=` は探索へ戻る。
  空白のみ `--output ' '` は字面どおり空白1文字のファイルへ書く。
- 列挙・数値系 `--mode=`／`--format=`／`--profile=`／
  `--selector-band=`／`--stab-host-time=`: 全て exit 2、出力なし。
- BOM+CRLF ソース: exit 0 受理。CRLF のみ: exit 0。
  NUL（コメント内／トークン間）: exit 1・TH001、出力なし。

### AT-17 詳細

出力 `maxp`: maxZones=2、maxTwilightPoints=4（Zone0点3使用）、
maxStorage=11、maxFunctionDefs=1、maxInstructionDefs=0、
maxStackElements=6、maxSizeOfInstructions=176。
入力の極小値から生成命令の実態へ全て引き上げられていた。

### AT-18 詳細

循環複合は fontTools では合成できない（`recalcBounds` が再帰する）
ため、生 `glyf` の成分 glyphIndex を自己 gid へ書き換えて合成した。
結果は TH070 安全停止（Xを壊して H だけ改造する形ではない）。
H空は TH069（輪郭数0グリフへの幾何操作不可）で安全停止。

### AT-19 詳細

- keep-append: exit 0、OTS PASS、FreeType H/I/E/L
  （gid 43/44/40/47）ppem 8/12/16/48 全て err=0。入力不変。
- 素の `--mode replace`: exit 1・TH073、出力なし。
  保持グリフ1011件が置換される旧 cvt を参照し得るため、
  孤立参照を証明できず拒否する。これは LIMITATIONS.md の
  「replace は孤立参照が無いことを静的走査で証明できた範囲だけ
  受理し、証明できない場合は TH073」のとおりであり、欠陥ではない。
  Gemini表の「replace版で出力したTTFを検査」は DejaVuSans では
  前提が成り立たない（期待側の前提誤り）。
  なお診断文の説明部に TH116 の語が出るが、実際の診断コードは
  TH073 のみ。
- replace成分指定（`[modify.components]` で fpgm/prep/cvt=keep、
  glyph_instr=replace、`auto_remove_referencing_glyphs=true`）:
  exit 0、OTS PASS、FreeType 同条件で全 err=0。
  replace系出力の健全性はこちらで確認した。

### AT-20 詳細

輪郭は矩形（100..1300 × 0..1400）の上辺を深さ200のジグザグにし、
他辺を細分化してちょうど4000頂点にしたもの。入出力・ソースとも
`作業 フォルダ/入力 フォント.ttf` 等の日本語＋空白パス。

- 完走形（歯50）×10グリフ一括 Modify: exit 0、11.6秒
  （並行負荷下17.3秒）、出力あり、入力不変、
  子プロセス最大RSS 82,820KB以下、OTS PASS、
  FreeType ppem16 で10グリフ全て err=0。
  パスの文字化け・分離誤りなし。
- 上限形（歯200）×10グリフ: exit 1・TH075、出力なし、133.8秒
  （並行負荷下269.9秒）。
  単独グリフでは歯200で31.6秒・歯100で46.3秒で TH075 になるため、
  10グリフ宣言時は各グリフの抽出を試みてから止まる形で、
  総時間はグリフ数に比例する。LIMITATIONS.md の
  「上限は公開抽出1回ごと、全体の総時間に対する集約上限はない」
  と整合するが、最初の1件で TH075 が確定しても残りを抽出する
  ため、実時間は件数倍になる。
- 密ジグザグ形（全頂点が歯、ピッチ約0.3 funit、深さ50、4000頂点、
  単独グリフ宣言）: 360秒で打ち切っても未終了（並行負荷下では
  1200秒でも未終了）。出力なし、最大RSS約74MBでOOMなし、
  未捕捉例外なし。ただし TH075 が発火せず、LIMITATIONS.md の
  「上限内でも秒級から数十秒級」を大きく超える。FAIL。
  回帰テストには180秒上限のサブケースとして固定した
  （現状はここで FAIL する）。

## トリアージ

### 不具合（FAILとして残すもの）

1. **AT-20 密ジグザグ輪郭で抽出作業量上限 TH075 が実用時間内に
   発火しない（ハング級遅延）**
   - 再現入力: 矩形 100..1300 × 0..1400、上辺が全頂点ジグザグ
     （x は 1300→100 を3996段、y は 1400/1350 交互、ピッチ約
     0.3 funit・深さ50）、合計4000頂点の単一輪郭を持つグリフへ
     `VerticalPair.Leftmost.AlignToGrid(); Baseline.AlignToGrid();`
     を Modify する。合成手順は `test_compiler182_at_b.py` の
     AT-20 dense サブケースそのもの。
   - 実測: 単独宣言で360秒超未終了（並行負荷下1200秒超）、
     出力なし、RSS約74MB、例外なし。対照: 歯100/200形は
     単独で46.3秒/31.6秒で TH075、歯50形×10グリフは17.3秒で完走。
   - 原因見当: 作業量計上（80,000,000単位）に含まれない相
     （候補生成・交差判定等）が密ジグザグで支配的になるか、
     単位換算がこの形で桁違いに小さい。コードは読んでいない
     （修正は統合担当）ため、相の特定は未検証。
   - 修正案: まず密ジグザグでプロファイルを取り、計上外の相へ
     作業量計上を追加して TH075 が数十秒級で発火する形にする
     （fail-closed化）。計上追加は、現在受理される輪郭の一部を
     TH075 に変え得るため受理範囲の変更に当たる（下記RC2判定）。
     代替は「密ジグザグ級の病的輪郭は性能保証外・上限の実時間は
     保証しない」と LIMITATIONS.md へ明記して既知制限化する形だが、
     現行文書の「秒級から数十秒級」とは矛盾するので文面変更が要る。
   - 黙った破損・未捕捉例外・入力破壊はない。危険は実時間のみ。
2. AT-20 上限形×10グリフで TH075 まで133.8秒かかる点は、
   集約上限なしという文書仕様と整合するが、1件目で確定した
   TH075 の後も残りグリフの抽出を続ける無駄がある。
   早期打ち切りは診断の集合（複数グリフ分の列挙）を変え得るため、
   直すなら診断契約への影響確認が要る。優先度は上記1より低い。

### 欠陥ではないが期待と食い違ったもの

1. AT-14 空値: パス系空値は exit 2 ではなく「未指定」受理。
   compiler178 の文書化された決着どおり。回帰テストは文書仕様を
   そのまま固定した。文書変更のみで済む話であり、RC2要因ではない。
2. AT-19 素の replace: DejaVuSans では TH073 安全停止で出力なし。
   LIMITATIONS.md の保守的 replace 仕様どおり。生成意味論・
   受理範囲の変更は不要。AT表の期待文を「replace は TH073
   安全停止、成分指定 replace の出力は OTS/FreeType PASS」と
   読み替えれば決着する。RC2要因ではない。

### 生成意味論・受理範囲を変える修正の要否（RC2判定用）

- AT-11〜AT-19: 修正不要。生成意味論・受理範囲を変える要因なし。
- AT-20 密ジグザグ: fail-closed化（作業量計上の追加・上限調整）を
  選ぶ場合、現在受理される輪郭が TH075 になる形があり得るため、
  **受理範囲の変更に当たり RC2 切り直し判定の対象**。
  既知制限化（文書明記のみ）を選ぶ場合はコード変更なしで
  RC1 のまま進めるが、LIMITATIONS.md の実時間表現
  （「秒級から数十秒級」）の訂正が必須で、その場合も
  「上限は実時間を保証しない」ことの明示が条件になる。
  どちらを選ぶかは統合・所有者判断。本系統では決めない。

## 実行記録

- `python3 test_compiler182_at_b.py AT-11 AT-12 AT-13 AT-14 AT-15
  AT-16 AT-17 AT-18`: AT-14 初版の期待誤り（空値を一律 exit 2 と
  したテスト側の誤り、上記決着確認後に修正）を除き全 PASS。
  修正後 AT-14 単独 PASS。
- `python3 test_compiler182_at_b.py AT-19`: PASS
  （並行負荷下 keep-append 10.2秒、replace素 6.7秒、
  replace成分 11.2秒。全件実行時は 3.6／2.4／2.9秒）。
- 全件一括 `python3 test_compiler182_at_b.py`:
  **PASS 9 / FAIL 1 / 全10件**、終了コード1、所要347秒。
  FAIL は AT-20 dense サブケース（180秒上限で未終了）のみ。
  AT-20 内訳は完走11.6秒・上限133.8秒・密180.1秒（打ち切り）。

本報告は正式完成・GA・凍結の宣言ではない。
