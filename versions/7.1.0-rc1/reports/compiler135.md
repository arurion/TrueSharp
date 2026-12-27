# compiler135 統合報告（第百三十三弾・保守モード実使用改善と申し送り処理）

beta2宣言後の保守モード第6弾。能動的FAIL掘り
（K08感度拡大・敵対的オブジェクト上書き探索）は
再開せず、実使用検証・前弾申し送り処理・例と文書・
CLI/診断使い勝手と実測に基づく高速化を行った。
4系統並行＋統合直列。版番号は上げていない
（7.1.0-beta2のまま）。GA・凍結・完了宣言ではない。
残FAIL・既知制限はLIMITATIONS.mdのとおり残る。

## A 実使用検証（診断表示の改善）

必須3用途をcompiler130〜134とは別の実フォント・
実例（ラングトンのアリ60ステップ＋DejaVu Serif Bold
「G」輪郭借用、Liberation Sans Bold Italic小文字
e/g/r、FreeSans Bold Oblique Z+7 keep-append）で
端から端まで実行した。意味論バグは踏まず、修正は
全て `diag_catalog.py` の診断表示である。

- `grid[y, x]`・`x, y = y, x;` の「末尾カンマ」
  誤診断を是正し平坦化・個別代入を案内。
- `Extremes.Left.SnapToGrid()` が有効な `Left` を
  責めていた真因（メンバー一覧の欠落）を修正。
  系統Cが申し送ったTH004具体策の同形誤咎めも
  これで解消する形である。
- TH011衝突の名指し、enum/struct/repeat/static等
  他言語の癖、tape `.size`→`.length`、uint/char/
  string型などへの具体策追加。
- 新規 `test_compiler135_realuse_a.py` 45/45 PASS。
  正常入力6件の生成バイトはSHA-256一致。

## B 前弾申し送り処理

- 効いていない指定の警告の残り3形（--quiet×JSON、
  --check×--list-references、--mode×
  [modify.components]全上書き）を追加。設定由来の
  同組み合わせと意図的無警告は維持しテスト固定。
- TH068競合対象の表示層名指し: 同一グリフ内の
  軸手がかりが重なる静的拘束文を候補として
  行番号・文面で列挙（断定でない旨明記、JSONは
  `diagnostics[].constraint_conflict`）。
- 複数compose文のTH050は仕様明文に対する現行
  未診断と判定したが、CLI継ぎ当ての弊害のため
  中核修正の材料整理＋現行挙動固定に留めた。
- TH002再分類・高さセレクタ・文字列リテラルは
  仕様判断のため未決定のまま材料のみ。
- 新規 `test_compiler135_handoff_b.py` 35/35 PASS。
  正常入力バイト・終了コード・診断コード不変。

## C 例／チュートリアル／FAQ

- 新規例 `examples/punctuation.tsharp`＋
  `examples/outline-punctuation.json`（period/
  comma/hyphenでグリフごとに違うY軸アンカー。
  exit 0・警告なし・1,104バイト、読み戻しで
  グリフ順・hmtx・cmap・チェックサム確認）。
- 実測した診断挙動だけをexamples/README・
  docs/examples.md・tutorial第2.9節・faqへ同期。
  MANIFEST.in／setup.py追随を機械照合
  （examples実ファイル20件＝MANIFEST 20件）。
- 新規 `test_compiler135_examples_c.py` 22/22 PASS。
  ラスタライザ描画とModify実書体は未検証と明記。

## D 診断・CLI使い勝手と性能

- 設定キーの大文字小文字・区切りだけの違い
  （FORMAT/FPGM/NAME等）と置き場所違いに一意提案。
- 輪郭JSONのフィールド提案（X→x等）とリスト
  1段落ちへの包み方ヒント。TH070・終了コード不変。
- 性能（結果不変、同一プロセス交互A/B中央値）:
  輪郭JSON頂点検証の高速パスで20万頂点
  930.3ms→592.3ms（約1.57倍）、2万頂点
  93.5ms→44.1ms（約2.12倍）。読み込み結果は
  SHA同一。性能保証の宣言ではない（実測値のみ）。
- 新規 `test_compiler135_cli_d.py` 31/31 PASS。
  正常入力バイト・終了コード・診断コード不変。

## 仕様変更履歴135について

追記していない。言語条項・診断コード・生成意味論
への変更はなく（診断文面・具体策、CLI警告・提案、
例・文書、結果同一の高速化のみ）、仕様本文は
不触である。

## 統合回帰・受け入れ

- 統合回帰511スイート4並列（compiler134の507＋
  新規4）。**511/511 exit 0、失敗0件**。結果は
  `logs/compiler135-integration-regression.log`。
  期待緩和なし。
- 受け入れは分母を分けて単独実行し
  **PASS 31 / FAIL 0 / 全31件**（分母は31件のみ）。
  ログは `logs/compiler135-acceptance.out`。

## 成果物

- 作業用draft ZIP
  `TrueSharp-7.1.0-beta2+compiler135-draft.zip` を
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
- 複数compose文のTH050未診断（中核修正の材料
  整理済み）、TH068正確な競合名指しは中核の
  診断詳細拡張待ち、TH002再分類・高さセレクタ
  追加・文字列リテラル等は仕様判断待ち。
- punctuation例のラスタライザ描画・Modify実書体
  は未検証。ignored_glyphs等の対応付け提案は
  JSON新フィールド＋文書同期が要るため未実施。
