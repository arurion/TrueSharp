# コンパイラ第七弾の一部: フォント保存高速化（2026-12-19）

Sazanami Gothic（実在CJK glyf、UPEM 1024、13,584グリフ、7.7MB。
検証利用のみ、リポジトリへコピーしていない）の Modify 全量で、
保存経路をプロファイルし、**出力バイト列が変わらない高速化のみ**
実装した。バイト列が変わる案は実装せず検討として記録する。
GA・凍結・完了・性能保証の宣言ではない。UNINTEGRATED 3件ほか
既知の残FAILは未解消。rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を作業前後で照合した。仕様は無編集。ZIP/pushは統合側。

## プロファイル（高速化前、実測）

再現: `python3 logs/compiler8-cjk-bench.py`（CPU時間
`time.process_time()` が主指標。本環境は他系統とCPU共有で
壁時計の振れが大きく、壁時計は参考値）。保存の生産呼び出しは
`modify/modify_proto.py` の `modify_file` 内1箇所のみ
（`font.save(tmp, reorderTables=False)`。`open_input` は
`lazy=True, recalcBBoxes=False, recalcTimestamp=False` 済みで、
未読込テーブルは生バイト保持が既に効いている）。

漢 uni6F22 全7輪郭 Extremes の内訳（CPU秒、複数回実測の範囲）:

| フェーズ | CPU |
|---|---:|
| Modify全量（modify_source） | 4.16–4.52 |
| うち modify_file: open_input | 0.07 |
| うち modify_file: テーブル実体化 | 0.06–0.07 |
| うち modify_file: make_plan | 0.01–0.02 |
| うち modify_file: apply_modify（全グリフ展開） | 1.58–1.63 |
| うち modify_file: font.save（全グリフ再コンパイル支配） | 2.11–2.23 |
| save内の reorderFontTables 再配置パス単体 | 0.097–0.100 |
| open_input 1回（チェックサム全表計算込み） | 0.077–0.090 |
| checksum_mismatches 単体（7.7MB） | 0.062–0.069 |
| 輪郭数0走査単体 | 0.005–0.006 |
| program_from_source / generate_payload | 0.036 / 0.014 |

cProfile（膨張込み、割合のみ参考）でも支配項は同じで、
`Glyph.compileCoordinates`（うち `compileDeltasGreedy`）と
`apply_modify` の `Glyph.expand`／`decompileCoordinates` が
大半を占めた。つまり残支配項は「展開して再コンパイルする」
往復そのものであり、チェックサム・再配置・3回開きは
それぞれ0.1秒級の副次項だった。

重要な発見: `font.save(reorderTables=False)` は1パスではない。
fontTools は依存順で全テーブルを書いた後、`reorderFontTables`
で元のテーブル順へ並べ替えてもう一度書くため、全テーブルの
チェックサム計算（EBDT 2.8MB・EBLC 1.2MB・glyf 3.5MB を含む
7.7MB分）とコピーが2回走っていた。

## 高速化（結果バイト不変のみ、3件）

すべて `modify/modify_proto.py` 内。

1. **単純グリフの高速展開・再コンパイル**
   （`_fast_expand_simple_glyph` / `_fast_compile_coordinates`）:
   命令列を持たない単純グリフに限り、展開後状態
   （coordinates / flags / endPtsOfContours / program / ヘッダ）と
   再コンパイル結果が fontTools の `Glyph.expand` /
   `Glyph.compileCoordinates` と同一になる経路を実装した。
   展開はフラグ列から x/y の struct 書式を translate で作って
   一括 unpack し、符号付けと絶対座標化を1ループで行う。
   コンパイルは `compileDeltasGreedy` の貪欲規則と
   `toInt`（otRound = floor(v+0.5)）をそのまま1ループで実行する。
   複合・var複合・輪郭数0・命令あり・切断形・フラグ過剰形・
   instructionLength が符号付きで負になる形（32,768以上）は
   すべて従来経路へ落とし、結果・診断・例外は不変。
   適用箇所は `apply_modify` の maxSize 走査と metrics の
   rsb 走査（`_expand_glyph` 経由）で、保存時は `modify_file`
   が高速展開したグリフへだけ `compileCoordinates` を差し替える
   （splice・輪郭数0保持のインスタンス上書きには触らない。
   前提が崩れていたら高速コンパイル側でも従来実装へ落とす）。
   直接API（make_plan + apply_modify + 手動 save）でも展開後
   状態は従来と同一であり、手動 save のバイト列も変わらない。
   唯一の差は、末尾に4バイト以上の余分なデータを持つグリフで
   fontTools が出す "too much glyph data" 警告ログを高速経路では
   出さないこと（出力はどちらも余分を落とす）。
   対象率は Sazanami 13,525/13,584グリフ、DejaVu 2,576/6,253
   グリフ（複合・命令ありが多く対象率は低い）。
   展開+再コンパイル単体の実測は Sazanami CPU 3.93→1.53秒、
   DejaVu 0.548→0.376秒。
