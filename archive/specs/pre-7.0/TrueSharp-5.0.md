# TrueSharp (True#) 言語仕様書 (Version 5.0)

## 1. 言語概要と設計哲学

**TrueSharp（True#）** は、TrueType 仮想マシン（VM）の低級命令群を、現代的な静的型安全・宣言的 DSL によって制御するために設計された、**ハイブリッド・フォント・エンジニアリング言語**です。

本言語は、単なる静的なフォントファイル（`.ttf`）の生成器ではありません。静的な幾何学形状（**Static Shape**）と、リアルタイム・レンダリング・エンジンに対して発行される時間軸を含む命令ストリーム（**Temporal Instruction Stream**）の両方を記述することを目的としています。

### 1.1 コア設計原則
1.  **Safe by Default, Unsafe by Choice**: 基本的には幾何学的トポロジーと自由度解析（DoF）に基づいた安全な記述を強制し、開発者が意図的に `unsafe` ブロックに入った場合のみ、バイト単位の破壊的操作や低級 VM 命令への直接アクセスを許可します。
2.  **Hybrid Execution Model**: 
    *   **Static Layer**: 形状、CVT、メトリクス、コンポジット構成を定義。
    *   **Temporal Layer**: フレーム単位の変位（Stab）や、解像度（PPEM）に応じたデルタ補正を定義。
3.  **Topological Abstraction**: 頂点インデックスではなく、幾何学的意味（`VerticalPair`, `Baseline` 等）によって対象を指定し、形状の変化に強いコードを実現します。

---

## 2. 構文と構造 (Syntax & Structure)

### 2.1 トップレベル構成
```ebnf
Program         ::= { TopLevelBlock } ;
TopLevelBlock   ::= TokensBlock | AttributeDecl | MetricsBlock | KerningBlock | GlyphBlock ;

TokensBlock     ::= "tokens" "{" { TokenDecl } "}" ;
MetricsBlock    ::= "metrics" "{" { MetricDecl } "}" ;
KerningBlock    ::= "kerning" "{" { KerningDecl } "}" ;

TokenDecl       ::= ( "val" | "const" ) Identifier "=" Number [ ".funits" ] ";" ;
MetricDecl      ::= "glyph" "(" String ")" "{" "advance" "=" Number [ ".funits" ] ";" "lsb" "=" Number [ ".funits" ] ";" "rsb" "=" Number [ ".funits" ] ";" "}" ;
KerningDecl     ::= "pair" "(" String "," String ")" "=>" SignedNumber [ ".funits" ] ";" ;
```

### 2.2 グリフ定義の拡張（コンポジション対応）
グリフは、単一の輪郭を持つ「Primitive」か、他のグリフを組み合わせる「Composite」かに分かれます。

```ebnf
GlyphBlock      ::= [ "[" "PreserveNativeOutlines" "]" ] 
                    "glyph" "(" String ")" "{" { GlyphMember } "}" ;

GlyphMember     ::= SelectorDecl
                  | CompositionStmt
                  | FluentRuleStmt
                  | WhenBlock
                  | UnsafeBlock ;

CompositionStmt ::= "compose" "(" String { "," String } ")" ";" ;
```

---

## 3. ハイブリッド・実行モデル (Execution Model)

TrueSharp は、コンパイル時に以下の 2 つのアーティファクトを生成します。

### 3.1 Static Profile (静的プロファイル)
TrueType フォーマットに準拠したバイナリデータ。
*   `glyf` (形状データ)
*   `cvt ` (コントロール値テーブル)
*   `hmtx` (メトリクス: Advance Width, LSB, RSB)
*   `kern` (カーニング情報)

### 3.2 Temporal Instruction Stream (時間軸命令ストリーム)
リアルタイム・レンダラー（TrueSharp Runtime）へ送られる、動的な命令群。
*   `stab` ブロックで定義された、フレーム（`frames`）を単位とする時間的変位。
*   `when (ppem)` ブロックで定義された、解像度依存のデルタ命令。
*   `unsafe { asm { ... } }` で注入された、低級 VM 命令。

---

## 4. 座標系と精度 (Coordinate Systems)

