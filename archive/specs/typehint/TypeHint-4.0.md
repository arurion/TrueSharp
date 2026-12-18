# TypeHint 4.0 言語仕様書 (C# / Kotlin Edition)

## 1. C# と Kotlin のパラダイム融合による言語設計の進化

| 観点 | 旧仕様 (v2.5 / YAML風) | 新仕様 (v4.0 / C# & Kotlin ハイブリッド) | 取り入れた言語要素 |
| :--- | :--- | :--- | :--- |
| **全体構造** | インデント依存ブロック | 中括弧 `{}` によるブロック構造と式指向構文 | C# / Kotlin 共通 |
| **グリフ定義** | `glyph "H":` | `glyph("H") { ... }`（Type-safe Builder） | **Kotlin** (DSL Builders) |
| **トークン宣言** | `tokens:` ディレクティブ | `val VThick = 164.funits;`（不変宣言・単位拡張） | **Kotlin** (`val`, 拡張プロパティ) |
| **メタデータ** | `render:` ディレクティブ | `[Render(Mode = "1bit", Iup = true)]` | **C#** (Attributes / 属性構文) |
| **ルール記述** | `align l_stem.outer -> grid` | `lStem.Outer.AlignToGrid();`（流れるようなAPI） | **C#** (Fluent Extension Methods) |
| **解像度分岐** | `when ppem in [11..13]:` | `when (ppem) { in 11..13 => ... }` | **Kotlin** (`when`) + **C#** (パターンマッチング) |
| **安全解除** | `unsafe(flags):` | `unsafe(IgnoreDof, RawPoints) { ... }` | **C#** (`unsafe` キーワードとビットフラグ) |
| **チートバグ** | `stab:` インデント構文 | `stab { interval = 2.frames; displacement { ... } }` | **Kotlin** (ラムダを伴うレシーバ付きDSL) |

---

## 2. TypeHint 4.0 言語仕様書 (C# / Kotlin Edition)

### ① 安全モードコード例（フォント制作）
```csharp
// 1. デザイントークン定義 (Kotlin風 val + 単位リテラル)
tokens {
    val VThick = 164.funits;
    val HThin  = 156.funits;
    val Serif  = 30.funits;
}

// 2. 環境アトリビュート (C#風 Attributes)
[Render(Mode = "1bit", Smoothing = false, Iup = true)]

// 3. グリフ定義 (Kotlin風 Type-safe Builder DSL)
glyph("H") {
    // セマンティック・セレクタのバインド
    val lStem = VerticalPair.Leftmost;
    val rStem = VerticalPair.Rightmost;
    val cBar  = HorizontalBar.Middle;

    // C#風 フルエント拡張メソッド
    lStem.Outer.AlignToGrid();
    lStem.Width.ConstrainTo(Tokens.VThick);

    rStem.Outer.AlignToGrid();
    rStem.Width.ConstrainTo(Tokens.VThick);

    Baseline.AlignToGrid();
    CapHeight.AlignToGrid();

    cBar.Bottom.AlignToGrid();
    cBar.Height.ConstrainTo(Tokens.HThin);

    // C# 9+ / Kotlin 風 パターンマッチング式 (Delta多重化)
    when (ppem) {
        in 11..13 => cBar.Bottom.Shift(+0.125.px),
        <= 9      => cBar.Bottom.Shift(+0.250.px),
    }
}
```

### ② チートバグ・Stabモードコード例（低級破壊ハック）
```csharp
glyph("サンプル") {
    // C# 属性によるオリジナル輪郭保持の明示
    [PreserveNativeOutlines]

    // C# ネイティブの unsafe キーワードによるエスケープハッチ
    unsafe(IgnoreDof, RawPoints) {
        // RTC チートバグ注入 DSL (Kotlin風)
        stab {
            interval = 2.frames;
            select = RandomSinglePoint;
            stepping = Discrete;

            displacement {
                default = 150.funits;
                // C# 式辞書イニシャライザ風の例外マッピング
                exceptions = {
                    raw_pt("プ", 19) => 2500.funits,
                    raw_pt("サ", 11) => 2500.funits,
                };
            }

            // 低級インライン TrueType バイトコード直接埋め込み
            asm {
                SVTCA[1]
                PUSHB[ ] 12 34
                WCVTP[ ]
            }
        }
    }
}
```

---

## 3. C# と Kotlin の思想を取り入れた詳細仕様

### 3.1 属性（Attributes）とアノテーション
コンパイラ指示やラスタライザ設定は、C# の `[Attribute]` 形式で宣言します。
- `[Render(Mode = "1bit", Smoothing = false, Iup = true)]`
- `[PreserveNativeOutlines]`: 頂点座標のネイティブ変形を行わず、バイトコードや Stab のみを後付け注入。

### 3.2 不変参照 (`val`) と単位付きリテラル拡張
Kotlin の `val`（イミュータブル変数）および拡張プロパティの記法を採用しています。
- `164.funits`: フォントユニット（Font Design Units）単位を明示。
- `2.frames`: RTC チートバグの時間保持（Sample & Hold）フレーム数を明示。
- `+0.125.px`: サブピクセル（1/8 px 単位）シフトを型安全に表現。

### 3.3 フルエント・インターフェースと拡張メソッド
C# の LINQ や拡張メソッドのように、幾何エッジからドットチェーンでルールを呼び出します。
- `edge.Outer.AlignToGrid()`: 直交軸を自動判定し、代表点を `MDAP[1]`、同軸上の他点を `SHP[1]` に吸着。
- `edge.Width.ConstrainTo(token)`: CVT テーブルの該当エントリを参照し、`MIRP[11101]` を自動発行。

### 3.4 パターンマッチング (`when`)
Kotlin の `when` および C# の `switch` 式を融合した構文です。
- `in 11..13 => action`: レンジ構文（`..`）に合致する PPEM 解像度を TrueType のデルタ帯域（DELTAP1: 9〜24, DELTAP2: 25〜40, DELTAP3: 41〜56）へ自動マッピング。

### 3.5 C# ライクな `unsafe { ... }` 機構
C# でポインタ操作やピン留めを行うのと全く同じ感覚で、コンパイラの静的自由度検査（DoF Checker）を意図的に無効化し、メモリ領域（`WS` / `RS` / `WCVTP`）や不正参照点への `SHP` を自由奔放に記述できます。

---

## 4. Debian 環境での実装とテスト検証

`/tmp/typehint_v4` 上に新しいパーサー（`CSharpKotlinParser`）とコンパイラパイプラインを実装し、Debian 環境上でテストを実行しました。

```python
# 実行結果ログ
Tokens: {'VThick': 164.0, 'HThin': 156.0}
Render: RenderConfig(mode='1bit', smoothing=False, iup_enabled=True)
Glyphs: ['H', 'サンプル']
Glyph 'H' rules count: 9
  -> AlignRule(target=SelectorRef(name='lStem', sub_edge='outer'), dest='grid')
  -> WidthRule(target=SelectorRef(name='lStem'), token='VThick')
  -> WhenPPEMRule(cond=PPEMCondition(kind='in_range', min_val=11, max_val=13), action=ShiftAction(delta=0.125))

TTF successfully compiled from Modern TypeHint (C#/Kotlin) syntax!
H program assembly:
  /* Pass 1: X */
  SVTCA[1]
  PUSHB[ ] 0
  MDAP[1]
  PUSHB[ ] 11
  SHP[1]
  PUSHW[ ] 0 1
  MIRP[11101]
```

C# / Kotlin スタイルのコードから、意図した通りの TrueType バイトコード、CVT テーブル、およびチートバグ用 TTF が正常に生成されていることを確認しました。

---

## 5. 出力画像 (`./typehint_csharp_kotlin_overview.png`)

カレントディレクトリ直下に保存された **`typehint_csharp_kotlin_overview.png`** は以下の2画面で構成されています：
- **左画面（Modern Language Syntax）**: C# / Kotlin のハイブリッド文法で書かれた TypeHint 4.0 のソースコード（シンタックスハイライト表示）。
- **右画面（Compiled TTF Geometry & Bytecode Injection）**: そのコードをコンパイルして実フォント（IPAゴシック）に注入し、直交軸分解・CVT吸着・On-curveキー頂点のバインドが完了した TrueType ベクターアウトライン。

C# の型システムと低級制御、そして Kotlin の流麗な DSL 構文を導入したことで、TypeHint は**モダン言語の文脈において極めて美しく、実用性とハック性を極限まで高めた言語仕様**として完成しました。