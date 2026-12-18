# TrueSharp (True#) 言語仕様書 (Language Specification)

- **バージョン**: 7.0.0-rc1
- **作成日 / 最終更新日**: 2026-09-15
- **ステータス**: Release Candidate (Feature Freeze)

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
識別子は英字（`a-z`, `A-Z`）、アンダースコア（`_`）、および非先頭位置の数字（`0-9`）から構成される。
大文字と小文字は厳格に区別される (Case-sensitive)。

```regex
Ident ::= [a-zA-Z_][a-zA-Z0-9_]*
```

### 2.5 予約語と文脈キーワード (Keywords & Contextual Identifiers)

#### 2.5.1 予約語 (Reserved Keywords)
以下の小文字単語は予約語であり、変数名やユーザー定義識別子として使用することはできない (MUST NOT)。

```text
advance                 exceptions              lsb                     tape
asm                     false                   metrics                 tokens
bool                    for                     pair                    true
compose                 frames                  ppem                    unsafe
compute                 funits                  px                      val
const                   glyph                   raw_pt                  var
default                 if                      rsb                     when
delta                   in                      select                  while
displacement            inject_bytecode_glitch  stab                    
else                    int                     stepping                
                        interval                kerning                 
```

#### 2.5.2 組み込み属性・セレクタおよびメソッド (Built-in Identifiers)
以下の PascalCase 識別子は言語の標準環境によって予約・保護される。
- **属性**: `Render`, `PreserveNativeOutlines`
- **トポロジー・セレクタ**: `VerticalPair`, `HorizontalBar`, `Contour`, `Extremes`, `Baseline`, `CapHeight`, `Leftmost`, `Rightmost`, `Middle`
- **エッジ修飾子**: `Outer`, `Inner`, `Top`, `Bottom`, `Left`, `Right`
- **幾何操作メソッド**: `AlignToGrid`, `ConstrainTo`, `InterpolateBetween`, `Width`, `Height`, `Shift`, `ShiftX`, `ShiftY`
- **破壊・制御列挙子**: `RandomSinglePoint`, `All`, `Discrete`, `Continuous`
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

### 3.2 メモリテープ型 (Tape Types)
- **`tape<T, N>`**: TrueType の Storage Area（`RS` / `WS`）の連続したスロットに直接マップされる固定長配列。
  - **要素型の制約**: 意味解析フェーズにおいて、要素型 `T` は **`int` または `bool`** のいずれかでなければならない (MUST)。これら以外の型を指定した場合はコンパイルエラー `TH103` が送出される。
  - `N` は正のコンパイル時定数整数でなければならない (MUST)。

### 3.3 型の等価性と型変換 (Type Equivalence & Conversion)
- 名前的一致（Nominal Typing）を採用し、異なる単位型同士（例: `funits` と `px`）の直接の代入および算術演算はコンパイルエラーとなる。
- **静的変換式 (Design Space to F26Dot6 Pixel Space)**:
  `funits` から 26.6 固定小数点形式の `px` へのスケーリングは、以下の式に従って行われなければならない (MUST)。
  $$\text{px}_{(26.6)} = \left\lfloor \frac{\text{funits} \times \text{PPEM} \times 64}{\text{unitsPerEm}} + 0.5 \right\rfloor$$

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

ComputeStmt         ::= AssignStmt | IfStmt | WhileStmt | ForStmt | ProjectStmt ;
AssignExpr          ::= PostfixExpr ( "=" | "+=" | "-=" | "*=" | "/=" ) Expr ;
AssignStmt          ::= AssignExpr ";" ;

IfStmt              ::= "if" "(" Expr ")" Block [ "else" ( IfStmt | Block ) ] ;
WhileStmt           ::= "while" "(" Expr ")" Block ;
ForStmt             ::= "for" "(" [ ForInit ] ";" [ Expr ] ";" [ ForUpdate ] ")" Block ;
ForInit             ::= VariableDeclNoSemi | AssignExpr ;
ForUpdate           ::= AssignExpr ;

Block               ::= "{" { ComputeStmt } "}" ;
ProjectStmt         ::= PostfixExpr "." ( "ShiftX" | "ShiftY" ) "(" Expr ")" ";" ;
```

### 4.4 解像度分岐および破壊ブロック
```ebnf
WhenBlock           ::= "when" "(" "ppem" ")" "{" { WhenArm } "}" ;
WhenArm             ::= MatchRange "=>" PostfixExpr "." "Shift" "(" [ ( "+" | "-" ) ] PixelLiteral ")" [ "," ] ;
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
UnaryExpr           ::= ( "+" | "-" | "!" | "~" ) UnaryExpr | PostfixExpr ;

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

### 5.1 自由度解析（DoF Analyzer）
Safe モードにおける各頂点の座標軸自由度は、コンパイラによって検証される。
1. 各頂点に対し、整列ルール（`AlignToGrid`, `ConstrainTo`）または `ProjectStmt` による変位が設定されているかを検査する。
2. 同一軸上で拘束点が 1 つ以上存在する場合、未拘束点は TrueType の `IUP` 命令により自動補間対象としてマークされる。
3. 軸上にアンカーが一切存在せず、かつ `unsafe(IgnoreDof)` が指定されていない場合、コンパイルエラー `TH002` を送出しなければならない (MUST)。

