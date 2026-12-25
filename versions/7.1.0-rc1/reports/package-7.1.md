# TrueSharp 7.1.0-rc1 現状ZIP 作成記録

日付: 2026-12-19 (JST、拡張子 .tsharp／.trs 両対応・再梱包)
GA宣言ではない。凍結でもない。未凍結ドラフトの現状スナップショット梱包。

## 成果物

- ZIP: `~/workspace/goals/truesharp-7-0-0-rc64/files/TrueSharp-7.1.0-rc1-draft.zip`
- サイズ: 2,515,531 bytes
- エントリ: 271件（同梱270件＋`MANIFEST.sha256`）
- ZIP SHA-256:
  `d87d99df55165e54a9e37462a6ce324e362fba2a2d21b5b1ff09c3f552aebe32`
- ZIP内ルート: `TrueSharp-7.1.0-rc1-draft/`
- 梱包スクリプト: `logs/package_compiler.py`
  （第二弾の新モジュール・packaging等を追加済み）

前回（2026-12-19、コンパイラ第二弾統合・再梱包）:
2,509,440 bytes、269エントリ、
SHA-256 `657ba3c07416c7b5ac471627981d7fd3d77c0e5b5d323cf8547b7b8903d73303`。
今回分には別venv実測報告（compiler3-venv.md）と拡張子
.tsharp／.trs 両対応（compiler4-extensions.md、test_cli 60/60）を含む。
今回の再梱包で上書きした。

本記録はZIP自身のハッシュを含むため、rc64前例どおりZIP外
（`reports/package-7.1.md`）に置き、同梱していない。

## 第二弾統合の要点（STATUS・reports/compiler2.md に明記）

- A Standalone輪郭入力（outline_input.py、test_outline_cli 38/38）
- B Modify replace静的証明による緩和（test_compiler2_replace 42/42。
  素の実フォント部分replaceは依然TH073）
- C 診断本文・hint92コード＋truesharp.toml設定（test_cli 56/56。
  `[[modify.glyphs]]` 未対応は残FAIL）
- D パッケージ配布（pyproject/setup.py/MANIFEST.in/packaging。
  wheel/sdistローカルビルド済みだが、**別venvインストール実測は
  実行リスクチェックのため明示承認待ちで未完了**。
  「パッケージとして動く」は未証明。外部公開なし）
- 統合時主要回帰は全てexit 0、受け入れ PASS 31 / FAIL 0 / 全31件
  （分母はハーネスの31件のみ）。UNINTEGRATED 3件ほか残FAILは不変。

## 同梱・除外

同梱: `README.md`、`STATUS.md`、`MANIFEST.sha256`、
`docs/TrueSharp-7.1.0-rc1-キックオフ.md`（goals files から）、
`truesharp.py`、`cli_config.py`、`diag_catalog.py`、
`outline_input.py`、`test_cli.py`、`test_outline_cli.py`、
`pyproject.toml`、`setup.py`、`MANIFEST.in`、`.gitignore`、
`examples/`、`spec/`、`ga-lean/`、`kit/`、`modify/`、
`packaging/`、`reports/`（本記録を除く）。

除外74件:

- `__pycache__/`・`*.pyc`: 64件
- 生成途中 `*.ttf`: `kit/patched/t_argorder.ttf` 1件
- ELFバイナリ8件: `kit/tools/ftruncnt/qemu-i386-static`、
  `kit/tools/ots-build/build/ots-sanitize`、
  `kit/patched/ftrun`・`ftrun2121`・`ftcmap`・`ftcmap2121`・
  `ftruncnt`・`ftruncnt32.elf`
- 本記録 `reports/package-7.1.md` 自体

秘密らしいファイル名（secret/credential/.env/鍵類）は同梱物に
無いことを機械確認した。バイナリ除外のため、qemu系・
FreeType実機系テストとacceptanceハーネスは本ZIP単体では
実行できない。

## 照合

- `MANIFEST.sha256`（270行）をZIP内実ファイルと照合し、
  不一致0件。ZIP内ELFバイナリ0件を機械確認。
- rc64凍結ZIP SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  不変を確認（作成前後とも一致）。

## 2026-12-19 コンパイラ第五弾 再梱包

- ZIP: 2,571,369 bytes、280エントリ（同梱279＋MANIFEST）、
  SHA-256 `9772a7f68535f4813454f5c8cf76e0167e09b8d8f9125b74c06ee360cfffd95b`
- MANIFEST 279/279照合一致、ELF 0件、secret-ish 0件。
- 内容: K08新規ペア裁定（round12 18/18）、参照自動列挙/オプトイン
  自動除去、CJK/可変フォント検証。統合報告 reports/compiler7.md。
- private arurion/TrueSharp main 039240e へpush済み。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-19 コンパイラ第六弾 再梱包

- ZIP: 2,640,232 bytes、293エントリ（同梱292＋MANIFEST）、
  SHA-256 `fe7d32fecec1e5a9244c750a1c1a10b2be8b5b6efec57c1d027070d228d798aa`
- MANIFEST 292/292照合一致、ELF 0件、secret-ish 0件。
  docs/（tutorial・cli-reference・examples・development＋
  キックオフ）と examples/README.md を同梱した。
  wheel allowlist（setup.py）と sdist MANIFEST.in には
  docsを入れない判断（実行物のみ方針維持）。
- 内容: CJK性能（Modify 11-12s→4.0-4.2s、出力SHA一致）、
  UNINTEGRATED 3件前進（strict_types・stab境界184・
  compile_entry_unified、FAIL表示維持）、K05必須値選言・
  K04 censored累計20,619件変化0・抽出入力検証TH070、docs整備、
  Lean生成表再生成・K08新規6件裁定（オーバーフロー残件
  1,685/891、Leanコンパイルは本環境で未検証）。
  統合報告 reports/compiler8.md、受け入れ PASS 31 / FAIL 0。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-19 コンパイラ第七弾 再梱包

- ZIP: 2,668,937 bytes、299エントリ（同梱298＋MANIFEST）、
  SHA-256 `08ac0d17daef74adcffc987bbbe5d16f7169135836391477173ca042f23c91b0`
- MANIFEST 298/298照合一致、ELF 0件、secret-ish 0件。
- 内容: Lean実コンパイル（生成表2件＋本体部は警告なし、
  本体全体単一ファイルは本環境OOMで未完）、sdist docs同梱
  （リンク51件解決、14/14）、保存高速化（バイト不変、
  Sazanami全量CPU約1.7倍、34/34）。統合報告
  reports/compiler9.md、受け入れ PASS 31 / FAIL 0。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-19 コンパイラ第八弾 再梱包

- ZIP: 2,719,446 bytes、308エントリ（同梱307＋MANIFEST）、
  SHA-256 `36384eff86b46a5e858e60005e1f182317f4cd1714ae964a7dc0f762d150a324`
- MANIFEST 307/307照合一致、ELF 0件、secret-ish 0件。
- 内容: sdist別venv実測とfontTools 4.69.1署名互換修正
  （32/32）、Lean分割検証強化（境界衝突0・スケルトン同居、
  本体全体単一ファイルは未完）、K05片枝等選言伝播（39/39）、
  K08新規72件裁定（確定矛盾0件、残件1,685/891不変）。
  統合報告 reports/compiler10.md、受け入れ PASS 31 / FAIL 0。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-19 コンパイラ第九弾 再梱包

- ZIP: 2,754,199 bytes、314エントリ（同梱313＋MANIFEST）、
  SHA-256 `8d05d0392e3e64ecc14c4ff3a3c116d6ebf9cc94ff5dfe161662fd770c1659ff`
- MANIFEST 313/313照合一致、ELF 0件、secret-ish 0件。
- 内容: sdist PKG-INFO Requires-Dist修正（21/21、別venv32/32）、
  K04 censored 1,200件追加解決（累計21,819件変化0、
  censored 9,579件残存）、K05到達定義（41/41、生成バイト不変）、
  Lean生成表再生成・K08新規候補0件（残件1,685/891不変）。
  統合報告 reports/compiler11.md、受け入れ PASS 31 / FAIL 0。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-19 コンパイラ第十弾 再梱包

- ZIP: 2,788,423 bytes、320エントリ（同梱319＋MANIFEST）、
  SHA-256 `c75bff58653ad3d77ea19f7e3b151baa02898cff02665977f9308438bd0d1744`
- MANIFEST 319/319照合一致、ELF 0件、secret-ish 0件。
- 内容: K04 censored 2,079件追加解決（累計23,898件変化0、
  censored 7,500件残存）、K05不動点代替・射影制約（40/40、
  生成バイト不変）、K08次帯df9〜10テスト層裁定（136/58、
  確定矛盾0件。生成器への帯拡張取り込みは未実施）、
  Lean生成表再生成・K08移動ペア裁定（残件1,685/922）。
  統合報告 reports/compiler12.md、統合回帰30スイート
  全てexit 0、受け入れ PASS 31 / FAIL 0。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-20 コンパイラ第十一弾 再梱包

- ZIP: 2,826,295 bytes、326エントリ（同梱325＋MANIFEST）、
  SHA-256 `c20505e00f1ae913f22e5e6500996d5a20055db9f98858e83e9ca2d2cb5d92d4`
- MANIFEST 325/325照合一致、ELF 0件、secret-ish 0件。
- 内容: K04 censored 1,200件追加解決（累計25,098件変化0、
  censored 6,300件残存。うち110件は55組相互参照pendingの
  行き止まりで記録のみ・無修正）、K05上限超過選言の射影弱化
  （45/45、生成バイト不変）、K08次帯df11〜12テスト層裁定
  （101/54、確定矛盾0件。生成器への帯拡張取り込みは未実施）、
  Lean生成表再生成・K08移動ペア裁定（新規0件、残件1,685/921）。
  統合報告 reports/compiler13.md、統合回帰32スイート
  全てexit 0、受け入れ PASS 31 / FAIL 0。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-20 コンパイラ第十二弾 再梱包

- ZIP: 2,847,801 bytes、330エントリ（同梱329＋MANIFEST）、
  SHA-256 `7e22847c71230df57605e6adcb7d1997a216770227699ea8678e9e81f135bd16`
- MANIFEST 329/329照合一致、ELF 0件、secret-ish 0件。
- 内容: K04 pending行き止まり修正＋censored追加解決
  （pending 110→0件、累計27,133件変化0、censored 4,265件
  残存、性能保証なし）、K08次帯df13〜14テスト層裁定
  （65/26、確定矛盾0件。生成器への帯拡張取り込みは未実施、
  残件1,685/921・df>=15の1,383/784未裁定）。
  統合報告 reports/compiler14.md、統合回帰32スイート＋
  acceptance全てexit 0、受け入れ PASS 31 / FAIL 0。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-20 コンパイラ第十三弾 再梱包

- ZIP: 2,867,276 bytes、334エントリ（同梱333＋MANIFEST）、
  SHA-256 `ac17aa555e70e655da9b9adcf083a6dc896559fe215d906308dc72ac707908ac`
- MANIFEST 333/333照合一致、ELF 0件。
- 内容: K04 censored継続（2,160件追加解決、累計29,293件
  変化0、censored 2,105件残存）、K08次帯df15〜16
  （76/22、確定矛盾0件、未裁定1,307/762）。
  統合報告 reports/compiler15.md、統合回帰33スイート＋
  compiler14-k08個別再実行全てexit 0、受け入れ PASS 31 / FAIL 0。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-20 コンパイラ第十四弾 再梱包

- ZIP: 2,889,174 bytes、338エントリ（同梱337＋MANIFEST）、
  SHA-256 `536eaed86cbfc64f44a415eff2465163232705598f91bb9b42ef8c5e56e9c716`
- MANIFEST 337/337照合一致、ELF 0件、secret-ish 0件。
- 内容: K04 censored残2,105件完走（累計31,398件変化0、
  Tangut/Sazanami censored 0件、他書体未測定・性能保証なし）、
  K08次帯df17〜18（162/30、確定矛盾0件、未裁定1,145/732、
  生成器帯拡張未取り込み）。
  統合報告 reports/compiler16.md、統合回帰33スイート＋
  compiler14/15-k08個別再実行全てexit 0、受け入れ PASS 31 / FAIL 0。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-20 コンパイラ第十五弾 再梱包

- ZIP: 2,920,812 bytes、343エントリ（同梱342＋MANIFEST）、
  SHA-256 `6f7d584308d683c13f0442a5c2e899171678169b7b57bdd598815fee28328853`
- MANIFEST 342/342照合一致、ELF 0件、secret-ish 0件。
- 内容: K05代替和集合形式で互いに素枝の横断集合を追跡
  （5・6枝条件書込み、7・8枝戻り値等32/32、生成バイト
  不変、上限超過形・未知書込み最終値・注釈なし素通り等は
  残FAIL）、K08次帯df19〜25（130/7、確定矛盾0件、
  未裁定1,015/725、生成器帯拡張未取り込み）、
  Lean生成表再生成・K08移動ペア（62, 91）裁定
  （残件1,685/922、テスト層裁定済み670/197）。
  統合報告 reports/compiler17.md、統合回帰37スイート
  全てexit 0、受け入れ PASS 31 / FAIL 0。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-20 コンパイラ第十六弾 再梱包

- ZIP: 2,948,960 bytes、348エントリ（同梱347＋MANIFEST）、
  SHA-256 `8b8df9c07eeb45f459f80c1e89151654a9c09c8d8a5cbee9886512b135a2afc2`
- MANIFEST 347/347照合一致、ELF 0件、secret-ish 0件。
- 内容: K05代替和集合保持上限の端点上限16→32拡張・
  枝違いコピー代替6〜32個の和集合形式化（41/41、生成
  バイト不変、保持上限超過形・未知書込み最終値・
  注釈なし素通り等は残FAIL）、K08次帯df26〜38
  （185/0、確定矛盾0件、未裁定830/725、生成器帯拡張
  未取り込み）、Lean生成表再生成・移動ペア0件確認
  （残件1,685/922不変、テスト層裁定済み855/197）。
  統合報告 reports/compiler18.md、統合回帰39スイート
  全てexit 0、受け入れ PASS 31 / FAIL 0。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-20 コンパイラ第十七弾 再梱包

- ZIP: 2,961,706 bytes、351エントリ（同梱350＋MANIFEST）、
  SHA-256 `a1d159e646c7ff8d88309886d4eb3db53a7a36da3350f598a37ec5eccfda76d1`
- MANIFEST 350/350照合一致、ELF 0件、secret-ish 0件。
- 内容: K08語単位転換「グリフ」語裁定（本体258・曖昧形157
  ペア、確定矛盾0件、未裁定は「場合」語572/568ペアのみ、
  生成器取り込み未実施）。統合報告 reports/compiler19.md、
  統合回帰40スイート全てexit 0、受け入れ PASS 31 / FAIL 0。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-20 コンパイラ第十八弾 再梱包

- ZIP: 2,987,814 bytes、356エントリ（同梱355＋MANIFEST）、
  SHA-256 `91d6587b2cf43ad344fc070a3c50d652cbdd5e792b5cc95498cdb385ee00ac51`
- MANIFEST 355/355照合一致、ELF 0件、secret-ish 0件。
- 内容: K08「場合」語572/568ペア裁定（確定矛盾0件、
  テスト層残件は尽きたが生成ヘッダ1,685/922計数のまま
  生成器取り込み未実施、義務矛盾不在未証明）、K05代替
  和集合端点上限32→64拡張（35/35、生成バイト不変、
  上限超え等は残FAIL）、Lean生成表再生成・移動ペア0件。
  統合報告 reports/compiler20.md、統合回帰42スイート
  （初回lean_splitピンstaleで1件FAIL、追随後個別緑）、
  受け入れ PASS 31 / FAIL 0。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-20 コンパイラ第十九弾 再梱包

- ZIP: 3,038,170 bytes、361エントリ（同梱360＋MANIFEST）、
  SHA-256 `ac03461df7798342916da03eb31cabb16a1cddcbccc994ad36c3238df3ac87a9`
- MANIFEST 360/360照合一致、ELF 0件、secret-ish 0件。
- 内容: K08生成器取り込み（裁定済み1,685/922を列挙化、
  生成ヘッダ残件0/0、semantic71単体Lean 4.22.0
  exit 0実測、義務矛盾不在未証明）、K05代替和集合
  上限64→128拡張（34/34、生成バイト不変、上限超え等
  は残FAIL）。統合報告 reports/compiler21.md、
  統合回帰44スイート全てexit 0、受け入れ PASS 31 / FAIL 0。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-20 コンパイラ第二十弾 再梱包

- ZIP: 3,064,172 bytes、366エントリ（同梱365＋MANIFEST）、
  SHA-256 `3e192ec1106b24c56b639cd2f683e2488641819c1c44946a04e47ed0647e5ae8`
- MANIFEST 365/365照合一致、ELF 0件、secret-ish 0件。
- 内容: K05代替和集合上限128→256拡張（30/30、生成
  バイト不変）、K08候補生成外同一行・共有なし層87/23
  全件裁定（確定矛盾0件スライス内、義務矛盾不在未証明）。
  統合報告 reports/compiler22.md、統合回帰46スイート
  全てexit 0（初回lean_splitピンstale追随後）、
  受け入れ PASS 31 / FAIL 0。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-20 コンパイラ第二十一弾 再梱包

- ZIP: 3,100,670 bytes、371エントリ（同梱370＋MANIFEST）、
  SHA-256 `24ea7b74fbe7c181e7ffb13880aae70b8f6fc6f802a0b0aab7f36ecbc5bdd25e`
- MANIFEST 370/370照合一致、ELF 0件、secret-ish 0件。
- 内容: K05 WS[]無しrawの未知書込み扱い解除・最終値
  追跡（33/33、生成バイト不変、保持上限256のまま）、
  K08候補生成外第二層67/85全件裁定（確定矛盾0件
  スライス内、Lean列挙・semantic71単体コンパイル済み、
  義務矛盾不在未証明）、曖昧索引+1シフトの同一性
  remapと計数ピン追随。統合報告 reports/compiler23.md、
  統合回帰48スイート全てexit 0、受け入れ PASS 31 / FAIL 0。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-20 コンパイラ第二十二弾 再梱包

- ZIP: 3,140,905 bytes、376エントリ（同梱375＋MANIFEST）、
  SHA-256 `849d1dc9376f5fc87c0d7bf5455a381dfd56852ebba5ca0d53731f3d27d77221`
- MANIFEST 375/375照合一致、ELF 0件、secret-ish 0件。
- 内容: K08ゲート外共有backtick本体841ペア全件裁定
  （確定矛盾0件スライス内、C69/D772、Lean列挙・
  semantic71単体コンパイル警告なし、義務矛盾不在
  未証明）、実フォント全書体スイープ（1,849＋別分母
  40件、内部エラー0件、適応型はglyf持ち1,844件
  全件PASS。スイープJSONはlogs/のみでZIP外）。
  統合報告 reports/compiler24.md、統合回帰50スイート
  全てexit 0、受け入れ PASS 31 / FAIL 0。
  private push `6c944e2`。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-20 コンパイラ第二十七弾 再梱包

