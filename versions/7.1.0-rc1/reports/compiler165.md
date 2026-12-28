# 第百六十三弾（compiler165）統合報告

beta2保守モード第36弾。本人指示「より良くなる方向で」。
能動的FAIL掘り（K08感度拡大・敵対的オブジェクト上書き探索）
は再開していない。版番号は7.1.0-beta2のまま。
GA・凍結・完了宣言ではない。

## A 実使用検証

Hamming(7,4)誤り訂正（データビット [1, 0, 1, 1] から
符号語 [0, 1, 1, 0, 0, 1, 1] を作り、5番目を反転して
シンドローム5で誤り位置を特定・再反転、復号値11・
チェックサム18・符号語整数51を独立Python実装で照合。
輪郭はLiberation Mono Regularの?を借用。UPEM 2048書体は
compiler130〜164で全て使用済みのため未使用グリフ・役割で
再利用）、Noto Sans Hanunooヒンティング（未ヒンティング
書体へppem帯・ステムトークン、cvt新規作成を実測）、
Noto Sans Osmanya改造で必須3用途を実行した。
意味論バグは踏まず、修正は全て `diag_catalog.py` の
診断表示・具体策である（Hamming系の宣言／型／関数／
メンバー案内、Hanunoo文字／Osmanya文字名セレクタTH004、
TH071別名61件等。一般名は同行のグリフ範囲で振り分け、
既存のBuhid文字・Bassa Vah文字・Elbasan文字案内は不変）。

- 新規 `test_compiler165_realuse_a.py` 101/101 PASS。
  正常入力3件の生成バイトは編集前とSHA-256一致。

## B 前弾申し送り処理

- 判断待ち8件をcompiler164とは別の判別変形で再測定し、
  現行挙動を固定＋判断材料を整理した。本体コードは
  系統Bでは変更していない（仕様判断・受理範囲変更が
  要るものは勝手に決めていない）。
- 表示摩擦12系統160件は統合時に全て具体策追加のみで
  修正した（誤誘導は文案差し替え。診断コード・位置・
  受理範囲・生成バイト不変）:
  高さ線名（median／waistLine／shoulderHeight／
  crossbar／strikeout／axis／centerLine／midLine／
  smallCap／petiteCap／shoulderLine／armLine／barLine／
  underlineHeight／strikeoutHeight／centerHeight／
  smallCapLine／petiteCapLine、BASELINE2は汎用raw_pt
  案内から高さ案内へ）、ステム／ブルー／スナップ名
  （stemTop／stemBottom／blueTop／blueBottom／snapZone／
  gridLine／zoneTop／zoneBottom／blueLine／snapLine）、
  glyph内項目名（glyphName／id／stem／point／reference／
  path／fill／stroke／opacity／hidden／selected／note／
  comment／tag／group／variant／alternate／caret）、
  metrics内項目名（xmin／xmax／ymin／ymax／adv／
  hAdvance／vBearing／bearingX／bearingY／offsetX／
  offsetY／kernX／kernY／glyphWidth／glyphHeight／
  bboxX）、型名（isize／u128／i128／size_t／ptrdiff_t／
  intptr_t／uintptr_t、ratio／fraction、fixed16_16、
  degrees／radian、quaternion、FUNITS）、トップレベル
  ブロック誤記（EBSC／EBLC／MATH／VORG／LTSH／VDMX／
  PCLT／cvar、layers／outlines、cvtTable、metric、
  render／attributes）、fpgm内キーワード誤記
  （callback／delegate／event／property／getter／
  setter／accessor／mutator／factory、get／set／init／
  deinit／constructor）、prep内キーワード誤記
  （mutable／transient、my／using／namespace／import／
  include／require、move／copy／clone／borrow／shared／
  unique）、メソッド誤記（Abs／Min／Max／Clamp／Sqrt／
  Pow／Sin／Cos／Hypot／Sign、DistanceTo、Stretch／
  Compress／Expand）、kerning内名前の誤誘導修正
  （pairPos／kerningPair／right／glyphA／glyphB／value／
  amount／offset／spacing／override／Kern／from／to／
  sourceはラムダ案内ではなくkerningのpair形を案内。
  発火はkerningブロック内＋`=>`付きに限定し、本物の
  ラムダ式の案内は不変）、bool・型の使用箇所（戻り値型
  不一致4件、int引数へのtrue、metrics advance／rsbへの
  bool）、`//` の添字・代入・fpgm内・配列文脈
  （Contour添字、tape要素代入、fpgm内var、配列
  リテラル。tape代入・fpgm内varは診断位置が `//` 自体
  ではなく代入先・varにあることを実測して発火条件を
  合わせ、配列リテラルは `//` を含む場合だけヒントを
  優先し通常の配列案内は不変）。
  `test_compiler165_handoff_b.py` の素ピン・誤誘導
  ピンは新文面ピンへ更新した（期待緩和なし）。
- 新規 `test_compiler165_handoff_b.py` 352/352 PASS。

## C 例／チュートリアル／FAQ

