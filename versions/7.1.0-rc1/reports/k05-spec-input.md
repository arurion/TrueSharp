# K05 仕様判断入力（7.1.0-rc1、読み取り調査）

日付: 2026-12-18
対象: `spec/truesharp-spec-7.1.0-rc1-draft.md` と `kit/patched/fullpath.py`
（幾何判定は同ファイルが import する `kit/patched/stage4_cases.py` の
`Checker` を含む）。
コード・仕様は編集していない。rc64 凍結版には触れていない。
GA・完了の宣言はしない。推測は「推測」と明記する。

実測は `compile_source(src)` の `codes`（報告される診断）と、必要な箇所で
`all_diagnostics` のコード列を記録した。グリフ `"A"` の輪郭はキット既定の
矩形輪郭（`contours` 未指定）である。共通の前置きとして次を使う。

```truesharp
tokens { val W = 800.funits; }
V = VerticalPair.Leftmost.AlignToGrid();   // X 軸拘束
H = HorizontalBar.Middle.AlignToGrid();    // Y 軸拘束
```

## 結論の要約

| 件 | 推奨判定 | 実装修正 | 仕様修正 |
|---|---|---|---|
| 1. EdgeRef 両軸 Shift | 両軸認可が正。軸外 Shift は合法で、DoF は**指定軸のみ**に算入。残る軸が未拘束なら TH002 が正しく、TH014 ではない | 不要（回帰テスト追加のみ） | 明確化 1〜2 文（任意だが推奨） |
| 2. `.Touch` | 現行文面では認可集合を**確定できない**（欠落）。存在を前提とする記述が 3 箇所あり、正式化が推奨（推測） | 正式化なら概ね現状維持＋細部整合。廃止なら全面除去 | 正式化なら複数節への追記が必須 |
| 3. ConstExpr 呼出引数の内部エラー | TH044 化は §3.4.3 の優先順位**違反**。内部エラーが先 | 必要（`_const_eval` の呼出引数処理と診断順序） | 不要（文面は既に明確） |

---

## 1. EdgeRef.ShiftX / ShiftY 両軸認可と TH002

### 仕様の根拠

- §3.2.1: `EdgeRef` は生成元トポロジーに基づき水平エッジ（Y 軸拘束・変位）
  または垂直エッジ（X 軸拘束・変位）の**方向属性（固有軸）**を保持する。
- §3.6 認可表（「以下の表に限定される (MUST)」）:
  - `EdgeRef` `.Shift(px)` は固有軸へ変位。
  - `EdgeRef` `.ShiftX(px)` / `.ShiftY(px)` は「指定軸方向（X または Y）」へ
    全構成頂点を変位。固有軸との一致条件は書かれていない。
  - 不適合呼び出しの例は `VerticalPair.Leftmost.Height` 等の軸不整合
    **メンバーアクセス**であり、軸外 Shift は挙がっていない。不適合は TH014。
  - `PointRef` も `.ShiftX` / `.ShiftY` 両方を認可し、固有軸（Top→Y 等）に
    よる制限はない。軸明示メソッドは固有軸に縛られないという読みと整合する。
- §3.6.1 第2項: 軸省略 `.Shift` のみ固有軸へ決定論的にマッピングされ、
  `Shift`/`ShiftX`/`ShiftY` はいずれも全構成頂点へ適用される。軸外の禁止なし。
- §3.6.1 由来メタデータ保持: 固有軸は別名・アップキャストを経ても保持され、
  軸推論・Phase 割当・診断優先順位は別名経由で変わらない。これは `.Shift`
  推論と Align の軸を守る規定であり、明示軸の禁止ではない。
- §3.6.1 InterpolateBetween 拘束述語表: 無条件 `Shift`/`ShiftX`/`ShiftY` は
  「変位軸と対象頂点が一致する場合」に拘束として数える。変位軸＝指定軸
  （`.Shift` は推論軸）であり、固有軸ではない。
- §5.3 DoF 拘束算定規則: Phase 2 静的制約は固有軸で列挙される
  （`EdgeRef.AlignToGrid()` 水平→Y、垂直→X）のに対し、無条件動的変位は
  「`.Shift` / `.ShiftX` / `.ShiftY` による**該当軸**への変位」と書かれ、
  条件付き・`when` 変位は算入しない。各輪郭・各軸に拘束点がなければ
  TH002（`unsafe(IgnoreDof)` グリフ等は免除）。
