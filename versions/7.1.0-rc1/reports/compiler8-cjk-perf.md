# コンパイラ第六弾A: CJK性能（2026-12-19）

Sazanami Gothic（実在CJK glyf、UPEM 1024、13,584グリフ、7.7MB。
検証利用のみ、リポジトリへコピーしていない）で Modify／抽出の
所要時間を実測し、結果不変な高速化のみ実装した。GA・凍結・
完了宣言ではない。UNINTEGRATED 3件ほか既知の残FAILは未解消。
rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を作業前後で照合した。仕様は無編集。ZIP/pushは統合側。

## 実測（高速化前）

再現: `python3 logs/compiler8-cjk-bench.py`（CPU時間
`time.process_time()` が主指標。本環境は他系統とCPU共有で
壁時計の振れが大きく、壁時計は参考値）。

Modify 全量（宣言グリフのみ操作、出力7.68MB）:

| ケース | CPU | 壁時計（参考） |
|---|---:|---:|
| 漢 uni6F22 全7輪郭 Extremes | 11.39s | 54.2s |
| 鬱 uni9B31 全5輪郭 Extremes | 11.33s | 58.8s |
| 漢 VerticalPair.Leftmost＋HorizontalBar.Middle | 11.50s | 58.2s |
| 鬱 同セレクタ | 11.39s | 46.1s |
| 漢字20字 全輪郭 Extremes | 12.21s | 45.7s |

抽出（`extract_stems`＋`extract_bars` 両軸、冷キャッシュ3回中央値）:

| グリフ | 点数 | 輪郭 | stems/bars | CPU |
|---|---:|---:|---:|---:|
| 日 U+65E5 | 16 | 3 | 6/5 | 0.005s |
| 永 U+6C38 | 41 | 3 | 2/3 | 0.027s |
| 漢 U+6F22 | 91 | 7 | 12/10 | 0.072s |
| 龍 U+9F8D | 96 | 5 | 14/16 | 0.113s |
| 鬱 U+9B31 | 211 | 5 | 14/18 | 0.267s |
| uni9EA4（最大点数） | 274 | 13 | 34/40 | 0.580s |
| あ U+3042 | 91 | 3 | 7/5 | 0.181s |

抽出自体は通常漢字で0.1秒級、最重量でも0.6秒級であり、
Modify全量11秒級の支配項ではなかった。cProfile内訳
（プロファイル膨張込み）では、宣言1グリフでも
`source._font_contours` の全13,584グリフ座標展開、
`_retained_chunks` の保持命令走査による全グリフ展開
（生成時・書出時の2回）、`open_input` 3回のチェックサム
語単位ループが支配的だった。セレクタ抽出は誤差範囲。

## 高速化（結果不変のみ、3件）

1. **遅延輪郭マップ**（`modify/source.py`）:
   `_font_contours` が全グリフを即時展開していたのを、
   アクセスされたグリフだけ展開する `_LazyFontContours`
   （dict派生）へ。値は従来の全展開と同一（複合・輪郭数0は
   空）、所属判定はグリフ順序＋文字エイリアスで答え展開を
   起こさない。cmap文字エイリアス登録も展開なしにした
   （従来は cmap 全件の輪郭を代入で実体化していた）。
   `items()`/`values()` は従来どおり全件実体化する。
   あわせて `modify_source` の無条件 GPOS/kern/hmtx/hhea
   実体化を落とした（lazy展開でアクセス時に同一オブジェクト）。
2. **保持命令の生glyf解析**（`modify/modify_proto.py`）:
   `_retained_chunks`／`has_existing_instructions` が命令列の
   有無確認のために全グリフを展開していたのを、生データから
   命令列スライスだけ読む `_raw_glyph_instructions` へ。
   fontTools の decompile が program へ入れるバイト列と同一。
   生データなし（展開済み・合成）・切断形・符号付き
   instructionLength が負になる形（32768以上）・var composite
   は None を返し従来の展開経路へ落とす。
   注意: WE_HAVE_INSTRUCTIONS フラグ自体は数えない。
   fontTools は展開時に同フラグを component.flags から剥がす
   ため、従来経路では「フラグのみ・命令列空」の複合は保持
   命令として数えられていなかった。生フラグを数える初版は
   `test_modify.py` の stripped フォントで TH073 化して検出・
   是正した（結果を変える最適化として棄却）。
3. **チェックサム／loca／輪郭数0走査**（同上）:
   `_table_checksum` を array 一括変換＋sum へ（mod 2^32
   加算は結合的で同一）、loca を一括 unpack へ、
   `_scan_zero_contour_embedded` は輪郭数≠0のグリフを
   ヘッダだけで剪定し生データコピーと全バイト走査を省略。

