# TypeHint 2.0 言語仕様書

### 排除すべき5大悪習

| 悪習の出処 | 悪習の内容 | 取り除くためのアプローチ |
| :--- | :--- | :--- |
| **VTT / TrueType** | **頂点インデックスの直接指定 (`pt(0)`)**<br>グリフを少し編集して頂点が1つ増減しただけで、番号が全てズレてヒンティングが全壊する。 | **セマンティック・セレクタ（幾何的クエリ）**<br>CSSセレクタのように「左外側の垂直エッジ」「輪郭0の最下点」として点を取得する。 |
| **TrueType VM** | **順序依存と副作用（手続き型の呪い）**<br>「Aを固定してからBを引く」といった書く順番に縛られ、参照点 `rp0` の引きずり事故が起きる。 | **依存グラフによる自動順序決定（DAG）**<br>関係性だけを宣言させ、コンパイラがトポロジカルソートして最適なバイトコード順序を導く。 |
| **Python / C** | **軸スコープの入れ子地獄 (`with axis(X)`)**<br>X軸とY軸でブロックを分けさせられる冗長性と、インデントの深まり。 | **次元の自動分解（Orthogonal Inference）**<br>`width` はX軸、`height` や `baseline` はY軸とコンパイラが自動判別する。 |
| **低級言語全般** | **CVT（制御値テーブル）の手動管理**<br>「縦ステムはCVT #1、横バーはCVT #2」といったマジックナンバーの管理が必要。 | **デザイントークン（セマンティック値）**<br>`stem: "main-v-stem"` と名付けるだけで、CVTの生成・割り当てはコンパイラが自動処理。 |
| **CAD拘束ソルバ** | **実行時エラー・矛盾による解の破綻**<br>拘束が重複（過剰拘束）したり足りなかったり（自由度放置）すると、レンダリング時に文字が崩壊する。 | **静的解析による「自由度（DoF）チェック」**<br>コンパイル時に「点4がX方向に拘束されていません」「点2が二重拘束です」とエラーを出す。 |

---

### 「TypeHint 2.0」の言語仕様

ボイラープレート（`let`, `const`, `;`, `{}` の多用）を削ぎ落とし、**「デザイン意図の宣言」** だけが残るように洗練させました。

```yaml
# 1. フォント全体のデザイントークン（CVTテーブルは全自動生成）
tokens:
  stem.vertical:   80  # 縦ステムの目標幅 (FUnits)
  stem.horizontal: 60  # 横ステムの目標幅
  bar.height:      50  # 横バーの太さ

# 2. グリフ定義
glyph "H":
  # --- 頂点をインデックスではなく「セマンティクス（幾何構造）」で捉える ---
  edges:
    left_stem:  vertical_pair(leftmost)    # 最左端の縦ペア (外側, 内側)
    right_stem: vertical_pair(rightmost)   # 最右端の縦ペア (内側, 外側)
    crossbar:   horizontal_bar(middle)     # 中央の横バー (下端, 上端)

  # --- 宣言的ルール（X/Yの指定も不要、順番も自由） ---
  rules:
    # グリッド吸着 (X/Y軸は自動判別)
    align left_stem.outer  -> grid
    align right_stem.outer -> grid
    align baseline         -> grid
    align cap_height       -> grid

    # ステム幅の拘束 (自動的にX軸のMIRP/MDRPへ)
    width  left_stem  = stem.vertical
    width  right_stem = stem.vertical

    # バーの拘束 (自動的にY軸へ)
    height crossbar   = bar.height
    align  crossbar.bottom -> cap_height.middle

    # 12ppem 以下でのみ発動するサイズ限定ルール（低解像度フォールバック）
    when ppem <= 12:
      # 小さいサイズではバーを1ピクセル上に逃がして潰れを防ぐ
      shift crossbar.top by +0.125
```

---

### 何が劇的に変わったか？

#### 1. アウトラインの修正に完全耐性を持つ（Non-destructive）
従来のヒンティング言語では、グリフのベジェ曲線の分割数を増やしたりアンカーポイントを1つ消すと、`pt(0)` 〜 `pt(11)` の番号がすべてずれてヒンティングを最初から書き直す必要がありました。
TypeHint 2.0 は **「最左端の縦エッジ (`leftmost`)」という幾何トポロジー** で追従するため、アウトラインの頂点数が増減してもコードが壊れません。

#### 2. スタックも順序も存在しない（Pure Declarative）
開発者は「どの命令を先に実行するか」を考える必要がありません。
```yaml
rules:
  width left_stem = stem.vertical
  align left_stem.outer -> grid
```
上記のように逆順で書いても、コンパイラが「`outer` を先に `grid` にスナップ（`MDAP`）させてからでなければ、`inner` へのステム（`MIRP`）は引けない」と依存グラフ（DAG）を解析し、自動的に最適な順序でバイトコードを出力します。

#### 3. コンパイル時「完全拘束」保証
CADのスケッチャーのように、すべての頂点が X / Y それぞれについて「拘束されているか」をコンパイラが数学的に検査します。
* **拘束漏れ（Under-constrained）の場合**:
  > `Error: Glyph "H", point 'crossbar.right' has unconstrained X-position. Did you forget an align or interpolate rule?`
* **競合（Over-constrained）の場合**:
  > `Error: Conflicting rules on 'right_stem.inner': Defined by width(right_stem) and align(crossbar).`

これにより、低解像度で文字が異次元に歪む「TrueType特有の不可解なバグ」を実行前に100%撲滅できます。