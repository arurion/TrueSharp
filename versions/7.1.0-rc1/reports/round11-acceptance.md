# TrueSharp 7.1.0-rc1 round11 受け入れハーネス移植・実行報告

日付: 2026-12-19 (JST)
対象: round10 統合報告で「acceptanceハーネスは7.1作業場に単体では
無く、本統合では未実行」と記録された残件。rc64-revision 側の
31件受け入れを 7.1.0-rc1 作業場へ移植し、単一入口で実行可能に
して実行した。rc64凍結版は変更していない（凍結版ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
を作業前後で照合し不変）。仕様編集なし。GA・完了・凍結宣言は
していない。FAIL・未完は明記する。

## 移植内容

- 新規 `kit/harness/acceptance.py`: rc64-revision の
  `kit/harness/acceptance.py` の複写を基に、7.1 向けに冒頭説明と
  結果記録部だけを書き換えた。ケース登録（K01–K05・T01–T08・
  H01–H08・M01–M10 の31件）・判定基準・Modify 必須チェック名・
  AUDIT_FAIL / AUDIT_REF（いずれも空）・H01/H02 の再掲注記は
  rc64 版と同一であり、基準を緩めていない。
- パスはハーネス自身の位置から解決するため、7.1 作業場の
  `kit/patched/`・`modify/` に対して実行され、結果は
  `kit/results/acceptance.{json,md}`（新規）へ書かれる。
  依存ドライバ（`geo_test.py`・`pipe_check.py`・`stage2_cases.py`・
  `test_i06_i07_single_entry.py`・`gpos_test.py`・`tsdrive.py`・
  `modify/test_modify.py`）は 7.1 側に既に存在し、インターフェース
  変更は不要だった。
- `--only PREFIX` の部分実行は部分集合の分母だけを報告し、
  正規の31件結果を上書きしないようにした（rc64 版は部分実行でも
  結果ファイルを上書きしていた）。
- 結果 Markdown へ実行日時と「分母は本ハーネスの31件のみ。
  他スイートの件数を合算しない」旨を明記した。
- `README.md` へ単一入口と依存・制約を追記した。

単一入口（作業場ルートから）:

    python3 kit/harness/acceptance.py

## 実行結果（分母31件）

2026-12-19 04:54 JST に全31件を逐次実行した（ログ:
`logs/round11-acceptance.log`、結果: `kit/results/acceptance.md` /
`acceptance.json`）。

- **PASS 31 / PASS（参照モデル範囲） 0 / FAIL 0 / 全31件**
  （分母は本ハーネスの31件のみ。他スイートの件数は合算して
  いない。終了コード0）
- 内訳: kit K01–K05 の5件、turing T01–T08 の8件、hinting
  H01–H08 の8件、modify M01–M10 の10件がすべて PASS。
  H01/H02 は K05/K04 と同一実績の再掲であり、詳細欄に注記が
  ある（実績の水増しではない）。
- M01–M10 は `modify/test_modify.py` の1回実行（74/74 PASS、
  0 FAIL）から必須チェック名で対応付けたもので、各ケースの
  必須分は M01 9/9・M02 5/5・M03 8/8・M04 7/7・M05 1/1・
  M06 6/6・M07 9/9・M08 4/4・M09 5/5・M10 2/2 だった。
  74件は test_modify 自身の分母であり、31件見出しへは
  合算していない。
- T07/T08/H03–H06/H08 は単一入口 `compile_source` 経由の
  TrueSharp ソースとして生成し、両 FreeType ビルドで実行して
  PASS した。詳細数値の一部（K03 の 589、K04 の 1620/3240、
  T01 の call_nodes=623 等）が rc64 記録と一致するのは、
  seed 固定の決定論的ドライバと未変更の検査入力によるもので、
  実行対象のコンパイラ・Modify 実装は 7.1 側のものである。

## 依存と制約（正直な明記）

- 実行には `kit/patched/ftrun`・`ftrun2121`（FreeType 両ビルド）、
  K03 GPOS と M07 HarfBuzz チェックのための監査 venv
  （uharfbuzz）、M07 OTS チェックのための
  `kit/tools/ots-build/build/ots-sanitize`、`modify/test_modify.py`
  が使うシステムフォントが必要である。欠ければ該当ケースは
  FAIL として記録され、黙って飛ばされない。
- 梱包ZIPは ELF バイナリを除外するため、ZIP単体のツリーでは
  本ハーネスを PASS まで実行できない（STATUS の同梱・除外記録
  どおり）。
- 本結果は31件の受け入れケースについての記録であり、
  GA・凍結・完了の宣言ではない。UNINTEGRATED 3件は FAIL 表示の
  まま残り（下記回帰でも継続を確認）、K04/K05/K06/K08 の残FAIL
  （臨界集合完全性の未証明・性能保証なし、注釈・アンカー無し
  直接API単位不一致の素通り、TH238 が警告であり完走保証でない
  こと、義務矛盾不在の未証明、GPOS 件数差、未再現2行、
  ネイティブIA32実機未確認等）は STATUS.md /
  `reports/round10.md` の記録どおり解消していない。

## 関連回帰（逐次実行、31件とは別分母）

ハーネスが依存するドライバと UNINTEGRATED 表示を中心に8本を
逐次実行した（ログ: `logs/round11-acceptance-regression.log`。
件数は各スイート自身の分母であり、31件見出しへ合算しない）。

- `kit/patched/test_i06_i07_single_entry.py` 7/7 PASS
- `kit/patched/test_fullpath.py` 39/39・`test_fullpath2.py`
  50/50・`test_fullpath3.py` 43/43 PASS（いずれも末尾に
  UNINTEGRATED FAIL 行3件を表示する従来形式）
- `kit/patched/test_unintegrated.py` 終了コード0
  （UNINTEGRATED FAIL 行3件表示継続）
- `kit/patched/test_geometry_typing.py` 51/51 PASS
  （UNINTEGRATED FAIL 行3件表示継続）
- `modify/test_modify.py` 74/74 PASS、0 FAIL
- `modify/test_round8_fullpath_modify_entry.py` は初回実行時に
  `modify/storage_plan.py` の `NameError: _ml_fx` で終了コード1
  だった。同ファイルは回帰実行中（2026-12-18 19:55 UTC）に
  並行作業で更新されており、編集が落ち着いた後の再実行では
  27/27 PASS（UNINTEGRATED FAIL 行表示継続）だった。初回の
  失敗もログに残してある。本移植では `storage_plan.py` に
  触れていない。

上記以外の kit/modify/ga-lean 全回帰は本 round では再実行して
おらず、round10 統合回帰の記録を正とする。

## 残FAILまとめ

- 受け入れ31件自体は FAIL 0 だったが、これは31ケースの範囲の
  主張である。UNINTEGRATED 3件（型検査網羅性・直接API注釈なし
  素通り、stab select=All 上限超過時の完走不可、Modify 表合成の
  実装が `modify/` に残ること）は FAIL 表示のままである。
- K04/K05/K06/K08 の残FAILは上記のとおり未解消であり、
  本ハーネスの PASS はそれらを閉じない。
- ZIP単体では依存 ELF が無く本ハーネスを実行できない。
- GA・完了・凍結の宣言はしない。
