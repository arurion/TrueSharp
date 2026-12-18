# TrueSharp (True#) 言語仕様書 (Language Specification)

- **バージョン**: 7.0.0-rc32
- **作成日 / 最終更新日**: 2026-10-03
- **ステータス**: Release Candidate 32

---

## 1. 概要と表記規則 (Introduction & Conventions)

### 1.1 目的と設計思想 (Goals & Design Principles)
**TrueSharp (True#)** は、TrueType 仮想マシン (VM) をターゲットとする高水準・静的型安全・マルチパラダイムコンパイラ言語である。
フォント設計空間における幾何トポロジー制御と、TrueType VM が内在的に備える汎用計算アーキテクチャを統合し、タイポグラフィの幾何構造化および実行時バイトコード生成を直交的かつ決定論的に記述することを目的とする。

本言語のコア設計原則は以下の通りである：

1. **Safe by Default, Unsafe by Escape-Hatch**:
   単純グリフの各輪郭における自由度（DoF、未束縛時はコンパイルエラー）、制御フローの完全性、配列境界、ゼロ除算耐性、複合グリフの非巡回性（DAG）、および幾何セレクタの適用妥当性をコンパイル時に静的検証し、幾何学的崩壊や VM クラッシュを未然に防止する。低級スタック操作や生インデックス操作（`raw_pt`）、意図的グリッチ注入は `unsafe` スコープ内に隔離する。
2. **Deterministic Turing-Complete Runtime**:
   TrueType の Storage Area、制御フロー命令（`RS`, `WS`, `JROF`, `JMPR` 等）、およびサブルーチン呼出機構（`FDEF`, `ENDF`, `CALL`）を第一級の言語機能として抽象化し、VM 上で任意の反復計算や関数構造を安全かつ予測可能に記述可能とする。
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
空白文字（スペース `U+0020`、水平タブ `U+0009`）および改行文字（`LF` `U+000A`、`CRLF` `U+000D` `U+000A`）はトークンの区切りとしてのみ機能し、構文的意味を持たない。文の終端はセミコロン `;` によって明示される。字句解析または構文解析において文法規則に適合しない不正なトークンや構文構造を検出した場合、コンパイラは致命的エラー **`TH001: SyntaxError`** を送出して処理を中止しなければならない (MUST)。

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
continue        frames          lsb             stepping        metrics
```

#### 2.5.2 組み込み属性・セレクタおよび組み込み関数 (Built-in Identifiers)
以下の PascalCase および一部の小文字識別子は言語の標準環境によって予約・保護される。
- **属性**: `Render`, `PreserveNativeOutlines`
- **幾何型名**: `Selector`, `PointRef`, `EdgeRef`, `StemPair`, `TokenRef`
- **トポロジー・セレクタ基底**: `VerticalPair`, `HorizontalBar`, `Contour`, `Baseline`, `CapHeight`
- **幾何プロパティ・修飾子**: `Width`, `Height`, `Extremes`, `Leftmost`, `Rightmost`, `Middle`, `Outer`, `Inner`, `Top`, `Bottom`, `Left`, `Right`
- **幾何操作メソッド**: `AlignToGrid`, `ConstrainTo`, `InterpolateBetween`, `Shift`, `ShiftX`, `ShiftY`
- **破壊・制御列挙子**: `RandomSinglePoint`, `All`, `Discrete`, `Continuous`
- **Unsafe フラグ**: `IgnoreDof`, `RawPoints`, `AllowStackGlitch`, `AllowCorruptor`
- **組み込み関数**: `raw_pt(point_index: int) -> PointRef`（低級物理頂点参照関数。呼び出しには `unsafe(RawPoints)` が必須）
- **名前空間**: `Tokens`

### 2.6 リテラル (Literals)

#### 2.6.1 数値および単位付きリテラル (Dimensioned Literals)
字句解析における最長一致（Maximal Munch）による減算演算子との競合を避けるため、数値リテラル自体は符号を含まない。負数は構文解析フェーズにおいて単項演算子 `-` としてパースされ、定数畳み込み（Constant Folding）される。16 進数表記による寸法指定（例: `0x80.funits`）は合法であり、コンパイル時に 10 進整数へと定数畳み込みされる。

TrueType VM のハードウェア制約に基づき、独立したスカラー浮動小数点リテラルは存在しない。小数は 26.6 固定小数点を表す `PixelLiteral` の数値部としてのみ許容される。単位を伴わない単独の浮動小数点記述はコンパイルエラー **`TH029: InvalidFloatLiteral`** を送出する。リテラルのパースに失敗した場合は、2.2 節の規定に基づきコンパイルエラー **`TH001: SyntaxError`** を送出する。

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
16 進エスケープ `\u{X...}` に指定された数値が有効な Unicode スカラー値の範囲（$0 \sim \text{0x10FFFF}$、かつサロゲート領域 $\text{0xD800} \sim \text{0xDFFF}$ を除く）を逸脱している場合、コンパイラは字句解析フェーズにおいて致命的エラー **`TH001: SyntaxError`** を送出してコンパイルを中断しなければならない (MUST)。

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
- **`PointRef`**: 単一の代表頂点参照（`Contour[i].Extremes.Top`, `raw_pt(int)`）。中間仮想アンカー等の処理に伴いコンパイラが内部的に確保するトワイライトゾーン（Zone 0）の同時確保上限（65,535）を超過した場合はコンパイルエラー **`TH109: TwilightPointOverflow`** を送出する。
- **`EdgeRef`**: 輪郭上の境界線分参照（`.Outer`, `.Inner`, `.Top`, `.Bottom`, `.Left`, `.Right`, `Baseline`, `CapHeight`）。
- **`StemPair`**: 2つの境界からなるステムペア（`VerticalPair.Leftmost` 等）。
- **`TokenRef`**: CVT トークンへのバインド参照型。`Tokens.ident` が幾何制約メソッド（`ConstrainTo`）の引数として渡された際に評価される。

`Contour[expr]` におけるインデックス式 `expr` は、**0 以上のコンパイル時定数整数 `int`（$0 \le \text{expr} < \text{ContourCount}$）でなければならない (MUST)**。動的変数式が渡された場合はコンパイルエラー **`TH044: ConstantExpressionRequired`** を送出し、`int` 以外の型が渡された場合はコンパイルエラー **`TH104: TypeMismatch`** を送出する。インデックスが範囲 $[0, \text{ContourCount}-1]$ を逸脱した場合（負数または輪郭総数以上）はコンパイルエラー **`TH108: ContourIndexOutOfBounds`** を送出する。

### 3.3 メモリテープ型 (Tape Types)
- **`tape<T, N>`**: TrueType の Storage Area（`RS` / `WS`）の連続したスロットに直接マップされる固定長配列。
  - 要素型 `T` は **`int`, `bool`, `funits`, `px`, `frames`** のいずれかでなければならない (MUST)。違反時はエラー **`TH103: InvalidTapeElementType`** を送出する。
  - 長さ `N` は **正のコンパイル時定数整数かつ $0 < N \le 65534$** でなければならない (MUST)。スロット 0 が予約レジスタとして常に消費されるため、単一の `tape` であっても最大許容長は 65,534 である。定数畳み込み不能な動的変数式が渡された場合はコンパイルエラー **`TH044: ConstantExpressionRequired`**、型が `int` でない場合は **`TH104: TypeMismatch`**、$N \le 0$ または $N > 65534$ の場合はコンパイルエラー **`TH031: InvalidTapeLength`** を送出する。また、フォント全体で要求される Storage スロット総数が 65,535 を超過する場合はコンパイルエラー **`TH101: StorageOverflow`** を送出する。
  - **宣言スコープ制約**: `tape` は Storage Area の静的割当プロトコルに基づき、グローバル空間（`prep` 直下）またはグリフ直下およびその `compute` ブロック直下でのみ宣言可能である (MUST)。**ユーザー定義関数（`fn`）の内部、あらゆるネストした制御構文ブロック（`prep` または `compute` 内の `if`, `while`, `for`）、およびグリフ内の `unsafe { ... }` 内部ブロックにおける `tape` 宣言は禁止され、試行時はコンパイルエラー `TH045: InvalidTapeDeclarationScope` を送出する**。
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

※異なる単位型同士の比較（例: `10.funits == 10.px`）は厳格に禁止され、コンパイルエラー **`TH023: RelationalTypeMismatch`** を送出する。リテラル `0` 以外のスカラー整数と単位型の比較も禁止される（エラー **`TH038: InvalidZeroComparison`**）。`bool` に対する算術演算および二項ビット演算は禁止され、エラー **`TH104: TypeMismatch`** を送出する（不適合な単項演算子の適用は表の規定に基づきエラー **`TH024: UnaryTypeMismatch`** を送出する）。定数畳み込み時のゼロ除算はエラー **`TH106: DivisionByZero`** を送出する。

#### 3.4.1 整数除算の丸めと剰余の符号規則
- **ゼロ方向への丸め (Truncation towards Zero)**:
  すべての符号付き整数除算（`int / int`）は、商の小数部をゼロ方向に切り捨てる (MUST)。
  $$\text{trunc}(7 / 2) = 3, \quad \text{trunc}(-7 / 2) = -3$$
- **剰余の符号一致**:
  剰余演算（`A % B`）の結果の符号は、**被除数（左オペランド $A$）の符号と常に一致する (MUST)**。
  $$7 \% 2 = 1, \quad -7 \% 2 = -1, \quad 7 \% -2 = 1$$
- **算術右シフトの Floor 丸め**:
  算術右シフト（`A >> N`）は、ビット単位の算術シフトとして負の無限大方向への丸め（Floor）を行う (MUST)。したがって、負数 $-1$ に対する右シフトは常に $-1$ を維持する（$-1 \gg 1 = -1$）。

#### 3.4.2 代入・初期化におけるゼロ多相性の非適用（厳格性保証）
ゼロ多相性は**比較演算子（Relational / Equality）の評価時のみに限定して適用される (MUST)**。変数宣言の初期化式および代入式（`=`）において、単位型変数へスカラー整数 `0` を直接代入することは禁止され、厳格に単位付きリテラル（`0.funits`, `0.px`, `0.frames`）を要求する。違反時はコンパイルエラー **`TH104: TypeMismatch`** を送出する。

### 3.5 明示的型変換 (Explicit Casting) とフォント解像度基準
異なる単位型間の暗黙の型強制（Implicit Coercion）は禁止される。単位間の変換は `cast<T>(expr)` 構文を用いて明示的に行わなければならない (MUST)。対称四捨五入（Round half away from zero: $\operatorname{sgn}(x)\lfloor |x| + 0.5 \rfloor$）が適用される。

- **`cast<px>(funits_expr)`**: 現在の `PPEM` および基準解像度 `unitsPerEm` に基づき、以下の 26.6 固定小数点式に従って変換コードを展開する：
  $$\text{px}_{(26.6)} = \operatorname{sgn}(\text{funits}) \left\lfloor \frac{|\text{funits}| \times \text{PPEM} \times 64}{\text{unitsPerEm}} + 0.5 \right\rfloor$$
  ※言語仕様におけるデフォルトの設計基準解像度 `unitsPerEm` は **`2048`**（TrueType 標準推奨値）として評価される。
- **`cast<funits>(px_expr)`**: 描画空間ピクセル変位からフォント設計寸法への逆変換であり、以下の数式に従って展開される（$\text{PPEM} = 0$ 時は 0 を返す）：
  $$\text{funits} = \begin{cases} 0 & (\text{PPEM} == 0) \\ \operatorname{sgn}(\text{px}) \left\lfloor \frac{|\text{px}_{(26.6)}| \times \text{unitsPerEm}}{\text{PPEM} \times 64} + 0.5 \right\rfloor & (\text{PPEM} > 0) \end{cases}$$
- **`cast<px>(int_expr)`**: 整数スカラー値を 26.6 固定小数点形式のピクセル変位値（$\text{int} \times 64$）として再解釈・スケーリングする。
- **`cast<int>(dim_expr)`**: 単位型からスカラー整数値（`int`）へ変換する：
  - `funits`, `frames`: 単位属性を剥離し、その数値をそのまま生スカラー整数値（`int`）として取得する。
  - `px`: 26.6 固定小数点値から固定小数点スケール（64）を除去し、ピクセル寸法の整数部（$\operatorname{trunc}(\text{px} / 64)$）へとゼロ方向丸めされたスカラー整数を取得する。
- **`cast<funits>(int_expr)`**: 整数スカラー値を設計寸法値として再解釈する。
- **`cast<frames>(int_expr)`**: 整数スカラー値を離散時間ステップ値（`frames`）として再解釈する。

### 3.6 セレクタ型ごとのメソッド適用認可規則
各セレクタ型に対して呼び出し可能な幾何操作メソッドおよびプロパティは、以下の表に限定される (MUST)。不適合な呼び出しはコンパイルエラー **`TH014: InapplicableSelectorMethod`** を送出する。指定された幾何トポロジー要素がグリフ内に存在しない場合はコンパイルエラー **`TH004: UndefinedSelector`** を送出する。また、同一頂点に対し相反する吸着ルールが競合した場合は警告 **`TH203: OverConstrained`** を送出する。

| セレクタ型 | 認可されるメンバー・メソッド呼び出し | 戻り値型 / 振る舞い |
| :--- | :--- | :--- |
| **`StemPair`** | `.Outer`, `.Inner`, `.Top`, `.Bottom`, `.Left`, `.Right` | `EdgeRef`（構成境界エッジの取得） |
| **`StemPair`** | `.Width.ConstrainTo(TokenRef)` | 垂直ステム間の距離を CVT トークン値に固定する。 |
| **`StemPair`** | `.Height.ConstrainTo(TokenRef)` | 水平ステム間の距離を CVT トークン値に固定する。 |
| **`StemPair`** | `.AlignToGrid()` | 主アンカーエッジをグリッドに乗せ、副エッジを幅制約または追従シフトさせる。 |
| **`EdgeRef`** | `.AlignToGrid()` | 境界線上の代表点（`key_pt`）をグリッドに乗せ、同エッジの頂点を追従させる。 |
| **`EdgeRef`** | `.Shift(px)` / `.ShiftX(px)` / `.ShiftY(px)` | エッジ全体を指定軸方向にピクセル変位させる。 |
| **`PointRef`** | `.AlignToGrid()` | 当該頂点自身をピクセルグリッドに直接丸め吸着させる（`MDAP[1]`）。 |
| **`PointRef`** | `.ShiftX(px)` / `.ShiftY(px)` | 当該頂点を単独で $X$ または $Y$ 軸方向に変位させる。 |
| **`PointRef`** | `.InterpolateBetween(PointRef, PointRef)` | 2つの拘束頂点の中間位置に当該頂点を補間配置する（`IP[]`）。 |

※`StemPair.Width` および `StemPair.Height` は制約メソッド `.ConstrainTo(TokenRef)` とのチェーン専用プロパティであり、単独での値評価は禁止される（試行時は `TH014`）。`Baseline` および `CapHeight` は水平境界線分を表す第一級の **`EdgeRef` 型** として評価され、`EdgeRef` の全認可メソッドが呼び出し可能である。
エッジセレクタに対する軸省略の `.Shift(px)` 呼び出しにおいては、幾何学的方向性に基づき、水平エッジ（`.Top`, `.Bottom`, `Baseline`, `CapHeight`）は $Y$ 軸変位（`ShiftY`）、垂直エッジ（`.Left`, `.Right`, ステム境界エッジ）は $X$ 軸変位（`ShiftX`）へと決定論的に軸が自動推論・マッピングされる (MUST)。

### 3.7 変数の不変性・制御条件および関数の返却整合性
- **`val`**: 不変束縛（Immutable）。初期化後の再代入は禁止され、試行時はコンパイルエラー **`TH009: ReassignmentToVal`** を送出する。
- **`var`**: 可変変数（Mutable）。左辺値として再代入が可能。
- **未定義変数参照**: スコープ内に宣言されていない変数識別子を参照した場合はコンパイルエラー **`TH010: UndefinedVariable`** を送出する。
- **制御構文の条件型**: `if (Expr)`, `while (Expr)`, および `for (...; [Expr]; ...)` の条件式 `Expr` は、**厳格に `bool` 型に評価される式でなければならない (MUST)**。条件式が省略された `for` ループは `true` として解釈される。`int` 等の暗黙の真偽値解釈は禁止され、違反時はコンパイルエラー **`TH107: BooleanConditionRequired`** を送出する。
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
すべてのブロック宣言は要素が 0 個の空ブロックを許容する。空の `fpgm` / `prep` ブロックに対しては、コンパイラは該当テーブルのバイナリ出力を完全にスキップしなければならない (MUST)。トップレベルにおいて `[Render(...)]` 属性が複数回宣言された場合はコンパイルエラー **`TH039: DuplicateRenderAttribute`** を送出する。構文規則に合致しない記述に対しては、2.2 節の規定に基づきコンパイルエラー **`TH001: SyntaxError`** を送出する。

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
AttributeArg        ::= Ident "=" Literal ;

PrepBlock           ::= "prep" "{" { ComputeMember } "}" ;
FpgmBlock           ::= "fpgm" "{" { FunctionDecl } "}" ;
FunctionDecl        ::= "fn" Ident "(" [ ParamList ] ")" [ "->" TypeName ] Block ;
ParamList           ::= Param { "," Param } ;
Param               ::= Ident ":" TypeName ;
```

#### 4.1.1 `[Render(...)]` 属性パラメータ規格
`[Render(...)]` 属性に指定可能な引数は、OpenType `gasp` テーブル規格に基づき、以下の `bool` 型パラメータに限定される (MUST)。未知の識別子または `bool` 以外の不正な型の値が渡された場合はコンパイルエラー **`TH030: InvalidAttributeArg`** を送出する。

- **`GridFit`** (`bool`): グリッドフィッティング（ヒンティング）の有効化（`GASP_GRIDFIT`）。
- **`Grayscale`** (`bool`): グレースケールスムージングの有効化（`GASP_DOGRAY`）。
- **`ClearType`** (`bool`): サブピクセルレンダリング（ClearType 等）の対称平滑化有効化（`GASP_SYMMETRIC_SMOOTHING`）。
- **`SymmetricGridFit`** (`bool`): 水平・垂直対称グリッドフィッティングの有効化（`GASP_SYMMETRIC_GRIDFIT`）。

### 4.2 グリフ宣言 (Glyph Declarations)
`GlyphDecl` は、オプショナルで `unsafe` 修飾子を前置できる。グリフに `unsafe(RawPoints)` が付与されている場合、そのスコープ全体で `raw_pt` の直接呼び出しが認可される。付与されていないスコープでの `raw_pt` の使用はコンパイルエラー **`TH007: UnsafeRawPointsRequired`** を送出する。
グリフ直下における変数宣言および `tape` 宣言を受理するため、`GlyphMember` に `VariableDecl` および `TapeDecl` が配置される。

```ebnf
GlyphDecl           ::= [ "[" "PreserveNativeOutlines" "]" ] 
                        [ "unsafe" [ "(" UnsafeFlags ")" ] ]
                        "glyph" "(" StringLiteral ")" "{" { GlyphMember } "}" ;

GlyphMember         ::= VariableDecl
                      | TapeDecl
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

TapeDecl            ::= "tape" "<" TypeName "," Expr ">" Ident ";" ;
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
`asm { ... }` ブロック内部においては、字句解析器は 2.5.1 節の予約語キーワード（`if`, `else`, `while` 等）を識別子トークンとして緩和受理する字句緩和規則が適用される (MUST)。また、`WhenArm` は単一の変位式または `{ ... }` による複式ブロックを記述可能である。

```ebnf
WhenBlock           ::= "when" "(" "ppem" ")" "{" { WhenArm } "}" ;
WhenArm             ::= MatchRange "=>" WhenAction [ "," ] ;
WhenAction          ::= PostfixExpr | "{" { PostfixExpr ";" } "}" ;
MatchRange          ::= "in" IntLiteral ".." IntLiteral
                      | ( "<" | "<=" | ">" | ">=" | "==" ) IntLiteral ;

UnsafeBlock         ::= "unsafe" [ "(" UnsafeFlags ")" ] "{" { UnsafeMember } "}" ;
UnsafeFlags         ::= Ident { ( "," | "|" ) Ident } ;
UnsafeMember        ::= StabBlock | AsmBlock | TapeDecl | VariableDecl | ComputeStmt ;

StabBlock           ::= "stab" "{" { StabProperty } "}" ;
StabProperty        ::= "interval" "=" FramesLiteral ";"
                      | "select" "=" ( "RandomSinglePoint" | "All" ) ";"
                      | "stepping" "=" ( "Discrete" | "Continuous" ) ";"
                      | "inject_bytecode_glitch" "=" BooleanLiteral ";"
                      | "displacement" "{" { DispProperty } "}" ;

DispProperty        ::= "default" "=" Expr ";"
                      | "exceptions" "=" "{" [ ExceptionArm { "," ExceptionArm } [ "," ] ] "}" ";" ;
ExceptionArm        ::= PostfixExpr "=>" Expr ;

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
2. **式文（`ExprStmt`）および `ForUpdate` の制約とスタック整合性**:
   - `ExprStmt`（`PostfixExpr ";"`）として記述可能な式は、**末尾が関数呼び出し式（`CallExpr`）または副作用を持つ幾何ルール呼び出しであるものに限定される (MUST)**。副作用を伴わない単独の変数参照や定数計算式（例: `x;`, `1 + 2;`, `ppem;`）はコンパイルエラー **`TH027: InvalidExpressionStatement`** を送出する。
   - `ForUpdate` として記述可能な式は、代入式（`AssignExpr`）、関数呼び出し式（`CallExpr`）、または副作用を持つ幾何ルール呼び出しに限定される (MUST)。`ForUpdate` において副作用を伴わない単独の変数参照や定数式、プロパティ参照などを記述した場合は、コンパイルエラー **`TH027: InvalidExpressionStatement`** を送出してコンパイルを中断しなければならない。
   - ユーザー定義関数が戻り値型を持つ場合、式文として呼び出された後、または `ForUpdate` において評価された後はスタックトップに戻り値が残留する。コンパイラはスタックリークによるオーバーフローを防ぐため、直後に自動的に **`POP[]` 命令を合成してスタックを清掃しなければならない (MUST)**。

### 5.2 フォントバイナリ合成と OpenType 規格テーブル自動導出
コンパイラは、フォント全体の静的リソース解析およびコールグラフ解析を行い、OpenType 仕様に準拠したバイナリテーブル群を完全自動生成・出力しなければならない (MUST)。
フォントバイナリに物理配置される全グリフの母集合を $\text{AllGlyphs}$ と定義する：
$$\text{AllGlyphs} = \text{Glyphs} \cup (\{\text{.notdef}\} \text{ if .notdef synthesized else } \emptyset)$$

$$\text{numGlyphs} = \text{Count}(\text{AllGlyphs})$$
$$\text{glyphStorage}_g = \text{locals}_g + \text{tapeLen}_g$$
$$\text{maxGlyphStorage} = \max_{g \in \text{AllGlyphs}}(\text{glyphStorage}_g)$$
$$\text{maxGlyphFuncStorage} = \max_{g \in \text{AllGlyphs}}(\text{maxFuncStorage}_g)$$
$$\text{storage}_{\text{glyph}} = \text{maxGlyphStorage} + \text{maxGlyphFuncStorage}$$
$$\text{maxStorage} = 1 + \text{locals}_{\text{prep}} + \text{globalTapeLen} + \max(\text{storage}_{\text{glyph}}, \ \text{maxFuncStorage}_{\text{prep}})$$
$$\text{maxStackElements} = \max(\text{MaxExprStackDepth}, 32)$$
$$\text{maxFunctionDefs} = \text{Count}(\text{FunctionDecl} \in \text{FpgmBlock})$$
$$\text{maxInstructionDefs} = 0$$
$$\text{maxTwilightPoints} = \max_{g \in \text{AllGlyphs}}(\text{TwilightPointsUsed}_g)$$
$$\text{maxZones} = \begin{cases} 2 & (\text{maxTwilightPoints} > 0) \\ 1 & (\text{maxTwilightPoints} == 0) \end{cases}$$
$$\text{maxSizeOfInstructions} = \max_{g \in \text{AllGlyphs}}(\text{BytecodeLen}_g)$$
$$\text{maxComponentElements} = \max_{g \in \text{AllGlyphs}}(\text{Count}(\text{ComponentSpec} \in g))$$
$$\text{maxComponentDepth} = \max_{g \in \text{AllGlyphs}}(\text{DAG\_Depth}(g))$$
$$\text{maxPoints} = \begin{cases} \max_{g \in \text{SimpleGlyphs}}(\text{PointCount}(g)) & (\text{SimpleGlyphs} \ne \emptyset) \\ 0 & (\text{SimpleGlyphs} = \emptyset) \end{cases}$$
$$\text{maxContours} = \begin{cases} \max_{g \in \text{SimpleGlyphs}}(\text{ContourCount}(g)) & (\text{SimpleGlyphs} \ne \emptyset) \\ 0 & (\text{SimpleGlyphs} = \emptyset) \end{cases}$$
$$\text{maxCompositePoints} = \max_{g \in \text{CompositeGlyphs}}(\text{FlattenedPointCount}(g))$$
$$\text{maxCompositeContours} = \max_{g \in \text{CompositeGlyphs}}(\text{FlattenedContourCount}(g))$$

※$\text{maxStorage} > 65535$ となる場合はコンパイルエラー **`TH101: StorageOverflow`** を送出する。静的コールグラフ解析によりスタック深度が 256（安全上限）を超過すると判定された場合はコンパイルエラー **`TH102: StackDepthExceeded`** を送出する。単純グリフが存在しない場合（全グリフが複合グリフで構成される場合等）、$\text{maxPoints} = 0$ および $\text{maxContours} = 0$ を出力する。自動合成された `.notdef` グリフが存在する場合は $\text{SimpleGlyphs}$ に算入される（8頂点・2輪郭）。また、複合グリフが存在しない場合、複合グリフ関連フィールド（`maxComponentElements`, `maxComponentDepth`, `maxCompositePoints`, `maxCompositeContours`）はすべて `0` を出力する。なお、`maxZones` は OpenType 規格に基づき常に `1` または `2` を出力しなければならない (MUST)。`prep` および `fpgm` のバイトコード長は規格に基づき `maxSizeOfInstructions` の算定対象外である。

#### 5.2.1 CVT (Control Value Table) の格納形式と式中評価
- **格納形式**: `tokens { val X = Expr; }` で定義された値は、フォント設計空間の整数（`funits`）として `cvt ` テーブルにバイナリ配置される。右辺式 `Expr` は**コンパイル時定数の `funits` 型式でなければならず (MUST)**、動的変数の指定時はコンパイルエラー **`TH044: ConstantExpressionRequired`**、型不一致時は **`TH104: TypeMismatch`** を送出する。CVT の登録総数が 65,535 を超過した場合はコンパイルエラー **`TH105: CvtOverflow`** を送出する。TrueType ラスタライザがロード時にこれを現在の PPEM に応じた 26.6 固定小数点（`px`）へと自動スケーリングする。
- **式中での評価規則**:
  - `Tokens.val_ident`: 式中では実行時スケーリングされた **`px` 型** として評価され、CVT 読み出し命令 **`RCVT[]`** へと脱糖される。幾何ルール `ConstrainTo` に渡された場合は、CVT インデックス即値として `MIRP` 命令へバインドされる。宣言されていないトークンを参照した場合はコンパイルエラー **`TH005: UndefinedToken`** を送出する。
  - `Tokens.const_ident`: 式中では宣言された **`funits` 型** のまま評価され、即値 `PUSH` としてインライン展開される。`ConstrainTo` の引数として渡すことは禁止され、違反時はコンパイルエラー **`TH036: ConstTokenInCvtContext`** を送出する。

#### 5.2.2 メトリクスと `hmtx` テーブルの物理配置および自動合成
- OpenType の `hmtx` テーブルは物理的に `advanceWidth` と `lsb` のみを格納する。
- **明示宣言時の検証**:
  - `metrics("GlyphName")` に指定されたグリフ名がフォント定義内に存在しない場合、コンパイラはコンパイルエラー **`TH042: MetricsGlyphNotFound`** を送出する。
  - `advance`, `lsb`, `rsb` の各右辺式は**コンパイル時定数の `funits` 型式でなければならず (MUST)**、動的変数指定時は **`TH044: ConstantExpressionRequired`**、型不一致時は **`TH104: TypeMismatch`** を送出する。
  - `advance < lsb + rsb` となる値が指定された場合、描画領域の衝突として警告 **`TH201: MetricOverlap`** を送出する。
  - 宣言された `rsb` と輪郭データからの幾何学的計算値に差分が存在する場合は警告 **`TH202: InconsistentRsb`** を送出する。
- **プロパティ部分省略時およびブロック省略時のフォールバック**:
  - グリフ全体の `metrics` ブロックが省略された場合、外接矩形（$x_{\min}, x_{\max}$）に基づき $\text{lsb} = x_{\min}$、$\text{advanceWidth} = x_{\max} + |x_{\min}|$ を自動計算して出力する（輪郭を持たない空白文字等は $\text{lsb} = 0, \text{advanceWidth} = 2048$）。
  - 個別プロパティが部分的に省略された場合、省略された `lsb` は $x_{\min}$、`advance` は $x_{\max} + |x_{\min}|$、`rsb` は $\text{advanceWidth} - \text{lsb} - (x_{\max} - x_{\min})$ により幾何学的に自動補完される (MUST)。

#### 5.2.3 `[Render(...)]` と `gasp` テーブル生成
`[Render(...)]` 属性で指定されたフラグ群は、OpenType の `gasp` テーブルへとマッピングされる。指定された各 `bool` 値に応じて、すべての PPEM 帯域に対して該当するフラグビット（`GASP_GRIDFIT`, `GASP_DOGRAY` 等）がエンコードされる。

#### 5.2.4 カーニングテーブルの合成と存在性検証
`kerning { ... }` ブロックで宣言された各ペアは、レガシー `kern` テーブルまたは OpenType `GPOS` テーブルへ出力される。
`pair("A", "B") => Expr;` の右辺式 `Expr` は**コンパイル時定数の `funits` 型式でなければならず (MUST)**、動的指定時は **`TH044: ConstantExpressionRequired`**、型不一致時は **`TH104: TypeMismatch`** を送出する。また、指定されたいずれかのグリフ名がフォント定義内に存在しない場合、コンパイルエラー **`TH033: KerningGlyphNotFound`** を送出してビルドを中止しなければならない (MUST)。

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
デバッグ容易性および PostScript 互換性を保証するため、コンパイラは全グリフ名を OpenType **`post` テーブル Format 2.0** 形式でバイナリ出力しなければならない (MUST)。Format 2.0 規格に基づき、各グリフ名のバイト長は 1 〜 255 バイトでなければならず、空文字列（0 バイト）または 255 バイトを超過した場合はコンパイルエラー **`TH043: InvalidGlyphNameLength`** を送出する。

### 5.3 決定論的コード生成パイプラインと直交軸スケジューリング
幾何形状の破綻、デルタ微調整の消滅、変位軸の混濁、および親頂点変位時の追従点置き去りを完全に防止するため、コンパイラは**単純グリフ（Simple Glyph）において、すべての独立した輪郭（Contour）に対し、$X$ 軸および $Y$ 軸の双方で少なくとも 1 点以上の拘束点（Touched 点）が存在することを静的に検証しなければならない (MUST)**。いずれかの軸で拘束点が 0 個の輪郭を検出した場合、コンパイラは致命的エラー **`TH002: UnresolvedDoF`** を送出してコンパイルを中断する。なお、複合グリフ（`compose`）、5.2.5 節に基づき自動合成されるデフォルトの `.notdef` グリフ、および **`unsafe(IgnoreDof)` 修飾子が付与されたグリフ** は本静的検証の対象外となる。
バイトコード生成は、以下の厳密な **7段階フェーズ順序** および軸直交サブパスに従ってスケジュールされる (MUST)。

1. **Phase 1 (Setup)**:
   射影・自由ベクトルの初期化（`SVTCA[0]`）。
2. **Phase 2 (Grid Alignment & Stem Snap)**:
   主基準点をピクセルグリッドに吸着（`MDAP[1]`）し、CVT トークンに基づき副エッジを拘束（`MIRP` / `MDRP`）。
   - サブパス 2a: $Y$ 軸吸着・拘束（`SVTCA[0]`）。
   - サブパス 2b: $X$ 軸吸着・拘束（`SVTCA[1]`）。
   すべてのグリッド丸め命令はこの段階で完了する。
3. **Phase 3 (Dynamic Compute Displacement)**:
   `compute` ブロック内で指定された動的ピクセル変位の実行（軸省略の `EdgeRef.Shift(px)` は 3.6 節の規則に基づき自動推論されて 3a または 3b へ振り分けられる）。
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
1. **軸自動推論**: `when (ppem)` 内でエッジセレクタ（`EdgeRef`）に対して作用軸が省略された `.Shift(px)` が呼び出された場合、3.6 節の規定に基づき自動推論される。単一頂点（`PointRef`）に対しては、3.6 節の認可規則に基づき、常に軸を明示した `.ShiftX(px)` または `.ShiftY(px)` を使用しなければならない (MUST)。
2. **第一合致（First-Match）規則**: 複数の `WhenArm` が現在の PPEM に合致し得る場合、**ソースコード上で上から順に走査し、最初に合致した単一のアームのみが適用される (MUST)**。先行アームに完全に包含され絶対に実行されないデッドアームは警告 **`TH235: DeadWhenArm`** を発行する。マッチしたアーム内のアクション（単一変位式または `{}` 内の全変位式）はすべて順次実行される。なお、`WhenAction` 内で幾何変位以外の操作（`.AlignToGrid()`, `.ConstrainTo()` 等）を記述した場合はコンパイルエラー **`TH014: InapplicableSelectorMethod`**、関数呼出や副作用のない式を記述した場合は **`TH027: InvalidExpressionStatement`** を送出する。
3. **レンジ評価の閉区間規格**:
   `when (ppem)` における `in A..B` は、**両端を含む整数閉区間 $[A, B]$（すなわち $A \le \text{PPEM} \le B$）として厳格に評価される (MUST)**。
4. **決定論的フォールスルー**: 現在の解像度がどのアームにもマッチしない場合、デルタ変位は一切発行されず、直ちに後続フェーズへフォールスルーする。
5. **過大変位および帯域外変位の自動昇格（SHPIX Auto-Promotion）**:
   変位量 $|\Delta| \le 1.0\text{.px}$ かつ 1/8 ピクセル刻みであり、かつ対象解像度がネイティブ `DELTAP` の適用帯域（$9 \le \text{PPEM} \le 56$）に含まれる場合は、ネイティブの `DELTAP1..3` 命令へマッピングされる。変位量がこの物理限界を超える場合、または対象 PPEM が適用帯域外（$\text{PPEM} < 9$ または $\text{PPEM} > 56$）である場合は、警告 **`TH206: DeltaBandExceeded`** または **`TH237: DeltaValuePromotedToShpix`** を発行し、解像度条件判定（`MPPEM` $\to$ `IF`）＋ 通常ピクセル移動命令 **`SHPIX[]`** へと自動昇格してフォールバック展開する (MUST)。

### 5.5 チューリング完全計算環境と仮想マシン実行モデル

#### 5.5.1 揮発（Ephemeral）vs 永続（Persistent）メモリプロトコル
TrueType VM の Storage Area（インデックス $0 \le k < N_{\text{storage}}$）は、以下の規約に従って決定論的に管理される (MUST)。要求スロット数が上限（65535）を超える場合はコンパイルエラー **`TH101: StorageOverflow`** を送出する。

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
$$\text{FrameBase}_{\text{glyph}} = \text{Base}_g + \max_{g \in \text{AllGlyphs}}(\text{glyphStorage}_g)$$
$$\text{FrameBase}_{\text{prep}} = \text{Base}_g$$

- **エフェメラル境界**: グリフ内で宣言された変数および `tape` は、**当該グリフの描画実行開始時に初期化され、描画終了とともに破棄される揮発性フレーム** として扱われる。確保された Storage スロットは 3.3 節の規定に基づき自動的にゼロクリアされる。グリフ間で値を持ち越すことは禁止され、ラスタライザの描画順序依存バグ（Race Condition）は原理的に排除される。
- **フレーム空間の静的隔離とスロット再利用**: コンパイラは静的コールグラフを解析し、呼び出しチェーンごとに重複しないユニークな Storage スロットを割り当ててフレーム衝突を防止する (MUST)。TrueType VM におけるグリフ描画実行は直列（シリアル実行）であるため、異なるグリフから呼び出される同一関数のフレームは安全に共有・再利用される。また、`prep` 実行時はグリフ描画前でありエフェメラル領域が存在しないため、`prep` から呼び出される関数のフレームは $\text{FrameBase}_{\text{prep}} = \text{Base}_g$ を起点として配置される。
- **グローバル永続境界**: `prep` ブロック内で宣言されたスカラー変数および `tape` は、全グリフおよび `fpgm` 内のすべてのユーザー定義関数（`fn`）からレキシカルに参照・読み書き可能である (MUST)。
- **シャドーイングの全面禁止**: グローバル空間（`prep`）、グリフ空間、および関数空間を通じて、外側スコープですでに宣言されている変数または `tape` と同名の識別子を、内側のスコープ（グリフ直下、関数直下、またはネストした `if`, `while`, `for` ブロック）で再宣言（シャドーイング）することは**全面的に禁止される (MUST NOT)**。違反時はコンパイルエラー **`TH011: DuplicateIdentifier`** を送出する。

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
4. **Function ID の割り当て**: 各関数には出現順に 0 から始まる整数 ID（$0, 1, \dots$）が割り当てられる。フォント内で定義可能な関数総数は最大 65,535 個（最大 Function ID は 65,534）であり、これを超過して関数を定義した場合はコンパイルエラー **`TH110: FunctionDefOverflow`** を送出する。同名関数の重複宣言はコンパイルエラー **`TH018: DuplicateFunction`** を送出する。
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

1. **配置オフセットのエンコーディング**: 各コンポーネントグリフは、指定された $(X, Y)$ のオフセット寸法に基づき配置される。**オフセット式 `@(x, y)` における `x` および `y` は、コンパイル時定数の `funits` 型式でなければならない (MUST)**。動的変数式が指定された場合はコンパイルエラー **`TH041: DynamicComponentOffsetDisallowed`** を送出し、型が `funits` でない場合はコンパイルエラー **`TH104: TypeMismatch`** を送出する。オフセットが省略された場合は $(0\text{.funits}, 0\text{.funits})$ としてエンコードされる。語長および解像度に応じて TrueType 仕様に準拠したフラグ（`ARG_1_AND_2_ARE_WORDS`, `ARGS_ARE_XY_VALUES`, `ROUND_XY_TO_GRID` 等）が自動合成される。
2. **存在性検証**: 指定された子グリフ名がフォント定義内に存在しない場合、コンパイラはエラー **`TH028: ComponentGlyphNotFound`** を送出する。
3. **有向非巡回グラフ（DAG）検証**: コンパイラは全グリフの合成依存関係を走査し、循環参照（閉路: Cycle）を検知した場合は直ちにコンパイルエラー **`TH026: CircularComposition`** を送出してビルドを中止する。
4. **直接幾何要素アクセスの禁止**: 複合グリフには親グリフ自身の直接輪郭（Contours）および頂点が存在しないため、`compose` を含むグリフ内において直接輪郭を要求する幾何セレクタ（`VerticalPair`, `HorizontalBar`, `Contour[i]`, `Baseline`, `CapHeight` 等）の呼び出し、**および `raw_pt(...)` による頂点参照は全面的に禁止される (MUST NOT)**。違反時はコンパイルエラー **`TH032: GeometricSelectorsInCompositeDisallowed`** を送出する。

#### 5.5.7 動的ゼロ除算の安全防壁 (Safe Division Fallback)
Safe モードにおいて、コンパイラは動的除算および剰余演算（`/`, `%`）に対し、以下のスタック等価ガードコードを自動合成しなければならない (MUST)：
1. 除数 $B$ をスタック上で `DUP[]`。
2. `IF[]`（$B \ne 0$ の場合）: そのままエミュレーション演算コード列を実行。
3. `ELSE[]`（$B = 0$ の場合）: スタック上の被除数 $A$ および除数 $B$ を 2 回 `POP[]` して破棄し、直ちに `PUSH 0` を積む。
4. `EIF[]` により合流。
いかなる分岐パスを通ってもスタック深度が完全に一致することをコンパイラが静的保証する。※`unsafe` スコープ内ではこの安全ガードは省略され、ラスタライザの未定義動作に委ねられる。

#### 5.5.8 スカラー整数算術および非ネイティブ演算のエミュレーション
TrueType VM の物理命令セットに存在しないスカラー整数算術、32 ビット論理演算、剰余（`%`）、および固定小数点特性を持つ `MUL[]`/`DIV[]` に対し、コンパイラは以下の完全整合・再帰フリーエミュレーションを展開する (MUST)。詳細なスタックコード展開は 7.3 節のリファレンス実装規格に準拠する。

1. **スカラー整数乗算 (`int * int`)**:
   ネイティブ `MUL[]` は $(X \times Y) / 64$（端数切捨て）を計算する。コンパイラは符号付き境界判定（$-33,554,432 \le A \le 33,554,431$）による $O(1)$ 分岐を行い、大数分解の再帰呼び出しを要さず中間オーバーフローを完全に防止したコードを合成する。大数側オペランドに対しては、有効積範囲において他方が必然的に $-64 \le B \le 63$ となる性質を利用して展開する。具体的な判定および展開コードは 7.3.1 節に準拠する。
2. **スカラー整数除算 (`int / int`)**:
   ネイティブ `DIV[]`（オペコード `0x62`）はスタック引数順序（スタックトップが除数、第 2 要素が被除数）を厳守した上で $(A \times 64) / B$ を計算する。コンパイラは除数極値（$B = -2^{31}$）、除数絶対値 1（$|B| = 1$）、および被除数極値（$A = -2^{31}$）に対する早期判定および符号分離後、小数被除数に対する床関数恒等式シフト、大数被除数に対する純粋算術二進復帰除算を用いて、循環定義のないゼロ方向丸め商 $\operatorname{trunc}(A/B)$ を合成する。具体的なアルゴリズムは 7.3.2 節に準拠する。
3. **算術ビットシフト (`<<`, `>>`)**:
   - `A << N`: シフト量 $N$ がコンパイル時定数の場合は $N$ 回のインライン自己加算（$A + A \to \times 2 \dots$）命令列へ展開され、動的変数の場合はシフト量レジスタを用いた加算ループへと脱糖される (MUST)。
   - `A >> N`: 算術右シフト（Floor 除算 $\lfloor A / 2^N \rfloor$ 相当）として展開される。除算エミュレーションとの循環依存を排除するため、ビットプレーン抽出ループおよび下限方向丸め（Floor）補正コード列へと脱糖される (MUST)。
4. **ビット単位論理演算 (`&`, `|`, `^`, `~`)**:
   TrueType VM にはスタック真偽値用の `AND[]` / `OR[]` / `NOT[]` のみが存在し、32 ビット整数ビット演算命令が存在しない。コンパイラはこれらを加算オーバーフローを起こさない安全な展開として、32 ビットの各ビットプレーンに対するビット抽出（減算マスク判定）および真偽値演算＋再合成コードへと展開する (MUST)。
5. **剰余 (`A % B`)**:
   商のゼロ方向切り捨て（3.4.1節）に基づき、$A - \operatorname{int\_div}(A, B) \times B$ を計算するインライン命令列へと脱糖される。

### 5.6 unsafe 機構と破壊エンジンの意味論

#### 5.6.1 UnsafeFlags の完全検証
指定可能なフラグは `IgnoreDof`, `RawPoints`, `AllowStackGlitch`, `AllowCorruptor` の 4 種に限定され、未知のフラグが渡された場合はコンパイルエラー **`TH012: UnknownUnsafeFlag`** を送出する。

#### 5.6.2 Stab (Corruptor) エンジンの決定論的数理仕様
1. **ホスト時間レジスタと擬似時間フォールバック**:
   時間 $t$ は Storage Area スロット 0（`STORAGE_HOST_TIME`）から取得される。標準ラスタライザ環境でスロット 0 が供給されない場合、コンパイラは `prep` 内で現在の解像度（`PPEM`）から擬似的な時間シードを生成するフォールバックコードを出力する。
2. **32-bit Lehmer RNG (Park-Miller LCG, Schrage 法)**:
   すべての環境で中間積オーバーフローおよびゼロ除算なく同一の破壊パターンを再現するため、以下の厳密な Schrage 法数理モデルを展開する (MUST)。
   乗数定数 $a = 16807$、法 $m = 2147483647$、商定数 $q = \lfloor m / a \rfloor = 127773$、剰余定数 $r = m \pmod a = 2836$ を用いて、各ステップの遷移を 32 ビット符号付き整数の限界内で安全に計算する：
   $$X_{n+1} = a(X_n \pmod q) - r\lfloor X_n / q \rfloor$$
   $$\text{if } X_{n+1} < 0 \text{ then } X_{n+1} = X_{n+1} + m$$
   シード $X_0$ は素数 $K = 32749$ によるハッシュ乗算（積の上限 $65535 \times 32749 = 2,146,205,715 < 2^{31}-1$）を経て、剰余演算により **必ず $[1, 2147483646]$ の閉区間へ正規化** される：
   $$H = (\text{STORAGE\_HOST\_TIME} \oplus (\text{GlyphID} \times 32749)) \ \& \ \text{0x7FFFFFFF}$$
   $$X_0 = (H \pmod{2147483646}) + 1$$
   輪郭点が存在する場合、$\text{target\_point} = X_{n+1} \pmod{\text{TotalGlyphPoints}}$（輪郭点 0 のグリフではスキップ）。
3. **`stepping = Continuous` の線形補間（Lerp）数理**:
   フレーム位相 $\alpha = \frac{t \pmod k}{k}$（$0.0 \le \alpha < 1.0$）に対し、適用変位ベクトル $\vec{D}(t)$ は現在のステップ $s$ の変位 $\vec{D}_s$ と次ステップ $s+1$ の変位 $\vec{D}_{s+1}$ から 26.6 固定小数点補間により決定論的に算出される：
   $$\vec{D}(t) = (1 - \alpha)\vec{D}_s + \alpha \vec{D}_{s+1}$$
4. **`displacement` プロパティの型検査規則**:
   `default = Expr;` における `Expr` は、全軸適用基準変位振幅を表す **コンパイル時定数の `px` 型式でなければならない (MUST)**。
   `exceptions = { ExceptionArm, ... };` における各 `ExceptionArm`（`PostfixExpr => Expr`）は、左辺が `PointRef` または `EdgeRef` を表すセレクタ式、右辺 `Expr` が **コンパイル時定数の `px` 型式でなければならない (MUST)**。
   動的変数が指定された場合はコンパイルエラー **`TH044: ConstantExpressionRequired`**、型が異なる場合は **`TH104: TypeMismatch`**、左辺が不適合なセレクタ式である場合は **`TH014: InapplicableSelectorMethod`** を送出する。各要素に指定されたスカラー変位 $d \in \text{px}$ は、幾何整列軸に従って 26.6 固定小数点ベクトル $\vec{D}$ へと射影展開される。
5. **グリッチバイトコード注入順序**:
   `inject_bytecode_glitch = true` による命令列は、**Phase 7（IUP 補間完了直後）**の末尾命令列として決定論的に挿入される。

---

## 6. 組み込み機能と標準環境 (Built-in Features & Runtime)

### 6.1 組み込みトポロジーセレクタ (Built-in Selectors)
- `VerticalPair.Leftmost`: $X$ 座標最小の垂直ステムペア。
- `VerticalPair.Rightmost`: $X$ 座標最大の垂直ステムペア。
- `HorizontalBar.Middle`: グリフ垂直中央帯（15%〜85%）の水平バー。適合要素がない場合は **`TH004: UndefinedSelector`** を送出。
- `Baseline`: $Y=0$ 近傍の水平アライメント頂点群（`EdgeRef` 型）。
- `CapHeight`: 大文字上端近傍のアライメント頂点群（`EdgeRef` 型）。
- `Contour[i].Extremes.(Top|Bottom|Left|Right)`: 輪郭 $i$ における On-curve 優先の極値点。輪郭インデックス $i$ は 0 以上のコンパイル時定数 `int` でなければならず、動的変数が指定された場合はコンパイルエラー **`TH044: ConstantExpressionRequired`**、型が異なる場合は **`TH104: TypeMismatch`**、インデックスが範囲 $[0, \text{ContourCount}-1]$ を逸脱した場合（負数または輪郭総数以上）はコンパイルエラー **`TH108: ContourIndexOutOfBounds`** を送出する。

### 6.2 組み込み環境変数 (Built-in Identifiers)
- **`ppem`**: 現在のレンダリング解像度（整数ピクセル値）。式中では読み取り専用の `int` 型スカラーとして評価され、TrueType VM 命令 **`MPPEM[]`** へと決定論的に脱糖される。

### 6.3 組み込み関数 (Built-in Functions)
- **`raw_pt(point_index: int) -> PointRef`**:
  物理頂点インデックス番号 `point_index` を直接指定して `PointRef` を取得する低級関数。
  呼び出しにはスコープに `unsafe(RawPoints)` が必須（未指定時はコンパイルエラー **`TH007: UnsafeRawPointsRequired`**）。
  引数の個数が 1 ではない場合はコンパイルエラー **`TH016: ArgumentCountMismatch`**、引数の型が `int` でない場合はコンパイルエラー **`TH104: TypeMismatch`** を送出する。また、複合グリフ（`compose`）内での呼び出しは直接頂点が存在しないため全面的に禁止され、コンパイルエラー **`TH032: GeometricSelectorsInCompositeDisallowed`** を送出する。

---

## 7. 付録 (Appendices)

### 7.1 診断コード規約 (Diagnostic Code Registry)
本言語の診断コードは、フロントエンド構文解析・静的意味解析において検出されるエラー（`TH001`〜`TH099`）と、型システム違反・TrueType 仮想マシンの物理リソース上限および実行時制約に起因するエラー（`TH100`〜`TH199`）、およびレンダリング品質上の警告（`TH200`〜`TH299`）に決定論的に分類・管理される。

#### 7.1.1 構文・静的意味解析エラー (`TH001`〜`TH099`: Fatal)
| コード | 名称 | 説明 |
| :--- | :--- | :--- |
| **`TH001`** | SyntaxError | 構文のパース失敗、不正トークン、または不正なUnicodeエスケープ |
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
| **`TH032`** | GeometricSelectorsInCompositeDisallowed | 複合グリフ（`compose`）内で直接輪郭セレクタまたは raw_pt を使用 |
| **`TH033`** | KerningGlyphNotFound | `kerning` ペアに指定されたグリフ名がフォント定義内に存在しない |
| **`TH034`** | UnterminatedComment | 複数行コメント `/*` が閉じられないままファイル終端（EOF）に到達 |
| **`TH036`** | ConstTokenInCvtContext | `const` 宣言されたトークンを CVT を要求する幾何ルールに指定 |
| **`TH038`** | InvalidZeroComparison | 非ゼロのスカラー整数と単位型との不当な比較演算 |
| **`TH039`** | DuplicateRenderAttribute | トップレベルにおいて `[Render(...)]` 属性が複数回宣言された |
| **`TH040`** | DuplicateUnicodeMapping | 同一 Unicode コードポイントへの重複したグリフマッピングを検出 |
| **`TH041`** | DynamicComponentOffsetDisallowed | 複合グリフオフセットに動的変数を指定（定数式違反） |
| **`TH042`** | MetricsGlyphNotFound | `metrics` ブロックに指定されたグリフ名がフォント定義内に存在しない |
| **`TH043`** | InvalidGlyphNameLength | グリフ名のバイト長が空文字列（0 バイト）または 255 バイト超過 |
| **`TH044`** | ConstantExpressionRequired | 定数式が要求される箇所（静的テーブル宣言、輪郭インデックス等）に動的変数を指定 |
| **`TH045`** | InvalidTapeDeclarationScope | ネストしたブロックや関数内など不正なスコープでの tape 宣言 |

#### 7.1.2 仮想マシン物理リソース・型システム・実行時エラー (`TH100`〜`TH199`: Fatal)
| コード | 名称 | 説明 |
| :--- | :--- | :--- |
| **`TH101`** | StorageOverflow | TrueType Storage Area の最大容量（65535）超過 |
| **`TH102`** | StackDepthExceeded | 式評価またはループによる VM 実行時スタック深度超過 |
| **`TH103`** | InvalidTapeElementType | `tape` の要素型にサポート外の型を指定 |
| **`TH104`** | TypeMismatch | 代入・引数渡し・演算子における型・次元の不一致 |
| **`TH105`** | CvtOverflow | デザイントークンの登録数が TrueType の最大 CVT 制限を超過 |
| **`TH106`** | DivisionByZero | 定数畳み込み時のゼロ除算または算術除算オーバーフロー |
| **`TH107`** | BooleanConditionRequired | `if`, `while`, または `for` の条件式が `bool` 型ではない |
| **`TH108`** | ContourIndexOutOfBounds | `Contour[i]` のインデックス $i$ がグリフ輪郭数の範囲外 |
| **`TH109`** | TwilightPointOverflow | トワイライトゾーン（Zone 0）の同時確保上限を超過 |
| **`TH110`** | FunctionDefOverflow | 定義された関数総数が TrueType の最大制限（65535）を超過 |

#### 7.1.3 タイポグラフィ・バイナリ警告 (`TH200`〜`TH299`: Warning)
| コード | 名称 | 説明 |
| :--- | :--- | :--- |
| **`TH201`** | MetricOverlap | `advance` が `lsb + rsb` を下回り形状が重なり合う |
| **`TH202`** | InconsistentRsb | 宣言された `rsb` と輪郭データから計算された幾何学的 RSB が不一致 |
| **`TH203`** | OverConstrained | 同一頂点に対する競合する複数の整列ルール |
| **`TH206`** | DeltaBandExceeded | デフォルト delta_base (9) の適用帯域（PPEM < 9 または PPEM > 56）を超過 |
| **`TH235`** | DeadWhenArm | 先行するアームに完全に包含され絶対に実行されない `when (ppem)` アーム |
| **`TH237`** | DeltaValuePromotedToShpix | `DELTAP` の物理限界を超える変位が指定され `SHPIX` へ自動昇格 |

### 7.2 未定義動作・実装依存の動作 (Undefined & Implementation-Defined Behavior)
1. **スタックアンダーフロー**: `unsafe(AllowStackGlitch) { asm { ... } }` 内で不正なスタック操作を行った場合の挙動は、対象プラットフォームの TrueType ラスタライザ（FreeType, DirectWrite, CoreText 等）の例外処理実装に依存する。
2. **チューリング計算の停止性**: `compute` ブロック内のループが停止しない場合、フォントラスタライザの命令実行制限（タイムアウトや最大命令実行ステップ数）に依存する。
3. **Unsafe スコープでのゼロ除算**: `unsafe` ブロック内において動的ゼロ除算が発生した場合、ラスタライザのハードウェア例外処理に依存する。
4. **Unsafe 内での物理頂点数超過アクセス**: `unsafe(RawPoints)` 内において、グリフの物理頂点数を超えるインデックスを `raw_pt` に指定した場合の挙動は、対象プラットフォームのラスタライザの境界外メモリ保護実装に依存する。
5. **インライン Asm での未定義命令実行**: `unsafe { asm { ... } }` 内で TrueType 命令セットに存在しない未定義オペコード値を直接記述して実行した場合の挙動は、ラスタライザの例外ハンドラに依存する。

### 7.3 仮想マシン算術エミュレーション標準リファレンス (Arithmetic Emulation Reference Implementation)
本節は、TrueType 仮想マシンの物理的制約下において、コンパイラが 5.5.8 節および 5.6.2 節に規定される算術命令を合成する際の**規範的リファレンスアルゴリズム（Normative Reference Implementations）**を定義する。コンパイラの実装はいかなる場合も本節に定義される数学的動作と完全に一致しなければならない (MUST)。

#### 7.3.1 スカラー整数乗算 (`int * int`) の完全決定論的コード合成
TrueType VM 命令 `MUL[]`（オペコード `0x63`）はスタックから 2 値をポップし、積を 64 で割った商をプッシュする（内部 64 ビット精度）。
スカラー整数積 $A \times B$ が 32 ビット符号付き整数範囲（$[-2^{31}, 2^{31}-1]$）に収まる有効な演算において、`ABS[]` による負数最小値（$-2^{31}$）のオーバーフローを避けるため、コンパイラは以下の符号付き直接比較分岐命令列を出力する：

```text
// 入力: スタックトップ = B, スタックセカンド = A
// 出力: スタックトップ = A * B (32-bit int)

if (A >= -33554432 && A <= 33554431) {
    // A を 64 倍しても 32 ビットオーバーフローしない (-2^31 <= A*64 <= 2^31-64)
    // A << 6 は乗算命令ではなく、加算 6 回 (A + A ...) によりインライン合成
    A_scaled = A << 6;  // A * 64
    PUSH A_scaled
    PUSH B
    MUL[]               // (A * 64 * B) / 64 = A * B
} else {
    // A が大数（または -2^31）の場合、積が 32 ビットに収まるならば必然的に -64 <= B <= 63
    // したがって B を 64 倍しても -4096 <= B * 64 <= 4032 (|B * 64| <= 4096) であり絶対にオーバーフローしない
    B_scaled = B << 6;  // 加算 6 回 (B + B ...) によりインライン合成
    PUSH A
    PUSH B_scaled
    MUL[]               // (A * B * 64) / 64 = A * B
}
```

#### 7.3.2 スカラー整数除算 (`int / int`) の完全決定論的コード合成
TrueType VM 命令 `DIV[]`（正規オペコード `0x62`）はスタックから第 1 オペランド（除数 $d_1$）、第 2 オペランド（被除数 $d_2$）をポップし、$(d_2 \times 64) / d_1$ を計算する。
動的ゼロ除算ガード（5.5.7節）を通過後、コンパイラはスタック引数順序（スタックトップが除数）を厳守した上で以下の通りスケール除去命令を展開する：

1. **除数・被除数の極値判定と符号分離**:
   - **$B = -2^{31}$ の場合**:
     $A = -2^{31}$ であれば商は `1`、それ以外（$|A| < 2^{31}$）であればゼロ方向丸め商は直ちに `0` を返却する。
   - **$|B| = 1$ の場合**:
     - $B = 1$ の場合：商は被除数 $A$ そのもの（$A = -2^{31}$ を含む全域で直ちに $A$ を返却）。
     - $B = -1$ の場合：$A = -2^{31}$ であれば、定数畳み込み時はコンパイルエラー **`TH106: DivisionByZero`**、実行時は飽和クランプ値 `2147483647`（$2^{31}-1$）を返却する。それ以外（$A > -2^{31}$）は直ちに `NEG(A)` を返却。
   - **$A = -2^{31}$ かつ $|B| \ge 2$ の場合**:
     $|-2^{31}|$ のオーバーフローを回避するため、$A' = 2^{31}-1 = 2,147,483,647$ に対する除算を行い補正する：
     $$Q' = \operatorname{trunc}((2^{31}-1) / |B|), \quad R' = (2^{31}-1) - Q' \times |B|$$
     $$Q = \begin{cases} Q' + 1 & (R' + 1 \ge |B|) \\ Q' & (R' + 1 < |B|) \end{cases}$$
     符号 $s = -\operatorname{sgn}(B)$ を適用し、$s < 0$ ならば `NEG[]` して終了する。
   - **上記以外の場合**:
     被除数 $A$ および除数 $B$ の絶対値 $u = |A|, \ v = |B|$ を取り、結果の符号 $s = \operatorname{sgn}(A) \times \operatorname{sgn}(B)$ を保持する。
