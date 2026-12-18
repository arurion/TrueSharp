# TrueSharp (True#) 言語仕様書 (Language Specification)

- **バージョン**: 7.0.0-rc2
- **作成日 / 最終更新日**: 2026-09-15
- **ステータス**: Release Candidate 2 (Final Feature Freeze)

---

## 1. 概要と表記規則 (Introduction & Conventions)

### 1.1 目的と設計思想 (Goals & Design Principles)
**TrueSharp (True#)** は、TrueType 仮想マシン (VM) をターゲットとする高水準・静的型安全・マルチパラダイム言語である。
フォント制作における幾何学的トポロジー制御と、TrueType VM が内在的に備えるチューリング完全な汎用計算能力を統合し、「静的タイポグラフィ」「フォント内プログラマブル計算」「低級 VM 破壊工学」の三領域を直交的に記述することを目的とする。

本言語のコア設計原則は以下の通りである：

1. **Safe by Default, Unsafe by Escape-Hatch**:
   全頂点の自由度（DoF）をコンパイル時に静的検証し、幾何学的崩壊を未然に防止する。低級スタック操作や生インデックス操作（`raw_pt`）、意図的グリッチ注入は `unsafe` スコープ内に隔離する。
2. **Native Turing-Completeness (Font-as-a-Computer)**:
   TrueType の Storage Area および制御フロー命令（`RS`, `WS`, `JROF`, `JMPR` 等）を第一級の言語機能として抽象化し、VM 上で任意の反復計算やオートマトンを安全かつ平易に記述可能とする。
3. **Semantic Topology over Raw Index**:
   頂点番号のハードコードを排し、幾何学的意味（外側輪郭、極値点、対称ペア）に基づいたトポロジーセレクタを採用する。
4. **Orthogonal Axis Decoupling & Auto-Solvability**:
   $X$ 軸／$Y$ 軸の射影・自由ベクトル管理、デルタ命令のエンコーディング、未拘束点の IUP（Interpolate Untouched Points）補間をコンパイラが自動解決する。

### 1.2 表記規則 (Notation & Terminology)
本仕様書における要求レベルの定義は RFC 2119 に準拠する。
- **MUST / MUST NOT**: 絶対的な仕様要件、または禁止事項を示す。
- **SHOULD / SHOULD NOT**: 特定の理由がない限り従うべき推奨事項を示す。
- **MAY**: 任意の実装選択肢を示す。

構文の定義には拡張バッカス・ナウア記法 (EBNF) を使用する。
- `[ ... ]`: 省略可能（0回または1回）
- `{ ... }`: 0回以上の繰り返し
- `( ... | ... )`: いずれか1つの選択
- `" ... "`: 終端文字列トークン

---

## 2. 字句構造 (Lexical Structure)

### 2.1 文字セットとエンコーディング (Character Set & Encoding)
ソースコードは **UTF-8** でエンコードされなければならない (MUST)。BOM (Byte Order Mark) は許容されるが、コンパイラはこれを無視して処理しなければならない。

### 2.2 空白と改行 (Whitespace & Newlines)
空白文字（スペース `U+0020`、水平タブ `U+0009`）および改行文字（`LF` `U+000A`、`CRLF` `U+000D` `U+000A`）はトークンの区切りとしてのみ機能し、構文的意味を持たない。文の終端はセミコロン `;` によって明示される。

### 2.3 コメント (Comments)
- **単一行コメント**: `//` からその行の終端まで。
- **複数行コメント**: `/*` から `*/` まで。ネストは禁止される (MUST NOT)。

### 2.4 識別子 (Identifiers)
識別子は英字（`a-z`, `A-Z`）、アンダースコア（`_`）、および非先頭位置の数字（`0-9`）から構成される。大文字と小文字は厳格に区別される (Case-sensitive)。

```regex
Ident ::= [a-zA-Z_][a-zA-Z0-9_]*
```

### 2.5 予約語と文脈キーワード (Keywords & Contextual Identifiers)

#### 2.5.1 予約語 (Reserved Keywords)
以下の小文字単語は予約語であり、識別子として使用することはできない (MUST NOT)。

```text
advance                 continue                frames                  px
asm                     default                 funits                  raw_pt
bool                    displacement            glyph                   rsb
break                   else                    if                      select
cast                    exceptions              in                      stab
compose                 false                   inject_bytecode_glitch  stepping
compute                 for                     int                     tape
const                   tokens                  interval                true
kerning                 unsafe                  lsb                     val
metrics                 var                     pair                    when
ppem                    while
```

#### 2.5.2 組み込み属性・セレクタおよびメソッド (Built-in Identifiers)
以下の PascalCase 識別子は言語の標準環境によって予約・保護される。
- **属性**: `Render`, `PreserveNativeOutlines`
- **型名**: `Int`, `Bool`, `FUnits`, `Px`, `Frames`, `Selector`
- **トポロジー・セレクタ**: `VerticalPair`, `HorizontalBar`, `Contour`, `Extremes`, `Baseline`, `CapHeight`, `Leftmost`, `Rightmost`, `Middle`
- **エッジ修飾子**: `Outer`, `Inner`, `Top`, `Bottom`, `Left`, `Right`
- **幾何操作メソッド**: `AlignToGrid`, `ConstrainTo`, `InterpolateBetween`, `Width`, `Height`, `Shift`, `ShiftX`, `ShiftY`
- **破壊・制御列挙子**: `RandomSinglePoint`, `All`, `Discrete`, `Continuous`
- **Unsafe フラグ**: `IgnoreDof`, `RawPoints`, `AllowStackGlitch`, `AllowCorruptor`
- **名前空間**: `Tokens`

### 2.6 リテラル (Literals)

#### 2.6.1 数値および単位付きリテラル (Dimensioned Literals)
字句解析における最長一致（Maximal Munch）による減算演算子との競合を避けるため、数値リテラル自体は符号を含まない。負数は構文解析フェーズにおいて単項演算子 `-` としてパースされ、定数畳み込み（Constant Folding）される。

```ebnf
DecDigits       ::= [0-9]+ ;
HexDigits       ::= "0x" [0-9a-fA-F]+ ;
IntLiteral      ::= DecDigits | HexDigits ;
FloatLiteral    ::= [0-9]+ "." [0-9]+ ;

FUnitsLiteral   ::= IntLiteral ".funits" ;
FramesLiteral   ::= IntLiteral ".frames" ;
PixelLiteral    ::= ( IntLiteral | FloatLiteral ) ".px" ;
```

#### 2.6.2 文字列リテラル
ダブルクォーテーション `"` で囲まれた文字列。エスケープシーケンス（`\n`, `\t`, `\"`, `\\`）をサポートする。

#### 2.6.3 真偽値リテラル
`true` および `false`。

### 2.7 演算子と区切り文字 (Operators & Delimiters)
以下のトークンが字句解析器によって認識される。

```text
+   -   *   /   %   ^   &   |   ~   !
<<  >>
==  !=  <   <=  >   >=  &&  ||
=   +=  -=  *=  /=  =>  ..
(   )   {   }   [   ]   ;   ,   .   :
```

---

## 3. 型システム (Type System)

### 3.1 プリミティブ型 (Primitive Types)
すべて小文字の型名として定義される。
- **`int`**: 符号付き 32 ビット整数。コンパイル時に TrueType VM の 16 ビット固定小数点（F26Dot6）または短整数範囲への境界検査が行われる。
- **`bool`**: 真偽値（TrueType VM 上では `1` または `0`）。
- **`funits`**: フォント設計空間の整数絶対寸法型（Font Units）。
- **`px`**: 描画空間の 26.6 固定小数点ピクセル寸法型。
- **`frames`**: リアルタイム破壊エンジンにおける離散時間ステップ型。

### 3.2 幾何セレクタ型 (Geometric Selector Types)
グリフ内の頂点集合・トポロジー関係を表す第一級型（First-class Types）である。変数への代入（`val` 束縛）やメソッド呼び出しの対象となる。
- **`Selector`**: 幾何要素の抽象基底型。
- **`PointRef`**: 単一の代表頂点参照（`Contour[i].Extremes.Top`, `raw_pt(...)`）。
- **`EdgeRef`**: 輪郭上の境界線分参照（`.Outer`, `.Inner`, `.Top`, `.Bottom`）。
- **`StemPair`**: 2つの境界からなるステムペア（`VerticalPair.Leftmost` 等）。幅拘束メソッド `.Width` を提供する。

### 3.3 メモリテープ型 (Tape Types)
- **`tape<T, N>`**: TrueType の Storage Area（`RS` / `WS`）の連続したスロットに直接マップされる固定長配列。
  - **要素型の制約**: 要素型 `T` は **`int` または `bool`** のいずれかでなければならない (MUST)。これら以外の型を指定した場合はコンパイルエラー `TH103` が送出される。
  - `N` は正のコンパイル時定数整数でなければならない (MUST)。

### 3.4 次元算術および型付け規則 (Dimensional Arithmetic)
単位を持つ型とスカラーの算術演算は、物理的次元整合性に基づき、以下の表に厳格に従わなければならない (MUST)。表に定義されていない演算はコンパイルエラー `TH104` を送出する。

| 左オペランド | 演算子 | 右オペランド | 戻り値型 | 説明 |
| :--- | :---: | :--- | :--- | :--- |
| `funits` | `+`, `-` | `funits` | `funits` | 設計寸法の加減算 |
| `px` | `+`, `-` | `px` | `px` | ピクセル変位の加減算 |
| `funits` | `*` | `int` | `funits` | 設計寸法のスケーリング（可換: `int * funits` も可） |
| `px` | `*` | `int` | `px` | ピクセル寸法のスケーリング（可換: `int * px` も可） |
| `funits` | `/` | `funits` | `int` | 同種単位間の除算による無次元比率 |
| `px` | `/` | `px` | `int` | 同種単位間の除算による無次元比率 |
| `funits` | `/`, `%` | `int` | `funits` | 設計寸法の整数除算・剰余 |
| `px` | `/`, `%` | `int` | `px` | ピクセル寸法の整数除算・剰余 |
| `int` | `+`, `-`, `*`, `/`, `%` | `int` | `int` | スカラー整数算術 |
| `int` | `&`, `\|`, `^`, `<<`, `>>` | `int` | `int` | 整数ビット演算（`funits`, `px` への適用は不可） |
| `bool` | `&&`, `\|\|`, `!` | `bool` | `bool` | 論理演算 |

### 3.5 明示的型変換 (Explicit Casting)
異なる単位型間の暗黙の型強制（Implicit Coercion）は禁止される。単位間の変換は `cast<T>(expr)` 構文を用いて明示的に行わなければならない (MUST)。

- **`cast<px>(funits_expr)`**: 現在の `PPEM` および `unitsPerEm` に基づき、以下の 26.6 固定小数点式に従って変換コードを展開する：
  $$\text{px}_{(26.6)} = \left\lfloor \frac{\text{funits} \times \text{PPEM} \times 64}{\text{unitsPerEm}} + 0.5 \right\rfloor$$
- **`cast<int>(dim_expr)`**: `funits`, `px`, `frames` から単位属性を剥離し、生スカラー値として取得する。
- **`cast<funits>(int_expr)`**: 整数スカラー値を設計寸法値として再解釈する。

### 3.6 変数の不変性 (Mutability)
- **`val`**: 不変束縛（Immutable）。初期化後の再代入は禁止され、再代入を試みた場合はコンパイルエラー `TH009` を送出する。
- **`var`**: 可変変数（Mutable）。左辺値として再代入が可能。

---

## 4. 構文規則 (Syntax & Grammar)

### 4.1 プログラム構造 (Program Structure)
```ebnf
Program             ::= { TopLevelItem } ;
TopLevelItem        ::= TokensDecl | MetricsDecl | KerningDecl | RenderAttribute | GlyphDecl ;

TokensDecl          ::= "tokens" "{" { TokenBinding } "}" ;
TokenBinding        ::= ( "val" | "const" ) Ident "=" [ ( "+" | "-" ) ] FUnitsLiteral ";" ;

MetricsDecl         ::= "metrics" "(" StringLiteral ")" "{" { MetricProperty } "}" ;
MetricProperty      ::= ( "advance" | "lsb" | "rsb" ) "=" [ ( "+" | "-" ) ] FUnitsLiteral ";" ;

KerningDecl         ::= "kerning" "{" { KerningPair } "}" ;
KerningPair         ::= "pair" "(" StringLiteral "," StringLiteral ")" "=>" [ ( "+" | "-" ) ] FUnitsLiteral ";" ;

RenderAttribute     ::= "[" "Render" "(" AttributeList ")" "]" ;
AttributeList       ::= AttributeArg { "," AttributeArg } ;
AttributeArg        ::= Ident "=" ( StringLiteral | BooleanLiteral | Ident ) ;
```

### 4.2 グリフ宣言 (Glyph Declarations)
```ebnf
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

FluentRuleStmt      ::= PostfixExpr "." RuleCall ";" ;
RuleCall            ::= "AlignToGrid" "(" ")"
                      | ( "Width" | "Height" ) "." "ConstrainTo" "(" TokenRef ")"
                      | "InterpolateBetween" "(" PostfixExpr "," PostfixExpr ")" ;

TokenRef            ::= [ "Tokens" "." ] Ident ;
```

### 4.3 チューリング完全計算ブロック (Compute Block)
```ebnf
ComputeBlock        ::= "compute" "{" { ComputeMember } "}" ;
ComputeMember       ::= TapeDecl | VariableDecl | ComputeStmt ;

TapeDecl            ::= "tape" "<" TypeName "," IntLiteral ">" Ident ";" ;
TypeName            ::= "int" | "bool" | "funits" | "px" | "frames" | Ident ;

VariableDecl        ::= VariableDeclNoSemi ";" ;
VariableDeclNoSemi  ::= ( "var" | "val" ) Ident [ ":" TypeName ] "=" Expr ;

ComputeStmt         ::= AssignStmt 
                      | IfStmt 
                      | WhileStmt 
                      | ForStmt 
                      | BreakStmt 
                      | ContinueStmt 
                      | ProjectStmt ;

AssignExpr          ::= PostfixExpr ( "=" | "+=" | "-=" | "*=" | "/=" ) Expr ;
AssignStmt          ::= AssignExpr ";" ;

IfStmt              ::= "if" "(" Expr ")" Block [ "else" ( IfStmt | Block ) ] ;
WhileStmt           ::= "while" "(" Expr ")" Block ;
ForStmt             ::= "for" "(" [ ForInit ] ";" [ Expr ] ";" [ ForUpdate ] ")" Block ;
ForInit             ::= VariableDeclNoSemi | AssignExpr ;
ForUpdate           ::= AssignExpr ;

BreakStmt           ::= "break" ";" ;
ContinueStmt        ::= "continue" ";" ;

Block               ::= "{" { ComputeStmt } "}" ;
ProjectStmt         ::= PostfixExpr "." ( "ShiftX" | "ShiftY" ) "(" Expr ")" ";" ;
```

### 4.4 解像度分岐および破壊ブロック
```ebnf
WhenBlock           ::= "when" "(" "ppem" ")" "{" { WhenArm } "}" ;
WhenArm             ::= MatchRange "=>" PostfixExpr "." "Shift" "(" [ ( "+" | "-" ) ] PixelLiteral ")" [ "," ] ;
MatchRange          ::= "in" IntLiteral ".." IntLiteral
                      | ( "<" | "<=" | ">" | ">=" | "==" ) IntLiteral ;

UnsafeBlock         ::= "unsafe" [ "(" UnsafeFlags ")" ] "{" { UnsafeMember } "}" ;
UnsafeFlags         ::= Ident { ( "," | "|" ) Ident } ;
UnsafeMember        ::= StabBlock | AsmBlock ;

StabBlock           ::= "stab" "{" { StabProperty } "}" ;
StabProperty        ::= "interval" "=" FramesLiteral ";"
                      | "select" "=" ( "RandomSinglePoint" | "All" ) ";"
                      | "stepping" "=" ( "Discrete" | "Continuous" ) ";"
                      | "inject_bytecode_glitch" "=" BooleanLiteral ";"
                      | "displacement" "{" { DispProperty } "}" ;

DispProperty        ::= "default" "=" [ ( "+" | "-" ) ] FUnitsLiteral ";"
                      | "exceptions" "=" "{" { ExceptionArm } "}" ";" ;
ExceptionArm        ::= SelectorExpr "=>" [ ( "+" | "-" ) ] FUnitsLiteral [ "," ] ;

AsmBlock            ::= "asm" "{" { StringLiteral | Ident | IntLiteral } "}" ;
```

### 4.5 式 (Expressions) と文法階層
構文解析器における Reduce/Reduce 競合を完全に排除するため、識別子・左辺値・幾何ターゲット・配列参照を統一的な `PostfixExpr` として受理する。
幾何操作ルールおよび座標変位（`.AlignToGrid()`, `.ShiftX()` 等）は副作用を伴うため文（Statement）としてのみ記述可能であり、式（Expression）の内部で呼び出すことは構文上禁止される (MUST NOT)。

```ebnf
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
UnaryExpr           ::= ( "+" | "-" | "!" | "~" ) UnaryExpr 
                      | CastExpr 
                      | PostfixExpr ;

CastExpr            ::= "cast" "<" TypeName ">" "(" Expr ")" ;

PostfixExpr         ::= PrimaryExpr { MemberAccess | IndexAccess } ;
MemberAccess        ::= "." Ident ;
IndexAccess         ::= "[" Expr "]" ;

PrimaryExpr         ::= Literal
                      | Ident
                      | "(" Expr ")" ;

Literal             ::= IntLiteral | FloatLiteral | FUnitsLiteral | FramesLiteral | PixelLiteral 
                      | StringLiteral | BooleanLiteral ;
BooleanLiteral      ::= "true" | "false" ;
```

---

## 5. 意味論と実行モデル (Semantics & Execution Model)

### 5.1 左辺値 (L-Value) 評価規則
代入式 `AssignExpr`（`LVal = RVal`）において、左辺（`PostfixExpr`）は意味解析フェーズで検証され、以下のいずれかに該当しなければならない (MUST)。
1. スコープ内で `var` として宣言された可変変数識別子。
2. `tape` に対するインデックスアクセス式（`tape_ident[index_expr]`）。

リテラル、式、セレクタ（`VerticalPair.Leftmost` 等）、および `val` 不変変数への代入は不正とみなされ、コンパイルエラー `TH008` または `TH009` を送出する。

### 5.2 フォントアーキテクチャ・テーブル生成マッピング
TrueSharp コンパイラは、ソースコードの各宣言を以下の規則に従って TrueType / OpenType バイナリテーブルへ自動配置する (MUST)。

| ソースコード宣言 | ターゲットテーブル | コンパイル処理とバイナリ配置規則 |
| :--- | :--- | :--- |
| `tokens { val X = ...; }` | `cvt ` / `cvar` | 安定ソートされ CVT インデックス $0, 1, 2, \dots$ に配置。バリアブルフォント構築時は `cvar` デルタと連動。 |
| `tokens { const C = ...; }`| なし（即値展開） | CVT スロットを消費せず、使用箇所に即値としてインライン展開（定数畳み込み）。 |
| `metrics("...") { ... }` | `hmtx` / `hhea` | 各グリフの `advanceWidth`, `lsb`, `rsb` を `hmtx` テーブルへパッキング。 |
| `kerning { pair(...) => ... }`| `kern` / `GPOS` | ペアカーニング値をレガシー `kern` または OpenType `GPOS` PairPos 形式で生成。 |
| `[Render(...)]` | `gasp` | 指定されたスムージング・グリッドフィッティング規則を `gasp` テーブルのレンジフラグへ出力。 |
| `compose(...)` | `glyf` (Composite) | 子グリフへの参照とオフセットフラグ（`ARGS_ARE_XY_VALUES` 等）を持つ複合グリフレコードを出力。 |
| `compute { ... }` | `fpgm` / `prep` / `glyf` | 汎用ループ・関数は `fpgm` サブルーチンに登録され、グリフ描画時に呼び出される。 |

### 5.3 自由度解析（DoF Analyzer）とトワイライトゾーン管理
1. **軸独立検証**: コンパイラは各頂点 $P_i$ に対し、$X$ 軸／$Y$ 軸で独立して自由度有向グラフを構築する。整列ルールまたは座標変位が存在しない軸において、同一軸上に他の拘束アンカーが存在する場合は `IUP` 自動補間へ委譲する。アンカーが皆無の場合はエラー `TH002` を発行する。
2. **トワイライトゾーン (Zone 0) の自動割り当て**: `InterpolateBetween` 等でグリフ輪郭上に存在しない仮想参照アンカー点が必要な場合、コンパイラは TrueType の Zone 0（Twilight Zone）から一時頂点インデックスを自動確保（`SZP0`）して計算に使用し、スコープ脱出時に解放する。

### 5.4 ベクトル制御（Projection / Freedom Vector）の冗長性排除
コンパイラはグラフィックスステートの射影ベクトル（PV）および自由ベクトル（FV）を追跡する。
連続する幾何操作が同一軸（例: $X$ 軸操作の連続）である場合、2回目以降の `SVTCA[1]` 命令出力を自動的に削除（Redundant Vector Elimination）し、出力バイトコードを極限まで圧縮する。

### 5.5 チューリング完全ループと Storage Area メモリモデル

#### 5.5.1 Storage Area (メモリ空間) の排他分割プロトコル
TrueType VM の Storage Area（インデックス $0 \le k < N_{\text{storage}}$）は、以下のプロトコルに従って決定論的に排他分割される (MUST)。

```text
[ スロット 0 ]          : ホスト駆動時間レジスタ (STORAGE_HOST_TIME)
[ スロット 1 .. K ]      : compute ブロック内のローカル var 変数空間
[ スロット K+1 .. K+N ]  : ユーザー宣言 tape<T, N> 空間
```
ローカル変数 `var` はスタックではなく Storage Area のスロットへバインドされるため、スタックオーバーフロー（深さ 256 超過）の危険が原理的に排除される。

#### 5.5.2 ループ制御構文のバイトコード展開仕様
反復構文は、構造化 `IF/EIF` を使用せず、以下のスタック整合フラットジャンプ命令列へと展開される。

- **`while (cond) { Body }`**:
```text
Label_LoopStart:
    PUSHB/PUSHW offset_to_end // 1. 前進オフセット長に応じて自動選択 (<=255: PUSHB, >255: PUSHW)
    [cond の評価式バイトコード]  // 2. 条件評価（スタック最上位に bool が積まれる）
    JROF[]                    // 3. 偽なら offset_to_end へ前進ジャンプ
    [Body のバイトコード]
Label_LoopContinue:
    PUSHW[1] offset_to_start  // 4. 符号付き16bitで負の相対バイト数を push
    JMPR[]                    // 5. 無条件後方ジャンプ
Label_LoopEnd:
```

- **`break` および `continue`**:
  - `break` は `Label_LoopEnd` への相対 `JMPR` 命令へ展開される。
  - `continue` は `Label_LoopContinue`（更新式またはループ先頭）への相対 `JMPR` 命令へ展開される。
- **`for (init; cond; update) { Body }`**:
  意味解析時に `init; while (cond) { Body; update; }` と等価なフラット命令列へと脱糖される。`cond` が省略された場合（例: `for (;;)`）は `true` とみなされ、`JROF` 命令を出力しない無限ループを構成する。

### 5.6 unsafe 機構と破壊エンジンの意味論

#### 5.6.1 UnsafeFlags の検証と制約解除
`unsafe(...)` に指定可能なフラグは以下の 4 種類に限定される。未知の識別子が渡された場合はコンパイルエラー `TH012` を送出する。
- **`IgnoreDof`**: 自由度解析（`TH002`, `TH003`）をバイパスする。
- **`RawPoints`**: `raw_pt` による直接インデックス参照を許可する。スコープ外での使用はエラー `TH007` となる。
- **`AllowStackGlitch`**: `asm { ... }` によるスタック境界無視のバイトコード直書きを許可する。
- **`AllowCorruptor`**: `stab { ... }` 破壊エンジンの実行コード生成を許可する。

#### 5.6.2 Stab (Corruptor) エンジンの時間源と数理モデル
1. **ホスト駆動時間レジスタ**:
   TrueType VM には内蔵クロックが存在しないため、時間 $t$（フレーム数）はホスト環境（レンダラー・テストベンチ）が Storage Area スロット 0（`STORAGE_HOST_TIME`）に書き込む規約とする。VM は実行開始時に `RS[0]` を発行して $t$ を取得する。
2. **時間離散化**: $s = \lfloor t / k \rfloor$（$k$ は `interval`）。
3. **`select`**:
   - `RandomSinglePoint`: 擬似乱数シードに基づき、ステップごとに単一の Point Index を選定して変位させる。
   - `All`: グリフ内の全頂点へ変位を一括適用する。
4. **`stepping`**:
   - `Discrete`: ステップ間は座標を完全固定し、境界でのみ階段状に変位。
   - `Continuous`: ステップ遷移フレーム間を線形補間（Lerp）して滑らかに変形。
5. **`displacement`**: 大半の頂点に `default` を適用し、`exceptions` の頂点にのみ局所スパイク突き刺し変位を適用。
6. **`inject_bytecode_glitch`**: `WCVTP` や不正点への `SHP` をバイトコード列に混入させ、VM 状態を撹乱する。

#### 5.6.3 `raw_pt` の参照意味論
- **`raw_pt(index)`**: 現在コンパイル中のグリフ内の物理頂点インデックスを参照する。
- **`raw_pt("GlyphName", index)`**: `compose` によって読み込まれた複合グリフ内の特定子グリフ（コンポーネント）の頂点を参照する。

---

## 6. 組み込み機能と標準環境 (Built-in Features & Runtime)

### 6.1 組み込みトポロジーセレクタ (Built-in Selectors)
- `VerticalPair.Leftmost`: $X$ 座標最小の垂直ステムペア。
- `VerticalPair.Rightmost`: $X$ 座標最大の垂直ステムペア。
- `HorizontalBar.Middle`: グリフ垂直中央帯（15%〜85%）の水平バー。
- `Baseline`: $Y=0$ 近傍の水平アライメント頂点群。
- `CapHeight`: 大文字上端近傍のアライメント頂点群。
- `Contour[i].Extremes.(Top|Bottom|Left|Right)`: 輪郭 $i$ における On-curve 優先の極値点。

### 6.2 組み込み環境変数 (Built-in Identifiers)
- `ppem`: 現在のレンダリング解像度（整数ピクセル値）。

---

## 7. 付録 (Appendices)

### 7.1 完全な形式文法まとめ (Grammar Summary)

```ebnf
Program             ::= { TopLevelItem } ;
TopLevelItem        ::= TokensDecl | MetricsDecl | KerningDecl | RenderAttribute | GlyphDecl ;

TokensDecl          ::= "tokens" "{" { TokenBinding } "}" ;
TokenBinding        ::= ( "val" | "const" ) Ident "=" [ ( "+" | "-" ) ] FUnitsLiteral ";" ;

MetricsDecl         ::= "metrics" "(" StringLiteral ")" "{" { MetricProperty } "}" ;
MetricProperty      ::= ( "advance" | "lsb" | "rsb" ) "=" [ ( "+" | "-" ) ] FUnitsLiteral ";" ;

KerningDecl         ::= "kerning" "{" { KerningPair } "}" ;
KerningPair         ::= "pair" "(" StringLiteral "," StringLiteral ")" "=>" [ ( "+" | "-" ) ] FUnitsLiteral ";" ;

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

FluentRuleStmt      ::= PostfixExpr "." RuleCall ";" ;
RuleCall            ::= "AlignToGrid" "(" ")"
                      | ( "Width" | "Height" ) "." "ConstrainTo" "(" TokenRef ")"
                      | "InterpolateBetween" "(" PostfixExpr "," PostfixExpr ")" ;

TokenRef            ::= [ "Tokens" "." ] Ident ;

ComputeBlock        ::= "compute" "{" { ComputeMember } "}" ;
ComputeMember       ::= TapeDecl | VariableDecl | ComputeStmt ;

TapeDecl            ::= "tape" "<" TypeName "," IntLiteral ">" Ident ";" ;
TypeName            ::= "int" | "bool" | "funits" | "px" | "frames" | Ident ;

VariableDecl        ::= VariableDeclNoSemi ";" ;
VariableDeclNoSemi  ::= ( "var" | "val" ) Ident [ ":" TypeName ] "=" Expr ;

ComputeStmt         ::= AssignStmt 
                      | IfStmt 
                      | WhileStmt 
                      | ForStmt 
                      | BreakStmt 
                      | ContinueStmt 
                      | ProjectStmt ;

AssignExpr          ::= PostfixExpr ( "=" | "+=" | "-=" | "*=" | "/=" ) Expr ;
AssignStmt          ::= AssignExpr ";" ;

IfStmt              ::= "if" "(" Expr ")" Block [ "else" ( IfStmt | Block ) ] ;
WhileStmt           ::= "while" "(" Expr ")" Block ;
ForStmt             ::= "for" "(" [ ForInit ] ";" [ Expr ] ";" [ ForUpdate ] ")" Block ;
ForInit             ::= VariableDeclNoSemi | AssignExpr ;
ForUpdate           ::= AssignExpr ;

BreakStmt           ::= "break" ";" ;
ContinueStmt        ::= "continue" ";" ;

Block               ::= "{" { ComputeStmt } "}" ;
ProjectStmt         ::= PostfixExpr "." ( "ShiftX" | "ShiftY" ) "(" Expr ")" ";" ;

WhenBlock           ::= "when" "(" "ppem" ")" "{" { WhenArm } "}" ;
WhenArm             ::= MatchRange "=>" PostfixExpr "." "Shift" "(" [ ( "+" | "-" ) ] PixelLiteral ")" [ "," ] ;
MatchRange          ::= "in" IntLiteral ".." IntLiteral
                      | ( "<" | "<=" | ">" | ">=" | "==" ) IntLiteral ;

UnsafeBlock         ::= "unsafe" [ "(" UnsafeFlags ")" ] "{" { UnsafeMember } "}" ;
UnsafeFlags         ::= Ident { ( "," | "|" ) Ident } ;
UnsafeMember        ::= StabBlock | AsmBlock ;

StabBlock           ::= "stab" "{" { StabProperty } "}" ;
StabProperty        ::= "interval" "=" FramesLiteral ";"
                      | "select" "=" ( "RandomSinglePoint" | "All" ) ";"
                      | "stepping" "=" ( "Discrete" | "Continuous" ) ";"
                      | "inject_bytecode_glitch" "=" BooleanLiteral ";"
                      | "displacement" "{" { DispProperty } "}" ;

DispProperty        ::= "default" "=" [ ( "+" | "-" ) ] FUnitsLiteral ";"
                      | "exceptions" "=" "{" { ExceptionArm } "}" ";" ;
ExceptionArm        ::= SelectorExpr "=>" [ ( "+" | "-" ) ] FUnitsLiteral [ "," ] ;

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
UnaryExpr           ::= ( "+" | "-" | "!" | "~" ) UnaryExpr 
                      | CastExpr 
                      | PostfixExpr ;

CastExpr            ::= "cast" "<" TypeName ">" "(" Expr ")" ;

PostfixExpr         ::= PrimaryExpr { MemberAccess | IndexAccess } ;
MemberAccess        ::= "." Ident ;
IndexAccess         ::= "[" Expr "]" ;

PrimaryExpr         ::= Literal
                      | Ident
                      | "(" Expr ")" ;

Literal             ::= IntLiteral | FloatLiteral | FUnitsLiteral | FramesLiteral | PixelLiteral 
                      | StringLiteral | BooleanLiteral ;
BooleanLiteral      ::= "true" | "false" ;
```

### 7.2 診断コード規約 (Diagnostic Code Registry)

| コード | 深刻度 | 名称 | 説明 |
| :--- | :--- | :--- | :--- |
| **`TH001`** | Fatal | SyntaxError | 構文のパース失敗、不正トークン |
| **`TH002`** | Fatal | UnresolvedDoF | 幾何軸上に拘束アンカーが存在せず位置が一意に決定不能 |
| **`TH003`** | Warning | OverConstrained | 同一頂点に対する競合する複数の整列ルール |
| **`TH004`** | Fatal | UndefinedSelector | 指定されたトポロジー要素がグリフ内に存在しない |
| **`TH005`** | Fatal | UndefinedToken | デザイントークン名前空間内に存在しない識別子 |
| **`TH006`** | Warning | DeltaBandExceeded | デフォルト delta_base (9) の適用帯域（PPEM > 56）を超過 |
| **`TH007`** | Fatal | UnsafeRawPointsRequired | `raw_pt` の使用に `unsafe(RawPoints)` が未指定 |
| **`TH008`** | Fatal | InvalidLValue | 代入式の左辺に代入不可能な式（リテラル、式、セレクタ等）を指定 |
| **`TH009`** | Fatal | ReassignmentToVal | `val` で宣言された不変変数への再代入 |
| **`TH010`** | Fatal | UndefinedVariable | スコープ内に存在しない変数識別子の参照 |
| **`TH011`** | Fatal | DuplicateIdentifier | 同一スコープ内での重複宣言・シャドーイング違反 |
| **`TH012`** | Fatal | UnknownUnsafeFlag | `unsafe(...)` に無効なフラグ識別子が指定された |
| **`TH101`** | Fatal | StorageOverflow | TrueType Storage Area の最大容量超過 |
| **`TH102`** | Fatal | StackDepthExceeded | 式評価またはループによる VM 実行時スタック深度超過 |
| **`TH103`** | Fatal | InvalidTapeElementType | `tape` の要素型に `int` または `bool` 以外を指定 |
| **`TH104`** | Fatal | TypeMismatch | 代入・引数渡し・演算子における型・次元の不一致 |
| **`TH105`** | Fatal | CvtOverflow | デザイントークンの登録数が TrueType の最大 CVT 制限を超過 |
| **`TH106`** | Fatal | DivisionByZero | 定数畳み込み時のゼロ除算 |
| **`TH201`** | Warning | MetricOverlap | `advance` が `lsb + rsb` を下回り形状が重なり合う |

### 7.3 未定義動作・実装依存の動作 (Undefined & Implementation-Defined Behavior)
1. **スタックアンダーフロー**: `unsafe(AllowStackGlitch) { asm { ... } }` 内で不正なスタック操作を行った場合の挙動は、対象プラットフォームの TrueType ラスタライザ（FreeType, DirectWrite, CoreText 等）の例外処理実装に依存する。
2. **チューリング計算の停止性**: `compute` ブロック内のループが停止しない場合、フォントラスタライザの命令実行制限（タイムアウトや最大命令実行ステップ数）に依存する。

### 7.4 変更履歴 (Changelog)
- **1.0.0**: 初期設計ドラフト。
- **4.0.0**: トポロジーセレクタ、DoF 静的解析、Corruptor 仕様の導入。
- **5.0.0**: メトリクス、カーニング、コンポジション構文の追加。
- **6.0.0-draft**: Storage Area を用いたメモリテープ（`tape`）およびチューリング完全計算ブロック（`compute`）の統合。
- **6.1.0-draft**: 字句解析器・予約語定義の漏れ同期、EBNF の競合解消、固定小数点スケール明記。
- **6.2.0-draft**: `JROF` スタック引数順序の厳密化、組み込み識別子網羅、副作用文分離。
- **6.3.0-draft**: 後方ジャンプの `PUSHW` 化、リテラル符号分離、`unsafe` 意味論復元。
- **7.0.0-rc1**: Short/Long ジャンプ自動昇格、複合グリフ合成規則、予約語クリーンアップ。
- **7.0.0-rc2**: 
  - 孤立予約語 `delta` の削除および `MatchRange` への `<` / `>` 追加。
  - 左辺値（L-Value）規則、および第一級幾何セレクタ型（`Selector` 等）の形式化。
  - 明示的型変換式 `cast<T>(expr)` および物理次元算術規則表の制定。
  - フォントバイナリテーブル（`cvt `, `hmtx`, `kern`, `gasp`, `glyf`）への完全対応マッピング定義。
  - Storage Area スロット 0 を「ホスト駆動時間レジスタ」としてプロトコル化。
  - ループ脱出構文（`break`, `continue`）および無限ループ脱糖規則の追加。
  - 診断コード `TH008`〜`TH106` の完全体系化。