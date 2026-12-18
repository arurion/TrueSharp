# TrueSharp (True#) 言語仕様書 (Language Specification)

- **バージョン**: 7.0.0-rc33
- **作成日 / 最終更新日**: 2026-11-19
- **ステータス**: Release Candidate 33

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
- **幾何プロパティ・修飾子**: `Width`, `Height`, `Extremes`, `Leftmost`, `Rightmost`, `Middle`, `Outer`, `Inner`, `Top`, `Bottom`, `Left`, `Right`
- **幾何操作メソッド**: `AlignToGrid`, `ConstrainTo`, `InterpolateBetween`, `Shift`, `ShiftX`, `ShiftY`
- **破壊・制御列挙子（文脈キーワード）**: `RandomSinglePoint`, `All`, `Discrete`, `Continuous`
- **Unsafe フラグ**: `IgnoreDof`, `RawPoints`, `AllowStackGlitch`, `AllowCorruptor`
- **組み込み関数**: `raw_pt(point_index: int) -> PointRef`（低級物理頂点参照関数。呼び出しには `unsafe(RawPoints)` が必須）
- **名前空間**: `Tokens`

**保護規定**: 上記 2.5.2 節に列挙されたすべての識別子を、ユーザー定義の変数（`var`/`val`）、メモリテープ（`tape`）、ユーザー定義関数（`fn`）、または仮引数（`Param`）の識別子として宣言することは禁止される (MUST NOT)。違反時はコンパイルエラー **`TH011: DuplicateIdentifier`** を送出する。なお、`tokens` ブロック内のトークン名定義（および `Tokens.ident` による参照）は `Tokens` 名前空間内に隔離されているため、上記識別子と衝突することなく合法的に使用可能である。

### 2.6 リテラル (Literals)

#### 2.6.1 数値および単位付きリテラル (Dimensioned Literals)
字句解析における最長一致（Maximal Munch）による減算演算子との競合を避けるため、数値リテラル自体は符号を含まない。負数は構文解析フェーズにおいて単項演算子 `-` としてパースされ、定数畳み込み（Constant Folding）される。16 進数表記による寸法指定（例: `0x80.funits`）は合法であり、コンパイル時に 10 進整数へと定数畳み込みされる。

数値および単位付きリテラルの有効範囲および丸め規則は以下の通り厳格に検証される (MUST)：
1. **`IntLiteral`**: 単独の `IntLiteral` の有効範囲は $[0, 2147483647]$（`0x7FFFFFFF`）である。ただし、丸括弧等を介さず直前に単項演算子 `-` が 1 回直接前置された式 `-IntLiteral` においては、符号付き 32 ビット整数最小値 $-2,147,483,648$ を表現するため、リテラル部 `2147483648`（`0x80000000`）までが許容される。これを超過した場合はコンパイルエラー **`TH049: IntegerOverflow`** を送出する。
2. **`FUnitsLiteral` / `FramesLiteral`**: 単項 `-` 適用後の整数値が $[-2147483648, 2147483647]$ の範囲に収まらなければならない。範囲超過時はコンパイルエラー **`TH049: IntegerOverflow`** を送出する。
3. **`PixelLiteral`**: 数値部 $v$（単項 `-` 適用後）は、精度誤差を避けるため厳密 10 進・有理数演算による対称四捨五入（Round half away from zero）を用いて 26.6 固定小数点整数へと変換される (MUST)：
   $$\text{raw}_{26.6} = \operatorname{sgn}(v) \left\lfloor |v| \times 64 + 0.5 \right\rfloor$$
   変換後の 26.6 固定小数点値が $[-2147483648, 2147483647]$ を逸脱した場合はコンパイルエラー **`TH049: IntegerOverflow`** を送出する。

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
ダブルクォーテーション `"` で囲まれた文字列（`glyph`, `metrics`, `kerning`, `compose`, `asm` 等の宣言・命令引数専用であり、式の中では使用できない）。エスケープシーケンスとして `\n`, `\t`, `\"`, `\\` のほか、BMP 外（追加多言語面: SMP 等、`U+0000`〜`U+10FFFF`）を含む Unicode スカラー値を記述するための 16 進エスケープ `\u{X...}`（1〜6 桁の 16 進数）をサポートする (MUST)。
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
すべて小文字の型名として定義される。実行時ストレージおよび `fpgm` 関数のパラメータ・戻り値型として格納・受け渡し可能なスカラー型である。
- **`int`**: 符号付き 32 ビット整数（$-2,147,483,648 \sim 2,147,483,647$）。なお、実行時の算術オーバーフローは未定義動作（7.2 節）とする。
- **`bool`**: 真偽値（TrueType VM 上では `1` または `0`）。
- **`funits`**: フォント設計空間の整数絶対寸法型（Font Units）。
- **`px`**: 描画空間の 26.6 固定小数点ピクセル寸法型。
- **`frames`**: リアルタイム破壊エンジンにおける離散時間ステップ型。

### 3.2 幾何ハンドル型と参照規則 (Geometric Handle Types)
グリフ内の頂点集合・トポロジー関係・CVT 参照を表す **コンパイル時幾何ハンドル型（Compile-Time Handle Types）** である。
これらはコンパイル時に静的解決されるメタオブジェクトであり、**TrueType VM の実行時メモリ（可変変数 `var`, `tape<T, N>`, および `fpgm` 関数引数・戻り値）へ格納・受け渡しすることはできない (MUST NOT)**。`var` 宣言の型または初期化式に幾何ハンドル型を指定した場合はコンパイルエラー **`TH054: NonStorableType`** を送出する。不変エイリアス束縛（`val p = VerticalPair.Leftmost;` 等）として宣言された場合に限り、Storage スロットを消費しないコンパイル時エイリアスとして利用可能である。

#### 3.2.1 幾何ハンドル型の継承・階層と種別
- **`Selector`**: 幾何要素の抽象基底型。`PointRef`, `EdgeRef`, `StemPair`（およびその具象サブタイプ）は `Selector` のサブタイプである。
- **`PointRef`**: 単一の代表頂点参照（`Contour[i].Extremes.Top`, `raw_pt(int)`）。
- **`EdgeRef`**: 輪郭上の境界線分参照（`.Outer`, `.Inner`, `.Top`, `.Bottom`, `.Left`, `.Right`, `Baseline`, `CapHeight`）。生成元のトポロジーに基づき、**水平エッジ（$Y$ 軸拘束・変位）** または **垂直エッジ（$X$ 軸拘束・変位）** の方向属性を保持する。
- **`StemPair`**: 2 つの平行境界エッジからなるステムペアの抽象基底型。内部的に以下の 2 つの直交サブタイプに分化される：
  - **`VerticalStemPair`**（$\subset$ `StemPair`）: 垂直方向（左右境界）のステムペア（`VerticalPair.Leftmost`, `VerticalPair.Rightmost`）。
  - **`HorizontalStemPair`**（$\subset$ `StemPair`）: 水平方向（上下境界）のバーペア（`HorizontalBar.Middle`）。
- **`TokenRef`**: CVT トークンへのコンパイル時バインド参照型。`Tokens.val_ident` が `ConstrainTo` メソッドの引数として渡された場合にこの型として解決される（`Selector` のサブタイプではない）。

#### 3.2.2 トポロジー中間式・輪郭インデックス制約・トワイライトゾーン確保
1. **トポロジー中間エンティティ**:
   `Tokens`, `VerticalPair`, `HorizontalBar`, `Contour[expr]`, `Contour[expr].Extremes` および `StemPair.Width` / `StemPair.Height` はメンバーチェーンまたはインデックスアクセスの中間構造であり、単独の式や変数束縛の値として評価することはできない (MUST NOT)。単独評価された場合はコンパイルエラー **`TH014: InapplicableSelectorMethod`**（`Tokens` 名前空間に対する未知トークン参照は **`TH005: UndefinedToken`**）を送出する。また、`Contour` に対するインデックスなしアクセス（`Contour.Extremes` 等）や関数呼び出し形式（`Contour(0)`）も **`TH014: InapplicableSelectorMethod`** を送出する。
2. **`Contour[expr]` のインデックス制約**:
   インデックス式 `expr` は、**0 以上のコンパイル時定数整数 `int`（$0 \le \text{expr} < \text{ContourCount}$）でなければならない (MUST)**。動的変数式が渡された場合はコンパイルエラー **`TH044: ConstantExpressionRequired`** を送出し、`int` 以外の型が渡された場合はコンパイルエラー **`TH104: TypeMismatch`** を送出する。インデックスが範囲 $[0, \text{ContourCount}-1]$ を逸脱した場合（負数または輪郭総数以上）はコンパイルエラー **`TH108: ContourIndexOutOfBounds`** を送出する。
3. **トワイライトゾーン（Zone 0）の確保条件**:
   コンパイラは以下の状況において TrueType のトワイライトゾーン（Zone 0）ポイントを暗黙的に確保し、グリフごとの使用点数 $\text{TwilightPointsUsed}_g$ に算入する：
   - (a) `Baseline`（$Y=0$）や `CapHeight` 等の仮想基準線分に対し、輪郭上に基準アンカーとすべき実頂点が存在しない場合に合成される仮想基準点。
   - (b) 同一軸上での複数 `InterpolateBetween` 連鎖において、元の輪郭頂点を破壊せずに中間基準位置を一時保持するための仮想アンカーポイント。
   - (c) `unsafe(AllowStackGlitch) { asm { ... } }` 内で Zone 0 参照命令（`SZP0[0]`, `SZP1[0]`, `SZP2[0]`, `SZPS[0]` と共にポイント操作を行う命令列）が記述された場合。
   グリフ内で同時確保される Zone 0 のポイント数が TrueType 上限（65,535）を超過した場合は、コンパイルエラー **`TH109: TwilightPointOverflow`** を送出する。

### 3.3 メモリテープ型 (Tape Types)
- **`tape<T, N>`**: TrueType の Storage Area（`RS` / `WS`）の連続したスロットに直接マップされる固定長配列。
  - 要素型 `T` は **`int`, `bool`, `funits`, `px`, `frames`** のいずれかでなければならない (MUST)。違反時はエラー **`TH103: InvalidTapeElementType`** を送出する。
  - 長さ `N` は **正のコンパイル時定数整数かつ $0 < N \le 65534$** でなければならない (MUST)。スロット 0 が予約レジスタとして常に消費されるため、単一の `tape` であっても最大許容長は 65,534 である。定数畳み込み不能な動的変数式が渡された場合はコンパイルエラー **`TH044: ConstantExpressionRequired`**、型が `int` でない場合は **`TH104: TypeMismatch`**、$N \le 0$ または $N > 65534$ の場合はコンパイルエラー **`TH031: InvalidTapeLength`** を送出する。また、フォント全体で要求される Storage スロット総数が 65,535 を超過する場合はコンパイルエラー **`TH101: StorageOverflow`** を送出する。
  - **宣言スコープ制約**: `tape` は Storage Area の静的割当プロトコルに基づき、グローバル空間（`prep` 直下）またはグリフ直下およびその `compute` ブロック直下でのみ宣言可能である (MUST)。**ユーザー定義関数（`fn`）の内部、あらゆるネストした制御構文ブロック（`prep` または `compute` 内の `if`, `else`, `while`, `for`）、およびグリフ内の `unsafe { ... }` 内部ブロックにおける `tape` 宣言は禁止され、試行時はコンパイルエラー `TH045: InvalidTapeDeclarationScope` を送出する**。
  - **インデックス式の型制約**: `tape` のインデックスアクセス `arr[expr]` における `expr` は、**厳格にスカラー整数 `int` 型に評価されなければならない (MUST)**。単位型や `bool` を指定することは禁止され、違反時はコンパイルエラー **`TH104: TypeMismatch`** を送出する。
  - **`.length` プロパティおよびメンバーアクセス**: すべての `tape<T, N>` インスタンスは、読み取り専用のコンパイル時定数プロパティ **`.length`**（型: `int`、値: $N$）を保持し、式の中で `ident.length` として参照可能である。`.length` への代入はコンパイルエラー **`TH008: InvalidLValue`** を送出する。`tape` に対する `.length` 以外の不明なプロパティ参照、またはプリミティブ型・非セレクタ型へのメンバーアクセスに対しては、コンパイルエラー **`TH059: UndefinedMember`** を送出する。
  - **ゼロ初期化保証**: 確保された直後の全 Storage スロットは、決定論的実行を保証するため、コンパイラによって自動的にゼロクリア（各型の `0` 値）される (MUST)。
  - **静的・動的境界検査**: `tape` に対する定数インデックスアクセスにおいて、範囲 $[0, N-1]$ を逸脱したアクセスはコンパイルエラー **`TH025: IndexOutOfBounds`** を送出する (MUST)。動的インデックスアクセスに対しては、Safe モードでは他領域破壊を防ぐクランプコード（$[0, N-1]$ 制限）が自動合成される（`unsafe` スコープ内での範囲外アクセスは未定義動作、7.2 節参照）。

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

