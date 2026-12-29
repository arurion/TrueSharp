# 第百六十七弾（compiler169）統合報告

beta2保守モード第40弾。本人指示「より良くなる方向で」。
能動的FAIL掘り（K08感度拡大・敵対的オブジェクト上書き探索）
は再開していない。版番号は7.1.0-beta2のまま。
GA・凍結・完了宣言ではない。

## A 実使用検証

Bellman-Ford法（5頂点・10辺、負の辺含む。距離
0/2/7/4/-2、緩和7回、辺走査40回、チェックサム31、
負閉路なしを独立Python実装＋全単純路総当たりで照合。
輪郭はLiberation Mono Regularの未使用グリフ `V` を
再利用。UPEM 2048書体は使用済みのため正直に記録）、
Noto Sans Batakヒンティング（未ヒンティング書体へ
ppem帯＋ステムトークン65.funits、命令0→169/76/55/61
バイト、cvt新規作成）、Noto Sans Ol Chiki改造
（keep-append、命令70→131・80→135バイト、グリフ数・
cvt不変）を実行した。意味論バグは踏まず、修正は全て
`diag_catalog.py` の診断表示・具体策である
（Bellman-Ford系の宣言／型／関数／メンバー案内、
Batak文字／Ol Chiki文字セレクタTH004、TH071別名
104件等。詳細は `reports/compiler169-a.md`）。

- 新規 `test_compiler169_realuse_a.py` 121/121 PASS。
  正常入力3件の生成バイトは編集前とSHA-256一致。

## B 前弾申し送り処理

- 判断待ち8件（床除算尾、空値CLI、複数compose TH050、
  TH068名指し、TH002再分類、高さセレクタ、
  文字列リテラル、tokens px値）をcompiler168とは別の
  判別変形で再測定し、現行挙動を固定＋判断材料を
  整理した（仕様判断・受理範囲変更は勝手に決めて
  いない。詳細は `reports/compiler169-b.md`）。
- 表示摩擦15系統173件は具体策追加のみで修正した
  （診断コード・位置・受理範囲・生成バイト不変。
  173件全て事前に素を実測し、取り込み前後で診断
  コード・位置・終了コード差分0、hello生成バイト
  SHA-256編集前後一致）: 高さ線・ハイフン名（TH010）、
  `*Type` 型名（TH051）、モジュール系ブロック・
  fpgm/prepキーワード（TH001）、StickTo/Squeeze系
  メソッド（TH014）、glyph文字・添字・順序項目
  （TH010）、metrics Amount/Size・バッククォート名・
  kerning正値 `//`（TH001）、単位・bool比較
  （TH023/TH038）、compose循環（TH026）、
  funits←bool代入（TH104）。
- 新規 `test_compiler169_handoff_b.py` 355/355 PASS。

## C 例／チュートリアル／FAQ

- 新規例 `examples/kannada-letters.tsharp`＋
  `examples/outline-kannada.json`（カンナダ文字7字＋
  space。警告なし生成1588バイト、exit 0、cmap
  Format 4／12とも8件。結合字・arkavattu・母音記号の
  並べ替え/分割/配置等は行われないこと、名前の罠を
  実測して文書化）。
- examples/README・docs/examples.md・tutorial第2.43節・
  faqへ実測挙動のみ同期。MANIFEST.in／setup.py追随を
  機械照合（examples 88件一致）。
- 新規 `test_compiler169_examples_c.py` 134/134 PASS。
  実シェーパの結合・並べ替え・配置・描画は未検証と
  明記。

## D 診断・CLI使い勝手と性能

- CLI・設定・輪郭JSONの未知指定への具体ヒントを拡充
  （実測で素の文面を確認したもののみ。未知フラグ80件
  追加でヒント表2005→2085件、設定の不在表
  1894→1974件、enum表490→517件、selector-band
  通貨単位36件、輪郭JSONフィールド80件・kind語12件。
  argparse略記・曖昧接頭辞になる語は実測で除外）。
  受理範囲・診断コード・終了コード・生成バイト不変。
- 性能（結果不変）: `cli_config._normalized_key` を
  有界キャッシュでメモ化。等価性615ケース＋文面
  200ケースで不一致0。中央値で未知キーエラー
  304.6→205.9ms/2000回、正規化のみ
  99.9→3.2ms/20名×2000回。一意キーばかりの場合は
  101.9→120.8msとむしろ遅いことも正直に記録する。
  性能保証の宣言ではない。
- 新規 `test_compiler169_cli_d.py` 141/141 PASS。
  前弾テスト155〜168のヒント総数ピンを追随。

## 統合修正

- `diag_catalog.py` は系統A（Bellman-Ford系・
  Batak/Ol Chiki文字）と系統B（表示摩擦15系統
  173件）が両方編集したが、統合回帰で共存を確認した。
- 統合回帰の初回は643/647で、失敗4件
  （test_compiler156/162/166/167_handoff_b）は
  本弾で具体策が付いた箇所の旧「素である」ピン
  （x-height、自己compose、compose 3-cycle）だった。
  診断コード・位置不変を確認し、新文面ピンへ追随して
  再実行し全PASS（128/128、219/219、367/367、
  359/359。期待緩和なし）。test_compiler168_handoff_b
  の同種ピン4件（自己compose、x-height、バック
  クォート名、px==funits）も追随し342/342 PASS。

## 仕様変更履歴169について

追記していない。言語条項・診断コード・生成意味論への
変更はなく（診断文面・具体策、CLIヒント・案内、例・文書、
結果同一の高速化のみ）。仕様
`spec/truesharp-spec-7.1.0-rc1-draft.md` のSHA-256は
前弾と一致し不変であることを照合した
（`03f55a189cb5d2aa86985ab033fb67e23ca715b800fe82a479302cbec2707c0e`）。

## 統合回帰・受け入れ

- 統合回帰647スイート（compiler168の643＋新規4）
  全exit 0。realuse_a系40件は並列競合回避のため直列
  実行。初回失敗4件は上記のとおりピン追随・再実行で
  全PASS。結果は
  `logs/compiler169-integration-regression.log`。
- 受け入れは分母を分けて単独実行し
  **PASS 31 / FAIL 0 / 全31件**（分母は31件のみ）。
  ログは `logs/compiler169-acceptance.out`。

## 成果物

- 作業用draft ZIP
  `TrueSharp-7.1.0-beta2+compiler169-draft.zip` を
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
  仕様判断待ち（判断待ち8件は本弾でも未変更）。
- kannada例の実シェーパ・描画は未検証。床除算の
  二項専用尾は未寄せのまま。空値CLIオプションは
  パス取り消しとして現行利用があり判断待ち。
  Bellman-Fordの実インタプリタ実行・生成フォントの
  実ラスタライザ描画は未検証。
  Standalone輪郭借用に使えるUPEM 2048書体はこの
  マシンでは使用済みのため再利用が続く。
