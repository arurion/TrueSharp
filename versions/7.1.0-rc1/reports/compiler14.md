# コンパイラ第十二弾 統合報告（2026-12-20）

2track（K04 pending/censored・K08次帯）を統合した。GA・凍結・
完了宣言ではない。UNINTEGRATED 3件ほか既知残FAILは未解消
（3件ともFAIL表示を維持）。rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を統合前後で照合した。仕様本文・抽出実装は本弾では
無編集である。

## 2系統

1. **K04 pending行き止まり修正＋censored追加解決**
   （`reports/compiler14-k04.md`）
   - compiler13で記録のみだった重複pending 110件（55組の
     相互参照ペア）の行き止まりを、測定スクリプト
     `logs/round12_k04_measure.py` 側で修正した。
     `seen_outline` には解決済み記録の輪郭だけを入れ、
     解決済み記録も未記録グリフも無いpending重複グループは
     代表1件（最小gid）をタスクへ戻す。データは追記のみで、
     数え方は「(font,gid)ごとに最後の行＝有効記録」へ変更
     （変更前データで新集計が旧数値を再現することを確認済み）。
     仕様・抽出実装の欠陥ではなく、rc64凍結版にも関係しない。
   - 継続測定1回（2並行・バッチ60・30秒ガード・予算440秒、
     実壁時計458秒）で新規解決2,035グリフ（Tangut 402、
     Sazanami 1,633＝新規1,523＋pending解消110）。pendingは
     110件→0件。修正前後の stems/bars 全構成署名の変化0件
     （露出1,977件は両版実行、非露出3件、繰越し55件。
     打切り・エラー・unknown 0件）。6書体累計27,133件で
     署名変化0件（分母はこの測定範囲のみ）。
   - censored は6,300件→4,265件（全件未開始の固有輪郭。
     Tangut 2,140／Sazanami 2,125）。累計被覆は Tangut
     4,753/6,893（69.0%）・Sazanami 11,400/13,525（84.3%）。
     性能保証なし、K04完了とは主張しない。他書体・
     Noto CJK（CFF）未測定、rc64側同欠陥は記録のみ・無修正。
2. **K08オーバーフロー次帯 df13〜14 裁定**
   （`reports/compiler14-k08.md`）
   - 残件のうち共有語df 13〜14の次帯（本体65・曖昧形26ペア、
     現行仕様SHA-256 `34b1017c…fa72c` で再計算）を全件裁定し
     確定矛盾0件（本体D65、曖昧形S1・D25）。テスト層のみの
     裁定で、生成器の帯（`SURFACE_BAND_DF_MAX=8`）は
     広げていない。帯拡張の生成器取り込みは未実施のまま。
   - 残件分割: 1,685/921 = df9〜10 136/57 + df11〜12
     101/54 + df13〜14 65/26 + 残りdf>=15 1,383/784
     （未裁定）。テスト層裁定済み合計は本体302・曖昧形137
     だが、生成ヘッダは依然1,685/921をUNADJUDICATED残件
     として計数する。義務矛盾の不在は依然未証明。
     Leanコンパイルは本track・本統合とも未実施
     （生成器・syncの `--check` は回帰内でPASS）。
     次帯見込みはdf15〜16 本体76・曖昧形22ペア。

## 統合回帰（逐次、全てexit 0、分母は各スイートのみ）

ログは `logs/compiler14-integration-regression.log`
（スクリプト同名 `.sh`、32スイート＋acceptance）。
初回実行ではスクリプト生成時の置換ミスで
`modify/test_compiler13_k05.py` が不在rc=2となり
`ga-lean/test_compiler13_k08.py` が未実行だったため、
スクリプトを修正し不足2本を個別再実行して両方exit 0を
確認した（ログ末尾に注記）。

- test_cli 60/60、test_compiler4 34/34、
  test_compiler5_refs 25/25、test_compiler5_fonts 26/26、
  test_outline_cli 38/38、test_compiler9_sdist 14/14、
  test_compiler11_pkginfo 21/21、
  test_compiler10_sdist_venv ネットワーク部32/32
  （素の別venvへ依存込み・build isolationありでインストールし
  console script全ケースが作業場CLIとバイト同一。
  TMPDIRは作業場側 `logs/tmp-venv` を使用）
- modify/test_modify 74/74、modify/test_integration4 38/38、
  modify/test_compiler13_k05 45/45（個別再実行）、
  modify/test_compiler12_k05 40/40、
  modify/test_compiler11_k05 41/41、
  modify/test_compiler10_k05 39/39、
  modify/test_compiler8_k04k05 41/41、
  modify/test_compiler9_save_perf 34/34、
  modify/test_compiler8_cjk_perf 29/29、
  modify/test_compiler8_unintegrated 31/31
  （UNINTEGRATED FAIL行は意図どおり表示）、
  modify/test_k05_modify_api 110/110
- K04: kit/patched/test_k04_round12 15/15
  （有効記録基準へ追随、行き止まり検出・代表選択の合成検査
  5件追加）、test_k04_round11 8/8、test_k04_extraction 23/23
- K08 9本 18/18・22/22・18/18・29/29・26/26・18/18・
  12/12・12/12（compiler13、個別再実行）・12/12
  （compiler14 df13〜14）、lean_split PASS（宣言899+46+98、
  衝突0）
- 受け入れハーネス PASS 31 / FAIL 0 / 全31件
  （他スイートと合算しない）

## 残FAIL

- UNINTEGRATED 3件、K04性能・censored 4,265件
  （pending行き止まりは解消したが全グリフ未測定。
  他書体・Noto CJK未測定）、K05未知書込み最終値・射影上限を
  超える横断集合・注釈なし素通り等（本弾では無変更）、
  K08義務矛盾不在未証明・オーバーフロー残件1,685/921ペア
  （df9〜10帯136/57・df11〜12帯101/54・df13〜14帯65/26は
  テスト層裁定済み、生成器への帯拡張取り込みは未実施）。
- Lean本体全体単一ファイル未完、semantic71・本体部全体の
  4.15未実施、本統合でのLeanコンパイル未実施。
- sdist PKG-INFOの将来版setuptools・extra経路未検証、
  参照命令の自動書き換え未実装、CFF/可変フォント未対応、
  Python 3.10/3.11・tomli経路未検証、ライセンス未宣言。
- rc64凍結版は不変（記録のみの欠陥含む）。
