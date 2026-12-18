# TrueSharp (True#) 言語仕様書 (Language Specification)

- **バージョン**: 6.0.0-draft
- **作成日 / 最終更新日**: 2026-09-15
- **ステータス**: Draft

---

## 1. 概要と表記規則 (Introduction & Conventions)

### 1.1 目的と設計思想 (Goals & Design Principles)
**TrueSharp (True#)** は、TrueType 仮想マシン (VM) をターゲットとする高水準・静的型安全・マルチパラダイム言語である。
フォント制作における幾何学的トポロジー制御と、TrueType VM が内在的に備えるチューリング完全な汎用計算能力を統合し、「静的タイポグラフィ」「フォント内プログラマブル計算」「低級 VM 破壊工学」の三領域を直交的に記述することを目的とする。

本言語のコア設計原則は以下の通りである：

1. **Safe by Default, Unsafe by Escape-Hatch**:
   全頂点の自由度（DoF）をコンパイル時に静的検証し、幾何学的崩壊を未然に防止する。低級スタック操作や生インデックス操作、意図的グリッチ注入は `unsafe` スコープ内に隔離する。
2. **Native Turing-Completeness (Font-as-a-Computer)**:
   TrueType の Storage Area および制御フロー命令（`RS`, `WS`, `JROT`, `LOOPCALL` 等）を第一級の言語機能として抽象化し、VM 上で任意のアルゴリズム（オートマトン、反復計算、動的幾何生成）を安全かつ平易に記述可能とする。
3. **Semantic Topology over Raw Index**:
   頂点番号のハードコードを排し、幾何学的意味（外側輪郭、極値点、対称ペア）に基づいたトポロジーセレクタを採用する。
4. **Orthogonal Axis Decoupling & Auto-Solvability**:
   $X$ 軸／$Y$ 軸の射影・自由ベクトル管理、デルタ命令（PPEM 条件分岐）のエンコーディング、未拘束点の IUP（Interpolate Untouched Points）補間をコンパイラが自動解決する。

### 1.2 表記規則 (Notation & Terminology)
本仕様書における要求レベルの定義は RFC 2119 に準拠する。
- **MUST / MUST NOT**: 絶対的な仕様要件、または禁止事項を示す。
- **SHOULD / SHOULD NOT**: 特定の理由がない限り従うべき推奨事項を示す。
- **MAY**: 任意の実装選択肢を示す。

構文の定義には拡張バッカス・ナウア記法 (EBNF) を使用する。
- `[ ... ]`: 省略可能（0回または1回）
- `{ ... }`: 0回以上の繰り返し
- `( ... | ... )`: いずれか1つの選択
- `" ... "`: 終端文字列リテラル

---

## 2. 字句構造 (Lexical Structure)

### 2.1 文字セットとエンコーディング (Character Set & Encoding)
ソースコードは **UTF-8** でエンコードされなければならない (MUST)。BOM (Byte Order Mark) は許容されるが、コンパイラはこれを無視して処理しなければならない。

### 2.2 空白と改行 (Whitespace & Newlines)
空白文字（スペース `U+0020`、水平タブ `U+0009`）および改行文字（`LF` `U+000A`、`CRLF` `U+000D` `U+000A`）はトークンの区切りとしてのみ機能し、文法的な意味（オフサイドルール等）を持たない。文の終端はセミコロン `;` によって明示される。

### 2.3 コメント (Comments)
- **単一行コメント**: `//` からその行の終端まで。
- **複数行コメント**: `/*` から `*/` まで。ネストは禁止される (MUST NOT)。

### 2.4 識別子 (Identifiers)
識別子は英字（`a-z`, `A-Z`）、アンダースコア（`_`）、および非先頭位置の数字（`0-9`）から構成される。
大文字と小文字は厳格に区別される (Case-sensitive)。

```regex
Ident ::= [a-zA-Z_][a-zA-Z0-9_]*
```

### 2.5 予約語 (Keywords)
以下のトークンは予約語として定義され、識別子として使用することはできない。

```text
asm         compose     default     metrics     rsb         var
compute     const       else        preserve    select      when
contour     discrete    for         raw_pt      stab        while
continuous  frames      funits      rs          tokens
cvt         glyph       if          safe        true
delta       in          interpolate px          unsafe
false       lsb         pair        random      val
```

### 2.6 リテラル (Literals)

#### 2.6.1 数値および単位付きリテラル (Dimensioned Literals)
- **整数**: 10進数（`164`）、16進数（`0x7F`）。
- **フォント単位 (Font Units)**: 整数リテラルに `.funits` を付与。設計空間の絶対寸法を示す。
- **フレーム単位 (Frames)**: 整数リテラルに `.frames` を付与。時間軸ステップを示す。
- **ピクセル単位 (Pixels)**: 浮動小数点または符号付き数値に `.px` を付与。グリッド・描画空間を示す。

```ebnf
IntLiteral      ::= [ "-" | "+" ] ( DecDigits | HexDigits ) ;
DecDigits       ::= [0-9]+ ;
HexDigits       ::= "0x" [0-9a-fA-F]+ ;
FloatLiteral    ::= [ "-" | "+" ] [0-9]+ "." [0-9]+ ;

FUnitsLiteral   ::= IntLiteral ".funits" ;
FramesLiteral   ::= IntLiteral ".frames" ;
PixelLiteral    ::= ( IntLiteral | FloatLiteral ) ".px" ;
```

#### 2.6.2 文字列リテラル
ダブルクォーテーション `"` で囲まれた文字列。エスケープシーケンス（`\n`, `\t`, `\"`, `\\`）をサポートする。

#### 2.6.3 真偽値リテラル
`true` および `false`。

### 2.7 演算子と区切り文字 (Operators & Delimiters)
以下の記号列が字句要素として予約される。

```text
+   -   *   /   %   ^   &   |   ~   !
==  !=  <   <=  >   >=  &&  ||
=   +=  -=  *=  /=  =>  ..
(   )   {   }   [   ]   ;   ,   .   :
```

---

## 3. 型システム (Type System)

本言語は静的型付けを採用し、コンパイル時にすべての式および変数の型を確定する。

### 3.1 プリミティブ型 (Primitive Types)
- **`int`**: 符号付き 32 ビット整数。TrueType VM の内部では主として 16 ビット固定小数点または 26.6 形式として扱われるが、コンパイル時にビット幅検査が行われる。
- **`bool`**: 真偽値。
- **`funits`**: フォント設計空間の寸法型。整数型との暗黙の変換は禁止される (MUST NOT)。
- **`px`**: 描画空間のピクセル寸法型（26.6 固定小数点形式に対応）。
- **`frames`**: 離散時間ステップ型。

### 3.2 抽象参照型 (Geometric & Topology Types)
- **`Selector`**: 幾何学的頂点集合を束縛する不変オブジェクト。
- **`PointRef`**: グリフ内の特定の代表点（`key_pt`）への参照。
- **`EdgeRef`**: ステムの内側または外側の境界参照（`.Outer`, `.Inner` 等）。

### 3.3 計算メモリ型 (Storage Area Tape Types)
- **`tape<T, N>`**: TrueType の Storage Area（`RS` / `WS`）に直接マップされる固定長配列。`T` は要素型、`N` はコンパイル時定数整数。

```csharp
tape<int, 64> memory; // Storage Area の 0..63 スロットを占有
```

### 3.4 型の等価性と型変換 (Type Equivalence & Conversion)
- 構造的型付けではなく名前的型付け（Nominal Typing）を採用する。
- **単位の変換**:
  - `funits` から `px` への直接変換は静的には不許可。コンパイラが現在の `PPEM`（Pixels Per Em）およびヘッド情報（`unitsPerEm`）に基づき、以下の式に従ってバイトコードを生成する。
    $$\text{pixels} = \frac{\text{funits} \times \text{PPEM}}{\text{unitsPerEm}}$$

---

## 4. 構文規則 (Syntax & Grammar)

### 4.1 プログラム構造 (Program Structure)
```ebnf
Program         ::= { TopLevelItem } ;
TopLevelItem    ::= TokensDecl
                  | MetricsDecl
                  | KerningDecl
                  | RenderAttribute
                  | GlyphDecl ;

TokensDecl      ::= "tokens" "{" { TokenBinding } "}" ;
TokenBinding    ::= ( "val" | "const" ) Ident "=" FUnitsLiteral ";" ;

MetricsDecl     ::= "metrics" "(" StringLiteral ")" "{" { MetricProperty } "}" ;
MetricProperty  ::= ( "advance" | "lsb" | "rsb" ) "=" FUnitsLiteral ";" ;

KerningDecl     ::= "kerning" "{" { KerningPair } "}" ;
KerningPair     ::= "pair" "(" StringLiteral "," StringLiteral ")" "=>" FUnitsLiteral ";" ;

RenderAttribute ::= "[" "Render" "(" AttributeList ")" "]" ;
AttributeList   ::= AttributeArg { "," AttributeArg } ;
AttributeArg    ::= Ident "=" ( StringLiteral | BooleanLiteral | Ident ) ;
```

### 4.2 グリフ宣言 (Glyph Declarations)
```ebnf
GlyphDecl       ::= [ "[" "PreserveNativeOutlines" "]" ]
                    "glyph" "(" StringLiteral ")" "{" { GlyphMember } "}" ;

GlyphMember     ::= SelectorBinding
                  | CompositionStmt
                  | FluentRuleStmt
                  | ComputeBlock
                  | WhenBlock
                  | UnsafeBlock ;

SelectorBinding ::= "val" Ident "=" SelectorExpr ";" ;

SelectorExpr    ::= "VerticalPair" "." ( "Leftmost" | "Rightmost" | Ident )
                  | "HorizontalBar" "." ( "Middle" | "Top" | "Bottom" | Ident )
                  | "Contour" "[" IntLiteral "]" "." "Extremes" "." ( "Top" | "Bottom" | "Left" | "Right" )
                  | "Baseline"
                  | "CapHeight"
                  | "raw_pt" "(" [ StringLiteral "," ] IntLiteral ")" ;

CompositionStmt ::= "compose" "(" StringLiteral { "," StringLiteral } ")" ";" ;

FluentRuleStmt  ::= TargetRef "." RuleCall ";" ;
TargetRef       ::= Ident [ "." ( "Outer" | "Inner" | "Top" | "Bottom" | "Left" | "Right" ) ] ;
RuleCall        ::= "AlignToGrid" "()"
                  | ( "Width" | "Height" ) "." "ConstrainTo" "(" TokenRef ")"
                  | "InterpolateBetween" "(" TargetRef "," TargetRef ")" ;

TokenRef        ::= [ "Tokens." ] Ident ;
```

### 4.3 チューリング完全計算ブロック (Compute Block)
```ebnf
ComputeBlock    ::= "compute" "{" { ComputeMember } "}" ;

ComputeMember   ::= TapeDecl
                  | VariableDecl
                  | ComputeStmt ;

TapeDecl        ::= "tape" "<" TypeName "," IntLiteral ">" Ident ";" ;
VariableDecl    ::= ( "var" | "val" ) Ident [ ":" TypeName ] "=" Expr ";" ;

ComputeStmt     ::= AssignStmt
                  | IfStmt
                  | WhileStmt
                  | ForStmt
                  | ProjectStmt ;

AssignStmt      ::= LeftValue ( "=" | "+=" | "-=" | "*=" | "/=" ) Expr ";" ;
LeftValue       ::= Ident [ "[" Expr "]" ] ;

IfStmt          ::= "if" "(" Expr ")" Block [ "else" ( IfStmt | Block ) ] ;
WhileStmt       ::= "while" "(" Expr ")" Block ;
ForStmt         ::= "for" "(" ( VariableDecl | AssignStmt ) Expr ";" AssignStmt ")" Block ;

Block           ::= "{" { ComputeStmt } "}" ;

ProjectStmt     ::= TargetRef "." ( "ShiftX" | "ShiftY" ) "(" Expr ")" ";" ;
```

### 4.4 解像度分岐ブロック (When Block)
```ebnf
WhenBlock       ::= "when" "(" "ppem" ")" "{" { WhenArm } "}" ;
WhenArm         ::= MatchRange "=>" TargetRef "." "Shift" "(" PixelLiteral ")" [ "," ] ;
MatchRange      ::= "in" IntLiteral ".." IntLiteral
                  | "<=" IntLiteral
                  | ">=" IntLiteral
                  | "==" IntLiteral ;
```

### 4.5 アンセーフ・破壊ブロック (Unsafe Block)
```ebnf
UnsafeBlock     ::= "unsafe" [ "(" UnsafeFlags ")" ] "{" { UnsafeMember } "}" ;
UnsafeFlags     ::= Ident { ( "," | "|" ) Ident } ;
UnsafeMember    ::= StabBlock | AsmBlock ;

StabBlock       ::= "stab" "{" { StabProperty } "}" ;
StabProperty    ::= "interval" "=" FramesLiteral ";"
                  | "select" "=" ( "RandomSinglePoint" | "All" ) ";"
                  | "stepping" "=" ( "Discrete" | "Continuous" ) ";"
                  | "inject_bytecode_glitch" "=" BooleanLiteral ";"
                  | "displacement" "{" { DispProperty } "}" ;

DispProperty    ::= "default" "=" FUnitsLiteral ";"
                  | "exceptions" "=" "{" { ExceptionArm } "}" ";" ;
ExceptionArm    ::= SelectorExpr "=>" FUnitsLiteral [ "," ] ;

AsmBlock        ::= "asm" "{" { StringLiteral | Ident | IntLiteral } "}" ;
```

### 4.6 式 (Expressions)
```ebnf
Expr            ::= LogicalOrExpr ;
LogicalOrExpr   ::= LogicalAndExpr { "||" LogicalAndExpr } ;
LogicalAndExpr  ::= BitwiseOrExpr { "&&" BitwiseOrExpr } ;
BitwiseOrExpr   ::= BitwiseXorExpr { "|" BitwiseXorExpr } ;
BitwiseXorExpr  ::= BitwiseAndExpr { "^" BitwiseAndExpr } ;
BitwiseAndExpr  ::= EqualityExpr { "&" EqualityExpr } ;
EqualityExpr    ::= RelationalExpr { ( "==" | "!=" ) RelationalExpr } ;
RelationalExpr  ::= ShiftExpr { ( "<" | "<=" | ">" | ">=" ) ShiftExpr } ;
ShiftExpr       ::= AdditiveExpr { ( "<<" | ">>" ) AdditiveExpr } ;
AdditiveExpr    ::= MultiplicativeExpr { ( "+" | "-" ) MultiplicativeExpr } ;
MultiplicativeExpr ::= UnaryExpr { ( "*" | "/" | "%" ) UnaryExpr } ;
UnaryExpr       ::= ( "-" | "!" | "~" ) UnaryExpr | PrimaryExpr ;
PrimaryExpr     ::= Literal
                  | LeftValue
                  | TargetRef
                  | "(" Expr ")" ;
```

---

## 5. 意味論と実行モデル (Semantics & Execution Model)

### 5.1 実行・コンパイルモデルの分離
TrueSharp プログラムは、静的なフォントバイナリテーブル群と、動的計算・命令ストリーム群へと直交分解されてコンパイルされる。

```
[ TrueSharp Source ]
       │
       ├───► Static Topology & Layout  ───► glyf, hmtx, kern, cvt
       │
       ├───► Pure Turing Compute       ───► fpgm (Functions), Storage Area
       │
       └───► Dynamic Rendering Hints   ───► prep (Pre-program), glyf.program
```

### 5.2 自由度解析（DoF: Degree of Freedom Analyzer）
Safe モードにおいて、コンパイラはすべての頂点 $P_i(x_i, y_i)$ に対して有向非巡回グラフ（DAG）を構築し、各座標軸における自由度（1 または 0）を検証する (MUST)。

1. **`UNCONSTRAINED`**: 初期状態（自由度 1）。
2. **`FIXED`**: `.AlignToGrid()`、`.ConstrainTo()`、または `compute` 内の射影によって一意に座標が決定された状態（自由度 0）。
3. **`IUP_RESOLVED`**: 同一軸上に少なくとも1つの拘束アンカーが存在する場合、TrueType の `IUP[0]`（$Y$ 軸）または `IUP[1]`（$X$ 軸）により自動補間される状態（自由度 0 とみなす）。
4. **不適格**: 軸上にアンカーが 1 つも存在せず、`unsafe(IgnoreDof)` も指定されていない場合、コンパイラは致命的エラー `TH002` を発行しなければならない (MUST)。

### 5.3 Storage Area のメモリ空間マッピング
`compute` ブロック内の変数および `tape` は、TrueType VM の Storage Area（インデックス $0 \le k < N_{\text{storage}}$）へ排他的に割り当てられる。

- スカラー変数 `var x = 10;` は、空いている最小のインデックス $k$ を恒久的に占有する。
- `tape<int, N>` は、$N$ 個の連続したインデックススロット $[k, k + N - 1]$ を確保する。
- 変数の読み出しは `RS[k]` 命令、書き込みは `WS[k]` 命令へと変換される。
- スタックの深さはコンパイル時に静的に評価され、オーバーフローが発生しないよう `PUSHB` および `PUSHW` のシーケンスが最小化される。

### 5.4 ループと制御フローの仮想マシン命令変換
チューリング完全性を保証するため、高級制御文は以下の TrueType VM 制御命令列へと決定論的にコンパイルされる。

| 構文 | 展開される VM 命令パターン |
| :--- | :--- |
| `if (cond) { A } else { B }` | `[cond evaluation]` $\to$ `IF[]` $\to$ `[A]` $\to$ `ELSE[]` $\to$ `[B]` $\to$ `EIF[]` |
| `while (cond) { Body }` | `Label_Start:` $\to$ `[cond]` $\to$ `IF[]` $\to$ `[Body]` $\to$ `[Label_Start への JROT]` $\to$ `EIF[]` |
| `for (init; cond; step) { Body }` | `[init]` $\to$ `Label_Start:` $\to$ `[cond]` $\to$ `IF[]` $\to$ `[Body]` $\to$ `[step]` $\to$ `[JROT]` $\to$ `EIF[]` |

### 5.5 `unsafe` 領域の意味論
- `unsafe(IgnoreDof)`: 自由度解析の不完全性検査を無効化する。
- `unsafe(RawPoints)`: グリフ固有の頂点インデックス直接操作を許可する。
- `stab`: 指定された `interval` フレームごとに、不連続な頂点座標の破綻・ワープを発生させるリアルタイムストリーム命令を生成する。
- `asm`: スタック状態およびグラフィックスステート（`rp0`, `rp1`, `rp2` 等）の事前検証を行わず、バイトコードをそのまま TrueType 命令列に連結する。

---

## 6. 組み込み機能と標準環境 (Built-in Features & Runtime)

### 6.1 組み込みトポロジーセレクタ (Built-in Selectors)
- `VerticalPair.Leftmost`: 最も $X$ 座標が小さい垂直ステムペア（`.Outer`, `.Inner` を提供）。
- `VerticalPair.Rightmost`: 最も $X$ 座標が大きい垂直ステムペア。
- `HorizontalBar.Middle`: グリフの中央領域に位置する水平バー（`.Top`, `.Bottom` を提供）。
- `Baseline`: $Y=0$ 近傍の水平アライメント点群。
- `CapHeight`: 大文字の上端アライメント点群。
- `Contour[i].Extremes.(Top|Bottom|Left|Right)`: 輪郭 $i$ における各極値点。

### 6.2 組み込み環境変数 (Built-in Identifiers)
- `ppem`: 現在のラスタライズ解像度（整数ピクセル単位）。
- `frame_index`: 動的実行時における経過フレーム数。

---

## 7. 付録 (Appendices)

### 7.1 完全な形式文法まとめ (Grammar Summary)

```ebnf
Program             ::= { TopLevelBlock } ;
TopLevelBlock       ::= TokensDecl | MetricsDecl | KerningDecl | RenderAttribute | GlyphDecl ;

TokensDecl          ::= "tokens" "{" { TokenBinding } "}" ;
TokenBinding        ::= ( "val" | "const" ) Ident "=" FUnitsLiteral ";" ;

MetricsDecl         ::= "metrics" "(" StringLiteral ")" "{" { MetricProperty } "}" ;
MetricProperty      ::= ( "advance" | "lsb" | "rsb" ) "=" FUnitsLiteral ";" ;

KerningDecl         ::= "kerning" "{" { KerningPair } "}" ;
KerningPair         ::= "pair" "(" StringLiteral "," StringLiteral ")" "=>" FUnitsLiteral ";" ;

RenderAttribute     ::= "[" "Render" "(" AttributeList ")" "]" ;
AttributeList       ::= AttributeArg { "," AttributeArg } ;
AttributeArg        ::= Ident "=" ( StringLiteral | BooleanLiteral | Ident ) ;

GlyphDecl           ::= [ "[" "PreserveNativeOutlines" "]" ] 
                        "glyph" "(" StringLiteral ")" "{" { GlyphMember } "}" ;

GlyphMember         ::= SelectorBinding
                      | CompositionStmt
                      | FluentRuleStmt
                      | ComputeBlock
                      | WhenBlock
                      | UnsafeBlock ;

SelectorBinding     ::= "val" Ident "=" SelectorExpr ";" ;
SelectorExpr        ::= "VerticalPair" "." ( "Leftmost" | "Rightmost" | Ident )
                      | "HorizontalBar" "." ( "Middle" | "Top" | "Bottom" | Ident )
                      | "Contour" "[" IntLiteral "]" "." "Extremes" "." ( "Top" | "Bottom" | "Left" | "Right" )
                      | "Baseline"
                      | "CapHeight"
                      | "raw_pt" "(" [ StringLiteral "," ] IntLiteral ")" ;

CompositionStmt     ::= "compose" "(" StringLiteral { "," StringLiteral } ")" ";" ;

FluentRuleStmt      ::= TargetRef "." RuleCall ";" ;
TargetRef           ::= Ident [ "." ( "Outer" | "Inner" | "Top" | "Bottom" | "Left" | "Right" ) ] ;
RuleCall            ::= "AlignToGrid" "()"
                      | ( "Width" | "Height" ) "." "ConstrainTo" "(" TokenRef ")"
                      | "InterpolateBetween" "(" TargetRef "," TargetRef ")" ;

TokenRef            ::= [ "Tokens." ] Ident ;

ComputeBlock        ::= "compute" "{" { ComputeMember } "}" ;
ComputeMember       ::= TapeDecl | VariableDecl | ComputeStmt ;
TapeDecl            ::= "tape" "<" Ident "," IntLiteral ">" Ident ";" ;
VariableDecl        ::= ( "var" | "val" ) Ident [ ":" Ident ] "=" Expr ";" ;

ComputeStmt         ::= AssignStmt | IfStmt | WhileStmt | ForStmt | ProjectStmt ;
AssignStmt          ::= LeftValue ( "=" | "+=" | "-=" | "*=" | "/=" ) Expr ";" ;
LeftValue           ::= Ident [ "[" Expr "]" ] ;

IfStmt              ::= "if" "(" Expr ")" Block [ "else" ( IfStmt | Block ) ] ;
WhileStmt           ::= "while" "(" Expr ")" Block ;
ForStmt             ::= "for" "(" ( VariableDecl | AssignStmt ) Expr ";" AssignStmt ")" Block ;
Block               ::= "{" { ComputeStmt } "}" ;

ProjectStmt         ::= TargetRef "." ( "ShiftX" | "ShiftY" ) "(" Expr ")" ";" ;

WhenBlock           ::= "when" "(" "ppem" ")" "{" { WhenArm } "}" ;
WhenArm             ::= MatchRange "=>" TargetRef "." "Shift" "(" PixelLiteral ")" [ "," ] ;
MatchRange          ::= "in" IntLiteral ".." IntLiteral
                      | ( "<=" | ">=" | "==" ) IntLiteral ;

UnsafeBlock         ::= "unsafe" [ "(" UnsafeFlags ")" ] "{" { UnsafeMember } "}" ;
UnsafeFlags         ::= Ident { ( "," | "|" ) Ident } ;
UnsafeMember        ::= StabBlock | AsmBlock ;

StabBlock           ::= "stab" "{" { StabProperty } "}" ;
StabProperty        ::= "interval" "=" FramesLiteral ";"
                      | "select" "=" ( "RandomSinglePoint" | "All" ) ";"
                      | "stepping" "=" ( "Discrete" | "Continuous" ) ";"
                      | "inject_bytecode_glitch" "=" BooleanLiteral ";"
                      | "displacement" "{" { DispProperty } "}" ;

DispProperty        ::= "default" "=" FUnitsLiteral ";"
                      | "exceptions" "=" "{" { ExceptionArm } "}" ";" ;
ExceptionArm        ::= SelectorExpr "=>" FUnitsLiteral [ "," ] ;

AsmBlock            ::= "asm" "{" { StringLiteral | Ident | IntLiteral } "}" ;

Expr                ::= LogicalOrExpr ;
LogicalOrExpr       ::= LogicalAndExpr { "||" LogicalAndExpr } ;
LogicalAndExpr      ::= BitwiseOrExpr { "&&" BitwiseOrExpr } ;
BitwiseOrExpr       ::= BitwiseXorExpr { "|" BitwiseXorExpr } ;
BitwiseXorExpr      ::= BitwiseAndExpr { "^" BitwiseAndExpr } ;
BitwiseAndExpr      ::= EqualityExpr { "&" EqualityExpr } ;
EqualityExpr        ::= RelationalExpr { ( "==" | "!=" ) RelationalExpr } ;
RelationalExpr      ::= ShiftExpr { ( "<" | "<=" | ">" | ">=" ) ShiftExpr } ;
ShiftExpr           ::= AdditiveExpr { ( "<<" | ">>" ) AdditiveExpr } ;
AdditiveExpr        ::= MultiplicativeExpr { ( "+" | "-" ) MultiplicativeExpr } ;
MultiplicativeExpr  ::= UnaryExpr { ( "*" | "/" | "%" ) UnaryExpr } ;
UnaryExpr           ::= ( "-" | "!" | "~" ) UnaryExpr | PrimaryExpr ;
PrimaryExpr         ::= IntLiteral | FloatLiteral | FUnitsLiteral | FramesLiteral | PixelLiteral 
                      | StringLiteral | BooleanLiteral | LeftValue | TargetRef | "(" Expr ")" ;
```

### 7.2 診断コード規約 (Diagnostic Code Registry)

| エラーコード | 深刻度 | 名称 | 説明 |
| :--- | :--- | :--- | :--- |
| **`TH001`** | Fatal | SyntaxError | 構文のパース失敗、トークン不一致 |
| **`TH002`** | Fatal | UnresolvedDoF | 幾何軸上にアンカーが存在せず位置が一意に決定不能 |
| **`TH003`** | Warning | OverConstrained | 同一頂点に対する競合する複数の整列ルール |
| **`TH004`** | Fatal | UndefinedSelector | 指定されたトポロジー要素がグリフ内に非存在 |
| **`TH005`** | Fatal | UndefinedToken | デザイントークン名前空間内に存在しない識別子 |
| **`TH006`** | Warning | DeltaBandExceeded | デルタ補正帯域（PPEM > 56）の超過 |
| **`TH101`** | Fatal | StorageOverflow | TrueType Storage Area の最大許容容量超過 |
| **`TH102`** | Fatal | StackDepthExceeded | 計算式による VM 実行時スタックあふれ |
| **`TH201`** | Warning | MetricOverlap | `advance` が `lsb + rsb` を下回り輪郭が衝突 |

### 7.3 未定義動作・実装依存の動作 (Undefined & Implementation-Defined Behavior)
1. **スタックアンダーフロー**: `unsafe { asm { ... } }` 内でスタック境界を超えて `POP` や算術命令を実行した場合、VM ラスタライザの動作および例外の有無はフォント描画エンジン（FreeType, DirectWrite, CoreText）の実装に依存する。
2. **実行時無限ループ**: `compute` ブロック内の `while` 文において停止条件が満たされない場合、ラスタライザのタイムアウト機構またはクラッシュ耐性に委ねられる。

### 7.4 変更履歴 (Changelog)
- **1.0.0**: 初版ドラフト策定（低級命令の抽象化概念）。
- **4.0.0**: 幾何トポロジーセレクタ、自由度解析（DoF）、IUP 自動解決、および Corruptor エンジンの仕様追加。
- **5.0.0**: メトリクス（`hmtx`）、カーニング（`kern`）、コンポジション（`compose`）構文の正式定義。
- **6.0.0-draft**: Storage Area を用いたメモリテープ機能（`tape`）および制御構文（`while`, `for`, `if`）を含むチューリング完全計算ブロック（`compute`）の統合。