- ZIP: 3,360,441 bytes、402エントリ（同梱401＋MANIFEST）、
  SHA-256 `c961a0e90731c85e3ff34ece67a34fe29db0f5358aef8182ebea7bd47d9df240`
- MANIFEST 401/401照合一致、ELF 0件、secret-ish 0件。
- 内容: K05 MayLeak表欠落是正（60/60）、K08 df12..16帯層
  主505/曖昧67全件裁定（24/24、確定矛盾0件スライス内、
  義務矛盾不在未証明）。統合報告 reports/compiler29.md、
  統合回帰60スイート全てexit 0、受け入れ PASS 31 / FAIL 0。
  private push `b60913b`。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-20 コンパイラ第二十八弾 再梱包

- ZIP: 3,409,710 bytes、407エントリ（同梱406＋MANIFEST）、
  SHA-256 `70eab088168875a82c12427e2a81d1b5302c68fe6fea7e845952eabcb0b5a006`
- MANIFEST 406/406照合一致、ELF 0件、secret-ish 0件。
- 内容: MayLeak過剰近似とasmブロック間状態の是正
  （52/52、exact MUL/DIV畳み込み統一・非exact TH115化・
  loop/ZP持ち越し）、K08 df17..18帯層
  主577/曖昧67全件裁定（26/26、確定矛盾0件スライス内、
  義務矛盾不在未証明）。統合報告 reports/compiler30.md、
  統合回帰62スイート全てexit 0、受け入れ PASS 31 / FAIL 0。
  private push `9c430fa`。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-20 コンパイラ第二十九弾 再梱包

- ZIP: 3,458,975 bytes、412エントリ（同梱411＋MANIFEST）、
  SHA-256 `5dd744ab4d40e97ede29f7175edb4fcd61a45163f0077a933bcfd1eb38219408`
- MANIFEST 411/411照合一致、ELF 0件、secret-ish 0件。
- 内容: K05残FAIL縮小（介在文経由loop持ち越し・
  ODD/EVEN平坦モード下定数解決・fullpath合流精緻化と
  else入口汚染是正・補助解析畳み込み統一、65/65）、
  K08 df19..38帯層 主432/曖昧17全件裁定（28/28、
  確定矛盾0件スライス内、義務矛盾不在未証明）。
  統合報告 reports/compiler31.md、
  統合回帰64スイート全てexit 0、受け入れ PASS 31 / FAIL 0。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-20 コンパイラ第三十弾 再梱包

- ZIP: 3,509,197 bytes、417エントリ（同梱416＋MANIFEST）、
  SHA-256 `94fd54b594bafbcf3e8f349c0d6ad6ae0073d1778da1336a9196570f67fa9c21`
- MANIFEST 416/416照合一致、ELF 0件、secret-ish 0件。
- 内容: K05残FAIL縮小（ブロック跨ぎ丸めモード追跡・
  asm無し制御介在/else-if合流・推移的asm呼出介在の
  安全側でない食い違い是正、56/56）、
  K08 df39..54帯両側バッククォート有り部分層
  主403/曖昧303全件裁定（30/30、確定矛盾0件
  スライス内、義務矛盾不在未証明）。
  統合報告 reports/compiler32.md、
  統合回帰66スイート全てexit 0、受け入れ PASS 31 / FAIL 0。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-20 コンパイラ第三十一弾 再梱包

- ZIP: 3,554,811 bytes、422エントリ（同梱421＋MANIFEST）、
  SHA-256 `379604f05eb37333aacb8075417da9be6e8d8e330f0126962d75b078293595a2`
- MANIFEST 421/421照合一致、ELF 0件、secret-ish 0件。
- 内容: K05残FAIL縮小（gap内break/continue/return合流・
  リセット含むwhile/forヘッダ・安全側でない受理3件是正、
  56/56）、
  K08 df39..54帯片側トークンなし残余
  主335/曖昧0全件裁定（22/22、確定矛盾0件
  スライス内、義務矛盾不在未証明、semantic71現行版
  Leanコンパイル未確認）。
  統合報告 reports/compiler33.md、
  統合回帰68スイート全てexit 0、受け入れ PASS 31 / FAIL 0。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-20 コンパイラ第三十三弾 再梱包

- ZIP: 3,644,430 bytes、432エントリ（同梱431＋MANIFEST）、
  SHA-256 `b593b96ab4d3e4b229122f246b893b2d470288234fee99b01fdff0a171036157`
- MANIFEST 431/431照合一致、ELF 0件。
- 内容: K05残FAIL縮小（入れ子ループ内asm反復不変性、
  52/52）、K08 df>54帯must側トークンなし部分層
  主539/曖昧0全件裁定（22/22、確定矛盾0件
  スライス内、義務矛盾不在未証明、semantic71現行版
  Leanコンパイル600秒timeout未確認）。
  統合報告 reports/compiler35.md、
  統合回帰72スイート全てexit 0、受け入れ PASS 31 / FAIL 0。
- private arurion/TrueSharp main 6fe62b1 push済み。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-20 コンパイラ第三十六弾 再梱包

- ZIP: 3,790,026 bytes、447エントリ（同梱446＋MANIFEST）、
  SHA-256 `d74da714dad49719807628d800503e2322a37c66de94d5b12a7c0e3811f0813c`
- MANIFEST 446/446照合一致、ELF 0件、secret-ish 0件。
- 内容: K05残FAIL縮小（入口loop/入口丸め依存単独
  ブロックの生成経路別証明、安全側でない既存受理
  TH115化、Modify生成RestoreDefaultGS欠落挿入、
  46/46）、K08 eligible-df0..1層 主721/曖昧99
  全件裁定でゲート外表層共有カテゴリ残余0/0
  （17/17、確定矛盾0件スライス内、義務矛盾不在
  未証明、semantic71現行版Leanコンパイル
  timeout 240秒未確認）。
  統合報告 reports/compiler38.md、
  統合回帰78スイート全てexit 0（初回lean_split
  ピンstale 1件は追随後に緑）、受け入れ PASS 31 / FAIL 0。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-20 コンパイラ第三十七弾 再梱包

- ZIP: 3,834,371 bytes、452エントリ（同梱451＋MANIFEST）、
  SHA-256 `ffee6cf9d5a28047d9b6583c615a8eaeb99d25e9b41bb2188d1e10f7d1cb7416`
- MANIFEST 451/451照合一致、ELF 0件、secret-ish 0件。
- 内容: K05残FAIL縮小（ModifyグリフPhase3末尾の
  RestoreDefaultGS欠落を仕様5.3節3項(ii)どおり是正、
  33/33、分類不変形ハッシュ一致）、K08 thEmit共有
  主28/曖昧0（C24/D4）とマーク付きセグメント内
  曖昧形式23件（C20/D3）の全件裁定
  （19/19、確定矛盾0件スライス内、義務矛盾不在
  未証明、semantic71現行版Leanコンパイル
  timeout 360秒未確認）。
  統合報告 reports/compiler39.md、
  統合回帰80スイート全てexit 0、受け入れ PASS 31 / FAIL 0。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-20 コンパイラ第三十八弾 再梱包

- ZIP: 3,883,479 bytes、457エントリ（同梱456＋MANIFEST）、
  SHA-256 `6d5fa5e33c84fca28ed24f88809765544c4392dddee770d74385e4dd8246e379`
- MANIFEST 456/456照合一致、ELF 0件、secret-ish 0件。
- 内容: K05残FAIL縮小（定数点番号でもZone0計上・出力が
  欠ける安全側でない既存受理を是正、67/67、分類不変形
  ハッシュ一致）、K08共有なし同一節・行距離1–2層
  主194/曖昧53全件裁定とcompiler22同行層Lean列挙
  （18/18、確定矛盾0件スライス内、義務矛盾不在未証明、
  semantic71現行版Leanコンパイルtimeout 180秒未確認）。
  統合報告 reports/compiler40.md、
  統合回帰82スイート全てexit 0、受け入れ PASS 31 / FAIL 0。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-20 コンパイラ第三十九弾 再梱包

- ZIP: 3,930,187 bytes、462エントリ（同梱461＋MANIFEST）、
  SHA-256 `aa27a97176321cfa2e7503ac48df9ccfbddaceb00ac5f101b0227826d9452ec2`
- MANIFEST 461/461照合一致、ELF 0件、secret-ish 0件。
- 内容: K05残FAIL縮小（上界が証明できる動的点番号・
  RP間接参照と証明できるprep/fn入口RPのZone0計上、
  53/53、分類不変形ハッシュ一致）、K08共有なし同一節・
  行距離3–6層 主307/曖昧87全件裁定
  （18/18、確定矛盾0件スライス内、義務矛盾不在未証明、
  semantic71現行版Leanコンパイルtimeout 180秒未確認）。
  統合報告 reports/compiler41.md、
  統合回帰84スイート全てexit 0、受け入れ PASS 31 / FAIL 0。
- private arurion/TrueSharp main f1c6ab7 push済み。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-20 コンパイラ第四十弾 再梱包

- ZIP: 3,984,464 bytes、467エントリ（同梱466＋MANIFEST）、
  SHA-256 `cafb4bba879a712848b9dd5065cf7555ef797dfbf7e289923b4403ff061a5ee1`
- MANIFEST 466/466照合一致、ELF 0件、secret-ish 0件。
- 内容: K05残FAIL縮小（上界解析を区間 `[lo, hi]` へ拡張し
  両側クランプ形等のZone0計上是正と単点区間の正確値解決、
  69/69、分類不変形ハッシュ一致）、K08共有なし同一節・
  行距離7–20層 主318/曖昧79全件裁定
  （18/18、確定矛盾0件スライス内、義務矛盾不在未証明、
  semantic71現行版Leanコンパイルtimeout 180秒未確認）。
  統合報告 reports/compiler42.md、
  統合回帰86スイート全てexit 0、受け入れ PASS 31 / FAIL 0。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-20 コンパイラ第四十六弾 再梱包

- ZIP: 4,261,772 bytes、497エントリ（同梱496＋MANIFEST）、
  SHA-256 `0589ffd1ee95c41b5924d3d4757e3b3b657af95121cf0aa00d60af104a1937b0`
- MANIFEST 496/496照合一致、ELF 0件、secret-ish 0件。
- 内容: K05残FAIL縮小（ModifyのmaxZones出力欠落是正、
  19/19、分類不変形ハッシュ一致）、K08共有なし異節・
  行距離35–44 主350/曖昧114全件裁定
  （15チェック、確定矛盾0件スライス内、義務矛盾不在未証明、
  semantic71現行版Leanコンパイルtimeout 90秒未確認）。
  統合報告 reports/compiler48.md、
  統合回帰98スイート全てexit 0、受け入れ PASS 31 / FAIL 0。
- private arurion/TrueSharp main b44455e push済み。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-20 コンパイラ第四十七弾 再梱包

- ZIP: 4,307,455 bytes、502エントリ（同梱501＋MANIFEST）、
  SHA-256 `74ff8cf833f4ec7e3a527f11ef29ceaa8d3c08521b0f559ffdaf82f2d9b81b16`
- MANIFEST 501/501照合一致、ELF 0件、secret-ish 0件。
- 内容: K05残FAIL縮小（keep分岐の生成分破棄TH073化と
  `fpgm=keep` maxFunctionDefs是正、26/26、分類不変形
  ハッシュ一致）、K08共有なし異節・行距離45–54
  主377/曖昧108全件裁定
  （15チェック、確定矛盾0件スライス内、義務矛盾不在未証明、
  semantic71現行版Leanコンパイルtimeout 90秒未確認）。
  統合報告 reports/compiler49.md、
  統合回帰100スイート全てexit 0、受け入れ PASS 31 / FAIL 0。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-20 コンパイラ第四十九弾 再梱包

- ZIP: 4,407,329 bytes、512エントリ（同梱511＋MANIFEST）、
  SHA-256 `e395db59b4743cf4228c6add6bb6d7912fa3595e306bbab9f370975dc4694534`
- MANIFEST 511/511照合一致、ELF 0件、secret-ish 0件。
- 内容: K05残FAIL縮小（保持Zone 0点のmaxTwilightPoints反映、
  50/50、分類不変形ハッシュ一致）、K08共有なし異節・
  行距離64–71 主378/曖昧98全件裁定
  （15チェック、確定矛盾0件スライス内、義務矛盾不在未証明、
  semantic71現行版Leanコンパイルtimeout 60秒未確認）。
  統合報告 reports/compiler51.md、
  統合回帰104スイート全てexit 0、受け入れ PASS 31 / FAIL 0。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-20 コンパイラ第五十一弾 再梱包

- ZIP: 4,505,704 bytes、522エントリ（同梱521＋MANIFEST）、
  SHA-256 `480ce9742fc1bf7ac07abbe38953b9da2668a98462196e225c482ba614ad567c`
- MANIFEST 521/521照合一致、ELF 0件、secret-ish 0件。
- 内容: K05残FAIL縮小（保持コード定数資源走査の証明範囲拡大、
  65/65、分類不変形ハッシュ一致）、K08共有なし異節・
  行距離80–86 主336/曖昧113全件裁定
  （15チェック、確定矛盾0件スライス内、義務矛盾不在未証明、
  semantic71現行版Leanコンパイルtimeout 60秒未確認）。
  統合報告 reports/compiler53.md、
  統合回帰108スイート全てexit 0、受け入れ PASS 31 / FAIL 0。
- private arurion/TrueSharp main ca91b8d push済み。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-20 コンパイラ第五十三弾 再梱包

- ZIP: 4,615,580 bytes、532エントリ（同梱531＋MANIFEST）、
  SHA-256 `b9399c721b3f11bc615f3f74340e32a235402235cb603e6f5a06baaf839c4970`
- MANIFEST 531/531照合一致、ELF 0件、secret-ish 0件。
- 内容: K05残FAIL縮小（保持2走査への前方ジャンプ合流＋
  証明済み条件分岐剪定、52/52、分類不変形ハッシュ一致）、
  K08共有なし異節・行距離96–104 主362/曖昧115全件裁定
  （15チェック、確定矛盾0件スライス内、義務矛盾不在未証明、
  semantic71現行版Leanコンパイルtimeout 60秒未確認）。
  統合報告 reports/compiler55.md、
  統合回帰112スイート全てexit 0、受け入れ PASS 31 / FAIL 0。
- private arurion/TrueSharp main 875e38a push済み。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-20 コンパイラ第五十四弾 再梱包

- ZIP: 4,666,567 bytes、537エントリ（同梱536＋MANIFEST）、
  SHA-256 `4ae1375746cbe798bb7a948a97000a7ffa2a4d66ed4ef42f144e089f892259de`
- MANIFEST 536/536照合一致、ELF 0件、secret-ish 0件。
- 内容: K05残FAIL縮小（maxp輪郭・点数系6欄の実態修復、
  26/26、分類不変形ハッシュ一致）、K08共有なし異節・
  行距離105–112 主364/曖昧116全件裁定
  （15チェック、確定矛盾0件スライス内、義務矛盾不在未証明、
  semantic71現行版Leanコンパイルtimeout 60秒未確認）。
  統合報告 reports/compiler56.md、
  統合回帰114スイート全てexit 0（前半31逐次・残り83は4並列）、
  受け入れ PASS 31 / FAIL 0。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-20 コンパイラ第五十六弾 再梱包

- ZIP: 4,778,481 bytes、547エントリ（同梱546＋MANIFEST）、
  SHA-256 `2e51265caeba6fb3b4e84c64de27c94fcbbef53e5378ee559f5ca46ba48b8aad`
- MANIFEST 546/546照合一致、ELF 0件、secret-ish 0件。
- 内容: K05残FAIL縮小（グリフヘッダbbox自体の曲線タイト
  bbox基準実態修復、37/37、分類不変形ハッシュ一致）、
  K08共有なし異節・行距離122–130 主357/曖昧103全件裁定
  （15チェック、確定矛盾0件スライス内、義務矛盾不在未証明、
  semantic71現行版Leanコンパイルtimeout 60秒未確認）。
  統合報告 reports/compiler58.md、
  統合回帰118スイート逐次全てexit 0、受け入れ PASS 31 / FAIL 0。
- private arurion/TrueSharp main 58afe3e push済み。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-20 コンパイラ第五十七弾 再梱包

- ZIP: 4,835,671 bytes、552エントリ（同梱551＋MANIFEST）、
  SHA-256 `e878077ebcd63f7787f918d5cddbf39c72b32d9a3b98af7bd846fd0aaa23756c`
- MANIFEST 551/551照合一致、ELF 0件、secret-ish 0件。
- 内容: K05残FAIL縮小（アンカー・2x2複合グリフのヘッダbbox
  平坦化タイトbbox基準実態修復、38/38、分類不変形ハッシュ一致）、
  K08共有なし異節・行距離131–139 主369/曖昧113全件裁定
  （15チェック、確定矛盾0件スライス内、義務矛盾不在未証明、
  semantic71現行版Leanコンパイルtimeout 60秒未確認）。
  統合報告 reports/compiler59.md、
  統合回帰120スイート逐次全てexit 0、受け入れ PASS 31 / FAIL 0。
- private arurion/TrueSharp main 65ec120 push済み。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-20 コンパイラ第五十八弾 再梱包

- ZIP: 4,847,032 bytes、556エントリ（同梱555＋MANIFEST）、
  SHA-256 `7302aeb40dd5f7af5e965baacd17ffe9ba4d3a7798f438f3ab5732cbf55de5bf`
- MANIFEST 555/555照合一致、ELF 0件、secret-ish 0件。
- 内容: 実用ベータ基準 B1・B3・B4・B5 を閉じた
  （Python 3.10.22／3.11.18／3.12.3 実測で
  `requires-python >=3.10` 維持、README 冒頭制限要約、
  `docs/release-notes.md` ドラフト新設、公開 API 線引き明記。
  新規 `test_compiler60_beta.py` 43/43）。
  統合報告 reports/compiler60.md、詳細 reports/compiler60-beta.md、
  統合回帰121スイート逐次全てexit 0、受け入れ PASS 31 / FAIL 0。
  ライセンス・公開可否・版番号は未決定のまま。
- private arurion/TrueSharp main f98acb5 push済み。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-22 コンパイラ第六十弾 再梱包（作業用draft、beta1成果物は上書きしない）

- ZIP: `TrueSharp-7.1.0-beta1+compiler62-draft.zip`（goals files）、
  4,927,689 bytes、565エントリ（同梱564＋MANIFEST）、
  SHA-256 `9d7fec0becd1b4a0929752241fa114cb947c88976b2d7b7eefd2d434f200c22f`
- MANIFEST 564/564照合一致、ELF 0件、secret-ish 0件。
  梱包スクリプトは `logs/package_compiler62.py`。