2. **テーブル順保持保存の1パス化**
   （`_save_font_preserving_table_order`）: テーブルデータを
   依存順にコンパイル（loca が glyf コンパイル後の locations を
   使う等の副作用順序は fontTools `_writeTable` と同一）してから、
   元のテーブル順（新規テーブルは `sortedTagList` の規則）で
   `SFNTWriter` へ1回だけ書く。writer・チェックサム・
   checkSumAdjustment は fontTools のものを使う。
   flavor あり・reader なし・recalcTimestamp・依存閉包が
   タグ集合と不一致・fontTools 内部API不在の場合は何も書かず
   従来の `font.save` へ落とす。再配置パスの重複チェックサム
   約0.10秒CPUを除去する。
3. **入力チェックサムの内容アドレスキャッシュ**
   （`_checksum_mismatches_cached`）: Modify パイプラインは
   同一入力を source / generate / modify_file で3回開き、
   そのたびに全テーブルチェックサムを再計算していた。
   （長さ + SHA-256）を鍵に不一致タグ一覧だけを上限4件FIFOで
   キャッシュする。内容が変われば鍵が変わるため陳腐化はなく、
   `allow_checksum_mismatch` の許可判定は呼び出しごとに
   従来どおり行う。構造破損の TH070 はキャッシュしない。
   2回目以降の open_input は CPU 0.077–0.090→0.016–0.020秒。

## 結果（高速化後、同一ベンチ）

| ケース | CPU 前→後 | 出力SHA-256 |
|---|---|---|
| 漢 Extremes | 4.11→2.38s | `e4ccde9f…a7bf1` 一致 |
| 鬱 Extremes | 3.96→2.34s | `b1703f2e…9b92e3` 一致 |
| 漢 セレクタ | 4.13→2.25s | `09619d50…14179` 一致 |
| 鬱 セレクタ | 4.18→2.30s | `d17b8f01…5b891` 一致 |
| 漢字20字 | 4.02→2.57s | `97ee3685…43be` 一致 |

「前」は compiler8 報告の高速化後値（同一ベンチスクリプト）。
Modify全量はCPU約1.7倍、5ケースとも出力バイト列は完全一致。
apply_modify は1.58–1.63→0.79–0.87秒。残る約2.3秒CPUの
支配項は依然として高速展開+再コンパイルの点単位ループであり、
次点は glyf テーブル decompile とグリフ順序解決（cmap 逆引き）
が3回の open で繰り返される分である（未測定の内訳は下記）。

## バイト列が変わる案（検討のみ、未実装）

- **生 glyf 保持**（未展開グリフの compile が生データを返す
  fontTools 既定に乗せ、maxSize も生命令長で数える）:
  展開+再コンパイル往復のほぼ全てが消え、推定で全量
  0.6–0.8秒級まで下がる（未実測の推定）。ただし Sazanami では
  再コンパイル結果と生データが異なるグリフが
  11,396/13,525件あり、出力バイト列が変わる。変わり方は
  非正規デルタ符号化・repeat フラグ・末尾パディングの保持と
  loca オフセットの移動で、座標・命令列・bbox の意味論は
  同等であり保持性はむしろ上がる。リスクは、現行出力との
  バイト同一性が崩れること、末尾の解釈不能な余分バイトまで
  保持してしまうこと、受け入れアンカー（SHA-256）の更新が
  必要になること。バイト同一性（K02）は優先度最後という
  方針上、将来の採用自体は否定しないが、採用するなら仕様側で
  出力 glyf の正規形（再コンパイル正規形か生保持か）を先に
  裁定すべきであり、本弾では実装しない。
- **生データから正規形への1パス変換**（展開状態を作らず
  raw→再コンパイル結果を直接計算）: 出力バイト列は不変に
  できる見込みだが、`apply_modify` 後のグリフが未展開のまま
  残り、直接APIで手動 save すると生保持バイト列になる
  （上記と同じバイト変化が直接API側に漏れる）。状態同一性を
  優先して不採用。
- **recalcBBoxes / reorderTables の変更**: 現行は
  `recalcBBoxes=False`（bbox は入力保持。True 化は bbox
  バイト列を変え、かつ遅くなる）と `reorderTables=False`
  （入力テーブル順保持。True/None はテーブル配置バイト列を
  変える）で、どちらも既に最速側かつ保持側の設定である。
- **実体化済みだが未変更のテーブルの生保持**（gasp・post 等）:
  未読込テーブル（Sazanami では EBDT/EBLC/cmap/hmtx/name/
  GSUB/GDEF/OS/2/hhea）は既に生バイト保持。gasp は
  `modify_file` が無条件実体化しており、keep 時は
  decompile→recompile するが16バイト級で効果は誤差範囲。
  post の再符号化が全入力でバイト同一かは未証明のため、
  実体化回避は未実装。
