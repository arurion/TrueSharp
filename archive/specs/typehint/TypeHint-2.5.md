# TypeHint 言語仕様書 (Version 2.5)

## 1. 設計思想と基本方針

1. **Pure Declarative（完全宣言的）**: 命令の実行順序やスタック操作、グラフィックスステート（`rp0`, `rp1`, 射影ベクトル等）を人間が管理しない。コンパイラが依存グラフ（DAG）を構築し、最適なバイトコード列を自動生成する。
2. **Semantic Selection（幾何トポロジー選択）**: 点番号のハードコード（`pt(4)` など）を全廃。頂点が増減しても破綻しない幾何セレクタを採用する。
3. **Tokens over CVT（デザイントークン）**: CVTテーブル（制御値テーブル）のインデックス管理を廃止。意味付けされたトークン名でステム幅を管理する。
4. **Compile-time Solvability（自由度解析）**: 全頂点が $X/Y$ 軸において正しく拘束されているかをコンパイル時に静的検証し、実行時崩壊を未然に防ぐ。
5. **Escape Hatch（`unsafe` 機構）**: 実験的タイポグラフィ、メモリハック、チートバグ（Stab）のために、コンパイラの安全機構を意図的に無効化できる。

---

## 2. 構文と構造 (Syntax & Structure)

ファイルは `.th`（TypeHint）拡張子を持ち、大まかに **Token定義**、**Render設定**、**Glyph定義** の3セクションで構成されます。

```yaml
# 1. デザイントークン（フォント全体の共通基準値）
tokens:
  stem.v_main:   80  # 垂直メインステム幅 (FUnits)
  stem.h_bar:    55  # 水平横バーの太さ
  serif.length:  30

# 2. ラスタライザ環境設定
render:
  mode: "1bit"       # "1bit" (アンチエイリアスなし) | "gray" | "subpixel"
  smoothing: false   # 中間階調（スムージング）の有無

# 3. グリフごとのヒンティング定義
glyph <NameOrChar>:
  edges:    # セマンティックセレクタの定義
    ...
  rules:    # 宣言的拘束ルール
    ...
```

---

## 3. セマンティック・セレクタ (Semantic Selectors)

輪郭線のトポロジーと幾何学的特徴から頂点を安全に抽出します。アウトラインのベジェ分割数や頂点順序が変更されてもコードが壊れません。

| セレクタ構文 | 抽出対象 |
| :--- | :--- |
| `vertical_pair(leftmost)` | 最左端にある縦ステム（外側エッジ, 内側エッジ）のペア |
| `vertical_pair(rightmost)` | 最右端にある縦ステムのペア |
| `horizontal_bar(middle)` | 中央付近を貫く横バー（下エッジ, 上エッジ）のペア |
| `contour[0].extremes.top` | 輪郭0番の中でY座標が最大となる頂点 |
| `baseline` | ベースライン上に位置する頂点群（自動検出） |
| `cap_height` | キャップハイト境界に位置する頂点群（自動検出） |

---

## 4. 宣言的ルール (Rules)

拘束条件を記述します。$X$ 軸／$Y$ 軸の指定は不要で、コンパイラが属性（`width` なのか `height` なのか）から自動的に射影軸（`SVTCA[X]` / `SVTCA[Y]`）を分解・割り振ります。

### 4.1 グリッド吸着と整列
```yaml
align left_stem.outer  -> grid        # MDAP[round]: グリッドのピクセル境界に吸着
align baseline         -> grid
align crossbar.bottom  -> point_ref   # 他の頂点への整列 (ALIGNEP / SHP)
```

### 4.2 距離・幅拘束
```yaml
width  left_stem  = stem.v_main      # MIRP[round,min,cvt]: トークン値でステム幅を固定
height crossbar   = stem.h_bar
```

### 4.3 比例補間
```yaml
interpolate inner_edge between: [left_stem.outer, right_stem.outer] # IP[]
```

### 4.4 解像度条件分岐（Delta命令の抽象化）
特定のサイズ（PPEM）でのみ発動する微調整ルールです。
```yaml
when ppem <= 12:
  shift crossbar.top by +0.125       # DELTAP1: 潰れ防止の微小サブピクセルシフト
```

---

## 5. 静的検査系 (DoF Analyzer)

コンパイラはコード生成前に各頂点の自由度（Degrees of Freedom）を解析します。

