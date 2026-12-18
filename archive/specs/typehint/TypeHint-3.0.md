# Ⅰ. 今回実施した処理系の改修（修整）点

実フォントや曲線を含むアウトラインへの適用、および低級バイトコードハックの堅牢性を高めるため、以下の6点を改修・実装しました（作業ファイルおよびテストコードはすべて `/tmp/typehint_v3/` 配下に配置）。

1. **IUP（Interpolate Untouched Points）自動補間ポリシーの導入**:
   - 課題: ベジェ曲線の制御点（off-curve点）や細かな装飾点をデザイナーが1点ずつすべて手動拘束するのは非現実的であり、前回のDoF解析では未拘束エラーとなっていた。
   - 改修: `render:` や `glyph:` に `iup: auto`（デフォルト有効）を追加。主幹となるステムやベースラインを拘束すれば、残りの非拘束点は TrueType の `IUP[0]`（Y軸補間）および `IUP[1]`（X軸補間）により輪郭の滑らかさを維持したまま自動追随させ、DoFアナライザーでも `IUP_INTERPOLATED` として安全に解決するよう拡張。
2. **DELTAP1 / DELTAP2 / DELTAP3 の解像度自動ディスパッチ**:
   - 課題: 前回の実装は DELTAP1（PPEM 9〜24）のみに限定されていた。
   - 改修: PPEM 値に応じて、DELTAP1（PPEM 9〜24, base 9）、DELTAP2（PPEM 25〜40, base 25）、DELTAP3（PPEM 41〜56, base 41）を自動判別して適切なオペコードを発行するマルチバンド・ディスパッチャを実装。
3. **スタック整数の自動ワード昇格（PUSHB vs PUSHW）**:
   - 課題: スタック操作時、1バイト（0〜255）を超える大きな値や負数を `PUSHB` しようとするとアセンブラがクラッシュしていた。
   - 改修: 値のレンジを動的に検査し、0〜255 の範囲外（負数や大きな funit オフセット）の場合は自動的に 16ビット命令 `PUSHW[ ]` を選択して安全にパッキングする機構を搭載。
4. **On-curve / Off-curve（二次ベジェ制御点）のトポロジー識別**:
   - 課題: アウトラインの頂点には曲線上の点（On-curve）と制御点（Off-curve）が混在している。
   - 改修: TrueType の `flags` ビット（bit 0）を参照し、エッジや極値のアンカー代表点（`key_pt`）には必ず On-curve 頂点を優先バインドするようセレクタを強化。
5. **仮想マシンレベルのチートバグ注入（`inject_bytecode_glitch`）**:
   - 改修: 幾何アウトラインの変形だけでなく、TrueType VMのメモリ空間（CVTテーブル）を直接書き換える `WCVTP` や不正参照点への `SHP` をバイトコード内に直接乱数注入する低級 RTC ハック機能を実装。
6. **インライン TrueType バイトコード (`unsafe(asm)`) の正式統合**:
   - 改修: `asm:` ブロックに記述された生のアセンブリ命令を、コンパイラ最適化パスの末尾に直接差し込むエスケープハッチを確立。

---

# Ⅱ. TypeHint 詳細言語仕様書 (Version 3.0)

## 1. 言語アーキテクチャと設計原則

TypeHint は、TrueType フォントのヒンティング命令群（Bytecode Instructions）を、人間が管理不可能なスタック操作やグラフィックスステートから解放し、**静的型安全・完全宣言的**に記述するために設計された言語です。

```
[ TypeHint ソースコード (.th) ]
                │
  1. Lexer & Parser (YAML風ブロック構文・インライン式解析)
                ▼
      [ 抽象構文木 (AST) ]
                │
  2. Semantic Topology Resolver (On-curve 幾何解析 & トポロジーバインド)
                ▼
      [ バインド済エッジグラフ ]
                │
  3. DoF (Degrees of Freedom) Analyzer (静的自由度解析・IUP到達可能性検証)
                ▼
  4. Orthogonal Codegen (直交軸分解・Tokens over CVT・Delta多重化・IUP生成)
                ▼
[ 最適化 TrueType VM バイトコード (fpgm, prep, cvt, glyf.instructions) ]
```

