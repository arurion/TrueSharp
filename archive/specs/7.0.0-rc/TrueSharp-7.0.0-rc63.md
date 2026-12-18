# TrueSharp (True#) 言語仕様書 (Language Specification)

- **バージョン**: 7.0.0-rc63
- **作成日 / 最終更新日**: 2026-12-12
- **ステータス**: Release Candidate 63（プレGA最終候補・Lean 4 によるコア仕様・OpenType整合性形式検証済み）

---

## 1. 概要と表記規則 (Introduction & Conventions)

### 1.1 目的と設計思想 (Goals & Design Principles)
**TrueSharp (True#)** は、TrueType 仮想マシン (VM) をターゲットとする高水準・静的型安全・マルチパラダイムコンパイラ言語である。
フォント設計空間における幾何トポロジー制御と、TrueType VM が内在的に備える汎用計算アーキテクチャを統合し、タイポグラフィの幾何構造化および実行時バイトコード生成を直交的かつ決定論的に記述することを目的とする。

本言語のコア設計原則は以下の通りである：

1. **Safe by Default, Unsafe by Escape-Hatch**:
   単純グリフの各輪郭における自由度（DoF、未束縛時はコンパイルエラー）、制御フローの完全性、配列境界、ゼロ除算耐性、複合グリフおよび補間連鎖の非巡回性（DAG）、および幾何セレクタの適用妥当性をコンパイル時に静的検証し、幾何学的崩壊や VM クラッシュを未然に防止する。低級スタック操作や生インデックス操作（`raw_pt`）、意図的グリッチ注入は `unsafe` スコープ内に隔離する。
2. **Deterministic Turing-Complete Runtime**:
   TrueType の Storage Area、制御フロー命令（`RS`, `WS`, `JROF`, `JMPR` 等）、およびサブルーチン呼出機構（`FDEF`, `ENDF`, `CALL`）を第一級の言語機能として抽象化し、VM 上で任意の反復計算や関数構造を安全かつ予測可能に記述可能とする。
3. **Semantic Topology over Raw Index**:
   頂点番号のハードコードを排し、幾何学的意味（外側輪郭、極値点、対称ペア）に基づいたトポロジーセレクタを採用する。
4. **Orthogonal Axis Decoupling & Deterministic Pipeline**:
   $X$ 軸／$Y$ 軸の射影・自由ベクトル管理、デルタ命令のエンコーディング、未拘束点の IUP（Interpolate Untouched Points）補間、静的コールグラフ解析によるメモリ割当、および OpenType バイナリテーブル群（`maxp`, `cmap`, `head`, `hmtx`, `OS/2`, `post` 等）の完全自動導出をコンパイラが解決する。

### 1.2 表記規則 (Notation & Terminology)
本仕様書における要求レベルの定義は RFC 2119 に準拠する。
- **MUST / MUST NOT**: 絶対的な仕様要件、または禁止事項を示す。
- **SHOULD / SHOULD NOT**: 特定の理由がない限り従うべき推奨事項を示す。
- **MAY**: 任意の実装選択肢を示す。

構文の定義には拡張バッカス・ナウア記法 (EBNF) を使用する。
- `[ ... ]`: 省略可能（0回または1回）
- `{ ... }`: 0回以上の繰り返し
- `( ... | ... )`: いずれか1つの選択
- `" ... "`: 終端文字列トークン（文脈キーワードを含む）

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

### 2.5 予約語と組み込み識別子 (Keywords & Built-in Identifiers)

#### 2.5.1 予約語 (Reserved Keywords)
以下の小文字単語は言語予約語であり、字句解析器によって独立したキーワードトークンとして認識される。ユーザー定義の識別子として使用することはできない (MUST NOT)。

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

#### 2.5.2 組み込み識別子および文脈キーワード (Built-in Identifiers & Contextual Keywords)
以下の識別子は字句解析上はすべて一般の `Ident` トークンとして生成されるが、標準環境によって予約・保護されており、特定の構文位置では文脈キーワードとして照合される (MUST)。

- **属性（文脈キーワード）**: `Render`, `PreserveNativeOutlines`
- **幾何型名**: `Selector`, `PointRef`, `EdgeRef`, `StemPair`, `VerticalStemPair`, `HorizontalStemPair`, `TokenRef`
- **トポロジー・セレクタ基底**: `VerticalPair`, `HorizontalBar`, `Contour`, `Baseline`, `CapHeight`
- **幾何・組み込みプロパティ・修飾子**: `Width`, `Height`, `Extremes`, `Leftmost`, `Rightmost`, `Middle`, `Outer`, `Inner`, `Top`, `Bottom`, `Left`, `Right`, `length`
- **幾何操作メソッド**: `AlignToGrid`, `ConstrainTo`, `InterpolateBetween`, `Shift`, `ShiftX`, `ShiftY`
- **破壊・制御列挙子（文脈キーワード）**: `RandomSinglePoint`, `All`, `Discrete`, `Continuous`
- **Unsafe フラグ**: `IgnoreDof`, `RawPoints`, `AllowStackGlitch`, `AllowCorruptor`
- **組み込み関数**: `raw_pt(point_index: int) -> PointRef`（低級物理頂点参照関数。呼び出しには `unsafe(RawPoints)` が必須）
- **名前空間・内部保護型名**: `Tokens`, `void`

**保護規定**: 上記 2.5.2 節に列挙されたすべての識別子（`void` を含む）を、ユーザー定義の変数（`var`/`val`）、メモリテープ（`tape`）、ユーザー定義関数（`fn`）、または仮引数（`Param`）の識別子として宣言することは禁止される (MUST NOT)。違反時はコンパイルエラー **`TH011: DuplicateIdentifier`** を送出する（なお、`void` を `TypeName` の型注釈・戻り値型・キャスト先に記述した場合は 3.1 節に基づき **`TH051: UnknownType`** を送出する）。また、`tokens` ブロック内のトークン名定義（および `Tokens.ident` による参照）は `Tokens` 名前空間内に隔離されているため、上記識別子と衝突することなく合法的に使用可能である。

### 2.6 リテラル (Literals)

#### 2.6.1 数値および単位付きリテラル (Dimensioned Literals)
字句解析における最長一致（Maximal Munch）による減算演算子との競合を避けるため、数値リテラル自体は符号を含まない。負数は構文解析フェーズにおいて単項演算子 `-` としてパースされ、定数畳み込み（Constant Folding）される。16 進数表記による寸法指定（例: `0x80.funits`）は合法であり、コンパイル時に 10 進整数へと定数畳み込みされる。

`FUnitsLiteral`, `FramesLiteral`, および `PixelLiteral` は**数値部と単位サフィックスの間に空白を挟まない単一の字句トークン（Single Lexical Token）**として認識される (MUST)。`10 .funits` のように空白を含む記述は別個のトークン列（`IntLiteral`, `.`, `Ident`）となり、構文解析時に **`TH001: SyntaxError`** を送出する。

**字句スキャン・浮動小数点禁止境界**:
1. **単位サフィックスの識別子境界制約**: すべての単位サフィックス（`.px`, `.funits`, `.frames`）が単独の単位付きリテラルの一部として認識されるのは、当該サフィックスの直後に識別子後続文字 `[a-zA-Z0-9_]` が**直結していない場合のみ**とする (MUST)。たとえば `10.px_foo` や `0x10.funits2` は `px_foo` / `funits2` 全体が 1 つの `Ident` トークンとして最長一致（Maximal Munch）されるため、`IntLiteral`, `.`, `Ident` へと分割され型検査で **`TH059: UndefinedMember`** を送出する。同様に `10.5.px2` では `FloatPrefix` に `.px`（境界成立）ではなく識別子 `px2` が後続するため **`TH029: InvalidFloatLiteral`** を送出する。
2. 16 進プレフィックス `0x` で始まる数値リテラルには小数部は許容されない。`0x10.px`, `0x10.funits`, `0x10.frames` のように有効単位サフィックスが境界成立のもとで密着する場合は単一の単位付きリテラルを生成する。また、**数値部（`HexDigits` または `DecDigits`）の直後に 2 文字演算子 `..`（2.7 節の範囲区切り記号、例: `in 0x10..0x20`, `in 10..20`）が続く場合は、最長一致・2 文字先読みによって数値部を独立した `IntLiteral` として確定し、`..` を独立トークンとして切り出さなければならない (MUST)**。`HexDigits` の直後に単独の `.`（`..` を除く）と識別子（境界成立した単位サフィックスを除く `[a-zA-Z_]` 開始の識別子、例: `0x10.foo`, `0x10.px_foo`）が続く場合は、10 進整数リテラル（`16.foo`）と同様に `IntLiteral`, `.`, `Ident` としてトークン分割され、型検査で **`TH059: UndefinedMember`** を送出する。一方、`0x10.5` や `0x10.5.px` のように `HexDigits` の直後に単独の `.` と 10 進数字（`[0-9]`）が続く 16 進小数表記や、`..` ではなく単独 `.` の直後に有効単位・識別子のいずれも続かない場合は、不適合な字句・構文として **`TH001: SyntaxError`** を送出する。
3. 10 進数リテラルのスキャンにおいて、`.` の直後が 10 進数字である `FloatPrefix`（`DecDigits "." DecDigits`）が認識された場合（`..` に先行する `10..20` は上記 2 項により `DecDigits` + `..` として分離）、直後に識別子境界を満たす `.px` が密着していれば `PixelLiteral` を生成する。`FloatPrefix` に有効な `.px` 以外の単位や識別子（`.funits`, `.frames`, `.px2` 等、例: `10.5.funits`, `10.5.px2`）が続く場合、または単位を伴わない単独の浮動小数点記述（例: `10.5`）である場合は、コンパイルエラー **`TH029: InvalidFloatLiteral`** を送出しなければならない (MUST)。一方、`1.px` のように `.` の直後が独立した `.px` である場合は `IntLiteral` + `.px` として合法的に `PixelLiteral` へマッチする。

数値および単位付きリテラルの有効範囲および丸め規則は以下の通り厳格に検証される (MUST)：
1. **`IntLiteral` / `FUnitsLiteral` / `FramesLiteral`**:
   単独（または丸括弧で囲まれた式内、例: `-(2147483648.funits)`）における数値部の有効範囲は $[0, 2147483647]$（`0x7FFFFFFF`）である。ただし、丸括弧等を介さず直前に単項演算子 `-` が 1 回直接前置された式（`-IntLiteral`, `-FUnitsLiteral`, `-FramesLiteral`）においては、符号付き 32 ビット整数最小値 $-2,147,483,648$ を表現するため、リテラル部 `2147483648`（`0x80000000`）までが許容される。範囲を超過した場合はコンパイルエラー **`TH049: IntegerOverflow`** を送出する。
2. **`PixelLiteral`**:
   数値部は厳密 10 進・有理数演算による対称四捨五入（Round half away from zero）を用いて 26.6 固定小数点整数へと変換される (MUST)：
   $$\text{raw}_{26.6} = \operatorname{sgn}(v) \left\lfloor |v| \times 64 + 0.5 \right\rfloor$$
   単独（または丸括弧内）での変換後許容上限は $+2,147,483,647$ であり、丸括弧を介さず直前に単項 `-` が 1 回直接前置された `-PixelLiteral` の場合に限り変換後最小値 $-2,147,483,648$（例: `-33554432.0.px`）まで許容される。範囲を逸脱した場合はコンパイルエラー **`TH049: IntegerOverflow`** を送出する。

リテラルのパースに失敗した場合は、2.2 節の規定に基づきコンパイルエラー **`TH001: SyntaxError`** を送出する。

```regex
DecDigits       ::= [0-9]+
HexDigits       ::= "0x" [0-9a-fA-F]+
IntLiteral      ::= DecDigits | HexDigits
FloatPrefix     ::= DecDigits "." DecDigits

FUnitsLiteral   ::= IntLiteral ".funits"
FramesLiteral   ::= IntLiteral ".frames"
PixelLiteral    ::= ( IntLiteral | FloatPrefix ) ".px"
```

#### 2.6.2 文字列リテラル
ダブルクォーテーション `"` で囲まれた文字列（`glyph`, `metrics`, `kerning`, `compose` 等の宣言・命令引数専用であり、一般の式や `asm` ブロックの中では使用できない）。エスケープシーケンスとして `\n`, `\t`, `\"`, `\\` のほか、BMP 外（追加多言語面: SMP 等、`U+0000`〜`U+10FFFF`）を含む Unicode スカラー値を記述するための 16 進エスケープ `\u{X...}`（1〜6 桁の 16 進数）をサポートする (MUST)。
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

### 3.1 プリミティブ型および内部無値型 (Primitive Types & Internal `void`)
すべて小文字の型名として定義される。実行時ストレージおよび `fpgm` 関数のパラメータ・戻り値型として格納・受け渡し可能なスカラー型である。
- **`int`**: 符号付き 32 ビット整数（$-2,147,483,648 \sim 2,147,483,647$）。なお、実行時の算術オーバーフローは未定義動作（7.2 節）とする。
- **`bool`**: 真偽値（TrueType VM 上では `1` または `0`）。
- **`funits`**: フォント設計空間の整数絶対寸法型（Font Units）。
- **`px`**: 描画空間の 26.6 固定小数点ピクセル寸法型。
- **`frames`**: リアルタイム破壊エンジンにおける離散時間ステップ型。
- **内部無値種別 (`void`)**: 戻り値型を持たないユーザー定義関数（`fn f() { ... }`）および副作用専用の幾何操作メソッド（`AlignToGrid`, `ConstrainTo`, `InterpolateBetween`, `Shift`, `ShiftX`, `ShiftY`）が評価結果として生じる内部型である。`void` は 2.5.2 節の保護識別子であり、変数・関数等の識別子宣言に用いた場合は **`TH011: DuplicateIdentifier`**、型位置（`TypeName`）に記述した場合は **`TH051: UnknownType`** を送出する。`void` を返す式を値が必要な文脈（変数初期化、代入、演算、比較、引数渡し）で使用した場合は **`TH104: TypeMismatch`**（条件式内では **`TH107`**、`return` 内では **`TH017`** / **`TH021`**）を送出する。

### 3.2 幾何ハンドル型と参照規則 (Geometric Handle Types)
グリフ内の頂点集合・トポロジー関係・CVT 参照を表す **コンパイル時幾何ハンドル型（Compile-Time Handle Types）** である。
これらはコンパイル時に静的解決されるメタオブジェクトであり、**TrueType VM の実行時メモリ（可変変数 `var`, `tape<T, N>`, および `fpgm` 関数引数・戻り値）へ格納・受け渡しすることはできない (MUST NOT)**。`prep` ブロックおよび `fpgm` ブロック内部で幾何ハンドル型を指定・使用した場合は 5.5.4 節 2 項のコンテキスト禁止を優先し **`TH022: GeometricOpInPrepDisallowed`** を送出し、それ以外のコンテキスト（グリフまたは `compute` 内）において `var` 宣言の型または初期化式に幾何ハンドル型を指定した場合はコンパイルエラー **`TH054: NonStorableType`** を送出する。不変エイリアス束縛（`val p = VerticalPair.Leftmost;` 等）として宣言された場合に限り、Storage スロットを消費しないコンパイル時エイリアスとして利用可能である。

#### 3.2.1 幾何ハンドル型の継承・階層と種別
- **`Selector`**: 幾何要素の抽象ルート基底型（`PointRef`, `EdgeRef`, `StemPair` およびそのサブタイプは `Selector` のサブタイプ）。共通操作メソッド自体は持たず、`val s: Selector = ...;` のようなアップキャスト束縛に対して直接幾何メソッドを呼び出した場合は **`TH014: InapplicableSelectorMethod`** を送出する。
- **`PointRef`**: 単一の代表頂点参照（`Contour[i].Extremes.Top`, `raw_pt(int)`）。
- **`EdgeRef`**: 輪郭上の境界線分参照（`.Outer`, `.Inner`, `.Top`, `.Bottom`, `.Left`, `.Right`, `Baseline`, `CapHeight`）。生成元のトポロジーに基づき、**水平エッジ（$Y$ 軸拘束・変位）** または **垂直エッジ（$X$ 軸拘束・変位）** の方向属性を保持する。
- **`StemPair`**: 2 つの平行境界エッジからなるステムペアの抽象基底型。共通の `.Outer`, `.Inner`, `.AlignToGrid()` のみを認可し（`.Left`, `.Right`, `.Top`, `.Bottom`, `.Width`, `.Height` の呼び出しには具象型が必要であり、`StemPair` 抽象型上での呼び出し時は **`TH014: InapplicableSelectorMethod`**）、内部的に以下の 2 つの直交具象サブタイプに分化される：
  - **`VerticalStemPair`**（$\subset$ `StemPair`）: 垂直方向（左右境界）のステムペア（`VerticalPair.Leftmost`, `VerticalPair.Rightmost`）。
  - **`HorizontalStemPair`**（$\subset$ `StemPair`）: 水平方向（上下境界）のバーペア（`HorizontalBar.Middle`）。
- **`TokenRef`**: CVT トークンへのコンパイル時バインド参照型。以下の規則により解決・伝播される：
  1. `Tokens.val_ident`（丸括弧で囲まれた `(Tokens.val_ident)` 等のグルーピングを含む）が `ConstrainTo(...)` メソッドの実引数として渡された場合、または明示的に型注釈 `TokenRef` を付与した不変エイリアス宣言（`val t: TokenRef = Tokens.val_ident;`）の右辺として渡された場合に限り、`TokenRef` 型として解決される（`Selector` のサブタイプではない）。
  2. 一度 `TokenRef` 型として束縛された不変エイリアス変数 `t1` を、型注釈なしの後続の `val t2 = t1;`（または `ConstrainTo(t1)`）へ渡した場合、`t2` の型は `t1` から **`TokenRef` 型としてそのまま推論・伝播される**。
  3. 型注釈なしの `val t = Tokens.val_ident;` や算術・比較式評価においては、5.2.1 節に従い実行時 `px` 型（`RCVT[]`）として評価される。

#### 3.2.2 トポロジー中間式・インデックス制約・トワイライトゾーン確保
1. **トポロジー中間エンティティ**:
   `Tokens`, `VerticalPair`, `HorizontalBar`, `Contour[expr]`, `Contour[expr].Extremes` および `StemPair.Width` / `StemPair.Height` はメンバーチェーンまたはインデックスアクセスの中間構造であり、単独の式や変数束縛の値として評価することはできない (MUST NOT)。単独評価された場合はコンパイルエラー **`TH014: InapplicableSelectorMethod`**（`Tokens` 名前空間に対する未知トークン参照は **`TH005: UndefinedToken`**）を送出する。また、`Contour` に対するインデックスなしアクセス（`Contour.Extremes` 等）や関数呼び出し形式（`Contour(0)`）も **`TH014: InapplicableSelectorMethod`** を送出する。
2. **`Contour[expr]` および `raw_pt(expr)` のインデックス制約**:
    - `Contour[expr]` のインデックス式 `expr` は、**0 以上のコンパイル時定数整数 `int`（$0 \le \text{expr} < \text{ContourCount}$）でなければならない (MUST)**。3.4.3 節の定数優先順位に基づき、動的変数式が渡された場合は期待型判定に優先して **`TH044: ConstantExpressionRequired`** を送出し、定数式かつ `int` 以外の型が渡された場合は **`TH104: TypeMismatch`** を送出する（**`TH044` ＞ `TH104` ＞ `TH108`**）。インデックスが範囲 $[0, \text{ContourCount}-1]$ を逸脱した場合（負数または輪郭総数以上）はコンパイルエラー **`TH108: ContourIndexOutOfBounds`** を送出する。
    - `raw_pt(point_index)` の引数 `point_index` も静的解決のため**コンパイル時定数整数 `int` 式**でなければならない (MUST)。動的式が渡された場合は期待型判定に優先して **`TH044: ConstantExpressionRequired`**、定数式かつ非 `int` 型時は **`TH104: TypeMismatch`** を送出する（**`TH044` ＞ `TH104`**）。なお、`point_index < 0` または `point_index ≥ TotalGlyphPoints`（`65535` 超を含む）の整数が指定された場合は静的エラーとせず、5.3 節の DoF 無効扱いおよび 7.2 節 4 項の未定義動作として処理する（6.3 節参照）。
3. **トワイライトゾーン（Zone 0）の確保条件**:
   コンパイラはグリフ、`prep`、および `fpgm` 内の以下の状況において TrueType のトワイライトゾーン（Zone 0）ポイントを暗黙的または明示的に確保し、5.2 節に定めるコールグラフ到達可能ベースでの同時確保上限へ算入する：
   - (a) 標準コンパイルの Phase 5 `InterpolateBetween` はトポロジカル順の Zone 1 輪郭頂点間 `IP[]`（元の輪郭座標 `Zone1.org` をそのまま保持するため $\text{AnchorPoints}_g = 0$）で直接実行されるが、複合的な整列基準処理等において元の輪郭頂点を破壊せずに中間参照位置を一時保持するためにコンパイラ（または拡張最適化）が暗黙確保する仮想アンカーポイント（数 $\text{AnchorPoints}_g$）が存在する場合、仮想アンカーは 5.2 節の規定により、`prep`、**`prep` から到達可能な `fpgm` 関数（$\text{Reachable}(\text{prep})$）**、当該グリフ `g` の `asm`、および `g` から到達可能な `fpgm` 関数 `f` の `asm` が参照する生 Zone 0 インデックス領域 $[0, \text{BaseZ0}_g - 1]$ の直後（インデックス $\text{BaseZ0}_g$ 以降）へ非重複配置される (MUST)。なお、TrueType VM の `SCFS[]` 命令は `Zone0.cur`（現在座標）のみを設定し `Zone0.org`（元の座標、初期値 `(0, 0)`）を更新しないため、$\text{AnchorPoints}_g > 0$ の仮想アンカーを `IP[]` 等の原座標依存命令の基準点として使用する実装では、生の `SCFS[]` 単独ではなく必ず事前に CVT ＋ `MIAP[0]` 等によって `Zone0.org` を正規初期化した上で使用しなければならない (MUST)。
   - (b) グリフ、`prep`、または**到達可能な** `fpgm` 内の `unsafe(AllowStackGlitch) { asm { ... } }` において、5.2 節に定める決定的抽象スタック解析規則（制御構文 `if`/`else`/`while`/`for` の分岐・バックエッジ不動点解析を含む）のもとで Zone 0（`SZP0`, `SZP1`, `SZP2`, `SZPS` による定数 `0` 切替）と非負の定数ポイント番号 $p \ge 0$ が静的に確定された場合（最大定数インデックス $p + 1$、最小 1 点確保）。なお、`asm` 内で計算結果により動的に Zone 0 ポイント番号が指定される場合や負の定数インデックスが指定される場合の超過操作は 7.2 節 9 項の未定義動作とする。
   コンパイラが静的に算定した同時確保 Zone 0 ポイント数 `maxTwilightPoints` が TrueType 上限（65,535）を超過した場合は、コンパイルエラー **`TH109: TwilightPointOverflow`** を送出する。

### 3.3 メモリテープ型 (Tape Types)
- **`tape<T, N>`**: TrueType の Storage Area（`RS` / `WS`）の連続したスロットに直接マップされる固定長配列。
  - **要素型・スコープ・長さ式の決定論的診断優先順位**: `tape<T, N>` 宣言（`TapeDecl`）における診断は、**① 要素型・スコープ検証（`TH051: UnknownType` ＞ `TH022: GeometricOpInPrepDisallowed`（`prep` または `fpgm` 内で幾何ハンドル型を指定した場合） ＞ `TH045: InvalidTapeDeclarationScope`（`fn` 内部・制御構文・`unsafe` ブロック内での宣言） ＞ `TH103: InvalidTapeElementType`（グリフ/`prep`/`compute` 直下で非幾何の不正要素型、例: 入れ子 `tape` を指定した場合）） ＞ ② 長さ式 `N` 検証（`TH044` ＞ `TH104` ＞ `TH031`）** の優先順で送出する (MUST)。たとえば `tape<void, 10> a;` や `tape<UnknownFoo, 10> a;` は常に **`TH051`**、`prep { tape<PointRef, x> a; }` や `fpgm { fn f() { tape<PointRef, x> a; } }` は長さ式 `x` より要素型/コンテキストを優先して **`TH022`**、`unsafe { tape<int, x> a; }` は **`TH045`**、`fpgm { fn f() { tape<tape<int, 2>, 10> a; } }` は **`TH045`**、`compute { tape<int, x> a; }` は **`TH044`** となる。
  - **`VariableDecl` の型注釈および値としての `tape` 使用禁止**: `tape` は独立宣言 `TapeDecl` 専用の固定長記憶領域であり、第一級値（First-class value）ではない。`var`/`val` 変数宣言（`VariableDecl`）の型注釈に `tape` または `tape<T, N>` を記述すること（例：`var x: tape<int, 5> = arr;`, `var y: tape = 0;`）、ならびに `tape` 識別子をインデックスアクセス `[expr]` や `.length` を伴わずに値式として単独評価・代入・返却・引数渡しすること（例：`val x = arr;`, `return arr;`, `foo(arr)`, `arr + 1`, `arr;`）は全面的に禁止される (MUST NOT)。`VariableDecl` の型注釈が未知要素型なら `TH051`、`prep`/`fpgm` 内幾何要素型なら `TH022` を優先し、それ以外の `tape` 型注釈および `tape` 識別子の値評価（単独式文 `arr;` を含む）はすべてコンパイルエラー **`TH104: TypeMismatch`** を送出する。
  - **要素型制約**: 要素型 `T` は **`int`, `bool`, `funits`, `px`, `frames`** のいずれかでなければならない (MUST)。上記優先順位のもとで適合外の既知型が指定された場合はエラー **`TH103: InvalidTapeElementType`** を送出する。
  - 長さ `N` は **正のコンパイル時定数整数かつ $0 < N \le 65534$** でなければならない (MUST)。スロット 0 が予約レジスタとして常に消費されるため、単一の `tape` であっても最大許容長は 65,534 である。定数畳み込み不能な動的変数式が渡された場合はコンパイルエラー **`TH044: ConstantExpressionRequired`**、型が `int` でない場合は **`TH104: TypeMismatch`**、$N \le 0$ または $N > 65534$ の場合はコンパイルエラー **`TH031: InvalidTapeLength`** を送出する。また、フォント全体で要求される Storage スロット総数が 65,535 を超過する場合はコンパイルエラー **`TH101: StorageOverflow`** を送出する。
  - **宣言スコープ制約**: `tape` は Storage Area の静的割当プロトコルに基づき、グローバル空間（`prep` 直下）またはグリフ直下およびその `compute` ブロック直下でのみ宣言可能である (MUST)。**ユーザー定義関数（`fn`）の内部、あらゆるネストした制御構文ブロック（`prep` または `compute` 内の `if`, `else`, `while`, `for`）、および `prep` やグリフ内のあらゆる `unsafe { ... }` 内部ブロックにおける `tape` 宣言は禁止され、試行時は上記優先順位に従いコンパイルエラー `TH045: InvalidTapeDeclarationScope`（`prep`/`fpgm` 内の幾何要素型は `TH022`）を送出する**。
  - **インデックス式の型制約**: `tape` のインデックスアクセス `arr[expr]` における `expr` は、**厳格にスカラー整数 `int` 型に評価されなければならない (MUST)**。単位型や `bool` を指定することは禁止され、違反時はコンパイルエラー **`TH104: TypeMismatch`** を送出する。なお、`tape`（および組み込み `Contour`）以外の式に対してインデックスアクセス `[...]` を行った場合はコンパイルエラー **`TH066: NotIndexable`** を送出する。
  - **`.length` プロパティおよびメンバーアクセス**: すべての `tape<T, N>` インスタンスは、読み取り専用のコンパイル時定数プロパティ **`.length`**（型: `int`、値: $N$）を保持し、式の中で `ident.length` として参照可能である。`.length` への代入はコンパイルエラー **`TH008: InvalidLValue`** を送出する。`tape` に対する `.length` 以外の不明なプロパティ参照、またはプリミティブ型・非セレクタ型へのメンバーアクセスに対しては、コンパイルエラー **`TH059: UndefinedMember`** を送出する。
  - **非共有割当と 0 バックジャンプ正規ゼロ初期化保証**: 同一グリフ内に複数の `compute` ブロックが並存し 3.7 節のブロックスコープ規則により同名の `tape` が別の兄弟ブロックで再宣言された場合であっても、コンパイラは各 `tape` 宣言（グリフ直下および各 `compute` ブロック直下）に対して互いに重複しないユニークなエフェメラル Storage スロット（サイズ総和 $\text{tapeLen}_g$、スロット非再利用）を個別に割り当てる (MUST)。確保された全 Storage スロット（基底 $\text{base} \ge 1$、長さ $0 < N \le 65534$）は、グリフ描画開始時（グローバル `tape` は `prep` 開始時、スタック深度 $d = 0$）に FreeType `TT_RunIns` 後方ジャンプ上限を超過しない以下の **0 バックジャンプ正規ゼロ初期化列** で自動的にゼロクリア（各型の `0` 値）される (MUST)：
    - **$N \le 16$**: インライン直線展開 `PushConst32(base + i); PUSHB[0] 0; WS[];`（$i = 0, \dots, N-1$；後方ジャンプ `0` 回、呼出ネスト深度 `0`、スタックピークは $\text{base} + N - 1 < 32768$ なら `2`、$\ge 32768$ なら `3`）。
    - **$N > 16$**: 開始アドレス `PushConst32(base)` をカーソル引数としてスタックに積み、$N$ の 16 要素ブロック数 $q = \lfloor N / 16 \rfloor \in [1, 4095]$ の二進展開（$b_j = (q \gg j) \ \& \ 1 = 1$ となる各ビット $j \in [0, k]$、ここで $k = \lfloor \log_2(N / 16) \rfloor \in [0, 11]$）に従って**非再帰・階層化 0 バックジャンプ共有 `fpgm` ヘルパ群 `tz_0..tz_k`**（必要段のみ自動合成し `ReferencedCompilerHelpers`・`TH110`・`TH111`・`TH112` に算入）を順次呼び出す。葉ヘルパ **`tz_0`** はスタック上のカーソル `cursor` を 16 連続スロット分インライン消去（`DUP[]; PUSHB[0] 0; WS[]; PUSHB[0] 1; ADD[];`［1 要素 `7 B`］を 16 回直列展開、実測約 **`116 B`**・VM 命令 80+1 個・カーソル上追加ピーク `+2`［`d = 0` 時総深度 `3`］・`funcStorage = 0`・`callDepth = 1`・`0` バックジャンプ）して `cursor + 16` を残して復帰し、上位ヘルパ **`tz_j`**（$1 \le j \le 11$）は `tz_{j-1}` を連続 2 回呼び出す（`PushConst32(fid_{j-1}); CALL[]; PushConst32(fid_{j-1}); CALL[];`、`~10 B`・`funcStorage = 0`・`callDepth = j + 1`・`0` バックジャンプ）。最後に端数 $r = N \bmod 16 \le 15$ 要素を同直線列 `DUP[]; PUSHB[0] 0; WS[]; PUSHB[0] 1; ADD[];` でインライン消去し、終端カーソルを `POP[]` で破棄する。最大長 $N = 65,534 = 4095 \times 16 + 14$ でも後方ジャンプ **`0` 回**（`prep` および `glyf (npts = 1)` 双方で FreeType 実機 `err = 0`・スロット 0 非破壊）、最大呼出深度 **`12` $\le 32$**（`TH112`）、`fpgm` 増加実測約 **`226 B`**、呼出側実測約 **`137 B`**、総 VM 命令数約 **`348,097` $< 1,000,000$**、入口 `d = 0` 上の最大スタックピークは **`3`**（$\text{base}, \text{fid} \ge 32768$ でもプッシュ幅 $w \le 2$ のため `1 + 2 = 3`）に厳密収容される（Lean 4 定理 `tape_zero_stratified_tz_covers_65534`, `rc61_helper_table_tz_and_schrage_consistent` により証明済み）。
  - **静的・動的境界検査および Safe クランプ正規展開**: `tape` に対する定数インデックスアクセスにおいて、範囲 $[0, N-1]$ を逸脱したアクセスはコンパイルエラー **`TH025: IndexOutOfBounds`** を送出する (MUST)。動的インデックスアクセスに対しては、Safe モードでは他領域破壊を防ぐため追加 Storage スロット 0 の正規クランプ列 **`[idx]; PUSHB[0] 0; MAX[]; PushConst32(N - 1); MIN[];`**（$[0, N-1]$ 制限；5.2 節通り非リーク時 $\operatorname{relPeak}(\text{clamped\_idx}) = \max(\operatorname{relPeak}(\text{idx}), \ 1 + w(N - 1))$、リーク時 $\max(\operatorname{peak}_{d_{\text{cur}}}(\text{idx}), \ d_{\text{after\_idx}} + w(N - 1))$）が自動合成される（`unsafe` スコープ内ではクランプ省略により $\text{clamped\_idx} = \text{idx}$ とし、範囲外アクセスは未定義動作、7.2 節参照）。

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
| `bool` | `==`, `!=` | `bool` | **`bool`** | 真偽値の等価性比較（順序比較 `<, <=, >, >=` は不可） |
| — | `+`, `-` | **`T`** | **`T`** | **単項算術演算**（`T` $\in$ { `funits`, `px`, `frames`, `int` }） |
| — | `!` | `bool` | **`bool`** | 論理否定（単位型・整数への適用は `TH024`） |
| — | `~` | `int` | **`int`** | ビット反転（単位型・真偽値への適用は `TH024`） |

※比較および定数演算規則の詳細：
- **ゼロ多相性の適用境界**: 上表の「`0` (リテラル)」としてゼロ多相性が適用されるのは、定数畳み込み前の構文上において単独のスカラー整数リテラル `0` または `0x0`（直前に単項演算子 `+` または `-` が付いた `+0`/`-0` および丸括弧 `(0)` を含む）として記述された場合に限定される (MUST)。算術定数式（例: `1 - 1`）、`tokens { const Z = 0; }` の定数参照、および `int` 型変数はスカラー `int` として扱われ、単位型との比較には `TH038` が送出される。
- 異なる単位型同士の比較（例: `10.funits == 10.px`）、順序比較不適合な型への適用（`true < false`）、および `bool` とスカラー整数（`true == 0` 等）の比較は禁止され、コンパイルエラー **`TH023: RelationalTypeMismatch`** を送出する。
- リテラル `0` 以外のスカラー整数式と単位型の比較（例: `10.funits == 5`, `10.funits == (1 - 1)`）は禁止され、コンパイルエラー **`TH038: InvalidZeroComparison`** を送出する。
- `bool` に対する算術演算および二項ビット演算は禁止され、エラー **`TH104: TypeMismatch`** を送出する。不適合な単項演算子の適用は表の規定に基づきエラー **`TH024: UnaryTypeMismatch`** を送出する。
- **定数除算・剰余の内部表現オーバーフロー規則**: 定数畳み込み時の除算・剰余における除数の内部値 `0`、および左オペランドの**内部 32 ビット表現値**が符号付き最小値 `-2,147,483,648`（`int`: `-2147483648`、`funits`: `-2147483648.funits`、`frames`: `-2147483648.frames`、`px`: `-33554432.0.px`）であり、かつ右オペランドの**内部表現値**が `-1`（`int`: `-1`、`funits`: `-1.funits`、`frames`: `-1.frames`、`px`: 26.6 変換後内部表現 `-1` を持つ `-0.015625.px` 等；スカラー除算の `-1` を含む）となる定数除算はすべて 32 ビットオーバーフローとしてエラー **`TH106: DivisionByZero`** を送出する（一方、`(-33554432.0.px) / (-1.px)` は内部表現 $(-2147483648) / (-64) = +33554432$ でありオーバーフローしないため正常評価される）。同条件下（左内部値 `-2,147,483,648` かつ右内部値 `-1`）の定数剰余演算 `%`（`(-2147483648) % (-1)`、`(-33554432.0.px) % (-0.015625.px)`、`(-33554432.0.px) % (-1)` 等）は、任意の整数の内部値 $\pm 1$ による剰余が数学的に `0` であり表現可能であるため、特例として各型のゼロ値 **`0`** に評価される (MUST)。
- 定数畳み込み時のシフト演算においてシフト量が範囲 $[0, 31]$ 外の場合は **`TH061: InvalidShiftAmount`**、算術演算・単項演算・左シフト等の結果が 32 ビット符号付き整数範囲 $[-2147483648, 2147483647]$ を超過した場合は **`TH049: IntegerOverflow`** を送出する。
- **定数畳み込み検査と実行時短絡評価の分離**: 短絡論理演算（`false && expr` や `true || expr`）であっても、コンパイル時の定数部分式に対する静的検査（型検査、`TH049`、`TH106`、`TH061`）は左右両辺のすべての定数部分式に対して対称に適用される (MUST)（たとえば `false && (1 / 0 == 0)` は `TH106` となる）。一方、右辺が動的式（`false && (x / 0 == 0)` 等）である場合はコンパイル時 `TH106` は送出せず、実行時の短絡分岐（5.5.5 節）および動的ゼロ除算ガード（5.5.7 節）に委ねられる。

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

#### 3.4.3 コンパイル時定数式 (`ConstExpr`) の厳密定義
本仕様においてコンパイル時定数式（一般の要求文脈では違反時に **`TH044: ConstantExpressionRequired`**、`compose @(x, y)` オフセット式では 5.5.6 節に基づき **`TH041: DynamicComponentOffsetDisallowed`** を送出する対象、すなわち `tokens`、`metrics`、`kerning`、`compose @(x, y)`、`tape<T, N>` の長さ `N`、`Contour[expr]`、`raw_pt(expr)`、`when (ppem)` の変位式、`stab` の `interval`・`inject_bytecode_glitch` および `displacement` 内 `default`・`exceptions` 変位式等；なお `when (ppem)` の範囲指定 `MatchRange` は 4.4 節 EBNF により `IntLiteral` のみを受理し、非リテラル記述時は構文解析エラー **`TH001: SyntaxError`** となる）として適格と認められる式集合 `ConstExpr` は、以下の帰納的定義に厳密に限定される (MUST)：
1. **リテラル**: `IntLiteral`、`FUnitsLiteral`、`FramesLiteral`、`PixelLiteral`、および真偽値リテラル（`true` / `false`）。
2. **不変定数トークン**: 宣言済みの `Tokens.const_ident`。
3. **メモリテープ長プロパティ**: 宣言済みの可視 `tape` インスタンスに対する `ident.length`。
4. **設計空間文脈における `Tokens.val_ident`**: 5.2.1 節に規定されるコンパイル時設計空間定数コンテキスト（`tokens` ブロック内、`metrics` 式、`kerning` 式、および `compose` オフセット式 `@(x, y)`）の内部に限り、`Tokens.val_ident` は定数 `funits` 値として `ConstExpr` に含まれる（`prep`, `fpgm`, `compute`, `when`, `unsafe`, `stab`, `glyph` 直下の式では動的 `RCVT[]` 評価となるため非定数であり、`TH044` の対象となる）。
5. **定数演算と括弧**: 有効な `ConstExpr` のみをオペランドとする 3.4 節の単項・二項演算式および丸括弧 `(ConstExpr)`（ただし 3.4 節の定数畳み込み例外 `TH049`/`TH106`/`TH061` 等に違反しないこと）。
6. **非 `ppem` 依存キャスト**: `expr` が `ConstExpr` である `cast<T>(expr)` のうち、**`cast<px>(funits)` および `cast<funits>(px)` を除く**もの（同一型キャスト、`int <-> funits`、`int <-> frames`、`int <-> px`、`int <-> bool`；ただし `cast<px>(int)` での $\text{int} \times 64$ による 32 ビット／26.6 範囲超過時は 3.5 節の通り **`TH049: IntegerOverflow`** とする）。
- **動的式（非 `ConstExpr`）および定数性優先順位**: 実行時組み込み式 `ppem`、解像度依存変換 `cast<px>(funits)`・`cast<funits>(px)`、実行時文脈での `Tokens.val_ident`、すべてのローカル／グローバル変数（不変束縛 `val` 変数を含む）、`tape` 要素アクセス、およびユーザー定義関数呼出 `fn(...)` は Storage / VM 実行を要する動的式であり、定数要求文脈で使用した場合はすべて **`TH044: ConstantExpressionRequired`**（ただし `compose @(x, y)` オフセットでは **`TH041: DynamicComponentOffsetDisallowed`**）を送出する (MUST)。なお、コンテキスト／権限禁止（`TH022`/`TH032`/`TH056`/`TH014`/`TH007`）および式自体の内部構文・型・畳み込みエラー（3.4 節型不整合や `TH049`/`TH106`/`TH061` 等）が存在しない限り、定数式が要求されるすべての文脈における期待型・値域検査の優先順位は、3.3 節（`tape<T, N>`）と一貫して **定数性違反（`TH044`、ただし `compose @(x, y)` は `TH041`） ＞ 期待型不一致（`TH104`） ＞ 値域・境界エラー（`TH031`, `TH052`, `TH063`, `TH108`）** とする (MUST)。

### 3.5 明示的型変換 (Explicit Casting) とフォント解像度基準
異なる型間の暗黙の型強制（Implicit Coercion）は禁止される。型変換は `cast<T>(expr)` 構文を用いて明示的に行わなければならない (MUST)。
`cast<T>(expr)` に存在しない型名を指定した場合は **`TH051: UnknownType`** を送出し、以下の表に認可されていない組み合わせ（例: `cast<frames>(px)`, `cast<px>(frames)`, `cast<bool>(px)`, 幾何ハンドル型のキャスト、`tape` 型のキャスト等）を指定した場合はコンパイルエラー **`TH104: TypeMismatch`** を送出する。

| 対象型 `T` | 入力式 `expr` の型 | 変換規則・振る舞い |
| :--- | :--- | :--- |
| **`T`** | **`T`** ($T \in \{\text{int}, \text{bool}, \text{funits}, \text{px}, \text{frames}\}$) | 恒等変換（値を変更せずそのまま返却） |
| **`px`** | **`funits`** | 26.6 固定小数点へ変換（下記数式参照、対称四捨五入） |
| **`funits`** | **`px`** | 設計寸法へ逆変換（下記数式参照、$\text{PPEM}=0$ 時 `0.funits`） |
| **`px`** | **`int`** | 整数値を 26.6 固定小数点へスケーリング（$\text{int} \times 64$；定数畳み込み時に $[-2^{31}, 2^{31}-1]$ 超過、例 `cast<px>(33554432)` は **`TH049: IntegerOverflow`**、実行時超過は 7.2 節 7 項） |
| **`int`** | **`funits`**, **`frames`** | 単位属性を剥離し生スカラー整数値として取得 |
| **`int`** | **`px`** | 26.6 固定小数点スケールを除去（$\operatorname{trunc}(\text{px} / 64)$、ゼロ方向丸め） |
| **`funits`** | **`int`** | スカラー整数値を設計寸法値として再解釈 |
| **`frames`** | **`int`** | スカラー整数値を離散時間ステップ値として再解釈 |
| **`int`** | **`bool`** | `false` $\to 0$, `true` $\to 1$ |
| **`bool`** | **`int`** | `0` $\to$ `false`, 非ゼロ $\to$ `true`（`1` に正規化） |

#### 3.5.1 解像度変換数式および中間積・極値オーバーフロー防止
言語仕様におけるフォント全体の固定基準解像度 `unitsPerEm` は **`2048`**（TrueType 標準推奨値）である。したがって変換係数 $64 / 2048 = 1 / 32$ に基づき、変換式は以下の通り簡約・定義される：

- **`cast<px>(funits_expr)`**:
  $$\text{px}_{(26.6)} = \operatorname{sgn}(\text{funits}) \left\lfloor \frac{|\text{funits}| \times \text{PPEM}}{32} + 0.5 \right\rfloor$$
- **`cast<funits>(px_expr)`**（$\text{PPEM} = 0$ 時は `0`）：
  $$\text{funits} = \begin{cases} 0 & (\text{PPEM} == 0) \\ \operatorname{sgn}(\text{px}) \left\lfloor \frac{|\text{px}_{(26.6)}| \times 32}{\text{PPEM}} + 0.5 \right\rfloor & (\text{PPEM} > 0) \end{cases}$$

32 ビット符号付き VM スタックにおける中間積（$|\text{funits}| \times \text{PPEM} \times 64$ や $|\text{px}| \times 2048$）および入力最小値 $-2,147,483,648$ に対する単純な `ABS[]` 実行時のオーバーフローを防止するため、コンパイラは 7.3.4 節に規定する正規リファレンスアルゴリズム（商・剰余分解、5 ステップ倍々モジュラ乗算 `mod_mul_div`、および $\text{PPEM} = 1$ / $-2^{31}$ 極値特例処理）を適用し、**出力値が 32 ビット符号付き整数範囲に収まる全入力（$-2^{31}$ を含む）に対して中間オーバーフローを発生させない等価コードを生成しなければならない (MUST)**。

### 3.6 セレクタ型ごとのメソッド適用認可規則
各セレクタ型に対して呼び出し可能な幾何操作メソッドおよびプロパティは、以下の表に限定される (MUST)。不適合な呼び出し（具象セレクタ上の未知メンバー参照、中間エンティティ単独での評価、`Selector` 直接操作、`StemPair` 抽象型上での軸固有メンバーアクセス、`VerticalPair.Leftmost.Height` や `HorizontalBar.Middle.Width` 等の軸不整合アクセス）はコンパイルエラー **`TH014: InapplicableSelectorMethod`** を送出する。指定された幾何トポロジー要素がグリフ内に存在しない場合はコンパイルエラー **`TH004: UndefinedSelector`** を送出する。また、同一頂点・同一軸に対して複数の静的拘束（`AlignToGrid`/`ConstrainTo`）が重複する場合、Phase 2 静的拘束と Phase 5 の `InterpolateBetween` が同一頂点・同一軸で競合する場合、または同一頂点・同一軸に対し複数の `InterpolateBetween` が重複指定された場合は、警告 **`TH203: OverConstrained`** を送出し、後段・後出の操作が当該軸座標を上書き適用する（**単一ステム同値エイリアスの冪等性例外**: `I`, `l`, `1`, `T`, `f`, `i`, `j`, `r`, `t` のように垂直ステムが 1 本のみのグリフで `VerticalPair.Leftmost` と `VerticalPair.Rightmost` が**完全に同一の物理ステムペア**［同一の `.Outer` / `.Inner` 頂点集合］へ解決される場合、双方のエイリアスに対して完全に同一の静的拘束［双方とも `.AlignToGrid()`、または双方とも同一 CVT インデックス `tok` を指す `.Width.ConstrainTo(tok)`］を呼び出したものは**冪等重複**として 1 回のみ発行し、**`TH203` を送出してはならない (MUST NOT)**。異なる CVT インデックスの指定や `.AlignToGrid()` と `.Width.ConstrainTo(...)` の混在等の競合指定は引き続き `TH203` を送出する。なお Phase 3 動的変位と `InterpolateBetween` の競合は `TH062` で禁止され、Phase 4 の `when` デルタと `InterpolateBetween` の併用は Post-IP 再スケジュールにより合法であり競合警告対象外とする）。

| セレクタ型 | 認可されるメンバー・メソッド呼び出し | 戻り値型 / 振る舞い |
| :--- | :--- | :--- |
| **`StemPair`** | `.Outer`, `.Inner` | `EdgeRef`（抽象基底共通の外側／内側境界エッジ取得） |
| **`StemPair`** | `.AlignToGrid()` | 主境界エッジ代表点を対応軸グリッドに乗せ、副エッジ代表点を整列させた上で、各エッジの非代表点を Phase 2 内で即座に `SHP` 追従させる（Phase 2a / 2b）。 |
| **`VerticalStemPair`** | `.Outer`, `.Inner`, `.Left`, `.Right` | `EdgeRef`（**垂直エッジ**の取得） |
| **`VerticalStemPair`** | `.Width.ConstrainTo(TokenRef)` | 当該軸で `.Outer.AlignToGrid()` が未指定の場合、主境界エッジ（`.Outer`）代表点を非丸め `MDAP[0]` で Touch（`RP0`/`RP1` 設定）して `.Outer` 非代表点を `SHP[1]` 追従させ（`.Outer.AlignToGrid()` 併用時は `MDAP[1]`＋`SHP[1]` へ統合し 1 回のみ発行・`TH203` なし）、その上で副境界エッジ（`.Inner`）代表点を `MIRP` により CVT トークン値で水平距離拘束し、`.Inner` の非代表点を `SHP[0]` 追従させる（Phase 2b）。 |
| **`VerticalStemPair`** | `.AlignToGrid()` | 主垂直エッジ（`.Outer`）を $X$ グリッドに乗せ（`MDAP[1]`）、副垂直エッジ（`.Inner`）代表点を `MDRP` で整列させた上で、双方のエッジ構成点を Phase 2b 内で `SHP` 追従させる（Phase 2b）。 |
| **`HorizontalStemPair`** | `.Outer`, `.Inner`, `.Top`, `.Bottom` | `EdgeRef`（**水平エッジ**の取得） |
| **`HorizontalStemPair`** | `.Height.ConstrainTo(TokenRef)` | 当該軸で `.Outer.AlignToGrid()` が未指定の場合、主境界エッジ（`.Outer`）代表点を非丸め `MDAP[0]` で Touch（`RP0`/`RP1` 設定）して `.Outer` 非代表点を `SHP[1]` 追従させ（`.Outer.AlignToGrid()` 併用時は `MDAP[1]`＋`SHP[1]` へ統合し 1 回のみ発行・`TH203` なし）、その上で副境界エッジ（`.Inner`）代表点を `MIRP` により CVT トークン値で垂直厚み拘束し、`.Inner` の非代表点を `SHP[0]` 追従させる（Phase 2a）。 |
| **`HorizontalStemPair`** | `.AlignToGrid()` | 主水平エッジ（`.Outer`）を $Y$ グリッドに乗せ（`MDAP[1]`）、副水平エッジ（`.Inner`）代表点を `MDRP` で整列させた上で、双方のエッジ構成点を Phase 2a 内で `SHP` 追従させる（Phase 2a）。 |
| **`EdgeRef`** | `.AlignToGrid()` | エッジ上の代表点を該当軸グリッドに乗せ（`MDAP[1]`）、同エッジの全構成頂点を Phase 2 内で即座に `SHP` 追従させる（水平なら Phase 2a、垂直なら Phase 2b）。 |
| **`EdgeRef`** | `.Shift(px)` | エッジの固有軸（水平エッジ $\to Y$ 軸、垂直エッジ $\to X$ 軸）へ当該エッジの全構成頂点を直接ピクセル変位させる。 |
| **`EdgeRef`** | `.ShiftX(px)` / `.ShiftY(px)` | エッジの全構成頂点を指定軸方向（$X$ または $Y$）に直接ピクセル変位させる。 |
| **`PointRef`** | `.AlignToGrid()` | 当該頂点を丸め吸着させる（`Top`/`Bottom` $\to$ Phase 2a `SVTCA[0]`+`MDAP[1]`、`Left`/`Right` $\to$ Phase 2b `SVTCA[1]`+`MDAP[1]`、`raw_pt` $\to$ Phase 2a および Phase 2b 双方への 2 分割 `MDAP[1]`）。 |
| **`PointRef`** | `.ShiftX(px)` / `.ShiftY(px)` | 当該頂点を単独で $X$ または $Y$ 軸方向に変位させる。 |
| **`PointRef`** | `.InterpolateBetween(PointRef, PointRef)` | 2 つの拘束頂点の中間位置に当該頂点を補間配置する（`IP[]`、Phase 5）。 |

#### 3.6.1 幾何仕様の厳密規定
1. **`.Outer` と `.Inner` の幾何学的定義および `StemPair` 主・副エッジ規定**:
   グリフ設計空間の外接矩形中心（水平中心 $X_{\text{mid}} = \frac{x_{\min} + x_{\max}}{2}$、垂直中心 $Y_{\text{mid}} = \frac{y_{\min} + y_{\max}}{2}$）を基準とし、ステムを構成する 2 本の境界エッジのうち、中心からより遠い側の境界を **`.Outer`（外側境界）**、中心により近い側の境界を **`.Inner`（内側境界）** と定義する。両エッジの中心からの距離が完全に等しい場合は、垂直ステムでは左境界、水平バーでは下境界を `.Outer` とし、他方を `.Inner` とする。
    - **主境界エッジ・副エッジの割り当て**: `StemPair.AlignToGrid()` および `.Width.ConstrainTo(...)` / `.Height.ConstrainTo(...)` において、**主境界エッジ（基準・親側）は常に `.Outer`、副エッジ（従属・子側）は常に `.Inner`** と定義される (MUST)。したがって、`StemPair.AlignToGrid()` は `.Outer` 代表点をグリッド吸着（`MDAP[1]`；`[PreserveNativeOutlines]` 時は `MDAP[0]`）して `.Inner` 代表点を `MDRP` で整列させ、**双方のエッジの非代表点を Phase 2 内で即座に `SHP` 追従する**（主エッジ `.Outer` は `RP1` 参照の `SHP[1]`、副エッジ `.Inner` は `RP2` 参照の `SHP[0]`）。一方、`Width/Height.ConstrainTo(TokenRef)` においても、TrueType の `SRP0[]` 単独では `.Outer` が未 Touch のまま残り同一輪郭上の他操作後の `IUP` により `.Outer` が移動・ステム崩壊し得るため、当該軸で `.Outer.AlignToGrid()` が明示併用されていない場合は **`.Outer` 代表点に非丸め `MDAP[0]`（`RP0 = RP1 = p_outer` かつ Touch のみ）＋ `.Outer` 非代表点への `SHP[1]` 追従を自動発行**した上で、`.Inner` 代表点を `MIRP[TokenRef]` で距離拘束し `.Inner` 非代表点を `SHP[0]`（`RP2` 参照）追従させる（`.Outer.AlignToGrid()` が同一軸で併用された場合は `.Outer` への命令を `MDAP[1]`［`[PreserveNativeOutlines]` 時は `MDAP[0]`］＋`SHP[1]` の 1 回のみへ統合し、`RP0` には既に `p_outer` が設定されている状態で `MIRP`＋`SHP[0]` を実行する）。なお、対象エッジの非代表点数が `0`（$b = 0$、代表点のみの 1 点エッジ等）の場合は **`SLOOP[]` および `SHP[1/0]` を一切出力してはならず (MUST NOT)**、非代表点数が 1 以上かつ 255 頂点以上（最大 65,534 頂点）に及ぶ場合は 5.3 節 2 項の通り Phase 2 内のすべての `SHP[1]` / `SHP[0]` 追従を **1 バッチ最大 254 頂点単位**（`PUSHB[0] b; SLOOP[]; <b PushConst32(pt)>; SHP[1/0];`, $1 \le b \le 254$；`RP1`/`RP2` はバッチを跨いでも不変）へ分割出力しなければならない (MUST)。
   - **併用時の重複判定（`TH203` 境界）**: 同一ステムペアに対し `Outer.AlignToGrid()` と `Width.ConstrainTo(...)` を併用した場合、`.Outer` は `MDAP`（`MDAP[1]` へ昇格）＋`SHP[1]` で 1 回のみ、`.Inner` は `MIRP`＋`SHP[0]` で 1 回のみ拘束されるため**軸競合は発生せず、`TH203` 警告は発行されない**。一方、同一ステムペアに対し `StemPair.AlignToGrid()` と `Width.ConstrainTo(...)` の双方を呼び出した場合は、副エッジ `.Inner` が `MDRP` と `MIRP` で二重拘束されるため **`TH203: OverConstrained`** を送出する。
2. **`EdgeRef.Shift(px)` の軸推論および全構成頂点変位**:
   軸指定を省略した `.Shift(px)` 呼び出しにおいては、エッジの幾何学的方向属性に基づき、**水平エッジ**（`Baseline`, `CapHeight`, および `HorizontalBar` から導出された `.Top`, `.Bottom`, `.Outer`, `.Inner`）は **$Y$ 軸変位（`ShiftY`）**、**垂直エッジ**（`VerticalPair` から導出された `.Left`, `.Right`, `.Outer`, `.Inner`）は **$X$ 軸変位（`ShiftX`）** へと決定論的にマッピングされる (MUST)。エッジに対する `Shift`/`ShiftX`/`ShiftY` は、エッジ内の代表点だけでなく当該エッジに属する**すべての物理頂点**に対して一律に変位（Phase 3 では変位量を単回評価して一時スロットへ退避した上で最大 254 頂点単位の `SLOOP` + `SHPIX[]` バッチ列、Phase 4 のネイティブ `DELTAP1..3` では最大 `127` 組の `(arg, pt)` 例外ペア＋件数バッチ列、Phase 4 昇格 `SHPIX[]` では定数変位量を一時スロットへ退避した上での最大 254 頂点単位の `SHPIX[]` バッチ列）を直接適用する（Phase 2 で既に `SHP` 追従が完了しているため、後段での二重加算は発生しない）。
3. **`InterpolateBetween(p1, p2)` の作用軸・連鎖 DAG・基準点拘束検証**:
   - 対象点自身に固有極値軸がある場合（`Top`/`Bottom` $\to Y$ 軸、`Left`/`Right` $\to X$ 軸）はその軸に対して `IP[]` を実行する。固有軸を持たない `raw_pt` の場合は、基準点 `p1` および `p2` の双方が共通して拘束されている軸（$Y$ 軸・$X$ 軸の一方または双方）に対して `IP[]` を実行する。
   - **基準点の拘束検査および共通軸空集合禁止**: `p1` または `p2` のいずれかが対象軸において拘束（Phase 2 の `AlignToGrid`/`ConstrainTo`、無条件 `Shift`、または先行して無循環で拘束される別の `InterpolateBetween` による拘束）されていない場合、および `raw_pt` に対し `p1` と `p2` が共通して拘束されている軸が 1 つも存在しない場合（例：`p1` が $Y$ 軸のみ、`p2` が $X$ 軸のみ拘束）は、補間位置が不定となるためコンパイルエラー **`TH055: UnconstrainedReferencePoint`** を送出する (MUST)。
   - **補間連鎖および循環依存禁止（DAG 検証）**: 同一軸上で他の `InterpolateBetween` ターゲットを基準点とする連鎖補間は許容され、Phase 5a（$Y$ 軸）および 5b（$X$ 軸）において依存グラフのトポロジカル順序に従って実行される。ただし、同一軸上で循環参照（サイクル）が形成された場合はコンパイルエラー **`TH064: CircularInterpolation`** を送出する (MUST)。

### 3.7 変数の不変性・スコープ生存期間・制御条件および関数の返却整合性
- **`val`**: 不変束縛（Immutable）。初期化後の再代入は禁止され、試行時はコンパイルエラー **`TH009: ReassignmentToVal`** を送出する。
- **`var`**: 可変変数（Mutable）。左辺値として再代入が可能。
- **未定義変数参照**: 現在のレキシカルスコープ（および既に宣言済みの可視上位スコープ）に存在しない変数識別子を参照した場合はコンパイルエラー **`TH010: UndefinedVariable`** を送出する。
- **ブロックスコープの生存期間とスロット解放**:
  すべてのレキシカルブロック（`compute`, `unsafe`, `if`, `else`, `while`, `for`）内部で宣言されたローカル変数（`var`/`val`、および `for` 初期化部 `ForInit` の変数）ならびに `compute` ブロック直下の `tape` 宣言の可視スコープは、**当該ブロック内部の宣言完了位置（初期化文または `tape` 宣言文のセミコロン `;` 直後、および `ForInit` 終端の `;` 直後）以降から閉じ波括弧 `}` まで**に厳格に限定される (MUST)。したがって、`var x = x;` や `val x = x + 1;` のように自身の初期化式右辺から自分自身を直接参照することは宣言完了前参照となり、すべてのスコープにおいてコンパイルエラー **`TH010: UndefinedVariable`** を送出する。ブロック内部において外側スコープに既に存在する識別子（`prep` グローバル空間および `fpgm` 関数識別子、2.5.2 節の保護識別子を含む）を再宣言（シャドーイング）することは **`TH011: DuplicateIdentifier`** で禁止されるが、ブロック終端の `}` を抜けてスコープが終了した際、その宣言の識別子（およびスカラーローカル変数の Storage スロット）は解放され、後続の兄弟ブロック（別の `compute` / `unsafe` / `if` 等）や文で同名変数または同名 `tape` を新規宣言することは合法的に認可される（なお、`tape` の物理 Storage スロットは 3.3 節の通り非共有・総和割当とする。5.5.1 節参照）。
- **制御構文の条件型**: `if (Expr)`, `while (Expr)`, および `for (...; [Expr]; ...)` の条件式 `Expr` は、**厳格に `bool` 型に評価される式でなければならない (MUST)**。条件式が省略された `for` ループは `true` として解釈される。`int` や `void` 等の暗黙の真偽値解釈は禁止され、違反時はコンパイルエラー **`TH107: BooleanConditionRequired`** を送出する。
- **確定的リターン（Definite Return）**:
  戻り値型を持つ関数（`fn ... -> TypeName`）は、**すべての実行可能パスが `return Expr;` で終端していなければならない (MUST)**。フォールスルーが存在する場合はコンパイルエラー **`TH020: MissingReturn`** を送出する。
  確定的リターン解析は、条件式の値を評価しない**純粋な構文的制御フロー規則（Syntactic Definite-Return Rule）** に従う (MUST)：
  1. `return Expr;` 文は常に確実にリターンする。
  2. ブロックは、内部の文列が確実にリターンする文を含む場合にのみ確実にリターンする。
  3. `if (Expr) Block1 else (IfStmt | Block2)`（`else if` 連鎖を含む）は、`Block1` および `else` 節（再帰的に判定される `IfStmt` または `Block2`）の双方が確実にリターンする場合のみ確実にリターンする（`else` を欠く `if` 文は、条件が定数 `true` であってもフォールスルー経路ありとみなされる）。
  4. `while` および `for` ループ文は、条件式の値にかかわらずループに入らない／抜ける経路が存在するものとみなし、確実にはリターンしない。
- **関数の戻り値整合性**: 戻り値型を持たない関数（void 関数）における値付き `return Expr;`（`void` 式を返す場合を含む）、および戻り値型を持つ関数における式なし `return;` は禁止され、コンパイルエラー **`TH021: InvalidReturnValue`** を送出する。戻り値型を持つ関数における `return Expr;` の式型が宣言戻り値型と一致しない場合（`void` 式を含む）はコンパイルエラー **`TH017: ReturnTypeMismatch`** を送出する。
- **void 関数の暗黙の脱出保証**: 戻り値型を持たない関数において、明示的な `return;` 文を記述せずブロック終端の閉じ波括弧 `}` に到達した場合、コンパイラは**暗黙の `return;` として扱い、直ちに TrueType VM 命令 `ENDF[]` を出力して関数を正常終了しなければならない (MUST)**。

### 3.8 複合代入演算子の脱糖（Desugaring）と単一評価保証
複合代入式 `LVal op= RVal` において、コンパイラは **左辺 `LVal` の評価に伴う副作用（`tape` インデックス式内の関数呼出など）が厳格に 1 度のみ実行されること（Evaluated exactly once）を保証しなければならない (MUST)**。
左辺アドレス（Storage スロット番号）が確定された後、演算は以下のように決定論的に展開される：
$$\text{slot} = \operatorname{address\_of}(\text{LVal}); \quad \text{Storage}[\text{slot}] = \text{Storage}[\text{slot}] \ op \ \text{RVal}$$
このとき、右辺の演算結果の型は、`LVal` の宣言型と厳密に一致しなければならない。結果の型が異なる場合（例: `px_var /= px_val` $\to$ 結果は `int`）、コンパイルエラー **`TH104: TypeMismatch`** を送出する。なお、アドレス保持用の一時スロットはコンパイラ管理スクラッチ空間として `locals` に算入される。

---

## 4. 構文規則 (Syntax & Grammar)

### 4.1 プログラム構造 (Program Structure)
すべてのブロック宣言は要素が 0 個の空ブロックを許容する。`fpgm` ブロックについては、すべての静的検証（`TH018`/`TH019`/`TH022`/`TH101`/`TH102`/`TH104`/`TH110`〜`TH112` 等）完了後、`prep` および全グリフのいずれからも到達しない未到達（Dead）なユーザー定義関数をバイナリ `FDEF` 出力および `maxp.maxFunctionDefs` から**必ず除外しなければならず (MUST)**（Lean 4 定理 `rc63_dead_fpgm_omission_must_equal_max_function_defs` 参照）、到達可能なユーザー定義関数および参照済み共有コンパイラヘルパ（7.3 節）の双方が 0 個（最終合成 $\text{BytecodeLen}_{\text{fpgm}} == 0$、空の `fpgm` ブロックのみの場合を含む）となるとき、コンパイラは `fpgm` テーブルのバイナリ出力をスキップしなければならない (MUST)。一方、`prep` ブロックが構文上空（または省略）であっても、フォント内に実効的なヒント・動的計算・`when`・`stab`・`asm` 命令（有輪郭または複合グリフの `[PreserveNativeOutlines]` による Phase 1 `SCANCTRL`/`SCANTYPE` 出力を含む）のいずれかを出力するグリフまたは `prep` 命令が存在する場合は、コンパイラは 5.5.4 節の規定に基づき **`prep` テーブルを自動合成し、その先頭でネイティブ TrueType 命令モード有効化命令（`INSTCTRL`；4.1.1 節 `PreserveClearTypeV40 = true` 指定時を除く）を出力しなければならない (MUST)**。5.3 節の規定により、**輪郭数 0 の空白単純グリフ（`ContourCount == 0`）**は 5.2 節の静的解析・型検査（内部 `asm`/`compute` を含む）を通常通り実行した上で、OpenType `glyf` 規格および OTS / FontVal 適合のためバイナリ出力時は **`BytecodeLen_g = 0`（`loca[i] == loca[i + 1]`、`[PreserveNativeOutlines]` の Phase 1/6 ボイラープレートおよびグリフ先頭 `prep` シャドウ復元列も出力しない；複合グリフには適用しない）** とし、また有輪郭であっても `[PreserveNativeOutlines]` を持たず Phase 2〜5/7 の命令を一切生成しない無ヒント単純グリフ（自動合成 `.notdef`、`unsafe(IgnoreDof) glyph("A") {}` 等）も `BytecodeLen_g = 0` としてコンパイルする。**`prep` テーブルは、全グリフのヒント有無にかかわらず、最終合成バイトコード長が 0 バイト（$\text{BytecodeLen}_{\text{prep}} == 0$：完全無ヒントフォント、および `[Render(..., PreserveClearTypeV40 = true)]` 指定により `INSTCTRL[4, 3]` が出力されず `prep` 本体命令・シャドウ保存命令も存在しない場合を含む）であるとき、OTS 等の 0 バイトテーブル拒否を回避するためバイナリ出力を必ずスキップしなければならない (MUST)**（Lean 4 定理 `rc62_prep_zero_skip_and_dead_fpgm_omission` 参照；なお実務上、全文字を空白単純グリフとした上で `glyph(".notdef") {}` まで明示空定義すると `glyf` 全体が 0 バイトとなり OTS に拒否されるため、`".notdef"` を省略して 2 輪郭標準 `.notdef` の自動合成を利用するか少なくとも 1 つの有輪郭グリフを配置することを推奨する）。

トップレベル宣言の一意性規則は以下の通り強制される (MUST)：
- `[Render(...)]` 属性の重複宣言はコンパイルエラー **`TH039: DuplicateRenderAttribute`** を送出する。
- `tokens`, `prep`, `fpgm`, `kerning` の各ブロックをプログラム全体で 2 回以上宣言すること、および同一グリフ名に対する `metrics("Name")` の重複宣言は禁止され、コンパイルエラー **`TH050: DuplicateDeclaration`** を送出する。
- 単一の `metrics("Name")` ブロック内での同一プロパティ（`advance`, `lsb`, `rsb`）の重複記述、および `kerning` ブロック内での同一グリフペア `pair("A", "B")` の重複記述もコンパイルエラー **`TH050: DuplicateDeclaration`** を送出する。
- `tokens` ブロック内で同一のトークン識別子を複数回定義した場合はコンパイルエラー **`TH011: DuplicateIdentifier`** を送出する。
- 構文規則に合致しない記述に対しては、2.2 節の規定に基づきコンパイルエラー **`TH001: SyntaxError`** を送出する。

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
`Render`（文脈キーワード。トップレベル `[ Ident (...) ]` に未知の属性識別子が指定された場合は `TH001: SyntaxError`）に指定可能な引数は、既存の `AttributeArg` 構文（予約語追加なし・計 45 語維持）を用い、OpenType `gasp` テーブル制御フラグ 4 種および FreeType v40 ClearType 互換制御フラグ 1 種の計 5 個の `bool` 型パラメータに限定される (MUST)。未知のパラメータ名、重複したパラメータ指定、または `bool` 以外の不正な型の値が渡された場合はコンパイルエラー **`TH030: InvalidAttributeArg`** を送出する。

- **`GridFit`** (`bool`): グリッドフィッティング（ヒンティング）の有効化（`GASP_GRIDFIT = 0x0001`）。
- **`Grayscale`** (`bool`): グレースケールスムージングの有効化（`GASP_DOGRAY = 0x0002`）。
- **`ClearType`** (`bool`): サブピクセルレンダリング（ClearType 等）の対称平滑化有効化（`GASP_SYMMETRIC_SMOOTHING = 0x0008`）。
- **`SymmetricGridFit`** (`bool`): 水平・垂直対称グリッドフィッティングの有効化（`GASP_SYMMETRIC_GRIDFIT = 0x0004`）。
- **`PreserveClearTypeV40`** (`bool`, 既定値 `false`): `gasp` テーブルのビットマスク（`0x0001..0x0008`）には一切影響せず、`true` の場合に限り 5.5.4 節 2 項の `prep` 先頭 **`PUSHB[1] 4, 3; INSTCTRL[];` の出力を抑止**する。これにより FreeType `v40` サブピクセルインタープリタ上で ClearType 後方互換モードによる $X$ 軸水平サブピクセル平滑化を維持できる（※**実機注意**: 後方互換モード有効下の `v40`［`FT_LOAD_PEDANTIC (0x80)` および `TARGET_LCD (0x30080)` 双方］では、$X$ 軸方向の `MDAP`/`MIRP`/`SHPIX` だけでなく、**(a) Phase 7 `stab`（`IUP[0]; IUP[1];` 後の `SHPIX`）は $X$ 軸・$Y$ 軸の双方で完全に無視**され、**(b) Phase 3 `ShiftY` および Phase 4 `when (ppem)` `DELTAP` も Phase 2 等で $Y$ 軸が事前 Touch［例：`MDAP[0]`］されていない頂点に対しては $Y$ 軸上で無視**される［例：`unsafe(IgnoreDof)` 下の未 Touch 頂点］。したがって、`stab` や未 Touch 頂点への $Y$ 軸変位を機能させる場合は既定値 `false` のままとし、`true` は Phase 2 で $Y$ 軸を事前拘束した $Y$ 軸主体ヒントや `[PreserveNativeOutlines]` 運用時の選択オプションとして使用する）。

`[Render(...)]` において一部のパラメータのみ指定された場合、明示されなかった残りのフラグ（`PreserveClearTypeV40` を含む）はすべて `false` として扱われる。一方、**プログラム全体で `[Render(...)]` 属性自体が省略された場合は、OpenType 標準推奨設定に基づき全 PPEM 帯域に対して上記 `gasp` 4 フラグすべてを `true`（`0x000F`）、かつ `PreserveClearTypeV40 = false`（`INSTCTRL[4, 3]` 出力あり）として処理する (MUST)**。

### 4.2 グリフ宣言 (Glyph Declarations)
`GlyphDecl` は、オプショナルで `[PreserveNativeOutlines]` 属性（文脈キーワード。未知属性名は `TH001`）および `unsafe` 修飾子を前置できる。グリフ宣言の `unsafe(...)` または囲む `unsafe(...)` ブロックで付与された `UnsafeFlags` は、その内部のすべてのブロックへレキシカルに継承される (MUST)。
`GlyphMember` には `AssignStmt`, `StabBlock`, および `AsmBlock` が含まれるため、グリフ直下における変数への再代入（例: `var x = 0; x = 1;`）や、`unsafe(AllowCorruptor) glyph("A") { stab { ... } }` と `glyph("A") { unsafe(AllowCorruptor) { stab { ... } } }` の双方を直交的に受理する（権限フラグ欠如時は `TH047` / `TH048` を送出；なお `if`/`while`/`for` 等の制御構文は `compute` または `unsafe` ブロック内に記述する）。
同一グリフ名による複数の `glyph("Name")` 宣言、および単一グリフ内における 2 回以上の `compose` 文の記述はコンパイルエラー **`TH050: DuplicateDeclaration`** を送出する。

```ebnf
GlyphDecl           ::= [ "[" "PreserveNativeOutlines" "]" ] 
                        [ "unsafe" [ "(" UnsafeFlags ")" ] ]
                        "glyph" "(" StringLiteral ")" "{" { GlyphMember } "}" ;

GlyphMember         ::= VariableDecl
                      | TapeDecl
                      | CompositionStmt
                      | AssignStmt
                      | ExprStmt
                      | ComputeBlock
                      | WhenBlock
                      | UnsafeBlock
                      | StabBlock
                      | AsmBlock ;

CompositionStmt     ::= "compose" "(" ComponentSpec { "," ComponentSpec } ")" ";" ;
ComponentSpec       ::= StringLiteral [ "@" "(" Expr "," Expr ")" ] ;
```

### 4.3 チューリング完全計算ブロック (Compute Block)
`ExprStmt` は一般式 `Expr ";"` として構文解析される（なお代入演算子は式に含まれないため、パーサは先頭の `PostfixExpr` の直後に代入演算子が続く場合を `AssignStmt`、それ以外は `ExprStmt` として決定論的に識別する；同様に `ForUpdate ::= AssignExpr | Expr`［下記文法］においても、先頭の `PostfixExpr` 直後に代入演算子が続くか否かの同一 1 トークン先読みにより `AssignExpr` と `Expr` を一意に区別する）。
静的幾何拘束操作メソッド（`AlignToGrid`, `ConstrainTo`, `InterpolateBetween`）は、グリフ直下（`GlyphMember`）、またはグリフ直下から `compute` および制御構文（`if`, `else`, `while`, `for`）のいずれも介さずに到達可能な任意段数ネストした非制御的 `unsafe` ブロック連鎖の直下（例：`unsafe(RawPoints) { unsafe { raw_pt(0).AlignToGrid(); } }`）でのみ呼び出し可能である (MUST)。**`compute` ブロックおよび制御構文ブロック（`if`, `else`, `while`, `for` の本体・条件式・`ForInit`・`ForUpdate`）の内部（それらの内側に配置された `unsafe` ブロック内を含む）からの呼び出し、ならびに同位置への `when (ppem)` ブロックの配置は、`TH007`（`RawPoints` 欠如）に優先してコンパイルエラー `TH056: StaticGeometricOpInComputeDisallowed` を送出する**（ただし `prep`/`fpgm` 内は `TH022`、複合グリフ内は `TH032` を優先する）。
`ComputeMember` は 5.6.2 節 1 項・5.4 節 2 項・5.6.1 節の配置および権限違反（`compute` ブロックおよび `if`/`else`/`while`/`for` 制御構文直下への `stab` 配置 **`TH046`** または `when` 配置 **`TH056`**、`prep`/`fpgm` 内での `stab`/`when` 配置 **`TH022`**、複合グリフ内での `stab`/`when` 配置 **`TH032`**、ならびに `prep`/`fpgm`/`compute`/制御構文直下での `AllowStackGlitch` 未指定 `asm` 配置 **`TH048`**）を意味解析で確実に検出できるよう構文上 `StabBlock`, `WhenBlock`, および `AsmBlock` を受理し、また `TypeName` は 3.3 節および 5.5.3 節 4 項の不正な `tape` 型指定を **`TH104: TypeMismatch`**（または 3.3 節の優先順位に従い `TH051`/`TH022`/`TH045`/`TH103`）として検出できるよう構文上 `"tape"` 型構文を受理する。`TypeName` に言語仕様に存在しない未知の型識別子（`void` 等を含む）が指定された場合は 3.3 節の優先順位に従い最優先でコンパイルエラー **`TH051: UnknownType`** を送出する。

```ebnf
ComputeBlock        ::= "compute" "{" { ComputeMember } "}" ;
ComputeMember       ::= TapeDecl | VariableDecl | StabBlock | WhenBlock | AsmBlock | ComputeStmt ;

TapeDecl            ::= "tape" "<" TypeName "," TapeLengthExpr ">" Ident ";" ;
TapeLengthExpr      ::= Expr ;
TypeName            ::= "int" | "bool" | "funits" | "px" | "frames"
                      | "tape" [ "<" TypeName "," TapeLengthExpr ">" ]
                      | Ident ;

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
ExprStmt            ::= Expr ";" ;

IfStmt              ::= "if" "(" Expr ")" Block [ "else" ( IfStmt | Block ) ] ;
WhileStmt           ::= "while" "(" Expr ")" Block ;
ForStmt             ::= "for" "(" [ ForInit ] ";" [ Expr ] ";" [ ForUpdate ] ")" Block ;
ForInit             ::= VariableDeclNoSemi | AssignExpr ;
ForUpdate           ::= AssignExpr | Expr ;

BreakStmt           ::= "break" ";" ;
ContinueStmt        ::= "continue" ";" ;
ReturnStmt          ::= "return" [ Expr ] ";" ;

Block               ::= "{" { ComputeMember } "}" ;
```

※**型引数山括弧 `< ... >` および `>>` 分割の統一曖昧性解消規則（`tape<...>` および `cast<...>` 共通）**：
1. パーサが **`tape<TypeName, TapeLengthExpr>`** の第 2 引数 `TapeLengthExpr` を解析する際、**丸括弧 `(...)`・角括弧 `[...]`（`IndexAccess` 等）および再帰的にネストする型構文山括弧（入れ子の `tape<...>` や `cast<TypeName>` の `< ... >` 範囲）のすべての外側**に出現した `>` トークン、または右シフト演算子 `>>` の先頭文字 `>` を当該 `tape<...>` の終端デリミタとして最優先認識する (MUST)（したがって `tape<int, cast<int>(10.funits)>`、`tape<int, cast<tape<int, 1>>(0)>`、`tape<int, arr[5 > 3]>` はそのまま合法的・一意に解析でき、括弧・角括弧・型山括弧の外側で比較演算子 `>` や右シフト演算子 `>>` を記述する場合のみ丸括弧 `(...)` で囲む必要がある）。
2. **`>>` トークンの山括弧分割規則**: **`TypeName` 内の入れ子 `tape<...>` または `CastExpr`（`cast<TypeName>(Expr)`）の山括弧終端期待位置**（例：`cast<tape<int, 5>>(0)`、`cast<tape<int, 2>>(x) + 1`、`tape<int, cast<tape<int, 1>>(0)>` の `>>`）において字句解析器から単一トークン `>>` を受け取った場合、再帰下降パーサは当該 `>>` トークンを**2 個の連続する単独 `>` トークンに分割**し、最初の `>` で内側の `tape<...>` を閉じた上で、残余の 2 つ目の `>` をトークンストリームの先頭へ残して外側の `cast<...>` または外側の `tape<...>` の終端判定に消費しなければならない (MUST)。

### 4.4 解像度分岐および破壊ブロック
`asm { ... }` ブロック内部においては、字句解析器は 2.5.1 節の予約語キーワード（`if`, `else`, `while` 等）を識別子トークンとして緩和受理する字句緩和規則が適用される (MUST)。また、`WhenArm` は単一の変位式または `{ ... }` による複式ブロックを記述可能であり、変位メソッドへの引数はコンパイル時定数の `px` 型式でなければならない（5.4 節参照）。
`StabProperty` の列挙値（`RandomSinglePoint`, `All`, `Discrete`, `Continuous`）は文脈キーワードとして照合され、不正な識別子が指定された場合は **`TH001: SyntaxError`** を送出する。なお、`UnsafeMember` は 3.3 節の不正 `tape` 宣言をコンパイルエラー `TH045` として意味解析で検出できるよう構文上 `TapeDecl` を受理する。`UnsafeFlags` で同一フラグが複数回重複指定された場合（例：`unsafe(RawPoints, RawPoints)`）は冪等な集合和として合法受理し、未知のフラグ名のみ **`TH012: UnknownUnsafeFlag`** とする。

`AsmBlock` 内の命令構文（`AsmInstruction`）は決定論的パース・OpenType 1.9.1 バイナリエンコーディング・5.2 節の抽象スタック解析の一意性を保証するため、以下の構造化文法に従わなければならない (MUST)：
- すべての命令は `;` で終端し、複数即値引数は `,` で区切る（2.4 節通り命令ニモニックの大文字・小文字は厳格に区別され、小文字や OpenType 1.9.1 標準表に存在しない未知ニモニックは `BYTE` を除き **`TH001: SyntaxError`** とする）。
- **`PUSHB[n]` / `PUSHW[n]` および `NPUSHB` / `NPUSHW`**: `PUSHB[n]`（物理オペコード `0xB0..0xB7`）および `PUSHW[n]`（物理オペコード `0xB8..0xBF`）は、OpenType 1.9.1 の物理エンコーディング制約に基づき角括弧 `[n]`（**$0 \le n \le 7$** かつ $n+1 = 1 \sim 8$ 個のカンマ区切り `AsmIntArg`）のみを受理する (MUST)。9 個〜255 個の即値をプッシュする場合は `NPUSHB` / `NPUSHW`（`[]` 省略可、$1 \sim 255$ 個のカンマ区切り `AsmIntArg`）を使用すること（`PUSHB`/`NPUSHB` 引数は $[0, 255]$、`PUSHW`/`NPUSHW` 引数は $[-32768, 65535]$；$n > 7$ や個数・範囲不整合時は **`TH001: SyntaxError`**、ただし値解釈は 5.5.3 節の 16-bit 符号拡張に従う）。
- **`AsmFlags` 修飾値（`[n]`）**: 修飾フラグを持つ標準命令（例：`SVTCA[0..1]`, `MDAP[0..1]`, `MIAP[0..1]`, `SHP[0..1]`, `GC[0..1]`, `ROUND[0..2]`/`NROUND[0..2]`［注：OpenType 1.9.1 で `3` (`0b11`) は予約値であり非推奨；実機 FreeType 2.12.1 は `3` を `err = 0` で通過するが、準拠規格上の定義済みエンジン距離補償フラグは `0..2`］, `MDRP[0..31]`, `MIRP[0..31]`, `PUSHB[0..7]`, `PUSHW[0..7]` 等）の `[n]` は、OpenType 1.9.1 オペコード下位ビットの非負整数表現 `IntLiteral` として一意に指定する（記号的文字フラグは非認可、空 `[]` または命令の有効ビット範囲外の整数指定時は `TH001`；無フラグ命令は `[]` または `[ ]` 省略のみ受理し非空 `[n]` 指定時は `TH001`）。
- **`BYTE b1, b2, ...;`**: 1 個以上の生バイト値（$[0, 255]$）を直接出力する（7.2 節 5 項の未定義オペコード検証用；5.2 節 4 項のリセット対象）。その他の標準 OpenType 1.9.1 命令（`SVTCA[0]`, `INSTCTRL[]`, `MDAP[1]`, `DELTAP1[]`, `CLEAR[]` 等）は即値引数なし（`AsmArgList` 省略）で記述する（即値引数付与時は `TH001`）。

```ebnf
WhenBlock           ::= "when" "(" "ppem" ")" "{" { WhenArm } "}" ;
WhenArm             ::= MatchRange "=>" WhenAction [ "," ] ;
WhenAction          ::= PostfixExpr | "{" { PostfixExpr ";" } "}" ;
MatchRange          ::= "in" IntLiteral ".." IntLiteral
                      | ( "<" | "<=" | ">" | ">=" | "==" ) IntLiteral ;

UnsafeBlock         ::= "unsafe" [ "(" UnsafeFlags ")" ] "{" { UnsafeMember } "}" ;
UnsafeFlags         ::= Ident { ( "," | "|" ) Ident } ;
UnsafeMember        ::= StabBlock | WhenBlock | AsmBlock | TapeDecl | VariableDecl | ComputeStmt ;

StabBlock           ::= "stab" "{" { StabProperty } "}" ;
StabProperty        ::= "interval" "=" Expr ";"
                      | "select" "=" ( "RandomSinglePoint" | "All" ) ";"
                      | "stepping" "=" ( "Discrete" | "Continuous" ) ";"
                      | "inject_bytecode_glitch" "=" Expr ";"
                      | "displacement" "{" { DispProperty } "}" ;

DispProperty        ::= "default" "=" Expr ";"
                      | "exceptions" "=" "{" [ ExceptionArm { "," ExceptionArm } [ "," ] ] "}" ";" ;
ExceptionArm        ::= PostfixExpr "=>" Expr ;

AsmBlock            ::= "asm" "{" { AsmInstruction ";" } "}" ;
AsmInstruction      ::= Ident [ "[" [ AsmFlags ] "]" ] [ AsmArgList ] ;
AsmFlags            ::= IntLiteral ;
AsmArgList          ::= AsmIntArg { "," AsmIntArg } ;
AsmIntArg           ::= [ "-" ] IntLiteral ;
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
二重構文木導出および無効式の構文通過を完全に防ぐため、2.5.2 節のすべての組み込み識別子（`VerticalPair`, `HorizontalBar`, `Baseline`, `CapHeight`, `Contour`, `raw_pt` 等）は `PrimaryExpr` の単一規則 `Ident` として一意にパースされ、インデックス・メンバー・呼び出し構文への適合性は意味解析フェーズで厳密に検証される (MUST)。また、型システム上に文字列型が存在しないため、`StringLiteral` は式リテラルには含まれない。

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
                      | "ppem"
                      | Ident
                      | "(" Expr ")" ;

Literal             ::= IntLiteral | FUnitsLiteral | FramesLiteral | PixelLiteral 
                      | BooleanLiteral ;
BooleanLiteral      ::= "true" | "false" ;
```

---

## 5. 意味論と実行モデル (Semantics & Execution Model)

### 5.1 文（Statement）の意味規則とスタック清掃
1. **左辺値評価**: 代入式 `AssignExpr`（`LVal op= RVal`）において、左辺は可変変数（`var`）または `tape` インデックス式でなければならない (MUST)。違反時はエラー **`TH008: InvalidLValue`**（`tape.length` への代入等を含む）または **`TH009: ReassignmentToVal`** を送出する（なお `raw_pt(0) = 1;` のように左辺式自体がコンテキスト・権限違反を伴う場合は下記 2 項と同一の権限優先順に従い **`TH022` ＞ `TH032` ＞ `TH007`（単純グリフ内で `unsafe(RawPoints)` 欠如） ＞ `TH008`（`unsafe(RawPoints)` ありで非左辺値代入）** とする (MUST)）。
2. **式文（`ExprStmt`）および `ForUpdate` の制約とスタック整合性**:
   - `ExprStmt`（`Expr ";"`）として記述可能な式は、**トップレベルがユーザー定義関数の呼び出し式（`CallExpr`）または副作用を持つ幾何ルール呼び出し（`AlignToGrid`, `ConstrainTo`, `InterpolateBetween`, `Shift`, `ShiftX`, `ShiftY`）であるものに限定される (MUST)**。副作用を伴わない単独の変数参照、算術計算式、環境変数、または純粋な頂点参照（例: `x;`, `1 + 2;`, `ppem;`, `raw_pt(0);`）はコンパイルエラー **`TH027: InvalidExpressionStatement`** を送出する（なお単独の `tape` 識別子文 `arr;` は 3.3 節の通り値評価禁止として **`TH104: TypeMismatch`** とする）。ただし `raw_pt(0);`、`raw_pt(0) = 1;`、または `raw_pt(0).AlignToGrid();` のように表現自体がコンテキスト・権限違反を伴う文の診断優先順位は **`TH022`（`prep`/`fpgm`/トップレベル宣言内） ＞ `TH032`（複合グリフ内） ＞ `TH056`（`compute`/制御構文内の静的幾何操作） ＞ `TH014`（`when` 内非変位メソッド・不正アクション） ＞ `TH007`（単純グリフ内で `unsafe(RawPoints)` 欠如） ＞ `TH008`（`unsafe(RawPoints)` ありで `raw_pt(0) = 1;` 等の非左辺値代入） / `TH027`（`unsafe(RawPoints)` ありで単独 `raw_pt(0);` 記述）** とする (MUST)。
   - `ForUpdate` として記述可能な式は、代入式（`AssignExpr`）、ユーザー定義関数呼び出し式（`CallExpr`）、または副作用を持つ動的幾何ルール呼び出し（`Shift`, `ShiftX`, `ShiftY`）に限定される (MUST)（`AlignToGrid`, `ConstrainTo`, `InterpolateBetween` は 4.3 節の通り `ForInit`/`ForUpdate` を含む `for` 制御構文内で **`TH056`** となる）。`ForUpdate` において副作用を伴わない単独の変数参照や定数式、プロパティ参照などを記述した場合は、コンパイルエラー **`TH027: InvalidExpressionStatement`** を送出してコンパイルを中断しなければならない。
   - ユーザー定義関数が戻り値型を持つ場合、式文として呼び出された後、または `ForUpdate` において評価された後はスタックトップに戻り値が残留する。コンパイラはスタックリークによるオーバーフローを防ぐため、直後に自動的に **`POP[]` 命令を合成してスタックを清掃しなければならない (MUST)**。

### 5.2 フォントバイナリ合成と OpenType 規格テーブル自動導出
コンパイラは、フォント全体の静的リソース解析およびコールグラフ解析を行い、OpenType 仕様に準拠したバイナリテーブル群を完全自動生成・出力しなければならない (MUST)。
フォントバイナリに物理配置される全グリフの母集合を $\text{AllGlyphs}$ と定義する：
$$\text{AllGlyphs} = \text{Glyphs} \cup (\{\text{.notdef}\} \text{ if .notdef synthesized else } \emptyset)$$

各実行コンテキストにおける `locals`（$\text{locals}_{\text{prep}}, \text{locals}_g, \text{funcStorage}_f$）には、ユーザー宣言のローカル変数に加えて、**複合代入の一時保持スロット（3.8 節）、`MayLeakAsm` 式を含む二項演算・`tape` 添字・複合代入・多引数 `fpgm` 呼出のオペランド退避スロット（5.2 節・5.5.1 節・5.5.3 節 6 項）、`EdgeRef.Shift*` および `when (ppem)` 昇格 `SHPIX[]` 変位の一時保持スロット（5.3 節 3 項・5.4 節 5 項）、算術・動的シフト・ビット演算エミュレーション用の一時レジスタ（5.5.8 節・7.3 節）、および `stab` エンジンの RNG・補間用一時レジスタ（5.6.2 節）等、コンパイラが暗黙確保するすべての一時作業スロット（Compiler Scratch Slots）が加算・計上されなければならない (MUST)**（ここで、**生存期間［Liveness］が重複するコンパイラ管理スクラッチスロット同士 — 例：`arr[idx] op= RHS;` の `s_addr`/`s_old` 生存中に `RHS` 内で使用される入れ子の `s_lhs`・多引数 `s_k`・7.3 節エミュレーション一時レジスタ等 — には必ず互いに素なスロット番号を割り当てなければならず、同一スロットの再利用は生存期間が重複しない場合に限る (MUST)**）。

$$\text{numGlyphs} = \text{Count}(\text{AllGlyphs})$$
$$\text{glyphStorage}_g = \text{locals}_g + \text{tapeLen}_g$$
$$\text{maxGlyphStorage} = \max_{g \in \text{AllGlyphs}}(\text{glyphStorage}_g)$$
$$\text{FrameBase} = 1 + \text{locals}_{\text{prep}} + \text{globalTapeLen} + \text{maxGlyphStorage}$$
$$\text{maxStorage} = \text{FrameBase} + \text{AllocatedFuncFrameSize}$$
$$\text{maxStackElements} = \max(\text{MaxExprStackDepth}, 32)$$
（注：本式は静的上限 `256` の下で計算された値をそのまま設定するものであり、FreeType が内部確保する `+32` スロットの安全余白には一切依存しない。）
$$\text{maxFunctionDefs} = \text{Count}(\text{ReachableUserFunctions}) + \text{Count}(\text{ReferencedCompilerHelpers})$$
（ここで `FpgmBlock` 内のすべてのユーザー関数宣言は静的解析・型検査・`TH018`/`TH019`/`TH022`/`TH101`/`TH102`/`TH112` 等の対象とした上で、下の `AllocatedFuncFrameSize`・`maxTwilightPoints` と同様に静的検査後に `prep` および全グリフのいずれからも到達しない未到達（Dead）なユーザー定義関数をバイナリ `FDEF` 出力から**必ず除外しなければならず (MUST)**、結果として `ReachableUserFunctions` と `ReferencedCompilerHelpers` の双方を含む実出力 `FDEF` 数が `maxFunctionDefs` と厳密一致し、`0` すなわち $\text{BytecodeLen}_{\text{fpgm}} == 0$ となる場合は `fpgm` テーブル出力自体をスキップする［4.1 節・5.5.3 節 5 項、Lean 4 定理 `rc62_prep_zero_skip_and_dead_fpgm_omission` / `rc63_dead_fpgm_omission_must_equal_max_function_defs`］。また `ReferencedCompilerHelpers` は、プログラムが実際に使用する場合にのみコンパイラが `fpgm` 末尾に自動合成する **0 バックジャンプ展開済み共有ヘルパ `FDEF` 群** — `tdiv_pos`, `signed_tdiv`, `signed_mod`, `schrage`, `mod_mul_div`, `lerp32`, `bitop`, `shl`, `ashr`, `tz_0..tz_k`（$0 \le k \le 11$）［未使用時は `0`］— であり、全ヘルパは `d_leak = 0`（VM スタック上の戻り値は最大 1 個；商と剰余を返す `mod_mul_div` は 7.3.3 節通り商 `Q` のみをスタックトップへ返し、非負剰余 `R ∈ [0, k - 1]` は自身の `selfStorage = 7` 内に確保された非再入共有スクラッチスロット `s_mmd_rem` へ書き込んで呼出直後に `RS[]` で回収する）、`HasAsmReset = false`, `HasFpgmClear = false`, `AsmZone0 = 0`, `backjumps = 0` を満たし、`BytecodeLen_fpgm`（`TH111`）・`maxFunctionDefs`（`TH110`）・`AllocatedFuncFrameSize`（`TH101`）・静的呼出スタック深度 `<= 32`（`TH112`）・および各利用箇所の `opRelPeak`/`unaryOpRelPeak`/`stabRelPeak`（`TH102`）へ下表の決定論的定量値で算入される。）
$$\text{maxInstructionDefs} = 0$$
（※`TrueSharp` ではユーザー定義命令 `IDEF`（`0x89`）によるオペコード再定義を言語仕様上サポートしないため `maxInstructionDefs = 0` に固定し、直接 `asm` 内に `IDEF`（`0x89`）、デバッガ専用 **`DEBUG`（`0x4F`）**（FreeType `err = 135`/`129`）、または `fvar` テーブル非搭載かつ軸数依存スタック増加を伴う **`GETVARIATION`（`0x91`）**（FreeType `err = 128`）が現れた場合は、5.2 節 4 項の静的リセット対象および 7.2 節 5 項の未定義／実装依存動作として扱う。）
$$\text{BaseZ0}_{\text{prep}} = \max\left( \text{AsmZone0}_{\text{prep}}, \ \max_{f \in \text{Reachable}(\text{prep})} \text{AsmZone0}_f \right)$$
$$\text{BaseZ0}_g = \max\left( \text{BaseZ0}_{\text{prep}}, \ \text{AsmZone0}_g, \ \max_{f \in \text{Reachable}(g)} \text{AsmZone0}_f \right)$$
$$\text{TwilightPointsUsed}_g = \text{BaseZ0}_g + \text{AnchorPoints}_g$$
$$\text{TwilightPointsUsed}_{\text{prep}} = \text{BaseZ0}_{\text{prep}}$$
$$\text{maxTwilightPoints} = \max\left( \max_{g \in \text{AllGlyphs}}(\text{TwilightPointsUsed}_g), \ \text{TwilightPointsUsed}_{\text{prep}} \right)$$
$$\text{maxZones} = \begin{cases} 2 & (\text{maxTwilightPoints} > 0) \\ 1 & (\text{maxTwilightPoints} == 0) \end{cases}$$
$$\text{maxSizeOfInstructions} = \max_{g \in \text{AllGlyphs}}(\text{BytecodeLen}_g)$$
（実務注記：1,000 頂点超の多頂点グリフに対して広範囲 `when (ppem)` での全点 `DELTAP` を展開すると 1 ペア約 3〜4 バイト消費により `BytecodeLen_g > 65,535`［`TH111`］に達しやすいため、多頂点輪郭では `EdgeRef`・代表点・限定 PPEM 帯域への絞り込みを推奨する。）
$$\text{maxComponentElements} = \max_{g \in \text{AllGlyphs}}(\text{Count}(\text{ComponentSpec} \in g))$$
$$\text{DAG\_Depth}(g) = \begin{cases} 0 & (g \in \text{SimpleGlyphs}) \\ 1 + \max_{c \in \text{Components}(g)} \text{DAG\_Depth}(c) & (g \in \text{CompositeGlyphs}) \end{cases}$$
$$\text{maxComponentDepth} = \begin{cases} \max_{g \in \text{CompositeGlyphs}}(\text{DAG\_Depth}(g)) & (\text{CompositeGlyphs} \ne \emptyset) \\ 0 & (\text{CompositeGlyphs} = \emptyset) \end{cases}$$
$$\text{maxPoints} = \begin{cases} \max_{g \in \text{SimpleGlyphs}}(\text{PointCount}(g)) & (\text{SimpleGlyphs} \ne \emptyset) \\ 0 & (\text{SimpleGlyphs} = \emptyset) \end{cases}$$
$$\text{maxContours} = \begin{cases} \max_{g \in \text{SimpleGlyphs}}(\text{ContourCount}(g)) & (\text{SimpleGlyphs} \ne \emptyset) \\ 0 & (\text{SimpleGlyphs} = \emptyset) \end{cases}$$
$$\text{maxCompositePoints} = \begin{cases} \max_{g \in \text{CompositeGlyphs}}(\text{FlattenedPointCount}(g)) & (\text{CompositeGlyphs} \ne \emptyset) \\ 0 & (\text{CompositeGlyphs} = \emptyset) \end{cases}$$
$$\text{maxCompositeContours} = \begin{cases} \max_{g \in \text{CompositeGlyphs}}(\text{FlattenedContourCount}(g)) & (\text{CompositeGlyphs} \ne \emptyset) \\ 0 & (\text{CompositeGlyphs} = \emptyset) \end{cases}$$
（計算量規範：共有コンポーネントを持つダイヤモンド型複合グリフ DAG における指数時間展開を避けるため、`DAG_Depth`, `FlattenedPointCount`, `FlattenedContourCount`, および合成後バウンディングボックスは `TH026` 閉路検証後に必ず $O(V + E)$ のメモ化 DAG 動的計画法＋飽和加算オーバーフロー検査［`65,535` または `int16` 超過時即 **`TH063: BinaryFieldOverflow`**］で算出すること。）

**共有コンパイラヘルパ・演算子定量テーブルおよび静的呼出深度上限（`TH112`）**:
- **静的呼出スタック深度上限 (`TT_MAX_CALL_STACK = 32`, `TH112`)**: `prep` およびすべてのグリフ `g` をルートとする非巡回コールグラフ（5.5.3 節 2 項 `TH019`）において、ユーザー定義 `fpgm` 関数および上記共有コンパイラヘルパ（下表 `callDepth`）の双方を含む帰納的呼出ネスト深度 $\text{callDepth}(\text{root}) = \max_{c \in \text{Calls}(\text{root})} \text{callDepth}(c)$（各 `FDEF` は $\text{callDepth}(f) = 1 + \max_{c \in \text{Calls}(f)} \text{callDepth}(c)$、葉関数は `1`）が **`32` を超過**した場合、コンパイラはコンパイルエラー **`TH112: CallStackOverflow`** を送出しなければならない (MUST)（実機 FreeType では深度 `33` で `prep` は `FT_LOAD_DEFAULT (0x00)` 下でも `err = 130` で失敗し、`glyf` は `FT_LOAD_PEDANTIC (0x80)` で `err = 130`・`0x00` で `0`［サイレント中断］となる）。
- **共有 `fpgm` ヘルパの規範定量値**（`funcStorage` は統合コールグラフ干渉解析により `AllocatedFuncFrameSize` / `TH101` へ算入；サイズ欄は FreeType 6.18.3 参照実装の計測目安）：

| ヘルパ `FDEF` | `peak_internal` | `funcStorage`（自 / 連鎖計） | `callDepth` | 後方ジャンプ | 参照サイズ目安 |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `tdiv_pos` | `6` | `4` / `4` | `1` | `0` | 約 3.5〜3.7 KB |
| `signed_tdiv` | `6`（引数退避後 `tdiv_pos` 呼出） | `2` / `6` | `2` | `0` | 約 0.4 KB |
| `signed_mod` | `7` | `2` / `6` | `2` | `0` | 約 0.5 KB |
| `schrage` | `6`（`X` 退避後 `tdiv_pos` 呼出） | `3` / `7` | `2` | `0` | 約 147 B（リーフ展開任意版は `895 B`） |
| `mod_mul_div` | `7`（`tdiv_pos` `6`＋残余 1 要素） | `7` / `11` | `2` | `0` | 約 4.85〜4.94 KB |
| `lerp32` | `8`（`mod_mul_div` `7`＋残余 1 要素） | `12` / `23` | `3` | `0` | 約 1.8〜2.1 KB |
| `bitop` | `4` | `6` / `6` | `1` | `0` | 約 4.14〜4.26 KB |
| `shl` | `4` | `2` / `2` | `1` | `0` | 約 211 B |
| `ashr` | `64` | `5` / `5` | `1` | `0` | 約 3.06〜3.17 KB |
| `tz_0..tz_11` | `2`（カーソル上；`d=0` 計 `3`） | `0` / `0` | `k + 1`（`1..12`） | `0` | 約 116 B + 各 10 B（最大約 226 B） |

  （※① `ashr` の `peak_internal = 64` は公理的規範上限［FreeType 実測：`N = 1` で内部 63 / 空スタック 64］であり、7.3.5 節 2 項の `IF/EIF` 直列展開に通常の抽象合流を素朴適用して生じる偽リーク `61` は発生しない［常に `d_leak = 0`］。② 規範 `schrage(X)` は FreeType LP64 実測で `DIV(2147480810, 127773)` が最近接丸めにより `1075648` を返し `>> 6 = 16807 ≠ 16806`（`16807 × 127773 - 1 = 2,147,480,810` の真商より `+1` 誤差；32-bit VM では `X > 33,554,431` で `X * 64` 自体も溢れる）となるのを防ぐため生 `DIV[]` を使用せず `tdiv_pos(X, 127773)` を呼び出す［`callDepth = 2`, `funcStorage = 3 / 7`, `peak_internal = 6`, 約 `147 B`］；なお `tdiv_pos` を呼ばない 15-bit 静的アンロールのリーフ実装は `callDepth = 1`, `funcStorage = 3 / 3`, `peak_internal = 5`, `0` バックジャンプで実測 `895 B` となる。③ `mod_mul_div` は全要素を事前退避すれば `peak_internal = 6`、比較用残余 1 要素保持時は `7`［表は安全側上限 `7`］；`lerp32` も同様に `selfStorage = 12` への全退避で `7`、残余 1 要素保持時で `8`［表は安全側上限 `8`］。④ `mod_mul_div` の `selfStorage = 7` のうち `1` スロットは非負剰余 `R` 返却専用の非再入スクラッチ `s_mmd_rem` に充当する［7.3.3 節］。）
- **二項・単項・`stab` の決定論的相対追加ピーク**:
  - **`opRelPeak(op)`**（積載済み 2 オペランド `[A_val, B_val]` の上に追加消費する高さ；総深度 $d_{\text{ops\_base}} + 2 + \operatorname{opRelPeak}(\text{op})$）：`+`, `-`, `==`, `!=`, `<`, `<=`, `>`, `>=` = **`0`**；`*` = **`3`**（7.3.1 節の追加スロット 0 純スタック展開 `CINDEX 2`＋`PushConst32(-33554432)`［幅 `2`］の厳密ピーク $d_{\text{ops\_base}} + 2 + 3 = d_{\text{ops\_base}} + 5$；※一時スロット `s_B` 退避を行う任意実装は `2` だが規範静的上限は `3`）；`/` = **`4`**；`%` = **`5`**；`&`, `|`, `^` = **`3`**（3 引数目 `op` ＋ `fid` 幅 `2` 込み）；動的 `<<` = **`2`**（定数インライン `<< C` = **`0`**）；`>>` = **`62`**（総深度 $d_{\text{ops\_base}} + 64$ ゆえ $d_{\text{ops\_base}} \ge 193$ で `257 > 256` となり `TH102`）。
  - **`unaryOpRelPeak(op_u)`**（積載済み 1 オペランド `[E_val]` の上に追加消費する高さ；総深度 $d_{\text{op\_base}} + 1 + \operatorname{unaryOpRelPeak}(\text{op}_u)$）：単項 `+`, `-`, `!`, `cast<int>(bool)`, `cast<int>(funits)`, `cast<int>(frames)`, `cast<funits>(int)`, `cast<frames>(int)`, 恒等キャスト = **`0`**；`~`, `cast<bool>(int)`, `cast<px>(int)` = **`1`**；`cast<int>(px)` = **`5`**（7.3.4 節 3 項の `signed_tdiv(px, 64)` 呼出：第 2 引数 `64` を積んで $d_{\text{ops\_base}} = d_{\text{op\_base}}$ 上で `signed_tdiv`［`peak_internal = 6`］を実行するため総深度 $d_{\text{op\_base}} + 6 = d_{\text{op\_base}} + 1 + 5$、定数畳み込み不可の実行時変換時は `signed_tdiv`／`tdiv_pos` を `ReferencedCompilerHelpers` へ算入）；`cast<px>(funits)` = **`6`**（総深度 $d_{\text{op\_base}} + 7 \ge \max(6, 2 + 3)$）；`cast<funits>(px)` = **`7`**（総深度 $d_{\text{op\_base}} + 8 \ge 1 + \text{peak}_{\text{internal}}(\text{mod\_mul\_div}) = 8$）。
  - **`stabRelPeak`**: `stab` 本体存在時 = **`9`**（`peak_internal(lerp32) = 8` を包含；`inject_bytecode_glitch = true` のみで変位本体省略かつ $P > 0$ 時 = **`2`**、$P == 0$ 時 = **`0`**）。

ここで：
- **$\text{tapeLen}_g$** は、グリフ `g` の直下およびグリフ内のすべての `compute` ブロックで宣言された各 `tape` の長さの総和（非共有割当）である。
- **$\text{AllocatedFuncFrameSize}$** は、5.5.1 節に規定される統合コールグラフ解析により、`prep` および全グリフから呼び出されるすべての関数フレームに対し、統一ベースアドレス $\text{FrameBase}$ を起点として互いに干渉する呼び出しチェーン間で重ならず、かつ単一 `FDEF` ごとに一意な固定スロット位置を割り当てた関数フレーム空間の総サイズである（下限は $\max(\max_g \text{maxFuncStorage}_g, \ \text{maxFuncStorage}_{\text{prep}})$、関数なし時は `0`）。
- **$\text{MaxExprStackDepth}$** は、`prep` および各グリフ `g` のコールグラフ上のすべての実行パスにおける同時スタック要素数の最大値（ここで任意の `MayLeakAsm == false` 式 $E$ の**評価基底 $d_{\text{base}}$ からの相対最大消費高さを $\operatorname{relPeak}(E) \ge 1$**、任意の二項／複合代入演算子 `<op>` が既に積まれた 2 オペランド `[A_val, B_val]`（2 オペランド直下のスタック深度を $d_{\text{ops\_base}}$ とするとき総深度 $d_{\text{ops\_base}} + 2$）の**さらに上に一時消費する追加スタック高さを $\operatorname{opRelPeak}(\text{op}) \ge 0$**［すなわち `<op>` 実行中ピークは常に $d_{\text{ops\_base}} + 2 + \operatorname{opRelPeak}(\text{op})$；`ADD[]`/`SUB[]` 等ネイティブ 1 命令は `0`、Safe 除算 `DUP[]` ガードや 7.3 節 0 バックジャンプ共有 `fpgm` ヘルパ呼出展開は対応展開および呼び出し先ヘルパ本体ピーク $\text{peak}_{\text{internal}}(\text{helper})$ を含む最大追加深さ］、および任意の単項／明示キャスト演算子 $\text{op}_u \in \{+, -, !, \sim, \text{cast}\langle T \rangle\}$ が既に積まれた 1 オペランド `[E_val]` の上に一時消費する追加スタック高さを **$\operatorname{unaryOpRelPeak}(\text{op}_u) \ge 0$**［`NEG[]`/`NOT[]`/`cast<int>(bool)`/`int <-> funits`/`int <-> frames` 再解釈は `0`、`~`（`PUSHW[0] -1; SWAP[]; SUB[];`）・`cast<bool>(int)`・`cast<px>(int)` は `+1`、`cast<int>(px)` は `+5`、`cast<px>(funits)` / `cast<funits>(px)` は `+6` / `+7` として 7.3.4 節展開および共有 `fpgm` ヘルパ呼出ピークを含む最大追加深さ］と定義する：入れ子演算、単項・キャスト演算 `op_u E`［非リーク時は $d_{\text{cur}} + \max(\operatorname{relPeak}(E), \ 1 + \operatorname{unaryOpRelPeak}(\text{op}_u))$、`MayLeakAsm(E) == true` 時は $\max(\operatorname{peak}_{d_{\text{cur}}}(E), \ d_{\text{after\_E}} + \operatorname{unaryOpRelPeak}(\text{op}_u))$］、短絡演算子 `&&`/`||`［下記 `A` 評価・`DUP[]` $+1$ ピーク・`B` 評価の成分別規則］、逆順引数プッシュ、下記 `MayLeakAsm` 判定に伴う `SWAP[]`／一時退避／再読込展開時の定量スタックピーク（スカラー代入・初期化 `v = RHS;` / `var/val v = RHS;` における **`MayLeakAsm(RHS) == false` 時 $d_{\text{cur}} + \max(w(\text{slot}_v), \ 1 + \operatorname{relPeak}(\text{RHS}))$** および **`MayLeakAsm(RHS) == true` 時 $\max(\operatorname{peak}_{d_{\text{cur}}}(\text{RHS}), \ d_{\text{after\_rhs}} + w(\text{slot}_v))$**、スカラー複合代入 `v op= RHS;` における `MayLeakAsm(RHS) == false` 時 $d_{\text{cur}} + \max(1 + w(\text{slot}_v), \ 2 + \operatorname{relPeak}(\text{RHS}), \ 3 + \operatorname{opRelPeak}(\text{op}))$ および `MayLeakAsm(RHS) == true` 時 $\max(d_{\text{cur}} + \max(w(s_{\text{old}}), \ 1 + w(\text{slot}_v)), \ \operatorname{peak}_{d_{\text{cur}}}(\text{RHS}), \ d_{\text{after\_rhs}} + w(s_{\text{old}}), \ d_{\text{after\_rhs}} + 1 + \operatorname{opRelPeak}(\text{op}), \ d_{\text{after\_rhs}} + w(\text{slot}_v))$、**`tape` 読み出し式 `arr[idx]`（`IndexAccess`）および Safe クランプ `clamped_idx`（3.3 節：`[idx]; PUSHB[0] 0; MAX[]; PushConst32(N - 1); MIN[];`、追加 Storage 0、`unsafe` 時は `[idx]` のみ）**における定量ピーク［Safe 時 $\operatorname{relPeak}(\text{clamped\_idx}) = \max(\operatorname{relPeak}(\text{idx}), \ 1 + w(N - 1))$・リーク時 $\operatorname{peak}_{d_{\text{cur}}}(\text{clamped\_idx}) = \max(\operatorname{peak}_{d_{\text{cur}}}(\text{idx}), \ d_{\text{after\_idx}} + w(N - 1))$；`arr[idx]` 読み出し `[clamped_idx]; PushConst32(base); ADD[]; RS[];` は **`MayLeakAsm(idx) == false` 時 $d_{\text{cur}} + \max(\operatorname{relPeak}(\text{clamped\_idx}), \ 1 + w(\text{base}))$**、**`MayLeakAsm(idx) == true` 時 $\max(\operatorname{peak}_{d_{\text{cur}}}(\text{clamped\_idx}), \ d_{\text{after\_idx}} + w(\text{base}))$**］、`tape` 代入・複合代入 `arr[idx] = RHS;` / `arr[idx] op= RHS;` における定量ピーク（ここで `MayLeakAsm(idx) == true` 時に `[clamped_idx]; PUSH base; ADD[]; PUSH s_addr; SWAP[]; WS[];` で絶対スロットを退避した直後の残余深度を **$d'_{\text{idx}} = d_{\text{after\_idx}} - 1$**、また `RHS` 評価開始直前の深度を **$d_{\text{pre\_rhs}}$**［`MayLeakAsm(idx) == true` 時は $d'_{\text{idx}} = d_{\text{after\_idx}} - 1$、それ以外は $d_{\text{cur}}$］と定義する；`MayLeakAsm(idx) == false && MayLeakAsm(RHS) == false` 時：単純代入 $d_{\text{cur}} + \max(\operatorname{relPeak}(\text{clamped\_idx}), \ 1 + w(\text{base}), \ 1 + \operatorname{relPeak}(\text{RHS}))$、複合代入 $d_{\text{cur}} + \max(1 + w(s_{\text{addr}}), \ 1 + \operatorname{relPeak}(\text{clamped\_idx}), \ 2 + w(\text{base}), \ 2 + \operatorname{relPeak}(\text{RHS}), \ 3 + \operatorname{opRelPeak}(\text{op}))$；`MayLeakAsm(idx) == true && MayLeakAsm(RHS) == false` 時：単純代入 $\max(\operatorname{peak}_{d_{\text{cur}}}(\text{clamped\_idx}), \ d_{\text{after\_idx}} + w(\text{base}), \ d_{\text{after\_idx}} + \operatorname{relPeak}(\text{RHS}))$、複合代入 $\max(\operatorname{peak}_{d_{\text{cur}}}(\text{clamped\_idx}), \ d_{\text{after\_idx}} + w(\text{base}), \ d_{\text{after\_idx}} + w(s_{\text{addr}}), \ d'_{\text{idx}} + 1 + w(s_{\text{addr}}), \ d'_{\text{idx}} + 2 + \operatorname{relPeak}(\text{RHS}), \ d'_{\text{idx}} + 3 + \operatorname{opRelPeak}(\text{op}))$；`MayLeakAsm(RHS) == true` 時：`s_addr` 確保ピーク $\operatorname{peakAddrSpill}$［`MayLeakAsm(idx) == true` 時は $\max(\operatorname{peak}_{d_{\text{cur}}}(\text{clamped\_idx}), \ d_{\text{after\_idx}} + w(\text{base}), \ d_{\text{after\_idx}} + w(s_{\text{addr}}))$、それ以外は $d_{\text{cur}} + \max(w(s_{\text{addr}}), \ 1 + \operatorname{relPeak}(\text{clamped\_idx}), \ 2 + w(\text{base}))$］に複合代入時の `s_old` 退避ピーク $d_{\text{pre\_rhs}} + \max(w(s_{\text{old}}), \ 1 + w(s_{\text{addr}}))$・`RHS` 評価 $\operatorname{peak}_{d_{\text{pre\_rhs}}}(\text{RHS})$・複合代入演算ピーク $\max(d_{\text{after\_rhs}} + w(s_{\text{old}}), \ d_{\text{after\_rhs}} + 1 + \operatorname{opRelPeak}(\text{op}))$・および最終格納ピーク $d_{\text{after\_rhs}} + w(s_{\text{addr}})$ の最大値）、二項演算 `A op B`［非リーク時は $\max(\operatorname{peak}_{d_{\text{cur}}}(A), \ d_{\text{after\_A}} + \operatorname{relPeak}(B), \ d_{\text{after\_A}} + 1 + \operatorname{opRelPeak}(\text{op}))$、`MayLeakAsm(B) == true` 時は $\max(\operatorname{peak}_{d_{\text{cur}}}(A), \ d_{\text{after\_A}} + w(s_{\text{lhs}}), \ \operatorname{peak}_{d_{\text{after\_A}} - 1}(B), \ d_{\text{after\_B}} + w(s_{\text{lhs}}), \ d_{\text{after\_B}} + 1 + \operatorname{opRelPeak}(\text{op}))$］、多引数 `fpgm` 呼出における非退避（逆順プッシュ）時・退避時の各実引数評価／退避／再読込ピーク［下記 `fpgm` 関数ボトムアップ要約の多引数呼出規則および 5.5.3 節 6 項］）、呼出側 `PUSH FunctionID` 合成ピーク $N + w_{\text{fid}}$ および `FDEF` 引数格納プロローグ `PUSH slot_i; SWAP[]; WS[];` ピーク、`while`/`for` ループ制御のジャンプオフセットプッシュ（ケース A の `offset_to_end` 事前ピーク $d + w_{\text{off\_end}}$ と `[cond]` 評価基底 $d + 1$、ケース B の分岐前ピーク $d_{\text{cond\_out}} + w_{\text{off\_end}}$、`break;` の $d_{\text{cur}} + w_{\text{off\_break}}$、`continue;` の $d_{\text{cur}} + w_{\text{off\_continue}}$、およびバックエッジ `JMPR[]` の $d_{\text{upd}} + w_{\text{off\_start}}$）、7.3 節の算術エミュレーション展開時のスタック消費、5.3 節 2 項の Phase 2 `MDAP`/`MDRP`/`MIRP`/`SRP0` および `SHP[1/0]` 最大 254 頂点バッチ（$d_{\text{cur}} = 0$ 上でバッチ長 $1 \le b \le 254$ に対し $\max_{1 \le j \le b}((j - 1) + w(\text{pt}_j)) \le 255 \le 256$）、5.3 節 3 項の単一頂点変位 `PointRef.ShiftX(dx)` / `PointRef.ShiftY(dx)`（5.5.3 節 6 項の正規 32 ビットプッシュ幅 $w_{\text{pt}} = w(\text{pt}) \in \{1, 2, 3\}$ に対し、`MayLeakAsm(dx) == false` 時 $d_{\text{cur}} + \max(w_{\text{pt}}, \ 1 + \operatorname{relPeak}(\text{dx}))$、`MayLeakAsm(dx) == true` 時 $\max(\operatorname{peak}_{d_{\text{cur}}}(\text{dx}), \ d_{\text{after\_dx}} + w_{\text{pt}})$）、5.3 節・5.4 節の `EdgeRef` 最大 254 頂点バッチ `SHPIX[]` における現在深度 $d_{\text{cur}}$ 上での事前一時スロット $s_{\text{tmp}} \in \text{locals}_g$（$1 \le s_{\text{tmp}} \le 65534$, 番号プッシュ幅 $w_s \in \{1, 2\}$）への変位格納ピーク（`MayLeakAsm(dx) == false` 時 $d_{\text{cur}} + \max(w_s, \ 1 + \operatorname{relPeak}(\text{dx}))$、`MayLeakAsm(dx) == true` 時 $\max(\operatorname{peak}_{d_{\text{cur}}}(\text{dx}), \ d_{\text{after\_dx}} + w_s)$）および格納後残余深度 $d_{\text{post\_store}}$（`MayLeakAsm(dx) == false` 時は $d_{\text{cur}}$、`true` 時は $d_{\text{after\_dx}} - 1$）上のバッチ消費ピーク $d_{\text{post\_store}} + \max((b-1)+w_{\text{pt}}, \ b+w_s)$、5.4 節 5 項のネイティブ `DELTAP1..3` 最大 `127` `(arg, pt)` ペアバッチ（頂点数 $b \times \text{PPEM数 } M$ を 127 ペア単位へ分割）における $d_{\text{cur}} + (2k + 1)$（$1 \le k \le 127$, 相対最大 `255`）および Phase 4 昇格 `SHPIX[]` の `MPPEM` 条件判定（単一比較時 $d_{\text{cur}} + \max(1 + w(v), \ 2)$、閉区間 `in A..B` 時 $d_{\text{cur}} + \max(1 + w(A), \ 2 + w(B), \ 3)$、すなわち通常範囲 $A, B \le 32767$ で $d_{\text{cur}} + 3$）、5.3 節 5 項の Phase 5 `InterpolateBetween`（`SRP1`/`SRP2`/`IP[]` および仮想アンカー設定が Phase 3 出口残余深度 $d_{\text{cur}}$ 上で消費する $d_{\text{cur}} + \max(w(p_1), \ w(p_2), \ w(\text{target}), \ 1)$ 相当のピーク）、5.5.1 節・5.5.4 節 2 項の `prep` 末尾シャドウバックアップ保存列（変更対象グローバルスロット $s \in \text{ShadowedGlobals}$ ごとに `PUSH s_bak; PUSH s; RS[]; WS[];` を順次実行する際の終端深度 $d_{\text{prep\_end}}$ 上のピーク $d_{\text{prep\_end}} + \max_{s \in \text{ShadowedGlobals}} (3 \text{ if } s \ge 32768 \text{ else } 2)$、なお `WS[]` 完了後は深度 $d_{\text{prep\_end}}$ へ戻る）、および **各対象グリフ先頭プロローグ（$d = 0$）での `prep` シャドウバックアップ復元列**（変更・参照対象スロット $s$ ごとに `PUSH s; PUSH s_bak; RS[]; WS[];`、ピークは $\max(w(s), 1 + w(s_{\text{bak}}))$ すなわち $s_{\text{bak}} \ge 32768$ 時 `3`・$s_{\text{bak}} < 32768$ 時 `2`、1 スロットあたり約 `8〜14 B` を `BytecodeLen_g` / `TH111` へ算入）ならびに **3.3 節 `tape<T, N>` の開始時 0 バックジャンプ正規ゼロ初期化列（$d = 0$）**（$N \le 16$ のインライン展開は $\text{base} + N - 1 < 32768$ 時 `2`・$\ge 32768$ 時 `3`、$N > 16$ の `tz_0..tz_k` 呼出展開は常にピーク **`3`**・呼出深度 $k + 1 \le 12$ を `TH112` へ算入）、5.6.2 節の Phase 7 `stab` エンジン本体（16 倍展開ループおよび 7.3 節共有 `fpgm` ヘルパ呼出ピーク）の実行時相対消費ピーク $\operatorname{stabRelPeak}$（RNG・`tdiv_pos`・`mod_mul_div`・ループおよび同 7 項の `inject_bytecode_glitch` 相対 `+2` を含む現在深度 $d_{\text{cur}}$ 上の $d_{\text{cur}} + \operatorname{stabRelPeak}$）、下記・5.3 節・5.3.1 節・5.5.3 節・5.5.4 節の Graphics State 復元列［42 バイト `RestoreDefaultGS` および `[PreserveNativeOutlines]` Phase 3 後 `SCANCTRL`/`SCANTYPE` 再設定列］挿入点ごとの現在深度 $d_{\text{cur}}$［呼出元滞留値・`asm` 残余値・戻り値を含む］に対する相対一時追加スタック `+1` すなわち $d_{\text{cur}} + 1$、呼び出し先 `fpgm` 関数チェーンの累積スタック消費および各関数 `f` の確定出口スタックリーク量 $d_{\text{leak}}(f)$ の呼出元への加算伝播、下記全反復パス（第 1 パスおよび第 2 パス以降のワークリスト不動点反復を含む）でのループ反復スタック成長検査（`TH102`）、および幾何命令・下記規範規則に基づく `asm` プッシュ数の和）として算定される (MUST)。
- **$\text{TwilightPointsUsed}$ の同時確保・非衝突および到達可能性規則**: 各グリフ `g` においてコンパイラが確保する仮想アンカーポイント（$\text{AnchorPoints}_g$ 個；標準の Zone 1 トポロジカル順 `IP[]` パイプラインでは `0`、拡張実装で確保する場合は 3.2.2 節 3 項(a) 通り CVT＋`MIAP[0]` で `Zone0.org` 初期化を要する）は、`prep`・`prep` から到達可能な `fpgm` 関数（$\text{Reachable}(\text{prep})$）・グリフ `g`・および `g` からコールグラフ上到達可能な `fpgm` 関数 `f`（$\text{Reachable}(g)$）内の `asm` が参照する生 Zone 0 インデックス $[0, \text{BaseZ0}_g - 1]$ を破壊しないよう、必ずオフセット $\text{BaseZ0}_g$ 以降のインデックス $[\text{BaseZ0}_g, \text{BaseZ0}_g + \text{AnchorPoints}_g - 1]$ へ割り当てる (MUST)。また、$\text{AllocatedFuncFrameSize}$ と同様に、`prep` および全グリフのいずれからも呼び出されない未到達（Dead）な `fpgm` 関数は `maxTwilightPoints` および `TH109` 判定の対象外とする。
- **`asm { ... }` ブロックおよび制御フロー・関数呼出に対する決定的静的解析基準（Normative Static `asm` Stack & Zone-0 Analysis）**:
  すべての準拠コンパイラで `maxTwilightPoints`, `maxStackElements`, `TH102`, `TH109` の算定結果が完全に一致するよう、コンパイラは各 `asm` 命令列（4.4 節の構造化文法でパースされた命令列）およびそれを包含する TrueSharp 文・制御フロー・`fpgm` コールグラフを以下の決定的規則で走査し、単一成分抽象状態 4 つ組 **`(d_cur, d_min_rem, stack, reg)`**（`d_cur` は最大上限スタック深度、`d_min_rem` は `CLEAR[]` や動的縮小・リセットを考慮した最低生存スタック深度下限、`stack` は長さ `d_cur` の要素列で各要素は `Const(v)` または `Unknown`、`reg` は 7 個の状態レジスタ組 **`(ZP0, ZP1, ZP2, loop, RP0, RP1, RP2)`**）を更新しなければならない (MUST)。さらに **`fpgm` 関数 `f` の内部解析では、呼出元スタックが未消去（`cleared = false`）の経路群と `CLEAR[]`（または `CLEAR[]` 含有関数呼出）を既に通過済み（`cleared = true`）の経路群が合流時に互いを水増し・混同しないよう、状態を 2 成分の組 `(Comp_nc, Comp_clr)`（`Comp_nc` は非クリア成分 `Option (d_cur, d_min_rem, stack, reg)`、`Comp_clr` はクリア後成分 `Option (d_cur, d_min_rem, stack, reg)`）として個別保持**し、存在（`Some`）する各成分に対して文・式・`asm` 命令の遷移を個別に適用する（成分 `Comp_nc` 上で `CLEAR[]` が実行されたパスは `Comp_clr` へ移行し、同種の成分同士が合流するときのみそれぞれ `(max d_cur, min d_min_rem)` で統合する；一方、`prep` および各グリフ `g` には呼出元が存在しないため単一成分で解析し、`CLEAR[]` 通過時は当該パスのブロック内リセット基点を `0` に更新しつつ `EIF` 等で他経路と単純合流する）。各実行単位（`prep`、各グリフ `g`、各 `fpgm` 関数 `f`）の開始時における初期状態は **`d_cur = 0`, `d_min_rem = 0`, `stack = []`**, **`ZP0 = ZP1 = ZP2 = Const(1)`, `loop = Const(1)`, `RP0 = RP1 = RP2 = Const(0)`**（`fpgm` は `Comp_nc = Some(0, 0, [], reg_init)`, `Comp_clr = None`；および OpenType 1.9.1 全標準 Graphics State デフォルト値：`delta_base = 9`, `delta_shift = 3`, `round_state = RTG`, `auto_flip = true`, `minimum_distance = 64`, `cvt_cut_in = 68`, `single_width_cut_in = 0`, `single_width_value = 0`, `scan_control = 0`, `scan_type = 0`）とする（これを物理 VM 上でも厳密保証するため、5.5.4 節通り `prep` 末尾［直接 `asm` を含む場合］・5.5.3 節通り直接 `asm` を含む各 `fpgm` 関数 `f` の入口/出口・および 5.3 節通り直接 `asm` を含むグリフの Phase 3 末尾で 42 バイトの完全 Graphics State 復元列 `RestoreDefaultGS` を自動挿入し、さらに `[PreserveNativeOutlines]` グリフが直接 `asm` を含むか `Reachable(g)` 内に直接 `asm` を含む `fpgm` 関数が存在する場合は 5.3 節 3 項・5.3.1 節 2 項通り Phase 3 直後に 7 バイトの `SCANCTRL`/`SCANTYPE` 再設定列を自動再挿入する）。
  - **`fpgm` 関数 `f` のボトムアップ要約（`d_leak_nonclear(f)`, `d_leak_after_clear(f)`, `d_leak(f)`, `HasAsmReset(f)`, `HasFpgmClear(f)`/`MustFpgmClear(f)`, `peak_internal(f)`, `AsmZone0_f`）と呼出側ピーク・`CLEAR[]`・オペランド保護規則**:
    5.5.3 節 2 項（`TH019`）により `fpgm` コールグラフは必ず非巡回（DAG）であるため、コンパイラは各 `fpgm` 関数 `f` を**コールグラフのトポロジカルボトムアップ順（呼び出される葉関数から呼び出し元へ）**で事前解析し、相対入口状態 `(Comp_nc = Some(0, 0, [], reg_init), Comp_clr = None)`（仮引数格納および入口 `RestoreDefaultGS` 通過直後相当）から出発したときの **(i) 関数内部相対ピーク深度 $\text{peak}_{\text{internal}}(f)$**（入口 `RestoreDefaultGS` の `0 + 1`、式・制御フロー・呼出先ピーク・`return` 評価および出口 `RestoreDefaultGS` の $d_{\text{exit}} + 1$［ここで $d_{\text{exit}} = d_{\text{leak\_path}} + \text{ret}$、非 `void` 関数は $\text{ret} = 1$・`void` 関数は $\text{ret} = 0$；5.5.3 節 8 項と一致］を含む最大相対深度）、**(ii) 関数内 `AsmZone0_f`**、**(iii) 非クリア経路／クリア後経路の出口リーク量** — 各到達可能脱出パス（下記 `return [Expr];` および `void` 関数終端 `}` の非フォールスルー規則による到達可能パスのみ）において非クリア成分 `Comp_nc` から収集された `(d_leak_path, d_min_path)` にわたる最大値 $d_{\text{leak\_nonclear}}(f) = \max_{\text{nc}} d_{\text{leak\_path}}$ および最小値 $d_{\text{leak\_nonclear\_min}}(f) = \min_{\text{nc}} d_{\text{min\_path}}$（脱出時 `Comp_nc` が全経路で不在、すなわち `MustFpgmClear(f) == true` のときはともに `0`）、クリア後成分 `Comp_clr` から収集された `(d_leak_path, d_min_path)` にわたる最大値 $d_{\text{leak\_after\_clear}}(f) = \max_{\text{clr}} d_{\text{leak\_path}}$ および最小値 $d_{\text{leak\_after\_clear\_min}}(f) = \min_{\text{clr}} d_{\text{min\_path}}$（`HasFpgmClear(f) == false` のときはともに `0`）、ならびに総合リーク上限 **$d_{\text{leak}}(f) = \max(d_{\text{leak\_nonclear}}(f), \ d_{\text{leak\_after\_clear}}(f)) \ge 0$**、**(iv) 非線形リセット包含述語 $\text{HasAsmReset}(f), \ \text{HasNonclearReset}(f) \in \{\text{true}, \text{false}\}$**（`f` 自身または $\text{Reachable}(f)$ のいずれかの関数が下記 4 項の静的リセットに遭遇した場合に `HasAsmReset(f) = true`、特に `Comp_nc` 上で非 `CLEAR[]` の静的リセットに遭遇し得た場合に `HasNonclearReset(f) = true`）、ならびに **(v) `fpgm` 内 `CLEAR[]` 実行述語 $\text{HasFpgmClear}(f), \ \text{MustFpgmClear}(f) \in \{\text{true}, \text{false}\}$**（脱出時に `Comp_clr` が 1 経路以上存在するとき $\text{HasFpgmClear}(f) = \text{true}$ かつ $\text{HasAsmReset}(f) := \text{true}$ とし、脱出時に `Comp_nc` が存在せず `Comp_clr` のみが存在するとき $\text{MustFpgmClear}(f) = \text{true}$ とする）を決定論的に算出する (MUST)（純粋高水準関数では常に $d_{\text{leak\_nonclear}}(f) = d_{\text{leak\_after\_clear}}(f) = d_{\text{leak}}(f) = 0, \ \text{HasAsmReset}(f) = \text{HasNonclearReset}(f) = \text{HasFpgmClear}(f) = \text{false}$）。ここで関数内の `asm` ブロック（または `CLEAR[]` 直後の残余列）において `CLEAR[]` 自体は `Comp_nc`/`Comp_clr` の別を問わず当該パスを `Comp_clr`（`stack := []`, `d_cur := 0`, `d_min_rem := 0`, `p_since_clear := 0`）へ移行して残余命令の追跡を継続するため、**`CLEAR[]` 以前に積まれた要素（例：`fn f() -> int { asm { PUSHB[1] 1, 2; CLEAR[]; } return 0; }` の `[1, 2]`）が `d_leak_after_clear(f)` や非クリア分岐側の $d_{\text{leak\_nonclear}}$ へ混入することはない**（仮に `CLEAR[]` **以後**に 4 項 (b) リセットが起きた場合は、4 項 (b) の通り `Comp_clr` の出口を `d_out = p_since_clear + P_asm_post_reset`・ブロックピークを `max(p_before_all, d_asm_entry + P_asm_all, d_out)` とする）。
    さらに、任意の式 `Expr` が `d_leak(f) > 0` または `HasAsmReset(f) == true` を満たす `fpgm` 関数を直接または部分式経由で呼び出し得るとき **`MayLeakAsm(Expr) = true`**（それ以外は `false`）と定義する。$d_{\text{leak}}(f) > 0$ の関数が戻り値直下に残余要素 $d_{\text{leak}}(f)$ を積んだまま復帰する場合（あるいは `HasFpgmClear` / `HasAsmReset` の関数が呼出前に残されたオペランドを消去・破壊し得る場合）、呼び出し元が式評価の前にオペランド（`JROF[]` ジャンプオフセット、`PointRef.Shift*` の頂点番号 `pt`、`WS[]` スロット番号や `tape` 基底・インデックス、二項演算左辺、多引数 `CALL[]` 先行引数）をスタック上に先行配置するとスタックトップ順序が破壊されるため、**`MayLeakAsm` が `true` となる式については、5.3 節 3 項（`PointRef.Shift*` の `[dx]; PUSH pt; SWAP[]; SHPIX[];` および `EdgeRef.Shift*` の一時スロット格納）、5.5.1 節（代入・複合代入・`tape` 添字/格納・二項演算）、5.5.2 節 2 項（`while`/`for` 条件式 + `SWAP[]; JROF[];`）、および 5.5.3 節 6 項（多引数 `fpgm` 呼出のいずれかの引数に `MayLeakAsm` がある場合の先行引数スクラッチ退避）に規定される `SWAP[]`／一時スロット退避ローワリングを必ず適用しなければならない (MUST)**（`MayLeakAsm == false` の通常式には一切の追加命令・一時スロットを課さない）。
    任意の呼び出し箇所（`prep`、グリフ `g`、または上位関数 `h`）において引数評価前の状態 `(d_call_base, d_min_base)` から `callee(Arg_1, ..., Arg_N)`（Function ID $\text{fid} \in [0, 65534]$、仮引数フレームスロット $\text{slot}_1, \dots, \text{slot}_N \in [1, 65534]$）を呼び出す際、左から右への引数評価は 5.5.3 節 6 項に従って **(i) 非退避（逆順直接プッシュ）時**は各実引数 $\text{Arg}_k$（$k = N, \dots, 1$）が先に積まれた $N - k$ 個の引数の上で評価されるため引数評価ピーク **$\max_{1 \le k \le N}(d_{\text{call\_base,max}} + (N - k) + \operatorname{relPeak}(\text{Arg}_k))$**（特に $\text{Arg}_1$ は $d_{\text{call\_base,max}} + (N - 1) + \operatorname{relPeak}(\text{Arg}_1)$）および引数評価完了後の基底 **$(d_{\text{post\_args}}, d_{\min,\text{post\_args}}) = (d_{\text{call\_base}}, d_{\min\_\text{base}})$** を得、**(ii) 退避パス時**（$N \ge 2$ でいずれかの引数に `MayLeakAsm` または観測可能評価順依存あり）は各先行引数 $\text{Arg}_k$（$1 \le k \le N - 1$）の評価ピーク **$\operatorname{peak}_{d'_{k-1}}(\text{Arg}_k)$**（$d'_0 = d_{\text{call\_base}}$）・退避ピーク **$d_{\text{after\_}k} + w(s_k) = d'_k + 1 + w(s_k)$**（退避後残余状態 $(d'_k, d'_{\min,k})$；引数内のリークおよび `CLEAR[]` / `Comp_clr` 遷移をすべて成分別に伝播）、末尾引数 $\text{Arg}_N$ の評価ピーク **$\operatorname{peak}_{d'_{N-1}}(\text{Arg}_N)$** を経て、$\text{Arg}_N$ 完了後状態 $(d_{\text{after\_}N}, d_{\min,\text{after\_}N})$ から $\text{Arg}_N$ 自身の結果 `1` 要素を控除した **引数評価完了後活性基底 $(d_{\text{post\_args}}, d_{\min,\text{post\_args}}) = (d_{\text{after\_}N} - 1, \ d_{\min,\text{after\_}N} - 1)$**（各活性成分ごと；最大活性深度 $d_{\text{post\_args,max}}$）を得た上で、その上に積まれた $\text{Arg}_N$（高さ `1`）に続けて `PUSH s_{N-1}; RS[]; ... PUSH s_1; RS[];` で逆順再プッシュする際のピーク **$\max_{1 \le m \le N-1}(d_{\text{post\_args,max}} + (N - m) + w(s_m))$** を算入する（例：`callee(leak254(), 1)` at `d_call_base = 0` では `d_post_args = 254` となり再読込ピーク `254 + 1 + 1 = 256`・呼出遷移ピーク `254 + 2 + 1 = 257 > 256` で `TH102` を漏れなく捕捉し、逆に `Arg_1` が `MustFpgmClear` at `d_call_base = 250` では `d_post_args = 0` となり偽 `TH102` を防止する）。`callee` が $N$ 個の実引数を消費する直前の活性基底 $(d_{\text{post\_args}}, d_{\min,\text{post\_args}})$（最大活性深度 $d_{\text{post\_args,max}}$；非退避時は $d_{\text{call\_base}}$ に一致）を用いると、(1) **総ピーク深度**に上記の引数評価・退避・再読込ピーク、呼出遷移ピーク（`PUSH FunctionID; CALL[];` の $N + w_{\text{fid}}(\text{callee})$［`PushConst32(fid)` による $w_{\text{fid}} \in \{1, 2\}$］、および `FDEF` 先頭の引数格納列 `PUSH slot_i; SWAP[]; WS[];`［$i = 1, \dots, N$］の $\text{prologueRelPeak}(\text{callee}) = \max_{1 \le i \le N}((N - i + 1) + w(\text{slot}_i))$［$N = 0$ 時 `0`、$\text{slot}_i \ge 32768$ 時 $w(\text{slot}_i) = 2$、それ以外 $1$］）、および本体ピークを加えた **$d_{\text{post\_args,max}} + \max(N + w_{\text{fid}}(\text{callee}), \ \text{prologueRelPeak}(\text{callee}), \ \text{peak}_{\text{internal}}(\text{callee}))$**（$256$ 超時 **`TH102`**）を厳密算入し、(2) **呼出後状態**を（`ret = 1` if non-void return and not immediately `POP`-ed by `ExprStmt`/`ForUpdate`, else `0` として）以下の通り成分別（`fpgm` 内 2 成分 `(Comp_nc, Comp_clr)`／`prep`・`glyf` 単一成分）に更新する (MUST)：
    - **`fpgm` 内の 2 成分更新**（各活性成分 $(d_{\text{post\_args}}, d_{\min,\text{post\_args}})$ ごとに変換し、同種成分が複数生じた場合は $\max d, \ \min d_{\text{min}}$ で統合）：
      - **$\text{HasFpgmClear}(\text{callee}) == \text{false}$**: 活性成分 `k in {nc, clr}` は種別 `k` を維持したまま **`d_cur := d_post_args + d_leak_nonclear(callee) + ret`**、**`d_min_rem := (0 if HasNonclearReset(callee) else d_min_post_args + d_leak_nonclear_min(callee)) + ret`** へ遷移する。
      - **$\text{HasFpgmClear}(\text{callee}) == \text{true}$ かつ $\text{MustFpgmClear}(\text{callee}) == \text{false}$**: 活性成分 `Comp_nc` からは **(i) 非クリア継続成分 `Comp_nc'`**（`d_cur := d_post_args + d_leak_nonclear(callee) + ret`, `d_min_rem := (0 if HasNonclearReset(callee) else d_min_post_args + d_leak_nonclear_min(callee)) + ret`）と **(ii) クリア分岐成分 `Comp_clr'`**（`d_cur := d_leak_after_clear(callee) + ret`, `d_min_rem := d_leak_after_clear_min(callee) + ret`）の **2 成分へ分離保持**し（単一スカラへ潰して非クリア側に `d_leak_after_clear` を混入させない）、既存 `Comp_clr` がある場合は同様に非クリア継続側・クリア側とも `Comp_clr'` 側へ $(\max d, \ \min d_{\text{min}})$ で統合する。
      - **$\text{MustFpgmClear}(\text{callee}) == \text{true}$**: `Comp_nc`・`Comp_clr` いずれの活性成分からも呼出前スタック $(d_{\text{post\_args}}, d_{\min,\text{post\_args}})$ は全経路で消去され **`Comp_nc := None`**、**`Comp_clr := Some(d_leak_after_clear(callee) + ret, d_leak_after_clear_min(callee) + ret)`** へ移行する。
    - **`prep` およびグリフ `g` 内の単一成分更新**:
      - $\text{HasFpgmClear}(\text{callee}) == \text{false}$ 時：**`d_cur := d_post_args + d_leak_nonclear(callee) + ret`**、**`d_min_rem := (0 if HasNonclearReset(callee) else d_min_post_args + d_leak_nonclear_min(callee)) + ret`**。
      - $\text{HasFpgmClear}(\text{callee}) == \text{true} \land \text{MustFpgmClear}(\text{callee}) == \text{false}$ 時：**`d_cur := max(d_post_args + d_leak_nonclear(callee), d_leak_after_clear(callee)) + ret`**、**`d_min_rem := min((0 if HasNonclearReset(callee) else d_min_post_args + d_leak_nonclear_min(callee)), d_leak_after_clear_min(callee)) + ret`**（2 回目の `POP[]` 等でのアンダーフロー検知を維持）。
      - $\text{MustFpgmClear}(\text{callee}) == \text{true}$ 時：**`d_cur := d_leak_after_clear(callee) + ret`**、**`d_min_rem := d_leak_after_clear_min(callee) + ret`**（かつブロック内 `cleared := true` とし `stack` を `Unknown` 列化）。
    （追加された残余および戻り値スロットはすべて `Unknown` とする；なお `fpgm` 関数が実行時に自身の入口相対深度未満を消費するスタックアンダーフローを起こした場合、`d_call_base > 0` の下で $\text{HasFpgmClear}(\text{callee}) == \text{true}$ を実行して呼出元スタックを消去した場合、または `HasAsmReset(f) == true` パスで呼出元スタック領域を破壊した場合は 7.2 節 1 項の未定義動作となる）。さらに同一直線基本ブロック内で `fpgm` 関数 `callee` を呼び出した場合の各成分の状態レジスタ `reg = (ZP0, ZP1, ZP2, loop, RP0, RP1, RP2)` は以下の 3 分岐規則で更新する：(a) `callee` 自身および `Reachable(callee)` のいずれの関数にも直接 `asm` が存在しない場合は `reg` を不変維持；(b) `callee` 自身が直接 `asm` を含む場合は出口 `RestoreDefaultGS` により `(Const(1), Const(1), Const(1), Const(1), Const(0), Const(0), Const(0))` へ確定更新；(c) `callee` 自身には直接 `asm` がないが `Reachable(callee)` 内の他関数が直接 `asm` を含む場合は、各レジスタについて標準値（`ZP0..2, loop` は `Const(1)`、`RP0..2` は `Const(0)`）に一致する要素のみその `Const` を維持し、それ以外を `Unknown` へ更新する。
  - **基本ブロック内連結・Phase 3 `Shift*` 正規化・TrueSharp 制御構文／短絡演算合流**:
    制御構文（`if`/`while`/`for`）および短絡論理演算（`&&`/`||`）を介さない同一直線基本ブロック内で連続する複数の `asm` ブロック間では、途中の純粋計算文（`var`/`val`/代入/`tape` 操作）を挟んでも `reg` を順次引き継ぎ、途中に Phase 3 のネイティブ動的変位（`PointRef.Shift*` または `EdgeRef.Shift*`）が挟まった場合は 5.3 節 3 項の 6 バイト復元挿入に伴い `(ZP0, ZP1, ZP2, loop)` を `(Const(1), Const(1), Const(1), Const(1))` へ更新する（`RP0, RP1, RP2` は不変）。一方、`if`/`else`/`while`/`for` の制御構文合流点以降の同一実行単位内では、途中に非 `asm` 計算文が挟まったか否かにかかわらず、`reg` の状態は合流結果のまま維持（`Const(1)` 等へ暗黙復帰させず、後続 Phase 3 `Shift*`・直接 `asm` 含有 `fpgm` 呼出・または後続 `asm` 内の明示的定数命令時のみ更新）し、短絡論理演算 `&&` / `||` については 5.5.5 節の構造化 `IF/ELSE/EIF` 展開に対応して下記の専用成分別・点ごと `reg` 合流規則を適用する。さらに Phase 3 に直接 `asm` が存在するグリフでは Phase 3 末尾で 42 バイト完全復元列 `RestoreDefaultGS` を自動挿入する。**TrueSharp 制御構文（`if`/`else`/`while`/`for`）、短絡論理演算（`&&`/`||`）、および非フォールスルー文（`return`/`break`/`continue`）・`void` 関数終端の本体走査は、以下の決定的規則で実行しなければならない (MUST)**：
  - **文列および非フォールスルー遷移（`return` / `break` / `continue` / `void` 関数終端）**:
    各ブロック・分岐内の文列は `fallthrough = true` の状態から順次走査する。
    - **`return [Expr];`（および `void` 関数の暗黙終端 `}`）**:
      - **戻り値式あり（`return Expr;`、非 `void` 関数）**: 各活性成分について `Expr` を評価（内部の関数呼出ピーク・`d_leak`・`CLEAR[]` 伝播を算入し、結果 `+1`）し、当該パスの `peak`（関数内直接 `asm` あり時は出口 `RestoreDefaultGS` `+1` を含む）および**戻り値 `1` 要素を控除した `(d_cur - 1, d_min_rem - 1)`** を各成分（`Comp_nc` 側は非クリア結果集合、`Comp_clr` 側はクリア結果集合）へ記録した上で、即座に `fallthrough := false` とする。
      - **戻り値式なし（`return;`、または `void` 関数の本体ブロック終端 `}` に `fallthrough == true` のまま到達した場合の暗黙脱出）**: 式の評価および **`1` 要素の控除を行わず**、各活性成分の当該パスの `peak`（関数内直接 `asm` あり時は現在深度に対する出口 `RestoreDefaultGS` `d_cur + 1` を含む）および **`(d_cur, d_min_rem)` そのもの（`- 1` しない）** を各成分（`Comp_nc` / `Comp_clr`）へ記録した上で、明示的 `return;` では `fallthrough := false` とする（したがって `void` 関数で `asm { PUSHB[0] 99; }` の後に `return;` または `}` へ到達した場合、脱出リークは正確に `1`・出口 `RestoreDefaultGS` ピークは `2` として算定され、`-1` になることはない）。
    - **`break;`**: 5.5.2 節 2 項のジャンプオフセットプッシュによるピーク **`d_cur + w_off_break`**（各活性成分の $d_{\text{cur}}$ 最大値＋$w_{\text{off\_break}}$、256 超時は `TH102`）を算入し、各活性成分の状態（`Comp_nc` / `Comp_clr` の別を保持した `(d_cur, d_min_rem)`）を最内包囲ループの `break` 脱出集合 $\mathcal{E}_{\text{break}}$ へ記録した上で、即座に **`fallthrough := false`** とする（`update; cond` の評価や後続のブロック内文へは進まない）。
    - **`continue;`**: 5.5.2 節 2 項の `Label_LoopContinue` へのジャンプオフセットプッシュによるピーク **`d_cur + w_off_continue`**（各活性成分の $d_{\text{cur}}$ 最大値＋$w_{\text{off\_continue}}$、256 超時は `TH102`）を算入した上で、現時点の各活性成分から最内包囲ループのバックエッジ列（`update`; `offset_to_start`［ピーク $d_{\text{upd}} + w_{\text{off\_start}}$］; `JMPR[]`; およびヘッダ `[offset_to_end] / [cond] / JROF[]`［下記ケース A/B 規則］）を評価して得られた `(compKind, d_back, d_min_back, may_clear_back, must_clear_back, reg_back)` とその間のピーク・`AsmZone0` を最内包囲ループの**バックエッジ到達状態集合**へ記録し、即座に **`fallthrough := false`** とする。
    - いずれかの文（または両枝とも `fallthrough == false` で終了した `if/else` 文）によって `fallthrough == false` となった後、同一ブロック内の後続の到達不能文は構文・型・確定リターン規則（3.7 節）の検査対象には留まるが、静的 `asm` スタック・`AsmZone0`・脱出パス累積からは除外される。
  - **短絡論理演算子（`A && B` および `A || B`；5.5.5 節の `DUP[]; [NOT[];] IF[]; POP[]; [B]; ELSE[]; EIF[];` 展開）**:
    入口抽象状態 $S_{\text{in}}$ から式 `A && B` または `A || B` を評価するとき、コンパイラは 5.5.5 節の物理バイトコード展開に完全対応する以下の 4 段階遷移を決定論的に適用する (MUST)：
    1. **左辺 `A` の評価**: $S_{\text{in}}$ から `[A]` を評価してピーク $\text{peak}_A$、$\text{AsmZone0}_A$、および結果 `1` 要素が積まれた評価後状態 $S_A$（各活性成分 $k$ の深度は $d_{\text{after\_A}, k} \ge 1$、最低生存深度は $d_{\text{min\_after\_A}, k} \ge 1$）を得る。
    2. **`DUP[]`（`||` は + `NOT[]`）および `IF[]` 判定**: $S_A$ の各活性成分において複製用 `DUP[]`（$\text{pops}=1, \text{pushes}=2$；`NOT[]` は $\text{pops}=1, \text{pushes}=1$ で追加消費 `0`）による一時ピーク **$\max_k(d_{\text{after\_A}, k}) + 1$**（256 超時は **`TH102`**）を検査・算入した上で、`IF[]` が複製要素をポップして $S_A$ の深度 $(d_{\text{after\_A}, k}, \ d_{\text{min\_after\_A}, k})$ のまま分岐へ入る。
    3. **短絡分岐（`ELSE`）と右辺評価分岐（`IF`）**:
       - **短絡枝（`ELSE`、`A && B` で `A == false` / `A || B` で `A == true`）**: 右辺 `[B]` は一切評価されず、状態 **$S_{\text{short}} = S_A$**（`reg_A`、リーク前の `Comp_nc` 成分および $d_{\text{after\_A}}$ をそのまま保持）で `EIF[]` へ到達する（したがって右辺 `B` が `MustFpgmClear(B) == true` であっても `A && B` / `A || B` 全体の `MustFpgmClear` は `false` に保たれ、同様に右辺 `B` のみが正リークするときも `d_min_rem` は $S_A$ 側の低い深度との最小値で捕捉される）。
       - **右辺評価枝（`IF`）**: まず `POP[]`（$\text{pops}=1, \text{pushes}=0$；複製時に残った `A` を破棄し各活性成分を深度 **$d_{\text{after\_A}, k} - 1$**, 最低生存深度 **$d_{\text{min\_after\_A}, k} - 1$**, 抽象スタック先頭 1 要素ポップ, `reg = reg_A` へ更新）を実行した上で、その状態から右辺 `[B]` を評価してピーク $\text{peak}_B$、$\text{AsmZone0}_B$、および評価後状態 $S_B$（`B` 内の `fpgm` 呼出によるリーク・`CLEAR[]`・`Comp_clr` 分岐・上記 `fpgm` 呼出時 `reg` 3 分岐更新規則による `reg_B` 更新をすべて反映）を得る。
    4. **`EIF[]` 合流**: 全体のピークは **$\max(\text{peak}_A, \ \max_k(d_{\text{after\_A}, k}) + 1, \ \text{peak}_B)$**（256 超時は **`TH102`**）、`AsmZone0` は **$\max(\text{AsmZone0}_A, \ \text{AsmZone0}_B)$** とする。抽象状態は各成分ごと（`prep`/`glyf` は単一成分、`fpgm` 内は `Comp_nc` 同士および `Comp_clr` 同士）に一方のみの成分はそのまま保持し、双方に存在する成分は $(\max d, \ \min d_{\text{min}})$（結果要素列は同長 `Unknown`）で合流する。さらに 7 状態レジスタ `reg = (ZP0, ZP1, ZP2, loop, RP0, RP1, RP2)` については、対応成分の $S_{\text{short}}$ の `reg_A` と $S_B$ の `reg_B` を**レジスタ要素ごとの点ごと一致合流（`reg_A[r] == reg_B[r] == Const(c)` の場合のみ `Const(c)` を維持し、それ以外は `Unknown`）**で統合する（これにより `B` が直接 `asm` を含む `fpgm` 関数へ到達しない純粋式の場合は `reg_B == reg_A` となって先行 `asm` の `SZP*`/`SLOOP`/`SRP*` 等が正しく継承され、逆に `B` が `asm` 到達 `fpgm` 関数を呼び出し `RestoreDefaultGS` 等を実行し得る場合は、両枝で値が異なるレジスタが確実に `Unknown` 化される）。
  - **`if (cond) B_T [else B_F]`**: 入口状態から条件式 `cond` を評価（各活性成分に対する呼び出し先 `fpgm` 遷移・リーク・`CLEAR[]` 算入、ピーク $\text{peak}_c$）して状態 $S_0$ を得たのち、$B_T$ および $B_F$（`else` 省略時は $S_0$ のままフォールスルーする空枝）の双方を $S_0$ から再帰走査する。全体のピークは $\max(\text{peak}_c, \text{peak}_T, \text{peak}_F)$、`AsmZone0` は双方の最大値とし、フォールスルー合流は以下の 3 通りで決定する：
    1. **両枝とも非フォールスルー**（例：双方 `return` / `break` / `continue` で終了）: 当該 `if/else` 文自体の結果も **`fallthrough := false`** とする（$d_{\text{join}}$ を定義せず、ブロック内後続文は到達不能として除外）。
    2. **片枝のみフォールスルー**（例：早期リターン `if (x == 1) { return 10; }` またはループ内 `if (c) { ... break; }` における暗黙 `else` 枝）: **フォールスルーしない枝（`return` / `break` / `continue` 枝）を合流状態から完全に除外**し、生き残った単一フォールスルー枝の出口状態（`fpgm` 内は `(Comp_nc, Comp_clr)` のまま）をそのまま `if` 文のフォールスルー後状態とする。
    3. **両枝ともフォールスルー**: 各成分ごと（`prep`/`glyf` は単一成分、`fpgm` 内は `Comp_nc` 同士および `Comp_clr` 同士）に、一方のみに存在する成分はそのまま保持し、双方に存在する成分はスタック深度 $d_{\text{join}} = \max(d_{\text{out}, T}, d_{\text{out}, F})$、最低生存深度 $d_{\text{min\_join}} = \min(d_{\text{min}, T}, d_{\text{min}, F})$（全要素 `Unknown`）、`reg` は全 7 レジスタを `Unknown` として合流する（**`prep`/`glyf` 単一成分での `may_clear` と `must_clear` の分離**: `if/else` 両枝合流時は `may_clear := may_clear_T || may_clear_F`、`must_clear := must_clear_T && must_clear_F` として個別に更新する。また注意：短絡 `&&`/`||` と異なり、制御構文 `if/else` および `asm IF/EIF` 合流時は両枝でレジスタを変更していなくても `reg` は全 `Unknown` となるため、`if` を跨ぐ後続 `asm` で Zone 0 や `SLOOP` を使用する場合は合流後に `SZP*`/`SLOOP` を再設定すること）。
  - **`while (cond) Body` および `for (init; [cond]; [update]) Body`**（5.5.2 節 1 項に従い `{ init; while (cond) { Body; update; } }` として統一処理、省略された `cond` は `true`）: `init`（`for` のみ）を評価してヘッダ状態を得た後、5.5.2 節 2 項のヘッダ展開に従って初回条件評価を実施する：**ケース A（`MayLeakAsm(cond) == false`）ではまず `offset_to_end` を事前プッシュ（ピーク $d_{\text{hdr}} + w_{\text{off\_end}}$）して `[cond]` を深度 $d_{\text{hdr}} + 1$ を基底として評価し、`JROF[]` 消費後の入口状態 $(d_0 = d_{\text{hdr}}, d_{\text{min\_0}}, \text{stack}_0, \text{reg}_0)$ およびヘッダピーク $\text{peak}_{c0} = \max(d_{\text{hdr}} + w_{\text{off\_end}}, \ \operatorname{peak}_{d_{\text{hdr}}+1}(\text{cond}))$ を得る；ケース B（`MayLeakAsm(cond) == true`）では `[cond]` を深度 $d_{\text{hdr}}$ から評価（結果出力深度 $d_{\text{cond\_out}} = d'_0 + 1$）した後に `offset_to_end` をプッシュして `SWAP[]; JROF[];` を行うため、ヘッダピーク $\text{peak}_{c0} = \max(\operatorname{peak}_{d_{\text{hdr}}}(\text{cond}), \ d_{\text{cond\_out}} + w_{\text{off\_end}})$ および `JROF[]` 消費後の入口状態 $(d_0 = d'_0, d_{\text{min\_0}}, \text{stack}_0, \text{reg}_0)$ を得る**（`fpgm` 内では活性な `Comp_nc` および `Comp_clr` それぞれについて入口状態 $S_{0, k}$［各成分入口深度 $d_{0, k}$］を得る）。**各反復パスの走査開始時、`prep`/`glyf` 単一成分では反復ローカルのクリア述語を `may_clear_iter := false, must_clear_iter := false` に初期化**して反復本体 `Body` を走査する（`CLEAR[]` または `MustFpgmClear` 通過時に双方を `true`、`HasFpgmClear` のみでは `may_clear_iter := true`、`if/else` 合流では `may_clear` に `||`・`must_clear` に `&&` を適用し、**内包ループの出口では 0 回反復バイパス経路が常に存在するため `must_clear` は決して昇格させず必ず `must_clear_entry` のまま維持する**）。`continue` によるバックエッジ遷移および `Body` 末尾到達（`fallthrough == true` 時）のバックエッジ列（`update`; `offset_to_start`［ピーク $d_{\text{upd}} + w_{\text{off\_start}}$］; `JMPR[]`; および上記ケース A/B ヘッダ展開［`offset_to_end` 込み］）の評価（4 項リセット時出口深度 $d_{\text{out}}$ が後続 `update; JMPR[]; cond` を経て到達した状態を含む）から得られる**第 $m$ パスのバックエッジ到達状態集合 $\mathcal{B}_m = \{(k_{\text{back}}, d_{\text{back}}, d_{\text{min\_back}}, \text{may\_clear}_{\text{back}}, \text{must\_clear}_{\text{back}}, \text{reg}_{\text{back}})\}$**（$k_{\text{back}} \in \{\text{nc}, \text{clr}\}$；`fpgm` 2 成分モードでは当該反復内で `Comp_clr` へ移行または `CLEAR[]`/`MustFpgmClear` により再初期化されたクリア後バックエッジのみ `must_clear_back = true`、`Comp_nc` バックエッジは常に `must_clear_back = false`）、ならびに `break` 脱出集合 $\mathcal{E}_{\text{break}}$、$\text{peak}_1$、$\text{AsmZone0}_1$ を収集する。
    1. **0 バックエッジループ（$\mathcal{B}_1 = \emptyset$、全経路が `break` または `return` で脱出し `update; cond` へ一切到達しない場合）**: 第 2 反復は物理的に到達不能であるため、無界成長判定（`TH102`）およびバックエッジ不動点反復は行わず、そのままループ出口合流（下記 5 項）へ進む。
    2. **全反復パス（$m \ge 1$）共通の無界スタック成長判定（`TH102`、`must_clear_back == false` 経路）**: 第 1 パス（$\mathcal{B}_1$）および下記 4 項のバケット別ワークリスト不動点反復を含む**いずれかのパス $m \ge 1$（入口状態 $(k_{\text{entry}}, d_{\text{entry}}, d_{\text{min\_entry}}, \text{reg}_{\text{entry}})$ からの反復）において、$\mathcal{B}_m$ に `must_clear_back == false`（当該反復のすべての実行経路で `CLEAR[]` が保証されてはいない経路；`fpgm` 2 成分モードではすべての `Comp_nc` バックエッジ、`prep`/`glyf` 単一成分では `may_clear_back == true` であっても `must_clear_back == false` の経路を含む）であって $d_{\text{back}} > d_{\text{entry}}$ となる経路（下記 4 項のリセット発生後に `must_clear_back == false` のまま $d_{\text{out}}$ が後続の `update; cond` を通じて $d_{\text{back}} > d_{\text{entry}}$ となった経路、および入れ子ループ `while (c1) { while (c2) { asm { CLEAR[]; } } asm { PUSHB[0] 1; } }` のように内側ループの 0 回通過により `may_clear_back == true` かつ `must_clear_back == false` となる経路を含む）が 1 つ以上存在する場合**（例: `while (i < 300) { asm { PUSHB[0] 1; } i += 1; }`、$d_{\text{leak}} > 0$ の非クリア `fpgm` 関数呼出を含むループ、または `asm { PUSHB[0] 3; SLOOP[]; } while (i < 200) { asm { PUSHB[2] 0, 0, 0; SHP[0]; } i += 1; }` のように第 1 パスでは `loop = Const(3)` により $d_{\text{back}} = d_0 = 0$ だが第 2 パスでは `loop = Const(1)` で開始して $d_{\text{back}} = 2 > d_0 = 0$ へ遷移する場合）、その到達可能状態から反復ごとにスタック深度が無界に増大して 256 を超過し得るため、コンパイラは静的ピーク $\infty$ として直ちに **`TH102: StackDepthExceeded`** を送出しなければならない (MUST)。**一方、当該反復のすべての経路で確実に `CLEAR[]`（または `MustFpgmClear` / `fpgm` のクリア遷移成分）を通過した経路（`must_clear_back == true`）では先行反復のスタックが必ず `0` へ消去されるため、$d_{\text{back}} > d_{\text{entry}}$ であっても即座の `TH102` とはせず（`256` 超そのものは通常ピーク検査で `TH102` となる）、その到達状態を絶対深度基底 $d_{\text{entry}}' := d_{\text{back}}$ として下記 4 項のワークリストへ投入し、後続反復で `must_clear_back == false` のまま $d_{\text{back}}' > d_{\text{entry}}'$ へ成長するパスが存在する場合にのみ無界成長 `TH102` として検知する (MUST)**。
    3. **縮小非クリアバックエッジおよび `d_min_rem` 漸減ワイドニング（`must_clear_back == false`）**: 当該反復で `must_clear_back == false` かつ $d_{\text{back}} < d_{\text{entry}}$ となる縮小バックエッジ枝は第 2 反復以降で反復ごとにスタックが縮小・アンダーフローに向かうため、その枝自体を次の同一基底ワークリスト反復には投入しないが、1 回以上反復して正常終了し得るため、下記 5 項のループ合流出口において当該成分の最低生存深度寄与を **`0`** として必ず反映しなければならない (MUST)。さらに、**深度保存の非クリアバックエッジ（`must_clear_back == false && d_back == d_entry`）であっても `d_min_back < d_min_entry` となる漸減（例：条件付き `POP[];` と補填分岐の組合せにより反復ごとに生存下限だけが `10 -> 9 -> ... -> 0` へ削れる経路）が生じた場合は、有限回で停止させつつ任意回反復によるアンダーフローを漏れなく捕捉するため、再投入状態およびループ出口合流 $\mathcal{B}_{\text{all}}$ への寄与の双方において直ちに `d_min_rem := 0` へワイドニングしなければならない (MUST)**（一方 `must_clear_back == true` の枝は定数深度リセットであるため $d_{\text{back}}$ の大小を問わずワークリストへ投入し、最低生存深度寄与は $d_{\text{min\_back}}$ として保持する）。
    4. **深度保存パス・`must_clear_back` 遷移パスを含むループのバケット別ワークリスト不動点反復（有限停止＋再帰深度連鎖完全保証）**: 旧仕様の総反復上限 `4` 回および非再投入フォールバック `(b)`（5 段超の深度遷移連鎖を見落とす欠陥）を廃止し、**バケット `(compKind, d_base)`（`0 <= d_base <= 256`；`d_base > 256` は即 `TH102`）単位のレジスタワイドニング**を適用する (MUST)。ワークリストの重複判定キーからは `d_min_back` を除外して **`(compKind, d_base, reg_back)`** とし、各バケット `(compKind, d_base)` について最大 **`2`** 個の相異なる具象 `reg_back` 状態（それぞれ最新の下限 `d_min_rem` を保持し、同一 `(compKind, d_base, reg_back)` へ厳密に小さい `d_min_back` で再到達した場合は `d_min_rem := 0` へ降格して吸収頂点へ合流）をそのままの `reg_back` で走査する。同一バケットに **3 個目の相異なる `reg_back`** が到達した時点（または具象 `2` 状態を使い切った状態でより小さい `d_min_back` が到達した時点）で、当該バケットを一度だけ吸収頂点状態 **`(compKind, d_base, d_min_rem = 0, reg = all Unknown)`** へ畳み込んで 1 回走査する（`reg` を全 `Unknown` へワイドニングするときは常に `d_min_rem := 0` へ同時収縮する）。各パス $m \ge 1$（入口基底 `(k_entry, d_entry, d_min_entry, reg_entry)`）において収集された $\mathcal{B}_m$ のうち、**(i) `must_clear_back == false && d_back == d_entry`**（上記 3 項に従い `d_min_back < d_min_entry` なら `d_min_next := 0`）、または **(ii) `must_clear_back == true`**（`d_back` の大小および `prep`/`glyf`/`fpgm` `Comp_clr` 既存有無を問わず、`d_base' := d_back`）となるすべての到達先は、**既訪問の総回数で打ち切ることなく、未訪問である限り新たなバケット `(compKind, d_base')` を含めて必ずすべてワークリストへ投入しなければならない (MUST)**（各パスで上記 2 項の `must_clear_back == false && d_back > d_entry => TH102` 検査およびピーク・`AsmZone0`・$\mathcal{E}_{\text{break}}$・$\mathcal{B}_{\text{all}}$ の累積更新を実施する）。各バケットの走査回数は最大 `3` 回（具象 `2` 回＋吸収頂点 `1` 回）で厳密に抑えられるため、任意のループは **`prep`/`glyf`（単一成分・257 バケット）で最大 `3 × 257 = 771` 走査、`fpgm`（2 成分・514 バケット）で最大 `3 × 514 = 1,542` 走査**で必ず決定論的に有限停止し、かつ `d_base = 0 -> 10 -> 20 -> ... -> 256` のような多段クリア深度連鎖を 1 段も取りこぼさない（Lean 4 定理 `loop_dMinRem_decay_widens_to_zero`, `nested_loop_may_vs_must_clear_sound`, `loop_worklist_per_bucket_terminates_and_chains` により証明済み）。
    5. **ループ合流出口**: 0 回実行経路（入口 $(d_{0, k}, d_{\text{min\_0}, k})$、および `prep`/`glyf` 単一成分では入口の `(may_clear_entry, must_clear_entry)`）、収集された全 `break` 脱出経路 $\mathcal{E}_{\text{break}}$、および**1 回以上反復して条件式 `cond == false`（`JROF[]`）により正常終了する全反復パス上のバックエッジ到達経路 $\mathcal{B}_{\text{all}} = \bigcup_{m \ge 1} \mathcal{B}_m$**（各バックエッジの出口深度は $d_{\text{back}}$、最低生存深度寄与は `must_clear_back == false` かつ $d_{\text{back}} < d_{\text{entry}}$［または深度保存かつ `d_min_back < d_min_entry` の漸減ワイドニング後］では **`0`**、それ以外では $d_{\text{min\_back}}$）の 3 者をすべて合流対象に含める (MUST)（`fpgm` 内は `Comp_nc` 同士および `Comp_clr` 同士を成分別に合流し、`prep`/`glyf` 単一成分では全経路を合流した上で **`may_clear_out`** は入口・`break`・$\mathcal{B}_{\text{all}}$ の論理和 `||` で保持・伝播する一方、**`must_clear_out` は 0 回実行経路が常に存在するため無条件に `must_clear_entry` のままとする**［ループ本体によって `must_clear` を `false` から `true` へ昇格させてはならない］）。合流後の各成分の出口深度は $\max d$、最低生存深度は $\min d_{\text{min}}$、スタック要素（同長）は全要素 `Unknown`、7 レジスタ組 `reg` は全要素 `Unknown` とし（1 回以上反復するループ内で `break` や `return` のみが存在する場合も 0 回経路を含み `fallthrough = true`）、これにより `while (i < n) { asm { CLEAR[]; } i += 1; }` における `HasFpgmClear(f) == true` 喪失、入れ子条件クリアでの偽安全判定、および縮小／漸減ループ直後のアンダーフロー見落としを完全に防止する。
  各 `asm` 命令列内の単一命令規則は以下の通りである：
  （※**全命令共通の `d_min_rem` 検査・更新規範規則**: 1 項・2 項に記載されたすべての `asm` 命令［`PUSH` 系、`DUP`/`POP`/`SWAP`/`CINDEX`/`MINDEX`/`ADD`/`SUB`、`SZP*`/`SRP*`/`SLOOP`、`SHP`/`SHPIX`/`IP`/`ALIGNRP`/`FLIPPT`、`DELTAP1..3`/`DELTAC1..3`、および OpenType 1.9.1 標準表のその他すべての固定スタック入出力命令］について、当該命令のポップ数を $\text{pops} \ge 0$、プッシュ数を $\text{pushes} \ge 0$ とするとき［`CINDEX`/`MINDEX` や可変長命令は下述の動的必要深度］、命令開始時に **`d_cur < pops` または `d_min_rem < pops` であれば直ちに下記 4 項のアンダーフローリセットへ送り**、満たす場合のみ **`CLEAR[]` を除く全命令で `d_cur := d_cur - pops + pushes` および `d_min_rem := d_min_rem - pops + pushes` の双方を決定論的に更新**しなければならない (MUST)。）
  1. **プッシュ命令**: `PUSHB[n]`（$0 \le n \le 7$）, `PUSHW[n]`（$0 \le n \le 7$）, `NPUSHB`, `NPUSHW` の即値オペランド列（計 `count >= 1` 個；`PUSHW`/`NPUSHW` は 16-bit 符号拡張後の 32-bit 整数）は順次 `Const(v)` として抽象スタックに積み、**`d_cur := d_cur + count` と同時に `d_min_rem := d_min_rem + count` を加算更新**する（同時に累積最大スタック深度を更新；したがって `CLEAR[]; PUSHB[0] 5; POP[];` や `CLEAR[]; PUSHB[1] 1, 2; PUSHB[0] 1; CINDEX[];` が偽のアンダーフローになることはない）。
  2. **状態レジスタ更新・スタッククリア・固定長／可変長ループ命令**:
     - `DUP`（$\text{pops}=1, \text{pushes}=2$；`d_cur < 1` または `d_min_rem < 1` 時はアンダーフローリセット、成功時は `d_cur`・`d_min_rem` ともに `+1`）、`POP`（$\text{pops}=1, \text{pushes}=0$；`d_cur < 1` または `d_min_rem < 1` 時アンダーフロー、成功時は `d_cur`・`d_min_rem` ともに `-1`）、`SWAP`（$\text{pops}=2, \text{pushes}=2$；`d_cur < 2` または `d_min_rem < 2` 時アンダーフロー、成功時は深度不変）、**`CLEAR[]`（`0x22`、トップレベルの `prep`/`glyf` 内 `asm` ではスタック上の全要素をポップし `d_cur := 0, d_min_rem := 0, stack := [], p_since_clear := 0, cleared_in_block := true` とする；ピーク深度は維持。一方 `fpgm` 関数内の `asm` における `CLEAR[]` は物理 VM 上で呼出元スタック領域をも全消去するため、呼び出し側の潜在破綻検知用に `HasFpgmClear(f) := true`・`HasAsmReset(f) := true` を記録し、同時に当該パスを `Comp_clr` へ移行させて `stack := []`, `d_cur := 0`, `d_min_rem := 0`, `p_since_clear := 0`, `cleared_in_block := true` へ再設定した上で `CLEAR[]` 以後の残余命令列の追跡を継続する）**、**`CINDEX`/`MINDEX`**（命令開始時深度 $d_{\text{before}}$・$d_{\text{min\_before}}$ において、まず `d_before < 1` または `d_min_before < 1` ならリセット、そうでなければ先頭のインデックス値 $k$ をポップして残余深度 $d_{\text{rem}} = d_{\text{before}} - 1$ とした上で、$k$ が `Const(k)` かつ **$1 \le k \le d_{\text{before}} - 1$（すなわち $1 \le k \le d_{\text{rem}}$）** かつ $d_{\text{min\_before}} \ge k + 1$ を満たす場合に限り、残余要素上の $k$ 番目要素を複製または先頭へ移動して `d_cur` / `d_min_rem` をそれぞれ $(d_{\text{before}}, \ d_{\text{min\_before}})$［`CINDEX`］または $(d_{\text{before}} - 1, \ d_{\text{min\_before}} - 1)$［`MINDEX`］に更新する；**$d_{\text{before}} == 0$、範囲外定数（$k \le 0$ または $k > d_{\text{before}} - 1$）、$d_{\text{min\_before}} < k + 1$、および $k$ が `Unknown` のいずれの場合も動的スタック破壊／不定順列とみなし、直ちに下記 4 項のリセット規則へ送る**）、`ADD`/`SUB`（$\text{pops}=2, \text{pushes}=1$；`d_cur < 2` または `d_min_rem < 2` 時アンダーフロー；成功時は共に `Const` なら 32-bit 畳み込み、それ以外は `Unknown` を 1 個プッシュし **`d_cur`・`d_min_rem` ともに `-1`**）。
     - `SZP0`/`SZP1`/`SZP2`/`SZPS`（$\text{pops}=1, \text{pushes}=0$；`d_cur < 1` または `d_min_rem < 1` 時アンダーフロー、成功時は `d_cur`・`d_min_rem` ともに `-1` し、オペランドが `Const(z)` なら該当 Zone 状態へ反映、それ以外は `Unknown` 化）。
     - **`SRP0`/`SRP1`/`SRP2` および命令による基準点レジスタ（`RP0`/`RP1`/`RP2`）追跡**: `SRP0[]`/`SRP1[]`/`SRP2[]`（$\text{pops}=1, \text{pushes}=0$）は `d_cur < 1` または `d_min_rem < 1` 時アンダーフローリセット、成功時は `d_cur`・`d_min_rem` ともに `-1` しトップ 1 値 `p` を対応する `RP0`/`RP1`/`RP2`（`Const(p)` または `Unknown`）へ代入するのみであり、**頂点アクセス・Zone 0 境界検査は行わない（`AsmZone0` へ算入しない）**。また OpenType 1.9.1 仕様に従い、`MDAP`/`MIAP` はポップした `p` に対し `RP0 := p; RP1 := p` を、`MDRP[f]`/`MIRP[f]`/`MSIRP[a]` はそれぞれ間接参照チェック（下記 3 項）後に `RP1 := RP0; RP2 := p`（および `MDRP`/`MIRP` でビット 4 `(f & 16) != 0` または `MSIRP[1]` 時は `RP0 := p`）を更新する。
     - **`SLOOP`（`loop` 状態レジスタ追跡）**: $\text{pops}=1, \text{pushes}=0$。`d_cur < 1` または `d_min_rem < 1` 時アンダーフロー、成功時は `d_cur`・`d_min_rem` ともに `-1` し、トップ 1 値が `Const(k)`（$k \ge 1$）なら `loop := Const(k)`、それ以外（`Unknown` または $k \le 0$）なら `loop := Unknown` とする。`loop` を消費する可変長命令（`SHP`, `SHPIX`, `IP`, `ALIGNRP`, `FLIPPT`）実行時は、`loop == Const(k)` であれば `SHPIX` は $\text{pops} = k + 1$（先頭の変位引数 `dx` 1 個＋$k$ 個の頂点引数）、その他 4 命令は $\text{pops} = k$（$k$ 個の頂点引数）に対し **`d_cur < pops` または `d_min_rem < pops` ならアンダーフローリセット**、成功時は **`d_cur -= pops` かつ `d_min_rem -= pops`** した上で TrueType 仕様通り直後に `loop := Const(1)` へ自動復帰する（`loop == Unknown` の場合は下記 4 項のリセット規則に従う）。
     - **`DELTAP1..3` / `DELTAC1..3`（可変長デルタ命令）**: まず回数 `c`（1 個）について `d_cur < 1` または `d_min_rem < 1` ならアンダーフローリセット、そうでなければ `c` をポップ（`d_cur -= 1, d_min_rem -= 1`）し、`Const(n)`（$n \ge 0$）であれば続く $2n$ 個のペア引数（`d_cur < 2n` または `d_min_rem < 2n` ならアンダーフローリセット、成功時は **`d_cur -= 2n` かつ `d_min_rem -= 2n`**；プッシュ順 `..., arg_i, pt_i`、すなわちスタックトップ側からのポップ順で **`DELTAP1..3` は `(pt_i, arg_i)`**、**`DELTAC1..3` は `(cvt_i, arg_i)`**）をポップする（`c` が `Unknown` または負数の場合は下記 4 項のリセット規則に従う）。
     - 上記以外の OpenType 1.9.1 標準表に固定スタック入出力数 $(\text{pops}, \text{pushes})$ が定義された単一命令（`MDAP`, `MIAP`, `MDRP`, `MIRP`, `MSIRP`, `MD`, `RS`, `WS`, `MUL`, `DIV`, `EQ`, `NEG`, `GC`, `SCFS`, `SHC`, `SHZ`, `ALIGNPTS`, `ISECT`, `UTP`, `FLIPRGON`, `FLIPRGOFF`, `ROLL`, `DEPTH`, `MPPEM`, `MPS`, `GPV`, `GFV` 等）は、まず **`d_cur < pops` または `d_min_rem < pops` ならアンダーフローリセット** とし、満たす場合は規定の $\text{pops}$ 個を取り除き結果個数 $\text{pushes}$ 分の `Unknown` を積んで **`d_cur := d_cur - pops + pushes` および `d_min_rem := d_min_rem - pops + pushes`** に更新する。
  3. **Zone 0 頂点数の算入（`AsmZone0`）**: 頂点番号をポップする命令（直接参照）および `RP0`/`RP1`/`RP2` を実行時参照する命令（間接参照）について、OpenType 1.9.1 / FreeType 標準仕様のオペランド別 Zone レジスタ対応に基づき、該当 Zone レジスタの抽象値が `Const(0)` かつ参照された頂点番号（ポップ値または追跡中の `RP0`/`RP1`/`RP2` 値）が非負定数 `Const(p)`（$p \ge 0$）である場合に限り、そのインデックス $p$ に対し $\max(p + 1, 1)$ を当該コンテキストの `AsmZone0` へ算入する：
     - **`ZP0` 直接参照（スタックポップ引数）**: `MDAP`, `MIAP`, `DELTAP1..3`（各ペアの `pt_i`）, `FLIPPT`, **`FLIPRGON`**, **`FLIPRGOFF`**, **`UTP`**, **`ALIGNPTS` の第 1 ポップ引数 `p2`**, `MD` の第 2 ポップ引数 `p2`（および `ISECT` の線分 $B$ 端点 $b_0, b_1$）
     - **`ZP1` 直接参照（スタックポップ引数）**: **`MDRP`**, **`MIRP`**, **`MSIRP`**, **`ALIGNRP`**, **`ALIGNPTS` の第 2 ポップ引数 `p1`**, `MD` の第 1 ポップ引数 `p1`, `SPVTL`/`SFVTL`/`SDPVTL` の第 2 ポップ引数 `p2`（および `ISECT` の線分 $A$ 端点 $a_0, a_1$）
     - **`ZP2` 直接参照（スタックポップ引数）**: **`SHP`**（`SHP[a]` のポップ移動点群；基準 `RP1`/`RP2` は下段の間接参照で算入）, **`SHPIX`**, **`IP`**（ポップ移動点群；基準 `RP1`/`RP2` は下段の間接参照で算入）, **`GC[0..1]`**, **`SCFS`**, `SPVTL`/`SFVTL`/`SDPVTL` の第 1 ポップ引数 `p1`（および `ISECT` の移動点 $p$）
     - **基準点レジスタ（`RP0`/`RP1`/`RP2`）の間接参照および `SHC` / `SHZ` 命令**（※`SRP0`/`SRP1`/`SRP2` 自体は代入のみで算入しない）：
       - `MDRP`, `MIRP`, `MSIRP`, `ALIGNRP` 実行時：現在の **`ZP0 == Const(0)`** かつ追跡中の **`RP0 == Const(p)`**（$p \ge 0$）であれば $\max(p + 1, 1)$ を算入。
       - **`SHP[1]`**, **`SHC[1]`**, **`SHZ[1]`**, **`IP`** 実行時：現在の **`ZP0 == Const(0)`** かつ追跡中の **`RP1 == Const(p)`**（$p \ge 0$）であれば $\max(p + 1, 1)$ を算入。
       - **`SHP[0]`**, **`SHC[0]`**, **`SHZ[0]`**, **`IP`** 実行時：現在の **`ZP1 == Const(0)`** かつ追跡中の **`RP2 == Const(p)`**（$p \ge 0$）であれば $\max(p + 1, 1)$ を算入。（なお `SHC[0..1]` / `SHZ[0..1]` がスタックからポップする輪郭番号／ゾーン番号自体は Zone 0 頂点インデックスとしては扱わない。）
  4. **非線形制御・不定長・構造化 `IF/ELSE/EIF`・`IDEF`/`DEBUG`/`GETVARIATION`/`BYTE` によるリセットと合流深度**:
      - **構造的に対応した `IF ... [ELSE ...] EIF` ブロック**: 入口深度 $d_{\text{in}} \ge 1$（`d_in < 1` または `d_min_in < 1` 時はアンダーフローリセット）で `IF` が条件 1 個をポップした直後の分岐入口深度を $d_0 = d_{\text{in}} - 1$（$d_{\text{min}, 0} = d_{\text{min\_in}} - 1$）とする。各分岐（`ELSE` 省略時は $F$ 枝を空列 $\text{peak}_F = d_0, \ d_{\text{out}, F} = d_0, \ d_{\text{min}, F} = d_{\text{min}, 0}$ とみなす）を、初期深度 $(d_0, d_{\text{min}, 0})$・スタック要素全 `Unknown`・**全 7 状態レジスタ `reg = (ZP0, ZP1, ZP2, loop, RP0, RP1, RP2)` は `IF` 突入直前の抽象値をそのまま継承**して走査する（各枝内での `SZP*`/`SLOOP`/`SRP*`/`MDAP` 等による更新は当該枝内の後続命令および間接 `RP` 算入に有効；また両枝合流時、`p_since_clear` はクリア済み枝にわたる最大累積ピーク $\max_b p_{\text{since\_clear}, b}$ として継承する）。各枝内のリセット遭遇有無に応じ、通常完了または下記単一枝リセット規則によりそれぞれ分岐出口深度 $d_{\text{out}, T}, d_{\text{out}, F} \ge 0$、最低生存深度 $d_{\text{min}, T}, d_{\text{min}, F} \ge 0$、分岐ピーク $\text{peak}_T, \text{peak}_F$、および `cleared_in_block`（当該 `asm` ブロック内部の当該分岐のすべての到達経路上で `CLEAR[]` 命令を通過したときのみ `true`、先行ブロック・`MustFpgmClear` 呼出は含まない）を求めた上で、全体のピーク深度を $\max(d_{\text{in}}, \text{peak}_T, \text{peak}_F)$、`AsmZone0` を両枝の最大値、合流後深度を $d_{\text{join}} = \max(d_{\text{out}, T}, d_{\text{out}, F}) \ge 0$、最低生存深度を $d_{\text{min\_join}} = \min(d_{\text{min}, T}, d_{\text{min}, F})$ とし、`EIF` 合流後の抽象スタック要素（長さ $d_{\text{join}}$）および全 7 状態レジスタ `reg` をすべて `Unknown` として後続命令の追跡を継続する（`prep`/`glyf` の単一成分では意図的に `cleared_in_block := cleared_in_block,T && cleared_in_block,F` として、片枝のみ `CLEAR[]` で他方が非クリアのまま合流した場合に非クリア側のベース深度が脱落しないようにする；したがって `prep`/`glyf` のループ内に「片枝のみで `CLEAR[]` を実行しつつ要素を積み残す分岐」［例：`if (c) { asm { CLEAR[]; PUSHB[0] 1; } }`］を記述した場合は、非クリア合流に準じて保守的に `must_clear_back == false` と評価され安全側の `TH102` として検出される。一方 `fpgm` 内で片枝が `Comp_clr`、他方が `Comp_nc` となった場合は上記通り `(Comp_nc, Comp_clr)` の 2 成分として合流点以降も個別保持し、それぞれの残余命令および脱出先へ厳密に振り分ける）。
      - **リセット契機・単一枝リセット vs ブロック全体リセットの確定範囲**: 次のいずれか — 非対応の `IF`/`ELSE`/`EIF`、分岐内（またはトップレベルでの）アンダーフロー（`d_cur < pops` または `d_min_rem < pops`）、`CINDEX`/`MINDEX` の範囲外定数・`Unknown` 深度・または `d_min_before < k + 1`、後方/不定ジャンプ（`JMPR`, `JROT`, `JROF`）、`CALL`, `LOOPCALL`, `FDEF`, `ENDF`, **`IDEF` (`0x89`)**, **`DEBUG` (`0x4F`)**, **`GETVARIATION` (`0x91`)**、`SLOOP`/`DELTAP`/`DELTAC` の回数 `Unknown`、または `BYTE` 生命令 — に遭遇した時点で（なお **`CLEAR[]` 自体は上記 2 項の通り `d_cur := 0, d_min_rem := 0`［`fpgm` 内では `HasFpgmClear(f) := true, HasAsmReset(f) := true` かつ `Comp_clr` 移行］へ再設定して残余命令列を追跡継続する**）、抽象スタックおよび全 7 レジスタ `reg` をすべて `Unknown`、`d_min_rem := 0` にリセットし、**そのスコープに応じた範囲**で静的追跡を打ち切る（7.2 節 1 項・5 項）。ここで下記 (a)/(b) に現れる **`P_asm`, `P_asm_post_reset`, `P_asm,b`, `P_asm_post_reset,b`** は、対象区間に含まれる**明示 `PUSH*`/`NPUSH*` 命令のプッシュ要素数総和に加え、すべての固定スタック入出力（非分岐）VM 命令の正の純増分 $\sum \max(0, \ \text{pushes} - \text{pops})$ — 特に `DUP[]`（`0x20`, `+1`）、`DEPTH[]`（`0x24`, `+1`）、`MPPEM[]`（`0x4B`, `+1`）、`MPS[]`（`0x4C`, `+1`）、および 0 ポップ・2 プッシュの **`GPV[]`（`0x0C`, `+2`）**・**`GFV[]`（`0x0D`, `+2`）** を含む — をすべて合算**したものと定義する (MUST)。さらに **`P_asm_post_reset` および `P_asm_post_reset,b` の集計区間は、リセットを発生させた命令自身を含む（inclusive）**位置から当該分岐枝／ブロック末尾までとする（例：`IF { CLEAR[]; PUSH 64; } ELSE { CLEAR[]; } EIF; DUP[];` で `d_min_rem = 0` 下の `DUP[]` がリセット契機となっても、`DUP[]` 自身の `+1` を含めて $64 + 1 = 65$ と正確に算出する；Lean 4 定理 `asm_reset_counts_nonpush_positive_gain_ops` により証明済み）：
        - **(a) 構造的に対応した `IF ... [ELSE ...] EIF` の単一分岐枝 $b \in \{T, F\}$ 内部で発生した場合**: 追跡打ち切りは**当該分岐枝 $b$ の残余命令列のみ**に限定し、兄弟枝の走査および `EIF` 以降の包囲ブロック走査は打ち切らずに継続する。このとき当該分岐枝 $b$ の枝出口深度 $d_{\text{out}, b}$ は枝内で既に全到達経路が `CLEAR[]` 通過済み（`cleared_in_block,b == true`）のときは **$p_{\text{since\_clear}, b} + P_{\text{asm\_post\_reset}, b}$**、非通過時は $\max(p_{\text{before}, b}, \ d_0 + P_{\text{asm}, b})$ とし、枝ピーク $\text{peak}_b$ は $\max(p_{\text{before}, b}, \ d_0 + P_{\text{asm}, b}, \ d_{\text{out}, b})$（$d_0 = d_{\text{in}} - 1$ は分岐入口深度、$p_{\text{before}, b}$ は枝 $b$ 内リセット直前までの確定ピーク、$p_{\text{since\_clear}, b}$ は枝 $b$ 内の直近通過 `CLEAR[]` 以降リセット直前までの最大到達深度［内部 `IF/ELSE` 合流時は各クリア済み枝の最大値］、$P_{\text{asm}, b}$ は枝 $b$ 内の全 `PUSH*`/`NPUSH*` および正の純増分命令 $\max(0, \text{pushes} - \text{pops})$ の総和、**$P_{\text{asm\_post\_reset}, b}$ は当該リセット契機命令自身（inclusive）から枝 $b$ 末尾までの `PUSH*`/`NPUSH*` および正の純増分命令の総和**）として算出し、$d_{\text{min}, b} := 0$ としてそのまま `EIF` で通常合流する（非クリア枝上で発生した場合は `fpgm` において `HasNonclearReset(f) := true`；これにより `IF { CLEAR[]; PUSH 253; } ELSE { CLEAR[]; } EIF; BYTE 0xFF; PUSH 4;` 型の分岐合流後リセットでも $253 + 4 = 257 > 256$、また `DUP[]`/`DEPTH[]`/`MPPEM[]`/`MPS[]` 連鎖による超過も漏れなく捕捉する）。
        - **(b) `asm` ブロックのトップレベル（または非対応 `IF`/`ELSE`/`EIF` 内）で発生した場合**: 当該 `asm` ブロックの入口時点で必ずブロック内クリアフラグ **`cleared_in_current_block := false`** を初期化（ブロック入口以前の先行 `MustFpgmClear` 関数呼出や先行別 `asm` ブロック由来の `fpgm` `Comp_clr` 成分であっても、**現在の `asm` ブロック内部**で新たに `CLEAR[]` が実行されない限りブロック入口上の既積載要素 $d_{\text{asm\_entry}}$ 個は物理的に消去されないため、`false` から開始）した上で、現在の `asm` ブロック内の全到達経路（`IF/EIF` 両枝を含む）で `CLEAR[]` 命令が実行された経路のみ `cleared_in_current_block := true`（かつ `CLEAR[]` 直後に `p_since_clear := 0` とし、以降 `IF/EIF` 合流時はクリア済み枝の最大深度を引き継ぐ）とする。4 項 (b) リセット発生時、当該 `asm` ブロックの残余命令列全体の静的追跡を打ち切り、後続処理（後続文・`EdgeRef.Shift*`・`RestoreDefaultGS`・`SCANCTRL`/`SCANTYPE`・`inject_bytecode_glitch` 等）へ引き継ぐ**ブロック出口深度 $d_{\text{out}}$（$d_{\text{cur}}$）を、`cleared_in_current_block == true` の経路（`prep`/`glyf`/`fpgm` を問わず当該現在の `asm` ブロック内部で全到達経路が `CLEAR[]` 命令を通過済みの成分）に限ってリセット時点までのクリア後最大深度とリセット契機命令以降の純増総和の和である $p_{\text{since\_clear}} + P_{\text{asm\_post\_reset}}$（ここで $P_{\text{asm\_post\_reset}}$ は当該リセット契機命令自身［inclusive］からブロック末尾までの `PUSH*`/`NPUSH*` および正の純増分命令 $\max(0, \text{pushes} - \text{pops})$ の総和；`IF { CLEAR[]; PUSH 253; } ELSE { CLEAR[]; } EIF; BYTE 0xFF; PUSH 4;` で $253 + 4 = 257 > 256$、`IF { CLEAR[]; PUSH 64; } ELSE { CLEAR[]; } EIF; DUP[];` で $64 + 1 = 65$ と正確に算出される）とし、一方 `cleared_in_current_block == false` の経路（非クリア経路、片枝のみ `CLEAR[]` 合流後、先行 `MustFpgmClear` 呼出直後の現在 `asm` ブロック内で `CLEAR[]` 未実行の成分、および現在ブロック以前から引き継がれ現在ブロック内で `CLEAR[]` 未実行の `fpgm` `Comp_clr` 成分を含む）では現在ブロック入口基点 $\max(p_{\text{before}}, \ d_{\text{asm\_entry}} + P_{\text{asm}})$** とし、各活性経路のブロック全体のピーク深度を $\max(p_{\text{before}}, \ d_{\text{asm\_entry}} + P_{\text{asm}}, \ d_{\text{out}})$（$d_{\text{asm\_entry}}$ は現在ブロック入口深度、$p_{\text{before}}$ はリセット遭遇までの確定ピーク、$P_{\text{asm}}$ はブロック内の全 `PUSH*`/`NPUSH*` および正の純増分命令 $\max(0, \text{pushes} - \text{pops})$ の総和、および $d_{\text{min\_rem}} := 0$；`fpgm` 内 `Comp_nc` 上なら `HasNonclearReset(f) := true`）として決定論的に定義する (MUST)（$d_{\text{out}} > 256$、または後続の `RestoreDefaultGS` $+1$ や `EdgeRef.Shift*` 等の加算後に 256 を超過する場合は **`TH102: StackDepthExceeded`** を送出する）。この決定的規則のもとで `Const` とならない動的・分岐依存の Zone 0 参照およびリセット以降の動的スタック成長・アンダーフローは「静的に解析可能」とはみなさず、7.2 節 1 項・9 項の未定義動作とする。

※$\text{maxStorage} > 65535$ となる場合はコンパイルエラー **`TH101: StorageOverflow`** を送出する。静的コールグラフ解析によりスタック深度が 256（安全上限）を超過すると判定された場合はコンパイルエラー **`TH102: StackDepthExceeded`** を送出する。静的コールグラフ上の帰納的呼出ネスト深度（共有コンパイラヘルパを含む）が **32**（`TT_MAX_CALL_STACK`）を超過した場合はコンパイルエラー **`TH112: CallStackOverflow`** を送出する (MUST)。また、OpenType における `glyf` 命令長フィールドおよび `maxp.maxSizeOfInstructions` の 16-bit（`uint16`）上限制約、ならびに仮想マシン・ラスタライザ間のポータビリティ確保（テーブル長が `uint32` で定義される `prep` / `fpgm` を含む統一安全上限）に基づき、個々のグリフ、`prep`、または `fpgm` のコンパイル済みバイトコード長が **65,535 バイト** を超過した場合はコンパイルエラー **`TH111: BytecodeOverflow`** を送出する (MUST)。さらに、**`maxp` テーブルのその他のすべての `uint16` フィールド（`numGlyphs`, `maxPoints`, `maxContours`, `maxCompositePoints`, `maxCompositeContours`, `maxComponentElements`, `maxComponentDepth`）のいずれかが `65,535` を超過した場合（例：30,000 頂点の単純グリフ 3 個を合成した `maxCompositePoints = 90000`）は、コンパイルエラー `TH063: BinaryFieldOverflow` を送出しなければならない (MUST)**。単純グリフが存在しない場合、$\text{maxPoints} = 0$ および $\text{maxContours} = 0$ を出力する。自動合成された `.notdef` グリフが存在する場合は $\text{SimpleGlyphs}$ に算入される（8頂点・2輪郭）。また、複合グリフが存在しない場合、複合グリフ関連フィールドはすべて `0` を出力する。なお、`maxZones` は OpenType 規格に基づき常に `1` または `2` を出力しなければならない (MUST)。`prep` および `fpgm` のバイトコード長は規格に基づき `maxSizeOfInstructions` の算定対象外である。

#### 5.2.1 CVT (Control Value Table) および `tokens` の格納・参照規則
- **`val` 定義と CVT 格納形式**: `tokens { val X = Expr; }` で定義された値は、フォント設計空間の整数（`funits`）として `cvt ` テーブルにバイナリ配置される。右辺式 `Expr` は**コンパイル時定数の `funits` 型式かつ OpenType `FWORD`（`int16`）範囲 $[-32768, 32767]$** に収まらなければならない (MUST)。3.4.3 節の定数優先順位に従い、動的変数の指定時は期待型判定に優先して **`TH044: ConstantExpressionRequired`**、定数式かつ型不一致時は **`TH104: TypeMismatch`**、範囲 $[-32768, 32767]$ 逸脱時は **`TH063: BinaryFieldOverflow`** を送出する（**`TH044` ＞ `TH104` ＞ `TH063`**）。CVT の登録総数が 65,535 を超過した場合はコンパイルエラー **`TH105: CvtOverflow`** を送出する。TrueType ラスタライザがロード時にこれを現在の PPEM に応じた 26.6 固定小数点（`px`）へと自動スケーリングする。
- **`const` 定義**: `tokens { const C = Expr; }` は CVT テーブルへ格納されず、即値としてインライン展開されるため、**スカラープリミティブ型（`int`, `bool`, `funits`, `px`, `frames`）のいずれかのコンパイル時定数式**（32 ビット符号付き範囲内）を宣言可能である。動的式時は **`TH044: ConstantExpressionRequired`** を送出する。
- **コンパイル時設計空間定数コンテキストでの評価規則および幾何要素禁止優先順位**（`tokens` ブロック内、`metrics` ブロックの `advance`/`lsb`/`rsb` 式、`kerning` ブロックの変位式、および `compose` 構文の配置オフセット式 `@(x, y)`）:
  - これらのトップレベル宣言（`tokens`, `metrics`, `kerning`）内部にはグリフ輪郭（Zone 1）が存在しないため、直接輪郭を要求する幾何セレクタ（`VerticalPair`, `HorizontalBar`, `Contour[...]`, `Baseline`, `CapHeight`）および `raw_pt(...)` の記述は禁止され、`TH007`・`TH044`・`TH104` に優先して **`TH022: GeometricOpInPrepDisallowed`** を送出する (MUST)（`compose @(x, y)` 内での同様の記述は 5.5.6 節 4 項通り **`TH032`** とし、動的式は **`TH041`** とする）。
  - `Tokens.val_ident`: 宣言された設計空間定数値（コンパイル時定数の **`funits` 型**）として評価される。
  - `Tokens.const_ident`: 宣言された型およびコンパイル時定数値のまま評価される（`metrics`/`kerning`/`compose` で `funits` 以外の型となった場合は `TH104`）。
  - **参照順序制約**: `tokens` ブロック内部の式からは、同ブロック内で**既に先行して宣言・定義済みの `Tokens.ident` のみ**を参照できる（未定義・後方・自己循環参照時は **`TH005: UndefinedToken`**）。一方、`metrics`, `kerning`, および `compose` オフセット式からは `tokens` ブロックで定義されたすべてのトークンを参照可能である（未定義時は **`TH005: UndefinedToken`**）。
- **実行時計算・幾何制御コンテキストでの評価規則**（`prep`, `fpgm`, `compute`, `when`, `unsafe`, `stab`, および `glyph` 直下の `VariableDecl`/`AssignStmt`/`ExprStmt` 式；ただし上記 `compose` オフセット式を除く）:
  - `Tokens.val_ident`: 通常の式（または型注釈のない `val t = Tokens.val_ident;`）中では実行時スケーリングされた **`px` 型** として評価され、CVT 読み出し命令 **`RCVT[]`** へと脱糖される。一方、3.2.1 節の規則に従い幾何ルール `ConstrainTo` の実引数として渡された場合、または明示的に `TokenRef` 型注釈を伴う `val t: TokenRef = Tokens.val_ident;`（およびその `TokenRef` 型伝播エイリアス）として解決された場合は **`TokenRef`** となり、CVT インデックス即値として `MIRP` 命令へバインドされる。宣言されていないトークンを参照した場合はコンパイルエラー **`TH005: UndefinedToken`** を送出する。
  - `Tokens.const_ident`: 式中では宣言された型・定数値のまま評価され、即値 `PUSH` としてインライン展開される。`ConstrainTo` の引数（または `TokenRef` 束縛）として渡すことは禁止され、違反時はコンパイルエラー **`TH036: ConstTokenInCvtContext`** を送出する。

#### 5.2.2 メトリクスと `hmtx` テーブルの物理配置および自動合成
- OpenType の `hmtx` テーブルは物理的に `advanceWidth`（`uint16`）と `lsb`（`int16`）のみを格納する。
- **明示宣言時の検証**:
  - `metrics("GlyphName")` に指定されたグリフ名がフォント定義内（5.2.5 節により自動合成される `".notdef"` を含む）に存在しない場合、コンパイラはコンパイルエラー **`TH042: MetricsGlyphNotFound`** を送出する。同一グリフ名への `metrics` ブロックの重複宣言、および単一 `metrics` ブロック内の同一プロパティ重複は **`TH050: DuplicateDeclaration`** を送出する（なお自動合成される `".notdef"` に対して `metrics(".notdef")` が指定された場合はデフォルト値を上書きして適用する）。
  - `advance`, `lsb`, `rsb` の各右辺式は**コンパイル時定数の `funits` 型式でなければならず (MUST)**、3.4.3 節の優先順位（**`TH044` ＞ `TH104` ＞ `TH063`**）に従い動的変数指定時は期待型判定に優先して **`TH044: ConstantExpressionRequired`**、定数式かつ型不一致時は **`TH104: TypeMismatch`** を送出する。
  - OpenType `hmtx` バイナリ格納幅に基づき、最終的（補完後を含む）な `advance` は **`[0, 65535]`**（`uint16`）、`lsb` は **`[-32768, 32767]`**（`int16`）に収まらなければならない (MUST)。また明示指定された `rsb`（空白・有輪郭を問わない）、および輪郭ありグリフから幾何学的に導出される RSB（$\text{rsb}_{\text{geom}} = \text{advanceWidth} - \text{lsb} - W$、`hhea.minRightSideBearing` 格納値）についても `[-32768, 32767]`（`int16`）の範囲を検証し、逸脱時はコンパイルエラー **`TH063: BinaryFieldOverflow`** を送出する（**輪郭を持たない空白グリフ［$W = 0$］で `rsb` が省略された場合**、`hhea.minRightSideBearing` の対象外であり `hmtx` にも RSB を格納しないため、補完された $\text{rsb}$ に対する `int16` `TH063` 検証は行わない：`advance ∈ [0, 65535]` および `lsb ∈ [-32768, 32767]` のみを検証する）。
  - 本節において「輪郭を有するグリフ」には、直接輪郭を持つ単純グリフに加えて、1 点以上の幾何点を含むコンポーネントを展開・オフセット合成した**複合グリフ**も含まれる（複合グリフの $x_{\min}, x_{\max}$ および輪郭水平幅 $W = x_{\max} - x_{\min}$ は、5.5.6 節の DAG 検証完了後に 5.2 節通りの $O(V + E)$ メモ化 DAG 動的計画法でコンポーネントを展開・配置合成した外接矩形から算出される。なお、すべての構成コンポーネントが空白である複合グリフおよび直接輪郭を持たない空白グリフは輪郭を持たない空白文字相当として $W = 0$ とする）。この定義のもとで、$\text{lsb} < 0$、$\text{rsb} < 0$、または $\text{advance} < \text{lsb} + W + \text{rsb}$ となる場合、描画領域の重なり・食い込みとして警告 **`TH201: MetricOverlap`** を送出する。**ただし、結合発音記号・母音記号・声調記号等のゼロ幅（非スペーシング）グリフとして `metrics("GlyphName") { advance = 0.funits; ... }`（`advance == 0`）が明示宣言され、かつ `rsb` が省略されているか幾何学的整合値 $\text{rsb} == \text{rsb}_{\text{geom}}$（すなわち $\text{rsb} = -\text{lsb} - W$）に一致している場合**は、隣接文字との意図的重ね合わせ設計であるため **`TH201: MetricOverlap` 警告を送出しない (MUST NOT)**（これに対し、整合しない `rsb != rsb_geom` が明示強制された場合は正負を問わず対称に `TH202` および通常の `TH201` 検査を適用し、`TH063` 16-bit 範囲検査も引き続き適用する；なお、輪郭を持つ結合記号で `metrics` ブロック自体を省略すると下記自動補完により非ゼロ送り幅が付与されるため、結合記号には必ず `advance = 0.funits;` を明示すること）。
  - 宣言された `rsb` と輪郭データ（空白グリフでは $W=0$）からの幾何学的計算値（$\text{rsb}_{\text{geom}} = \text{advanceWidth} - \text{lsb} - W$）に差分が存在する場合は警告 **`TH202: InconsistentRsb`** を送出する。
- **プロパティ省略時の整合的補完規則**:
  - **全体省略時**: 輪郭を有するグリフは外接矩形に基づき $\text{lsb} = x_{\min}$、$\text{advanceWidth} = \max(0, \ x_{\max} + \min(|x_{\min}|, \ 32767))$（下記部分省略時の $\text{lsb} + W = x_{\max}$ の場合と一致）を自動計算する（これにより $x_{\min} = -32768$・$x_{\max} \ge -32767$ の極値輪郭でも $\text{rsb}_{\text{geom}} = \text{advanceWidth} - x_{\max} \le 32767$ が保証され偽 `TH063` を防ぐ；$x_{\min} = x_{\max} = -32768$ の点群のみ物理的に `advanceWidth >= 0` で `rsb_geom <= 32767` を満たせないため `TH063` となる）。輪郭を持たない空白グリフ（$W = 0$）は $\text{lsb} = 0\text{.funits}$ とし、既定 `advanceWidth` はマッピング先 Unicode スカラー値に応じて **ゼロ幅書式・結合制御文字 `{U+200B, U+200C, U+200D, U+2060, U+FEFF}` は `0.funits`**、**語間空白 `{U+0020, U+00A0}` は `512.funits`（`unitsPerEm / 4`）**、**その他すべての無輪郭グリフは `2048.funits`** とする（意図した字幅を明示するため `metrics(...)` の宣言を推奨する）。
  - **部分省略時**: 以下の優先順で幾何学的に整合する値を補完する (MUST)：
    1. `lsb` が省略された場合：輪郭ありなら $\text{lsb} = x_{\min}$、輪郭なしなら $\text{lsb} = 0\text{.funits}$。
    2. `advance` が省略された場合：`rsb` が明示指定されている場合は明示指定を尊重し $\text{advanceWidth} = \text{lsb} + W + \text{rsb}$ として導出する。`rsb` も省略されている場合は、輪郭ありなら確定済み `lsb`（省略時は $x_{\min}$、明示時はその指定値）を用いて $\text{advanceWidth} = \min(65535, \ \max(0, \ \text{lsb} + W + \min(|\text{lsb}|, \ 32767)))$、輪郭なし（$W = 0$）なら上記全体省略時と同一の既定値（`{U+200B, U+200C, U+200D, U+2060, U+FEFF}` $\to$ `0.funits`、`{U+0020, U+00A0}` $\to$ `512.funits`、その他 $\to$ `2048.funits`）とする（`lsb` 明示時にも $\text{lsb} + W$ 基準で導出することにより、$x_{\min}$ 基準計算による負の `rsb_geom` や `lsb = -32768` 指定時の $\text{rsb}_{\text{geom}} = 32768$ 溢れ、および大 `lsb + W` 時の 65,535 超過偽 `TH063` を防ぐ；`lsb + W = -32768` の有輪郭極値のみ物理不可のため `TH063` となる）。
    3. `rsb` が省略された場合：$\text{rsb} = \text{advanceWidth} - \text{lsb} - W$ として補完する。

#### 5.2.3 `[Render(...)]` と `gasp` テーブル生成
`[Render(...)]` 属性で指定された `gasp` フラグ群（または属性省略時のデフォルト全有効設定 `0x000F`）は、OpenType の **`gasp` テーブル Version 1**（`GASP_SYMMETRIC_GRIDFIT` / `GASP_SYMMETRIC_SMOOTHING` 対応形式、`rangeMaxPPEM = 0xFFFF`）へとマッピングされる。指定された各 `bool` 値に応じて、すべての PPEM 帯域に対して該当するフラグビット（`GASP_GRIDFIT = 0x0001`, `GASP_DOGRAY = 0x0002`, `GASP_SYMMETRIC_GRIDFIT = 0x0004`, `GASP_SYMMETRIC_SMOOTHING = 0x0008`）がエンコードされる（なお 4.1.1 節の任意パラメータ `PreserveClearTypeV40` は `prep` 先頭の `INSTCTRL[4, 3]` 出力抑止のみを制御し、`gasp` ビットマスクには一切影響しない）。

#### 5.2.4 カーニングテーブルの合成と存在性検証 (`GPOS`)
`kerning { ... }` ブロックで宣言された各ペアは、決定論的パイプラインに基づき OpenType **`GPOS` テーブル**（単一デフォルトスクリプト `DFLT` / デフォルト言語システム、`kern` フィーチャ、`PairPosFormat1`、`ValueFormat1 = 0x0004`［`X_ADVANCE`, `int16`］、`ValueFormat2 = 0`；v7.0.0 対象外機能は 7.2 節 11 項参照）として出力される (MUST)（有効なペアが 0 個、または `kerning` ブロックが省略された場合は `GPOS` テーブル出力を省略する）。
`pair("A", "B") => Expr;` の右辺式 `Expr` は**コンパイル時定数の `funits` 型式かつ `int16` 範囲 $[-32768, 32767]$ でなければならず (MUST)**、3.4.3 節の優先順位（**`TH044` ＞ `TH104` ＞ `TH063`**）に従い動的指定時は期待型判定に優先して **`TH044: ConstantExpressionRequired`**、定数式かつ型不一致時は **`TH104: TypeMismatch`**、範囲超過時は **`TH063: BinaryFieldOverflow`** を送出する。同一ペア `pair("A", "B")` が重複宣言された場合は **`TH050: DuplicateDeclaration`** を送出する。また、指定されたいずれかのグリフ名がフォント定義内（自動合成される `".notdef"` を含む）に存在しない場合、コンパイルエラー **`TH033: KerningGlyphNotFound`** を送出してビルドを中止しなければならない (MUST)。
- **OpenType `Offset16` 上限遵守・`ExtensionPosFormat1` 分割および `TH063` 検査**:
  1. ペア群を 5.2.5 節 1 項で決定された $(\text{GID}_1, \text{GID}_2)$ の辞書式昇順にソートし、単一の `PairPosFormat1`（Lookup Type 2 Format 1）サブテーブルのバイト長（ヘッダ $10 + 2 \cdot \text{pairSetCount}$、Coverage Format 1 $4 + 2 \cdot \text{pairSetCount}$、および全 `PairSet` $\sum (2 + 4 \cdot \text{pairCount}_i)$ の総和）が `65,535` バイト以下に収まる場合（かつ `GPOS` ヘッダの `scriptListOffset`, `featureListOffset`, `lookupListOffset` 等の全 `Offset16` が `65,535` 以下の場合）は、標準の単一 `PairPos` Lookup Type 2 Format 1 として出力する。
  2. 単一 `PairPosFormat1` サブテーブルが `65,535` バイトを超過する場合（例：16,400 ペア超）は、ソート済みペア列 $(\text{GID}_1, \text{GID}_2)$ を各チャンクの内部バイト長（`coverageOffset` および全 `pairSetOffsets[]` を含む）が `65,535` バイト以下となる最大連続チャンク列 $S_0, S_1, \dots, S_{m-1}$ へと決定論的に貪欲分割し、各チャンクを独立した `LookupType = 9`（**`ExtensionPosFormat1`**, `extensionLookupType = 2`, 32-bit `Offset32` 相対オフセット）の個別 `Lookup` として `LookupList` 末尾の `PairPosFormat1` ペイロードを指す形式で出力する（ペアは互いに素であるため同一 $\text{GID}_1$ がチャンクを跨いでも各 `Lookup` が重複なく独立適用される）。
  3. 上記分割後においても、`GPOS` ヘッダ（`scriptListOffset`, `featureListOffset`, `lookupListOffset`）、`LookupList` の `lookupOffsets[]`、`Lookup` の `subtableOffsets[]`、`PairPosFormat1` の `coverageOffset` / `pairSetOffsets[]` 等のいずれかの **`Offset16` フィールドまたは `uint16` カウントが `65,535` を超過**した場合、あるいはテーブル全体長が `uint32`（`4,294,967,295` バイト）を超過した場合は、コンパイルエラー **`TH063: BinaryFieldOverflow`** を送出しなければならない (MUST)。

#### 5.2.5 文字コード割当・`.notdef` 幾何確定保証および `cmap` 生成
OpenType 仕様（ISO/IEC 14496-22）の厳格な適合性を保証するため、コンパイラは以下の規則に従ってグリフ配置および `cmap` テーブル（Format 4 および Format 12）を合成しなければならない (MUST)：

1. **Glyph ID 0 (`.notdef`) および Glyph ID $\ge 1$ の決定論的割り当て順序**:
   フォントの先頭グリフ（`GlyphID = 0`）は、**必ず未定義文字を表す `.notdef` グリフでなければならない (MUST)**。
   ソースコード内で `glyph(".notdef")` が明示的に宣言されていない場合、コンパイラは言語仕様の固定基準解像度 $\text{unitsPerEm} = 2048$ に基づき、以下の決定論的幾何仕様を持つ標準矩形アウトラインを `GlyphID = 0` として自動合成・出力する (MUST)：
   - `advanceWidth = 1024`, `lsb = 100`, `rsb = 100`（ただし `metrics(".notdef")` が明示された場合はその値に従う）。
   - 形状: TrueType `glyf` の非ゼロワインディング規則（Non-zero Winding Rule）に従い、2 本の閉じた輪郭（Contours）からなる枠線矩形。外枠輪郭は **時計回り（Clockwise）** で $(100, 0)$ から $(924, 1400)$、内枠輪郭（穴）は **反時計回り（Counter-clockwise）** で外枠から線幅 $64\text{.funits}$（約 1px@20ppem 相当）内側にオフセットした $(164, 64)$ から $(860, 1336)$ の輪郭点を自動生成する（ヒント命令長 `BytecodeLen = 0`）。
   `.notdef` は `cmap` にマッピングしてはならない (MUST NOT)。
   - **$\text{GlyphID} \ge 1$ の割当順序**: `.notdef` を除く全宣言グリフ（$\text{AllGlyphs} \setminus \{\text{.notdef}\}$）には、`GlyphID = 1, 2, ..., numGlyphs - 1` の連続した整数 ID が、**ソースコード上の `GlyphDecl` 宣言出現順序（Top-to-Bottom）に従って決定論的に割り当てられる (MUST)**（明示宣言された `glyph(".notdef")` は宣言位置にかかわらず常に `GlyphID = 0` へ配置し、残余グリフの相対出現順をそのまま $1$ 始まりで採番する；これにより `cmap`・`GPOS`・`stab` のシード $H(n)$ および摂動対象 $p_g, \delta_g$ が全コンパイラで完全に一致する。なお 32,752 字以上（単一連続区間での `idRangeOffset` 上限は終端センチネル `0xFFFF` 1 セグメント分 8 B を除き最大 `32,751` 字）の大規模 BMP / CJK フォントでは下記 4 項の `glyphIdArray` 膨張回避のため Unicode BMP 昇順での宣言を推奨する［7.2 節 11 項］）。
2. **グリフ名一意性およびコードポイント重複解決規則**:
   同一グリフ名による複数の `glyph` 宣言は **`TH050: DuplicateDeclaration`** を送出する。異なるグリフ名であっても、同一の Unicode コードポイントへ複数のグリフ宣言がマッピングを試みた場合、コンパイラは曖昧性を排除するため致命的エラー **`TH040: DuplicateUnicodeMapping`** を送出してビルドを中止しなければならない (MUST)。
3. **マッピング優先順位および `U+FFFF` センチネル予約規則**:
   - **Unicode 文字列名**: グリフ名が単一の UTF-8 文字である場合（例: `glyph("あ")`）、**OpenType `cmap` Format 4 終端センチネルとして予約された Unicode 非文字 `U+FFFF` を除き**、該当コードポイントへバインドする。なお、`U+FFFF` は ISO/IEC 14496-22 `cmap` Format 4 において最終セグメント（`startCode = 0xFFFF`, `endCode = 0xFFFF`, `idDelta = 1`, `idRangeOffset = 0` $\to$ `GID 0` `.notdef`）として構造的に予約されているため、`glyph("\u{FFFF}")` は 2.6.2 節および 5.2.7 節（`post` 名 `uniFFFF`）としては合法な開発用グリフ扱い（`cmap` 非登録）とし、Format 4 および Format 12 の双方へ `U+FFFF -> GID >= 1` を格納してはならない (MUST NOT)。
   - **AGL マッピング**: グリフ名が **Adobe Glyph List (AGL) 2.0**（`glyphlist.txt` v2.0、単一 Unicode スカラー値への標準写像；`.notdef` を除く）に合致する場合（例: `"A"` $\to$ `U+0041`、`"acute"` $\to$ `U+00B4`）、対応する Unicode へバインドする。
   - **開発用グリフ**: 上記に該当しない識別名（例: `"base_stem"`、および `glyph("\u{FFFF}")`）は `cmap` に登録せず、グリフインデックス参照専用として出力する。
4. **`cmap` Format 4 セグメント圧縮規則（`idRangeOffset` / `glyphIdArray`）・Format 12 全量収録規則および `TH063` オーバーフロー検査**:
   - OpenType 1.9.1 / ISO/IEC 14496-22 の Windows BMP / Full Unicode 互換性要件を遵守するため、コンパイラは **Format 4（Platform 3 Encoding 1）および Format 12（Platform 3 Encoding 10 等）の双方**を必ず出力しなければならない (MUST)（非標準の Format 4 省略フォールバックは行わない）。
   - **Format 12 全マッピング和集合収録規則（BMP 消失防止）**: FreeType・HarfBuzz を含む主要ラスタライザ／シェイパーは `(3, 1)` Format 4 より `(3, 10)` Format 12 を最優先採用するため、Format 12 が空（`numGroups = 0`）または SMP のみを収録していると BMP 全文字が `GID = 0`（`.notdef`）へ脱落する。したがって、出力する **Format 12 サブテーブルには、BMP（`U+0000..U+FFFE`、`U+FFFF` 除外）および非 BMP / SMP（`U+10000..U+10FFFF`）のすべての有効マッピングの和集合 $C_{\text{BMP}} \cup C_{\text{SMP}}$ を必ず完全収録**し、コードポイント昇順ソートの上でコードポイントと `GlyphID` の双方が連続する極大区間ごとに `SequentialMapGroup` レコードへ決定論的に結合しなければならない (MUST)（`cmap` 全体が完全に空の場合に限り `numGroups = 0` となるが、実運用上少なくとも 1 文字の有効マッピングを持つことが推奨され、完全空 `cmap` は OTS 等の厳格なバリデータで拒否・警告され得る）。
   - **Format 4 セグメント決定規則**: 本節 1 項で決定された `GlyphID` に基づき、マッピング対象となる全 BMP コードポイント（$c \in [\text{U+0000}, \text{U+FFFE}]$）を昇順にソートし、まずコードポイントが連続する極大区間 $[c_{\text{start}}, c_{\text{end}}]$（隣接要素間で $c_{j+1} == c_j + 1$、要素数 $m = c_{\text{end}} - c_{\text{start}} + 1$）へ分割する。各連続区間に対し決定論的に以下のいずれかを割り当て、最後に必ず終端センチネルセグメント（`startCode = 0xFFFF`, `endCode = 0xFFFF`, `idDelta = 1`, `idRangeOffset = 0` $\to$ `GID 0`）を付加する (MUST)：
     - 区間内の全コードポイントで $(\text{GID}(c) - c) \bmod 65536$ が単一定数である場合：`idDelta = (GID_start - startCode) mod 65536`, `idRangeOffset = 0` の単一デルタセグメント（`8` バイト、`glyphIdArray` 追加 `0`）としてエンコードする。
     - 区間内で $(\text{GID}(c) - c) \bmod 65536$ が一定でない場合（連続コードポイントに非連続 GID が割り当てられた場合）：`idDelta = 0` とし、`glyphIdArray` 内の該当 $m$ 個の連続 `uint16` GID エントリ先頭を指す非ゼロの `idRangeOffset` セグメント（セグメント表 `8` バイト + `glyphIdArray` $2m$ バイト）としてエンコードする。
    - これにより Format 4 サブテーブル長は $\text{length}_{\text{fmt4}} = 16 + 8 \cdot \text{segCount} + 2 \cdot \text{glyphIdArrayLen}$ バイトとなる。この `idRangeOffset != 0` 圧縮適用後においても、Format 4 の `uint16 length` または `uint16 segCountX2` が `65,535` を超過する場合（例：単一連続区間でも終端センチネル `0xFFFF` を含め最小 $\text{segCount} = 2$［$16 + 8 \times 2 = 32$ バイト］が必要なため、`idRangeOffset != 0` 時の最大収録数は $\lfloor (65535 - 32) / 2 \rfloor = \mathbf{32,751}$ 文字であり、**`32,752` 文字**で $32 + 2 \times 32752 = 65,536 > 65,535$ 超過となる；また隣接符号が一切連続しない完全疎配置 BMP フォントでは $16 + 8 \cdot (8188 + 1) = 65,528 \le 65,535$ バイトすなわち `8,188` 文字が理論上限であり、`8,189` 文字以上で必ず超過する；あるいは Format 12 長・`cmap` ヘッダ項目が型上限を超過した場合）は、OpenType 1.9.1 適合を破棄せずコンパイルエラー **`TH063: BinaryFieldOverflow`** を送出しなければならない (MUST)（Lean 4 定理 `rc61_cmap_format12_union_and_fmt4_32751` 参照）。

#### 5.2.6 ヘッダ・垂直メトリクス・必須テーブルの自動導出 (`head` / `hhea` / `loca` / `OS/2` / `name`)
コンパイラは全グリフ（自動生成された `.notdef` およびコンポーネント展開後の複合グリフを含む）の設計空間アウトラインおよびメトリクスを走査し、以下の必須 OpenType テーブルを検証・決定論的に導出・出力しなければならない (MUST)：
- **`glyf` / `head` バウンディングボックス 16-bit 検査および必須設定**: すべての単純グリフおよび 5.5.6 節によりコンポーネント再帰展開・オフセット合成されたすべての複合グリフのバウンディングボックス（`xMin`, `yMin`, `xMax`, `yMax`）、ならびに **`head` テーブル** の全体極小・極大座標（`xMin`, `yMin`, `xMax`, `yMax`；全グリフが空白である場合はすべて `0`）は、OpenType 16-bit 符号付き整数（`FWORD` / `int16`, $[-32768, 32767]$）に収まらなければならない (MUST)。`head` は **`unitsPerEm = 2048`**（実フォントで一般的な 1000 UPEM 等の設計データを TrueSharp へ移植する際は、座標・CVT・メトリクス・`compose` オフセットを 2.048 倍スケーリング・丸め処理して取り込むこと）、**`flags`** は全グリフ（空白は $x_{\min} = 0$ 扱い）について $\text{lsb}_g == x_{\min, g}$ が成り立つ場合は `0x0007`（Bit 0: baseline at y=0, Bit 1: lsb at x=0, Bit 2: instructions depend on point size）、**$\text{lsb}_g \ne x_{\min, g}$ となるグリフが 1 つでも存在する場合は Bit 1 を落とした `0x0005`**（注：Bit 2 `0x0004` はヒント命令の有無にかかわらずコンパイラ間で完全一致させる固定マスクとして保持し、完全無ヒントフォント［`prep` および全グリフの `BytecodeLen == 0`］でも OpenType / FreeType / HarfBuzz 上で無害に無視される）、**`macStyle = 0x0000`**（標準ウェイト・非斜体デフォルト）、**`fontRevision = 0x00070000`**（Fixed `7.000`、`nameID = 5` の `"Version 7.000"` と完全一致）、**`lowestRecPPEM = 8`**（`uint16`）、**`created = 0` / `modified = 0`**（`LONGDATETIME`、`1904-01-01T00:00:00Z` 固定により再現可能ビルドを保証）、**`fontDirectionHint = 2`**（OpenType 1.9.1 非推奨・固定値 `2` 必須）、`indexToLocFormat` は全オフセットが偶数かつ $(\text{glyfByteLen} / 2) \le 65535$ なら `0`（short 形式）・それ以外は `1`（long 形式）として出力し、対応する **`loca` テーブル** を整合生成する。座標が `int16` を超過した場合はコンパイルエラー **`TH063: BinaryFieldOverflow`** を送出する。
- **`hhea` テーブル**: `ascender = max(0, head.yMax)`, `descender = min(0, head.yMin)`, `lineGap = 0`（`int16`）、`advanceWidthMax = max_{g ∈ AllGlyphs}(advanceWidth_g)`（`uint16`）、輪郭ありグリフ群（空白除く；該当なし時は各 `0`）の最小 `lsb` (`minLeftSideBearing`, `int16`)・最小幾何学的 RSB $\text{rsb}_{\text{geom}}(g) = \text{advanceWidth}_g - \text{lsb}_g - (x_{\max,g} - x_{\min,g})$ (`minRightSideBearing`, `int16`)・最大 `lsb + (xMax - xMin)` (`xMaxExtent`, `int16`)、`caretSlopeRise = 1`, `caretSlopeRun = 0`, `caretOffset = 0`, `metricDataFormat = 0`（標準直立デフォルト）、および `numberOfHMetrics = numGlyphs`（`uint16`）を導出し、いずれかの 16-bit 項目が型範囲を逸脱する場合は **`TH063: BinaryFieldOverflow`** を送出する。
- **`OS/2` テーブル（Version 4）**: OpenType 1.9.1 規格に基づき、`version = 4` および以下の全必須フィールドを決定論的に導出して出力し、いずれかの 16-bit フィールドが型範囲（`uint16`: $[0, 65535]$、`int16`: $[-32768, 32767]$）を逸脱する場合は **`TH063: BinaryFieldOverflow`** を送出する：
  - `xAvgCharWidth`: $\text{advanceWidth}_g > 0$ である全グリフの算術平均を対称四捨五入 $\operatorname{roundHalfAway}\left(\sum \text{advanceWidth}_g / N_{>0}\right)$ で算出（該当なし時は `0`、`int16` 範囲検査）
  - `usWeightClass = 400`（Regular 標準値）, `usWidthClass = 5`（Medium/Normal；`0` 無効のため 1〜9 規定値）, `fsType = 0`（Installable Embedding）
  - 添字・取消線既定値（`unitsPerEm = 2048` 基準標準比）: `ySubscriptXSize = 1331`, `ySubscriptYSize = 1434`, `ySubscriptXOffset = 0`, `ySubscriptYOffset = 287`, `ySuperscriptXSize = 1331`, `ySuperscriptYSize = 1434`, `ySuperscriptXOffset = 0`, `ySuperscriptYOffset = 983`, `yStrikeoutSize = 102`, `yStrikeoutPosition = 530`, `sFamilyClass = 0`, `panose = [0; 10]`, `achVendID = "TRSH"`
  - `ulUnicodeRange1..4`: `cmap` に登録された全 Unicode コードポイント集合から OpenType 1.9.1 の静的 `OS/2` Unicode Range ビット割当表に従って決定論的に算出した 128-bit ビットマスク（全非登録時は `0`）。特に **Bit 57（`Non-Plane 0`、`ulUnicodeRange2` Bit 25 = `0x02000000`）は $C_{\text{SMP}} \ne \emptyset$（`U+10000` 以上のコードポイントが 1 文字以上登録されている場合）に限り `1`** とする（Unicode 5.2 以降に追加され OpenType 1.9.1 表に専用ビットが存在しないブロックは、SMP 所属時に Bit 57 を立てるほか他のビットを変更しない）。
  - `fsSelection = 0x0040`（Bit 6 `REGULAR`；Bit 7 `USE_TYPO_METRICS` は下記 `sTypo*` が `usWin*` と一致する設計上デフォルト `0`）、`usFirstCharIndex` / `usLastCharIndex`（`cmap` 内の BMP コードポイント集合 $C_{\text{BMP}} = \{c \in \text{cmap} \mid 0\text{x0000} \le c \le 0\text{xFFFE}\}$ および非 BMP 集合 $C_{\text{SMP}} = \{c \in \text{cmap} \mid c \ge 0\text{x10000}\}$ に基づき、OpenType 1.9.1 規格どおり **`usFirstCharIndex` = $\min(C_{\text{BMP}})$（$C_{\text{BMP}} \ne \emptyset$ 時）、`0xFFFF`（$C_{\text{BMP}} = \emptyset \land C_{\text{SMP}} \ne \emptyset$ 時）、`0`（$\text{cmap}$ 空時）**、ならびに **`usLastCharIndex` = `0xFFFF`（$C_{\text{SMP}} \ne \emptyset$ すなわち非 BMP 文字が 1 文字でも存在する場合、BMP の有無を問わず常に `0xFFFF`）、$\max(C_{\text{BMP}})$（$C_{\text{SMP}} = \emptyset \land C_{\text{BMP}} \ne \emptyset$ 時）、`0`（$\text{cmap}$ 空時）**）
  - `sTypoAscender = max(0, head.yMax)`, `sTypoDescender = min(0, head.yMin)`, `sTypoLineGap = 0`（`int16`）
  - `usWinAscent = max(0, head.yMax)`, `usWinDescent = max(0, -head.yMin)`（`uint16`）
  - `ulCodePageRange1` / `ulCodePageRange2`（`uint32`）: OpenType 1.9.1 `OS/2` Code Page Range 定義に基づき、`cmap` に登録された全 Unicode コードポイント集合から次の決定的述語 OR 結合によって一意に算出する（`cmap` 空時は双方 `0x00000000`）：
    - `ulCodePageRange1`: Bit 0 (`0x00000001`, Latin 1 CP1252: 空白 `U+0020`/`U+00A0` 単独による過剰判定を防ぐため図形文字 `U+0021..U+007E` または `U+00A1..U+00FF` を含む)、Bit 1 (`0x00000002`, Latin 2 CP1250: `U+0100..U+017F` を含む)、Bit 2 (`0x00000004`, Cyrillic CP1251: `U+0400..U+04FF` を含む)、Bit 3 (`0x00000008`, Greek CP1253: `U+0370..U+03FF` を含む)、Bit 4 (`0x00000010`, Turkish CP1254: `U+011E, U+011F, U+0130, U+0131, U+015E, U+015F` のいずれかを含む)、Bit 5 (`0x00000020`, Hebrew CP1255: `U+0590..U+05FF` を含む)、Bit 6 (`0x00000040`, Arabic CP1256: `U+0600..U+06FF` を含む)、Bit 7 (`0x00000080`, Baltic CP1257: `U+0100, U+0101, U+0112, U+0113, U+0122, U+0123, U+012A, U+012B, U+0136, U+0137, U+013B, U+013C, U+0145, U+0146, U+014C, U+014D, U+0156, U+0157, U+016A, U+016B, U+0172, U+0173` のいずれかを含む)、Bit 8 (`0x00000100`, Vietnamese CP1258: `U+01A0, U+01A1, U+01AF, U+01B0, U+1EA0..U+1EF9` のいずれかを含む)、Bit 16 (`0x00010000`, Thai CP874: `U+0E00..U+0E7F` を含む)、Bit 17 (`0x00020000`, JIS/Japan CP932: `U+3040..U+30FF` または `U+4E00..U+9FFF` を含む)、Bit 18 (`0x00040000`, Chinese Simplified CP936: `U+4E00..U+9FFF` または `U+3105..U+312F` を含む)、Bit 19 (`0x00080000`, Korean Wansung CP949: `U+AC00..U+D7AF` または `U+1100..U+11FF` を含む)、Bit 20 (`0x00100000`, Chinese Traditional CP950: `U+4E00..U+9FFF` または `U+3105..U+312F` を含む)、Bit 29 (`0x20000000`, Macintosh US Roman: 図形文字 `U+0021..U+007E` を含む)。その他すべての予約・OEM ビット（`9..15`, `21..28`, `30..31`）は常に `0`。（注：空白文字 `U+0020` / `U+00A0` のみを含む日本語・記号・絵文字専用フォントでは Bit 0・Bit 29 が誤設定されない。CJK 統合漢字 `U+4E00..U+9FFF` を収録するフォントで Bit 17・18・20 が共通設定されるのはクロスロケール互換を意図した設計であり、かな `U+3040..U+30FF` や漢字 `U+4E00..U+9FFF` を含まず CJK 記号・句読点 `U+3000..U+303F` や半角/全角形 `U+FF00..U+FFEF` のみを含むサブセットでは Bit 17 は設定されない。）
    - `ulCodePageRange2`: 本仕様は標準 Unicode マッピングのみを対象とするため常に **`0x00000000`**。
  - `sxHeight` / `sCapHeight`: `'x'` (`U+0078`) に輪郭ありグリフが存在する場合はその展開後バウンディングボックス `yMax`（`int16` 範囲検査、不在または空白時は `0`）、`'H'` (`U+0048`) に輪郭ありグリフが存在する場合はその展開後バウンディングボックス `yMax`（`int16` 範囲検査、不在または空白時は `0`）
  - `usDefaultChar = 0`, `usBreakChar = 0x0020`（`U+0020` 未登録時は `0`）, `usMaxContext = 2` if `GPOS` テーブル出力あり else `0`
- **`name` テーブル**: OpenType 1.9.1 `name` Format 0（`version = 0`, `count = 6`, `storageOffset = 78`）として、Platform ID `3`（Windows）、Encoding ID `1`（Unicode BMP）、Language ID `0x0409`（English US）の UTF-16BE エンコード済み必須 6 レコードを、OpenType 規格必須の `(platformID, encodingID, languageID, nameID)` 昇順ソートで決定論的に出力する：
  - `NameID = 1`（Font Family Name）: 既定値 `"TrueSharpFont"`（任意ファミリー名設定時はその文字列 `<Family>`）
  - `NameID = 2`（Font Subfamily Name）: `"Regular"`
  - `NameID = 3`（Unique Font Identifier）: `"TrueSharp:<Family>:7.0.0"`（既定値 `"TrueSharp:TrueSharpFont:7.0.0"`）
  - `NameID = 4`（Full Font Name）: `"<Family> Regular"`（既定値 `"TrueSharpFont Regular"`）
  - `NameID = 5`（Version String）: `"Version 7.000"`
  - `NameID = 6`（PostScript Name）: ASCII 印字可能集合 `[A-Za-z0-9._-]` のみ（空白・括弧・制御文字不可）、バイト長 `1..63` バイトの `"TrueSharpFont-Regular"`（任意ファミリー名時は非許容文字を `_` に正規化し 63 バイト以内に収めた `"<PSFamily>-Regular"`）。

#### 5.2.7 グリフ名埋め込み (`post` テーブル)
デバッグ容易性および PostScript 互換性を保証するため、コンパイラは全グリフ名を OpenType **`post` テーブル Format 2.0**（`version = 0x00020000`）形式でバイナリ出力しなければならない (MUST)。ヘッダ固定値は完全一致ビルドのため **`italicAngle = 0x00000000`**（Fixed `0.0`）、**`underlinePosition = -150`**（`FWORD`）、**`underlineThickness = 100`**（`FWORD`）、**`isFixedPitch`** = `AllGlyphs` の全グリフの `advanceWidth` が単一値で一致する場合のみ `1`・それ以外は `0`（`uint32`；※実務注記：`AllGlyphs` には明示・自動合成を問わず `".notdef"`［自動合成時の既定幅は `1024`］および `advanceWidth = 0` の結合記号・ゼロ幅制御文字も含まれるため、等幅フォントで `isFixedPitch = 1` を得る場合は `metrics(".notdef")` に本文と同一の等幅ピッチを明示設定し、かつ全収録グリフの送り幅を同一に揃えること；既成システム等幅フォントでは結合記号等に `0` 幅を含みつつ `isFixedPitch = 1` とする書体も実在するが、TrueSharp v7.0.0 は `AllGlyphs` 全一致の厳格判定を採用する；Lean 4 定理 `rc62_is_fixed_pitch_and_empty_composite_notes`）、および **`minMemType42 = maxMemType42 = minMemType1 = maxMemType1 = 0`**（`uint32`）とする (MUST)。
PostScript / OpenType 1.9.1 `post` Format 2.0 において許容される安全文字集合は ASCII **`[A-Za-z0-9._-]`**（標準的なスクリプト／バリアント区切りハイフン `-` を含む）、長さは **1 〜 63 バイト** である。コンパイラは以下の決定的正規化規則に従う (MUST)：
- `".notdef"` および許容文字集合 **`[A-Za-z0-9._-]`** のみで構成されたグリフ名（例：`koKai-lao`, `candraBindu-gujarati`, `semicolon-ar`）は、そのまま `post` 名として格納する。
- 許容文字集合 `[A-Za-z0-9._-]` 以外の文字（ASCII 制御文字 `U+0000`〜`U+001F`・`U+007F`、空白、記号 `+` 等、または非 ASCII 文字）を 1 文字でも含むグリフ名は、次の通り長さ膨張を抑えつつ決定論的に変換する：
  - 単一コードポイント $c$ の場合：BMP 内なら `uniXXXX`（大文字 4 桁 16 進数）、BMP 外なら `uXXXXX`（大文字 5〜6 桁 16 進数）。
  - 複数コードポイント列の場合：短名保持と完全な決定論性を両立するため、**文字列内の許容文字 `[A-Za-z0-9._-]` の極大連続区間はそのまま保持し、許容集合外の連続 1 文字ごとに `uniXXXX` / `uXXXXX` へ展開してアンダースコア `_` で区切り連結する**（連続非許容文字間も `_` 1 個で結合し、先頭・末尾の余分な `_` は付さない；例: `"U+0000"` $\to$ `U_uni002B_0000`［14 B］、`"あいう"` $\to$ `uni3042_uni3044_uni3046`［23 B］、`"a\nb"` $\to$ `a_uni000A_b`［11 B］、`"myGlyph+99"` $\to$ `myGlyph_uni002B_99`［18 B］）。
- ソースコード上の元グリフ名および上記正規化後の ASCII グリフ名の双方において、バイト長が空文字列（0 バイト）または **63 バイトを超過** した場合はコンパイルエラー **`TH043: InvalidGlyphNameLength`** を送出する（注：非 ASCII BMP 連続文字は `uniXXXX_` の 8 バイト／文字へ展開されるため 9 文字以上で 63 バイトを超過する；開発用グリフには短い ASCII 名を推奨する［7.2 節 11 項］）。また、正規化後の `post` グリフ名が他グリフの `post` 名と重複衝突した場合（例: `"あ"` と開発用名 `"uni3042"` の併存、または `"U+0000"` と `"U_uni002B_0000"` の併存）は **`TH050: DuplicateDeclaration`** を送出する。

### 5.3 決定論的コード生成パイプラインと直交軸スケジューリング
幾何形状の破綻、デルタ微調整の消滅、変位軸の混濁、および親頂点変位時の追従点置き去りを完全に防止するため、コンパイラは**単純グリフ（Simple Glyph）において、すべての独立した輪郭（Contour）に対し、$X$ 軸および $Y$ 軸の双方で少なくとも 1 点以上の拘束点（Touched 点）が存在することを静的に検証しなければならない (MUST)**。いずれかの軸で拘束点が 0 個の輪郭を検出した場合、コンパイラは致命的エラー **`TH002: UnresolvedDoF`** を送出してコンパイルを中断する。なお、複合グリフ（`compose`）、5.2.5 節に基づき自動合成されるデフォルトの `.notdef` グリフ、および **`unsafe(IgnoreDof)` 修飾子が付与されたグリフ** は本静的検証の対象外となる。

**DoF 拘束算定規則**:
ある幾何操作が輪郭 $C$ の $X$ 軸または $Y$ 軸の拘束として算入されるのは、**その操作が輪郭 $C$ に属する少なくとも 1 つの物理頂点（Zone 1）を当該軸において実際に拘束（Touch）する場合に限られる (MUST)**（したがって `Baseline` や `CapHeight` 等のセレクタが特定の輪郭にしか実頂点を持たない場合、実頂点を含まない他輪郭の拘束とはならず、またグリフ全体に該当実頂点が 1 つも存在しない場合は **`TH004: UndefinedSelector`** を送出する；同様に、物理頂点数範囲外すなわち `idx < 0` または `idx ≥ TotalGlyphPoints` の `raw_pt(idx)` は有効輪郭拘束に算入されない）。各操作の軸対応は以下の通りである：
- Phase 2 静的幾何制約：`VerticalStemPair.AlignToGrid()`（$X$ 軸：`.Outer` の `MDAP` および `.Inner` の `MDRP` により双方のエッジ頂点を Touch）、`HorizontalStemPair.AlignToGrid()`（$Y$ 軸：`.Outer` および `.Inner` 双方のエッジ頂点を Touch）、`VerticalStemPair.Width.ConstrainTo(...)`（$X$ 軸：`.Outer` への非丸め `MDAP[0]`＋`SHP[1]`［または併用 `.Outer.AlignToGrid()` の `MDAP[1]`＋`SHP[1]`］および `.Inner` への `MIRP`＋`SHP[0]` により **`.Outer` および `.Inner` 双方の所属輪郭の $X$ 軸 DoF に算入**；なお生の `SRP0[]` 単独では `.Outer` が Touch されず他輪郭点拘束後の `IUP[1]` で `.Outer` が引きずられステム崩壊するため Phase 2 で `.Outer` への `MDAP[0]`＋`SHP[1]` を自動出力する）、`HorizontalStemPair.Height.ConstrainTo(...)`（$Y$ 軸：同様に `.Outer` および `.Inner` 双方のエッジ頂点を Touch し双方の所属輪郭の $Y$ 軸 DoF に算入）、`EdgeRef.AlignToGrid()`（水平 $\to Y$ 軸、垂直 $\to X$ 軸）、`PointRef.AlignToGrid()`（`Top`/`Bottom` $\to Y$ 軸、`Left`/`Right` $\to X$ 軸、`raw_pt` $\to X, Y$ 両軸）。
- Phase 5 補間操作：`PointRef.InterpolateBetween(p1, p2)` が、既に有効拘束済みとなる基準点 `p1, p2`（連鎖を含む）に基づき実行される場合の該当軸。
- 無条件に実行される動的変位：グリフ直下、またはグリフ直下および `compute` ブロック直下から制御構文（`if`, `else`, `while`, `for`）・`when`・`fn`・`asm` のいずれも介さずに到達可能な任意段数ネストした非制御的 `unsafe` ブロック連鎖の直下（例：`compute { unsafe(RawPoints) { raw_pt(0).ShiftX(1.px); } }`）に記述された `.Shift` / `.ShiftX` / `.ShiftY` による該当軸への変位（`when (ppem)` 内の解像度条件付き変位や、`if`/`while`/`for` 内の条件付き変位およびその内部の `unsafe`、`unsafe { asm { ... } }` 内の命令は静的拘束保証とはならず算入されない）。

バイトコード生成は、以下の厳密な **7段階フェーズ順序** に従ってスケジュールされる (MUST)。**ただし、(i) 輪郭数 0 の空白単純グリフ（`ContourCount == 0`）については、内部に記述された `asm`/`compute` 等の 5.2 節静的解析を完了した上で、`glyf` バイナリ出力時に `[PreserveNativeOutlines]` の Phase 1/6 ボイラープレートおよびグリフ先頭プロローグの `prep` シャドウバックアップ復元列を含む一切の命令を出力せず `BytecodeLen_g = 0`（`loca[i] == loca[i + 1]`；OTS / FontVal の `numberOfContours == 0 && instructionLength > 0` 拒否回避。複合グリフには適用しない；なお複合グリフは全コンポーネント展開後の実総頂点数が `0` すなわち `FlattenedPointCount(g) == 0` となる場合、FreeType `2.12.1` 等は `WE_HAVE_INSTRUCTIONS` 付き命令列を実行せずスキップする実機挙動となるため注意すること）とし、また (ii) 有輪郭の単純グリフ（および自動合成 `.notdef`）であっても `[PreserveNativeOutlines]` 属性が付与されておらず、かつ Phase 2〜5 および Phase 7 のいずれの命令も生成しない完全無ヒント・非計算グリフ（例：`unsafe(IgnoreDof) glyph("A") {}`）については、Phase 1（`SVTCA[0]`）および Phase 6（`IUP[0]; IUP[1];`）のボイラープレート命令（3 バイト）を出力せず `BytecodeLen_g = 0` としなければならない (MUST)**。静的トポロジー操作（Phase 2 および Phase 5）ならびに `when (ppem)` ブロック（Phase 4 / Phase 5）は、グリフ直下（`GlyphMember`）またはグリフ直下から `compute`・制御構文を介さない非制御的 `unsafe` ブロック連鎖の直下に記述されたもののみが合法であり、`compute` 内・制御構文内（内部の `unsafe` を含む）への配置は **`TH056: StaticGeometricOpInComputeDisallowed`** により禁止される（ただし `prep`/`fpgm` 内は `TH022`、複合グリフ内は `TH032` を優先する）。

1. **Phase 1 (Setup)**:
   実効ヒント命令（Phase 2〜5・Phase 7 のいずれか、または `[PreserveNativeOutlines]`）を持つ有輪郭単純グリフ（`ContourCount > 0`）または複合グリフにおいて、射影・自由ベクトルの初期化（`SVTCA[0]`）を発行する。`[PreserveNativeOutlines]` 指定時は `SCANCTRL` / `SCANTYPE` を直後に発行する。
2. **Phase 2 (Grid Alignment & Stem Snap)**:
   主基準点をピクセルグリッドに吸着（`MDAP[1]`、`[PreserveNativeOutlines]` 時は `MDAP[0]`）し、CVT トークンに基づき副エッジを拘束（`MIRP` / `MDRP`；通常モードでは 5 ビットフラグ `0x1D` すなわち `set_rp0 (0x10) | minimum_distance (0x08) | round (0x04) | black (0x01)` の `MDRP[0x1D]` [`0xDD`] / `MIRP[0x1D]` [`0xFD`]、`[PreserveNativeOutlines]` 時は `minimum_distance (0x08)` および `round (0x04)` 双方を無効化した `MDRP[0x00]` [`0xC0`] / `MIRP[0x00]` [`0xE0`]）した直後に、**同一フェーズ内で即座に各エッジ上の残余構成点（非代表点）を対応する参照点レジスタの代表点基準で `SHP[1]`（`MDAP` による主／単独エッジ `.Outer`：`RP1` 参照）または `SHP[0]`（`MDRP`/`MIRP` による副エッジ `.Inner`：`RP2` 参照）追従させる**（OpenType 1.9.1 / TrueType VM 仕様において `SVTCA[0/1]`・`IUP[0/1]` の `[0/1]` が座標軸であるのに対し、`SHP[1]` [`0x33`] / `SHP[0]` [`0x32`] の `[1/0]` は**座標軸ではなく参照点レジスタ `RP1` [`ZP0`] / `RP2` [`ZP1`] の選択**であり、Phase 2a・2b のいずれにおいても `MDAP` 単独／`.Outer` エッジは必ず `SHP[1]`、`MDRP`/`MIRP` 副エッジ `.Inner` は必ず `SHP[0]` を発行しなければならない (MUST)；なお `StemPair.AlignToGrid()` では `MDAP[1] p_outer` 後に `SHP[1]` バッチを実行してから `MDRP p_inner; SHP[0]` バッチを実行するか、あるいは `MDAP[1] p_outer; MDRP p_inner;` で `RP1 = p_outer, RP2 = p_inner` を設定した後に `.Outer` 用 `SHP[1]` バッチと `.Inner` 用 `SHP[0]` バッチを実行し、`Width/Height.ConstrainTo` では `.Outer` に `.Outer.AlignToGrid()` が併用されていない限り非丸め `MDAP[0] p_outer`＋`.Outer` 用 `SHP[1]` バッチを発行した上で［併用時は `.Outer` の `MDAP[1]`＋`SHP[1]` のみへ統合し `TH203` なし］`.Inner` の `MIRP p_inner, cvt`＋`SHP[0]` バッチを実行する）。ここで**対象エッジの非代表点数が `0`（$b = 0$）の場合は `SLOOP[]` および `SHP[1/0]` を一切出力してはならず (MUST NOT)**、非代表点数が `1` 以上で `255` 頂点以上（最大 65,534 頂点）に及ぶ場合は単一の `SLOOP` へ全頂点を積むとスタック上限 256 を超過して実機 `Stack_Overflow` または `TH102` を起こすため、コンパイラは **1 バッチあたり最大 `254` 頂点単位のバッチ列（`PUSHB[0] b; SLOOP[]; <b 個の PushConst32(pt)>; SHP[1/0];`, $1 \le b \le 254$；`0 <= pt <= 65534` ゆえ $w_{\text{pt}} \in \{1, 2\}$ かつ $d_{\text{cur}} = 0$ 上での最大スタック消費は $(b - 1) + 2 \le 255 \le 256$）へ分割して出力しなければならない (MUST)**（`RP1`・`RP2`・`ZP0..2` は `SHP` バッチを跨いでも不変であり、`SHP` が終了ごとに `loop := 1` へ復帰するため意味論は完全に同一に保たれる）。
   - サブパス 2a: $Y$ 軸吸着・拘束・同エッジ追従（`SVTCA[0]`：`MDAP` 単独／`.Outer` エッジは `RP1` 参照の `SHP[1]`、`MDRP`/`MIRP` 副エッジ `.Inner` は `RP2` 参照の `SHP[0]`）。
   - サブパス 2b: $X$ 軸吸着・拘束・同エッジ追従（`SVTCA[1]`：`MDAP` 単独／`.Outer` エッジは `RP1` 参照の `SHP[1]`、`MDRP`/`MIRP` 副エッジ `.Inner` は `RP2` 参照の `SHP[0]`）。
   すべてのグリッド丸めおよびエッジ内追従命令はこの段階で完了するため、Phase 3 / Phase 4 の直接変位との間で `SHP` 二重加算は発生しない。
3. **Phase 3 (Dynamic Compute & Statements)**:
   グリフ本体直下に記述された動的要素 — すなわち、**変数宣言（`var`/`val` の初期化式評価）、代入文（`AssignStmt`）、動的幾何変位（`Shift`, `ShiftX`, `ShiftY`）、ユーザー定義関数呼出文、`compute { ... }` ブロック、非静的な `unsafe { ... }` ブロック内の計算・代入・制御文・`asm { ... }`、およびグリフ直下の `asm { ... }` ブロック** — を、**グリフ内のソースコード出現順序（Top-to-Bottom）のまま順次連続して直列実行**する。
   - **単一頂点 `PointRef` に対する `ShiftX(dx)` / `ShiftY(dx)`**: 任意の 32 ビット定数頂点インデックス `pt`（`raw_pt(-1)`, `raw_pt(65535)`, `raw_pt(70000)` 等を含み、5.5.3 節 6 項の正規合成列 `PushConst32(pt)` による決定的プッシュ幅 $w_{\text{pt}} = w(\text{pt}) \in \{1, 2, 3\}$）に対する単一頂点変位では、**`MayLeakAsm(dx) == false` 時**に軸設定（`SVTCA[0]`/`SVTCA[1]`）および（Phase 3 直接 `asm` あり時）`SZPS 1; SLOOP 1;` に続けて `PushConst32(pt); <dx>; SHPIX[];`（ピーク $d_{\text{cur}} + \max(w_{\text{pt}}, \ 1 + \operatorname{relPeak}(\text{dx}))$、完了後 $d_{\text{cur}}$ へ復帰）を出力し、**`MayLeakAsm(dx) == true` 時には先行プッシュした `pt` が `<dx>` のリーク残余 `[leak...]` や `fpgm` 内 `CLEAR[]` で破壊・誤ポップされることを防ぐため、必ず先に `<dx>` を評価（ピーク $\operatorname{peak}_{d_{\text{cur}}}(\text{dx})$、出力後深度 $d_{\text{after\_dx}} = d' + 1$）し、その直後に軸設定 `SVTCA`（および直接 `asm` あり時の `SZPS 1; SLOOP 1;`, 相対 `+1`）を挿入してから `PushConst32(pt); SWAP[]; SHPIX[];`（ピーク $d_{\text{after\_dx}} + w_{\text{pt}}$、完了後 `SHPIX[]` が $(pt, dx\_val)$ を消費し $[..., \text{leak}...]$ のみの $d'$ へ移行）として出力しなければならない (MUST)**（合計ピーク $\max(\operatorname{peak}_{d_{\text{cur}}}(\text{dx}), \ d_{\text{after\_dx}} + w_{\text{pt}}) > 256$ 時は **`TH102`**）。
   - **エッジ `EdgeRef` に対する `Shift`/`ShiftX`/`ShiftY`**: 現在スタック深度 $d_{\text{cur}}$（先行 `asm` からの未消費残余値等を含む）のもとでコンパイラ管理の一時スロット $s_{\text{tmp}} \in \text{locals}_g$（$1 \le s_{\text{tmp}} \le 65534$、スロット番号プッシュ幅 $w_s \in \{1, 2\}$）へ変位量式を単回評価・格納する（`MayLeakAsm(dx) == false` 時は `PUSH s_tmp; <dx>; WS[]`［`PUSH s_tmp` 完了後は深度 $d_{\text{cur}} + 1$ に戻るため格納ピークは **$d_{\text{cur}} + \max(w_s, \ 1 + \operatorname{relPeak}(\text{dx}))$**、格納後残余深度 $d_{\text{post\_store}} = d_{\text{cur}}$ へ復帰］とし、**`MayLeakAsm(dx) == true` 時は `dx` のリーク残余・`CLEAR[]` から `s_tmp` を保護するため 5.5.1 節通り先に `<dx>` を評価してから `PUSH s_tmp; SWAP[]; WS[]`**［格納ピーク $\max(\operatorname{peak}_{d_{\text{cur}}}(\text{dx}), \ d_{\text{after\_dx}} + w_s)$、格納後残余深度 $d_{\text{post\_store}} = d_{\text{after\_dx}} - 1$ へ移行］として出力する (MUST)）した上で、全構成頂点列を **1 バッチあたり最大 `254` 頂点**（`SLOOP` + バッチ内 $1 \le b \le 254$ 個の頂点インデックス［頂点数 0 時はバッチ出力なし；$0 \le \text{pt} \le 65534$ ゆえプッシュ幅 $w_{\text{pt}} \in \{1, 2\}$］ + `PUSH s_tmp; RS[]` + `SHPIX[]` によるバッチ相対消費 $\max((b-1)+w_{\text{pt}}, \ b+w_s) \le b + 2 \le 256$）へ分割して出力する (MUST)。これにより $d_{\text{cur}} = 0$（スタック残余のない通常コード）かつ $\operatorname{relPeak}(\text{dx}) \le 255$（$w_s = 2$ 時 $\max(2, 1 + 255) = 256$）では 65,535 頂点未満の全エッジで同時スタック深度が `256` 以下に保たれ、また先行 `asm` により残余スタック $d_{\text{cur}} > 0$ が存在する場合等は 5.2 節の `MaxExprStackDepth` 解析が格納ピーク（上記 `MayLeakAsm` 反映式）および $d_{\text{post\_store}} + \max((b-1)+w_{\text{pt}}, \ b+w_s)$ を追跡し、`256` を超過した時点で **`TH102: StackDepthExceeded`** を送出する。各幾何変位命令（`SHPIX[]` 等）の発行直前（`<dx>` 評価後）には、対象変位の作用軸に応じて適切な軸設定（$Y$ 軸変位なら `SVTCA[0]`、$X$ 軸変位なら `SVTCA[1]`）が設定される。また、**当該グリフの Phase 3 に 1 つ以上の直接 `asm { ... }` ブロックが含まれる場合、コンパイラは同一 Phase 3 途上のネイティブ幾何変位命令における `ZP0=ZP1=ZP2=1, loop=1` および後続 Phase 4〜7 における全 Graphics State デフォルト状態（`SVTCA[1]`, `round_state=RTG`, `auto_flip=true`, `ZP0=ZP1=ZP2=1`, `loop=1`, `delta_base=9`, `delta_shift=3`, `minimum_distance=64 [1.0 px]`, `cvt_cut_in=68 [17/16 px]`, `single_width_cut_in=0`, `single_width_value=0`, `rp0=rp1=rp2=0`, `scan_control=0`, `scan_type=0`）を物理的に保証するため、(i) Phase 3 内に現れる各 `PointRef.Shift*` / `EdgeRef.Shift*` 変位命令の直前（先行して直接 `asm` が存在し得る場合；`MayLeakAsm(dx) == true` 時は `<dx>` 評価後かつ `PushConst32(pt); SWAP[]; SHPIX[];` またはバッチ `SLOOP` の直前）に `PUSHB[0] 1; SZPS[]; PUSHB[0] 1; SLOOP[];`（6 バイト、相対一時追加スタック `+1`）、および (ii) Phase 3 完了直後（Phase 4 開始直前）に 5.5.4 節 2 項・5.5.3 節 8 項共通の完全 Graphics State 復元列 `RestoreDefaultGS`（`SVTCA[1]; RTG[]; FLIPON[]; PUSHB[0] 1; SZPS[]; PUSHB[0] 1; SLOOP[]; PUSHB[0] 9; SDB[]; PUSHB[0] 3; SDS[]; PUSHB[0] 64; SMD[]; PUSHB[0] 68; SCVTCI[]; PUSHB[0] 0; SSWCI[]; PUSHB[0] 0; SSW[]; PUSHB[0] 0; SRP0[]; PUSHB[0] 0; SRP1[]; PUSHB[0] 0; SRP2[]; PUSHB[0] 0; SCANCTRL[]; PUSHB[0] 0; SCANTYPE[];`、計 42 バイト、現在スタック深度 $d_{\text{cur}}$ に対し相対一時追加スタック `+1` のピーク $d_{\text{cur}} + 1$、$\text{BytecodeLen}_g$ / `TH111` および `MaxExprStackDepth` / `TH102` 算入）を自動挿入しなければならない (MUST)**。さらに、**`[PreserveNativeOutlines]` 属性が付与されたグリフ `g` が Phase 3 に直接 `asm` を含むか、またはコールグラフ到達可能な `fpgm` 関数群（$\text{Reachable}(g)$）に 1 つ以上の直接 `asm` を含む関数が存在する場合、Phase 3 完了時または呼出先関数出口の `RestoreDefaultGS` が `scan_control=0, scan_type=0` へリセットすることを防ぐため、コンパイラは Phase 3 完了直後（`RestoreDefaultGS` の直後かつ Phase 4〜7 開始直前）に `PUSHW[0] 0x07FF; SCANCTRL[]; PUSHB[0] 4; SCANTYPE[];`（計 7 バイト、現在スタック深度 $d_{\text{cur}}$ に対し相対一時追加スタック `+1` のピーク $d_{\text{cur}} + 1$、$\text{BytecodeLen}_g$ / `TH111` および `MaxExprStackDepth` / `TH102` 算入）を自動再発行しなければならない (MUST)**（なお、到達可能な `fpgm` 関数内の `asm` によるレジスタ変更については 5.5.3 節 8 項により当該関数入口・出口で同 42 バイト復元列が完結するため、非 `[PreserveNativeOutlines]` グリフの呼出側での重ねての復元は不要であり、かつ 5.5.4 節 2 項により `prep` 末尾でも同復元が行われるため全グリフは常に OpenType 標準 Graphics State で開始する）。
   ※**補間競合禁止**: Phase 3 に属する動的変位（`compute` ブロック内、またはグリフ直下・非制御的 `unsafe` 内の `PointRef`/`EdgeRef` に対する `Shift`/`ShiftX`/`ShiftY`）が、作用対象とする任意の物理頂点（`EdgeRef` の場合はそのエッジを構成する**すべての物理頂点**を含む）において Phase 5 の `InterpolateBetween` 被補間点（ターゲット頂点）と同一軸で競合する場合、Phase 5 の `IP[]` 実行により当該変位が上書き消滅する。コンパイラはこれを静的に検出し、コンパイルエラー **`TH062: InterpolationConflict`** を送出して防止しなければならない (MUST)。一方、Phase 2 静的拘束と `InterpolateBetween` の同一頂点・同一軸競合、または `InterpolateBetween` 同士の重複ターゲット指定に対しては、警告 **`TH203: OverConstrained`** を送出する。
4. **Phase 4 (Delta Multiplexing — 独立頂点デルタ)**:
   `when (ppem)` による解像度別サブピクセル微調整の注入（`DELTAP1..3` または昇格した `SHPIX`）。`EdgeRef` 指定時はエッジ上の全構成頂点へ適用する。
   コンパイラは 5.4 節の規則に基づき、各 `when (ppem)` ブロック単位で互いに素（Disjoint）な PPEM 領域へ解決した上で、軸直交サブパスへ出力する：
   - サブパス 4a: $Y$ 軸デルタ（`SVTCA[0]`）。
   - サブパス 4b: $X$ 軸デルタ（`SVTCA[1]`）。
   （※ただし、対象頂点が Phase 5 の `InterpolateBetween` による被補間点である場合、その頂点に対する `when (ppem)` 同一軸デルタは上書き消滅を防ぐため Phase 5 内のトポロジカル依存位置へと再スケジュールされる）。
5. **Phase 5 (Dependent Interpolation & Post-IP Delta)**:
   **依存補間および Post-IP デルタフェーズ**。Phase 2〜4 で位置が確定した親基準点間に中間点を補間配置（Zone 1 輪郭頂点の `Zone1.org` 原座標を保持したまま `ZP0=ZP1=ZP2=1` 下でトポロジカル順 `IP[]` を直接実行；仮想アンカー $\text{AnchorPoints}_g = 0$。拡張で Zone 0 アンカーを用いる場合は 3.2.2 節 3 項(a) 通り `MIAP[0]`＋CVT による `Zone0.org` 初期化必須）する。
   - サブパス 5a: $Y$ 軸補間（`SVTCA[0]` 下での `IP`）。
   - サブパス 5b: $X$ 軸補間（`SVTCA[1]` 下での `IP`）。
   各軸サブパス内において、`InterpolateBetween` は依存 DAG の**トポロジカル順序**で実行される（循環時は **`TH064: CircularInterpolation`**）。さらに、**被補間点自身に対する同一軸の `when (ppem)` デルタ変位が存在する場合は、当該点の `IP[]` 完了直後（かつその点を基準とする後続連鎖 `IP[]` より前）にソース記述順で依存実行される (MUST)**。これにより、親点の移動追従と子点自身のサブピクセル微調整の双方が上書きも二重加算もされず確実に保持される。
6. **Phase 6 (Terminal IUP)**:
   **未拘束点補間フェーズ**。実効ヒント命令（Phase 2〜5・Phase 7 のいずれか、または `[PreserveNativeOutlines]`）を持つ有輪郭の単純グリフ（`ContourCount > 0`）において、拘束を受けなかった全頂点を輪郭の幾何連続性に従って滑らかに自動補間する `IUP[0]`（$Y$ 軸）および `IUP[1]`（$X$ 軸）を発行する（直接輪郭を持たない複合グリフ `compose`、輪郭数 0 の空白単純グリフ、および無ヒント・非計算の単純グリフでは `IUP` を省略する）。
7. **Phase 7 (Unsafe Stab/Glitch)**:
   グリフに有効な `stab`（`unsafe(AllowCorruptor)`）が指定され、実効バイトコードが出力される場合（`ContourCount == 0` の空白単純グリフは 4.1 節・5.3 節 6 項通り `BytecodeLen_g = 0`）、末尾に破壊命令ストリームを注入する。本フェーズの頂点移動が `IUP` 完了後にラスタライザによって確実に適用されるため、コンパイラは 4.1 節・5.5.4 節 2 項の規定に基づき `prep` 先頭で `PUSHB[1] 4, 3; INSTCTRL[];`（ネイティブ TrueType 実行モード有効化）を発行しなければならない (MUST)（**4.1.1 節の `PreserveClearTypeV40 = true` 指定時、および実効命令出力グリフも `prep` 命令も存在しない場合を除く**；`PreserveClearTypeV40 = true` 指定時は `INSTCTRL[4, 3]` を出力せず FreeType `v40` の ClearType 後方互換モードにより `stab` を含む全軸移動がラスタライザ側で無視されるため 4.1 節・5.5.4 節 2 項と整合する。Lean 4 定理 `rc63_prep_instctrl_cross_section_consistent` 参照）。

#### 5.3.1 `[PreserveNativeOutlines]` のセマンティクス
グリフ宣言に `[PreserveNativeOutlines]` 属性が付与された場合、コンパイラは以下の決定的コード生成調整を実施しなければならない (MUST)：
1. **丸め吸着・最小距離スナップの双方抑止および `MIRP[0x00]` 挙動注記**: Phase 2 において、強制グリッド丸めおよび `minimum_distance`（標準 64 subpx = 1.0 px）へのスナップを行わずに頂点の Touch 状態およびオリジナル設計座標・相対位置を保持するため、`MDAP[1]`（`0x2F`, 丸めあり）の代わりに **`MDAP[0]`**（`0x2E`, 丸めなし Touch のみ）を出力し、**`MDRP` および `MIRP` 命令（`StemPair.AlignToGrid()` や `Width/Height.ConstrainTo()` 等で発行される距離制約命令）においては `round distance` ビット（Bit 2 = `0x04`）のみならず `minimum_distance` ビット（Bit 3 = `0x08`）も併せて必ずゼロ（オフ）とした 5 ビットフラグ `0x00`（`set_rp0=0, min_dist=0, round=0, gray=00` すなわち `MDRP[0x00]` = `0xC0` および `MIRP[0x00]` = `0xE0`）**を出力しなければならない (MUST)（注：`0x08` ビットを残すと 1.0 px 未満の微細ステム［例: 40 funits / 20 subpx］が `minimum_distance = 64` へ強制拡張されて原設計輪郭が崩壊するため禁止される；また OpenType / FreeType の実 VM において `control_value_cutin`［`RestoreDefaultGS` により `68` = `17/16 px`］比較は `round` ビット `0x04` が有効な場合に限り適用されるため、**`MIRP[0x00]` は `cvt_cut_in` による原設計距離フォールバックを行わず、原距離と CVT 値の乖離が `17/16 px` 以上であっても常にスケーリング済み CVT 値を直接適用する**。したがって CVT 置換を一切介さず原寸の距離を純粋保持したい場合は `ConstrainTo` ではなく `.AlignToGrid()`［`MDAP[0]`/`MDRP[0x00]`］を使用すること）。
2. **ドロップアウト制御の有効化と `asm` 復元との非衝突**: スキャンコンバータに対して、Phase 1 初期化直後に以下のスタックベース命令列（計 `7` バイト、相対一時追加スタック `+1`）を自動合成して出力する（`SCANCTRL` および `SCANTYPE` はスタックから 16-bit 整数をポップする命令である）：
   - `PUSHW[0] 0x07FF; SCANCTRL[];`（全 PPEM サイズ無条件有効閾値 `0xFF`・閾値有効ビット8 `0x0100`・回転アウトライン有効ビット9 `0x0200`・歪みアウトライン有効ビット10 `0x0400` の全ビットを含むドロップアウト制御有効化）
   - `PUSHB[0] 4; SCANTYPE[];`（スマートドロップアウト制御・スタブ含む：Rules 1, 2, 5 有効化）
   さらに、当該グリフ `g` が Phase 3 内に直接 `asm` を含むか、または到達可能な `fpgm` 関数（$\text{Reachable}(g)$）に 1 つ以上の直接 `asm` を含む関数が存在する場合は、Phase 3 完了時の `RestoreDefaultGS` による `scan_control=0, scan_type=0` への上書きから `[PreserveNativeOutlines]` 設定を保護するため、5.3 節 3 項の通り Phase 3 完了直後（`RestoreDefaultGS` 直後かつ Phase 4〜7 開始直前）にも上記 7 バイトの `SCANCTRL` / `SCANTYPE` 再設定列を自動再発行しなければならない (MUST)。

### 5.4 `WhenArm` における配置制約・変位軸推論・第一合致・過大変位の昇格
1. **軸自動推論および定数性制約**: `when (ppem)` 内でエッジセレクタ（`EdgeRef`）に対して作用軸が省略された `.Shift(px)` が呼び出された場合、3.6.1 節 2 項の規定に基づき自動推論される。単一頂点（`PointRef`）に対しては、3.6 節の認可規則に基づき、常に軸を明示した `.ShiftX(px)` または `.ShiftY(px)` を使用しなければならない (MUST)。
   また、`WhenAction` 内の `.Shift` / `.ShiftX` / `.ShiftY` へ渡す変位引数式は、静的な `DELTAP` / 昇格判定を可能とするため**コンパイル時定数の `px` 型式でなければならない (MUST)**。3.4.3 節の定数優先順位に基づき、動的式を指定した場合は期待型判定に優先してコンパイルエラー **`TH044: ConstantExpressionRequired`**、定数式かつ型不一致時は **`TH104: TypeMismatch`** を送出する（**`TH044` ＞ `TH104`**）。
2. **`when` 配置規則・第一合致（First-Match）および複数ブロック競合規則**:
   TrueType ラスタライズにおける有効 PPEM 全体集合は正の整数 $\mathbb{Z}_{\ge 1} = \{1, 2, 3, \dots\}$ と定義される。
   - **配置コンテキスト制約および優先順位**: 4.3 節および 4.4 節の通り、`WhenBlock` は構文上 `GlyphMember` のみならず `ComputeMember` / `UnsafeMember` でも受理されるが、意味解析上は単純グリフ直下（`GlyphMember`）または単純グリフ直下から `compute`・制御構文（`if`, `else`, `while`, `for`）を介さずに到達可能な任意段数ネストした非制御的 `unsafe` ブロック連鎖の直下に限り配置可能（`UnsafeFlags` を継承）とする (MUST)。それ以外の不正位置に `when (ppem)` ブロックが配置された場合は、**`TH022: GeometricOpInPrepDisallowed`（`prep`/`fpgm` 内） ＞ `TH032: GeometricSelectorsInCompositeDisallowed`（複合グリフ `compose` 内） ＞ `TH056: StaticGeometricOpInComputeDisallowed`（単純グリフ内の `compute` ブロックおよび `if`/`else`/`while`/`for` 制御構文直下またはそれらの内側の `unsafe` 内）** の決定論的優先順位でコンパイルエラーを送出する (MUST)。
   - **ブロック単位 First-Match**: 複数の `WhenArm` が現在の PPEM に合致し得る場合、**各 `when (ppem) { ... }` ブロック単体の内部において、ソースコード上から順に走査し、最初に合致した単一のアームのみが適用される (MUST)**（1 つのグリフ内に複数の独立した `when (ppem)` ブロックが存在する場合、各ブロックは互いに他ブロックのアームを遮蔽せず独立して評価される）。コンパイラは各 `when` ブロック内で各 `WhenArm` の定数 PPEM 範囲を $\mathbb{Z}_{\ge 1}$ 上の静的集合演算により順次差分処理して互いに素（Disjoint）な PPEM 領域へ解決した上で、Phase 4 / Phase 5 へ展開する。同一 `when` ブロック内の先行アームに完全に包含され実効集合が空となったアーム、または $< 0$, $\le 0$, $== 0$, $< 1$, `in 20..10`（下限 $>$ 上限）のように有効 PPEM と一切交わらない空区間は警告 **`TH235: DeadWhenArm`** を発行する（デッドアームに対しては `TH206` や `TH237` は発行しない）。マッチしたアーム内のアクション（単一変位式または `{}` 内の全変位式）はすべて順次実行される。
   - **複数ブロックおよび同一アーム内の頂点競合**: 異なる `when (ppem)` ブロック間（または単一アーム `{ ... }` 内部）で、実効 PPEM 集合に共通部分が存在しつつ同一物理頂点の同一軸に対して複数の非ゼロ変位が指定された場合、コンパイラは警告 **`TH203: OverConstrained`** を送出し、実行時には**ソースコード上の出現順序（Top-to-Bottom）に従って順次加算適用（それぞれ対応する `DELTAP`/`SHPIX` を発行）**する (MUST)。
   - 合法配置された `WhenAction` 内で幾何変位以外の操作（`.AlignToGrid()`, `.ConstrainTo()` 等）を記述した場合は、`TH007`（`RawPoints` 欠如）に優先してコンパイルエラー **`TH014: InapplicableSelectorMethod`**（なお `WhenBlock` 自体が不正配置である `prep`/`fpgm` 内では **`TH022`**、複合グリフ内では **`TH032`**、`compute`/制御構文内では **`TH056`** が常に先行送出される）、関数呼出（未定義関数 `foo();` 等を含む：`TH014: InapplicableSelectorMethod` ＞ `TH057: UndefinedFunction`）や副作用のない式（`raw_pt(0);` 等；権限優先順位は **`TH022` ＞ `TH032` ＞ `TH056` ＞ `TH014` ＞ `TH057` / `TH007` ＞ `TH027`**、Lean 4 定理 `rc61_rawpt_assign_and_when_undef_priority`）を送出する。
3. **レンジ評価の閉区間規格**:
   `when (ppem)` における `in A..B` は、**両端を含む整数閉区間 $[A, B]$（すなわち $A \le \text{PPEM} \le B$）として厳格に評価される (MUST)**。
4. **決定論的フォールスルー**: 現在の解像度が当該ブロックのどのアームにもマッチしない場合、そのブロックからはデルタ変位を発行せず次へ進む。
5. **変位エンコーディングと `SHPIX` 自動昇格（Auto-Promotion）**:
   実効 PPEM 集合が空でないアーム内の各有効変位操作（26.6 固定小数点整数 $\Delta_{\text{raw}}$）は、その変位操作ごとに値と実効解像度集合に応じて以下の通り決定論的にエンコードされる (MUST)：
   - **ゼロ変位（`0.px`, $\Delta_{\text{raw}} = 0$）**: ネイティブ `DELTAP` にゼロ変位表現は存在せず幾何学的無操作であるため、移動命令自体は出力せず、また **`TH206` および `TH237` も発行しない**（ただし当該 `WhenArm` はブロック内 First-Match 規則において有効に消費され、同一ブロック内の後続アームの同一 PPEM での発火をブロックする）。
   - **ネイティブ `DELTAP1..3` 適用条件**: $|\Delta_{\text{raw}}| \le 64$（$\le 1.0\text{.px}$）かつ $\Delta_{\text{raw}} \ne 0$ かつ $\Delta_{\text{raw}} \bmod 8 == 0$（1/8 ピクセル刻み）であり、かつ実効解像度集合がすべてネイティブ `DELTAP` 帯域（$9 \le \text{PPEM} \le 56$）に含まれる場合は、ネイティブの `DELTAP1..3` 命令へマッピングされる。TrueType VM の `DELTAP1..3` 命令ではスタック上の 1 組の `(arg_i, pt_i)` ペアが単一頂点・単一 PPEM（`arg` 上位 4 bit = `ppem - delta_base`）のみを表すため、対象頂点集合 $V$（$|V| = B$ 頂点、最大 65,534 頂点、$0 \le \text{pt} \le 65534$, プッシュ幅 $w_{\text{pt}} \in \{1, 2\}$）および当該帯域（`DELTAP1` $[9, 24]$, `DELTAP2` $[25, 40]$, `DELTAP3` $[41, 56]$）内の実効 PPEM 集合 $P_{\text{band}}$（$|P_{\text{band}}| = M$ 個）の組全体は、合計 $B \times M$ 組の `(arg_{p,i}, pt_i)` 例外ペアへと展開される。したがって **`PointRef`/`EdgeRef` の別を問わず、複数 PPEM を含むネイティブ `DELTAP1..3` を発行する際（例: 20 頂点 × 16 PPEM `in 9..24` = 320 ペア）は「頂点数 127」ではなく「`(arg, pt)` 例外ペア総数」を基準として、各 `DELTAP1..3` 命令ごとに 1 バッチあたり必ず最大 `127` ペア（$1 \le k \le 127$ ペア、末尾の件数 `k` を含めスタック要素 $2k + 1$ 個）単位の `DELTAP1..3` 命令列へ分割して出力しなければならない (MUST)**（各バッチで $32768 \le \text{pt}_i \le 65534$ の合成幅 $w_{\text{pt}} = 2$ を含む全ペアについて、バッチ相対追加スタック消費の最大値は $\max(\max_{1 \le j \le k}(2(j-1)+1+w_{\text{pt},j}), \ 2k+1) = 2k + 1 \le 255 \le 256$ に抑えられ、かつ現在スタック深度 $d_{\text{cur}}$（先行 `asm` 残余値等）を加算した合計深度 $d_{\text{cur}} + (2k + 1)$ が 256 を超過する場合は 5.2 節の `MaxExprStackDepth` / **`TH102: StackDepthExceeded`** により静的に拒否される）。
   - **非 1/8 刻みまたは過大変位の昇格**: $\Delta_{\text{raw}} \ne 0$ かつ（$\Delta_{\text{raw}} \bmod 8 \ne 0$ または $|\Delta_{\text{raw}}| > 64$）である場合は、警告 **`TH237: DeltaValuePromotedToShpix`** を発行し、`MPPEM` 条件分岐 ＋ **`SHPIX[]`** へと自動昇格して展開する。ここで `EdgeRef` を対象とする昇格 `SHPIX[]` においては、32 ビット定数変位量 $\Delta_{\text{raw}}$（例：`65535` 等の 3 ワード以上の合成定数を含む）を直接各バッチ末尾へインラインプッシュしてはならず、**5.3 節 3 項と同様にバッチループ直前で変位値 $\Delta_{\text{raw}}$ をコンパイラ管理の一時スロット $s_{\text{tmp}} \in \text{locals}_g$（$1 \le s_{\text{tmp}} \le 65534$、スロット番号プッシュ幅 $w_s \in \{1, 2\}$）へ `PUSH s_tmp; PushConst32(Δ_raw); WS[]` により事前格納（`PUSH s_tmp` 完了後は深度 $d_{\text{cur}} + 1$ に戻るため格納ピークは $d_{\text{cur}} + \max(w_s, \ 1 + w(\Delta_{\text{raw}}))$）した上で、最大 254 頂点単位のバッチごとに $b \le 254$ 個の頂点番号＋`PUSH s_tmp; RS[]`＋`SHPIX[]` へ分割して出力しなければならない (MUST)**。これにより、任意の 32 ビット定数変位に対しても各バッチの相対消費は厳密に $\max((b-1)+w_{\text{pt}}, \ b+w_s) \le b + 2 \le 256$ に抑えられ、格納ピークおよびバッチピークへ現在深度 $d_{\text{cur}}$ を加算した合計深度が `256` を超過した時点で `MaxExprStackDepth` / **`TH102`** を送出する。
   - **帯域外 PPEM の昇格**: $\Delta_{\text{raw}} \ne 0$ かつ実効 PPEM 集合に $9 \le \text{PPEM} \le 56$ の帯域外（$\text{PPEM} < 9$ または $\text{PPEM} > 56$、例: `> 12` 等の上界なしレンジを含む）の整数が含まれる場合は、警告 **`TH206: DeltaBandExceeded`** を発行し、帯域外部分（または該当操作全体）を解像度条件判定（`MPPEM` $\to$ `IF`）＋ **`SHPIX[]`**（`EdgeRef` 対象時は上記と同様に一時スロット $s_{\text{tmp}} \in \text{locals}_g$ への事前格納、`PUSH s_tmp; RS[]` 読み出し、最大 254 頂点単位バッチ分割、および $d_{\text{cur}}$ 込み `TH102` 検査を実施）へと自動昇格してフォールバック展開する。

### 5.5 チューリング完全計算環境と仮想マシン実行モデル

#### 5.5.1 揮発（Ephemeral）vs 永続（Persistent）メモリプロトコル
TrueType VM の Storage Area（インデックス $0 \le k < N_{\text{storage}}$）は、以下の規約に従って決定論的に管理される (MUST)。要求スロット数が上限（65535）を超える場合はコンパイルエラー **`TH101: StorageOverflow`** を送出する。

```text
[ スロット 0 ]                                   : ホスト駆動時間レジスタ (STORAGE_HOST_TIME)
[ スロット 1 .. locals_prep ]                     : prep ブロックグローバル変数および prep 一時変数空間
[ スロット locals_prep+1 .. Base_g-1 ]            : prep ブロックグローバル tape 空間 (ゼロ初期化)
[ スロット Base_g .. FrameBase-1 ]                : グリフ共有エフェメラル変数・tape 空間 (サイズ maxGlyphStorage)
[ スロット FrameBase .. maxStorage-1 ]            : 統一関数静的アクティベーションフレーム空間 (Fpgm)
```

ベースアドレスおよび統一フレームベースは、以下の数式によって一意に導出される：
$$\text{Base}_g = 1 + \text{locals}_{\text{prep}} + \text{globalTapeLen}$$
$$\text{FrameBase} = \text{Base}_g + \max_{g \in \text{AllGlyphs}}(\text{glyphStorage}_g)$$

- **エフェメラル境界**: グリフ内で宣言されたローカル変数および `tape` は、**当該グリフの描画実行開始時に初期化され、描画終了とともに破棄される揮発性フレーム** として扱われる。グリフ内のすべての `tape`（`glyph` 直下および各 `compute` ブロック直下）には重複しない個別のスロットが割り当てられ、グリフの描画開始時に一括ゼロクリアされる（3.3 節）。スカラーローカル変数は独立した兄弟ブロック間でスロットを再利用し得るが、常に宣言時の初期化式で上書き初期化されるため未初期化値の混入は生じない。
- **統一フレーム空間と静的干渉グラフ割当**:
  `fpgm` 内の各ユーザー定義関数は単一の `FDEF` 本体としてコンパイルされるため、関数パラメータおよびローカル変数の Storage スロット番号は実行コンテキストに依存しない**単一の静的固定アドレス（$\text{FrameBase}$ 以降のオフセット）**を持たなければならない (MUST)。
  コンパイラは `prep` および全グリフのルート呼び出しを含む**統合静的コールグラフ**を解析し、同一の呼び出しチェーン上で同時に生存・アクティブとなり得る関数フレーム同士が重複しないユニークなスロットオフセットを割り当ててフレーム衝突を完全に防止する (MUST)。なお、TrueType VM 上での `prep` 実行と各グリフ描画実行、および異なるグリフ同士の描画実行は直列かつ時間的に互いに排他であるため、コールグラフ上で同時にアクティブとなり得ない独立な関数チェーン同士は、$\text{FrameBase}$ 以降の同一オフセットスロットを安全に共有・再利用できる。
- **グローバル永続境界・コンパイラ保証スナップショット復元・初期化順序保証**:
  - `prep` ブロック**直下**で宣言されたスカラー変数および `tape` は、フォントロード・PPEM 変更時の `prep` 実行によって初期値が確定・保持されるグローバル領域であり、グローバル空間および関数識別子空間に登録され、その宣言箇所より後続の `prep` 文、`fpgm` の全ユーザー定義関数、および全グリフからアクセス可能である。
  - **グリフ内からのグローバル書き込みの一時性と OpenType 実装非依存保証**: OpenType / TrueType 仕様では、グリフプログラム実行中に `WS` 等で変更された Storage Area 値を次グリフ開始前に `prep` 完了状態へリセットするか（例: FreeType）、グリフを跨いで永続化するかはラスタライザ実装依存（Implementation-defined）とされている。したがって、どの OpenType 準拠ラスタライザ上でも描画順序依存バグ（Race Condition）を原理的に排除するため、コンパイラは静的書き込み解析に基づき以下を保証する (MUST)：
    1. グリフ（およびグリフから呼び出され得る `fpgm` 関数）がどの `prep` グローバル領域にも書き込みを行わない場合、追加バックアップは不要であり、すべてのラスタライザ上で `prep` の確定値が不変に参照される。
    2. グリフまたはグリフ到達可能な `fpgm` 関数が `prep` グローバル変数またはグローバル `tape` のスロット $s \in [1, \text{Base}_g - 1]$ へ書き込みを行い得る場合、コンパイラは $\text{locals}_{\text{prep}}$ 内のコンパイラ管理スクラッチ領域に読み取り専用のシャドウバックアップスロット $s_{\text{bak}}$ を確保し、`prep` 終了直前（`RestoreDefaultGS` 挿入時はその直前）に各変更対象スロット $s$ ごとに `PUSH s_bak; PUSH s; RS[]; WS[];` を順次発行して確定値 $s$ を $s_{\text{bak}}$ へ保存（終端深度 $d_{\text{prep\_end}}$ 上でスロット $s \ge 32768$ 時 `+3`、$s < 32768$ 時 `+2` の一時スタック消費を 5.2 節 `MaxExprStackDepth` / `TH102` に算入し、`WS[]` 後に $d_{\text{prep\_end}}$ へ復帰）した上で、当該グローバル領域を（直接または到達可能な `fpgm` 関数経由で）参照・更新する各**有輪郭単純グリフ（`ContourCount > 0`）および複合グリフ**の先頭プロローグ（Phase 3 以前、入口深度 $d = 0$）において `PUSH s; PUSH s_bak; RS[]; WS[];` で $s \leftarrow s_{\text{bak}}$ を自動復元する（復元列のスタックピークは $\max(w(s), 1 + w(s_{\text{bak}}))$ すなわち $s_{\text{bak}} \ge 32768$ 時 **`3`**・$s_{\text{bak}} < 32768$ 時 **`2`**（例：$s = 40000, \ s_{\text{bak}} = 10$ は $w(s) = 2, \ w(s_{\text{bak}}) = 1$ よりピーク `2`；`prep` 側保存列 $\max(w(s_{\text{bak}}), 1 + w(s))$ と対称、Lean 4 定理 `rc61_shadow_restore_d_exit_and_gpv_gfv_sound`）、命令長は 1 スロットあたり約 **`8〜14 B`** であり、それぞれ 5.2 節 `MaxExprStackDepth` / `TH102` および `BytecodeLen_g` / `TH111` へ算入する；なお輪郭数 0 の空白単純グリフは 5.3 節通り `BytecodeLen_g = 0` として出力を省略する。したがって、グリフ内でのグローバル書き込みは**当該グリフ描画実行中にのみ有効な一時的変更**として作用し、Storage Area を永続化するラスタライザ上でも他グリフへ値が持ち越されることはない；※実用上の設計指針として、1 スロット約 `8〜14 B` の退避・復元命令長累積により `TH111`［65,535 バイト上限］に制約されるため、グリフから書き換え可能なグローバル `tape` の実用上限は概ね **約 4,681〜8,191 スロット** 程度となる。大規模 `prep` `tape` は読み取り専用として扱うかグリフ側エフェメラル `tape` との分離が推奨される）。
  - 一方、`prep` 内の制御構文ブロック（`if`, `else`, `while`, `for`）や `unsafe` ブロック内部で宣言された変数は、3.7 節のブロックスコープ規則に従い、外部（`fpgm` やグリフ）からは不可視の `prep` 実行ローカル変数（$\text{locals}_{\text{prep}}$ に割り当てられ、ブロック終了で解放）として扱われる。
  - `prep` ブロックの開始時（ユーザー文の実行前）にグローバル `tape` 領域が一括ゼロクリアされた後、`prep` の文は上から順に実行される。`prep` 内で未だ宣言が完了していない識別子を直接参照した場合（`var g = g;` のように自身の初期化式右辺から直接参照する場合を含む）は 3.7 節の通り **`TH010: UndefinedVariable`** を送出するが、`prep` 内でグローバル変数（`var` / `val`）またはグローバル `tape` `g` の宣言・初期化（グローバル `tape` にあっては当該 `tape` 宣言文の通過）が完了するよりも**前の文、または先行する変数の初期化式（`var x = Expr;` / `val x = Expr;` の `Expr` 内部、自身の初期化式を含む）から `fpgm` の関数呼び出しチェーンを経由して** `g` を読み書きしようとした場合は、静的コールグラフ解析によって宣言・初期化完了前参照として検出し、コンパイルエラー **`TH060: UninitializedGlobalReference`** を送出しなければならない (MUST)（グローバル `tape` の記憶領域自体は `prep` 開始時にゼロクリア済みであっても、本節 1 項のレキシカル宣言順序規則に基づき宣言位置以前の関数経由アクセスを禁ずる）。
  - ポイントサイズや PPEM の変更に伴いラスタライザが `prep` を再実行した際は、すべての `prep` 内グローバル変数およびグローバル `tape` は `prep` プログラムの再実行により規定初期値へと再初期化される。
- **トップレベル名前空間共有およびシャドーイング全面禁止**:
  `prep` 直下のグローバル空間（変数・`tape`）と `fpgm` の関数空間（`fn`）は同一のトップレベル識別子名前空間を共有する。既存の関数と同名のグローバル変数・`tape`（または逆）の宣言、および外側スコープ（`prep` 全直下グローバル宣言、`fpgm` 関数名、グリフ直下、関数仮引数、および 2.5.2 節の組み込み保護識別子を含む）に存在する識別子を内側スコープ（`prep` 内の先行/後続ネストブロックを含むあらゆるブロック、グリフ、関数、制御構文、`compute`, `unsafe`）で再宣言（シャドーイング）することは**全面的に禁止される (MUST NOT)**。違反時はコンパイルエラー **`TH011: DuplicateIdentifier`** を送出する。なお、トップレベル名前空間と衝突しないローカル識別子については、互いに包含関係にない独立した兄弟ブロック（先行する `compute`, `unsafe`, `if`, `while`, `for` の終了後の別ブロック）において同名変数を宣言することは 3.7 節の規則に基づき合法である。
- **`MayLeakAsm` 式・`tape` 読み出し・代入・二項演算の正規ローワリングとスクラッチスロット非干渉（Operand-Safe Lowering & Scratch Liveness）**:
  **互いに生存期間（Liveness）が重複するすべてのコンパイラ管理スクラッチスロット（`s_addr`, `s_old`, 入れ子式内の `s_lhs`, 多引数呼出の `s_k`, および部分式内で実行される 7.3 節算術エミュレーション／5.6.2 節 `stab` 用一時レジスタを含む）には必ず互いに素なスロット番号を割り当てなければならない (MUST)**（スロット再利用は生存期間が重複しない場合に限る）。さらに、5.2 節の定義により `MayLeakAsm(Expr) == true` となる式（$d_{\text{leak}}(f) > 0$ または `HasAsmReset(f)` の `fpgm` 関数呼出を含む式）は、自身の戻り値の下にリーク残余要素群 `[leak...]` を残したまま復帰する（あるいは `CLEAR[]` で先行スタックを消去し得る）。これを先行プッシュされたオペランドの上で実行すると `WS[]`・二項演算・`return` 計算が `[leak...]` を誤消費するため、`MayLeakAsm` が `true` の対象に対してコンパイラは以下のオペランド保護コード列を必ず生成しなければならない (MUST)（各退避スロット $s_* \in \text{locals}$ は 5.2 節通り `TH101`・`MaxExprStackDepth` に算入し、`MayLeakAsm == false` の通常式には適用しない）：
  1. **スカラー代入・初期化（`v = RHS;`, `var/val v = RHS;`）**: `MayLeakAsm(RHS) == false` の通常時は標準展開 **`PushConst32(slot_v); [RHS]; WS[];`**（`slot_v` 先積みのためピークは $d_{\text{cur}} + \max(w(\text{slot}_v), \ 1 + \operatorname{relPeak}(\text{RHS}))$）を出力し、**`MayLeakAsm(RHS) == true` 時のみ**先に `[RHS]` を評価（`[..., leak..., rhs_val]`、出力深度 $d_{\text{after\_rhs}}$）した後、`PushConst32(slot_v); SWAP[]; WS[];` を発行する（`WS[]` は真の `(slot_v, rhs_val)` をポップし、`[..., leak...]` のみを残す；ピークは $\max(\operatorname{peak}_{d_{\text{cur}}}(\text{RHS}), \ d_{\text{after\_rhs}} + w(\text{slot}_v))$）。複合代入 `v op= RHS;`（`MayLeakAsm(RHS) == true` 時）は、先に `v` の旧値を一時スロット $s_{\text{old}}$ へ退避（`PUSH s_old; PUSH slot_v; RS[]; WS[];`、ピーク $d_{\text{cur}} + \max(w(s_{\text{old}}), \ 1 + w(\text{slot}_v))$）した上で `[RHS]` を評価（ピーク $\operatorname{peak}_{d_{\text{cur}}}(\text{RHS})$、出力深度 $d_{\text{after\_rhs}}$）し、**`PUSH s_old; RS[]; SWAP[]; <op>;`**（再読込ピーク $d_{\text{after\_rhs}} + w(s_{\text{old}})$ ＋演算ピーク $d_{\text{after\_rhs}} + 1 + \operatorname{opRelPeak}(\text{op})$）で `[..., leak..., (old_val op rhs_val)]`（深度 $d_{\text{after\_rhs}}$）を算出した後、`PUSH slot_v; SWAP[]; WS[];`（格納ピーク $d_{\text{after\_rhs}} + w(\text{slot}_v)$）を実行する（左から右への単一評価および `prep` グローバルの旧値読み取り順序を厳密保存）。
  2. **`tape` 読み出し・代入（`arr[idx]`, `arr[idx] = RHS;`, `arr[idx] op= RHS;`）**:
     - **Safe クランプ `[clamped_idx]` および通常読み出し `arr[idx]`**: Safe モードにおける動的クランプは追加 Storage 0 の正規列 `[idx]; PUSHB[0] 0; MAX[]; PushConst32(N - 1); MIN[];`（`unsafe` 時は `[idx]` のみ）として評価し、読み出し `arr[idx]` は `[clamped_idx]; PushConst32(base); ADD[]; RS[];` を出力する（`MayLeakAsm(idx) == false` 時 $d_{\text{cur}} + \max(\operatorname{relPeak}(\text{clamped\_idx}), \ 1 + w(\text{base}))$、`MayLeakAsm(idx) == true` 時 $\max(\operatorname{peak}_{d_{\text{cur}}}(\text{clamped\_idx}), \ d_{\text{after\_idx}} + w(\text{base}))$）。
     - **添字 `idx` のみ `MayLeakAsm(idx) == true` かつ `MayLeakAsm(RHS) == false` の場合**: 先に `[clamped_idx]` を評価（出力深度 $d_{\text{after\_idx}}$）して `PUSH base; ADD[];`（先頭側で `idx` を評価し、基底加算前に `leak_idx` が `base` と `clamped_idx` の間に挟まることを防止；深度は $d_{\text{after\_idx}}$ に戻る）により絶対スロット `slot = base + clamped_idx` を得る。単純代入 `arr[idx] = RHS;` では続けて `[RHS]; WS[];` を実行し、複合代入 `arr[idx] op= RHS;` では `PUSH s_addr; SWAP[]; WS[];` で `slot` を一時スロット $s_{\text{addr}} \in \text{locals}$ へ退避（`Storage[s_addr] = slot`；この退避完了後の残余深度を **$d'_{\text{idx}} = d_{\text{after\_idx}} - 1$** とする）した上で `PUSH s_addr; RS[]; PUSH s_addr; RS[]; RS[]; [RHS]; <op>; WS[];` を実行する（3.8 節の単一評価保証および左辺リーク非介入；`<op>` 時点のスタックは `[..., leak_idx..., slot, old_val, rhs_val]` ゆえピークは $d'_{\text{idx}} + 3 + \operatorname{opRelPeak}(\text{op})$）。
     - **`MayLeakAsm(RHS) == true` の場合（`idx` の `MayLeakAsm` 有無を問わない）**: 先に `[clamped_idx]` と `PUSH base; ADD[];` で絶対アドレス `slot` を求め、一時スロット $s_{\text{addr}} \in \text{locals}$ へ退避する（`MayLeakAsm(idx) == true` 時は `[clamped_idx]; PUSH base; ADD[]; PUSH s_addr; SWAP[]; WS[];`、それ以外は `PUSH s_addr; [clamped_idx]; PUSH base; ADD[]; WS[];`；ここで退避完了後・`RHS` 評価開始前の残余深度は **$d_{\text{pre\_rhs}} = d'_{\text{idx}} = d_{\text{after\_idx}} - 1$**［`MayLeakAsm(idx) == true` 時］または **$d_{\text{cur}}$**［`MayLeakAsm(idx) == false` 時］となる）。複合代入時はさらに `PUSH s_old; PUSH s_addr; RS[]; RS[]; WS[];` で旧値を一時スロット $s_{\text{old}} \in \text{locals}$ へ退避する（完了後 $d_{\text{pre\_rhs}}$ に戻る）。続いて `[RHS]` を深度 $d_{\text{pre\_rhs}}$ から評価（`[..., leak..., rhs_val]`）した後、**単純代入では直接 `PUSH s_addr; RS[]; SWAP[]; WS[];`**、**複合代入ではアドレス計算前に必ず先に `PUSH s_old; RS[]; SWAP[]; <op>;` を実行してスタック最上位を `[..., leak..., (old_val op rhs_val)]` とした上で `PUSH s_addr; RS[]; SWAP[]; WS[];`** を実行しなければならない (MUST)（アドレス `slot` を `old_val` 読み出し前に積むと `SWAP[]` が `slot` と `old_val` を誤交換して格納先が破壊されるため厳禁）。
  3. **先行評価を伴う二項演算（`A op B`, `+ - * / % << >> & | ^ == != < <= > >=`、`return A op B;` や 7.3 節エミュレーション入力を含む）**: 右辺について `MayLeakAsm(B) == true` である場合、まず左辺 `[A]` を左から右の評価順通りに評価（ピーク $\operatorname{peak}_{d_{\text{cur}}}(A)$、出力深度 $d_{\text{after\_A}}$）して一時スロット $s_{\text{lhs}} \in \text{locals}$ へ退避（`[A]; PUSH s_lhs; SWAP[]; WS[];`、退避ピーク $d_{\text{after\_A}} + w(s_{\text{lhs}})$、退避後深度 $d_{\text{after\_A}} - 1$）し、次に右辺 `[B]` を評価（ピーク $\operatorname{peak}_{d_{\text{after\_A}} - 1}(B)$、出力 `[..., leak_A..., leak_B..., B_val]`、深度 $d_{\text{after\_B}}$）した後、**`PUSH s_lhs; RS[]; SWAP[];`**（再読込ピーク $d_{\text{after\_B}} + w(s_{\text{lhs}})$）を発行してスタック最上位を正確な `[..., leak..., A_val, B_val]`（`B_val` がトップ、深度 $d_{\text{after\_B}} + 1$）に復元した上で `<op>`（または 7.3 節コード列；ピーク $d_{\text{after\_B}} + 1 + \operatorname{opRelPeak}(\text{op})$）を実行する（なお短絡論理演算 `&&`/`||` は 5.5.5 節通り `[B]` の評価前に `POP[]` で `A` をスタックから除去済みであるため `A` の埋没は起きない）。

#### 5.5.2 ループ制御構文の展開仕様と `for` 局所スコープ保証
反復構文は、構造化 `IF/EIF` を使用せず、スタック整合フラットジャンプ命令列へと展開される。`break` および `continue` がループ外で使用された場合はコンパイルエラー **`TH013: BreakContinueOutsideLoop`** を送出する。

1. **`ForInit` の局所スコープ保証**:
   3.7 節の規定通り、`for (init; cond; update)` において宣言された変数（`var` / `val`）の生存期間（Lifetime）および可視スコープは、**当該 `for` ループ内部（条件式・本体・更新式）に厳格に限定される (MUST)**。脱糖時は全体が独立したレキシカルブロック `{ init; while(cond) { Body; update; } }` としてカプセル化される。ループ終端（`Label_LoopEnd`）の通過とともに変数スロットは解放され、後続のコードで同名変数を再宣言することが合法的に認可される。
2. **`for` 展開モデルとオフセット自動昇格**:
   `continue` が実行された際に確実に `update` 式が処理されるよう、コンパイラは以下のラベル配置に従ってバイトコードを出力しなければならない (MUST)。なお、`ForUpdate` が省略された場合は、`Label_LoopContinue` からそのまま後方ジャンプ命令へフォールスルーする。
   分岐オフセット値のプッシュは、相対距離の範囲に応じて 5.5.3 節 6 項の正規 32 ビット定数プッシュ手順 **`PushConst32(offset)`**（および決定的プッシュ幅 $w(\text{offset}) \in \{1, 2, 3\}$）により自動選択（Auto-Promotion）される (MUST)：
   - 前方正オフセット $[0, 255]$: `PUSHB[0]`（$w = 1$）
   - $[-32768, 32767]$（上記以外）: `PUSHW[0]`（オペコード `0xB8`、$w = 1$）
   - $|\text{offset}| > 32767$ の長距離ジャンプ: 5.5.3 節 6 項に規定する一意な 32 ビット合成列 `PushConst32(offset)`（$[32768, 65534]$・$[-65536, -32769]$ 時 $w = 2$、$65535$ 時 $w = 3$、$[2147450880, 2147483647]$ は $\text{hi} = 32767$ 上限分離合成により $w = 2$、その他は符号付き基数 65536 分解 `PushConst32(hi); PUSHW 16384; MUL[]; PUSHW 16384; MUL[]; [PUSHW lo; ADD[];]` により $w = 2$）を展開する。

```text
    // 独立した局所スコープフレーム開始
    [init 文の実行]
Label_LoopStart:
    // ケース A: MayLeakAsm(cond) == false の標準展開
    [offset_to_end の自動選択プッシュ]
    [cond 式の評価]            // 省略時は true (1)
    JROF[]                   // 偽なら Label_LoopEnd へジャンプ
    // ケース B: MayLeakAsm(cond) == true の場合 (JROF オペランド保護)
    //   [cond 式の評価]         // スタック: [..., leak..., bool]
    //   [offset_to_end の自動選択プッシュ] // [..., leak..., bool, offset_to_end]
    //   SWAP[]                  // [..., leak..., offset_to_end, bool]
    //   JROF[]                  // 真の (offset_to_end, bool) を消費し [..., leak...] を保持
    [Body のバイトコード]     // break は Label_LoopEnd へジャンプ
Label_LoopContinue:          // continue はここへジャンプする (MUST)
    [update 式の実行]         // 省略時は何もしない
    [offset_to_start の自動選択プッシュ (PUSHW[0] 等)]
    JMPR[]                   // Label_LoopStart へ無条件後方ジャンプ
Label_LoopEnd:
    // 局所スコープフレーム終了
```
   （※**実機 FreeType `TT_RunIns` 後方ジャンプ・総命令数・呼出深度上限および `prep` / `glyf` 失敗モード差に関する実務規範注記**: FreeType VM（`2.12.1` / `ttinterp.c` 実機確認済み）は無限ループ・暴走防止のため、総グリフ数 $\text{ng} = \text{num\_glyphs} \ge 1$ および現在グリフの総頂点数 $\text{npts}$ に依存する以下のハード上限を課している：① **後方ジャンプ回数**（`JMPR`/`JROT`/`JROF` の負オフセット遷移等）：`prep` 内は最大 **`min(300, 100 × num_glyphs)` 回**（$\text{ng} = 1$ で `100` 回、$\text{ng} = 2$ で `200` 回、$\text{ng} \ge 3$ で `300` 回；超過時は `FT_LOAD_DEFAULT = 0x00` 下でも `err = 139 [0x8B]`）、`glyf` およびそこから呼ばれる `fpgm` 内は **`min(100 × num_glyphs, 100 + 10 × (npts - 1))` 回**（例：$\text{ng} = 1, \text{npts} = 8$ で `100` 回［`170` ではない］、$\text{ng} = 2, \text{npts} = 15$ で `200` 回、$\text{ng} = 3, \text{npts} = 15$ で `240` 回、$\text{ng} = 10, \text{npts} = 4$ で `130` 回、$\text{ng} = 10, \text{npts} = 11$ で `200` 回、$\text{ng} = 10, \text{npts} = 20$ で `290` 回）、② **`LOOPCALL` 反復回数**: `prep` 内は最大 **`min(300, 100 × num_glyphs)` 回**（$\text{ng} = 1$ は `100` 成功・`101` `err = 139`、$\text{ng} = 2$ は `200` 成功・`201` `err = 139`、$\text{ng} \ge 3$ は `300` 成功・`301` `err = 139`；`FT_LOAD_DEFAULT = 0x00` 下でも同様）、`glyf`/`fpgm` 内は後方ジャンプと同一上限 **`min(100 × num_glyphs, 100 + 10 × (npts - 1))` 回**（$\text{ng} = 1, \text{npts} = 8$ は `100` 回成功・`101` 回 `err = 139`、$\text{ng} = 2, \text{npts} = 15$ は `200` 回成功・`201` 回 `err = 139`、$\text{ng} = 3, \text{npts} = 15$ は `240` 回成功・`241` 回 `err = 139`；Lean 4 定理 `rc62_freetype_num_glyphs_jump_and_loopcall_caps`）、③ **総命令実行数**: 約 **`1,000,000` 命令**（FreeType 6.18.3 実測：`~991,386` 命令は成功、`~1,001,400` 命令で `err = 139 [0x8B]`）、④ **呼出スタック深度（`TT_MAX_CALL_STACK`）**: 最大 **`32` 段**（33 段目で `err = 130`；5.2 節・5.5.3 節 9 項の **`TH112: CallStackOverflow`** によりコンパイル時に静的拒否）。特に **`prep` と `glyf` で失敗モードが異なる**点に留意すること：**`prep` では後方ジャンプまたは `LOOPCALL` の `min(300, 100 × num_glyphs)` 回超（`err = 139`）または呼出深度 `32` 段超（`err = 130`）が `FT_LOAD_DEFAULT (0x00)` 下であってもエラー終了する**のに対し、**`glyf`/`fpgm` ではこれら上限超過および総命令数 `~1,000,000` 超過が `FT_LOAD_PEDANTIC (0x80)` 下でエラー（`139` / `130`）を返し、`FT_LOAD_DEFAULT (0x00)` 下では `0` を返してヒンティングを途中でサイレント打ち切り（部分移動のまま終了）する**。このためコンパイラが合成する 3.3 節の `tape` ゼロ初期化ヘルパ `tz_0..tz_k` および 7.3 節の算術・ビット演算・シフト・補間ヘルパはすべて **0 バックジャンプ展開済み共有 `fpgm` 関数** として出力し、5.6.2 節の `stab` `select = All` ループには **16 倍ループアンロール** を義務付ける。ユーザー記述の `while`/`for` ループ（特に `num_glyphs` や `npts` が小さいフォント・単純グリフ、および `compute` ブロック）においても、単一グリフ構成まで含めた最小安全保証のため動的反復回数は原則 `100` 回以内（多グリフ・多頂点環境でも上式上限未満）・総命令数は `1,000,000` 未満に収めること。）

#### 5.5.3 ユーザー定義関数（`fpgm`）の呼出規約と制約
1. **前方参照の保証**: `fpgm` ブロック内のすべての関数宣言は宣言順序に依存せず、相互に参照可能である。
2. **再帰呼び出しの全面禁止**: 直接的・間接的な再帰呼び出しは自身の Storage スロットを破壊するため**全面的に禁止される (MUST NOT)**。コンパイル時に静的コールグラフのサイクルを検知した場合はコンパイルエラー **`TH019: RecursionDisallowed`** を送出する。
3. **未定義関数呼び出し・関数値参照・非関数呼び出しの禁止**:
   - 宣言されていない未定義の識別子に対して呼び出し `foo(...)` を行った場合は、コンパイルエラー **`TH057: UndefinedFunction`** を送出する。
   - 本言語に関数ポインタ型・第一級関数値は存在しないため、関数識別子を `(...)` による呼び出しを伴わず値または参照として記述した場合（例: `val f = my_fn;`, `my_fn;`）は、コンパイルエラー **`TH058: FunctionAsValueDisallowed`** を送出する。
   - 定義済みの変数、リテラル、配列要素、セレクタ、中間エンティティ等、呼び出し可能でない式に対して関数呼び出し `(...)` を適用した場合（例: `x()`, `1()`, `Contour(0)` は除く：`Contour` については 3.2.2 節通り `TH014`）は、コンパイルエラー **`TH065: NotCallable`** を送出する。
4. **パラメータおよび戻り値の型制約**:
   TrueType VM のスタック値受け渡し制約に基づき、関数のパラメータ型および戻り値型は、**スカラープリミティブ型（`int`, `bool`, `funits`, `px`, `frames`）に限定される (MUST)**。幾何ハンドル型（`Selector`, `PointRef`, `EdgeRef`, `StemPair`, `VerticalStemPair`, `HorizontalStemPair`, `TokenRef`）を `fpgm` 内で指定した場合は 5.5.4 節 2 項のコンテキスト禁止を優先しコンパイルエラー **`TH022: GeometricOpInPrepDisallowed`** を送出し、非幾何の非スカラー型（`tape` や `tape<T, N>`）を引数または戻り値として宣言した場合はコンパイルエラー **`TH104: TypeMismatch`** を送出する（なお未知型名や `void` を指定した場合は **`TH051: UnknownType`**）。
5. **Function ID の割り当て**: すべての静的検査完了後、未到達な Dead 関数は 5.2 節 `AllocatedFuncFrameSize`・`maxTwilightPoints` と同様にバイナリ `FDEF` 出力および `maxFunctionDefs` から**必ず除外しなければならず (MUST)**、`prep` および全グリフのいずれかから到達可能なユーザー定義関数（`ReachableUserFunctions`）のみに対し、出現順に 0 から始まる連続した整数 ID（$0, 1, \dots$）が割り当てられる（7.3 節の参照時自動合成共有コンパイラヘルパ関数が存在する場合は出力されるユーザー定義関数群の直後に一意な ID が連番付与され、双方とも 0 の場合は 4.1 節通り `fpgm` テーブル出力をスキップする；Lean 4 定理 `rc63_dead_fpgm_omission_must_equal_max_function_defs`）。フォント内で定義可能な関数総数（コンパイラ共有ヘルパを含む）は最大 65,535 個（最大 Function ID は 65,534）であり、これを超過して関数を定義した場合はコンパイルエラー **`TH110: FunctionDefOverflow`** を送出する。同名関数の重複宣言はコンパイルエラー **`TH018: DuplicateFunction`** を送出する。
6. **スタック呼出プロトコル**:
   - **引数評価順序と逆順スタック配置（純粋逆順プッシュ及び `MayLeakAsm` スクラッチ退避保護）**: 複数実引数を持つ呼び出し `fn(Arg_1, Arg_2, ..., Arg_N)` において、実引数の式は**厳格に左から右の出現順（$\text{Arg}_1 \to \text{Arg}_2 \to \dots \to \text{Arg}_N$）に評価されなければならない (MUST)**。その上で、呼び出し先関数が先頭で第 1 引数から順次ポップできるよう、スタック上には**逆順（$\text{Arg}_N$ が下、$\text{Arg}_1$ がスタックトップ）**となるよう配置する（全引数が純粋で評価順依存がない場合は $\text{Arg}_N, \dots, \text{Arg}_1$ を直接逆順に評価・積載し［各引数 $\text{Arg}_k$ 評価ピーク $d_{\text{call\_base,max}} + (N - k) + \operatorname{relPeak}(\text{Arg}_k)$、引数評価完了後活性基底 $d_{\text{post\_args}} = d_{\text{call\_base}}$］、後続引数に副作用・関数呼出・`prep` グローバル参照等が含まれ評価順とプッシュ順が観測可能である場合、**および $N \ge 2$ でいずれかの引数 $\text{Arg}_i$（$1 \le i \le N$、先頭引数 `Arg_1` のみが `MayLeakAsm` かつ後続が純粋式である場合を含む）が `MayLeakAsm(Arg_i) == true` を満たす場合**は、先行引数 $\text{Arg}_1, \dots, \text{Arg}_{N-1}$ を評価［各ピーク $\operatorname{peak}_{d'_{k-1}}(\text{Arg}_k)$］直後に呼び出し元スクラッチスロット $s_k \in \text{locals}$ へ順次退避［`PUSH s_k; SWAP[]; WS[];`、各退避ピーク $d'_k + 1 + w(s_k)$、残余深度 $d'_k$；リーク・`CLEAR[]` 伝播］してから末尾の $\text{Arg}_N$ を評価［ピーク $\operatorname{peak}_{d'_{N-1}}(\text{Arg}_N)$、$\text{Arg}_N$ 自身の結果 `1` 要素控除後の活性基底 $(d_{\text{post\_args}}, d_{\min,\text{post\_args}}) = (d_{\text{after\_}N} - 1, \ d_{\min,\text{after\_}N} - 1)$］し、その直後に `PUSH s_{N-1}; RS[]; ... PUSH s_1; RS[];`［各再読込ピーク $d_{\text{post\_args,max}} + (N - m) + w(s_m)$］で逆順再プッシュすることにより、評価順の保証と並行して先行引数または後続引数のリーク残余 `[leak...]`・`CLEAR[]` により実引数位置や逆順構成が破壊されることを確実に防止しなければならない (MUST)；個数不一致時はコンパイルエラー **`TH016: ArgumentCountMismatch`**）。
   - **`PUSH FunctionID` $\to$ `CALL[]` 発行と正規 32 ビット定数合成列 `PushConst32(v)`・決定的プッシュ幅 $w(v)$**: 引数積載後のスタック深度 $d_{\text{post\_args,max}} + N$ 上に **`PushConst32(FunctionID)`** を積んで `CALL[]` を発行する（※TrueType VM の `PUSHW` / `NPUSHW` 命令は符号付き 16 ビット整数 `[-32768, 32767]` を 32 ビット符号拡張してスタックへ積むため、`FDEF[]` / `CALL[]` 用の Function ID、Storage スロット番号、CVT インデックス、Zone 0 / Zone 1 頂点番号、`raw_pt(...)` 引数、ジャンプオフセット等の 32 ビット整数 $v \in [-2^{31}, 2^{31}-1]$ を積む際は、コンパイラ間で `MaxExprStackDepth` および `TH102` が完全に一致するよう以下の決定的正規合成列 **`PushConst32(v)`** とプッシュピーク幅 $w(v) \in \{1, 2, 3\}$ を使用しなければならない (MUST)：(i) $v \in [-32768, 32767]$ は `PUSHB[0]`（$[0, 255]$）または `PUSHW[0]` 1 命令（**$w(v) = 1$**）；(ii) $v \in [32768, 65534]$ は `PUSHW 32767; PUSHW (v - 32767); ADD[];`（**$w(v) = 2$**）；(iii) $v = 65535$ は `PUSHW 32767; PUSHW 32767; PUSHB 1; ADD[]; ADD[];`（**$w(65535) = 3$**）；(iv) $v \in [-65536, -32769]$ は `PUSHW -32768; PUSHW (v + 32768); ADD[];`（**$w(v) = 2$**）；(v) $v \in [2147450880, 2147483647]$（`0x7FFF8000`〜`0x7FFFFFFF`、すなわち単純基数 65536 分解で $\text{hi} = +32768$ となり `32768 * 65536 = 2^31 > INT32_MAX` の 32-bit 符号付き中間オーバーフローを起こす上位正域）は $\text{hi} = 32767$ に制限（$32767 \times 65536 = 2,147,418,112$）し `PUSHW 32767; PUSHW 16384; MUL[]; PUSHW 16384; MUL[]; PUSHW 32767; ADD[];`（中間値 $2,147,450,879 \le \text{INT32\_MAX}$）に続けて残差 $d' = v - 2,147,450,879 \in [1, 32768]$ を、$d' \le 32767$（$v \le 2,147,483,646$）なら `PUSHB/W d'; ADD[];`、$d' = 32768$（$v = 2,147,483,647$）なら `PUSHW 32767; ADD[]; PUSHB[0] 1; ADD[];` として合成（**$w(v) = 2$**；すべての中間値が $[0, 2^{31}-1]$ 内に厳密収容される）；(vi) $v \in [65536, 2147450879] \cup [-2^{31}, -65537]$（`raw_pt(70000)` や長距離ジャンプ等）は非負ユークリッド剰余 $\bmod_E$ を用いて $\text{lo} = ((v + 32768) \bmod_E 65536) - 32768 \in [-32768, 32767]$, $\text{hi} = (v - \text{lo}) / 65536 \in [-32768, 32767]$ による `PushConst32(hi); PUSHW 16384; MUL[]; PUSHW 16384; MUL[];` ＋（$\text{lo} \ne 0$ なら `PUSHB/W lo; ADD[];`）（**$w(v) = 2$**；$\text{hi} \times 65536 \in [-2^{31}, 2147418112]$ かつ $16384 = 256 \times 64$ ゆえ 64-bit 中間値の `MUL[]` は剰余 0 の厳密 $\times 256$ シフトとなり全中間値が $[-2^{31}, 2^{31}-1]$ に収まる）。これにより `PushConst32(FunctionID)` 時は $d_{\text{post\_args,max}} + N + w_{\text{fid}}$［$\text{FunctionID} \ge 32768$ 時 $w_{\text{fid}} = 2$、それ以外 $1$］の一時ピークが生じ、5.2 節 `MaxExprStackDepth` / `TH102` に算入される）。なお、`EdgeRef.Shift*` および `when` 昇格 `SHPIX[]` においては 5.3 節 3 項・5.4 節 5 項の通り変位値（32 ビット定数 `65535` 等を含む）を一時スロット $s_{\text{tmp}} \in \text{locals}_g$（$1 \le s_{\text{tmp}} \le 65534$、幅 $w_s \le 2$）へ事前退避した上で最大 254 頂点単位（ネイティブ `DELTAP1..3` は最大 `127` `(arg, pt)` 例外ペア単位）のバッチ分割を実行するため、1 回の `SLOOP` へ `255` 超（まして `65535`）を渡すことはなく、各バッチの相対追加スタック消費は最大 `256`（`DELTAP1..3` は最大 `255`）に抑制される（格納ピークおよび残余スタック $d_{\text{cur}} > 0$ を含む実ピークは 5.2 節の `MaxExprStackDepth` / `TH102` で厳格検査される）。
   - **関数本体プロローグ引数格納**: 関数本体（`FDEF`）先頭でスタック上の逆順引数（トップが第 1 引数、計 $N$ 個）を各 $i = 1, \dots, N$ の順に `PUSH slot_i; SWAP[]; WS[];` で静的フレームスロット $\text{slot}_i \in [1, 65534]$ へ格納する（このとき呼出側活性基底 $d_{\text{post\_args,max}}$ に対し各ステップ $i$ で深度 $d_{\text{post\_args,max}} + (N - i + 1) + w(\text{slot}_i)$［$\text{slot}_i \ge 32768$ 時 $w(\text{slot}_i) = 2$、それ以外 $1$］へ達し、最大値 $d_{\text{post\_args,max}} + \max_{1 \le i \le N}((N - i + 1) + w(\text{slot}_i))$ が 5.2 節 `MaxExprStackDepth` / `TH102` に算入される）。
7. **戻り値と脱出**: `return expr;` は評価結果をスタック最上位に積んで `ENDF[]` 直前へジャンプする（型不一致時はコンパイルエラー **`TH017: ReturnTypeMismatch`**、関数外での使用はコンパイルエラー **`TH015: ReturnOutsideFunction`**）。
8. **直接 `asm` を含む `fpgm` 関数の完全 Graphics State 分離復元および `d_leak`/`CLEAR[]` 呼出元伝播・オペランド整合**:
   `fpgm` 内の任意の関数 `f` の本体に直接 `asm { ... }` ブロックが含まれる場合、呼出元からの状態汚染および呼出元への状態リーク（`ZP0..2`, `loop`, `delta_base`, `delta_shift`, `round_state`, `auto_flip`, `minimum_distance`, `cvt_cut_in`, `single_width_*`, `rp0..2`, `vectors`, `scan_control`, `scan_type`）を根絶するため、コンパイラは `f` の **`FDEF` 入口（引数格納直後）** および **出口（共有エピローグ `ENDF[]` 直前）** の双方に、5.3 節 3 項・5.5.4 節 2 項と同一の 42 バイト完全 Graphics State 復元列 `RestoreDefaultGS`（`SVTCA[1]; RTG[]; FLIPON[]; PUSHB[0] 1; SZPS[]; PUSHB[0] 1; SLOOP[]; PUSHB[0] 9; SDB[]; PUSHB[0] 3; SDS[]; PUSHB[0] 64; SMD[]; PUSHB[0] 68; SCVTCI[]; PUSHB[0] 0; SSWCI[]; PUSHB[0] 0; SSW[]; PUSHB[0] 0; SRP0[]; PUSHB[0] 0; SRP1[]; PUSHB[0] 0; SRP2[]; PUSHB[0] 0; SCANCTRL[]; PUSHB[0] 0; SCANTYPE[];`、`BytecodeLen_fpgm` / `TH111` 算入）を自動挿入しなければならない (MUST)。`RestoreDefaultGS` の各即値命令は `PUSHB[0] v; OP[];` 形式で 1 要素ずつ消費するため、呼出元で進行中の未消費スタック値 $d_{\text{caller}}$、および `f` が積み残したリーク要素 $d_{\text{leak}}(f)$ の上に戻り値が積まれた `[...d_caller, ...leak, ret]` 状態（入口側は `[...d_caller]`）に対して**相対一時追加スタック `+1`（ピーク深度 $d_{\text{cur}} + 1$）のみを消費**する。一方、$d_{\text{leak}}(f) > 0$ の関数 `f` の戻り値直下に積まれた `[...leak]` は呼出元で先行配置されたオペランド（`JROF[]`, `PointRef.Shift*` の頂点番号 `pt`, `WS[]` スロット番号や `tape` アドレス, 二項演算左辺, 多引数 `CALL[]` 引数）のスタック順序を破壊するため、呼出元は必ず上記 6 項・5.2 節・5.3 節 3 項・5.5.1 節・5.5.2 節 2 項に規定される `MayLeakAsm` 向けの `SWAP[]`／一時スロット退避ローワリングによってスタックトップに真のオペランド組を復元した上で消費し、かつ関数完了後の残余リーク（$d_{\text{leak\_nonclear}}(f)$ / $d_{\text{leak\_after\_clear}}(f)$ および `MustFpgmClear(f)` / `HasFpgmClear(f)` による呼出元スタック消去下限 $d_{\text{min\_rem}}$）を 5.2 節の規則通り呼出元の抽象状態 `(d_cur, d_min_rem)` へ正確に反映する（5.2 節の `MaxExprStackDepth` 解析において $d_{\text{cur}} + 1$、呼出遷移ピーク、またはループ反復による $d_{\text{leak\_nonclear}}(f) > 0$ 累積が 256 を超過する場合は **`TH102: StackDepthExceeded`** となる）。なお、`f` が実行時に自身の入口相対深度未満をポップするスタックアンダーフローを起こした場合、`d_call_base > 0` の状態で `fpgm` 内の `CLEAR[]`（`0x22`）を実行して呼出元スタック領域を全消去した場合、または `HasAsmReset(f) == true` パスで呼出元スタックを破壊した場合の挙動は 7.2 節 1 項の未定義動作とする。これにより、直接 `asm` を含むすべての `fpgm` 関数（`CLEAR[]` による呼出元スタック消去・アンダーフローおよび `HasAsmReset == true` を伴わない正当な関数）は常に OpenType 標準 Graphics State で開始し、同状態で呼出元へ復帰し、呼出元オペランドも破綻しないことが物理 VM 上で保証される。
9. **静的コールスタック深度上限（`TT_MAX_CALL_STACK = 32`, `TH112`）**:
   2 項（`TH019`）により非巡回であることが保証された統合コールグラフ上で、`prep` およびすべてのグリフ `g` から到達する帰納的呼出ネスト深度（5.2 節定量テーブルに記載の共有コンパイラヘルパ深度：`tdiv_pos`/`bitop`/`shl`/`ashr`/`tz_0` = `1`、`signed_tdiv`/`signed_mod`/`schrage`/`mod_mul_div` = `2`、`lerp32` = `3`、`tz_k` = `k + 1` $\le 12$（なお 5.2 節脚注の 15-bit リーフ展開任意版 `schrage`［`895 B`］を採用する場合のみ `schrage` = `1`） を含む）は **`32` 以下** でなければならない (MUST)。`33` 以上となる場合はコンパイルエラー **`TH112: CallStackOverflow`** を送出してビルドを中止する（たとえば内部で `mod_mul_div`［深度 2］を呼び出す場合のユーザー関数ネスト上限は 30 段、`lerp32`［深度 3］経由では 29 段となる）。

#### 5.5.4 仮想マシン実行ライフサイクルとコンテキスト分離
1. **フォントロード時**: `fpgm` が 1 度だけ実行され、すべてのユーザー定義関数が VM に登録される。
2. **解像度・サイズ変更時**: ポイントサイズや PPEM が変更されるたびに、グリフ描画に先立ち `prep` が実行される。
   - **ClearType 後方互換モード無効化（`INSTCTRL`）・シャドウバックアップ保存・`prep` 末尾の完全 Graphics State 復元**: フォント内に実効的なヒント・動的計算・`when`・`stab`・`asm` 命令（有輪郭または複合グリフの `[PreserveNativeOutlines]` による Phase 1 出力を含む；輪郭数 0 の空白単純グリフは 4.1 節通り不出力）のいずれかを出力するグリフ**または `prep` 命令**が存在する場合、**4.1.1 節の `[Render(..., PreserveClearTypeV40 = true)]` が明示指定されている場合を除き**、コンパイラは `prep` テーブル先頭で必ず **`PUSHB[1] 4, 3; INSTCTRL[];`**（ClearType 後方互換モードの無効化およびネイティブ TrueType 命令の有効化）を自動出力し、すべての軸・タイミングにおける座標変位が現代の標準 TrueType ラスタライザ上で無視されずに実行されることを保証しなければならない (MUST)（`PreserveClearTypeV40 = true` 指定時は `INSTCTRL[4, 3]` を省略し、`v40` 上の水平 ClearType サブピクセル平滑化を維持する代わりに $X$ 軸方向ヒント・`SHPIX` に加え、Phase 7 `stab`（`IUP` 後 `SHPIX`）は $X$・$Y$ 両軸で完全無視され、Phase 3 `ShiftY` および Phase 4 `when (ppem)` `DELTAP` も Phase 2 等で $Y$ 軸が事前 Touch（`MDAP[0]` 等）されていない頂点では $Y$ 軸上で無視されることを許容する［4.1.1 節参照、Lean 4 定理 `rc61_freetype_prep_100_loopcall_and_v40_y_axis`］；また `PreserveClearTypeV40 = true` かつ `prep` 本体命令・シャドウ保存命令が空で最終 $\text{BytecodeLen}_{\text{prep}} == 0$ となる場合は 4.1 節通り 0 バイトの `prep` テーブル出力をスキップする；また実務注記として `FT_LOAD_TARGET_LIGHT` 等の一部の軽量オートヒント専用モードではラスタライザ側の仕様により `prep` および `glyf` の全バイトコードが意図的にスキップされる一方、`TARGET_NORMAL`・`TARGET_MONO`・`TARGET_LCD` は `INSTCTRL[4, 3]` を尊重してネイティブ命令を実行する）。また、`prep` 終了前のグローバルシャドウバックアップ保存列（5.5.1 節：変更対象スロット $s \in \text{ShadowedGlobals}$ ごとに `PUSH s_bak; PUSH s; RS[]; WS[];` を順次実行）は、すべてのユーザー文完了後の終端スタック深度 $d_{\text{prep\_end}}$ に対し、$s \ge 32768$ のとき相対 `+3`（$s < 32768$ のとき相対 `+2`）の一時スタック消費（ピーク $d_{\text{prep\_end}} + \max_{s} (3 \text{ if } s \ge 32768 \text{ else } 2)$）を `MaxExprStackDepth` / **`TH102`** へ厳密算入しなければならない (MUST)（各 `WS[]` 完了後にスタック深度は再び $d_{\text{prep\_end}}$ へ戻る）。さらに、**`prep` 本体に直接 `asm { ... }` ブロックが含まれる場合、コンパイラは `prep` の最終命令（全ユーザー文およびシャドウバックアップ保存完了後）として必ず 5.5.3 節 8 項共通の 42 バイト完全 Graphics State 復元列 `RestoreDefaultGS`（`BytecodeLen_prep` / `TH111` 算入、終端時スタック深度 $d_{\text{prep\_end}}$ に対し相対一時追加スタック `+1` すなわちピーク $d_{\text{prep\_end}} + 1$ を `MaxExprStackDepth` / `TH102` に算入）を自動挿入しなければならない (MUST)**（到達可能な `fpgm` 関数内の `asm` は 5.5.3 節 8 項により関数出口で既に完全復元済みであるため、結果として後続のすべてのグリフは常に OpenType 1.9.1 標準 Graphics State［`ZP0=ZP1=ZP2=1`, `loop=1`, `delta_base=9`, `delta_shift=3`, `round_state=RTG`, `auto_flip=true`, `minimum_distance=64`, `cvt_cut_in=68`, `single_width_*=0`, `rp0..2=0`, `vectors=(1,0)`, `scan_control=0`, `scan_type=0`］で開始することが物理保証される；なお `INSTCTRL` は全フォント適用制御フラグでありグリフ毎 `TT_GraphicsState` 復元対象外とするが、`SCANCTRL`/`SCANTYPE` はグリフ毎 `TT_GraphicsState` 変数であるため `RestoreDefaultGS` に含まれる）。
   - **幾何操作・幾何ハンドル型・`when`・`stab` の禁止（優先診断 `TH022`）**: `prep`、`fpgm` の関数内、およびトップレベル宣言（`tokens`, `metrics`, `kerning`）ではグリフ輪郭データ（Zone 1）が存在しないため、**すべての幾何ハンドル型（`Selector`, `PointRef`, `EdgeRef`, `StemPair`, `VerticalStemPair`, `HorizontalStemPair`, `TokenRef` による型注釈・`fpgm` 関数引数/戻り値型宣言・`tape` 要素型・幾何セレクタ参照や `TokenRef` 束縛、幾何操作メソッド、`raw_pt`）、頂点変位（`ShiftX`/`ShiftY`）、`when (ppem)` ブロック、および `stab` 破壊ブロックの使用は全面的に禁止される (MUST NOT)**。これらが記述された場合は、格納可能性違反（`TH054`）・不正 `tape` 要素/スコープ（`TH103`/`TH045`）・シグネチャ型不一致（`TH104`）・不正 `stab` 配置（`TH046`）・`compute` 内幾何操作禁止（`TH056`）・権限欠如（`TH007`）に優先して、常にコンパイルエラー **`TH022: GeometricOpInPrepDisallowed`** を送出する（ただし `TypeName` が `void` や未定義識別子の場合は 3.3 節通り **`TH051`** を最優先とし、`Tokens.val_ident` の通常の `px` / `funits` 読み出しは合法、また `fpgm` 引数・戻り値における非幾何 `tape` 型指定は 5.5.3 節 4 項の通り `TH104` となる）。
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
4.2 節に規定される `compose` 構文は、TrueType の `glyf` テーブルにおける **Composite Glyph（複合グリフ）レコード** へとコンパイルされる (MUST)。単一のグリフ宣言内に複数の `compose` 文を記述することはできず、違反時は **`TH050: DuplicateDeclaration`** を送出する。

1. **配置オフセットおよび合成後バウンディングボックス・コンポーネントフラグの決定的エンコーディング**: 各コンポーネントグリフは、指定された $(X, Y)$ の平行移動オフセット寸法に基づき配置される（注：現行 `compose` 構文は 2 次元平行移動のみを対象としており、アフィン拡大縮小・反転・せん断［`WE_HAVE_A_SCALE` / `WE_HAVE_AN_X_AND_Y_SCALE` / `WE_HAVE_A_TWO_BY_TWO`］を必要とする実フォント由来グリフは、あらかじめソースレベルで単純グリフへ展開して取り込むこと）。**オフセット式 `@(x, y)` における `x` および `y` は、コンパイル時定数の `funits` 型式かつ `int16` 範囲 $[-32768, 32767]$ でなければならない (MUST)**。3.4.3 節の定数優先順位に基づき、動的変数式が指定された場合は期待型判定に優先して **`TH041: DynamicComponentOffsetDisallowed`**、定数式かつ型が `funits` でない場合は **`TH104: TypeMismatch`**、範囲 $[-32768, 32767]$ を超過した場合は **`TH063: BinaryFieldOverflow`** を送出する（**`TH041` ＞ `TH104` ＞ `TH063`**）。オフセットが省略された場合は $(0\text{.funits}, 0\text{.funits})$ としてエンコードされる。さらに、5.2 節・5.2.6 節の規定通り、DAG 検証後に **$O(V + E)$ のメモ化 DAG 動的計画法＋飽和チェック** によって展開・オフセット加算された**合成後バウンディングボックス座標（`xMin`, `yMin`, `xMax`, `yMax`）および変換後座標も OpenType `glyf`/`head` の `int16` 範囲 $[-32768, 32767]$ に収まらなければならず**、個別オフセットが合法であっても合成結果が $[-32768, 32767]$ を逸脱した場合はコンパイルエラー **`TH063: BinaryFieldOverflow`** を送出しなければならない (MUST)。各コンポーネントレコードの `uint16 flags` フィールドは、OpenType 1.9.1 `glyf` 複合グリフ規格および `v35`/`v40` ラスタライザ間のサブピクセル整合性・`[PreserveNativeOutlines]` 互換性を完全に決定論化するため、以下のビット単位規則に従って一意に合成しなければならない (MUST)：
   - **`ARG_1_AND_2_ARE_WORDS` (`0x0001`)**: `x ∉ [-128, 127] ∨ y ∉ [-128, 127]` のときのみ `1`（`x, y` を `int16` 出力）、双方 $[-128, 127]$ 内のときは `0`（`int8` 出力）。
   - **`ARGS_ARE_XY_VALUES` (`0x0002`)**: 常に **`1`**（オフセットは常に符号付き $(X, Y)$ 平行移動量）。
   - **`ROUND_XY_TO_GRID` (`0x0004`)**: 常に **`0`**（オフセットを整数グリッドへ丸めず、サブピクセル精度および `v35`/`v40` 間再現性・`[PreserveNativeOutlines]` を保証）。
   - **`MORE_COMPONENTS` (`0x0020`)**: 最終コンポーネント以外の先行コンポーネントにのみ **`1`**、最終コンポーネントは `0`。
   - **`WE_HAVE_INSTRUCTIONS` (`0x0100`)**: 複合グリフ自体がヒント命令列（$\text{BytecodeLen}_g > 0$；`[PreserveNativeOutlines]` や複合グリフ内の `compute` / `asm` / `prep` 復帰影計算等による命令生成を含む）を持つ場合の**最後のコンポーネントレコードにのみ必ず `1`**（先行コンポーネントおよび $\text{BytecodeLen}_g == 0$ 時は `0`）を設定し、最終コンポーネントレコード直後に `uint16 instructionLength` および該当バイトコード列を配置する（なお実務注記として、複合グリフの全コンポーネントを展開した総頂点数が `0` すなわち $\text{FlattenedPointCount}(g) == 0$ の場合、FreeType `2.12.1` 等は `WE_HAVE_INSTRUCTIONS` 付き命令列を実行せずスキップするため、`compute` / `asm` 副作用は全空白複合グリフでは実行されない；Lean 4 定理 `rc62_is_fixed_pitch_and_empty_composite_notes`）。
   - **`USE_MY_METRICS` (`0x0200`)** およびその他全フラグ（`WE_HAVE_A_SCALE` `0x0008`, `WE_HAVE_AN_X_AND_Y_SCALE` `0x0040`, `WE_HAVE_A_TWO_BY_TWO` `0x0080`, `OVERLAP_COMPOUND` `0x0400`, `SCALED_COMPONENT_OFFSET` `0x0800`, `UNSCALED_COMPONENT_OFFSET` `0x1000`, 予約ビット）: 常に **`0`**（複合グリフの水平メトリクスは 5.2.2 節の規則のみで独立決定する）。
2. **存在性検証**: 指定された子グリフ名がフォント定義内（5.2.5 節により自動合成される `".notdef"` を含む）に存在しない場合、コンパイラはエラー **`TH028: ComponentGlyphNotFound`** を送出する。
3. **有向非巡回グラフ（DAG）検証**: コンパイラは全グリフの合成依存関係を走査し、循環参照（閉路: Cycle）を検知した場合は直ちにコンパイルエラー **`TH026: CircularComposition`** を送出してビルドを中止する。
4. **直接幾何要素アクセス・`when`・`stab` の禁止と純粋計算の許容**: 複合グリフには親グリフ自身の直接輪郭（Contours）および頂点が存在しないため、`compose` を含むグリフ内において直接輪郭を要求する幾何セレクタ（`VerticalPair`, `HorizontalBar`, `Contour[i]`, `Baseline`, `CapHeight` 等）の呼び出し、**`raw_pt(...)` による頂点参照、`when (ppem)` ブロック、および `stab` 破壊ブロックの配置は全面的に禁止される (MUST NOT)**。違反時はコンパイルエラー **`TH032: GeometricSelectorsInCompositeDisallowed`** を送出する。なお、直接幾何要素を操作しない純粋計算用の変数宣言・`tape` 宣言・`compute` ブロック・`fpgm` 関数呼出は複合グリフ内でも合法的に記述・実行できる。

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
   ネイティブ `MUL[]` は $(X \times Y) / 64$（**対称四捨五入、Round half away from zero**）を計算する。コンパイラは符号付き境界判定（$-33,554,432 \le A \le 33,554,431$）による $O(1)$ 分岐を行い、大数分解の再帰呼び出しを要さず、一方のオペランドを事前に 64 倍（`<< 6`）して渡すことで $(64 X \times Y)/64$ の丸め端数をゼロとし、有効範囲において中間オーバーフローを完全に防止したコードを合成する。大数側オペランドに対しては、有効積範囲において他方が必然的に $-64 \le B \le 63$ となる性質を利用して展開する。具体的な判定および展開コードは 7.3.1 節に準拠する。
2. **スカラー整数除算 (`int / int`)**:
   ネイティブ `DIV[]`（オペコード `0x62`）はスタック引数順序（スタックトップが除数、第 2 要素が被除数）を厳守した上で $(A \times 64) / B$ を計算する。コンパイラは除数極値（$B = -2^{31}$）、除数絶対値 1（$|B| = 1$）、および被除数極値（$A = -2^{31}$）に対する早期判定および符号分離を行う **0 バックジャンプ共有 `fpgm` ヘルパ `signed_tdiv(A, B)`**（内部で小数被除数 `v > u` 早期分岐・`DIV[]` 右シフト＋単回補正および大数 31 段展開の共有ヘルパ `tdiv_pos` を呼び出し、`callDepth = 2`, `opRelPeak(/) = 4`）へ展開し、循環定義のないゼロ方向丸め商 $\operatorname{trunc}(A/B)$ を合成する。具体的なアルゴリズムは 7.3.2 節に準拠する。
3. **算術ビットシフト (`<<`, `>>`)**:
   - **シフト量の有効範囲**: 有効シフト量 $N$ は **$0 \le N \le 31$** と定義される (MUST)。定数畳み込み時に $N < 0$ または $N \ge 32$ が指定された場合はコンパイルエラー **`TH061: InvalidShiftAmount`** を送出する。動的シフト量 $N$ が与えられた場合、Safe モードでは実行時に範囲外シフトによる不正動作を防ぐガードコードを自動合成する（$N \le 0$ の場合は 0 回シフトとして元の値 $A$ を返却し、$N \ge 32$ の場合は `<<` では `0`、`>>` では符号拡張結果として $A < 0$ なら `-1` そうでなければ `0` を返却する (MUST)）。なお、`unsafe` スコープ内における範囲外シフト量の挙動は未定義動作（7.2 節）とする。
   - `A << N`: シフト量 $N$ がコンパイル時定数の場合は $N$ 回のインライン自己加算（$A + A \to \times 2 \dots$；定数 `opRelPeak = 0`）命令列へ展開され、動的変数の場合は FreeType 後方ジャンプ上限超過を防ぐため **7.3.5 節 3 項に規定する 5 段ビット選択 0 バックジャンプ共有 `fpgm` ヘルパ `shl(A, N)`**（`n >= 16, 8, 4, 2, 1` の前方 `IF[]/EIF[]` と直列 `DUP[]; ADD[];` のみ；約 `211 B`、`0` バックジャンプ、`callDepth = 1`、`funcStorage = 2`、`peak_internal = 4`、`opRelPeak(<<) = 2`）へと脱糖される（なお 64-bit `FT_Long` 環境における `1 << 31` 等の 32-bit 符号付き範囲超過は 7.2 節 7 項参照）(MUST)。
    - `A >> N`: 算術右シフト（Floor 除算 $\lfloor A / 2^N \rfloor$ 相当）として展開される。32-bit 展開の `TH111` 肥大化・FreeType `TT_RunIns` 後方ジャンプ上限（`prep` $\min(300, 100 \times \text{num\_glyphs})$ 回 / `glyf` $\min(100 \times \text{num\_glyphs}, 100+10(npts-1))$ 回）超過・および 64-bit `FT_Long` における `1 << 31` 符号不整合のすべてを回避するため、7.3.5 節に規定する負数正規化 $\sim((\sim A) \ggg N)$＋**0 バックジャンプ展開済み共有 `fpgm` ヘルパ `ashr` 呼出**へと脱糖される (MUST)。
4. **ビット単位論理演算 (`&`, `|`, `^`, `~`)**:
   TrueType VM にはスタック真偽値用の `AND[]` / `OR[]` / `NOT[]` のみが存在し、32 ビット整数ビット演算命令が存在しない。コンパイラは `TH111` バイトコード長肥大化・FreeType 後方ジャンプ上限超過（`err = 139 [0x8B]` / サイレント中断）・および 64-bit `FT_Long` VM 上での `1 << 31 = +2147483648` 符号不整合を根絶するため、7.3.5 節に規定する符号ビット `< 0` 分離・`PushConst32(-2147483648)` 正規化・31 ビット展開を実装した **0 バックジャンプ展開済み共有 `fpgm` ヘルパ `bitop` 呼出**へと展開しなければならない (MUST)（なお、単項ビット反転 `~E` については `[E]; PUSHW[0] -1; SWAP[]; SUB[];`［`unaryOpRelPeak(~) = 1`、追加 Storage `0`、`-(-2^31)` オーバーフローなし］により全 32-bit 符号付き整数域 $[-2^{31}, 2^{31}-1]$ 上で 1 ステップ・無溢れで算出可能である）。
5. **剰余 (`A % B`)**:
   商のゼロ方向切り捨て（3.4.1 節）に基づき、$A - \operatorname{int\_div}(A, B) \times B$ を計算する **0 バックジャンプ共有 `fpgm` ヘルパ `signed_mod(A, B)`**（内部で `tdiv_pos` を呼び出し、`callDepth = 2`, `opRelPeak(%) = 5`）へと脱糖される。ただし、**$|B| = 1$（$B = 1$ または $B = -1$）の場合は、$\operatorname{int\_div}(-2^{31}, -1)$ の飽和クランプによる誤差（$-1$ 残留）を防止するため、早期判定により常に `0` を返却する (MUST)**（7.3.2 節 1 項参照）。

### 5.6 unsafe 機構と破壊エンジンの意味論

#### 5.6.1 UnsafeFlags の完全検証と権限要求規則
指定可能なフラグは `IgnoreDof`, `RawPoints`, `AllowStackGlitch`, `AllowCorruptor` の 4 種に限定され、未知のフラグが渡された場合はコンパイルエラー **`TH012: UnknownUnsafeFlag`** を送出する。各フラグの適用権限および継承規則は以下の通りである：
- **`IgnoreDof`**: グリフ宣言の `unsafe(IgnoreDof)` に付与された場合、当該グリフに対する DoF 静的検証（`TH002`）を免除する。
- **`RawPoints`**: `raw_pt(point_index)` の呼び出しを認可する（未指定時は **`TH007: UnsafeRawPointsRequired`**）。
- **`AllowStackGlitch`**: `asm { ... }` ブロックの記述、および `stab` ブロック内における `inject_bytecode_glitch = true;` の指定に必須（未指定時は **`TH048: UnsafeStackGlitchRequired`**）。
- **`AllowCorruptor`**: `stab { ... }` ブロックの記述に必須（未指定時は **`TH047: UnsafeCorruptorRequired`**）。

**レキシカル継承規則**: 外側の `GlyphDecl` の `unsafe(...)` 修飾子、または外側の `unsafe(...)` ブロックで付与されたすべてのフラグは、その内部に配置されたブロック（フラグを省略した内側 `unsafe { ... }` ブロック、またはグリフ直下の `stab { ... }` / `asm { ... }` 等）へレキシカルにそのまま継承される (MUST)。引数を省略した `unsafe { ... }` ブロック自体が新たに特権フラグを追加付与することはなく、外側スコープから継承されないフラグは依然として無効であり、動的ゼロ除算ガード（5.5.7 節）、動的 `tape` 境界クランプ（3.3 節）、および動的シフト範囲ガード（5.5.8 節）の安全機構の省略のみが追加有効化される。

#### 5.6.2 Stab (Corruptor) エンジンの配置制約と決定論的数理仕様
1. **配置制約およびプロパティ検証**:
   - `stab { ... }` ブロックは、単純グリフ（`compose` を含まない）の直下（`GlyphMember`）、または単純グリフ直下から `compute`・制御構文（`if`, `else`, `while`, `for`）を介さずに到達可能な任意段数ネストした非制御的 `unsafe` ブロック連鎖の直下でのみ宣言可能であり（`AllowCorruptor` の継承・指定が必須、未指定時は **`TH047: UnsafeCorruptorRequired`**）、1 グリフにつき最大 1 つまで許可される (MUST)。
   - 不正な `stab` 配置に関する診断は以下の決定的優先順位で判定・送出する (MUST)：`prep` または `fpgm` 内（配下の `if`/`else`/`while`/`for`/`unsafe` 内を含む）は **`TH022: GeometricOpInPrepDisallowed`** ＞ 複合グリフ（`compose`）内は **`TH032: GeometricSelectorsInCompositeDisallowed`** ＞ `compute` ブロック・制御構文（`if`, `else`, `while`, `for`）直下またはそれらの内側の `unsafe` ブロック内および同一グリフ内複数配置は **`TH046: InvalidStabPlacement`** ＞ 権限フラグ欠如は **`TH047: UnsafeCorruptorRequired`**。なお、4.3 節の通り `ComputeMember` / `Block` は構文上 `StabBlock` を受理するため、`if (...) { stab { ... } }` のような制御構文直下への配置も `TH001` ではなく確実に **`TH046`** として診断される。
   - **`interval` プロパティは必須**であり、省略された場合はコンパイルエラー **`TH053: MissingRequiredProperty`** を送出する。右辺式は正のコンパイル時定数 `frames` 型式（$k \ge 1\text{.frames}$）でなければならず、3.4.3 節の定数優先順位に従い、動的式の場合は期待型判定に優先して **`TH044: ConstantExpressionRequired`**、定数式かつ型不一致時は **`TH104: TypeMismatch`**、$k \le 0\text{.frames}$ の場合は **`TH052: InvalidStabInterval`** を送出する（**`TH044` ＞ `TH104` ＞ `TH052`**）。
   - **`inject_bytecode_glitch` プロパティの定数真偽値検証**: 4.4 節 EBNF により一般の式 `Expr` を受理し、右辺式はコンパイル時定数の `bool` 型式でなければならない (MUST)。3.4.3 節の定数優先順位に従い、動的式（`ppem`・`val` 変数・`Tokens.val_*` 等）の場合は期待型判定に優先して **`TH044: ConstantExpressionRequired`**、定数式かつ型が `bool` でない場合は **`TH104: TypeMismatch`** を送出し（**`TH044` ＞ `TH104`**）、`true` と評価された場合は `AllowStackGlitch` が必須となる（未指定時は **`TH048: UnsafeStackGlitchRequired`**）。
   - 省略可能プロパティのデフォルト値は `select = All`, `stepping = Discrete`, `inject_bytecode_glitch = false`, `displacement { default = 0.px; exceptions = {}; }` とする。
   - `stab` ブロック内および `displacement` ブロック内の同一プロパティの重複記述は **`TH050: DuplicateDeclaration`** を送出する。
2. **ホスト時間レジスタ・ステップ番号・オーバーフロー安全ユークリッド位相**:
   時間 $t$ は Storage Area スロット 0（`STORAGE_HOST_TIME`）から取得される（ホスト環境から値が書き込まれない標準ラスタライザ上では、Storage Area の初期ゼロ値により決定論的に $t = 0$ すなわちステップ $s = 0$ として動作する）。
   フレーム間隔 $k \ge 1$ に対し、$t = -2,147,483,648$ 近傍での $s \cdot k$ 乗算オーバーフローを回避しつつ、負時刻 $t < 0$ においても周期および補間方向の一貫性を保つため、除算商 $q = \operatorname{trunc}(t / k)$ および剰余 $r_{\text{trunc}} = t \bmod k$（$-k < r_{\text{trunc}} < k$）を用いて 32 ビット安全な離散ステップ番号 $s$ および非負ユークリッド剰余 $r_t$ を算出する (MUST)：
   $$(s, \ r_t) = \begin{cases} (q, \ r_{\text{trunc}}) & (r_{\text{trunc}} \ge 0) \\ (q - 1, \ r_{\text{trunc}} + k) & (r_{\text{trunc}} < 0) \end{cases}$$
   このとき常に $0 \le r_t < k$ および $\alpha = r_t / k \in [0.0, 1.0)$ が 32 ビット符号付き整数範囲内で絶対にオーバーフローなく成立する（なお $t = -2^{31}$ かつ $k = 1$ のときは $r_{\text{trunc}} = 0$ ゆえ $s = -2^{31}$ となり $q - 1$ には進まない）。
3. **32-bit Lehmer RNG (Park-Miller LCG, Schrage 法) とステップ依存シード**:
   すべての環境で中間積オーバーフローおよびゼロ除算なく同一の破壊パターンを再現し、かつ `interval = k.frames` 期間中の乱数不変性とステップ間連続性を保証するため、生の時刻 $t$ ではなく **離散ステップ番号 $n \in \{s, s+1\}$** を用いて以下の Schrage 法数理モデルを展開する (MUST)。
   ※なお、$k = 1$ の場合および `stepping = Discrete` の場合は $n = s$ のみを使用し、次ステップ $s+1$ は計算しない（これにより $t = 2^{31}-1$ かつ $k = 1$ でも $s+1$ オーバーフローが生じず、また $k \ge 2$ のときは $s \le 1073741823$ ゆえ $s+1$ も常に 32 ビット範囲内に収まる）。
   乗数定数 $a = 16807$、法 $m = 2147483647$、商定数 $q = \lfloor m / a \rfloor = 127773$、剰余定数 $r = m \pmod a = 2836$ に対し、シード $X_0(n)$ は 5.2.5 節 1 項で決定された $\text{GlyphID}$ と素数 $K = 32749$ によるハッシュ乗算（積の上限 $65535 \times 32749 = 2,146,205,715 < 2^{31}-1$）を経て、**必ず $[1, 2147483646]$ の閉区間へ正規化** される：
   $$H(n) = (n \oplus (\text{GlyphID} \times 32749)) \ \& \ \text{0x7FFFFFFF}$$
   $$X_0(n) = (H(n) \pmod{2147483646}) + 1$$
   各ステップの遷移を 32 ビット符号付き整数の限界内で安全に計算する：
   $$X_{j+1} = a(X_j \pmod q) - r\lfloor X_j / q \rfloor, \qquad \text{if } X_{j+1} < 0 \text{ then } X_{j+1} = X_{j+1} + m$$
   ステップ $n$ における乱数消費手順および **`select = All` 16 倍ループアンロール規範** は以下の通り厳密固定される (MUST)：
   - `select = RandomSinglePoint` のとき：輪郭点が存在する場合（$P = \text{TotalGlyphPoints} > 0$）、$X_1(n)$ を用いて対象点 $\text{target\_point} = X_1(n) \pmod P$ を選択し、当該点の変位計算用に必ず 2 個の乱数 $(U_x, U_y) = (X_2(n), X_3(n))$ を消費する（$P = 0$ の空グリフではスキップ）。
    - `select = All` のとき：すべての頂点 $i = 0, 1, \dots, P-1$ に対し、$d_i$ やマスクの有無に関わらず頂点番号順に毎回必ず 2 個の乱数 $(U_x(i), U_y(i)) = (X_{2i+2}(n), X_{2i+3}(n))$ を消費する（なお $X_1(n)$ はシードウォームアップとして消費し、統一式 $X_{2i+2}(n), X_{2i+3}(n)$ に揃える）。**このとき、FreeType `TT_RunIns` の後方ジャンプ上限およびインライン展開による `TH111` 超過（16 倍アンロール内で `lerp32` をインライン化すると `32 × ~2,029 B = 64,928 B` となり `65,535 B` 上限を直撃）を回避するため、コンパイラは `select = All` の頂点反復ループを必ず 16 倍アンロール（1 回のループ反復につき最大 16 頂点分の処理を直列実行し、残り頂点は端数ガードまたは非ループ分岐で処理；総後方ジャンプ数 $\lceil P / 16 \rceil$ 回）し、かつループ内で呼び出す `tdiv_pos`（`u <= 33,554,431` `DIV[]` 高速パス）・`signed_tdiv`・`signed_mod`・`schrage`・`mod_mul_div`・`lerp32`・`bitop` にはすべて 7.3 節の 0 バックジャンプ展開済み共有 `fpgm` ヘルパを使用しなければならない (MUST)**。
      - **実機 FreeType 二重上限（後方ジャンプ上限 vs 総命令数上限）に関する規範注記**（`rc59` の「`P = 500 Continuous` が `err = 0` で完走する」記述は総命令数上限の見落としにつき `rc60` で撤回・是正）：① **後方ジャンプ上限**については 16 倍アンロールにより $\lceil P / 16 \rceil \le \min(100 \times \text{num\_glyphs}, \ 100 + 10 \times (npts - 1))$ を満たす範囲（$\text{num\_glyphs} = 1$ のとき上限 `100` 回で $P \le 1,600$、$\text{num\_glyphs} \ge 2$ かつ $npts \ge 11$ のとき上限 `200` 回で $P \le 3,200$、$\text{num\_glyphs} \ge 3$ かつ $npts \ge 21$ のとき上限 `300` 回で $P \le 4,800$）まで適合し、上限超過で停止する。② **総命令実行数上限**（約 `1,000,000` 命令）により、FreeType 6.18.3 実測の単一グリフ完走上限は **`Discrete (k = 10)` で $\max P \approx 143$（最適化展開 `~204`）**、**`Continuous (k = 10)` で $\max P \approx 54$（最適化展開 `~82`）**、**`Continuous (k = 10^9 + 7)` で $\max P \approx 20$（最適化展開 `~36`）** となる。上限超過時は `FT_LOAD_PEDANTIC (0x80)` でエラー `139 (0x8B)`、`FT_LOAD_DEFAULT (0x00)` ではエラー `0` のまま途中打ち切り（例：`P = 500` `Continuous (k = 10)` では先頭約 54 頂点のみ移動して終了）となるため、多頂点グリフには `select = RandomSinglePoint` または上記頂点数以下での運用を推奨する（Lean 4 定理 `rc60_helper_suite_size_and_peak_table_sound`, `rc62_freetype_num_glyphs_jump_and_loopcall_caps` 参照）。
4. **スカラー変位の 2 次元ベクトル射影モデル（32-bit 安全振幅計算）**:
   ステップ $n$ における頂点 $i$ の目標変位ベクトル $\vec{D}_n(i) = (D_{n,x}(i), D_{n,y}(i))$（26.6 固定小数点値）は、以下のように決定論的に導出される (MUST)：
   - 頂点 $i$ が `select` 対象に含まれない場合（`RandomSinglePoint` における非選択頂点）、$\vec{D}_n(i) = (0, 0)$。
   - 対象頂点 $i$ について、`exceptions` 内のセレクタに合致すればその指定振幅 $d_i \in \text{px}$（記述順先勝ちとし、同一頂点に複数例外が重複した場合は警告 **`TH203: OverConstrained`** を送出）、いずれにも合致しなければ `default` の振幅 $d_i$ を採用する。
   - $d_i = 0\text{.px}$ の場合は $\vec{D}_n(i) = (0, 0)$。
   - $d_i \ne 0\text{.px}$ の場合は、$d_i = -2,147,483,648$ および $M = |d_i| = 2,147,483,647$ の 32 ビットオーバーフロー（`|-2^31|` や `M + 1`）を回避するため、$(U_x - 1) \in [0, 2147483645]$ を用いて以下の通り符号および成分量を生成する：
     $$\sigma_x = \begin{cases} +1 & (U_x \bmod 2 == 0) \\ -1 & (U_x \bmod 2 == 1) \end{cases}, \qquad \sigma_y = \begin{cases} +1 & (U_y \bmod 2 == 0) \\ -1 & (U_y \bmod 2 == 1) \end{cases}$$
     - $-2,147,483,646 \le d_i \le 2,147,483,646$（$|d_i| < 2,147,483,647$ かつ $d_i \ne 0$）のとき：$M = |d_i| \le 2,147,483,646$ ゆえ $M + 1 \le 2,147,483,647$ がオーバーフローせず成立するため、$\text{mag}_x = (U_x - 1) \bmod (M + 1)$、$\Delta_x = \sigma_x \cdot \operatorname{sgn}(d_i) \cdot \text{mag}_x$（$\Delta_y$ も $U_y$ により同様）。
     - $d_i = 2,147,483,647$ または $d_i \le -2,147,483,647$（すなわち $d_i \in \{2,147,483,647, \ -2,147,483,647, \ -2,147,483,648\}$、$|d_i| \ge 2,147,483,647$）のとき：$U_x - 1 \le 2,147,483,645 < |d_i|$ であり常に振幅範囲内に収まるため、剰余演算を省略して $\text{mag}_x = U_x - 1$ とし、$\Delta_x = \sigma_x \cdot \operatorname{sgn}(d_i) \cdot \text{mag}_x$ とする（これにより $d_i = -2,147,483,647$ における $M + 1 = 2,147,483,648$ オーバーフローおよび `|-2^31|` オーバーフローの双方が原理的に根絶される；Lean 4 定理 `stabAmpSafe_int32_safe` により証明済み）。
   - 当該振幅 $d_i$ の適用元が `exceptions` 内の認可済み変位ターゲットのうち固有方向軸を持つセレクタ（水平 `EdgeRef` または `Extremes.Top`/`Bottom` $\to Y$ 軸のみ；垂直 `EdgeRef` または `Extremes.Left`/`Right` $\to X$ 軸のみ）である場合は非該当軸の成分を $0$ にマスクする。`default` 適用頂点および無軸 `raw_pt` 例外の場合は $(\Delta_x, \Delta_y)$ の両軸成分をそのまま $\vec{D}_n(i)$ とする。
5. **`stepping = Discrete` / `Continuous` の線形補間（Lerp）数理**:
   - `stepping = Discrete` の場合：各頂点 $i$ に適用される変位は $\vec{D}(i, t) = \vec{D}_s(i)$ である。
   - `stepping = Continuous` の場合：$r_t = 0$ のときは $\vec{D}(i, t) = \vec{D}_s(i)$、$r_t > 0$（必然的に $k \ge 2$）のときは `select = All` および `RandomSinglePoint` の双方を統一的に扱い、全頂点 $i$ についてステップ $s$ の変位場 $\vec{D}_s(i)$ と次ステップ $s+1$ の変位場 $\vec{D}_{s+1}(i)$ から以下の数学的定義に従い 32 ビット安全演算で決定論的に補間算出する (MUST)：
     $$\vec{D}(i, t) = \operatorname{round}\left( \frac{(k - r_t)\vec{D}_s(i) + r_t \vec{D}_{s+1}(i)}{k} \right)$$
     ここで $\operatorname{round}(a / k)$ は対称四捨五入 $\operatorname{sgn}(a) \lfloor (|a| + k/2) / k \rfloor$（$a/k$ の小数部がちょうど $0.5$ のときゼロから遠い整数へ丸める）を意味する。
     $(k - r_t)\vec{D}_s(i) + r_t \vec{D}_{s+1}(i)$ は $k$ や $|\vec{D}|$ が大きい場合に 32 ビット中間積オーバーフローを起こすため、コンパイラは **7.3.3 節の規範的 32-bit 安全線形補間アルゴリズムを実装した 0 バックジャンプ展開済み共有 `fpgm` ヘルパ `lerp32(D0, D1, r_t, k)`**（内部で `tdiv_pos` / `mod_mul_div` を呼び出し、`callDepth = 3`；16 倍アンロール内でのインライン展開肥大化による `TH111` 超過を防止）を呼び出し、中間オーバーフローも後方ジャンプ蓄積も一切発生させない商・剰余分解＋倍々モジュラ乗算を実行しなければならない (MUST)（総命令数上限に伴う頂点数目安は上記 3 項参照）。
6. **`displacement` プロパティのターゲット限定・型検査規則**:
   `displacement` プロパティの `default = Expr;` および `exceptions` の各 `PostfixExpr => Expr` の右辺式は、**コンパイル時定数の `px` 型式でなければならない (MUST)**。さらに、`exceptions` の左辺（`PostfixExpr`）として指定可能な対象は、3.6 節で頂点変位の直接適用先として定義された**具象変位ターゲットセレクタ（`EdgeRef` 型および `PointRef` 型）のみに厳格に限定される (MUST)**。**`StemPair`, `VerticalStemPair`, `HorizontalStemPair`, 抽象型 `Selector`, `TokenRef`, トポロジー中間エンティティ（`VerticalPair`, `HorizontalBar`, `Contour[i]`, `Contour[i].Extremes`, `StemPair.Width`, `StemPair.Height`, `Tokens`）, 幾何操作メソッド適用結果（`raw_pt(0).AlignToGrid()` や `raw_pt(0).ShiftX(1.px)` 等の `void` 式を含む）, および非セレクタ型式（スカラー値・`tape`・関数等）を `exceptions` の左辺に指定することは禁止され**（ペア全体を変位例外対象とする場合は `.Outer`, `.Inner`, `.Left`, `.Right`, `.Top`, `.Bottom` 等により明示的に `EdgeRef` を指定すること）、違反時は **`TH007`（`RawPoints` 欠如）より優先して**コンパイルエラー **`TH014: InapplicableSelectorMethod`** を送出する（すなわち 6.3 節の優先規則と完全に整合し、構文・未定義識別子エラー［`TH005` 未知トークン / `TH004` 存在しないセレクタ / `TH059` 等］を除いた左辺検証のエラー優先順位は **`TH014` ＞ `TH007`（正当な `PointRef` 単独指定 `raw_pt(...)` における `unsafe(RawPoints)` 欠如） ＞ `TH044` ＞ `TH104`** とする；なお右辺式評価に対しては 3.4.3 節の定数優先順位に従い動的変数の指定時は **`TH044: ConstantExpressionRequired`**、定数式かつ型が異なる場合は **`TH104: TypeMismatch`** を送出する）。
7. **グリッチバイトコード注入順序および決定的生成仕様**:
   `inject_bytecode_glitch = true`（`AllowStackGlitch` 必須、未指定時は **`TH048: UnsafeStackGlitchRequired`**）による命令列は、**Phase 7（IUP 補間完了直後）**の末尾命令列として以下の通り決定論的に生成・挿入される (MUST)：
   - 当該グリフの物理輪郭頂点数 $P = \text{TotalGlyphPoints} == 0$（空白グリフ等）の場合：Zone 1 頂点が存在しないため 0 バイト（無出力、スタック増加 0）。
   - $P > 0$ の場合：5.2.5 節 1 項で決定された `GlyphID` から算出される対象頂点番号 $p_g = (\text{GlyphID} \times 32749) \bmod P$（必然的に $0 \le p_g \le 65534$）およびサブピクセル摂動量 $\delta_g = ((\text{GlyphID} \bmod 7) + 1) \times (-1)^{\text{GlyphID} \bmod 2}$（26.6 単位で $\pm 1 \sim \pm 7$）に対し、直列に以下を出力する：
     1. 作用軸設定：`GlyphID % 2 == 0` なら `SVTCA[0]`（`0x00`、1 バイト）、そうでなければ `SVTCA[1]`（`0x01`、1 バイト）。
     2. 頂点番号プッシュ：5.5.3 節 6 項の符号拡張回避規則に従い $p_g$ をプッシュ（$p_g \le 255$ なら `PUSHB[0] p_g` [2 バイト]、$256 \le p_g \le 32767$ なら `PUSHW[0] p_g` [3 バイト]、$32768 \le p_g \le 65534$ なら `PUSHW[0] 32767; PUSHW[0] (p_g - 32767); ADD[];` [7 バイト]）。
     3. 変位量プッシュ：$\delta_g > 0$ なら `PUSHB[0] delta_g`（2 バイト）、$\delta_g < 0$ なら `PUSHW[0] delta_g`（3 バイト）。
     4. 移動実行：`SHPIX[]`（`0x38`、1 バイト；5.3 節 3 項・5.5.3 節 8 項・5.5.4 節 2 項の物理復元により保証された `loop = 1`・`ZP2 = 1` を使用し、追加 Zone 0 ポイント 0・追加 Storage 0）。
   これにより、$0 \le p_g \le 65534$ の全域で 3 要素合成が不要であるため、全コンパイラでバイトコード長増加量（$6 \sim 12$ バイト、$\text{BytecodeLen}_g$ / `TH111` 算入）および同時スタック深度ピーク増加量（**最大 2 要素**；$P > 0$ のとき常に 2 要素、$P = 0$ のとき 0 要素、`MaxExprStackDepth` / `TH102` 算入）が完全に一致する。

---

## 6. 組み込み機能と標準環境 (Built-in Features & Runtime)

### 6.1 組み込みトポロジーセレクタ (Built-in Selectors)
- `VerticalPair.Leftmost`: $X$ 座標最小の垂直ステムペア（`VerticalStemPair` 型）。対向するほぼ垂直な線分ペア（基準角許容 $|\Delta x| \le 0.25 |\Delta y|$ 相当のイタリック傾き・曲線接線エクストリーマを含む解析が標準推奨だが、イタリック斜線や純曲線に対する抽出しきい値は処理系定義［7.2 節 10 項］とする）のうち最小 $X$ 側の対を選択する。適合要素がない場合は **`TH004: UndefinedSelector`** を送出（該当時は `Contour[i].Extremes` または `unsafe(RawPoints)` の `raw_pt(...)` へフォールバックすること）。
- `VerticalPair.Rightmost`: $X$ 座標最大の垂直ステムペア（`VerticalStemPair` 型）。上記同様に最大 $X$ 側の対を選択し、適合要素がない場合は **`TH004: UndefinedSelector`** を送出（なお単一垂直ステム字形 `I, l, 1, T, f, i, j, r, t` で `Leftmost` と `Rightmost` が完全に同一の物理ステムペアへ解決される場合、双方への同一静的拘束は 3.6 節の通り冪等扱いとなり `TH203` を送出しない）。
- `HorizontalBar.Middle`: グリフ垂直中央帯（全高 $y_{\min}$〜$y_{\max}$ の 15%〜85% 帯域）におけるほぼ水平な対向バー（`HorizontalStemPair` 型；許容しきい値は処理系定義［7.2 節 10 項］）。適合要素がない場合は **`TH004: UndefinedSelector`** を送出。
- `Baseline`: $Y \in [-20\text{.funits}, \ +20\text{.funits}]$（`unitsPerEm = 2048` の $\pm 1\%$ 近傍帯域）に位置する下側境界の水平アライメント実頂点群（水平 `EdgeRef` 型）。グリフ内に適合する実頂点が存在しない場合は **`TH004: UndefinedSelector`** を送出（実務注記：`C, G, O, Q, 0, 8, 9` 等の円弧オーバーシュートは一般的な 2048 UPEM 書体でベースライン／キャップハイトを約 `21〜29 funits` 超えて $\pm 20\text{.funits}$ 帯域から外れる場合があるため、該当字形や複数輪郭カウンター・`i, j` のドット等で `TH004` / `TH002` となる場合は `Contour[i].Extremes.*`、`unsafe(RawPoints)` の `raw_pt(...)`、または `unsafe(IgnoreDof)` を使用する）。
- `CapHeight`: `'H'`（`U+0048`）に輪郭ありグリフが存在する場合はその展開後 $y_{\max}$（輪郭あり時は `OS/2.sCapHeight` と同値；$y_{\max} == 0$ の平坦な輪郭ありグリフを含む）、`'H'` が不在または空白グリフ（輪郭を持たない場合）である場合はフォント全体 `head.yMax` を代替基準とし、その $\pm 20\text{.funits}$ 近傍帯域に位置する上側境界の水平アライメント実頂点群（水平 `EdgeRef` 型）を選択する。グリフ内に適合する実頂点が存在しない場合は **`TH004: UndefinedSelector`** を送出（実務上の注意：上記円弧オーバーシュート超過に加え、308 書体調査でも 249 書体のように非ラテン文字中心で `'H'` を持たないフォントや高い合字・結合記号を含むフォントでは、`head.yMax` が発音記号等の最上端に一致し通常大文字高より 1.53〜3.27 倍程度高くなる場合があるため、非ラテン書体や大上端拡張字形で特定の輪郭上端を狙う場合は `Contour[i].Extremes.Top` または `unsafe(RawPoints)` の `raw_pt(...)` を使用すること）。
- `Contour[i].Extremes.(Top|Bottom|Left|Right)`: 輪郭 $i$ における On-curve 優先の極値点（`PointRef` 型；該当極値座標をとる On-curve 頂点が存在しない全点 Off-curve 輪郭では Off-curve 極値点へフォールバックし、極値タイ発生時は輪郭内の最小頂点番号を選択、1 点のみの単点輪郭では 4 方向すべてが当該単一点を指す）。輪郭インデックス $i$ は 0 以上のコンパイル時定数 `int` でなければならず、3.4.3 節の定数優先順位に従い、動的変数が指定された場合は期待型判定に優先して **`TH044: ConstantExpressionRequired`**、定数式かつ型が異なる場合は **`TH104: TypeMismatch`**、インデックスが範囲 $[0, \text{ContourCount}-1]$ を逸脱した場合（負数または輪郭総数以上）は **`TH108: ContourIndexOutOfBounds`** を送出する（**`TH044` ＞ `TH104` ＞ `TH108`**）。

### 6.2 組み込み環境変数 (Built-in Identifiers)
- **`ppem`**: 現在のレンダリング解像度（整数ピクセル値）。式中では読み取り専用の `int` 型スカラーとして評価され、TrueType VM 命令 **`MPPEM[]`** へと決定論的に脱糖される。

### 6.3 組み込み関数 (Built-in Functions)
- **`raw_pt(point_index: int) -> PointRef`**:
  物理頂点インデックス番号 `point_index` を直接指定して `PointRef` を取得する低級関数。
  コンテキストおよび権限検証は **`TH022`（`prep`/`fpgm`/`tokens`/`metrics`/`kerning` 内） ＞ `TH032`（複合グリフ `compose` 内） ＞ `TH056`（`compute`/制御構文内の静的幾何操作メソッド呼び出し） ＞ `TH014`（`WhenAction` 内の非変位メソッド呼び出し） ＞ `TH007: UnsafeRawPointsRequired`（単純グリフ内で `unsafe(RawPoints)` 欠如） ＞ `TH008`（`raw_pt(0) = 1;` 等の非左辺値代入時） / `TH027`（単独文記述時）** の優先順で適用される (MUST)。
  権限条件を満たす場合の引数検証として、`point_index` はコンパイル時定数の `int` 式でなければならず（3.2.2 節・3.4.3 節）、引数の個数が 1 ではない場合は **`TH016: ArgumentCountMismatch`**、1 引数かつ動的変数が渡された場合は期待型判定に優先して **`TH044: ConstantExpressionRequired`**、定数式かつ引数の型が `int` でない場合は **`TH104: TypeMismatch`** を送出する（**`TH016` ＞ `TH044` ＞ `TH104`**）（なお、`point_index < 0` または `point_index ≥ TotalGlyphPoints`［65,535 超を含む］が指定された場合は 5.3 節の通り DoF 拘束には算入されず、7.2 節 4 項の未定義動作として 5.5.3 節 6 項の符号対応 `PUSH` を用いて出力される）。

---

## 7. 付録 (Appendices)

### 7.1 診断コード規約 (Diagnostic Code Registry)
本言語の診断コードは、フロントエンド構文解析・静的意味解析において検出されるエラー（`TH001`〜`TH099`）と、型システム違反・定数算術検査および TrueType VM / OpenType 物理リソース上限に起因するコンパイル時エラー（`TH100`〜`TH199`）、およびレンダリング品質上の警告（`TH200`〜`TH299`）に決定論的に分類・管理される。

#### 7.1.1 構文・静的意味解析エラー (`TH001`〜`TH099`: Fatal)
| コード | 名称 | 説明 |
| :--- | :--- | :--- |
| **`TH001`** | SyntaxError | 構文のパース失敗、不正トークン・未知属性・不正列挙値、または不正なUnicodeエスケープ |
| **`TH002`** | UnresolvedDoF | 幾何軸上に実輪郭の拘束アンカーが存在せず位置が一意に決定不能 |
| **`TH004`** | UndefinedSelector | 指定されたトポロジー要素がグリフ内に存在しない |
| **`TH005`** | UndefinedToken | デザイントークン名前空間内に存在しない識別子、または `tokens` 内の後方・循環参照 |
| **`TH007`** | UnsafeRawPointsRequired | `raw_pt` の使用に `unsafe(RawPoints)` が未指定 |
| **`TH008`** | InvalidLValue | 代入式の左辺に代入不可能な式（`tape.length` 等）を指定 |
| **`TH009`** | ReassignmentToVal | `val` で宣言された不変変数への再代入 |
| **`TH010`** | UndefinedVariable | スコープ内に存在しない変数識別子の参照 |
| **`TH011`** | DuplicateIdentifier | スコープ内での重複宣言・シャドーイング、`tokens` 内重複、トップレベル名前衝突、または保護識別子再定義 |
| **`TH012`** | UnknownUnsafeFlag | `unsafe(...)` に無効なフラグ識別子が指定された |
| **`TH013`** | BreakContinueOutsideLoop | `break` または `continue` がループ外で使用された |
| **`TH014`** | InapplicableSelectorMethod | セレクタ型に不適合な操作・軸不整合アクセス、`stab` 例外左辺への非 `EdgeRef`/`PointRef` 型指定、または中間セレクタエンティティの単独値評価 |
| **`TH015`** | ReturnOutsideFunction | `return` 文が `fn` ブロック外で使用された |
| **`TH016`** | ArgumentCountMismatch | 関数呼び出し時の引数の個数がシグネチャと一致しない |
| **`TH017`** | ReturnTypeMismatch | 関数の `return` 式の型が戻り値型と一致しない |
| **`TH018`** | DuplicateFunction | `fpgm` 内で同名の関数が重複して宣言された |
| **`TH019`** | RecursionDisallowed | 関数が直接的または間接的に再帰呼び出しを行っている |
| **`TH020`** | MissingReturn | 戻り値型を持つ関数で全制御パスが構文上 return で終端していない |
| **`TH021`** | InvalidReturnValue | void 関数での値返却、または非 void 関数での式なし return |
| **`TH022`** | GeometricOpInPrepDisallowed | `prep`・`fpgm`・トップレベル定数宣言内での幾何ハンドル型・幾何操作・頂点変位・`when`・`stab` の使用 |
| **`TH023`** | RelationalTypeMismatch | 異なる単位型間の比較、`bool` への順序比較、または `bool` と整数との比較演算 |
| **`TH024`** | UnaryTypeMismatch | 型に対して無効な単項演算子の適用 |
| **`TH025`** | IndexOutOfBounds | コンパイル時定数インデックスが `tape<T, N>` の範囲 $[0, N-1]$ を逸脱 |
| **`TH026`** | CircularComposition | `compose(...)` によるグリフ合成の循環参照（閉路）を検出 |
| **`TH027`** | InvalidExpressionStatement | 呼び出しまたは副作用を伴わない式（単独変数、算術式、`raw_pt` 単独等）を文として記述 |
| **`TH028`** | ComponentGlyphNotFound | `compose(...)` で指定されたコンポーネントグリフ名がフォント内に存在しない |
| **`TH029`** | InvalidFloatLiteral | 単位サフィックス（`.px`）を伴わない独立した浮動小数点または非 `.px` 小数リテラルの使用 |
| **`TH030`** | InvalidAttributeArg | `Render` 属性に未知・重複のパラメータ名または不正な型の値を指定 |
| **`TH031`** | InvalidTapeLength | `tape<T, N>` の長さ $N$ に 0 以下または 65,534 超の整数を指定 |
| **`TH032`** | GeometricSelectorsInCompositeDisallowed | 複合グリフ（`compose`）内で直接輪郭セレクタ、`raw_pt`、`when`、または `stab` を使用 |
| **`TH033`** | KerningGlyphNotFound | `kerning` ペアに指定されたグリフ名がフォント定義内に存在しない |
| **`TH034`** | UnterminatedComment | 複数行コメント `/*` が閉じられないままファイル終端（EOF）に到達 |
| **`TH036`** | ConstTokenInCvtContext | `const` 宣言されたトークンを CVT を要求する幾何ルールや `TokenRef` 束縛に指定 |
| **`TH038`** | InvalidZeroComparison | 非ゼロまたは非リテラル `0` のスカラー整数式と単位型との比較演算 |
| **`TH039`** | DuplicateRenderAttribute | トップレベルにおいて `[Render(...)]` 属性が複数回宣言された |
| **`TH040`** | DuplicateUnicodeMapping | 同一 Unicode コードポイントへの重複したグリフマッピングを検出 |
| **`TH041`** | DynamicComponentOffsetDisallowed | 複合グリフオフセットに動的変数を指定（定数式違反） |
| **`TH042`** | MetricsGlyphNotFound | `metrics` ブロックに指定されたグリフ名がフォント定義内に存在しない |
| **`TH043`** | InvalidGlyphNameLength | グリフ名（または `post` 正規化後 ASCII 名称）のバイト長が 0 または 63 バイト超過 |
| **`TH044`** | ConstantExpressionRequired | 定数式が要求される箇所（静的テーブル宣言、輪郭・`raw_pt` インデックス、`when` 変位等）に動的変数を指定 |
| **`TH045`** | InvalidTapeDeclarationScope | ネストした制御ブロック・`unsafe` ブロック・関数内など不正なスコープでの tape 宣言 |
| **`TH046`** | InvalidStabPlacement | `compute` や制御構文内など不正位置への `stab` 配置、または単一グリフ内複数 `stab` 宣言 |
| **`TH047`** | UnsafeCorruptorRequired | `stab` ブロックの使用に `unsafe(AllowCorruptor)` が未指定 |
| **`TH048`** | UnsafeStackGlitchRequired | `asm` ブロックまたは `inject_bytecode_glitch = true` に `unsafe(AllowStackGlitch)` が未指定 |
| **`TH049`** | IntegerOverflow | リテラル範囲超過、または定数畳み込み時の 32 ビット符号付き整数／26.6 オーバーフロー |
| **`TH050`** | DuplicateDeclaration | トップレベル各ブロック、同一 `metrics`/`glyph`/`post` 名、単一 `metrics` 属性、`kerning` ペア、同一グリフ `compose`、または `stab` プロパティの重複 |
| **`TH051`** | UnknownType | 変数宣言や `cast<T>` 等に言語仕様に存在しない未知の型名を指定 |
| **`TH052`** | InvalidStabInterval | `stab` の `interval` に 0 以下（$\le 0\text{.frames}$）の値を指定 |
| **`TH053`** | MissingRequiredProperty | `stab` ブロック等の必須プロパティ（`interval` 等）が欠落 |
| **`TH054`** | NonStorableType | 実行時可変変数（`var`）に格納不可能なコンパイル時幾何ハンドル型を指定 |
| **`TH055`** | UnconstrainedReferencePoint | `InterpolateBetween(p1, p2)` の基準点 `p1`/`p2` が未拘束、または `raw_pt` の共通拘束軸が空 |
| **`TH056`** | StaticGeometricOpInComputeDisallowed | `compute` または制御構文内で静的幾何拘束操作（`AlignToGrid`, `ConstrainTo`, `InterpolateBetween`）または `when (ppem)` ブロックを記述 |
| **`TH057`** | UndefinedFunction | 宣言されていない未定義の関数識別子の呼び出し |
| **`TH058`** | FunctionAsValueDisallowed | 関数識別子を呼び出し `(...)` を伴わず値または参照として記述 |
| **`TH059`** | UndefinedMember | 非セレクタ型やサポート外の型に対する未定義のメンバー/プロパティアクセス |
| **`TH060`** | UninitializedGlobalReference | `prep` 内において宣言・初期化完了前（自身の初期化式を含む）のグローバル変数またはグローバル `tape` を関数経由で参照 |
| **`TH061`** | InvalidShiftAmount | 定数ビットシフト（`<<`, `>>`）のシフト量に範囲 $[0, 31]$ 外の値を指定 |
| **`TH062`** | InterpolationConflict | Phase 3 の動的変位（`compute` 等）が `InterpolateBetween` 被補間点と同一軸で競合 |
| **`TH063`** | BinaryFieldOverflow | OpenType 16-bit フィールド・`Offset16`・`uint32` 長（`cvt`/`lsb`/`rsb`/`advance`/`GPOS` `Offset16`・`uint16`・`uint32` 長/`cmap` Format 4 `uint16 length`・`segCountX2`・Format 12 長/`compose`・合成後複合BBox・`maxp` 各 `uint16`・`head`/`hhea`/`OS/2` 各 16-bit 項目）の範囲超過 |
| **`TH064`** | CircularInterpolation | `InterpolateBetween` の補間連鎖における循環依存（サイクル）を検出 |
| **`TH065`** | NotCallable | 関数以外の式に対する関数呼び出し構文 `(...)` の適用 |
| **`TH066`** | NotIndexable | `tape`（および `Contour`）以外の式に対するインデックスアクセス `[...]` の適用 |

#### 7.1.2 型システム違反・定数算術・仮想マシン物理リソースエラー (`TH100`〜`TH199`: Fatal)
| コード | 名称 | 説明 |
| :--- | :--- | :--- |
| **`TH101`** | StorageOverflow | TrueType Storage Area の最大容量（65535）超過 |
| **`TH102`** | StackDepthExceeded | 式評価またはループによる VM 実行時スタック深度超過 |
| **`TH103`** | InvalidTapeElementType | `tape` の要素型にサポート外の型を指定 |
| **`TH104`** | TypeMismatch | 代入・引数渡し・演算子・キャスト・`void` 式使用、または `VariableDecl` 型注釈/`tape` 単独値評価における型・次元・記憶クラス不一致 |
| **`TH105`** | CvtOverflow | デザイントークンの登録数が TrueType の最大 CVT 制限を超過 |
| **`TH106`** | DivisionByZero | 定数畳み込み時の除数 0 または内部表現最小値 `-2,147,483,648` 割る内部値 `-1` の除算オーバーフロー |
| **`TH107`** | BooleanConditionRequired | `if`, `while`, または `for` の条件式が `bool` 型ではない |
| **`TH108`** | ContourIndexOutOfBounds | `Contour[i]` のインデックス $i$ がグリフ輪郭数の範囲外 |
| **`TH109`** | TwilightPointOverflow | グリフ、`prep`、または `fpgm` のトワイライトゾーン（Zone 0）の同時確保上限（65,535）超過 |
| **`TH110`** | FunctionDefOverflow | 定義された関数総数が TrueType の最大制限（65535）を超過 |
| **`TH111`** | BytecodeOverflow | `glyf` 個別グリフ、`prep`、または `fpgm` のバイトコード長が 65,535 バイトを超過 |
| **`TH112`** | CallStackOverflow | `prep` またはグリフからの帰納的呼出ネスト深度（共有コンパイラヘルパを含む）が TrueType 上限（32、`TT_MAX_CALL_STACK`）を超過 |

#### 7.1.3 タイポグラフィ・バイナリ警告 (`TH200`〜`TH299`: Warning)
| コード | 名称 | 説明 |
| :--- | :--- | :--- |
| **`TH201`** | MetricOverlap | `lsb < 0`、`rsb < 0`、または `advance < lsb + W + rsb` となり形状が重なり合う（明示宣言 `advance == 0` かつ `rsb` 省略または整合値 `rsb == rsb_geom` のゼロ幅結合記号を除く） |
| **`TH202`** | InconsistentRsb | 宣言された `rsb` と輪郭データから計算された幾何学的 RSB が不一致 |
| **`TH203`** | OverConstrained | 同一頂点に対する競合する複数の整列ルール、複数 `when` 変位重複、または重複する `stab` 例外 |
| **`TH206`** | DeltaBandExceeded | デフォルト delta_base (9) の適用帯域（PPEM < 9 または PPEM > 56）を超過 |
| **`TH235`** | DeadWhenArm | 同一ブロック内の先行アームに完全に包含される、または空区間により絶対に実行されない `when (ppem)` アーム |
| **`TH237`** | DeltaValuePromotedToShpix | `DELTAP` の物理限界または 1/8 刻み規約を外れる変位が指定され `SHPIX` へ自動昇格 |

### 7.2 未定義動作・実装依存の動作 (Undefined & Implementation-Defined Behavior)
1. **スタックアンダーフロー・`fpgm` 内 `CLEAR[]`・リセットによる呼出元スタック破壊**: `unsafe(AllowStackGlitch) { asm { ... } }` 内で不正なスタック操作（アンダーフロー、または `fpgm` 関数内での入口相対深度未満の消費・`CLEAR[]`［`0x22`］による `d_call_base > 0` 呼出元スタックの全消去・および 5.2 節 4 項リセットに伴う呼出元スタック・オペランド領域の破壊）を行った場合の挙動は、対象プラットフォームの TrueType ラスタライザ（FreeType, DirectWrite, CoreText 等）の例外処理およびスタック状態に依存する未定義動作となる。
2. **チューリング計算の停止性**: `compute` ブロック内のループが停止しない場合、フォントラスタライザの命令実行制限（タイムアウトや最大命令実行ステップ数）に依存する。
3. **Unsafe スコープでのゼロ除算**: `unsafe` ブロック内において動的ゼロ除算が発生した場合、ラスタライザのハードウェア例外処理に依存する。
4. **Unsafe 内での物理頂点数範囲外アクセス**: `unsafe(RawPoints)` 内において、負数（`point_index < 0`）またはグリフの物理頂点数以上（`point_index >= TotalGlyphPoints`、65,535 超を含む）のインデックスを `raw_pt` に指定した場合の挙動は、対象プラットフォームのラスタライザの境界外メモリ保護実装に依存する。
5. **インライン Asm での未定義命令・`IDEF`・`DEBUG`・`GETVARIATION` 実行**: `unsafe(AllowStackGlitch) { asm { ... } }` 内で TrueType 命令セットに存在しない未定義オペコード値を直接記述して実行した場合、`maxInstructionDefs = 0` 固定の本仕様環境下で `IDEF`（`0x89`）による命令再定義を実行した場合、デバッガ専用命令 **`DEBUG`（`0x4F`）**（FreeType `err = 135`/`129`）を実行した場合、または `fvar` テーブル非搭載かつ軸数依存スタック増加を伴う **`GETVARIATION`（`0x91`）**（FreeType `err = 128`）を実行した場合の挙動は、ラスタライザの例外ハンドラ実装に依存する。
6. **Unsafe 内での `tape` 範囲外読み書き**: `unsafe` スコープ内において動的インデックスが $[0, N-1]$ を逸脱して Storage Area へ読み書きを行った場合、隣接変数破壊やラスタライザの境界チェック例外処理に依存する未定義動作となる。
7. **実行時 32 ビット符号付き整数オーバーフロー（64-bit `FT_Long` 差異を含む）**: 実行時の算術演算（`+`, `-`, `*`, 単項 `-`、左シフト `<<`）および次元付き型演算の結果が符号付き 32 ビット範囲 $[-2^{31}, 2^{31}-1]$ を逸脱した場合の結果は、対象 VM の実装および算術エミュレーション展開経路に依存する未定義動作となる（2 の補数ラップアラウンドを保証しない；特に LP64 環境の 64-bit `FT_Long` を用いる FreeType VM 上では `1 << 31` や `2147483647 + 1` が `-2147483648` へラップせず `+2147483648` として保持されるため、7.3.5 節のビット論理演算・右シフト実装は `1 << 31` を使わず `< 0` 判定と `PushConst32(-2147483648)` により VM ビット幅に非依存な動作を保証する）。
8. **Unsafe 内での範囲外ビットシフト**: `unsafe` スコープ内において動的ビットシフト（`<<`, `>>`）のシフト量 $N$ が範囲 $[0, 31]$ を逸脱した場合の挙動は未定義動作となる。
9. **Asm 内の動的 Zone 0 上限超過アクセス**: グリフ、`prep`、または `fpgm` 内の `unsafe(AllowStackGlitch) { asm { ... } }` において実行時計算によってトワイライトゾーン（Zone 0）の静的確保上限を超えるポイント番号へアクセスした場合の挙動は、対象ラスタライザのメモリ保護実装に依存する未定義動作となる。
10. **斜体・純曲線輪郭に対する幾何ステムペア抽出ヒューリスティック**: 6.1 節の `VerticalPair` / `HorizontalBar` 抽出におけるイタリック斜線傾き許容角・曲線エクストリーマ近似・最小対向距離等の細部判定基準は、コンパイラの幾何解析エンジン実装に依存する（確実な決定論性が必要な斜体・装飾輪郭では `Contour[i].Extremes` または `unsafe(RawPoints)` の `raw_pt` を使用すること）。
11. **TrueSharp v7.0.0 プロファイル固定仕様および意図的対象外範囲 (Profile Scope)**:
    TrueSharp v7.0.0 は決定論的 TrueType アウトラインおよび単一スタイル `.ttf` バイナリ生成に焦点を当てたコアプロファイルであり、以下の項目は v7.0.0 において意図的に固定または対象外とする（将来の拡張マイナー／メジャー版で検討）：
    - **座標解像度・スタイル・垂直メトリクス固定**: `head.unitsPerEm = 2048` 固定（1000 UPEM 設計データの 2.048 倍移植時は丸め分割［例：`90 -> 184 / 185`］が生じ得るため CVT 共有や設計時調整を行うこと）。スタイルは単一 `Regular`（`usWeightClass = 400`, `fsSelection = 0x0040`, `head.macStyle = 0`）固定、`hhea` / `OS/2.sTypo*` は全体バウンディングボックス極値由来（`USE_TYPO_METRICS = 0`）とする。
    - **複合グリフ (`compose`)**: 2 次元平行移動のみをサポートし、`USE_MY_METRICS = 0`, `ROUND_XY_TO_GRID = 0`、およびアフィン変換フラグ群（`WE_HAVE_A_SCALE` / `WE_HAVE_AN_X_AND_Y_SCALE` / `WE_HAVE_A_TWO_BY_TWO`）は常に `0` 固定とする（水平メトリクスは `metrics(...)` で明示し、拡大縮小・回転・反転を要する部品は単純グリフへ事前展開すること）。
    - **OpenType レイアウト・テーブル対象外**: `GPOS` は `DFLT/dflt` スクリプト・`kern` フィーチャ・`PairPosFormat1`（`ValueFormat1 = 0x0004`, `ValueFormat2 = 0`；超過時は `ExtensionPosFormat1` 分割）のみを出力する（実務注記：HarfBuzz `6.0.0` では `Latn`/`Hani`/`Zyyy` やアラビア文字 RTL へ `DFLT` フォールバックが機能する［`fc-query` 上は `otlayout:DFLT` として報告］が、`DFLT` フォールバックを持たない旧シェイパーや、たとえば `HB_SCRIPT_ARABIC` かつ LTR で `"AB"` を強制シェープするようなスクリプト／書字方向不一致コンテキストではカーニングが適用されない）。`PairPosFormat2`, `SinglePos`, `MarkToBase`, `MarkToMark`, `Cursive`, `Contextual`, `GSUB`, `GDEF`, 縦書きテーブル（`vhea`/`vmtx`）, カラーフォント（`COLR`/`CBDT`）, 可変フォント（`fvar`/`gvar`）, CFF `.otf`, および `cmap` 異体字セレクタ（Format 14 UVS）は v7.0.0 対象外。
    - **`cmap` 1 対 1 写像・GID 宣言順・`post` 名長**: `cmap` は 1 コードポイント対 1 グリフ宣言の単射マッピングとし、同一字形への複数符号点割当（エイリアス）は v7.0.0 では `compose` ラッパーグリフで表現する。`GlyphID >= 1` は 5.2.5 節通りソース宣言順で採番するため、32,752 字以上（`idRangeOffset` 単一区間上限 32,751 字）の大規模 BMP / CJK フォントでは Format 4 `glyphIdArray` による 65,535 バイト上限超過（`TH063`）を防ぐ目的で Unicode BMP 昇順宣言を推奨する。`post` Format 2.0 は正規化後 ASCII 最大 63 バイトに制限されるため、非 ASCII BMP 連続文字（`uniXXXX_`、8 バイト／文字）を 9 文字以上含む開発用名は `TH043` となる（短い ASCII 開発用名を推奨）。
    - **意図的構文厳格性**: 16 進リテラル接頭辞は小文字 `0x` のみ（`0X` 不可、2.6.1 節）、単独関数呼出文は括弧なしの `f();` のみ認可し `(f());` は `TH027`（5.1 節）とする設計は v7.0.0 の意図的な厳格規定である。

### 7.3 仮想マシン算術エミュレーション標準リファレンス (Arithmetic Emulation Reference Implementation)
本節は、TrueType 仮想マシンの物理的制約下において、コンパイラが 5.5.8 節および 5.6.2 節に規定される算術命令を合成する際の**規範的リファレンスアルゴリズム（Normative Reference Implementations）**を定義する。コンパイラの実装はいかなる場合も本節に定義される数学的動作と完全に一致しなければならない (MUST)。

#### 7.3.1 スカラー整数乗算 (`int * int`) の完全決定論的コード合成
TrueType VM 命令 `MUL[]`（オペコード `0x63`）はスタックから 2 値をポップし、積を 64 で割った商を対称四捨五入してプッシュする（内部 64 ビット精度）。
スカラー整数積 $A \times B$ が 32 ビット符号付き整数範囲（$[-2^{31}, 2^{31}-1]$）に収まる有効な演算において、`ABS[]` による負数最小値（$-2^{31}$）のオーバーフローを避けるため、コンパイラは以下の符号付き直接比較分岐命令列を出力する（積が 32 ビット符号付き範囲を超過した場合の挙動は 7.2 節 7 項の未定義動作とする；なお 0 スクラッチ純スタック正規展開では入れ子 `IF[]` 内で `PUSHB[0] 2; CINDEX[]; PushConst32(-33554432);`［および `PushConst32(33554431)`、いずれも幅 `w = 2`］を積むため、2 オペランド基底 $d_{\text{ops\_base}}$ 上の `[A, B]`（深度 $d_{\text{ops\_base}} + 2$）に対するピークは厳密に $d_{\text{ops\_base}} + 2 + 3 = d_{\text{ops\_base}} + 5$ すなわち `opRelPeak(*) = 3`・追加スクラッチ `0` スロットとなる［`B` を局所スロット `s_B` へ退避する任意最適化実装では追加ピーク `2`］；Lean 4 定理 `rc61_mul_stack_peak_and_mmd_rem_protocol`）：

```text
// 入力: スタックトップ = B, スタックセカンド = A
// 出力: スタックトップ = A * B (32-bit int)

if (A >= -33554432 && A <= 33554431) {
    // A を 64 倍しても 32 ビットオーバーフローしない (-2^31 <= A*64 <= 2^31-64)
    // A << 6 は乗算命令ではなく、加算 6 回 (A + A ...) によりインライン合成
    A_scaled = A << 6;  // A * 64
    PUSH A_scaled
    PUSH B
    MUL[]               // (A * 64 * B) / 64 = A * B (端数 0 の厳密整数)
} else {
    // A が大数（または -2^31）の場合、積が 32 ビットに収まるならば必然的に -64 <= B <= 63
    // したがって B を 64 倍しても -4096 <= B * 64 <= 4032 (|B * 64| <= 4096) であり絶対にオーバーフローしない
    B_scaled = B << 6;  // 加算 6 回 (B + B ...) によりインライン合成
    PUSH A
    PUSH B_scaled
    MUL[]               // (A * B * 64) / 64 = A * B (端数 0 の厳密整数)
}
```

#### 7.3.2 スカラー整数除算 (`int / int`) および剰余 (`%`) の完全決定論的コード合成
TrueType VM 命令 `DIV[]`（正規オペコード `0x62`）はスタックから第 1 オペランド（除数 $d_1$）、第 2 オペランド（被除数 $d_2$）をポップし、$(d_2 \times 64) / d_1$ を計算する。
動的ゼロ除算ガード（5.5.7 節）を通過後、コンパイラは呼出側のバイトコード長膨張（`TH111`）を避けるため下記 1〜4 項を **0 バックジャンプ共有 `fpgm` ヘルパ `signed_tdiv(A, B)` / `signed_mod(A, B)`**（内部で `tdiv_pos(u, v)` を呼び出し、`callDepth = 2`）として合成し、スタック引数順序（スタックトップが除数）を厳守して呼び出す：

1. **除数・被除数の極値判定と符号分離（以下の順で上から排他的 `if / else if / else` 評価を行うこと MUST）**:
   - **$B = -2^{31}$ の場合（最優先判定：以降の絶対値化 $|B|$ オーバーフロー防止のため必ず最初に判定）**:
     除算（`/`）：$A = -2^{31}$ であれば商は `1`、それ以外（$|A| < 2^{31}$）であればゼロ方向丸め商は直ちに `0` を返却する（剰余演算 `%` の場合は $A = -2^{31}$ なら `0`、それ以外は $A$ をそのまま返却）。
   - **$|B| = 1$ の場合**:
     - **剰余演算（`A % B`）の特例**: いかなる整数 $A$（$-2^{31}$ を含む）に対しても $\pm 1$ による剰余は `0` であるため、$A = -2^{31}, B = -1$ の飽和クランプ誤差を回避し、**直ちに `0` を返却して終了する (MUST)**。
     - **除算（`A / B`）**:
       - $B = 1$ の場合：商は被除数 $A$ そのもの（$A = -2^{31}$ を含む全域で直ちに $A$ を返却）。
       - $B = -1$ の場合：$A = -2^{31}$ であれば、定数畳み込み時はコンパイルエラー **`TH106: DivisionByZero`**、実行時は飽和クランプ値 `2147483647`（$2^{31}-1$）を返却する。それ以外（$A > -2^{31}$）は直ちに `NEG(A)` を返却。
   - **$A = -2^{31}$ かつ $|B| \ge 2$ の場合**:
     $|-2^{31}|$ のオーバーフローを回避するため、$A' = 2^{31}-1 = 2,147,483,647$ に対する除算を行い補正する：
     $$Q' = \operatorname{trunc}((2^{31}-1) / |B|), \quad R' = (2^{31}-1) - Q' \times |B|$$
     $$Q = \begin{cases} Q' + 1 & (R' + 1 \ge |B|) \\ Q' & (R' + 1 < |B|) \end{cases}$$
     符号 $s = -\operatorname{sgn}(B)$ を適用し、$s < 0$ ならば `NEG[]` して終了する。
   - **上記以外の場合**:
     被除数 $A$ および除数 $B$ の絶対値 $u = |A|, \ v = |B|$ を取り、結果の符号 $s = \operatorname{sgn}(A) \times \operatorname{sgn}(B)$ を保持する。
2. **小数被除数 ($u \le 33,554,431$, `DIV[]` 高速パス)**:
   $u \times 64 \le 33,554,431 \times 64 = 2^{31} - 64 < 2^{31}$ であり `DIV[]` の中間積がオーバーフローしないが、実機 TrueType VM の `DIV[]` 命令（`0x62`）は $(u \times 64) / v$ を切り捨てではなく**最近接丸め（Round half away from zero / Round to nearest）**で返す（例：$u = 127, v = 128$ のとき $63.5 \to 64$ となり、$64 \gg 6 = 1 \ne \lfloor 127/128 \rfloor = 0$）。この端数繰り上がりによる $+1$ 誤差を完全に根絶するため、共有 `fpgm` ヘルパ **`tdiv_pos(u, v)`** 内の高速パスとして以下の決定論的手順を実行する (MUST)：
   ```text
   if (v > u) {
       Q = 0;                 // 早期分岐（u < v 時は真商 0 であり、乗算補正・DIV[] とも不要）
   } else {
       // u >= v >= 2 かつ u <= 33,554,431
       PUSH u                 // スタック第 2 要素 = 被除数
       PUSH v                 // スタックトップ   = 除数
       DIV[]                  // オペコード 0x62: Q_fixed = round((u * 64) / v)
       Q = Q_fixed >> 6;      // 下位 6 ビット切り捨て（7.3.5 節・定数右シフト展開により合成）
       if (Q * v > u) {       // DIV[] の最近接丸め上げが 64 の倍数を跨いだ極稀な場合の単回厳密補正
           Q = Q - 1;
       }
   }
   ```
   ※$u \ge v$ かつ $Q_{\text{fixed}} \le \lceil 64u/v \rceil$ より、高々 $(u/v) + 1$ に留まるため `Q * v <= 2 * u <= 67,108,862` が常に成り立ち、補正積 `Q * v` も 32 ビット符号付き整数範囲内で絶対にオーバーフローしない。また本補正手順は VM の `DIV[]` 実装が切り捨て・四捨五入・銀行丸め・切り上げのいずれであっても厳密商 $\lfloor u/v \rfloor$ を返却し、`O(1)` ステップかつ **0 バックジャンプ** で完了する（Lean 4 定理 `divSmallFixed_safe_and_exact`, `tdiv_div_fastpath_exact_and_safe` により証明済み）。
3. **大数被除数 ($u > 33,554,431$)**:
   中間積の 32 ビットオーバーフローおよび FreeType `TT_RunIns` 後方ジャンプ上限超過の双方を防止するため、ビット演算エミュレーションおよび `JMPR` ループへの依存を排し、定数即値マスク $M_i = 2^i$（$i = 30, 29, \dots, 0$）を用いた **31 ステップ静的アンロール純粋算術二進復帰除算（0 バックジャンプ）** を共有 `fpgm` ヘルパ **`tdiv_pos(u, v)`** 内に展開する：
   ```text
   var Q = 0;
   var R = 0;
   var u_rem = u;
   // i = 30 から 0 まで 31 段をループなし (0 バックジャンプ) で静的アンロール展開:
   //   R = R + R;
   //   if (u_rem >= M_i) { u_rem = u_rem - M_i; R = R + 1; }
   //   if (R >= v) { R = R - v; Q = Q + M_i; }
   ```
4. **符号復帰**:
   保持された符号 $s$ に基づき、負数（$s < 0$）の場合は `NEG[]` 命令を発行する。これにより、ゼロ方向丸め商 $\operatorname{trunc}(A/B)$ が完全保証される。

#### 7.3.3 `stab` 連続線形補間の 32-bit 安全実装リファレンス（共有 `fpgm` ヘルパ `lerp32`）
5.6.2 節 5 項に規定される補間式 $\operatorname{round}\left(\frac{(k - r_t)D_0 + r_t D_1}{k}\right)$（$k \ge 2, \ 0 < r_t < k, \ D_0, D_1 \in [-2^{31}, 2^{31}-1]$）について、任意の大数 $k, D_0, D_1$ の組合せで 32 ビット符号付き整数の中間オーバーフロー・後方ジャンプ超過（FreeType `err = 139`）・および 16 倍アンロール展開時のインライン肥大化（`32 × ~2,029 B = 64,928 B` による `TH111` 圧迫）をすべて回避し、かつ 64 ビット厳密値と完全に一致させるため、コンパイラは以下の商・剰余分解全体を **0 バックジャンプ展開済み共有 `fpgm` ヘルパ `lerp32(D0, D1, r_t, k)`**（内部で `signed_tdiv`（→ `tdiv_pos`）および `mod_mul_div(a, w, k)`（→ `tdiv_pos`）を呼び出し、`callDepth = 3`）として出力し、各利用箇所から `CALL[]` によって呼び出さなければならない (MUST)（総命令数 `~1,000,000` 上限による `stab` 頂点数目安は 5.6.2 節 3 項参照）：

1. **商・剰余分離（符号付き剰余の非負保持と $-2^{31}$ 特例）**:
   $w_0 = k - r_t, \ w_1 = r_t$ に対し、各 $D_j$ ($j \in \{0, 1\}$) について：
   - 7.3.2 節の共有 `fpgm` 符号付き整数除算 `signed_tdiv` を用いて $q_j = \operatorname{trunc}(D_j / k)$ および $m_j = D_j - q_j \times k$（特例 $D_j = -2^{31}, k = 2^{31}-1$ の場合も 7.3.2 節が $q_j = -1, m_j = -1$ を返すため、そのまま $|m_j| < k$ が保たれる）を得る。
   - このとき $\frac{w_0 D_0 + w_1 D_1}{k} = (w_0 q_0 + w_1 q_1) + \frac{w_0 m_0 + w_1 m_1}{k}$ が恒等的に成り立つ。
   - 負剰余時は $s_j = -1, \ a_j = -m_j$（非負時は $s_j = +1, \ a_j = m_j$）とし、各非負分子積 $a_j \times w_j$ の $k$ 除算商 $Q_j$ と非負剰余 $R_j \in [0, k-1]$ を以下の 31 ビットアンロール倍々モジュラ積アルゴリズム（共有 `fpgm` ヘルパ `mod_mul_div`、**0 バックジャンプ**；**2 値返却プロトコル**: VM スタック上には商 $Q$ のみ 1 要素を返却して `d_leak = 0` を維持し、非負剰余 $R \in [0, k - 1]$ は `mod_mul_div` 自身の `selfStorage = 7` 内に確保された非再入専用スクラッチスロット `s_mmd_rem` へ書き込む。呼出元［`lerp32` および 7.3.4 節 `cast<funits>`］は次の重複呼出を行う前に直ちに `PUSH s_mmd_rem; RS[];` で自身のローカルスロットへ回収しなければならない (MUST)；Lean 4 定理 `rc61_mul_stack_peak_and_mmd_rem_protocol`）により 32 ビット符号付き範囲内でオーバーフローなく算出する：
     ```text
     // mod_mul_div(a, w, k) : a >= 0, 0 <= w <= 2^31 - 1, a < k, k >= 2
     // (a * w) = Q * k + R (0 <= R < k) を 32-bit 符号付き整数内・0 バックジャンプで厳密計算
     Q = 0; R = 0;
     cur_q = 0; cur_r = a;  // invariant: (2^bit * a) = cur_q * k + cur_r
     // bit = 0 から 30 まで（または w == 0 早期脱出付き 31 段静的アンロール; 後方ジャンプ 0 回）:
     //   if (w == 0) -> 前方 JROT/JROF で終端へ抜ける (0 バックジャンプ)
     //   if ((w % 2) == 1) { // または最下位ビット判定 (w != (w >> 1)*2)
     //       Q = Q + cur_q;
     //       if (R >= k - cur_r) { R = R - (k - cur_r); Q = Q + 1; }
     //       else { R = R + cur_r; }
     //   }
     //   w = tdiv_pos(w, 2); // 0-backjump 共有ヘルパまたは DIV[] 高速パス (w <= 2^25-1)
     //   if (w > 0) {
     //       cur_q = cur_q + cur_q;
     //       if (cur_r >= k - cur_r) { cur_r = cur_r - (k - cur_r); cur_q = cur_q + 1; }
     //       else { cur_r = cur_r + cur_r; }
     //   }
     ```
     ※$a < k$ および各ステップでの $Q \le w_0, \ \text{cur\_q} < 2^{\text{bit}} \le w_0$ より、$w \ge k$ の領域（7.3.4 節 2 項における $w = 32, \ 2 \le \text{ppem} \le 32$ 等、5 段早期完了）を含む $0 \le w_0 \le 2^{31}-1$ の全域ですべての中間演算値が $[0, 2^{31}-1]$ 内に収まり、1 呼出あたりの後方ジャンプ消費は常に `0` 回である（Lean 4 定理 `modMulDiv_int32_safe`, `modMulDiv_exact`, `freetype_backjump_cap_and_0_backjump_fpgm` により証明済み）。
2. **符号付き合算・正規化・対称四捨五入**:
   - 各項についてまず個別に符号付き整数寄与分 $t_j = w_j q_j + s_j Q_j$（$j \in \{0, 1\}$）を算出した上で（各 $t_j \in [-2^{31}, 2^{31}-1]$ かつ $I_0 = t_0 + t_1 \in [-2^{31}, 2^{31}-1]$ が異符号極値時を含めて保証される）、$I_0 = t_0 + t_1$ および剰余 $R_{\text{tot}} = s_0 R_0 + s_1 R_1$（$-2k < R_{\text{tot}} < 2k$、なお $R_{\text{tot}}$ 合算時は $s_0 = s_1 = +1$ かつ $R_0 \ge k - R_1$ なら $R_{\text{norm}} = R_0 - (k - R_1), \ I += 1$、$s_0 = s_1 = -1$ かつ $R_0 \ge k - R_1$ なら $R_{\text{norm}} = -(R_0 - (k - R_1)), \ I -= 1$ として差引き判定により絶対に 32-bit オーバーフローさせずに合算・正規化する (MUST)）を得る。
   - これにより $R_{\text{norm}} \in (-k, k)$ を得た後、整数部 $I$ と端数 $R_{\text{norm}}$ の符号が異なる場合（例：$I > 0$ かつ $R_{\text{norm}} < 0$ なら $I -= 1, \ R_{\text{norm}} += k$；$I < 0$ かつ $R_{\text{norm}} > 0$ なら $I += 1, \ R_{\text{norm}} -= k$）は符号統一調整を行い、$I$ と $R_{\text{norm}}$ を同符号（または一方が 0）に整える。
   - 最後に同符号化された正規化剰余 $R_{\text{norm}}$ に対して、オーバーフロー安全な半整数判定（$|R_{\text{norm}}| \ge k - |R_{\text{norm}}|$、すなわち $2|R_{\text{norm}}| \ge k$ と等価）を用いて対称四捨五入の繰り上がり（$R_{\text{norm}} > 0$ なら $I += 1$、$R_{\text{norm}} < 0$ なら $I -= 1$）を適用する。

#### 7.3.4 解像度変換 (`cast<px>` / `cast<funits>`) の 32-bit 安全実装リファレンス
3.5.1 節に規定される解像度変換について、最終変換結果が $[-2^{31}, 2^{31}-1]$ に収まるすべての合法入力（$f = -2^{31}$ や大数 $\text{PPEM}$ を含む）に対し 32 ビット符号付き整数演算のみで中間オーバーフローなしに厳密な対称四捨五入値 $\operatorname{roundHalfAway}(\cdot)$ を算出するため、コンパイラは以下の決定論的アルゴリズムを展開する (MUST)：

1. **`cast<px>(f)`（`funits` $\to$ 26.6 `px`）**:
   被除数 $f$ と解像度 $\text{ppem} = \text{MPPEM}[] \ge 0$ の双方を 32 で商・剰余分解し、乗算エミュレーション（7.3.1 節 `mulEmul`）と小さな非負積（最大 $31 \times 31 + 16 = 977$）へ分解して計算する：
   ```text
   if (ppem <= 0) { return 0; }
   qf = tdiv(f, 32);              // 7.3.2 節のゼロ方向整数除算 (f = -2^31 でも可)
   rf = f - qf * 32;              // |rf| <= 31
   qp = ppem / 32;                // ppem >> 5 に相当（0 以上）
   rp = ppem % 32;                // 0 <= rp <= 31
   term1 = mulEmul(qf, ppem);     // 7.3.1 節の 32-bit 安全乗算
   term2 = rf * qp;               // 積は出力値と同符号側かつ 32-bit 安全
   r_round = (abs(rf) * rp + 16) / 32; // 最大 977 / 32 = 30
   term3 = (f >= 0) ? r_round : -r_round;
   return term1 + term2 + term3;
   ```
2. **`cast<funits>(px)`（26.6 `px` $\to$ `funits`）**:
   $\text{ppem} = 0$ のゼロ除算回避、$\text{ppem} = 1$ の純粋 32 倍エミュレーション、および $\text{ppem} \ge 2$ における 7.3.3 節の 5 ステップ倍々モジュラ乗算 `mod_mul_div(|m|, 32, ppem)` を用いる：
   ```text
   if (ppem <= 0) { return 0; }
   if (ppem == 1) { return mulEmul(px, 32); } // 32-bit 安全な 32 倍展開
   // ppem >= 2 の一般領域
   q = tdiv(px, ppem);            // 7.3.2 節のゼロ方向整数除算
   m = px - q * ppem;             // |m| < ppem
   (qr, R) = mod_mul_div(abs(m), 32, ppem); // |m| * 32 = qr * ppem + R (qr はスタック返却、R は直後に s_mmd_rem から RS[] で回収)
   r_bit = (R >= ppem - R) ? 1 : 0; // オーバーフロー安全な 2*R >= ppem 半整数繰り上がり判定
   term1 = mulEmul(q, 32);
   term2 = (px >= 0) ? (qr + r_bit) : -(qr + r_bit);
   return term1 + term2;
   ```
3. **`cast<int>(px)`（26.6 `px` $\to$ `int`, `trunc(px / 64)`）**:
   3.5 節で規定するゼロ方向丸め除算 $\operatorname{trunc}(\text{px} / 64)$ について、ネイティブ `DIV[]` は最近接丸め（例：`32 / 64 = 1 != 0`）かつ $|\text{px}| > 33,554,431$ で溢れ、算術右シフト `>> 6` は負の無限大方向丸め（例：`-32 >> 6 = -1 != 0`）となるため、コンパイラは定数式（3.4.3 節 `ConstExpr`）を除き実行時 `cast<int>(px)` を必ず 7.3.2 節の 0 バックジャンプ共有 `fpgm` ヘルパ **`signed_tdiv(px, 64)`** 呼出へと展開しなければならない (MUST)（定数 `64` は 1 要素プッシュ幅 `1` であるため、`[px_val]`［深度 $d_{\text{op\_base}} + 1$］の上に `PUSHB[0] 64` を積み $d_{\text{ops\_base}} = d_{\text{op\_base}}$ 上で `signed_tdiv`［`peak_internal = 6`, `callDepth = 2`, 内部 `tdiv_pos` 依存］を呼び出すことで総ピーク $d_{\text{op\_base}} + 6 = d_{\text{op\_base}} + 1 + 5$ すなわち 5.2 節 **`unaryOpRelPeak(cast<int>(px)) = 5`** となり、最小極値 `cast<int>(-33554432.0.px)` $= \operatorname{trunc}(-2^{31} / 64) = -33,554,432$ を含む全 32-bit 入力で中間オーバーフロー・後方ジャンプとも `0` かつ `signed_tdiv`/`tdiv_pos` が `ReferencedCompilerHelpers`・`TH110`・`TH111`・`TH112` に算入される）。
※上記各アルゴリズムは、最終出力が `int32` 範囲内に収まる全域において、すべての途中計算式が `int32` 範囲を絶対に逸脱せず、かつ任意精度算術の対称四捨五入・ゼロ方向丸め結果と完全に一致することが Lean 4（定理 `castPxSafe_safe_and_exact`, `castFunitsSafe_safe_and_exact`, `spec63_helper_table_and_peaks_consistent`）により形式証明されている。

#### 7.3.5 ビット単位論理演算（`&`, `|`, `^`）・動的シフト（`>>`, `<<`）の 0 バックジャンプ共有 `fpgm` ヘルパ・64-bit `FT_Long` 安全実装リファレンス
FreeType `TT_RunIns` の後方ジャンプ上限（`prep` 最大 `min(300, 100 × num_glyphs)` 回、`glyf`/`fpgm` 最大 `min(100 × num_glyphs, 100 + 10 × (npts - 1))` 回、超過時は `prep` が `0x00`/`0x80` 双方で `err = 139`、`glyf` が `FT_LOAD_PEDANTIC (0x80)` で `err = 139 [0x8B]`・`FT_LOAD_DEFAULT (0x00)` でサイレント中断）・インライン展開のバイトコード長肥大化（`TH111` 圧迫）・および 64-bit `FT_Long` FreeType VM における `1 << 31 = +2147483648` 符号不整合（7.2 節 7 項）のすべてを根絶するため、コンパイラは 5.5.8 節 3〜4 項のビット論理演算・動的右シフト・動的左シフト（ならびに 7.3.2〜7.3.3 節の `tdiv_pos`, `signed_tdiv`, `signed_mod`, `schrage`, `mod_mul_div`, `lerp32`、および 3.3 節の `tz_0..tz_k`）を **使用時のみ自動合成する 0 バックジャンプ展開済み共有 `fpgm` コンパイラヘルパ `FDEF` 群** として出力し、各利用箇所では引数を積んで `PUSH fid; CALL[];` のみを出力しなければならない (MUST)。FreeType 6.18.3 参照実装における実測バイトコード長（`rc59` の誤記「約 4,642 B」を `rc60` で是正し、`rc61` で `schrage`／`tz` を厳密化、`rc63` で下限和丸めを厳密一致化）は、コア 5 ヘルパ合計（`tdiv_pos` 約 `3.5〜3.7 KB` + `mod_mul_div` 約 `4.85〜4.94 KB` + `schrage` 約 `147 B`［`tdiv_pos` 呼出版；15-bit リーフ任意版 `895 B`］ + `bitop` 約 `4.14〜4.26 KB` + `ashr` 約 `3.06〜3.17 KB`）で **約 `15.7〜16.2 KB`**（`15,697〜16,217 B`；リーフ任意版 約 `16.4〜17.0 KB`、`65,535 B` 上限に対し残余約 `49.3 KB`）、拡張ヘルパ群（`shl` 約 `211 B` + `signed_tdiv` 約 `0.4 KB` + `signed_mod` 約 `0.5 KB` + `lerp32` 約 `1.8〜2.1 KB` + `tz_0..tz_11` 最大約 `226 B`）を含め**全ヘルパを同時に使用した場合の最悪合計でも約 `18.8〜19.7 KB`**（`18,834〜19,654 B`、`65,535 B` の約 `30%`；リーフ任意版 約 `19.6〜20.4 KB`）に収まり、各演算の呼出あたり後方ジャンプ消費は **`0` 回**、一時フレームスロット・`peak_internal`・`callDepth` は 5.2 節の規範定量テーブルに従って `AllocatedFuncFrameSize`（`TH101`）・`MaxExprStackDepth`（`TH102`）・`TH112` へ算入される。

1. **ビット単位論理演算（`A & B`, `A | B`, `A ^ B`；共有 `fpgm` ヘルパ `bitop`、`0` バックジャンプ）**:
   ビット 31（符号ビット）を `1 << 31` で生成せず `< 0` 比較＋`PushConst32(-2147483648)` 正規化で分離し、残余 31 ビット（$2^{30}$〜$2^0$）をループなし（後方ジャンプ `0` 回）の 31 段降順展開で処理する（注：仮に共有ヘルパではなくループ列として組む場合でも、TrueType VM には式 `stack_top` が存在しないため、必ずセンチネル `0` の上で **`DUP[]; PUSH offset_to_end; SWAP[]; JROF[]; ... POP[];`** として符号化する必要があり、後方ジャンプ数を消費する点から規範実装は共有 `fpgm` 0 バックジャンプアンロール版とする）：
   ```text
   // 共有 fpgm ヘルパ bitop(A, B, op) (0 バックジャンプ; 各呼出側は PushConst32(fid); CALL[]; のみ)
   // 入力: A, B ∈ [-2^31, 2^31 - 1], op ∈ {0:&, 1:|, 2:^}
   // 出力: A op B (32-bit int; 32-bit / 64-bit FT_Long 共通厳密一致)
   sa = (A < 0) ? 1 : 0;   a = (sa == 1) ? (A - (-2147483648)) : A;   // a ∈ [0, 2^31 - 1]
   sb = (B < 0) ? 1 : 0;   b = (sb == 1) ? (B - (-2147483648)) : B;   // b ∈ [0, 2^31 - 1]
   bit31 = (op == 0) ? (sa && sb) : ((op == 1) ? (sa || sb) : (sa != sb));
   res = (bit31 == 1) ? PushConst32(-2147483648) : 0;
   // mask = 2^30, 2^29, ..., 1 の 31 段をループなし (0 バックジャンプ) で静的降順展開:
   //   (定数マスク M_i = 2^i [i = 30..0] を順次チェックし res を構成、全値 <= 2^30)
   //   ba = (a >= M_i) ? 1 : 0;   if (ba == 1) { a -= M_i; }
   //   bb = (b >= M_i) ? 1 : 0;   if (bb == 1) { b -= M_i; }
   //   if ((op == 0 && ba && bb) || (op == 1 && (ba || bb)) || (op == 2 && (ba != bb))) {
   //       res += M_i;
   //   }
   // 参考（ループ版と等価の TrueType VM センチネル終了判定記法）:
   //   Label_MaskLoop: DUP[]; PushConst32(offset_to_end); SWAP[]; JROF[];
   //     ... mask = POP[]; ...
   //   PUSH offset_to_mask_loop; JMPR[]; Label_MaskEnd: POP[];
   return res;
   ```
2. **動的算術右シフト（`A >> N`；共有 `fpgm` ヘルパ `ashr`、`0` バックジャンプ）**:
   負数 `A < 0` を 32-bit 安全恒等式 $A \gg N = \sim((\sim A) \ggg N) = -1 - ((-1 - A) \ggg N)$ で非負値 $u \in [0, 2^{31}-1]$ へ写像し、全値 $2^{30} = 1,073,741,824$ 以下の 0 バックジャンプ 31 段アンロール展開（`in_m`/`out_m` 生成およびビット判定）によって `DIV[]`/`MUL[]` 依存も `2^{31}` 中間値も後方ジャンプも一切使わずに実行する（なお、旧来型のインラインループ単体展開では実測バイトコード長が約 `286 B` に達し 1 呼出で最大 `61` 回の後方ジャンプを消費していたのに対し、本共有 `fpgm` 0 バックジャンプ版では各呼出箇所が引数＋`PUSH fid; CALL[];` の数バイト・`0` バックジャンプで完結する；定数シフト `A >> C` も `C == 0` 時は恒等、`C == 31` 時は `(A < 0) ? -1 : 0`、`1 <= C <= 30` 時は本アルゴリズムへ `C` を直接適用可能）：
   ```text
   // 共有 fpgm ヘルパ ashr(A, N) (0 バックジャンプ; 各呼出側は PushConst32(fid); CALL[]; のみ)
   // Safe 時は範囲外 N を先にガード
   if (SafeMode) {
       if (N <= 0) { return A; }
       if (N >= 32) { return (A < 0) ? -1 : 0; }
   } else {
       if (N == 0) { return A; }
   }
   neg = (A < 0) ? 1 : 0;
   u = (neg == 1) ? (-1 - A) : A;   // A = -2^31 時 u = 2^31 - 1 (無溢れ)
   if (N == 31) {
       return (neg == 1) ? -1 : 0;  // 0 <= u <= 2^31-1 ゆえ u >> 31 == 0
   }
   // 1 <= N <= 30: 後方ジャンプ 0 回の 5 ビット 2^N 倍増＋31 段アンロール（全マスク値 <= 2^30）
   // (1) in_m = 2^N の 0 バックジャンプ 5 段選択 (N のビット 0,1,2,3,4 に応じ ×2,×4,×16,... または 30 段前方ガード)
   // (2) センチネル駆動等価ループ仕様（共有ヘルパ本体では cnt = 31 - N 段を 0 バックジャンプへ完全展開）:
   //     PUSH 0;                  // センチネル 0 (最大 61 要素, 全値 <= 2^30)
   //     out_m = 1; cnt = 31 - N;
   //     // 各ステップ s = 0..29 (cnt > 0 の間のみ実行; 前方 JROF のみで 0 バックジャンプ):
   //     //   PUSH in_m; PUSH out_m;
   //     //   if (cnt > 1) { in_m += in_m; out_m += out_m; } // 最終回倍増を抑止し全ステップ <= 2^30 維持
   //     //   cnt -= 1;
   //     // 逆順降順ポップ展開 (0 バックジャンプ / ループ時: DUP[]; PUSH off_end; SWAP[]; JROF[];):
   //     //   out_m = POP[]; in_m = POP[];
   //     //   if (u >= in_m) { u -= in_m; q += out_m; }
   //     POP[];                   // センチネル 0 を破棄
   q = 0;
   // ... 展開された in_m = 2^N .. 2^30 と out_m = 1 .. 2^(30-N) の対により q を算出 ...
   return (neg == 1) ? (-1 - q) : q;
   ```
   ※上記規範アルゴリズムの通り、`cnt = 31 - N` 処理内の倍増 `if (cnt > 1) { in_m += in_m; out_m += out_m; }` により最終反復での倍増が明示的に抑止されるため、`in_m` も `out_m` も **全ステップで $2^{30} = 1,073,741,824$ 以下** に厳格抑制され、64-bit / 32-bit のいずれの VM でも一切の符号付き 32-bit オーバーフローおよび FreeType 後方ジャンプ超過（`err = 139`）を起こさないことが Lean 4 定理 `bitwise_and_ashr_64bit_vm_safe_exact` および `bitop_and_ashr_0_backjump_unroll_exact` により形式証明されている。
3. **動的左シフト（`A << N`；共有 `fpgm` ヘルパ `shl`、5 段ビット選択・`0` バックジャンプ）**:
   旧来の有界加算ループ（1 呼出で最大 31 回の後方ジャンプを消費）を廃止し、前方 `IF[]/EIF[]` 分岐と直列 `DUP[]; ADD[];` のみによる **5 段ビット選択展開**（`~211 B`、`0` バックジャンプ、`callDepth = 1`、`funcStorage = 2`、`peak_internal = 4`、`opRelPeak(<<) = 2`）を共有 `fpgm` ヘルパ `shl(A, N)` として合成する (MUST)：
   ```text
   // 共有 fpgm ヘルパ shl(A, N) (0 バックジャンプ; 各呼出側は PushConst32(fid); CALL[]; のみ)
   if (SafeMode) {
       if (N <= 0) { return A; }
       if (N >= 32) { return 0; }
   }
   a = A; n = N;
   if (n >= 16) { /* DUP[]; ADD[]; を 16 回直列実行 */ n -= 16; }
   if (n >= 8)  { /* DUP[]; ADD[]; を  8 回直列実行 */ n -= 8;  }
   if (n >= 4)  { /* DUP[]; ADD[]; を  4 回直列実行 */ n -= 4;  }
   if (n >= 2)  { /* DUP[]; ADD[]; を  2 回直列実行 */ n -= 2;  }
   if (n >= 1)  { /* DUP[]; ADD[]; を  1 回実行     */          }
   return a;
   ```
   ※$0 \le N \le 31$ のすべてのシフト量について $a \times 2^N$ と厳密一致しつつ後方ジャンプ消費は常に `0` 回である（結果が符号付き 32 ビット整数範囲を超過する場合の 64-bit `FT_Long` 差異は 7.2 節 7 項参照；Lean 4 定理 `shl_5stage_0_backjump_exact` により証明済み）。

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
- **7.0.0-rc19**: 大数乗算再帰排除、スカラー除算恒等式・二進除算導入、ハッシュ極値訂正、リファレンス実装（当時の 7.5 節、現 7.3 節）制定。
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
- **7.0.0-rc31**: 最大関数総数上限（65,535）、$\text{AllGlyphs}$ 導入、$-2^{31}/-1$ 飽和クランプ確定、トワイライトゾーン確保条件、`\u{X...}` 範囲制約、`WhenAction` エラー分離等。
- **7.0.0-rc32**: `UnsafeMember` への `TapeDecl` 復元、`exceptions` 末尾セミコロン衝突解消、`TapeDecl` 長さ式緩和、`SimpleGlyphs = ∅` フォールバック、`EdgeRef.Shift` 軸推論、グローバル変数可視性拡張と包括的シャドーイング禁止、`DELTAP` 下限昇格、`raw_pt` 型検査等。
- **7.0.0-rc33**: `ExprStmt` 拡張、組み込み識別子 `Ident` 統一・二重導出根絶、`StringLiteral` 削除、`IntLiteral` 最小値規則、`VerticalStemPair`/`HorizontalStemPair` 分化、7 段階パイプライン・`cast<T>`・ブロックスコープ解放・`OS/2`・`post` 63 バイト上限、`Stab` ステップ番号シード修正、`TH046`〜`TH061` 制定。
- **7.0.0-rc34**: `[PreserveNativeOutlines]` の `SCANCTRL`/`SCANTYPE` 訂正、`prep` 先頭 `INSTCTRL[4, 3]` 必須化、16-bit バイナリ制約（`TH063`, `TH111`）、長距離 `for` ジャンプ昇格、`post` 正規化、補間競合 `TH062`/循環 `TH064`・依存スケジュール、`Stab` 32-bit 安全補間 7.3.3 節、`TH065`/`TH066` 制定。
- **7.0.0-rc35**:
  - **Phase 2 / Phase 5 における `SHP` 二重加算崩壊の根絶**: `AlignToGrid`/`ConstrainTo` に伴う同エッジ構成点の `SHP` 追従をすべて Phase 2 内部へ移動し、Phase 3/4 の `EdgeRef.Shift*` をエッジ全構成点への直接変位（`SLOOP` + `SHPIX` 等）へ統一、Phase 5 を純粋な `InterpolateBetween` (`IP[]`) および Post-IP デルタ専用フェーズとして再編（3.6 節・3.6.1 節・5.3 節）。
  - **単一 `FDEF` 静的フレーム一元配置と統合コールグラフ**: `FrameBase_prep` / `FrameBase_glyph` の二元配置を廃止し、$\text{FrameBase} = \text{Base}_g + \text{maxGlyphStorage}$ 以降の一元配置および統合コールグラフによる $\text{AllocatedFuncFrameSize}$ 割当を定式化（5.2 節・5.5.1 節）。
  - **26.6 `px` 定数除算・剰余における `TH106` スケール誤りの訂正**: 3.4 節の定数除算オーバーフロー（`TH106`）および定数剰余 `0` 特例を「内部 32-bit 表現値 `-2,147,483,648` 割る内部値 `-1`」へ正確に是正し、`(-33554432.0.px) / (-1.px)` の誤拒否解消および `(-33554432.0.px) / (-0.015625.px)`・`px / int`・`px % int` 境界を網羅（3.4 節）。
  - **Zone 0 算出式の `prep`/`fpgm` 算入・`Baseline`/`CapHeight` 非仮想化・DoF 厳格化**: `maxTwilightPoints` 導出式へ `prep` および `fpgm` の Zone 0 使用数を算入（3.2.2 節・5.2 節・7.1.2 節・7.2 節）。実頂点不在の `Baseline`/`CapHeight` は仮想生成せず `TH004` を送出することとし、DoF 算定も実輪郭頂点の拘束のみに限定（3.2.2 節・5.3 節・6.1 節）。
  - **複数 `when (ppem)` ブロック間規則・`TapeLengthExpr` `cast<...>` 解消・細部不整合の整備**: First-Match 評価および `TH235` を各 `when` ブロック単位と明記し、複数ブロック間重複変位時は `TH203` 警告の上で出現順加算を規定（5.4 節）。`TapeLengthExpr` の `>` 終端判定から `cast<...>` 内部を除外（4.3 節）。また `prep` スナップショット復元に伴うグリフ内グローバル書き込みの一時性（5.5.1 節）、`metrics` プロパティ重複・`kerning` ペア重複 `TH050` および `.notdef` 参照可否（4.1 節・5.2.2〜5.2.5 節）、`prep` 内 `unsafe` での `tape` 禁止統一（3.3 節・4.4 節）、`unsafe` 直下無条件変位の DoF 算入（5.3 節）、`TokenRef` 型伝播・括弧許容・`prep` 内 `TH022` 禁止（3.2.1 節・5.5.4 節）、`else if` 連鎖の `TH020` 判定（3.7 節）、ゼロ多相性 `0` リテラル境界（3.4 節）、および `GlyphMember` への `AssignStmt` 配備（4.2 節・5.3 節）をすべて完備。
- **7.0.0-rc36**:
  - **コンパイル時設計空間定数コンテキストでの `Tokens` 評価統一**: `tokens`, `metrics`, `kerning`, および `compose` オフセット式 `@(x, y)` をコンパイル時設計空間定数コンテキストとして明示整理し、`Tokens.val_ident` が設計空間定数 `funits` として一貫評価される規則を確立（5.2.1 節）。
  - **`tape` ブロックスコープ解放・非共有割当の整合化**: `compute` 直下の `tape` 識別子がブロック終端で解放され兄弟 `compute` ブロックでの同名再宣言が合法であることを 3.7 節に明記し、同時に各 `tape` の物理 Storage スロットを非共有（総和 $\text{tapeLen}_g$）・グリフ開始時一括ゼロクリアと統一（3.3 節・3.7 節・5.2 節・5.5.1 節）。
  - **多段非制御的 `unsafe` 連鎖・`PreserveNativeOutlines`・複合グリフ・自動 `.notdef` 整備**: 任意段数ネストした非制御的 `unsafe` 連鎖直下での静的幾何操作・`stab` 配置・無条件 `Shift*` DoF 算入（`TH056`/`TH046` 境界含む）を明確化（4.3 節・5.3 節・5.6.2 節）。`[PreserveNativeOutlines]` の距離丸め抑止対象へ `StemPair.AlignToGrid()` に伴う `MDRP` を追加（5.3.1 節）。`compose(".notdef")` における自動合成 `.notdef` の存在保証（5.5.6 節）および複合グリフの展開後外接矩形によるメトリクス幅 $W$ 導出（5.2.2 節）を規定。
  - **16 進リテラル後続メンバー境界・初期化式右辺自己参照境界**: `0x10.foo` と `16.foo` を共に `TH059` へ統一しつつ `0x10.5` 等を `TH001` として分離（2.6.1 節）。宣言完了位置を初期化式評価直後と定義して `var x = x;` を全スコープで `TH010` と確定し、`prep` の `var g = f();`（`f` 経由の `g` 参照）を `TH060` 対象に含むことを明文化（3.7 節・5.5.1 節）。
- **7.0.0-rc37**:
  - **`[PreserveNativeOutlines]` `SCANCTRL` ビットマスク修正**: `0x01FF` ではビット 9（回転）・ビット 10（歪み）が欠落する不整合を検出・修正し、全条件を網羅する正規ビットマスク **`0x07FF`** へと是正（5.3.1 節）。
  - **7.3.2 節 `DIV[]` 最近接丸め誤差の根絶と極値判定順序確定**: TrueType VM `DIV[]` の最近接丸め（例: `u=127, v=128` における `63.5 -> 64 -> Q=1` 誤動作）に対する Lean 4 反例検証に基づき、`v > u` 早期ゼロ返却と `if (Q * v > u) Q = Q - 1` 単回厳密補正を導入（Step 2）、かつ Step 1 の極値分岐が厳格な `if / else if` 優先順であることを明記（7.3.2 節）。
  - **3.5.1 節・7.3.4 節 `cast<px>` / `cast<funits>` 32-bit 安全実装リファレンス新設**: `castPxSafe` および `castFunitsSafe` の規範アルゴリズムを新設し、全入力域（$-2^{31}$ 含む）でのオーバーフロー非発生性と数学的厳密性を形式検証（3.5.1 節・7.3.4 節）。
  - **コンパイル時定数式 (`ConstExpr`) 統一規格・短絡検査境界の明文化**: `ConstExpr` の帰納的定義（`ppem` 依存キャスト・`val` 変数・動的 `Tokens.val_*` の明確な除外）および短絡論理式における定数部分式検査規則を 3.4 節・3.4.3 節へ確立。
  - **字句単位境界・位相競合・`lerp32Safe` 加算順序・複合 `IUP` の明確化**: 単位サフィックスの `[a-zA-Z0-9_]` 非後続制約（2.6.1 節）、`EdgeRef` 頂点重複を含む `TH062` と Phase 2/5・重複の `TH203` 分界（3.6 節・5.3 節）、Phase 6 `IUP` の単純グリフ限定（5.3 節）、および 7.3.3 節 $I_0 = t_0 + t_1$ 合算順序（異符号極値時のオーバーフロー防止）を規定。
- **7.0.0-rc38**:
  - **OpenType / TrueType 仕様完全整合化**: Storage Area のグリフ間持続性が実装依存である OpenType 仕様に準拠するためのシャドウバックアップ復元保証（5.5.1 節）、32,768〜65,534 の VM インデックスに対する `PUSHW` 符号拡張回避合成（5.5.3 節）、`prep`/`fpgm`（`uint32` テーブル長）と `glyf`（`uint16` 命令長）の区別（5.2 節）、`gasp` Version 1（5.2.3 節）、`.notdef` の TrueType 輪郭回転方向（5.2.5 節）、および `SCANCTRL` `0xFF` の全サイズ無条件有効規則（5.3.1 節）を明文化。
- **7.0.0-rc39**:
  - **徹底監査に基づく OpenType 細部整合化および Lean 4 証明の精緻化**: `gasp` Version 1 のフラグビット位置（`GASP_GRIDFIT = 0x0001`, `GASP_DOGRAY = 0x0002`, `GASP_SYMMETRIC_GRIDFIT = 0x0004`, `GASP_SYMMETRIC_SMOOTHING = 0x0008`）を 4.1.1 節・5.2.3 節および Lean 4 定理へ明記是正、5.5.1 節シャドウバックアップ復元対象グリフに到達可能 `fpgm` 関数経由の参照・更新を追加、5.5.3 節の `PUSHW` 符号拡張回避合成対象へ `FDEF[]` Function ID・Zone 1 輪郭頂点番号・`SLOOP` 回数を追補、および `ShadowStorageLayout` のグローバル `tape` 領域非重複検証を追加。
- **7.0.0-rc40**:
  - **`ConstExpr` 文脈規則・`mod_mul_div` 前提条件・`prep` グローバル `tape` `TH060` 整合化**: 3.4.3 節の誤記（`stab` の架空プロパティ `seed`/`step` 削除と `interval`/`displacement` 明記、`MatchRange` の `IntLiteral` 限定/`TH001` と変位式のみ `ConstExpr` への分離、および `compose @(x, y)` の `TH041` と一般 `TH044` の診断振分整合）を是正。7.3.3 節 `mod_mul_div` の前提条件を 7.3.4 節（$w = 32, \ 2 \le \text{ppem} \le 32$）と整合する $0 \le w \le 2^{31}-1$ へ一般化し、中間値 `int32` 無溢れ定理 `modMulDiv_int32_safe` を追加証明。さらに 5.5.1 節・7.1.1 節にて、`prep` 内の宣言完了前グローバル `tape` への `fpgm` 経由参照が `TH060` 対象であることを明文化（Lean 4 定理 `compose_offset_diag_is_TH041`, `prep_undeclared_tape_via_fpgm_is_TH060`）。
- **7.0.0-rc41**:
  - **5.6.2 節 4 項 `stab` 変位振幅境界 $d_i = -2,147,483,647$ の欠落および $M+1$ オーバーフロー是正**: 従来の分岐条件では $d_i = -2,147,483,647$（$-(2^{31}-1)$）が $|d_i| < 2,147,483,647$ と $\{2,147,483,647, -2,147,483,648\}$ のいずれにも該当せず（$M+1 = 2^{31}$ でオーバーフローする恐れがある）境界欠落が生じていた問題を是正し、$-2,147,483,646 \le d_i \le 2,147,483,646$ と $|d_i| \ge 2,147,483,647$（$d_i \in \{2,147,483,647, -2,147,483,647, -2,147,483,648\}$）で全域を排他的カバーするよう規定・Lean 4 形式証明（`stabAmpSafe_int32_safe`）。あわせて Lean 4.36+ 環境向けに `modMulDivLoop_safe_aux` を `try dsimp only` 化。
- **7.0.0-rc42**:
  - **EBNF・字句先読み・診断優先順位・複合グリフ合成後 BBox・`asm` 静的解析基準の完全整合化**:
    1. 4.3 節 `TypeName` EBNF へ `"tape"` 型構文を受理させ、`fpgm` 引数・戻り値での `tape` 指定が `TH001` ではなく 5.5.3 節規定通り `TH104` へ到達するよう是正。
    2. 4.3 節 `ComputeMember` / `Block` EBNF へ `StabBlock` を受理させ、制御構文直下の `stab` 配置が `TH001` ではなく 5.6.2 節 1 項通り `TH046` へ到達するよう是正（併せて `TH022 > TH032 > TH046 > TH047` の決定論的優先順位を明記）。
    3. `prep` / `fpgm` 内の幾何ハンドル型宣言・仮引数/戻り値宣言において `TH022` が `TH104` / `TH054` に優先する非重複規則を 3.2 節・5.5.3 節・5.5.4 節へ統一（`fpgm_geom_param_prioritizes_TH022`, `fpgm_tape_param_is_TH104`）。
    4. 5.2.6 節・5.5.6 節・`TH063` にて、個別オフセットのみならず複合グリフ展開合成後の `glyf` BBox（`xMin`〜`yMax`）・`head` BBox・`OS/2` 16-bit 垂直メトリクスの `int16`/`uint16` 範囲検証を義務化（`composite_30000_shift_30000_overflows_int16`, `flattened_bbox_int16_implies_head_os2_fit`）。
    5. 2.6.1 節 2 項・3 項にて `HexDigits` / `DecDigits` 直後の `..`（範囲演算子、`in 0x10..0x20` 等）の 2 文字先読み分離を規定（`hex_followed_by_range_is_valid`）。
    6. 3.2.2 節・5.2 節にて `asm { ... }` ブロックの「静的に解析可能」判定基準を単一パス抽象スタック機械として規範定義。
    7. 5.2.7 節 `post` Format 2.0 正規化対象を `[A-Za-z0-9._]` 以外の全文字（ASCII 制御文字含む）へ統一（`post_ascii_control_must_normalize`）、および 2.5.2 節の保護識別子へ `void` を追加し宣言時 `TH011` / 型位置 `TH051` として対称化。
- **7.0.0-rc43**:
  - **`asm` 構造化文法・`SLOOP`/`DELTAP`/`IF` 解析・同時 Zone 0 確保・`>>` 分割・OpenType 完全導出・優先順位統一**:
    1. 4.4 節 `AsmBlock` へ命令境界 `;`・`,` 区切り・大小文字厳格ニモニック・`BYTE` 構文を含む構造化文法を導入（2.6.2 節から `asm` 文字列除外）し、5.2 節の抽象解析を `(ZP0, ZP1, ZP2, loop)` 連続引き継ぎ・`SLOOP`/`DELTAP1..3` 可変長ポップ・`IF/ELSE/EIF` 合流深度 `max(d_outT, d_outF)` へ完全厳密化（`asmIfJoinDepth_nonneg`, `asm_deltap_sloop_sound`）。
    2. 3.2.2 節・5.2 節 `maxTwilightPoints` をコールグラフ到達可能ベース $\text{BaseZ0}_g + \text{AnchorPoints}_g$ へ統一し、仮想アンカーと生 Zone 0 の同時非衝突および未到達 `fpgm` 除外を保証（`twilight_anchors_disjoint_from_asm`）。
    3. 4.3 節へ `CastExpr` / `TypeName` 共通の `>>` 山括弧分割規則を導入し `cast<tape<int, 5>>(0)` 等を整合化（`cast_tape_shr_splits_cleanly`）。
    4. 5.5.3 節 6 項の非負 `PUSHW` 合成域を $[32768, 65535]$（`SLOOP = 65535` 含む）へ拡張し左から右引数評価順を規定（`pushU16Full_safe_and_exact`）。
    5. 5.6.2 節 7 項 `inject_bytecode_glitch = true` の決定論的 Phase 7 命令列（$6 \sim 12$ バイト・スタック深さ $\le 3$）と 4.4 節 `Expr` 化を規定（`glitch_stack_bounded`）。
    6. 5.2 節・5.2.4〜5.2.6 節・7.1.1 節にて `maxp` 全 `uint16` 超過の `TH063` 義務化、`kerning` の `GPOS` 一意出力、`OS/2` (`sTypo*`/`xAvgCharWidth`) と `hhea`/`head`/`loca`/`name` 導出、および AGL 2.0 準拠を確定（`maxp_composite_points_90000_overflows_uint16`, `os2_typo_metrics_fit_int16`）。
    7. `tape<T, N>`（`TH051 > TH022 > TH045 > TH103`）・トップレベル宣言（`tokens`/`metrics`/`kerning` の `TH022`）・単独 `raw_pt(0);`（`TH022 > TH032 > TH007 > TH027`）の優先順位統一、3.6.1 節 `StemPair` 主エッジ `.Outer`/副エッジ `.Inner` 定義（`outerAlign_plus_widthConstrain_no_TH203`）、5.3 節 `compute { unsafe { ... } }` の DoF 算入、および 4.1/5.3 節無ヒント単純グリフ（`.notdef` 含む）の 0 バイト出力を完了。
- **7.0.0-rc44**:
  - **OpenType 物理命令準拠・`asm` Zone ポインタ/状態遷移/Phase 3 物理復元・`glitch` 深度 2・`tape` 値/括弧・`metrics`/`hhea` 整合化**:
    1. 4.4 節 `PUSHB[n]` / `PUSHW[n]` の即値個数範囲を OpenType 1.9.1 物理限界 $0 \le n \le 7$（`0xB0..0xBF`）へ修正（9〜255 個は `NPUSHB`/`NPUSHW`）、`AsmFlags` を整数リテラル限定へ統一し、デッド構文 `AsmLabel` を撤去。
    2. 5.2 節 3 項 `AsmZone0` のレジスタ対応および 2 項スタックポップ順序を OpenType 1.9.1 実態に基づき是正（`MDRP`/`MIRP`/`MSIRP`/`ALIGNRP` $\to$ `ZP1`、`SHP`/`SHPIX`/`IP`/`GC[0..1]`/`SCFS` $\to$ `ZP2`、`MDAP`/`MIAP`/`DELTAP1..3`(`pt_i`先ポップ)/`FLIPRGON`/`FLIPRGOFF`/`UTP` $\to$ `ZP0`；Lean 4 定理 `asm_zone_ptr_opentype_sound`）。
    3. 5.2 節・5.3 節にて `CLEAR[]`（深度 0 化）追加、制御合流後の非 `asm` 文経由時の `Unknown` 維持（`asmControlMerge_stays_unknown_across_nonasm`）、Phase 3 末尾での `asm` 使用時物理状態復元（`PUSHB[0] 1; SZPS[]; PUSHB[0] 1; SLOOP[];`、6 バイト）、および Phase 7 表記 `PUSHB[1] 4, 3; INSTCTRL[];` を統一。
    4. 5.6.2 節 7 項 `inject_bytecode_glitch` の `SHPIX[]` オペコード（`0x38`）および同時スタック増加量（厳密値 **最大 2 要素**）を是正（`glitch_stack_bounded_exact_two`）。
    5. 3.3 節・4.3 節・7.1.2 節にて `VariableDecl` 型注釈・値式としての `tape` 禁止（`TH104`）、`tape<T, N>` 長さ式・要素/スコープ複合優先順位、`TapeLengthExpr` の `[...]` 括弧除外（`tape<int, arr[5 > 3]>`）、および `>>` 例示の整合化（`tape_value_use_is_TH104`, `tape_elem_prioritizes_over_len`）を完了。
    6. 5.2.2 節・5.2.6 節にて `hhea.minRightSideBearing` の幾何学的 RSB 導出と `TH063` 検査、および全グリフ空白時の `head` BBox ゼロ補完を明記（`hhea_geom_rsb_60000_overflows_int16`）。
    7. 3.2.2 節・5.3 節・6.3 節・7.2 節 4 項にて `raw_pt(idx)` の負数/`65535` 超範囲外扱いと DoF 非算入、3.4.3 節・3.5 節 `cast<px>(33554432)` の `TH049`、および `TH022 > TH032 > TH056 > TH014 > TH007 > TH027` 優先順位を確定（`rawPt_stmt_priority_hierarchy`）。
- **7.0.0-rc45**:
  - **Graphics State (`ZP0, ZP1, ZP2, loop`) 境界復元・$\text{BaseZ0}_g$ `Reachable(prep)` 算入・`ALIGNPTS` 補完・`WhenBlock` EBNF 到達性・定数優先順位統一**:
    1. 5.5.4 節 2 項・5.5.3 節 8 項・5.3 節 3 項・5.2 節にて、直接 `asm` を含む `prep` 末尾・各 `fpgm` 関数の入口/出口（`ENDF[]` 直前の共有エピローグ）・グリフ Phase 3 の各 `Shift*` 変位直前（先行 `asm` あり時）および Phase 3 末尾のすべてに `PUSHB[0] 1; SZPS[]; PUSHB[0] 1; SLOOP[];`（6 バイト）自動挿入を規定し、`prep -> glyf`・`caller -> fpgm -> caller`・Phase 3 途上および後続 Phase 4〜7 での状態リークを根絶。あわせて 5.2 節の静的追跡規則で Phase 3 `Shift*` 通過時の `(Const(1), Const(1), Const(1), Const(1))` 正規化を定義（Lean 4 定理 `prep_asm_exit_restores_default_gs`, `fpgm_asm_isolated_entry_exit`, `phase3_shift_normalizes_asm_state`）。
    2. 3.2.2 節 3 項(a)・5.2 節にて $\text{BaseZ0}_{\text{prep}}$ を導入し $\text{BaseZ0}_g$ の定義へ $\max_{f \in \text{Reachable}(\text{prep})} \text{AsmZone0}_f$ を算入、`prep` 呼び出し先 `fpgm` が使用する Zone 0 領域とグリフ仮想アンカーの衝突を完全に排除（Lean 4 定理 `twilight_anchors_disjoint_from_asm` 強化）。
    3. 5.2 節 3 項 `AsmZone0` 参照命令表へ OpenType 1.9.1 標準命令 `ALIGNPTS`（`0x27`；第 1 ポップ `p2` $\to$ `ZP0`、第 2 ポップ `p1` $\to$ `ZP1`）を追加（`asm_zone_ptr_opentype_sound` 拡張）。
    4. 4.3 節 `ComputeMember` および 4.4 節 `UnsafeMember` EBNF へ `WhenBlock` を追加し、5.4 節 2 項・5.5.4 節 2 項・7.1.1 節と整合させて `prep`/`fpgm` 内 `when` が `TH001` ではなく確実に `TH022` へ到達し、かつ `compute`/制御構文内 `when` が `TH056`（`TH022 > TH032 > TH056`）へ到達するよう是正（Lean 4 定理 `when_placement_priority_hierarchy`）。
    5. 3.4.3 節（および 3.2.2 / 5.2.1 / 5.2.2 / 5.2.4 / 5.4 / 5.5.6 / 5.6.2 / 6.1 / 6.3 節）にて、すべての `ConstExpr` 要求文脈における優先順位を **定数性違反（`TH044` / `TH041`） ＞ 期待型不一致（`TH104`） ＞ 値域・境界エラー（`TH031`/`TH052`/`TH063`/`TH108`）** として全節統一（Lean 4 定理 `const_expr_priority_over_type_mismatch`）、および 7.4 節 rc19 履歴の旧節番号注記（当時の 7.5 節、現 7.3 節）を整理。
- **7.0.0-rc46**:
  - **完全 Graphics State 復元・254 頂点 `SHPIX` バッチ分割・相対スタック `+1` 算入・`AsmBlock` EBNF 到達性・`cmap`/`GPOS` 16-bit 整合化**:
    1. 5.2 節・5.3 節 3 項・5.5.3 節 8 項・5.5.4 節 2 項にて、直接 `asm` を含む `prep` 末尾・`fpgm` 関数入口/出口・グリフ Phase 3 末尾の自動復元を `ZP0..2`/`loop` のみから **36 バイト完全 Graphics State 復元列 `RestoreDefaultGS`**（`SVTCA[1]`, `RTG[]`, `FLIPON[]`, `SZPS 1`, `SLOOP 1`, `SDB 9`, `SDS 3`, `SMD 64`, `SCVTCI 68`, `SSWCI 0`, `SSW 0`, `SRP0..2 0`）へ拡張し、`SDB`/`SDS`/`ROFF`/`FLIPOFF`/`SMD`/`SCVTCI` 等の後続グリフおよび Phase 2/4 へのリークを根絶（Lean 4 定理 `restore_default_gs_len_36`, `restore_default_gs_covers_all_regs`）。
    2. 3.6.1 節 2 項・5.3 節 3 項・5.4 節 5 項・5.5.3 節 6 項にて、`EdgeRef.Shift*` および `when` 昇格 `SHPIX[]` が最大 254 頂点単位の `SLOOP` + `SHPIX[]` バッチ分割（動的変位量は事前単回評価し一時スロット退避）を行うよう義務付け、`SLOOP = 65535` 矛盾と `MaxExprStackDepth <= 256`（`TH102`）衝突を解消（Lean 4 定理 `edgeShiftBatch_stack_le_256`）。
    3. 5.2 節・5.3 節 3 項・5.5.3 節 8 項・5.5.4 節 2 項にて、状態復元列の一時スタック消費を絶対値 `2`/`1` から**現在スタック深度 $d_{\text{cur}}$（呼出元滞留値・`asm` 残余値・戻り値を含む）に対する相対一時追加スタック `+1`（ピーク $d_{\text{cur}} + 1$）**へ是正し `TH102` 判定と完全整合化（Lean 4 定理 `gs_restore_relative_stack_peak`）。
    4. 4.3 節 `ComputeMember` へ `AsmBlock` を追加し、`prep`/`fpgm`/`compute`/制御構文内の無印 `asm` が `TH001` ではなく確実に `TH048: UnsafeStackGlitchRequired` へ到達するよう是正（Lean 4 定理 `asm_placement_requires_allow_stack_glitch`）。
    5. 5.2.5 節にて `cmap` Format 4 終端センチネル `U+FFFF` 予約規則（`glyph("\u{FFFF}")` の `cmap` 非登録化）および `length_fmt4 > 65,535` 時の Format 12 単独フォールバックを規定、さらに 5.2.4 節・7.1.1 節 `TH063` にて `GPOS` の `ExtensionPosFormat1`（Lookup Type 9, `Offset32`）チャンク分割と全 `Offset16`/`uint32` 上限検査を義務化（Lean 4 定理 `cmap_fmt4_sentinel_and_fallback_sound`, `gpos_chunk_fits_offset16`）。
- **7.0.0-rc47**:
  - **`RestoreDefaultGS` 42 バイト拡張（`SCANCTRL`/`SCANTYPE` 復元と `[PreserveNativeOutlines]` 保護）・`cmap` Format 4 `idRangeOffset` 圧縮と `TH063` 検査・`EdgeRef.Shift*` 残余スタック込み `TH102` 算入・直線 `fpgm` 呼出時 GS 遷移精密化**:
    1. 5.2 節・5.3 節 3 項・5.3.1 節 2 項・5.5.3 節 8 項・5.5.4 節 2 項にて、`SCANCTRL`（`0`）および `SCANTYPE`（`0`）が `INSTCTRL` とは異なりグリフ単位 `TT_GraphicsState` 変数である OpenType 1.9.1 / FreeType 仕様に基づき `RestoreDefaultGS` へ `PUSHB[0] 0; SCANCTRL[]; PUSHB[0] 0; SCANTYPE[];` を追加して **42 バイト**へ拡張（Lean 4 定理 `restore_default_gs_len_42`, `restore_default_gs_covers_all_regs`）。あわせて `[PreserveNativeOutlines]` グリフが Phase 3 に直接 `asm` を含むか `Reachable(g)` 内に直接 `asm` を含む `fpgm` 関数を持つ場合は Phase 3 完了直後に 7 バイトの `PUSHW[0] 0x07FF; SCANCTRL[]; PUSHB[0] 4; SCANTYPE[];` を自動再発行してドロップアウト制御設定を保全（Lean 4 定理 `preserve_native_post_asm_restore_len_7`）。
    2. 5.2.5 節 4 項・7.1.1 節 `TH063` にて、非標準の `allowFallback`（Format 4 省略）を撤去して Format 4・Format 12 両出力を義務化し、連続 BMP コードポイント区間に対する `idRangeOffset = 0`（定数デルタ）および `idRangeOffset != 0`（`glyphIdArray` 2 バイト/字）の両方式による決定論的セグメント圧縮と、圧縮後も `length_fmt4 > 65,535` 超過時の **`TH063: BinaryFieldOverflow`** 送出を規定（Lean 4 定理 `cmap_fmt4_id_range_offset_packs_10000_glyphs`）。
    3. 5.2 節・5.3 節 3 項・5.4 節 5 項・5.5.3 節 6 項にて、`EdgeRef.Shift*`（および `when` 昇格 `SHPIX[]`）の「スタック空位置評価・絶対 256 非超過」誤記を是正し、現在深度 $d_{\text{cur}}$（先行 `asm` 残余値 $d_{\text{leak}}$ 込み）上での式評価 $d_{\text{cur}} + \operatorname{exprPeak}(\text{dx})$ および 254 頂点バッチ消費 $d_{\text{cur}} + \max((b-1)+w_{\text{pt}}, \ b+w_{\text{dx}})$ を `MaxExprStackDepth <= 256`（`TH102`）へ厳密算入（Lean 4 定理 `edgeShiftBatch_with_residual_sound`）。
    4. 5.2 節の直線基本ブロック内 `fpgm` 呼出に対する `(ZP0, ZP1, ZP2, loop)` 一律 `Unknown` 化を撤廃し、① `Reachable(f)` 非 `asm`（不変維持）、② `f` 直接 `asm`（`(Const(1), Const(1), Const(1), Const(1))` 確定）、③ 間接のみ `asm`（`Const(1)` 維持・その他 `Unknown`）の 3 分岐精密遷移を規定（Lean 4 定理 `fpgm_call_gs_transition_sound`）。
- **7.0.0-rc48**:
  - **Phase 4 `when` `SHPIX` 32-bit 定数一時スロット退避・制御構文/`while` 反復 `asm` 静的解析・`GlyphID` 出現順規定・`ConstrainTo` `SRP0` 非 Touch/DoF 整合・`asm` リセット後 `d_out` 確定・`stab.exceptions` 左辺型限定**:
    1. 5.2 節・5.3 節 3 項・5.4 節 5 項・5.5.3 節 6 項にて、Phase 4（`when (ppem)`）で `SHPIX[]` へ昇格される `EdgeRef` 変位についてもバッチループ直前に定数変位量（32-bit 定数 `65535` 等を含む）を一時スロット $s_{\text{tmp}} \in \text{locals}_g$（$1 \le s_{\text{tmp}} \le 65534$, 幅 $w_s \le 2$）へ退避し `PUSH s_tmp; RS[]` で読み出す規則を義務付け、バッチ相対消費 $\le 256$ 保証と `MaxExprStackDepth`（`d_cur + max(w_s + synthPeak, batchPeak)`）の矛盾を解消（Lean 4 定理 `when_shpix_inline_65535_counterexample`, `when_shpix_scratch_batch_le_256`）。
    2. 3.2.2 節 3 項(b)・5.2 節にて、TrueSharp 制御構文（`if`/`else`/`while`/`for`）本体の `asm` 静的走査、ループ 1 反復での正のスタック増分 $d_{\text{iter1}} > d_0$ による無界成長時の **`TH102: StackDepthExceeded`** 送出、および深度保存ループのバックエッジ状態不動点反復（最大 5 パス・ワイドニング保証）による `AsmZone0` 算入を明文化（Lean 4 定理 `asm_while_positive_stack_triggers_TH102`, `asm_while_szp0_loop_finds_zone0`）。
    3. 5.2.4 節・5.2.5 節 1 項/4 項・5.6.2 節 3 項/7 項にて、`GlyphID = 0`（`.notdef`）を除く全グリフの `GlyphID = 1, 2, ...` がソースコード上の `GlyphDecl` 宣言出現順（Top-to-Bottom）で決定論的に採番されることを明記（Lean 4 定理 `glyphId_source_order_deterministic`）。
    4. 3.6 節・3.6.1 節 1 項・5.3 節にて、`VerticalStemPair.Width.ConstrainTo` / `HorizontalStemPair.Height.ConstrainTo` の `SRP0[]` は `.Outer` を Touch せず、`.Inner` のみ（`MIRP` + `.Inner` `SHP`）を Touch する OpenType / FreeType 実態に合わせ、`ConstrainTo` 単独の DoF 算入先を `.Inner` 所属輪郭のみ（`.Outer` 側が別輪郭で未拘束時は `TH002`）へ是正（Lean 4 定理 `srp0_does_not_touch_outer_dof`）。
    5. 5.2 節 4 項にて、`asm` ブロック内リセット遭遇時のブロック出口深度 $d_{\text{out}}$（$d_{\text{cur}}$）を $\max(p_{\text{before}}, d_{\text{asm\_entry}} + P_{\text{asm}})$ として定義し、後続の `RestoreDefaultGS` / `EdgeRef.Shift*` に対する `TH102` 判定を決定論化（Lean 4 定理 `asm_reset_exit_depth_sound`）。
    6. 5.6.2 節 4 項/6 項・7.1.1 節 `TH014` にて、`stab.displacement.exceptions` の左辺式を有効変位ターゲット型 `EdgeRef` および `PointRef` のみに限定し、`StemPair` / `VerticalStemPair` / `HorizontalStemPair` 等への **`TH014: InapplicableSelectorMethod`** 拒否を明文化（Lean 4 定理 `stab_exceptions_reject_stemPair_TH014`）。
- **7.0.0-rc49**:
  - **非フォールスルー制御構文/`fpgm` `d_leak` 静的解析・`RP0..2`/`SHC`/`SHZ` 間接 Zone 0 追跡・`CINDEX`/`MINDEX` 境界厳密化・構造化 `IF` 分岐レジスタ継承・`IDEF` 明示・`prep` シャドウ退避/`DELTAP` 127 頂点バッチスタック整合化**:
    1. 5.2 節にて、TrueSharp 制御構文内 `asm` 静的解析に非フォールスルー遷移（`return` / `break` / `continue`）を導入し、`if` 内早期リターンによる $d_{\text{join}}$ 汚染、0 バックエッジ `break` ループの偽 `TH102`、および両枝非フォールスルー後の到達不能文を除去するとともに、`while`/`for` バックエッジでは `continue` 経路と末尾経路を個別ワークリスト不動点（最大 5 パス・ワイドニング）で走査して `AsmZone0` 取りこぼしを根絶（Lean 4 定理 `ifReturn_no_pollute_dJoin`, `whileBreak_no_false_TH102`, `whileContinue_backEdge_finds_zone0`）。
    2. 5.2 節・5.5.3 節 8 項にて、非巡回 `fpgm` コールグラフのボトムアップ解析により各関数の確定出口スタックリーク量 $d_{\text{leak}}(f)$ を算定して全呼出元（ループ内呼出を含む）の $d_{\text{cur}}$ へ加算伝播し、リーク関数の反復呼出による `TH102` 検知を保証（Lean 4 定理 `fpgm_dLeak_propagates_to_while_TH102`）。
    3. 5.6.2 節 6 項にて、`stab.displacement.exceptions` 左辺エラー優先順位を 6.3 節と整合する **`TH014` ＞ `TH007` ＞ `TH044` ＞ `TH104`** へ是正し、`raw_pt(0).AlignToGrid()` / `.ShiftX()` 等で確実に `TH014` が優先されるよう統一（Lean 4 定理 `stab_exceptions_TH014_prioritizes_over_TH007`）。
    4. 5.2 節 3 項にて、`SRP0`/`SRP1`/`SRP2` をポップ時 Zone 0 算入から除外し、代わりに全 7 状態レジスタ `(ZP0, ZP1, ZP2, loop, RP0, RP1, RP2)` を追跡して `MDRP`/`MIRP`/`MSIRP`/`ALIGNRP`（`RP0` via `ZP0`）、`SHP[1]`/`SHC[1]`/`SHZ[1]`/`IP`（`RP1` via `ZP0`）、`SHP[0]`/`SHC[0]`/`SHZ[0]`（`RP2` via `ZP1`）の間接 Zone 0 参照を FreeType 仕様通り厳密算入（Lean 4 定理 `rp_indirect_zone_deref_sound`）。
    5. 5.2 節 2 項にて、`CINDEX`/`MINDEX` の有効定数範囲を `1 <= k <= depth - 1`（インデックス値ポップ後の残余深度基準）へ修正し、範囲外定数および `k = Unknown` 時は 5.2 節 4 項リセットへ送るよう規定（Lean 4 定理 `cindex_mindex_strictly_below_depth_and_unknown_resets`）。
    6. 5.2 節 4 項にて、構造化 `IF ... [ELSE ...] EIF` が `IF` 突入前の全 7 状態レジスタを両枝へ継承するよう修正し、かつ単一分岐枝内リセットとブロック全体リセットの適用境界を無矛盾に整理（Lean 4 定理 `asm_if_inherits_regs_and_branch_reset`）。
    7. 5.2 節・7.2 節 5 項にて、`maxInstructionDefs = 0` 固定に伴い `IDEF`（`0x89`）を 5.2 節 4 項の静的リセット対象および 7.2 節 5 項の未定義／実装依存動作として明記（Lean 4 定理 `idef_triggers_reset_and_undefined`）。
    8. 5.2 節・5.5.1 節・5.5.4 節 2 項にて、`prep` 末尾シャドウバックアップ保存列（`PUSH s_bak; PUSH s; RS[]; WS[];`）の終端深度 $d_{\text{prep\_end}}$ 上の一時スタック消費（$s \ge 32768$ 時 `+3`、$s < 32768$ 時 `+2`）を `MaxExprStackDepth` / `TH102` に算入（Lean 4 定理 `prep_shadow_save_stack_peak_sound`）。
    9. 3.6.1 節 2 項・5.2 節・5.4 節 5 項・5.5.3 節 6 項にて、`EdgeRef` に対するネイティブ未昇格 `DELTAP1..3` を 1 バッチ最大 `127` 頂点単位（相対消費 $2b + 1 \le 255 \le 256$、現在深度 $d_{\text{cur}}$ 込み $d_{\text{cur}} + 2b + 1$ を `MaxExprStackDepth` / `TH102` 算入）へ分割出力するよう規定（Lean 4 定理 `edgeDeltap_127_batch_le_255`）。
- **7.0.0-rc50**:
  - **ループ第 2 パス以降 `TH102` 統一・`MayLeakAsm` `SWAP[]`/一時退避保護・`fpgm` `CLEAR[]` 呼出元消去検知・`CALL`/`FDEF` プロローグピーク算入・`DELTAP` 127 例外ペア分割**:
    1. 5.2 節にて、ループの無界スタック成長判定（$d_{\text{back}} > d_0 \Rightarrow \text{TH102}$，5.2 節 4 項リセット後の $d_{\text{out}}$ が後続 `update; cond` 経由で $d_{\text{back}} > d_0$ に到達した場合を含む）を第 1 パス（$\mathcal{B}_1$）のみならずワークリスト不動点反復・最終ワイドニングパスの全パス $m \ge 1$（$\mathcal{B}_m$）へ統一拡張し、`SLOOP 3` 消費後に第 2 パスで `loop = Const(1)` へ移行して毎反復 `+2` 成長するケース等の `Stack_Overflow` 見逃しを根絶（Lean 4 定理 `while_pass2_positive_stack_triggers_TH102`）。
    2. 5.2 節・5.3 節 3 項・5.5.1 節・5.5.2 節 2 項・5.5.3 節 6 項/8 項・7.2 節 1 項にて、$d_{\text{leak}}(f) > 0$ または `HasAsmReset(f)` の関数呼出を含む式述語 `MayLeakAsm(Expr)` を定義し、`while`/`for` 条件評価後 `offset_to_end` プッシュ＋`SWAP[]; JROF[];`、代入・`EdgeRef.Shift*` 一時格納の `RHS` 先評価＋`PUSH slot; SWAP[]; WS[];`、二項演算 `A op B` の左辺スクラッチ退避＋`RS[]; SWAP[]; <op>`、および多引数 `fpgm` 呼出の先行引数退避・逆順 `RS[]` 再プッシュを規範規定として追加（`fpgm` 内アンダーフロー・リセット時呼出元破壊を 7.2 節 1 項へ明記；Lean 4 定理 `mayLeakAsm_jrof_swap_preserves_pc`, `mayLeakAsm_ws_swap_writes_correct_slot`, `mayLeakAsm_binop_and_call_preserve_operands`）。
    3. 5.2 節・5.5.3 節 8 項・7.2 節 1 項にて、`fpgm` 関数内の `CLEAR[]`（`0x22`）を単なる局所スタック `0` 化ではなく 5.2 節 4 項静的リセット対象（`HasFpgmClear(f)` / `MustFpgmClear(f)`）かつ `d_call_base > 0` 下での呼出元スタック消去による 7.2 節 1 項未定義動作として位置付け、全経路 `CLEAR[]` 呼出後は生存基底 `0` 基準へ更新して後続 `POP[]` 等のアンダーフローを捕捉（Lean 4 定理 `fpgm_clear_wipes_caller_stack_to_zero`）。
    4. 5.2 節・5.5.3 節 6 項にて、`fpgm` 関数呼出時の `MaxExprStackDepth` / `TH102` ピーク算定へ `PUSH FunctionID; CALL[];` の $d_{\text{call\_base}} + N + w_{\text{fid}}$ および `FDEF` 先頭引数格納プロローグ `PUSH slot_i; SWAP[]; WS[];` の $d_{\text{call\_base}} + \max_{1 \le i \le N}((N - i + 1) + w(\text{slot}_i))$（各 32-bit 合成幅 $w \in \{1, 2\}$ 込み）を算入（Lean 4 定理 `fpgm_call_fid_and_prologue_slot_peak_sound`）。
    5. 5.2 節・5.4 節 5 項・5.5.3 節 6 項にて、`EdgeRef` 等のネイティブ `DELTAP1..3`（9〜56 PPEM）分割基準を「最大 127 頂点」から「頂点数 $B \times$ 帯域内 PPEM 数 $M$ から展開される **`(arg, pt)` 例外ペア最大 `127` 組**（$1 \le k \le 127$, 相対消費 $2k + 1 \le 255 \le 256$）」へ修正し、複数 PPEM 範囲指定時のスタック 256 超過を防止（Lean 4 定理 `deltap_127_pair_batch_bounds_multi_ppem`）。
- **7.0.0-rc51**:
  - **多引数 `Arg_1` 単独 `MayLeakAsm` 退避・`PointRef.Shift*` 保護・ループオフセット全算入・`d_min_rem` / `d_leak_after_clear` 厳密定義・`tape` 複合代入順序是正・退避/再読込ピーク定量化・3.6.1 表現統一**:
    1. 5.5.3 節 6 項にて、多引数 `fpgm` 呼出のスクラッチ退避トリガを `i >= 2` から **`1 <= i <= N`（先頭引数 `Arg_1` のみが `MayLeakAsm` で後続 `Arg_2..N` が純粋式である場合を含む）** へ拡張し、`callee(leaker(), 10)` における `slot_2` リーク誤格納および `Arg_1`/`Arg_2` 反転を防止（Lean 4 定理 `mayLeakAsm_arg1_only_call_preserves_all_args`）。
    2. 5.2 節・5.3 節 3 項にて、`PointRef.ShiftX(dx)` / `PointRef.ShiftY(dx)` へ `MayLeakAsm(dx) == true` 時の `<dx>` 先評価 $\to$ `SVTCA`（および直接 `asm` 時 `SZPS 1; SLOOP 1;`）$\to$ `PUSH pt; SWAP[]; SHPIX[];` 保護ローワリングおよびピーク式 $\max(\operatorname{peak}(\text{dx}), \ d_{\text{after\_dx}} + w_{\text{pt}})$ を追加し、リーク値による `pt` 誤ポップ・範囲外頂点破壊を根絶（Lean 4 定理 `pointRef_shift_mayLeakAsm_swap_protects_pt`）。
    3. 5.2 節にて、5.5.2 節 2 項ループ展開の実バイトコード（ケース A の事前 `offset_to_end` プッシュピーク $d + w_{\text{off\_end}}$ と `[cond]` 基底 $d + 1$、ケース B の分岐前ピーク $d_{\text{cond\_out}} + w_{\text{off\_end}}$、`break;` の $d_{\text{cur}} + w_{\text{off\_break}}$、`continue;` の $d_{\text{cur}} + w_{\text{off\_continue}}$、バックエッジ `JMPR[]` の $d_{\text{upd}} + w_{\text{off\_start}}$）を `MaxExprStackDepth` / `TH102` へ厳密算入（Lean 4 定理 `loop_jump_offset_stack_peaks_catch_TH102`）。
    4. 5.2 節にて、抽象状態へ `(d_cur, d_min_rem)` および非クリア／クリア後経路分離を導入し、`d_leak_nonclear(f)`, `d_leak_after_clear(f)`（`CLEAR[]` 以後の基底 `0` 継続追跡により `CLEAR[]` 以前の `PUSH` を混入させない）, `d_leak_after_clear_min(f)` と呼出後 `d_min_rem` 更新・`POP[]` アンダーフロー検査を厳密定義して `d_min_rem` 未定義・意味逆転・4 項 (b) 矛盾・偽 `TH102` を解消（Lean 4 定理 `fpgm_partial_clear_dMinRem_catches_underflow`, `fpgm_preClear_pushes_do_not_leak_after_clear`）。
    5. 5.5.1 節 2 項にて、`MayLeakAsm(RHS) == true` 時の `tape` 複合代入 `arr[idx] op= RHS;` で `PUSH s_old; RS[]; SWAP[]; <op>;` をアドレス計算 `PUSH s_addr; RS[]; SWAP[]; WS[];` より前に実行するよう命令列順を是正し、かつ `MayLeakAsm(idx) == true` 単独時の添字先評価＋`s_addr` 退避を規定（Lean 4 定理 `tape_compound_assign_mayLeakAsm_order_sound`）。
    6. 5.2 節にて、全 `MayLeakAsm` 退避・再読込ステップ（`v = RHS;`, `v op= RHS;`, `arr[idx] (=|op=) RHS;`, `A op B` の $s_{\text{lhs}}$, 多引数 `CALL[]` の $s_k$ 退避／逆順 `RS[]`）の定量スタックピーク式（$w \in \{1, 2\}$ 込み）を明記し、3.6.1 節 2 項の Phase 4 ネイティブ `DELTAP1..3` 記述を「最大 `127` 組の `(arg, pt)` 例外ペア」へ統一（Lean 4 定理 `mayLeakAsm_spill_and_reload_peaks_exact`）。
- **7.0.0-rc52**:
  - **全命令 `d_min_rem` 統一規則・ループ 1 回以上反復正常出口合流・`fpgm` 2 成分 `(Comp_nc, Comp_clr)` & 4 項 (b) 非クリア保護・`void` `return;`/`}` 無控除・`IP` `RP2` 間接 Zone 0・`EdgeRef` `SHPIX` ピーク `max(w_s, 1+peak)` 修正・正規 32-bit 合成列 `PushConst32`・`tape` 定量ピーク明記**:
    1. 5.2 節（1 項・2 項・4 項）にて、`PUSH` 系（`d_cur`・`d_min_rem` 双方へ `+count`）、`DUP`/`ADD`/`SUB`、`SZP*`/`SRP*`/`SLOOP`、`SHP`〜`FLIPPT`/`DELTAP`〜`C`、およびその他すべての OpenType 1.9.1 標準固定スタック入出力命令に対し、消費前 `d_cur < pops || d_min_rem < pops` アンダーフロー検査と成功時 `(d_cur - pops + pushes, d_min_rem - pops + pushes)` の統一更新規則を規定し、`CLEAR[]; PUSHB[0] 5; POP[];` の偽リセットおよび `maybe_clear` 後 `MDAP` 等のアンダーフロー見逃しを解消（Lean 4 定理 `unified_dMinRem_push_and_fixed_ops_sound`）。
    2. 5.2 節（ループ規則 2〜5 項）にて、ループ合流出口へ 0 回経路・`break` 経路だけでなく $\ge 1$ 回反復後に `cond == false`（`JROF[]`）で正常終了する全反復パスバックエッジ集合 $\mathcal{B}_{\text{all}}$（$d_{\text{back}} < d_{0, k}$ 縮小枝の最低生存寄与 `0`、および `cleared_back == true` 伝播を含む）を追加し、`while (i < n) { asm { CLEAR[]; } i += 1; }` の `HasFpgmClear` 喪失および縮小ループ後の `POP[]` 偽安全判定を修正（Lean 4 定理 `loop_exit_includes_positive_iter_clear_and_shrink`）。
    3. 5.2 節にて、`fpgm` 内解析を 2 成分 `(Comp_nc, Comp_clr)` として全制御文・`callee()`・ループにわたり定式化し、`maybe_clear` 等混在呼出（627 行）での非クリア経路 `d_leak_nonclear` 水増し・偽 `TH102` を解消するとともに、4 項 (b) トップレベルリセットを `fpgm` 以外の `prep`/`glyf` 含む全 `CLEAR[]` / `MustFpgmClear` 適用かつ非クリア分岐側ベース維持へ是正（Lean 4 定理 `fpgm_two_component_avoids_false_TH102`）。
    4. 5.2 節にて、`return [Expr];`（`void` 関数の式なし `return;`）および `void` 関数本体ブロック終端 `}` の暗黙脱出時に戻り値 `1` 要素控除（`d_cur - 1`）を行わず `(d_cur, d_min_rem)` および出口 `RestoreDefaultGS` `+1` ピークを記録するよう修正（Lean 4 定理 `void_return_and_implicit_exit_no_deduct`）。
    5. 5.2 節 3 項の `RP2`（`ZP1`）間接 Zone 0 参照命令一覧へ **`IP`** を追加（Lean 4 定理 `ip_indirect_rp2_zp1_adds_asmZone0`）。
    6. 5.2 節・5.3 節 3 項・5.5.2 節 2 項・5.5.3 節 6 項にて、一意な正規 32 ビット合成列 `PushConst32(v)` と決定的プッシュ幅 $w(v) \in \{1, 2, 3\}$（`65535` 時 `3`、任意 32-bit 整数も確定）を固定し、`PointRef.Shift*` の `[0, 65534]` 限定を撤廃して `raw_pt(65535)` や `raw_pt(70000)` も `w(pt)` で厳密検査（Lean 4 定理 `pushConst32_width_deterministic_and_pointRef_65535`）。
    7. 5.2 節・5.3 節 3 項・5.4 節 5 項にて、`EdgeRef.Shift*`（`MayLeakAsm(dx) == false`）および `when` 昇格 `SHPIX[]` の一時スロット格納ピークを誤加算式 $d_{\text{cur}} + w_s + \operatorname{peak}$ から正確な物理ピーク **$d_{\text{cur}} + \max(w_s, \ 1 + \operatorname{peak})$** へ修正し、さらに 5.2 節に `arr[idx] (=|op=) RHS;` 全パターンの定量スタックピーク式を明記（Lean 4 定理 `edgeShift_store_peak_exact_no_double_count`）。
- **7.0.0-rc53**:
  - **`PushConst32(v)` 正上位 32-bit オーバーフロー根絶・`while`/`for` `CLEAR[]` バックエッジ偽 `TH102` 解消・`MaxExprStackDepth` ピーク式整合・4 項 (b) 当該ブロック `CLEAR[]` 限定・短絡 `&&`/`||` 静的解析規則確立**:
    1. 5.5.3 節 6 項・5.5.2 節 2 項にて、`PushConst32(v)` の $v \in [2147450880, 2147483647]$（$\text{hi} = +32768$ で `32768 * 65536 = 2^31 > INT32_MAX` となる上位域）を $\text{hi} = 32767$ 上限＋残差 2 段加算（`v = 2147483647` 時 `ADD 32767; ADD 1;`）へ分離し、$w(v) = 2$ を維持したまま全 32-bit 整数域 $[-2^{31}, 2^{31}-1]$ において中間オーバーフローが絶対に生じないことを証明（Lean 4 定理 `pushConst32_all_int32_safe_and_exact`）。
    2. 5.2 節（ループ規則 2〜5 項）にて、`d_back > d_{0, k}` 即座 `TH102` 判定を当該反復で `CLEAR[]` を通過しない非クリア経路（`cleared_back == false`）のみに限定し、`prep`/`glyf`/既存 `Comp_clr` 付き `fpgm`・複数 `CLEAR[]` 枝を問わず `cleared_back == true` の到達状態は絶対深度基底としてワークリストへ投入するよう修正（Lean 4 定理 `loop_cleared_backedge_no_false_TH102`）。
    3. 5.2 節（618 行）・5.3 節 3 項・5.4 節 5 項・5.5.1 節にて、`relPeak(E)` と `opRelPeak(op)`（2 オペランド `[A_val, B_val]` の上に積まれる追加高さ）を厳密定義し、`arr[idx] op= RHS;` パターン 1・2 を `+ 3 + opRelPeak(op)` へ整合化、`v op= RHS;`（`MayLeakAsm(RHS) == true`）へ `peak(RHS)`・`d_after_rhs + 1 + opRelPeak(op)`・`d_after_rhs + w(slot_v)` を追補、`A op B`（`MayLeakAsm(B) == true`）へ両辺ピークおよび `<op>` ピークを追補、ならびに重複記号 `d'` を `d_post_store` へ統一（Lean 4 定理 `opRelPeak_compound_assign_and_binop_exact`）。
    4. 5.2 節 4 項 (b) にて、トップレベルリセット時に出口深度 $d_{\text{out}}$ を `0` 基点へリセットできる範囲を「リセットが発生した現在の `asm` ブロック内部で全到達経路が `CLEAR[]` を通過済み（`cleared_in_current_block == true`）」のみに厳格限定し、先行 `MustFpgmClear` 呼出後や先行別ブロック由来の `Comp_clr` 後に `CLEAR[]` を持たない `asm` ブロックで `d_asm_entry` が脱落する不具合を解消（Lean 4 定理 `block_reset_uses_entry_base_unless_cleared_in_block`）。
    5. 5.2 節にて、5.5.5 節の `&&` / `||` 短絡論理展開（`[A]; DUP[]; [NOT[];] IF[]; POP[]; [B]; ELSE[]; EIF[];`）に対する決定的抽象状態遷移・`DUP[]` $+1$ ピーク検査・`ELSE`/`IF` 分岐別成分（`MustFpgmClear` / `d_min_rem`）保持・`EIF[]` 点ごと `reg` 合流規則を新設（Lean 4 定理 `short_circuit_dup_peak_and_branch_reg_sound`）。
- **7.0.0-rc54**:
  - **スカラー代入非リーク側スタックピーク修正・リセット後 `P_{asm_post_reset}` 厳密化・Phase 2 `SHP` 254 頂点バッチ分割規定・ループワークリスト `reg` 保持タイミング一意化・`ForUpdate` EBNF 整合化および残余記号・Phase 4/7 残余加算明示**:
    1. 5.2 節（618 行）・5.5.1 節（866 行）にて、スカラー代入・初期化 `v = RHS;` / `var/val v = RHS;` の `MayLeakAsm(RHS) == false` 通常展開（`PushConst32(slot_v); [RHS]; WS[];`）に対する定量ピーク式 $d_{\text{cur}} + \max(w(\text{slot}_v), \ 1 + \operatorname{relPeak}(\text{RHS}))$ を分岐明記し、`d_cur = 254`, `v = 1 + 2;` で `slot_v` 先積みによる実スタック `257 > 256` 超過を `TH102` で漏れなく捕捉するように是正（Lean 4 定理 `scalar_assign_nonleak_slot_first_peak_catches_257`）。
    2. 5.2 節 4 項 (a)/(b)（684〜685 行・623 行）にて、`cleared_in_block == true`（`IF/ELSE` 両枝 `CLEAR[]` 通過後の合流など）でリセットが発生した際の出口深度を「最後の `CLEAR[]` 以降」基準の $\max(p_{\text{since\_clear}}, \ P_{\text{asm\_after}})$ からリセット時点直前までのクリア後最大深度＋リセット発生点以降プッシュ総和の和 **$p_{\text{since\_clear}} + P_{\text{asm\_post\_reset}}$** へ改め、`IF { CLEAR[]; PUSH 253; } ELSE { CLEAR[]; } EIF; BYTE 0xFF; PUSH 4;` での過小評価（`253` 誤認 vs 実深度 `257`）を根絶（Lean 4 定理 `block_reset_cleared_post_reset_no_underestimate`）。
    3. 3.6.1 節 1 項・5.2 節（618 行）・5.3 節 2 項にて、Phase 2 の `SHP[0]` / `SHP[1]` 非代表点追従についても 1 バッチ最大 `254` 頂点単位（`PUSHB[0] b; SLOOP[]; <b PushConst32(pt)>; SHP[0/1];`, $1 \le b \le 254$、`RP1`/`RP2` 不変・ピーク $\le 255 \le 256$）の分割出力を必須化し、256 頂点以上の実用高精細／CJK エッジでの `TH102` / 実機 `Stack_Overflow` を根絶（Lean 4 定理 `phase2_shp_254_batch_bounds_stack_le_255`）。
    4. 5.2 節 ループ規則 4 項にて、総反復回数上限 `4` 回に達する前の通常ワークリスト反復では新たに到達した `cleared_back == true` の `(compKind, d_base, d_min_back, reg_back)` も `reg_back` をそのまま保持して走査すること、および `reg` 全 `Unknown` 化による非再投入 1 パス収束は 4 回上限到達時の未収束フォールバック時に限ることを一意化し、第 2 パスの `AsmZone0` / `SLOOP` 取りこぼしと無界連鎖を同時に解消（Lean 4 定理 `loop_worklist_preserves_cleared_reg_before_cap`）。
    5. 4.3 節 EBNF の `ForUpdate ::= AssignExpr | Expr ;` 修正による 5.1 節 `TH027` 整合、5.2 節・5.5.1 節での $d'_{\text{idx}} = d_{\text{after\_idx}} - 1$・$d_{\text{pre\_rhs}}$ 明示定義、5.2 節への Phase 4 昇格 `SHPIX[]` `MPPEM` 条件判定ピークおよび Phase 7 `stab` エンジン本体相対ピーク $\operatorname{stabRelPeak}$ の算入明記、ならびに 5.5.1 節大規模 `prep` `tape` に関する実用的注記を完了。
- **7.0.0-rc55**:
  - **Phase 2 `SHP[1]`/`SHP[0]` 参照点レジスタ基準是正（実機 FreeType 検証済）・`tape[idx]` 読み出し/Safe クランプ正規列ピーク・純粋/退避多引数呼出ピーク・単項/キャスト `unaryOpRelPeak`・スクラッチ非干渉 Liveness 明記**:
    1. 5.3 節 2 項（781〜783 行）および 3.6.1 節 1 項（314 行）にて、Phase 2a（$Y$ 軸）/ 2b（$X$ 軸）の追従命令が座標軸ではなく**参照点レジスタ選択**（`MDAP` 主/単独エッジ `.Outer` は `RP1` 参照の `SHP[1]`、`MDRP`/`MIRP` 副エッジ `.Inner` は `RP2` 参照の `SHP[0]`）に基づくことを明記・是正し、Phase 2a `MDAP`・Phase 2b `ConstrainTo`・`StemPair.AlignToGrid` での非代表点置き去りを解消（Lean 4 定理 `phase2_shp_register_selection_sound`）。
    2. 3.3 節・5.2 節・5.5.1 節にて、Safe モード `clamped_idx` の追加 Storage 0 正規展開 `[idx]; PUSHB[0] 0; MAX[]; PushConst32(N - 1); MIN[];`（$\operatorname{relPeak}(\text{clamped\_idx}) = \max(\operatorname{relPeak}(\text{idx}), \ 1 + w(N - 1))$）および式中の `tape[idx]` 読み出しピーク（非リーク時 $d_{\text{cur}} + \max(\operatorname{relPeak}(\text{clamped\_idx}), \ 1 + w(\text{base}))$、リーク時 $\max(\operatorname{peak}(\text{clamped\_idx}), \ d_{\text{after\_idx}} + w(\text{base}))$）を明記し、`d_cur = 254, base = 32768` での `257 > 256` 超過捕捉を確定（Lean 4 定理 `tape_read_and_safe_clamp_peak_catches_257`）。
    3. 5.2 節（625 行）・5.5.3 節 6 項（917 行）にて、純粋（非退避）逆順プッシュ呼出の引数評価ピーク $\max_{1 \le k \le N}(d_{\text{call\_base,max}} + (N - k) + \operatorname{relPeak}(\text{Arg}_k))$ および退避パスの先行/末尾引数評価ピーク $\operatorname{peak}_{d'_{k-1}}(\text{Arg}_k)$・$\operatorname{peak}_{d'_{N-1}}(\text{Arg}_N)$ を明記（Lean 4 定理 `pure_multi_arg_reverse_push_peak_catches_257`）。
    4. 5.2 節（618 行）・5.5.8 節 4 項にて、単項・キャスト演算子 $\text{op}_u \in \{+, -, !, \sim, \text{cast}\langle T \rangle\}$ の $\operatorname{unaryOpRelPeak}(\text{op}_u)$ 定義（`~E` の全 `int32` 無溢れ `PUSHW[0] -1; SWAP[]; SUB[];` を含む）と非リーク／`MayLeakAsm` 定量ピーク式を追補、かつ 5.2 節（589 行）・5.5.1 節（864 行）に生存期間重複スクラッチスロット間の非干渉（Disjoint Liveness）を MUST 規定（Lean 4 定理 `unary_cast_and_bitwise_not_int32_safe`）。
    5. 5.2 節（656 行）へ `if/else` 制御合流時 `reg` `Unknown` 化に関する実用注意文、5.2 節（618 行）へ Phase 2 幾何命令・Phase 5 `InterpolateBetween` (`SRP1`/`SRP2`/`IP[]`) への $d_{\text{cur}}$ 算入明示、および 6.1 節（1058〜1059 行）へ `VerticalPair.Leftmost` / `Rightmost` の `TH004` 明記統一を反映。
- **7.0.0-rc56**:
  - **実フォント 308 書体（FreeType `FT_LOAD_PEDANTIC` / HarfBuzz 実機検証）に基づく実用互換性・OpenType テーブル規定完備**:
    1. 5.2.7 節 `post` Format 2.0 許容文字集合へ標準ハイフン `-` を追加した **`[A-Za-z0-9._-]`** へ拡張し、かつ複数文字名の部分正規化（許容区間を保持し非許容文字のみ `uniXXXX` / `uXXXXX` 展開＋ `_` 区切り結合）を導入して、現代の Noto 系フォント等で一般的な `koKai-lao`・`candraBindu-gujarati`・`U+0000` 等の短名での `TH043` 過誤失敗を解消（Lean 4 定理 `post_hyphen_allowed_and_partial_escape_bounds`）。
    2. 5.2.2 節および 7.1.3 節 `TH201` にて、`metrics(...) { advance = 0.funits; }` を明示宣言したゼロ幅結合記号に対する `TH201: MetricOverlap` 警告抑止と実務注記を追加し、あわせて `metrics` 省略時の自動導出式を $\text{advanceWidth} = \max(0, \ x_{\max} + \min(|x_{\min}|, \ 32767))$ へ是正して $x_{\min} = -32768$・$x_{\max} \ge -32767$ 極値輪郭での $\text{rsb}_{\text{geom}} = 32768$ 溢れ（偽 `TH063`）を根絶（Lean 4 定理 `metrics_xmin_min_int16_auto_advance_safe`）。
    3. 5.2.6 節にて、`head.flags` の条件付き Bit 1 設定（全グリフ $\text{lsb} == x_{\min}$ 時 `0x0007`、差異あり時 `0x0005`）・`head.macStyle = 0`・`hhea` キャレット傾き既定値、および `OS/2` Version 4 の残余全必須フィールド（`usWeightClass = 400`, `usWidthClass = 5`, `fsType = 0`, 添字/取消線既定値, `ulUnicodeRange1..4`, `ulCodePageRange1..2`, `fsSelection = 0x0040`, `usFirstCharIndex`/`usLastCharIndex`, `'x'`/`'H'` 由来 `sxHeight`/`sCapHeight`, `usMaxContext`）を完全規定（Lean 4 定理 `head_flags_and_os2_v4_fields_valid`）、あわせて `1000` UPEM フォント移植スケーリング注記を追加。
    4. 6.1 節・7.2 節 10 項にて `Baseline` / `CapHeight` 許容帯域（$\pm 20\text{.funits}$）・`Contour[i].Extremes` の全点 Off-curve フォールバック／単点輪郭挙動／同点時最小番号決定則を確定しつつ `VerticalPair`/`HorizontalBar` 斜体・曲線判定を整理し（Lean 4 定理 `extremes_contour_all_offcurve_and_single_point_total`）、5.5.6 節へ `compose` の平行移動限定注記、5.2.5 節へ `cmap` Format 4 疎配置 8,188 セグメント理論上限注記、5.2 節へ多頂点 `DELTAP` `BytecodeLen_g` (`TH111`) 実務注記を追補。
- **7.0.0-rc57**:
  - **実フォント 308 書体 + Fontconfig (`fc-query`) / HarfBuzz / Ghostscript 統合監査に基づく OpenType テーブル厳密決定化と部分メトリクス補完整合化**:
    1. 5.2.6 節 `OS/2.usFirstCharIndex` / `usLastCharIndex` について、BMP と非 BMP（`U+10000` 以上）の双方が存在する混合フォント（実書体 137/137 で観測）でも OpenType 1.9.1 規格どおり **`usLastCharIndex = 0xFFFF`**（非 BMP が 1 文字でも存在すれば常に `0xFFFF`、`usFirstCharIndex = min(BMP)`）となるよう確定是正（Lean 4 定理 `os2_last_char_index_smp_uses_0xFFFF`）。
    2. 5.2.6 節 `OS/2.ulCodePageRange1/2` について曖昧な「等」表現を撤廃し、`cmap` 収録スカラー集合からの決定的ビットマスク算出表（Latin 1..Vietnamese, Thai, JIS, SC/TC, Korean, Mac Roman、予約ビットおよび `ulCodePageRange2 = 0`）を完全定義するとともに、`name` テーブル Format 0 の必須 6 レコード（`NameID = 1..6`, `(3, 1, 0x0409)` UTF-16BE 昇順ソート、`PostScriptName` ASCII `[A-Za-z0-9._-]` 1〜63 B 制約）を具体化（Lean 4 定理 `codepage_and_name_table_deterministic_valid`）。
    3. 5.2.2 節および 7.1.3 節 `TH201` にて、`metrics` 部分省略時（`advance` 省略・`rsb` 省略）の自動導出式を確定済み `lsb` 基準の $\min(65535, \ \max(0, \ \text{lsb} + W + \min(|\text{lsb}|, \ 32767)))$ へ是正し、明示 `lsb` 指定時の負 `rsb_geom` 誤警告・`lsb = -32768` 時の `32768` 溢れ・大 `lsb + W` 時の偽 `TH063` を解消するとともに、ゼロ幅結合記号（`advance == 0`）の `TH201` 抑止条件を正負偏りのない完全対称規則（`rsb` 省略または `rsb == rsb_geom` のみ抑止）へ改定（Lean 4 定理 `metrics_explicit_lsb_auto_advance_symmetric_safe`）。
    4. 5.5.6 節 1 項に複合グリフ `BytecodeLen_g > 0` 時の最終コンポーネント `WE_HAVE_INSTRUCTIONS` (`0x0100`) ビット必須設定および `instructionLength` + 命令列配置を明記（Lean 4 定理 `composite_last_component_instructions_flag_sound`）し、あわせて 6.1 節 `CapHeight` を 5.2.6 節と整合（`'H'` 不在または空白時は `head.yMax` 代替）させつつ非ラテン書体におけるダイアクリティカルマーク上振れ実務注記を追加。
- **7.0.0-rc58**:
  - **FreeType 6.18.3 (`FT_LOAD_PEDANTIC` / v35 & v40 / LP64) / HarfBuzz 6.0.0 実機検証に基づく幾何命令・64bit VM ビット演算・多引数呼出スタック追跡・OpenType 複合フラグの完全厳密化**:
    1. 5.2 節および 5.5.3 節 6 項にて、多引数関数呼出 `f(Arg_1, ..., Arg_N)` の呼出時・再読込ピーク・`CALL` 遷移および戻り遷移において `Arg_1..N`（特に `MayLeakAsm` な先頭引数等）の評価後基準状態 `(d_post_args, d_min_post_args)` を定義し、先行引数リーク（例: `callee(leak254(), 1)` での `257 > 256` 超過見落とし）と `MustFpgmClear` 引数経由時の偽 `TH102` の双方を根絶（Lean 4 定理 `mayLeakAsm_call_uses_post_args_base`）。
    2. 5.3 節 2 項・5.3.1 節 1 項にて、`MDRP`/`MIRP` 命令の正規 5 ビットフラグを明文化し、`[PreserveNativeOutlines]` 時は `round` (`0x04`) のみならず `minimum_distance` (`0x08`) もクリアする **`MDRP[0x00]` (`0xC0`) / `MIRP[0x00]` (`0xE0`)** を必須化（通常時は `MDAP[1]`=`0x2F`, `MDRP[0x1D]`=`0xDD`, `MIRP[0x1D]`=`0xFD`）して 1.0 px 未満微細ステムの 64 subpx 膨張崩壊を解消、あわせて `MIRP[0x00]` の `cvt_cut_in = 68` 注記を明示（Lean 4 定理 `preserve_native_mdrp_mirp_flags_clear_min_dist`）。
    3. 3.6 節・3.6.1 節 1 項・5.3 節（DoF / 2 項 / 3 項）にて、`Width/Height.ConstrainTo(TokenRef)` の `.Outer`（`.Outer.AlignToGrid()` 未指定軸）に対して Phase 2 先頭で **`MDAP[0]` + `SHP[1]`（`b >= 1` のみ最大 254 頂点バッチ、`b == 0` 時は `SLOOP`/`SHP` 完全省略）** を出力する方式 A へ確定し、単一文字 `"O"` 等での `IUP` による `.Outer` 追従（ステム幅崩壊）を防止するとともに `ConstrainTo` の `.Outer` DoF 算入および全 `SLOOP`/`SHP`/`SHPIX` 命令の `b == 0` 省略規則を統一（Lean 4 定理 `constrainTo_outer_mdap0_prevents_iup_collapse`）。
    4. 3.2.2 節 3 項(a)・5.2 節・5.3 節 5 項にて、標準 Phase 5 `InterpolateBetween` は `AnchorPoints_g = 0` のまま元の `Zone1.org` を保持して Zone 1 実輪郭点上で純粋 `IP[]` 実行する設計を明文化し、拡張で Zone 0 仮想アンカーを確保する場合の `SCFS[]` による `Zone0.org = (0, 0)` 未初期化落とし穴と `MIAP[0]` 初期化要件を明記（Lean 4 定理 `scfs_leaves_zone0_org_zero_and_pure_zone1_ip`）。
    5. 5.5.8 節 3〜4 項・7.2 節 7 項および新設 **7.3.5 節**にて、FreeType LP64 実機（`FT_Long = int64` で `1 << 31 = +2147483648` となる環境）および 32-bit VM 双方で一致するビット論理演算（`&`, `|`, `^`；約 185〜242 B、`opRelPeak <= 34`）および動的算術右シフト（`>>`；約 160〜180 B、`opRelPeak <= 64`）の小型ループ規範列を確立（bit 31 の `< 0` 分岐分離および `cnt > 1` によるマスク上限 `2^30` 維持；Lean 4 定理 `bitwise_and_ashr_64bit_vm_safe_exact`）。
    6. 5.5.6 節 1 項にて複合グリフコンポーネントの `uint16 flags` 全 16 ビット（`0x0001`, `0x0002`, `0x0004=0`, `0x0020`, `0x0100`, `0x0200=0` 等）を厳密決定化（Lean 4 定理 `composite_component_flags_deterministic`）し、あわせて 5.5.4 節 `TARGET_LIGHT` 注記・6.1 節 `CapHeight` 空白/不在限定（`yMax == 0` 有輪郭 `'H'` の誤フォールバック回避）・5.2.6 節 `OS/2.ulCodePageRange1` CJK 明確化および `head.flags` Bit 2 固定決定則を反映（Lean 4 定理 `capHeight_empty_vs_zero_ymax_contour`）。
- **7.0.0-rc59**:
  - **FreeType `TT_RunIns` 後方ジャンプ・総命令数上限適合（0 バックジャンプ共有 `fpgm` ヘルパ＋`stab` 16 倍アンロール）・`MIRP[0x00]` `cvt_cut_in` 記述是正・§7.3.5 擬似コード／サイズ精度修正および §5.2/§7.4 保守注記・表記統一**:
    1. 5.2 節・5.5.2 節・5.5.3 節 5 項・5.5.8 節・7.3.2〜7.3.5 節にて、FreeType `TT_RunIns` の後方ジャンプ上限（`prep`: `200` 回［※`rc61` で `100` 回、さらに `rc62` で `min(300, 100 × num_glyphs)` へ訂正］、`glyf`/`fpgm`: `min(200, 100 + 10 × (npts - 1))` 回［※`rc62` で `min(100 × num_glyphs, 100 + 10 × (npts - 1))` へ訂正］、約 `1,000,000` 命令上限；`FT_LOAD_PEDANTIC` で `err = 139 [0x8B]`・`FT_LOAD_DEFAULT` でサイレント中断）へ完全適合させるため、7.3 節の整数除算 `tdiv_pos`（`u <= 33,554,431` `DIV[]` 高速パス込み）・`schrage`・`mod_mul_div`・`bitop`・`ashr` を **0 バックジャンプ展開済み共有 `fpgm` コンパイラヘルパ `FDEF` 群**（使用時のみ自動合成、全ヘルパ合計約 `4,642 B`［※`rc60` にて実測 `~15.8〜16.1 KB`・全拡張込み `~18.9〜19.6 KB`、`rc61` で `~15.8〜16.2 KB` / `~18.9〜19.7 KB` へ訂正］・`d_leak = 0`・1 呼出あたり後方ジャンプ `0` 回）として規定し、`maxFunctionDefs` / `BytecodeLen_fpgm` / `AllocatedFuncFrameSize` / `opRelPeak` への算入と 5.5.2 節実務注記を明文化（Lean 4 定理 `freetype_backjump_cap_and_0_backjump_fpgm`, `tdiv_div_fastpath_exact_and_safe`）。
    2. 5.6.2 節 3 項・5 項にて、`stab` の `select = All` 頂点反復ループへ **16 倍ループアンロール**（総後方ジャンプ数 $\lceil P / 16 \rceil$ 回、例：$P = 500$ で `32` 回 $\le 100 \le \min(200, 100+10(npts-1))$）および 0 バックジャンプ共有 `fpgm` ヘルパ呼出を義務化し、実機 FreeType `6.18.3`（`FT_LOAD_PEDANTIC` / `v35` & `v40`）上でのエラー `0` 実行を規範保証［※`P = 500 Continuous` 完走保証は `~1,000,000` 総命令数上限の見落としにつき `rc60` にて撤回・実測上限表へ訂正］（Lean 4 定理 `stab_16x_unroll_bounds_500_pts`）。
    3. 5.3.1 節 1 項の `MIRP[0x00]` に関する事実誤認注記を訂正し、FreeType / OpenType 仕様上 `cvt_cut_in = 68` 比較は `round` ビット（`0x04`）有効時に限り適用されるため、`MIRP[0x00]`（`round=0, min_dist=0`）は `cvt_cut_in` フォールバックを行わず原距離との差に関わらず常にスケーリング済み CVT 値を直接適用することを明記（Lean 4 定理 `preserve_native_mirp_0x00_no_cvt_cutin`）。
    4. 7.3.5 節 1〜2 項にて、共有 0 バックジャンプ `fpgm` ヘルパ構成と併せて旧来インラインループ版 `>>` のバイトコード長（`286 B`）・未定義 `while (stack_top != 0)` 擬似コードの `DUP[]; PUSH offset_to_end; SWAP[]; JROF[]; ... POP[];` 置換・および 2 項コード本体への `if (cnt > 1) { in_m += in_m; out_m += out_m; }` 直接明記を実施（Lean 4 定理 `bitop_and_ashr_0_backjump_unroll_exact`）。
    5. 5.2 節 4 項に `prep`/`glyf` 単一成分でのループ内片枝 `CLEAR[]` に対する意図的保守 `TH102` 判定注記を追加（Lean 4 定理 `glyf_single_component_conditional_clear_conservative`）し、7.4 節 `7.0.0-rc34` 欄の誤記 `INSTCTRL[3, 4]` を `INSTCTRL[4, 3]` へ訂正。
- **7.0.0-rc60**:
  - **プレ GA 総合監査に基づく静的スタック解析健全化 4 件・`TH112` 呼出深度上限・共有ヘルパ定量表／サイズ是正・`stab` 100 万命令上限撤回訂正・`shl` / `tape` 0 バックジャンプ化・空白グリフ／v7.0.0 プロファイル境界明確化**:
    1. **静的 `asm`/ループ解析の健全性修正 4 件（5.2 節）**: (a) 4 項 (a)/(b) の `P_asm` / `P_asm_post_reset` へ `PUSH*`/`NPUSH*` に加えて全固定非分岐 VM 命令の正の純増分 $\sum \max(0, \text{pushes} - \text{pops})$（`DUP`, `DEPTH`, `MPPEM`, `MPS` 等）を算入し、`P_asm_post_reset` をリセット契機命令**自身を含む（inclusive）**集計へ修正（`asm_reset_counts_nonpush_positive_gain_ops`）；(b) `prep`/`glyf` 単一成分の `may_clear`（`||`）と `must_clear`（`&&`、ループ出口では常に `must_clear_entry` 維持）を分離し、`while (c1) { while (c2) { asm { CLEAR[]; } } asm { PUSHB[0] 1; } }` が確実に `TH102` となるよう是正（`nested_loop_may_vs_must_clear_sound`）；(c) 深度保存非クリアバックエッジで `d_min_back < d_min_entry` 時の `d_min_rem := 0` 即時ワイドニングおよびワークリストキーからの `d_min_back` 除外（`loop_dMinRem_decay_widens_to_zero`）；(d) 旧総反復上限 `4` 回および非再投入フォールバック `(b)` を廃止し、バケット `(compKind, d_base)` ごと最大 2 具象 `reg_back`＋吸収頂点 1 回の最大 3 回走査（`prep`/`glyf` 最大 771 回、`fpgm` 最大 1,542 回）かつ新規バケット無制限投入へ刷新（`loop_worklist_per_bucket_terminates_and_chains`）。あわせて `DEBUG` (`0x4F`)・`GETVARIATION` (`0x91`) をリセット契機・7.2 節 5 項へ追加。
    2. **静的呼出スタック深度上限 `TH112: CallStackOverflow` および共有ヘルパ定量表（5.2 節・5.5.2 節・5.5.3 節 9 項・7.1.2 節）**: 共有コンパイラヘルパを含む帰納的呼出ネスト深度の上限を `32`（`TT_MAX_CALL_STACK`）と規定し、超過時は **`TH112: CallStackOverflow`** を送出（`call_stack_depth_cap_32_sound`）。全共有ヘルパ（`tdiv_pos`, `signed_tdiv`, `signed_mod`, `schrage`, `mod_mul_div`, `lerp32`, `bitop`, `shl`, `ashr`, `tz_0..tz_11`）の `peak_internal` / `funcStorage` / `callDepth` / サイズ目安表、ならびに `opRelPeak`（`>>` = `62` 等）・`unaryOpRelPeak`・`stabRelPeak` の決定論的規範値を追加し、`maxStackElements` が FreeType 内部 `+32` 余白に非依存である旨および `prep`（`0x00` でも `err = 139/130` 失敗）と `glyf`（`0x00` でサイレント打ち切り）の失敗モード差・`LOOPCALL >= 199`［※`rc61` で `prep 100 / glyf min(200, 100 + 10 × (npts - 1))`、さらに `rc62` で `prep min(300, 100 × ng) / glyf min(100 × ng, 100 + 10 × (npts - 1))` へ訂正］を明文化。
    3. **`stab` 100 万命令上限の実測訂正・`signed_tdiv`/`signed_mod`/`lerp32` 共有化・ヘルパサイズ実測是正（5.6.2 節・7.3.2〜7.3.3 節・7.3.5 節）**: `rc59` の `stab P = 500 Continuous err = 0` 記述を撤回し、後方ジャンプ上限（`P <= 1,600 / 3,200`）と総命令数上限（`~1,000,000`：`Discrete k=10` `~143`、`Continuous k=10` `~54`、`Continuous k=10^9+7` `~20`）の二重上限を明記。`signed_tdiv`, `signed_mod`, `lerp32` を共有 `fpgm` ヘルパへ編入して 16 倍アンロール内のインライン肥大化（`32 × ~2,029 B = 64,928 B`）を防止し、7.3.5 節の共有ヘルパ合計サイズを `rc59` の誤記 `4,642 B` から実測値（コア 5 種 `~15.8〜16.1 KB`、全拡張込み最悪 `~18.9〜19.6 KB < 65,535 B`［※`rc61` で `schrage 147 B` / `tz 226 B` 反映により `~15.8〜16.2 KB` / `~18.9〜19.7 KB` へ微修正］）へ是正（`rc60_helper_suite_size_and_peak_table_sound`）。
    4. **動的 `A << N` 共有ヘルパ `shl` および `tape<T, N>` 0 バックジャンプ初期化（3.3 節・5.5.8 節・7.3.5 節 3 項）**: 動的左シフトを 5 段ビット選択 0 バックジャンプ共有ヘルパ `shl`（`~211 B`, `opRelPeak = 2`）へ置換（`shl_5stage_0_backjump_exact`）。`tape<T, N>` ゼロ初期化を $N \le 16$ インライン直線展開・$N > 16$ 二進展開階層ヘルパ `tz_0..tz_k`（$k \le 11$、`N = 65,534` でも `0` バックジャンプ・深度 `12 <= 32`・約 `208 B`［※`rc61` で `226 B`、呼出側 `120 B → 137 B` へ訂正］・約 `348,097` 命令・ピーク `3`）へ確定し（`tape_zero_stratified_tz_covers_65534`）、グリフ先頭 `prep` シャドウ復元列のピーク（`2` / `3`）・サイズ（約 `8〜14 B/slot`、実用上限約 `4,681〜8,191` スロット）も 5.2 節・5.5.1 節へ算入。
    5. **実用フォント適合・OpenType 明確化・v7.0.0 プロファイル境界（3.6 節・4.1 節・4.1.1 節・5.2.2〜5.2.7 節・5.3 節・5.5.4 節・6.1 節・7.2 節 11 項）**: 単一垂直ステムでの `Leftmost == Rightmost` 同一静的拘束を冪等化（`TH203` 抑止）、輪郭数 0 の空白単純グリフは静的解析実施の上でバイナリ `BytecodeLen_g = 0`（`loca[i] == loca[i+1]`）出力に統一、`[Render(...)]` へ `gasp` 非影響の任意 `bool` 引数 `PreserveClearTypeV40`（既定 `false`、`true` で `INSTCTRL[4, 3]` 省略；予約語追加 0）を追加、空白グリフ省略 `rsb` の `int16` `TH063` 除外および既定 `advanceWidth` 細分化（ゼロ幅制御 `{U+200B..U+200D, U+2060, U+FEFF}` → `0`、語間空白 `{U+0020, U+00A0}` → `512`、その他 → `2048`）、`OS/2.ulUnicodeRange` Bit 57（SMP 時のみ `1`）・複合グリフ $O(V + E)$ メモ化 DAG DP・6.1 節オーバーシュート／多輪郭注記、および 7.2 節 11 項に TrueSharp v7.0.0 プロファイル固定／対象外仕様一覧を整備（`rc60_metrics_selector_unicode_and_opcodes_sound`）。
- **7.0.0-rc61**:
  - **FreeType 2.12.1 (`6.18.3`) 実機 VM 矛盾 2 件の是正・共有 `fpgm` ヘルパ定量表／サイズ／`mod_mul_div` 返却規約・`opRelPeak(*)`／シャドウ復元ピーク整合・`cmap` Format 12 和集合／Format 4 `32,751` 上限・`head`/`post`/`OS/2` 決定論化・診断優先順位補完**:
    1. **FreeType `prep` 後方ジャンプ／`LOOPCALL` 実機上限および `ClearType v40` $Y$ 軸挙動是正（4.1.1 節・5.5.2 節・5.5.4 節・5.5.8 節・7.3.5 節）**: `prep` の後方ジャンプ上限および `LOOPCALL` 上限を誤記 `200` から実機 **`100` 回**（`100` 成功・`101` で `FT_LOAD_DEFAULT = 0x00` 下でも `err = 139 [0x8B]`）へ是正し、`glyf`/`fpgm` の `LOOPCALL` 上限を旧固定 `199` から後方ジャンプと同一 **`min(200, 100 + 10 × (npts - 1))` 回**へ統一［※`rc62` で双方とも `num_glyphs` 依存の正確な FreeType `ttinterp.c` 規定式 `min(300, 100 × ng)` / `min(100 × ng, 100 + 10 × (npts - 1))` へ改定］。`PreserveClearTypeV40 = true` 注記へ、`v40` 後方互換下で Phase 7 `stab`（`IUP` 後 `SHPIX`）が **$X$・$Y$ 両軸で無視**され、Phase 3 `ShiftY` / Phase 4 `DELTAP` も $Y$ 軸未 Touch 頂点では $Y$ 軸上で無視される実機挙動を明記（`rc61_freetype_prep_100_loopcall_and_v40_y_axis`）。
    2. **共有 `fpgm` ヘルパ定量表・`schrage` / `tz_0..tz_11` サイズ・`lerp32` 呼出関係整合（3.3 節・5.2 節・5.5.3 節 9 項・7.3.3 節・7.3.5 節）**: `schrage` を `tdiv_pos` 呼出正規版（`callDepth = 2`, `3 / 7`, `peak_internal = 6`, 約 `147 B`；LP64 `DIV(2147480810, 127773) = 1075648 >> 6 = 16807 ≠ 16806` 注記および 15-bit リーフ任意版 `895 B` / `callDepth = 1` 併記）へ統一し、`signed_tdiv`（`peak_internal = 6`, `2 / 6`）・`mod_mul_div`（`peak_internal = 7`, `7 / 11`）・`lerp32`（`peak_internal = 8`, `12 / 23`、内部呼出 `signed_tdiv`・`mod_mul_div` へ訂正）・`unaryOpRelPeak(cast<funits>(px)) = 7`・`tz_0` `116 B`／`tz_0..tz_11` `226 B`／`N = 65,534` 呼出側 `137 B`・合計サイズ（コア 5 約 `15.8〜16.2 KB`、全一式約 `18.9〜19.7 KB`）を一貫更新（`rc61_helper_table_tz_and_schrage_consistent`）。
    3. **`opRelPeak(*) = 3` 整合および `mod_mul_div` 2 値返却プロトコル（5.2 節・7.3.1 節・7.3.3 節・7.3.4 節）**: 7.3.1 節の 0 スクラッチ純スタック展開（`CINDEX 2` + `PushConst32(-33554432)` 幅 `2`）の実ピーク $d_{\text{ops\_base}} + 5$ に合わせて `opRelPeak(*)` を `2 → 3` へ是正（`s_B` 退避任意版 `2` 併記）。`mod_mul_div(a, w, k)` の返却規約を「商 $Q$ のみ VM スタック返却（`d_leak = 0`）、非負剰余 $R \in [0, k - 1]$ は `selfStorage = 7` 内の非再入専用スロット `s_mmd_rem` へ格納し呼出元が直ちに `RS[]` 回収」として明文化（`rc61_mul_stack_peak_and_mmd_rem_protocol`）。
    4. **シャドウ復元ピーク式・`d_exit`・`continue` 6 つ組・`GPV`/`GFV`・陳腐化行番号修正（5.2 節・5.5.1 節）**: グリフ先頭シャドウ復元列のピークを `prep` 側と対称な $\max(w(s), 1 + w(s_{\text{bak}}))$（$s_{\text{bak}} \ge 32768$ 時 `3`、未満時 `2`）へ修正し、$d_{\text{exit}} = d_{\text{leak\_path}} + \text{ret}$ を明示、`continue;` を 6 つ組（`may_clear_back`, `must_clear_back`）へ統一、固定正純増命令例へ `GPV[]` (`0x0C`, `+2`)・`GFV[]` (`0x0D`, `+2`) を追加、旧行番号参照（`625 行` / `634 規則`）を節・規則名参照へ置換（`rc61_shadow_restore_d_exit_and_gpv_gfv_sound`）。
    5. **`cmap` Format 12 全マッピング和集合・Format 4 単一区間上限 `32,751`・`GPOS` 実務注記（5.2.5 節・7.2 節 11 項）**: Format 12 出力時は `(3, 10)` 優先選択に備え必ず全集合 $C_{\text{BMP}} \cup C_{\text{SMP}}$ を収録する旨を規範化し、Format 4 `idRangeOffset` 単一区間上限の誤記 `32,756` を厳密値 **`32,751`**（`32,752` で `65,536 > 65,535`）へ訂正。7.2 節 11 項へ `GPOS` `DFLT/dflt` フォールバックの実務注記を追加（`rc61_cmap_format12_union_and_fmt4_32751`）。
    6. **`OS/2.ulCodePageRange1` 空白除外および `head` / `post` 固定フィールド決定論化（5.2.6〜5.2.7 節）**: `OS/2.ulCodePageRange1` Bit 0 / Bit 29 から単独空白 `U+0020` / `U+00A0` を除外し、`head`（`fontRevision = 0x00070000`, `lowestRecPPEM = 8`, `created = modified = 0`, `fontDirectionHint = 2`）および `post` Format 2.0（`version = 0x00020000`, `italicAngle = 0`, `underlinePosition = -150`, `underlineThickness = 100`, `isFixedPitch`, `minMem*/maxMem* = 0`）を固定決定化（`rc61_codepage_excludes_space_and_head_post_fixed`）。
    7. **構文先読み・`ROUND[0..2]`・`raw_pt` 代入／`WhenAction` 未定義関数優先順位（4.3 節・4.4 節・5.1 節・5.4 節 2 項・6.3 節）**: `ForUpdate` の 1 トークン先読み注記と `ROUND[0..2]`/`NROUND[0..2]`（OpenType 1.9.1 で `3` 予約）例示を追加し、`raw_pt(0) = 1;` の優先順位（`TH022 > TH032 > TH007 > TH008`）および `WhenAction` 内未定義関数呼出の優先順位（`TH014 > TH057`）を確定（`rc61_rawpt_assign_and_when_undef_priority`）。
- **7.0.0-rc62**:
  - **FreeType 2.12.1 (`ttinterp.c`/`ttgload.c`)・OTS (`ots.cc`)・23 システム等幅書体監査に基づく `prep` 0 バイトスキップ条件／Dead `fpgm` 整合・`num_glyphs` 依存後方ジャンプ／`LOOPCALL` 精密式・`isFixedPitch`／空複合グリフ／空 `cmap` 実務注記の確定**:
    1. **`PreserveClearTypeV40 = true` 下での 0 バイト `prep` テーブル出力抑止（OTS 適合）および Dead `fpgm` 省略統一（4.1 節・5.2 節・5.5.3 節 5 項・5.5.4 節 2 項）**: ヒント付きグリフが存在し `[Render(..., PreserveClearTypeV40 = true)]` が指定されかつ `prep` が空の場合、旧 4.1 節の「全グリフ無ヒント時のみ `prep` スキップ」規則と `INSTCTRL[4, 3]` 省略規定が矛盾し OTS が無条件拒否する 0 バイト `prep` テーブルを生む欠陥を解消し、最終合成 **`BytecodeLen_prep == 0` のときは常に `prep` 出力をスキップ**（`fpgm` / `GPOS` と統一）するよう是正。あわせて静的検査後の未到達（Dead）ユーザー `fpgm` 関数はバイナリ `FDEF` 出力・`maxFunctionDefs` からも除外でき［※`rc63` で除外 MUST へ統一］、出力 `FDEF` 数 `0`（`BytecodeLen_fpgm == 0`）時は `fpgm` テーブルをスキップする旨を 4.1 節・5.2 節・5.5.3 節 5 項間で完全統一（Lean 4 定理 `rc62_prep_zero_skip_and_dead_fpgm_omission`）。
    2. **FreeType `ttinterp.c` 後方ジャンプ・`LOOPCALL` 上限の正確な `num_glyphs` 依存式への訂正（5.5.2 節 2 項・5.5.8 節 3 項・5.6.2 節 3 項・7.3.5 節）**: `prep` の固定 `100` 上限および `glyf`/`fpgm` の固定 `min(200, 100 + 10 × (npts - 1))` 上限を FreeType 2.12.1 実機（`ng = 1..10, npts = 4..20` 実測）と一致する正確な **`prep: min(300, 100 × num_glyphs)`**（`100` / `200` / `300`）および **`glyf`/`fpgm`: `min(100 × num_glyphs, 100 + 10 × (npts - 1))`**（`ng = 1, npts = 8 → 100`, `ng = 3, npts = 15 → 240`, `ng = 10, npts = 20 → 290`）へ訂正し、`stab` 16 倍アンロールの後方ジャンプ適合上限（$\lceil P / 16 \rceil \le \min(100 \times \text{ng}, 100 + 10(npts-1))$、$P \le 1,600 / 3,200 / 4,800$）も整合更新（Lean 4 定理 `rc62_freetype_num_glyphs_jump_and_loopcall_caps`）。
    3. **`post.isFixedPitch`・全空白複合グリフ・全空白 `.notdef`・空 `cmap` 実務注記の整備（4.1 節・5.2.5 節 4 項・5.2.7 節・5.3 節・5.5.6 節 1 項）**: `AllGlyphs` に含まれる `.notdef`（既定 `1024`）や `0` 幅結合記号が `isFixedPitch = 1` に影響する実務注意、全コンポーネント展開後頂点数 `0` の空複合グリフでは FreeType 2.12.1 が `WE_HAVE_INSTRUCTIONS` 命令を実行せずスキップする実機挙動、および全空白文字＋明示空 `.notdef`（0 バイト `glyf`）／`numGroups = 0` 完全空 `cmap` の OTS バリデーション注意を追記（Lean 4 定理 `rc62_is_fixed_pitch_and_empty_composite_notes`）。
- **7.0.0-rc63**:
  - **プレ GA 最終整合性精査に基づく任意／必須表現およびセクション間例外の完全統一**:
    1. **未到達（Dead）`fpgm` 関数除外の `MUST` 義務化（4.1 節・5.2 節・5.5.3 節 5 項）**: 5.2 節の `maxFunctionDefs = Count(ReachableUserFunctions) + Count(ReferencedCompilerHelpers)` および `AllocatedFuncFrameSize`・`maxTwilightPoints`・連続 `Function ID (0, 1, ...)` 規則との自己矛盾を根絶するため、4.1 節・5.2 節・5.5.3 節 5 項における静的検証後の未到達 Dead `fpgm` ユーザー関数のバイナリ `FDEF` 出力および `maxFunctionDefs` からの除外を「除外でき（MAY）」から **「必ず除外しなければならない (MUST)」** へ統一（Lean 4 定理 `rc63_dead_fpgm_omission_must_equal_max_function_defs`）。
    2. **5.3 節 Phase 7 `stab` の `INSTCTRL[4, 3]` 発行規則に対する `PreserveClearTypeV40 = true` 例外の明記（5.3 節 7 項）**: 4.1 節および 5.5.4 節 2 項の `PreserveClearTypeV40 = true` 時 `INSTCTRL[4, 3]` 出力抑止規定との不整合を解消するため、5.3 節 7 項に「4.1.1 節の `PreserveClearTypeV40 = true` 指定時を除く」例外注記を明記し、全節間で `INSTCTRL[4, 3]` 出力条件を完全一致化（Lean 4 定理 `rc63_prep_instctrl_cross_section_consistent`）。
    3. **Lean 4 統一仕様モジュール `Spec63.lean` による 1 対 1 形式化と内部仕様・旧 RC 隔離の完全是正**: `OpenTypeAlignment.lean` 内の廃止済み旧規則（`rc48`〜`rc62` の `SRP0` 非 Touch モデル、二重加算ストアピーク、`postFpgmCallDepth`、`multiArgReloadMaxPeak`、`tapeCompoundNonLeakPeak`、旧 `blockResetExitDepth`、4 回ワークリスト上限、`emitTH201Warning`、`rc57` 空白込みコードページ表、`rc59`/`rc60` 上限等）をすべて `HistoricalCounterexamples` 名前空間へ完全隔離するとともに、v7.0.0-rc63 の §2〜§7.3 全規範（予約語 45 個・保護識別子 44 個・`Render` 引数 5 個・§3.6 セレクタ行列・Render/INSTCTRL/0B `prep`/Dead `fpgm` MUST 統一・共有ヘルパ 10 種定量表・FreeType `num_glyphs` 上限・`maxp`/OpenType 全 15 ビット `ulCodePageRange1`・診断コード全 80 種）を単一正本として `Spec63.lean` に 1 対 1 形式化し、その突合により検出された **`cast<int>(px)` の `unaryOpRelPeak = 5` および §7.3.4 `signed_tdiv(px, 64)` 展開規則の欠落**、**§5.5.4(2)・§5.3(7) と §4.1 間の `INSTCTRL[4, 3]` 発行条件（`prep` 命令単独・0 輪郭空白単純グリフ除外）の表記不整合**、および **§7.3.5 共有ヘルパ合計サイズ下限丸め表記（`15,697 B` → 約 `15.7 KB`、`18,834 B` → 約 `18.8 KB`）** を仕様側・Lean 側双方で同時是正した（全 7 モジュール統合無矛盾定理 `spec63_master_consistency` および `spec63_no_cross_section_contradiction`）。
    4. **自然言語仕様本文全体の `NormativeLaw.lean` 形式化（全節構造・全相互参照 300 件・全義務/禁止/例外規則・定数しきい値・診断優先順位 DAG・定義語 DAG）**: §1〜§7.3 全 82 節の見出し・全 300 件の節相互参照・全 `(MUST)`/`(MUST NOT)`/`(MAY)` 自然言語規範条項を原文引用（verbatim quote）付きで Lean 4 構造データとして形式化し、相互参照切れ 0・義務/禁止/任意の法規範矛盾 0・定数不一致 0・診断優先順位サイクル 0・循環定義 0 を証明（定理 `normative_law_master_audit`）。併せて本検証で見つかった **§5.2.7 `post` 複数コードポイント列における不要な「一貫変換してもよいが」任意表現の撤廃**（`(MUST)` 決定論規則との緊張解消）および **§5.6.2(1) `prep`/`fpgm` 内 `stab` 禁止注記からの `compute/` 誤記削除**（§4.1/§4.3 EBNF 整合）を仕様書へ反映した。



