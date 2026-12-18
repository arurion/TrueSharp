# TrueSharp (True#) 言語仕様書 (Language Specification)

- **バージョン**: 5.0.0-stable
- **作成日 / 最終更新日**: 2026-09-15
- **ステータス**: Stable

---

## 1. 概要と表記規則 (Introduction & Conventions)

### 1.1 目的と設計思想 (Goals & Design Principles)
TrueSharp (True#) は、TrueType 仮想マシン (VM) の低級命令群を、現代的な静的型安全かつ宣言的な DSL によって制御するために設計された、ハイブリッド・フォント・エンジニアリング言語である。

本言語は、以下の 2 つの相反する領域を単一の構文体系で統合することを目的とする。
1.  **Static Typography**: 幾何学的トポロジー、CVT、メトリクスに基づいた、数学的に正確で堅牢なフォント形状の記述。
2.  **Temporal Glitch Engineering**: フレーム単位の変位や低級バイトコード注入による、動的な視覚破壊（Stab/Glitch）の記述。

**設計方針:**
- **Safe by Default**: 幾何学的自由度（DoF）解析により、未拘束点による形状崩壊をコンパイル時に防止する。
- **Hybrid Execution**: 静的な `.ttf` バイナリ（Shape）と、リアルタイム・レンダラーへの命令ストリーム（Temporal Stream）を分離して生成する。
- **Semantic Selection**: インデックス依存を排除し、幾何学的意味（`VerticalPair` 等）に基づく記述を強制する。

### 1.2 表記規則 (Notation & Terminology)
本仕様書における要求レベルは RFC 2119 に準拠する。
- **MUST**: この項目は言語仕様として必須である。
- **SHOULD**: この項目は推奨されるが、実装の自由度が認められる。
- **MAY**: この項目はオプションであり、実装者が任意に選択できる。

---

## 2. 字句構造 (Lexical Structure)

### 2.1 文字セットとエンコーディング (Character Set & Encoding)
ソースファイルはすべて **UTF-8** エンコーディングでなければならない。

### 2.2 空白と改行 (Whitespace & Newlines)
空白文字（スペース、タブ）および改行は、構文的に無視される。ただし、`when` ブロック等の構造的明示のために使用される。

### 2.3 コメント (Comments)
- **単一行コメント**: `//` から行末まで。
- **複数行コメント**: `/*` から `*/` まで。ネストは許可されない。

### 2.4 識別子 (Identifiers)
英数字およびアンダースコア `_` で構成される。先頭文字は英字またはアンダースコアでなければならない。大文字・小文字は区別される（Case-sensitive）。

### 2.5 予約語 (Keywords)
`tokens`, `metrics`, `kerning`, `glyph`, `val`, `const`, `unsafe`, `stab`, `asm`, `when`, `in`, `compose`, `import`, `render` 等。

### 2.6 リテラル (Literals)
TrueSharp 特有の**単位付きリテラル**をサポートする。

- **整数リテラル**: `123` (10進数), `0x1A` (16進数)。
- **単位付きリテラル (Dimensioned Literals)**:
    - `[Number].funits`: フォント設計空間の整数単位。
    - `[Number].frames`: リアルタイム命令における時間ステップ単位。
    - `[Number].px`: レンダリング空間におけるピクセル単位（サブピクセル精度）。
- **真偽値**: `true`, `false`。

### 2.7 演算子と区切り文字 (Operators & Delimiters)
- **算術**: `+`, `-`, `*`, `/`
- **比較**: `==`, `!=`, `<`, `>`, `<=`, `>=`
- **論理**: `&&`, `||`, `!`
- **区切り**: `{`, `}`, `(`, `)`, `[`, `]`, `,`, `;`, `.`

---

## 3. 型システム (Type System)

### 3.1 プリミティブ型 (Primitive Types)
- **DimensionedValue**: 単位を持つ数値。設計空間（`funits`）と描画空間（`px`）の間で、コンパイラによる自動変換が行われる。
- **TemporalValue**: 時間軸に基づく整数値（`frames`）。
- **Boolean**: `true` / `false`。

### 3.2 複合型・参照型 (Compound & Reference Types)
- **Selector**: 幾何学的頂点集合を指す抽象的な参照型（`VerticalPair`, `Baseline` 等）。
- **UnsafeFlags**: `IgnoreDof`, `RawPoints`, `Asm` 等のビットフラグ集合。

### 3.3 ユーザー定義型 (User-Defined Types)
- **Tokens**: プロジェクト全体で共有される定数名前空間。

### 3.4 型の等価性と型変換 (Type Equivalence & Conversion)
- **Implicit Coercion**: `funits` から `px` への変換は、現在の `PPEM` 設定に基づき、コンパイル時に自動的にスケール計算される。
- **Explicit Casting**: 単位の意図的な変更は、リテラル構文によって明示的に行う。

---

## 4. 構文規則 (Syntax & Grammar)

### 4.1 プログラム構造 (Program Structure)
プログラムは、`tokens`, `metrics`, `kerning` ブロック、および 1 つ以上の `glyph` ブロックから構成される。

### 4.2 宣言 (Declarations)
- **Token Declaration**: `val` または `const` を用いて、プロジェクト共通の寸法を定義する。
- **Glyph Declaration**: `glyph("Name") { ... }` 形式で、形状と振る舞いを定義する。

### 4.3 文 (Statements)
- **Fluent Rule Statement**: `Target.ActionMethod()` 形式による幾何学的制約。
- **When Block**: 解像度（PPEM）に応じた条件分岐。
- **Unsafe Block**: `unsafe(Flags) { ... }` による、制約のバイパスと破壊的命令の注入。

### 4.4 式 (Expressions)
**演算子の優先順位 (Operator Precedence)**
1. `.` (Selector/Member Access)
2. `()` (Function Call)
3. `*`, `/` (Multiplication, Division)
4. `+`, `-` (Addition, Subtraction)
5. `==`, `!=`, `<`, `>` (Comparison)
6. `&&`, `||` (Logical)

---

## 5. 意味論と実行モデル (Semantics & Execution Model)

### 5.1 スコープと名前解決 (Scoping & Name Resolution)
- `tokens` 内で定義された識別子は、プログラム全体から `Tokens.Identifier` として参照可能である。
- `glyph` 内の `val` は、そのグリフのスコープに限定される。

### 5.2 評価順序 (Order of Evaluation)
- 幾何学的ルールは、コンパイラによる **DAG (Directed Acyclic Graph) 解析**に基づき、依存関係に従って最適化された順序で実行される。

### 5.3 ライフサイクルとメモリモデル (Memory & Execution Model)
TrueSharp は、以下の 2 つの異なる実行モデルを生成する。

1.  **Static Lifecycle**:
    - コンパイル時に `glyf`, `cvt `, `hmtx`, `kern` テーブルが構築され、不変（Immutable）なバイナリとして出力される。
2.  **Temporal Lifecycle**:
    - `stab` 命令は、ランタイム（TrueSharp Runtime）において、指定された `interval` ごとに評価される。
    - 命令はスタックベースの仮想マシンに対して発行され、フレームごとに頂点座標を更新する。

### 5.4 エラーと例外処理 (Error Handling & Exceptions)
コンパイル時における静的解析エラーとして定義される。
- **`TH-SAFE-001` (DoF Unresolved)**: 未拘束点が存在する。
- **`TH-SAFE-002` (Over-constrained)**: 矛盾する拘束条件。
- **`TH-METRIC-001` (Metric Conflict)**: 負の Advance Width。

---

## 6. 組み込み機能と標準環境 (Built-in Features & Runtime)

### 6.1 組み込み関数・型 (Built-in Identifiers)
- **Selectors**: `VerticalPair`, `HorizontalBar`, `Contour`, `Baseline`, `CapHeight`。
- **Methods**: `.AlignToGrid()`, `.ConstrainTo()`, `.Shift()`, `.InterpolateBetween()`。

### 6.2 コアランタイムライブラリ (Standard Library Scope)
- **TrueSharp Runtime**: 生成された Temporal Instruction Stream を解釈し、ラスタライザの頂点座標をリアルタイムで書き換えるエンジン。

---

## 7. 付録 (Appendices)

### 7.1 完全な形式文法まとめ (Grammar Summary)
*(EBNF 詳細は本文の Section 2.5, 4.3 等に集約されている)*

### 7.2 未定義動作・実装依存の動作 (Undefined & Implementation-Defined Behavior)
- `unsafe { asm { ... } }` ブロック内の命令が、TrueType VM のスタックを破壊した場合の挙動は未定義であり、ランタイムのクラッシュを許容する。

### 7.3 変更履歴 (Changelog)
- 1.0.0: 初版（概念設計）
- 4.0.0: DoF 解析および IUP 自動解決の導入
- 5.0.0: ハイブリッド・モデル（Static/Temporal 分離）および メトリクス・コンポジションの導入