# 第百六十四弾（compiler166）統合報告

beta2保守モード第37弾。本人指示「より良くなる方向で」。
能動的FAIL掘り（K08感度拡大・敵対的オブジェクト上書き探索）
は再開していない。版番号は7.1.0-beta2のまま。
GA・凍結・完了宣言ではない。

## A 実使用検証

Kahnトポロジカルソート（7頂点・9辺、入次数・キューを
tapeで管理し順序 [3, 1, 4, 2, 0, 6, 5]・重み付き
チェックサム96・詰めた順序3142065を独立Python実装で
照合。全辺で始点が終点より前に来ることも照合。
輪郭はLiberation Mono Regularの!を借用。UPEM 2048書体は
compiler130〜165で全て使用済みのため未使用グリフ・役割で
再利用）、Noto Sans Tagalogヒンティング（未ヒンティング
書体へppem帯・ステムトークン、cvt新規作成を実測）、
Noto Sans Tai Le改造で必須3用途を実行した。
意味論バグは踏まず、修正は全て `diag_catalog.py` の
診断表示・具体策である（トポロジカルソート系の宣言／型／
関数／メンバー案内、Tagalog文字／Tai Le文字名セレクタ
TH004、TH071別名56件等。一般名は同行のグリフ範囲で
振り分け、既存のHanunoo文字・Osmanya文字・Buhid文字
案内は不変）。

- 新規 `test_compiler166_realuse_a.py` 103/103 PASS。
  正常入力3件の生成バイトは編集前とSHA-256一致。

## B 前弾申し送り処理

- 判断待ち8件をcompiler165とは別の判別変形で再測定し、
  現行挙動を固定＋判断材料を整理した。本体コードは
  系統Bでは変更していない（仕様判断・受理範囲変更が
  要るものは勝手に決めていない）。
- 表示摩擦12系統159件は統合時に全て具体策追加のみで
  修正した（誤誘導は文案差し替え。診断コード・位置・
  受理範囲・生成バイト不変）:
  高さ線名（cap_height_line／shoulder／waist／crossBar／
  middleLine／touchLine／capLineTop／figureLine／
  liningFigure／oldStyleLine／superiorLine／
  inferiorLine／numeratorLine／denominatorLine／
  ideographicBaseline／mathematicalBaseline）、
  ステム／ブルー／スナップ名（blueZoneTop／stemZone／
  snapTop／snapBottom／gridZone／zoneLine／snapValue／
  hintZone／stemTopLine／stemBottomLine／blueTopLine／
  blueBottomLine／snapZoneTop／snapZoneBottom／
  gridZoneTop／blueZoneHeight）、
  glyph内項目名（sortOrder／className／sortIndex／
  glyphClass／glyphCategory／glyphGroup／glyphTag／
  glyphNote／glyphColor／glyphLayer／displayName／
  unicodeName／productionName／friendlyName／altName／
  alias）、metrics内項目名（topBearing／bottomBearing／
  xMax／yMax／centerX／centerY／hOrigin／bearings／
  leftAdvance／rightAdvance／topAdvance／bottomAdvance／
  advanceVector／kerningValue／kernAmount／
  sidebearings）、型名（signed／signedInt／
  unsignedInt／ubyte、rect／offset／table／record／
  tuple／map／set／dict／hash／reference）、
  トップレベルブロック誤記（prepTable／fpgmTable／
  metricsTable／kerningTable／tokensTable／stab／
  programs／bytecode／assembly／code／program／
  routines、values／dimensions）、fpgm内キーワード
  誤記（handler／listener／observer／subscriber／
  publisher／emitter／receiver／sender／worker／task／
  thread／coroutine／iterator／comparator）、prep内
  キーワード誤記（params／arguments／parameters／args／
  kwargs／options／settings／data／result／output／
  input／temp／temporary／cache）、メソッド誤記
  （Lerp／Normalize／Justify／Bind／Position／Place、
  Flip／Skew／Grow／Shrink／Blend／Mix／Tween／Ease／
  Smooth／Blur）、kerning内名前の誤誘導修正
  （pairKerning／delta／xAdvance／xPlacement／
  yPlacement／pos／positioning／distance／gap／
  tracking／advance／bearing／pairAmount／pairOffset／
  pairSpacing／kernOffsetはラムダ案内ではなくkerningの
  pair形を案内。発火はkerningブロック内＋`=>`付きに
  限定し、本物のラムダ式の案内は不変）、bool・型の
  使用箇所（px引数へのfalse、funits引数へのtrue、
  bool引数への1、int変数へのtrue代入、bool変数への
  1代入。宣言された仮引数型・変数型で発火を限定）、
  `//` のトップレベル・tokens内裸の式（診断位置の行が
  裸の数値式／tokens直後の数値式で始まり、診断列が
  `//` 以内にある場合に限定し、通常の構文案内は不変）。
  `test_compiler166_handoff_b.py` の素ピン・誤誘導
  ピンは新文面ピンへ更新した（期待緩和なし）。
- 新規 `test_compiler166_handoff_b.py` 367/367 PASS。

## C 例／チュートリアル／FAQ