### 5.2 デルタ命令エンコーディングと帯域規則
`when (ppem)` ブロック内の命令は、TrueType のデルタ命令（`DELTAP1`, `DELTAP2`, `DELTAP3`）へマッピングされる。
TrueType の仕様上、各デルタ命令は 16 ピクセルの解像度帯域をカバーする。

- `DELTAP1`: $\text{PPEM} \in [9, 24]$（基準オフセット $\text{delta\_base} = 9$）
- `DELTAP2`: $\text{PPEM} \in [25, 40]$
- `DELTAP3`: $\text{PPEM} \in [41, 56]$

コンパイラが `SDB`（Set Delta Base）命令による動的オフセット変更コードを出力しない場合、デフォルト環境でのカバー範囲上限は $\text{PPEM} = 56$ となる。この帯域を超える指定が存在した場合、警告 `TH006` を発行しなければならない (MUST)。

### 5.3 TrueType VM 命令生成規則 (Code Generation)

#### 5.3.1 チューリング完全ループの安全な展開パターンと最適化
TrueType VM において、構造化ブロック `IF[] ... EIF[]` 内から後方への `JROT[]` は、パーサーのネストカウンタ破壊を招くため禁止される。また、後方ジャンプにおいて負の相対バイト数をプッシュする際は、符号付き 16 ビット整数命令である **`PUSHW`** を使用しなければならない (MUST)。

前進ジャンプにおける `offset_to_end` のエンコードについて、コンパイラは **Short/Long ジャンプ自動最適化** を適用しなければならない (MUST)：
- $\text{offset\_to\_end} \le 255$ の場合: `PUSHB[1]`（符号なし 8 ビット）を出力。
- $\text{offset\_to\_end} > 255$ の場合: 自動的に `PUSHW[1]`（符号付き 16 ビット）へ昇格して出力。

**`while (cond) { Body }` の展開仕様:**
```text
Label_LoopStart:
    PUSHB/PUSHW offset_to_end // 1. 前進オフセットを push (長さに応じて自動選択)
    [cond の評価式バイトコード]  // 2. 条件評価（スタック最上位に bool が積まれる）
    JROF[]                    // 3. 判定値が偽なら offset_to_end へ前進ジャンプ
    [Body のバイトコード]
    PUSHW[1] offset_to_start  // 4. 符号付き16bitで負の相対バイト数を push
    JMPR[]                    // 5. 無条件後方ジャンプ
Label_LoopEnd:
```

**`for` 文の脱糖（Desugar）規則:**
4.3節に規定される `for (init; cond; update) { Body }` は、意味解析フェーズにおいて決定論的に以下のブロック構造と等価なフラット命令列へと脱糖されてコンパイルされる (MUST)：
```csharp
init;
while (cond) {
    Body;
    update;
}
```

#### 5.3.2 Storage Area のスロットアロケーション
- `tape<T, N> arr;` は、インデックス空間 $[S, S + N - 1]$ を確保する。
- 配列インデックスアクセス `arr[i]` は、動的アドレス加算（`base_offset + i`）を経て `RS[]`（Read Store）または `WS[]`（Write Store）命令へと変換される。

### 5.4 unsafe 機構と破壊エンジンの意味論
`unsafe` ブロックは、コンパイラの静的型安全性および幾何学的保護を意図的に無効化するエスケープハッチである。

1. **安全フラグの制約解除**:
   - `IgnoreDof`: 自由度解析（未拘束エラー `TH002` および過剰拘束警告 `TH003`）を無効化する。
   - `RawPoints`: 幾何セレクタを介さない生インデックス `raw_pt("Glyph", index)` の使用を許可する。`unsafe(RawPoints)` のスコープ外で `raw_pt` が使用された場合、コンパイルエラー `TH007` を送出しなければならない (MUST)。
2. **Stab (Corruptor) エンジンの実行モデル**:
   - `interval = k.frames`: 時間軸フレーム $t$ に対し、離散ステップ $s = \lfloor t / k \rfloor$ を計算する時間保持（Sample & Hold）制御コードをランタイム命令ストリームに注入する。
   - `select`:
     - `RandomSinglePoint`: 各ステップ更新時、擬似乱数生成（PRNG）シードに基づき、輪郭上の単一の制御点（Point Index）のみを破壊ターゲットとして動的に選定する。
     - `All`: グリフを構成するすべての頂点に対し、一括して変位ベクトルを適用する。
   - `stepping`:
     - `Discrete`: ステップ $s$ の間は完全に座標を硬直・静止させ、ステップ更新境界においてのみ不連続（階段状）に座標をワープさせる。
     - `Continuous`: ステップ間（$s \to s+1$）のフレーム遷移において、前後の変位ベクトル間を線形補間（Lerp）して滑らかな有機的揺らぎを発生させる。
   - `displacement`: 大半の頂点に `default` 変位を与えつつ、`exceptions` で指定された特定頂点に対して極端な変位（スパイク突き刺し）を適用する。
   - `inject_bytecode_glitch = true`: コンパイル時に `WCVTP`（CVT 破壊書き込み）または不正な参照点に対する `SHP`（頂点シフト）を故意にバイトコード列に混入させ、フォントラスタライザの演算自体を狂乱させる。