2. **小数被除数 ($u \le 33,554,431$)**:
   $u \times 64 < 2^{31}$ であり `DIV[]` の中間積がオーバーフローしないため、以下を実行：
   ```text
   PUSH u               // スタック第 2 要素 = 被除数
   PUSH v               // スタックトップ   = 除数
   DIV[]                // オペコード 0x62: Q_fixed = (u * 64) / v
   // TrueType VM に右シフト命令は存在しないため、6 ビット右シフト (Q_fixed >> 6) は
   // 下位 6 ビットの減算マスクおよびビットごとの減算・加算展開によりインライン合成
   ```
   ※床関数の恒等式 $\lfloor \lfloor 64u/v \rfloor / 64 \rfloor = \lfloor u/v \rfloor$ により、整数除算命令を再帰的に呼び出すことなく、単一の除算命令と 6 回のビットシフト展開により数学的に厳密な商が得られる。
3. **大数被除数 ($u > 33,554,431$)**:
   中間積の 32 ビットオーバーフローを防止するため、ビット演算エミュレーションへの依存を排し、定数即値マスクを用いた 31 ステップの純粋算術二進復帰除算を展開する：
   ```text
   var Q = 0;
   var R = 0;
   var u_rem = u;
   // i = 30 から 0 まで各ビット重み M_i = 2^i (定数即値) を用いた純粋算術展開
   // ステップ例:
   // R = R + R;
   // if (u_rem >= M_i) { u_rem = u_rem - M_i; R = R + 1; }
   // if (R >= v) { R = R - v; Q = Q + M_i; }
   ```
