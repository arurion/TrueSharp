# TrueSharp rc64 フル経路統合 第2段階（fullpath.py 未統合部）

- 日付: 2026-12-17
- 成果物: `kit/patched/fullpath.py`（拡張）、`kit/patched/test_fullpath2.py`（新規50件）
- 付随修正: `kit/patched/stage4_cases.py`（when アーム終端 `,` 受理、
  `unsafe`/`asm` ブロック走査、`InterpolateBetween` 引数セレクタ受理、
  Shift×InterpolateBetween 競合を `TH068`→`TH062`）、
  `kit/patched/stage2_cases.py`（輪郭フォント生成に `fpgm`/`cvt` 追加）
- 原本3ファイル SHA-256 不変（記録値と一致）。外部出力なし。
- GA・凍結宣言なし。acceptance 見出しは盛らない（参照モデル範囲）。

## 統合したもの

単一入口 `compile_source` のパイプラインに design 段階と stab/asm
段階を追加し、Phase 生成を拡張した。`Result` に `cvt` / `tokens` /
`metrics` / `kerning` / `fpgm_bytecode` / `prep_bytecode` / `stab`
を追加（致命的診断時はグリフ/fpgm/prep バイトコードを抑止）。

1. **tokens / metrics / kerning**: トップレベル構文解析、重複
   （ブロック `TH050`、トークン `TH011`、metrics プロパティ・kerning
   ペア `TH050`）、ConstExpr 評価（リテラル、`Tokens.x` 設計空間参照
   と前方参照 `TH005`、演算、非 ppem cast）と 3.4.3 表経由の
   `TH044`/`TH104`/`TH063`、`metrics` 未知グリフ `TH042` と
   advance/lsb/rsb 補完、`tokens val` の CVT 格納（宣言順インデックス）。
2. **ConstrainTo / Touch / 別名生成**: `Width/Height.ConstrainTo`
   （`Tokens.val` 直接・`TokenRef` 別名、`const` は `TH036`、未定義は
   `TH005`）を Phase 2 で `.Outer` `MDAP[0]`（`.Outer.AlignToGrid()`
   併用時は `MDAP[1]` へ統合）＋`SHP[1]`、`.Inner` `MIRP[0x1D]`＋
   `SHP[0]` 生成。`Touch()` は `MDAP[0]`＋`SHP[1]`。セレクタ別名
   （`val e = ...Outer; e.AlignToGrid();`）の Phase 生成も統合。
3. **InterpolateBetween 生成**: Phase 5 で `SRP1`/`SRP2`/`SLOOP`/`IP`、
   依存 DAG トポロジカル順、循環 `TH064`、未拘束基準点 `TH055`、
   被補間点への `when` デルタは Post-IP（Phase 5）へ再スケジュール。
4. **when First-Match**: アーム範囲（`in A..B`、`<`/`<=`/`>`/`>=`/`==`）
   をブロック単位で順次差分し互いに素な実効区間へ解決。ゼロ変位も
   アームを消費。空区間 `TH235`、ブロック間同一頂点・同一軸重複は
   `TH203` 警告＋出現順加算、帯域内 `DELTAP`／帯域外 `MPPEM`+`SHPIX`
   分割と `TH206`/`TH237` は実効区間基準。
5. **compute / 関数本体生成**: ソース文・式（宣言、代入・複合代入、
   tape 読み書き、if/else-if、while、for、break/continue、return、
   関数呼出、`ppem`、`Tokens.const` インライン、`Tokens.val` の
   `RCVT`、cast）を tsc AST へ翻訳し、到達可能関数のみ
   helpers+tz と合わせて `fpgm_bytecode`、prep を `prep_bytecode`、
   グリフ compute 等を Phase 3 フラグメントとして生成。
6. **asm**: 構造化命令（ニモニック・`[flags]`・即値、`PUSHB/PUSHW/
   NPUSHB/NPUSHW`、`BYTE`、`MDRP/MIRP` フラグ等）のエンコードと
   未知命令 `TH001`、`unsafe(AllowStackGlitch)` 欠如 `TH048`。
   グリフ内 asm は Phase 3、prep/fn 内は各バイトコードへ。
7. **stab**: 配置・権限（複合 `TH032`、compute/制御内・複数 `TH046`、
   `AllowCorruptor` 欠如 `TH047`、prep/fpgm `TH022`）、プロパティ検証
   （`interval` 必須 `TH053`・`TH052`、重複 `TH050`、select/stepping
   列挙 `TH001`、inject の `TH048`）と、Phase 7 の Discrete 生成
   （Storage[0] 時刻→ユークリッドステップ→Schrage RNG→頂点順
   乱数消費→振幅・軸マスク→`SHPIX`、`select=All`/`RandomSinglePoint`、
   exceptions 先勝ち＋重複 `TH203`、glitch 注入列）。

## テスト

`test_fullpath2.py`: **50/50 PASS、終了コード0**（参照モデル範囲）。
FreeType 両ビルド実機確認を含む:

- design 値・補完・診断 12件
- ConstrainTo（実機ステム幅 384/26.6）・`TH036`・TokenRef 別名・
  Touch（非丸め 50 維持）・別名生成 7件
- InterpolateBetween（実機中点 256）・`TH064`・`TH055` 4件
- when First-Match（ppem18 で +32 のみ、ppem25 で +64）・`TH235`・
  ブロック間 `TH203` 6件
- compute/fn・ループ+tape 生成と実機 6件
- asm 生成・`TH048`・未知命令 `TH001` 4件
- stab Discrete（実機変位が Schrage モデル
  dx=[-29,1,21,31], dy=[25,10,16,11] と一致）・`TH047`/`TH053`/
  `TH052`/`TH050`/`TH046` 8件

回帰: `test_fullpath.py` 39/39 PASS、`test_refparser.py` 133/133 PASS、
stage4 T07/H04/H05/H08 PASS。acceptance ハーネスは未再実行のため
見出し不変とは主張しない。

## 未統合（FAIL）

以下は未統合であり、通過したとは扱わない。テスト実行時にも
`FAIL unintegrated:` として明示出力する。

- フル型推論（宣言・比較・ConstExpr の部分集合のみ）
- `stab stepping=Continuous` の生成（構文・検証のみ。生成コードは
  出力しないため、Continuous 指定グリフの Phase 7 は欠落する）
- `stab select=RandomSinglePoint` の exceptions 軸マスク適用
  （default 振幅のみ生成）
- asm のスタック効果 / MayLeakAsm 詳細解析、GS 状態復元列
- CVT・共有ヘルパフレーム・prep ローカル詳細の資源会計
  （stab/compute 生成分の Storage・ピーク算入は未統合）
- Modify Profile / Standalone テーブル合成（metrics/kerning/cvt は
  `Result` 値として公開のみで、`hmtx`/`GPOS`/`cvt ` テーブルは合成しない）
- 属性（`[Render]` / `[PreserveNativeOutlines]`）の生成
- Phase 3 内の compute と幾何 Shift のソース順インターリーブ
  （scalar フラグメントを Phase 3 先頭に置く）
- `raw_pt` の `unsafe(RawPoints)` 権限検査（`TH007`）は従来どおり未統合

したがって本成果物は参照モデル範囲の統合確認であり、フルコンパイラ
完成・通常 PASS への繰り上げ・凍結可能を意味しない。
