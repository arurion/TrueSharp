# TrueSharp (True#) 言語仕様書 (Language Specification)

- **バージョン**: 7.0.0-rc19
- **作成日 / 最終更新日**: 2026-09-18
- **ステータス**: Release Candidate 19

---

## 1. 概要と表記規則 (Introduction & Conventions)

### 1.1 目的と設計思想 (Goals & Design Principles)
**TrueSharp (True#)** は、TrueType 仮想マシン (VM) をターゲットとする高水準・静的型安全・マルチパラダイム言語である。
フォント制作における幾何学的トポロジー制御と、TrueType VM が内在的に備えるチューリング完全な汎用計算能力を統合し、「静的タイポグラフィ」「フォント内プログラマブル計算」「低級 VM 破壊工学」の三領域を直交的に記述することを目的とする。

本言語のコア設計原則は以下の通りである：

1. **Safe by Default, Unsafe by Escape-Hatch**:
   全輪郭単位での自由度（DoF、未束縛時は致命的エラー **`TH002: UnresolvedDoF`**）、制御フローの完全性、配列境界、ゼロ除算耐性、複合グリフの非巡回性（DAG）、および幾何セレクタの適用妥当性をコンパイル時に静的検証し、幾何学的崩壊や VM クラッシュを未然に防止する。低級スタック操作や生インデックス操作（`raw_pt`）、意図的グリッチ注入は `unsafe` スコープ内に隔離する。
2. **Native Turing-Completeness (Font-as-a-Computer)**:
   TrueType の Storage Area、制御フロー命令（`RS`, `WS`, `JROF`, `JMPR` 等）、および関数定義・呼出命令（`FDEF`, `ENDF`, `CALL`）を第一級の言語機能として抽象化し、VM 上で任意の反復計算やサブルーチンを安全かつ平易に記述可能とする。
3. **Semantic Topology over Raw Index**:
   頂点番号のハードコードを排し、幾何学的意味（外側輪郭、極値点、対称ペア）に基づいたトポロジーセレクタを採用する。
4. **Orthogonal Axis Decoupling & Deterministic Pipeline**:
   $X$ 軸／$Y$ 軸の射影・自由ベクトル管理、デルタ命令のエンコーディング、未拘束点の IUP（Interpolate Untouched Points）補間、静的コールグラフ解析によるメモリ割当、および OpenType バイナリテーブル群（`maxp`, `cmap`, `head`, `hmtx`, `post` 等）の完全自動導出をコンパイラが解決する。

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
- **複数行コメント**: `/*` から `*/` まで。ネストは禁止される (MUST NOT)。ファイル終端（EOF）に達してもブロックコメントが閉じられていない場合、コンパイラは致命的エラー **`TH034: UnterminatedComment`** を送出してコンパイルを中断しなければならない (MUST)。

### 2.4 識別子 (Identifiers)
識別子は英字（`a-z`, `A-Z`）、アンダースコア（`_`）、および非先頭位置の数字（`0-9`）から構成される。大文字と小文字は厳格に区別される (Case-sensitive)。

```regex
Ident ::= [a-zA-Z_][a-zA-Z0-9_]*
```

### 2.5 予約語と文脈キーワード (Keywords & Contextual Identifiers)

#### 2.5.1 予約語 (Reserved Keywords)
以下の小文字単語は予約語であり、ユーザー定義の識別子として使用することはできない (MUST NOT)。

```text
advance         default         funits          pair            tape
asm             displacement    glyph           ppem            tokens
bool            else            if              prep            true
break           exceptions      in              px              unsafe
cast            false           inject_bytecode_glitch  return  val
compose         fn              int             rsb             var
compute         for             interval        select          when
const           fpgm            kerning         stab            while
continue        frames          lsb             stepping
                metrics
```

#### 2.5.2 組み込み属性・セレクタおよび組み込み関数 (Built-in Identifiers)
以下の PascalCase および一部の小文字識別子は言語の標準環境によって予約・保護される。
- **属性**: `Render`, `PreserveNativeOutlines`
- **型名**: `Int`, `Bool`, `FUnits`, `Px`, `Frames`, `Selector`, `PointRef`, `EdgeRef`, `StemPair`
- **トポロジー・セレクタ**: `VerticalPair`, `HorizontalBar`, `Contour`, `Extremes`, `Baseline`, `CapHeight`, `Leftmost`, `Rightmost`, `Middle`
- **エッジ修飾子**: `Outer`, `Inner`, `Top`, `Bottom`, `Left`, `Right`
- **幾何操作メソッド**: `AlignToGrid`, `ConstrainTo`, `InterpolateBetween`, `Width`, `Height`, `Shift`, `ShiftX`, `ShiftY`
- **破壊・制御列挙子**: `RandomSinglePoint`, `All`, `Discrete`, `Continuous`
- **Unsafe フラグ**: `IgnoreDof`, `RawPoints`, `AllowStackGlitch`, `AllowCorruptor`
- **組み込み関数**: `raw_pt`（低級物理頂点参照関数。呼び出しには `unsafe(RawPoints)` が必須）
- **名前空間**: `Tokens`, `Prep`

### 2.6 リテラル (Literals)

#### 2.6.1 数値および単位付きリテラル (Dimensioned Literals)
字句解析における最長一致（Maximal Munch）による減算演算子との競合を避けるため、数値リテラル自体は符号を含まない。負数は構文解析フェーズにおいて単項演算子 `-` としてパースされ、定数畳み込み（Constant Folding）される。16 進数表記による寸法指定（例: `0x80.funits`）は合法であり、コンパイル時に 10 進整数へと定数畳み込みされる。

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
ダブルクォーテーション `"` で囲まれた文字列。エスケープシーケンスとして `\n`, `\t`, `\"`, `\\` のほか、BMP 外（追加多言語面: SMP 等、`U+0000`〜`U+10FFFF`）を含む Unicode スカラー値を記述するための 16 進エスケープ `\u{X...}`（1〜6 桁の 16 進数）をサポートする (MUST)。

```ebnf
StringLiteral   ::= '"' { StringChar } '"' ;
StringChar      ::= [^"\\\n\r] 
                  | '\' ( 'n' | 't' | '"' | '\' | 'u{' [0-9a-fA-F]{1,6} '}' ) ;
```

#### 2.6.3 真偽値リテラル
`true` および `false`。

### 2.7 演算子と区切り文字 (Operators & Delimiters)
以下のトークンが字句解析器によって認識される。

```text
+   -   *   /   %   ^   &   |   ~   !
<<  >>
==  !=  <   <=  >   >=  &&  ||
=   +=  -=  *=  /=  %=  &=  |=  ^=  <<=  >>=  =>  ..  ->  @
(   )   {   }   [   ]   ;   ,   .   :
```

---

## 3. 型システム (Type System)

### 3.1 プリミティブ型 (Primitive Types)
すべて小文字の型名として定義される。
- **`int`**: 符号付き 32 ビット整数（$-2,147,483,648 \sim 2,147,483,647$）。
- **`bool`**: 真偽値（TrueType VM 上では `1` または `0`）。
- **`funits`**: フォント設計空間の整数絶対寸法型（Font Units）。
- **`px`**: 描画空間の 26.6 固定小数点ピクセル寸法型。
- **`frames`**: リアルタイム破壊エンジンにおける離散時間ステップ型。

### 3.2 幾何セレクタ型 (Geometric Selector Types)
グリフ内の頂点集合・トポロジー関係を表す第一級型（First-class Types）である。
- **`Selector`**: 幾何要素の抽象基底型。
- **`PointRef`**: 単一の代表頂点参照（`Contour[i].Extremes.Top`, `raw_pt(...)`）。トワイライトゾーン（Zone 0）の同時確保上限（65,535）を超過した場合はコンパイルエラー **`TH109: TwilightPointOverflow`** を送出する。
- **`EdgeRef`**: 輪郭上の境界線分参照（`.Outer`, `.Inner`, `.Top`, `.Bottom`）。
- **`StemPair`**: 2つの境界からなるステムペア（`VerticalPair.Leftmost` 等）。

### 3.3 メモリテープ型 (Tape Types)
- **`tape<T, N>`**: TrueType の Storage Area（`RS` / `WS`）の連続したスロットに直接マップされる固定長配列。
  - 要素型 `T` は **`int`, `bool`, `funits`, `px`, `frames`** のいずれかでなければならない (MUST)。違反時はエラー **`TH103: InvalidTapeElementType`** を送出する。
  - 長さ `N` は **正のコンパイル時定数整数かつ $0 < N \le 65534$** でなければならない (MUST)。スロット 0 が予約レジスタとして常に消費されるため、単一の `tape` であっても最大許容長は 65,534 である。$N \le 0$ または $N > 65534$ の場合はコンパイルエラー **`TH031: InvalidTapeLength`** を送出する。
  - **インデックス式の型制約**: `tape` のインデックスアクセス `arr[expr]` における `expr` は、**厳格にスカラー整数 `int` 型に評価されなければならない (MUST)**。単位型や `bool` を指定することは禁止され、違反時はコンパイルエラー **`TH104: TypeMismatch`** を送出する。
  - **`.length` プロパティ**: すべての `tape<T, N>` インスタンスは、読み取り専用のコンパイル時定数プロパティ **`.length`**（型: `int`、値: $N$）を保持し、式の中で `ident.length` として参照可能である。
  - **ゼロ初期化保証**: 確保された直後の全 Storage スロットは、決定論的実行を保証するため、コンパイラによって自動的にゼロクリア（各型の `0` 値）される (MUST)。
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
| `funits` | `/` | `funits` | `int` | 設計寸法間の無次元比率（ゼロ方向丸め） |
| `px` | `/` | `px` | `int` | ピクセル寸法間の無次元比率（ゼロ方向丸め） |
| `frames` | `/` | `frames` | `int` | 時間ステップ間の無次元比率（ゼロ方向丸め） |
| `funits` | `%` | `funits` | `funits` | 同種設計寸法間の剰余（符号は左辺と一致） |
| `px` | `%` | `px` | `px` | 同種ピクセル寸法間の剰余（符号は左辺と一致） |
| `frames` | `%` | `frames` | `frames` | 同種時間ステップ間の剰余（符号は左辺と一致） |
| `funits` | `/`, `%` | `int` | `funits` | 設計寸法の整数除算・スカラー剰余 |
| `px` | `/`, `%` | `int` | `px` | ピクセル寸法の整数除算・スカラー剰余 |
| `frames` | `/`, `%` | `int` | `frames` | 時間ステップの整数除算・スカラー剰余 |
| `int` | `+`, `-`, `*`, `/`, `%` | `int` | `int` | スカラー整数算術（除算はゼロ方向丸め、剰余符号は左辺一致） |
| `int` | `&`, `\|`, `^`, `<<`, `>>` | `int` | `int` | 整数ビット演算（単位型および `bool` への適用は不可） |
| `bool` | `&&`, `\|\|` | `bool` | `bool` | **短絡論理演算**（左辺で確定時に右辺を非評価） |
| **`T`** | `==`, `!=`, `<`, `<=`, `>`, `>=` | **`T`** | **`bool`** | **同種型間の比較**（`T` $\in$ { `funits`, `px`, `frames`, `int` }） |
| **`T`** | `==`, `!=`, `<`, `<=`, `>`, `>=` | `0` (リテラル) | **`bool`** | **ゼロ多相性比較**（右辺 `0` は左辺の単位型と同一として解釈） |
| `0` (リテラル) | `==`, `!=`, `<`, `<=`, `>`, `>=` | **`T`** | **`bool`** | **ゼロ多相性比較**（左辺 `0` は右辺の単位型と同一として解釈） |
| `bool` | `==`, `!=` | `bool` | **`bool`** | 真偽値の等価性比較 |
| — | `+`, `-` | **`T`** | **`T`** | **単項算術演算**（`T` $\in$ { `funits`, `px`, `frames`, `int` }） |
| — | `!` | `bool` | **`bool`** | 論理否定（単位型・整数への適用は `TH024`） |
| — | `~` | `int` | **`int`** | ビット反転（単位型・真偽値への適用は `TH024`） |

※異なる単位型同士の比較（例: `10.funits == 10.px`）は厳格に禁止され、コンパイルエラー **`TH023: RelationalTypeMismatch`** を送出する。リテラル `0` 以外のスカラー整数と単位型の比較も禁止される（エラー **`TH038: InvalidZeroComparison`**）。`bool` に対する算術演算・ビット演算は禁止され、エラー **`TH104: TypeMismatch`** を送出する。定数畳み込み時のゼロ除算はエラー **`TH106: DivisionByZero`** を送出する。

#### 3.4.1 整数除算の丸めと剰余の符号規則
- **ゼロ方向への丸め (Truncation towards Zero)**:
  すべての符号付き整数除算（`int / int`）は、商の小数部をゼロ方向に切り捨てる (MUST)。
  $$\text{trunc}(7 / 2) = 3, \quad \text{trunc}(-7 / 2) = -3$$
- **剰余の符号一致**:
  剰余演算（`A % B`）の結果の符号は、**被除数（左オペランド $A$）の符号と常に一致する (MUST)**。
  $$7 \% 2 = 1, \quad -7 \% 2 = -1, \quad 7 \% -2 = 1$$
- **算術右シフトの Floor 丸め**:
  算術右シフト（`A >> N`）は、ビット単位の算術シフトとして負の無限大方向への丸め（Floor）を行う (MUST)。したがって、負数 $-1$ に対する右シフトは常に $-1$ を維持する（$-1 \gg 1 = -1$）。
- **代入・初期化におけるゼロ多相性の非適用（厳格性保証）**:
  ゼロ多相性は**比較演算子（Relational / Equality）の評価時のみに限定して適用される (MUST)**。変数宣言の初期化式および代入式（`=`）において、単位型変数へスカラー整数 `0` を直接代入することは禁止され、厳格に単位付きリテラル（`0.funits`, `0.px`, `0.frames`）を要求する。違反時はコンパイルエラー **`TH104: TypeMismatch`** を送出する。

### 3.5 明示的型変換 (Explicit Casting) とフォント解像度基準
異なる単位型間の暗黙の型強制（Implicit Coercion）は禁止される。単位間の変換は `cast<T>(expr)` 構文を用いて明示的に行わなければならない (MUST)。対称四捨五入（Round half away from zero: $\operatorname{sgn}(x)\lfloor |x| + 0.5 \rfloor$）が適用される。

- **`cast<px>(funits_expr)`**: 現在の `PPEM` および基準解像度 `unitsPerEm` に基づき、以下の 26.6 固定小数点式に従って変換コードを展開する：
  $$\text{px}_{(26.6)} = \operatorname{sgn}(\text{funits}) \left\lfloor \frac{|\text{funits}| \times \text{PPEM} \times 64}{\text{unitsPerEm}} + 0.5 \right\rfloor$$
  ※言語仕様におけるデフォルトの設計基準解像度 `unitsPerEm` は **`2048`**（TrueType 標準推奨値）として評価される。
- **`cast<funits>(px_expr)`**: 描画空間ピクセル変位からフォント設計寸法への逆変換であり、以下の数式に従って展開される（$\text{PPEM} = 0$ 時は 0 を返す）：
  $$\text{funits} = \begin{cases} 0 & (\text{PPEM} == 0) \\ \operatorname{sgn}(\text{px}) \left\lfloor \frac{|\text{px}_{(26.6)}| \times \text{unitsPerEm}}{\text{PPEM} \times 64} + 0.5 \right\rfloor & (\text{PPEM} > 0) \end{cases}$$
- **`cast<px>(int_expr)`**: 整数スカラー値を 26.6 固定小数点形式のピクセル変位値（$\text{int} \times 64$）として再解釈・スケーリングする。
- **`cast<int>(dim_expr)`**: `funits`, `px`, `frames` から単位属性を剥離し、生スカラー値として取得する（`px` は整数部に丸められる）。
- **`cast<funits>(int_expr)`**: 整数スカラー値を設計寸法値として再解釈する。

### 3.6 セレクタ型ごとのメソッド適用認可規則
各セレクタ型に対して呼び出し可能な幾何操作メソッドは、以下の表に限定される (MUST)。不適合な呼び出しはコンパイルエラー **`TH014: InapplicableSelectorMethod`** を送出する。指定された幾何トポロジー要素がグリフ内に存在しない場合はコンパイルエラー **`TH004: UndefinedSelector`** を送出する。また、同一頂点に対し相反する吸着ルールが競合した場合は警告 **`TH203: OverConstrained`** を送出する。

| セレクタ型 | 認可されるメソッド呼び出し | 振る舞い・セマンティクス |
| :--- | :--- | :--- |
| **`StemPair`** | `.Width.ConstrainTo(TokenRef)` | 垂直ステム間の距離を CVT トークン値に固定する。 |
| **`StemPair`** | `.Height.ConstrainTo(TokenRef)` | 水平ステム間の距離を CVT トークン値に固定する。 |
| **`StemPair`** | `.AlignToGrid()` | 主アンカーエッジをグリッドに乗せ、副エッジを幅制約または追従シフトさせる。 |
| **`EdgeRef`** | `.AlignToGrid()` | 境界線上の代表点（`key_pt`）をグリッドに乗せ、同エッジの頂点を追従させる。 |
| **`EdgeRef`** | `.Shift(px)` / `.ShiftX` / `.ShiftY` | エッジ全体を指定軸方向にピクセル変位させる。 |
| **`PointRef`** | `.AlignToGrid()` | 当該頂点自身をピクセルグリッドに直接丸め吸着させる（`MDAP[1]`）。 |
| **`PointRef`** | `.ShiftX(px)` / `.ShiftY(px)` | 当該頂点を単独で $X$ または $Y$ 軸方向に変位させる。 |
| **`PointRef`** | `.InterpolateBetween(p1, p2)` | 2つの拘束頂点の中間位置に当該頂点を補間配置する（`IP[]`）。 |

### 3.7 変数の不変性・制御条件および関数の返却整合性
- **`val`**: 不変束縛（Immutable）。初期化後の再代入は禁止され、試行時はコンパイルエラー **`TH009: ReassignmentToVal`** を送出する。
- **`var`**: 可変変数（Mutable）。左辺値として再代入が可能。
- **未定義変数参照**: スコープ内に宣言されていない変数識別子を参照した場合はコンパイルエラー **`TH010: UndefinedVariable`** を送出する。
- **制御構文の条件型**: `if (Expr)` および `while (Expr)` における `Expr` は、**厳格に `bool` 型に評価される式でなければならない (MUST)**。`int` 等の暗黙の真偽値解釈は禁止され、違反時はコンパイルエラー **`TH107: BooleanConditionRequired`** を送出する。
- **確定的リターン（Definite Return）**: 戻り値型を持つ関数（`fn ... -> TypeName`）は、**すべての実行可能パスが `return Expr;` で終端していなければならない (MUST)**。フォールスルーが存在する場合はコンパイルエラー **`TH020: MissingReturn`** を送出する。
- **関数の戻り値整合性**: 戻り値型を持たない関数（void 関数）における値付き `return Expr;`、および戻り値型を持つ関数における式なし `return;` は禁止され、コンパイルエラー **`TH021: InvalidReturnValue`** を送出する。
- **void 関数の暗黙の脱出保証**: 戻り値型を持たない関数において、明示的な `return;` 文を記述せずブロック終端の閉じ波括弧 `}` に到達した場合、コンパイラは**暗黙の `return;` として扱い、直ちに TrueType VM 命令 `ENDF[]` を出力して関数を正常終了しなければならない (MUST)**。

### 3.8 複合代入演算子の脱糖（Desugaring）と単一評価保証
複合代入式 `LVal op= RVal` において、コンパイラは **左辺 `LVal` の評価に伴う副作用（`tape` インデックス式内の関数呼出など）が厳格に 1 度のみ実行されること（Evaluated exactly once）を保証しなければならない (MUST)**。
左辺アドレス（Storage スロット番号）が確定された後、演算は以下のように決定論的に展開される：
$$\text{slot} = \operatorname{address\_of}(\text{LVal}); \quad \text{Storage}[\text{slot}] = \text{Storage}[\text{slot}] \ op \ \text{RVal}$$
このとき、右辺の演算結果の型は、`LVal` の宣言型と厳密に一致しなければならない。結果の型が異なる場合（例: `px_var /= px_val` $\to$ 結果は `int`）、コンパイルエラー **`TH104: TypeMismatch`** を送出する。

---

## 4. 構文規則 (Syntax & Grammar)

### 4.1 プログラム構造 (Program Structure)
すべてのブロック宣言は要素が 0 個の空ブロックを許容する。空の `fpgm` / `prep` ブロックに対しては、コンパイラは該当テーブルのバイナリ出力を完全にスキップしなければならない (MUST)。トップレベルにおいて `[Render(...)]` 属性が複数回宣言された場合はコンパイルエラー **`TH039: DuplicateRenderAttribute`** を送出する。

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
TokenBinding        ::= ( "val" | "const" ) Ident "=" Expr ";" ;

MetricsDecl         ::= "metrics" "(" StringLiteral ")" "{" { MetricProperty } "}" ;
MetricProperty      ::= ( "advance" | "lsb" | "rsb" ) "=" Expr ";" ;

KerningDecl         ::= "kerning" "{" { KerningPair } "}" ;
KerningPair         ::= "pair" "(" StringLiteral "," StringLiteral ")" "=>" Expr ";" ;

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
`[Render(...)]` 属性に指定可能な引数は、OpenType `gasp` テーブル規格に基づき、以下の `bool` 型パラメータに限定される (MUST)。未知の識別子または不正な型が渡された場合はコンパイルエラー **`TH030: InvalidAttributeArg`** を送出する。

- **`GridFit`** (`bool`): グリッドフィッティング（ヒンティング）の有効化（`GASP_GRIDFIT`）。
- **`Grayscale`** (`bool`): グレースケールスムージングの有効化（`GASP_DOGRAY`）。
- **`ClearType`** (`bool`): サブピクセルレンダリング（ClearType 等）の対称平滑化有効化（`GASP_SYMMETRIC_SMOOTHING`）。
- **`SymmetricGridFit`** (`bool`): 水平・垂直対称グリッドフィッティングの有効化（`GASP_SYMMETRIC_GRIDFIT`）。

### 4.2 グリフ宣言 (Glyph Declarations)
`GlyphDecl` は、オプショナルで `unsafe` 修飾子を前置できる。グリフに `unsafe(RawPoints)` が付与されている場合、そのスコープ全体で `raw_pt` の直接呼び出しが認可される。付与されていないスコープでの `raw_pt` の使用はコンパイルエラー **`TH007: UnsafeRawPointsRequired`** を送出する。
文法衝突（還元/還元衝突）および孤立規則を完全に排除するため、すべての変数および幾何セレクタ束縛は **`VariableDecl`** として構文上一本化される (MUST)。

```ebnf
GlyphDecl           ::= [ "[" "PreserveNativeOutlines" "]" ] 
                        [ "unsafe" [ "(" UnsafeFlags ")" ] ]
                        "glyph" "(" StringLiteral ")" "{" { GlyphMember } "}" ;

GlyphMember         ::= VariableDecl
                      | CompositionStmt
                      | ExprStmt
                      | ComputeBlock
                      | WhenBlock
                      | UnsafeBlock ;

CompositionStmt     ::= "compose" "(" ComponentSpec { "," ComponentSpec } ")" ";" ;
ComponentSpec       ::= StringLiteral [ "@" "(" Expr "," Expr ")" ] ;
```

### 4.3 チューリング完全計算ブロック (Compute Block)
幾何ルール呼び出し、頂点変位、および関数呼出文は、すべて統一された式文（`ExprStmt`）として構文解析される。

```ebnf
ComputeBlock        ::= "compute" "{" { ComputeMember } "}" ;
ComputeMember       ::= TapeDecl | VariableDecl | ComputeStmt ;

TapeDecl            ::= "tape" "<" TypeName "," IntLiteral ">" Ident ";" ;
TypeName            ::= "int" | "bool" | "funits" | "px" | "frames" | Ident ;

VariableDecl        ::= VariableDeclNoSemi ";" ;
VariableDeclNoSemi  ::= ( "var" | "val" ) Ident [ ":" TypeName ] "=" Expr ;

ComputeStmt         ::= AssignStmt 
                      | ExprStmt 
                      | IfStmt 
                      | WhileStmt 
                      | ForStmt 
                      | BreakStmt 
                      | ContinueStmt 
                      | ReturnStmt 
                      | UnsafeBlock ;

AssignExpr          ::= PostfixExpr ( "=" | "+=" | "-=" | "*=" | "/=" | "%=" 
                                    | "&=" | "|=" | "^=" | "<<=" | ">>=" ) Expr ;
AssignStmt          ::= AssignExpr ";" ;
ExprStmt            ::= PostfixExpr ";" ;

IfStmt              ::= "if" "(" Expr ")" Block [ "else" ( IfStmt | Block ) ] ;
WhileStmt           ::= "while" "(" Expr ")" Block ;
ForStmt             ::= "for" "(" [ ForInit ] ";" [ Expr ] ";" [ ForUpdate ] ")" Block ;
ForInit             ::= VariableDeclNoSemi | AssignExpr ;
ForUpdate           ::= AssignExpr | PostfixExpr ;

BreakStmt           ::= "break" ";" ;
ContinueStmt        ::= "continue" ";" ;
ReturnStmt          ::= "return" [ Expr ] ";" ;

Block               ::= "{" { ComputeMember } "}" ;
```

### 4.4 解像度分岐および破壊ブロック
`asm { ... }` ブロック内部においては、字句解析器は 2.5.1 節の予約語キーワード（`if`, `else`, `while` 等）を識別子トークンとして緩和受理する字句緩和規則が適用される (MUST)。

```ebnf
WhenBlock           ::= "when" "(" "ppem" ")" "{" { WhenArm } "}" ;
WhenArm             ::= MatchRange "=>" PostfixExpr "." ( "ShiftX" | "ShiftY" | "Shift" ) 
                        "(" Expr ")" [ "," ] ;
MatchRange          ::= "in" IntLiteral ".." IntLiteral
                      | ( "<" | "<=" | ">" | ">=" | "==" ) IntLiteral ;

UnsafeBlock         ::= "unsafe" [ "(" UnsafeFlags ")" ] "{" { UnsafeMember } "}" ;
UnsafeFlags         ::= Ident { ( "," | "|" ) Ident } ;
UnsafeMember        ::= StabBlock | AsmBlock | ComputeMember ;

StabBlock           ::= "stab" "{" { StabProperty } "}" ;
StabProperty        ::= "interval" "=" FramesLiteral ";"
                      | "select" "=" ( "RandomSinglePoint" | "All" ) ";"
                      | "stepping" "=" ( "Discrete" | "Continuous" ) ";"
                      | "inject_bytecode_glitch" "=" BooleanLiteral ";"
                      | "displacement" "{" { DispProperty } "}" ;

DispProperty        ::= "default" "=" Expr ";"
                      | "exceptions" "=" "{" { ExceptionArm } "}" ";" ;
ExceptionArm        ::= Expr "=>" Expr [ "," ] ;

AsmBlock            ::= "asm" "{" { AsmToken } "}" ;
AsmToken            ::= Ident | IntLiteral | StringLiteral 
                      | "[" | "]" | "," | "-" | ";" | ":" | "." ;
```

### 4.5 式 (Expressions) と演算子の優先順位

#### 4.5.1 演算子の優先順位と結合性一覧表 (Operator Precedence Table)
式（`Expr`）のパースおよび評価は、以下の優先度（Level 1 が最高、Level 12 が最低）および結合規則に厳格に従う (MUST)。

| 優先度 | 演算子 | 結合性 | 説明 |
| :---: | :--- | :---: | :--- |
| **1 (最高)** | `.` (メンバー参照), `[]` (インデックス), `()` (関数呼出) | 左から右 | ポストフィックス式 |
| **2** | 単項 `+`, `-`, `!`, `~`, `cast<T>` | 右から左 | 単項演算・明示的型変換 |
| **3** | `*`, `/`, `%` | 左から右 | 乗算・除算・剰余 |
| **4** | `+`, `-` | 左から右 | 加算・減算 |
| **5** | `<<`, `>>` | 左から右 | ビットシフト |
| **6** | `<`, `<=`, `>`, `>=` | 左から右 | 大小関係比較（ゼロ多相性を含む） |
| **7** | `==`, `!=` | 左から右 | 等価性比較（ゼロ多相性を含む） |
| **8** | `&` | 左から右 | ビット単位論理積 (AND) |
| **9** | `^` | 左から右 | ビット単位排他的論理和 (XOR) |
| **10** | `\|` | 左から右 | ビット単位論理和 (OR) |
| **11** | `&&` | 左から右 | 短絡論理積 (Short-circuit AND) |
| **12 (最低)**| `\|\|` | 左から右 | 短絡論理和 (Short-circuit OR) |

※代入演算子（`=`, `+=`, `-=` 等）は文（`AssignStmt`）としてのみ機能し、式内部での連鎖代入は非認可である。

#### 4.5.2 形式構文定義 (EBNF)
二重構文木導出および無効式の構文通過を完全に防ぐため、`raw_pt` は組み込み関数識別子（`Ident`）として統一パースされ、輪郭参照は必ずインデックスを伴う `ContourExpr` として構文解析される (MUST)。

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
                      | SelectorAtom
                      | ContourExpr
                      | "ppem"
                      | Ident
                      | "(" Expr ")" ;

SelectorAtom        ::= "VerticalPair"
                      | "HorizontalBar"
                      | "Baseline"
                      | "CapHeight" ;

ContourExpr         ::= "Contour" "[" Expr "]" ;

Literal             ::= IntLiteral | FUnitsLiteral | FramesLiteral | PixelLiteral 
                      | StringLiteral | BooleanLiteral ;
BooleanLiteral      ::= "true" | "false" ;
```

---

## 5. 意味論と実行モデル (Semantics & Execution Model)

### 5.1 文（Statement）の意味規則とスタック清掃
1. **左辺値評価**: 代入式 `AssignExpr`（`LVal op= RVal`）において、左辺は可変変数（`var`）または `tape` インデックス式でなければならない (MUST)。違反時はエラー **`TH008: InvalidLValue`** または **`TH009: ReassignmentToVal`** を送出する。
2. **式文（`ExprStmt`）の制約とスタック整合性**:
   - `ExprStmt`（`PostfixExpr ";"`）として記述可能な式は、**末尾が関数呼び出し式（`CallExpr`）または副作用を持つ幾何ルール呼び出しであるものに限定される (MUST)**。副作用を伴わない単独の変数参照や定数計算式（例: `x;`, `1 + 2;`, `ppem;`）はコンパイルエラー **`TH027: InvalidExpressionStatement`** を送出する。
   - ユーザー定義関数が戻り値型を持つ場合、式文として呼び出された後はスタックトップに戻り値が残留する。コンパイラはスタックオーバーフローを防ぐため、直後に自動的に **`POP[]` 命令を合成してスタックを清掃しなければならない (MUST)**。
   - `ForUpdate` に関数呼出式が指定された場合も同様に、戻り値は直ちに `POP[]` される。

### 5.2 フォントバイナリ合成と OpenType 規格テーブル自動導出
コンパイラは、フォント全体の静的リソース解析およびコールグラフ解析を行い、OpenType 仕様に準拠したバイナリテーブル群を完全自動生成・出力しなければならない (MUST)。

$$\text{glyphStorage}_g = \text{locals}_g + \text{tapeLen}_g$$
$$\text{storage}_{\text{glyph}} = \max_{g \in \text{Glyphs}}(\text{glyphStorage}_g + \text{maxFuncStorage}_g)$$
$$\text{storage}_{\text{prep}} = \text{locals}_{\text{prep}} + \text{tapeLen}_{\text{prep}} + \text{maxFuncStorage}_{\text{prep}}$$
$$\text{maxStorage} = 1 + \text{locals}_{\text{prep}} + \text{globalTapeLen} + \max(\text{storage}_{\text{glyph}}, \ \text{maxFuncStorage}_{\text{prep}})$$
$$\text{maxStackElements} = \max(\text{MaxExprStackDepth}, 32)$$
$$\text{maxFunctionDefs} = \text{Count}(\text{FunctionDecl} \in \text{FpgmBlock})$$
$$\text{maxInstructionDefs} = 0$$
$$\text{maxTwilightPoints} = \max_{g \in \text{Glyphs}}(\text{TwilightPointsUsed}_g)$$
$$\text{maxZones} = \begin{cases} 2 & (\text{maxTwilightPoints} > 0) \\ 1 & (\text{maxTwilightPoints} == 0) \end{cases}$$
$$\text{maxSizeOfInstructions} = \max(\max_{g \in \text{Glyphs}}(\text{BytecodeLen}_g), \text{BytecodeLen}_{\text{prep}}, \text{BytecodeLen}_{\text{fpgm}})$$
$$\text{maxComponentElements} = \max(\max_{g \in \text{Glyphs}}(\text{Count}(\text{ComponentSpec} \in g)), 0)$$
$$\text{maxComponentDepth} = \max(\max_{g \in \text{Glyphs}}(\text{DAG\_Depth}(g)), 0)$$
$$\text{maxPoints} = \max(\max_{g \in \text{SimpleGlyphs}}(\text{PointCount}(g)), 0)$$
$$\text{maxContours} = \max(\max_{g \in \text{SimpleGlyphs}}(\text{ContourCount}(g)), 0)$$
$$\text{maxCompositePoints} = \max(\max_{g \in \text{CompositeGlyphs}}(\text{FlattenedPointCount}(g)), 0)$$
$$\text{maxCompositeContours} = \max(\max_{g \in \text{CompositeGlyphs}}(\text{FlattenedContourCount}(g)), 0)$$

※静的コールグラフ解析によりスタック深度が 256（安全上限）を超過すると判定された場合はコンパイルエラー **`TH102: StackDepthExceeded`** を送出する。複合グリフが存在しない場合、関連する複合フィールドはすべて `0` を出力する。

#### 5.2.1 CVT (Control Value Table) の格納形式と式中評価
- **格納形式**: `tokens { val X = ...; }` で定義された値は、フォント設計空間の整数（`funits`）として `cvt ` テーブルにバイナリ配置される。CVT の登録総数が 65,535 を超過した場合はコンパイルエラー **`TH105: CvtOverflow`** を送出する。TrueType ラスタライザがロード時にこれを現在の PPEM に応じた 26.6 固定小数点（`px`）へと自動スケーリングする。
- **式中での評価規則**:
  - `Tokens.val_ident`: 式中では実行時スケーリングされた **`px` 型** として評価され、CVT 読み出し命令 **`RCVT[]`** へと脱糖される。幾何ルール `ConstrainTo` に渡された場合は、CVT インデックス即値として `MIRP` 命令へバインドされる。宣言されていないトークンを参照した場合はコンパイルエラー **`TH005: UndefinedToken`** を送出する。
  - `Tokens.const_ident`: 式中では宣言された **`funits` 型** のまま評価され、即値 `PUSH` としてインライン展開される。`ConstrainTo` の引数として渡すことは禁止され、違反時はコンパイルエラー **`TH036: ConstTokenInCvtContext`** を送出する。
  - 安全スコープ外での CVT 動的書き換え（`WCVTP`）は禁止される。

#### 5.2.2 メトリクスと `hmtx` テーブルの物理配置および自動合成
- OpenType の `hmtx` テーブルは物理的に `advanceWidth` と `lsb` のみを格納する。
- **明示宣言時の検証**: `metrics` ブロックで `advance < lsb + rsb` となる値が指定された場合、描画領域の衝突として警告 **`TH201: MetricOverlap`** を送出する。また、宣言された `rsb` と輪郭データからの幾何学的計算値に差分が存在する場合は警告 **`TH202: InconsistentRsb`** を送出する。
- **省略時の自動合成フォールバック**: 特定のグリフについて `metrics` 宣言が省略された場合、外接矩形（$x_{\min}, x_{\max}$）に基づき以下の安全数式で自動計算して出力する (MUST)：
  $$\text{lsb} = x_{\min}$$
  $$\text{advanceWidth} = \max(x_{\max} - x_{\min} + \max(x_{\min}, 0), \ x_{\max} + \max(x_{\min}, 0))$$
  ※輪郭を持たない空白文字等の場合は、$\text{lsb} = 0$, $\text{advanceWidth} = 2048$ を出力する。

#### 5.2.3 `[Render(...)]` と `gasp` テーブル生成
`[Render(...)]` 属性で指定されたフラグ群は、OpenType の `gasp` テーブルへとマッピングされる。指定された各 `bool` 値に応じて、すべての PPEM 帯域に対して該当するフラグビット（`GASP_GRIDFIT`, `GASP_DOGRAY` 等）がエンコードされる。

#### 5.2.4 カーニングテーブルの合成と存在性検証
`kerning { ... }` ブロックで宣言された各ペアは、レガシー `kern` テーブルまたは OpenType `GPOS` テーブルへ出力される。
`pair("A", "B")` に指定されたいずれかのグリフ名が、フォント内のグリフ宣言（`GlyphDecl`）に存在しない場合、コンパイラはコンパイルエラー **`TH033: KerningGlyphNotFound`** を送出してビルドを中止しなければならない (MUST)。

#### 5.2.5 文字コード割当・`.notdef` 幾何確定保証および `cmap` 生成
OpenType 仕様（ISO/IEC 14496-22）の厳格な適合性を保証するため、コンパイラは以下の規則に従ってグリフ配置および `cmap` テーブル（Format 4 および Format 12）を合成しなければならない (MUST)：

1. **Glyph ID 0 (`.notdef`) の強制保証と決定的幾何規格**:
   フォントの先頭グリフ（Glyph ID 0）は、**必ず未定義文字を表す `.notdef` グリフでなければならない (MUST)**。
   ソースコード内で `glyph(".notdef")` が明示的に宣言されていない場合、コンパイラは以下の決定論的幾何仕様を持つ標準矩形アウトラインを Glyph ID 0 として自動合成・出力する (MUST)：
   - $\text{unitsPerEm} = 2048$ を基準としてスケーリングされる。
   - `advanceWidth = 1024`, `lsb = 100`, `rsb = 100`。
   - 形状: 2本の閉じた輪郭（Contours）からなる枠線矩形。外枠輪郭は $(100, 0)$ から $(924, 1400)$、内枠輪郭は外枠から線幅 $64\text{.funits}$（約 1px@20ppem 相当）内側にオフセットした $(164, 64)$ から $(860, 1336)$ の輪郭点を自動生成する。
   `.notdef` は `cmap` にマッピングしてはならない (MUST NOT)。
2. **コードポイント重複解決規則**:
   同一の Unicode コードポイントへ複数のグリフ宣言がマッピングを試みた場合、コンパイラは曖昧性を排除するため致命的エラー **`TH040: DuplicateUnicodeMapping`** を送出してビルドを中止しなければならない (MUST)。
3. **マッピング優先順位**:
   - **Unicode 文字列名**: グリフ名が単一の UTF-8 文字である場合（例: `glyph("あ")`）、該当コードポイントへバインドする。
   - **AGL マッピング**: グリフ名が Adobe Glyph List (AGL) に合致する場合（例: `"A"` $\to$ `U+0041`、`"acute"` $\to$ `U+00B4`）、対応する Unicode へバインドする。
   - **開発用グリフ**: 上記に該当しない識別名（例: `"base_stem"`）は `cmap` に登録せず、グリフインデックス参照専用として出力する。

#### 5.2.6 ヘッダバウンディングボックスの自動導出 (`head` / `OS/2`)
コンパイラは全グリフ（自動生成された `.notdef` を含む）の設計空間アウトラインを走査し、極小・極大座標（$x_{\min}, y_{\min}, x_{\max}, y_{\max}$）を自動計算して OpenType の `head` テーブル（`xMin`, `yMin`, `xMax`, `yMax`）および `OS/2` テーブルへ自動出力しなければならない (MUST)。

#### 5.2.7 グリフ名埋め込み (`post` テーブル)
デバッグ容易性および PostScript 互換性を保証するため、コンパイラは全グリフ名を OpenType **`post` テーブル Format 2.0** 形式でバイナリ出力しなければならない (MUST)。

### 5.3 決定論的コード生成パイプラインと直交軸スケジューリング
幾何形状の破綻、デルタ微調整の消滅、変位軸の混濁、および親頂点変位時の追従点置き去りを完全に防止するため、コンパイラはグリフ内の **すべての独立した輪郭（Contour）に対し、$X$ 軸および $Y$ 軸の双方で少なくとも 1 点以上の拘束点（Touched 点）が存在することを静的に検証しなければならない (MUST)**。いずれかの軸で拘束点が 0 個の輪郭を検出した場合、コンパイラは致命的エラー **`TH002: UnresolvedDoF`** を送出してコンパイルを中断する。
バイトコード生成は、以下の厳密な **7段階フェーズ順序** および軸直交サブパスに従ってスケジュールされる (MUST)。

1. **Phase 1 (Setup)**:
   射影・自由ベクトルの初期化（`SVTCA[0]`）。
2. **Phase 2 (Grid Alignment & Stem Snap)**:
   主基準点をピクセルグリッドに吸着（`MDAP[1]`）し、CVT トークンに基づき副エッジを拘束（`MIRP` / `MDRP`）。
   - サブパス 2a: $Y$ 軸吸着・拘束（`SVTCA[0]`）。
   - サブパス 2b: $X$ 軸吸着・拘束（`SVTCA[1]`）。
   すべてのグリッド丸め命令はこの段階で完了する。
3. **Phase 3 (Dynamic Compute Displacement)**:
   `compute` ブロック内で指定された動的ピクセル変位の実行。
   - サブパス 3a: $Y$ 軸変位 `ShiftY`（`SVTCA[0]`）。
   - サブパス 3b: $X$ 軸変位 `ShiftX`（`SVTCA[1]`）。
4. **Phase 4 (Delta Multiplexing)**:
   `when (ppem)` による解像度別サブピクセル微調整の注入（`DELTAP1..3` または昇格した `SHPIX`）。
   - サブパス 4a: $Y$ 軸デルタ（`SVTCA[0]`）。
   - サブパス 4b: $X$ 軸デルタ（`SVTCA[1]`）。
   グリッド丸め処理の後に適用されるため、微小オフグリッド変位（0.125px 刻み）が直近グリッドへ丸め直されて消滅することなく確実に保持される。
5. **Phase 5 (Dependent Shift & Interpolation)**:
   **追従伝播フェーズ**。Phase 2〜4 で変位が確定した親頂点（基準点）に追従する輪郭点をシフト（`SHP`）し、境界間の中間点を正確に補間配置（`IP`）する。
   - サブパス 5a: $Y$ 軸追従・補間（`SVTCA[0]` 下での `SHP` / `IP`）。
   - サブパス 5b: $X$ 軸追従・補間（`SVTCA[1]` 下での `SHP` / `IP`）。
   動的変位およびデルタ変位の両者に対し、子頂点が置き去りになることなく完全に追従する。
6. **Phase 6 (Terminal IUP)**:
   **未拘束点補間フェーズ**。拘束を受けなかった全頂点を輪郭の幾何連続性に従って滑らかに自動補間する `IUP[0]`（$Y$ 軸）および `IUP[1]`（$X$ 軸）を発行。
7. **Phase 7 (Unsafe Stab/Glitch)**:
   `unsafe` が指定されている場合、末尾に破壊命令ストリームを注入。

#### 5.3.1 `[PreserveNativeOutlines]` のセマンティクス
グリフ宣言に `[PreserveNativeOutlines]` 属性が付与された場合、コンパイラは以下のコード生成調整を実施する (MUST)：
- 幾何整列（Phase 2）における過剰なピクセル吸着を抑制する。
- スキャンコンバータに対して TrueType のドロップアウト制御命令 **`SCANCTRL`**（有効化フラグ）および **`SCANTYPE`** を自動合成して出力する。

### 5.4 `WhenArm` における変位軸推論・第一合致・過大変位の昇格
1. **軸自動推論**: `when (ppem)` 内で作用軸が省略された `.Shift(px)` が呼び出された場合、水平要素は $Y$ 軸変位（`SVTCA[0]`）、垂直要素は $X$ 軸変位（`SVTCA[1]`）へと自動マッピングされる。軸が曖昧な単一頂点は `.ShiftX()` または `.ShiftY()` を明示しなければならない。
2. **第一合致（First-Match）規則**: 複数の `WhenArm` が現在の PPEM に合致し得る場合、**ソースコード上で上から順に走査し、最初に合致した単一のアームのみが適用される (MUST)**。先行アームに完全に包含され絶対に実行されないデッドアームは警告 **`TH235: DeadWhenArm`** を発行する。
3. **レンジ評価の閉区間規格**:
   `when (ppem)` における `in A..B` は、**両端を含む整数閉区間 $[A, B]$（すなわち $A \le \text{PPEM} \le B$）として厳格に評価される (MUST)**。
4. **決定論的フォールスルー**: 現在の解像度がどのアームにもマッチしない場合、デルタ変位は一切発行されず、直ちに後続フェーズへフォールスルーする。
5. **過大変位の自動昇格（SHPIX Auto-Promotion）**:
   変位量 $|\Delta| \le 1.0\text{.px}$ かつ 1/8 ピクセル刻みの場合はネイティブの `DELTAP1..3` 命令へマッピングされる。変位量がこの物理限界を超える場合、または対象 PPEM がデフォルト delta_base の適用帯域（PPEM > 56）を超過する場合は警告 **`TH206: DeltaBandExceeded`** または **`TH237: DeltaValuePromotedToShpix`** を発行し、解像度条件判定（`MPPEM` $\to$ `IF`）＋ 通常ピクセル移動命令 **`SHPIX[]`** へと自動昇格してフォールバック展開する。

### 5.5 チューリング完全計算環境と仮想マシン実行モデル

#### 5.5.1 揮発（Ephemeral）vs 永続（Persistent）メモリプロトコル
TrueType VM の Storage Area（インデックス $0 \le k < N_{\text{storage}}$）は、以下の規約に従って決定論的に管理される (MUST)。

```text
[ スロット 0 ]                               : ホスト駆動時間レジスタ (STORAGE_HOST_TIME)
[ スロット 1 .. locals_prep ]                 : prep ブロックで宣言されたスカラー変数空間 (永続)
[ スロット locals_prep+1 .. Base_g-1 ]        : prep ブロックで宣言されたグローバル tape 空間 (永続・ゼロ初期化)
[ スロット Base_g .. Base_g+K_g-1 ]           : 各グリフ直下および compute 内のローカル var 変数空間 (エフェメラル)
[ スロット Base_g+K_g .. Base_g+K_g+N_g-1 ]   : 各グリフ内 tape<T, N> 空間 (エフェメラル・ゼロ初期化)
[ スロット FrameBase .. ]                     : 関数静的アクティベーションフレーム空間
```

ベースアドレスおよびフレームベースは、以下の数式によって一意に導出される：
$$\text{Base}_g = 1 + \text{locals}_{\text{prep}} + \text{globalTapeLen}$$
$$\text{FrameBase} = \text{Base}_g + \max_{g \in \text{Glyphs}}(\text{glyphStorage}_g)$$

- **エフェメラル境界**: グリフ内で宣言された変数および `tape` は、**当該グリフの描画実行開始時に初期化され、描画終了とともに破棄される揮発性フレーム** として扱われる。グリフ間で値を持ち越すことは禁止され、ラスタライザの描画順序依存バグ（Race Condition）は原理的に排除される。
- **決定論的ゼロ初期化**: すべての `tape` 空間は、アロケーション時に全要素が決定論的にゼロクリア（各型の `0` 値）される初期化バイトコードが自動出力される。
- **フレーム空間の静的隔離とスロット再利用**: コンパイラは静的コールグラフを解析し、呼び出しチェーンごとに重複しないユニークな Storage スロット（`FrameBase`）を割り当ててフレーム衝突を防止する (MUST)。なお、TrueType VM におけるグリフ描画実行は直列（シリアル実行）であるため、異なるグリフから呼び出される同一関数の `FrameBase` は安全に共有・再利用される。
- **グローバル永続境界**: `prep` ブロック内で宣言されたスカラー変数および `tape` は全グリフからレキシカルに参照可能である。
- **シャドーイングの全面禁止**: 同一グリフ内または同一関数内においては、ネストしたブロック（`if`, `while`, `for`）であっても、スコープ外ですでに宣言されている変数または `tape` と同名の識別子を再宣言（シャドーイング）することは**全面的に禁止される (MUST NOT)**。違反時はコンパイルエラー **`TH011: DuplicateIdentifier`** を送出する。

#### 5.5.2 ループ制御構文の展開仕様と `for` 局所スコープ保証
反復構文は、構造化 `IF/EIF` を使用せず、スタック整合フラットジャンプ命令列へと展開される。`break` および `continue` がループ外で使用された場合はコンパイルエラー **`TH013: BreakContinueOutsideLoop`** を送出する。

1. **`ForInit` の局所スコープ保証**:
   `for (init; cond; update)` において宣言された変数（`var` / `val`）の生存期間（Lifetime）および可視スコープは、**当該 `for` ループ内部（条件式・本体・更新式）に厳格に限定される (MUST)**。脱糖時は全体が独立したレキシカルブロック `{ init; while(cond) { Body; update; } }` としてカプセル化される。ループ終端（`Label_LoopEnd`）の通過とともに変数スロットは解放され、後続のコードで同名変数を再宣言することが合法的に認可される（シャドーイング違反 `TH011` とはならない）。
2. **`for` 展開モデル**:
   `continue` が実行された際に確実に `update` 式が処理されるよう、コンパイラは以下のラベル配置に従ってバイトコードを出力しなければならない (MUST)。なお、`ForUpdate` が省略された場合は、`Label_LoopContinue` からそのまま後方ジャンプ命令へフォールスルーする。

```text
    // 独立した局所スコープフレーム開始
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
    // 局所スコープフレーム終了
```

#### 5.5.3 ユーザー定義関数（`fpgm`）の呼出規約と制約
1. **前方参照の保証**: `fpgm` ブロック内のすべての関数宣言は宣言順序に依存せず、相互に参照可能である。
2. **再帰呼び出しの全面禁止**: 直接的・間接的な再帰呼び出しは自身の Storage スロットを破壊するため**全面的に禁止される (MUST NOT)**。コンパイル時に静的コールグラフのサイクルを検知した場合はコンパイルエラー **`TH019: RecursionDisallowed`** を送出する。
3. **パラメータおよび戻り値の型制約**:
   TrueType VM のスタック値受け渡し制約に基づき、関数のパラメータ型および戻り値型は、**スカラープリミティブ型（`int`, `bool`, `funits`, `px`, `frames`）に限定される (MUST)**。`tape` や `Selector` などの複合型・参照型を引数または戻り値として宣言することは禁止され、違反時はコンパイルエラー **`TH104: TypeMismatch`** を送出する。
4. **Function ID の割り当て**: 各関数には出現順に整数 ID（$0, 1, \dots$）が割り当てられる（最大 65,535、超過時はコンパイルエラー **`TH110: FunctionDefOverflow`**）。同名関数の重複宣言はコンパイルエラー **`TH018: DuplicateFunction`** を送出する。
5. **スタック呼出プロトコル**:
   - 引数を **逆順（右から左: $\text{Arg}_N \dots \text{Arg}_1$）** でプッシュ（個数不一致時はコンパイルエラー **`TH016: ArgumentCountMismatch`**）。
   - `PUSH FunctionID` $\to$ `CALL[]` を発行。
   - 関数本体先頭でスタックから引数を順次ポップし、静的フレームスロットへ格納。
6. **戻り値と脱出**: `return expr;` は評価結果をスタック最上位に積んで `ENDF[]` 直前へジャンプする（型不一致時はコンパイルエラー **`TH017: ReturnTypeMismatch`**、関数外での使用はコンパイルエラー **`TH015: ReturnOutsideFunction`**）。

#### 5.5.4 仮想マシン実行ライフサイクルとコンテキスト分離
1. **フォントロード時**: `fpgm` が 1 度だけ実行され、すべてのユーザー定義関数が VM に登録される。
2. **解像度・サイズ変更時**: ポイントサイズや PPEM が変更されるたびに、グリフ描画に先立ち `prep` が実行される。
   - **幾何操作の禁止**: `prep` および `fpgm` の純粋関数内ではグリフ輪郭データ（Zone 1）が存在しないため、**幾何セレクタ参照および頂点変位（`ShiftX`/`ShiftY`）の実行は全面的に禁止される (MUST NOT)**。違反時はコンパイルエラー **`TH022: GeometricOpInPrepDisallowed`** を送出する。
3. **グリフ描画時**: 各グリフの `glyf.program` が実行され、エフェメラルフレームの確保、幾何ルールの適用、動的計算、および IUP 補間が行われる。

#### 5.5.5 短絡論理演算（Short-Circuit Evaluation）のコード生成仕様
TrueType VM のネイティブ命令 `AND[]` / `OR[]` は非短絡評価であるため、コンパイラは論理演算子 `&&` および `||` を、スタック整合な構造化 `IF/ELSE/EIF` ブロックへと展開しなければならない (MUST)。

- **`A && B` の展開**:
```text
[A の評価式]
DUP[]
IF[]
    POP[]            // 残った A (1) を破棄
    [B の評価式]      // B の結果が積まれる
ELSE[]
    // A (0) がスタックトップにそのまま結果として残る
EIF[]
```
- **`A || B` の展開**:
```text
[A の評価式]
DUP[]
NOT[]
IF[]
    POP[]            // 残った A (0) を破棄
    [B の評価式]      // B の結果が積まれる
ELSE[]
    // A (1) がスタックトップにそのまま結果として残る
EIF[]
```

#### 5.5.6 複合グリフ（`compose`）の配置合成および幾何制約
4.2節に規定される `compose` 構文は、TrueType の `glyf` テーブルにおける **Composite Glyph（複合グリフ）レコード** へとコンパイルされる (MUST)。

1. **配置オフセットのエンコーディング**: 各コンポーネントグリフは、指定された $(X, Y)$ の `funits` オフセット寸法に基づき配置される。オフセットが省略された場合は $(0\text{.funits}, 0\text{.funits})$ としてエンコードされる。語長および解像度に応じて TrueType 仕様に準拠したフラグ（`ARG_1_AND_2_ARE_WORDS`, `ARGS_ARE_XY_VALUES`, `ROUND_XY_TO_GRID` 等）が自動合成される。
2. **存在性検証**: 指定された子グリフ名がフォント定義内に存在しない場合、コンパイラはエラー **`TH028: ComponentGlyphNotFound`** を送出する。
3. **有向非巡回グラフ（DAG）検証**: コンパイラは全グリフの合成依存関係を走査し、循環参照（閉路: Cycle）を検知した場合は直ちにコンパイルエラー **`TH026: CircularComposition`** を送出してビルドを中止する。
4. **直接幾何セレクタの禁止**: 複合グリフには親グリフ自身の直接輪郭（Contours）が存在しないため、`compose` を含むグリフ内において直接輪郭を要求する幾何セレクタ（`VerticalPair`, `HorizontalBar`, `Contour[i]`, `Baseline`, `CapHeight` 等）を呼び出すことは**全面的に禁止される (MUST NOT)**。違反時はコンパイルエラー **`TH032: GeometricSelectorsInCompositeDisallowed`** を送出する。

#### 5.5.7 動的ゼロ除算の安全防壁 (Safe Division Fallback)
Safe モードにおいて、コンパイラは動的除算および剰余演算（`/`, `%`）に対し、以下のスタック等価ガードコードを自動合成しなければならない (MUST)：
1. 除数 $B$ をスタック上で `DUP[]`。
2. `IF[]`（$B \ne 0$ の場合）: そのままエミュレーション演算コード列を実行。
3. `ELSE[]`（$B = 0$ の場合）: スタック上の被除数 $A$ および除数 $B$ を 2 回 `POP[]` して破棄し、直ちに `PUSH 0` を積む。
4. `EIF[]` により合流。
いかなる分岐パスを通ってもスタック深度が完全に一致することをコンパイラが静的保証する。※`unsafe` スコープ内ではこの安全ガードは省略され、ラスタライザの未定義動作に委ねられる。

#### 5.5.8 スカラー整数算術および非ネイティブ演算のエミュレーション
TrueType VM の物理命令セットに存在しないスカラー整数算術、32 ビット論理演算、剰余（`%`）、および固定小数点特性を持つ `MUL[]`/`DIV[]` に対し、コンパイラは以下の完全整合・再帰フリーエミュレーションを展開する (MUST)。詳細なスタックコード展開は 7.5 節のリファレンス実装規格に準拠する。

1. **スカラー整数乗算 (`int * int`)**:
   ネイティブ `MUL[]` は $(X \times Y) / 64$（端数切捨て）を計算する。
   積が 32 ビット符号付き整数の表現限界（$[-2^{31}, 2^{31}-1]$）に収まる有効な乗算において、$|A| > 33,554,431$（$2^{25}-1$）であるならば、他方のオペランドは数学的必然として必ず $|B| < 64$ を満たす（$|B| \ge 64$ の場合は積が $2^{31}$ 以上となりオーバーフロー）。
   したがって、大数分解による再帰乗算呼出しは不要であり、以下の直交分岐規則によって単一命令で確定展開される：
   - **$|A| \le 33,554,431$ の場合**:
     被乗数 $A$ を事前に 64 倍（$A \ll 6$）した上で $\operatorname{MUL}(A \times 64, \ B)$ を実行。
   - **$|A| > 33,554,431$ の場合**:
     オペランドを反転し、小さい側のオペランド $B$（必然的に $|B| < 64$）を 64 倍（$B \ll 6 < 4,096$）した上で $\operatorname{MUL}(A, \ B \times 64)$ を実行。
   これにより、大数中間値のオーバーフローおよび再帰依存を完全に根絶する。
2. **スカラー整数除算 (`int / int`)**:
   ネイティブ `DIV[]` は $(A \times 64) / B$ を計算するため、商が 26.6 固定小数点形式（64倍）となる。コンパイラは以下の通り循環定義を完全に排除した決定論的アルゴリズムを展開する：
   - 符号分離: $u = |A|, \ v = |B|, \ s = \operatorname{sgn}(A) \times \operatorname{sgn}(B)$。
   - **$u \le 33,554,431$（小数被除数）の場合**:
     $u \times 64 < 2^{31}$ であり `DIV[]` の中間積がオーバーフローしないため、$\operatorname{DIV}(u, v)$ を実行し、得られた結果に対して **6 ビット算術右シフト（$\gg 6$）** を適用する。床関数の性質 $\lfloor \lfloor 64u/v \rfloor / 64 \rfloor = \lfloor u/v \rfloor$ により、整数商 $\lfloor u/v \rfloor$ が厳密に得られる。
   - **$u > 33,554,431$（大数被除数）の場合**:
     中間オーバーフローを回避するため、`DIV[]` を使用せず、32 ステップの二進復帰シフト減算（Binary Long Division）ループを展開して直接商 $\lfloor u/v \rfloor$ を算出する。
   - 符号適用: $s < 0$ のときは結果を `NEG[]` し、商の小数部をゼロ方向へ切り捨てた $\operatorname{trunc}(A/B)$ を得る。
3. **算術ビットシフト (`<<`, `>>`)**:
   - `A << N`: $A \times 2^N$ の安全乗算コード列へ脱糖。
   - `A >> N`: 算術右シフト（Floor 除算 $\lfloor A / 2^N \rfloor$）として展開される。負数に対しては、ゼロ方向丸め除算ではなく下限方向への丸めを保証する補正コード列へと脱糖される。
4. **ビット単位論理演算 (`&`, `|`, `^`, `~`)**:
   TrueType VM にはスタック真偽値用の `AND[]` / `OR[]` / `NOT[]` のみが存在し、32 ビット整数ビット演算命令が存在しない。コンパイラはこれらを 32 ビットの各ビットプレーンに対する論理抽出＋合成コード、または以下の数理関係式に基づいた算術等価コードへと展開する：
   $$A \oplus B = (A + B) - 2 \times (A \ \& \ B)$$
   $$A \mid B = (A + B) - (A \ \& \ B)$$
   $$\sim A = -1 - A$$
5. **剰余 (`A % B`)**:
   商のゼロ方向切り捨て（3.4.1節）に基づき、$A - \operatorname{int\_div}(A, B) \times B$ を計算するインライン命令列へと脱糖される。

### 5.6 unsafe 機構と破壊エンジンの意味論

#### 5.6.1 UnsafeFlags の完全検証
指定可能なフラグは `IgnoreDof`, `RawPoints`, `AllowStackGlitch`, `AllowCorruptor` の 4 種に限定され、未知のフラグが渡された場合はコンパイルエラー **`TH012: UnknownUnsafeFlag`** を送出する。

#### 5.6.2 Stab (Corruptor) エンジンの決定論的数理仕様
1. **ホスト時間レジスタと擬似時間フォールバック**:
   時間 $t$ は Storage Area スロット 0（`STORAGE_HOST_TIME`）から取得される。標準ラスタライザ環境でスロット 0 が供給されない場合、コンパイラは `prep` 内で現在の解像度（`PPEM`）から擬似的な時間シードを生成するフォールバックコードを出力する。
2. **32-bit Lehmer RNG (Park-Miller LCG, Schrage 法)**:
   すべての環境でオーバーフローおよびゼロ除算なく同一の破壊パターンを再現するため、以下の厳密な数理モデルを展開する (MUST)。
   $\text{GlyphID} \le 65535$ に対し、乗数定数として素数 $K = 32749$ を採用することで、積 $H_{\text{glyph}} = \text{GlyphID} \times 32749 \le 2,146,205,715$（$= 65535 \times 32749$）は常に 32 ビット符号付き整数の正数範囲（$2^{31}-1 = 2,147,483,647$）内に収まり、中間オーバーフローは発生しない。
   法 $m = 2147483647$（メルセンヌ素数 $2^{31}-1$）において、乱数生成器が死滅（0 縮退）またはオーバーフローを起こさないよう、シード $X_0$ は剰余演算により **必ず $[1, 2147483646]$ の開区間へ正規化** される：
   $$X_{n+1} = (16807 \times X_n) \pmod{2147483647}$$
   $$H = (\text{STORAGE\_HOST\_TIME} \oplus (\text{GlyphID} \times 32749)) \ \& \ \text{0x7FFFFFFF}$$
   $$X_0 = (H \pmod{2147483646}) + 1$$
   輪郭点が存在する場合、$\text{target\_point} = X_{n+1} \pmod{\text{TotalGlyphPoints}}$（輪郭点 0 のグリフではスキップ）。
3. **`stepping = Continuous` の線形補間（Lerp）数理**:
   フレーム位相 $\alpha = \frac{t \pmod k}{k}$（$0.0 \le \alpha < 1.0$）に対し、適用変位ベクトル $\vec{D}(t)$ は現在のステップ $s$ の変位 $\vec{D}_s$ と次ステップ $s+1$ の変位 $\vec{D}_{s+1}$ から 26.6 固定小数点補間により決定論的に算出される：
   $$\vec{D}(t) = (1 - \alpha)\vec{D}_s + \alpha \vec{D}_{s+1}$$
4. **グリッチバイトコード注入順序**:
   `inject_bytecode_glitch = true` による命令列は、**Phase 7（IUP 補間完了直後）**の末尾命令列として決定論的に挿入される。

---

## 6. 組み込み機能と標準環境 (Built-in Features & Runtime)

### 6.1 組み込みトポロジーセレクタ (Built-in Selectors)
- `VerticalPair.Leftmost`: $X$ 座標最小の垂直ステムペア。
- `VerticalPair.Rightmost`: $X$ 座標最大の垂直ステムペア。
- `HorizontalBar.Middle`: グリフ垂直中央帯（15%〜85%）の水平バー。適合要素がない場合は **`TH004: UndefinedSelector`** を送出。
- `Baseline`: $Y=0$ 近傍の水平アライメント頂点群。
- `CapHeight`: 大文字上端近傍のアライメント頂点群。
- `Contour[i].Extremes.(Top|Bottom|Left|Right)`: 輪郭 $i$ における On-curve 優先の極値点。輪郭インデックス $i$ が存在しない場合はコンパイルエラー **`TH108: ContourIndexOutOfBounds`** を送出する。

### 6.2 組み込み環境変数 (Built-in Identifiers)
- **`ppem`**: 現在のレンダリング解像度（整数ピクセル値）。式中では読み取り専用の `int` 型スカラーとして評価され、TrueType VM 命令 **`MPPEM[]`** へと決定論的に脱糖される。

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
TokenBinding        ::= ( "val" | "const" ) Ident "=" Expr ";" ;

MetricsDecl         ::= "metrics" "(" StringLiteral ")" "{" { MetricProperty } "}" ;
MetricProperty      ::= ( "advance" | "lsb" | "rsb" ) "=" Expr ";" ;

KerningDecl         ::= "kerning" "{" { KerningPair } "}" ;
KerningPair         ::= "pair" "(" StringLiteral "," StringLiteral ")" "=>" Expr ";" ;

RenderAttribute     ::= "[" "Render" "(" AttributeList ")" "]" ;
AttributeList       ::= AttributeArg { "," AttributeArg } ;
AttributeArg        ::= Ident "=" BooleanLiteral ;

PrepBlock           ::= "prep" "{" { ComputeMember } "}" ;
FpgmBlock           ::= "fpgm" "{" { FunctionDecl } "}" ;
FunctionDecl        ::= "fn" Ident "(" [ ParamList ] ")" [ "->" TypeName ] Block ;
ParamList           ::= Param { "," Param } ;
Param               ::= Ident ":" TypeName ;

GlyphDecl           ::= [ "[" "PreserveNativeOutlines" "]" ] 
                        [ "unsafe" [ "(" UnsafeFlags ")" ] ]
                        "glyph" "(" StringLiteral ")" "{" { GlyphMember } "}" ;

GlyphMember         ::= VariableDecl
                      | CompositionStmt
                      | ExprStmt
                      | ComputeBlock
                      | WhenBlock
                      | UnsafeBlock ;

CompositionStmt     ::= "compose" "(" ComponentSpec { "," ComponentSpec } ")" ";" ;
ComponentSpec       ::= StringLiteral [ "@" "(" Expr "," Expr ")" ] ;

ComputeBlock        ::= "compute" "{" { ComputeMember } "}" ;
ComputeMember       ::= TapeDecl | VariableDecl | ComputeStmt ;

TapeDecl            ::= "tape" "<" TypeName "," IntLiteral ">" Ident ";" ;
TypeName            ::= "int" | "bool" | "funits" | "px" | "frames" | Ident ;

VariableDecl        ::= VariableDeclNoSemi ";" ;
VariableDeclNoSemi  ::= ( "var" | "val" ) Ident [ ":" TypeName ] "=" Expr ;

ComputeStmt         ::= AssignStmt 
                      | ExprStmt 
                      | IfStmt 
                      | WhileStmt 
                      | ForStmt 
                      | BreakStmt 
                      | ContinueStmt 
                      | ReturnStmt 
                      | UnsafeBlock ;

AssignExpr          ::= PostfixExpr ( "=" | "+=" | "-=" | "*=" | "/=" | "%=" 
                                    | "&=" | "|=" | "^=" | "<<=" | ">>=" ) Expr ;
AssignStmt          ::= AssignExpr ";" ;
ExprStmt            ::= PostfixExpr ";" ;

IfStmt              ::= "if" "(" Expr ")" Block [ "else" ( IfStmt | Block ) ] ;
WhileStmt           ::= "while" "(" Expr ")" Block ;
ForStmt             ::= "for" "(" [ ForInit ] ";" [ Expr ] ";" [ ForUpdate ] ")" Block ;
ForInit             ::= VariableDeclNoSemi | AssignExpr ;
ForUpdate           ::= AssignExpr | PostfixExpr ;

BreakStmt           ::= "break" ";" ;
ContinueStmt        ::= "continue" ";" ;
ReturnStmt          ::= "return" [ Expr ] ";" ;

Block               ::= "{" { ComputeMember } "}" ;

WhenBlock           ::= "when" "(" "ppem" ")" "{" { WhenArm } "}" ;
WhenArm             ::= MatchRange "=>" PostfixExpr "." ( "ShiftX" | "ShiftY" | "Shift" ) 
                        "(" Expr ")" [ "," ] ;
MatchRange          ::= "in" IntLiteral ".." IntLiteral
                      | ( "<" | "<=" | ">" | ">=" | "==" ) IntLiteral ;

UnsafeBlock         ::= "unsafe" [ "(" UnsafeFlags ")" ] "{" { UnsafeMember } "}" ;
UnsafeFlags         ::= Ident { ( "," | "|" ) Ident } ;
UnsafeMember        ::= StabBlock | AsmBlock | ComputeMember ;

StabBlock           ::= "stab" "{" { StabProperty } "}" ;
StabProperty        ::= "interval" "=" FramesLiteral ";"
                      | "select" "=" ( "RandomSinglePoint" | "All" ) ";"
                      | "stepping" "=" ( "Discrete" | "Continuous" ) ";"
                      | "inject_bytecode_glitch" "=" BooleanLiteral ";"
                      | "displacement" "{" { DispProperty } "}" ;

DispProperty        ::= "default" "=" Expr ";"
                      | "exceptions" "=" "{" { ExceptionArm } "}" ";" ;
ExceptionArm        ::= Expr "=>" Expr [ "," ] ;

AsmBlock            ::= "asm" "{" { AsmToken } "}" ;
AsmToken            ::= Ident | IntLiteral | StringLiteral 
                      | "[" | "]" | "," | "-" | ";" | ":" | "." ;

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
                      | SelectorAtom
                      | ContourExpr
                      | "ppem"
                      | Ident
                      | "(" Expr ")" ;

SelectorAtom        ::= "VerticalPair"
                      | "HorizontalBar"
                      | "Baseline"
                      | "CapHeight" ;

ContourExpr         ::= "Contour" "[" Expr "]" ;

Literal             ::= IntLiteral | FUnitsLiteral | FramesLiteral | PixelLiteral 
                      | StringLiteral | BooleanLiteral ;
BooleanLiteral      ::= "true" | "false" ;
```

### 7.2 診断コード規約 (Diagnostic Code Registry)

#### 7.2.1 構文・意味解析エラー (`TH001`〜`TH099`: Fatal)
| コード | 名称 | 説明 |
| :--- | :--- | :--- |
| **`TH001`** | SyntaxError | 構文のパース失敗、不正トークン |
| **`TH002`** | UnresolvedDoF | 幾何軸上に拘束アンカーが存在せず位置が一意に決定不能 |
| **`TH004`** | UndefinedSelector | 指定されたトポロジー要素がグリフ内に存在しない |
| **`TH005`** | UndefinedToken | デザイントークン名前空間内に存在しない識別子 |
| **`TH007`** | UnsafeRawPointsRequired | `raw_pt` の使用に `unsafe(RawPoints)` が未指定 |
| **`TH008`** | InvalidLValue | 代入式の左辺に代入不可能な式を指定 |
| **`TH009`** | ReassignmentToVal | `val` で宣言された不変変数への再代入 |
| **`TH010`** | UndefinedVariable | スコープ内に存在しない変数識別子の参照 |
| **`TH011`** | DuplicateIdentifier | 同一スコープ内での重複宣言・シャドーイング違反 |
| **`TH012`** | UnknownUnsafeFlag | `unsafe(...)` に無効なフラグ識別子が指定された |
| **`TH013`** | BreakContinueOutsideLoop | `break` または `continue` がループ外で使用された |
| **`TH014`** | InapplicableSelectorMethod | セレクタ型に不適合な幾何操作メソッドの呼び出し |
| **`TH015`** | ReturnOutsideFunction | `return` 文が `fn` ブロック外で使用された |
| **`TH016`** | ArgumentCountMismatch | 関数呼び出し時の引数の個数がシグネチャと一致しない |
| **`TH017`** | ReturnTypeMismatch | 関数の `return` 式の型が戻り値型と一致しない |
| **`TH018`** | DuplicateFunction | `fpgm` 内で同名の関数が重複して宣言された |
| **`TH019`** | RecursionDisallowed | 関数が直接的または間接的に再帰呼び出しを行っている |
| **`TH020`** | MissingReturn | 戻り値型を持つ関数で全制御パスが return で終端していない |
| **`TH021`** | InvalidReturnValue | void 関数での値返却、または非 void 関数での式なし return |
| **`TH022`** | GeometricOpInPrepDisallowed | `prep` ブロックまたは `fpgm` 内での幾何セレクタ参照・頂点変位の実行 |
| **`TH023`** | RelationalTypeMismatch | 異なる単位型同士の比較演算、または比較不能な型同士の比較 |
| **`TH024`** | UnaryTypeMismatch | 型に対して無効な単項演算子の適用 |
| **`TH025`** | IndexOutOfBounds | コンパイル時定数インデックスが `tape<T, N>` の範囲 $[0, N-1]$ を逸脱 |
| **`TH026`** | CircularComposition | `compose(...)` によるグリフ合成の循環参照（閉路）を検出 |
| **`TH027`** | InvalidExpressionStatement | 呼び出しを伴わない副作用のない式（単独変数や定数式等）を文として記述 |
| **`TH028`** | ComponentGlyphNotFound | `compose(...)` で指定されたコンポーネントグリフ名がフォント内に存在しない |
| **`TH029`** | InvalidFloatLiteral | 単位サフィックス（`.px`）を伴わない独立した浮動小数点リテラルの使用 |
| **`TH030`** | InvalidAttributeArg | `Render` 属性に未知のパラメータ名または不正な型の値を指定 |
| **`TH031`** | InvalidTapeLength | `tape<T, N>` の長さ $N$ に 0 以下または 65,534 超の整数を指定 |
| **`TH032`** | GeometricSelectorsInCompositeDisallowed | 複合グリフ（`compose`）内で直接輪郭セレクタを使用 |
| **`TH033`** | KerningGlyphNotFound | `kerning` ペアに指定されたグリフ名がフォント定義内に存在しない |
| **`TH034`** | UnterminatedComment | 複数行コメント `/*` が閉じられないままファイル終端（EOF）に到達 |
| **`TH036`** | ConstTokenInCvtContext | `const` 宣言されたトークンを CVT を要求する幾何ルールに指定 |
| **`TH038`** | InvalidZeroComparison | 非ゼロのスカラー整数と単位型との不当な比較演算 |
| **`TH039`** | DuplicateRenderAttribute | トップレベルにおいて `[Render(...)]` 属性が複数回宣言された |
| **`TH040`** | DuplicateUnicodeMapping | 同一 Unicode コードポイントへの重複したグリフマッピングを検出 |

#### 7.2.2 VM リソース・型エラー (`TH100`〜`TH199`: Fatal)
| コード | 名称 | 説明 |
| :--- | :--- | :--- |
| **`TH101`** | StorageOverflow | TrueType Storage Area の最大容量（65535）超過 |
| **`TH102`** | StackDepthExceeded | 式評価またはループによる VM 実行時スタック深度超過 |
| **`TH103`** | InvalidTapeElementType | `tape` の要素型にサポート外の型を指定 |
| **`TH104`** | TypeMismatch | 代入・引数渡し・演算子における型・次元の不一致 |
| **`TH105`** | CvtOverflow | デザイントークンの登録数が TrueType の最大 CVT 制限を超過 |
| **`TH106`** | DivisionByZero | 定数畳み込み時のゼロ除算 |
| **`TH107`** | BooleanConditionRequired | `if` または `while` の条件式が `bool` 型ではない |
| **`TH108`** | ContourIndexOutOfBounds | `Contour[i]` のインデックス $i$ がグリフ輪郭数を超過 |
| **`TH109`** | TwilightPointOverflow | トワイライトゾーン（Zone 0）の同時確保上限を超過 |
| **`TH110`** | FunctionDefOverflow | 定義された関数数が TrueType の最大制限（65535）を超過 |

#### 7.2.3 タイポグラフィ・バイナリ警告 (`TH200`〜`TH299`: Warning)
| コード | 名称 | 説明 |
| :--- | :--- | :--- |
| **`TH201`** | MetricOverlap | `advance` が `lsb + rsb` を下回り形状が重なり合う |
| **`TH202`** | InconsistentRsb | 宣言された `rsb` と輪郭データから計算された幾何学的 RSB が不一致 |
| **`TH203`** | OverConstrained | 同一頂点に対する競合する複数の整列ルール（旧 `TH003`） |
| **`TH206`** | DeltaBandExceeded | デフォルト delta_base (9) の適用帯域（PPEM > 56）を超過（旧 `TH006`） |
| **`TH235`** | DeadWhenArm | 先行するアームに完全に包含され絶対に実行されない `when (ppem)` アーム（旧 `TH035`） |
| **`TH237`** | DeltaValuePromotedToShpix | `DELTAP` の物理限界を超える変位が指定され `SHPIX` へ自動昇格（旧 `TH037`） |

### 7.3 未定義動作・実装依存の動作 (Undefined & Implementation-Defined Behavior)
1. **スタックアンダーフロー**: `unsafe(AllowStackGlitch) { asm { ... } }` 内で不正なスタック操作を行った場合の挙動は、対象プラットフォームの TrueType ラスタライザ（FreeType, DirectWrite, CoreText 等）の例外処理実装に依存する。
2. **チューリング計算の停止性**: `compute` ブロック内のループが停止しない場合、フォントラスタライザの命令実行制限（タイムアウトや最大命令実行ステップ数）に依存する。
3. **グリフ間エフェメラルメモリの持ち越し**: グリフ内で宣言された `tape` の内容を別グリフから読み取る試みを行った場合のメモリ値は未定義（ゼロクリアにより保証外データは遮断）。
4. **Unsafe スコープでのゼロ除算**: `unsafe` ブロック内において動的ゼロ除算が発生した場合、ラスタライザのハードウェア例外処理に依存する。
5. **Unsafe 内での物理頂点数超過アクセス**: `unsafe(RawPoints)` 内において、グリフの物理頂点数を超えるインデックスを `raw_pt` に指定した場合の挙動は、対象プラットフォームのラスタライザの境界外メモリ保護実装に依存する。
6. **インライン Asm での未定義命令実行**: `unsafe { asm { ... } }` 内で TrueType 命令セットに存在しない未定義オペコード値を直接記述して実行した場合の挙動は、ラスタライザの例外ハンドラに依存する。

### 7.4 変更履歴 (Changelog)
- **1.0.0**: 初期設計ドラフト。
- **4.0.0**: トポロジーセレクタ、DoF 静的解析、Corruptor 仕様の導入。
- **5.0.0**: メトリクス、カーニング、コンポジション構文の追加。
- **6.0.0-draft**: Storage Area を用いたメモリテープ（`tape`）およびチューリング完全計算ブロック（`compute`）の統合。
- **6.3.0-draft**: 命令スタック順序・符号付きジャンプ（`PUSHW`）の厳密化、字句最長一致の安定化。
- **7.0.0-rc1**: Short/Long ジャンプ自動昇格、複合グリフ合成規則、予約語クリーンアップ。
- **7.0.0-rc4**: 関数呼び出し式（`CallExpr`）、`return` 文、スタック呼出規約、3 段階実行ライフサイクルの制定。
- **7.0.0-rc7**: 単独関数呼出文（`CallStmt`）、短絡論理演算、`for` 脱糖修正、複合グリフ DAG 検証、`tape` 静的境界検査。
- **7.0.0-rc10**: `[PreserveNativeOutlines]`、`[Render]` 引数規格化、シャドーイング禁止、`tape.length`。
- **7.0.0-rc12**: `cmap`/`maxp`/`head`/`post` 完全導出数式、線形補間数理モデル、`when` 第一合致規則。
- **7.0.0-rc13**: 構文直交化（`ExprStmt`）、`tape` 型解禁、ゼロ多相性、VM 命令エミュレーション、パイプライン順是正。
- **7.0.0-rc14**: `ForInit` 局所スコープ保証、`tape` インデックス厳格化、ゼロ方向丸め明文化、演算子優先順位表整備。
- **7.0.0-rc15**: スカラー乗除算の数学的再構築、Park-Miller シード開区間化、ヨーダ記法サポート、診断コード改番。
- **7.0.0-rc16**: 7段階パイプライン再編、大数乗除算エミュレーション、EBNF衝突解消、`.notdef` 幾何規格策定。
- **7.0.0-rc17**: `ppem` 式中評価、死滅規則完全除去、閉区間 `when` 規格、ゼロ代入禁止厳格化。
- **7.0.0-rc18**: `raw_pt` 構文二重導出解消、`ContourExpr` 独立化、Asm 記号緩和、パイプライン軸直交スケジューリング、DoF 輪郭検証、全 52 診断コード本文バインド。
- **7.0.0-rc19**:
  - スカラー整数乗算エミュレーションの大数分解再帰依存を完全排除（$|A| > 33,554,431 \implies |B| < 64$ の数学的必然性に基づく $O(1)$ 直接展開）（5.5.8, 7.5.1節）。
  - スカラー整数除算エミュレーションの循環定義および桁狂いバグを排除し、床関数恒等式に基づく 6 ビット算術右シフト（$\gg 6$）および大数二進除算ループへ完全刷新（5.5.8, 7.5.2節）。
  - 破壊エンジン（Stab）における Lehmer RNG シード計算の乗算上限値を厳密値 $2,146,205,715$（$= 65535 \times 32749$）へ訂正（5.6.2, 7.5.3節）。
  - 「7.5 仮想マシン算術エミュレーション標準リファレンス (Arithmetic Emulation Reference Implementation)」を新規制定。

---

### 7.5 仮想マシン算術エミュレーション標準リファレンス (Arithmetic Emulation Reference Implementation)

本節は、TrueType 仮想マシンの物理的制約下において、コンパイラが 5.5.8 節および 5.6.2 節に規定される算術命令を合成する際の**規範的リファレンスアルゴリズム（Normative Reference Implementations）**を定義する。コンパイラの実装はいかなる場合も本節に定義される数学的動作と完全に一致しなければならない (MUST)。

#### 7.5.1 スカラー整数乗算 (`int * int`) の完全決定論的コード合成
TrueType VM 命令 `MUL[]`（オペコード `0x63`）はスタックから 2 値をポップし、積を 64 で割った商をプッシュする（内部 64 ビット精度）。
スカラー整数積 $A \times B$ が 32 ビット符号付き整数範囲（$[-2^{31}, 2^{31}-1]$）に収まる有効な演算において、コンパイラは以下の条件分岐命令列を出力する：

```text
// 入力: スタックトップ = B, スタックセカンド = A
// 出力: スタックトップ = A * B (32-bit int)

if (|A| <= 33554431) {
    // A を 64 倍しても 32 ビットオーバーフローしない
    A_scaled = A << 6;  // A * 64
    PUSH B
    PUSH A_scaled
    MUL[]               // (A * 64 * B) / 64 = A * B
} else {
    // |A| > 33,554,431 の場合、積が 32 ビットに収まるならば必然的に |B| < 64
    // したがって B を 64 倍しても |B * 64| < 4096 であり絶対にオーバーフローしない
    B_scaled = B << 6;  // B * 64
    PUSH B_scaled
    PUSH A
    MUL[]               // (A * B * 64) / 64 = A * B
}
```

#### 7.5.2 スカラー整数除算 (`int / int`) の完全決定論的コード合成
TrueType VM 命令 `DIV[]`（オペコード `0x61`）はスタックから $d_2$（除数）, $d_1$（被除数）をポップし、$(d_1 \times 64) / d_2$ を計算する。
動的ゼロ除算ガード（5.5.7節）を通過後、コンパイラは以下の通りスケール除去命令を展開する：

1. **符号分離**:
   被除数 $A$ および除数 $B$ の絶対値 $u = |A|, \ v = |B|$ を取り、結果の符号 $s = \operatorname{sgn}(A) \times \operatorname{sgn}(B)$ を保持する。
2. **小数被除数 ($u \le 33,554,431$)**:
   $u \times 64 < 2^{31}$ であり `DIV[]` の中間積がオーバーフローしないため、以下を実行：
   ```text
   PUSH v
   PUSH u
   DIV[]                // Q_fixed = (u * 64) / v
   PUSH 6
   SHR[]                // Q = Q_fixed >> 6 (算術右シフト)
   ```
   ※床関数の恒等式 $\lfloor \lfloor 64u/v \rfloor / 64 \rfloor = \lfloor u/v \rfloor$ により、整数除算命令を再帰的に呼び出すことなく、単一のビットシフト命令列により数学的に厳密な商が得られる。
3. **大数被除数 ($u > 33,554,431$)**:
   中間積の 32 ビットオーバーフローを防止するため、32 ステップの二進復帰シフト減算（Binary Long Division）を展開する：
   ```text
   var Q = 0;
   var R = 0;
   for (var i = 31; i >= 0; i -= 1) {
       R = (R << 1) | ((u >> i) & 1);
       if (R >= v) {
           R -= v;
           Q |= (1 << i);
       }
   }
   // スタックトップに Q を配置
   ```
4. **符号復帰**:
   保持された符号 $s$ に基づき、負数（$s < 0$）の場合は `NEG[]` 命令を発行する。これにより、ゼロ方向丸め商 $\operatorname{trunc}(A/B)$ が完全保証される。

#### 7.5.3 破壊エンジン（Stab）の決定論的シード計算の検証値
5.6.2 節におけるハッシュシード生成式：
$$H_{\text{glyph}} = \text{GlyphID} \times 32749$$
フォント規格上の最大グリフ数（$\text{GlyphID}_{\max} = 65,535$）における極値計算：
$$65535 \times 32749 = 2{,}146{,}205{,}715 < 2{,}147{,}483{,}647 \ (2^{31}-1)$$
積 $H_{\text{glyph}}$ は 32 ビット符号付き整数の表現限界を常に $1,277,932$ 下回るため、符号反転およびエミュレーションオーバーフローを起こさないことが数学的に静的保証される。
