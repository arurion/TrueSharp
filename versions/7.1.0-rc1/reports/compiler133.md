# compiler133 統合報告（第百三十一弾・保守モード実使用改善と申し送り処理）

beta2宣言後の保守モード第4弾。能動的FAIL掘り
（K08感度拡大・敵対的オブジェクト上書き探索）は
再開せず、実使用検証・前弾申し送り処理・例と文書・
実測に基づく高速化を行った。4系統並行＋統合直列。
版番号は上げていない（7.1.0-beta2のまま）。
GA・凍結・完了宣言ではない。残FAIL・既知制限は
LIMITATIONS.mdのとおり残る。

## A 実使用検証（診断表示の改善）

必須3用途をcompiler130〜132とは別の実フォント・
実例（ライフゲームのグライダー＋DejaVu Sans Mono
「Q」輪郭借用、Liberation Sans Italic 小文字a/t/s、
FreeMono Bold M+w keep-append）で端から端まで
実行した。意味論のバグは踏まず、修正は全て
`diag_catalog.py` の診断表示である。

- TH002に失敗グリフ名を明示。
- TH014無言ケース（`Extremes.Leftmost`→`Left`、
  `.Inner`漏れShiftX、`HorizontalBar.Top`→Middle）。
- TH059単位サフィックス（`.funit`/`.pt`/`.pixels`
  →`.funits`/`.px`）、TH104 metrics advance・
  単位漏れの具体策。
- TH001他言語の癖第2弾（elif・三項演算子・`#`
  コメント・`1_000`・`glyph(H)`・prep内fn・
  `px(x)`・for-in・`**`・末尾カンマ等）、
  TH010/057/050/107の具体策。
- 新規 `test_compiler133_realuse_a.py` 45/45 PASS。
  正常入力7件の生成バイトは修正前後でSHA-256一致。

残課題（報告のみ）: TH002の診断位置自体の
不安定さは意味論側判断として申し送り。

## B 例／チュートリアル／FAQ

- 新規例1件＋輪郭JSON1件:
  `examples/round-O.tsharp`＋`examples/outline-O.json`
  （オーバーシュート＋カウンターを持つ2輪郭・24頂点
  の曲線字形Oを `Contour[i].Extremes.*.AlignToGrid()`
  で拘束。exit 0・警告なし、fontTools読み戻しで
  グリフ順・BBox・命令列34バイト・hmtx・cmap
  Format 4/12・全体チェックサムを確認）。
- 実測した診断挙動（BaselineのみTH004、H宣言下
  CapHeight TH004、外形のみTH002等）だけを
  examples/README・docs/examples.md・tutorial
  第2.7節・faqへ同期。MANIFEST.in／setup.py追随済み。
- ラスタライザ描画とModify／実書体での同拘束は
  未検証と明記した。

## C 性能（出力バイト同一の高速化）

`modify/modify_proto.py`・`modify/generate.py` の
結果不変な高速化（詳細は
`reports/compiler133-perf-c.md`）: 高速展開の
符号化種別分岐、`_check_glyph_compile` クラス側
判定の通常形再利用（同一性判定は弱めていない）、
loca区間判定・check_raw・輪郭maxp・cmap/post/
glyphOrder一括判定。入口間再検証の省略、弱い
ハッシュへの置換、同一性判定の等価化は不採用。

A/B実測（旧版・新版交互、各3回、中央値）:

| ワークロード | 旧版（中央値） | 新版（中央値） | 出力 |
|---|---:|---:|---|
| Modify DejaVu Sans「H」 | 1.481秒 | 1.298秒 | SHA同一 |
| Modify DejaVu capitals（4グリフ） | 1.412秒 | 1.216秒 | SHA同一 |
| Modify Sazanami 漢 Extremes | 4.056秒 | 3.576秒 | SHA同一 |
| Modify Sazanami 漢 セレクタ | 3.546秒 | 3.075秒 | SHA同一 |

中央値でおおむね11–14%の短縮。性能保証の宣言では
ない（実測値のみ）。
新規 `modify/test_compiler133_perf_c.py` 94/94 PASS。

## D 申し送り処理・CLI使い勝手

compiler132の申し送り3件＋未実施3件を全て実測し、
診断コード・意味論・終了コード・生成バイトを
変えずにCLI提示層で処理した（`truesharp.py`、
`cli_config.py`、docs/faq・cli-reference）。

- 空/prepのみソース成功時に「glyph宣言なし」警告
  （stderr／JSON `warnings`、exit 0）。
- Baseline.ShiftX TH002: Y拘束が別にあれば通る
  有効形のためTH014化は見送り、理由と対処を
  `注記:` 行・JSON `cli_note` で提示。
- Standalone space compute TH002: プレースホルダ
  輪郭の理由と対処を注記。
- 位置なしModify TH004: 帯域外候補が1件に定まる
  場合だけ帯域実測を付けるフォールバック。
- 拡張子警告を `.woff`/`.woff2`/`.ttc`/`.otc` へ
  拡大（exit 0、バイト不変）。
- 効いていない設定: 明示Standalone下の `[modify]`
  設定をキー名指しで警告（`auto` 下は無警告維持）。
- 新規 `test_compiler133_cli_d.py` 42/42 PASS。
  正常入力の生成バイトは不変。

残課題: TH002の2形の再分類は仕様判断待ち、
CLIフラグ側の無効指定は無警告のまま、位置なし
TH004は候補複数時に実測なし。

## 仕様変更履歴133について

追記していない。言語条項・診断コード・生成意味論
への変更はなく（診断文面・具体策、CLI警告・注記、
例・文書、バイト同一の高速化のみ）、仕様本文は
不触である。仕様SHA-256・MUST行300・条項527・
曖昧70は不変で、SHAピン・分母ピンの追随も不要。

## 統合回帰・受け入れ

- 統合回帰503スイート4並列（compiler132の500＋
  新規3: realuse_a／cli_d／perf_c）。結果は
  `logs/compiler133-integration-regression.log`。
- 受け入れは分母を分けて単独実行し
  **PASS 31 / FAIL 0 / 全31件**（分母は31件のみ、
  他スイートと合算しない）。

## 成果物

- 作業用draft ZIP
  `TrueSharp-7.1.0-beta2+compiler133-draft.zip` を
  別名で梱包した（beta2成果物は上書きしていない）。
- beta2成果物ZIPとrc64凍結ZIPは上書きせず
  不変を照合した。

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
- TH002診断位置の不安定さ・TH002 2形の再分類は
  仕様判断待ち、CLIフラグ側無効指定の警告、
  位置なしTH004候補複数時の実測は未実施。
- round-O例のラスタライザ描画・Modify実書体での
  同拘束は未検証。
