# コンパイラ第六十八弾 統合報告（2026-12-22）

2系統（系統A: K05残FAIL縮小、系統B: K08裁定スライス）を
統合した。GA・凍結・完了宣言ではない。7.1.0-beta1成果物
ZIP（SHA-256
`db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`）
は上書きせず、本弾の作業用draft ZIPは別名
`TrueSharp-7.1.0-beta1+compiler70-draft.zip` で梱包した
（作成記録は `reports/package-7.1.md`、ZIP外）。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示維持）。
rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を照合した。serif系TH067の緩和は行っていない
（ユーザー裁定が必要）。

## 系統A（`reports/compiler70-residual.md`）

- `head` 固定値欄（`magicNumber`=0x5F0F3CF5固定／
  `glyphDataFormat`=0固定）の形・値不正の安全側でない
  既存受理を是正した。直接TTFontでもチェックサム整合
  ファイル経路でも素通りし不正値のまま出力していた。
  boolは黙って0/1出力、float・文字列・None・属性欠落は
  保存時未捕捉例外だった。
- `modify/modify_proto.py` に `_check_head_fixed_fields` を
  新設し、固定値の整数でない形を既存コード `TH070`
  （新規診断なし）で全入口で止める。固定値への修復は
  不採用（magic不一致は検証不能、glyphDataFormat≠0は
  未知形式でglyf解釈前提が崩れるため）。
  make_plan後破壊・迂回applyでも部分変更前に停止。
  正常入力は不変（分類不変形ハッシュ3件一致）。
  旧期待追随なし。
- 新規 `modify/test_compiler70_k05.py` 68/68 PASS。
  関連回帰54スイート逐次全exit 0。
- 仕様は変更履歴70追記のみ、MUSTを含む行数300不変。
  編集後仕様SHA-256 `6e5db26d…`。
  `modify/modify-profile.md` へ追随。
- 残FAIL: 必須テーブル内容の構造不正全般の残り
  （head他欄・maxp各欄・post形式等）、グリフ順が
  読めない形、後方ジャンプ越し保持状態、上界証明不能な
  動的添字/点番号、非単点FDEF ID、CVT規範本文明記、
  注釈なし素通り（意図的維持）、UNINTEGRATED 3件など。

## 系統B（`reports/compiler70-k08.md`）

- K08共有なし異節・行距離211–219 主369／曖昧99を全件
  裁定した（主C0／D369、曖昧C0／D99、確定矛盾0件は本
  スライス内のみ。義務矛盾不在は未証明）。根拠名指し機械
  照合欠落0、分割算術・ペア単位一致・マスク述語等価性を
  機械検証し生成器へ取り込み済み。新規
  `ga-lean/test_compiler70_k08.py` 16チェック全PASS。
  K08関連回帰66スイート全PASS。
- semantic71 26,730行、主Lean 38,739行、宣言スナップショット
  1216/778/54/44/1 = 2,093。ピンは実測追随（期待緩和なし）。
- semantic71単体Lean 4.22.0コンパイルはtimeout 60秒で
  未完了・成功未確認。主Lean全体単一ファイルも未実施。
- 残る未裁定層: 共有なし異節・距離220以上
  主37,674／曖昧10,368、その他層、df境界依存。

## 統合回帰

- 統合時に生成表を再生成・syncし、生成器2件・sync
  `--check` PASS・ハッシュ不変を再確認した（ペア集合不変）。
- 統合回帰は `logs/compiler70-integration-regression.log`
  （前弾138スイート＋新規2スイート＝140スイート、4並列実行、
  全てexit 0）。受け入れは別途分母を分けて報告し
  PASS 31 / FAIL 0 / 全31件（分母は31件のみ、他スイートと
  合算しない）。UNINTEGRATEDのFAIL表示は維持されている。

## 残FAIL

- UNINTEGRATED 3件、K04性能保証なし・他書体未測定・
  臨界集合完全性未証明、K05注釈なし素通り・型証明不能WS[]・
  tz_*最終値・保持上限超過・必須テーブル内容の構造不正全般等、
  K06総命令数上限、K08義務矛盾不在未証明・未裁定層
  （共有なし異節・距離220以上37,674/10,368等）・df境界依存、
  semantic71現行版Leanコンパイル未確認・Lean全体未完、
  CFF/TTC/可変フォント未対応、serif系TH067
  （緩和にはユーザー裁定が必要）、DSIG暗号検証なし、
  Python 3.14以降未検証、fontTools 4.46未満未検証。
  rc64凍結版は不変。rc64・アーカイブへのApache-2.0
  遡及適用は未決定。