※比較規則の詳細：
- 異なる単位型同士の比較（例: `10.funits == 10.px`）、順序比較不適合な型への適用（`true < false`）、および `bool` とスカラー整数（`true == 0` 等）の比較は禁止され、コンパイルエラー **`TH023: RelationalTypeMismatch`** を送出する。
- リテラル `0` 以外のスカラー整数と単位型の比較（例: `10.funits == 5`）は禁止され、コンパイルエラー **`TH038: InvalidZeroComparison`** を送出する。
- `bool` に対する算術演算および二項ビット演算は禁止され、エラー **`TH104: TypeMismatch`** を送出する。不適合な単項演算子の適用は表の規定に基づきエラー **`TH024: UnaryTypeMismatch`** を送出する。
- 定数畳み込み時の除算・剰余における除数 `0`、および定数除算 `(-2147483648) / (-1)`（`funits`/`px`/`frames` の最小値割る `-1` を含む）はエラー **`TH106: DivisionByZero`** を送出する。定数剰余演算 `(-2147483648) % (-1)` は、任意の整数の $\pm 1$ による剰余が数学的に `0` であり表現可能であるため、特例として **`0`** に評価される (MUST)。
- 定数畳み込み時のシフト演算においてシフト量が範囲 $[0, 31]$ 外の場合は **`TH061: InvalidShiftAmount`**、算術演算・単項演算・左シフト等の結果が 32 ビット符号付き整数範囲 $[-2147483648, 2147483647]$ を超過した場合は **`TH049: IntegerOverflow`** を送出する。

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
異なる型間の暗黙の型強制（Implicit Coercion）は禁止される。型変換は `cast<T>(expr)` 構文を用いて明示的に行わなければならない (MUST)。
`cast<T>(expr)` に存在しない型名を指定した場合は **`TH051: UnknownType`** を送出し、以下の表に認可されていない組み合わせ（例: `cast<frames>(px)`, `cast<px>(frames)`, `cast<bool>(px)`, 幾何ハンドル型のキャスト等）を指定した場合はコンパイルエラー **`TH104: TypeMismatch`** を送出する。

| 対象型 `T` | 入力式 `expr` の型 | 変換規則・振る舞い |
| :--- | :--- | :--- |
| **`T`** | **`T`** ($T \in \{\text{int}, \text{bool}, \text{funits}, \text{px}, \text{frames}\}$) | 恒等変換（値を変更せずそのまま返却） |
| **`px`** | **`funits`** | 26.6 固定小数点へ変換（下記数式参照、対称四捨五入） |
| **`funits`** | **`px`** | 設計寸法へ逆変換（下記数式参照、$\text{PPEM}=0$ 時 `0.funits`） |
| **`px`** | **`int`** | 整数値を 26.6 固定小数点へスケーリング（$\text{int} \times 64$） |
| **`int`** | **`funits`**, **`frames`** | 単位属性を剥離し生スカラー整数値として取得 |
| **`int`** | **`px`** | 26.6 固定小数点スケールを除去（$\operatorname{trunc}(\text{px} / 64)$、ゼロ方向丸め） |
| **`funits`** | **`int`** | スカラー整数値を設計寸法値として再解釈 |
| **`frames`** | **`int`** | スカラー整数値を離散時間ステップ値として再解釈 |
| **`int`** | **`bool`** | `false` $\to 0$, `true` $\to 1$ |
| **`bool`** | **`int`** | `0` $\to$ `false`, 非ゼロ $\to$ `true`（`1` に正規化） |

#### 3.5.1 解像度変換数式および中間積オーバーフロー防止
言語仕様におけるデフォルトの設計基準解像度 `unitsPerEm` は **`2048`**（TrueType 標準推奨値）として評価される。したがって変換係数 $64 / 2048 = 1 / 32$ に基づき、変換式は以下の通り簡約・定義される：

- **`cast<px>(funits_expr)`**:
  $$\text{px}_{(26.6)} = \operatorname{sgn}(\text{funits}) \left\lfloor \frac{|\text{funits}| \times \text{PPEM}}{32} + 0.5 \right\rfloor$$
- **`cast<funits>(px_expr)`**（$\text{PPEM} = 0$ 時は `0`）：
  $$\text{funits} = \begin{cases} 0 & (\text{PPEM} == 0) \\ \operatorname{sgn}(\text{px}) \left\lfloor \frac{|\text{px}_{(26.6)}| \times 32}{\text{PPEM}} + 0.5 \right\rfloor & (\text{PPEM} > 0) \end{cases}$$

32 ビット符号付き VM スタックにおける中間積（$|\text{funits}| \times \text{PPEM} \times 64$ や $|\text{px}| \times 2048$）のオーバーフローを防止するため、コンパイラは商・剰余分解（例: $|\text{funits}| = 32 q + r$）またはビットシフト減算展開により、**出力値が 32 ビット符号付き整数範囲に収まる全入力に対して中間オーバーフローを発生させない等価アルゴリズムを生成しなければならない (MUST)**。

### 3.6 セレクタ型ごとのメソッド適用認可規則
各セレクタ型に対して呼び出し可能な幾何操作メソッドおよびプロパティは、以下の表に限定される (MUST)。不適合な呼び出し（および中間エンティティ単独での評価、`VerticalPair.Leftmost.Height` や `HorizontalBar.Middle.Width` 等の軸不整合アクセス）はコンパイルエラー **`TH014: InapplicableSelectorMethod`** を送出する。指定された幾何トポロジー要素がグリフ内に存在しない場合はコンパイルエラー **`TH004: UndefinedSelector`** を送出する。また、同一頂点に対し相反する吸着ルールが競合した場合は警告 **`TH203: OverConstrained`** を送出する。

| セレクタ型 | 認可されるメンバー・メソッド呼び出し | 戻り値型 / 振る舞い |
| :--- | :--- | :--- |
| **`VerticalStemPair`** | `.Outer`, `.Inner`, `.Left`, `.Right` | `EdgeRef`（**垂直エッジ**の取得） |
| **`VerticalStemPair`** | `.Width.ConstrainTo(TokenRef)` | 垂直ステム間の水平距離を CVT トークン値に固定する（Phase 2b）。 |
| **`VerticalStemPair`** | `.AlignToGrid()` | 主垂直エッジを $X$ グリッドに乗せ、副エッジを追従させる（Phase 2b）。 |
| **`HorizontalStemPair`** | `.Outer`, `.Inner`, `.Top`, `.Bottom` | `EdgeRef`（**水平エッジ**の取得） |
| **`HorizontalStemPair`** | `.Height.ConstrainTo(TokenRef)` | 水平バー間の垂直厚みを CVT トークン値に固定する（Phase 2a）。 |
| **`HorizontalStemPair`** | `.AlignToGrid()` | 主水平エッジを $Y$ グリッドに乗せ、副エッジを追従させる（Phase 2a）。 |
| **`EdgeRef`** | `.AlignToGrid()` | エッジ上の代表点を該当軸グリッドに乗せ、同エッジの頂点を追従させる（水平なら Phase 2a、垂直なら Phase 2b）。 |
| **`EdgeRef`** | `.Shift(px)` | エッジの固有軸（水平エッジ $\to Y$ 軸、垂直エッジ $\to X$ 軸）へピクセル変位させる。 |
| **`EdgeRef`** | `.ShiftX(px)` / `.ShiftY(px)` | エッジ全体を指定軸方向（$X$ または $Y$）にピクセル変位させる。 |
| **`PointRef`** | `.AlignToGrid()` | 当該頂点を丸め吸着させる（`Top`/`Bottom` $\to Y$ 軸、`Left`/`Right` $\to X$ 軸、`raw_pt` $\to Y$・$X$ 両軸、`MDAP[1]`）。 |
| **`PointRef`** | `.ShiftX(px)` / `.ShiftY(px)` | 当該頂点を単独で $X$ または $Y$ 軸方向に変位させる。 |
| **`PointRef`** | `.InterpolateBetween(PointRef, PointRef)` | 2 つの拘束頂点の中間位置に当該頂点を補間配置する（`IP[]`、Phase 5）。 |

#### 3.6.1 幾何仕様の厳密規定
1. **`.Outer` と `.Inner` の幾何学的定義**:
   グリフ設計空間の外接矩形中心（水平中心 $X_{\text{mid}} = \frac{x_{\min} + x_{\max}}{2}$、垂直中心 $Y_{\text{mid}} = \frac{y_{\min} + y_{\max}}{2}$）を基準とし、ステムを構成する 2 本の境界エッジのうち、中心からより遠い側の境界を **`.Outer`（外側境界）**、中心により近い側の境界を **`.Inner`（内側境界）** と定義する。両エッジの中心からの距離が完全に等しい場合は、垂直ステムでは左境界、水平バーでは下境界を `.Outer` とし、他方を `.Inner` とする。
2. **`EdgeRef.Shift(px)` の軸推論**:
   軸指定を省略した `.Shift(px)` 呼び出しにおいては、エッジの幾何学的方向属性に基づき、**水平エッジ**（`Baseline`, `CapHeight`, および `HorizontalBar` から導出された `.Top`, `.Bottom`, `.Outer`, `.Inner`）は **$Y$ 軸変位（`ShiftY`）**、**垂直エッジ**（`VerticalPair` から導出された `.Left`, `.Right`, `.Outer`, `.Inner`）は **$X$ 軸変位（`ShiftX`）** へと決定論的にマッピングされる (MUST)。
3. **`InterpolateBetween(p1, p2)` の作用軸および基準点拘束検証**:
   - 対象点自身に固有極値軸がある場合（`Top`/`Bottom` $\to Y$ 軸、`Left`/`Right` $\to X$ 軸）はその軸に対して `IP[]` を実行する。固有軸を持たない `raw_pt` の場合は、基準点 `p1` および `p2` の双方が拘束されている軸（$Y$ 軸・$X$ 軸の一方または双方）に対して `IP[]` を実行する。
   - **基準点の拘束検査**: `p1` または `p2` のいずれかが対象軸において一切拘束（Phase 2 の `AlignToGrid`/`ConstrainTo` または無条件 `Shift` 等）されていない場合、補間位置が不定となるためコンパイルエラー **`TH055: UnconstrainedReferencePoint`** を送出する (MUST)。

### 3.7 変数の不変性・スコープ生存期間・制御条件および関数の返却整合性
- **`val`**: 不変束縛（Immutable）。初期化後の再代入は禁止され、試行時はコンパイルエラー **`TH009: ReassignmentToVal`** を送出する。
- **`var`**: 可変変数（Mutable）。左辺値として再代入が可能。
- **未定義変数参照**: スコープ内に宣言されていない変数識別子を参照した場合はコンパイルエラー **`TH010: UndefinedVariable`** を送出する。
- **ブロックスコープの生存期間とスロット解放**:
  すべての制御構文ブロック（`if`, `else`, `while`, `for`）内部で宣言された変数（`var`/`val`、および `for` 初期化部 `ForInit` の変数）の可視スコープおよび生存期間は、**当該ブロック内部に厳格に限定される (MUST)**。ブロック内部において外側スコープに存在する識別子を再宣言（シャドーイング）することは **`TH011: DuplicateIdentifier`** で禁止されるが、ブロック終端の `}` を抜けてスコープが終了した際、その変数の Storage スロットは解放され、後続の兄弟ブロックや文で同名変数を新規宣言することは合法的に認可される。
- **制御構文の条件型**: `if (Expr)`, `while (Expr)`, および `for (...; [Expr]; ...)` の条件式 `Expr` は、**厳格に `bool` 型に評価される式でなければならない (MUST)**。条件式が省略された `for` ループは `true` として解釈される。`int` 等の暗黙の真偽値解釈は禁止され、違反時はコンパイルエラー **`TH107: BooleanConditionRequired`** を送出する。
- **確定的リターン（Definite Return）**:
  戻り値型を持つ関数（`fn ... -> TypeName`）は、**すべての実行可能パスが `return Expr;` で終端していなければならない (MUST)**。フォールスルーが存在する場合はコンパイルエラー **`TH020: MissingReturn`** を送出する。
  確定的リターン解析は、条件式の値を評価しない**純粋な構文的制御フロー規則（Syntactic Definite-Return Rule）** に従う (MUST)：
  1. `return Expr;` 文は常に確実にリターンする。
  2. ブロックは、内部の文列が確実にリターンする文を含む場合にのみ確実にリターンする。
  3. `if (Expr) Block1 else Block2` は `Block1` および `Block2` の双方が確実にリターンする場合のみ確実にリターンする（`else` を欠く `if` 文は、条件が定数 `true` であってもフォールスルー経路ありとみなされる）。
  4. `while` および `for` ループ文は、条件式の値にかかわらずループに入らない／抜ける経路が存在するものとみなし、確実にはリターンしない。