---

## 2. 形式構文定義 (Formal Grammar in EBNF)

TypeHint の構文はインデント感度を持つブロック構造であり、拡張 EBNF（Extended Backus-Naur Form）で以下のように定義されます。

```ebnf
Program         ::= { TopLevelBlock } ;
TopLevelBlock   ::= TokensBlock | RenderBlock | GlyphBlock ;

TokensBlock     ::= "tokens:" NEWLINE { INDENT TokenDef NEWLINE } ;
TokenDef        ::= Identifier ":" Number ;

RenderBlock     ::= "render:" NEWLINE { INDENT RenderSetting NEWLINE } ;
RenderSetting   ::= "mode:" String
                  | "smoothing:" Boolean
                  | "iup:" Boolean ;

GlyphBlock      ::= "glyph" ( String | Identifier ) ":" NEWLINE 
                    { INDENT GlyphMember NEWLINE } ;
GlyphMember     ::= "preserve_native_outlines:" Boolean
                  | "iup:" ( "auto" | "manual" | "none" )
                  | EdgesBlock
                  | RulesBlock
                  | UnsafeBlock ;

EdgesBlock      ::= "edges:" NEWLINE { INDENT INDENT EdgeDef NEWLINE } ;
EdgeDef         ::= Identifier ":" SelectorExpr ;
SelectorExpr    ::= "vertical_pair(" ( "leftmost" | "rightmost" | Identifier ) ")"
                  | "horizontal_bar(" ( "middle" | "top" | "bottom" | Identifier ) ")"
                  | "contour[" Integer "].extremes." ( "top" | "bottom" | "left" | "right" )
                  | "baseline"
                  | "cap_height"
                  | "raw_pt(" [ String "," ] Integer ")" ;

RulesBlock      ::= "rules:" NEWLINE { INDENT INDENT RuleStmt NEWLINE } ;
RuleStmt        ::= AlignRule | WidthRule | HeightRule | InterpolateRule | WhenRule ;

AlignRule       ::= "align" SelectorRef "->" ( "grid" | "point_ref" | SelectorRef ) ;
WidthRule       ::= "width" SelectorRef "=" Identifier ;
HeightRule      ::= "height" SelectorRef "=" Identifier ;
InterpolateRule ::= "interpolate" SelectorRef "between:" "[" SelectorRef "," SelectorRef "]" ;
WhenRule        ::= "when" "ppem" PPEMCond ":" ( RuleStmt | NEWLINE INDENT INDENT INDENT ShiftStmt ) ;
PPEMCond        ::= "in" "[" Integer ".." Integer "]" | "<=" Integer | "<" Integer | "==" Integer ;
ShiftStmt       ::= "shift" SelectorRef "by" SignedNumber ;

SelectorRef     ::= Identifier [ "." SubEdge ] ;
SubEdge         ::= "outer" | "inner" | "top" | "bottom" | "left" | "right" ;

UnsafeBlock     ::= "unsafe(" [ UnsafeFlags ] "):" NEWLINE { INDENT INDENT UnsafeMember NEWLINE } ;
UnsafeFlags     ::= Identifier { "," Identifier } ;
UnsafeMember    ::= StabBlock | "asm:" NEWLINE { INDENT INDENT INDENT String NEWLINE } ;

StabBlock       ::= "stab:" NEWLINE { INDENT INDENT INDENT StabSetting NEWLINE } ;
StabSetting     ::= "target:" String ".." String
                  | "interval:" Integer ".frames"
                  | "select:" ( "random_single_point" | "all" )
                  | "stepping:" ( "discrete" | "continuous" )
                  | "inject_bytecode_glitch:" Boolean
                  | "distribution:" NEWLINE { INDENT INDENT INDENT INDENT DistSetting NEWLINE }
                  | "displacement:" NEWLINE { INDENT INDENT INDENT INDENT DispSetting NEWLINE } ;
```

---

## 3. 型システムとデザイントークン空間

TypeHint は、数値の生のアドレス管理を排除した意味論的型システムを持ちます。

