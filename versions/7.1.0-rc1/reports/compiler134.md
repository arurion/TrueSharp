# compiler134 統合報告（第百三十二弾・保守モード実使用改善と申し送り処理）

beta2宣言後の保守モード第5弾。能動的FAIL掘り
（K08感度拡大・敵対的オブジェクト上書き探索）は
再開せず、実使用検証・前弾申し送り処理・例と文書・
CLI/診断使い勝手と実測に基づく高速化を行った。
4系統並行＋統合直列。版番号は上げていない
（7.1.0-beta2のまま）。GA・凍結・完了宣言ではない。
残FAIL・既知制限はLIMITATIONS.mdのとおり残る。

## 競合確認（統合）

compiler133時点（public main `42694db`）との差分は
A〜D各報告の編集範囲と一致し、範囲外の変更はなかった。
重なりは `truesharp.py`（B・D）、`docs/faq.md`（B・C）、
`docs/cli-reference.md`（B・D）で、いずれも両系統の
変更が共存していることを確認した（Bの
`_inert_cli_flag_warnings`・帯域候補列挙とDの
`_LazyCatalog`・提案文面が同一ファイル内に各1定義、
FAQ・cli-referenceの追記も両方残存）。統合回帰で
全体の整合を確認した。

## A 実使用検証（診断表示の改善）

必須3用途をcompiler130〜133とは別の実フォント・
実例（Brainfuckインタプリタ＋Liberation Mono Bold
Italic「B」輪郭借用、Liberation Serif Italic
小文字b/d/p/q、Noto Serif Regular S+2 keep-append）で
端から端まで実行した。意味論のバグは踏まず、修正は
全て `diag_catalog.py` の診断表示である。

- TH068具体策（同一頂点・同一軸への異なる静的拘束、
  Width.ConstrainToとExtremes/AlignToGrid併記の形）。
- 高さセレクタ不在（XHeight/Ascender/Descender/
  Overshootは無く、BaselineとCapHeightのみ。代替の
  Contour[i].Extremes.Top/.Bottomを明記）。
- 文字コードへの誘導（'+' / x == "+" に数値43）、
  TH001他言語の癖第3弾（switch/case・do-while・let・
  mut・0b・配列リテラル等）、when (ppem) アーム形。
- TH029/TH104/TH016/TH025/TH063の具体策。
- 新規 `test_compiler134_realuse_a.py` 42/42 PASS。
  正常入力6件の生成バイトは修正前後でSHA-256一致。

## B 前弾申し送り処理

- CLIフラグ側の無効指定警告: Modify専用オプション
  （--mode / --selector-band / --stab-host-time /
  --allow-checksum-mismatch /
  --auto-remove-referencing-glyphs）をStandaloneで
  指定すると、効いていないオプションを名指しして
  警告する（明示・autoとも、--no-...形含む。
  設定由来 [modify] のcompiler133規則とは出所別に
  区別し二重に出さない）。Modify側でも
  auto-removeが効かない形（keep-append/keep・
  --list-references併用）を警告する。
- 位置なしTH004候補複数時の実測: 候補であることを
  明示して候補ごとの帯域実測を一覧する（テキストは
  先頭10件＋件数、JSONは selector_band.ambiguous
  形。単一候補形は不変）。これに伴い
  test_compiler133_cli_d.py の旧期待2件を追随。
- TH002再分類・診断位置は仕様判断が要るため決めず、
  実測表と選択肢・影響を材料整理として報告に残した
  （現行分類は新規テストで固定）。
- 新規 `test_compiler134_handoff_b.py` 43/43 PASS。
  正常入力の生成バイト不変、終了コード・診断コード
  不変。

## C 例／チュートリアル／FAQ

- 新規例1件＋輪郭JSON1件:
  `examples/lowercase-i-p.tsharp`＋
  `examples/outline-lowercase.json`（iの分離した点＋
  pのディセンダー。exit 0・警告なし、1,120バイト、
  SHA-256 `0fa46655…`、fontTools読み戻しでグリフ順・
  輪郭・命令列長・hmtx・cmap Format 4/12・
  head/hhea/OS/2・全体チェックサムを確認）。
- 実測した診断挙動（XHeight/Descender TH004、
  iのVerticalPair TH067、CapHeightが点側を拘束する
  TH002、カウンター未拘束TH002、CapHeight帯域実測等）
  だけをexamples/README・docs/examples.md・tutorial
  第2.8節・faqへ同期。MANIFEST.in／setup.py追随済み
  （examples実ファイル17件＝EXAMPLES 17件＝
  MANIFEST記載17件を機械照合）。
- ラスタライザ描画とModify／実書体での同拘束は
  未検証と明記した。

## D 診断・CLI使い勝手と性能

- 列挙値・短縮形の打ち間違いに提案（--profile
  standalon、--mode keep_append、--format JSON、
  -Q→-q等。無関係な値は従来文面）。
