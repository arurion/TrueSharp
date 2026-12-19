# コンパイラ第二十二弾（実フォント系統）: 全書体Modifyスイープ（2026-12-20）

環境にある実フォント全件へ Modify を適用し、PASS／診断FAIL
（コード別）／内部エラーを分母明記で集計した。GA・凍結・完了
宣言ではない。UNINTEGRATED 3件ほか既知の残FAILは未解消。
rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を作業前後で照合した。仕様は無編集（並行K08系統との
競合回避）。実フォントは検証利用のみでリポジトリへコピーして
おらず、生成フォントは一時ディレクトリで検証後に削除した
（作業場に生成フォントは残していない）。STATUS.md／README／
ZIP／pushは統合担当。

再現: `python3 logs/compiler24-font-sweep.py 3`
（結果 `logs/compiler24-font-sweep.json`、実行ログ
`logs/compiler24-sweep-run.log`。壁時計1,893秒、3ワーカー並行＋
他系統とCPU共有のため時間の絶対値は参考値）。

## 棚卸し（分母）

- システム `/usr/share/fonts` 全1,849ファイル
  （TTF 1,845＋TTC 4、`fc-list` 1,875行）。
  内訳: truetype/noto 1,812、opentype/noto 4（TTC）、
  liberation 12、lyx 12、dejavu 8、libreoffice 1。
  ファイル名接頭辞で214系統。
- glyf 持ち1,844件。glyf 無し5件は Noto Sans/Serif CJK の
  TTC 4件（OTTO・CFF・UPEM 1000）と NotoColorEmoji
  （CBDT/CBLC）1件。システム内に fvar／COLR／sbix／SVG／
  CFF2 は無い（テーブル実査）。
- UPEM: 1000が1,814件、2048が31件、1024が4件
  （rsfs10／stmary10／wasy10／NotoTraditionalNushu）。
- 既存ヒント命令の土台 prep＋fpgm 持ち1,693件、
  prep 無し glyf 151件。DSIG 持ち1,810件（後述）。
  cmap に H を持つのは372件（TTCメンバー含む）。
- ワークスペース追加分は別分母40件: Sazanami Gothic
  （CJK glyf、UPEM 1024、13,584グリフ）1件＋Gradleキャッシュの
  可変フォント `*-VF.ttf` 39件（fvar＋gvar）。

## 適用形（3形、各形が分母1,849／追加分40）

- **Form A**: `examples/hint-H.tsharp` そのまま
  （H へ VerticalPair.Leftmost＋Baseline）。compiler6 の
  32書体実測の全件版。
- **Form B**: 適応型複数グリフ。各書体に実在する単純グリフ
  3件（Latin H/A/o 等を優先、無ければ cmap 順。複合・
  輪郭数0・24輪郭超・500点超は除外）へ全輪郭
  `Contour[i].Extremes.Left/Top.AlignToGrid()`。
  対象は全件3グリフ、最大16輪郭・435点。Latin が無く
  U+3000以上の文字が対象になった書体は83件。
- **Form C**: 複数グリフ・複数セレクタ Latin。H と E へ
  VerticalPair.Leftmost/Rightmost・HorizontalBar.Middle・
  Baseline・CapHeight。

成功時は全件で出力検証した: sfntチェックサム、UPEM・
グリフ順序・best cmap の保持、対象グリフ命令列の変化、
対象輪郭座標の不変、テーブル集合の増減、OTS sanitize。
診断FAIL時は出力ファイルが残っていないことも確認した。

## 結果（システム1,849件）

| 形 | PASS | 診断FAIL | 対象なし | 内部エラー |
|---|---:|---:|---:|---:|
| A hint-H | 334 | 1,515 | 0 | 0 |
| B 適応3グリフ | 1,844 | 0 | 5 | 0 |
| C H+E複数セレクタ | 328 | 1,521 | 0 | 0 |

- **Form B は glyf 持ち1,844件全件PASS**。対象なし5件は
  上記 glyf 無し（TTC 4＋ColorEmoji）で、Form A/C では
  TH070 安全停止。prep 無し glyf 151件（GS初期化を
  グリフ命令側に埋める経路）も全件PASSし、既存 prep/fpgm
  持ち1,693件（keep-append 経路）も全件PASSした。
- Form A 診断内訳（主コード、合計1,515）: TH071 1,476
  （H 未収録）、TH067 25（serif系の左ステム曖昧。
  DejaVuSerif／LiberationSerif／NotoSerif 系／cmr10）、
  TH070 5、TH002 4（cmex10／dsrom10／msbm10／rsfs10。
  H が多輪郭等で DoF 未解決）、TH004 4（eufm10／msam10／
  stmary10／wasy10。Baseline帯に辺なし）、TH069 1
  （esint10 の H は輪郭数0。説明文中に TH073 の言及が
  あるが主コードは TH069）。
- Form C 診断内訳（合計1,521）: TH071 1,475、TH067 31、
  TH004 6、TH002 3、TH069 1、TH070 5。A より TH067 が
  増えるのは Rightmost／HorizontalBar 側の曖昧さが加わる
  ためで、serif系ではセレクタ抽出の曖昧さそのもの
  （既知の残FAIL、Extremes 形の Form B では全件成功）。
- 追加分40件: 可変フォント39件は3形とも TH070 安全停止・
  出力なし。Sazanami は Form B PASS、Form A/C は TH004
  （H の yMin=-12 で Baseline帯に辺なし。compiler7 の
  既知事項どおり）。

## 出力検証（PASS合計2,506件、システム分）

