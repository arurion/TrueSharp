# compiler137 統合報告（第百三十五弾・保守モード実使用改善と申し送り処理）

beta2宣言後の保守モード第8弾。能動的FAIL掘り
（K08感度拡大・敵対的オブジェクト上書き探索）は
再開せず、実使用検証・前弾申し送り処理・例と文書・
CLI/診断使い勝手と実測に基づく高速化を行った。
4系統並行＋統合直列。版番号は上げていない
（7.1.0-beta2のまま）。GA・凍結・完了宣言ではない。
残FAIL・既知制限はLIMITATIONS.mdのとおり残る。

## A 実使用検証（診断表示の改善）

必須3用途をcompiler130〜136とは別の実例・実フォント
（アーベル砂山64粒＋Liberation Serif Bold Italic
「R」借用、cmr10輪郭で `$`/`?`/`#`、DejaVu Sans
Bold ß+æ keep-append）で実行した。意味論バグは
踏まず、修正は全て `diag_catalog.py` の診断表示である。

- 誤誘導の是正: `Dot`/`TopEdge`/`StemWidth`/`Bounds`
  等のraw_pt誘導、`ShiftLeft()` の向きを落とした
  綴り推測、`not true` の位置ずれで具体策が出ない形。
- 他言語の癖第6弾（elsif/unless、foreach、例外、
  import、ラムダ、指数・8進表記、文字列補間、
  スプレッド等）と出力・数学関数推測、セレクタ・
  メソッド代替、TH040同一コードポイント名指しの
  post名への一般化（ß/germandbls等）。
- 新規 `test_compiler137_realuse_a.py` 61/61 PASS。
  正常入力6件の生成バイトはSHA-256一致。

## B 前弾申し送り処理

- `//` 床除算の診断位置を表示層で処理。形が一意な
  ときだけヘッダ・ソース行・キャレットとJSON
  `line`/`column` を原因の `//` 自体へ寄せ、元の
  報告位置をテキスト注記とJSON
  `reported_line`/`reported_column`（寄せた実行でのみ
  出る）に残す。末尾コメント・文字列内・識別子右辺
  等は寄せず報告位置のまま（保守的判定）。
- 統合でdocs/cli-reference.md・docs/faq.mdへ同期
  （`//` 位置寄せと `reported_line`/`column` 記載）。
- 複数compose文TH050・TH068正確な競合名指しは
  中核修正／診断詳細拡張待ち、TH002再分類・
  高さセレクタ・文字列リテラル・tokens px値は
  仕様判断待ちとして材料整理と現行挙動固定のみに
  留めた（勝手に決めていない）。
- 新規 `test_compiler137_handoff_b.py` 23/23 PASS。

## C 例／チュートリアル／FAQ

- 新規例 `examples/fullwidth-kana.tsharp`＋
  `examples/outline-kana.json`（全角かな `あ`/`ー`、
  送り幅＝UPEM 2048。exit 0・警告なし・1,124バイト、
  読み戻しでグリフ順・hmtx・cmap・チェックサム確認）。
- 実測した挙動だけをexamples/README・
  docs/examples.md・tutorial第2.11節・faqへ同期。
  MANIFEST.in／setup.py追随を機械照合
  （実ファイル24件＝MANIFEST 24件）。
- 新規 `test_compiler137_examples_c.py` 27/27 PASS。
  ラスタライザ描画と縦書き（vmtx/vert）は未検証と明記。

## D 診断・CLI使い勝手と性能

- 設定TOML構文ミス（引用符なし・True/None・
  Windowsパス・重複キー等）への具体ヒントと、
  置き場所案内の無い未知キーへの案内。輪郭JSONの
  数値表記・Python式リテラル等（0x10・+2048・
  True/None・余分なデータ等）へのヒント。
  受理範囲・診断コード・終了コードは不変。
- 性能（結果不変、同一プロセス交互A/B中央値）:
  設定グリフ項目20000件231.8→224.5ms、輪郭JSON
  20万頂点457.7→427.3ms、DejaVuSans 2000グリフ
  借用249.6→241.8ms。結果SHA同一。性能保証の宣言
  ではない（実測値のみ）。
- 新規 `test_compiler137_cli_d.py` 68/68 PASS。

## 仕様変更履歴137について

追記していない。言語条項・診断コード・生成意味論
への変更はなく（診断文面・具体策・表示位置、
CLIヒント・案内、例・文書、結果同一の高速化のみ）、
仕様本文は不触である。

## 統合回帰・受け入れ

- 統合回帰519スイート4並列（compiler136の515＋
  新規4）。**519/519 exit 0、失敗0件**。結果は
  `logs/compiler137-integration-regression.log`。
  期待緩和なし。
- 受け入れは分母を分けて単独実行し
  **PASS 31 / FAIL 0 / 全31件**（分母は31件のみ）。
  ログは `logs/compiler137-acceptance.out`。

## 成果物

- 作業用draft ZIP
  `TrueSharp-7.1.0-beta2+compiler137-draft.zip` を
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
- fullwidth-kana例のラスタライザ描画・縦書きは
  未検証。識別子右辺の床除算（`7 // y;`）とEOF
  報告の位置は保守的に未寄せのまま。
- `diag_catalog.py` の `//` 具体策は全前行の
  生テキスト探索のため、文字列内・ブロックコメント内
  の `//2` や継続後の無関係な行中エラーでも出る
  （位置は寄せていない。文面追随は診断表示系統の
  判断として申し送り）。
