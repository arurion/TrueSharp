# TrueSharp (True#) 言語仕様書 (Language Specification)

- **バージョン**: 7.0.0-rc11
- **作成日 / 最終更新日**: 2026-09-15
- **ステータス**: Release Candidate 11

---

## 1. 概要と表記規則 (Introduction & Conventions)

### 1.1 目的と設計思想 (Goals & Design Principles)
**TrueSharp (True#)** は、TrueType 仮想マシン (VM) をターゲットとする高水準・静的型安全・マルチパラダイム言語である。
フォント制作における幾何学的トポロジー制御と、TrueType VM が内在的に備えるチューリング完全な汎用計算能力を統合し、「静的タイポグラフィ」「フォント内プログラマブル計算」「低級 VM 破壊工学」の三領域を直交的に記述することを目的とする。

本言語のコア設計原則は以下の通りである：

1. **Safe by Default, Unsafe by Escape-Hatch**:
   全頂点の自由度（DoF）、制御フローの完全性、配列境界、ゼロ除算耐性、複合グリフの非巡回性（DAG）、および幾何セレクタの適用妥当性をコンパイル時に静的検証し、幾何学的崩壊や VM クラッシュを未然に防止する。低級スタック操作や生インデックス操作（`raw_pt`）、意図的グリッチ注入は `unsafe` スコープ内に隔離する。
2. **Native Turing-Completeness (Font-as-a-Computer)**:
   TrueType の Storage Area、制御フロー命令（`RS`, `WS`, `JROF`, `JMPR` 等）、および関数定義・呼出命令（`FDEF`, `ENDF`, `CALL`）を第一級の言語機能として抽象化し、VM 上で任意の反復計算やサブルーチンを安全かつ平易に記述可能とする。
3. **Semantic Topology over Raw Index**:
   頂点番号のハードコードを排し、幾何学的意味（外側輪郭、極値点、対称ペア）に基づいたトポロジーセレクタを採用する。
4. **Orthogonal Axis Decoupling & Deterministic Pipeline**:
   $X$ 軸／$Y$ 軸の射影・自由ベクトル管理、デルタ命令のエンコーディング、未拘束点の IUP（Interpolate Untouched Points）補間、静的コールグラフ解析によるメモリ割当、および `maxp` / `hmtx` テーブルの完全自動導出をコンパイラが解決する。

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
advance                 continue                fpgm                    pair
asm                     default                 frames                  ppem
bool                    displacement            funits                  prep
break                   else                    glyph                   px
cast                    exceptions              if                      raw_pt
compose                 false                   in                      return
compute                 fn                      inject_bytecode_glitch  rsb
const                   for                     int                     select
tokens                  interval                stepping                stab
true                    unsafe                  val                     tape
while                   when                    kerning                 var
metrics                 lsb
```

#### 2.5.2 組み込み属性・セレクタおよびメソッド (Built-in Identifiers)
以下の PascalCase 識別子は言語の標準環境によって予約・保護される。
- **属性**: `Render`, `PreserveNativeOutlines`
- **型名**: `Int`, `Bool`, `FUnits`, `Px`, `Frames`, `Selector`, `PointRef`, `EdgeRef`, `StemPair`
- **トポロジー・セレクタ**: `VerticalPair`, `HorizontalBar`, `Contour`, `Extremes`, `Baseline`, `CapHeight`, `Leftmost`, `Rightmost`, `Middle`
- **エッジ修飾子**: `Outer`, `Inner`, `Top`, `Bottom`, `Left`, `Right`
- **幾何操作メソッド**: `AlignToGrid`, `ConstrainTo`, `InterpolateBetween`, `Width`, `Height`, `Shift`, `ShiftX`, `ShiftY`
- **破壊・制御列挙子**: `RandomSinglePoint`, `All`, `Discrete`, `Continuous`
- **Unsafe フラグ**: `IgnoreDof`, `RawPoints`, `AllowStackGlitch`, `AllowCorruptor`
- **名前空間**: `Tokens`, `Prep`

### 2.6 リテラル (Literals)

#### 2.6.1 数値および単位付きリテラル (Dimensioned Literals)
字句解析における最長一致（Maximal Munch）による減算演算子との競合を避けるため、数値リテラル自体は符号を含まない。負数は構文解析フェーズにおいて単項演算子 `-` としてパースされ、定数畳み込み（Constant Folding）される。

TrueType VM のハードウェア制約に基づき、独立したスカラー浮動小数点リテラルは存在しない。小数は 26.6 固定小数点を表す `PixelLiteral` の数値部としてのみ許容される。単位を伴わない単独の浮動小数点記述はコンパイルエラー **`TH029: InvalidFloatLiteral`** を送出する。

```ebnf
DecDigits       ::= [0-9]+ ;
HexDigits       ::= "0x" [0-9a-fA-F]+ ;
IntLiteral      ::= DecDigits | HexDigits ;
FloatPrefix     ::= DecDigits "." DecDigits ;

FUnitsLiteral   ::= IntLiteral ".funits" ;
FramesLiteral   ::= IntLiteral ".frames" ;
PixelLiteral    ::= ( IntLiteral | FloatPrefix ) ".px" ;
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
=   +=  -=  *=  /=  =>  ..  ->  @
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
グリフ内の頂点集合・トポロジー関係を表す第一級型（First-class Types）である。
- **`Selector`**: 幾何要素の抽象基底型。
- **`PointRef`**: 単一の代表頂点参照（`Contour[i].Extremes.Top`, `raw_pt(...)`）。
- **`EdgeRef`**: 輪郭上の境界線分参照（`.Outer`, `.Inner`, `.Top`, `.Bottom`）。
- **`StemPair`**: 2つの境界からなるステムペア（`VerticalPair.Leftmost` 等）。

### 3.3 メモリテープ型 (Tape Types)
- **`tape<T, N>`**: TrueType の Storage Area（`RS` / `WS`）の連続したスロットに直接マップされる固定長配列。
  - 要素型 `T` は **`int` または `bool`** のいずれかでなければならない (MUST)。違反時はエラー `TH103` を送出する。
  - 長さ `N` は **正のコンパイル時定数整数（$N > 0$）** でなければならない (MUST)。$N \le 0$ の場合はコンパイルエラー **`TH031: InvalidTapeLength`** を送出する。
  - **`.length` プロパティ**: すべての `tape<T, N>` インスタンスは、読み取り専用のコンパイル時定数プロパティ **`.length`**（型: `int`、値: $N$）を保持し、式の中で `ident.length` として参照可能である。
  - **ゼロ初期化保証**: 確保された直後の全 Storage スロットは、決定論的実行を保証するため、コンパイラによって自動的にゼロクリア（`int` は `0`、`bool` は `false`）される (MUST)。
  - **静的境界検査**: `tape` に対する定数インデックスアクセスにおいて、範囲 $[0, N-1]$ を逸脱したアクセスはコンパイルエラー **`TH025: IndexOutOfBounds`** を送出する (MUST)。動的インデックスアクセスに対しては、Safe モードでは他領域破壊を防ぐクランプコードが自動合成される。

### 3.4 物理次元算術および型付け規則 (Dimensional Arithmetic)
単位を持つ型とスカラーの算術・比較・単項演算は、物理的次元整合性に基づき、以下の表に厳格に従わなければならない (MUST)。未定義の演算はコンパイルエラー `TH104`, `TH023`, または `TH024` を送出する。

| 左オペランド | 演算子 | 右オペランド | 戻り値型 | 説明・規則 |
| :--- | :---: | :--- | :--- | :--- |
| `funits` | `+`, `-` | `funits` | `funits` | 設計寸法の加減算 |
| `px` | `+`, `-` | `px` | `px` | ピクセル変位の加減算 |
| `frames` | `+`, `-` | `frames` | `frames` | 時間ステップの加減算 |
| `funits` | `*` | `int` | `funits` | 設計寸法のスケーリング（可換: `int * funits` も可） |
| `px` | `*` | `int` | `px` | ピクセル寸法のスケーリング（可換: `int * px` も可） |
| `frames` | `*` | `int` | `frames` | 時間ステップのスケーリング（可換: `int * frames` も可） |
| `funits` | `/` | `funits` | `int` | 設計寸法間の無次元比率 |
| `px` | `/` | `px` | `int` | ピクセル寸法間の無次元比率 |
| `frames` | `/` | `frames` | `int` | 時間ステップ間の無次元比率 |
| `funits` | `/`, `%` | `int` | `funits` | 設計寸法の整数除算・剰余 |
| `px` | `/`, `%` | `int` | `px` | ピクセル寸法の整数除算・剰余 |
| `frames` | `/`, `%` | `int` | `frames` | 時間ステップの整数除算・剰余 |
| `int` | `+`, `-`, `*`, `/`, `%` | `int` | `int` | スカラー整数算術 |
| `int` | `&`, `\|`, `^`, `<<`, `>>` | `int` | `int` | 整数ビット演算（単位型への適用は不可） |
| `bool` | `&&`, `\|\|` | `bool` | `bool` | **短絡論理演算**（左辺で確定時に右辺を非評価） |
| **`T`** | `==`, `!=`, `<`, `<=`, `>`, `>=` | **`T`** | **`bool`** | **同種単位型間の比較**（`T` $\in$ { `funits`, `px`, `frames`, `int` }） |
| `bool` | `==`, `!=` | `bool` | **`bool`** | 真偽値の等価性比較 |
| — | `+`, `-` | **`T`** | **`T`** | **単項算術演算**（`T` $\in$ { `funits`, `px`, `frames`, `int` }） |
| — | `!` | `bool` | **`bool`** | 論理否定（単位型・整数への適用は `TH024`） |
| — | `~` | `int` | **`int`** | ビット反転（単位型・真偽値への適用は `TH024`） |

※異なる単位型同士の比較（例: `10.funits == 10.px`）は厳格に禁止され、コンパイルエラー **`TH023: RelationalTypeMismatch`** を送出する。

### 3.5 明示的型変換 (Explicit Casting) とフォント解像度基準
異なる単位型間の暗黙の型強制（Implicit Coercion）は禁止される。単位間の変換は `cast<T>(expr)` 構文を用いて明示的に行わなければならない (MUST)。

- **`cast<px>(funits_expr)`**: 現在の `PPEM` および基準解像度 `unitsPerEm` に基づき、以下の 26.6 固定小数点式に従って変換コードを展開する：
  $$\text{px}_{(26.6)} = \left\lfloor \frac{\text{funits} \times \text{PPEM} \times 64}{\text{unitsPerEm}} + 0.5 \right\rfloor$$
  ※言語仕様におけるデフォルトの設計基準解像度 `unitsPerEm` は **`2048`**（TrueType 標準推奨値）として評価される。
- **`cast<int>(dim_expr)`**: `funits`, `px`, `frames` から単位属性を剥離し、生スカラー値として取得する。
- **`cast<funits>(int_expr)`**: 整数スカラー値を設計寸法値として再解釈する。

### 3.6 セレクタ型ごとのメソッド適用認可規則
各セレクタ型に対して呼び出し可能な幾何操作メソッドは、以下の表に限定される (MUST)。不適合な呼び出しはコンパイルエラー `TH014` を送出する。

| セレクタ型 | 認可されるメソッド呼び出し | 振る舞い・セマンティクス |
| :--- | :--- | :--- |
| **`StemPair`** | `.Width.ConstrainTo(TokenRef)` | 2本の境界線間の距離を CVT トークン値に固定する。 |
| **`StemPair`** | `.AlignToGrid()` | 主アンカーエッジをグリッドに乗せ、副エッジを幅制約または追従シフトさせる。 |
| **`EdgeRef`** | `.AlignToGrid()` | 境界線上の代表点（`key_pt`）をグリッドに乗せ、同エッジの頂点を追従させる。 |
| **`EdgeRef`** | `.Shift(px)` / `.ShiftX` / `.ShiftY` | エッジ全体を指定軸方向にピクセル変位させる。 |
| **`PointRef`** | `.AlignToGrid()` | 当該頂点自身をピクセルグリッドに直接丸め吸着させる（`MDAP[1]`）。 |
| **`PointRef`** | `.ShiftX(px)` / `.ShiftY(px)` | 当該頂点を単独で $X$ または $Y$ 軸方向に変位させる。 |
| **`PointRef`** | `.InterpolateBetween(p1, p2)` | 2つの拘束頂点の中間位置に当該頂点を補間配置する（`IP[]`）。 |

### 3.7 変数の不変性・制御条件および関数の返却整合性
- **`val`**: 不変束縛（Immutable）。初期化後の再代入は禁止され、試行時はコンパイルエラー `TH009` を送出する。
- **`var`**: 可変変数（Mutable）。左辺値として再代入が可能。
- **制御構文の条件型**: `if (Expr)` および `while (Expr)` における `Expr` は、**厳格に `bool` 型に評価される式でなければならない (MUST)**。`int` 等の暗黙の真偽値解釈は禁止され、違反時はコンパイルエラー `TH107` を送出する。
- **確定的リターン（Definite Return）**: 戻り値型を持つ関数（`fn ... -> TypeName`）は、**すべての実行可能パスが `return Expr;` で終端していなければならない (MUST)**。フォールスルーが存在する場合はコンパイルエラー `TH020` を送出する。
- **関数の戻り値整合性**: 戻り値型を持たない関数（void 関数）における値付き `return Expr;`、および戻り値型を持つ関数における式なし `return;` は禁止され、コンパイルエラー `TH021` を送出する。

### 3.8 複合代入演算子の脱糖（Desugaring）と型検査
複合代入式 `LVal op= RVal` は、意味解析フェーズにおいて以下の代入式へと決定論的に脱糖される (MUST)：
$$\text{LVal} = \text{LVal} \ op \ \text{RVal}$$
このとき、右辺の演算結果の型は、`LVal` の宣言型と厳密に一致しなければならない。結果の型が異なる場合（例: `px_var /= px_val` $\to$ 結果は `int`）、コンパイルエラー `TH104: TypeMismatch` を送出する。

---

## 4. 構文規則 (Syntax & Grammar)

### 4.1 プログラム構造 (Program Structure)
```ebnf
Program             ::= { TopLevelItem } ;
TopLevelItem        ::= TokensDecl 
                      | MetricsDecl 
                      | KerningDecl 
                      | RenderAttribute 
                      | PrepBlock 
                      | FpgmBlock 
                      | GlyphDecl ;

TokensDecl          ::= "tokens" "{" { TokenBinding } "}" ;
TokenBinding        ::= ( "val" | "const" ) Ident "=" [ ( "+" | "-" ) ] FUnitsLiteral ";" ;

MetricsDecl         ::= "metrics" "(" StringLiteral ")" "{" { MetricProperty } "}" ;
MetricProperty      ::= ( "advance" | "lsb" | "rsb" ) "=" [ ( "+" | "-" ) ] FUnitsLiteral ";" ;

KerningDecl         ::= "kerning" "{" { KerningPair } "}" ;
KerningPair         ::= "pair" "(" StringLiteral "," StringLiteral ")" "=>" [ ( "+" | "-" ) ] FUnitsLiteral ";" ;

RenderAttribute     ::= "[" "Render" "(" AttributeList ")" "]" ;
AttributeList       ::= AttributeArg { "," AttributeArg } ;
AttributeArg        ::= Ident "=" BooleanLiteral ;

PrepBlock           ::= "prep" "{" { ComputeMember } "}" ;
FpgmBlock           ::= "fpgm" "{" { FunctionDecl } "}" ;
FunctionDecl        ::= "fn" Ident "(" [ ParamList ] ")" [ "->" TypeName ] Block ;
ParamList           ::= Param { "," Param } ;
Param               ::= Ident ":" TypeName ;
```

#### 4.1.1 `[Render(...)]` 属性パラメータ規格
`[Render(...)]` 属性に指定可能な引数は、OpenType `gasp` テーブル規格に基づき、以下の 4 種類の `bool` 型パラメータに限定される (MUST)。未知の識別子または不正な型が渡された場合はコンパイルエラー **`TH030: InvalidAttributeArg`** を送出する。

- **`GridFit`**: グリッドフィッティング（ヒンティング）の有効化（`GASP_GRIDFIT`）。
- **`Grayscale`**: グレースケールスムージングの有効化（`GASP_DOGRAY`）。
- **`ClearType`**: サブピクセルレンダリング（ClearType 等）の対称平滑化有効化（`GASP_SYMMETRIC_SMOOTHING`）。
- **`SymmetricGridFit`**: 水平・垂直対称グリッドフィッティングの有効化（`GASP_SYMMETRIC_GRIDFIT`）。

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

SelectorBinding     ::= "val" Ident [ ":" TypeName ] "=" SelectorExpr ";" ;
SelectorExpr        ::= "VerticalPair" "." ( "Leftmost" | "Rightmost" | Ident )
                      | "HorizontalBar" "." ( "Middle" | "Top" | "Bottom" | Ident )
                      | "Contour" "[" IntLiteral "]" "." "Extremes" "." ( "Top" | "Bottom" | "Left" | "Right" )
                      | "Baseline"
                      | "CapHeight"
                      | "raw_pt" "(" [ StringLiteral "," ] IntLiteral ")" ;

CompositionStmt     ::= "compose" "(" ComponentSpec { "," ComponentSpec } ")" ";" ;
ComponentSpec       ::= StringLiteral [ "@" "(" [ ( "+" | "-" ) ] FUnitsLiteral "," 
                                                [ ( "+" | "-" ) ] FUnitsLiteral ")" ] ;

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
                      | CallStmt 
                      | IfStmt 
                      | WhileStmt 
                      | ForStmt 
                      | BreakStmt 
                      | ContinueStmt 
                      | ReturnStmt 
                      | ProjectStmt ;

AssignExpr          ::= PostfixExpr ( "=" | "+=" | "-=" | "*=" | "/=" ) Expr ;
AssignStmt          ::= AssignExpr ";" ;
CallStmt            ::= PostfixExpr ";" ;

IfStmt              ::= "if" "(" Expr ")" Block [ "else" ( IfStmt | Block ) ] ;
WhileStmt           ::= "while" "(" Expr ")" Block ;
ForStmt             ::= "for" "(" [ ForInit ] ";" [ Expr ] ";" [ ForUpdate ] ")" Block ;
ForInit             ::= VariableDeclNoSemi | AssignExpr ;
ForUpdate           ::= AssignExpr ;

BreakStmt           ::= "break" ";" ;
ContinueStmt        ::= "continue" ";" ;
ReturnStmt          ::= "return" [ Expr ] ";" ;

Block               ::= "{" { ComputeMember } "}" ;
ProjectStmt         ::= PostfixExpr "." ( "ShiftX" | "ShiftY" ) "(" Expr ")" ";" ;
```

### 4.4 解像度分岐および破壊ブロック
```ebnf
WhenBlock           ::= "when" "(" "ppem" ")" "{" { WhenArm } "}" ;
WhenArm             ::= MatchRange "=>" PostfixExpr "." ( "ShiftX" | "ShiftY" | "Shift" ) 
                        "(" [ ( "+" | "-" ) ] PixelLiteral ")" [ "," ] ;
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

### 4.5 式 (Expressions) と関数呼び出し構文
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

PostfixExpr         ::= PrimaryExpr { MemberAccess | IndexAccess | CallExpr } ;
MemberAccess        ::= "." Ident ;
IndexAccess         ::= "[" Expr "]" ;
CallExpr            ::= "(" [ ArgList ] ")" ;
ArgList             ::= Expr { "," Expr } ;

PrimaryExpr         ::= Literal
                      | Ident
                      | "(" Expr ")" ;

Literal             ::= IntLiteral | FUnitsLiteral | FramesLiteral | PixelLiteral 
                      | StringLiteral | BooleanLiteral ;
BooleanLiteral      ::= "true" | "false" ;
```

---

## 5. 意味論と実行モデル (Semantics & Execution Model)

### 5.1 文（Statement）の意味規則とスタック清掃
1. **左辺値評価**: 代入式 `AssignExpr`（`LVal = RVal`）において、左辺は可変変数（`var`）または `tape` インデックス式でなければならない (MUST)。違反時はエラー `TH008` または `TH009` を送出する。
2. **式文（`CallStmt`）の制約とスタック整合性**:
   - `CallStmt`（`PostfixExpr ";"`）として記述可能な式は、**末尾が関数呼び出し式（`CallExpr`）であるものに限定される (MUST)**。副作用を伴わない単独の変数参照や定数計算式（例: `x;`, `1 + 2;`）はコンパイルエラー **`TH027: InvalidExpressionStatement`** を送出する。
   - 呼び出された関数が戻り値型を持つ場合、文として実行された後はスタックトップに戻り値が残留する。コンパイラはスタックオーバーフローやリークを防ぐため、直後に自動的に **`POP[]` 命令を合成してスタックを清掃しなければならない (MUST)**。

### 5.2 フォントバイナリ合成と `maxp` テーブル静的自動導出
コンパイラは、フォント全体の静的リソース解析およびコールグラフ解析を行い、OpenType 仕様に準拠した `maxp`（Maximum Profile）テーブルを自動生成・出力しなければならない (MUST)。

$$\text{maxStorage} = 1 + \text{globalTapeLen} + \max_{g \in \text{Glyphs}}(\text{locals}_g + \text{tapeLen}_g + \text{maxFuncStorage}_g)$$
$$\text{maxStackElements} = \max(\text{MaxExprStackDepth}, 32)$$
$$\text{maxFunctionDefs} = \text{Count}(\text{FunctionDecl} \in \text{FpgmBlock})$$
$$\text{maxTwilightPoints} = \max_{g \in \text{Glyphs}}(\text{TwilightPointsUsed}_g)$$
$$\text{maxZones} = \begin{cases} 2 & (\text{maxTwilightPoints} > 0) \\ 1 & (\text{maxTwilightPoints} == 0) \end{cases}$$
$$\text{maxSizeOfInstructions} = \max(\max_{g \in \text{Glyphs}}(\text{BytecodeLen}_g), \text{BytecodeLen}_{\text{prep}}, \text{BytecodeLen}_{\text{fpgm}})$$
$$\text{maxComponentElements} = \max_{g \in \text{Glyphs}}(\text{Count}(\text{ComponentSpec} \in g))$$
$$\text{maxComponentDepth} = \max_{g \in \text{Glyphs}}(\text{DAG\_Depth}(g))$$

ここで $\text{maxFuncStorage}_g$ は、グリフ $g$ のコールツリーにおいて同時に生存するすべての関数のアクティベーションフレームサイズの総和である。

#### 5.2.1 CVT (Control Value Table) の格納形式と不変性
- **格納形式**: `tokens { val X = ...; }` で定義された値は、フォント設計空間の整数（`funits`）として `cvt ` テーブルにバイナリ配置される。TrueType ラスタライザがロード時にこれを現在の PPEM に応じた 26.6 固定小数点（`px`）へと自動スケーリングする。
- **不変性（Read-only）**: `Tokens` 名前空間を通じて参照される CVT エントリは、ランタイム実行時において**完全な読み取り専用（Immutable）**として保護される。安全スコープ内での動的書き換え（`WCVTP`）は禁止される。

#### 5.2.2 メトリクスと `hmtx` テーブルの物理配置および自動合成
- OpenType の `hmtx` テーブルは物理的に `advanceWidth` と `lsb` のみを格納する。
- **明示宣言時の検証**: `metrics` ブロックで `rsb` が宣言されている場合、コンパイラは実際の輪郭データから計算される幾何学的 RSB（$\text{advanceWidth} - (\text{lsb} + (x_{\max} - x_{\min}))$）との整合性を検証する。差分が存在する場合は警告 **`TH202: InconsistentRsb`** を送出し、バイナリ出力には物理的に `advanceWidth` と `lsb` を出力する。
- **省略時の自動合成フォールバック**: 特定のグリフについて `metrics("...")` 宣言が省略された場合、コンパイラは当該グリフのアウトライン外接矩形（Bounding Box: $x_{\min}, x_{\max}$）に基づき、以下のデフォルト値を自動計算して `hmtx` テーブルへ出力する (MUST)：
  $$\text{lsb} = x_{\min}$$
  $$\text{advanceWidth} = x_{\max} + \text{lsb}$$
  ※輪郭を持たない空白文字等で外接矩形が算出不能な場合は、$\text{lsb} = 0$, $\text{advanceWidth} = 2048$ を出力する。

#### 5.2.3 `[Render(...)]` と `gasp` テーブル生成
`[Render(...)]` 属性で指定されたフラグ群は、OpenType の `gasp`（Grid-fitting and Scan-conversion Procedure）テーブルへとマッピングされる。指定された各 `bool` 値に応じて、すべての PPEM 帯域に対して該当するフラグビット（`GASP_GRIDFIT`, `GASP_DOGRAY` 等）がエンコードされる。

#### 5.2.4 カーニングテーブルの合成と存在性検証
`kerning { ... }` ブロックで宣言された各ペアは、レガシー `kern` テーブルまたは OpenType `GPOS` テーブルへ出力される。
`pair("A", "B")` に指定されたいずれかのグリフ名が、フォント内のグリフ宣言（`GlyphDecl`）に存在しない場合、コンパイラはコンパイルエラー **`TH033: KerningGlyphNotFound`** を送出してビルドを中止しなければならない (MUST)。

### 5.3 決定論的コード生成パイプラインと IUP スケジューリング
幾何形状の破綻を防ぐため、グリフごとのバイトコード生成は以下の厳密な **8段階フェーズ順序** に従ってスケジュールされなければならない (MUST)。

1. **Phase 1 (Setup)**: 射影・自由ベクトルの初期化（`SVTCA`）。
2. **Phase 2 (Grid Align)**: `AlignToGrid()` による基準点の吸着（`MDAP[1]`）。
3. **Phase 3 (Stem Constraints)**: `ConstrainTo()` によるステム幅拘束（`MIRP` / `MDRP`）。
4. **Phase 4 (Interpolation & Shift)**: 代表点に追従する輪郭点のシフト（`SHP`）および中間点補間（`IP`）。
5. **Phase 5 (Dynamic Compute)**: `compute` ブロック内の `ShiftX` / `ShiftY` による変位実行。
6. **Phase 6 (Delta Multiplexing)**: `when (ppem)` による解像度別サブピクセル微調整（`DELTAP1..3`）。
7. **Phase 7 (Terminal IUP)**: **最終終端フェーズ**。未拘束点を滑らかに自動補間する `IUP[0]`（$Y$ 軸）および `IUP[1]`（$X$ 軸）を発行。
8. **Phase 8 (Unsafe Stab/Glitch)**: `unsafe` が指定されている場合、末尾に破壊命令ストリームを注入。

#### 5.3.1 `[PreserveNativeOutlines]` のセマンティクス
グリフ宣言に `[PreserveNativeOutlines]` 属性が付与された場合、コンパイラは以下のコード生成調整を実施する (MUST)：
- 幾何整列（Phase 2〜3）における過剰なピクセル吸着を抑制する。
- スキャンコンバータに対して TrueType のドロップアウト制御命令 **`SCANCTRL`**（有効化フラグ）および **`SCANTYPE`** を自動合成して出力する。これにより、極小サイズ描画時の線切れ（ドロップアウト）を防止しつつ、デザイナーが意図したネイティブ輪郭曲率の歪曲を最小限に維持する。

### 5.4 `WhenArm` における変位軸推論規則
`when (ppem)` 内で作用軸が省略された `.Shift(px)` が呼び出された場合、コンパイラは対象セレクタの幾何的性質から作用軸を自動決定する (MUST)。
- 水平ステム・水平バー（`HorizontalBar`, `Baseline`, `CapHeight` 等）: $Y$ 軸変位（`SVTCA[0]` $\to$ `DELTAP`）
- 垂直ステム（`VerticalPair` 等）: $X$ 軸変位（`SVTCA[1]` $\to$ `DELTAP`）
- 単一頂点等で軸が曖昧な場合はコンパイルエラーを送出するため、明示的に `.ShiftX()` または `.ShiftY()` を指定しなければならない。

### 5.5 チューリング完全計算環境と仮想マシン実行モデル

#### 5.5.1 揮発（Ephemeral）vs 永続（Persistent）メモリプロトコル
TrueType VM の Storage Area（インデックス $0 \le k < N_{\text{storage}}$）は、以下の規約に従って決定論的に管理される (MUST)。

```text
[ スロット 0 ]                       : ホスト駆動時間レジスタ (STORAGE_HOST_TIME)
[ スロット 1 .. G ]                   : prep / fpgm で宣言されたグローバル tape 空間 (永続・ゼロ初期化)
[ スロット G+1 .. G+K_g ]             : 各グリフのローカル var 変数空間 (エフェメラル)
[ スロット G+K_g+1 .. G+K_g+N_g ]     : 各グリフ内 tape<T, N> 空間 (エフェメラル・ゼロ初期化)
[ スロット FrameBase .. ]             : 関数静的アクティベーションフレーム空間
```

- **エフェメラル境界**: グリフ内で宣言された変数および `tape` は、**当該グリフの描画実行開始時に初期化され、描画終了とともに破棄される揮発性フレーム** として扱われる。グリフ間で値を共有・持ち越すことは禁止され、ラスタライザのグリフ描画順序に起因するデータ競合ハザード（Race Condition）は原理的に排除される。
- **決定論的ゼロ初期化**: すべての `tape` 空間は、アロケーション時に全要素が決定論的にゼロクリア（`int` は `0`、`bool` は `false`）される初期化バイトコードが自動出力される。
- **関数アクティベーションフレームの静的隔離**: コンパイラは静的コールグラフを構築し、呼び出しチェーンごとに重複しないユニークな Storage スロットオフセット（`FrameBase`）を割り当ててフレーム衝突を防止する (MUST)。
- **グローバル永続境界**: `prep` ブロック内で宣言された `tape` は全グリフからレキシカルに参照可能である。
- **シャドーイングの全面禁止**: 同一グリフ内または同一関数内においては、ネストしたブロック（`if`, `while`, `for`）であっても、スコープ外ですでに宣言されている変数または `tape` と同名の識別子を再宣言（シャドーイング）することは**全面的に禁止される (MUST NOT)**。違反時はコンパイルエラー **`TH011: DuplicateIdentifier`** を送出する。

#### 5.5.2 ループ制御構文の展開仕様と `for` 脱糖規則
反復構文は、構造化 `IF/EIF` を使用せず、スタック整合フラットジャンプ命令列へと展開される。`break` および `continue` がループ外で使用された場合はコンパイルエラー `TH013` を送出する。

**`for (init; cond; update) { Body }` の厳密な展開モデル:**
`continue` が実行された際に確実に `update` 式が処理されるよう、コンパイラは以下のラベル配置に従ってバイトコードを出力しなければならない (MUST)。なお、`ForUpdate` が省略された場合は、`Label_LoopContinue` からそのまま後方ジャンプ命令へフォールスルーする。

```text
    [init 文の実行]
Label_LoopStart:
    PUSHB/PUSHW offset_to_end
    [cond 式の評価]            // 省略時は true (1)
    JROF[]                   // 偽なら Label_LoopEnd へジャンプ
    [Body のバイトコード]     // break は Label_LoopEnd へジャンプ
Label_LoopContinue:          // continue はここへジャンプする (MUST)
    [update 式の実行]         // 省略時は何もしない
    PUSHW[1] offset_to_start
    JMPR[]                   // Label_LoopStart へ無条件後方ジャンプ
Label_LoopEnd:
```

#### 5.5.3 ユーザー定義関数（`fpgm`）の呼出規約と制約
1. **前方参照の保証**: `fpgm` ブロック内のすべての関数宣言は宣言順序に依存せず、相互に参照可能である。
2. **再帰呼び出しの全面禁止**: 直接的・間接的な再帰呼び出しは自身の Storage スロットを破壊するため**全面的に禁止される (MUST NOT)**。コンパイル時に静的コールグラフのサイクルを検知した場合はコンパイルエラー **`TH019: RecursionDisallowed`** を送出する。
3. **パラメータおよび戻り値の型制約**:
   TrueType VM のスタック値受け渡し制約に基づき、関数のパラメータ型および戻り値型は、**スカラープリミティブ型（`int`, `bool`, `funits`, `px`, `frames`）に限定される (MUST)**。`tape` や `Selector` などの複合型・参照型を引数または戻り値として宣言することは禁止され、違反時はコンパイルエラー **`TH104: TypeMismatch`** を送出する。
4. **Function ID の割り当て**: 各関数には出現順に整数 ID（$0, 1, \dots$）が割り当てられる（最大 65,535、超過時は `TH110`）。同名関数の重複宣言は `TH018`。
5. **スタック呼出プロトコル**:
   - 引数を **逆順（右から左: $\text{Arg}_N \dots \text{Arg}_1$）** でプッシュ（個数不一致は `TH016`）。
   - `PUSH FunctionID` $\to$ `CALL[]` を発行。
   - 関数本体先頭でスタックから引数を順次ポップし、静的フレームスロットへ格納。
6. **戻り値と脱出**: `return expr;` は評価結果をスタック最上位に積んで `ENDF[]` 直前へジャンプする（型不一致は `TH017`、関数外での使用は `TH015`）。

#### 5.5.4 仮想マシン実行ライフサイクルとコンテキスト分離
1. **フォントロード時**: `fpgm` が 1 度だけ実行され、すべてのユーザー定義関数が VM に登録される。
2. **解像度・サイズ変更時**: ポイントサイズや PPEM が変更されるたびに、グリフ描画に先立ち `prep` が実行される。
   - **幾何操作の禁止**: `prep` および `fpgm` の純粋関数内ではグリフ輪郭データ（Zone 1）が存在しないため、**幾何セレクタ参照および `ProjectStmt`（`ShiftX`/`ShiftY`）の実行は全面的に禁止される (MUST NOT)**。違反時はコンパイルエラー **`TH022: GeometricOpInPrepDisallowed`** を送出する。
3. **グリフ描画時**: 各グリフの `glyf.program` が実行され、エフェメラルフレームの確保、幾何ルールの適用、動的計算、および IUP 補間が行われる。

#### 5.5.5 短絡論理演算（Short-Circuit Evaluation）のコード生成仕様
TrueType VM のネイティブ命令 `AND[]` / `OR[]` は非短絡評価であるため、コンパイラは論理演算子 `&&` および `||` を**条件ジャンプ命令（`JROF` / `JROT`）を用いた短絡コード列**へと展開しなければならない (MUST)。

- **`A && B` の展開**:
  1. `A` を評価。
  2. 結果が偽（0）なら、`B` を評価する命令列をスキップしてスタックに `0` をプッシュ（`JROF` を使用）。
  3. 結果が真（1）なら、`B` を評価した結果をそのまま残す。
- **`A || B` の展開**:
  1. `A` を評価。
  2. 結果が真（1）なら、`B` を評価する命令列をスキップしてスタックに `1` をプッシュ（`JROT` を使用）。
  3. 結果が偽（0）なら、`B` を評価した結果をそのまま残す。

#### 5.5.6 複合グリフ（`compose`）の配置合成および幾何制約
4.2節に規定される `compose` 構文は、TrueType の `glyf` テーブルにおける **Composite Glyph（複合グリフ）レコード** へとコンパイルされる (MUST)。

1. **配置オフセットのエンコーディング**: 各コンポーネントグリフは、指定された $(X, Y)$ の `funits` オフセット寸法に基づき配置される。オフセットが省略された場合は $(0\text{.funits}, 0\text{.funits})$ としてエンコードされる。語長および解像度に応じて TrueType 仕様に準拠したフラグ（`ARG_1_AND_2_ARE_WORDS`, `ARGS_ARE_XY_VALUES`, `ROUND_XY_TO_GRID` 等）が自動合成される。
2. **存在性検証**: 指定された子グリフ名がフォント定義内に存在しない場合、コンパイラはエラー **`TH028: ComponentGlyphNotFound`** を送出する。
3. **有向非巡回グラフ（DAG）検証**: コンパイラは全グリフの合成依存関係を走査し、循環参照（閉路: Cycle）を検知した場合は直ちにコンパイルエラー **`TH026: CircularComposition`** を送出してビルドを中止する。
4. **直接幾何セレクタの禁止**: 複合グリフには親グリフ自身の直接輪郭（Contours）が存在しないため、`compose` を含むグリフ内において直接輪郭を要求する幾何セレクタ（`VerticalPair`, `HorizontalBar`, `Contour[i]`, `Baseline`, `CapHeight` 等）を呼び出すことは**全面的に禁止される (MUST NOT)**。違反時はコンパイルエラー **`TH032: GeometricSelectorsInCompositeDisallowed`** を送出する。

#### 5.5.7 動的ゼロ除算の安全フォールバック (Safe Division Fallback)
TrueType VM には実行時例外ハンドラが存在せず、ネイティブ `DIV[]` 命令でのゼロ除算はラスタライザのアボートを引き起こす。
Safe モードにおいて、コンパイラは動的除算および剰余演算（`/`, `%`）に対し、以下の安全判定コードを自動展開しなければならない (MUST)：
- 除数オペランドが `0` であるかを評価。
- 除数が `0` の場合、除算命令をスキップしてスタックに `0` をプッシュする。
※`unsafe` スコープ内ではこの安全ガードは省略され、ラスタライザの未定義動作に委ねられる。なお、定数畳み込み時のゼロ除算は静的コンパイルエラー `TH106` となる。

### 5.6 unsafe 機構と破壊エンジンの意味論

#### 5.6.1 UnsafeFlags の完全検証
指定可能なフラグは `IgnoreDof`, `RawPoints`, `AllowStackGlitch`, `AllowCorruptor` の 4 種に限定され、未知のフラグが渡された場合はコンパイルエラー `TH012` を送出する。

#### 5.6.2 Stab (Corruptor) エンジンの決定論的 PRNG 仕様
`select = RandomSinglePoint` が指定された場合、すべての TrueType VM ラスタライザで完全同一の破壊パターンを再現するため、コンパイラは以下の **32-bit 線形合同法 (LCG)** 命令列をバイトコードとしてインライン展開しなければならない (MUST)。

1. **乱数アルゴリズム**:
   $$X_{n+1} = (1103515245 \times X_n + 12345) \ \& \ \text{0x7FFFFFFF}$$
2. **初期シード $X_0$**:
   $$X_0 = (\text{STORAGE\_HOST\_TIME} \oplus (\text{GlyphID} \times 2654435761)) \ \& \ \text{0x7FFFFFFF}$$
3. **ターゲット点インデックスの決定**:
   $$\text{target\_point} = X_{n+1} \pmod{\text{TotalGlyphPoints}}$$

---

## 6. 組み込み機能と標準環境 (Built-in Features & Runtime)

### 6.1 組み込みトポロジーセレクタ (Built-in Selectors)
- `VerticalPair.Leftmost`: $X$ 座標最小の垂直ステムペア。
- `VerticalPair.Rightmost`: $X$ 座標最大の垂直ステムペア。
- `HorizontalBar.Middle`: グリフ垂直中央帯（15%〜85%）の水平バー。
- `Baseline`: $Y=0$ 近傍の水平アライメント頂点群。
- `CapHeight`: 大文字上端近傍のアライメント頂点群。
- `Contour[i].Extremes.(Top|Bottom|Left|Right)`: 輪郭 $i$ における On-curve 優先の極値点。輪郭インデックス $i$ が存在しない場合はコンパイルエラー `TH108` を送出する。

### 6.2 組み込み環境変数 (Built-in Identifiers)
- `ppem`: 現在のレンダリング解像度（整数ピクセル値）。

---

## 7. 付録 (Appendices)

### 7.1 完全な形式文法まとめ (Grammar Summary)

```ebnf
Program             ::= { TopLevelItem } ;
TopLevelItem        ::= TokensDecl 
                      | MetricsDecl 
                      | KerningDecl 
                      | RenderAttribute 
                      | PrepBlock 
                      | FpgmBlock 
                      | GlyphDecl ;

TokensDecl          ::= "tokens" "{" { TokenBinding } "}" ;
TokenBinding        ::= ( "val" | "const" ) Ident "=" [ ( "+" | "-" ) ] FUnitsLiteral ";" ;

MetricsDecl         ::= "metrics" "(" StringLiteral ")" "{" { MetricProperty } "}" ;
MetricProperty      ::= ( "advance" | "lsb" | "rsb" ) "=" [ ( "+" | "-" ) ] FUnitsLiteral ";" ;

KerningDecl         ::= "kerning" "{" { KerningPair } "}" ;
KerningPair         ::= "pair" "(" StringLiteral "," StringLiteral ")" "=>" [ ( "+" | "-" ) ] FUnitsLiteral ";" ;

RenderAttribute     ::= "[" "Render" "(" AttributeList ")" "]" ;
AttributeList       ::= AttributeArg { "," AttributeArg } ;
AttributeArg        ::= Ident "=" BooleanLiteral ;

PrepBlock           ::= "prep" "{" { ComputeMember } "}" ;
FpgmBlock           ::= "fpgm" "{" { FunctionDecl } "}" ;
FunctionDecl        ::= "fn" Ident "(" [ ParamList ] ")" [ "->" TypeName ] Block ;
ParamList           ::= Param { "," Param } ;
Param               ::= Ident ":" TypeName ;

GlyphDecl           ::= [ "[" "PreserveNativeOutlines" "]" ] 
                        "glyph" "(" StringLiteral ")" "{" { GlyphMember } "}" ;

GlyphMember         ::= SelectorBinding
                      | CompositionStmt
                      | FluentRuleStmt
                      | ComputeBlock
                      | WhenBlock
                      | UnsafeBlock ;

SelectorBinding     ::= "val" Ident [ ":" TypeName ] "=" SelectorExpr ";" ;
SelectorExpr        ::= "VerticalPair" "." ( "Leftmost" | "Rightmost" | Ident )
                      | "HorizontalBar" "." ( "Middle" | "Top" | "Bottom" | Ident )
                      | "Contour" "[" IntLiteral "]" "." "Extremes" "." ( "Top" | "Bottom" | "Left" | "Right" )
                      | "Baseline"
                      | "CapHeight"
                      | "raw_pt" "(" [ StringLiteral "," ] IntLiteral ")" ;

CompositionStmt     ::= "compose" "(" ComponentSpec { "," ComponentSpec } ")" ";" ;
ComponentSpec       ::= StringLiteral [ "@" "(" [ ( "+" | "-" ) ] FUnitsLiteral "," 
                                                [ ( "+" | "-" ) ] FUnitsLiteral ")" ] ;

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
                      | CallStmt 
                      | IfStmt 
                      | WhileStmt 
                      | ForStmt 
                      | BreakStmt 
                      | ContinueStmt 
                      | ReturnStmt 
                      | ProjectStmt ;

AssignExpr          ::= PostfixExpr ( "=" | "+=" | "-=" | "*=" | "/=" ) Expr ;
AssignStmt          ::= AssignExpr ";" ;
CallStmt            ::= PostfixExpr ";" ;

IfStmt              ::= "if" "(" Expr ")" Block [ "else" ( IfStmt | Block ) ] ;
WhileStmt           ::= "while" "(" Expr ")" Block ;
ForStmt             ::= "for" "(" [ ForInit ] ";" [ Expr ] ";" [ ForUpdate ] ")" Block ;
ForInit             ::= VariableDeclNoSemi | AssignExpr ;
ForUpdate           ::= AssignExpr ;

BreakStmt           ::= "break" ";" ;
ContinueStmt        ::= "continue" ";" ;
ReturnStmt          ::= "return" [ Expr ] ";" ;

Block               ::= "{" { ComputeMember } "}" ;
ProjectStmt         ::= PostfixExpr "." ( "ShiftX" | "ShiftY" ) "(" Expr ")" ";" ;

WhenBlock           ::= "when" "(" "ppem" ")" "{" { WhenArm } "}" ;
WhenArm             ::= MatchRange "=>" PostfixExpr "." ( "ShiftX" | "ShiftY" | "Shift" ) 
                        "(" [ ( "+" | "-" ) ] PixelLiteral ")" [ "," ] ;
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

PostfixExpr         ::= PrimaryExpr { MemberAccess | IndexAccess | CallExpr } ;
MemberAccess        ::= "." Ident ;
IndexAccess         ::= "[" Expr "]" ;
CallExpr            ::= "(" [ ArgList ] ")" ;
ArgList             ::= Expr { "," Expr } ;

PrimaryExpr         ::= Literal
                      | Ident
                      | "(" Expr ")" ;

Literal             ::= IntLiteral | FUnitsLiteral | FramesLiteral | PixelLiteral 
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
| **`TH008`** | Fatal | InvalidLValue | 代入式の左辺に代入不可能な式を指定 |
| **`TH009`** | Fatal | ReassignmentToVal | `val` で宣言された不変変数への再代入 |
| **`TH010`** | Fatal | UndefinedVariable | スコープ内に存在しない変数識別子の参照 |
| **`TH011`** | Fatal | DuplicateIdentifier | 同一スコープ内での重複宣言・シャドーイング違反 |
| **`TH012`** | Fatal | UnknownUnsafeFlag | `unsafe(...)` に無効なフラグ識別子が指定された |
| **`TH013`** | Fatal | BreakContinueOutsideLoop | `break` または `continue` がループ外で使用された |
| **`TH014`** | Fatal | InapplicableSelectorMethod | セレクタ型に不適合な幾何操作メソッドの呼び出し |
| **`TH015`** | Fatal | ReturnOutsideFunction | `return` 文が `fn` ブロック外で使用された |
| **`TH016`** | Fatal | ArgumentCountMismatch | 関数呼び出し時の引数の個数がシグネチャと一致しない |
| **`TH017`** | Fatal | ReturnTypeMismatch | 関数の `return` 式の型が戻り値型と一致しない |
| **`TH018`** | Fatal | DuplicateFunction | `fpgm` 内で同名の関数が重複して宣言された |
| **`TH019`** | Fatal | RecursionDisallowed | 関数が直接的または間接的に再帰呼び出しを行っている |
| **`TH020`** | Fatal | MissingReturn | 戻り値型を持つ関数で全制御パスが return で終端していない |
| **`TH021`** | Fatal | InvalidReturnValue | void 関数での値返却、または非 void 関数での式なし return |
| **`TH022`** | Fatal | GeometricOpInPrepDisallowed | `prep` ブロックまたは `fpgm` 内での幾何セレクタ参照・頂点変位の実行 |
| **`TH023`** | Fatal | RelationalTypeMismatch | 異なる単位型同士の比較演算、または比較不能な型同士の比較 |
| **`TH024`** | Fatal | UnaryTypeMismatch | 型に対して無効な単項演算子の適用 |
| **`TH025`** | Fatal | IndexOutOfBounds | コンパイル時定数インデックスが `tape<T, N>` の範囲 $[0, N-1]$ を逸脱 |
| **`TH026`** | Fatal | CircularComposition | `compose(...)` によるグリフ合成の循環参照（閉路）を検出 |
| **`TH027`** | Fatal | InvalidExpressionStatement | 呼び出しを伴わない副作用のない式（単独変数や定数式等）を文として記述 |
| **`TH028`** | Fatal | ComponentGlyphNotFound | `compose(...)` で指定されたコンポーネントグリフ名がフォント内に存在しない |
| **`TH029`** | Fatal | InvalidFloatLiteral | 単位サフィックス（`.px`）を伴わない独立した浮動小数点リテラルの使用 |
| **`TH030`** | Fatal | InvalidAttributeArg | `Render` 属性に未知のパラメータ名または不正な型の値を指定 |
| **`TH031`** | Fatal | InvalidTapeLength | `tape<T, N>` の長さ $N$ に 0 以下の整数を指定 |
| **`TH032`** | Fatal | GeometricSelectorsInCompositeDisallowed | 複合グリフ（`compose`）内で直接輪郭セレクタを使用 |
| **`TH033`** | Fatal | KerningGlyphNotFound | `kerning` ペアに指定されたグリフ名がフォント定義内に存在しない |
| **`TH101`** | Fatal | StorageOverflow | TrueType Storage Area の最大容量超過 |
| **`TH102`** | Fatal | StackDepthExceeded | 式評価またはループによる VM 実行時スタック深度超過 |
| **`TH103`** | Fatal | InvalidTapeElementType | `tape` の要素型に `int` または `bool` 以外を指定 |
| **`TH104`** | Fatal | TypeMismatch | 代入・引数渡し・演算子における型・次元の不一致 |
| **`TH105`** | Fatal | CvtOverflow | デザイントークンの登録数が TrueType の最大 CVT 制限を超過 |
| **`TH106`** | Fatal | DivisionByZero | 定数畳み込み時のゼロ除算 |
| **`TH107`** | Fatal | BooleanConditionRequired | `if` または `while` の条件式が `bool` 型ではない |
| **`TH108`** | Fatal | ContourIndexOutOfBounds | `Contour[i]` のインデックス $i$ がグリフ輪郭数を超過 |
| **`TH109`** | Fatal | TwilightPointOverflow | トワイライトゾーン（Zone 0）の同時確保上限を超過 |
| **`TH110`** | Fatal | FunctionDefOverflow | 定義された関数数が TrueType の最大制限（65535）を超過 |
| **`TH201`** | Warning | MetricOverlap | `advance` が `lsb + rsb` を下回り形状が重なり合う |
| **`TH202`** | Warning | InconsistentRsb | 宣言された `rsb` と輪郭データから計算された幾何学的 RSB が不一致 |

### 7.3 未定義動作・実装依存の動作 (Undefined & Implementation-Defined Behavior)
1. **スタックアンダーフロー**: `unsafe(AllowStackGlitch) { asm { ... } }` 内で不正なスタック操作を行った場合の挙動は、対象プラットフォームの TrueType ラスタライザ（FreeType, DirectWrite, CoreText 等）の例外処理実装に依存する。
2. **チューリング計算の停止性**: `compute` ブロック内のループが停止しない場合、フォントラスタライザの命令実行制限（タイムアウトや最大命令実行ステップ数）に依存する。
3. **グリフ間エフェメラルメモリの持ち越し**: グリフ内で宣言された `tape` の内容を別グリフから読み取る試みを行った場合のメモリ値は未定義（ゼロクリアにより保証外データは遮断）。
4. **Unsafe スコープでのゼロ除算**: `unsafe` ブロック内において動的ゼロ除算が発生した場合、ラスタライザのハードウェア例外処理に依存する。

### 7.4 変更履歴 (Changelog)
- **1.0.0**: 初期設計ドラフト。
- **4.0.0**: トポロジーセレクタ、DoF 静的解析、Corruptor 仕様の導入。
- **5.0.0**: メトリクス、カーニング、コンポジション構文の追加。
- **6.0.0-draft**: Storage Area を用いたメモリテープ（`tape`）およびチューリング完全計算ブロック（`compute`）の統合。
- **6.3.0-draft**: 命令スタック順序・符号付きジャンプ（`PUSHW`）の厳密化、字句最長一致の安定化。
- **7.0.0-rc1**: Short/Long ジャンプ自動昇格、複合グリフ合成規則、予約語クリーンアップ。
- **7.0.0-rc2**: `cast<T>` 式導入、物理次元算術表制定、L-Value 規則厳格化、ホスト時間レジスタ規格化。
- **7.0.0-rc3**: `frames` 演算表、セレクタ型適用表、`prep`/`fpgm` プログラムブロック、`maxp` 自動導出数式、エフェメラルメモリ規約、32-bit LCG PRNG 仕様化。
- **7.0.0-rc4**: 関数呼び出し式（`CallExpr`）、`return` 文、スタック呼出規約、3 段階実行ライフサイクルの制定。
- **7.0.0-rc5**: 静的アクティベーションフレーム隔離、再帰禁止（`TH019`）、Definite Return（`TH020`, `TH021`）。
- **7.0.0-rc6**: 比較・単項演算子補完、`prep` 幾何操作禁止（`TH022`）、`tape` ゼロ初期化、CVT 不変性。
- **7.0.0-rc7**: 単独関数呼出文（`CallStmt`）、短絡論理演算、`for` 脱糖修正、複合グリフ DAG 検証、`tape` 静的境界検査。
- **7.0.0-rc8**: 複合グリフ配置オフセット構文（`@ (X, Y)`）、単独浮動小数排除、`unitsPerEm = 2048`、動的ゼロ除算安全ガード。
- **7.0.0-rc9**: `Block` 汎用化によるブロック内変数宣言解禁、`maxp` 複合制限数式、`hmtx` 物理配置規約および `TH202`。
- **7.0.0-rc10**: `[PreserveNativeOutlines]` セマンティクス、`[Render]` 引数規格化、シャドーイング禁止、`tape.length` プロパティ。
- **7.0.0-rc11**: 
  - 複合グリフ内での直接輪郭セレクタ呼び出し禁止（`TH032`）の厳格化（5.5.6節）。
  - `metrics` 省略グリフに対する `hmtx` テーブル自動合成フォールバック規則の策定（5.2.2節）。
  - `kerning` ペアにおける未定義グリフ参照検証（`TH033`）の義務付け（5.2.4節）。
  - 関数のパラメータおよび戻り値におけるスカラープリミティブ型制約（`TH104`）の明記（5.5.3節）。