- §5.3 Phase 3: `EdgeRef` の `Shift`/`ShiftX`/`ShiftY` 生成は作用軸に応じた
  `SVTCA` 設定を伴う。§5.4 第1項: `when` 内でも `EdgeRef` の `.Shift` は
  推論、`ShiftX`/`ShiftY` は明示軸。軸外の禁止なし。

### 実装の現状

- `fullpath.py` `_geo_method_ok`: `EdgeRef` は `AlignToGrid`、`Touch`、
  `Shift`、`ShiftX`、`ShiftY` を認可（固有軸による絞り込みなし）。
- `stage4_cases.py` `Checker.geo_stmt`: Shift 系の作用軸は
  `{'ShiftX': 'X', 'ShiftY': 'Y'}.get(op, obj['axis'])`、すなわち明示軸が
  優先し、`.Shift` のみ固有軸。無条件ならその軸で `constrain` する。
- Phase 生成（`fullpath.py`）も `_shift_code` / 静的走査とも明示軸優先で、
  `anchored` への算入も指定軸のみ。

### 実測（最小ソースと codes）

| ソース（グリフ `"A"` 本体） | codes | 読み |
|---|---|---|
| `VerticalPair.Leftmost.Outer.ShiftY(1.px); H` | `['TH002']` | 垂直エッジ（固有 X）の軸外 ShiftY は Y のみ拘束。H も Y。X 未拘束で TH002 |
| `VerticalPair.Leftmost.Outer.ShiftX(1.px); H` | `[]` | 固有軸 ShiftX＋H で両軸充足 |
| `VerticalPair.Leftmost.Outer.ShiftX(1.px); VerticalPair.Leftmost.Outer.ShiftY(1.px);` | `[]` | 同一エッジの両軸 Shift だけで DoF 充足。両軸認可が実働している |
| `HorizontalBar.Middle.Outer.ShiftX(1.px); V` | `['TH002']` | 水平エッジの軸外 ShiftX は X のみ。V も X。Y 未拘束 |
| `HorizontalBar.Middle.Outer.ShiftX(1.px); HorizontalBar.Middle.Outer.ShiftY(1.px);` | `[]` | 同上、両軸で充足 |
| `Baseline.ShiftX(1.px); V` | `['TH002']` | Baseline（水平）の軸外も同じ |
| `VerticalPair.Leftmost.Outer.Shift(1.px); H` | `[]` | 軸省略は固有 X へ推論 |
| `V H VerticalPair.Leftmost.Outer.ShiftY(1.px);` | `[]` | 両軸拘束済みなら軸外 Shift は通常の変位として生成される |
| `val e = VerticalPair.Leftmost.Outer; e.ShiftY(1.px); H` | `['TH002']` | 別名経由でも同じ（メタデータ保持と整合） |
| `val e: EdgeRef = VerticalPair.Leftmost.Outer; e.ShiftY(1.px); H` | `['TH002']` | アップキャスト経由でも同じ |
| `V H when (ppem) { in 9..56 => VerticalPair.Leftmost.Outer.ShiftY(1.px); }` | `[]` | `when` 内の軸外 ShiftY も認可（DoF には算入されないが両軸拘束済み） |
| `Contour[0].Extremes.Top.ShiftX(1.px); H` | `[]` | PointRef の軸外（Top の固有 Y に対する ShiftX）も指定軸で算入 |

### 推奨判定と修正範囲

- **両軸認可が正**であり、現行実装は仕様どおりである。「TH002 拒否」は
  メソッド不適合（TH014）ではなく、指定軸のみを拘束した結果として残る軸の
  DoF 不足である。軸外 Shift を固有軸の拘束として数えたり、TH014 で
  拒否したりする変更は、§3.6 表・§3.6.1 述語表・§5.3 算定規則のいずれとも
  矛盾する。
- 実装修正は不要。上の対照ケース（軸外のみ→TH002、両軸→`[]`、別名・
  アップキャスト・`when`）を回帰テストへ追加するのが修正範囲の上限である。
