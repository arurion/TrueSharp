# 第百五十八弾（compiler160）統合報告

beta2保守モード第31弾。本人指示「より良くなる方向で」。
能動的FAIL掘り（K08感度拡大・敵対的オブジェクト上書き探索）
は再開していない。版番号は7.1.0-beta2のまま。
GA・凍結・完了宣言ではない。

## A 実使用検証

Sobel-X畳み込み（5x5画像・3x3カーネル、四重while、
内側出力[80, 720, 720]×3・合計4560・最大720を独立
Pythonシミュレーションで照合）、Noto Sans Old Permic
ヒンティング（未ヒンティング書体へppem帯・ステム
トークン、cvt新規作成を実測）、Noto Sans Deseret改造で
必須3用途を実行した。意味論バグは踏まず、修正は全て
`diag_catalog.py` の診断表示・具体策である（画像・
カーネル・フィルタ宣言／関数・メンバー案内、古代
ペルミ文字／デセレット文字名セレクタTH004、TH071
別名123件等）。

- 新規 `test_compiler160_realuse_a.py` 96/96 PASS。
  正常入力3件の生成バイトは編集前とSHA-256一致。

## B 前弾申し送り処理

- 判断待ち8件をcompiler159とは別の判別変形で再測定し、
  現行挙動を固定＋判断材料を整理した。本体コードは
  系統Bでは変更していない（仕様判断・受理範囲変更が
  要るものは勝手に決めていない）。
- 表示摩擦7系統は統合時に全て具体策追加のみで修正した
  （診断コード・位置・受理範囲・生成バイト不変）:
  高さ名の降下側・行間系（sTypoDescender／
  usWinDescent／typoDescender／hheaDescender／
  descenderDepth／typoLineGap／winAscent／winDescent／
  overshootLine／underscorePosition）、glyph内項目名
  （glyphId／gid／xMin／bbox／unicodeValue／charCode／
  postName／component／points／outline）、metrics内
  項目名（leftBearing／rightBearing／tsb／bsb／
  topSideBearing／verticalAdvance／advanceX／origin／
  vOrigin）、型名（length／decimal／fixed／F2Dot14／
  float32／word／text／auto）、トップレベルブロック・
  キーワード誤記（preps／prepare／fpgms／cvts／
  tokenss／metricss／kernings、proc／sub）、裸
  セレクタ（Left／Right／Top／Bottom／Leftmost／
  Rightmost／Width／Extremes、Contour／VerticalPair／
  HorizontalBar）、文字列名のBOM・連結。
  `test_compiler160_handoff_b.py` の素ピンは新文面
  ピンへ更新した（期待緩和なし）。
- 新規 `test_compiler160_handoff_b.py` 176/176 PASS。

## C 例／チュートリアル／FAQ

- 新規例 `examples/myanmar-letters.tsharp`＋
  `examples/outline-myanmar.json`（ミャンマー文字7字＋
  space。警告なし生成1552バイト、exit 0、cmap Format
  4／12とも8件。kinzi・重ね・medial・母音記号配置・
  前置母音並べ替え等は行われず、名前の罠、sectionの
  U+00A7行きも入ること等を実測して文書化）。
- examples/README・docs/examples.md・tutorial第2.34節・
  faqへ実測挙動のみ同期。MANIFEST.in／setup.py追随を
  機械照合（examples 70件一致）。
- 新規 `test_compiler160_examples_c.py` 135/135 PASS。
  実シェーパの結合・配置・描画は未検証と明記。

## D 診断・CLI使い勝手と性能

- CLI・設定・輪郭JSONの未知指定への具体ヒントを拡充
  （実測で素の文面を確認したもののみ。CLI未知フラグ
  80件追加でヒント表1285→1365件、設定の不在表
  1174→1254件、enum表247→274件、selector-band単位、
  輪郭JSONフィールド等）。
  受理範囲・診断コード・終了コード・生成バイト不変。
- 性能（結果不変）: `_reference_counts` で空／単一
  カテゴリのリスト（tupleも同様）は直接数え、複数
  カテゴリは従来どおりキャッシュ経由とし、貼り付け
  可能リストの和集合を1つの集合への in-place update
  にした。等価性ランダム500件＋境界・大きいケース
  6件で不一致0。参照2588件・除去可能半分・単一
  カテゴリで中央値909.0→735.9μs、除去可能なしで
  832.4→608.6μs、カテゴリなしで781.4→590.7μs、
  複数カテゴリでも1504.9→1470.8μs。空ケースでは
  改善なし（0.7→0.7μs）も正直に記録。性能保証の
  宣言ではない。
- 新規 `test_compiler160_cli_d.py` 92/92 PASS。
  前弾テスト155〜159のヒント総数ピンを追随。

## 統合修正

- 系統Bの表示摩擦候補7系統（60件）を
  `diag_catalog.py` へ具体策追加のみで取り込み、
  全件で具体策が出ること・診断コードと位置が不変で
  あることを実測した。系統Aの追記（画像系・古代
  ペルミ文字／デセレット文字）とは重複・競合なし。
  `test_compiler160_handoff_b.py` の素ピンを新文面
  ピンへ更新し176/176 PASS、関連既存
  `test_compiler159_handoff_b.py` も167/167 PASS
  （期待緩和なし）。

## 仕様変更履歴160について

追記していない。言語条項・診断コード・生成意味論への
変更はなく（診断文面・具体策、CLIヒント・案内、例・文書、
結果同一の高速化のみ）。仕様
`spec/truesharp-spec-7.1.0-rc1-draft.md` のSHA-256は
前弾と一致し不変であることを照合した
（`03f55a189cb5d2aa86985ab033fb67e23ca715b800fe82a479302cbec2707c0e`）。

## 統合回帰・受け入れ

- 統合回帰611スイート（compiler159の607＋新規4）
  全exit 0。realuse_a系31件は並列競合回避のため直列
  実行。初回失敗なし（実行中にサービス再起動で
  ランナーが止まったため、完了済み224件を除いて
  再開し全611件を完走した。テスト失敗ではない）。
  結果は `logs/compiler160-integration-regression.log`。
- 受け入れは分母を分けて単独実行し
  **PASS 31 / FAIL 0 / 全31件**（分母は31件のみ）。
  ログは `logs/compiler160-acceptance.out`。

## 成果物

- 作業用draft ZIP
  `TrueSharp-7.1.0-beta2+compiler160-draft.zip` を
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
- myanmar例の実シェーパ・描画は未検証。床除算の
  二項専用尾は未寄せのまま。空値CLIオプションは
  パス取り消しとして現行利用があり判断待ち。
  Sobel畳み込みの実インタプリタ実行・生成フォントの
  実ラスタライザ描画は未検証。