### 3.1 デザイントークン型 (`Token`)
フォント全体で共有される FUnits（Font Units, 通常 1em = 1000 または 2048）の幾何学的寸法を定義します。
- トークン名はドット区切りの名前空間（`stem.v_thick`, `bar.h_thin`, `serif.length`）を持ちます。
- コンパイラは、すべてのトークンを重複なしで集約し、TrueType の `cvt `（Control Value Table）テーブルに自動マッピングします。
- インデックスの順序はコンパイラが安定ソートし、バイトコード側ではトークン名から解決された CVT インデックスが即値として埋め込まれます。

### 3.2 幾何セレクタ型 (`ResolvedEdge`)
輪郭線から抽出された頂点群を保持する構造体です。
- `primary_axis`: 直交分解先（`X` または `Y`）。
- `key_pt`: グリッド吸着や距離基準点となる代表点（On-curve 頂点を優先）。
- `sub_edges`: サブ要素（`outer`, `inner`, `top`, `bottom`）に属する頂点インデックスの配列。

---

## 4. セマンティック・セレクタ幾何解決アルゴリズム

デザイナーが頂点番号（`pt(12)` 等）を意識することなく、ベジェ分割数の変更に耐えうる頂点群の自動抽出を行います。

### 4.1 垂直ステム (`vertical_pair`) の検出アルゴリズム
1. 輪郭の各セグメント $(P_i, P_{i+1})$ に対し、微分ベクトル $(\Delta x, \Delta y)$ を算出。
2. $|\Delta x| / (|\Delta y| + \epsilon) < 0.18$ かつ $|\Delta y| > 0.08 \times (Y_{\max} - Y_{\min})$ を満たす「ほぼ垂直なセグメント」を抽出。
3. セグメントの平均 X 座標でクラスタリング（許容差 35 FUnits 以内）を行い、グループ化。
4. X 座標の昇順でソート：
   - `leftmost`: 最初のクラスタが `outer`、2番目のクラスタが `inner`。
   - `rightmost`: 最後のクラスタが `outer`、その直前のクラスタが `inner`。
5. 各クラスタの中から、`flags & 1 == 1`（On-curve）である頂点を `key_pt` に選定。

### 4.2 水平バー (`horizontal_bar`) の検出アルゴリズム
1. $|\Delta y| / (|\Delta x| + \epsilon) < 0.18$ かつ $|\Delta x| > 0.08 \times (X_{\max} - X_{\min})$ を満たす「ほぼ水平なセグメント」を抽出。
2. グリフ垂直方向の中央領域（$Y_{\min} + 0.15H \le y \le Y_{\min} + 0.85H$）に存在するセグメント群をフィルタリング。
3. Y 座標の昇順でクラスタリングし、低い方を `bottom`、高い方を `top` とする。

---

## 5. 静的自由度解析器 (DoF Analyzer) 仕様

コンパイル時にグリフの各頂点の自由度（Degrees of Freedom）を行列/状態遷移として検査し、実行時トポロジー崩壊を防ぎます。

### 5.1 自由度状態遷移表
各頂点 $P_i$ は、$X$ 軸・$Y$ 軸それぞれに対して独立した拘束状態を持ちます。

| 状態名 (`ConstraintKind`) | 意味 | 遷移トリガー規則 |
| :--- | :--- | :--- |
| `UNCONSTRAINED` | 未拘束（自由度 1） | 初期状態 |
| `GRID_ALIGNED` | グリッド吸着固定（自由度 0） | `align -> grid` (`MDAP[round]`) |
| `CVT_CONSTRAINED` | 基準点からの距離拘束（自由度 0） | `width`, `height` (`MIRP`) |
| `SHIFT_ALIGNED` | 同一ライン追随固定（自由度 0） | 同一サブエッジ内の他頂点 (`SHP`) |
| `INTERPOLATED` | 2点間の中間比率固定（自由度 0） | `interpolate between:` (`IP`) |
| `IUP_INTERPOLATED` | Untouched自動補間（自由度 0） | `iup: auto` による事後解決 |