- **関数の戻り値整合性**: 戻り値型を持たない関数（void 関数）における値付き `return Expr;`、および戻り値型を持つ関数における式なし `return;` は禁止され、コンパイルエラー **`TH021: InvalidReturnValue`** を送出する。
- **void 関数の暗黙の脱出保証**: 戻り値型を持たない関数において、明示的な `return;` 文を記述せずブロック終端の閉じ波括弧 `}` に到達した場合、コンパイラは**暗黙の `return;` として扱い、直ちに TrueType VM 命令 `ENDF[]` を出力して関数を正常終了しなければならない (MUST)**。

### 3.8 複合代入演算子の脱糖（Desugaring）と単一評価保証
複合代入式 `LVal op= RVal` において、コンパイラは **左辺 `LVal` の評価に伴う副作用（`tape` インデックス式内の関数呼出など）が厳格に 1 度のみ実行されること（Evaluated exactly once）を保証しなければならない (MUST)**。
左辺アドレス（Storage スロット番号）が確定された後、演算は以下のように決定論的に展開される：
$$\text{slot} = \operatorname{address\_of}(\text{LVal}); \quad \text{Storage}[\text{slot}] = \text{Storage}[\text{slot}] \ op \ \text{RVal}$$
このとき、右辺の演算結果の型は、`LVal` の宣言型と厳密に一致しなければならない。結果の型が異なる場合（例: `px_var /= px_val` $\to$ 結果は `int`）、コンパイルエラー **`TH104: TypeMismatch`** を送出する。なお、アドレス保持用の一時スロットはコンパイラ管理スクラッチ空間として `locals` に算入される。

---

## 4. 構文規則 (Syntax & Grammar)

### 4.1 プログラム構造 (Program Structure)
すべてのブロック宣言は要素が 0 個の空ブロックを許容する。空の `fpgm` / `prep` ブロックに対しては、コンパイラは該当テーブルのバイナリ出力を完全にスキップしなければならない (MUST)。
トップレベル宣言の一意性規則は以下の通り強制される (MUST)：
- `[Render(...)]` 属性の重複宣言はコンパイルエラー **`TH039: DuplicateRenderAttribute`** を送出する。
- `tokens`, `prep`, `fpgm`, `kerning` の各ブロックをプログラム全体で 2 回以上宣言すること、および同一グリフ名に対する `metrics("Name")` の重複宣言は禁止され、コンパイルエラー **`TH050: DuplicateDeclaration`** を送出する。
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
`Render`（文脈キーワード。トップレベル `[ Ident (...) ]` に未知の属性識別子が指定された場合は `TH001: SyntaxError`）に指定可能な引数は、OpenType `gasp` テーブル規格に基づき、以下の `bool` 型パラメータに限定される (MUST)。未知のパラメータ名、重複したパラメータ指定、または `bool` 以外の不正な型の値が渡された場合はコンパイルエラー **`TH030: InvalidAttributeArg`** を送出する。

- **`GridFit`** (`bool`): グリッドフィッティング（ヒンティング）の有効化（`GASP_GRIDFIT`）。
- **`Grayscale`** (`bool`): グレースケールスムージングの有効化（`GASP_DOGRAY`）。
- **`ClearType`** (`bool`): サブピクセルレンダリング（ClearType 等）の対称平滑化有効化（`GASP_SYMMETRIC_SMOOTHING`）。
- **`SymmetricGridFit`** (`bool`): 水平・垂直対称グリッドフィッティングの有効化（`GASP_SYMMETRIC_GRIDFIT`）。

### 4.2 グリフ宣言 (Glyph Declarations)
`GlyphDecl` は、オプショナルで `[PreserveNativeOutlines]` 属性（文脈キーワード。未知属性名は `TH001`）および `unsafe` 修飾子を前置できる。グリフに `unsafe(RawPoints)` が付与されている場合、そのスコープ全体で `raw_pt` の直接呼び出しが認可される。付与されていないスコープでの `raw_pt` の使用はコンパイルエラー **`TH007: UnsafeRawPointsRequired`** を送出する。
同一グリフ名による複数の `glyph("Name")` 宣言、および単一グリフ内における 2 回以上の `compose` 文の記述はコンパイルエラー **`TH050: DuplicateDeclaration`** を送出する。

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
`ExprStmt` は一般式 `Expr ";"` として構文解析される（なお代入演算子は式に含まれないため、パーサは先頭の `PostfixExpr` の直後に代入演算子が続く場合を `AssignStmt`、それ以外を `ExprStmt` として決定論的に識別する）。
幾何拘束操作メソッド（`AlignToGrid`, `ConstrainTo`, `InterpolateBetween`）は静的トポロジー宣言としてグリフ直下（`GlyphMember`）でのみ呼び出し可能であり、`compute` ブロックおよび制御構文ブロック（`if`, `while`, `for`）内部での呼び出しはコンパイルエラー **`TH056: StaticGeometricOpInComputeDisallowed`** を送出する。
`TypeName` に言語仕様に存在しない未知の型識別子が指定された場合はコンパイルエラー **`TH051: UnknownType`** を送出する。

