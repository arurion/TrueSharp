# compiler110 統合報告（第百八弾）

6系統並行＋統合直列。K08裁定4系統（素のマーカーなし
共有なし層、L5残余3,315ペアを1,100／1,100／1,115に
範囲分割＋L6先頭1,000ペア）、残FAIL修正2系統
（A modify系、B kit/fullpath系、編集ファイル分離）、
統合回帰・draft ZIP・public mainへのpush・統合報告更新・
スナップショットは統合担当が直列に実施した。

K08処理量は4,315ペア裁定（前弾3,969ペアから346増）。
C0／T0／D4,315／H0。L5を閉じ、L6へ入った。
確定矛盾・緊張0件は各裁定範囲内のみ。
義務矛盾不在は未証明のまま（他層が残る。下記）。
GA・凍結・完了宣言ではない。
7.1.0-beta1成果物ZIP（SHA-256
`db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`）
は上書きせず、本弾の作業用draft ZIPは別名
`TrueSharp-7.1.0-beta1+compiler110-draft.zip` で梱包した
（作成記録は `reports/package-7.1.md`、ZIP外）。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示維持）。
rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を照合した。serif系TH067の緩和は行っていない
（ユーザー裁定が必要）。

## 系統A（`reports/compiler110-residual-a.md`）

- 実 TTFont の実体化済み prep/fpgm/cvt について、
  実体クラス（prep/fpgm は対応プログラムテーブル
  クラス、cvt は対応クラス。サブクラス・prep/fpgm
  相互配置を含む）と内容形（program 欠落・命令列で
  ない形、`Program.bytecode` が1バイト要素 array で
  ない形、`Program.assembly` が文字列の列でない形、
  values 欠落・`array('h')` でない形。生保持・
  compile 構築形・汎用サブクラスで program/values と
  保存内容が乖離する形を含む）を、既存コード
  `TH070`（新規診断なし）で全入口・モードによらず
  部分変更前に止めた。従来は入口により未捕捉例外と
  受理に分かれ、cvt values の array 型違いは黙って
  再解釈され、program/values と保存内容の乖離も
  受理されていた。対応クラス実体の冗長 data・冗長
  assembly・空 Program・assembly 列形・
  `array('b')` bytecode・getBytecode 構築形・
  stub 形・lazy 未実体化・対象限定入口・実体 None
  等の既存文面と優先順の既存受理は維持。
- 新規 `modify/test_compiler110_residual_a.py`
  162/162 PASS、関連回帰76スイート全exit 0、
  システムフォント1,849件で誤拒否追加なし、
  正常入力バイト不変、旧期待追随なし。
  `program.assembly` の内容、`getBytecode`/`compile`
  戻り値の形、未知版 `OS/2` 生バイト保持等の必須
  テーブル内容の構造不正全般の残りは残FAIL維持。

## 系統B（`reports/compiler110-residual-b.md`）

- stab 例外左辺の非セレクタ形（スカラー変数・
  `tape`・関数名・呼出結果・リテラル・幾何メソッド
  結果 `e.AlignToGrid()` 等）の診断化けと素通りを
  是正した。従来は抽出 `TH004`（`tape` 本体のみ
  `TH104`）に化けており、さらに
  `raw_pt(0).AlignToGrid()` 形は RawPoints 付きで
  受理され例外が生成段で黙って落ちて例外なしと
  同一バイトで生成されていた。5.6.2節6項どおり
  既存コード `TH014`（新規診断なし、優先
  `TH014` ＞ `TH007` ＞ `TH044` ＞ `TH104`）とした。
  未知名前の `TH010`、未知大文字連鎖 `Foo.Bar` の
  存在しないセレクタ基底 `TH004`、`Tokens.W.Width`
  の `TH005`、添字形・文脈禁止
  `TH022`/`TH032`/`TH046`/`TH047` 等の優先は不変。
- 新規 `kit/patched/test_compiler110_residual_b.py`
  116/116 PASS、関連回帰30スイート全exit 0、
  正常入力バイト不変、旧期待追随なし。
  `Tokens.ZZ` 左辺の既存 `TH014`、plain350/358
  文面重なり等は残FAIL維持。

仕様は変更履歴110追記のみ、MUSTを含む行数300不変。
編集後仕様SHA-256 `a64e1f62…fed2b`。

## 系統K08（`reports/compiler110-k08.md` ほかスライス別4報告）

- 素のマーカーなし共有なし L5残余3,315ペア全件を
  裁定してL5を閉じ（C0／T0／D3,315／H0）、
  L6先頭1,000ペアを裁定した（C0／T0／D1,000／H0）。
  計4,315ペア。確定矛盾・緊張0件は各裁定範囲内
  のみ、義務矛盾不在は未証明。
- 生成器へのティア取り込みは無し。生成表は仕様
  変更履歴110に伴うハッシュ行のみ再生成・sync済み
  （条項527／曖昧70、semantic71 148,653行・
  主Lean 161,128行で前弾と同行数。sync `--check` PASS）。
- semantic71単体Leanコンパイルは、この環境に
  `lean` コマンドが無く試行自体が実行できず
  成功未確認。主Lean全体単一ファイルも未実施。
- 残る未裁定層: 素のマーカーなし共有なし
  L6残余4,119＋L7–L9 42,081＝46,200ペア
  （判定不能6件・分類境界統一未了を含む）。

## 統合回帰

- 統合回帰397スイート（前弾391＋新規6）4並列。
  初回は `test_compiler10_lean_split.py` の
  `main_sha256` ピン1件のみFAILし、生成差分が
  仕様ハッシュ行のみであることを確認のうえ実測値へ
  ピン追随して単独再実行PASS（期待緩和なし）。
  仕様SHAピン断片は機械置換で追随した。
  受け入れは分母を分けて単独実行し
  PASS 31 / FAIL 0 / 全31件（分母は31件のみ、
  他スイートと合算しない）。
  UNINTEGRATEDのFAIL表示は維持されている。

## 残FAIL

- UNINTEGRATED 3件、K04性能保証なし・他書体未測定・
  臨界集合完全性未証明、K05注釈なし素通り・
  型証明不能WS[]・tz_*最終値・保持上限超過・
  必須テーブル内容の構造不正全般の残り（未知版
  `OS/2` の生バイト保持、`program.assembly` の内容、
  `getBytecode`/`compile` 戻り値の形等）・
  `Tokens.ZZ` 左辺の既存 `TH014`・plain350/358
  文面重なり等、
  K06総命令数上限、K08義務矛盾不在未証明・
  未裁定層（素のマーカーなし共有なし
  L6残余4,119＋L7–L9 42,081＝46,200ペア、
  判定不能6件、分類境界の統一未了）、
  semantic71現行版Leanコンパイル未確認・
  Lean全体未完、CFF/TTC/可変フォント未対応、
  serif系TH067（緩和にはユーザー裁定が必要）、
  DSIG暗号検証なし、Python 3.14以降未検証、
  fontTools 4.46未満未検証。
  rc64凍結版は不変。rc64・アーカイブへの
  Apache-2.0遡及適用は未決定。