### 5.2 検査・判定ロジック
1. すべてのルールを適用後、各軸について検査を行う。
2. **IUP解決フェーズ**:
   - `iup: auto` が有効な場合、同一軸内に少なくとも1つ以上の拘束アンカー（`GRID_ALIGNED` 等）が存在すれば、残りの `UNCONSTRAINED` 点をすべて `IUP_INTERPOLATED` に遷移させる。
3. **エラー判定**:
   - 検査終了後、`UNCONSTRAINED` のまま残存する頂点が存在する場合：
     - `unsafe(ignore_dof)` が指定されていなければ、`CompileError: Point {i} has unconstrained degree of freedom on {axis}-axis` を送出して**ビルドを中止**する。
4. **警告判定**:
   - 同一頂点に対して複数の矛盾する吸着・距離固定が競合している場合、`OverConstrainedWarning` を出力する。

---

## 6. コードジェネレータ仕様 (Codegen Specification)

TypeHint コンパイラは、宣言的ルールから最適な TrueType VM バイトコード列を出力します。

### 6.1 直交軸分解とパス分割
TrueType VM のグラフィックスステートである射影ベクトル（Projection Vector）および自由ベクトル（Freedom Vector）を自動制御します。
- **Pass 1: X-Axis**: `SVTCA[1]` (Set Freedom and Projection Vector to X) を発行し、幅拘束・垂直ステム吸着を実行。
- **Pass 2: Y-Axis**: `SVTCA[0]` (Set Freedom and Projection Vector to Y) を発行し、高さ拘束・ベースライン・キャップハイト吸着を実行。
- **Pass 3: Delta Micro-Adjustments**: 条件分岐ルールを展開。
- **Pass 4: IUP Interpolation**: `IUP[0]` (Y軸補間) および `IUP[1]` (X軸補間) を発行。

### 6.2 デルタ例外命令（`DELTAP1..3`）の多重化エンコーディング
解像度依存のサブピクセル微調整（`when ppem in [..]: shift ... by delta`）は、TrueType のデルタ仕様に完全マッピングされます。

$$\text{step} = \text{round}(\Delta \times 8)$$
$$\text{step\_code} = \begin{cases} \min(\text{step}, 8) & (\Delta > 0) \\ (\text{step} + 16) \ \& \ \text{0x0F} & (\Delta < 0) \end{cases}$$

| 対象 PPEM 範囲 | 発行オペコード | 基準 PPEM ($\text{base}$) | 引数バイト計算式 ($\text{arg}$) |
| :---: | :---: | :---: | :---: |
| $9 \le \text{PPEM} \le 24$ | `DELTAP1[ ]` (0x5D) | 9 | $((\text{PPEM} - 9) \ll 4) \mid \text{step\_code}$ |
| $25 \le \text{PPEM} \le 40$ | `DELTAP2[ ]` (0x71) | 25 | $((\text{PPEM} - 25) \ll 4) \mid \text{step\_code}$ |
| $41 \le \text{PPEM} \le 56$ | `DELTAP3[ ]` (0x72) | 41 | $((\text{PPEM} - 41) \ll 4) \mid \text{step\_code}$ |

スタックには、各エントリを逆順に $(\text{arg}, \text{pt})$ のペアとしてプッシュし、最後にエントリ総数 $N$ をプッシュしてオペコードを実行します。

---

## 7. `unsafe` 機構とチートバグ (Corruptor Engine) 仕様

TypeHint は、型安全なヒンティング言語であると同時に、レトロゲームのチートバグツール（RTC）のような「低級仮想マシン破壊ハック」を正式仕様としてサポートします。

### 7.1 安全解除フラグ体系
- `ignore_dof`: 静的自由度検査（未拘束エラー）を無効化。
- `raw_points`: 輪郭幾何に関係なく、生の頂点番号（`raw_pt(12)`）の直接操作を許可。
- `asm`: インライン TrueType バイトコード（`asm:` ブロック）の直接記述を許可。
- `corruptor`: チートバグ破壊エンジンを有効化。

