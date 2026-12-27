# compiler130 系統C: 性能の実測と高速化（2026-12-27）

beta2 保守モード。代表ワークロードを実測し、**出力バイト列が
変わらないことが保証できる範囲だけ**高速化した。性能保証の
宣言ではない（実測値のみ）。版番号は上げていない
（7.1.0-beta2 のまま）。beta2 成果物・rc64 凍結 ZIP には
触れていない。push はしていない。編集は
`modify/modify_proto.py` の性能関連箇所と新規テスト・本報告のみ
（他系統の `truesharp.py` / `diag_catalog.py` 等とは重ならない）。

環境: Python 3.12.3 / fontTools 4.46.0。他系統と CPU 共有のため
壁時計の振れが大きく、高速化前後の比較は旧版・新版を交互に
実行する A/B（各3回、プロセス内 `modify_source` の壁時計）で
測った。単独計測の値は参考値である。

## 実測（高速化前）

| ワークロード | 実測 |
|---|---:|
| CLI `--version`（サブプロセス、中央値） | 81 ms |
| CLI `--help`（同） | 89 ms |
| CLI Standalone `examples/hello.tsharp` | 約 300 ms |
| CLI Modify DejaVu Sans「H」 | 約 6.0 秒（高負荷時） |
| Modify DejaVu Sans「H」（プロセス内、A/B 旧版） | 3.06–3.11 秒 |
| Modify Sazanami 漢 Extremes 全7輪郭（同） | 6.23–6.34 秒 |
| Modify Sazanami 漢 セレクタ（同） | 6.25–6.42 秒 |
| 抽出 cold（キャッシュ消去、stems+bars 中央値）Sazanami 鬱 211点 | 0.23–0.39 秒 |
| 同 漢 91点 / 龍 96点 | 0.07–0.12 / 0.10–0.14 秒 |
| 同 IPA ゴシック 鬱 183点 / 漢 77点 | 0.20–0.30 / 0.06–0.09 秒 |
| 同 DejaVu H 12点 / g 41点 | 0.003 / 0.06–0.11 秒 |

サンプリングプロファイル（1 ms 間隔）では、Modify 全量の支配項は
セレクタ抽出ではなく全グリフ検証・保持コード走査の繰り返し
だった。DejaVu「H」では `_check_glyph_compile` 本体が約2割
（genexpr 込みで約3割）、`_collect_orphan_references` の
blocked 集合構築が約1割、`_scan_constant_resources` が約7%。
Sazanami セレクタでも `_check_glyph_compile` が最大で、
次いで `_fast_expand_simple_glyph` /
`_fast_compile_coordinates` の点ループだった。抽出単体は
Fraction の厳密演算支配で、安全に削れる箇所は今回見つからず
未変更である。CLI 起動も支配項ではなく未変更である。

## 高速化（結果不変の4件、すべて `modify/modify_proto.py`）

1. **`_check_glyph_compile` のクラス側判定の呼出内保持。**
   実在フォントのグリフは全て `type(glyph) is Glyph` で、その場合
   owner は MRO 先頭の Glyph 自身であり、クラス側判定は
   グリフによらず同一である。従来は全グリフ×19メソッドで
   `vars(Glyph)`・MRO 走査・出自 `getattr` を繰り返していた
   （入口ごとに8回）。type が Glyph のグリフに限り、メソッド
   ごとの（実体・出自判定・在否）を呼出内だけで保持し、実体の
   同一性で検証して再利用する。Glyph への差し替え・None 代入・
   削除・追加は再計算で検出し、`Glyph.__module__/__qualname__`
   の変更もグリフごとに検出して保持を捨てる。サブクラス・
   構築形・インスタンス影・内部影・診断の優先順と文面は従来
   どおり。実体の `__module__/__qualname__` を同一オブジェクトの
   まま呼出途中で書き換える形は、判定材料自体を偽る既存の
   残FAILの範囲である。
   単体実測: DejaVu 6,253グリフで1回 約132 ms → 約37 ms、
   Sazanami 13,584グリフで約258 ms → 約81 ms（負荷差を含む）。