- チェックサム正常、UPEM・グリフ順序・best cmap 保持、
  対象グリフ命令列は全件変化し輪郭座標は全件不変。
  テーブル集合の増減は全件ゼロ（prep 無し書体でも
  テーブル追加なし）。
- **OTS sanitize は2,506件全件成功**（入力由来の拒否を
  分離するため出力失敗時のみ入力も OTS にかける設計
  だったが、失敗自体が無かった）。
- 代表3書体（SignWriting／DejaVuSans／NotoSans）で
  post・cmap・name・OS/2・hmtx・GSUB・GPOS・GDEF・DSIG の
  生バイト列が入力と同一であることも確認した。
- FreeType は新規テストで DejaVuSans H（ftrun、ppem16、
  err=0、ヒントで点移動）を確認。compiler5 の漢字
  両ビルド確認と合わせた範囲のみ主張する。全2,506件への
  FreeType 実行は未実施。
- 警告は入力由来のみ: lyx系等の `'created' timestamp`
  警告（31試行）と Sazanami の glyf テーブル長警告。
  いずれも出力は OTS 通過。

## 発見・修正

- **内部エラーは0件**（未捕捉例外・不正出力・チェックサム
  不一致・診断時の出力残留、すべて無し）。よって
  コンパイラ本体の修正は行っていない。
- DSIG: 1,810件が保持するが実査した範囲では全て
  署名数0のダミー（ulVersion 1／usNumSigs 0）で、保持しても
  実害は無い。ただし実署名付き DSIG を持つフォントでは
  Modify 後に署名が陳腐化する。modify-profile §5.1 の
  「その他未変更テーブル全般」バイト保持と衝突するため
  仕様判断事項として残FAILに記録し、修正していない。
  FFTM（FontForge タイムスタンプ、33件）も同様に保持される。
- 新規テスト側の不具合1件（TTC へ fontTools を直接開く
  対象選定）はテスト内で修正済み。本体ではない。

## 性能（逐次、3回中央値。性能保証は主張しない）

| ケース | 規模 | 壁時計中央値 |
|---|---|---:|
| NotoSansSignWriting Form B | 5.2MB／37,886グリフ | 3.74s |
| Sazanami 漢 全輪郭 | 7.7MB／13,584グリフ | 2.29s |
| NotoSerifTangut Form B | 3.4MB／6,897グリフ | 1.86s |
| NotoSansCuneiform Form B | 0.82MB | 0.64s |
| DejaVuSans Form A | 0.76MB／6,253グリフ | 0.69s |
| NotoSans Form A | 0.51MB | 0.54s |

SignWriting（glyf 書体で最多グリフ）の cProfile では
保存時 glyf 再コンパイルと apply_modify の全グリフ展開が
支配的で、次いで post 再エンコード（37,886名）だった。
これは compiler8／9 で「回避は出力バイト列変更を伴う」と
判定済みの既知構造であり、バイト不変を保てる新規の
高速化は見当たらなかったため実装していない。出力SHAは
3回とも一致（決定論性はこの範囲で確認）。

## テスト（分母は各スイートのみ、受け入れ31件へ合算しない）

- 新規 `test_compiler24_fonts.py` **43 PASS／0 FAIL／
  1 SKIP（全44件、約27秒）**。代表15書体×Form A/B、
  Form C 5書体、OTS、FreeType、Sazanami 全量2形、
  可変フォント TH070、陰性対照（未知グリフ TH071、
  100バイト切断派生 TH070、空ファイル TH070、
  未知セレクタ TH004。いずれも出力なし・tracebackなし）。
  SKIP 1件は NotoColorEmoji Form B（glyf 無しで対象選定
  不能、理由明記）。環境依存フォント／道具が無い場合は
  理由付き SKIP として数える設計。
- 既存回帰: `test_cli.py` 60/60、`test_compiler5_fonts.py`
  26/26、`modify/test_modify.py` 74/74（いずれも exit 0）。
- 受け入れハーネス全31件は統合担当の範囲のため未実行。

## 残FAIL・未検証（正直に残す）

- CFF／TTC／可変フォントへのヒント付与は未対応のまま
  （TH070 安全停止のみ全件確認）。COLR／sbix／SVG／CFF2 は
  環境に無く未実測。CBDT のみ（ColorEmoji）は TH070。
- serif系の VerticalPair 曖昧（TH067、Form A で25件・
  Form C で31件）は解消していない。実用経路は Extremes 形。
- 実署名付き DSIG の陳腐化は仕様判断待ち（上記）。
- 全グリフ一括宣言（全グリフへヒント）の実測は未実施。
  本スイープは最大3グリフ宣言まで。複合グリフへの幾何
  操作は対象選定で除外しており、TH032 経路は compiler5 の
  Yi 実測の範囲。
- 性能保証なし。最大級 glyf でも数秒級だが、支配項の
  glyf 展開／再コンパイル往復は不変。
- UNINTEGRATED 3件、K04性能保証・臨界集合完全性、K05
  注釈なし素通り等、K08義務矛盾不在未証明、Python
  3.10/3.11未検証、ライセンス未宣言は不変。

## 変更ファイル

- 新規 `test_compiler24_fonts.py`
- 新規 `logs/compiler24-font-sweep.py`（全件スイープ）
- 新規 `logs/compiler24-font-sweep.json`（全件結果、約3.9MB。
  ZIP同梱可否は統合担当判断）
- 新規 `logs/compiler24-sweep-run.log`
- 本報告 `reports/compiler24-fonts.md`
- コンパイラ本体・仕様・STATUS.md・README は無編集