- 新規例 `examples/gurmukhi-letters.tsharp`＋
  `examples/outline-gurmukhi.json`（グルムキー文字7字＋
  space。警告なし生成1588バイト、exit 0、cmap
  Format 4／12とも8件。結合字・pairin形・前置母音
  記号の並べ替え・addakによる重子音等は行われない
  こと、名前の罠等を実測して文書化）。
- examples/README・docs/examples.md・tutorial第2.40節・
  faqへ実測挙動のみ同期。MANIFEST.in／setup.py追随を
  機械照合（examples 82件一致）。
- 新規 `test_compiler166_examples_c.py` 131/131 PASS。
  実シェーパの結合・並べ替え・描画は未検証と明記。

## D 診断・CLI使い勝手と性能

- CLI・設定・輪郭JSONの未知指定への具体ヒントを拡充
  （実測で素の文面を確認したもののみ。CLI未知フラグ
  80件追加でヒント表1765→1845件、設定の不在表
  1654→1734件、enum表409→436件、selector-band単位、
  輪郭JSONフィールド等）。
  受理範囲・診断コード・終了コード・生成バイト不変。
- 性能（結果不変）: `_glyph_name_suggestions` の
  ペア走査でfactsタプルを平坦化し、候補走査を
  インデックス引きへ変えた。等価性ランダム500件＋
  境界・大きいケース30件で不一致0。類似名100×100で
  中央値18341.3→15857.1μs/回、非類似名100×100で
  14939.3→11279.7μs/回、数字入り100×100で
  74967.6→69060.5μs/回、小さい10×10で
  318.9→285.1μs/回。大リスト5000×5000・空では
  改善なしと正直に記録する。性能保証の宣言ではない。
- 新規 `test_compiler166_cli_d.py` 140/140 PASS。
  前弾テスト155〜165のヒント総数ピンを追随。

## 統合修正

- 系統Bの表示摩擦候補12系統159件を `diag_catalog.py`
  へ具体策追加のみで取り込み、全件で具体策が出る
  こと・診断コードと位置が不変であることを実測した
  （取り込み前後の159件でコード・位置の差分0件）。
  系統Aの追記（トポロジカルソート系・Tagalog文字／
  Tai Le文字）とは重複・競合なし。kerning内名前は
  kerningブロック内＋`=>`付き、glyph内項目名は代入の
  形、prep内キーワードはprep内の名前＋コロンの形、
  bool・型の使用箇所は宣言された仮引数型・変数型、
  `//` は裸の数値式の形と診断列に発火を限定し、
  既存案内（本物のラムダ式、裸のトークン参照、
  通常の構文案内、変数宣言時の型不一致案内）を
  壊していない。代入形は同一行の先行する宣言側の
  代入に阻まれないよう全マッチを走査する。
  `test_compiler166_handoff_b.py` の素ピンを新文面
  ピンへ更新し367/367 PASS、関連既存
  `test_compiler165_handoff_b.py` 352/352、
  `test_compiler164_handoff_b.py` 346/346、
  `test_compiler163_handoff_b.py` 259/259、
  `test_compiler162_handoff_b.py` 219/219、
  `test_compiler161_handoff_b.py` 209/209、
  `test_compiler160_handoff_b.py` 176/176、
  `test_compiler159_handoff_b.py` 167/167、
  `test_compiler158_handoff_b.py` 179/179、
  `test_compiler157_handoff_b.py` 155/155、
  `test_compiler156_handoff_b.py` 128/128、
  `test_compiler155_handoff_b.py` 113/113も全PASS
  （期待緩和なし、文面追随は不要だった）。

## 仕様変更履歴166について

追記していない。言語条項・診断コード・生成意味論への
変更はなく（診断文面・具体策、CLIヒント・案内、例・文書、
結果同一の高速化のみ）。仕様
`spec/truesharp-spec-7.1.0-rc1-draft.md` のSHA-256は
前弾と一致し不変であることを照合した
（`03f55a189cb5d2aa86985ab033fb67e23ca715b800fe82a479302cbec2707c0e`）。

## 統合回帰・受け入れ

- 統合回帰635スイート（compiler165の631＋新規4）
  全exit 0。realuse_a系37件は並列競合回避のため直列
  実行。初回はランタイム再起動で335件記録時点で
  中断し、記録済み335件を引き継いで未完了分のみ
  再実行して635件全exit 0を確認した。結果は
  `logs/compiler166-integration-regression.log`。
- 受け入れは分母を分けて単独実行し
  **PASS 31 / FAIL 0 / 全31件**（分母は31件のみ）。
  ログは `logs/compiler166-acceptance.out`。

## 成果物

- 作業用draft ZIP
  `TrueSharp-7.1.0-beta2+compiler166-draft.zip` を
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
- gurmukhi例の実シェーパ・描画は未検証。床除算の
  二項専用尾は未寄せのまま。空値CLIオプションは
  パス取り消しとして現行利用があり判断待ち。
  トポロジカルソートの実インタプリタ実行・閉路入力・
  生成フォントの実ラスタライザ描画は未検証。
  Standalone輪郭借用に使えるUPEM 2048書体はこの
  マシンでは使用済みのため再利用が続く。