言語内では、以下の 2 つの空間を厳密に区別します。

| 空間 | 単位 | 用途 | 演算特性 |
| :--- | :--- | :--- | :--- |
| **Design Space** | `.funits` | 形状の定義、CVT、メトリクス | 整数演算、幾何学的整合性重視 |
| **Render Space** | `.px` | サブピクセル補正、描画位置調整 | 浮動小数点、ピクセル境界への吸着 |

*   **自動変換**: コンパイラは `Design Space` の値を、レンダリング時の `PPEM` に基づいて `Render Space` へ自動的にスケール変換します。
*   **丸め規則**: `Design Space` への書き戻しは、常に TrueType の整数制約に従い、最も近い整数値に丸められます。

---

## 5. 完全なコード例

### ① 高品質なプロフェッショナル・フォント（Safe Mode）
幾何学的な一貫性と、文字間の関係性を定義する、標準的なフォント制作。

```csharp
tokens {
    val StemWidth = 150.funits;
    val CapHeight = 700.funits;
}

// 全体のメトリクス設定
metrics("H") {
    advance = 200.funits;
    lsb = 25.funits;
    rsb = 25.funits;
}

// カーニング定義
kerning {
    pair("A", "V") => -20.funits;
}

[Render(Mode = "Vector", Smoothing = true, Iup = true)]

glyph("H") {
    // 幾何学的な拘束（Safe）
    val lStem = VerticalPair.Leftmost;
    val rStem = VerticalPair.Rightmost;

    lStem.Outer.AlignToGrid();
    lStem.Width.ConstrainTo(Tokens.StemWidth);

    rStem.Outer.AlignToGrid();
    rStem.Width.ConstrainTo(Tokens.StemWidth);

    Baseline.AlignToGrid();
    CapHeight.AlignToGrid();
}

// コンポジット・グリフ（Safe）
glyph("Á") {
    compose("A", "AcuteAccent"); // A と アクセント記号を合成
    
    // 合成された形状に対して微調整
    when (ppem) {
        in 10..12 => CapHeight.Shift(+0.5.px);
    }
}
```

### ② 低級制御・グリッチ・エンジン（Unsafe Mode）
形状は静的な定義を使いつつ、時間軸とバイトレベルで破壊を注入する。

```csharp
[Render(Mode = "1bit", Smoothing = false, Iup = false)]

glyph("G") {
    [PreserveNativeOutlines]

    // 基本形状は Safe なルールで構築
    val mainStem = VerticalPair.Leftmost;
    mainStem.Width.ConstrainTo(Tokens.StemWidth);

    // Unsafe 領域：時間軸とバイト列の直接操作
    unsafe(IgnoreDof, RawPoints) {
        // 1. リアルタイム・ストリームへの時間的破壊注入
        stab {
            interval = 3.frames;
            select = RandomSinglePoint;
            stepping = Discrete;
            
            displacement {
                default = 50.funits;
                exceptions = {
                    raw_pt("G", 42) => 3000.funits; // 特定の頂点だけ極端に飛ばす
                };
            }
        }

        // 2. 低級バイトコードの直接注入（VMの動作を直接狂わせる）
        asm {
            // TrueType VM のスタックを直接操作する命令列
            SVTCA[1]
            PUSHB[ ] 0xFF
            WCVTP[ ] 
        }
    }
}
```

---

## 6. 診断規約 (Diagnostics)

コンパイラは、設計意図と実際の幾何学的な整合性を検証し、以下のエラーを出力します。

*   **`TH-SAFE-001` (DoF Unresolved)**: 拘束条件が不足しており、頂点の位置が数学的に一意に定まりません（IUPが有効な場合は、自動補完された旨を警告）。
*   **`TH-SAFE-002` (Over-constrained)**: 同一頂点に対し、矛盾する（例：異なる幅を要求する）複数のルールが適用されています。
*   **`TH-UNSAFE-001` (Bytecode Overflow)**: `asm` ブロック内で、スタックの許容範囲を超えるプッシュ操作が検知されました。
*   **`TH-METRIC-001` (Negative Advance)**: `advance` 値が `lsb + rsb` より小さく、文字が重なり合っています。