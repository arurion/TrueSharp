# compiler132 統合報告（第百三十弾・保守モード実使用改善と申し送り処理）

beta2宣言後の保守モード第3弾。能動的FAIL掘りはせず、
実使用検証で踏んだ摩擦・例と文書の不足・実測に基づく
高速化・前弾申し送りの処理を行った。4系統並行＋統合
直列。版番号は上げていない（7.1.0-beta2のまま）。
GA・凍結・完了宣言ではない。残FAIL・既知制限は
LIMITATIONS.mdのとおり残る。

## A 実使用検証（診断表示の改善）

必須3用途をcompiler130/131とは別の実フォント・実例
（Liberation Sans Bold／FreeSans、Rule 110セル・
オートマトン、小文字m/u/k、CLI直接のModify）で
端から端まで実行した。意味論のバグは踏まず、修正は
全て `diag_catalog.py` の診断表示である。

- unsafe配置形の明記（TH004/TH067具体策、TH007/
  TH047/TH048修正提案、配置を間違えたTH001）。
- 存在しないvoid型への誘導を是正（TH020/TH021の
  修正提案を「戻り値型の宣言自体を省略」に、TH051/
  TH021へ具体策）。
- TH104具体策（変位量はpx型、ConstrainToはトークン
  経由）、TH014で寸法と位置の区別、TH016で両側の
  引数個数を提示。
- did-you-mean候補拡張（組み込みセレクタ名、宣言済み
  グリフ名）、TH001の自然な書き間違い
  （`x++`、`and`/`or`/`not`、when帯の書き方、
  `tokens.stem` 小文字参照、tape初期値リスト、
  トップレベル `const`）へ正しい形の具体策。
- 新規 `test_compiler132_realuse_a.py` 29/29 PASS。
  正常入力9件の生成バイトは修正前後でSHA-256一致。

残課題（報告のみ）: 空ソース・prepだけのソースでも
成功し警告が無い、Baseline.ShiftXの軸不整合がTH002
になる、Standaloneのspace computeがTH002になる。
いずれもCLI/意味論側の判断のため本弾では直して
いない。

## B 例／チュートリアル／FAQ

- 新規例1件＋輪郭JSON1件:
  `examples/compose-acute.tsharp`＋
  `examples/outline-compose.json`（compiler131系統Eで
  修正されたcompose複合レコードとcmap AGLバインドの
  例。複合レコード・成分・展開後BBox・hmtx・maxp
  複合欄・cmap Format 4/12を読み戻し確認）。
- examples/README・docs/examples.md・tutorial
  （第2.6節「複合グリフと cmap」）・faq（composeの
  書き方と止まり方、cmapに入る名前、診断早見表へ
  TH028/TH063/TH040追加）の文書同期。文書に書いた
  挙動は全て実際に発火・読み戻しして確認した。
- MANIFEST.in／setup.pyへの追随（examples include行と
  EXAMPLESリストへ2件追加）は系統Bで実施済みで、
  統合回帰のsdistリンク整合（test_compiler9_sdist）
  を含め全スイートで確認した。
- AGL判定表がfontToolsの `AGL2UV`（586件）で
  AGL 2.0 `glyphlist.txt` との完全一致は未検証である
  こと、単一グリフ内複数compose文は「1グリフに1つ」
  という書き方だけを示し診断の有無は主張していない
  ことをFAQに明記した。

## C 性能（出力バイト同一の高速化）

`modify/modify_proto.py`・`modify/generate.py` の
結果不変な高速化（詳細は
`reports/compiler132-perf-c.md`）: 高速展開と
再コンパイルの同一ループ化（内容ダイジェスト一致時
のみ保持結果を使用、書換え時は従来経路へ戻る）、
全グリフ検証の通常形短絡、maxp実態走査の単純生
グリフ・インライン化、bbox修復の寄せ、cmap/postの
寄せ、loca・グリフ順の一括判定。入口間の全グリフ
再検証の省略など意味論を変える案、同一性判定を
弱める案、弱いハッシュへの置換は採用していない。

