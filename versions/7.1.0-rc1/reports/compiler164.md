# 第百六十二弾（compiler164）統合報告

beta2保守モード第35弾。本人指示「より良くなる方向で」。
能動的FAIL掘り（K08感度拡大・敵対的オブジェクト上書き探索）
は再開していない。版番号は7.1.0-beta2のまま。
GA・凍結・完了宣言ではない。

## A 実使用検証

UTF-8符号化（コードポイント5件を符号化13バイトへ、
復号とチェックサム14976をPythonのUTF-8コーデックで
照合、輪郭はLiberation Mono Regularの#を借用。UPEM 2048
書体はcompiler130〜163で全て使用済みのため未使用グリフ・
役割で再利用）、Noto Sans Bassa Vahヒンティング（未
ヒンティング書体へppem帯・ステムトークン、cvt新規作成を
実測）、Noto Sans Buhid改造で必須3用途を実行した。
意味論バグは踏まず、修正は全て `diag_catalog.py` の
診断表示・具体策である（UTF-8系の宣言／型／関数／
メンバー案内、Bassa Vah文字／Buhid文字名セレクタTH004、
TH071別名56件等。一般名は同行のグリフ範囲で振り分け、
既存のElbasan文字・チェロキー文字案内は不変）。

- 新規 `test_compiler164_realuse_a.py` 102/102 PASS。
  正常入力3件の生成バイトは編集前とSHA-256一致。

## B 前弾申し送り処理

- 判断待ち8件をcompiler163とは別の判別変形で再測定し、
  現行挙動を固定＋判断材料を整理した。本体コードは
  系統Bでは変更していない（仕様判断・受理範囲変更が
  要るものは勝手に決めていない）。
- 表示摩擦12系統157件は統合時に全て具体策追加のみで
  修正した（誤誘導は文案差し替え。診断コード・位置・
  受理範囲・生成バイト不変）:
  高さ・ステム名（overshootBottom／blueValue／mainStem／
  snapWidth／gridSnap／mathAxis／underlinePosition／
  strikeoutPosition／capHt／xHt／baseHt、BASE／CAPは
  汎用raw_pt案内から高さ案内へ）、glyph内項目名
  （bounds／order／category／script／language／export／
  visible／locked／color／layer／master／instance／
  style／family／version／copyright／license、units／
  upm／grid、scale／rotation／transform／matrix／
  offset／center、left／right／top／bottom、ppem）、
  metrics内項目名（vAdvance／advanceY、ligature／
  anchor、bboxWidth／bboxHeight、em／units／scale、
  advance2／lsbX／rsbX、right）、型名（u64、never／
  unknown、num、angle／pt／rem、Px／INT）、トップレベル
  ブロック誤記（os2／GDEF／hdmx／DSIG／EBDT／CBDT／
  CPAL、HVAR／VVAR、BASE／JSTF／marks／ligatures／
  alternates、styles／sources／exports／config／
  copyright／license／version／family／style／weight／
  width／units／grid、characters／codepoints／
  encoding、compose、kerning2／metrics2／tokens2／
  glyph2）、fpgm内キーワード誤記（yield／routine、
  native／template／generic、sealed／internal／
  friend／operator）、prep内キーワード誤記（define／
  extern／own、out／inout、integer）、メソッド誤記
  （Scale／Rotate、Dist／Distance、Delta／Push／Pull、
  Midpoint、Width／Height）、kerning内名前の誤誘導修正
  （kerning／pairValue／kernValue／leftClass／
  rightClass／firstGlyph／secondGlyph／glyph1／
  glyph2／adjust／adjustment／exceptions／overrides／
  rule／entry／record／PairPos／KernPair／KERN／
  Pair2はラムダ案内ではなくkerningのpair形を案内。
  発火はkerningブロック内＋`=>`付きに限定し、本物の
  ラムダ式の案内は不変）、boolの使用箇所（px／funits
  型へのtrue、metrics lsb、kerning値、compose
  オフセット）、重複項目・pair（metrics項目重複・
  kerning同一pair重複。診断位置が2つ目の項目／pairに
  ある場合に限定し、重複ブロック案内は不変）、`//` の
  引数・添字・属性文脈（Shift／ConstrainTo引数・tape
  添字・Render属性。診断列が文脈範囲内にある場合に
  限定し、pair名・Contour添字の既存案内は不変）。
  `test_compiler164_handoff_b.py` の素ピン・誤誘導
  ピンは新文面ピンへ更新した（期待緩和なし）。
- 新規 `test_compiler164_handoff_b.py` 346/346 PASS。

## C 例／チュートリアル／FAQ

