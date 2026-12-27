# compiler136 統合報告（第百三十四弾・保守モード実使用改善と申し送り処理）

beta2宣言後の保守モード第7弾。能動的FAIL掘り
（K08感度拡大・敵対的オブジェクト上書き探索）は
再開せず、実使用検証・前弾申し送り処理・例と文書・
CLI/診断使い勝手と実測に基づく高速化を行った。
4系統並行＋統合直列。版番号は上げていない
（7.1.0-beta2のまま）。GA・凍結・完了宣言ではない。
残FAIL・既知制限はLIMITATIONS.mdのとおり残る。

## A 実使用検証（診断表示の改善）

必須3用途をcompiler130〜135とは別の実例・実フォント
（2カウンタ機械で12×9=108＋Liberation Mono Italic
「Q」借用、DejaVu Sans Mono Bold Oblique
@/%/&、FreeSerif Bold Italic W+4 keep-append）で
実行した。意味論バグは踏まず、修正は全て
`diag_catalog.py` の診断表示である。

- 誤誘導の是正: 前置`++x`・`c.push(1)`への削除推奨、
  綴り推測の誤り、`?.`/`??`の三項演算子誤診断、
  `7 // 2`の無言TH001、ベアリング名のraw_pt誘導。
- 他言語の癖第5弾（ラベル/goto、loop/until/match、
  参照引数、既定値・名前付き引数、連鎖代入、
  辞書リテラル、`:=`、範囲式等）とセレクタ・配置・
  名前まわりの具体策追加。
- 新規 `test_compiler136_realuse_a.py` 60/60 PASS。
  正常入力6件の生成バイトはSHA-256一致。

## B 前弾申し送り処理

- ignored_glyphs／missing_glyphsの対応付け提案を
  表示層で実装。大文字小文字・区切りだけの違いと
  綴りの近い組（唯一の最良一致のみ）をテキスト
  `note: possible rename(s):` とJSON
  `outline.glyph_name_suggestions` に提示する。
  提案のみで読み替え・受理変更なし。同点・無関係・
  数字だけ違う名前は提案しない。
- 統合でdocs/cli-reference.md・docs/faq.mdへ同期。
- TH068正確な競合名指し・複数compose文TH050・
  TH002再分類・高さセレクタ・文字列リテラルは
  中核修正／仕様判断のため材料整理と現行挙動固定
  のみに留めた（勝手に決めていない）。
- 新規 `test_compiler136_handoff_b.py` 22/22 PASS。

## C 例／チュートリアル／FAQ

- 新規例 `examples/tabular-digits.tsharp`＋
  `examples/outline-digits.json`（等幅ライニング数字。
  exit 0・警告なし・1,108バイト、読み戻しで
  グリフ順・hmtx・cmap・チェックサム確認）。
- 実測した挙動だけをexamples/README・
  docs/examples.md・tutorial第2.10節・faqへ同期。
  MANIFEST.in／setup.py追随を機械照合
  （実ファイル22件＝MANIFEST 22件）。
- 新規 `test_compiler136_examples_c.py` 25/25 PASS。
  ラスタライザ描画と実際の桁揃え組版は未検証と明記。

## D 診断・CLI使い勝手と性能

- camelCase設定キーの置き場所違いへの案内、
  輪郭JSON構文ミス（末尾カンマ・単一引用符・
  引用符なしキー・コメント）の具体ヒント。
  NaN/Infinityは「valid JSONではない」と拒否
  （受理範囲・TH070・終了コード不変）。
- 性能（結果不変、同一プロセス交互A/B中央値）:
  輪郭JSON 20000グリフ375.9→350.0ms、
  20万頂点487.3→471.6ms、設定グリフ項目20000件
  358.3→328.3ms、DejaVuSans 2000グリフ借用
  261.4→236.5ms。結果SHA同一。性能保証の宣言
  ではない（実測値のみ）。
- 新規 `test_compiler136_cli_d.py` 43/43 PASS。

## 仕様変更履歴136について

追記していない。言語条項・診断コード・生成意味論
への変更はなく（診断文面・具体策、CLI提案・表示、
例・文書、結果同一の高速化のみ）、仕様本文は
不触である。

## 統合回帰・受け入れ

- 統合回帰515スイート4並列（compiler135の511＋
  新規4）。**515/515 exit 0、失敗0件**。結果は
  `logs/compiler136-integration-regression.log`。
  期待緩和なし。
- 受け入れは分母を分けて単独実行し
  **PASS 31 / FAIL 0 / 全31件**（分母は31件のみ）。
  ログは `logs/compiler136-acceptance.out`。

## 成果物

- 作業用draft ZIP
  `TrueSharp-7.1.0-beta2+compiler136-draft.zip` を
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
- tabular-digits例のラスタライザ描画・桁揃え組版
  は未検証。`//`の診断位置自体は未修正。