- 仕様側は任意の明確化として、§3.6 表の `EdgeRef` 行か §5.3 DoF 規則に
  「`ShiftX`/`ShiftY` は固有軸と異なっても認可され、DoF・補間拘束・
  TH062 の軸は指定軸のみとする。固有軸が別途未拘束なら TH002」を
  1 文足すと、今回のような判断待ちの再発を防げる（推測ではなく提案）。

---

## 2. `.Touch` の認可表不在

### 仕様の根拠（不在と前提の混在）

`.Touch()` というメソッド呼び出し形は仕様全体に一度も現れない。
`Touch` の語は次の 3 箇所で、存在を前提とする形でだけ現れる。

1. §3.6.1 拘束競合の分離: 「同一頂点・同一軸の `Touch` が `AlignToGrid`、
   または同一ペアの `Width`／`Height.ConstrainTo` の外側 `MDAP` に
   包含される場合は別に発行しない」。
2. §3.6.1 InterpolateBetween 拘束述語表: 「代表点への Touch（`MDAP[0]`）」
   は拘束として数え、非代表点は `SHP` 追従がある場合のみ数える。
3. §5.3 空白グリフの副作用禁止: 輪郭数 0 グリフで `raw_pt` へ幾何操作
   （`AlignToGrid`、`Touch`、`InterpolateBetween`、`Shift`、`ShiftX`、
   `ShiftY`）を適用すると TH069。

一方、メソッド集合を列挙する箇所はすべて Touch を含まない。

- §2.5.2 幾何操作メソッド: `AlignToGrid`, `ConstrainTo`,
  `InterpolateBetween`, `Shift`, `ShiftX`, `ShiftY`（保護識別子の一覧でもある）。
- §3.1 `void` を生じる幾何操作メソッド: 同じ 6 件。
- §3.2.1 `StemPair` 共通認可: `.Outer`, `.Inner`, `.AlignToGrid()` のみ。
- §3.6 認可表: Touch の行なし。表は「以下の表に限定される (MUST)」で、
  不適合・未知メンバーは TH014。
- §4.3 静的幾何拘束操作メソッド: `AlignToGrid`, `ConstrainTo`,
  `InterpolateBetween` のみ（配置違反は TH056）。
- §5.1 式文として記述可能な幾何ルール呼び出し: 上記 6 件のみ。
- §5.3 DoF 算定の Phase 2 列挙と Phase 2 生成規定: Touch への言及なし。
- §5.4 `when` 内の非変位操作は TH014（例示は `.AlignToGrid()`,
  `.ConstrainTo()` 等）。
- §6.1〜6.3: Touch の定義なし。文法（§4.5.2）は汎用 `MemberAccess` のため
  構文上は受理され、意味解析で判定される形である。

したがって、受信型（どの型・セレクタで認可されるか）、引数、作用軸、
Phase、生成命令列（代表点のみか構成頂点追従か）、DoF 算入、競合規則は
**仕様文面からは確定できない**。3 箇所の前提記述は「何らかの Touch 操作が
ある」ことと、包含・拘束述語・TH069 の扱いの一部を示すだけで、認可集合を
一意に決めるには不足する。§3.6 の限定文を厳密に読めば Touch は未知メンバー
として TH014 が正、という読みも文面上は成立する。

### 実装の現状

実装は Touch を正式メソッドとして全面的に組み込んでいる。

- `fullpath.py`: `GEO_METHODS` に `Touch` を含む。`_geo_method_ok` は
  `StemPair` / `VerticalStemPair` / `HorizontalStemPair` / `EdgeRef` /
  `PointRef` に Touch を認可し、`Selector` / `TokenRef` / `Width`・`Height`
  中間式には認可しない（TH014）。0 引数メソッドとして引数があれば TH016
  （内部式は型検査する）。`compute`/制御構文内は TH056、`when` 内は TH014、
  `prep` 内は TH022、複合グリフ内は TH032。ただし `PROTECTED` には
  `Touch` がなく、ユーザー変数名としては使える（§2.5.2 とは整合するが、
  正式化するなら要判断）。
- Phase 生成: Phase 2 で `MDAP[0]` を発行する。ペアは両エッジの代表点＋
  非代表点 `SHP[1]` 追従、エッジは代表点＋追従、点は代表点のみ。
  作用軸は固有軸のみ（`raw_pt` 由来の点は X・Y 両軸）。AlignToGrid や
  ConstrainTo 外側 MDAP に包含される場合は別発行しない。反復は冪等。