- **writer チェックサムの array 化**: fontTools `calcChecksum`
  は 4KB ブロック unpack+sum で、7.7MB単体0.079–0.087秒。
  array 一括変換版は0.054–0.076秒で、差は1パスあたり
  約0.02秒。fontTools 内部関数の差し替え（全体パッチ）に
  見合わないため未実装。1パス化で重複自体は除去済み。
- **open_input 3回統合・グリフ順序キャッシュ**: source /
  generate / modify_file の各 font は変異隔離と計画一致検査
  のために意図的に開き直している。glyf decompile と
  cmap 逆引きによるグリフ順序解決が3回走る分は残るが、
  font を跨いで渡す設計変更は隔離前提を崩すため未実装。
  内容アドレスのグリフ順序キャッシュも、open_input が
  現在は順序解決をしない（単独利用者に余分な計算を課さない）
  ため見送った。
- **命令あり単純グリフ・複合グリフの高速化**: DejaVu では
  対象外が3,677/6,253グリフ。命令ありは program の
  `getBytecode` 再符号化の同一性証明が、複合は
  `compileComponents` の再実装が要るため未実装。
  CJK 系（命令なし単純グリフ支配）では対象率99.6%であり、
  優先度は低い。

## テスト（分母は各スイートのみ、受け入れ31件へ合算しない）

- 新規 `modify/test_compiler9_save_perf.py` **34/34 PASS**:
  Sazanami 全13,584グリフと DejaVu 全6,253グリフで高速展開の
  状態＝従来展開、高速コンパイルのバイト列＝従来コンパイル、
  対象外グリフ無変更を照合。合成形（デルタ極値・非正規符号化・
  予約フラグビット・off-curve・末尾余分・repeat 300点・
  命令あり/切断/輪郭数0/複合/空/フラグ過剰のフォールバック）、
  高速コンパイルの前提崩れフォールバックと otRound 境界、
  パイプライン出力SHA-256照合3件（Sazanami 新規テーブル追加+
  metrics+kerning+gasp replace 全量、DejaVu keep-append+
  metrics+kerning+gasp、DejaVu gasp 削除。いずれも従来 save
  経路の参照実装とバイト比較）、1パス保存のフォールバック条件、
  チェックサムキャッシュ（再計算回避・内容変更で再計算・
  許可判定は呼び出しごと・上限4件）、compiler8 アンカー
  SHA-256 一致。
- 関連回帰（exit 0）: `modify/test_compiler8_cjk_perf.py` 29/29、
  `modify/test_modify.py` 74/74、
  `modify/test_compiler2_replace.py` 42/42、
  `modify/test_round5_zero_contour.py` 25/25、
  `modify/test_round6_k06.py` 39/39、
  `modify/test_integration.py` 23/23、
  `modify/test_integration2.py` 39/39、
  `test_compiler5_fonts.py` 26/26。
- 上記以外の全テストは未実行（統合側の回帰を正とする）。
  性能の合否判定はテストに入れていない（共有CPUで不安定なため）。

## 残FAIL（正直に）

- Modify全量はなおCPU約2.3秒級で、性能保証はしない。
  支配項は展開+再コンパイルの点単位 Python ループであり、
  これ以上の大きな短縮は生 glyf 保持（出力バイト列変更）を
  要する。採用判断は仕様裁定とセットで統合側に残す。
- 高速経路の対象は命令なし単純グリフのみ。命令・複合の多い
  フォント（DejaVu 対象率41%）では効果が小さい。
- glyf decompile・グリフ順序解決の3回繰り返しは未解消。
  内訳の単独実測はしていない（cProfile の割合のみ）。
- 全グリフ一括適用（13,584グリフ宣言）の実測は未実施。
  漢字は Sazanami 1書体のみで、現代CJKフォント代表とは
  主張しない。Noto CJK（TTC＋CFF）は従来どおり TH070 で
  測定対象外。壁時計は共有CPU下の値で絶対値保証なし。
- 1パス保存は fontTools の `SFNTWriter` / `sortedTagList` /
  `getTableClass` に依存する。内部APIが変わればフォールバック
  して従来 save に戻るが、依存閉包の前提が変わる将来版では
  バイト同一性の再照合が要る（現行 fontTools 4.46.0 で照合済み）。

## 変更ファイル

- `modify/modify_proto.py`（高速展開・高速コンパイル・
  1パス保存・チェックサムキャッシュ）
- 新規 `modify/test_compiler9_save_perf.py`
- 本報告 `reports/compiler9-save-perf.md`
- `STATUS.md` 末尾へ簡潔追記
- 仕様は無編集
