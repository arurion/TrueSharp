# A01 盲検拡大レポート（blind2）

対象: TrueSharp 7.0.0-rc64 draft（U01–U15 反映済み）
成果物: `kit/patched/a01_blind2.py`（約4,800行、自己テスト内蔵）
独立性: 読んだのは仕様draft、`reports/a01-u-spec.md`、
`kit/patched/a01_blind_impl.py`（importして字句・構文の土台に使用）、
`kit/patched/test_a01_blind_compare.py` のみ。
fullpath.py・他kit実装・modify/実装・既存テスト群は読んでいない。
原本変更なし、外部出力なし、台帳未接触。本書はGA・凍結・完了の宣言ではない。

## 自己テスト結果

実行: `python3 kit/patched/a01_blind2.py`（約10秒、終了コード0）

- 診断コード発火: **91/91**（未達なし）
- 受理ケース: 7/7（空、prepスカラー、矩形グリフ、曲線グリフ、
  when DELTAP、Modify keep-append、fn+tape）
- 抽出ケース: 9/9（矩形、曲線、曖昧TH067、空TH004、Baseline和集合、
  CapHeight参照、Extremes、範囲外TH108、HorizontalBar）
- predictスモーク: 1/1
- 合計 108 PASS / 0 FAIL

TH105（valトークン65,536件）、TH110（到達可能関数65,536件）、
TH111（asm 40,000組）はソースを生成して実際に発火させている。

被覆コード一覧（7.1登録91件すべて）:

```
TH001 TH002 TH004 TH005 TH007 TH008 TH009 TH010 TH011 TH012 TH013
TH014 TH015 TH016 TH017 TH018 TH019 TH020 TH021 TH022 TH023 TH024
TH025 TH026 TH027 TH028 TH029 TH030 TH031 TH032 TH033 TH034 TH036
TH038 TH039 TH040 TH041 TH042 TH043 TH044 TH045 TH046 TH047 TH048
TH049 TH050 TH051 TH052 TH053 TH054 TH055 TH056 TH057 TH058 TH059
TH060 TH061 TH062 TH063 TH064 TH065 TH066 TH067 TH068 TH069 TH070
TH071 TH072 TH073 TH074 TH101 TH102 TH103 TH104 TH105 TH106 TH107
TH108 TH109 TH110 TH111 TH112 TH113 TH115 TH116 TH201 TH202 TH203
TH206 TH235 TH237
```

警告コード（TH201/202/203/206/235/237）は「致命的診断なし＋当該警告あり」
で発火確認した。それ以外は「最初の致命的診断が当該コード」で確認した。

## 予測API仕様（比較ハーネス担当向け）

```python
import a01_blind2 as blind2   # kit/patched を sys.path に入れる

r = blind2.check2(source, outline=None, profile=None)
# r.accepted : True（受理）/ False（棄却）/ None（undetermined）
# r.code     : 最初の致命的診断コード（7.1のフェーズ順→ソース順）
# r.position : そのバイトオフセット（資源系など位置を持たないものは0）
# r.message  : 説明文字列
# r.warnings : ((code, position, message), ...) 致命的診断がある時は空
# r.undetermined : 理由文字列のタプル（accepted=None のとき非空）

e = blind2.extract2(contours, selector, upem=2048, cap_ref=None, band=None)
# contours: [[(x, y, onCurve), ...], ...]（グリフ全体、頂点は通し番号）
# selector: "VerticalPair.Leftmost" | "VerticalPair.Rightmost" |
#           "HorizontalBar.Middle" | "Baseline" | "CapHeight" |
#           "Contour[i].Extremes.Top|Bottom|Left|Right"
# 戻り値 dict: status="ok"|"TH004"|"TH067"|"TH108"|"undetermined",
#   verts=構成頂点タプル, rep=代表点（最小頂点番号）,
#   axis="x"|"y"|None, type=型名, edges=(Outer, Inner) 等, message

p = blind2.predict(source, outline=None, profile=None)
# 受理時のみ中身を持つ。棄却/undetermined時は check2 の判定のみで
# 操作列を捏造しない。
# p["glyphs"][name]["ops"]: Phase順の操作列
#   各要素 {phase, kind, verts, axis, selector, pos, ...}
#   順序: 1 Setup, 2a Y静的, 2b X静的, 3 動的（ソース順）,
#         4a Y-when, 4b X-when, 5 補間（+post-IP when）, 6 IUP, 7 stab
#   when操作には delta（1/64px単位）, effective（有効ppem区間列）,
#   encoding={"deltap": [...], "shpix": [...], "zero": bool} が付く
# p["glyphs"][name]: when（アーム詳細）, stab, metrics（補完後）,
#   composite, contours, points
# p["resources"]: storage_prog, storage_total, locals_prep,
#   global_tape_len, max_glyph_storage, glyph_storage, alloc_frames,
#   shadow, cvt, fdef, helpers, tz, reachable, depth, peak,
#   twilight, bytecode{prep/fpgm/glyph:名}
# p["const_values"], p["scalar_inits"]: 定数畳み込み可能な観測結果
```