```ebnf
ComputeBlock        ::= "compute" "{" { ComputeMember } "}" ;
ComputeMember       ::= TapeDecl | VariableDecl | ComputeStmt ;

TapeDecl            ::= "tape" "<" TypeName "," TapeLengthExpr ">" Ident ";" ;
TapeLengthExpr      ::= Expr ;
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
ExprStmt            ::= Expr ";" ;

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

※`TapeLengthExpr` のパース曖昧性解消規則：パーサは `tape<TypeName, ...>` の型引数リスト内部のトップレベル（丸括弧 `(...)` の外側）において、`>` トークン（および `>>` の先頭）を型引数の終端デリミタとして最優先認識する (MUST)。したがって、長さ式内部に比較演算子 `>` や右シフト演算子 `>>` を記述する場合は丸括弧 `(...)` で囲まなければならない。

### 4.4 解像度分岐および破壊ブロック
`asm { ... }` ブロック内部においては、字句解析器は 2.5.1 節の予約語キーワード（`if`, `else`, `while` 等）を識別子トークンとして緩和受理する字句緩和規則が適用される (MUST)。また、`WhenArm` は単一の変位式または `{ ... }` による複式ブロックを記述可能である。
`StabProperty` の列挙値（`RandomSinglePoint`, `All`, `Discrete`, `Continuous`）は文脈キーワードとして照合され、不正な識別子が指定された場合は **`TH001: SyntaxError`** を送出する。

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
StabProperty        ::= "interval" "=" Expr ";"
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
1. **左辺値評価**: 代入式 `AssignExpr`（`LVal op= RVal`）において、左辺は可変変数（`var`）または `tape` インデックス式でなければならない (MUST)。違反時はエラー **`TH008: InvalidLValue`**（`tape.length` への代入等を含む）または **`TH009: ReassignmentToVal`** を送出する。
2. **式文（`ExprStmt`）および `ForUpdate` の制約とスタック整合性**:
   - `ExprStmt`（`Expr ";"`）として記述可能な式は、**トップレベルがユーザー定義関数の呼び出し式（`CallExpr`）または副作用を持つ幾何ルール呼び出し（`AlignToGrid`, `ConstrainTo`, `InterpolateBetween`, `Shift`, `ShiftX`, `ShiftY`）であるものに限定される (MUST)**。副作用を伴わない単独の変数参照、算術計算式、環境変数、または純粋な頂点参照（例: `x;`, `1 + 2;`, `ppem;`, `raw_pt(0);`）はコンパイルエラー **`TH027: InvalidExpressionStatement`** を送出する。
   - `ForUpdate` として記述可能な式は、代入式（`AssignExpr`）、ユーザー定義関数呼び出し式（`CallExpr`）、または副作用を持つ幾何ルール呼び出しに限定される (MUST)。`ForUpdate` において副作用を伴わない単独の変数参照や定数式、プロパティ参照などを記述した場合は、コンパイルエラー **`TH027: InvalidExpressionStatement`** を送出してコンパイルを中断しなければならない。
   - ユーザー定義関数が戻り値型を持つ場合、式文として呼び出された後、または `ForUpdate` において評価された後はスタックトップに戻り値が残留する。コンパイラはスタックリークによるオーバーフローを防ぐため、直後に自動的に **`POP[]` 命令を合成してスタックを清掃しなければならない (MUST)**。

### 5.2 フォントバイナリ合成と OpenType 規格テーブル自動導出
コンパイラは、フォント全体の静的リソース解析およびコールグラフ解析を行い、OpenType 仕様に準拠したバイナリテーブル群を完全自動生成・出力しなければならない (MUST)。
フォントバイナリに物理配置される全グリフの母集合を $\text{AllGlyphs}$ と定義する：
$$\text{AllGlyphs} = \text{Glyphs} \cup (\{\text{.notdef}\} \text{ if .notdef synthesized else } \emptyset)$$

各実行コンテキストにおける `locals`（$\text{locals}_{\text{prep}}, \text{locals}_g, \text{funcStorage}_f$）には、ユーザー宣言のローカル変数に加えて、**複合代入の一時保持スロット（3.8 節）、算術・動的シフト・ビット演算エミュレーション用の一時レジスタ（5.5.8 節・7.3 節）、および `stab` エンジンの RNG 一時レジスタ（5.6.2 節）等、コンパイラが暗黙確保するすべての一時作業スロット（Compiler Scratch Slots）が加算・計上されなければならない (MUST)**。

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
$$\text{DAG\_Depth}(g) = \begin{cases} 0 & (g \in \text{SimpleGlyphs}) \\ 1 + \max_{c \in \text{Components}(g)} \text{DAG\_Depth}(c) & (g \in \text{CompositeGlyphs}) \end{cases}$$
$$\text{maxComponentDepth} = \begin{cases} \max_{g \in \text{CompositeGlyphs}}(\text{DAG\_Depth}(g)) & (\text{CompositeGlyphs} \ne \emptyset) \\ 0 & (\text{CompositeGlyphs} = \emptyset) \end{cases}$$
$$\text{maxPoints} = \begin{cases} \max_{g \in \text{SimpleGlyphs}}(\text{PointCount}(g)) & (\text{SimpleGlyphs} \ne \emptyset) \\ 0 & (\text{SimpleGlyphs} = \emptyset) \end{cases}$$
$$\text{maxContours} = \begin{cases} \max_{g \in \text{SimpleGlyphs}}(\text{ContourCount}(g)) & (\text{SimpleGlyphs} \ne \emptyset) \\ 0 & (\text{SimpleGlyphs} = \emptyset) \end{cases}$$
$$\text{maxCompositePoints} = \begin{cases} \max_{g \in \text{CompositeGlyphs}}(\text{FlattenedPointCount}(g)) & (\text{CompositeGlyphs} \ne \emptyset) \\ 0 & (\text{CompositeGlyphs} = \emptyset) \end{cases}$$
$$\text{maxCompositeContours} = \begin{cases} \max_{g \in \text{CompositeGlyphs}}(\text{FlattenedContourCount}(g)) & (\text{CompositeGlyphs} \ne \emptyset) \\ 0 & (\text{CompositeGlyphs} = \emptyset) \end{cases}$$

ここで $\text{MaxExprStackDepth}$ は、`prep` および各グリフ `g` のコールグラフ上のすべての実行パスにおける同時スタック要素数の最大値（入れ子演算、短絡演算子、逆順引数プッシュ、7.3 節の算術エミュレーション展開時のスタック消費、呼び出し先 `fpgm` 関数チェーンの累積スタック消費、および幾何命令・解析可能な `asm` プッシュ数の和）として算定される (MUST)。

※$\text{maxStorage} > 65535$ となる場合はコンパイルエラー **`TH101: StorageOverflow`** を送出する。静的コールグラフ解析によりスタック深度が 256（安全上限）を超過すると判定された場合はコンパイルエラー **`TH102: StackDepthExceeded`** を送出する。単純グリフが存在しない場合（全グリフが複合グリフで構成される場合等）、$\text{maxPoints} = 0$ および $\text{maxContours} = 0$ を出力する。自動合成された `.notdef` グリフが存在する場合は $\text{SimpleGlyphs}$ に算入される（8頂点・2輪郭）。また、複合グリフが存在しない場合、複合グリフ関連フィールド（`maxComponentElements`, `maxComponentDepth`, `maxCompositePoints`, `maxCompositeContours`）はすべて `0` を出力する。なお、`maxZones` は OpenType 規格に基づき常に `1` または `2` を出力しなければならない (MUST)。`prep` および `fpgm` のバイトコード長は規格に基づき `maxSizeOfInstructions` の算定対象外である。

#### 5.2.1 CVT (Control Value Table) の格納形式と式中評価
- **格納形式**: `tokens { val X = Expr; }` で定義された値は、フォント設計空間の整数（`funits`）として `cvt ` テーブルにバイナリ配置される。右辺式 `Expr` は**コンパイル時定数の `funits` 型式でなければならず (MUST)**、動的変数の指定時はコンパイルエラー **`TH044: ConstantExpressionRequired`**、型不一致時は **`TH104: TypeMismatch`** を送出する。CVT の登録総数が 65,535 を超過した場合はコンパイルエラー **`TH105: CvtOverflow`** を送出する。TrueType ラスタライザがロード時にこれを現在の PPEM に応じた 26.6 固定小数点（`px`）へと自動スケーリングする。
- **式中での評価規則**:
  - `Tokens.val_ident`: 式中では実行時スケーリングされた **`px` 型** として評価され、CVT 読み出し命令 **`RCVT[]`** へと脱糖される。幾何ルール `ConstrainTo` の引数に直接渡された場合は **`TokenRef`** として評価され、CVT インデックス即値として `MIRP` 命令へバインドされる。宣言されていないトークンを参照した場合はコンパイルエラー **`TH005: UndefinedToken`** を送出する。
  - `Tokens.const_ident`: 式中では宣言された **`funits` 型** のまま評価され、即値 `PUSH` としてインライン展開される。`ConstrainTo` の引数として渡すことは禁止され、違反時はコンパイルエラー **`TH036: ConstTokenInCvtContext`** を送出する。

#### 5.2.2 メトリクスと `hmtx` テーブルの物理配置および自動合成
- OpenType の `hmtx` テーブルは物理的に `advanceWidth` と `lsb` のみを格納する。
- **明示宣言時の検証**:
  - `metrics("GlyphName")` に指定されたグリフ名がフォント定義内に存在しない場合、コンパイラはコンパイルエラー **`TH042: MetricsGlyphNotFound`** を送出する。同一グリフ名への `metrics` ブロックの重複宣言は **`TH050: DuplicateDeclaration`** を送出する。
  - `advance`, `lsb`, `rsb` の各右辺式は**コンパイル時定数の `funits` 型式でなければならず (MUST)**、動的変数指定時は **`TH044: ConstantExpressionRequired`**、型不一致時は **`TH104: TypeMismatch`** を送出する。
  - グリフの輪郭水平幅を $W = x_{\max} - x_{\min}$（輪郭を持たない空白グリフ等では $W = 0$）としたとき、$\text{lsb} < 0$、$\text{rsb} < 0$、または $\text{advance} < \text{lsb} + W + \text{rsb}$ となる場合、描画領域の重なり・食い込みとして警告 **`TH201: MetricOverlap`** を送出する。
  - 宣言された `rsb` と輪郭データからの幾何学的計算値（$\text{advanceWidth} - \text{lsb} - W$）に差分が存在する場合は警告 **`TH202: InconsistentRsb`** を送出する。
- **プロパティ部分省略時およびブロック省略時のフォールバック**:
  - グリフ全体の `metrics` ブロックが省略された場合、外接矩形（$x_{\min}, x_{\max}$）に基づき $\text{lsb} = x_{\min}$、$\text{advanceWidth} = x_{\max} + |x_{\min}|$ を自動計算して出力する（輪郭を持たない空白文字等は $\text{lsb} = 0, \text{advanceWidth} = 2048$）。
  - 個別プロパティが部分的に省略された場合、省略された `lsb` は $x_{\min}$、`advance` は $x_{\max} + |x_{\min}|$、`rsb` は $\text{advanceWidth} - \text{lsb} - W$ により幾何学的に自動補完される (MUST)。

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
   - 形状: 2 本の閉じた輪郭（Contours）からなる枠線矩形。外枠輪郭は $(100, 0)$ から $(924, 1400)$、内枠輪郭は外枠から線幅 $64\text{.funits}$（約 1px@20ppem 相当）内側にオフセットした $(164, 64)$ から $(860, 1336)$ の輪郭点を自動生成する。
   `.notdef` は `cmap` にマッピングしてはならない (MUST NOT)。
2. **グリフ名一意性およびコードポイント重複解決規則**:
   同一グリフ名による複数の `glyph` 宣言は **`TH050: DuplicateDeclaration`** を送出する。異なるグリフ名であっても、同一の Unicode コードポイントへ複数のグリフ宣言がマッピングを試みた場合、コンパイラは曖昧性を排除するため致命的エラー **`TH040: DuplicateUnicodeMapping`** を送出してビルドを中止しなければならない (MUST)。
3. **マッピング優先順位**:
   - **Unicode 文字列名**: グリフ名が単一の UTF-8 文字である場合（例: `glyph("あ")`）、該当コードポイントへバインドする。
   - **AGL マッピング**: グリフ名が Adobe Glyph List (AGL) に合致する場合（例: `"A"` $\to$ `U+0041`、`"acute"` $\to$ `U+00B4`）、対応する Unicode へバインドする。
   - **開発用グリフ**: 上記に該当しない識別名（例: `"base_stem"`）は `cmap` に登録せず、グリフインデックス参照専用として出力する。

#### 5.2.6 ヘッダバウンディングボックスと垂直メトリクスの自動導出 (`head` / `OS/2`)
コンパイラは全グリフ（自動生成された `.notdef` を含む）の設計空間アウトラインを走査し、以下の項目を自動導出・出力しなければならない (MUST)：
- **`head` テーブル**: 全グリフ極小・極大座標（`xMin`, `yMin`, `xMax`, `yMax`）を自動計算して出力する。
- **`OS/2` テーブル**: OpenType 規格に基づき、グリフ外接座標からクリッピング防止用垂直メトリクス（`usWinAscent = max(0, yMax)`, `usWinDescent = max(0, -yMin)` 等）およびタイポグラフィメトリクス（`sTypoAscender`, `sTypoDescender`, `xAvgCharWidth` 等）を導出して出力する。

#### 5.2.7 グリフ名埋め込み (`post` テーブル)
デバッグ容易性および PostScript 互換性を保証するため、コンパイラは全グリフ名を OpenType **`post` テーブル Format 2.0** 形式でバイナリ出力しなければならない (MUST)。
非 ASCII 文字を含むグリフ名（例: `"あ"`）は、`post` 格納時に OpenType/AGL 規格の `uniXXXX`（BMP 内）または `uXXXXX`（BMP 外）形式の ASCII 名へと決定論的にシリアライズされる。OpenType 1.9.1 `post` Format 2.0 規格に基づき、ソースコード上の元グリフ名およびシリアライズ後の ASCII グリフ名のバイト長は **1 〜 63 バイト** でなければならず (MUST)、空文字列（0 バイト）または 63 バイトを超過した場合はコンパイルエラー **`TH043: InvalidGlyphNameLength`** を送出する。

### 5.3 決定論的コード生成パイプラインと直交軸スケジューリング
幾何形状の破綻、デルタ微調整の消滅、変位軸の混濁、および親頂点変位時の追従点置き去りを完全に防止するため、コンパイラは**単純グリフ（Simple Glyph）において、すべての独立した輪郭（Contour）に対し、$X$ 軸および $Y$ 軸の双方で少なくとも 1 点以上の拘束点（Touched 点）が存在することを静的に検証しなければならない (MUST)**。いずれかの軸で拘束点が 0 個の輪郭を検出した場合、コンパイラは致命的エラー **`TH002: UnresolvedDoF`** を送出してコンパイルを中断する。なお、複合グリフ（`compose`）、5.2.5 節に基づき自動合成されるデフォルトの `.notdef` グリフ、および **`unsafe(IgnoreDof)` 修飾子が付与されたグリフ** は本静的検証の対象外となる。

**DoF 拘束算定規則**:
各輪郭の $X$ 軸・$Y$ 軸拘束として算入される操作は以下の通りである：
- グリフ直下の Phase 2 静的幾何制約：`VerticalStemPair` 操作（$X$ 軸）、`HorizontalStemPair` 操作（$Y$ 軸）、`EdgeRef.AlignToGrid()`（水平 $\to Y$ 軸、垂直 $\to X$ 軸）、`PointRef.AlignToGrid()`（`Top`/`Bottom` $\to Y$ 軸、`Left`/`Right` $\to X$ 軸、`raw_pt` $\to X, Y$ 両軸）。
- Phase 5 補間操作：`PointRef.InterpolateBetween(p1, p2)` が、既に上記規則で拘束済みとなる基準点 `p1, p2` に基づき実行される場合の該当軸。
- 無条件に実行される動的変位：グリフ直下または `compute` ブロック直下（条件分岐 `if` やループ `while`/`for` の内側ではない無条件パス）に記述された `.Shift` / `.ShiftX` / `.ShiftY` による該当軸への変位（`when (ppem)` 内の解像度条件付き変位や、`if`/`while`/`for` 内の条件付き変位、`unsafe { asm { ... } }` 内の命令は静的拘束保証とはならず算入されない）。

バイトコード生成は、以下の厳密な **7段階フェーズ順序** に従ってスケジュールされる (MUST)。静的トポロジー操作（Phase 2 および Phase 5）はグリフ直下（`GlyphMember`）に記述されたもののみからスケジュールされ、`compute` 内での記述は `TH056` により禁止される。

1. **Phase 1 (Setup)**:
   射影・自由ベクトルの初期化（`SVTCA[0]`）。
2. **Phase 2 (Grid Alignment & Stem Snap)**:
   主基準点をピクセルグリッドに吸着（`MDAP[1]`）し、CVT トークンに基づき副エッジを拘束（`MIRP` / `MDRP`）。
   - サブパス 2a: $Y$ 軸吸着・拘束（`SVTCA[0]`）。
   - サブパス 2b: $X$ 軸吸着・拘束（`SVTCA[1]`）。
   すべてのグリッド丸め命令はこの段階で完了する。
3. **Phase 3 (Dynamic Compute Displacement)**:
   グリフ直下の `.Shift` / `.ShiftX` / `.ShiftY` および `compute { ... }` ブロック内の命令列を、**ソースコード上の制御フローおよびデータ依存順序を完全に維持したまま直列実行**する。各幾何変位命令（`SHPIX[]` 等）の発行直前には、対象変位の作用軸に応じて適切な軸設定（$Y$ 軸変位なら `SVTCA[0]`、$X$ 軸変位なら `SVTCA[1]`）が設定される。
4. **Phase 4 (Delta Multiplexing)**:
   `when (ppem)` による解像度別サブピクセル微調整の注入（`DELTAP1..3` または昇格した `SHPIX`）。
   コンパイラは 5.4 節の第一合致規則に基づき、全整数 PPEM 空間を互いに素（Disjoint）な解像度集合へ静的分割して勝者アームを解決した上で、軸直交サブパスへ出力する：
   - サブパス 4a: $Y$ 軸デルタ（`SVTCA[0]`）。
   - サブパス 4b: $X$ 軸デルタ（`SVTCA[1]`）。
   グリッド丸め処理の後に適用されるため、微小オフグリッド変位（0.125px 刻み等）が直近グリッドへ丸め直されて消滅することなく確実に保持される。
5. **Phase 5 (Dependent Shift & Interpolation)**:
   **追従伝播フェーズ**。Phase 2〜4 で変位が確定した親頂点（基準点）に追従する輪郭点をシフト（`SHP`）し、境界間の中間点を正確に補間配置（`IP`）する。
   - サブパス 5a: $Y$ 軸追従・補間（`SVTCA[0]` 下での `SHP` / `IP`）。
   - サブパス 5b: $X$ 軸追従・補間（`SVTCA[1]` 下での `SHP` / `IP`）。
   動的変位およびデルタ変位の両者に対し、子頂点が置き去りになることなく完全に追従する。
6. **Phase 6 (Terminal IUP)**:
   **未拘束点補間フェーズ**。拘束を受けなかった全頂点を輪郭の幾何連続性に従って滑らかに自動補間する `IUP[0]`（$Y$ 軸）および `IUP[1]`（$X$ 軸）を発行。
7. **Phase 7 (Unsafe Stab/Glitch)**:
   グリフ直下に有効な `stab`（`unsafe(AllowCorruptor)`）が指定されている場合、末尾に破壊命令ストリームを注入。

#### 5.3.1 `[PreserveNativeOutlines]` のセマンティクス
グリフ宣言に `[PreserveNativeOutlines]` 属性が付与された場合、コンパイラは以下の決定的コード生成調整を実施しなければならない (MUST)：
1. **丸め吸着の抑止**: Phase 2 において、強制グリッド丸めを行わずに頂点の Touch 状態およびオリジナル設計座標・相対位置を保持するため、`MDAP[1]`（丸めあり）の代わりに **`MDAP[0]`**（丸めなし Touch のみ）を出力し、`MIRP` 命令の丸めビットをオフ（非丸め指定）として出力する。
2. **ドロップアウト制御の有効化**: スキャンコンバータに対して、Phase 1 初期化直後に **`SCANCTRL[0x01FF]`**（全サイズ・回転・歪みに対するドロップアウト制御有効化）および **`SCANTYPE[2]`**（スマートドロップアウト制御モード）を自動合成して出力する。

### 5.4 `WhenArm` における変位軸推論・第一合致・過大変位の昇格
1. **軸自動推論**: `when (ppem)` 内でエッジセレクタ（`EdgeRef`）に対して作用軸が省略された `.Shift(px)` が呼び出された場合、3.6.1 節 2 項の規定に基づき自動推論される。単一頂点（`PointRef`）に対しては、3.6 節の認可規則に基づき、常に軸を明示した `.ShiftX(px)` または `.ShiftY(px)` を使用しなければならない (MUST)。
2. **第一合致（First-Match）規則と静的分割**:
   複数の `WhenArm` が現在の PPEM に合致し得る場合、**ソースコード上で上から順に走査し、最初に合致した単一のアームのみが適用される (MUST)**。コンパイラは各 `WhenArm` の定数 PPEM 範囲を静的集合演算により順次差分処理して互いに素（Disjoint）な PPEM 領域へ解決した上で、Phase 4a（$Y$ 軸）および 4b（$X$ 軸）へ展開する。先行アームに完全に包含され実行不能なアーム、または下限が上限を超える空区間（例: `in 20..10`）は警告 **`TH235: DeadWhenArm`** を発行する。マッチしたアーム内のアクション（単一変位式または `{}` 内の全変位式）はすべて順次実行される。なお、`WhenAction` 内で幾何変位以外の操作（`.AlignToGrid()`, `.ConstrainTo()` 等）を記述した場合はコンパイルエラー **`TH014: InapplicableSelectorMethod`**、関数呼出や副作用のない式を記述した場合は **`TH027: InvalidExpressionStatement`** を送出する。
3. **レンジ評価の閉区間規格**:
   `when (ppem)` における `in A..B` は、**両端を含む整数閉区間 $[A, B]$（すなわち $A \le \text{PPEM} \le B$）として厳格に評価される (MUST)**。
4. **決定論的フォールスルー**: 現在の解像度がどのアームにもマッチしない場合、デルタ変位は一切発行されず、直ちに後続フェーズへフォールスルーする。
5. **変位エンコーディングと `SHPIX` 自動昇格（Auto-Promotion）**:
   有効な変位量（26.6 固定小数点整数 $\Delta_{\text{raw}}$）は、その値と対象解像度集合に応じて以下の通り決定論的にエンコードされる (MUST)：
   - **ゼロ変位（`0.px`, $\Delta_{\text{raw}} = 0$）**: ネイティブ `DELTAP` にゼロ変位表現は存在せず幾何学的無操作であるため、移動命令自体は出力しない（ただし当該 `WhenArm` は First-Match 規則において有効に消費され、後続アームの同一 PPEM での発火をブロックする）。
   - **ネイティブ `DELTAP1..3` 適用条件**: $|\Delta_{\text{raw}}| \le 64$（$\le 1.0\text{.px}$）かつ $\Delta_{\text{raw}} \ne 0$ かつ $\Delta_{\text{raw}} \bmod 8 == 0$（1/8 ピクセル刻み）であり、かつ対象解像度集合がすべてネイティブ `DELTAP` 帯域（$9 \le \text{PPEM} \le 56$）に含まれる場合は、ネイティブの `DELTAP1..3` 命令へマッピングされる。
   - **非 1/8 刻みまたは過大変位の昇格**: $\Delta_{\text{raw}} \bmod 8 \ne 0$（例: `0.1.px`）または $|\Delta_{\text{raw}}| > 64$ である場合は、警告 **`TH237: DeltaValuePromotedToShpix`** を発行し、`MPPEM` 条件分岐 ＋ **`SHPIX[]`** へと自動昇格して展開する。
   - **帯域外 PPEM の昇格**: 対象 PPEM 範囲が $9 \le \text{PPEM} \le 56$ の帯域外（$\text{PPEM} < 9$ または $\text{PPEM} > 56$、例: `> 12` 等の上界なしレンジを含む）を含む場合は、警告 **`TH206: DeltaBandExceeded`** を発行し、帯域外部分（または該当アーム全体）を解像度条件判定（`MPPEM` $\to$ `IF`）＋ **`SHPIX[]`** へと自動昇格してフォールバック展開する。

### 5.5 チューリング完全計算環境と仮想マシン実行モデル

#### 5.5.1 揮発（Ephemeral）vs 永続（Persistent）メモリプロトコル
TrueType VM の Storage Area（インデックス $0 \le k < N_{\text{storage}}$）は、以下の規約に従って決定論的に管理される (MUST)。要求スロット数が上限（65535）を超える場合はコンパイルエラー **`TH101: StorageOverflow`** を送出する。

```text
[ スロット 0 ]                               : ホスト駆動時間レジスタ (STORAGE_HOST_TIME)
[ スロット 1 .. locals_prep ]                 : prep ブロックで宣言されたグローバル変数および prep 一時変数空間
[ スロット locals_prep+1 .. Base_g-1 ]        : prep ブロックで宣言されたグローバル tape 空間 (永続・ゼロ初期化)
[ スロット Base_g .. Base_g+K_g-1 ]           : 各グリフ直下・compute 内 var 変数および一時レジスタ空間 (エフェメラル)
[ スロット Base_g+K_g .. Base_g+K_g+N_g-1 ]   : 各グリフ内 tape<T, N> 空間 (エフェメラル・ゼロ初期化)
[ スロット FrameBase .. ]                     : 関数静的アクティベーションフレーム空間
```

ベースアドレスおよびフレームベースは、以下の数式によって一意に導出される：
$$\text{Base}_g = 1 + \text{locals}_{\text{prep}} + \text{globalTapeLen}$$
$$\text{FrameBase}_{\text{glyph}} = \text{Base}_g + \max_{g \in \text{AllGlyphs}}(\text{glyphStorage}_g)$$
$$\text{FrameBase}_{\text{prep}} = \text{Base}_g$$

- **エフェメラル境界**: グリフ内で宣言された変数および `tape` は、**当該グリフの描画実行開始時に初期化され、描画終了とともに破棄される揮発性フレーム** として扱われる。確保された Storage スロットは 3.3 節の規定に基づき自動的にゼロクリアされる。グリフ間で値を持ち越すことは禁止され、ラスタライザの描画順序依存バグ（Race Condition）は原理的に排除される。
- **フレーム空間の静的隔離とスロット再利用**: コンパイラは静的コールグラフを解析し、呼び出しチェーンごとに重複しないユニークな Storage スロットを割り当ててフレーム衝突を防止する (MUST)。TrueType VM におけるグリフ描画実行は直列（シリアル実行）であるため、異なるグリフから呼び出される同一関数のフレームは安全に共有・再利用される。また、`prep` 実行時はグリフ描画前でありエフェメラル領域が存在しないため、`prep` から呼び出される関数のフレームは $\text{FrameBase}_{\text{prep}} = \text{Base}_g$ を起点として配置される。
- **グローバル永続境界と `prep` 初期化順序保証**:
  - `prep` ブロック**直下**で宣言されたスカラー変数および `tape` は永続グローバル領域であり、その宣言箇所より後続の `prep` 文、`fpgm` の全ユーザー定義関数、および全グリフからアクセス可能である。
  - 一方、`prep` 内の制御構文ブロック（`if`, `else`, `while`, `for`）内部で宣言された変数は、3.7 節のブロックスコープ規則に従い、外部（`fpgm` やグリフ）からは不可視の `prep` 実行ローカル変数（$\text{locals}_{\text{prep}}$ に割り当てられ、ブロック終了で解放）として扱われる。
  - `prep` ブロックの先頭でグローバル `tape` 領域が一括ゼロクリアされた後、`prep` の文は上から順に実行される。`prep` 内でグローバル変数 `g` が宣言・初期化されるよりも前の位置から（直接、または `fpgm` 内の呼び出し関数チェーンを経由して）グローバル変数 `g` を読み書きすることは禁止され、静的コールグラフ解析により検出された場合はコンパイルエラー **`TH060: UninitializedGlobalReference`** を送出する (MUST)。
  - ポイントサイズや PPEM の変更に伴いラスタライザが `prep` を再実行した際は、すべての `prep` 内グローバル変数およびグローバル `tape` は `prep` プログラムの再実行により規定初期値へと再初期化される。
- **シャドーイングの全面禁止**: グローバル空間（`prep`）、グリフ空間、および関数空間を通じて、外側スコープ（および 2.5.2 節の組み込み保護識別子）ですでに可視となっている変数・`tape`・仮引数と同名の識別子を、内側のスコープ（グリフ直下、関数直下、またはネストした `if`, `else`, `while`, `for` ブロック）で再宣言（シャドーイング）することは**全面的に禁止される (MUST NOT)**。違反時はコンパイルエラー **`TH011: DuplicateIdentifier`** を送出する。なお、互いに包含関係にない独立した制御ブロック（例：先行する `if` ブロックの終了後に続く別のブロックや文）における同名変数の宣言は、3.7 節のブロック生存期間終了規則に基づき合法である。

#### 5.5.2 ループ制御構文の展開仕様と `for` 局所スコープ保証
反復構文は、構造化 `IF/EIF` を使用せず、スタック整合フラットジャンプ命令列へと展開される。`break` および `continue` がループ外で使用された場合はコンパイルエラー **`TH013: BreakContinueOutsideLoop`** を送出する。

1. **`ForInit` の局所スコープ保証**:
   3.7 節の規定通り、`for (init; cond; update)` において宣言された変数（`var` / `val`）の生存期間（Lifetime）および可視スコープは、**当該 `for` ループ内部（条件式・本体・更新式）に厳格に限定される (MUST)**。脱糖時は全体が独立したレキシカルブロック `{ init; while(cond) { Body; update; } }` としてカプセル化される。ループ終端（`Label_LoopEnd`）の通過とともに変数スロットは解放され、後続のコードで同名変数を再宣言することが合法的に認可される。
2. **`for` 展開モデル**:
   `continue` が実行された際に確実に `update` 式が処理されるよう、コンパイラは以下のラベル配置に従ってバイトコードを出力しなければならない (MUST)。なお、`ForUpdate` が省略された場合は、`Label_LoopContinue` からそのまま後方ジャンプ命令へフォールスルーする。1 ワードの分岐オフセットプッシュには TrueType 正規命令 **`PUSHW[0]`**（オペコード `0xB8`）を使用する。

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
    PUSHW[0] offset_to_start
    JMPR[]                   // Label_LoopStart へ無条件後方ジャンプ
Label_LoopEnd:
    // 局所スコープフレーム終了
```

