# compiler135 系統A 実使用検証（beta2保守モード）

能動的FAIL掘りはせず（K08感度・敵対的オブジェクト探索なし）、
必須用途3つをcompiler130〜134とは別の実フォント・実例で端から
端まで通し、踏んだ摩擦のうち診断表示に直結するものを直した。
編集は `diag_catalog.py` と新規 `test_compiler135_realuse_a.py`
および本報告のみ（`truesharp.py`・`cli_config.py`・`modify/`・
`examples/`・`docs/` は触っていない。作業中に他系統が
`truesharp.py` 等を更新していた）。版番号は上げていない。
GA・凍結・完了宣言ではない。push・ZIP・統合報告更新は
していない。

compiler130〜134との差分: 130はDejaVu Sans/Serif・fib+Collatz、
131はLiberation Serif / Noto Sans・バブルソート・n/x/zero、
132はLiberation Sans Bold / FreeSans・Rule 110・m/u/k、
133はDejaVu Sans Mono / Liberation Sans Italic / FreeMono Bold・
ライフゲーム・a/t/s・M+w、134はLiberation Mono Bold Italic /
Liberation Serif Italic / Noto Serif Regular・Brainfuck・
b/d/p/q・S+2。本系統はDejaVu Serif Bold /
Liberation Sans Bold Italic / FreeSans Bold Oblique、
ラングトンのアリ、小文字e/g/r、Z＋7のModifyである。

## 必須用途3つの実測（単発の壁時計）

### 1. チューリング完全で遊ぶ: ラングトンのアリ

15×15盤面を1次元 `tape<int,256>` に平坦化し
（`grid[y * 15 + x]`）、60ステップ実行した。黒セル14、
アリ位置(8,7)・北向きで、Python側の独立シミュレーションと
一致。結果をグリフ `G`（DejaVu Serif Boldから
`--outline-font` で輪郭借用、1輪郭）のcomputeで
`ShiftX(cast<px>(blacks % 4))`（=2px）の変位に変えた。

- 成功、0.27秒、出力5,300バイト、SHA-256
  `71c5e3945fb2164fe80d6edc685ae690f4e5da704033406a6e7c21f5158cd921`
- 読み戻し: glyphOrder `[.notdef, G, space]`、G命令114バイト、
  fpgm 3,745バイト、prep 392バイト
- 途中の摩擦: compute内の `var black` がprepの同名変数と
  TH011で衝突したが、どのスコープ同士か名指しが無かった。
  2次元盤面の自然な書き方（`grid[y][x]` / `grid[y, x]` /
  2次元tape宣言 / enum方向 / struct状態）は全て無言か
  誤誘導だった（下記）。

### 2. ヒンティングを楽にする: 小文字e/g/r

Liberation Sans Bold Italic輪郭で `e`（トークン
`stem=300.funits` を `Width.ConstrainTo`、カウンター輪郭の
Extremes、ppem帯9..12/13..20のShiftX）、`g`（各2輪郭
Extremes）、`r`（1輪郭Extremes）を1ソースに書いた。

- 成功、0.29秒、出力1,500バイト、SHA-256
  `92c90b441c2c53cee83ea524239a90df6cc8ef248f6e3452679ff9517bc92ad5`
- 読み戻し: cvt `[300]`、e命令141バイト、g 18バイト、
  r 10バイト
- 途中の摩擦: 最初は `e` のカウンター輪郭にY軸だけ付け
  TH002で停止したが、具体策が輪郭ごとの両軸を既に説明して
  いたためそのまま直せた（修正不要の好例）。一方
  `LeftStem` / `Bowl` / `Counter` セレクタ推測と
  `SnapToGrid()` は誤誘導だった（下記）。

### 3. 既存フォントを改造する: FreeSans Bold Oblique Z+7

FreeSans Bold Oblique（UPEM 1000、3,613グリフ）の `Z`
（VerticalPair＋Baseline＋CapHeight）と `7`（post名 `seven`、
両軸Extremes）へkeep-appendで追加した。

- 成功、3.4秒、出力575,844バイト、SHA-256
  `073bf5566be322c5f91299653a1e4f6864e566211e997dd5b5dcee23882595a3`
- 読み戻し: Z命令44→129バイト、seven 32→87バイト、
  グリフ数3,613不変、fpgm 613バイト不変

## 踏んだ摩擦と修正（全て diag_catalog.py）

意味論のバグは踏まなかった。修正は全て診断表示で、
生成意味論・診断コード・終了コードは不変。

