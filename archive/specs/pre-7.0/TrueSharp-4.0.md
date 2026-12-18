# TrueSharp (True#) 言語仕様書 (Version 4.0)

## 1. 言語概要と設計哲学

**TrueSharp（True#）** は、TrueType 仮想マシン（VM）の低級命令群を、現代的な静的型安全・宣言的 DSL によって制御するために設計されたフォントエンジニアリング言語です。
C# の堅牢な型システム・拡張メソッド・`unsafe` 概念と、Kotlin の Type-safe Builder DSL・不変性・単位リテラル構文を融合し、フォント制作における「絶対的な幾何学的信頼性」と「低級仮想マシンの極限制御（および意図的な破壊ハック）」を両立します。

### 1.1 コア設計原則
1. **Pure Declarative & Orthogonal Decoupling（完全宣言的・直交軸分解）**:
   開発者はスタック操作（`PUSH` / `POP`）やグラフィックスステート（`rp0`, `rp1`, 射影/自由ベクトル）を直接管理しません。ルールから直交軸（$X/Y$）を自動判定し、依存関係有向非巡回グラフ（DAG）を構築して最適化バイトコード列を自動生成します。
2. **Semantic Selection（幾何トポロジー選択）**:
   頂点インデックスのハードコード（`pt(12)` 等）を全廃。ベジェ曲線の分割数や輪郭の向きが変わっても崩壊しない幾何学的トポロジーセレクタを採用します。
3. **Tokens over CVT（意味論的トークン管理）**:
   CVT（Control Value Table）のアドレス管理を廃止。名前空間付きデザイントークンとしてステム幅を定義し、コンパイラがテーブルへ自動パッキングします。
4. **Compile-time Solvability & IUP Auto-Resolution（自由度静的解析と自動補間）**:
   全頂点の自由度（DoF）をコンパイル時に静的検証。主幹ステム以外の未拘束点は TrueType の `IUP`（Interpolate Untouched Points）命令によって滑らかさを保ちながら自動補間されます。
5. **C#-Style `unsafe` & Corruptor Engine（エスケープハッチと破壊機構）**:
   C# の `unsafe` キーワードを受け継ぎ、自由度検査をバイパスしてインライン TrueType アセンブリの直書きや、RTC（Real-Time Corruptor）風のチートバグ・スパイク突き刺し破壊（Stab）を注入できます。

---

## 2. 構文と構造 (Syntax & Structure)

ファイル拡張子は `.tsharp`（または `.tsh`）を使用します。

### 2.1 トップレベル構成
- **デザイントークン (`tokens { ... }`)**: フォント全体の共通寸法基準値。
- **環境属性 (`[Render(...)]`)**: ラスタライザの動作・スムージング・IUP ポリシー設定。
- **グリフ定義 (`glyph("Name") { ... }`)**: グリフごとのトポロジー抽出・拘束ルール・`unsafe` ブロック。

```csharp
// デザイントークン
tokens {
    val VMain = 164.funits;
    val HThin = 156.funits;
    val Serif = 30.funits;
}

// レンダリング環境属性
[Render(Mode = "1bit", Smoothing = false, Iup = true)]

// グリフ定義ビルダー
glyph("H") {
    // ...
}
```

---

## 3. 形式構文定義 (EBNF)