#### 5.5.3 ユーザー定義関数（`fpgm`）の呼出規約と制約
1. **前方参照の保証**: `fpgm` ブロック内のすべての関数宣言は宣言順序に依存せず、相互に参照可能である。
2. **再帰呼び出しの全面禁止**: 直接的・間接的な再帰呼び出しは自身の Storage スロットを破壊するため**全面的に禁止される (MUST NOT)**。コンパイル時に静的コールグラフのサイクルを検知した場合はコンパイルエラー **`TH019: RecursionDisallowed`** を送出する。
3. **未定義関数呼び出しおよび関数値の直接参照禁止**:
   - 宣言されていない未定義の関数識別子に対して呼び出し `foo(...)` を行った場合は、コンパイルエラー **`TH057: UndefinedFunction`** を送出する。
   - 本言語に関数ポインタ型・第一級関数値は存在しないため、関数識別子を `(...)` による呼び出しを伴わず値または参照として記述した場合（例: `val f = my_fn;`, `my_fn;`）は、コンパイルエラー **`TH058: FunctionAsValueDisallowed`** を送出する。
4. **パラメータおよび戻り値の型制約**:
   TrueType VM のスタック値受け渡し制約に基づき、関数のパラメータ型および戻り値型は、**スカラープリミティブ型（`int`, `bool`, `funits`, `px`, `frames`）に限定される (MUST)**。`tape` や幾何ハンドル型（`Selector`, `PointRef` 等）を引数または戻り値として宣言することは禁止され、違反時はコンパイルエラー **`TH104: TypeMismatch`** を送出する。
