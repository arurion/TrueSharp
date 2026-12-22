# コンパイラ第六十六弾 統合報告（2026-12-22）

2系統（系統A: K05残FAIL縮小、系統B: K08裁定スライス）を
統合した。GA・凍結・完了宣言ではない。7.1.0-beta1成果物
ZIP（SHA-256
`db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`）
は上書きせず、本弾の作業用draft ZIPは別名
`TrueSharp-7.1.0-beta1+compiler68-draft.zip` で梱包した
（作成記録は `reports/package-7.1.md`、ZIP外）。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示維持）。
rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を照合した。serif系TH067の緩和は行っていない
（ユーザー裁定が必要）。

## 系統A（`reports/compiler68-residual.md`）

- 実体化済み `hmtx`／`vmtx` metrics 値の形・範囲の不正の
  安全側でない既存受理を是正した。直接 TTFont で metrics 値が
  None・整数・文字列・要素数不正の対・非整数要素の対だと
  素通りし保存時に未捕捉 `TypeError`／`ValueError`、advance
  負・65536以上／lsb・tsb int16範囲外は未捕捉
  `struct.error`／`OverflowError`、float要素は黙って丸め、
  bool要素は0/1で出力されていた（ファイル経路では生じない）。
- `modify/modify_proto.py` の `_check_materialized_metrics` を
  拡張し、(advance, lsb) 整数対でない形と advance 0..65535／
  lsb -32768..32767 範囲外を、修復できない構造として読めない
  入力として既存コード `TH070`（新規コードなし）で止める。
  判定は `open_input`・`make_plan` 冒頭・`apply_modify` 冒頭の
  全入口で、実体化済みテーブルのみ（lazy不実体化）、
  `make_plan` 後破壊・迂回でも部分変更前に停止する。list形の
  整数対・境界値・Payload metricsによる上書き形・余分な辞書
  項目は従来どおり受理する。正常入力の出力バイト不変
  （分類不変形ハッシュ3件一致）。旧期待追随は無し。
- 新規 `modify/test_compiler68_k05.py` 75/75 PASS。
  関連回帰50スイート逐次全exit 0。
- 仕様は変更履歴68追記のみ、条項新設なし、MUSTを含む
  行数300不変。編集後仕様SHA-256
  `b4dd2769d63aaa704a9b8cdf92b2d046f4f2871601416c80cacd8dcd2c066c57`。
  `modify/modify-profile.md` へ追随。
- 残FAIL: `head.unitsPerEm` 範囲外の直接 TTFont 素通り
  （プローブで再確認、1テーマ選定のため未是正）、グリフ順が
  読めない形での metrics 欠落、生バイト列が読めない形の
  `hhea`／`vhea` 宣言・長さ、末尾余分バイト自体、必須
  テーブルが存在するが内容が構造不正な形の全般検証、
  その他compiler67残FAIL。

## 系統B（`reports/compiler68-k08.md`）

- K08共有なし異節・行距離192–201 主370／曖昧113を全件
  裁定した（主C0／D370、曖昧C0／D113、確定矛盾0件は本
  スライス内のみ。義務矛盾不在は未証明）。根拠名指し機械
  照合欠落0、分割算術・ペア単位一致・マスク述語等価性を
  機械検証し生成器へ取り込み済み。新規
  `ga-lean/test_compiler68_k08.py` 16チェック全PASS。
  K08関連回帰64スイート全PASS。
- 前弾compiler67の nonvacuous 2定理が互いに素性リストで
  述語名指しを誤り成立しない形だった不具合を発見し、
  生成器テンプレート2箇所を修正して再生成した
  （ペア集合不変、新規テストに述語名指しチェック追加）。
- 統合時に仕様最終状態（SHA-256 `b4dd2769…`）で生成表の
  再生成・syncを再実行し、生成器・sync `--check` PASS、
  ハッシュ不変を確認した（条項527・曖昧70・本スライスの
  ペア集合 主370／曖昧113 は不変。semantic71
  `eef2f1e5…` 25,152行、normative71 `96464efe…` 1,333行、
  主Lean `f9843ce9…` 37,145行）。
  宣言スナップショットは 1163/766/54/44/1 = 2,028。
- semantic71単体（25,152行）Lean 4.22.0コンパイルは
  timeout 60秒で未完了・成功未確認。主Lean全体単一
  ファイルも未実施、義務矛盾不在は未証明。
- 残る未裁定層: 共有なし異節・距離202以上
  主38,458／曖昧10,540、素のマーカーなし義務、マーク付き
  曖昧形式の独立義務ペアリング、may/shouldペアリング、
  df境界依存（既存スライス）。

## 統合回帰

- 統合回帰は `logs/compiler68-integration-regression.log`
  （前弾134スイート＋新規2スイート＝136スイート、CPU競合の
  ため4並列実行、全てexit 0）。受け入れは別途分母を分けて
  報告し PASS 31 / FAIL 0 / 全31件（分母は31件のみ、
  他スイートと合算しない）。UNINTEGRATEDのFAIL表示は
  維持されている。

## 残FAIL

- UNINTEGRATED 3件、K04性能保証なし・他書体未測定・
  臨界集合完全性未証明、K05 tz_*最終値・注釈なし素通り・
  型証明不能WS[]・入口未証明経路等のMayLeak過剰近似・
  区間の証明できない動的点番号/RP間接参照のZone0計上・
  負/無界CVT添字・CVT規範の本文明記・保持上限超過・
  `head.unitsPerEm` 範囲外の直接 TTFont 素通り・必須
  テーブル内容の構造不正全般等、
  K06総命令数上限、K08義務矛盾不在未証明・未裁定層
  （共有なし異節・距離202以上38,458/10,540等）・df境界
  依存、semantic71現行版Leanコンパイル未確認・Lean全体
  未完、CFF/TTC/可変フォント未対応、serif系TH067
  （緩和にはユーザー裁定が必要）、DSIG暗号検証なし、
  Python 3.14以降未検証、fontTools 4.46未満未検証。
  rc64凍結版は不変。rc64・アーカイブへのApache-2.0
  遡及適用は未決定。