4. **符号復帰**:
   保持された符号 $s$ に基づき、負数（$s < 0$）の場合は `NEG[]` 命令を発行する。これにより、ゼロ方向丸め商 $\operatorname{trunc}(A/B)$ が完全保証される。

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
- **7.0.0-rc19**: 大数乗算再帰排除、スカラー除算恒等式・二進除算導入、ハッシュ極値訂正、リファレンス実装（7.5節）制定。
- **7.0.0-rc20**: `DIV[]` オペコード是正（`0x62`）、架空 `SHR[]` 排除、`A << N` 自己加算展開化、`TH001`/`TH101` 本文バインド、型名整理、`GlyphMember` への `TapeDecl` 配備、複合グリフ `TH002` 誤爆防止、重複文書リファクタリング。
- **7.0.0-rc21**: 5.5.8 節と 7.3 節の重複記述解消、旧番号注記削除、ゼロ初期化文言統合、設計原則からの診断コード番号排除、導出数式の簡約化。
- **7.0.0-rc22**: 7.2 節の未定義動作項目整理、5.2.1 節の不要注記削除、2.5.1 節予約語表グリッド整形、2.5.2 節組み込み識別子分類適正化。
- **7.0.0-rc23**: 5.2.2 節の `advanceWidth` 自動導出数式における冗長な二重 $\max$ 表記を、数学的に完全等価な $x_{\max} + |x_{\min}|$ へと簡約化・純化。
- **7.0.0-rc24**: 2.5.2 節の名前空間整理（`Prep` 削除）、3.4.2 節の独立化による見出し構造適正化、`TH001` 言及箇所の参照形式統一。
- **7.0.0-rc25**: `DIV[]` 引数順序是正、`maxStorage` 導出式整合、二進除算ループ循環依存根絶、$-2^{31}$ 乗算判定修正、`PointRef` 軸指定必須化、`Width`/`Height` プロパティ再分類、Lehmer 閉区間表記是正。
- **7.0.0-rc26**: `prep` 実行時フレーム位置明記、Lehmer RNG の Schrage 漸化式明記、動的シフト展開仕様策定、`cast<int>` 型別分離、`maxZones` 規格適合、`.notdef` の DoF 免責、`WhenArm` 構文衝突解消、関数内 `tape` 禁止、ビット論理演算加算式排除、`Contour` 定数制約明記。
- **7.0.0-rc27**: 乗算分岐下限是正、除数極値判定導入、純粋算術二進除算化、`IgnoreDof` 免責明定、`StemPair` エッジプロパティ追加、`Baseline`/`CapHeight` を `EdgeRef` 化、`WhenAction` ブロック化、テーブル宣言定数制約等。
- **7.0.0-rc28**: 被除数極値 $A = -2^{31}$ の剰余補正導入、乗算大数境界 $|B| < 64$ 是正、静的テーブル定数制約明文化、`WhenAction` 非変位禁止、ネスト tape 宣言禁止、`TH043` 統合改称、診断コード分類原則明確化。
- **7.0.0-rc29**: 被除数極値 $A = -2^{31}$ かつ $|B|=1$ 判定導入、診断コード分類・`TH107` 説明整合、`ForUpdate` 式制限およびスタック清掃明文化、`InterpolateBetween` 引数型表記統一、`Contour` インデックス範囲逸脱文言是正。
- **7.0.0-rc30**: 乗算大数前提条件 $-64 \le B \le 63$ 整合、`AttributeArg` 緩和による `TH030` 到達性確保、`TapeLength` 符号許容化、`~bool` エラー `TH024` 統一、`for` 条件式 `TH107` 網羅、不正 tape スコープエラー `TH045` 新設、`SimpleGlyphs` 定義是正、`maxSizeOfInstructions` 規格準拠化、`displacement` 型検査規則定義。
- **7.0.0-rc31**:
  - 5.5.3 節 4項において最大関数総数を 65,535 個（最大 Function ID: 65,534）と規定し、OpenType `maxp.maxFunctionDefs`（`uint16`）のオーバーフローを防止。
  - 5.2 節において母集合 $\text{AllGlyphs}$ を定義し、自動合成 `.notdef` の算入および空集合特異点を数理的に完全解消。
  - 7.3.2 節 1項において除算極値オーバーフロー（$-2^{31} / -1$）に対する $2^{31}-1$ 飽和クランプ仕様を確定。
  - 3.2 節および 5.2 節においてトワイライトゾーン（Zone 0）頂点のコンパイラ暗黙確保メカニズムおよび `TH109` トリガー条件を明文化。
  - 2.6.2 節において 16 進エスケープ `\u{X...}` の有効 Unicode スカラー値範囲制約（`U+10FFFF` 超過およびサロゲート領域禁止、違反時 `TH001`）を明定。
  - 4.4 節 EBNF の `UnsafeMember` から `TapeDecl` を排除し、3.3 節のスコープ制約と完全整合。
  - 5.4 節 2項において `WhenAction` 内の非変位式記述に対する診断コードを `TH014`（幾何メソッド不適合）および `TH027`（不正式文）へ厳密に分離。