5. **Function ID の割り当て**: 各関数には出現順に 0 から始まる整数 ID（$0, 1, \dots$）が割り当てられる。フォント内で定義可能な関数総数は最大 65,535 個（最大 Function ID は 65,534）であり、これを超過して関数を定義した場合はコンパイルエラー **`TH110: FunctionDefOverflow`** を送出する。同名関数の重複宣言はコンパイルエラー **`TH018: DuplicateFunction`** を送出する。
6. **スタック呼出プロトコル**:
   - 引数を **逆順（右から左: $\text{Arg}_N \dots \text{Arg}_1$）** でプッシュ（個数不一致時はコンパイルエラー **`TH016: ArgumentCountMismatch`**）。
   - `PUSH FunctionID` $\to$ `CALL[]` を発行。
   - 関数本体先頭でスタックから引数を順次ポップし、静的フレームスロットへ格納。
7. **戻り値と脱出**: `return expr;` は評価結果をスタック最上位に積んで `ENDF[]` 直前へジャンプする（型不一致時はコンパイルエラー **`TH017: ReturnTypeMismatch`**、関数外での使用はコンパイルエラー **`TH015: ReturnOutsideFunction`**）。

#### 5.5.4 仮想マシン実行ライフサイクルとコンテキスト分離
1. **フォントロード時**: `fpgm` が 1 度だけ実行され、すべてのユーザー定義関数が VM に登録される。
2. **解像度・サイズ変更時**: ポイントサイズや PPEM が変更されるたびに、グリフ描画に先立ち `prep` が実行される。
   - **幾何操作および `stab` の禁止**: `prep` および `fpgm` の関数内ではグリフ輪郭データ（Zone 1）が存在しないため、**幾何セレクタ参照、頂点変位（`ShiftX`/`ShiftY`）、および `stab` 破壊ブロックの使用は全面的に禁止される (MUST NOT)**。違反時はコンパイルエラー **`TH022: GeometricOpInPrepDisallowed`** を送出する。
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

1. **配置オフセットのエンコーディング**: 各コンポーネントグリフは、指定された $(X, Y)$ のオフセット寸法に基づき配置される。**オフセット式 `@(x, y)` における `x` および `y` は、コンパイル時定数の `funits` 型式でなければならない (MUST)**。動的変数式が指定された場合はコンパイルエラー **`TH041: DynamicComponentOffsetDisallowed`** を送出し、型が `funits` でない場合はコンパイルエラー **`TH104: TypeMismatch`** を送出する。オフセットが省略された場合は $(0\text{.funits}, 0\text{.funits})$ としてエンコードされる。語長および解像度に応じて TrueType 仕様に準拠したフラグ（`ARG_1_AND_2_ARE_WORDS`, `ARGS_ARE_XY_VALUES`, `ROUND_XY_TO_GRID` 等）が自動合成される。
2. **存在性検証**: 指定された子グリフ名がフォント定義内に存在しない場合、コンパイラはエラー **`TH028: ComponentGlyphNotFound`** を送出する。
3. **有向非巡回グラフ（DAG）検証**: コンパイラは全グリフの合成依存関係を走査し、循環参照（閉路: Cycle）を検知した場合は直ちにコンパイルエラー **`TH026: CircularComposition`** を送出してビルドを中止する。
4. **直接幾何要素アクセスおよび `stab` の禁止**: 複合グリフには親グリフ自身の直接輪郭（Contours）および頂点が存在しないため、`compose` を含むグリフ内において直接輪郭を要求する幾何セレクタ（`VerticalPair`, `HorizontalBar`, `Contour[i]`, `Baseline`, `CapHeight` 等）の呼び出し、**`raw_pt(...)` による頂点参照、および `stab` 破壊ブロックの配置は全面的に禁止される (MUST NOT)**。違反時はコンパイルエラー **`TH032: GeometricSelectorsInCompositeDisallowed`** を送出する。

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
   ネイティブ `DIV[]`（オペコード `0x62`）はスタック引数順序（スタックトップが除数、第 2 要素が被除数）を厳守した上で $(A \times 64) / B$ を計算する。コンパイラは除数極値（$B = -2^{31}$）、除数絶対値 1（$|B| = 1$）、および被除数極値（$A = -2^{31}$）に対する早期判定および符号分離後、小数被除数に対する床関数恒等式シフト、大数被除数に対する純粋算術二進復帰除算を用いて、循環定義のないゼロ方向丸め商 $\operatorname{trunc}(A/B)$ を合成する。具体的なアルゴリズムは 7.3.2 節に準拠する。
3. **算術ビットシフト (`<<`, `>>`)**:
   - **シフト量の有効範囲**: 有効シフト量 $N$ は **$0 \le N \le 31$** と定義される (MUST)。定数畳み込み時に $N < 0$ または $N \ge 32$ が指定された場合はコンパイルエラー **`TH061: InvalidShiftAmount`** を送出する。動的シフト量 $N$ が与えられた場合、Safe モードでは実行時に範囲外シフトによる異常ループや不正動作を防ぐガードコードを自動合成する（$N < 0$ の場合は 0 回シフトとして元の値 $A$ を返却し、$N \ge 32$ の場合は `<<` では `0`、`>>` では符号拡張結果として $A < 0$ なら `-1` そうでなければ `0` を返却してループを最大 31 回に有界化する (MUST)）。なお、`unsafe` スコープ内における範囲外シフト量の挙動は未定義動作（7.2 節）とする。
   - `A << N`: シフト量 $N$ がコンパイル時定数の場合は $N$ 回のインライン自己加算（$A + A \to \times 2 \dots$）命令列へ展開され、動的変数の場合はシフト量レジスタを用いた有界加算ループへと脱糖される (MUST)。
   - `A >> N`: 算術右シフト（Floor 除算 $\lfloor A / 2^N \rfloor$ 相当）として展開される。除算エミュレーションとの循環依存を排除するため、ビットプレーン抽出ループおよび下限方向丸め（Floor）補正コード列へと脱糖される (MUST)。
4. **ビット単位論理演算 (`&`, `|`, `^`, `~`)**:
   TrueType VM にはスタック真偽値用の `AND[]` / `OR[]` / `NOT[]` のみが存在し、32 ビット整数ビット演算命令が存在しない。コンパイラはこれらを加算オーバーフローを起こさない安全な展開として、32 ビットの各ビットプレーンに対するビット抽出（減算マスク判定）および真偽値演算＋再合成コードへと展開する (MUST)。
5. **剰余 (`A % B`)**:
   商のゼロ方向切り捨て（3.4.1 節）に基づき、$A - \operatorname{int\_div}(A, B) \times B$ を計算するインライン命令列へと脱糖される。ただし、**$|B| = 1$（$B = 1$ または $B = -1$）の場合は、$\operatorname{int\_div}(-2^{31}, -1)$ の飽和クランプによる誤差（$-1$ 残留）を防止するため、早期判定により常に `0` を返却する (MUST)**（7.3.2 節 1 項参照）。

### 5.6 unsafe 機構と破壊エンジンの意味論

#### 5.6.1 UnsafeFlags の完全検証と権限要求規則
指定可能なフラグは `IgnoreDof`, `RawPoints`, `AllowStackGlitch`, `AllowCorruptor` の 4 種に限定され、未知のフラグが渡された場合はコンパイルエラー **`TH012: UnknownUnsafeFlag`** を送出する。各フラグの適用権限は以下の通りである：
- **`IgnoreDof`**: グリフ宣言の `unsafe(IgnoreDof)` に付与された場合、当該グリフに対する DoF 静的検証（`TH002`）を免除する。
- **`RawPoints`**: `raw_pt(point_index)` の呼び出しを認可する（未指定時は **`TH007: UnsafeRawPointsRequired`**）。
- **`AllowStackGlitch`**: `asm { ... }` ブロックの記述、および `stab` ブロック内における `inject_bytecode_glitch = true;` の指定に必須（未指定時は **`TH048: UnsafeStackGlitchRequired`**）。
- **`AllowCorruptor`**: `stab { ... }` ブロックの記述に必須（未指定時は **`TH047: UnsafeCorruptorRequired`**）。

※引数を省略した `unsafe { ... }` ブロックにおいては上記 4 つの特権フラグはいずれも有効化されず、動的ゼロ除算ガード（5.5.7 節）、動的 `tape` 境界クランプ（3.3 節）、および動的シフト範囲ガード（5.5.8 節）の安全機構の省略のみが有効となる。

#### 5.6.2 Stab (Corruptor) エンジンの配置制約と決定論的数理仕様
1. **配置制約およびプロパティ検証**:
   - `stab { ... }` ブロックは、単純グリフ（`compose` を含まない）の直下に配置された `unsafe(AllowCorruptor)` ブロック内でのみ宣言可能であり、1 グリフにつき最大 1 つまで許可される (MUST)。
   - `prep` または `fpgm` 内に配置した場合は **`TH022: GeometricOpInPrepDisallowed`**、複合グリフ内に配置した場合は **`TH032: GeometricSelectorsInCompositeDisallowed`**、`compute` ブロック・制御構文（`if`, `while`, `for`）内部への配置および同一グリフ内での複数配置は **`TH046: InvalidStabPlacement`** を送出する。
   - **`interval` プロパティは必須**であり、省略された場合はコンパイルエラー **`TH053: MissingRequiredProperty`** を送出する。右辺式は正のコンパイル時定数 `frames` 型式（$k \ge 1\text{.frames}$）でなければならず、動的式の場合は **`TH044: ConstantExpressionRequired`**、型不一致時は **`TH104: TypeMismatch`**、$k \le 0\text{.frames}$ の場合はコンパイルエラー **`TH052: InvalidStabInterval`** を送出する。
   - 省略可能プロパティのデフォルト値は `select = All`, `stepping = Discrete`, `inject_bytecode_glitch = false`, `displacement { default = 0.px; exceptions = {}; }` とする。
   - `stab` ブロック内および `displacement` ブロック内の同一プロパティの重複記述は **`TH050: DuplicateDeclaration`** を送出する。
2. **ホスト時間レジスタ・ステップ番号・非負ユークリッド位相**:
   時間 $t$ は Storage Area スロット 0（`STORAGE_HOST_TIME`）から取得される。標準ラスタライザ環境でスロット 0 が供給されない場合、コンパイラは `prep` 内で現在の解像度（`PPEM`）から擬似的な時間シードを生成するフォールバックコードを出力する。
   フレーム間隔 $k \ge 1$ に対し、負時刻 $t < 0$ においても周期および補間方向の一貫性を保つため、床除算（Floor）による離散ステップ番号 $s$ および非負ユークリッド剰余 $r_t$ を算出する (MUST)：
   $$s = \lfloor t / k \rfloor = \begin{cases} \operatorname{trunc}(t / k) & (t \ge 0 \ \text{または} \ t \bmod k == 0) \\ \operatorname{trunc}(t / k) - 1 & (t < 0 \ \text{かつ} \ t \bmod k \ne 0) \end{cases}$$
   $$r_t = t - s \cdot k \quad (0 \le r_t < k), \qquad \alpha = \frac{r_t}{k} \quad (0.0 \le \alpha < 1.0)$$
