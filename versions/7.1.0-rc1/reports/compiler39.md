# コンパイラ第三十七弾 統合報告（2026-12-20）

K05残FAIL縮小（系統A）とK08 thEmit共有・マーク付き
曖昧形式の全件裁定（系統B）を統合した。GA・凍結・
完了宣言ではない。UNINTEGRATED 3件ほか既知残FAILは
未解消（FAIL表示を維持）。rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を照合した。

## 系統A（`reports/compiler39-residual.md`）

- ModifyグリフPhase3末尾のRestoreDefaultGS欠落を
  是正した。仕様5.3節3項(ii)はPhase3直接asmありの
  グリフにPhase3完了直後・Phase4開始直前の
  RestoreDefaultGS（42バイト、+1ピーク、
  TH111/TH102算入）を要求するが、Modify生成は
  replace/keep-appendとも末尾復元を出しておらず、
  asmが変えたloop/ZP/丸め/delta_base等が
  when/IP/IUP/stabへ漏れていた（解析側は出口復元
  前提のため安全側でない既存受理）。
  Standaloneは従来どおり復元ありで正しかった。
- `GlyphProgram.asm_restore`（既定False）を追加し、
  ソース経路がPhase3直接asmグリフへ立て、生成段が
  Phase3断片末尾（when/IP/IUP/stabより前）へ
  GS_INITを1回だけ挿入する。関数内asmのみ・
  prep内asmのみは各出口/末尾復元で完結し挿入不要。
  glyph keepはTH073維持。直接Program API raw
  グリフと直接Payloadは出力指定そのものとして
  compiler38裁定どおり従来バイト維持（明示フラグ
  時のみ挿入）。peak（残余+1）・TH111/TH113境界・
  maxSizeへの算入をテストで固定した。分類変化なし
  （TH115形は維持、誤拒否増加なし）。
- 新規 `modify/test_compiler39_k05.py` 33/33、
  旧期待追随はcompiler38のModify既定SHP1ピン
  1件のみ（理由コメント付き）。生成バイト変化は
  Modifyソース経路のPhase3直接asmグリフへの
  42バイト挿入のみで、分類不変形4件は
  ハッシュ一致。
- 仕様は変更履歴38追記のみ、条項新設なし、
  MUST行300・出現423不変。編集後仕様SHA-256
  `e928153ffeef211c9cf8f5da022a70aed132be69f9e0fc69a2f103e36aab26cb`。
- 残FAIL: 単独raw入口依存、入口未証明経路の
  単独ブロック、SROUND下/同点ODD・EVEN、
  ROUND/NROUND由来個数、非exact MUL/DIV、
  証明不能推移呼出may合流、到達不能入れ子
  ブロック入口証明、動的点番号Zone0計上、tz_*、
  注釈なし素通り、型証明不能WS[]、保持上限超過、
  UNINTEGRATED 3件。複合グリフ直接asmのTH032と
  ModifyのPreserveNativeOutlines未対応は従来どおり。

## 系統B（`reports/compiler39-k08.md`）

- thEmit共有 主28/曖昧0を全件裁定した
  （主C24/D4、確定矛盾0件はこのスライス内のみ。
  DはTH104の4ペア）。マーク付きセグメント内
  曖昧形式23セグメントも全件裁定した
  （C20/D3、確定矛盾0件はセグメント内裁定の
  範囲のみ。曖昧形式を独立義務として対向条項
  全体とペアリングする層は残FAIL）。
  根拠名指し機械照合欠落0、分割算術（主宇宙
  58,500・曖昧宇宙16,080）とcompiler22分割
  カテゴリとのペア単位一致を機械検証した。
- 生成器へ取り込み済み（`th_emit_analysis`・
  `marked_amb_analysis`、生成時assert付き）。
  新規 `ga-lean/test_compiler39_k08.py` 19/19。
  系統Aの変更履歴38で仕様ハッシュが移動したため
  現行仕様で生成表を再生成・syncし、条項527・
  曖昧70・全ペア集合は不変、生成器2件・syncの
  `--check` PASSを確認した。
- semantic71単体（7,814行）のLeanコンパイルは
  timeout 360秒で未完了・成功未確認。主Lean全体
  単一ファイルも未実施、義務矛盾不在は未証明。
- 残る未裁定層: 共有なし同一節 主1,726/曖昧391、
  共有なし異節 主46,086/曖昧12,741、
  素のマーカーなし義務、マーク付き曖昧形式の
  独立義務ペアリング、may/shouldペアリング、
  compiler22同行スライスLean列挙未実施、
  df境界依存（既存スライス）。

## 統合回帰

- 統合回帰は `logs/compiler39-integration-regression.log`
  （前弾78スイート＋新規2スイート＝80スイート逐次）。
  受け入れは PASS 31 / FAIL 0 / 全31件
  （分母は31件のみ、他スイートと合算しない）。
  UNINTEGRATEDのFAIL表示は維持されている。

## 残FAIL

- UNINTEGRATED 3件、K04性能保証なし・他書体未測定・
  臨界集合完全性未証明、K05 tz_*最終値・注釈なし
  素通り・型証明不能WS[]・入口未証明経路等の
  MayLeak過剰近似・保持上限超過等、K06総命令数上限、
  K08義務矛盾不在未証明・未裁定層・df境界依存、
  semantic71現行版Leanコンパイル未確認・Lean全体未完、
  CFF/TTC/可変フォント未対応、serif系TH067、
  DSIG暗号検証なし、Python 3.10/3.11未検証、
  ライセンス未宣言。rc64凍結版は不変。