検討して**入れなかった**もの: 最終保存経路での生glyf保持
（`apply_modify` の maxSize 走査と fontTools 保存時の
全グリフ再コンパイル回避）。Sazanami では再コンパイル結果が
生データと異なるグリフが11,396/13,525件あり、出力バイト列が
変わるため「結果不変」の範囲外として見送った。意味論的には
同等で保持性は上がるが、本弾では採用しない。

## 結果（高速化後、同一ベンチ）

| ケース | CPU 前→後 | 出力SHA-256 |
|---|---|---|
| 漢 Extremes | 11.39→4.11s | `e4ccde9f…a7bf1` 一致 |
| 鬱 Extremes | 11.33→3.96s | `b1703f2e…9b92e3` 一致 |
| 漢 セレクタ | 11.50→4.13s | `09619d50…14179` 一致 |
| 鬱 セレクタ | 11.39→4.18s | `d17b8f01…5b891` 一致 |
| 漢字20字 | 12.21→4.02s | `97ee3685…43be` 一致 |

Modify全量はCPU約2.7〜2.9倍。5ケースとも出力バイト列は
高速化前と完全一致。抽出は実装無変更で、署名（構成頂点・
coord・lo・hi のハッシュ）も全グリフ一致（時間は共有CPU下の
振れ範囲）。残る約4秒CPUは主に `apply_modify` の全グリフ
展開＋保存時再コンパイル（上記棄却理由により不変）と
`open_input` 3回分である。

## テスト（分母は各スイートのみ、受け入れ31件へ合算しない）

- 新規 `modify/test_compiler8_cjk_perf.py` **29/29 PASS**:
  遅延輪郭の所属・エイリアス・実体化数（全量で漢アクセス後も
  実体化1件）、サブセットで遅延値＝全展開値、生命令解析＝
  展開後 program（サブセット全グリフ＋DejaVu全6,253グリフ、
  複合2,607件・命令あり1,130件で不一致0）、合成形
  （単純/複合/フラグのみ/輪郭数0/切断/32768以上/var複合/
  展開済みのフォールバック）、チェックサム＝素朴参照
  （ランダム・head/glyf）、保持走査後も全量グリフ未展開、
  抽出 stems/bars 件数と温キャッシュ同一性、全量Modify成功。
- 関連回帰（exit 0）: `modify/test_modify.py` 74/74、
  `test_compiler5_fonts.py` 26/26、
  `modify/test_k05_round4_source_types.py` 27/27、
  `modify/test_round8_fullpath_modify_entry.py` 27/27
  （UNINTEGRATED FAIL行は従来どおり表示）、
  `modify/test_compiler2_replace.py` 42/42、
  `modify/test_integration.py` 23/23、
  `modify/test_integration2.py` 39/39、
  `modify/test_round5_zero_contour.py` 25/25、
  `modify/test_round6_k06.py` 39/39。
- 上記以外の全テストは未実行（統合側の回帰を正とする）。

## 残FAIL（正直に）

- Modify全量はなおCPU約4秒級で、性能保証はしない。
  支配項は保存時全グリフ再コンパイルであり、回避は
  出力バイト列変更を伴うため本弾では行っていない。
  `open_input` の3回開き（source／generate／modify_file）も
  統合側ファイルに跨るため未着手。
- 保持走査・遅延輪郭はグリフの展開状態を変える。Modify
  パイプラインの出力バイト列一致は実測済みだが、
  `make_plan` のみ呼んで手動保存する直接API利用では、
  従来の再コンパイル済みバイト列ではなく生保持バイト列に
  なり得る（グリフ意味論・命令列は同一）。この差を
  許容できない利用は統合側で判断すること。
- 抽出の高速化は本弾では未実施（実測のみ）。最重量漢字で
  両軸0.6秒級、Fraction演算が支配的という既知の構造は不変。
  K04性能保証なしの残FAILは継続。
- 全グリフ一括適用（13,584グリフ宣言）の実測は未実施。
  Noto CJK（TTC＋CFF）は従来どおり TH070 で測定対象外。
  漢字は Sazanami 1書体のみで、現代CJKフォント代表とは
  主張しない。壁時計は共有CPU下の値で絶対値保証なし。

## 変更ファイル

- `modify/source.py`（遅延輪郭、エイリアス、実体化削減）
- `modify/modify_proto.py`（生命令解析、チェックサム、
  loca一括、輪郭数0走査剪定）
- 新規 `modify/test_compiler8_cjk_perf.py`
- 新規 `logs/compiler8-cjk-bench.py`（実測スクリプト）
- 本報告 `reports/compiler8-cjk-perf.md`
- 仕様・STATUS.md は無編集（統合側で STATUS 追随のこと）