3. **32-bit Lehmer RNG (Park-Miller LCG, Schrage 法) とステップ依存シード**:
   すべての環境で中間積オーバーフローおよびゼロ除算なく同一の破壊パターンを再現し、かつ `interval = k.frames` 期間中の乱数不変性とステップ間連続性を保証するため、生の時刻 $t$ ではなく **離散ステップ番号 $n \in \{s, s+1\}$** を用いて以下の Schrage 法数理モデルを展開する (MUST)。
   乗数定数 $a = 16807$、法 $m = 2147483647$、商定数 $q = \lfloor m / a \rfloor = 127773$、剰余定数 $r = m \pmod a = 2836$ に対し、シード $X_0(n)$ は素数 $K = 32749$ によるハッシュ乗算（積の上限 $65535 \times 32749 = 2,146,205,715 < 2^{31}-1$）を経て、**必ず $[1, 2147483646]$ の閉区間へ正規化** される：
   $$H(n) = (n \oplus (\text{GlyphID} \times 32749)) \ \& \ \text{0x7FFFFFFF}$$
   $$X_0(n) = (H(n) \pmod{2147483646}) + 1$$
   各ステップの遷移を 32 ビット符号付き整数の限界内で安全に計算する：
   $$X_{j+1} = a(X_j \pmod q) - r\lfloor X_j / q \rfloor, \qquad \text{if } X_{j+1} < 0 \text{ then } X_{j+1} = X_{j+1} + m$$
   `select = RandomSinglePoint` のとき、輪郭点が存在する場合（$\text{TotalGlyphPoints} > 0$）は $\text{target\_point} = X_1(n) \pmod{\text{TotalGlyphPoints}}$ が選択される（輪郭点 0 の空グリフではスキップ）。
4. **スカラー変位の 2 次元ベクトル射影モデル**:
   ステップ $n$ における頂点 $i$ の目標変位ベクトル $\vec{D}_n(i) = (D_{n,x}(i), D_{n,y}(i))$（26.6 固定小数点値）は、以下のように決定論的に導出される (MUST)：
   - 頂点 $i$ が `select` 対象に含まれない場合（`RandomSinglePoint` における非選択頂点）、$\vec{D}_n(i) = (0, 0)$。
   - 対象頂点 $i$ について、`exceptions` 内のセレクタに合致すればその指定振幅 $d_i \in \text{px}$（先勝ちとし、同一頂点に複数例外が重複した場合は警告 **`TH203: OverConstrained`** を送出）、いずれにも合致しなければ `default` の振幅 $d_i$ を採用する。
   - $d_i = 0\text{.px}$ の場合は $\vec{D}_n(i) = (0, 0)$。
   - $d_i \ne 0\text{.px}$ の場合は、ステップ $n$ における頂点 $i$ 用の連続 Lehmer RNG 出力ペア $(U_x, U_y) \in [1, 2147483646]^2$ を用いて方向符号および成分量を生成する：
     $$\sigma_x = \begin{cases} +1 & (U_x \bmod 2 == 0) \\ -1 & (U_x \bmod 2 == 1) \end{cases}, \qquad \sigma_y = \begin{cases} +1 & (U_y \bmod 2 == 0) \\ -1 & (U_y \bmod 2 == 1) \end{cases}$$
     $$\Delta_x = \sigma_x \cdot \operatorname{sgn}(d_i) \cdot (U_x \bmod (|d_i| + 1)), \qquad \Delta_y = \sigma_y \cdot \operatorname{sgn}(d_i) \cdot (U_y \bmod (|d_i| + 1))$$
   - 当該振幅 $d_i$ の適用元が `exceptions` 内の固有方向軸を持つセレクタ（水平 `EdgeRef` または `Extremes.Top`/`Bottom` $\to Y$ 軸のみ；垂直 `EdgeRef` または `Extremes.Left`/`Right` $\to X$ 軸のみ）である場合は非該当軸の成分を $0$ にマスクする。`default` 適用頂点および無軸 `raw_pt` 例外の場合は $(\Delta_x, \Delta_y)$ の両軸成分をそのまま $\vec{D}_n(i)$ とする。
5. **`stepping = Discrete` / `Continuous` の線形補間（Lerp）数理**:
   - `stepping = Discrete` の場合：各頂点 $i$ に適用される変位は $\vec{D}(i, t) = \vec{D}_s(i)$ である。
   - `stepping = Continuous` の場合：`select = All` および `RandomSinglePoint` の双方を統一的に扱い、全頂点 $i$ についてステップ $s$ の変位場 $\vec{D}_s(i)$ と次ステップ $s+1$ の変位場 $\vec{D}_{s+1}(i)$ から 26.6 固定小数点整数演算（対称四捨五入、中間積オーバーフロー時は商・剰余分解）により決定論的に補間算出する (MUST)：
     $$\vec{D}(i, t) = \operatorname{round}\left( \frac{(k - r_t)\vec{D}_s(i) + r_t \vec{D}_{s+1}(i)}{k} \right)$$
6. **`displacement` プロパティの型検査規則**:
   `default = Expr;` における `Expr` は、全軸適用基準変位振幅を表す **コンパイル時定数の `px` 型式でなければならない (MUST)**。
   `exceptions = { ExceptionArm, ... };` における各 `ExceptionArm`（`PostfixExpr => Expr`）は、左辺が `PointRef` または `EdgeRef` を表すセレクタ式、右辺 `Expr` が **コンパイル時定数の `px` 型式でなければならない (MUST)**。
   動的変数が指定された場合はコンパイルエラー **`TH044: ConstantExpressionRequired`**、型が異なる場合は **`TH104: TypeMismatch`**、左辺が不適合なセレクタ式である場合は **`TH014: InapplicableSelectorMethod`** を送出する。
7. **グリッチバイトコード注入順序**:
   `inject_bytecode_glitch = true`（`AllowStackGlitch` 必須、未指定時は **`TH048: UnsafeStackGlitchRequired`**）による命令列は、**Phase 7（IUP 補間完了直後）**の末尾命令列として決定論的に挿入される。

---

## 6. 組み込み機能と標準環境 (Built-in Features & Runtime)

### 6.1 組み込みトポロジーセレクタ (Built-in Selectors)
- `VerticalPair.Leftmost`: $X$ 座標最小の垂直ステムペア（`VerticalStemPair` 型）。
- `VerticalPair.Rightmost`: $X$ 座標最大の垂直ステムペア（`VerticalStemPair` 型）。
- `HorizontalBar.Middle`: グリフ垂直中央帯（15%〜85%）の水平バー（`HorizontalStemPair` 型）。適合要素がない場合は **`TH004: UndefinedSelector`** を送出。
- `Baseline`: $Y=0$ 近傍の水平アライメント頂点群（水平 `EdgeRef` 型）。
- `CapHeight`: 大文字上端近傍のアライメント頂点群（水平 `EdgeRef` 型）。
- `Contour[i].Extremes.(Top|Bottom|Left|Right)`: 輪郭 $i$ における On-curve 優先の極値点（`PointRef` 型）。輪郭インデックス $i$ は 0 以上のコンパイル時定数 `int` でなければならず、動的変数が指定された場合はコンパイルエラー **`TH044: ConstantExpressionRequired`**、型が異なる場合は **`TH104: TypeMismatch`**、インデックスが範囲 $[0, \text{ContourCount}-1]$ を逸脱した場合（負数または輪郭総数以上）はコンパイルエラー **`TH108: ContourIndexOutOfBounds`** を送出する。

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
| **`TH001`** | SyntaxError | 構文のパース失敗、不正トークン・未知属性・不正列挙値、または不正なUnicodeエスケープ |
| **`TH002`** | UnresolvedDoF | 幾何軸上に拘束アンカーが存在せず位置が一意に決定不能 |
| **`TH004`** | UndefinedSelector | 指定されたトポロジー要素がグリフ内に存在しない |
| **`TH005`** | UndefinedToken | デザイントークン名前空間内に存在しない識別子 |
| **`TH007`** | UnsafeRawPointsRequired | `raw_pt` の使用に `unsafe(RawPoints)` が未指定 |
| **`TH008`** | InvalidLValue | 代入式の左辺に代入不可能な式（`tape.length` 等）を指定 |
| **`TH009`** | ReassignmentToVal | `val` で宣言された不変変数への再代入 |
| **`TH010`** | UndefinedVariable | スコープ内に存在しない変数識別子の参照 |
| **`TH011`** | DuplicateIdentifier | スコープ内での重複宣言・シャドーイング、`tokens` 内重複、または組み込み保護識別子の再定義 |
| **`TH012`** | UnknownUnsafeFlag | `unsafe(...)` に無効なフラグ識別子が指定された |
| **`TH013`** | BreakContinueOutsideLoop | `break` または `continue` がループ外で使用された |
| **`TH014`** | InapplicableSelectorMethod | セレクタ型に不適合な操作・軸不整合アクセス、または中間セレクタエンティティの単独値評価 |
| **`TH015`** | ReturnOutsideFunction | `return` 文が `fn` ブロック外で使用された |
| **`TH016`** | ArgumentCountMismatch | 関数呼び出し時の引数の個数がシグネチャと一致しない |
| **`TH017`** | ReturnTypeMismatch | 関数の `return` 式の型が戻り値型と一致しない |
| **`TH018`** | DuplicateFunction | `fpgm` 内で同名の関数が重複して宣言された |
| **`TH019`** | RecursionDisallowed | 関数が直接的または間接的に再帰呼び出しを行っている |
| **`TH020`** | MissingReturn | 戻り値型を持つ関数で全制御パスが構文上 return で終端していない |
| **`TH021`** | InvalidReturnValue | void 関数での値返却、または非 void 関数での式なし return |
| **`TH022`** | GeometricOpInPrepDisallowed | `prep` または `fpgm` 内での幾何セレクタ参照・頂点変位・`stab` 破壊ブロックの使用 |
| **`TH023`** | RelationalTypeMismatch | 異なる単位型間の比較、`bool` への順序比較、または `bool` と整数との比較演算 |
| **`TH024`** | UnaryTypeMismatch | 型に対して無効な単項演算子の適用 |
| **`TH025`** | IndexOutOfBounds | コンパイル時定数インデックスが `tape<T, N>` の範囲 $[0, N-1]$ を逸脱 |
| **`TH026`** | CircularComposition | `compose(...)` によるグリフ合成の循環参照（閉路）を検出 |
| **`TH027`** | InvalidExpressionStatement | 呼び出しまたは副作用を伴わない式（単独変数、算術式、`raw_pt` 単独等）を文として記述 |
| **`TH028`** | ComponentGlyphNotFound | `compose(...)` で指定されたコンポーネントグリフ名がフォント内に存在しない |
| **`TH029`** | InvalidFloatLiteral | 単位サフィックス（`.px`）を伴わない独立した浮動小数点リテラルの使用 |
| **`TH030`** | InvalidAttributeArg | `Render` 属性に未知・重複のパラメータ名または不正な型の値を指定 |
| **`TH031`** | InvalidTapeLength | `tape<T, N>` の長さ $N$ に 0 以下または 65,534 超の整数を指定 |
| **`TH032`** | GeometricSelectorsInCompositeDisallowed | 複合グリフ（`compose`）内で直接輪郭セレクタ、`raw_pt`、または `stab` を使用 |
| **`TH033`** | KerningGlyphNotFound | `kerning` ペアに指定されたグリフ名がフォント定義内に存在しない |
| **`TH034`** | UnterminatedComment | 複数行コメント `/*` が閉じられないままファイル終端（EOF）に到達 |
| **`TH036`** | ConstTokenInCvtContext | `const` 宣言されたトークンを CVT を要求する幾何ルールに指定 |
| **`TH038`** | InvalidZeroComparison | 非ゼロのスカラー整数と単位型との不当な比較演算 |
| **`TH039`** | DuplicateRenderAttribute | トップレベルにおいて `[Render(...)]` 属性が複数回宣言された |
| **`TH040`** | DuplicateUnicodeMapping | 同一 Unicode コードポイントへの重複したグリフマッピングを検出 |
| **`TH041`** | DynamicComponentOffsetDisallowed | 複合グリフオフセットに動的変数を指定（定数式違反） |
| **`TH042`** | MetricsGlyphNotFound | `metrics` ブロックに指定されたグリフ名がフォント定義内に存在しない |
| **`TH043`** | InvalidGlyphNameLength | グリフ名（または `post` シリアライズ後名称）のバイト長が 0 または 63 バイト超過 |
| **`TH044`** | ConstantExpressionRequired | 定数式が要求される箇所（静的テーブル宣言、輪郭インデックス等）に動的変数を指定 |
| **`TH045`** | InvalidTapeDeclarationScope | ネストしたブロックや関数内など不正なスコープでの tape 宣言 |
| **`TH046`** | InvalidStabPlacement | `compute` や制御構文内など不正位置への `stab` 配置、または単一グリフ内複数 `stab` 宣言 |
| **`TH047`** | UnsafeCorruptorRequired | `stab` ブロックの使用に `unsafe(AllowCorruptor)` が未指定 |
| **`TH048`** | UnsafeStackGlitchRequired | `asm` ブロックまたは `inject_bytecode_glitch = true` に `unsafe(AllowStackGlitch)` が未指定 |
| **`TH049`** | IntegerOverflow | リテラル範囲超過、または定数畳み込み時の 32 ビット符号付き整数／26.6 オーバーフロー |
| **`TH050`** | DuplicateDeclaration | トップレベル各ブロック、同一 `metrics`/`glyph` 名、同一グリフ `compose`、または `stab` プロパティの重複 |
| **`TH051`** | UnknownType | 変数宣言や `cast<T>` 等に言語仕様に存在しない未知の型名を指定 |
| **`TH052`** | InvalidStabInterval | `stab` の `interval` に 0 以下（$\le 0\text{.frames}$）の値を指定 |
| **`TH053`** | MissingRequiredProperty | `stab` ブロック等の必須プロパティ（`interval` 等）が欠落 |
| **`TH054`** | NonStorableType | 実行時可変変数（`var`）に格納不可能なコンパイル時幾何ハンドル型を指定 |
| **`TH055`** | UnconstrainedReferencePoint | `InterpolateBetween(p1, p2)` の基準点 `p1` または `p2` が対象軸において未拘束 |
| **`TH056`** | StaticGeometricOpInComputeDisallowed | `compute` または制御構文内で静的幾何拘束操作（`AlignToGrid`, `ConstrainTo`, `InterpolateBetween`）を呼出 |
| **`TH057`** | UndefinedFunction | 宣言されていない未定義の関数識別子の呼び出し |
| **`TH058`** | FunctionAsValueDisallowed | 関数識別子を呼び出し `(...)` を伴わず値または参照として記述 |
| **`TH059`** | UndefinedMember | 非セレクタ型やサポート外の型に対する未定義のメンバー/プロパティアクセス |
| **`TH060`** | UninitializedGlobalReference | `prep` 内において初期化完了前のグローバル変数（`var`/`val`）を直接または関数経由で参照 |
| **`TH061`** | InvalidShiftAmount | 定数ビットシフト（`<<`, `>>`）のシフト量に範囲 $[0, 31]$ 外の値を指定 |

