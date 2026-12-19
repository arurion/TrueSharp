# コンパイラ第十一弾 統合報告（2026-12-20）

3track（K04・K05・K08次帯）を統合した。GA・凍結・完了宣言
ではない。UNINTEGRATED 3件ほか既知残FAILは未解消（3件とも
FAIL表示を維持）。rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を統合前後で照合した。

## 3系統＋統合（Lean再生成・K08移動ペア裁定）

1. **K04 censored追加解決**（`reports/compiler13-k04.md`）
   - Tangut 240件・Sazanami 960件の計1,200件を新規解決し、
     修正前後の stems/bars 全構成署名の変化0件（露出1,198件は
     両版実行、非露出2件は式から同一。打切り・エラー0件）。
     6書体累計25,098件で署名変化0件（分母はこの測定範囲のみ）。
   - censored は7,500件→6,300件（未開始固有輪郭6,190件＋
     重複参照先未測定110件）。Tangut 63.1%・Sazanami 72.2%まで。
   - 重複pending 110件は同一輪郭55組の相互参照ペアで、
     現行resumeではどちらも抽出タスクに戻らない行き止まりで
     あることを確認した。測定スクリプト側の欠陥であり、
     数え方の変更を伴う修正は本統合でも行わず記録のみ
     （110件は解決扱いにせずcensoredのまま数える）。
     仕様・抽出実装は無編集。性能保証なし、K04完了とは
     主張しない。他書体・Noto CJK（CFF）未測定、rc64側同欠陥は
     記録のみ・無修正。
2. **K05上限超過選言の射影弱化**（`reports/compiler13-k05.md`）
   - 和集合・結合・シグネチャ代入・局所制約射影が端点数・
     可能性数・作業量の上限を超える場合、関係を全て捨てず
     端点部分集合への射影へ弱め、最終値選言の全部分集合構築が
     作業量上限を超える場合は最大6端点の選択射影制約列へ
     弱めて伝播する。いずれも可能性集合の上位集合への弱化で
     誤拒否しない方向の近似であり、生成バイト不変
     （代表6件ハッシュ固定）。
   - 新規 `modify/test_compiler13_k05.py` 45/45、
     `modify/test_compiler12_k05.py` は旧残FAIL 1件をTH104期待へ
     追随して40/40。仕様5.7.6.4・変更履歴17・modify-profile
     追随（MUST行数300・出現423は不変）。
   - 残FAIL: 未知書込みが最終値として残る経路（意図的受理）、
     互いに素な枝の横断集合が射影上限を超える形等射影で
     弱めた範囲を超える分、枝違いコピーの過大近似、
     注釈なし素通り、`prep_call` 生値境界、raw asm内は不変。
3. **K08オーバーフロー次帯裁定**（`reports/compiler13-k08.md`）
   - 残件のうち共有語df 11〜12の次帯（本体101・曖昧形54ペア、
     compiler12時点の仕様で）を全件裁定し確定矛盾0件
     （本体C8・D93、曖昧形C1・D53）。テスト層のみの裁定で、
     生成器の帯（`SURFACE_BAND_DF_MAX=8`）は広げていない。
     帯拡張の生成器取り込みは未実施のままである。
   - 残りdf>=13の残件1,448/810ペアと候補生成の外については
     何も主張せず、義務矛盾の不在は依然未証明。Leanコンパイルは
     本track・本統合とも未実施（生成器・syncの `--check` はPASS）。