- 新規例 `examples/gujarati-letters.tsharp`＋
  `examples/outline-gujarati.json`（グジャラート文字7字＋
  space。警告なし生成1588バイト、exit 0、cmap
  Format 4／12とも8件。結合字・repha・前置母音記号の
  並べ替え・nukta合成は行われないこと、名前の罠等を
  実測して文書化）。
- examples/README・docs/examples.md・tutorial第2.39節・
  faqへ実測挙動のみ同期。MANIFEST.in／setup.py追随を
  機械照合（examples 80件一致）。
- 新規 `test_compiler165_examples_c.py` 130/130 PASS。
  実シェーパの結合・並べ替え・描画は未検証と明記。

## D 診断・CLI使い勝手と性能

- CLI・設定・輪郭JSONの未知指定への具体ヒントを拡充
  （実測で素の文面を確認したもののみ。CLI未知フラグ
  80件追加でヒント表1685→1765件、設定の不在表
  1574→1654件、enum表382→409件、selector-band単位、
  輪郭JSONフィールド等）。
  受理範囲・診断コード・終了コード・生成バイト不変。
- 性能（結果不変）: `_glyph_name_suggestions` の
  `facts()` で数字の有無を文字数カウントの異なる文字
  集合から読み、数字のない名前は `re.sub` を省いた。
  等価性ランダム500件＋境界・大きいケース30件で
  不一致0。facts()単体は混在14名で中央値
  4.784→4.018μs/名前、数字なし12名で
  4.917→3.402μs/名前、100×100で中央値
  20492.4→20042.2μs/回。小さい10×10・大リスト
  5000×5000・空・数字入り単体では改善なしと正直に
  記録する。性能保証の宣言ではない。
- 新規 `test_compiler165_cli_d.py` 140/140 PASS。
  前弾テスト155〜164のヒント総数ピンを追随。

## 統合修正

- 系統Bの表示摩擦候補12系統160件を `diag_catalog.py`
  へ具体策追加のみで取り込み、全件で具体策が出る
  こと・診断コードと位置が不変であることを実測した。
  系統Aの追記（Hamming系・Hanunoo文字／Osmanya文字）
  とは重複・競合なし。kerning内名前はkerning
  ブロック内＋`=>`付き、glyph内項目名は代入の形、
  `//` は診断列がContour添字・tape要素代入・fpgm内
  var・配列リテラルの文脈範囲内にある場合に発火を
  限定し、既存案内（本物のラムダ式、裸のトークン参照
  ConstrainTo(stem)、通常の配列リテラル案内）を
  壊していない。tape代入・fpgm内varの診断位置は `//`
  自体ではなく代入先の添字括弧・varにあることを実測
  して発火条件を合わせた。
  `test_compiler165_handoff_b.py` の素ピンを新文面
  ピンへ更新し352/352 PASS、関連既存
  `test_compiler164_handoff_b.py` 346/346、
  `test_compiler163_handoff_b.py` 259/259、
  `test_compiler162_handoff_b.py` 219/219、
  `test_compiler161_handoff_b.py` 209/209、
  `test_compiler160_handoff_b.py`（Contour添字 `//`
  ピンを文面追随し176/176）、
  `test_compiler159_handoff_b.py` 167/167、
  `test_compiler158_handoff_b.py` 179/179、
  `test_compiler157_handoff_b.py` 155/155、
  `test_compiler156_handoff_b.py` 128/128、
  `test_compiler155_handoff_b.py` 113/113も全PASS
  （期待緩和なし）。

## 仕様変更履歴165について

追記していない。言語条項・診断コード・生成意味論への
変更はなく（診断文面・具体策、CLIヒント・案内、例・文書、
結果同一の高速化のみ）。仕様
`spec/truesharp-spec-7.1.0-rc1-draft.md` のSHA-256は
前弾と一致し不変であることを照合した
（`03f55a189cb5d2aa86985ab033fb67e23ca715b800fe82a479302cbec2707c0e`）。

## 統合回帰・受け入れ

- 統合回帰631スイート（compiler164の627＋新規4）
  全exit 0。realuse_a系36件は並列競合回避のため直列
  実行。初回は1件失敗（compiler137の裸のトークン参照
  ConstrainTo(stem) がglyph内項目名stemの具体策に
  横取りされた）し、glyph内項目名の発火を代入の形に
  限定して単独再実行で61/61 PASSを確認したうえで、
  記録済み630件を引き継いで未完了分のみ再実行し、
  631件全exit 0を確認した（期待緩和なし）。
  結果は `logs/compiler165-integration-regression.log`。
- 受け入れは分母を分けて単独実行し
  **PASS 31 / FAIL 0 / 全31件**（分母は31件のみ）。
  ログは `logs/compiler165-acceptance.out`。

## 成果物

- 作業用draft ZIP
  `TrueSharp-7.1.0-beta2+compiler165-draft.zip` を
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
- gujarati例の実シェーパ・描画は未検証。床除算の
  二項専用尾は未寄せのまま。空値CLIオプションは
  パス取り消しとして現行利用があり判断待ち。Hamming
  符号化の実インタプリタ実行・生成フォントの実
  ラスタライザ描画は未検証。Standalone輪郭借用に
  使えるUPEM 2048書体はこのマシンでは使用済みの
  ため再利用が続く。
