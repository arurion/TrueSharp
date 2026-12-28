# 第百五十九弾（compiler161）統合報告

beta2保守モード第32弾。本人指示「より良くなる方向で」。
能動的FAIL掘り（K08感度拡大・敵対的オブジェクト上書き探索）
は再開していない。版番号は7.1.0-beta2のまま。
GA・凍結・完了宣言ではない。

## A 実使用検証

Base64符号化（"hinting!" の8バイトから
"aGludGluZyE=" を得て、Pythonのbase64モジュールで
出力文字列そのものまで照合）、Noto Sans Old South
Arabianヒンティング（未ヒンティング書体へppem帯・
ステムトークン、cvt新規作成を実測）、Noto Sans
Avestan改造で必須3用途を実行した。意味論バグは
踏まず、修正は全て `diag_catalog.py` の診断表示・
具体策である（Base64・バイト列・符号化宣言／関数・
メンバー案内、古代南アラビア文字／アヴェスター文字名
セレクタTH004、TH071別名86件等）。

- 新規 `test_compiler161_realuse_a.py` 95/95 PASS。
  正常入力3件の生成バイトは編集前とSHA-256一致。

## B 前弾申し送り処理

- 判断待ち8件をcompiler160とは別の判別変形で再測定し、
  現行挙動を固定＋判断材料を整理した。本体コードは
  系統Bでは変更していない（仕様判断・受理範囲変更が
  要るものは勝手に決めていない）。
- 表示摩擦8系統は統合時に全て具体策追加のみで修正した
  （診断コード・位置・受理範囲・生成バイト不変）:
  高さ名の取りこぼし（descenderHeight／meanLine／
  medianLine／descenderLine／capLine／figureHeight／
  liningHeight／oldstyleHeight／blueZone／
  alignmentZone）、glyph内項目名（name／codePoint／
  components／anchors／anchor／composite／simple／
  hinted／unitsPerEm）、metrics内項目名（xAdvance／
  yAdvance／horizontalAdvance／horizontalBearing／
  verticalBearing／minX／maxX／minY／maxY）、型名
  （size／dimension／coordinate／FWord／UFWord／
  scalar）、トップレベルブロック誤記（glyphs／
  functions／constants／variables／pairs／hinting／
  instructions／cvt／cmap／head／hhea／maxp／post／
  gasp）、fpgm内キーワード誤記（procedure／method／
  import／include／export。仕様2.5.1節の予約語表と
  文法に取り込み・公開の形がないことを事実確認して
  文案を採用した）、文字列名・文字列リテラル（空名
  TH043、三重引用符、リテラル改行・制御文字・DEL、
  f文字列、metrics／kerning名の連結）、const pxの
  使用箇所（kerning値・composeオフセットへのpx const）。
  `test_compiler161_handoff_b.py` の素ピンは新文面
  ピンへ更新した（期待緩和なし）。
- 新規 `test_compiler161_handoff_b.py` 209/209 PASS。

## C 例／チュートリアル／FAQ

- 新規例 `examples/sinhala-letters.tsharp`＋
  `examples/outline-sinhala.json`（シンハラ文字7字＋
  space。警告なし生成1568バイト、exit 0、cmap Format
  4／12とも8件。al-lakuna結合字・前置母音並べ替え・
  母音記号配置等は行われず、名前の罠、範囲ビットの
  分離等を実測して文書化）。
- examples/README・docs/examples.md・tutorial第2.35節・
  faqへ実測挙動のみ同期。MANIFEST.in／setup.py追随を
  機械照合（examples 72件一致）。
- 新規 `test_compiler161_examples_c.py` 133/133 PASS。
  実シェーパの結合・配置・描画は未検証と明記。

## D 診断・CLI使い勝手と性能

- CLI・設定・輪郭JSONの未知指定への具体ヒントを拡充
  （実測で素の文面を確認したもののみ。CLI未知フラグ
  80件追加でヒント表1365→1445件、設定の不在表
  1254→1334件、enum表274→301件、selector-band単位、
  輪郭JSONフィールド等）。
  受理範囲・診断コード・終了コード・生成バイト不変。
- 性能（結果不変）: `_reference_counts` でグリフ件数を
  カテゴリ走査の中で数えるようにした（除去可能gidの
  統合形は遅く測れたためリスト内包表記のまま）。
  等価性ランダム500件＋境界・大きいケース6件で
  不一致0。参照2588件・除去可能半分・単一カテゴリで
  中央値736.7→715.2μs、除去可能全件・複数カテゴリで
  1368.8→1331.9μs、空で0.7→0.4μs。全ケースで
  中央値・最小値とも改善した。性能保証の宣言ではない。
- 新規 `test_compiler161_cli_d.py` 105/105 PASS。
  前弾テスト155〜160のヒント総数ピンを追随。

## 統合修正

- 系統Bの表示摩擦候補8系統（63件）を
  `diag_catalog.py` へ具体策追加のみで取り込み、
  全件で具体策が出ること・診断コードと位置が不変で
  あることを実測した。系統Aの追記（Base64系・古代
  南アラビア文字／アヴェスター文字）とは重複・競合
  なし。文字列系は診断位置（3つ目の引用符、fの後の
  引用符、改行・制御文字自体）に合わせて案内を付けた。
  `test_compiler161_handoff_b.py` の素ピンを新文面
  ピンへ更新し209/209 PASS、関連既存
  `test_compiler160_handoff_b.py` も176/176 PASS
  （期待緩和なし）。

## 仕様変更履歴161について

追記していない。言語条項・診断コード・生成意味論への
変更はなく（診断文面・具体策、CLIヒント・案内、例・文書、
結果同一の高速化のみ）。仕様
`spec/truesharp-spec-7.1.0-rc1-draft.md` のSHA-256は
前弾と一致し不変であることを照合した
（`03f55a189cb5d2aa86985ab033fb67e23ca715b800fe82a479302cbec2707c0e`）。

## 統合回帰・受け入れ

- 統合回帰615スイート（compiler160の611＋新規4）
  全exit 0。realuse_a系32件は並列競合回避のため直列
  実行。初回失敗なし。
  結果は `logs/compiler161-integration-regression.log`。
- 受け入れは分母を分けて単独実行し
  **PASS 31 / FAIL 0 / 全31件**（分母は31件のみ）。
  ログは `logs/compiler161-acceptance.out`。

## 成果物

- 作業用draft ZIP
  `TrueSharp-7.1.0-beta2+compiler161-draft.zip` を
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
- sinhala例の実シェーパ・描画は未検証。床除算の
  二項専用尾は未寄せのまま。空値CLIオプションは
  パス取り消しとして現行利用があり判断待ち。
  Base64符号化の実インタプリタ実行・生成フォントの
  実ラスタライザ描画は未検証。