### outline 入力（1.1.2 正規スキーマ）

```python
{"unitsPerEm": 2048,
 "glyphs": {"A": {"contours": [[{"x": 100, "y": 0, "onCurve": True},
                                 ...], ...]},
            "space": {"contours": []}}}   # 明示的空輪郭
```

- `glyphs` は `[名前, 項目]` ペアのリストでもよい（重複項目=TH072を表現するため）。
- 素の `{"contours": [...]}` は全宣言グリフに適用する便宜形。
- `outline=None` は「未供給」であり、輪郭依存の判定は TH071 ではなく
  undetermined になる。供給した上で項目が無ければ TH071。
- スキーマ違反・未知フィールド・UPEM不一致は TH070、複合グリフへの
  非空輪郭は TH072、int16外座標は TH063。

### profile 入力（Modify Profile、5.7から定義した記述子）

`profile=None` が Standalone。dict を渡すと Modify として判定する。

| フィールド | 意味 |
|---|---|
| `kind` | `"modify"`（省略可。`format`/`mode` の存在でも Modify 扱い） |
| `format` | `"ttf"`/`"true"`/`"typ1"` 可。`"cff"`/`"cff2"`/`"OTTO"`/`"ttc"`/`"ttcf"`/`"woff"`/`"woff2"` は TH070 |
| `tables` | テーブル名リスト。`glyf`/`loca`/`head`/`maxp`/`hhea`/`hmtx`/`cmap`/`post` 欠落、`CFF `/`CFF2`/`fvar` 存在は TH070 |
| `unitsPerEm` | 16–16384 外は TH070。CapHeight帯域幅の算定にも使う |
| `mode` | `"replace"` / `"keep-append"`（既定 keep-append） |
| `components` | `{"fpgm"/"prep"/"cvt"/"glyph_instr": "keep"/"replace"/"keep-append", "gasp": "keep"/"replace"}`。不正値は TH073 |
| `offsets` | `{"storage": BaseStorage, "fdef": BaseFDEF, "cvt": BaseCVT}`（`base_storage` 等の別名も可）。replace時は0扱い。合計65535超は TH113 |
| `glyphs` | 入力フォントのグリフ列 `[{"name","gid","unicode","composite","contours","existing_instr_len"}]`。contours は正規形か `(x,y,onCurve)` タプル形 |
| `targets` | 対象指定列 `[{"name"/"gid"/"unicode","mode"}]`。省略時は宣言グリフ名。未対応付け TH071、曖昧・不一致 TH072、重複対象のモード相違 TH073 |
| `num_glyphs` | gid範囲検査用 |
| `input_path` / `output_path` | 同一なら TH073 |
| `stab_host_time` | `"forbid"`（既定）/ `"relocate"`。stab有＋BaseStorage>0＋forbid は TH073 |
| `orphan_refs` | True のとき fpgm/cvt の replace は TH073（孤児参照） |
| `checksum_ok` / `allow_checksum` | チェックサム不一致は TH070（allow時除く） |
| `corrupt` | True は TH070 |
| `conflict` | True は TH073（解消不能なオプション競合） |
| `head_y_max` | CapHeight参照（宣言'H'が無い場合） |
| `band` | Baseline/CapHeight帯域半幅の明示上書き |

