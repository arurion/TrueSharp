# compiler139 統合報告（第百三十七弾・保守モード実使用改善と申し送り処理）

beta2宣言後の保守モード第10弾。能動的FAIL掘り
（K08感度拡大・敵対的オブジェクト上書き探索）は
再開せず、実使用検証・前弾申し送り処理・例と文書・
CLI/診断使い勝手と実測に基づく高速化を行った。
4系統並行＋統合直列。版番号は上げていない
（7.1.0-beta2のまま）。GA・凍結・完了宣言ではない。
残FAIL・既知制限はLIMITATIONS.mdのとおり残る。

## A 実使用検証（診断表示の改善）

必須3用途をcompiler130〜138とは別の実例・実フォント
（ハノイの塔5枚・明示スタック31手、Liberation Mono
Bold の yen/euro/cent、FreeMono Oblique §/¶
keep-append）で実行した。意味論バグは踏まず、
修正は全て `diag_catalog.py` の診断表示である。

- 再帰・`#define`・using/namespace・fi/done・tape宣言形・
  C風/varなし宣言・ポインタ/配列引数・`.cast<px>()`・
  `glyph(0xA5)`／`glyph(U+00A5)`・開いたwhen帯・
  `token.stem`／`Token.stem`・`length(t)`・裸の
  `AlignToGrid()`・sign/gcd/swap/to_px・`t.length()`・
  括弧なしセレクタメソッド・負のtape添字・Bar/Slash/Arm
  セレクタ・GridFit/Constrain/Width.Set/Contour.length・
  `.funits` なしカーニング対値・`glyph("euro")` 等の
  別名解決など、素の／誤誘導な診断を是正した。
- 新規 `test_compiler139_realuse_a.py` 58/58 PASS。
  正常入力6件の生成バイトはSHA-256一致。
- 環境変動: 統合開始時点で
  `/usr/share/fonts/truetype/freefont/` が消えていた。
  キャッシュ済みdeb
  （fonts-freefont-ttf 20211204+svn4273-2）から復旧して
  回帰を実行した。期待緩和はしていない。

## B 前弾申し送り処理

- `//` 位置寄せを、コメント末尾全体が飲み込まれた
  コード末尾として一意に判別できる形だけ拡張した
  （`truesharp.py` 表示層、diag_catalogのガードと
  ヒント文面を再利用）。式右辺（`7 // y + 1; }`、
  呼び出し／添字／メンバー／括弧形、後続行・EOF報告）と、
  セミコロンなしでも複合式・数値・複合代入で閉じ括弧で
  終わる末尾（`7 // y + 1 }`、EOF `7 // 2 }`、
  `x //= 2 }`）が寄るようになった。裸の識別子で
  セミコロンなし（`7 // y }`／`7 // TODO }`）と閉じ括弧の
  ない裸のEOF末尾（`7 // 2`）は散文と区別できないため
  寄せず、誤寄せ許容範囲の判断待ちとして残す。
  compiler138旧固定2件（式右辺未寄せ・EOFセミコロンなし
  未寄せ）は統合で新挙動へ更新し、docs/cli-reference.md・
  docs/faq.mdの `//` 形記載を同期した。
- 空値CLIオプション（`--output=` 等）は受理範囲変更に
  なるため決めず、全値オプションの現行挙動（不整合含む）を
  判断材料として固定のみ。
- 複数compose文TH050・TH068正確な競合名指しは
  中核修正／診断詳細拡張待ち、TH002再分類・
  高さセレクタ・文字列リテラル・tokens px値は
  仕様判断待ちとして現行挙動固定のみ。
- 新規 `test_compiler139_handoff_b.py` 64/64 PASS。

## C 例／チュートリアル／FAQ

- 新規例 `examples/whitespace.tsharp`＋
  `examples/outline-whitespace.json`（space／NBSP
  U+00A0／en U+2002／em U+2003／figure U+2007／
  punctuation U+2008／thin U+2009／ZWSP U+200B、
  全て空白・明示送り幅。読み戻しでグリフ順・輪郭0・
  cmap Format 4/12・hmtx・prep/fpgm/GPOS/GDEF無しを
  実測。metrics省略時の既定、慣習送り幅が強制されない
  こと、nbspace/emspace/uni00A0がバインドしないこと、
  リテラル空白文字のバインド、空白グリフへの制約
  TH004・compute TH069等も実測固定）。
