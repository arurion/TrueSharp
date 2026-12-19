# コンパイラ第九弾 統合報告（2026-12-19）

ユーザーの明示承認（警告を承知でインストール・回帰・ZIP・push
を進める）を受けて統合した。GA・凍結・完了宣言ではない。
UNINTEGRATED 3件ほか既知残FAILは未解消（3件ともFAIL表示を
維持）。rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を統合前後で照合した。

## 3系統＋統合（Lean再生成・K08裁定確認）

1. **sdist PKG-INFO**（`reports/compiler11-pkginfo.md`）
   - 第八弾残FAIL「sdist `PKG-INFO` に `Requires-Dist` が無い」
     を修正。原因は宣言漏れではなく setuptools 68.1.2 の
     `write_pkg_file` が書かないこと（最小構成でも再現、
     legacy/PEP 517両経路同じ）。
   - `setup.py` に sdist サブクラスを追加し、リリースツリーの
     トップレベル／egg-info両 `PKG-INFO` へ、pyproject 宣言
     （単一の真実）から導出した不足分だけを冪等に挿入する。
     wheel `METADATA` と同じ2行（fonttools／tomli+マーカー）。
   - 新規 `test_compiler11_pkginfo.py` 21/21（両経路・重複なし・
     identity無傷・wheel再構築で二重化なし。陰性対照16/21で
     欠陥検出を確認）。MANIFEST.inへ追加。
   - 残FAIL: 将来版setuptools実物・extra経路・作業場egg-info
     単体は未検証／従来どおり。Python 3.10/3.11・tomli経路、
     fontTools中間版、ライセンス未宣言は不変。
2. **K04 censored追加解決**（`reports/compiler11-k04.md`）
   - Tangut 400件・Sazanami 800件の計1,200件を新規解決し、
     修正前後の stems/bars 全構成署名の変化0件（露出1,199件は
     両版実行、非露出1件は式から同一。打切り・エラー0件）。
     6書体累計21,819件で署名変化0件（分母はこの測定範囲のみ）。
   - censored は10,779件→9,579件（未開始固有輪郭9,469件＋
     重複参照先未測定110件）。Tangut 52.6%・Sazanami 53.3%まで。
   - 仕様・抽出実装は無編集。性能保証なし、K04完了とは
     主張しない。他書体・Noto CJK（CFF）未測定、rc64側同欠陥は
     記録のみ・無修正。
3. **K05到達定義**（`reports/compiler11-k05.md`）
   - 読出し位置ごとの到達定義（初期値・代入・呼出大域書込み・
     未知書込み）で値式を評価し、再代入局所（書込み前後）、
     分岐/ループ内局所、仮引数再代入、中間大域・tape経由
     （条件付き・呼出経由含む）、代替端点3〜4つの枝違い、
     ループ条件式の呼出副作用、`raw`／`tz_*` 本体の上書き後
     確定最終値・戻り値を最終値代替の選言制約で追跡する。
     呼出前スナップショットの型継承も注釈・当該文脈確定分へ
     制限した。生成バイト不変（代表5件ハッシュ固定）。
   - 新規 `modify/test_compiler11_k05.py` 41/41、
     `modify/test_compiler10_k05.py` は旧残FAIL 1件をTH104期待へ
     追随し39/39。仕様5.7.6.4・変更履歴15・modify-profile追随
     （MUST行数300・出現423は不変）。
   - 残FAIL: 未知書込みで上書きされ得る最終値、自己参照
     ループの代替入れ子上限（深さ2）、代替端点5つ以上・上限
     超過、再帰推移、枝違いコピーの過大近似、注釈なし素通り、
     `prep_call` 生値境界、raw asm内は不変。
4. **Lean生成表再生成・K08新規候補裁定（統合）**
   - 仕様編集（5.7.6.4・変更履歴15）を受け生成表2件を再生成し
     本体へ再syncした（生成器・syncの `--check` PASS）。条項526
     （must 326／mustNot 181／may 12／should 6／shouldNot 1）・
     曖昧形66（ambProhib 22）・本体13,136行はいずれも不変。
   - K08候補集合は全経路で裁定済み集合と完全一致し、新規候補
     0件のため再裁定は不要だった（K08テスト6本が候補ペア
     スナップショット逐語照合で緑）。確定矛盾0件の従来裁定は
     そのまま有効。オーバーフロー未裁定残件は本体1,685・
     曖昧形891ペアで不変。義務矛盾の不在は依然未証明。
   - `ga-lean/test_compiler10_lean_split.py` の本体ハッシュピンと
     GA報告冒頭ハッシュ4件（仕様・本体・normative71・
     semantic71）を現行実体へ追随した。Leanコンパイルは
     本統合では実施していない（生成表の差分は仕様ハッシュ行と
     5.7.6.4断片由来の行のみで、宣言数・衝突0は不変）。

## 統合回帰（逐次、全てexit 0、分母は各スイートのみ）

- test_cli 60/60（pkginfo系統で1回59/60だった分は統合で
  再確認し60/60）、test_compiler4 34/34、
  test_compiler5_refs 25/25、test_compiler5_fonts 26/26、
  test_outline_cli 38/38、test_compiler9_sdist 14/14、
  test_compiler11_pkginfo 21/21、
  test_compiler10_sdist_venv ネットワーク部32/32
  （素の別venvへ依存込み・build isolationありでインストールし
  fontTools 4.69.1解決、console script全12ケースが作業場CLIと
  バイト同一。初回は `/tmp` 容量不足で15/16となり、TMPDIRを
  作業場側へ切り替えて再実行し32/32）
- modify/test_modify 74/74、modify/test_integration4 38/38、
  modify/test_compiler11_k05 41/41、
  modify/test_compiler10_k05 39/39、
  modify/test_compiler8_k04k05 41/41、
  modify/test_compiler9_save_perf 34/34、
  modify/test_compiler8_cjk_perf 29/29、
  modify/test_compiler8_unintegrated 31/31
  （UNINTEGRATED FAIL行は意図どおり表示）
- K04: kit/patched/test_k04_round12 8/8、
  test_k04_round11 8/8、test_k04_extraction 23/23
- K08 6本 18/18・22/22・18/18・29/29・26/26・18/18、
  lean_split PASS（宣言899+46+98、衝突0）
- 受け入れハーネス PASS 31 / FAIL 0 / 全31件
  （他スイートと合算しない）

## 残FAIL

- UNINTEGRATED 3件、K04性能・censored 9,579件、
  K05未知書込み上書き・入れ子/端点上限・注釈なし素通り等、
  K08義務矛盾不在未証明・オーバーフロー残件1,685/891ペア。
- Lean本体全体単一ファイル未完、semantic71・本体部全体の
  4.15未実施、本統合でのLeanコンパイル未実施。
- sdist PKG-INFOの将来版setuptools・extra経路未検証、
  参照命令の自動書き換え未実装、CFF/可変フォント未対応、
  Python 3.10/3.11・tomli経路未検証、ライセンス未宣言。
- rc64凍結版は不変（記録のみの欠陥含む）。
