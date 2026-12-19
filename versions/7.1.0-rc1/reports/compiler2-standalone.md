# TrueSharp 7.1.0-rc1 コンパイラ第二弾 A: Standalone輪郭プレースホルダ解消

日付: 2026-12-19 (JST)
rc64限定凍結版は不触（本作業の変更は7.1.0-rc1作業場内のみ）。
GA・凍結・完了宣言ではない。未凍結ドラフトの利便性向上である。
push/ZIPはしていない（統合側）。

## 判定

**解消可・実装済み。** 仕様ドラフト §1.1.2 が輪郭入力を
「対象プロファイルと並ぶコンパイル入力」と規定し、正規表現を
JSON（`unitsPerEm`＋`glyphs{name:{contours:[[{x,y,onCurve}]]}}`）
と定めている。単一入口 `compile_entry(contours=...)` も既に
輪郭辞書を受け付け、欠落は TH071、余分な項目は無視、明示空輪郭
`contours:[]` は空白グリフとして処理していた。足りなかったのは
CLIから輪郭入力を渡す経路だけであり、言語構文の追加は不要だった。

実用最小として2経路をCLI側に接続した（言語へは無追加）:

- `--outline-json FILE`: §1.1.2正規JSON。`unitsPerEm` は2048固定。
- `--outline-font FONT`: UPEM 2048の既存TrueTypeから、宣言グリフの
  輪郭だけを借用。複合グリフは単純輪郭へ展開、Phantom Pointsは
  含めない（§1.1.2(3)）。名前解決は post名／単一文字cmap／AGL名／
  `uniXXXX`・`uXXXXX` で、post名とcmapが別グリフを指せば TH072。

## 実装

- `outline_input.py`（新規、輪郭入力の検証・抽出を分離。
  `truesharp.py` は他系統と競合するため配線のみ最小差分）:
  - JSON厳密検証: 未知字段・型不一致・`onCurve` 省略・空輪郭
    （頂点0個）・UPEM不一致は TH070、同一グリフ名の重複キーと
    複合グリフへの非空輪郭は TH072、座標 int16 範囲外と
    輪郭/頂点数 uint16 超過は TH063（§1.1.2(1)(2)(3)(4)）。
    重複キーは `object_pairs_hook` で検出し、黙って後勝ちにしない。
  - 宣言グリフに無い余分な項目は落とす（§1.1.2(4)。未宣言
    `.notdef` 項目が自動合成 `.notdef` のメトリクスを汚す既存挙動も
    これで回避）。宣言単純グリフの項目欠落は従来どおりコンパイラが
    TH071。複合宣言は借用経路では単に借りない（composeが定義する）。
  - `--outline-font` は CFF(OTTO)/TTC/WOFF/WOFF2/可変フォント(fvar)/
    非フォントを TH070。UPEM≠2048も TH070で、座標を黙って換算・
    丸めしない（§1.1.2(1)）。そのフォント自体をヒントしたい場合は
    Modify（`--input-font`）が正しい経路であり、診断文にも明記。
  - ソースが字句/構文で落ちる場合は輪郭スキーマ誤りより
    ソース診断（TH001等）を優先する。
- `truesharp.py`: `--outline-json`／`--outline-font` 追加、
  Standalone以外・両方指定・欠落ファイルは exit 2、出力先＝輪郭
  入力の上書き拒否、JSONサマリに `outline:{kind,path,glyphs}`。
  輪郭誤りは THコード付き例外として既存の診断表示
  （名前・説明・修正提案）に乗る。
- 設定ファイル側（`truesharp.toml` の `outline_json`／
  `outline_font`）は並行系統が接続済みで、`test_cli.py` の
  config経由ケースで動作確認した。
- 例: `examples/standalone-H.ts`＋`examples/outline-H.json`
  （合成H＋空白space）。READMEのCLI節も更新。
- 輪郭入力なしの従来挙動（プレースホルダ矩形）は不変で、
  テストで固定した。

## 実測（test_outline_cli.py 38/38 PASS）

分母はこのスイートのみ。受け入れ31件へ合算しない。

- JSON合成H・曲線O（off-curve含む）: 生成フォントの座標列・
  on-curveフラグ・輪郭終端点が入力と完全一致。チェックサム正常
  （0xB1B0AFBA）、グリフ順 `[.notdef, H, space]`、UPEM 2048。
- DejaVuSans（UPEM 2048）からH借用: 座標・フラグ・終端点が
  元フォントと完全一致、OTS（ots-sanitize）受理。
  複合グリフ é（eacute）の展開、AGL名 `acute` の解決も完全一致。
- 診断: 項目欠落 TH071、UPEM 1000（JSON/NotoSans借用とも）TH070、
  未知字段・onCurve省略・空輪郭・壊れたJSON・非フォント TH070、
  重複キー・複合へ非空輪郭 TH072、座標40000 TH063、
  構文誤り優先、欠落ファイル/両指定/Modify併用/上書きは exit 2。
  いずれも出力ファイルを作らない。
- 回帰: `test_cli.py` 56/56 PASS（並行系統の診断・設定込み）、
  `kit/patched/test_fullpath.py` 39/39 PASS。
  UNINTEGRATED 3件のFAIL行表示は継続し、成功扱いにしていない。

## 残FAIL・限界（解消していない）

- **借りるのは輪郭のみ。** 送り幅/lsbは輪郭スキーマに無く、
  §5.2.2の補完（lsb=xmin、advance=xmax+|xmin|等）かソースの
  `metrics()` 明示で決まる。カーニング・name・OS/2等も借りない。
  出力グリフ集合は宣言グリフ＋自動 `.notdef` のみで、元フォント
  全体のコピーではない（全体をヒントするならModify）。
- **UPEM 2048以外のフォントからは借りられない**（仕様が換算を
  禁止）。NotoSans（1000）等は TH070。換算を許すなら仕様判断が
  別途必要で、本作業では勝手に足していない。
- 輪郭が実物になっても、幾何操作のセレクタ抽出が通らない形状は
  TH004/TH067、操作なし有輪郭グリフは DoF の TH002 で止まる
  （無ヒントで通すなら `unsafe(IgnoreDof)` 宣言が仕様上の経路。
  実測: DejaVuのAは hello式操作では TH004、Hは通過）。
- 輪郭スキーマ誤り（TH070/TH063/TH072）はCLI入力段階で検証する
  ため、型誤り等それより前のフェーズのソース診断より先に
  報告される場合がある（字句/構文誤りだけは優先済み）。
  最初の致命的診断の完全なフェーズ順一致は主張しない。
- 複合グリフ宣言の出力は従来どおり空白グリフであり、複合構造
  そのものは合成されない（既存の参照モデル範囲）。明示
  `glyph(".notdef")` 宣言も従来どおり TH111 で、輪郭入力では
  直らない。複数文字名（`space`/`acute`等）の cmap 登録も
  既存合成の範囲外のまま（単一文字名のみ）。
- UNINTEGRATED 3件、K04性能保証なし、K05注釈なし素通り、
  K06 TH238警告、K08未証明等は `STATUS.md` のとおり未解消。