- 新規例 `examples/bengali-letters.tsharp`＋
  `examples/outline-bengali.json`（ベンガル文字7字＋
  space。警告なし生成1588バイト、exit 0、cmap
  Format 4／12とも8件。結合字・repha・前置母音記号の
  並べ替え・nukta合成は行われないこと、名前の罠等を
  実測して文書化）。
- examples/README・docs/examples.md・tutorial第2.38節・
  faqへ実測挙動のみ同期。MANIFEST.in／setup.py追随を
  機械照合（examples 78件一致）。
- 新規 `test_compiler164_examples_c.py` 130/130 PASS。
  実シェーパの結合・並べ替え・描画は未検証と明記。

## D 診断・CLI使い勝手と性能

- CLI・設定・輪郭JSONの未知指定への具体ヒントを拡充
  （実測で素の文面を確認したもののみ。CLI未知フラグ
  80件追加でヒント表1605→1685件、設定の不在表
  1494→1574件、enum表355→382件、selector-band単位、
  輪郭JSONフィールド等）。
  受理範囲・診断コード・終了コード・生成バイト不変。
- 性能（結果不変）: `_glyph_name_suggestions` の
  `normalized()` で区切り文字削除を `re.sub` から
  `str.translate` へ替え、区切り文字なしの名前は
  `casefold()` だけにした。等価性ランダム500件＋
  境界28件で不一致0。大リスト5000×5000で中央値
  9402.4→4269.0μs/回。性能保証の宣言ではない。
- 新規 `test_compiler164_cli_d.py` 140/140 PASS。
  前弾テスト155〜163のヒント総数ピンを追随。

## 統合修正

- 系統Bの表示摩擦候補12系統157件を `diag_catalog.py`
  へ具体策追加のみで取り込み、全件で具体策が出る
  こと・診断コードと位置が不変であることを実測した。
  系統Aの追記（UTF-8系・Bassa Vah文字／Buhid文字）
  とは重複・競合なし。kerning内名前はkerning
  ブロック内＋`=>`付き、重複項目・pairは診断位置が
  2つ目の項目／pairにある場合、`//` は診断列が
  Shift／ConstrainTo引数・tape添字・Render属性の
  文脈範囲内にある場合に発火を限定し、既存案内
  （本物のラムダ式、重複ブロック、pair名・Contour
  添字）を壊していない。`//` の診断位置は `//` 自体
  ではなく引数式の内側にあることを実測して発火条件を
  合わせた。
  `test_compiler164_handoff_b.py` の素ピンを新文面
  ピンへ更新し346/346 PASS、関連既存
  `test_compiler163_handoff_b.py` 259/259、
  `test_compiler162_handoff_b.py`（重複pair／項目
  ピンを文面追随）、`test_compiler161_handoff_b.py`
  （ShiftX引数 `//` ピンを文面追随）、
  `test_compiler160_handoff_b.py`（ConstrainTo引数
  `//` ピンを文面追随）も全PASS（期待緩和なし）。

## 仕様変更履歴164について

追記していない。言語条項・診断コード・生成意味論への
変更はなく（診断文面・具体策、CLIヒント・案内、例・文書、
結果同一の高速化のみ）。仕様
`spec/truesharp-spec-7.1.0-rc1-draft.md` のSHA-256は
前弾と一致し不変であることを照合した
（`03f55a189cb5d2aa86985ab033fb67e23ca715b800fe82a479302cbec2707c0e`）。

## 統合回帰・受け入れ

- 統合回帰627スイート（compiler163の623＋新規4）
  全exit 0。realuse_a系35件は並列競合回避のため直列
  実行。初回は2件失敗（compiler158／159のShift引数
  `//` 無ヒントピンが候補12の具体策追加に未追随、
  各1件）し、文面追随して再実行した。実行中に
  ランタイム再起動でランナーが中断したが、記録済み
  581件を引き継いで再開し、再開直後に実フォントが
  一時的に見つからずrealuse_a系5件が失敗したため、
  単独再実行で全PASSを確認したうえで未完了分のみ
  再実行し、627件全exit 0を確認した（期待緩和なし）。
  結果は `logs/compiler164-integration-regression.log`。
- 受け入れは分母を分けて単独実行し
  **PASS 31 / FAIL 0 / 全31件**（分母は31件のみ）。
  ログは `logs/compiler164-acceptance.out`。

## 成果物

- 作業用draft ZIP
  `TrueSharp-7.1.0-beta2+compiler164-draft.zip` を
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
- bengali例の実シェーパ・描画は未検証。床除算の
  二項専用尾は未寄せのまま。空値CLIオプションは
  パス取り消しとして現行利用があり判断待ち。UTF-8
  符号化の実インタプリタ実行・生成フォントの実
  ラスタライザ描画は未検証。Standalone輪郭借用に
  使えるUPEM 2048書体はこのマシンでは使用済みの
  ため再利用が続く。