```ebnf
Program         ::= { TopLevelBlock } ;
TopLevelBlock   ::= TokensBlock | AttributeDecl | GlyphBlock ;

TokensBlock     ::= "tokens" "{" { TokenDecl } "}" ;
TokenDecl       ::= ( "val" | "const" ) Identifier "=" Number [ ".funits" ] ";" ;

AttributeDecl   ::= "[" "Render" "(" AttributeArgs ")" "]" ;
AttributeArgs   ::= NamedArg { "," NamedArg } ;
NamedArg        ::= Identifier "=" ( String | Boolean | Identifier ) ;

GlyphBlock      ::= [ "[" "PreserveNativeOutlines" "]" ] 
                    "glyph" "(" String ")" "{" { GlyphMember } "}" ;

GlyphMember     ::= SelectorDecl
                  | FluentRuleStmt
                  | WhenBlock
                  | UnsafeBlock ;

SelectorDecl    ::= "val" Identifier "=" SelectorExpr ";" ;
SelectorExpr    ::= "VerticalPair" "." ( "Leftmost" | "Rightmost" | Identifier )
                  | "HorizontalBar" "." ( "Middle" | "Top" | "Bottom" | Identifier )
                  | "Contour" "[" Integer "]" "." "Extremes" "." ( "Top" | "Bottom" | "Left" | "Right" )
                  | "Baseline"
                  | "CapHeight"
                  | "raw_pt" "(" [ String "," ] Integer ")" ;

FluentRuleStmt  ::= TargetRef "." ActionMethod ";" ;
TargetRef       ::= Identifier [ "." ( "Outer" | "Inner" | "Top" | "Bottom" | "Left" | "Right" ) ] ;
ActionMethod    ::= "AlignToGrid" "()"
                  | ( "Width" | "Height" ) "." "ConstrainTo" "(" [ "Tokens." ] Identifier ")"
                  | "InterpolateBetween" "(" TargetRef "," TargetRef ")" ;

WhenBlock       ::= "when" "(" "ppem" ")" "{" { MatchArm } "}" ;
MatchArm        ::= ( "in" Integer ".." Integer | "<=" Integer | "==" Integer ) 
                    "=>" TargetRef "." "Shift" "(" SignedNumber [ ".px" ] ")" [ "," ] ;

UnsafeBlock     ::= "unsafe" [ "(" UnsafeFlags ")" ] "{" { UnsafeMember } "}" ;
UnsafeFlags     ::= Identifier { ( "," | "|" ) Identifier } ;
UnsafeMember    ::= StabBlock | AsmBlock ;

StabBlock       ::= "stab" "{" { StabMember } "}" ;
StabMember      ::= "interval" "=" Integer ".frames" ";"
                  | "select" "=" ( "RandomSinglePoint" | "All" ) ";"
                  | "stepping" "=" ( "Discrete" | "Continuous" ) ";"
                  | "inject_bytecode_glitch" "=" Boolean ";"
                  | "displacement" "{" { DispMember } "}" ;

DispMember      ::= "default" "=" Integer ".funits" ";"
                  | "exceptions" "=" "{" { ExceptionArm } "}" ";" ;
ExceptionArm    ::= SelectorExpr "=>" Integer ".funits" [ "," ] ;

AsmBlock        ::= "asm" "{" { String | AsmStatement } "}" ;
```

---

## 4. 型システムとデザイントークン

### 4.1 単位付きリテラル拡張
- `164.funits`: フォントデザイン空間の整数寸法（Font Units）。
- `2.frames`: RTC チートバグエンジンの離散時間ステップ単位。
- `+0.125.px`: ピクセル空間のサブピクセル微調整単位（1/8 ピクセル刻み）。

### 4.2 トークンと CVT マッピング
- `tokens { ... }` 内で定義されたトークンは、コンパイラによって安定ソートされ、TrueType の `cvt `（Control Value Table）テーブルに自動割り当てされます。
- コード中では `Tokens.VMain` のように参照し、インデックス管理の人的ミスを完全に排除します。

---

## 5. セマンティック・セレクタ幾何解決仕様

ベジェ曲線の分割数や描画順序に依存しない幾何アルゴリズムです。
頂点フラグ（`flags & 1`）を参照し、**On-curve（曲線上）頂点を優先的に代表点（`key_pt`）として選定**します。

| セレクタ構文 | 抽出対象 | サブエッジ |
| :--- | :--- | :--- |
| `VerticalPair.Leftmost` | 最左端の垂直ステムペア | `.Outer`（外側）, `.Inner`（内側） |
| `VerticalPair.Rightmost` | 最右端の垂直ステムペア | `.Outer`（外側）, `.Inner`（内側） |
| `HorizontalBar.Middle` | グリフ垂直中央帯（15%〜85%）の横バー | `.Bottom`（下端）, `.Top`（上端） |
| `Contour[i].Extremes.Top` | 輪郭 `i` 内で $Y$ 座標が最大の頂点 | `.Default` |
| `Baseline` | $Y_{\min}$ 近傍の水平セグメント・頂点群 | `.Default` |
| `CapHeight` | $Y_{\max}$ 近傍の水平セグメント・頂点群 | `.Default` |
| `raw_pt("プ", 19)` | グリフ名と生インデックスによる直接指定 | `.Default`（`unsafe` 時のみ推奨） |

---

## 6. 静的自由度解析 (DoF Analyzer) と IUP 解決

各頂点 $P_i$ の自由度を $X$ 軸／$Y$ 軸それぞれで独立追跡します。