* **Under-constrained (拘束不足)**:
  * 警告/エラー: 頂点のある座標軸がグリッド吸着も補間もされていない場合、`CompileError: Point has unconstrained degree of freedom on X-axis` を投げてビルドを停止。
* **Over-constrained (過剰拘束・矛盾)**:
  * 警告/エラー: 同一の頂点が複数の矛盾する固定ルールに縛られている場合、警告を出力。

---

## 6. `unsafe` 機構 (Escape Hatch)

安全装置を解除し、低級命令の直接発行や意図的な形状破壊を許可するブロックです。

### 6.1 解除フラグ一覧
* `ignore_dof`: 自由度検査（過剰拘束・未拘束）を完全にバイパスする。
* `raw_points`: 生の頂点番号（`raw_pt(12)`）の直接操作を許可する。
* `asm`: インラインTrueTypeバイトコードの直接記述を許可する。
* `memory`: ストレージエリア（`WS` / `RS`）への直読み書きを許可する。

---

## 7. チートバグ・Stab拡張仕様 (Corruptor Engine)

レトロゲームのチートバグツール（RTC）のように、メモリ空間や頂点群に対して時間差・局所的な破壊を注入するための構文です。

```yaml
glyph "サンプル":
  unsafe(ignore_dof, corruptor):
    stab:
      target: "サ".."ル"          # 破壊対象のグリフ範囲
      interval: 2.frames         # 破壊を注入する時間間隔（ステップ）
      
      # 頂点ごとの可動域制御
      distribution:
        bounded:
          ratio: 95%             # 95%の頂点
          range: +/- 180.funits  # 局所的な揺らぎに限定（大まかな配置を維持）
        unbounded:
          ratio: 5%              # 5%の頂点のみ
          range: infinite        # 制限なし（スパイク状に画面を突き破る）

      # 時間軸の挙動（スムーズ補間を廃止）
      motion:
        interpolation: none      # サイン波補間を禁止し、ステップ移動（Sample & Hold）
        hold_time: 4.frames      # 刺された状態で数フレーム硬直
```

---

## 8. 完全なコード例

### ① 安全モード（通常のフォント制作）
```yaml
tokens:
  stem.v_thick: 75
  bar.h_thin:   45

glyph "H":
  edges:
    l_stem: vertical_pair(leftmost)
    r_stem: vertical_pair(rightmost)
    c_bar:  horizontal_bar(middle)

  rules:
    # X軸拘束（自動判定）
    align l_stem.outer -> grid
    width l_stem = stem.v_thick
    align r_stem.outer -> grid
    width r_stem = stem.v_thick

    # Y軸拘束（自動判定）
    align baseline -> grid
    align cap_height -> grid
    align c_bar.bottom -> grid
    height c_bar = bar.h_thin

    when ppem in [11..13]:
      shift c_bar.bottom by +0.125
```

### ② グリッチ・チートバグモード（破壊表現）
```yaml
render:
  mode: "1bit"
  smoothing: false

glyph "サンプル":
  # 普段はオリジナルの字形を完全維持
  preserve_native_outlines: true

  # ピンポイントのチートバグ注入
  unsafe(ignore_dof, raw_points):
    stab:
      interval: 2.frames
      select: random_single_point  # 1ステップにつき1箇所のみ刺す
      
      # 大半は配置を維持し、一部のみ暴走
      displacement:
        default: bounded(150.funits)
        exceptions: [raw_pt("プ", 19), raw_pt("サ", 11)] -> unbounded(2500.funits)

      # カクカクしたレトロチートバグ特有の不連続ワープ
      stepping: discrete
```

---

### コンパイラが生成するパイプライン

```text
[TypeHint ソースコード (.th)]
          │
          ├── 構文解析（AST生成）
          │
          ├── 静的自由度解析（DoF Checker） ── [unsafe時はスキップ]
          │
          ├── 直交軸（X/Y）の自動分解 & 依存関係DAGのトポロジカルソート
          │
          ├── CVTテーブル・デザイントークンの自動パッキング
          │
          └── TrueTypeバイトコード（fpgm, prep, glyf.instructions）の最適化出力
```

この仕様により、日常的なフォントヒンティングでは**現代の型安全・宣言的言語**として最高水準の堅牢性を提供し、同時に**レトロゲームのチートバグやサイバーパンクな演出を行いたい時には低級仮想マシンを限界まで蹂躙できる**二面性を備えた言語として成立しています。