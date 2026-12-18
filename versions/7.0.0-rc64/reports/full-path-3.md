# TrueSharp rc64 フル経路統合 第3段階（fullpath 残FAIL対応）

- 日付: 2026-12-17
- 成果物: `kit/patched/fullpath.py`（拡張）、`kit/patched/test_fullpath3.py`
  （新規43件）、`kit/patched/fullfont.py`（fpgm/cvt/maxp 引数追加）、
  `kit/patched/test_fullpath2.py`（interp ケースへ `unsafe(RawPoints)` 付与）
- 原本3ファイル SHA-256 不変（記録値と一致）。外部出力なし。
- GA・凍結宣言なし。acceptance 見出しは盛らない（参照モデル範囲）。

## 実装したもの

1. **型推論（スカラー部分集合の拡張）**: `_infer` 再帰推論を追加。
   宣言・代入・複合代入・tape 要素代入・return・関数引数・
   if/while 条件を検査する。演算子診断は二項 `TH104`、比較 `TH023`、
   単位 vs 非ゼロ整数 `TH038`、単項 `TH024`。ゼロ多相は二項・比較で
   相手型を採用し、代入では従来どおり不適用（`TH104`）。
   `Tokens.val` は `px`、`Tokens.const` は宣言型、`ppem` は `int`、
   `cast<T>` は `T`、関数呼出は宣言戻り値型、tape 添字は要素型。
   幾何チェーンは未知型として診断しない。
2. **stab Continuous 生成**: Phase 7 でステップ `s` と `s+1` の
   変位場を両方生成し、`r_t=0` は `D_s`、それ以外は共有ヘルパ
   `lerp32(D_s, D_{s+1}, r_t, k)` を呼ぶ。`s`/`r_t` はユークリッド
   分解（負時刻対応）。`select=All` は頂点順乱数消費を両フィールドで
   再現し、`RandomSinglePoint` は両ステップの対象点・例外振幅・
   軸マスクを統一的に扱う。`k=1` は Discrete 相当。
3. **asm スタック効果**: 直線解析 `_asm_stack_effect`（net/peak/
   known/underflow）を追加。既知命令のみで net≠0 またはアンダーフロー
   なら `TH115`、ピークは資源会計へ算入し 256 超で `TH102`。
   `BYTE`/動的命令は MayLeakAsm（known=False）として診断しない。
   結果は `Result.asm_effects` / `resource['asm_effects']` に公開。
4. **資源会計（生成分）**: 生成後に `helper_slots`、
   `generated_storage`（comp スロット割当総量）、`cvt_count`、
   `fpgm_len`/`prep_len`/`glyph_lens` を `resource` へ追加。
   fpgm/prep 長 65535 超は `TH111`。生成分 Storage からの `TH101`
   は出さない（割当がヘルパスロット後方から始まるため正規会計と
   二重計上になる。下記 FAIL）。
5. **テーブル合成（Standalone）**: `fullfont.make` 経由で
   glyf/hmtx/cmap/GPOS(kern)/cvt/fpgm/prep/maxp を合成し
   `Result.font_bytes` と生テーブル `Result.tables` を公開。
   maxp.maxStorage は生成分 Storage、maxStackElements は
   max(32, peak)。metrics advance、tokens val→cvt、kerning→GPOS が
   実テーブルへ入ることを fontTools と FreeType 両ビルドで確認。
6. **raw_pt `TH007`**: 単純グリフで `unsafe(RawPoints)`（グリフ前置・
   ブロック継承）なしの `raw_pt` を `TH007`、prep/fn/トップレベルは
   `TH022`。複合グリフは幾何 Checker の `TH032` に委ね二重報告しない。

## テスト

`test_fullpath3.py`: **43/43 PASS、終了コード0**（参照モデル範囲）。

- 型推論 15件（算術・代入・return・引数・条件・単項・シフト・
  tape 要素・cast・ゼロ多相・`TH038`）
- raw_pt 5件（`TH007`、グリフ/ブロック unsafe 可、prep/fn `TH022`）
- asm 7件（均衡・リーク `TH115`・アンダーフロー `TH115`・
  BYTE MayLeak・ピーク257 `TH102`）
- stab Continuous 11件（生成・trace、FreeType 両ビルドで
  t=0,1,2,3,-1,5 の座標が Schrage+lerp モデルと一致、
  RandomSinglePoint、k=1）
- 資源/テーブル 5件（生成分会計、テーブル存在、fontTools 照合、
  合成フォントの FreeType 両ビルド実行）

回帰: `test_fullpath.py` 39/39、`test_fullpath2.py` 50/50、
`test_refparser.py` 133/133 PASS。acceptance ハーネスは未再実行の
ため見出し不変とは主張しない。並行作業中の `modify/` 側
`test_integration2.py` は実行時点で 37/39（cast非2048・混在モードの
2件 FAIL）だったが、本変更は modify 配下に触れていない。

## 未統合（FAIL）

以下は未統合であり、通過したとは扱わない。テスト実行時にも
`FAIL unintegrated:` として明示出力する。

- フル型推論のうち幾何ハンドル型付け、オーバーロード、
  tape 要素型の汎用推論、スコープ厳密化（変数型は全体辞書）
- `stab Continuous` の 16 倍アンロール（直線生成のみ。大 P での
  総命令数上限・後方ジャンプ上限は未証明。生成長は代表ケースで
  約10KB）
- asm の `BYTE`/動的 CALL/ループ命令のスタック効果
  （MayLeakAsm 未知）、GS 状態復元列の完全形
- 正規 Storage 会計と生成スロット割当の一致（両方報告するのみ。
  ヘルパ未使用時も割当がヘルパ後方から始まるため生成分が過大）
- Modify Profile へのテーブル合成接続（Standalone のみ。
  曲線輪郭は lineTo へ平坦化される）
- 属性（`[Render]` / `[PreserveNativeOutlines]`）の生成

したがって本成果物は参照モデル範囲の統合確認であり、フルコンパイラ
完成・通常 PASS への繰り上げ・凍結可能を意味しない。