- `stage4_cases.py` `Checker`: Touch を AlignToGrid と同じ `constrain`
  経路で処理し、DoF・補間拘束・TH068 判定に算入する。ただしペア Touch の
  内側エッジは生成では `MDAP[0]` なのに、Checker では opkey `MDRP` として
  記録されるため、ペア Touch＋`Width.ConstrainTo` は TH068 になる
  （下表）。生成と判定の不整合として要確認である。
- Phase 生成の `anchored` 算入は、`raw_pt` Touch（両軸発行）でも
  X 軸のみに記録される（AlignToGrid は両軸記録）。補間基準点の再検査は
  Checker の計画がある場合は省略されるため、現行の codes には現れていない
  潜在的不整合である（コード読解による指摘であり、実測の失敗ではない）。
- 既存テストも Touch を合法として使う（`test_fullpath2.py` の生成確認、
  `test_ref6_a06_c10_c11.py` の包含・冪等・基準点拘束、
  `test_fail7_f05.py` の TH069）。

### 実測（最小ソースと codes）

| ソース（グリフ `"A"` 本体、特記なき限り） | codes |
|---|---|
| `VerticalPair.Leftmost.Touch(); H` | `[]` |
| `HorizontalBar.Middle.Touch(); V` | `[]` |
| `val s: StemPair = VerticalPair.Leftmost; s.Touch(); H` | `[]`（抽象 StemPair でも認可） |
| `VerticalPair.Leftmost.Outer.Touch(); H` | `[]` |
| `HorizontalBar.Middle.Outer.Touch(); V` | `[]` |
| `Baseline.Touch(); V` | `[]` |
| `Contour[0].Extremes.Top.Touch(); V` | `[]`（Y 軸） |
| `Contour[0].Extremes.Left.Touch(); H` | `[]`（X 軸） |
| `unsafe(RawPoints) { raw_pt(0).Touch(); }` | `[]`（両軸で DoF 充足） |
| `VerticalPair.Leftmost.Outer.Touch(); HorizontalBar.Middle.Outer.Touch();` | `[]`（Touch のみで両軸 DoF 充足） |
| `val s: Selector = VerticalPair.Leftmost.Outer; s.Touch(); V H` | `['TH014']` |
| `val t: TokenRef = Tokens.W; t.Touch(); V H` | `['TH014']` |
| `VerticalPair.Leftmost.Width.Touch(); V H` | `['TH014']` |
| `VerticalPair.Leftmost.Outer.Touch(1); H` | `['TH016']` |
| `val x = VerticalPair.Leftmost.Outer.Touch(); H` | `['TH104']`（void 値使用） |
| `V H when (ppem) { in 9..56 => VerticalPair.Leftmost.Outer.Touch(); }` | `['TH014']` |
| `compute { VerticalPair.Leftmost.Outer.Touch(); } V H` | `['TH056']` |
| `prep { VerticalPair.Leftmost.Outer.Touch(); }` | `['TH022']` |
| `VerticalPair.Leftmost.Outer.Touch(); VerticalPair.Leftmost.Outer.AlignToGrid(); H` | `[]`（包含・冪等） |
| `VerticalPair.Leftmost.Touch(); V H` | `[]`（ペア Touch＋ペア Align は包含） |
| `VerticalPair.Leftmost.Outer.Touch(); VerticalPair.Leftmost.Width.ConstrainTo(Tokens.W); H` | `[]`（外側 Touch は ConstrainTo に包含） |
| `VerticalPair.Leftmost.Touch(); VerticalPair.Leftmost.Width.ConstrainTo(Tokens.W); H` | `['TH068']`（ペア Touch の内側が競合扱い。要判断） |
| 輪郭数 0（`contours={'A': []}`）で `unsafe(RawPoints) { raw_pt(0).Touch(); }` | `['TH069']`（§5.3 の列挙どおり） |
| `prep { var Touch: int = 1; }` | `[]`（保護識別子ではない） |

### 推奨判定と修正範囲

- 判定: **現行仕様では確定不能であり、仕様欠落として扱うべきである。**
  実装現状は「正式メソッド」として一貫して振る舞うが、それは仕様文面の
  裏付けを欠く。
