# compiler130 統合報告（第百二十八弾・保守モード実使用改善）

beta2宣言後の保守モード第1弾。能動的FAIL掘りはせず、
実使用検証で踏んだ摩擦・例と文書の不足・実測に基づく
高速化だけを4系統並行＋統合直列で扱った。版番号は
上げていない（7.1.0-beta2のまま）。GA・凍結・完了宣言
ではない。残FAIL・既知制限はLIMITATIONS.mdのとおり残る。

## A 実使用検証（Modify診断の位置復元）

必須3用途（チューリング完全な遊び・ヒンティング容易化・
既存フォント改造）を実フォントで端から端まで実行し、
摩擦は意味論でなく診断表示にあった。Modify経路の
ソース診断が全て `ソース診断 THxxx (pos=N)` に潰れ、
行・列・キャレット・文脈ヒントが無かった。

- `truesharp.py`: Modify診断のバイトオフセットを復元し、
  standalone経路と同じ file:line:column＋キャレット＋
  文脈ヒント表示にした。JSON要約にも line/column を
  載せ、detail は従来文面のまま（機械利用者不変）。
  未知の長オプションへ did-you-mean を付加（近い候補が
  ある場合のみ、それ以外は従来とバイト同一）。
- `diag_catalog.py`: TH001（予約語を名前使用）、TH011
  （仮引数とprepグローバルの衝突）、TH002（不足軸の
  明示）、TH070（unitsPerEm・輪郭JSON・post名等の
  文脈ヒント）、TH071（列位置から宣言グリフ名を特定）
  の具体策を追加。
- 新規 `test_compiler130_realuse_a.py` 17/17 PASS。
  正常入力の生成バイトは不変。

## B 例／チュートリアル

- 新規例3件: `examples/turing-sieve.trs`（素数篩）、
  `examples/hint-ppem.tsharp`（ppem帯域ヒンティング）、
  `examples/modify-capitals.tsharp`（大文字Modify）。
- examples/README・docs/examples.md・tutorial等の文書同期。
- 統合担当が申し送りを追随: `MANIFEST.in` のexamples
  include行と `setup.py` のEXAMPLESリストへ3例を追加。
  sdistリンク整合（test_compiler9_sdist 14/14）で確認。

## C 性能（出力バイト同一の高速化）

`modify/modify_proto.py` の結果不変な4件
（詳細は `reports/compiler130-perf-c.md`）:
`_check_glyph_compile` のクラス側判定の呼出内保持、
`_collect_orphan_references` のblocked集合の件数化、
保持コード走査の内容アドレス保持、
`_fast_compile_coordinates` の点ループ。

A/B実測（旧版・新版交互、各3回、プロセス内壁時計）:

| ワークロード | 旧版 | 新版 | 出力 |
|---|---:|---:|---|
| Modify DejaVu Sans「H」 | 3.06–3.11秒 | 1.82–1.86秒 | SHA同一 |
| Modify Sazanami 漢 Extremes | 6.23–6.34秒 | 4.74–4.87秒 | SHA同一 |
| Modify Sazanami 漢 セレクタ | 6.25–6.42秒 | 4.81–4.96秒 | SHA同一 |

性能保証の宣言ではない（実測値のみ）。CJK全量Modifyが
数秒級である点とセレクタ抽出に性能保証が無い点は不変。
新規 `modify/test_compiler130_perf_c.py` 20/20 PASS。

## D ドキュメント

- `docs/faq.md` 新規（344行）: 終了コードでの切り分け、
  意図しない設定ファイルの判別、Modifyの安全な手順
  （原本入力・keep-append非冪等）、よくあるエラー対処。
- README・cli-reference補完（`-o`省略時の出力先と
  上書き挙動、faqへの導線）。MANIFEST.inへfaq追加済み。

## 仕様変更履歴130について

追記していない。言語条項・診断コード・生成意味論への
変更はなく（診断表示・文脈ヒント・例・文書・バイト同一
の高速化のみ）、仕様本文は不触である。仕様SHA-256
`03f55a18…`・MUST行300・条項527・曖昧70は不変で、
SHAピン・分母ピンの追随も不要だった。

## 統合回帰・受け入れ

- 統合回帰493スイート4並列（compiler129の491＋新規2）、
  **全exit 0・失敗0**。期待緩和なし。
  ログは `logs/compiler130-integration-regression.log`。
- 受け入れは分母を分けて単独実行し
  **PASS 31 / FAIL 0 / 全31件**（分母は31件のみ、
  他スイートと合算しない）。
  ログは `logs/compiler130-acceptance.out`。

## 成果物

- 作業用draft ZIP
  `TrueSharp-7.1.0-beta2+compiler130-draft.zip` を別名で
  梱包した（beta2成果物は上書きしていない）。
- beta2成果物ZIP（SHA-256
  `56f0f3fb02bfee417047c5cc112f96925558e96166621780c30a350a9344fd95`）
  とrc64凍結ZIP（SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`）
  は上書きせず不変を照合した。

## 残制限・残FAIL（正直に残す）

- 型検査網羅性未証明・注釈なし素通り・型証明不能
  `WS[]`／`tz_*` 最終値・保持上限超過（既知制限）。
- K04性能保証なし・他書体未測定・臨界集合完全性未証明。
  本弾の高速化は実測であり保証ではない。
- K06総命令数完走保証なし（保証外明文化済み）。
- K08義務矛盾不在未証明（感度確認の残りあり、拡大停止）。
- Lean未確認・未完、CFF/TTC/可変フォント未対応、
  DSIG暗号検証なし、Python 3.14以降・fontTools 4.46未満
  未検証。
- 実体の `__module__/__qualname__` を同一オブジェクトの
  まま呼出途中で書き換える形は既存の残FAILの範囲
  （系統C報告参照）。