- 内容: K05証明できない `hmtx`／`vmtx` 宣言の実態修復
  （31/31、分類不変形ハッシュ一致）、K08共有なし異節・
  行距離140–151 主376/曖昧83全件裁定
  （15チェック、確定矛盾0件スライス内、義務矛盾不在未証明、
  semantic71現行版Leanコンパイルtimeout 60秒未確認）。
  統合報告 reports/compiler62.md、
  統合回帰124スイート逐次全てexit 0、受け入れ PASS 31 / FAIL 0。
- beta1成果物ZIP SHA-256 `db5e6343…2906` は上書きせず不変。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-22 コンパイラ第六十一弾 再梱包（作業用draft、beta1成果物は上書きしない）

- ZIP: `TrueSharp-7.1.0-beta1+compiler63-draft.zip`（goals files）、
  4,982,196 bytes、570エントリ（同梱569＋MANIFEST）、
  SHA-256 `51dc53799757b1819b84631fa64227c2a1e001880251808e4c89cb665335d38b`
- MANIFEST 569/569照合一致、ELF 0件、secret-ish 0件。
  梱包スクリプトは `logs/package_compiler63.py`。
- 内容: K05切断・過長 `hhea`／`vhea` のTH070停止
  （29/29、分類不変形ハッシュ一致）、K08共有なし異節・
  行距離152–161 主346/曖昧118全件裁定
  （15チェック、確定矛盾0件スライス内、義務矛盾不在未証明、
  semantic71現行版Leanコンパイルtimeout 60秒未確認）。
  統合報告 reports/compiler63.md、
  統合回帰126スイート逐次全てexit 0、受け入れ PASS 31 / FAIL 0。
- beta1成果物ZIP SHA-256 `db5e6343…2906` は上書きせず不変。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-22 コンパイラ第六十二弾 再梱包（作業用draft、beta1成果物は上書きしない）

- ZIP: `TrueSharp-7.1.0-beta1+compiler64-draft.zip`（goals files）、
  5,037,250 bytes、575エントリ（同梱574＋MANIFEST）、
  SHA-256 `7bb26513cbdd385f8daeddc83ad3827211d3f43bb86cce99a165e1bb49ebc1fe`
- MANIFEST 574/574照合一致、ELF 0件、secret-ish 0件。
  梱包スクリプトは `logs/package_compiler64.py`。
- 内容: K05片方だけのメトリクステーブル対のTH070停止
  （31/31、分類不変形ハッシュ一致）、K08共有なし異節・
  行距離162–169 主326/曖昧124全件裁定
  （15チェック、確定矛盾0件スライス内、義務矛盾不在未証明、
  semantic71現行版Leanコンパイルtimeout 60秒未確認）。
  統合報告 reports/compiler64.md、
  統合回帰128スイート逐次全てexit 0、受け入れ PASS 31 / FAIL 0。
- beta1成果物ZIP SHA-256 `db5e6343…2906` は上書きせず不変。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-22 コンパイラ第六十三弾 再梱包（作業用draft、beta1成果物は上書きしない）

- ZIP: `TrueSharp-7.1.0-beta1+compiler65-draft.zip`（goals files）、
  5,090,727 bytes、580エントリ（同梱579＋MANIFEST）、
  SHA-256 `e2ed8a52d331dbb6a3035d1daf13ae61b566641ff807fe2de84363f2ce2c9807`
- MANIFEST 579/579照合一致、ELF 0件、secret-ish 0件。
  梱包スクリプトは `logs/package_compiler65.py`。
- 内容: K05両方とも無い `hhea`／`hmtx` の直接 TTFont の
  TH070停止（25/25、分類不変形ハッシュ一致）、K08共有なし異節・
  行距離170–176 主370/曖昧102全件裁定
  （15チェック、確定矛盾0件スライス内、義務矛盾不在未証明、
  semantic71現行版Leanコンパイルtimeout 60秒未確認）。
  統合報告 reports/compiler65.md、
  統合回帰130スイート逐次全てexit 0、受け入れ PASS 31 / FAIL 0。
- beta1成果物ZIP SHA-256 `db5e6343…2906` は上書きせず不変。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-22 コンパイラ第六十四弾 再梱包（作業用draft、beta1成果物は上書きしない）

- ZIP: `TrueSharp-7.1.0-beta1+compiler66-draft.zip`（goals files）、
  5,146,396 bytes、585エントリ（同梱584＋MANIFEST）、
  SHA-256 `9d360b49807065ca660cf5636bf20898275e80118ec390f5b3531767d6e6043d`
- MANIFEST 584/584照合一致、ELF 0件、secret-ish 0件。
  梱包スクリプトは `logs/package_compiler66.py`。
- 内容: K05他の必須テーブルの直接 TTFont 欠落のTH070停止
  （41/41、分類不変形ハッシュ一致）、K08共有なし異節・
  行距離177–183 主417/曖昧80全件裁定
  （15チェック、確定矛盾0件スライス内、義務矛盾不在未証明、
  semantic71現行版Leanコンパイルtimeout 60秒未確認）。
  統合報告 reports/compiler66.md、
  統合回帰132スイート逐次全てexit 0、受け入れ PASS 31 / FAIL 0。
- beta1成果物ZIP SHA-256 `db5e6343…2906` は上書きせず不変。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-22 コンパイラ第六十五弾 再梱包（作業用draft、beta1成果物は上書きしない）

- ZIP: `TrueSharp-7.1.0-beta1+compiler67-draft.zip`（goals files）、
  5,204,238 bytes、590エントリ（同梱589＋MANIFEST）、
  SHA-256 `8ab5b81f03fcf2371a04bfbc6fbb5b9c598d0c6d57934ae53fb346c64c252ac5`
- MANIFEST 589/589照合一致、ELF 0件、secret-ish 0件。
  梱包スクリプトは `logs/package_compiler67.py`。
- 内容: K05実体化済みmetrics辞書のグリフ欠落・非辞書形の
  TH070停止（40/40、分類不変形ハッシュ一致）、K08共有なし異節・
  行距離184–191 主386/曖昧104全件裁定
  （15チェック、確定矛盾0件スライス内、義務矛盾不在未証明、
  semantic71現行版Leanコンパイルtimeout 60秒未確認）。
  統合報告 reports/compiler67.md、
  統合回帰134スイート逐次全てexit 0、受け入れ PASS 31 / FAIL 0。
- beta1成果物ZIP SHA-256 `db5e6343…2906` は上書きせず不変。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-22 コンパイラ第六十六弾 再梱包（作業用draft、beta1成果物は上書きしない）

- ZIP: `TrueSharp-7.1.0-beta1+compiler68-draft.zip`（goals files）、
  5,264,139 bytes、595エントリ（同梱594＋MANIFEST）、
  SHA-256 `0f2357576e0d4e6fda4934ae3ac475cfd86fc2c2ad7e9ddd6739bf1932f31e62`
- MANIFEST 594/594照合一致、ELF 0件、secret-ish 0件。
  梱包スクリプトは `logs/package_compiler68.py`。
- 内容: K05実体化済みmetrics値の形・範囲の不正のTH070停止
  （75/75、分類不変形ハッシュ一致）、K08共有なし異節・
  行距離192–201 主370/曖昧113全件裁定
  （16チェック、確定矛盾0件スライス内、義務矛盾不在未証明、
  semantic71現行版Leanコンパイルtimeout 60秒未確認）。
  統合報告 reports/compiler68.md、
  統合回帰136スイート4並列全てexit 0、受け入れ PASS 31 / FAIL 0。
- beta1成果物ZIP SHA-256 `db5e6343…2906` は上書きせず不変。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-22 コンパイラ第六十七弾 再梱包（作業用draft、beta1成果物は上書きしない）

- ZIP: `TrueSharp-7.1.0-beta1+compiler69-draft.zip`（goals files）、
  5,319,946 bytes、600エントリ（同梱599＋MANIFEST）、
  SHA-256 `ead5f129a1a19a4880f6254803933943527afe7f5744e7ea4c2de30e6806ea59`
- MANIFEST 599/599照合一致、ELF 0件、secret-ish 0件。
  梱包スクリプトは `logs/package_compiler69.py`。
- 内容: K05 `head.unitsPerEm` 形・範囲の不正のTH070停止
  （56/56、分類不変形ハッシュ一致）、K08共有なし異節・
  行距離202–210 主415/曖昧73全件裁定
  （16チェック、確定矛盾0件スライス内、義務矛盾不在未証明、
  semantic71現行版Leanコンパイルtimeout 60秒未確認）。
  統合報告 reports/compiler69.md、
  統合回帰138スイート4並列全てexit 0、受け入れ PASS 31 / FAIL 0。
- beta1成果物ZIP SHA-256 `db5e6343…2906` は上書きせず不変。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-22 コンパイラ第六十八弾 再梱包（作業用draft、beta1成果物は上書きしない）

- ZIP: `TrueSharp-7.1.0-beta1+compiler70-draft.zip`（goals files）、
  5,377,658 bytes、605エントリ（同梱604＋MANIFEST）、
  SHA-256 `70d7d3a4895eadceedfa40131f6d44e0ea39754d75457f09de8d77468a79b59e`
- MANIFEST 604/604照合一致、ELF 0件、secret-ish 0件。
  梱包スクリプトは `logs/package_compiler70.py`。
- 内容: K05 `head` 固定値欄（magicNumber／glyphDataFormat）の
  形・値不正のTH070停止（68/68、分類不変形ハッシュ一致）、
  K08共有なし異節・行距離211–219 主369/曖昧99全件裁定
  （16チェック、確定矛盾0件スライス内、義務矛盾不在未証明、
  semantic71現行版Leanコンパイルtimeout 60秒未確認）。
  統合報告 reports/compiler70.md、
  統合回帰140スイート4並列全てexit 0、受け入れ PASS 31 / FAIL 0。
- beta1成果物ZIP SHA-256 `db5e6343…2906` は上書きせず不変。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-22 コンパイラ第六十九弾 再梱包（作業用draft、beta1成果物は上書きしない）

- ZIP: `TrueSharp-7.1.0-beta1+compiler71-draft.zip`（goals files）、
  5,437,467 bytes、610エントリ（同梱609＋MANIFEST）、
  SHA-256 `6f8ba835b01fc73ff50ab64666441827f85bb733003c8f7d7f2af8f02f3a29c6`
- MANIFEST 609/609照合一致、ELF 0件、secret-ish 0件。
  梱包スクリプトは `logs/package_compiler71.py`。
- 内容: K05 `head`／`maxp` 版数欄（tableVersion）の
  形・値不正のTH070停止（69/69、分類不変形ハッシュ一致）、
  K08共有なし異節・行距離220–230 主386/曖昧84全件裁定
  （16チェック、確定矛盾0件スライス内、義務矛盾不在未証明、
  semantic71現行版Leanコンパイルtimeout 60秒未確認）。
  統合報告 reports/compiler71.md、
  統合回帰142スイート4並列全てexit 0、受け入れ PASS 31 / FAIL 0。
- beta1成果物ZIP SHA-256 `db5e6343…2906` は上書きせず不変。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-22 コンパイラ第七十弾 再梱包（作業用draft、beta1成果物は上書きしない）

- ZIP: `TrueSharp-7.1.0-beta1+compiler72-draft.zip`（goals files）、
  5,499,120 bytes、615エントリ（同梱614＋MANIFEST）、
  SHA-256 `a3652a8c99dcde3fd5d026b5f07c18d0ebbd6ad532d1d9f57bac8e4177c6f761`
- MANIFEST 614/614照合一致、ELF 0件、secret-ish 0件。
  梱包スクリプトは `logs/package_compiler72.py`。
- 内容: K05 `post` 形式欄（`formatType`）の形・値不正と
  生 `post` 32B未満のTH070停止（66/66、分類不変形ハッシュ一致）、
  K08共有なし異節・行距離231–239 主398/曖昧98全件裁定
  （16チェック、確定矛盾0件スライス内、義務矛盾不在未証明、
  semantic71現行版Leanコンパイルtimeout 60秒未確認）。
  統合報告 reports/compiler72.md、
  統合回帰144スイート4並列全てexit 0、受け入れ PASS 31 / FAIL 0。
- beta1成果物ZIP SHA-256 `db5e6343…2906` は上書きせず不変。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-22 コンパイラ第七十一弾 再梱包（作業用draft、beta1成果物は上書きしない）

- ZIP: `TrueSharp-7.1.0-beta1+compiler73-draft.zip`（goals files）、
  5,682,462 bytes、630エントリ（同梱629＋MANIFEST）、
  SHA-256 `7ec443db06f4bd7af04713fe2910ba086bc782babb5b9d4875ef6fb068e5a166`
- MANIFEST 629/629照合一致、ELF 0件、secret-ish 0件。
  梱包スクリプトは `logs/package_compiler73.py`。
- 内容: 並行化初回（K08裁定4系統＋残FAIL修正2系統）。
  K05 `maxp` 各欄の形・範囲の不正と生 `maxp` 32Bでない形の
  TH070停止（148/148）、raw命令列の絶対CVT添字の区間証明
  によるTH073停止（54/54）、K08共有なし異節・行距離240–278
  主1,479/曖昧432＝1,911ペア全件裁定（全てC0/D、確定矛盾
  0件スライス内、義務矛盾不在未証明、semantic71現行版
  Leanコンパイルtimeout 60秒未確認）。
  統合報告 reports/compiler73.md、
  統合回帰151スイート4並列全てexit 0、受け入れ PASS 31 / FAIL 0。
- beta1成果物ZIP SHA-256 `db5e6343…2906` は上書きせず不変。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-22 コンパイラ第七十二弾 再梱包（作業用draft、beta1成果物は上書きしない）

- ZIP: `TrueSharp-7.1.0-beta1+compiler74-draft.zip`（goals files）、
  5,863,491 bytes、645エントリ（同梱644＋MANIFEST）、
  SHA-256 `62bdf9f6751d34d6f71954b4a8e25866c55cb816fce4d9c382a39bf789913900`
- MANIFEST 644/644照合一致、ELF 0件、secret-ish 0件。
  梱包スクリプトは `logs/package_compiler74.py`。
- 内容: 並行6系統＋統合直列。
  K05 `head` 他欄13欄の形・範囲の不正と生 `head` 54Bで
  ない形のTH070停止（150/150）、Standalone asm CVT添字の
  区間証明によるTH105停止（57/57、旧期待はcompiler46の
  残FAIL固定2件のみ更新）、K08共有なし異節・行距離279–314
  主1,408/曖昧449＝1,857ペア全件裁定（主C1/D1,407・
  曖昧C0/D449、確定矛盾0件スライス内、義務矛盾不在未証明、
  semantic71現行版Leanコンパイルtimeout 60秒未確認）。
  統合報告 reports/compiler74.md、
  統合回帰158スイート4並列全てexit 0、受け入れ PASS 31 / FAIL 0。
- beta1成果物ZIP SHA-256 `db5e6343…2906` は上書きせず不変。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-22 コンパイラ第七十三弾 再梱包（作業用draft、beta1成果物は上書きしない）

- ZIP: `TrueSharp-7.1.0-beta1+compiler75-draft.zip`（goals files）、
  6,063,385 bytes、661エントリ（同梱660＋MANIFEST）、
  SHA-256 `ca70fa80ed066e692d6c54e903c95475ca36b294f347e40727b40e29e1fca09c`
- MANIFEST 660/660照合一致、ELF 0件、secret-ish 0件。
  梱包スクリプトは `logs/package_compiler75.py`。
- 内容: 並行6系統＋統合直列。
  K05 `numGlyphs` とグリフ実態の不整合のTH070停止
  （94/94、統合工程で `generate_payload` 直接呼出しの
  形不正も閉じた）、Standalone asm 上界65,534超の
  有界動的CVT添字頭打ちのTH105停止（45/45、旧期待は
  頭打ち固定2件のみ更新）、K08共有なし異節・行距離
  315–350 主1,594/曖昧438＝2,032ペア全件裁定
  （主C1/D1,593・曖昧C0/D438、確定矛盾0件スライス内、
  義務矛盾不在未証明、semantic71現行版Leanコンパイル
  timeout 60秒未確認）。
  統合報告 reports/compiler75.md、
  統合回帰165スイート4並列全てexit 0、受け入れ PASS 31 / FAIL 0。
  統合報告は旧名 `TrueSharp-7.1.0-rc1-朝統合報告-2026-12-20.md`
  から `TrueSharp-7.1-統合報告.md` へ改名し、
  `docs/TrueSharp-7.1-統合報告.md` として新名で同梱。
- beta1成果物ZIP SHA-256 `db5e6343…2906` は上書きせず不変。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-22 コンパイラ第七十四弾 再梱包（作業用draft、beta1成果物は上書きしない）

- ZIP: `TrueSharp-7.1.0-beta1+compiler76-draft.zip`（goals files）、
  6,255,878 bytes、676エントリ（同梱675＋MANIFEST）、
  SHA-256 `6c56d2073d11c3436534448fc42c24662d35844a54ad487871251ee31641d771`
- MANIFEST 675/675照合一致、ELF 0件、secret-ish 0件。
  梱包スクリプトは `logs/package_compiler76.py`。
- 内容: 並行6系統＋統合直列。
  K05 `post` 形式別内容の切断・構造不正のTH070停止
  （102/102、旧期待追随なし）、Zone 0点の上界65,534超の
  有界動的点番号頭打ちのTH109停止（50/50、旧期待は
  compiler41の頭打ち固定1件のみ更新）、K08共有なし異節・
  行距離351–386 主1,682/曖昧558＝2,240ペア全件裁定
  （全てC0/D、確定矛盾0件スライス内、
  義務矛盾不在未証明、semantic71現行版Leanコンパイル
  timeout 60秒未確認）。
  統合報告 reports/compiler76.md、
  統合回帰172スイート4並列全てexit 0、受け入れ PASS 31 / FAIL 0。
- beta1成果物ZIP SHA-256 `db5e6343…2906` は上書きせず不変。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-22 コンパイラ第七十五弾 再梱包（作業用draft、beta1成果物は上書きしない）

- ZIP: `TrueSharp-7.1.0-beta1+compiler77-draft.zip`（goals files）、
  6,435,360 bytes、691エントリ（同梱690＋MANIFEST）、
  SHA-256 `5a9c88bfb5723e6f19fbc835ef3b6d6aa6ceedf6b053638e5fabccec574c8f7e`
- MANIFEST 690/690照合一致、ELF 0件、secret-ish 0件。
  梱包スクリプトは `logs/package_compiler77.py`。
- 内容: 並行6系統＋統合直列。
  K05 `post` ヘッダ他欄8欄の形・範囲の不正のTH070停止
  （95/95、旧期待追随なし）、Zone 0点の負・無界・
  下界未証明の直接参照のTH109停止（60/60、旧期待は
  残FAIL固定28件のみ更新）、K08共有なし異節・行距離
  387–422 主1,224/曖昧354＝1,578ペア全件裁定
  （全てC0/D、確定矛盾0件スライス内、
  義務矛盾不在未証明、semantic71現行版Leanコンパイル
  timeout 60秒未確認。前弾2,240ペアより662減は
  同じ距離幅36での帯密度低下。compiler76 4ティア
  述語定義8件の距離境界複写不整合も修正）。
  統合報告 reports/compiler77.md、
  統合回帰179スイート4並列全てexit 0、受け入れ PASS 31 / FAIL 0。