A/B実測（旧版・新版交互、各3回、プロセス内壁時計）:

| ワークロード | 旧版（中央値） | 新版（中央値） | 出力 |
|---|---:|---:|---|
| Modify DejaVu Sans「H」 | 1.649秒 | 1.451秒 | SHA同一 |
| Modify DejaVu capitals（4グリフ） | 1.578秒 | 1.407秒 | SHA同一 |
| Modify Sazanami 漢 Extremes | 4.539秒 | 4.041秒 | SHA同一 |
| Modify Sazanami 漢 セレクタ | 4.008秒 | 3.496秒 | SHA同一 |

中央値でおおむね11–13%の短縮。性能保証の宣言では
ない（実測値のみ）。CJK全量Modifyが数秒級である点と
セレクタ抽出に性能保証が無い点は不変。
新規 `modify/test_compiler132_perf_c.py` 61/61 PASS。

## D 申し送り処理・CLI使い勝手

compiler131の申し送り5件を処理した
（`truesharp.py`、docs/faq・cli-reference）。

- CapHeight/Baseline帯域外TH004に帯域値・実測座標を
  提示（テキスト `実測:` 行とJSON
  `diagnostics[].selector_band`。誤帰属防止付き）。
- 出力拡張子 `.otf` でTrueTypeバイトを書く場合の
  警告（実際に書いた場合のみ、終了コード0・生成
  バイト不変、JSONは `output_warning`）。
- `--list-references` の要約行（件数内訳・貼り付け
  可能エントリ数・総行数）とJSON件数フィールド。
- テキスト形式の `ignored_glyphs` 表示（成功時note、
  エラー時ignored/missing両注記）。
- faq/cli-referenceへのBOM・サマリ項目追記。
- 終了コード契約・診断コードは不変（新規コードなし）。
  新規 `test_compiler132_cli_d.py` 26/26 PASS。
  正常入力の生成バイトは不変。

申し送り（未実施）: 位置を持たないModify TH004には
帯域実測が付かない、`.woff`/`.woff2`/`.ttc` 等は
従来どおり無警告、効いていない設定への警告経路は
未実施のまま。

## 仕様変更履歴132について

追記していない。言語条項・診断コード・生成意味論への
変更はなく（診断文面・具体策と帯域実測提示、`.otf`
警告・要約行・注記というCLI提示、例・文書、バイト
同一の高速化のみ）、仕様本文は不触である。仕様
SHA-256 `03f55a18…07c0e`・MUST行300・条項527・
曖昧70は不変で、SHAピン・分母ピンの追随も不要だった。

## 統合回帰・受け入れ

- 統合回帰500スイート4並列（compiler131の497＋
  新規3: realuse_a／cli_d／perf_c）、500/500 exit 0、
  失敗0件。ログは
  `logs/compiler132-integration-regression.log`。
  期待緩和・旧期待追随なし。
- 受け入れは分母を分けて単独実行し
  **PASS 31 / FAIL 0 / 全31件**（分母は31件のみ、
  他スイートと合算しない）。
  ログは `logs/compiler132-acceptance.out`。

## 成果物

- 作業用draft ZIP
  `TrueSharp-7.1.0-beta2+compiler132-draft.zip` を
  別名で梱包した（beta2成果物は上書きしていない。
  詳細は梱包時の照合記録による）。
- beta2成果物ZIP（SHA-256
  `56f0f3fb02bfee417047c5cc112f96925558e96166621780c30a350a9344fd95`）
  とrc64凍結ZIP（SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`）
  は上書きせず不変を照合した。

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
- AGL表の完全一致未検証、複数compose文のTH050
  未診断、明示 `.notdef` の保持形。
- 診断・CLIの残課題（空ソース警告の要否、
  Baseline.ShiftX／space computeのTH002分類、
  位置なしModify TH004の帯域実測、`.woff` 等の
  拡張子警告、効いていない設定への警告経路）は
  未実施。
