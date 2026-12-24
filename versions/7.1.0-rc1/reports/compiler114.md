# compiler114 統合報告（第百十二弾）

6系統並行＋統合直列。K08裁定4系統（素のマーカーなし
共有なしL8先頭4,400ペアを1,100ペアずつ範囲分割）、
残FAIL修正2系統（A modify系、B kit/fullpath系、
編集ファイル分離）、統合回帰・draft ZIP・public mainへの
push・統合報告更新・スナップショットは統合担当が直列に実施した。

K08処理量は4,400ペア裁定（前弾4,215ペアから185増）。
C0／T0／D4,400／H0。
確定矛盾・緊張0件は各裁定範囲内のみ。
義務矛盾不在は未証明のまま（他層が残る。下記）。
GA・凍結・完了宣言ではない。
7.1.0-beta1成果物ZIP（SHA-256
`db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`）
は上書きせず、本弾の作業用draft ZIPは別名
`TrueSharp-7.1.0-beta1+compiler114-draft.zip` で梱包した
（作成記録は `reports/package-7.1.md`、ZIP外）。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示維持）。
rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を照合した。serif系TH067の緩和は行っていない
（ユーザー裁定が必要）。

## 系統A（`reports/compiler114-residual-a.md`）

- グリフ補助メソッド上書きを是正した。実体化済み glyf の
  グリフ実体について、compile・保存・判定経路が内部で呼ぶ
  補助メソッド14件（expand・decompileComponents・
  decompileVarComponents・decompileCoordinates・
  decompileCoordinatesRaw・isComposite・isVarComposite・
  recalcBounds・tryRecalcBoundsComposite・getCoordinates・
  compileVarComponents・compileDeltasGreedy・getMaxpValues・
  getCompositeMaxpValues）の上書き（サブクラス・インスタンス影・
  プロパティ/記述子・多重継承duck優先・Glyph差し替え・
  モジュール名偽装）を既存 `TH070`（新規診断なし）で
  全入口・部分変更前に停止。従来は全入口受理され保存内容が
  走査内容と乖離するか入口内・保存時未捕捉例外となった。
  判定では対象を呼ばず、同一オブジェクトと出自のみ確認。
  内部影・上書きなしサブクラス・同一関数再代入・stub・
  lazy未実体化・対象限定入口・呼ばれないメソッドの影は維持。
- 新規 `modify/test_compiler114_residual_a.py` 92/92 PASS、
  関連回帰84スイート全exit 0、正常入力バイト不変、
  システムフォント1,845件で誤拒否追加なし、旧期待追随なし。
  テーブル内部部品のcompile上書き等は残FAIL維持。

## 系統B（`reports/compiler114-residual-b.md`）

- `post` 正規化後名の衝突の素通りを是正した。
  `glyph("あ")` と `glyph("uni3042")` の併存が受理され、
  生成側で後出が `uni3042.2` へ黙って改名されていた
  （5.2.7節では `TH050: DuplicateDeclaration`）。
  `U+0000`/`U_uni002B_0000`、`a+b`/`a_uni002B_b`、
  エスケープ表記等も同型。宣言段で正規化後post名の一致を
  既存 `TH050` とした（元名完全一致の二重診断なし、
  `.notdef` 単独宣言は合法、優先順位は既存重複宣言と同じ、
  新規診断なし）。
- 新規 `kit/patched/test_compiler114_residual_b.py` 65/65 PASS、
  関連回帰28スイート全exit 0、正常入力バイト不変、
  旧期待追随なし。Modify既知グリフ名との照合・生成側
  post名の正規化形そのもの・plain350/358文面重なりは残FAIL維持。

仕様は変更履歴114追記のみ、MUSTを含む行数300不変。
編集後仕様SHA-256 `b9b89d45…d3efd`。

## 系統K08（`reports/compiler114-k08.md` ほかスライス別4報告）

- 素のマーカーなし共有なしL8（行距離501–1000、
  全体17,537ペア）先頭4,400ペアを4系統で全件読解裁定し、
  C0／T0／D4,400／H0（COMP5／PRIO28／DIFF4,367）。
  確定矛盾・緊張0件は本4,400ペア内のみ、義務矛盾不在は未証明。
  4系統とも母集団・層分け・境界を独立再現し確定値と一致。
  次スライス先頭はL8[4400] 順位3・plain19・条項229。
- 生成器へのティア取り込みは無し。生成表は仕様変更履歴114に
  伴うハッシュ行のみ再生成・sync済み（条項527／曖昧70、
  semantic71 148,653行・主Lean 161,128行で前弾と同行数。
  sync `--check` PASS）。
- semantic71単体Leanコンパイルは、この環境に
  `lean` コマンドが無く試行自体が実行できず
  成功未確認。主Lean全体単一ファイルも未実施。
- 残る未裁定層: 素のマーカーなし共有なし
  L8残余13,137＋L9 15,929＝29,066ペア
  （判定不能6件・分類境界統一未了を含む）。
  曖昧形式・may/should層は閉じた。

## 統合回帰

- 統合回帰421スイート（前弾415＋新規6）4並列。
  初回はlean splitのmain_sha256ピン1件のみFAILし、
  生成差分が仕様ハッシュ行のみであることを確認のうえ
  実測追随して単独再実行PASS（仕様SHAピン断片は
  機械置換で追随、期待緩和なし）。
  ログは `logs/compiler114-integration-regression.log`。
  受け入れは分母を分けて単独実行し
  PASS 31 / FAIL 0 / 全31件（分母は31件のみ、
  他スイートと合算しない）。
  UNINTEGRATEDのFAIL表示は維持されている。

## 残FAIL

- UNINTEGRATED 3件、K04性能保証なし・他書体未測定・
  臨界集合完全性未証明、K05注釈なし素通り・
  型証明不能WS[]・tz_*最終値・保持上限超過・
  必須テーブル内容の構造不正全般の残り（未知版
  `OS/2` の生バイト保持、テーブル内部部品のcompile上書き、
  判定/保存経路で呼ばれないグリフメソッド上書き、
  出自まで偽る差し替え、Modify既知グリフ名との
  post名照合、生成側post名の正規化形そのもの等）・
  plain350/358の文面重なりの裁定自体、
  3.1節・TH023登録説明の文面整合、
  K06総命令数上限、K08義務矛盾不在未証明・
  未裁定層（素のマーカーなし共有なしL8残余13,137＋
  L9 15,929＝29,066ペア、判定不能6件、
  分類境界の統一未了）、
  semantic71現行版Leanコンパイル未確認・
  Lean全体未完、CFF/TTC/可変フォント未対応、
  serif系TH067（緩和にはユーザー裁定が必要）、
  DSIG暗号検証なし、Python 3.14以降未検証、
  fontTools 4.46未満未検証。
  rc64凍結版は不変。rc64・アーカイブへの
  Apache-2.0遡及適用は未決定。
