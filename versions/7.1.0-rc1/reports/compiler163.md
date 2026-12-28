# 第百六十一弾（compiler163）統合報告

beta2保守モード第34弾。本人指示「より良くなる方向で」。
能動的FAIL掘り（K08感度拡大・敵対的オブジェクト上書き探索）
は再開していない。版番号は7.1.0-beta2のまま。
GA・凍結・完了宣言ではない。

## A 実使用検証

符号なしLEB128可変長符号化（値7件を符号化13バイトへ、
復号とチェックサム8745を独立Pythonシミュレーションで
照合、輪郭はLiberation Mono Regularの@を借用。UPEM 2048
書体はcompiler130〜162で全て使用済みのため未使用グリフ・
役割で再利用）、Noto Sans Elymaicヒンティング（未
ヒンティング書体へppem帯・ステムトークン、cvt新規作成を
実測）、Noto Sans Elbasan改造で必須3用途を実行した。
意味論バグは踏まず、修正は全て `diag_catalog.py` の
診断表示・具体策である（LEB128系の宣言／型／関数／
メンバー案内、Elymaic文字／Elbasan文字名セレクタTH004、
TH071別名63件等。一般名は同行のグリフ範囲で振り分け、
既存のアヴェスター文字・古代南アラビア文字案内は不変）。

- 新規 `test_compiler163_realuse_a.py` 97/97 PASS。
  初回実行96/97で失敗箇所未特定だったため統合時に
  再実行し97/97 PASS（exit 0）を再確認した。正常入力
  3件の生成バイトは編集前とSHA-256一致。

## B 前弾申し送り処理

- 判断待ち8件をcompiler162とは別の判別変形で再測定し、
  現行挙動を固定＋判断材料を整理した。本体コードは
  系統Bでは変更していない（仕様判断・受理範囲変更が
  要るものは勝手に決めていない）。
- 表示摩擦13系統（B報告では118件と数えた候補の全件。
  統合時のピン数え直しでは120件）は統合時に全て
  具体策追加のみで修正した（誤誘導は文案差し替え。
  診断コード・位置・受理範囲・生成バイト不変）:
  高さ・ステム名（overshootTop／cap／xTop／stemSnap／
  snapH／snapV／dominantStem／verticalStem／Cap／StdHW／
  StdVW）、glyph内項目名（leftBearing／rightBearing／
  topBearing／bottomBearing／tsb／bsb／depth／lineGap／
  emSize／italicAngle／underline／hint／instructions／
  cvt／index）、metrics内項目名（originX／originY／top／
  bottom／xMin／yMin／spacing／tracking／lsb2）、型名
  （i8／i16／sbyte／usize／any／object／PX／float64／f64／
  f16／half）、トップレベルブロック誤記（CFF／COLR／
  SVG／sbix／hmtx／vmtx／vhea／STAT／fvar／gvar／avar／
  meta／nameTable／fontInfo／unitsPerEm／glyphOrder／
  classes／groups／lookups／rules／substitutions／
  positioning／hints／storage）、fpgm内キーワード誤記
  （virtual／override／abstract／final／extends／new／
  this／self／typeof／sizeof）、prep内キーワード誤記
  （auto／volatile／final／readonly／constant／variable／
  register。registerは宣言位置＝名前＋コロン形＋prep内に
  発火を限定し、CRC文脈の `register r;` と型位置の
  TH051案内は不変）、メソッド誤記（Shift／SnapTo／
  Floor／Ceil／Anchor／Attach／Measure。Shiftは文案を
  是正した: `Shift(量)` 自体は有効なため「Shift()は
  ありません」ではなく変位量1つを案内）、kerning内名前の
  誤誘導修正（pairs／kernPair／leftGlyph／rightGlyph／
  first／second／classPair／exception／subtable／lookup／
  kern2／Pair／PAIR／glyphPair はラムダ案内ではなく
  kerningのpair形を案内。発火はkerningブロック内＋
  `=>` 付きに限定し、本物のラムダ式の案内は不変）、
  px・boolの使用箇所（`var x: int = true;`、
  `var x: int = 80.funits;`、composeオフセットへの
  素の整数）、`//` の名前文脈（metrics／kerning pairの
  第1・第2名前。`//` の後に文字列リテラルが続く形に
  限定し `compose("H" // 2)` 等は不変）、重複ブロック
  （metrics／kerning／tokens／prep／fpgm。発火は診断
  位置がブロック頭にある場合に限定し、重複kerning
  pair／metrics項目の素ピンは不変）、長いグリフ名
  （64バイト名TH043）。`test_compiler163_handoff_b.py`
  の素ピン・誤誘導ピンは新文面ピンへ更新した
  （期待緩和なし）。
- 新規 `test_compiler163_handoff_b.py` 259/259 PASS。

## C 例／チュートリアル／FAQ

- 新規例 `examples/cherokee-letters.tsharp`＋
  `examples/outline-cherokee.json`（チェロキー文字
  7字＋space。警告なし生成1488バイト、exit 0、cmap
  Format 4／12とも8件。大小変換・音節分解は行われず
  小文字は2ブロックに分かれること、名前の罠等を
  実測して文書化）。