1. **誤誘導の是正（最重要）**:
   - `grid[y, x]` と `x, y = y, x;` が「末尾カンマ」と
     診断されていた。末尾カンマ判定を閉じ括弧・セミコロン
     直前のカンマに限定し、多次元インデックス／分割代入
     には平坦化・個別代入の具体策を追加（本物の末尾カンマ
     `f(1,)` は従来どおり）。
   - `Extremes.Left.SnapToGrid()` が有効な `Left` を責めて
     「もしかして `Leftmost`」と言っていた。真因は
     `_SELECTOR_MEMBERS` に Left/Right/Inner/Outer が
     無かったこと。4語を追加し、Snap/Align/Round系
     メソッド推測には `AlignToGrid()` を明記。
   - `Counter` が「もしかして `Contour`」と綴り推測されて
     いた。部位名セレクタ推測（LeftStem/RightStem/Stem/
     Bowl/Counter/Aperture/Shoulder/Diagonal/Serif）には
     VerticalPair / Contour[i].Extremes への具体策。
   - `grid[y][x]` はtape宣言位置（1:1）の無言TH004だった。
     ソース内の `][`（有効構文に存在しない）から平坦化を
     具体策として出す。
2. **TH011の名指し**: compute内・for初期化・内側ブロックの
   宣言もprepグローバルと同名不可であること、衝突した
   変数名と改名例を明記。
3. **他言語の癖・第4弾（TH001）**: `enum`/`struct`/`class`
   等、`repeat`、`static`、prep内 `const`（valへ）、
   タプル戻り値、2次元tape宣言、for-in範囲
   （`for step in 0..60`）、`when (ppem < 13)` 条件形、
   `in 9...12` ドット3つ、`glyph("\u005A")` エスケープに
   それぞれ正しい形の具体策を追加。
4. **TH059/TH024/TH103/TH020/TH051**: tapeの
   `.size`/`.count` 等に `.length`、int反転の `!x` に
   `1 - x` / `x ^= 1;`、`tape<tape<...>>` に平坦化、
   returnしない制御パスに関数名、`uint`/`char`/`string`
   等の型に「intだけ／コードで持つ」を明記（uintの
   did-you-mean int単独表示を置換）。
5. **トークン演算（TH104/TH010）**:
   `ConstrainTo(Tokens.stem / 2)` には派生トークン
   （`val half = Tokens.stem / 2;`）の形を、tokens内の
   裸参照 `val half = stem / 2;` には `Tokens.stem` を明記。
6. **kerning未宣言グリフ（TH033/TH042）**:
   `pair("Z", "7")` を宣言なしで書くと無言だった。宣言済み
   グリフ（Modifyでは入力フォント内）でなければならない
   ことと、欠けている名前を明記。

## 正常入力の生成バイト不変（修正前後SHA-256比較）

| ケース | バイト数 | SHA-256（前後同一） |
|---|---:|---|
| examples/hello.tsharp | 968 | `9d2643200f39f2b7…` |
| examples/compute.trs | 1,172 | `44429d537b01aa67…` |
| examples/turing-sieve.trs | 9,180 | `b066db33e566e705…` |
| 本系統 ant（DejaVu Serif Bold G） | 5,300 | `71c5e3945fb2164f…` |
| 本系統 e/g/r（Liberation Sans Bold Italic） | 1,500 | `92c90b441c2c53ce…` |
| 本系統 Modify FreeSans Bold Oblique Z+7 | 575,844 | `073bf5566be322c5…` |

6件全て修正前後でSHA-256一致（本系統3件は修正前に生成した
出力との比較、他3件は既知ハッシュとの比較。新規テスト内で
再生成して照合している。他系統の `truesharp.py` 更新後にも
hello/antで再照合し一致を確認）。

## テスト

- 新規 `test_compiler135_realuse_a.py`: **45/45 PASS**
  （必須用途3つの端から端まで＋上記診断修正＋正常入力
  ハッシュ。壁時計約13秒）
- 既存 `test_cli.py`: 60/60 PASS
- 既存 `test_compiler134_realuse_a.py`: 42/42 PASS
- 既存 `test_compiler133_realuse_a.py`: 45/45 PASS
  （134報告で不在だった `/usr/share/fonts/truetype/freefont/`
  は現環境に戻っており、FreeSans系チェックもPASS）
- 統合回帰全体は統合担当の範囲（本系統では未実行）。

## 残課題・報告のみ（編集範囲外）

- 2次元tape・enum・struct・タプル等の言語拡張自体は仕様
  判断のため未実施。本系統では「無いことと代替」を診断で
  示すまで。
- `grid[y][x]` の診断位置自体（tape宣言の1:1）は意味論側の
  問題で未修正。具体策で原因は名指しできるようになった。
- 部位名セレクタ（Bowl/Counter等）の追加も仕様判断のため
  未実施。
- 残FAIL・既知制限はLIMITATIONS.mdのとおり不変。
  型検査網羅性未証明、K08義務矛盾不在未証明、Lean未完等を
  本系統の実使用で解消したとは主張しない。
