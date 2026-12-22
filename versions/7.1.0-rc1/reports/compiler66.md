# コンパイラ第六十四弾 統合報告（2026-12-22）

2系統（系統A: K05残FAIL縮小、系統B: K08裁定スライス）を
統合した。GA・凍結・完了宣言ではない。7.1.0-beta1成果物
ZIP（SHA-256
`db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`）
は上書きせず、本弾の作業用draft ZIPは別名
`TrueSharp-7.1.0-beta1+compiler66-draft.zip` で梱包した
（作成記録は `reports/package-7.1.md`、ZIP外）。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示維持）。
rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を照合した。serif系TH067の緩和は行っていない
（ユーザー裁定が必要）。

## 系統A（`reports/compiler66-residual.md`）

- 他の必須テーブルの直接 TTFont 検証の安全側でない既存
  受理を是正した。合成フォントから必須テーブルを1件ずつ
  削除し `open_input` を経ない直接 TTFont（lazy・実体化済み
  とも）で確認すると、`cmap`／`post` 欠落は `make_plan`・
  `apply_modify` を素通りして必須テーブルを欠いた出力が
  黙って生成され、`head`／`maxp`／`glyf`／`loca` 欠落は
  `make_plan` 内で未捕捉 `KeyError` だった（ファイル経路は
  従来どおり必須テーブル検査で `TH070`）。
- `modify/modify_proto.py` に `_check_required_tables` を
  追加し、必須テーブル全般（`head`／`maxp`／`hhea`／
  `hmtx`／`cmap`／`glyf`／`loca`／`post`）の欠落を既存
  コード `TH070`（新規コードなし、メッセージもファイル
  経路と同一）で止める。判定は `open_input`・`make_plan`
  冒頭・`apply_modify` 冒頭の全入口で、`make_plan` 後削除・
  迂回でも部分変更前に停止する（`hhea`／`hmtx` 欠落は
  判定が前倒しになる計上強化方向）。lazy テーブルは
  実体化せず、両方とも無い `vhea`／`vmtx` は正常形として
  不変。正常入力の出力バイト不変（分類不変形ハッシュ3件
  一致）。旧期待追随は計上強化方向のみ
  （`test_compiler64_k05.py`・`test_compiler65_k05.py` の
  直接TTFont形、理由コメント付き、件数不変）。
- 新規 `modify/test_compiler66_k05.py` 41/41 PASS。
  関連回帰48スイート逐次全exit 0。
- 仕様は変更履歴66追記のみ、条項新設なし、MUSTを含む
  行数300不変。編集後仕様SHA-256
  `8d52b2227304d3413ffa4026afb5dcc1d29d66ad4a9042b79da30201a26c7bd9`。
  `modify/modify-profile.md` へ追随。
- 残FAIL: 実体化済み metrics 辞書のグリフ欠落（未捕捉
  `KeyError`）、生バイト列が読めない形の `hhea`／`vhea`
  宣言・長さ、末尾余分バイト自体、必須テーブルが存在
  するが内容が構造不正な形の全般検証（個別是正済み範囲を
  除く）、その他compiler65残FAIL。

## 系統B（`reports/compiler66-k08.md`）

- K08共有なし異節・行距離177–183 主417／曖昧80を全件
  裁定した（主C0／D417、曖昧C1／D79、確定矛盾0件は本
  スライス内のみ。義務矛盾不在は未証明）。C1件は amb51
  （解決できない競合はTH073）×条項475（stab使用かつ既存
  maxStorage>0は既定で共存不可・TH073）の一般規則と
  具体例。根拠名指し機械照合欠落0、分割算術・ペア単位
  一致・マスク述語等価性を機械検証し生成器へ取り込み
  済み。新規 `ga-lean/test_compiler66_k08.py` 15チェック
  全PASS。K08関連回帰62スイート全PASS。
- 統合時に仕様最終状態（SHA-256 `8d52b222…`）で生成表の
  再生成・syncを再実行し、生成器2件・sync `--check` PASS、
  ハッシュ不変を確認した（条項527・曖昧70・本スライスの
  ペア集合 主417／曖昧80 は不変。semantic71
  `97533744…` 23,558行、normative71 `ca7f4f14…` 1,333行、
  主Lean `a10ec2a0…` 35,535行）。
  宣言スナップショットは 1106/754/54/44/1 = 1,959。
- semantic71単体（23,558行）Lean 4.22.0コンパイルは
  timeout 60秒で未完了・成功未確認。主Lean全体単一
  ファイルも未実施、義務矛盾不在は未証明。
- 残る未裁定層: 共有なし異節・距離184以上
  主39,214／曖昧10,757、素のマーカーなし義務、マーク付き
  曖昧形式の独立義務ペアリング、may/shouldペアリング、
  df境界依存（既存スライス）。

## 統合回帰

- 統合回帰は `logs/compiler66-integration-regression.log`
  （前弾130スイート＋新規2スイート＝132スイート逐次、
  全てexit 0）。受け入れは別途分母を分けて報告し
  PASS 31 / FAIL 0 / 全31件（分母は31件のみ、他スイートと
  合算しない）。UNINTEGRATEDのFAIL表示は維持されている。

## 残FAIL

- UNINTEGRATED 3件、K04性能保証なし・他書体未測定・
  臨界集合完全性未証明、K05 tz_*最終値・注釈なし素通り・
  型証明不能WS[]・入口未証明経路等のMayLeak過剰近似・
  区間の証明できない動的点番号/RP間接参照のZone0計上・
  負/無界CVT添字・CVT規範の本文明記・保持上限超過・
  実体化済みmetrics辞書のグリフ欠落・必須テーブル内容の
  構造不正全般等、
  K06総命令数上限、K08義務矛盾不在未証明・未裁定層
  （共有なし異節・距離184以上39,214/10,757等）・df境界
  依存、semantic71現行版Leanコンパイル未確認・Lean全体
  未完、CFF/TTC/可変フォント未対応、serif系TH067
  （緩和にはユーザー裁定が必要）、DSIG暗号検証なし、
  Python 3.14以降未検証、fontTools 4.46未満未検証。
  rc64凍結版は不変。rc64・アーカイブへのApache-2.0
  遡及適用は未決定。
