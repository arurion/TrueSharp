# compiler146 統合報告（第百四十四弾・保守モード実使用改善と申し送り処理）

beta2宣言後の保守モード第17弾。能動的FAIL掘り
（K08感度拡大・敵対的オブジェクト上書き探索）は
再開せず、実使用検証・前弾申し送り処理・例と文書・
CLI/診断使い勝手と実測に基づく高速化を行った。
4系統並行＋統合直列。版番号は上げていない
（7.1.0-beta2のまま）。GA・凍結・完了宣言ではない。
残FAIL・既知制限はLIMITATIONS.mdのとおり残る。

## A 実使用検証（診断表示の改善）

必須3用途をcompiler130〜145とは別の実例
（Levenshtein編集距離・Noto Sans Symbols2スート・
Noto Sans Math ∀/∑ keep-append）で実行した。
距離3等を独立Pythonで照合。意味論バグは踏まず、
修正は全て `diag_catalog.py` の診断表示・具体策である。

- 文字列型・DP系宣言/メンバー、スート・量化子・
  総和セレクタTH004、TH071別名解決（black-spade-suit等）
  を是正した。
- 新規 `test_compiler146_realuse_a.py` 49/49 PASS。
  正常入力3件の生成バイトは編集前とSHA-256一致。

## B 前弾申し送り処理

- `floor_div_comment_position` に後方遷移合成を追加し
  結果不変で高速化した。旧実装複写との照合は床除算判定
  67,779件・TH001ヒント3,866件で不一致0。実測
  （約239KB各行ブロックコメント形）: 床除算判定
  advance 5.64→0.25ms/回、汎用4.48→0.30ms/回等。
  性能保証の宣言ではない。TH001ヒントadvance形の
  残費用（ヘッド候補consume走査約5.6ms）は申し送り。
- 残る申し送りはcompiler145固定とは別の判別変形で
  実測し、現行挙動を固定＋判断材料を整理した
  （床除算、空値CLI、複数compose、TH068混入範囲、
  TH002、高さセレクタ、文字列、tokens px）。
  仕様判断・受理範囲変更・中核診断詳細拡張を要する
  ものは未変更で申し送る。
- 新規 `test_compiler146_handoff_b.py` 48/48 PASS。

## C 例／チュートリアル／FAQ

- 新規例 `examples/cyrillic-letters.tsharp`＋
  `examples/outline-cyrillic.json`（キリル大文字7種＋
  space。ASCII名が入らないこと、同形字共存、範囲
  ビット分離、アンカー実測を固定）。
- examples/README・docs/examples.md・tutorial
  第2.20節・faqへ実測挙動のみ同期。MANIFEST.in／
  setup.py追随を機械照合（examples 42件一致）。
- 新規 `test_compiler146_examples_c.py` 96/96 PASS。
  実シェーパの組版・フォールバック・同形字の扱い、
  ラスタライザ描画は未検証と明記。

## D 診断・CLI使い勝手と性能

- CLI・設定・輪郭JSONの未知指定への具体ヒントを拡充
  （実測で素の文面／誤誘導を確認したもののみ）。
  受理範囲・診断コード・終了コード・生成バイト不変。
- 性能（結果不変）: `_caret_line` のASCII即答化と
  `_similar_path_hint` の長さ範囲前段判定で、旧版複写
  との交互A/B中央値 キャレットASCII 5,000文字
  0.732→0.006ms、類似パス候補なし25.426→23.162ms等。
  等価性照合7,202件不一致0。性能保証の宣言ではない。
- 新規 `test_compiler146_cli_d.py` 80/80 PASS。

## 仕様変更履歴146について

追記していない。言語条項・診断コード・生成意味論
への変更はなく（診断文面・具体策、CLIヒント・案内、
例・文書、結果同一の高速化のみ）。

## 統合回帰・受け入れ

- 統合回帰555スイート4並列（compiler145の551＋
  新規4）。初回553/555 exit 0、失敗2件
  （test_compiler5_refs・test_compiler9_sdist）は
  4並列下の/tmp容量不足（ENOSPC）が原因で、単独
  再実行で25/25・14/14 PASS。期待緩和なし。
  結果は `logs/compiler146-integration-regression.log`。
- 受け入れは分母を分けて単独実行し
  **PASS 31 / FAIL 0 / 全31件**（分母は31件のみ）。
  ログは `logs/compiler146-acceptance.out`。

## 成果物

- 作業用draft ZIP
  `TrueSharp-7.1.0-beta2+compiler146-draft.zip` を
  別名で梱包した（beta2成果物は上書きしていない）。
- beta2成果物ZIP（SHA-256 `56f0f3fb…fd95`）と
  rc64凍結ZIP（SHA-256 `95c88a35…6574`）は
  上書きせず不変を照合した。

## 残制限・残FAIL（正直に残す）

- 型検査網羅性未証明・注釈なし素通り・型証明不能
  `WS[]`／`tz_*` 最終値・保持上限超過（既知制限）。
- K04性能保証なし・他書体未測定・臨界集合完全性
  未証明。本弾の高速化は実測であり保証ではない。
- K06総命令数完走保証なし（保証外明文化済み）。
- K08義務矛盾不在未証明（感度確認の残りあり、
  拡大停止）。
- Lean未確認・未完、CFF/TTC/可変フォント未対応、
  DSIG暗号検証なし、Python 3.14以降・fontTools
  4.46未満未検証。
- 複数compose文のTH050未診断、TH068正確な競合
  名指しは中核の診断詳細拡張待ち、TH002再分類・
  高さセレクタ追加・文字列リテラル・tokens px値は
  仕様判断待ち。
- cyrillic例の実シェーパ・描画は未検証。床除算の
  裸の識別子1語形と符号付き尾は散文と区別不能で
  未寄せのまま。空値CLIオプションはパス取り消し
  として現行利用があり判断待ち。TH001ヒント
  advance形の残費用はヘッド候補consume走査。