- beta1成果物ZIP SHA-256 `db5e6343…2906` は上書きせず不変。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-22 コンパイラ第七十六弾 再梱包（作業用draft、beta1成果物は上書きしない）

- ZIP: `TrueSharp-7.1.0-beta1+compiler78-draft.zip`（goals files）、
  6,632,274 bytes、706エントリ（同梱705＋MANIFEST）、
  SHA-256 `5c2110e0a44a5401fcb67d5a32ddf2bee474c96e8d3c4709d4eef86237141a24`
- MANIFEST 705/705照合一致、ELF 0件、secret-ish 0件。
  梱包スクリプトは `logs/package_compiler78.py`。
- 内容: 並行6系統＋統合直列。
  K05 `glyphOrder` 重複・空名・Noneと `post.glyphOrder`
  一時属性の形不正のTH070停止（79/79、旧期待追随なし）、
  Zone 0点RP間接参照の未知・負・無界・下界未証明の
  TH109停止（81/81、旧期待は残FAIL固定11件のみ更新）、
  K08共有なし異節・行距離423–470 主1,660/曖昧431＝2,091ペア
  全件裁定（主C0/D・曖昧C1/D430、確定矛盾0件スライス内、
  義務矛盾不在未証明、semantic71現行版Leanコンパイルは
  `lean` コマンドが無くtimeout 60秒の試行自体が実行できず
  成功未確認。前弾1,578ペアより513増は距離幅36→48への
  拡大。非空虚性定理8件の互いに素エントリ名の複写
  不整合も修正）。
  統合報告 reports/compiler78.md、
  統合回帰186スイート4並列全てexit 0、受け入れ PASS 31 / FAIL 0。
- beta1成果物ZIP SHA-256 `db5e6343…2906` は上書きせず不変。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-23 コンパイラ第七十七弾 再梱包（作業用draft、beta1成果物は上書きしない）

- ZIP: `TrueSharp-7.1.0-beta1+compiler79-draft.zip`（goals files）、
  6,833,425 bytes、721エントリ（同梱720＋MANIFEST）、
  SHA-256 `b6fa7b2b177ef46718d2b2c1051da4a1b81dd6050273406140779e3499bff8e2`
- MANIFEST 720/720照合一致、ELF 0件、secret-ish 0件。
  梱包スクリプトは `logs/package_compiler79.py`。
- 内容: 並行6系統＋統合直列。
  K05 逆引きキャッシュ（`_reverseGlyphOrderDict`）の
  陳腐化・形不正・順未導出形のTH070停止
  （51/51、旧期待追随なし、システムglyf 1,844件誤拒否なし）、
  ゾーン番号オペランド（`SZP0`／`SZP1`／`SZP2`／`SZPS`・
  `SHZ`）の値域[0,1]証明要求と証明不能形のTH109停止
  （68/68、旧期待は残FAIL固定1件のみ置換）、K08共有なし異節・
  行距離471–518 主1,731/曖昧394＝2,125ペア
  全件裁定（主C5/D1,726・曖昧C0/D394、確定矛盾0件スライス内、
  義務矛盾不在未証明、semantic71現行版Leanコンパイルは
  `lean` コマンドが無く試行自体が実行できず
  成功未確認。前弾2,091ペアより34増は同じ距離幅48での
  帯密度差）。統合は環境再起動で一度中断し、済んだ工程を
  実物で確認したうえで引き継いで完了した。
  統合報告 reports/compiler79.md、
  統合回帰193スイート4並列全てexit 0（初回は仕様SHAピン等の
  実測追随漏れで29件FAIL、修正後再実行）、受け入れ PASS 31 / FAIL 0。
- beta1成果物ZIP SHA-256 `db5e6343…2906` は上書きせず不変。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## 2026-12-23 コンパイラ第七十八弾 再梱包（作業用draft、beta1成果物は上書きしない）

- ZIP: `TrueSharp-7.1.0-beta1+compiler80-draft.zip`（goals files）、
  7,054,959 bytes、736エントリ（同梱735＋MANIFEST）、
  SHA-256 `1bcede6dc92915195d64dace41e8bed4b6eb44d503cb43d8609dce6592b21aa2`
- MANIFEST 735/735照合一致、ELF 0件、secret-ish 0件。
  梱包スクリプトは `logs/package_compiler80.py`。
- 内容: 並行6系統＋統合直列。
  K05 `cmap` 参照先欠落・参照先名欠落・構造不正
  （形式8/10/未知形式含む）のTH070停止
  （104/104、旧期待追随なし、システムglyf 1,844件誤拒否なし）、
  `SHC` 輪郭番号の有効範囲証明要求と証明不能形のTH108停止
  （60/60、旧期待は本弾対象2件のみ更新）、K08共有なし異節・
  行距離519–566 主2,097/曖昧488＝2,585ペア
  全件裁定（主C0/D・曖昧C0/D、確定矛盾0件スライス内、
  義務矛盾不在未証明、semantic71現行版Leanコンパイルは
  `lean` コマンドが無く試行自体が実行できず
  成功未確認。前弾2,125ペアより460増は同じ距離幅48での
  帯密度差）。統合報告 reports/compiler80.md、
  統合回帰200スイート4並列全てexit 0（初回は仕様SHAピン等の
  実測追随漏れで38件＋ヘッダ窓追随漏れで6件FAIL、修正後再実行）、
  受け入れ PASS 31 / FAIL 0。
- beta1成果物ZIP SHA-256 `db5e6343…2906` は上書きせず不変。
- rc64凍結ZIP SHA-256 95c88a35…6574 不変。GA・凍結・完了宣言なし。

## compiler81 draft梱包記録（2026-12-23、ZIP外）

- 作業用draft ZIP:
  `~/workspace/goals/truesharp-7-0-0-rc64/files/TrueSharp-7.1.0-beta1+compiler81-draft.zip`
- サイズ: 7,263,792バイト、エントリ751件
  （収録750件＋`MANIFEST.sha256`）
- SHA-256:
  `90833e675cf2d4bf24a856d53f6039818027667b35050117c01692911f5960a2`
- MANIFEST照合: 750/750一致、ELF 0件、秘密情報らしき
  ファイル名0件。梱包スクリプトは
  `logs/package_compiler81.py`（本記録
  `reports/package-7.1.md` 自体はZIP外）。
- 内容: 第七十九弾（compiler81）の統合終了時点の作業場。
  K05A `loca` 値の不正形の `TH070` 停止（64/64）、
  K05B ゾーン1直接点番号の値域未証明形の `TH025` 停止
  （65/65）、K08距離567–614裁定2,180ペア
  （主C0/D・曖昧C1/D412、確定矛盾0件スライス内、
  残未裁定は距離615以上22,248/6,229等、
  義務矛盾不在未証明）。
  統合回帰207スイート全exit 0、
  受け入れPASS 31 / FAIL 0 / 全31件。
- beta1成果物ZIP SHA-256
  `db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
  は上書きせず不変を照合した。rc64凍結ZIP SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  も不変を照合した。GA・凍結・完了宣言ではない。
  UNINTEGRATED 3件ほか残FAILは `reports/compiler81.md`
  のとおり残る。serif系TH067は緩和していない。

## compiler82 draft梱包記録（2026-12-23、ZIP外）

- 作業用draft ZIP:
  `~/workspace/goals/truesharp-7-0-0-rc64/files/TrueSharp-7.1.0-beta1+compiler82-draft.zip`
- サイズ: 7,483,656バイト、エントリ766件
  （収録765件＋`MANIFEST.sha256`）
- SHA-256:
  `0bc880f55367b060befba8a6279bf7ac08e2d269a914a6c56b161e48005118ed`
- MANIFEST照合: 765/765一致、ELF 0件、秘密情報らしき
  ファイル名0件。梱包スクリプトは
  `logs/package_compiler82.py`（本記録
  `reports/package-7.1.md` 自体はZIP外）。
- 内容: 第八十弾（compiler82）の統合終了時点の作業場。
  K05A `loca` 区間の中間ずれ形の `TH070` 停止（54/54）、
  K05B ゾーン1 RP間接点番号の値域未証明形の `TH025` 停止
  （78/78）、K08距離615–662裁定2,440ペア
  （主C3/D1,957・曖昧C0/D480、確定矛盾0件スライス内、
  残未裁定は距離663以上20,288/5,749等、
  義務矛盾不在未証明）。
  統合回帰214スイート全exit 0、
  受け入れPASS 31 / FAIL 0 / 全31件。
- beta1成果物ZIP SHA-256
  `db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
  は上書きせず不変を照合した。rc64凍結ZIP SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  も不変を照合した。GA・凍結・完了宣言ではない。
  UNINTEGRATED 3件ほか残FAILは `reports/compiler82.md`
  のとおり残る。serif系TH067は緩和していない。

## compiler83 draft梱包記録（2026-12-23、ZIP外）

- 作業用draft ZIP:
  `~/workspace/goals/truesharp-7-0-0-rc64/files/TrueSharp-7.1.0-beta1+compiler83-draft.zip`
- サイズ: 7,691,696バイト、エントリ781件
  （収録780件＋`MANIFEST.sha256`）
- SHA-256:
  `2c3e28cf32bdc4b7a79ca9edff101cc26fd2e09d9c5f3bb95c2e119340192af3`
- MANIFEST照合: 780/780一致、ELF 0件、秘密情報らしき
  ファイル名0件。梱包スクリプトは
  `logs/package_compiler83.py`（本記録
  `reports/package-7.1.md` 自体はZIP外）。
- 内容: 第八十一弾（compiler83）の統合終了時点の作業場。
  K05A 構築形 `loca` 区間の中間ずれ・末尾切断形の
  `TH070` 停止（54/54）、
  K05B 入口状態を証明できないグリフ文脈の入口RP参照の
  `TH025` 停止（50/50）、K08距離663–710裁定2,031ペア
  （主C2/D1,691・曖昧C0/D338、確定矛盾0件スライス内、
  残未裁定は距離711以上18,595/5,411等、
  義務矛盾不在未証明）。
  統合回帰221スイート全exit 0、
  受け入れPASS 31 / FAIL 0 / 全31件。
- beta1成果物ZIP SHA-256
  `db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
  は上書きせず不変を照合した。rc64凍結ZIP SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  も不変を照合した。GA・凍結・完了宣言ではない。
  UNINTEGRATED 3件ほか残FAILは `reports/compiler83.md`
  のとおり残る。serif系TH067は緩和していない。

## compiler84 draft梱包記録（2026-12-23、ZIP外）

- 作業用draft ZIP:
  `~/workspace/goals/truesharp-7-0-0-rc64/files/TrueSharp-7.1.0-beta1+compiler84-draft.zip`
- サイズ: 7,903,525バイト、エントリ796件
  （収録795件＋`MANIFEST.sha256`）
- SHA-256:
  `f06b81e3f9bb4974d92d3a460c982040ec91aed5ddce7b66e4e8a92d8ff1e524`
- MANIFEST照合: 795/795一致、ELF 0件、秘密情報らしき
  ファイル名0件。梱包スクリプトは
  `logs/package_compiler84.py`（本記録
  `reports/package-7.1.md` 自体はZIP外）。
- 内容: 第八十二弾（compiler84）の統合終了時点の作業場。
  K05A 輪郭数−2以下（−2 var複合、−3以下未定義）の
  `TH070` 停止（48/48）、
  K05B 入口スタック深度の証明可否分離と DEPTH 由来の
  未証明参照の既存診断による停止（36/36）、
  K08距離711–766裁定2,385ペア
  （主C0/D1,988・曖昧C0/D397、確定矛盾0件スライス内、
  残未裁定は距離767以上16,607/5,014等、
  義務矛盾不在未証明）。
  統合回帰228スイート全exit 0、
  受け入れPASS 31 / FAIL 0 / 全31件。
- beta1成果物ZIP SHA-256
  `db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
  は上書きせず不変を照合した。rc64凍結ZIP SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  も不変を照合した。GA・凍結・完了宣言ではない。
  UNINTEGRATED 3件ほか残FAILは `reports/compiler84.md`
  のとおり残る。serif系TH067は緩和していない。

## compiler85 draft梱包記録（2026-12-23、ZIP外）

- 作業用draft ZIP:
  `~/workspace/goals/truesharp-7-0-0-rc64/files/TrueSharp-7.1.0-beta1+compiler85-draft.zip`
- サイズ: 8,116,183バイト、エントリ811件
  （収録810件＋`MANIFEST.sha256`）
- SHA-256:
  `8bf4d2364a421a3a5047d799fd1cfd028f8a67d87f525938e2c5f681b54545a8`
- MANIFEST照合: 810/810一致、ELF 0件、秘密情報らしき
  ファイル名0件。梱包スクリプトは
  `logs/package_compiler85.py`（本記録
  `reports/package-7.1.md` 自体はZIP外）。
- 内容: 第八十三弾（compiler85）の統合終了時点の作業場。
  K05A Unicode `cmap` を持たない形の unicode 指定の
  `TH071` 停止（61/61、保持経路・gid/name指定は既存受理）、
  K05B 輪郭・点数系 maxp 6欄の実態65,535超の
  `TH063` 停止（34/34）、
  K08距離767–822裁定2,106ペア
  （主C0/D1,660・曖昧C0/D446、確定矛盾0件スライス内、
  残未裁定は距離823以上14,947/4,568等、
  義務矛盾不在未証明）。
  統合回帰235スイート全exit 0、
  受け入れPASS 31 / FAIL 0 / 全31件。
- beta1成果物ZIP SHA-256
  `db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
  は上書きせず不変を照合した。rc64凍結ZIP SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  も不変を照合した。GA・凍結・完了宣言ではない。
  UNINTEGRATED 3件ほか残FAILは `reports/compiler85.md`
  のとおり残る。serif系TH067は緩和していない。

## compiler86 draft梱包記録（2026-12-23、ZIP外）

- 作業用draft ZIP:
  `~/workspace/goals/truesharp-7-0-0-rc64/files/TrueSharp-7.1.0-beta1+compiler86-draft.zip`
- サイズ: 8,331,096バイト、エントリ826件
  （収録825件＋`MANIFEST.sha256`）
- SHA-256:
  `d46e574da508d73d4d67bf9704bf0ebe4b95e3b31f01a611e9f008c725223771`
- MANIFEST照合: 825/825一致、ELF 0件、秘密情報らしき
  ファイル名0件。梱包スクリプトは
  `logs/package_compiler86.py`（本記録
  `reports/package-7.1.md` 自体はZIP外）。
- 内容: 第八十四弾（compiler86）の統合終了時点の作業場。
  K05A Unicode `cmap` を持たない形のソース・生成経路の
  是正（73/73、`getBestCmap()` の `None` を空辞書扱い、
  保持経路・gid/name指定は既存受理）、
  K05B 直接 Payload 経路の輪郭・点数系 maxp 6欄の
  実態65,535超の `TH063` 停止（43/43）、
  K08距離823–878裁定2,091ペア
  （主C0/D1,678・曖昧C0/D413、確定矛盾0件スライス内、
  残未裁定は距離879以上13,269/4,155等、
  義務矛盾不在未証明）。
  統合回帰242スイート全exit 0、
  受け入れPASS 31 / FAIL 0 / 全31件。
- beta1成果物ZIP SHA-256
  `db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
  は上書きせず不変を照合した。rc64凍結ZIP SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  も不変を照合した。GA・凍結・完了宣言ではない。
  UNINTEGRATED 3件ほか残FAILは `reports/compiler86.md`
  のとおり残る。serif系TH067は緩和していない。

## compiler87 draft梱包記録（2026-12-23、ZIP外）

- 作業用draft ZIP:
  `~/workspace/goals/truesharp-7-0-0-rc64/files/TrueSharp-7.1.0-beta1+compiler87-draft.zip`
- サイズ: 8,557,753バイト、エントリ841件
  （収録840件＋`MANIFEST.sha256`）
- SHA-256:
  `fa0f4cc323866c80148794c7e3b73502148f25114117fe5877e4b502f86bc573`
- MANIFEST照合: 840/840一致、ELF 0件、秘密情報らしき
  ファイル名0件。梱包スクリプトは
  `logs/package_compiler87.py`（本記録
  `reports/package-7.1.md` 自体はZIP外）。
- 内容: 第八十五弾（compiler87）の統合終了時点の作業場。
  K05A 実体化済み `post` の `numGlyphs` 欄不整合・
  グリフ順が証明できない実体化済み形の輪郭数の
  `TH070` 停止（87/87、構築形等は残FAIL維持）、
  K05B 壊れた展開済みグリフ・循環／欠落複合の
  `TH070` 停止（64/64、旧期待追随4件）、
  K08距離879–934裁定2,217ペア
  （主C0/D1,858・曖昧C0/D359、確定矛盾0件スライス内、
  残未裁定は距離935以上11,411/3,796等、
  義務矛盾不在未証明）。
  統合回帰249スイート全exit 0、
  受け入れPASS 31 / FAIL 0 / 全31件。
- beta1成果物ZIP SHA-256
  `db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
  は上書きせず不変を照合した。rc64凍結ZIP SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  も不変を照合した。GA・凍結・完了宣言ではない。
  UNINTEGRATED 3件ほか残FAILは `reports/compiler87.md`
  のとおり残る。serif系TH067は緩和していない。

## compiler88 draft梱包記録（2026-12-23、ZIP外）

- 作業用draft ZIP:
  `~/workspace/goals/truesharp-7-0-0-rc64/files/TrueSharp-7.1.0-beta1+compiler88-draft.zip`
- サイズ: 8,774,030バイト、エントリ856件
  （収録855件＋`MANIFEST.sha256`）
- SHA-256:
  `967e8db219f21276a84dd3d9f7df6b136a68bdded73f0a9db2e92cc6593d749e`
- MANIFEST照合: 855/855一致、ELF 0件、秘密情報らしき
  ファイル名0件。梱包スクリプトは
  `logs/package_compiler88.py`（本記録
  `reports/package-7.1.md` 自体はZIP外）。
- 内容: 第八十六弾（compiler88）の統合終了時点の作業場。
  K05A reader が残る生 `post` の形式別内容の
  `TH070` 停止（96/96、直接 Payload 経路の欄・内容
  不整合等は残FAIL維持）、
  K05B アンカー点番号の実在範囲・SCALED/UNSCALED両立て・
  展開済み flags 符号化ビットの `TH070` 停止
  （44/44、旧期待追随3件、scale 0・予約ビット等の
  保持形は既存受理維持）、
  K08距離935–990裁定1,885ペア
  （主C1/D1,501・曖昧C0/D383、確定矛盾0件スライス内、
  残未裁定は距離991以上9,909/3,413等、
  義務矛盾不在未証明）。
  統合回帰256スイート全exit 0、
  受け入れPASS 31 / FAIL 0 / 全31件。
- beta1成果物ZIP SHA-256
  `db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
  は上書きせず不変を照合した。rc64凍結ZIP SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  も不変を照合した。GA・凍結・完了宣言ではない。
  UNINTEGRATED 3件ほか残FAILは `reports/compiler88.md`
  のとおり残る。serif系TH067は緩和していない。

