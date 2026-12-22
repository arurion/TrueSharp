# コンパイラ第六十五弾 統合報告（2026-12-22）

2系統（系統A: K05残FAIL縮小、系統B: K08裁定スライス）を
統合した。GA・凍結・完了宣言ではない。7.1.0-beta1成果物
ZIP（SHA-256
`db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`）
は上書きせず、本弾の作業用draft ZIPは別名
`TrueSharp-7.1.0-beta1+compiler67-draft.zip` で梱包した
（作成記録は `reports/package-7.1.md`、ZIP外）。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示維持）。
rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を照合した。serif系TH067の緩和は行っていない
（ユーザー裁定が必要）。

## 系統A（`reports/compiler67-residual.md`）

- 実体化済み metrics 辞書のグリフ欠落の安全側でない既存
  受理を是正した。合成フォントの実体化済み `hmtx.metrics`
  から1グリフを削除した直接 TTFont は `make_plan`・
  `apply_modify` を素通りし保存時に未捕捉 `KeyError`、
  Payload metrics 明示時は `apply_modify` 内で未捕捉
  `KeyError`、`vmtx.metrics` 欠落も同様、metrics が辞書で
  ない形は保存時に未捕捉 `TypeError` だった（ファイル経路
  では fontTools が全グリフ分を実体化するため生じない）。
- `modify/modify_proto.py` に `_check_materialized_metrics`
  を追加し、実体化済み `hmtx`／`vmtx` の metrics 辞書に
  グリフ順のグリフが無い形と metrics が辞書でない形を、
  欠けた advance／lsb が一意に定まらず修復できない構造
  として読めない入力として既存コード `TH070`（新規コード
  なし）で止める。判定は `open_input`・`make_plan` 冒頭・
  `apply_modify` 冒頭の全入口で、`make_plan` 後削除・迂回
  でも部分変更前に停止する。lazy テーブルは実体化しない。
  Payload metrics が欠けた gid を明示指定して補完する形と
  グリフ順に無い余分な辞書項目は従来どおり受理する。
  正常入力の出力バイト不変（分類不変形ハッシュ3件一致）。
  旧期待追随は無し。
- 新規 `modify/test_compiler67_k05.py` 40/40 PASS。
  関連回帰49スイート逐次全exit 0。
- 仕様は変更履歴67追記のみ、条項新設なし、MUSTを含む
  行数300不変。編集後仕様SHA-256
  `496ec36d37a950e5a43131f82ea7143aa98e5e0241c0efc31064bda7bc189ad3`。
  `modify/modify-profile.md` へ追随。
- 残FAIL: metrics 値の形・範囲の不正、グリフ順が読めない
  形での metrics 欠落、生バイト列が読めない形の
  `hhea`／`vhea` 宣言・長さ、末尾余分バイト自体、必須
  テーブルが存在するが内容が構造不正な形の全般検証
  （`head.unitsPerEm` 範囲外の直接 TTFont 素通りを含む。
  個別是正済みの範囲を除く）、その他compiler66残FAIL。

## 系統B（`reports/compiler67-k08.md`）

- K08共有なし異節・行距離184–191 主386／曖昧104を全件
  裁定した（主C0／D386、曖昧C0／D104、確定矛盾0件は本
  スライス内のみ。義務矛盾不在は未証明）。根拠名指し機械
  照合欠落0、分割算術・ペア単位一致・マスク述語等価性を
  機械検証し生成器へ取り込み済み。新規
  `ga-lean/test_compiler67_k08.py` 15チェック全PASS。
  K08関連回帰63スイート全PASS。
- 統合時に仕様最終状態（SHA-256 `496ec36d…`）で生成表の
  再生成・syncを再実行し、生成器2件・sync `--check` PASS、
  ハッシュ不変を確認した（条項527・曖昧70・本スライスの
  ペア集合 主386／曖昧104 は不変。semantic71
  `a22fc18c…` 24,371行、normative71 `18292249…` 1,333行、
  主Lean `d9889e19…` 36,356行）。
  宣言スナップショットは 1136/760/54/44/1 = 1,995。
- semantic71単体（24,371行）Lean 4.22.0コンパイルは
  timeout 60秒で未完了・成功未確認。主Lean全体単一
  ファイルも未実施、義務矛盾不在は未証明。
- 残る未裁定層: 共有なし異節・距離192以上
  主38,828／曖昧10,653、素のマーカーなし義務、マーク付き
  曖昧形式の独立義務ペアリング、may/shouldペアリング、
  df境界依存（既存スライス）。

## 統合回帰

- 統合回帰は `logs/compiler67-integration-regression.log`
  （前弾132スイート＋新規2スイート＝134スイート逐次、
  全てexit 0）。受け入れは別途分母を分けて報告し
  PASS 31 / FAIL 0 / 全31件（分母は31件のみ、他スイートと
  合算しない）。UNINTEGRATEDのFAIL表示は維持されている。

## 残FAIL

- UNINTEGRATED 3件、K04性能保証なし・他書体未測定・
  臨界集合完全性未証明、K05 tz_*最終値・注釈なし素通り・
  型証明不能WS[]・入口未証明経路等のMayLeak過剰近似・
  区間の証明できない動的点番号/RP間接参照のZone0計上・
  負/無界CVT添字・CVT規範の本文明記・保持上限超過・
  metrics値の形・範囲の不正・必須テーブル内容の
  構造不正全般等、
  K06総命令数上限、K08義務矛盾不在未証明・未裁定層
  （共有なし異節・距離192以上38,828/10,653等）・df境界
  依存、semantic71現行版Leanコンパイル未確認・Lean全体
  未完、CFF/TTC/可変フォント未対応、serif系TH067
  （緩和にはユーザー裁定が必要）、DSIG暗号検証なし、
  Python 3.14以降未検証、fontTools 4.46未満未検証。
  rc64凍結版は不変。rc64・アーカイブへのApache-2.0
  遡及適用は未決定。
