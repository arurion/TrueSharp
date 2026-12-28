# 第百六十弾（compiler162）統合報告

beta2保守モード第33弾。本人指示「より良くなる方向で」。
能動的FAIL掘り（K08感度拡大・敵対的オブジェクト上書き探索）
は再開していない。版番号は7.1.0-beta2のまま。
GA・凍結・完了宣言ではない。

## A 実使用検証

ランレングス符号化（"aaabbbbcdd" を符号化・復号し、
チェックサム5430を独立Pythonシミュレーションで照合、
輪郭はIPAGothicの#を借用）、Noto Sans Old North Arabian
ヒンティング（未ヒンティング書体へppem帯・ステムトークン、
cvt新規作成を実測）、Noto Sans Shavian改造で必須3用途を
実行した。意味論バグは踏まず、修正は全て
`diag_catalog.py` の診断表示・具体策である（RLE・圧縮・
ラン・組・列の宣言／型／関数／メンバー案内、古代北
アラビア文字／Shavian文字名セレクタTH004、TH071別名
80件等）。

- 新規 `test_compiler162_realuse_a.py` 103/103 PASS。
  正常入力3件の生成バイトは編集前とSHA-256一致。

## B 前弾申し送り処理

- 判断待ち8件をcompiler161とは別の判別変形で再測定し、
  現行挙動を固定＋判断材料を整理した。本体コードは
  系統Bでは変更していない（仕様判断・受理範囲変更が
  要るものは勝手に決めていない）。
- 表示摩擦12系統82件は統合時に全て具体策追加のみで
  修正した（候補9・12は文案差し替え。診断コード・
  位置・受理範囲・生成バイト不変）:
  高さ・ブルー・ステム名（capTop／blueValues／
  familyBlues／otherBlues／stemSnapH／stemSnapV／
  hStem／vStem）、glyph内項目名（boundingBox／
  onCurve／offCurve／phantom／sideBearing／ligature／
  mark／origin／yMin／xMax／yMax／stemWidth／counter／
  serif）、metrics内項目名（bottomSideBearing／
  xOffset／yOffset）、型名（F2DOT14／Fixed／Tag／
  dword／percent／f32）、トップレベルブロック誤記
  （font／table／tables／name／OS2／loca／glyf／GPOS／
  GSUB／layout／features／feature／script／language／
  axes／variation／masters／instances／anchors／
  components／metadata／info／settings／options／
  globals）、fpgm内キーワード誤記（lambda／await／
  subroutine／macro／inline／extern／global）、prep内
  キーワード誤記（declare／dim／set／assign）、メソッド
  誤記（MoveToGrid）、kerning内名前の誤誘導修正
  （kern／pair2／left はラムダ案内ではなくkerningの
  pair形を案内。発火はkerningブロック内＋`=>` 付きに
  限定し、本物のラムダ式の案内は不変）、px・boolの
  使用箇所（metrics advance／lsbへのconst px、
  `var x: px = 80.funits;`、tokens `val` の
  `cast<funits>(8.px)`、const pxのWidth.ConstrainTo、
  `var x: bool = 1;`）、`//` の名前文脈
  （glyph／compose名）、空名の不在案内修正（空の
  compose／metrics／kerning名は「グリフ名が空です」と
  案内）。`test_compiler162_handoff_b.py` の素ピン・
  誤誘導ピンは新文面ピンへ更新した（期待緩和なし。
  重複kerning pair／metrics項目・自己composeの素
  ピンは候補外のため現行のまま）。
- 新規 `test_compiler162_handoff_b.py` 219/219 PASS。

## C 例／チュートリアル／FAQ

- 新規例 `examples/malayalam-letters.tsharp`＋
  `examples/outline-malayalam.json`（マラヤーラム文字
  7字＋space。警告なし生成1548バイト、exit 0、cmap
  Format 4／12とも8件。chandrakkala結合字・chillu形成・
  前置母音並べ替え・母音記号配置等は行われず、名前の
  罠、範囲ビットの分離等を実測して文書化）。
- examples/README・docs/examples.md・tutorial第2.36節・
  faqへ実測挙動のみ同期。MANIFEST.in／setup.py追随を
  機械照合（examples 74件一致）。
- 新規 `test_compiler162_examples_c.py` 139/139 PASS。
  実シェーパの結合・配置・描画は未検証と明記。

## D 診断・CLI使い勝手と性能

- CLI・設定・輪郭JSONの未知指定への具体ヒントを拡充
  （実測で素の文面を確認したもののみ。CLI未知フラグ
  80件追加でヒント表1445→1525件、設定の不在表
  1334→1414件、enum表301→328件、selector-band単位、
  輪郭JSONフィールド等）。
  受理範囲・診断コード・終了コード・生成バイト不変。
- 性能（結果不変）: `_outline_note_lines` で表示する
  候補10件だけを整形するようにした。等価性ランダム
  500件＋境界・大きいケース8件で不一致0。候補2588件で
  中央値390.8→2.9μs/回、候補100件で17.4→2.9μs/回。
  候補10件以下・空では改善なし（差は測定ノイズ範囲）。
  性能保証の宣言ではない。
- 新規 `test_compiler162_cli_d.py` 103/103 PASS。
  前弾テスト155〜161のヒント総数ピンを追随。

## 統合修正

- 系統Bの表示摩擦候補12系統（82件）を
  `diag_catalog.py` へ具体策追加のみで取り込み、
  全件で具体策が出ること・診断コードと位置が不変で
  あることを実測した。系統Aの追記（RLE系・古代北
  アラビア文字／Shavian文字）とは重複・競合なし。
  kerning内名前はkerningブロック内＋`=>` 付きに
  発火を限定し、本物のラムダ式案内を壊していない。
  `test_compiler162_handoff_b.py` の素ピンを新文面
  ピンへ更新し219/219 PASS、関連既存
  `test_compiler161_handoff_b.py` も209/209 PASS
  （期待緩和なし）。

## 仕様変更履歴162について

追記していない。言語条項・診断コード・生成意味論への
変更はなく（診断文面・具体策、CLIヒント・案内、例・文書、
結果同一の高速化のみ）。仕様
`spec/truesharp-spec-7.1.0-rc1-draft.md` のSHA-256は
前弾と一致し不変であることを照合した
（`03f55a189cb5d2aa86985ab033fb67e23ca715b800fe82a479302cbec2707c0e`）。

## 統合回帰・受け入れ

- 統合回帰619スイート（compiler161の615＋新規4）
  全exit 0。realuse_a系33件は並列競合回避のため直列
  実行。初回は2件失敗（compiler153の空名文面ピンが
  候補12の文案差し替えに未追随、compiler160の
  `compose("H" // 2)` 無ヒントピンへ候補11の案内が
  誤発火）し、前者は文面追随、後者は発火条件を
  `//` の後に文字列リテラルが続く形へ限定して直し、
  両スイートを再実行して全exit 0を確認した
  （期待緩和なし）。
  結果は `logs/compiler162-integration-regression.log`。
- 受け入れは分母を分けて単独実行し
  **PASS 31 / FAIL 0 / 全31件**（分母は31件のみ）。
  ログは `logs/compiler162-acceptance.out`。

## 成果物

- 作業用draft ZIP
  `TrueSharp-7.1.0-beta2+compiler162-draft.zip` を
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
- malayalam例の実シェーパ・描画は未検証。床除算の
  二項専用尾と名前文脈以外の未寄せ尾は未寄せのまま。
  空値CLIオプションはパス取り消しとして現行利用があり
  判断待ち。RLE符号化の実インタプリタ実行・生成
  フォントの実ラスタライザ描画は未検証。