## compiler89 draft梱包記録（2026-12-23、ZIP外）

- 作業用draft ZIP:
  `~/workspace/goals/truesharp-7-0-0-rc64/files/TrueSharp-7.1.0-beta1+compiler89-draft.zip`
- サイズ: 8,975,856バイト、エントリ871件
  （収録870件＋`MANIFEST.sha256`）
- SHA-256:
  `34f96a51b6f61bb8a23ace84001131dbbeb3a29cba8fd1c0e7746c87968cde8f`
- MANIFEST照合: 870/870一致、ELF 0件、秘密情報らしき
  ファイル名0件。梱包スクリプトは
  `logs/package_compiler89.py`（本記録
  `reports/package-7.1.md` 自体はZIP外）。
- 内容: 第八十七弾（compiler89）の統合終了時点の作業場。
  K05A 直接 Payload 経路の実体化済み `post` 欄・形式別
  内容不整合の `TH070` 停止
  （73/73、旧期待追随4件・強化方向、構築形・
  formatType変更形・WOFF等は残FAIL維持）、
  K05B 複合グリフ展開後点数・輪郭数による asm 参照証明
  （33/33、統合時に compiler85_k05b の旧残FAIL期待2件を
  「受理」へ追随、Modify入力複合への asm は `TH032`）、
  K08距離991–1056裁定1,676ペア
  （全てC0/D、確定矛盾0件スライス内、
  残未裁定は距離1057以上8,626/3,020等、
  義務矛盾不在未証明）。
  統合回帰263スイート全exit 0、
  受け入れPASS 31 / FAIL 0 / 全31件。
- beta1成果物ZIP SHA-256
  `db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
  は上書きせず不変を照合した。rc64凍結ZIP SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  も不変を照合した。GA・凍結・完了宣言ではない。
  UNINTEGRATED 3件ほか残FAILは `reports/compiler89.md`
  のとおり残る。serif系TH067は緩和していない。

## compiler90 draft梱包記録（2026-12-23、ZIP外）

- 作業用draft ZIP:
  `~/workspace/goals/truesharp-7-0-0-rc64/files/TrueSharp-7.1.0-beta1+compiler90-draft.zip`
- サイズ: 9,222,333バイト、エントリ886件
  （収録885件＋`MANIFEST.sha256`）
- SHA-256:
  `420645abcd229d15fc6c200971a526433c14e1b0b66929deb603e98dd61821a1`
- MANIFEST照合: 885/885一致、ELF 0件、秘密情報らしき
  ファイル名0件。梱包スクリプトは
  `logs/package_compiler90.py`（本記録
  `reports/package-7.1.md` 自体はZIP外）。
- 内容: 第八十八弾（compiler90）の統合終了時点の作業場。
  K05A 構築形・formatType変更形 `post` の証明可能
  不整合の `TH070` 停止
  （93/93、旧期待追随4件・強化方向、区別できない
  構築形・形式3.0への変更形・WOFF等は残FAIL維持）、
  K05B 先行ブロックの `CLEAR` による `DEPTH` 正確値
  証明の後続ブロックへの引き継ぎ
  （42/42、統合時に compiler84_k05b の旧残FAIL期待1件を
  「受理」へ追随）、
  K08距離1057–1154裁定2,945ペア
  （主C1/D2,118・曖昧C0/D826、確定矛盾0件スライス内、
  残未裁定は距離1155以上6,507/2,194等、
  義務矛盾不在未証明）。
  統合回帰270スイート全exit 0、
  受け入れPASS 31 / FAIL 0 / 全31件。
- beta1成果物ZIP SHA-256
  `db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
  は上書きせず不変を照合した。rc64凍結ZIP SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  も不変を照合した。GA・凍結・完了宣言ではない。
  UNINTEGRATED 3件ほか残FAILは `reports/compiler90.md`
  のとおり残る。serif系TH067は緩和していない。

## compiler91 draft梱包記録（2026-12-23、ZIP外）

- 作業用draft ZIP:
  `~/workspace/goals/truesharp-7-0-0-rc64/files/TrueSharp-7.1.0-beta1+compiler91-draft.zip`
- サイズ: 9,452,894バイト、エントリ901件
  （収録900件＋`MANIFEST.sha256`）
- SHA-256:
  `dc9767c14c56d3404d187043977851f1eb249bd09809bd7c8210b3e040c133bb`
- MANIFEST照合: 900/900一致、ELF 0件、秘密情報らしき
  ファイル名0件。梱包スクリプトは
  `logs/package_compiler91.py`（本記録
  `reports/package-7.1.md` 自体はZIP外）。
- 内容: 第八十九弾（compiler91）の統合終了時点の作業場。
  K05A 直接TTFontの容器宣言
  （flavor・flavorData・sfntVersion）不整合の
  `TH070` 停止
  （81/81、旧期待追随なし、宣言を消し切った形等は
  残FAIL維持）、
  K05B 先行ブロックの `CLEAR` による `DEPTH` 正確値
  証明の、gapの推移的 asm-free 呼出越しの引き継ぎ
  （33/33、旧 test_compiler90_residual_b の
  gap呼出2件を asm含む被呼出先へ寄せて境界維持）、
  K08距離1155–1226裁定1,931ペア
  （全てC0/D、確定矛盾0件スライス内、
  残未裁定は距離1227以上5,138/1,632等、
  義務矛盾不在未証明）。
  統合回帰277スイート全exit 0、
  受け入れPASS 31 / FAIL 0 / 全31件。
- beta1成果物ZIP SHA-256
  `db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
  は上書きせず不変を照合した。rc64凍結ZIP SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  も不変を照合した。GA・凍結・完了宣言ではない。
  UNINTEGRATED 3件ほか残FAILは `reports/compiler91.md`
  のとおり残る。serif系TH067は緩和していない。

## compiler92 draft梱包記録（2026-12-23、ZIP外）

- 作業用draft ZIP:
  `~/workspace/goals/truesharp-7-0-0-rc64/files/TrueSharp-7.1.0-beta1+compiler92-draft.zip`
- サイズ: 9,675,805バイト、エントリ916件
  （収録915件＋`MANIFEST.sha256`）
- SHA-256:
  `0a052dd29cd384806c683135eadff2f96e1f87013e2a0209784f62bce3164a48`
- MANIFEST照合: 915/915一致、ELF 0件、秘密情報らしき
  ファイル名0件。梱包スクリプトは
  `logs/package_compiler92.py`（本記録
  `reports/package-7.1.md` 自体はZIP外）。
- 内容: 第九十弾（compiler92）の統合終了時点の作業場。
  K05A 実体化済み glyf テーブルの `glyphOrder`
  一時属性不整合の `TH070` 停止
  （68/68、旧期待追随なし、余分な glyf 辞書項目等は
  残FAIL維持）、
  K05B 両枝 `CLEAR` 後に if を出る形の `DEPTH`
  正確値証明の引き継ぎ
  （41/41、旧 test_compiler91_residual_b の
  両枝境界1件を else-if連鎖へ寄せて境界維持）、
  K08距離1227–1315裁定2,048ペア
  （全てC0/D、確定矛盾0件スライス内、
  残未裁定は距離1316以上3,549/1,173等、
  義務矛盾不在未証明）。
  統合回帰284スイート全exit 0（初回ピン未追随94件は
  実測追随後に再実行して全exit 0）、
  受け入れPASS 31 / FAIL 0 / 全31件。
- beta1成果物ZIP SHA-256
  `db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
  は上書きせず不変を照合した。rc64凍結ZIP SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  も不変を照合した。GA・凍結・完了宣言ではない。
  UNINTEGRATED 3件ほか残FAILは `reports/compiler92.md`
  のとおり残る。serif系TH067は緩和していない。

## compiler93 draft梱包記録（2026-12-23、ZIP外）

- 作業用draft ZIP:
  `~/workspace/goals/truesharp-7-0-0-rc64/files/TrueSharp-7.1.0-beta1+compiler93-draft.zip`
- サイズ: 9,880,458バイト、エントリ931件
  （収録930件＋`MANIFEST.sha256`）
- SHA-256:
  `d72a9496ec4d6d1c6aeebc5546922ac2244756df56d8ad90503e806d5d83b9c5`
- MANIFEST照合: 930/930一致、ELF 0件、秘密情報らしき
  ファイル名0件。梱包スクリプトは
  `logs/package_compiler93.py`（本記録
  `reports/package-7.1.md` 自体はZIP外）。
- 内容: 第九十一弾（compiler93）の統合終了時点の作業場。
  K05A 余分な glyf 辞書項目の `TH070` 停止
  （77/77、旧期待追随は余分項目受理8件のみ、
  metrics余分項目等は残FAIL維持）、
  K05B else-if連鎖合流への `DEPTH` 正確値証明の
  引き継ぎと入口状態遷移の連鎖追跡
  （56/56、旧境界2件を中間枝スカラーへ寄せて境界維持、
  test_compiler32_k05 の1件を受理へ追随）、
  K08距離1316–1415裁定1,282ペア
  （全てC0/D、確定矛盾0件スライス内、
  残未裁定は距離1416以上2,635/805等、
  義務矛盾不在未証明）。
  統合回帰291スイート全exit 0（初回ピン未追随105件は
  実測追随後に再実行して全exit 0）、
  受け入れPASS 31 / FAIL 0 / 全31件。
- beta1成果物ZIP SHA-256
  `db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
  は上書きせず不変を照合した。rc64凍結ZIP SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  も不変を照合した。GA・凍結・完了宣言ではない。
  UNINTEGRATED 3件ほか残FAILは `reports/compiler93.md`
  のとおり残る。serif系TH067は緩和していない。

## compiler94 draft梱包記録（2026-12-23、ZIP外）

- 作業用draft ZIP:
  `~/workspace/goals/truesharp-7-0-0-rc64/files/TrueSharp-7.1.0-beta1+compiler94-draft.zip`
- サイズ: 10,111,290バイト、エントリ946件
  （収録945件＋`MANIFEST.sha256`）
- SHA-256:
  `3f5417b3c47ff16b081373e00ea16fdb8faedb19b0b508d59f2c59b237902d4c`
- MANIFEST照合: 945/945一致、ELF 0件、秘密情報らしき
  ファイル名0件。梱包スクリプトは
  `logs/package_compiler94.py`（本記録
  `reports/package-7.1.md` 自体はZIP外）。
- 内容: 第九十二弾（compiler94）の統合終了時点の作業場。
  K05A `post` 形式3.0内部名不整合の `TH070` 停止
  （109/109、旧期待追随は256文字内部名受理1件のみ、
  再導出名一致形等は残FAIL維持）、
  K05B 入れ子合流への `DEPTH` 正確値証明の
  引き継ぎ
  （56/56、旧期待追随3件は閉じた対象そのもの）、
  K08距離1416–1585裁定2,088ペア
  （全てC0/D、確定矛盾0件スライス内、
  残未裁定は距離1586以上1,092/260等、
  義務矛盾不在未証明）。
  統合回帰298スイート全exit 0（初回ピン未追随104件は
  実測追随後に再実行して全exit 0）、
  受け入れPASS 31 / FAIL 0 / 全31件。
- beta1成果物ZIP SHA-256
  `db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
  は上書きせず不変を照合した。rc64凍結ZIP SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  も不変を照合した。GA・凍結・完了宣言ではない。
  UNINTEGRATED 3件ほか残FAILは `reports/compiler94.md`
  のとおり残る。serif系TH067は緩和していない。

## compiler95 draft梱包記録（2026-12-23、ZIP外）

- 作業用draft ZIP:
  `~/workspace/goals/truesharp-7-0-0-rc64/files/TrueSharp-7.1.0-beta1+compiler95-draft.zip`
- サイズ: 10,312,803バイト、エントリ961件
  （収録960件＋`MANIFEST.sha256`）
- SHA-256:
  `efd0177b21df8b4ef3b4cfd44d4a6c3acdf91f9f9d36c10add6e9a21d3f82b42`
- MANIFEST照合: 960/960一致、ELF 0件、秘密情報らしき
  ファイル名0件。梱包スクリプトは
  `logs/package_compiler95.py`（本記録
  `reports/package-7.1.md` 自体はZIP外）。
- 内容: 第九十三弾（compiler95）の統合終了時点の作業場。
  K05A 余分な metrics 辞書項目の `TH070` 停止
  （71/71、旧期待追随は閉じた対象そのもののみ、
  必須テーブル構造不正の残りは残FAIL維持）、
  K05B 中立片枝・最終 else 無し skip 経路への `DEPTH`
  正確値証明の引き継ぎ
  （60/60、旧期待追随4件は閉じた対象そのもの）、
  K08距離1586–2145裁定1,352ペア
  （全てC0/D、確定矛盾0件スライス内、
  距離2146以上は主・曖昧とも0件で共有なし異節層
  主46,086／曖昧12,741は裁定し切り、
  残る未裁定層の母集団実測は `reports/compiler95-k08.md`、
  義務矛盾不在未証明）。
  統合回帰305スイート全exit 0（初回ピン未追随109件は
  実測追随後に再実行して全exit 0）、
  受け入れPASS 31 / FAIL 0 / 全31件。
- beta1成果物ZIP SHA-256
  `db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
  は上書きせず不変を照合した。rc64凍結ZIP SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  も不変を照合した。GA・凍結・完了宣言ではない。
  UNINTEGRATED 3件ほか残FAILは `reports/compiler95.md`
  のとおり残る。serif系TH067は緩和していない。

## compiler96 draft梱包記録（2026-12-23、ZIP外）

- 作業用draft ZIP:
  `~/workspace/goals/truesharp-7-0-0-rc64/files/TrueSharp-7.1.0-beta1+compiler96-draft.zip`
- サイズ: 10,441,822バイト、エントリ975件
  （収録974件＋`MANIFEST.sha256`）
- SHA-256:
  `ebff142075137eed3bf964b61f60aa93ce145d25d463373ec7808bd13352741b`
- MANIFEST照合: 974/974一致、ELF 0件、秘密情報らしき
  ファイル名0件。梱包スクリプトは
  `logs/package_compiler96.py`（本記録
  `reports/package-7.1.md` 自体はZIP外）。
- 内容: 第九十四弾（compiler96）の統合終了時点の作業場。
  K05A 保持テーブル `kern` の構造・参照先不正の
  `TH070` 停止
  （110/110、旧期待追随なし、必須テーブル構造不正の
  残りは残FAIL維持）、
  K05B 直前の合流だけで証明される入口証明への `DEPTH`
  正確値証明の引き継ぎ
  （50/50、旧期待追随3件は閉じた対象そのもの）、
  K08素のマーカーなし候補554セグメントの読解分類
  （義務380＝肯定357／禁止的20／複合3、定義139、説明29、
  判定不能6。次工程の対向ペアリング母集団72,275ペアに
  確定、本弾ではペア裁定なし、分類境界の統一再判定は
  未了、義務矛盾不在未証明）。
  統合回帰311スイート全exit 0（初回ピン未追随118件は
  実測追随後に再実行して全exit 0）、
  受け入れPASS 31 / FAIL 0 / 全31件。
- beta1成果物ZIP SHA-256
  `db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
  は上書きせず不変を照合した。rc64凍結ZIP SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  も不変を照合した。GA・凍結・完了宣言ではない。
  UNINTEGRATED 3件ほか残FAILは `reports/compiler96.md`
  のとおり残る。serif系TH067は緩和していない。

## compiler97 draft梱包記録（2026-12-23、ZIP外）

- 作業用draft ZIP:
  `~/workspace/goals/truesharp-7-0-0-rc64/files/TrueSharp-7.1.0-beta1+compiler97-draft.zip`
- サイズ: 10,547,924バイト、エントリ989件
  （収録988件＋`MANIFEST.sha256`）
- SHA-256:
  `5bee81de0cc6031acc87de0f98d9d9779149769be6c8a8da9ff02679bab1a7c5`
- MANIFEST照合: 988/988一致、ELF 0件、秘密情報らしき
  ファイル名0件。梱包スクリプトは
  `logs/package_compiler97.py`（本記録
  `reports/package-7.1.md` 自体はZIP外）。
- 内容: 第九十五弾（compiler97）の統合終了時点の作業場。
  K05A 保持テーブル `gasp` の構造不正の
  `TH070` 停止
  （123/123、旧期待追随なし、必須テーブル構造不正の
  残りは残FAIL維持）、
  K05B return/break/continue のみの腕への `DEPTH`
  正確値証明の引き継ぎ
  （66/66、旧期待追随3件は閉じた対象そのもの）、
  K08素のマーカーなし義務380件の対向ペアリング
  72,275ペアのトークン共有層分け（共有あり12,133＝
  thEmit90／obj864／surface11,179、共有なし60,142）と
  共有あり先頭2,000ペア裁定
  （C0／D1,999／判定保留1、確定矛盾0件は本2,000ペア内
  のみ、義務矛盾不在未証明）。
  統合回帰317スイート全exit 0（初回ピン未追随118件は
  実測追随後に再実行して全exit 0）、
  受け入れPASS 31 / FAIL 0 / 全31件。
- beta1成果物ZIP SHA-256
  `db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
  は上書きせず不変を照合した。rc64凍結ZIP SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  も不変を照合した。GA・凍結・完了宣言ではない。
  UNINTEGRATED 3件ほか残FAILは `reports/compiler97.md`
  のとおり残る。serif系TH067は緩和していない。

## compiler98 draft梱包記録（2026-12-23、ZIP外）

- 作業用draft ZIP:
  `~/workspace/goals/truesharp-7-0-0-rc64/files/TrueSharp-7.1.0-beta1+compiler98-draft.zip`
- サイズ: 10,684,483バイト、エントリ1003件
  （収録1002件＋`MANIFEST.sha256`）
- SHA-256:
  `dec921bc262a511020cde7da83bbb4c56fb36f94daff55598f9b2f461eab3e89`
- MANIFEST照合: 1002/1002一致、ELF 0件、秘密情報らしき
  ファイル名0件。梱包スクリプトは
  `logs/package_compiler98.py`（本記録
  `reports/package-7.1.md` 自体はZIP外）。
- 内容: 第九十六弾（compiler98）の統合終了時点の作業場。
  K05A 保持テーブル `name` の構造不正の
  `TH070` 停止
  （153/153、旧期待追随なし、必須テーブル構造不正の
  残りは残FAIL維持）、
  K05B 均衡ブロックの入口証明・exit腕内直前ブロックへの
  `DEPTH` 正確値証明の引き継ぎ
  （78/78、旧期待追随4件は閉じた対象そのもの）、
  K08素のマーカーなし義務380件の対向ペアリング
  共有あり12,133ペアの順位2000–3999裁定
  （C0／D2,000／保留0、前弾判定保留1件はTH023／Dへ裁定、
  確定矛盾0件は本2,000ペア内のみ、義務矛盾不在未証明）。
  統合回帰323スイート全exit 0（初回ピン断片追随漏れ
  122件は実測追随後に再実行して全exit 0）、
  受け入れPASS 31 / FAIL 0 / 全31件。
- beta1成果物ZIP SHA-256
  `db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
  は上書きせず不変を照合した。rc64凍結ZIP SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  も不変を照合した。GA・凍結・完了宣言ではない。
  UNINTEGRATED 3件ほか残FAILは `reports/compiler98.md`
  のとおり残る。serif系TH067は緩和していない。

