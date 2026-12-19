# コンパイラ第十弾 統合報告（2026-12-19）

3track（K04・K05・K08次帯）を統合した。GA・凍結・完了宣言
ではない。UNINTEGRATED 3件ほか既知残FAILは未解消（3件とも
FAIL表示を維持）。rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を統合前後で照合した。

## 3系統＋統合（Lean再生成・K08移動ペア裁定）

1. **K04 censored追加解決**（`reports/compiler12-k04.md`）
   - Tangut 487件・Sazanami 1,592件の計2,079件を新規解決し、
     修正前後の stems/bars 全構成署名の変化0件（露出2,078件は
     両版実行、非露出1件は式から同一。打切り・エラー0件。
     1回目は実行環境の約600秒上限でSIGTERM終了し、接頭辞
     ハッシュ・一意性を照合してresumeした経緯は同報告に記録）。
     6書体累計23,898件で署名変化0件（分母はこの測定範囲のみ）。
   - censored は9,579件→7,500件（未開始固有輪郭7,390件＋
     重複参照先未測定110件）。Tangut 59.6%・Sazanami 65.1%まで。
   - 仕様・抽出実装は無編集。性能保証なし、K04完了とは
     主張しない。他書体・Noto CJK（CFF）未測定、rc64側同欠陥は
     記録のみ・無修正。
2. **K05不動点代替・射影制約**（`reports/compiler12-k05.md`）
   - 代替入れ子上限超えを不動点代替（変換テンプレート集合の
     閉包）へ弱め、到達定義の循環は単調反復で不動点partを
     求める。代替端点は5つまで・可能性上限16,384へ拡張し、
     端点7つ以上の最終値選言は最大5端点への射影制約列で
     伝播する。未知書込み入力は自由partとして評価し、型が
     確定する後続書込みは追跡する。戻り値射影の誤拒否も修正。
     いずれも可能性集合の上位集合への弱化で、生成バイト不変
     （代表5件ハッシュ固定）。
   - 新規 `modify/test_compiler12_k05.py` 40/40、
     `modify/test_compiler11_k05.py` 41/41・
     `modify/test_compiler10_k05.py` 39/39（旧残FAIL計3件を
     TH104期待へ追随）。仕様5.7.6.4・変更履歴16・
     modify-profile追随（MUST行数300・出現423は不変）。
   - 残FAIL: 未知書込みが最終値として残る経路（意図的受理）、
     代替7つ以上の条件書込み等上限超過分、枝違いコピーの
     過大近似、注釈なし素通り、`prep_call` 生値境界、
     raw asm内は不変。
3. **K08オーバーフロー次帯裁定**（`reports/compiler12-k08.md`）
   - 残件のうち共有語df 9〜10の次帯（本体136・曖昧形57ペア、
     compiler11時点の仕様で）を全件裁定し確定矛盾0件
     （本体C11・S2・D123、曖昧形C8・D49）。テスト層のみの
     裁定で、生成器の帯（`SURFACE_BAND_DF_MAX=8`）は広げて
     いない。帯拡張の生成器取り込みは未実施のままである。
   - 残りdf>=11の残件と候補生成の外については何も主張せず、
     義務矛盾の不在は依然未証明。Leanコンパイルは本track・
     本統合とも未実施（生成器・syncの `--check` はPASS）。
4. **Lean生成表再生成・K08新規/移動ペア裁定（統合）**
   - K05仕様編集を受け生成表2件を再生成し本体へ再syncした
     （生成器・syncの `--check` PASS）。条項526
     （must 326／mustNot 181／may 12／should 6／shouldNot 1）・
     曖昧形66・本体13,136行はいずれも不変。仕様SHA-256は
     `49708444347c22a82f0f732ec6e31ceb2c1713a9a7024693f50b6086cc670bf4`、
     本体Leanは
     `8012f915afc41e6731f97705d7c88414776dee9324d11c52e812cccfefef29b7`。
   - ペア集合の移動はamb 62（5.7.6.4限界項）のセグメント拡張
     のみが原因で、本体側・弱/希少/強信号経路のペア集合は
     恒等で不変（旧仕様との機械diffで確認。amb 62に条件
     ファセットが付いたためcondクラス分布のみ移動）。
     曖昧形オーバーフローは+34ペア（全件amb 62関与）:
     multi 3件（条項32・161・497）がround11信号部分集合へ
     入り全件裁定（D、確定矛盾0件。既存の（62, 88）も共有語
     が1語増えた）、df9の1件（amb 62×条項110、共有語「以上」）
     が次帯へ入り裁定（D。次帯は本体136・曖昧形58ペア）、
     単一共有語df>=11の30件は未裁定残件へ入った。
     オーバーフロー未裁定残件は本体1,685・曖昧形922ペア
     （うち次帯136/58ペアはテスト層で裁定済みだが、生成
     ヘッダは残件に計数する。次帯を除く残りは1,549/864ペア）。
   - `ga-lean/test_compiler10_lean_split.py` の本体ハッシュ
     ピンとGA報告冒頭ハッシュ4件（仕様・本体・normative71・
     semantic71）を現行実体へ追随した。round10/11/12・
     compiler12のK08テストのピンも上記移動へ追随し全て緑。

## 統合回帰（逐次、全てexit 0、分母は各スイートのみ）

ログは `logs/compiler12-integration-regression.log`
（スクリプト同名 `.sh`、30スイート）。

- test_cli 60/60、test_compiler4 34/34、
  test_compiler5_refs 25/25、test_compiler5_fonts 26/26、
  test_outline_cli 38/38、test_compiler9_sdist 14/14、
  test_compiler11_pkginfo 21/21、
  test_compiler10_sdist_venv ネットワーク部32/32
  （素の別venvへ依存込み・build isolationありでインストールし
  console script全ケースが作業場CLIとバイト同一。
  TMPDIRは作業場側 `logs/tmp-venv` を使用）
- modify/test_modify 74/74、modify/test_integration4 38/38、
  modify/test_compiler12_k05 40/40、
  modify/test_compiler11_k05 41/41、
  modify/test_compiler10_k05 39/39、
  modify/test_compiler8_k04k05 41/41、
  modify/test_compiler9_save_perf 34/34、
  modify/test_compiler8_cjk_perf 29/29、
  modify/test_compiler8_unintegrated 31/31
  （UNINTEGRATED FAIL行は意図どおり表示）、
  modify/test_k05_modify_api 110/110
- K04: kit/patched/test_k04_round12 8/8、
  test_k04_round11 8/8、test_k04_extraction 23/23
- K08 7本 18/18・22/22・18/18・29/29・26/26・18/18・12/12、
  lean_split PASS（宣言899+46+98、衝突0）
- 受け入れハーネス PASS 31 / FAIL 0 / 全31件
  （他スイートと合算しない）

## 残FAIL

- UNINTEGRATED 3件、K04性能・censored 7,500件、
  K05未知書込み最終値・上限超過選言・注釈なし素通り等、
  K08義務矛盾不在未証明・オーバーフロー残件1,685/922ペア
  （次帯136/58ペアはテスト層裁定済み、生成器への帯拡張
  取り込みは未実施）。
- Lean本体全体単一ファイル未完、semantic71・本体部全体の
  4.15未実施、本統合でのLeanコンパイル未実施。
- sdist PKG-INFOの将来版setuptools・extra経路未検証、
  参照命令の自動書き換え未実装、CFF/可変フォント未対応、
  Python 3.10/3.11・tomli経路未検証、ライセンス未宣言。
- rc64凍結版は不変（記録のみの欠陥含む）。
