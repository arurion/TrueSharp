# 第百五十七弾（compiler159）統合報告

beta2保守モード第30弾。本人指示「より良くなる方向で」。
能動的FAIL掘り（K08感度拡大・敵対的オブジェクト上書き探索）
は再開していない。版番号は7.1.0-beta2のまま。
GA・凍結・完了宣言ではない。

## A 実使用検証

エラトステネスの篩（100まで、素数25個・和1060・最大97を
独立Pythonシミュレーションで照合）、Noto Sans Samaritan
ヒンティング、Noto Sans Old Turkic改造で必須3用途を
実行した。意味論バグは踏まず、修正は全て
`diag_catalog.py` の診断表示・具体策である（篩・素数表系
宣言・関数・メンバー案内、Samaritan／Old Turkic文字名
セレクタTH004、TH071別名99件等）。

- 新規 `test_compiler159_realuse_a.py` 79/79 PASS。
  正常入力3件の生成バイトは編集前とSHA-256一致。

## B 前弾申し送り処理

- 判断待ち8件をcompiler158とは別の判別変形で再測定し、
  現行挙動を固定＋判断材料を整理した。本体コードは
  変更していない（仕様判断・受理範囲変更が要るものは
  勝手に決めていない）。
- 表示摩擦6系統は全て具体策追加のみで修正した
  （診断コード・位置・受理範囲不変）: glyph内
  cmap／encoding、metrics内項目名、型em、トップレベル
  ブロック・キーワード誤記、裸Middle、高さ名
  typoAscender／hheaAscender／sTypoAscender／
  usWinAscent／xLine。
- 新規 `test_compiler159_handoff_b.py` 167/167 PASS。

## C 例／チュートリアル／FAQ

- 新規例 `examples/khmer-letters.tsharp`＋
  `examples/outline-khmer.json`（クメール文字7字＋space。
  警告なし生成1552バイト、exit 0、cmap Format 4／12とも
  8件。下接字（coeng）の結合・母音記号配置・前置母音
  並べ替え等は行われず、名前の罠、未割り当て隙間も
  入ること等を実測して文書化）。
- examples/README・docs/examples.md・tutorial第2.33節・
  faqへ実測挙動のみ同期。MANIFEST.in／setup.py追随を
  機械照合（examples 68件一致）。
- 新規 `test_compiler159_examples_c.py` 128/128 PASS。
  実シェーパの結合・配置・描画は未検証と明記。

## D 診断・CLI使い勝手と性能

- CLI・設定・輪郭JSONの未知指定への具体ヒントを拡充
  （実測で素の文面を確認したもののみ。CLI未知フラグ
  80件追加でヒント表1205→1285件、設定の不在表
  1094→1174件、enum表221→247件、selector-band単位、
  輪郭JSONフィールド等）。
  受理範囲・診断コード・終了コード・生成バイト不変。
- 性能（結果不変）: `_print_reference_listing` で
  スニペットを `splitlines()` で割って組み直すのをやめ、
  本文の1要素として append するよう変更。等価性
  ランダム500件＋境界・大きいケース5件で不一致0。
  参照2588件・除去可能全件で中央値2834.4→2589.9μs、
  除去可能半分で2379.0→2280.4μs。スニペットが無い／
  小さいケースでは改善なし（中央値で最大約18μs差）
  も正直に記録。性能保証の宣言ではない。
- 新規 `test_compiler159_cli_d.py` 90/90 PASS。
  前弾テスト155〜158のヒント総数ピンを追随。

## 統合修正

- Bの高さ名案内追加（sTypoAscender／usWinAscent／
  hheaAscender）で、統合回帰で
  test_compiler157_handoff_b が152/155になった
  （「高さ案内なし」の旧表示ピン3件）。新文面
  （Baseline／CapHeight案内が出ること）をピンする形へ
  更新し、155/155へ復帰した（期待緩和なし、診断
  コード・位置は不変）。

## 仕様変更履歴159について

追記していない。言語条項・診断コード・生成意味論への
変更はなく（診断文面・具体策、CLIヒント・案内、例・文書、
結果同一の高速化のみ）。仕様
`spec/truesharp-spec-7.1.0-rc1-draft.md` のSHA-256は
前弾と一致し不変であることを照合した
（`03f55a189cb5d2aa86985ab033fb67e23ca715b800fe82a479302cbec2707c0e`）。

## 統合回帰・受け入れ

- 統合回帰607スイート（compiler158の603＋新規4）
  全exit 0。realuse_a系30件は並列競合回避のため直列
  実行。初回失敗1件は上記統合修正で解消し再実行PASS
  （期待緩和なし）。
  結果は `logs/compiler159-integration-regression.log`。
- 受け入れは分母を分けて単独実行し
  **PASS 31 / FAIL 0 / 全31件**（分母は31件のみ）。
  ログは `logs/compiler159-acceptance.out`。

## 成果物

- 作業用draft ZIP
  `TrueSharp-7.1.0-beta2+compiler159-draft.zip` を
  別名で梱包した（beta2成果物は上書きしていない。
  MANIFEST照合済み、ELF除外）。
- beta2成果物ZIP（SHA-256 `56f0f3fb…fd95`）と
  rc64凍結ZIP（SHA-256 `95c88a35…6574`）は
  上書きせず不変を照合した。

## 残制限・残FAIL（正直に残す）

- 型検査網羅性未証明・注釈なし素通り・型証明不能
  `WS[]`／`tz_*` 最終値・保持上限超過（既知制限）。
- K04性能保証なし・他書体未測定・臨界集合完全性
  未証明。本弾の高速化は実測であり保証ではない。
- K06総命令数完走保証なし（保証外明文化済み）。
- K08義務矛盾不在未証明（感度確認の残りあり、拡大停止）。
- Lean未確認・未完、CFF/TTC/可変フォント未対応、
  DSIG暗号検証なし、Python 3.14以降・fontTools
  4.46未満未検証。
- 複数compose文のTH050未診断、TH068正確な競合
  名指しは中核の診断詳細拡張待ち、TH002再分類・
  高さセレクタ追加・文字列リテラル・tokens px値は
  仕様判断待ち。
- khmer例の実シェーパ・描画は未検証。床除算の
  二項専用尾は未寄せのまま。空値CLIオプションは
  パス取り消しとして現行利用があり判断待ち。
  篩の実インタプリタ実行・生成フォントの
  実ラスタライザ描画は未検証。