## compiler99 draft梱包記録（2026-12-23、ZIP外）

- 作業用draft ZIP:
  `~/workspace/goals/truesharp-7-0-0-rc64/files/TrueSharp-7.1.0-beta1+compiler99-draft.zip`
- サイズ: 10,833,178バイト、エントリ1017件
  （収録1016件＋`MANIFEST.sha256`）
- SHA-256:
  `f9d82cf0cec4a626f0c8879009bb0a829456a0dc634d112554db997c8b78dfa3`
- MANIFEST照合: 1016/1016一致、ELF 0件、秘密情報らしき
  ファイル名0件。梱包スクリプトは
  `logs/package_compiler99.py`（本記録
  `reports/package-7.1.md` 自体はZIP外）。
- 内容: 第九十七弾（compiler99）の統合終了時点の作業場。
  K05A 保持テーブル `OS/2` の構造不正の
  `TH070` 停止
  （206/206、旧期待追随なし、宣言長は
  v0=78/v1=86/v2-4=96/v5=100Bでcompiler98報告の
  v1宣言長78Bは誤りと訂正、必須テーブル構造不正の
  残りは残FAIL維持）、
  K05B 定数要求文脈で void 同士の比較等が
  `TH044`／`TH041` に化ける実装不整合の是正
  （72/72、旧期待追随なし。void／幾何ハンドル型
  オペランドは比較 `TH023`・他二項 `TH104`）、
  K08素のマーカーなし義務380件の対向ペアリング
  共有あり12,133ペアの順位4000–5999裁定
  （C0／D2,000／保留0、確定矛盾0件は本2,000ペア内
  のみ、義務矛盾不在未証明）。
  統合回帰329スイート全exit 0（初回ピン断片追随漏れ
  130件は実測追随後に再実行して全exit 0）、
  受け入れPASS 31 / FAIL 0 / 全31件。
  系統B報告でexit 1だった2スイート
  （`test_fail11_group1.py` 131/132、
  `test_promotion_e10_c08.py` 27/29）は単独再実行でも
  同一FAILで、compiler98時点でも同一FAILを再現する
  既存残FAILとして記録した（統合回帰一覧外、期待緩和なし）。
- beta1成果物ZIP SHA-256
  `db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
  は上書きせず不変を照合した。rc64凍結ZIP SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  も不変を照合した。GA・凍結・完了宣言ではない。
  UNINTEGRATED 3件ほか残FAILは `reports/compiler99.md`
  のとおり残る。serif系TH067は緩和していない。

## compiler100 draft梱包記録（2026-12-23、ZIP外）

- 作業用draft ZIP:
  `~/workspace/goals/truesharp-7-0-0-rc64/files/TrueSharp-7.1.0-beta1+compiler100-draft.zip`
- サイズ: 10,977,082バイト、エントリ1031件
  （収録1030件＋`MANIFEST.sha256`）
- SHA-256:
  `580f2812389303c757a0ea7280e9ca2b9a46baf5639093271f4a7a6f02709eb2`
- MANIFEST照合: 1030/1030一致、ELF 0件、秘密情報らしき
  ファイル名0件。梱包スクリプトは
  `logs/package_compiler100.py`（本記録
  `reports/package-7.1.md` 自体はZIP外）。
- 内容: 第九十八弾（compiler100）の統合終了時点の作業場。
  K05A 保持テーブル `hhea`／`vhea` の構造不正の
  `TH070` 停止
  （286/286、旧期待追随1件・強化方向、必須テーブル
  構造不正の残りは残FAIL維持）、
  K05B 既存FAIL 2スイートの是正
  （`test_fail11_group1.py` 132/132 期待誤り訂正、
  `test_promotion_e10_c08.py` 29/29 最小値リテラル
  typed AST是正、新規50/50）、
  K08素のマーカーなし義務380件の対向ペアリング
  共有あり12,133ペアの順位6000–7999裁定
  （C0／D2,000／保留0、確定矛盾0件は本2,000ペア内
  のみ、義務矛盾不在未証明）。
  統合回帰337スイート全exit 0（初回ピン断片追随漏れ
  134件は実測追随後に再実行して全exit 0）、
  受け入れPASS 31 / FAIL 0 / 全31件。
- beta1成果物ZIP SHA-256
  `db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
  は上書きせず不変を照合した。rc64凍結ZIP SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  も不変を照合した。GA・凍結・完了宣言ではない。
  UNINTEGRATED 3件ほか残FAILは `reports/compiler100.md`
  のとおり残る。serif系TH067は緩和していない。

## compiler101 draft梱包記録（2026-12-24、ZIP外）

- 作業用draft ZIP:
  `~/workspace/goals/truesharp-7-0-0-rc64/files/TrueSharp-7.1.0-beta1+compiler101-draft.zip`
- サイズ: 11,115,139バイト、エントリ1045件
  （収録1044件＋`MANIFEST.sha256`）
- SHA-256:
  `88abb92899c181bb81eb7b5fdf2a7fbf7a4ee3d2629dd94719579a16adf862a9`
- MANIFEST照合: 1044/1044一致、ELF 0件、秘密情報らしき
  ファイル名0件。梱包スクリプトは
  `logs/package_compiler101.py`（本記録
  `reports/package-7.1.md` 自体はZIP外）。
- 内容: 第九十九弾（compiler101）の統合終了時点の作業場。
  K05A メトリクステーブル対の欠落の
  `TH070` 停止
  （90/90、旧期待追随なし、必須テーブル
  構造不正の残りは残FAIL維持）、
  K05B tape長式内の局所型未確定による `TH044` 化・
  tape／関数識別子の値使用の定数文脈での化け・
  幾何メソッド呼出のvoid同士比較の振分けの是正
  （108/108、旧期待追随はcompiler99テストの
  旧残FAIL境界3件のみ）、
  K08素のマーカーなし義務380件の対向ペアリング
  共有あり12,133ペアの順位8000–9999裁定
  （C0／D2,000／保留0、確定矛盾0件は本2,000ペア内
  のみ、義務矛盾不在未証明。裁定済み累計10,000ペア）。
  統合回帰343スイート全exit 0（仕様SHAピン断片は
  機械置換で追随、期待緩和なし）、
  受け入れPASS 31 / FAIL 0 / 全31件。
- beta1成果物ZIP SHA-256
  `db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
  は上書きせず不変を照合した。rc64凍結ZIP SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  も不変を照合した。GA・凍結・完了宣言ではない。
  UNINTEGRATED 3件ほか残FAILは `reports/compiler101.md`
  のとおり残る。serif系TH067は緩和していない。

## compiler102 draft ZIP（2026-12-24）

- ファイル:
  `~/workspace/goals/truesharp-7-0-0-rc64/files/TrueSharp-7.1.0-beta1+compiler102-draft.zip`
- サイズ: 11,262,325バイト、エントリ1059件
  （収録1058件＋`MANIFEST.sha256`）
- SHA-256:
  `852a2563582291afd0f52e9c8d66cb7845024d29879a30d3f3c7dacae41a2485`
- MANIFEST照合: 1058/1058一致、ELF 0件、秘密情報らしき
  ファイル名0件。梱包スクリプトは
  `logs/package_compiler102.py`（本記録
  `reports/package-7.1.md` 自体はZIP外）。
- 内容: 第百弾（compiler102）の統合終了時点の作業場。
  K05A 必須テーブルの欠落・実体Noneの入口不整合の
  `TH070` 停止
  （113/113、旧期待追随なし、必須テーブル
  構造不正の残りは残FAIL維持）、
  K05B `raw_pt(0).Width` 等の幾何メンバー形の一部の
  素通りの是正
  （104/104、旧期待追随なし）、
  K08素のマーカーなし義務380件の対向ペアリング
  共有あり12,133ペアの残り順位10000–12132裁定
  （C0／D2,133／保留0、共有あり層は裁定し切り
  累計12,133ペア。確定矛盾0件は裁定済み範囲内のみ、
  義務矛盾不在未証明）。
  統合回帰349スイート全exit 0（仕様SHAピン断片は
  機械置換で追随、期待緩和なし）、
  受け入れPASS 31 / FAIL 0 / 全31件。
- beta1成果物ZIP SHA-256
  `db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
  は上書きせず不変を照合した。rc64凍結ZIP SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  も不変を照合した。GA・凍結・完了宣言ではない。
  UNINTEGRATED 3件ほか残FAILは `reports/compiler102.md`
  のとおり残る。serif系TH067は緩和していない。

## compiler103 draft ZIP（2026-12-24）

- ファイル:
  `~/workspace/goals/truesharp-7-0-0-rc64/files/TrueSharp-7.1.0-beta1+compiler103-draft.zip`
- サイズ: 11,352,895バイト、エントリ1073件
  （収録1072件＋`MANIFEST.sha256`）
- SHA-256:
  `d11163cbca76f59195978829d5659e214809771f3c4664fec56db6bb48f59ac5`
- MANIFEST照合: 1072/1072一致、ELF 0件、秘密情報らしき
  ファイル名0件。梱包スクリプトは
  `logs/package_compiler103.py`（本記録
  `reports/package-7.1.md` 自体はZIP外）。
- 内容: 第百一弾（compiler103）の統合終了時点の作業場。
  K05A 任意テーブルの実体Noneの
  `TH070` 停止
  （111/111、旧期待追随なし、必須テーブル
  構造不正の残りは残FAIL維持）、
  K05B tape長式内の未宣言名・前方参照・終了した
  兄弟ブロック同名参照の `TH044` 化の是正と
  トップレベルtapeの再検証
  （92/92、旧期待追随は是正対象そのもの8件のみ）、
  K08 may×mustNot・should×mustNotのトークン共有あり
  626ペア裁定
  （C0／T0／D626／H0、共有あり層は裁定し切り。
  確定矛盾・緊張0件は本626ペア内のみ、
  義務矛盾不在未証明）。
  統合回帰355スイート全exit 0（仕様SHAピン断片は
  機械置換で追随、期待緩和なし。初回ピン追随漏れ27件は
  単独再実行と全355再実行で解消）、
  受け入れPASS 31 / FAIL 0 / 全31件。
- beta1成果物ZIP SHA-256
  `db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
  は上書きせず不変を照合した。rc64凍結ZIP SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  も不変を照合した。GA・凍結・完了宣言ではない。
  UNINTEGRATED 3件ほか残FAILは `reports/compiler103.md`
  のとおり残る。serif系TH067は緩和していない。

## compiler104 draft ZIP（2026-12-24）

- ファイル:
  `~/workspace/goals/truesharp-7-0-0-rc64/files/TrueSharp-7.1.0-beta1+compiler104-draft.zip`
- サイズ: 11,479,452バイト、エントリ1087件
  （収録1086件＋`MANIFEST.sha256`）
- SHA-256:
  `6a2a9c132e3182a15a46e522bf6012daf6540038cc100dd9df46b1005badb19b`
- MANIFEST照合: 1086/1086一致、ELF 0件、秘密情報らしき
  ファイル名0件。梱包スクリプトは
  `logs/package_compiler104.py`（本記録
  `reports/package-7.1.md` 自体はZIP外）。
- 内容: 第百二弾（compiler104）の統合終了時点の作業場。
  K05A 対象限定入口 `extract_outline`・`cap_height_ref`
  の必要テーブル欠落・実体Noneの `TH070` 停止
  （92/92、旧期待追随なし、範囲外gid等は残FAIL維持）、
  K05B 関数識別子のメンバー/添字形の素通り・診断化けの
  `TH058` 是正
  （64/64、旧期待追随なし）、
  K08 マーク付き曖昧形式の独立ペアリング出現単位
  トークン共有あり1,431ペア裁定
  （C0／T0／D1,431／H0、共有あり層は裁定し切り。
  確定矛盾・緊張0件は本1,431ペア内のみ、
  義務矛盾不在未証明）。
  統合回帰361スイート全exit 0（仕様SHAピン断片は
  機械置換で追随、期待緩和なし。初回staleピン7件と
  main_sha256ピン1件は実測追随後の再実行で解消）、
  受け入れPASS 31 / FAIL 0 / 全31件。
- beta1成果物ZIP SHA-256
  `db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
  は上書きせず不変を照合した。rc64凍結ZIP SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  も不変を照合した。GA・凍結・完了宣言ではない。
  UNINTEGRATED 3件ほか残FAILは `reports/compiler104.md`
  のとおり残る。serif系TH067は緩和していない。

## compiler105 draft ZIP（2026-12-24）

- ファイル:
  `~/workspace/goals/truesharp-7-0-0-rc64/files/TrueSharp-7.1.0-beta1+compiler105-draft.zip`
- サイズ: 11,593,022バイト、エントリ1101件
  （収録1100件＋`MANIFEST.sha256`）
- SHA-256:
  `a395c6bdc018ff1ef65c275aad25bf48f302b1fe6a0f70f05dd76d44a855dd17`
- MANIFEST照合: 1100/1100一致、ELF 0件、秘密情報らしき
  ファイル名0件。梱包スクリプトは
  `logs/package_compiler105.py`（本記録
  `reports/package-7.1.md` 自体はZIP外）。
- 内容: 第百三弾（compiler105）の統合終了時点の作業場。
  K05A 直接gid入口の範囲外・負・非整数gidの
  `TH071` 停止（90/90、旧期待追随なし）、
  K05B 添字形レシーバの幾何メソッド呼出文の
  no-op素通りの `TH014` 等への是正
  （88/88、旧期待追随なし）、
  K08 df境界依存201ペアの所属確定＋全件再裁定
  （C0／T0／D201／H0、閉じた）と共有なし3層の
  再層分け定義確定＋最優先層裁定
  （plain L1 630、曖昧層A 607、may/should L1–L3 827、
  いずれもC0／T0／H0。確定矛盾・緊張0件は各裁定
  範囲内のみ、義務矛盾不在未証明）。
  統合回帰367スイート4並列全exit 0（仕様SHAピン
  断片は機械置換で追随、期待緩和なし）、
  受け入れPASS 31 / FAIL 0 / 全31件。
- beta1成果物ZIP SHA-256
  `db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
  は上書きせず不変を照合した。rc64凍結ZIP SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  も不変を照合した。GA・凍結・完了宣言ではない。
  UNINTEGRATED 3件ほか残FAILは `reports/compiler105.md`
  のとおり残る。serif系TH067は緩和していない。

## compiler106 draft ZIP（2026-12-24）

- ファイル:
  `~/workspace/goals/truesharp-7-0-0-rc64/files/TrueSharp-7.1.0-beta1+compiler106-draft.zip`
- サイズ: 11,701,745バイト、エントリ1115件
  （収録1114件＋`MANIFEST.sha256`）
- SHA-256:
  `a44e5edd21353bd4a5896e35fda2965cb5352cc0f123636e03e6aa3c40065cdf`
- MANIFEST照合: 1114/1114一致、ELF 0件、秘密情報らしき
  ファイル名0件。梱包スクリプトは
  `logs/package_compiler106.py`（本記録
  `reports/package-7.1.md` 自体はZIP外）。
- 内容: 第百四弾（compiler106）の統合終了時点の作業場。
  K05A 対象限定入口 `glyph_point_count` の必要
  `glyf` 欠落・実体Noneの `TH070` 停止
  （62/62、旧期待追随なし）、
  K05B 添字でない非セレクタレシーバの幾何メソッド
  呼出文の no-op素通りの `TH014` 等への是正
  （116/116、旧期待追随なし）、
  K08 共有なし層の再層分け定義に従う裁定継続
  （plain L2 925＋L3先頭800、曖昧層B 663、
  may/should L4・L5先頭800、計3,188ペア、
  いずれもC0／T0／H0。確定矛盾・緊張0件は
  各裁定範囲内のみ、義務矛盾不在未証明）。
  統合回帰373スイート4並列全exit 0（仕様SHAピン
  断片は機械置換で追随、期待緩和なし。初回は
  normative71再生成漏れと短いピン断片の追随漏れで
  FAILが出たため、再生成・追随後に未完・FAIL分を
  再実行して確認）、
  受け入れPASS 31 / FAIL 0 / 全31件。
- beta1成果物ZIP SHA-256
  `db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
  は上書きせず不変を照合した。rc64凍結ZIP SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  も不変を照合した。GA・凍結・完了宣言ではない。
  UNINTEGRATED 3件ほか残FAILは `reports/compiler106.md`
  のとおり残る。serif系TH067は緩和していない。

## compiler107 draft ZIP（2026-12-24）

- ファイル:
  `~/workspace/goals/truesharp-7-0-0-rc64/files/TrueSharp-7.1.0-beta1+compiler107-draft.zip`
- サイズ: 11,816,169バイト、エントリ1129件
  （収録1128件＋`MANIFEST.sha256`）
- SHA-256:
  `a35c0db21a2b2db8b88f7ed79435e34071b7bcd1c6d2ea0babe35cdebd692f63`
- MANIFEST照合: 1128/1128一致、ELF 0件、秘密情報らしき
  ファイル名0件。梱包スクリプトは
  `logs/package_compiler107.py`（本記録
  `reports/package-7.1.md` 自体はZIP外）。
- 内容: 第百五弾（compiler107）の統合終了時点の作業場。
  K05A 対象限定入口のcmap実体構造不正の `TH070` 停止
  （209/209、旧期待追随なし）、
  K05B 式文の演算子被演算子位置にある幾何メソッド
  呼出の素通りの `TH014` 等への是正
  （125/125、旧期待追随なし）、
  K08 共有なし層の裁定継続
  （plain L3残り1,303、曖昧層C 1,036、
  may/should L5残余627、計2,966ペア、
  いずれもC0／T0／H0。確定矛盾・緊張0件は
  各裁定範囲内のみ、義務矛盾不在未証明）。
  統合回帰379スイート4並列全exit 0（仕様SHAピン
  断片は機械置換で追随、期待緩和なし）、
  受け入れPASS 31 / FAIL 0 / 全31件。
