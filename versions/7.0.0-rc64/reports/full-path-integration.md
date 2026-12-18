# TrueSharp rc64 フル経路統合（最小コンパイラ）

- 日付: 2026-12-17
- 成果物: `kit/patched/fullpath.py`、`kit/patched/test_fullpath.py`
- 付随修正: `kit/patched/stage4_cases.py` の `when` アーム解析
  （従来は非複合グリフの `when (ppem) { in A..B => ... }` が
  未知チェーンとして `TH004` になっていた。MatchRange を読み飛ばし、
  条件付き変位は静的拘束・DoF アンカーに数えないよう修正）
- 原本3ファイル SHA-256 不変（記録値と一致）。外部出力なし。
- GA・凍結宣言なし。acceptance 見出しは盛らない（下記注記参照）。

## 単一パイプライン

`compile_source(src, contours=None) -> Result` が唯一の入口。
`Result` は `ok` / 順序付け済み `diagnostics` / 収集段階の
`all_diagnostics` / グリフ別 `bytecode` / `phase_trace` /
`resource` / `stages_run` を持つ。

1. **字句**: `refparser.lex` を全ファイル先行実行。字句エラーが
   あれば後段へ進まない（後方の字句エラーが前方の構文エラーに優先）。
2. **構文**: トップレベル `fpgm`/`prep`/`compute`/`glyph`/`tape`/
   `var`/`val` の構造と波括弧対応。不正は `TH001`、関数重複は
   `TH018`（名前フェーズとして順序付け）。
3. **名前解決**: 重複 `TH018`、未定義呼出 `TH057`、Dead 関数含む
   再帰 `TH019`。ローカル/引数シャドーイング、メンバー呼出、
   組込み・セレクタ先頭の除外あり。
4. **型検査（部分集合）**: 単位ゼロ多相比較（`TH038`/`TH023`）、
   代入へのゼロ多相不適用 `TH104`、リテラル値域と単項マイナス例外
   `TH049`、未知型 `TH051`、関数シグネチャの幾何ハンドル型
   `TH054`、ConstExpr 表経由の tape 長 `TH031`、輪郭数0グリフの
   副作用 `TH069`。
5. **幾何**: stage4 `Checker` をグリフごとに実行。抽出
   `TH004`/`TH067`、複合 `TH032`（別名経由含む）、拘束競合
   `TH068`、DoF `TH002`。
6. **資源**: 入口根付き呼出深度 `TH112`（Dead 連鎖は拒否しない）、
   Storage 総量 `TH101`（スロット0・shadow・tape・グリフ共有
   エフェメラル・到達可能フレーム連鎖）、式ピーク `TH102`。
7. **診断順序**: `refparser.order_diagnostics`。フェーズ順、
   同一グリフ内 `TH068` が `TH002` を抑止、警告はコード順、
   致命的診断があれば警告と出力を抑止。
8. **Phase 生成**: 致命的診断がない場合のみ。P2 AlignToGrid
   （MDAP/MDRP）、P3 Shift（SHPIX）、P4 `when`（DELTAP/SHPIX 分割、
   `TH206`/`TH237` 警告）、P6 IUP。ソース順を混ぜても Phase 順に
   生成し、同 Phase 内はソース順。生成長超過は `TH111`。

## 既存参照ケースの通過

`test_fullpath.py`: **39/39 PASS、終了コード0**（参照モデル範囲）。
全ケースが `compile_source` 単一入口を通り、段階チェッカを直接
呼ぶケースはない。内訳:

- 字句/構文 3件（`TH001`、字句優先、波括弧不整合）
- 名前 5件（`TH018`/`TH057`/`TH019`/シャドーイング/メンバー呼出）
- 型 9件（ゼロ多相可・`TH038`/`TH023`/`TH104`/`TH049`/
  単項マイナス可/`TH051`/`TH054`/`TH031`/`TH069`）
- 幾何 6件（`TH002`、`TH068` による `TH002` 抑止、複合 `TH032`
  直接・別名、未知チェーン `TH004`、名前フェーズが幾何に優先）
- 資源 7件（深度32可/33 `TH112`、Dead 連鎖40非拒否、
  Storage 65535可/超過 `TH101`、ピーク256可/257 `TH102`）
- Phase 生成 7件（混ぜたソース→ trace `[2,2,3,4,6]`、
  正順ソースとバイト同一、FreeType 両ビルド ppem 8/16/32/64 で
  左辺スナップ、警告のみで生成、致命的診断で警告・出力抑止）
- 統合プログラム 2件（`fpgm`+`tape`+`prep`+`glyph(compute+幾何)`
  を1ソースで通過、資源会計 depth=1・到達可能集合一致）

回帰: `test_refparser.py` 133/133 PASS。stage4 T07/H05/H08 PASS、
H04 は単独再実行で PASS。

### acceptance 再実行についての注記（FAIL として残す）

統合後に acceptance ハーネスを再実行したところ
**PASS 24 / 参照モデル範囲 5 / FAIL 2**（H03/H04 が
FreeType 座標不一致で FAIL）となった。直後の H04 単独再実行は
PASS で、並行作業との共有 `.ttf` 競合が疑われるが、原因は未確定。
この実行結果を「見出し不変」とは主張しない。競合のない状態での
再実行で確認するまで、H03/H04 はこの実行では FAIL である。

## 未統合（FAIL）

以下は未統合であり、通過したとは扱わない。テスト実行時にも
`FAIL unintegrated:` として明示出力する。

- フル文法（`tokens`/`metrics`/`kerning`/`stab`/`asm` 本体、属性）
- フル型推論（宣言・比較の部分集合のみ。式全体の型付け、
  関数戻り値型照合、演算子診断の全件は未統合）
- 別名経由の Phase 生成（別名の診断は統合済み、生成は未統合）
- `when` First-Match アーム解決、`TH203`、`TH235`
- `ConstrainTo`/`InterpolateBetween`/`Touch` の Phase 生成
  （診断は幾何段階で統合済み）
- `compute`/関数本体のソースからのバイトコード生成
  （tsc は AST 入力のみ。単一経路へ未接続）
- CVT・共有ヘルパフレーム・prep ローカル詳細の資源会計
- Modify Profile / Standalone テーブル合成への接続

したがって本成果物は「参照チェッカ群が単一経路で矛盾なく
つながること」の確認であり、フルコンパイラ完成・通常 PASS への
繰り上げ・凍結可能を意味しない。
