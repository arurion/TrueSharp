# compiler138 統合報告（第百三十六弾・保守モード実使用改善と申し送り処理）

beta2宣言後の保守モード第9弾。能動的FAIL掘り
（K08感度拡大・敵対的オブジェクト上書き探索）は
再開せず、実使用検証・前弾申し送り処理・例と文書・
CLI/診断使い勝手と実測に基づく高速化を行った。
4系統並行＋統合直列。版番号は上げていない
（7.1.0-beta2のまま）。GA・凍結・完了宣言ではない。
残FAIL・既知制限はLIMITATIONS.mdのとおり残る。

## A 実使用検証（診断表示の改善）

必須3用途をcompiler130〜137とは別の実例・実フォント
（3状態ビジービーバー風機械＋cmmi10 `x` 借用、
OpenSymbol α/β/π、DejaVu Sans Mono Oblique ø+£
keep-append）で実行した。意味論バグは踏まず、
修正は全て `diag_catalog.py` の診断表示である。

- 誤誘導の是正: when(ppem)内 `case` 帯の案内、
  `then`、部位セレクタのraw_pt誘導、`SetWidth()`、
  `x <- 2;` 等。
- 他言語の癖第7弾（function/def、戻り値型前置、
  global/local、yield、async、end、単数形token、
  `<>`、`===`/`!==`、キャスト形、when帯角括弧等）と
  TH010/TH059/TH014/TH008/TH071別名解決の拡充。
- 新規 `test_compiler138_realuse_a.py` 57/57 PASS。
  正常入力6件の生成バイトはSHA-256一致。

## B 前弾申し送り処理

- `//` 具体策の誤発火を是正。形判定を
  `floor_div_comment_position()` に一本化し、
  文字列・ブロックコメント内 `//2`、継続後の
  無関係なエラー、末尾コメントでは具体策・注記が
  出なくなった（診断コード・報告位置・exit不変）。
- 識別子右辺・EOF報告の位置寄せを、形が一意な
  範囲だけ拡張（`7 // y; }`、後続コード無しの
  EOF形等）。セミコロンなし・式右辺・散文は
  寄せず固定。compiler137旧固定2件は新挙動へ更新。
- 統合でdocs/cli-reference.md・docs/faq.mdへ同期。
- 複数compose文TH050・TH068正確な競合名指しは
  中核修正／診断詳細拡張待ち、TH002再分類・
  高さセレクタ・文字列リテラル・tokens px値は
  仕様判断待ちとして材料整理と現行挙動固定のみ。
- 新規 `test_compiler138_handoff_b.py` 37/37 PASS。

## C 例／チュートリアル／FAQ

- 新規例 `examples/combining-marks.tsharp`＋
  `examples/outline-marks.json`（結合記号
  acutecomb U+0301／gravecomb U+0300、送り幅0・
  負のlsb。exit 0・警告なし・1,064バイト、
  読み戻しでhmtx・cmap・チェックサム確認、
  GPOS/GDEF無しも実測）。
- examples/README・docs/examples.md・tutorial
  第2.12節・faqへ実測挙動のみ同期。MANIFEST.in／
  setup.py追随を機械照合（実ファイル26件）。
- 新規 `test_compiler138_examples_c.py` 29/29 PASS。
  ラスタライザ描画とシェーピングは未検証と明記。

## D 診断・CLI使い勝手と性能

- 設定TOML（文の後のゴミ、ヘッダ閉じ不足、
  TRUE/yes、裸のパス、意味側の取り違え）と
  輪郭JSON（TRUE/yes、`;`/`=`区切り、TOML誤投入、
  bool/null座標等）、CLI引数（--selector-band値、
  真偽フラグへの値付け、2つ目のソース、`--`後
  オプション）への具体ヒント。受理範囲・診断
  コード・終了コードは不変。統合で
  docs/cli-reference.mdへ同期。
- 性能（結果不変、同一プロセス交互A/B中央値）:
  設定グリフ項目部品20000件9.52→8.12ms、輪郭
  フォント変換+検証2000グリフ分109.70→101.34ms
  （全体はばらつき範囲、正直に残す）。結果SHA同一。
  性能保証の宣言ではない（実測値のみ）。
- 新規 `test_compiler138_cli_d.py` 58/58 PASS。

## 仕様変更履歴138について

追記していない。言語条項・診断コード・生成意味論
への変更はなく（診断文面・具体策・表示位置、
CLIヒント・案内、例・文書、結果同一の高速化のみ）、
仕様本文は不触である。

## 統合回帰・受け入れ

- 統合回帰523スイート4並列（compiler137の519＋
  新規4）。**523/523 exit 0、失敗0件**。結果は
  `logs/compiler138-integration-regression.log`。
  期待緩和なし。
- 受け入れは分母を分けて単独実行し
  **PASS 31 / FAIL 0 / 全31件**（分母は31件のみ）。
  ログは `logs/compiler138-acceptance.out`。

## 成果物

- 作業用draft ZIP
  `TrueSharp-7.1.0-beta2+compiler138-draft.zip` を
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
  追加・文字列リテラル・tokens px値は仕様判断待ち。
- combining-marks例のラスタライザ描画・
  シェーピングは未検証。床除算のセミコロンなし
  識別子右辺・式右辺・EOFセミコロンなし末尾は
  誤寄せ許容範囲の判断待ちで未寄せのまま。
- 空値CLIオプション（`--output=` 等が黙って既定へ
  落ちる）は受理範囲変更になるため不触、申し送り。