#### 7.1.2 仮想マシン物理リソース・型システム・実行時エラー (`TH100`〜`TH199`: Fatal)
| コード | 名称 | 説明 |
| :--- | :--- | :--- |
| **`TH101`** | StorageOverflow | TrueType Storage Area の最大容量（65535）超過 |
| **`TH102`** | StackDepthExceeded | 式評価またはループによる VM 実行時スタック深度超過 |
| **`TH103`** | InvalidTapeElementType | `tape` の要素型にサポート外の型を指定 |
| **`TH104`** | TypeMismatch | 代入・引数渡し・演算子・キャストにおける型・次元の不一致 |
| **`TH105`** | CvtOverflow | デザイントークンの登録数が TrueType の最大 CVT 制限を超過 |
| **`TH106`** | DivisionByZero | 定数畳み込み時のゼロ除算または算術除算オーバーフロー |
| **`TH107`** | BooleanConditionRequired | `if`, `while`, または `for` の条件式が `bool` 型ではない |
| **`TH108`** | ContourIndexOutOfBounds | `Contour[i]` のインデックス $i$ がグリフ輪郭数の範囲外 |
| **`TH109`** | TwilightPointOverflow | トワイライトゾーン（Zone 0）の同時確保上限を超過 |
| **`TH110`** | FunctionDefOverflow | 定義された関数総数が TrueType の最大制限（65535）を超過 |

#### 7.1.3 タイポグラフィ・バイナリ警告 (`TH200`〜`TH299`: Warning)
| コード | 名称 | 説明 |
| :--- | :--- | :--- |
| **`TH201`** | MetricOverlap | `lsb < 0`、`rsb < 0`、または `advance < lsb + W + rsb` となり形状が重なり合う |
| **`TH202`** | InconsistentRsb | 宣言された `rsb` と輪郭データから計算された幾何学的 RSB が不一致 |
| **`TH203`** | OverConstrained | 同一頂点に対する競合する複数の整列ルールまたは重複する `stab` 例外 |
| **`TH206`** | DeltaBandExceeded | デフォルト delta_base (9) の適用帯域（PPEM < 9 または PPEM > 56）を超過 |
| **`TH235`** | DeadWhenArm | 先行するアームに完全に包含される、または空区間により絶対に実行されない `when (ppem)` アーム |
| **`TH237`** | DeltaValuePromotedToShpix | `DELTAP` の物理限界または 1/8 刻み規約を外れる変位が指定され `SHPIX` へ自動昇格 |

### 7.2 未定義動作・実装依存の動作 (Undefined & Implementation-Defined Behavior)
1. **スタックアンダーフロー**: `unsafe(AllowStackGlitch) { asm { ... } }` 内で不正なスタック操作を行った場合の挙動は、対象プラットフォームの TrueType ラスタライザ（FreeType, DirectWrite, CoreText 等）の例外処理実装に依存する。
2. **チューリング計算の停止性**: `compute` ブロック内のループが停止しない場合、フォントラスタライザの命令実行制限（タイムアウトや最大命令実行ステップ数）に依存する。
3. **Unsafe スコープでのゼロ除算**: `unsafe` ブロック内において動的ゼロ除算が発生した場合、ラスタライザのハードウェア例外処理に依存する。
4. **Unsafe 内での物理頂点数超過アクセス**: `unsafe(RawPoints)` 内において、グリフの物理頂点数を超えるインデックスを `raw_pt` に指定した場合の挙動は、対象プラットフォームのラスタライザの境界外メモリ保護実装に依存する。
5. **インライン Asm での未定義命令実行**: `unsafe(AllowStackGlitch) { asm { ... } }` 内で TrueType 命令セットに存在しない未定義オペコード値を直接記述して実行した場合の挙動は、ラスタライザの例外ハンドラに依存する。
6. **Unsafe 内での `tape` 範囲外読み書き**: `unsafe` スコープ内において動的インデックスが $[0, N-1]$ を逸脱して Storage Area へ読み書きを行った場合、隣接変数破壊やラスタライザの境界チェック例外処理に依存する未定義動作となる。
7. **実行時 32 ビット符号付き整数オーバーフロー**: 実行時の算術演算（`+`, `-`, `*`, 単項 `-`、左シフト `<<`）および次元付き型演算の結果が符号付き 32 ビット範囲 $[-2^{31}, 2^{31}-1]$ を逸脱した場合の結果は、対象 VM の実装および算術エミュレーション展開経路に依存する未定義動作となる（2 の補数ラップアラウンドを保証しない）。
8. **Unsafe 内での範囲外ビットシフト**: `unsafe` スコープ内において動的ビットシフト（`<<`, `>>`）のシフト量 $N$ が範囲 $[0, 31]$ を逸脱した場合の挙動は未定義動作となる。

### 7.3 仮想マシン算術エミュレーション標準リファレンス (Arithmetic Emulation Reference Implementation)
本節は、TrueType 仮想マシンの物理的制約下において、コンパイラが 5.5.8 節および 5.6.2 節に規定される算術命令を合成する際の**規範的リファレンスアルゴリズム（Normative Reference Implementations）**を定義する。コンパイラの実装はいかなる場合も本節に定義される数学的動作と完全に一致しなければならない (MUST)。

#### 7.3.1 スカラー整数乗算 (`int * int`) の完全決定論的コード合成
TrueType VM 命令 `MUL[]`（オペコード `0x63`）はスタックから 2 値をポップし、積を 64 で割った商を対称四捨五入してプッシュする（内部 64 ビット精度）。
スカラー整数積 $A \times B$ が 32 ビット符号付き整数範囲（$[-2^{31}, 2^{31}-1]$）に収まる有効な演算において、`ABS[]` による負数最小値（$-2^{31}$）のオーバーフローを避けるため、コンパイラは以下の符号付き直接比較分岐命令列を出力する（積が 32 ビット符号付き範囲を超過した場合の挙動は 7.2 節 7 項の未定義動作とする）：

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
動的ゼロ除算ガード（5.5.7 節）を通過後、コンパイラはスタック引数順序（スタックトップが除数）を厳守した上で以下の通りスケール除去命令を展開する：

1. **除数・被除数の極値判定と符号分離**:
   - **$B = -2^{31}$ の場合**:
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
- **7.0.0-rc31**: 最大関数総数上限（65,535）、$\text{AllGlyphs}$ 導入、$-2^{31}/-1$ 飽和クランプ確定、トワイライトゾーン確保条件、`\u{X...}` 範囲制約、`WhenAction` エラー分離等。
- **7.0.0-rc32**: `UnsafeMember` への `TapeDecl` 復元、`exceptions` 末尾セミコロン衝突解消、`TapeDecl` 長さ式緩和、`SimpleGlyphs = ∅` フォールバック、`EdgeRef.Shift` 軸推論、グローバル変数可視性拡張と包括的シャドーイング禁止、`DELTAP` 下限昇格、`raw_pt` 型検査等。
- **7.0.0-rc33**:
  - **構文・字句整合性の徹底**: `ExprStmt` を `Expr ";"` へ拡張し `TH027` の到達性を確保（4.3 節・5.1 節）。2.5.2 節の全組み込み識別子を字句解析上 `Ident` トークン（一部文脈キーワード）へ統一し、4.5.2 節の `SelectorAtom`/`ContourExpr` を撤去して二重導出を完全解消、さらに 2.5.2 識別子の変数・関数等への再定義を `TH011` で禁止。式リテラルから `StringLiteral` を撤去（4.5.2 節）。`IntLiteral` の最小値 `-2147483648` 許容規則・超過エラー `TH049`・`PixelLiteral` 対称四捨五入変換を規定（2.6.1 節）。トップレベル重複宣言・`compose` 重複・`Render` 重複引数・未知型名 `TH051`・`TapeDecl` `>` 解消規則を整備（4.1〜4.3 節）。
  - **幾何ハンドル型と 7 段階パイプラインの完全調和**: 幾何型をコンパイル時幾何ハンドル型（`var` 格納不可: `TH054`）として位置付け、`StemPair` を `VerticalStemPair` と `HorizontalStemPair` へ厳密分化、`.Outer`/`.Inner` の幾何定義と `HorizontalBar` の `ShiftY` 軸推論誤りを是正（3.2 節・3.6 節・6.1 節）。`compute`・制御構文内での静的幾何操作を `TH056` で禁止し、Phase 3 を制御フロー・データ依存保持の直列実行へ改定、Phase 4 における `WhenArm` 静的分割と `0.px`/非 1/8 刻み/`in 20..10`/帯域外昇格規則を確定（5.3 節・5.4 節）。`PointRef.AlignToGrid()`・`InterpolateBetween`（`TH055`）・DoF 拘束算定規則・Zone 0 確保条件・`[PreserveNativeOutlines]` 具体的命令（`MDAP[0]`, `SCANCTRL`, `SCANTYPE`）を明文化（3.2 節・3.6 節・5.3 節）。
  - **型変換・`prep` スコープ・OpenType 規格・VM 算術のバグ修正**: `cast<T>` 全許可表（`bool <-> int`, 恒等変換）と 32-bit 中間積オーバーフロー回避展開を明文化（3.5 節）。`if`/`while`/`for` ブロックスコープ解放、`prep` 初期化前参照禁止 `TH060`、未定義関数 `TH057`、関数値参照 `TH058`、不明メンバー `TH059`、純粋構文的 `TH020` 解析、および `PUSHW[0]` ニーモニックを是正（3.3 節・3.7 節・5.5.1〜5.5.3 節）。`MaxExprStackDepth`・コンパイラスクラッチスロット計上・`DAG_Depth` 定義・`TH201` 輪郭幅算入・`OS/2` 垂直メトリクスと `head` の分離・`post` Format 2.0 63 バイト上限（`TH043`）を整備（5.2 節）。`MUL[]` の対称四捨五入表記修正、シフト範囲 $[0, 31]$ 制約（`TH061`）、`(-2^31) % (-1) == 0` の早期特例化、および未定義動作項目追記を実施（3.4 節・5.5.8 節・7.2 節・7.3 節）。
  - **`unsafe` 権限と `Stab` エンジンの数理的再構築**: `AllowCorruptor`（`TH047`）・`AllowStackGlitch`（`TH048`）の権限バインドと `stab` 配置制限（`TH022`, `TH032`, `TH046`）・必須/正値 `interval` 検証（`TH052`, `TH053`）を完備（5.6.1〜5.6.2 節）。`stab` の RNG シードを生の時刻 $t$ から非負床除算ステップ番号 $s = \lfloor t / k \rfloor$ 依存へ修正し、統一 26.6 `Continuous` 線形補間数式およびスカラー変位 2D ベクトル射影モデルを確定（5.6.2 節）。新設診断コード `TH046`〜`TH061` を 7.1 節および本文に完全バインド。