- beta1成果物ZIP SHA-256
  `db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
  は上書きせず不変を照合した。rc64凍結ZIP SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  も不変を照合した。GA・凍結・完了宣言ではない。
  UNINTEGRATED 3件ほか残FAILは `reports/compiler107.md`
  のとおり残る。serif系TH067は緩和していない。

## compiler108 draft ZIP（2026-12-24）

- ファイル:
  `~/workspace/goals/truesharp-7-0-0-rc64/files/TrueSharp-7.1.0-beta1+compiler108-draft.zip`
- サイズ: 11,911,369バイト、エントリ1143件
  （収録1142件＋`MANIFEST.sha256`）
- SHA-256:
  `bef11a4abef6898fa7c7e1db3afd2a3b86d3160c36eb5510ed76026810014708`
- MANIFEST照合: 1142/1142一致、ELF 0件、秘密情報らしき
  ファイル名0件。梱包スクリプトは
  `logs/package_compiler108.py`（本記録
  `reports/package-7.1.md` 自体はZIP外）。
- 内容: 第百六弾（compiler108）の統合終了時点の作業場。
  K05A 対象限定入口の対象グリフ構造不正の `TH070` 停止
  （111/111、旧期待追随なし）、
  K05B prep/fn裸文形 `Tokens.W.AlignToGrid();` の
  素通りの `TH022`／`TH032` への是正
  （147/147、旧期待追随なし）、
  K08 共有なし層の裁定継続
  （曖昧層D 2,168全件で層閉じ、plain L4先頭2,000、
  計4,168ペア、いずれもC0／T0／H0。確定矛盾・
  緊張0件は各裁定範囲内のみ、義務矛盾不在未証明）。
  統合回帰385スイート4並列全exit 0（仕様SHAピン
  断片は機械置換で追随、期待緩和なし）、
  受け入れPASS 31 / FAIL 0 / 全31件。
- beta1成果物ZIP SHA-256
  `db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
  は上書きせず不変を照合した。rc64凍結ZIP SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  も不変を照合した。GA・凍結・完了宣言ではない。
  UNINTEGRATED 3件ほか残FAILは `reports/compiler108.md`
  のとおり残る。serif系TH067は緩和していない。

## compiler109 draft ZIP（2026-12-24）

- ファイル:
  `~/workspace/goals/truesharp-7-0-0-rc64/files/TrueSharp-7.1.0-beta1+compiler109-draft.zip`
- サイズ: 11,989,779バイト、エントリ1157件
  （収録1156件＋`MANIFEST.sha256`）
- SHA-256:
  `253cc46295b99ebb275c5314a092d88ae18c3b82ef418add48d46ff2a2b10a98`
- MANIFEST照合: 1156/1156一致、ELF 0件、秘密情報らしき
  ファイル名0件。梱包スクリプトは
  `logs/package_compiler109.py`（本記録
  `reports/package-7.1.md` 自体はZIP外）。
- 内容: 第百七弾（compiler109）の統合終了時点の作業場。
  K05A テーブルとして読めない実体の `TH070` 停止
  （174/174、旧期待追随なし）、
  K05B 幾何/TokenRef別名連鎖への添字
  `vp.Outer[0]` の値使用の素通りの `TH066` への是正
  （74/74、旧期待追随なし）、
  K08 共有なし層の裁定継続
  （plain L4残余1,969でL4閉じ、L5先頭2,000、
  計3,969ペア、いずれもC0／T0／H0。確定矛盾・
  緊張0件は各裁定範囲内のみ、義務矛盾不在未証明）。
  統合回帰391スイート4並列全exit 0（仕様SHAピン
  断片は機械置換で追随、期待緩和なし）、
  受け入れPASS 31 / FAIL 0 / 全31件。
- beta1成果物ZIP SHA-256
  `db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
  は上書きせず不変を照合した。rc64凍結ZIP SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  も不変を照合した。GA・凍結・完了宣言ではない。
  UNINTEGRATED 3件ほか残FAILは `reports/compiler109.md`
  のとおり残る。serif系TH067は緩和していない。

## compiler110 draft ZIP（2026-12-24）

- ファイル:
  `~/workspace/goals/truesharp-7-0-0-rc64/files/TrueSharp-7.1.0-beta1+compiler110-draft.zip`
- サイズ: 12,072,563バイト、エントリ1171件
  （収録1170件＋`MANIFEST.sha256`）
- SHA-256:
  `c47b31bbfbde384a3f4aa69c53b1bcbec184f3218b731fbef51e09e75319feaa`
- MANIFEST照合: 1170/1170一致、ELF 0件、秘密情報らしき
  ファイル名0件。梱包スクリプトは
  `logs/package_compiler110.py`（本記録
  `reports/package-7.1.md` 自体はZIP外）。
- 内容: 第百八弾（compiler110）の統合終了時点の作業場。
  K05A 実体化済みprep/fpgm/cvtの実体クラス・
  program/valuesの形の `TH070` 停止
  （162/162、旧期待追随なし）、
  K05B stab例外左辺の非セレクタ形の `TH004` 化け・
  素通りの `TH014` への是正
  （116/116、旧期待追随なし）、
  K08 共有なし層の裁定継続
  （plain L5残余3,315でL5閉じ、L6先頭1,000、
  計4,315ペア、いずれもC0／T0／H0。確定矛盾・
  緊張0件は各裁定範囲内のみ、義務矛盾不在未証明）。
  統合回帰397スイート4並列全exit 0（初回lean split
  main_sha256ピン1件は実測追随後に単独再実行PASS、
  仕様SHAピン断片は機械置換で追随、期待緩和なし）、
  受け入れPASS 31 / FAIL 0 / 全31件。
- beta1成果物ZIP SHA-256
  `db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
  は上書きせず不変を照合した。rc64凍結ZIP SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  も不変を照合した。GA・凍結・完了宣言ではない。
  UNINTEGRATED 3件ほか残FAILは `reports/compiler110.md`
  のとおり残る。serif系TH067は緩和していない。

## compiler111 draft ZIP（2026-12-24）

- ファイル:
  `~/workspace/goals/truesharp-7-0-0-rc64/files/TrueSharp-7.1.0-beta1+compiler111-draft.zip`
- サイズ: 12,162,392バイト、エントリ1185件
  （収録1184件＋`MANIFEST.sha256`）
- SHA-256:
  `9ea07e081a541e2de6b30953ec172378d180af7a5d9737a237749786727e6a03`
- MANIFEST照合: 1184/1184一致、ELF 0件、秘密情報らしき
  ファイル名0件。梱包スクリプトは
  `logs/package_compiler111.py`（本記録
  `reports/package-7.1.md` 自体はZIP外）。
- 内容: 第百九弾（compiler111）の統合終了時点の作業場。
  K05A 実体化済みprep/fpgmの `Program.assembly` の内容・
  `getBytecode()`/`compile()` 戻り値の形の `TH070` 停止
  （160/160、旧期待追随は是正対象2件のみ）、
  K05B stab例外左辺の未知Tokensメンバー・セレクタ基底形の
  診断化けの `TH005`／`TH014` への是正
  （122/122、旧期待追随は是正対象4件のみ）、
  K08 共有なし層の裁定継続
  （plain L6残余4,119でL6閉じ、計4,119ペア、
  いずれもC0／T0／H0。確定矛盾・
  緊張0件は各裁定範囲内のみ、義務矛盾不在未証明）。
  統合回帰403スイート4並列全exit 0（仕様SHAピン
  断片は機械置換で追随、期待緩和なし）、
  受け入れPASS 31 / FAIL 0 / 全31件。
- beta1成果物ZIP SHA-256
  `db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
  は上書きせず不変を照合した。rc64凍結ZIP SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  も不変を照合した。GA・凍結・完了宣言ではない。
  UNINTEGRATED 3件ほか残FAILは `reports/compiler111.md`
  のとおり残る。serif系TH067は緩和していない。


## compiler112 draft ZIP（2026-12-24）

- ファイル:
  `~/workspace/goals/truesharp-7-0-0-rc64/files/TrueSharp-7.1.0-beta1+compiler112-draft.zip`
- サイズ: 12,245,495バイト、エントリ1199件
  （収録1198件＋`MANIFEST.sha256`）
- SHA-256:
  `f1f39d3486d6838783b939423abeb7cf0179f2fbd92677b14a0ea9395daeb72e`
- MANIFEST照合: 1198/1198一致、ELF 0件、秘密情報らしき
  ファイル名0件。梱包スクリプトは
  `logs/package_compiler112.py`（本記録
  `reports/package-7.1.md` 自体はZIP外）。
- 内容: 第百十弾（compiler112）の統合終了時点の作業場。
  K05A 保持テーブル全般のcompile上書き/構築形の
  `TH070` 停止（97/97、旧期待追随は是正対象3件のみ）、
  K05B 裸セレクタ基底への代入の素通りの
  `TH008` への是正（113/113、旧期待追随なし）、
  K08 共有なし層の裁定継続
  （plain L7先頭4,400ペア、計4,400ペア、
  いずれもC0／T0／H0。確定矛盾・
  緊張0件は各裁定範囲内のみ、義務矛盾不在未証明）。
  統合回帰409スイート4並列全exit 0（仕様SHAピン
  断片は機械置換で追随、期待緩和なし）、
  受け入れPASS 31 / FAIL 0 / 全31件。
- beta1成果物ZIP SHA-256
  `db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
  は上書きせず不変を照合した。rc64凍結ZIP SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  も不変を照合した。GA・凍結・完了宣言ではない。
  UNINTEGRATED 3件ほか残FAILは `reports/compiler112.md`
  のとおり残る。serif系TH067は緩和していない。


## compiler113 draft ZIP（2026-12-24）

- ファイル:
  `~/workspace/goals/truesharp-7-0-0-rc64/files/TrueSharp-7.1.0-beta1+compiler113-draft.zip`
- サイズ: 12,330,418バイト、エントリ1213件
  （収録1212件＋`MANIFEST.sha256`）
- SHA-256:
  `774056ea57442b594922bf3df5e2453d4b8cb02d46ed9eea59a5846317dd5ec1`
- MANIFEST照合: 1212/1212一致、ELF 0件、秘密情報らしき
  ファイル名0件。梱包スクリプトは
  `logs/package_compiler113.py`（本記録
  `reports/package-7.1.md` 自体はZIP外）。
- 内容: 第百十一弾（compiler113）の統合終了時点の作業場。
  K05A グリフ実体のcompile上書き/構築形の
  `TH070` 停止（87/87、旧期待追随なし）、
  K05B 空グリフ名の素通りの
  `TH043` への是正（54/54、旧期待追随なし）、
  K08 共有なし層の裁定継続
  （plain L7残余4,215ペア、計4,215ペア、
  いずれもC0／T0／H0。L7を閉じた。確定矛盾・
  緊張0件は各裁定範囲内のみ、義務矛盾不在未証明）。
  統合回帰415スイート4並列全exit 0（仕様SHAピン
  断片は機械置換で追随、期待緩和なし）、
  受け入れPASS 31 / FAIL 0 / 全31件。
- beta1成果物ZIP SHA-256
  `db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
  は上書きせず不変を照合した。rc64凍結ZIP SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  も不変を照合した。GA・凍結・完了宣言ではない。
  UNINTEGRATED 3件ほか残FAILは `reports/compiler113.md`
  のとおり残る。serif系TH067は緩和していない。


## compiler114 draft ZIP（2026-12-24）

- ファイル:
  `~/workspace/goals/truesharp-7-0-0-rc64/files/TrueSharp-7.1.0-beta1+compiler114-draft.zip`
- サイズ: 12,419,261バイト、エントリ1228件
  （収録1227件＋`MANIFEST.sha256`）
- SHA-256:
  `a9b47e6c01cd944aa086d04df7691a4be010b953dc43594965959f81fd454752`
- MANIFEST照合: 1227/1227一致、ELF 0件、秘密情報らしき
  ファイル名0件。梱包スクリプトは
  `logs/package_compiler114.py`（本記録
  `reports/package-7.1.md` 自体はZIP外）。
- 内容: 第百十二弾（compiler114）の統合終了時点の作業場。
  K05A グリフ補助メソッド14件の上書きの
  `TH070` 停止（92/92、旧期待追随なし）、
  K05B `post` 正規化後名の衝突の素通りの
  `TH050` への是正（65/65、旧期待追随なし）、
  K08 共有なし層の裁定継続
  （plain L8先頭4,400ペア、計4,400ペア、
  いずれもC0／T0／H0。確定矛盾・
  緊張0件は各裁定範囲内のみ、義務矛盾不在未証明）。
  統合回帰421スイート4並列全exit 0（仕様SHAピン
  断片は機械置換で追随、期待緩和なし）、
  受け入れPASS 31 / FAIL 0 / 全31件。
- beta1成果物ZIP SHA-256
  `db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
  は上書きせず不変を照合した。rc64凍結ZIP SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  も不変を照合した。GA・凍結・完了宣言ではない。
  UNINTEGRATED 3件ほか残FAILは `reports/compiler114.md`
  のとおり残る。serif系TH067は緩和していない。


## compiler115 draft ZIP（2026-12-24）

- ファイル:
  `~/workspace/goals/truesharp-7-0-0-rc64/files/TrueSharp-7.1.0-beta1+compiler115-draft.zip`
- サイズ: 12,507,791バイト、エントリ1242件
  （収録1241件＋`MANIFEST.sha256`）
- SHA-256:
  `ddcedccda46ec094ff1d28e88778055b844cec31d59341edbea31d7594b7c8e4`
- MANIFEST照合: 1241/1241一致、ELF 0件、秘密情報らしき
  ファイル名0件。梱包スクリプトは
  `logs/package_compiler115.py`（本記録
  `reports/package-7.1.md` 自体はZIP外）。
- 内容: 第百十三弾（compiler115）の統合終了時点の作業場。
  K05A cmapサブテーブルのcompile上書きの
  `TH070` 停止（89/89、旧期待追随なし）、
  K05B 生成側格納名の衝突による黙った `.2` 改名の素通りの
  `TH050` への是正（79/79、旧期待追随なし）、
  K08 共有なし層の裁定継続
  （plain L8[4400:8800] 4,400ペア、計4,400ペア、
  いずれもC0／T0／H0。確定矛盾・
  緊張0件は各裁定範囲内のみ、義務矛盾不在未証明）。
  統合回帰427スイート4並列全exit 0（仕様SHAピン
  断片は機械置換で追随、期待緩和なし）、
  受け入れPASS 31 / FAIL 0 / 全31件。
- beta1成果物ZIP SHA-256
  `db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
  は上書きせず不変を照合した。rc64凍結ZIP SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  も不変を照合した。GA・凍結・完了宣言ではない。
  UNINTEGRATED 3件ほか残FAILは `reports/compiler115.md`
  のとおり残る。serif系TH067は緩和していない。


## compiler116 draft ZIP（2026-12-24）

- ファイル:
  `~/workspace/goals/truesharp-7-0-0-rc64/files/TrueSharp-7.1.0-beta1+compiler116-draft.zip`
- サイズ: 12,591,793バイト、エントリ1256件
  （収録1255件＋`MANIFEST.sha256`）
- SHA-256:
  `49f62cc76a8b55c68ee6a6a0f10575806c875fd7378f8df94b94d21088ae032f`
- MANIFEST照合: 1255/1255一致、ELF 0件、秘密情報らしき
  ファイル名0件。梱包スクリプトは
  `logs/package_compiler116.py`（本記録
  `reports/package-7.1.md` 自体はZIP外）。
- 内容: 第百十四弾（compiler116）の統合終了時点の作業場。
  K05A CLI出力先IOエラーの終了コード化けの
  exit 2への是正（53/53、旧期待追随なし）、
  K05B 幾何メソッド連鎖呼出の黙った脱落の素通りの
  `TH014` 等への是正（112/112、旧期待追随1件のみ）、
  K08 共有なし層の裁定継続
  （plain L8[8800:13200] 4,400ペア、計4,400ペア、
  いずれもC0／T0／H0。確定矛盾・
  緊張0件は各裁定範囲内のみ、義務矛盾不在未証明）。
  統合回帰433スイート4並列全exit 0（仕様SHAピン
  断片は機械置換で追随、期待緩和なし）、
  受け入れPASS 31 / FAIL 0 / 全31件。
- beta1成果物ZIP SHA-256
  `db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
  は上書きせず不変を照合した。rc64凍結ZIP SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  も不変を照合した。GA・凍結・完了宣言ではない。
  UNINTEGRATED 3件ほか残FAILは `reports/compiler116.md`
  のとおり残る。serif系TH067は緩和していない。


## compiler117 draft ZIP（2026-12-24）

- ファイル:
  `~/workspace/goals/truesharp-7-0-0-rc64/files/TrueSharp-7.1.0-beta1+compiler117-draft.zip`
- サイズ: 12,678,299バイト、エントリ1270件
  （収録1269件＋`MANIFEST.sha256`）
- SHA-256:
  `1e4f40edfca770a682188f9e1186e3b6cb2f7b0e0dd76a6bffcdd2ed156be79f`
- MANIFEST照合: 1269/1269一致、ELF 0件、秘密情報らしき
  ファイル名0件。梱包スクリプトは
  `logs/package_compiler117.py`（本記録
  `reports/package-7.1.md` 自体はZIP外）。
- 内容: 第百十五弾（compiler117）の統合終了時点の作業場。
  K05A cmapテーブル自体の補助メソッド上書きの
  `TH070` 全入口停止への是正（73/73、旧期待追随なし）、
  K05B void幾何呼出を被演算子とする式文の素通り受理・
  診断化けの `TH027` 等への是正（88/88、旧期待追随1件のみ）、
  K08 共有なし層の裁定継続
  （plain L8[13200:17537] 4,337ペアでL8完結、計4,337ペア、
  いずれもC0／T0／H0。確定矛盾・
  緊張0件は各裁定範囲内のみ、義務矛盾不在未証明）。
  統合回帰439スイート4並列全exit 0（仕様SHAピン
  断片は機械置換で追随、期待緩和なし）、
  受け入れPASS 31 / FAIL 0 / 全31件。
- beta1成果物ZIP SHA-256
  `db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
  は上書きせず不変を照合した。rc64凍結ZIP SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  も不変を照合した。GA・凍結・完了宣言ではない。
  UNINTEGRATED 3件ほか残FAILは `reports/compiler117.md`
  のとおり残る。serif系TH067は緩和していない。


## compiler118 draft ZIP（2026-12-24）

- ファイル:
  `~/workspace/goals/truesharp-7-0-0-rc64/files/TrueSharp-7.1.0-beta1+compiler118-draft.zip`
- サイズ: 12,760,081バイト、エントリ1284件
  （収録1283件＋`MANIFEST.sha256`）
- SHA-256:
  `34d6f41e5b507ffdf1a5ae4b5e6065ab061ac35def974dfdfe6c762a87540e15`
- MANIFEST照合: 1283/1283一致、ELF 0件、秘密情報らしき
  ファイル名0件。梱包スクリプトは
  `logs/package_compiler118.py`（本記録
  `reports/package-7.1.md` 自体はZIP外）。
- 内容: 第百十六弾（compiler118）の統合終了時点の作業場。
  K05A 影なし生バイト列形cmapのソース経路未捕捉例外の
  受理側統一への是正（33/33、旧期待追随なし）、
  K05B when腕Shift呼出へのメンバー/添字継続の素通り受理の
  `TH014` 等への是正（54/54、旧期待追随なし）、
  K08 共有なし層の裁定継続
  （plain L9[0:4400] 4,400ペア、計4,400ペア、
  いずれもC0／T0／H0。確定矛盾・
  緊張0件は各裁定範囲内のみ、義務矛盾不在未証明）。
  統合回帰445スイート4並列全exit 0（仕様SHAピン
  断片は機械置換で追随、期待緩和なし）、
  受け入れPASS 31 / FAIL 0 / 全31件。
- beta1成果物ZIP SHA-256
  `db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
  は上書きせず不変を照合した。rc64凍結ZIP SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  も不変を照合した。GA・凍結・完了宣言ではない。
  UNINTEGRATED 3件ほか残FAILは `reports/compiler118.md`
  のとおり残る。serif系TH067は緩和していない。