2. **`_collect_orphan_references` の blocked 集合の件数化。**
   グリフごとに他チャンク全部の IDEF 定義を和集合していた
   二乗走査を、opcode ごとの定義チャンク数から同じ集合を
   得る形にした（opcode は高々256種）。あわせて FDEF バイト
   （0x2C）の無い命令列では `_retained_fdef_ids` が blocked を
   読まずに `([], None)` を返すため、その場合は構築自体を
   省く。列挙結果・順序・文面は不変。
3. **保持コード走査の内容アドレス保持。**
   `_scan_fdef_ids` / `_scan_constant_resources` は命令列の
   内容と blocked 条件だけで決まる純粋な判定であり、入口ごとに
   同じ保持チャンクを繰り返し走査していた（DejaVu 保持
   チャンク約1,100件の定数資源走査1回約0.09秒）。内容を鍵に
   結果を保持する（`_checksum_mismatches_cached` 等と同趣旨）。
   鍵にできない型（bytes でない命令列等）は従来どおり直接走査
   し、ids は毎回複製を返す。上限 16,384 件 FIFO、65,536 B 超の
   命令列は保持しない。
4. **`_fast_compile_coordinates` の点ループ。**
   座標の交互配列を添字計算なしに `zip` で対として読み、
   `append` を局所束縛した。座標列が点数に対して短い壊れた
   形では従来の添字読み（IndexError）を保つ。Sazanami 高速
   展開分 13,525グリフ単体で約0.91–0.97 秒 → 約0.78 秒
   （試作実測、出力同一）。

検討して採用しなかったもの: `_fast_expand_simple_glyph` の
`itertools.accumulate` 化と `struct.Struct` 保持は試作で
高速化が確認できず（同等〜遅い）不採用。抽出の Fraction
演算の置換は意味論の保証が取れず不採用。

## 高速化後（A/B 実測、出力バイト同一）

| ワークロード | 旧版 | 新版 | 出力 SHA-256 |
|---|---:|---:|---|
| Modify DejaVu Sans「H」 | 3.06–3.11 秒 | 1.82–1.86 秒 | `a44655de…`（同一） |
| Modify Sazanami 漢 Extremes | 6.23–6.34 秒 | 4.74–4.87 秒 | `755a4630…`（同一） |
| Modify Sazanami 漢 セレクタ | 6.25–6.42 秒 | 4.81–4.96 秒 | `979bca4d…`（同一） |

Standalone hello・CLI `--version`/`--help` の出力も高速化前と
バイト同一（hello 出力 `9d264320…`）。抽出の署名（stems/bars）
も全ケース同一だった。残る支配項は全グリフ展開・再コンパイル・
構造検証などの線形走査であり、CJK 全量 Modify が数秒級である
点と、セレクタ抽出に性能保証が無い点（LIMITATIONS.md）は
変わらない。

## 検証

- 新規 `modify/test_compiler130_perf_c.py`: 20/20 PASS。
  影・差し替え・None・削除・サブクラス・内部影、blocked 集合の
  旧来和集合との一致（DejaVu、グリフ呼出 1,129 件うち FDEF 有り
  50 件を完全照合）、走査保持の同一結果・複製・上限、高速
  コンパイルの stock 一致（合成形＋DejaVu 全高速展開分
  2,576グリフ）、パイプライン出力 SHA-256 アンカー2件。
- 既存回帰: compiler8 CJK perf 29/29、compiler9 save perf
  34/34、compiler113 87/87、compiler114 92/92、
  compiler51–55（50/50・58/58・61/61・64/64・52/52）、
  compiler121 144/144、compiler122 126/126、
  compiler123 系統D 124/124、test_modify 74/74、
  test_cli 60/60、test_k06_modify 56/56。いずれも FAIL 0。