### 6.1 拘束状態遷移モデル
1. **`UNCONSTRAINED`（自由度 1）**: 初期状態。
2. **`GRID_ALIGNED`（自由度 0）**: `.AlignToGrid()` によるピクセル境界吸着（`MDAP[1]`）。
3. **`CVT_CONSTRAINED`（自由度 0）**: `.ConstrainTo(token)` による距離固定（`MIRP[11101]`）。
4. **`SHIFT_ALIGNED`（自由度 0）**: 同一エッジの代表点に追随（`SHP[1]`）。
5. **`INTERPOLATED`（自由度 0）**: 2点間の中間比率固定（`IP[ ]`）。
6. **`IUP_INTERPOLATED`（自由度 0）**: 未拘束点を TrueType の `IUP` で自動追随させる解決状態。

### 6.2 IUP 自動解決とコンパイル時判定規則
- グリフ定義に `iup: auto`（デフォルト）が指定されている場合、同一軸上に少なくとも 1 点以上の拘束アンカー（`GRID_ALIGNED` 等）が存在すれば、残りの `UNCONSTRAINED` 点はすべて `IUP_INTERPOLATED` へ自動遷移します。
- これにより、ベジェ曲線の制御点を個別に拘束することなく、文字全体のトポロジーの滑らかさが数学的に保証されます。
- 軸上にアンカーが 1 つも存在しない場合、または `unsafe(IgnoreDof)` が指定されていない状態で `UNCONSTRAINED` が残存した場合は、直ちに `CompileError` を送出してビルドを停止します。

---

## 7. コード生成仕様 (Codegen Specification)

### 7.1 直交軸分解
- ルールで指定された属性（幅か、高さか、エッジの主軸か）に基づき、命令を自動的に $X$ 軸パス（`SVTCA[1]`）と $Y$ 軸パス（`SVTCA[0]`）に完全分離して出力します。

### 7.2 デルタ命令（PPEM 条件分岐）の多重化エンコーディング
`when (ppem)` ブロックは、解像度（PPEM）に応じた TrueType のデルタ命令群へと自動マッピングされます。

$$\text{step} = \text{round}(\Delta \times 8)$$
$$\text{step\_code} = \begin{cases} \min(\text{step}, 8) & (\Delta > 0) \\ (\text{step} + 16) \ \& \ \text{0x0F} & (\Delta < 0) \end{cases}$$

| 対象解像度 | 生成命令 | 基準 PPEM | 引数バイト ($\text{arg}$) |
| :---: | :---: | :---: | :---: |
| $9 \le \text{PPEM} \le 24$ | `DELTAP1[ ]` (0x5D) | 9 | $((\text{PPEM} - 9) \ll 4) \mid \text{step\_code}$ |
| $25 \le \text{PPEM} \le 40$ | `DELTAP2[ ]` (0x71) | 25 | $((\text{PPEM} - 25) \ll 4) \mid \text{step\_code}$ |
| $41 \le \text{PPEM} \le 56$ | `DELTAP3[ ]` (0x72) | 41 | $((\text{PPEM} - 41) \ll 4) \mid \text{step\_code}$ |

### 7.3 スタック最適化（Word / Byte 自動昇格）
プッシュする整数値が $0 \le v \le 255$ の範囲内であれば `PUSHB[ ]` を、負数または 256 以上の場合は自動的に `PUSHW[ ]` を発行し、スタックオーバーフローやアセンブラエラーを未然に防止します。

---

## 8. `unsafe` 機構とチートバグ (Corruptor Engine)

### 8.1 安全解除フラグ
- `IgnoreDof`: 自由度静的解析（未拘束・過剰拘束エラー）を無効化。
- `RawPoints`: 幾何セレクタを介さない生インデックス（`raw_pt`）の操作を許可。
- `Asm`: `asm { ... }` によるインライン TrueType 命令の直接注入を許可。

### 8.2 チートバグ・Stab エンジン数理モデル
レトロゲームのチートバグツール（RTC）のように、時間軸（フレーム $t$）と頂点座標に対して非連続破壊を注入します。

1. **離散時間保持（Sample & Hold）**:
   $$s = \left\lfloor \frac{t}{\text{interval\_frames}} \right\rfloor$$
   指定フレーム間は完全に硬直・静止し、ステップ更新時に不連続（`Stepping = Discrete`）に急激なワープを発生させます。
2. **二峰性変位モデル (Bimodal Displacement)**:
   - **95% の頂点**: `default = 150.funits` に従い、小刻みな量子化グリッド振動で概形を維持。
   - **Exceptions / 5% の頂点**: `exceptions = { raw_pt("プ", 19) => 2500.funits }` に従い、画面端を突き破る超巨大スパイク（Stab 突き刺し）を発生。
