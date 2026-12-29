# 第百七十五弾（compiler177）統合報告

正式完成Track第0段階「契約と方針の固定」。
2026-12-30に本人が正式完成基準（Gemini Helium判断
「修正して採用」）を採用し、保守モード改善弾から
切り替えた。基準は `docs/formal-completion-criteria.md`
（修正条項優先）、判断記録は
`reports/gemini-formal-completion-2026-12-30.md`、
第0段階の決定記録は
`docs/formal-completion-decisions.md`。
生成意味論・受理範囲は本弾では変更していない。
版番号は7.1.0-beta2のまま、正式完成・GA・凍結の
宣言ではない。

## 決定事項（4系統並行＋統合直列）

- A F1・版番号・F8・F6: 対応範囲を現行（単一glyf／
  CLI `.tsharp`・`.trs`／Standalone UPEM 2048）に限定し、
  判断項目はすべて対応外・拒否で確定。敵対的Python
  オブジェクト上書き・ランタイム改ざんは信頼境界外。
  正式版の版番号は **`7.1.0`** と決定（`1.0.0` へ
  落とさない。安定版7.xが無くbetaは互換保証なし、
  予定する引き締めは未文書化受理・仕様違反受理・
  既知素通りの閉鎖であり文書化機能の削除ではない。
  条件を外れたらRC前に `8.0.0` へ見直す）。
  F8は Python 3.10〜3.12・fontTools 4.46.0〜4.69.1
  実測点を主張範囲とし、検証6組合せに限定
  （3.13は第2段階実測後に判断）。
  F6は K08義務矛盾不在を主張せず明記、Leanは
  非保証参考資産として隔離・凍結（`ga-lean/README.md`）。
  文書と実装の食い違い8件（うち実挙動2件:
  カラー/SVG一律拒否表記、複数compose受理）を発見。
  詳細は `reports/compiler177-a.md`。
- B F2判断待ち8件: 高さセレクタ・文字列リテラルは
  追加しない。複数composeは仕様どおり `TH050` 化、
  TH068は真の競合相手を名指し、床除算尾は表示のみ
  実装で決着。空値CLI・TH002・tokens px値は現行
  規範化。beta2で通っていた入力が落ちるのは
  複数composeだけ（1文統合で生成バイト同一を実測）。
  実装は次弾。詳細は `reports/compiler177-b.md`。
- C F3棚卸し: 台帳総数21件。公開経路11件
  （診断なし受理の再現3件、診断化け・振分け4件、
  文書・裁定2件、網羅性未証明1件、再現なし1件）、
  内部APIのみ10件（信頼境界外）。公開経路で型不一致が
  黙って通る既知形は残っていない。方針は、ソース内
  asmはunsafe境界として明記、`strict_types` は
  既定化しない、診断化け4件は凍結前に第1段階で是正。
  F3全体で1〜2弾級の見込み（見積もり）。
  詳細は `reports/compiler177-c.md`。
- D 文書取り込み: 基準文書を
  `docs/formal-completion-criteria.md` として取り込み
  （「1.0」→「正式版」読み替え等、改変は最小限）、
  README参照1行、MANIFEST追加。新規47/47。
  詳細は `reports/compiler177-d.md`。
- 統合時、決定記録
  `docs/formal-completion-decisions.md` を新設し、
  カラー/SVG表記を実態（テーブル保持、カラーグリフ
  幾何操作は対象外）へ README・LIMITATIONS・
  release-notes で是正、STATUS冒頭に現状の正への
  案内を追記、release-notes未決定事項と
  LIMITATIONS配布表記を事実へ是正。新規31/31。

## 統合検証

- 統合回帰677スイート（compiler176の675＋新規2。
  ga-lean 290＋本体387で分母分離、realuse_a系は直列）
  全exit 0。結果は
  `logs/compiler177-integration-regression.log`。
- 受け入れは分母を分けて単独実行し
  **PASS 31 / FAIL 0 / 全31件**（分母は31件のみ）。
  ログは `logs/compiler177-acceptance.out`。
- 仕様SHA-256不変
  （`03f55a189cb5d2aa86985ab033fb67e23ca715b800fe82a479302cbec2707c0e`、
  変更履歴177追記なし、言語条項変更なし）。
- beta2成果物ZIP（`56f0f3fb…fd95`）とrc64凍結ZIP
  （`95c88a35…6574`）は不変照合済み。

## 成果物

- draft ZIP `TrueSharp-7.1.0-beta2+compiler177-draft.zip`
  （1,905エントリ、MANIFEST 1,904/1,904、ELF 0件）。
- 統合報告 `TrueSharp-7.1-統合報告.md` 更新、
  スナップショット作成済み。

## 残FAIL・既知制限（正直に残す）

- 型検査網羅性未証明、K04性能保証なし、K06総命令数
  完走保証なし、K08義務矛盾不在未証明、Lean未完
  （隔離・凍結し主張対象外）、CFF/TTC/可変フォント
  未対応等は `LIMITATIONS.md` のとおり。
- F2決定の実装（複数compose TH050化等）とF3診断化け
  是正は未実施で、第1段階の作業である。
- pyprojectの依存上限とF8主張範囲の一致は第2段階。
- 正式完成・GA・凍結の宣言はまだ行っていない。
