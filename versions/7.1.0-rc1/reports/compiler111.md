# compiler111 統合報告（第百九弾）

6系統並行＋統合直列。K08裁定4系統（素のマーカーなし
共有なし層、L6残余4,119ペアを1,030／1,030／1,030／
1,029に範囲分割）、残FAIL修正2系統
（A modify系、B kit/fullpath系、編集ファイル分離）、
統合回帰・draft ZIP・public mainへのpush・統合報告更新・
スナップショットは統合担当が直列に実施した。

K08処理量は4,119ペア裁定（前弾4,315ペアから196減。
層の残余が4,119ペアしかなかったため）。
C0／T0／D4,119／H0。L6を閉じた。
確定矛盾・緊張0件は各裁定範囲内のみ。
義務矛盾不在は未証明のまま（他層が残る。下記）。
GA・凍結・完了宣言ではない。
7.1.0-beta1成果物ZIP（SHA-256
`db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`）
は上書きせず、本弾の作業用draft ZIPは別名
`TrueSharp-7.1.0-beta1+compiler111-draft.zip` で梱包した
（作成記録は `reports/package-7.1.md`、ZIP外）。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示維持）。
rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を照合した。serif系TH067の緩和は行っていない
（ユーザー裁定が必要）。

## 系統A（`reports/compiler111-residual-a.md`）

- 実 TTFont の実体化済み prep/fpgm について、
  `Program.assembly` の内容（未知ニーモニック・
  構文不正・PUSH 範囲外等、bytecode と併存する場合の
  乖離・不正を含む）と、`getBytecode()`/`compile()` の
  戻り値・副作用が保存内容と乖離する形（Program でない
  getBytecode 構築形、getBytecode/_assemble/compile/
  tobytes のサブクラス・インスタンス上書き、
  program/bytecode プロパティ、assembly 走査・属性取得の
  上書き）を、既存コード `TH070`（新規診断なし）で
  全入口・モードによらず部分変更前に止めた。
  グリフ program も plan_bases・make_plan・
  apply_modify・generate_payload で同じ判定になる。
  従来は入口により未捕捉例外と受理に分かれ、
  bytecode と併存する assembly は保存で黙って落ち、
  状態依存・別内容の戻り値は走査内容と保存内容が
  乖離していた。判定では対象の getBytecode/compile を
  呼ばず、assembly は素の Program の複製で組み立てて
  検証する。上書きのないサブクラス・空 Program・
  assembly 列形・`array('b')` bytecode・bytecode と
  一致する assembly（`getAssembly(preserve=True)` 生成形）・
  冗長 data・stub 形・lazy 未実体化・対象限定入口・
  実体 None 等の既存受理は維持し、
  `getAssembly(preserve=False)` の符号化が異なる形は
  乖離として止める。
- 新規 `modify/test_compiler111_residual_a.py`
  160/160 PASS、関連回帰78スイート全exit 0、
  システムフォント1,849件で誤拒否追加なし、
  正常入力バイト不変、旧期待追随は是正対象そのもの
  2件のみ。prep/fpgm 以外の保持テーブルの compile
  上書き/構築形・グリフ実体の compile 上書き・
  program_from_source のグリフ program、未知版 `OS/2`
  生バイト保持等は残FAIL維持。

## 系統B（`reports/compiler111-residual-b.md`）

- stab 例外左辺の未知 Tokens メンバーとセレクタ基底形の
  診断化けを是正した。`Tokens.ZZ` 等の未宣言トークンは
  宣言済みトークンと同じ `TH014` になっており
  （3.2.2節1項・5.6.2節6項の未定義識別子
  `TH005: UndefinedToken` が正しい）、宣言済みトークンの
  後続形 `Tokens.W.Width`／`.AlignToGrid()` 等は
  `TH005` と誤標識され、添字なし Contour 形
  `Contour.Extremes.Top`／`Contour.Foo`／`Contour(0)` は
  抽出 `TH004` に化けていた（3.2.2節の `TH014`）。
  左辺を分類し、`Tokens.<未宣言>` を `TH005`、
  宣言済みトークンの後続形と添字なし Contour 形を
  `TH014` とした（括弧形含む。未知大文字連鎖 `Foo.Bar` の
  存在しないセレクタ基底 `TH004`、宣言済みトークン単独の
  `TH014`、文脈禁止 `TH022`/`TH032`・配置 `TH047` 等の
  優先は不変、新規診断コードなし）。
- 新規 `kit/patched/test_compiler111_residual_b.py`
  122/122 PASS、関連回帰30スイート全exit 0、
  正常入力バイト不変、旧期待追随は是正対象そのもの
  4件のみ。plain350（関数識別子の値使用 `TH104`）と
  plain358（値・参照記述 `TH058`）の文面重なりは、
  実測では値文脈一律 `TH058`・stab 左辺 `TH014` で
  受理がなく拒否方向の振分け境界にとどまるため、
  裁定自体は残FAILとして維持する。

仕様は変更履歴111追記のみ、MUSTを含む行数300不変。
編集後仕様SHA-256 `71826c36…63ce1`。

## 系統K08（`reports/compiler111-k08.md` ほかスライス別4報告）

- 素のマーカーなし共有なし L6残余4,119ペア全件を
  裁定してL6を閉じた（C0／T0／D4,119／H0、
  L6全体5,119ペア裁定済み）。計4,119ペア。
  確定矛盾・緊張0件は各裁定範囲内のみ、
  義務矛盾不在は未証明。
- 生成器へのティア取り込みは無し。生成表は仕様
  変更履歴111に伴うハッシュ行のみ再生成・sync済み
  （条項527／曖昧70、semantic71 148,653行・
  主Lean 161,128行で前弾と同行数。sync `--check` PASS）。
- semantic71単体Leanコンパイルは、この環境に
  `lean` コマンドが無く試行自体が実行できず
  成功未確認。主Lean全体単一ファイルも未実施。
- 残る未裁定層: 素のマーカーなし共有なし
  L7–L9 42,081ペア
  （判定不能6件・分類境界統一未了を含む）。

## 統合回帰

- 統合回帰403スイート（前弾397＋新規6）4並列。
  全exit 0（初回はランタイム再起動で中断したため
  再実行して確認。期待緩和なし）。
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
  `OS/2` の生バイト保持、prep/fpgm 以外の保持テーブルの
  compile 上書き/構築形、グリフ実体の compile 上書き等）・
  plain350/358文面重なりの裁定自体等、
  K06総命令数上限、K08義務矛盾不在未証明・
  未裁定層（素のマーカーなし共有なし
  L7–L9 42,081ペア、判定不能6件、分類境界の統一未了）、
  semantic71現行版Leanコンパイル未確認・
  Lean全体未完、CFF/TTC/可変フォント未対応、
  serif系TH067（緩和にはユーザー裁定が必要）、
  DSIG暗号検証なし、Python 3.14以降未検証、
  fontTools 4.46未満未検証。
  rc64凍結版は不変。rc64・アーカイブへの
  Apache-2.0遡及適用は未決定。