3. **仮想マシンバイトコード汚染 (`inject_bytecode_glitch = true`)**:
   `WCVTP` による CVT テーブルへのランダム値書き込みや、不正参照点への `SHP` をバイトコード列に注入し、ラスタライザの変換演算自体を狂乱させます。

---

## 9. 完全なコード例

### ① 安全モード（高品質フォント制作）
```csharp
// ==========================================
// TrueSharp 4.0: Safe Mode Typography
// ==========================================

tokens {
    val VThick = 164.funits;
    val HThin  = 156.funits;
    val Serif  = 30.funits;
}

[Render(Mode = "1bit", Smoothing = false, Iup = true)]

glyph("H") {
    // 1. 幾何トポロジーセレクタのバインド
    val lStem = VerticalPair.Leftmost;
    val rStem = VerticalPair.Rightmost;
    val cBar  = HorizontalBar.Middle;

    // 2. X軸ルール（C# フルエント拡張メソッド）
    lStem.Outer.AlignToGrid();
    lStem.Width.ConstrainTo(Tokens.VThick);

    rStem.Outer.AlignToGrid();
    rStem.Width.ConstrainTo(Tokens.VThick);

    // 3. Y軸ルール（自動直交分解）
    Baseline.AlignToGrid();
    CapHeight.AlignToGrid();

    cBar.Bottom.AlignToGrid();
    cBar.Height.ConstrainTo(Tokens.HThin);

    // 4. 解像度別サブピクセル微調整 (C# 9+ / Kotlin パターンマッチング)
    when (ppem) {
        in 11..13 => cBar.Bottom.Shift(+0.125.px),
        <= 9      => cBar.Bottom.Shift(+0.250.px),
    }
}
```

### ② チートバグ・Stabモード（低級仮想マシン破壊）
```csharp
// ==========================================
// TrueSharp 4.0: Corruptor & Glitch Hack
// ==========================================

[Render(Mode = "1bit", Smoothing = false, Iup = false)]

glyph("サンプル") {
    // ネイティブのアウトライン形状を保持
    [PreserveNativeOutlines]

    // C# native unsafe キーワードによる安全装置の解除
    unsafe(IgnoreDof, RawPoints) {
        stab {
            interval = 2.frames;
            select = RandomSinglePoint;
            stepping = Discrete;
            inject_bytecode_glitch = true;

            // 二峰性変位モデル：大半は概形を維持し、一部頂点のみ暴走
            displacement {
                default = 150.funits;
                exceptions = {
                    raw_pt("プ", 19) => 2500.funits,
                    raw_pt("サ", 11) => 2500.funits,
                };
            }

            // インライン TrueType バイトコード直接注入
            asm {
                SVTCA[1]
                PUSHB[ ] 12 34
                WCVTP[ ]
            }
        }
    }
}
```

---

## 10. コンパイルパイプラインと診断規約

```text
[ TrueSharp ソースコード (.tsharp) ]
                │
  1. Lexer & CSharpKotlinParser
        └── [Render], tokens, glyph, fluent calls, when, unsafe のパース
                │
  2. Semantic Topology Resolver
        └── On-curve 優先の幾何エッジバインド & 代表点 (key_pt) 決定
                │
  3. Static DoF Analyzer (Solvability Checker)
        ├── IUP Auto-Resolution (非拘束点の自動補間)
        └── 未拘束エラー (TH002) 検査 [unsafe時はバイパス]
                │
  4. TrueType Bytecode Optimizer & Codegen
        ├── Pass 1: X軸 (SVTCA[1], MDAP, MIRP, SHP)
        ├── Pass 2: Y軸 (SVTCA[0], MDAP, MIRP, SHP)
        ├── Pass 3: Delta多重化 (DELTAP1..3)
        ├── Pass 4: IUP命令 (IUP[0], IUP[1])
        ├── Pass 5: PUSHB / PUSHW 自動最適化
        └── Pass 6: Unsafe Stab / Inline Asm 注入
                │
  5. FontTools TTF Packaging
        └── cvt テーブル, glyf.program, prep, fpgm のバイナリ注入
```

### 診断エラーコード一覧
- **`TH001`**: 構文エラー（中括弧不一致、不正トークン）。
- **`TH002`**: 自由度未拘束エラー（指定軸にアンカーが存在せず、IUP 補間も不可能な頂点が存在）。
- **`TH003`**: 過剰拘束警告（同一頂点に矛盾する複数の整列ルールが存在）。
- **`TH004`**: 未定義セレクタ参照エラー。
- **`TH005`**: 未定義デザイントークン参照エラー。
- **`TH006`**: Delta 解像度帯域外警告（PPEM > 56）。