- **7.0.0-rc32**:
  - 4.4 節 EBNF の `UnsafeMember` に `TapeDecl` を復元し、意味解析における `TH045: InvalidTapeDeclarationScope` の到達性を確保。
  - 4.4 節 EBNF の `DispProperty` における `exceptions` 構文の末尾セミコロン衝突を解消し、正規カンマ区切り構文へ整備。
  - 4.3 節 EBNF の `TapeDecl` 長さ部を `Expr` へ緩和し、定数変数・演算式指定（定数畳み込み、違反時 `TH044`）を解禁。
  - 5.2 節において $\text{SimpleGlyphs} = \emptyset$（全グリフ複合化時）の $\text{maxPoints}=0, \text{maxContours}=0$ フォールバックを明定。
  - 3.6 節において `EdgeRef.Shift(px)` の軸自動推論規則を共通仕様化し、5.3 節 Phase 3 との整合性を確立。
  - 5.5.1 節において `prep` のグローバル変数・テープの可視性を関数（`fn`）スコープへ拡張し、非対称性を解消。
  - 5.5.1 節のシャドーイング禁止規則をグローバル・グリフ・関数の包含スコープ全域に包括適用。
  - 5.4 節 5項において `DELTAP` 適用帯域外の昇格条件に下限（$\text{PPEM} < 9$）を追記し、低解像度での `SHPIX` 昇格を保証。
  - 2.5.2 節および 6.3 節に `raw_pt(point_index: int) -> PointRef` の形式シグネチャと引数型検査規則（`TH016`, `TH104`）を配備。
  - 5.5.6 節 4項において複合グリフ内での `raw_pt` 呼び出し禁止（`TH032` 送出）を明文化。
