# コンパイラ第六十七弾 統合報告（2026-12-22）

2系統（系統A: K05残FAIL縮小、系統B: K08裁定スライス）を
統合した。GA・凍結・完了宣言ではない。7.1.0-beta1成果物
ZIP（SHA-256
`db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`）
は上書きせず、本弾の作業用draft ZIPは別名
`TrueSharp-7.1.0-beta1+compiler69-draft.zip` で梱包した
（作成記録は `reports/package-7.1.md`、ZIP外）。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示維持）。
rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を照合した。serif系TH067の緩和は行っていない
（ユーザー裁定が必要）。

## 系統A（`reports/compiler69-residual.md`）

- `head.unitsPerEm` 形・範囲の不正の安全側でない既存受理を
  是正した。直接 TTFont で unitsPerEm=0/1/15/16385/65535 が
  全入口を素通りし範囲外のまま出力、True/False は1/0で黙って
  出力、65536以上・負・float・文字列・None・属性欠落は
  未捕捉例外だった（ファイル経路は従来からTH070）。
- `modify/modify_proto.py` に `_check_units_per_em` を新設し、
  16..16384の整数でない形を既存コード `TH070`（新規診断なし）
  で全入口（open_input・make_plan・apply_modify・plan_bases・
  program_from_source）で止める。make_plan後破壊・迂回でも
  部分変更前に停止。境界値16・16384と正常入力は不変
  （分類不変形ハッシュ3件一致）。旧期待追随なし。
- 新規 `modify/test_compiler69_k05.py` 56/56 PASS。
  関連回帰53スイート逐次全exit 0。
- 仕様は変更履歴69追記のみ、MUSTを含む行数300不変。
  編集後仕様SHA-256 `1a1ebf05…`。
  `modify/modify-profile.md` へ追随。
- 残FAIL: 必須テーブル内容の構造不正全般（head他欄・maxp各欄・
  post形式等）、グリフ順が読めない形、後方ジャンプ越し
  保持状態、上界証明不能な動的添字/点番号、非単点FDEF ID、
  CVT規範本文明記、注釈なし素通り（意図的維持）、
  UNINTEGRATED 3件など。

## 系統B（`reports/compiler69-k08.md`）

- K08共有なし異節・行距離202–210 主415／曖昧73を全件
  裁定した（主C0／D415、曖昧C0／D73、確定矛盾0件は本
  スライス内のみ。義務矛盾不在は未証明）。根拠名指し機械
  照合欠落0、分割算術・ペア単位一致・マスク述語等価性を
  機械検証し生成器へ取り込み済み。新規
  `ga-lean/test_compiler69_k08.py` 16チェック全PASS。
  K08関連回帰65スイート全PASS。
- semantic71 25,943行、主Lean 37,944行、宣言スナップショット
  1190/772/54/44/1 = 2,061。ピンは実測追随（期待緩和なし）。
- semantic71単体Lean 4.22.0コンパイルはtimeout 60秒で
  未完了・成功未確認。主Lean全体単一ファイルも未実施。
- 残る未裁定層: 共有なし異節・距離211以上
  主38,043／曖昧10,467、その他層、df境界依存。

## 統合回帰

- 統合回帰は `logs/compiler69-integration-regression.log`
  （前弾136スイート＋新規2スイート＝138スイート、4並列実行、
  全てexit 0）。受け入れは別途分母を分けて報告し
  PASS 31 / FAIL 0 / 全31件（分母は31件のみ、他スイートと
  合算しない）。UNINTEGRATEDのFAIL表示は維持されている。

## 残FAIL

- UNINTEGRATED 3件、K04性能保証なし・他書体未測定・
  臨界集合完全性未証明、K05注釈なし素通り・型証明不能WS[]・
  tz_*最終値・保持上限超過・必須テーブル内容の構造不正全般等、
  K06総命令数上限、K08義務矛盾不在未証明・未裁定層
  （共有なし異節・距離211以上38,043/10,467等）・df境界依存、
  semantic71現行版Leanコンパイル未確認・Lean全体未完、
  CFF/TTC/可変フォント未対応、serif系TH067
  （緩和にはユーザー裁定が必要）、DSIG暗号検証なし、
  Python 3.14以降未検証、fontTools 4.46未満未検証。
  rc64凍結版は不変。rc64・アーカイブへのApache-2.0
  遡及適用は未決定。