- 推奨は**正式化**である（推測: §3.6.1・§5.3 の 3 箇所が Touch の存在を
  前提に規則を書いており、実装・テストもそれに沿う。機能面でも、丸めなし
  `MDAP[0]` のみの拘束は現行仕様では ConstrainTo の外側自動発行か
  `[PreserveNativeOutlines]`（グリフ全体）でしか得られず、エッジ単位の
  非丸め Touch を表現する手段がない。補間基準点の拘束や Y 軸事前 Touch の
  必要性は仕様自身が述語表・注記で認めている）。
- 正式化する場合の仕様修正範囲（実装現状を叩き台とする場合）:
  §2.5.2 幾何操作メソッドと保護識別子、§3.1 void メソッド列挙、
  §3.2.1 StemPair 共通認可、§3.6 認可表（StemPair／Vertical・Horizontal／
  EdgeRef／PointRef の行、0 引数、固有軸・`raw_pt` 両軸、代表点＋追従の
  生成形）、§4.3 静的操作列挙、§5.1 式文列挙、§5.3 DoF 算定と Phase 2
  生成、§5.4 when 非変位の例示。あわせて次を明記する必要がある。
  - ペア Touch の内側エッジの扱い（両エッジ `MDAP[0]` か、外側のみか）と、
    ペア Touch＋`Width`/`Height.ConstrainTo` が包含か TH068 か。
  - `Touch` を保護識別子にするか（する場合は `var Touch` が TH011 になる
    破壊的変更である点）。
  - AlignToGrid／ConstrainTo との包含・冪等・TH068 境界（§3.6.1 の既存
    記述を認可表と接続する）。
- 正式化する場合の実装修正範囲は小さい: Checker のペア Touch 内側 opkey と
  生成形の整合、Phase 生成 `anchored` の両軸記録、保護識別子化するなら
  `PROTECTED` への追加、回帰テスト追加。
- 廃止する場合の修正範囲は逆に大きい: 仕様の前提記述 3 箇所の書き換え
  （内部 `MDAP[0]` の概念として再定義）、実装の `GEO_METHODS`・
  `_geo_method_ok`・Phase 生成・Checker・文脈判定からの全面除去、
  既存テストの書き換え。その場合 `.Touch()` は TH014（文脈により
  TH022／TH032／TH056 との優先順位も再定義が必要）になる。

---

## 3. ConstExpr 呼出引数内部エラーの TH044 化

### 仕様の根拠

- §3.4.3: ユーザー定義関数呼出 `fn(...)` は動的式であり、定数要求文脈では
  TH044（`compose @(x, y)` は TH041）。ただし優先順位は明記されている。
  要旨: コンテキスト／権限禁止（TH022／TH032／TH056／TH014／TH007）を
  最優先とし、次に式自体の内部エラー（未定義識別子、未知型、演算子型
  不整合、定数畳み込みエラー TH049／TH106／TH061 等）をソース順に判定し、
  それらがない場合に限り **TH044（compose は TH041）＞ TH104（期待型）＞
  値域（TH031／TH052／TH063／TH108）**。
- §3.4.3「ConstExpr文脈×値域診断完全対応表」の前文も、各行で文脈・権限
  禁止と式内部エラーが先行すると繰り返す。E14 段落では、動的式を含む
  演算子型不整合も、型が宣言から確定する範囲（関数戻り型を含む）では
  内部エラーとして TH044／TH041 に優先すると明記される。
- §7.1: 診断はフェーズ順（字句→構文→名前解決→型検査→幾何抽出→資源→
  プロファイル）、次にソース順。同一構文の局所優先順位はフェーズ順・
  ソース順より優先する。名前解決フェーズには TH005／TH010／TH051／TH057
  等が属する。
- 呼出引数の型不整合は TH104（§7.1.2 登録表: 「代入・引数渡し・演算子・
  キャスト…における型不一致」）、引数個数は TH016（§7.1.1 登録表）。
  `raw_pt` については §6.3 が **TH016 ＞ TH044 ＞ TH104** を明記する。
- 例外: §5.5.3 TH019（再帰）の優先順位では、同一呼出構文内では文脈禁止と
  定数要求違反（TH044／TH041）が TH019 に優先し、TH019 は引数個数・引数型
  （TH016／TH104）に優先する。すなわち再帰は「内部エラー先行」の例外である。