Modify 内 asm の絶対参照（CALL等、既知WS/RS）は TH073、
ただし TH116 条件（禁止スロットへのWS、範囲外RS）が優先する。

## 抽出（3.6.1）

- 区間（on→off*→on）の割線で方向判定（短軸変位 ≤ 長軸の1/4、厳密分数）、
  射影区間は二次曲線の真の極値、構成頂点は区間内の原頂点、
  代表点は最小頂点番号。
- ペア形成: 射影重なりが短い方の半分以上、同区間両側禁止、
  低側ごとに最近傍高側のみ、実材被覆率 ≥ 1/2−10^-9。
  実材判定は真の二次曲線に対する巻き数（境界を跨ぐ増減＋内部非零）。
- VerticalPair は中心最小/最大、同点で頂点集合が違えば TH067。
  HorizontalBar.Middle は重なり降順→グリフ中心距離昇順のみで
  決まらなければ TH067（U04）。
- Baseline/CapHeight は帯域内候補辺の和集合単一候補（U03、TH067なし）、
  空なら TH004。帯域半幅 `max(1, floor(UPEM/100+0.5))`。
- Contour.Extremes は on-curve優先、無ければ off-curve、同点は最小番号。

## 資源算定（5.2）

正規算定を実装: Storage配置（slot0予約、prep大域、prep局所+scratch
need(E)+シャドウ、全球tape、グリフ共有エフェメラル、関数フレーム
干渉割当=呼出鎖の最大和）、ヘルパ参照表＋依存閉包、tz列、stab予約、
呼出深度（根=prep/グリフ）、スタックピーク（演算子相対ピーク表）、
CVT/FDEF/トゥワイライト/バイトコード長。TH101（S_prog）と
TH113（オフセット起因）の区別、ちょうど65535は受理。

## undetermined になる条件（推測しない範囲）

1. `outline=None` でセレクタ抽出・DoF・TH069・輪郭依存資源が要る場合。
2. CapHeight参照が決まらない場合（宣言'H'輪郭も `head_y_max` も無い）。
3. 実材被覆率が閾値 1/2−10^-9 の数値的近傍にある場合（下記限界参照）。
4. profile記述子で判定に要るフィールドが欠ける場合（例: 対象対応付け
   対象の `glyphs` が空なら対応付け判定は行わない）。

致命的診断が既に見つかっている場合は undetermined があっても
`accepted=False` を返す（最初の致命的診断は確定しているため）。

## 既知の限界（正直な申告）

- **実材被覆率**は臨界位置での分割＋適応細分（深さ14まで）による
  数値評価で、完全な代数的厳密判定ではない。閾値近傍は undetermined
  として返し、誤判定を避ける。追加の許容誤差は入れていない。
- **AGL名→Unicode**は部分表のみ内蔵（仕様が外部のAGL 2.0全表を参照）。
  表外の名前は単一文字でなければUnicode未対応として扱うため、
  TH040/cmap判定が実物とずれる可能性がある。
- **バイトコード長**は正規形の推定値であり、バイト一致の主張ではない。
  TH111の境界近傍では実生成とずれる可能性がある。
- **asm `BYTE`** は復号可能な列でも未知効果として TH115 側に倒す
  （保守的棄却）。`CINDEX`/`MINDEX` の定数指標ケースも同様。
- スタックピーク・scratch need は仕様表に基づく近似で、asmリークや
  分岐合流の厳密な不動点解析までは行っていない。
- predict のスカラー結果は定数畳み込み可能な範囲のみ。ppem依存・
  関数呼出の実行結果は予測しない。
- 診断の同順位局所優先規則（同一構文内）は主要なもの
  （TH068>TH002、TH116優先、文脈診断優先等）を実装したが、
  全組合せの網羅は主張しない。

## 比較ハーネスへの注意

- `accepted=None` は「不一致」ではなく未判定として数えること
  （既存比較テストの流儀に合わせた）。
- 警告は致命的診断が無いときのみ返る。警告の順序はコード順→位置順。
- 資源系診断（TH101等）の position は 0 で、位置比較の対象外にすること。
- TH105/TH110/TH111 の自己テストケースは巨大ソース生成のため、
  ハーネス側で再実行する場合は時間に注意（全体で約10秒）。