- ファイル名の打ち間違いに同ディレクトリ候補、
  ディレクトリ指定は「is not a file」と実態表示。
- 出力先が設定ファイルを上書きしない（使用法エラー
  exit 2、設定ファイル無傷をテスト固定）。
- 性能（結果不変、同一プロセスA/B中央値）:
  診断カタログ遅延読み込みでhello --check
  17.02ms→6.57ms、ソース欠落エラー
  11.20ms→1.00ms。帯域フォールバックの重複導出
  排除で同一宣言内20回使用490.5ms→17.1ms。
  テキスト診断の重複計算排除で表示層
  2.246ms→0.922ms（表示バイト同一）。
  性能保証の宣言ではない（実測値のみ）。
- 新規 `test_compiler134_cli_d.py` 32/32 PASS。
  正常入力の生成バイト不変、終了コード・診断コード
  不変。

## 統合修正: TH002具体策行のグリフ名バグ（系統C申し送り）

系統Cが実測した「TH002の具体策行に出るグリフ名が
未拘束グリフでなくソース末尾の宣言を指す」形は
実バグとして統合で修正した。原因は、具体策が診断
*行*以前の最後の glyph("...") を拾い列位置を
無視していたため、診断行の後方にある宣言
（1行に複数グリフを書いた形）や末尾コメント中の
glyph("...") が勝っていたこと。診断位置を文字
オフセットで解決し、その位置以前に始まる最後の
宣言（＝診断位置を内包するグリフ）を名指しする
よう直した（コメントは位置を保って空白化。列位置が
無い場合は同行複数宣言を推測せず名前を出さない）。
カウンター未拘束p＋space、点未拘束i＋拘束済みp、
宣言順入替、空グリフ、コメント形を1行・複数行の
両レイアウトで固定する新規
`test_compiler134_integration.py` 14/14 PASS。
FAQのTH002注意書きは削除した。診断コード・意味論・
終了コード・正常入力生成バイトは不変。

## freefont環境要因について

系統A作業中に `/usr/share/fonts/truetype/freefont/`
が環境から消え、compiler132/133 realuse各2件が
入力フォント不在（FreeSans / FreeMonoBold）でFAIL
していた。統合時点で同ディレクトリは復旧しており
（2026-12-27 16:51 JST頃に再出現を確認）、
test_compiler132_realuse_a.py 29/29 PASS、
test_compiler133_realuse_a.py 45/45 PASSを単独で
確認した。期待緩和はしていない。環境から入力
フォントが消えれば同2スイートは再びFAILする
（環境要因であり、診断・生成系の退行ではない）。

## 仕様変更履歴134について

追記していない。言語条項・診断コード・生成意味論
への変更はなく（診断文面・具体策、CLI警告・提案・
拒否文面、例・文書、バイト同一の高速化、TH002
具体策のグリフ名表示修正のみ）、仕様本文は不触で
ある。仕様SHA-256 `03f55a18…07c0e`・MUST行300・
条項527・曖昧70は不変で、SHAピン・分母ピンの
追随も生成表の再生成・syncも不要。

## 統合回帰・受け入れ

- 統合回帰507スイート4並列（compiler133の503＋
  新規4: realuse_a／handoff_b／cli_d／integration）。
  **507/507 exit 0、失敗0件**。結果は
  `logs/compiler134-integration-regression.log`。
  期待緩和なし（旧期待追随は系統Bの
  test_compiler133_cli_d.py 2件のみで、閉じた対象
  そのもの）。
- 受け入れは分母を分けて単独実行し
  **PASS 31 / FAIL 0 / 全31件**（分母は31件のみ、
  他スイートと合算しない）。ログは
  `logs/compiler134-acceptance.out`。

## 成果物

- 作業用draft ZIP
  `TrueSharp-7.1.0-beta2+compiler134-draft.zip` を
  別名で梱包した（beta2成果物は上書きしていない。
  compiler132のトップレベルテスト2件がcompiler133
  draft ZIPの明示リストから漏れていたため、本弾では
  132〜134のトップレベルテストを全て含めた）。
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
- TH002の2形（Baseline.ShiftX単独・Standalone
  space compute）の再分類と診断位置の改善は
  系統Bの材料整理のとおり仕様判断待ち。
- XHeight等の高さセレクタ追加、文字列・文字
  リテラル、tokensへのpx値、TH068の競合対象
  名指しは仕様判断のため未実施（診断で代替を示す
  まで）。
- lowercase-i-p例のラスタライザ描画・Modify実書体
  での同拘束は未検証。
- 効いていない指定の警告の対象外（auto下の
  [modify] 設定、設定由来auto_removeのkeep-append下
  無効、--check/--list-references下の -o 無視）は
  既存固定・共有設定の理由による意図的な無警告。