4. **Lean生成表再生成・K08新規/移動ペア裁定（統合）**
   - K05仕様編集を受け生成表2件を再生成し本体へ再syncした
     （生成器・syncの `--check` PASS）。条項526
     （must 326／mustNot 181／may 12／should 6／shouldNot 1）・
     曖昧形66・本体13,136行はいずれも不変。仕様SHA-256は
     `34b1017c8cc5ba7cece6e4362a018ef173cc20b79050e1269fcc1dcdb20fa72c`、
     本体Leanは
     `05b382a2918dc946debcf49af33300abcc3542262846950a1dce14f9650c6da4`、
     normative71は
     `d47d933704b089c1854a2766cf1a498214fc4910a19b0ab5cbd191d28f6d6ca6`、
     semantic71は
     `5969ca1d26c5526604a29ff2cf2892e078be369c7f115406ca713bcfe27e19e9`。
   - 統合時の仕様微修正1件: 5.7.6.4限界項の括弧内
     「射影で弱めた範囲を超える分。互いに素な枝が多く…」の
     句点を、セグメント抽出が括弧内で切断されamb 62後半が
     候補生成から落ちる（弱汎用−36・弱表層−1・信号部分集合−6
     ペアが裁定被覆から人工的に消える）ため、読点へ変えた。
     意味は不変であり、切断したままピンを追随させることは
     しなかった。
   - ペア集合の移動はamb 62限界項の書換えのみが原因で、
     旧仕様（compiler12統合時点）との機械diffにより全経路で
     新規ペア0件、本体側・弱/希少/強信号経路のペア集合は
     恒等で不変を確認した。amb 62が「以上」を含まなくなった
     ため曖昧形オーバーフローは1148→1147ペア: df9帯の
     （62, 110）が脱落し（df9〜10帯は本体136・曖昧形57ペア、
     compiler12テストのgroup 62項を理由付きで除去）、
     （62, 497）は共有語が3語→2語（「場合」「範囲」）に
     減っても信号部分集合に残り、既存裁定（D）がそのまま
     効く。移動ペアに確定矛盾は無い（新規0件）。
     オーバーフロー未裁定残件は本体1,685・曖昧形921ペア
     （うちdf9〜10帯136/57・df11〜12帯101/54ペアはテスト層で
     裁定済みだが、生成ヘッダは残件に計数する。両帯を除く
     残りは1,448/810ペア）。
   - `ga-lean/test_compiler10_lean_split.py` の本体ハッシュ
     ピンとGA報告冒頭ハッシュ4件（仕様・本体・normative71・
     semantic71）を現行実体へ追随した。round10/11/12・
     compiler12/13のK08テストのピンも上記移動へ理由付きで
     追随し全て緑。

## 統合回帰（逐次、全てexit 0、分母は各スイートのみ）

ログは `logs/compiler13-integration-regression.log`
（スクリプト同名 `.sh`、32スイート）。

- test_cli 60/60、test_compiler4 34/34、
  test_compiler5_refs 25/25、test_compiler5_fonts 26/26、
  test_outline_cli 38/38、test_compiler9_sdist 14/14、
  test_compiler11_pkginfo 21/21、
  test_compiler10_sdist_venv ネットワーク部32/32
  （素の別venvへ依存込み・build isolationありでインストールし
  console script全ケースが作業場CLIとバイト同一。
  TMPDIRは作業場側 `logs/tmp-venv` を使用）
- modify/test_modify 74/74、modify/test_integration4 38/38、
  modify/test_compiler13_k05 45/45、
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
- K08 8本 18/18・22/22・18/18・29/29・26/26・18/18・12/12・12/12、
  lean_split PASS（宣言899+46+98、衝突0）
- 受け入れハーネス PASS 31 / FAIL 0 / 全31件
  （他スイートと合算しない）

## 残FAIL

- UNINTEGRATED 3件、K04性能・censored 6,300件
  （うち110件は相互参照pendingの行き止まりで現行resumeでは
  解けない）、K05未知書込み最終値・射影上限を超える
  横断集合・注釈なし素通り等、K08義務矛盾不在未証明・
  オーバーフロー残件1,685/921ペア（df9〜10帯136/57・
  df11〜12帯101/54ペアはテスト層裁定済み、生成器への
  帯拡張取り込みは未実施）。
- Lean本体全体単一ファイル未完、semantic71・本体部全体の
  4.15未実施、本統合でのLeanコンパイル未実施。
- sdist PKG-INFOの将来版setuptools・extra経路未検証、
  参照命令の自動書き換え未実装、CFF/可変フォント未対応、
  Python 3.10/3.11・tomli経路未検証、ライセンス未宣言。
- rc64凍結版は不変（記録のみの欠陥含む）。