3. **インライン Asm 直書き**:
   - `asm { ... }` 内に記述されたトークン列は、スタック深度および引数検証を一切行わずに TrueType 命令バイナリへと直接変換される。

### 5.5 複合グリフ（Composite Glyph）の合成意味論
4.2節に規定される `compose("Base", "Accent")` 構文は、TrueType の `glyf` テーブルにおける **Composite Glyph（複合グリフ）レコード** へとコンパイルされる (MUST)。

1. **コンポーネント配置**: 指定された各サブグリフの輪郭データは再定義されず、コンポーネントグリフインデックスとして参照される。
2. **フラグ設定**: 座標オフセットの解像度および語長に応じて、TrueType 仕様に準拠したフラグ（`ARG_1_AND_2_ARE_WORDS`, `ARGS_ARE_XY_VALUES`, `ROUND_XY_TO_GRID` 等）が自動生成される。
3. **自由度解析の継承**: 親グリフ側のルールでコンポーネント全体の配置（$X, Y$ オフセット）が拘束される場合、子グリフ内部の自由度解析とは独立して解決される。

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

ComputeStmt         ::= AssignStmt | IfStmt | WhileStmt | ForStmt | ProjectStmt ;
AssignExpr          ::= PostfixExpr ( "=" | "+=" | "-=" | "*=" | "/=" ) Expr ;
AssignStmt          ::= AssignExpr ";" ;

IfStmt              ::= "if" "(" Expr ")" Block [ "else" ( IfStmt | Block ) ] ;
WhileStmt           ::= "while" "(" Expr ")" Block ;
ForStmt             ::= "for" "(" [ ForInit ] ";" [ Expr ] ";" [ ForUpdate ] ")" Block ;
ForInit             ::= VariableDeclNoSemi | AssignExpr ;
ForUpdate           ::= AssignExpr ;

Block               ::= "{" { ComputeStmt } "}" ;
ProjectStmt         ::= PostfixExpr "." ( "ShiftX" | "ShiftY" ) "(" Expr ")" ";" ;

WhenBlock           ::= "when" "(" "ppem" ")" "{" { WhenArm } "}" ;
WhenArm             ::= MatchRange "=>" PostfixExpr "." "Shift" "(" [ ( "+" | "-" ) ] PixelLiteral ")" [ "," ] ;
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
UnaryExpr           ::= ( "+" | "-" | "!" | "~" ) UnaryExpr | PostfixExpr ;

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
| **`TH101`** | Fatal | StorageOverflow | TrueType Storage Area の最大容量超過 |
| **`TH102`** | Fatal | StackDepthExceeded | 式評価またはループによる VM 実行時スタック深度超過 |
| **`TH103`** | Fatal | InvalidTapeElementType | `tape` の要素型に `int` または `bool` 以外を指定 |
| **`TH201`** | Warning | MetricOverlap | `advance` が `lsb + rsb` を下回り形状が重なり合う |

### 7.3 未定義動作・実装依存の動作 (Undefined & Implementation-Defined Behavior)
1. **スタックアンダーフロー**: `unsafe { asm { ... } }` 内で不正なスタック操作を行った場合の挙動は、対象プラットフォームの TrueType ラスタライザ（FreeType, DirectWrite, CoreText 等）の例外処理実装に依存する。
2. **チューリング計算の停止性**: `compute` ブロック内のループが停止しない場合、フォントラスタライザの命令実行制限（タイムアウトや最大命令実行ステップ数）に依存する。

### 7.4 変更履歴 (Changelog)
- **1.0.0**: 初期設計ドラフト。
- **4.0.0**: トポロジーセレクタ、DoF 静的解析、Corruptor 仕様の導入。
- **5.0.0**: メトリクス、カーニング、コンポジション構文の追加。
- **6.0.0-draft**: Storage Area を用いたメモリテープ（`tape`）およびチューリング完全計算ブロック（`compute`）の統合。
- **6.1.0-draft**: 字句解析器・予約語定義の漏れ同期、EBNF の競合解消、固定小数点スケール明記。
- **6.2.0-draft**: `JROF` スタック引数順序の厳密化、組み込み識別子網羅、副作用文分離。
- **6.3.0-draft**: 後方ジャンプの `PUSHW` 化、リテラル符号分離、`unsafe` 意味論復元。
- **7.0.0-rc1**: 
  - 前進ジャンプの Short/Long（`PUSHB` / `PUSHW`）自動昇格最適化の仕様化。
  - `for` 文の決定論的脱糖（Desugar）規則の明文化。
  - `select` / `stepping` の実行時数理モデルの追加。
  - 複合グリフ（`compose`）の TrueType `glyf` レコード合成仕様（5.5節）の追加。
  - 予約語テーブルのクリーンアップ（`continuous`, `discrete`, `safe` の整理）。
  - **仕様凍結（Feature Freeze）**。