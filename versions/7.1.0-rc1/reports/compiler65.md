# コンパイラ第六十三弾 統合報告（2026-12-22）

2系統（系統A: K05残FAIL縮小、系統B: K08裁定スライス）を
統合した。GA・凍結・完了宣言ではない。7.1.0-beta1成果物
ZIP（SHA-256
`db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`）
は上書きせず、本弾の作業用draft ZIPは別名
`TrueSharp-7.1.0-beta1+compiler65-draft.zip` で梱包した
（作成記録は `reports/package-7.1.md`、ZIP外）。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示維持）。
rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を照合した。serif系TH067の緩和は行っていない
（ユーザー裁定が必要）。

## 系統A（`reports/compiler65-residual.md`）

- 両方とも無い `hhea`／`hmtx` の直接 TTFont の安全側でない
  既存受理を是正した。ファイル経路では必須テーブル検査で
  `TH070` だったが、`open_input` を経ない直接 TTFont
  （lazy）では素通りし、必須テーブルを欠いた出力が黙って
  生成されていた（出力 `hmtx` を読むと `KeyError`）。
- `modify/modify_proto.py` の `_repair_metrics_count` 冒頭
  （`open_input` と `apply_modify` 両経路、冪等）で、
  `hhea`／`hmtx` が両方とも無ければ構造として読めない
  入力として `TH070` で止める（新規診断コードなし。欠けた
  宣言値・metrics は他のテーブルから一意に定まらず修復
  しない）。両方とも無い `vhea`／`vmtx` は正常として不変。
  他の必須テーブル（`head`／`maxp`／`cmap`／`glyf`／
  `loca`／`post`）の直接 TTFont 検証は残FAIL（ファイル
  経路は従来どおり必須テーブル検査で `TH070`）。
- 正常不変の根拠: システムフォント1,845件で `hhea`／
  `hmtx` は全件両方あり、`vhea`／`vmtx` は両方あり3件・
  両方なし1,842件（compiler64実測）。実フォント4件で
  修復0件・未実体化。分類不変形ハッシュ3件一致。旧期待
  追随は計上強化方向のみ（`test_compiler64_k05.py` 1形、
  理由コメント付き）。直接 Payload metrics 経路は `TH073`
  から、必須テーブル欠落としてファイル経路と同コードの
  `TH070` へ変わる計上強化方向の変更。
- 新規 `modify/test_compiler65_k05.py` 25/25 PASS
  （分母は本スイート25件のみ）。関連回帰47スイート逐次
  全exit 0。
- 仕様は変更履歴65追記のみ、条項新設なし、MUSTを含む行数
  300不変。編集後仕様SHA-256
  `fceadec05fed0543a8a2fa08e0cbe42bc9c0aaf3557064a42af727fbe7572696`。
  `modify/modify-profile.md` へ追随。CVT規範の本文明記は
  生成表再生成と一体で判断する課題として残置した。
- 残FAIL: 他の必須テーブルの直接 TTFont 検証、実体化済み
  metrics 辞書のグリフ欠落（未捕捉 `KeyError`）、生バイト列
  が読めない形の `hhea`／`vhea` 宣言・長さ、末尾余分
  バイト自体、その他compiler64残FAIL。

## 系統B（`reports/compiler65-k08.md`）

- K08共有なし異節・行距離170–176 主370／曖昧102を全件裁定
  （主C0／D370、曖昧C0／D102、確定矛盾0件は本スライス内のみ。
  義務矛盾不在は未証明）。根拠名指し機械照合欠落0、分割算術・
  ペア単位一致・マスク述語等価性を機械検証し生成器へ取り込み
  済み。新規 `ga-lean/test_compiler65_k08.py` 15チェック全PASS。
  K08関連回帰61スイート全PASS。
- 統合時に仕様最終状態（SHA-256 `fceadec0…`）で生成表の
  再生成・syncを再実行し、生成器2件・sync `--check` PASS、
  ハッシュ不変を確認した（系統Bが変更履歴65反映後に
  再生成・再sync済み）。条項527・曖昧70・本スライスの
  ペア集合（主370／曖昧102）は不変（semantic71
  `09d3a80a…` 22,769行、normative71 `e082a1e4…` 1,333行、
  主Lean `eab46b79…` 34,738行）。
  宣言スナップショットは 1077/748/54/44/1 = 1,924。
- semantic71単体（22,769行）Lean 4.22.0コンパイルは
  timeout 60秒で未完了・成功未確認。主Lean全体単一ファイルも
  未実施、義務矛盾不在は未証明。
- 残る未裁定層: 共有なし異節・距離177以上
  主39,631／曖昧10,837、素のマーカーなし義務、マーク付き
  曖昧形式の独立義務ペアリング、may/shouldペアリング、
  df境界依存（既存スライス）。

## 統合回帰

- 統合回帰は `logs/compiler65-integration-regression.log`
  （前弾128スイート＋新規2スイート＝130スイート逐次、
  全てexit 0）。受け入れは別途実行し PASS 31 / FAIL 0 /
  全31件（分母は31件のみ、他スイートと合算しない）。
  UNINTEGRATEDのFAIL表示は維持されている。

## 残FAIL

- UNINTEGRATED 3件、K04性能保証なし・他書体未測定・
  臨界集合完全性未証明、K05 tz_*最終値・注釈なし素通り・
  型証明不能WS[]・入口未証明経路等のMayLeak過剰近似・
  区間の証明できない動的点番号/RP間接参照のZone0計上・
  負/無界CVT添字・CVT規範の本文明記・保持上限超過・
  他の必須テーブルの直接 TTFont 検証・実体化済み
  metrics辞書のグリフ欠落等、
  K06総命令数上限、
  K08義務矛盾不在未証明・未裁定層（共有なし異節・距離177以上
  39,631/10,837等）・df境界依存、
  semantic71現行版Leanコンパイル未確認・Lean全体未完、
  CFF/TTC/可変フォント未対応、serif系TH067（緩和には
  ユーザー裁定が必要）、DSIG暗号検証なし、
  Python 3.14以降未検証、fontTools 4.46未満未検証。
  rc64凍結版は不変。rc64・アーカイブへのApache-2.0
  遡及適用は未決定。