- examples/README・docs/examples.md・tutorial
  第2.13節・faqへ実測挙動のみ同期。MANIFEST.in／
  setup.py追随を機械照合。
- 新規 `test_compiler139_examples_c.py` 30/30 PASS。
  行分割・両端揃え・シェーピング・ラスタライザ描画は
  未検証と明記。

## D 診断・CLI使い勝手と性能

- 設定TOML（非文字列・空の列挙値、空のパス、日時パス、
  真偽値の数値・文字列表記、引用符付き整数、負の
  selector_band/gid、uni0041／`&#x41;`／グリフ名の
  コードポイント、`[[modify.glyphs]]` 非テーブル要素、
  空白入り・裸のキー、同行テーブルヘッダ、
  `check = tru`／`truee`、裸の列挙値タイプミス、
  閉じていない文字列・配列、空テーブルヘッダ、
  先行ゼロ整数）と輪郭JSON（各階層のスカラー／null、
  添字キー輪郭、null輪郭・頂点、unitsPerEm
  `"2,048"`／true、単位・16進接頭辞付き文字列座標、
  onCurve `"1"`／1.0、重複キー、不正エスケープ、
  ZIP／XML／ソース誤投入、裸の `true` ファイル）への
  具体ヒント。輪郭フォント側もZIP／XML／テキストを
  名指しする。受理範囲・診断コード（TH070／TH072）・
  終了コードは不変。統合でdocs/cli-reference.md・
  docs/faq.mdへ同期。
- 性能（結果不変）: 単一輪郭グリフの変換を一般ループの
  管理なしで処理（他は一般経路へフォールバックし診断・
  優先順位は同一）、輪郭フォント変換のint座標フィルタ
  （スケール付き複合のfloatは未フィルタ変換をやり直し
  切り捨て不変）、輪郭フォント判定の読み取りを全体から
  512バイトへ。結果SHA同一。性能保証の宣言ではない。
- 新規 `test_compiler139_cli_d.py` 80/80 PASS。

## 仕様変更履歴139について

追記していない。言語条項・診断コード・生成意味論
への変更はなく（診断文面・具体策・表示位置、
CLIヒント・案内、例・文書、結果同一の高速化のみ）、
仕様本文は不触であることを統合で確認した。

## 統合回帰・受け入れ

- 統合回帰527スイート4並列（compiler138の523＋
  新規4）。**527/527 exit 0、失敗0件**。結果は
  `logs/compiler139-integration-regression.log`。
  期待緩和なし（freefont不在は環境要因として上記のとおり
  復旧して実行）。
- 受け入れは分母を分けて単独実行し
  **PASS 31 / FAIL 0 / 全31件**（分母は31件のみ）。
  ログは `logs/compiler139-acceptance.out`。

## 成果物

- 作業用draft ZIP
  `TrueSharp-7.1.0-beta2+compiler139-draft.zip` を
  別名で梱包した（beta2成果物は上書きしていない）。
- beta2成果物ZIP（SHA-256 `56f0f3fb…fd95`）と
  rc64凍結ZIP（SHA-256 `95c88a35…6574`）は
  上書きせず不変を照合した。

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
- 複数compose文のTH050未診断（中核修正の材料
  整理済み）、TH068正確な競合名指しは中核の
  診断詳細拡張待ち、TH002再分類・高さセレクタ
  追加・文字列リテラル・tokens px値は仕様判断待ち。
- whitespace例の行分割・シェーピング・ラスタライザ
  描画は未検証。床除算の裸の識別子セミコロンなし形
  （`7 // y }`）と閉じ括弧のない裸のEOF末尾
  （`7 // 2`）は誤寄せ許容範囲の判断待ちで未寄せのまま。
- 空値CLIオプション（`--output=` 等が黙って既定へ
  落ちる／設定値を消す等の不整合含む）は受理範囲変更に
  なるため不触、判断待ちとして申し送り。