- examples/README・docs/examples.md・tutorial第2.37節・
  faqへ実測挙動のみ同期。MANIFEST.in／setup.py追随を
  機械照合（examples 76件一致）。
- 新規 `test_compiler163_examples_c.py` 138/138 PASS。
  実シェーパの大小変換・結合・描画は未検証と明記。
  系統Cの報告ファイルは無く、テストdocstringと
  統合時の実測で確認した。

## D 診断・CLI使い勝手と性能

- CLI・設定・輪郭JSONの未知指定への具体ヒントを拡充
  （実測で素の文面を確認したもののみ。CLI未知フラグ
  80件追加でヒント表1525→1605件、設定の不在表
  1414→1494件、enum表328→355件、selector-band単位、
  輪郭JSONフィールド等）。
  受理範囲・診断コード・終了コード・生成バイト不変。
- 性能（結果不変）: `_glyph_name_suggestions` で
  小さい側の文字カウントitemsタプルを明示ループで
  辿るようにした。等価性ランダム500件＋境界19件で
  不一致0。性能保証の宣言ではない。
- 新規 `test_compiler163_cli_d.py` 140/140 PASS。
  前弾テスト155〜162のヒント総数ピンを追随。
  系統Dの報告ファイルは無く、テストdocstringと
  統合時の実測で確認した。

## 統合修正

- 系統Bの表示摩擦候補13系統を `diag_catalog.py` へ
  具体策追加のみで取り込み、全件で具体策が出ること・
  診断コードと位置が不変であることを実測した。
  系統Aの追記（LEB128系・Elymaic文字／Elbasan文字）
  とは重複・競合なし。kerning内名前はkerning
  ブロック内＋`=>` 付き、registerは宣言位置
  （名前＋コロン形＋prep内）、重複ブロックは診断位置が
  ブロック頭にある場合に発火を限定し、既存案内
  （本物のラムダ式、CRC文脈、重複pair／項目）を
  壊していない。Shiftの文案は `Shift(量)` が有効で
  あることを実測して是正した。
  `test_compiler163_handoff_b.py` の素ピンを新文面
  ピンへ更新し259/259 PASS、関連既存
  `test_compiler162_handoff_b.py` も219/219 PASS
  （期待緩和なし。初回は重複pair／項目へ重複
  ブロック案内が誤発火し217/219、発火条件限定で
  直して再実行）。

## 仕様変更履歴163について

追記していない。言語条項・診断コード・生成意味論への
変更はなく（診断文面・具体策、CLIヒント・案内、例・文書、
結果同一の高速化のみ）。仕様
`spec/truesharp-spec-7.1.0-rc1-draft.md` のSHA-256は
前弾と一致し不変であることを照合した
（`03f55a189cb5d2aa86985ab033fb67e23ca715b800fe82a479302cbec2707c0e`）。

## 統合回帰・受け入れ

- 統合回帰623スイート（compiler162の619＋新規4）
  全exit 0。realuse_a系34件は並列競合回避のため直列
  実行。初回は1件失敗（compiler159のCap汎用案内ピンが
  候補1の具体策追加に未追随、166/167）し、文面追随
  して再実行し167/167・623件全exit 0を確認した
  （期待緩和なし。実行中にランタイム再起動で
  ランナーが中断したが、記録済み475件を引き継いで
  再開し、未実行分のみ実行した）。
  結果は `logs/compiler163-integration-regression.log`。
- 受け入れは分母を分けて単独実行し
  **PASS 31 / FAIL 0 / 全31件**（分母は31件のみ）。
  ログは `logs/compiler163-acceptance.out`。

## 成果物

- 作業用draft ZIP
  `TrueSharp-7.1.0-beta2+compiler163-draft.zip` を
  別名で梱包した（beta2成果物は上書きしていない。
  MANIFEST照合済み、ELF除外）。
- beta2成果物ZIP（SHA-256 `56f0f3fb…fd95`）と
  rc64凍結ZIP（SHA-256 `95c88a35…6574`）は
  上書きせず不変を照合した。

## 残制限・残FAIL（正直に残す）

- 型検査網羅性未証明・注釈なし素通り・型証明不能
  `WS[]`／`tz_*` 最終値・保持上限超過（既知制限）。
- K04性能保証なし・他書体未測定・臨界集合完全性
  未証明。本弾の高速化は実測であり保証ではない。
- K06総命令数完走保証なし（保証外明文化済み）。
- K08義務矛盾不在未証明（感度確認の残りあり、拡大停止）。
- Lean未確認・未完、CFF/TTC/可変フォント未対応、
  DSIG暗号検証なし、Python 3.14以降・fontTools
  4.46未満未検証。
- 複数compose文のTH050未診断、TH068正確な競合
  名指しは中核の診断詳細拡張待ち、TH002再分類・
  高さセレクタ追加・文字列リテラル・tokens px値は
  仕様判断待ち。
- cherokee例の実シェーパ・描画は未検証。床除算の
  二項専用尾と名前文脈以外の未寄せ尾は未寄せのまま。
  空値CLIオプションはパス取り消しとして現行利用があり
  判断待ち。LEB128符号化の実インタプリタ実行・生成
  フォントの実ラスタライザ描画は未検証。Standalone
  輪郭借用に使えるUPEM 2048書体はこのマシンでは
  使用済みのため再利用が続く。