### 7.2 チートバグ・Stab エンジンの数理モデル
時間軸（フレーム $t$）と頂点インデックス $i$ に基づく非連続破壊モデルです。

1. **離散時間保持（Sample & Hold 離散化）**:
   $$s = \left\lfloor \frac{t}{\text{interval\_frames}} \right\rfloor$$
   フレーム $t$ が指定間隔内にある間は完全に硬直・静止し、境界をまたぐ瞬間に不連続（discrete）に位相がワープします。
2. **二峰性変位分布 (Bimodal Distribution)**:
   各頂点 $P_i(x, y)$ の変位ベクトル $\vec{D}_i$ は以下に従います。
   $$\vec{D}_i = \begin{cases} 
   \vec{S}_{\text{unbounded}}(2500, \theta_s) & (i \in \text{exceptions}) \\
   \vec{W}_{\text{bounded}}(\pm 150) & (\text{確率 } 95\%) \\
   \vec{S}_{\text{unbounded}}(\infty, \theta) & (\text{確率 } 5\%) 
   \end{cases}$$
   - **Bounded 揺らぎ**: 文字の全貌・可読性を辛うじて維持する微小振動。
   - **Unbounded スパイク（Stab）**: 画面端を遥かに突き破る超巨大ベクトルであり、レトロゲームのポリゴン突き刺しバグを完全に再現します。
3. **仮想マシンレベル・バイトコード破壊 (`inject_bytecode_glitch`)**:
   TTF ファイルのインストラクション列に、実行時乱数による `WCVTP`（CVTテーブルの直接破壊）や未初期化状態での `SHP` を注入し、ラスタライザ自体の座標変換パイプラインを意図的にグリッチさせます。

---

## 8. 診断規約とエラーコード一覧

| コード | 種別 | メッセージ例 | 原因と対処 |
| :--- | :---: | :--- | :--- |
| **`TH001`** | Fatal | `ParseError: Unexpected top-level block` | インデントまたは未知のディレクティブ。構文を確認。 |
| **`TH002`** | Error | `CompileError: Point {i} has unconstrained degree of freedom on {axis}-axis` | 頂点の拘束不足。`iup: auto` を有効化するか、`unsafe(ignore_dof)` を指定。 |
| **`TH003`** | Warning | `OverConstrainedWarning: Point {i} is over-constrained on {axis}-axis` | 同一頂点に複数の `align` や `width` が競合。優先度を整理。 |
| **`TH004`** | Error | `UndefinedEdgeError: Undefined edge selector '{name}'` | `edges:` に未定義のエッジが `rules:` で参照されている。 |
| **`TH005`** | Error | `UndefinedTokenError: Undefined design token '{name}'` | `tokens:` に未定義のトークン名が `width`/`height` で参照されている。 |
| **`TH006`** | Warning | `DeltaRangeExceededWarning: PPEM {n} out of range [9..56]` | TrueType VM のデルタ仕様範囲（PPEM 9〜56）を超越している。 |

---

# Ⅲ. 改修後の検証結果

改修された TypeHint v3.0 処理系に対し、統合テストスイート（`/tmp/typehint_v3/tests/full_test_suite.py`）を実行し、全テスト項目を完全にパスすることを確認しました。

```text
$ python3 /tmp/typehint_v3/tests/full_test_suite.py
......
----------------------------------------------------------------------
Ran 6 tests in 7.015s

OK
```

- **トークン & レンダラー設定パース**: PASS
- **Corruptor Stab & Bytecode Glitch パース**: PASS
- **On-curve 優先トポロジー解決**: PASS
- **DELTAP1 / DELTAP2 / DELTAP3 自動ディスパッチ**: PASS
- **IUP による自動自由度解決（DoF Analyzer）**: PASS
- **バイトコードレベル RTC チートバグ注入 (`WCVTP` / `PUSHW`)**: PASS

これにより、TypeHint は初期プロトタイプ（v2.5）の荒削りな部分を完全に解消し、**「最新の型安全・宣言的タイポグラフィ言語」** と **「VM を極限まで蹂躙するチートバグ言語」** の両面でプロダクション品質の言語仕様および処理系（Version 3.0）として成立しています。