### 実装の現状

- `fullpath.py` `_const_eval` の `primary()` は、識別子＋`(` を見ると
  `consume_balanced('(', ')')` で**引数列を丸ごと読み飛ばし**、戻り型と
  `is_const=False` だけを返す。引数内部の式は評価も型検査もされない。
  同じ読み飛ばしは `tape` 添字（`t[...]`）とメンバー連鎖の呼出にもある。
- そのため `_constexpr_check` / `_when_disp` は内部エラーを知らないまま
  TH044／TH041 を出す。文脈によっては別段階（`_infer` 等）が内部エラーを
  記録している場合があるが、診断順序はフェーズ→位置順であり、TH044 は
  文脈先頭位置（例: `Contour` トークン、`when` アーム先頭）で記録される
  ため内部エラーより前に来て勝つ。`tokens`／`tape` 長さ／`metrics`／
  `kerning` では内部エラー自体が記録されず消える。
- 対照的に、呼出の外にある内部エラーは正しく先行する（下表）。また設計空間
  文脈の事前走査により、未定義名 TH010・未定義関数 TH057 は呼出引数内でも
  先行する場合がある（文脈依存）。

### 実測（最小ソースと codes）

前提: `fpgm { fn f(p: int) -> int { return p; } }`（`when` の行のみ
戻り型 `px`）。期待される内部エラーは括弧内に示す。

| 文脈 | 式 | codes | all_diagnostics |
|---|---|---|---|
| `tokens { const C = 式; }` | `f(1)`（内部エラーなし） | `['TH044']` | 同左。正しい |
| 同 | `f(1.px)`（引数型 TH104） | `['TH044']` | 同左。内部エラー消失 |
| 同 | `f(1/0)`（TH106） | `['TH044']` | 同左 |
| 同 | `f(1.px + 1)`（TH104） | `['TH044']` | 同左 |
| 同 | `f(cast<Unknown>(1))`（TH051） | `['TH044']` | 同左 |
| 同 | `f(2147483647 + 1)`（TH049） | `['TH044']` | 同左 |
| 同 | `f(1 << 32)`（TH061） | `['TH044']` | 同左 |
| 同 | `f(!1)`（TH024）／`f(1 < true)`（TH023）／`f(Tokens.Nope)`（TH005） | いずれも `['TH044']` | 同左 |
| 同 | `f()`／`f(1, 2)`（TH016） | `['TH044']` | 同左 |
| 同 | `f(unknown)`（TH010） | `['TH010']` | 正しい（事前走査） |
| 同 | `h(1/0)`（未定義関数 TH057） | `['TH057']` | 正しい（名前解決先行） |
| `tape<int, 式> t;` | `f(1/0)`／`f(1.px)`／`f(unknown)`／`h(1/0)` | いずれも `['TH044']` | 同左。`tokens` では先行した TH010／TH057 まで消える |
| `Contour[式].Extremes.Top.AlignToGrid(); V` | `f(1/0)` | `['TH044']` | `['TH044', 'TH106', 'TH002']`。内部エラーは記録されるが順序で負ける |
| 同 | `f()` | `['TH044']` | `['TH044', 'TH016', 'TH002']` |
| 同 | `f(cast<Unknown>(1))` | `['TH051']` | `['TH044', 'TH051', 'TH002']`。名前解決フェーズが勝つ |
| `when` 変位 `ShiftX(式)` | `f(1/0)` | `['TH044']` | `['TH106', 'TH044']`。記録はあるが TH044 が勝つ |
| 同 | `f(1.px)`（引数型 TH104） | `['TH044']` | 同左。内部エラー消失 |
| `compose("B" @(式, 0))` | `f(1/0)` | `['TH041']` | `['TH041', 'TH106']`。TH041 版の同じ違反 |
| `metrics("A") { advance = f(1/0); }` | — | `['TH044']` | 同左 |
| `kerning { pair("A", "A") => f(1/0); }` | — | `['TH044']` | 同左 |
| `stab { interval = f(1/0); }` | — | `['TH044']` | `['TH106', 'TH044']` |

対照（呼出の外・動的式の隣では内部エラーが正しく先行する）:

| 文脈 | 式 | codes |
|---|---|---|
| `tokens { const C = 式; }` | `1/0`／`1.px + 1`／`cast<Unknown>(1)`／`2147483647 + 1`／`1 << 32` | `TH106`／`TH104`／`TH051`／`TH049`／`TH061` |
| 同 | `ppem + (1/0)`／`f(1) + (1/0)` | `['TH106']` |
| 同 | `f(1/0) + (1.px + 1)` | `['TH104']`（後続の内部エラーは出るが、先行する引数内 TH106 は消え、ソース順も崩れる） |
| 同 | `t[1/0]`（`tape<int, 4> t;` 前提） | `['TH044']`（添字内部も同じ読み飛ばし） |

TH019 の例外の実測: `fpgm { fn f(p: int) -> int { return f(p); } }
tokens { const C = f(1); }` は `['TH019']`（all は `['TH044', 'TH019']`。
循環辺が関数本体内で先に現れるため）。順序を逆にすると `['TH044']`。
§5.5.3 の「同一呼出構文内では TH044 が TH019 に優先」とは矛盾しないが、
内部エラー一般と同列に扱ってはならない。

### 推奨判定と修正範囲

- 判定: **§3.4.3 の優先順位違反である。** 呼出引数内部の型・定数・名前
  エラーが TH044／TH041 に潰れる（文脈により消失、または順序で敗北）。
  仕様文面は既に明確であり、仕様修正は不要である。
- あるべき順序（同一 ConstExpr 構文内）:
  1. 文脈・権限禁止（TH022／TH032／TH056／TH014／TH007）。
  2. 名前解決系の内部エラー（TH010／TH057／TH005／TH051。§7.1 のフェーズ
     順による。§3.4.3 の「内部エラーをソース順に」との関係は、名前解決
     フェーズが型検査フェーズに先行する形で読むのが現行実装の対照挙動とも
     整合する）。
  3. 型・畳み込み系の内部エラー（引数型 TH104、個数 TH016、演算子
     TH104／TH023／TH038／TH024、キャスト TH104、畳み込み
     TH049／TH106／TH061、メンバー TH059 等）をソース順に。
     ただし TH019 は §5.5.3 の例外規定に従い、同一呼出構文内では
     TH044／TH041 の後、TH016／TH104 の前に置く。
  4. 定数性違反 TH044（`compose` は TH041）。
  5. 期待型不一致 TH104。
  6. 値域・境界（TH031／TH052／TH063／TH108 等、対応表の行に従う）。
- 実装修正範囲:
  - `_const_eval` の呼出処理で引数列を読み飛ばさず、各引数を再帰評価して
    内部エラー（型・畳み込み・未知型・未定義トークン等）を伝播させる。
    あわせて `fn_param_types` による引数型 TH104 と個数 TH016、void 引数の
    TH104 を判定する（一般文脈の `_infer` が既に行っている判定と揃える）。
    戻り型と非定数性は現行どおり返す。
  - 同じ読み飛ばしがある `tape` 添字内部・メンバー連鎖呼出引数も、同じ
    内部エラー先行の対象として揃えるか、少なくとも差異を明記する。
  - `_constexpr_check` / `_when_disp` が内部エラーを文脈先頭位置ではなく
    内部の位置で記録し、別段階が記録した内部エラー（`Contour`／`when`／
    `compose`／`stab` で all_diagnostics に残っているもの）に対して
    TH044／TH041 が位置順で勝たないよう、局所優先順位として処理する
    （重複記録の整理を含む）。
  - 回帰テスト: 上表の文脈×内部エラー種別、内部エラーなしの `f(1)` が
    TH044 のままであること、TH019 例外、ソース順（`f(1/0) + (1.px + 1)`
    は TH106 が先）を確認する。

---

## 未確定事項・推測の明記

- 件2の「正式化が推奨」は推測に基づく提案であり、仕様文面からの確定では
  ない。廃止を選ぶ場合の修正範囲も併記した。
- 件2のペア Touch 内側の扱い、保護識別子化の可否は、正式化する場合でも
  別途判断が必要な未確定事項である。
- 件3の順序2（名前解決系）と順序3（型・畳み込み系）の前後関係は、§7.1
  フェーズ順と §3.4.3「ソース順」の読み合わせによる推奨であり、仕様が
  この二層を明示しているわけではない。
- 本報告は 3 件の判断入力であり、K05 の完了を主張するものではない。