## compiler119 draft ZIP（2026-12-24）

- ファイル:
  `~/workspace/goals/truesharp-7-0-0-rc64/files/TrueSharp-7.1.0-beta1+compiler119-draft.zip`
- サイズ: 12,847,973バイト、エントリ1298件
  （収録1297件＋`MANIFEST.sha256`）
- SHA-256:
  `8cbb1c2862b26c3c8d56bd2c01911b1ca3f5f88e3693cc081f8c1e5d5f25352a`
- MANIFEST照合: 1297/1297一致、ELF 0件、秘密情報らしき
  ファイル名0件。梱包スクリプトは
  `logs/package_compiler119.py`（本記録
  `reports/package-7.1.md` 自体はZIP外）。
- 内容: 第百十七弾（compiler119）の統合終了時点の作業場。
  K05A kernサブテーブルのcompile上書き・構築形・
  形式不一致の既存 `TH070` への是正（125/125、旧期待追随なし）、
  K05B when腕の値返却関数呼出結果レシーバShift形の
  素通り受理の既存 `TH014` への是正（56/56、旧期待追随なし）、
  K08 共有なし層の裁定継続
  （plain L9[4400:8800] 4,400ペア、計4,400ペア、
  いずれもC0／T0／H0。確定矛盾・
  緊張0件は各裁定範囲内のみ、義務矛盾不在未証明）。
  統合回帰451スイート4並列全exit 0（仕様SHAピン
  断片は機械置換で追随、期待緩和なし）、
  受け入れPASS 31 / FAIL 0 / 全31件。
- beta1成果物ZIP SHA-256
  `db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
  は上書きせず不変を照合した。rc64凍結ZIP SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  も不変を照合した。GA・凍結・完了宣言ではない。
  UNINTEGRATED 3件ほか残FAILは `reports/compiler119.md`
  のとおり残る。serif系TH067は緩和していない。

## compiler120 draft ZIP（2026-12-24）

- ファイル:
  `~/workspace/goals/truesharp-7-0-0-rc64/files/TrueSharp-7.1.0-beta1+compiler120-draft.zip`
- サイズ: 12,935,037バイト、エントリ1312件
  （収録1311件＋`MANIFEST.sha256`）
- SHA-256:
  `174bccc6a0ab14cba6fdb274f6dab4d69c41948778cddaf39287be21b98446a8`
- MANIFEST照合: 1311/1311一致、ELF 0件、秘密情報らしき
  ファイル名0件。梱包スクリプトは
  `logs/package_compiler120.py`（本記録
  `reports/package-7.1.md` 自体はZIP外）。
- 内容: 第百十八弾（compiler120）の統合終了時点の作業場。
  K05A nameレコードのtoBytes・getEncoding・__lt__上書き・
  構築形の既存 `TH070` への是正（150/150、旧期待追随なし）、
  K05B raw_pt変位のunsafe(RawPoints)権限検査迂回
  （括弧レシーバ・for更新部）の既存 `TH007` への是正
  （53/53、旧期待追随なし）、
  K08 共有なし層の裁定継続
  （plain L9[8800:13200] 4,400ペア、計4,400ペア、
  いずれもC0／T0／H0。確定矛盾・
  緊張0件は各裁定範囲内のみ、義務矛盾不在未証明）。
  統合回帰457スイート4並列全exit 0（仕様SHAピン
  断片は機械置換で追随、期待緩和なし）、
  受け入れPASS 31 / FAIL 0 / 全31件。
- beta1成果物ZIP SHA-256
  `db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
  は上書きせず不変を照合した。rc64凍結ZIP SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  も不変を照合した。GA・凍結・完了宣言ではない。
  UNINTEGRATED 3件ほか残FAILは `reports/compiler120.md`
  のとおり残る。serif系TH067は緩和していない。

## compiler121 draft ZIP（2026-12-24）

- ファイル:
  `~/workspace/goals/truesharp-7-0-0-rc64/files/TrueSharp-7.1.0-beta1+compiler121-draft.zip`
- サイズ: 13,022,132バイト、エントリ1326件
  （収録1325件＋`MANIFEST.sha256`）
- SHA-256:
  `23dc8268d0bad34147f92f60546a81acb8f18a24c24d309f5145e8dbab87b953`
- MANIFEST照合: 1325/1325一致、ELF 0件、秘密情報らしき
  ファイル名0件。梱包スクリプトは
  `logs/package_compiler121.py`（本記録
  `reports/package-7.1.md` 自体はZIP外）。
- 内容: 第百十九弾（compiler121）の統合終了時点の作業場。
  K05A 複合グリフのコンポーネントcompile上書き・構築形・
  欄記述子の既存 `TH070` への是正（144/144、旧期待追随なし。
  統合時に発見したグリフ順集合再構築の性能退行も是正）、
  K05B raw_pt別名経由のunsafe(RawPoints)権限検査迂回の
  既存 `TH007` への是正（64/64、旧期待追随なし）、
  K08 共有なし層の裁定完了
  （plain L9[13200:15929] 2,729ペア、計2,729ペア、
  いずれもC0／T0／H0でL9完結。確定矛盾・
  緊張0件は各裁定範囲内のみ、判定不能6件・
  分類境界統一未了が残り義務矛盾不在未証明）。
  統合回帰463スイート4並列全exit 0（仕様SHAピン
  断片は機械置換で追随、期待緩和なし）、
  受け入れPASS 31 / FAIL 0 / 全31件。
- beta1成果物ZIP SHA-256
  `db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
  は上書きせず不変を照合した。rc64凍結ZIP SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  も不変を照合した。GA・凍結・完了宣言ではない。
  UNINTEGRATED 3件ほか残FAILは `reports/compiler121.md`
  のとおり残る。serif系TH067は緩和していない。

## compiler122 draft ZIP（2026-12-24）

- ファイル:
  `~/workspace/goals/truesharp-7-0-0-rc64/files/TrueSharp-7.1.0-beta1+compiler122-draft.zip`
- サイズ: 13,088,273バイト、エントリ1338件
  （収録1337件＋`MANIFEST.sha256`）
- SHA-256:
  `a2029cc4e068f8ecb84c50ef3e5fa3f6a55db50a0a81b908e66257fda69a5f00`
- MANIFEST照合: 1337/1337一致、ELF 0件、秘密情報らしき
  ファイル名0件。梱包スクリプトは
  `logs/package_compiler122.py`（本記録
  `reports/package-7.1.md` 自体はZIP外）。
- 内容: 第百二十弾（compiler122）の統合終了時点の作業場。
  K05A 単純グリフ座標列のcompile上書き・構築形・
  `_a` の形の既存 `TH070` への是正（126/126、旧期待追随なし）、
  K05B when腕Shift連鎖呼出の `TH001` 化けの
  既存 `TH014` への是正（46/46、旧期待追随6件は是正対象そのもの）、
  CLI `--format json` 時のargparse使用法エラーのJSON化
  （25/25、旧期待追随なし）、
  K08 判定不能6件の全件確定（新規540ペア）と
  分類境界統一（差分5,160ペア）、計5,700ペア
  いずれもC0／T0／H0。最終母集団は義務390・定義133・
  説明31・判定不能0、対向77,795ペア全件裁定済みだが、
  確定矛盾・緊張0件は各裁定範囲内のみで
  母集団定義感度・定義除外規約感度等が残り
  義務矛盾不在未証明。
  統合回帰468スイート4並列全exit 0（仕様SHAピン
  断片は機械置換で追随、期待緩和なし）、
  受け入れPASS 31 / FAIL 0 / 全31件。
- beta1成果物ZIP SHA-256
  `db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
  は上書きせず不変を照合した。rc64凍結ZIP SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  も不変を照合した。GA・凍結・完了宣言ではない。
  UNINTEGRATED 3件ほか残FAILは `reports/compiler122.md`
  のとおり残る。serif系TH067は緩和していない。

## compiler123 draft ZIP（2026-12-24）

- ファイル:
  `~/workspace/goals/truesharp-7-0-0-rc64/files/TrueSharp-7.1.0-beta1+compiler123-draft.zip`
- サイズ: 13,159,542バイト、エントリ1349件
  （収録1348件＋`MANIFEST.sha256`）
- SHA-256:
  `5bbc1a121708086195855ab361d5c2d242a29485c021696a65e859675cbb4936`
- MANIFEST照合: 1348/1348一致、ELF 0件、秘密情報らしき
  ファイル名0件。梱包スクリプトは
  `logs/package_compiler123.py`（本記録
  `reports/package-7.1.md` 自体はZIP外）。
- 内容: 第百二十一弾（compiler123）の統合終了時点の作業場。
  A GSUB・GPOS・GDEF配下の内部部品compile上書き・
  構築形の既存 `TH070` への是正（137/137、旧期待追随なし）、
  B void呼出文後置継続・スカラー後置呼出/添字の素通り受理の
  既存 `TH027`/`TH065`/`TH066` への是正
  （63/63、旧期待追随4件は是正対象そのもの）、
  C 設定ファイル `format = "json"` 時のargparse段
  使用法エラーのJSON化（43/43、旧期待追随1件は
  是正対象そのもの。`glyph(" ")` 受理は仕様どおりと判定、
  生成側post名の正規化形は残FAIL維持）、
  D 単純グリフendPts/flags列の上書き・記述子・
  要素演算上書きの既存 `TH070` への是正
  （124/124、旧期待追随なし）、
  K08 感度確認5,885ペア（may/should×must 5,200＋
  分類代替読解idx4・317の685、前弾5,700から185増）、
  いずれもC0／T0／H0。確定矛盾・緊張0件は
  各裁定範囲内のみで、母集団定義感度・
  定義除外規約感度等が残り義務矛盾不在未証明。
  統合回帰473スイート4並列全exit 0（仕様SHAピン
  断片は機械置換で追随、期待緩和なし）、
  受け入れPASS 31 / FAIL 0 / 全31件。
- beta1成果物ZIP SHA-256
  `db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
  は上書きせず不変を照合した。rc64凍結ZIP SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  も不変を照合した。GA・凍結・完了宣言ではない。
  UNINTEGRATED 3件ほか残FAILは `reports/compiler123.md`
  のとおり残る。serif系TH067は緩和していない。

## compiler124 draft ZIP（2026-12-24）

- ファイル:
  `~/workspace/goals/truesharp-7-0-0-rc64/files/TrueSharp-7.1.0-beta1+compiler124-draft.zip`
- サイズ: 13,225,171バイト、エントリ1360件
  （収録1359件＋`MANIFEST.sha256`）
- SHA-256:
  `d3d88e3927c2dd265c94119efff715debee11a82cea845c624f293c6c32c73f6`
- MANIFEST照合: 1359/1359一致、ELF 0件、秘密情報らしき
  ファイル名0件。梱包スクリプトは
  `logs/package_compiler124.py`（本記録
  `reports/package-7.1.md` 自体はZIP外）。
- 内容: 第百二十二弾（compiler124）の統合終了時点の作業場。
  A BASE・JSTF・MATH・STAT・HVAR・VVAR・MVAR配下の
  内部部品compile上書き・構築形の既存 `TH070` への是正
  （159/159、旧期待追随なし）、
  B `Tokens.<name>` メンバー参照の素通り受理の
  既存 `TH005`/`TH065`/`TH066` への是正
  （56/56、旧期待追随1件は是正対象そのもの）、
  C 不正な設定ファイル中の `format = "json"` 宣言による
  解析エラー・設定エラーのJSON化
  （45/45、旧期待追随1件は是正対象そのもの。
  生成側post名の正規化形は残FAIL維持）、
  D 複合グリフ `components` 列のサブクラス上書きの
  既存 `TH070` への是正（117/117、旧期待追随なし）、
  K08 感度確認9,075ペア（「される」拡張6,375＋
  定義クラスタ1,980＋説明代替読解720、
  前弾5,885から3,190増）、
  いずれもC0／T0／H0。確定矛盾・緊張0件は
  各裁定範囲内のみで、母集団定義感度・
  定義除外規約感度等が残り義務矛盾不在未証明。
  統合回帰478スイート4並列全exit 0（仕様SHAピン
  断片は機械置換で追随、期待緩和なし）、
  受け入れPASS 31 / FAIL 0 / 全31件。
- beta1成果物ZIP SHA-256
  `db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
  は上書きせず不変を照合した。rc64凍結ZIP SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  も不変を照合した。GA・凍結・完了宣言ではない。
  UNINTEGRATED 3件ほか残FAILは `reports/compiler124.md`
  のとおり残る。serif系TH067は緩和していない。

## compiler125 draft ZIP（2026-12-24）

- ファイル:
  `~/workspace/goals/truesharp-7-0-0-rc64/files/TrueSharp-7.1.0-beta1+compiler125-draft.zip`
- サイズ: 13,304,250バイト、エントリ1371件
  （収録1370件＋`MANIFEST.sha256`）
- SHA-256:
  `aa8edc599c9e8b14d78a07bbedf676aee1a450027c04ee2c0ebc555073175403`
- MANIFEST照合: 1370/1370一致、ELF 0件、秘密情報らしき
  ファイル名0件。梱包スクリプトは
  `logs/package_compiler125.py`（本記録
  `reports/package-7.1.md` 自体はZIP外）。
- 内容: 第百二十三弾（compiler125）の統合終了時点の作業場。
  A TSIC・ankr・bsln・cidg・feat・gcid・lcar・mort・
  morx・opbd・prop配下の内部部品とavar・COLR・CPAL
  内部部品のcompile上書き・構築形の既存 `TH070` への是正
  （222/222、旧期待追随1件は是正対象そのもの）、
  B 括弧付き幾何/TokenRef別名への後置継続の素通り受理の
  既存 `TH065`/`TH104`/`TH023`/`TH014` への是正
  （63/63、旧期待追随なし）、
  C 設定・パス・輪郭入力の例外漏れによる
  終了コード契約違反の是正
  （49/49、旧期待追随なし。
  生成側post名の正規化形は残FAIL維持）、
  D 複合グリフのコンポーネント `transform` 列の
  サブクラス上書きの既存 `TH070` への是正
  （129/129、旧期待追随なし）、
  K08 感度確認14,040ペア（「される」拡張の定義16件・
  説明8件4,320＋定義クラスタ抽象遷移28件5,040＋
  説明残り26件4,680、
  前弾9,075から4,965増）、
  いずれもC0／T0／H0。確定矛盾・緊張0件は
  各裁定範囲内のみで、母集団定義感度・
  定義除外規約感度等が残り義務矛盾不在未証明。
  統合回帰483スイート4並列全exit 0（仕様SHAピン
  断片は機械置換で追随、短い末尾断片の追随漏れ1件は
  単独再実行で確認、期待緩和なし）、
  受け入れPASS 31 / FAIL 0 / 全31件。
- beta1成果物ZIP SHA-256
  `db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
  は上書きせず不変を照合した。rc64凍結ZIP SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  も不変を照合した。GA・凍結・完了宣言ではない。
  UNINTEGRATED 3件ほか残FAILは `reports/compiler125.md`
  のとおり残る。serif系TH067は緩和していない。

## compiler126 draft ZIP（2026-12-24）

- ファイル:
  `~/workspace/goals/truesharp-7-0-0-rc64/files/TrueSharp-7.1.0-beta1+compiler126-draft.zip`
- サイズ: 13,378,204バイト、エントリ1382件
  （収録1381件＋`MANIFEST.sha256`）
- SHA-256:
  `907deea24f0c2cf3295cbf3675bbae17b101e58a6d10005c7218f747fe6253e3`
- MANIFEST照合: 1381/1381一致、ELF 0件、秘密情報らしき
  ファイル名0件。梱包スクリプトは
  `logs/package_compiler126.py`（本記録
  `reports/package-7.1.md` 自体はZIP外）。
- 内容: 第百二十四弾（compiler126）の統合終了時点の作業場。
  A 列・辞書サブクラス上書きの既存 `TH070` への是正
  （140/140、旧期待追随なし）、
  B 定数文脈スカラー後置形の診断化けの是正
  （333/333、旧期待追随1件は是正対象そのもの）、
  C Modify巨大gid未捕捉例外の既存 `TH071` への是正
  （22/22、旧期待追随なし。Modify直接APIは残FAIL維持）、
  D fvar内部部品・fvarがないavarの既存 `TH070` への是正
  （139/139、旧期待追随1件は是正対象そのもの）、
  K08 感度確認10,125ペア（定義代替読解クラスタ外
  40件7,200＋複合must方向9件2,925、
  前弾14,040から3,915減）、
  いずれもC0／T0／H0。確定矛盾・緊張0件は
  各裁定範囲内のみで、母集団定義感度・
  定義除外規約感度等が残り義務矛盾不在未証明。
  統合回帰488スイート4並列全exit 0（仕様SHAピン
  断片は機械置換で追随、期待緩和なし）、
  受け入れPASS 31 / FAIL 0 / 全31件。
- beta1成果物ZIP SHA-256
  `db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
  は上書きせず不変を照合した。rc64凍結ZIP SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  も不変を照合した。GA・凍結・完了宣言ではない。
  UNINTEGRATED 3件ほか残FAILは `reports/compiler126.md`
  のとおり残る。serif系TH067は緩和していない。

## compiler127 draft（2026-12-25）

- `TrueSharp-7.1.0-beta1+compiler127-draft.zip`
  （13,428,113バイト、1391エントリ、MANIFEST 1390/1390、
  SHA-256 `8cdec93e30331eed7c353043eeb984f3c586d025fc3634e588f5770326efb28c`）。
  beta1成果物ZIPとrc64凍結ZIPは上書きせず不変を照合。
  LIMITATIONS.md・beta2文書2件・新規テスト3件・
  報告A/B・gemini-directionを収録。ELF 0件、
  秘密情報らしき名前0件。beta2宣言ではない。

## compiler128 draft（2026-12-25）

- `TrueSharp-7.1.0-beta2+compiler128-draft.zip`
  （13,450,921バイト、1396エントリ、MANIFEST 1395/1395、
  SHA-256 `592dab4c61d14ecd45d21ac51a9f3698007e3365d60a9c7e478b80989d4f8509`）。
  beta1成果物ZIPとrc64凍結ZIPは上書きせず不変を照合。
  compiler128報告3件（統合・fontsweep・cleanenv）を収録。
  ELF 0件、秘密情報らしき名前0件。beta2宣言ではない
  （準備中draft。タグ・Releaseなし）。
