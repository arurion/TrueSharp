# コンパイラ第六十二弾 統合報告（2026-12-22）

2系統（系統A: K05残FAIL縮小、系統B: K08裁定スライス）を
統合した。GA・凍結・完了宣言ではない。7.1.0-beta1成果物
ZIP（SHA-256
`db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`）
は上書きせず、本弾の作業用draft ZIPは別名
`TrueSharp-7.1.0-beta1+compiler64-draft.zip` で梱包した
（作成記録は `reports/package-7.1.md`、ZIP外）。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示維持）。
rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を照合した。serif系TH067の緩和は行っていない
（ユーザー裁定が必要）。

## 系統A（`reports/compiler64-residual.md`）

- 片方だけのメトリクステーブル対（`hhea`／`hmtx`・
  `vhea`／`vmtx` のどちらか一方のみ存在）の安全側でない
  既存受理を是正した。`vmtx` のみでは出力 `vmtx` が
  fontTools で読めず（`numberOfVMetrics` の宣言元 `vhea`
  が無い）、`vhea` のみでは宣言が指す `vmtx` が出力に
  無かった。`hhea`／`hmtx` 片方欠落も直接TTFont経路では
  素通りしていた。
- `modify/modify_proto.py` の `_repair_metrics_count` 冒頭
  （`open_input` と `apply_modify` 両経路、冪等）で、対の
  片方だけが存在すれば構造として読めない入力として
  `TH070` で止める（新規診断コードなし。欠けた側は残った
  側から一意に定まらず修復しない）。両方とも無い
  `vhea`／`vmtx` は正常として不変。両方とも無い
  `hhea`／`hmtx` の直接TTFontは必須テーブル全般の
  直接API検証の問題として残FAIL（ファイル経路は従来どおり
  必須テーブル検査で `TH070`）。
- 正常不変の実測: システムフォント1,845件で片方だけの対は
  0件（`hhea`／`hmtx` は全件両方あり、`vhea`／`vmtx` は
  両方あり3件・両方なし1,842件）。実フォント4件で修復0件・
  未実体化。分類不変形ハッシュ3件一致。旧期待追随は
  計上強化方向のみ（`test_compiler62_k05.py` 1形、
  `test_compiler63_k05.py` のstubを対が両方ある形へ変更、
  理由コメント付き）。
- 新規 `modify/test_compiler64_k05.py` 31/31 PASS
  （分母は本スイート31件のみ）。関連回帰46スイート逐次
  全exit 0。
- 仕様は変更履歴64追記のみ、条項新設なし、MUSTを含む行数
  300不変。編集後仕様SHA-256
  `e6e799461de5b16c6d90d773ca504b4593a7a5611e74ecf0890fe3f931473367`。
  `modify/modify-profile.md` へ追随。CVT規範の本文明記は
  生成表再生成と一体で判断する課題として残置した。
- 残FAIL: 両方とも無い `hhea`／`hmtx` の直接TTFont、
  実体化済みmetrics辞書のグリフ欠落（未捕捉 `KeyError`）、
  生バイト列が読めない形の `hhea`／`vhea` 宣言・長さ、
  末尾余分バイト自体、その他compiler63残FAIL。

## 系統B（`reports/compiler64-k08.md`）

- K08共有なし異節・行距離162–169 主326／曖昧124を全件裁定
  （主C0／D326、曖昧C0／D124、確定矛盾0件は本スライス内のみ。
  義務矛盾不在は未証明）。根拠名指し機械照合欠落0、分割算術・
  ペア単位一致・マスク述語等価性を機械検証し生成器へ取り込み
  済み。新規 `ga-lean/test_compiler64_k08.py` 15チェック全PASS。
  K08関連回帰60スイート全PASS。
- 統合時に仕様最終状態（SHA-256 `e6e79946…`）で生成表の
  再生成・syncを再実行し、生成器2件・sync `--check` PASS、
  ハッシュ不変を確認した（系統Bが変更履歴64反映後に
  再生成・再sync済み）。条項527・曖昧70・本スライスの
  ペア集合（主326／曖昧124）は不変（semantic71
  `caa724b9…` 22,018行、normative71 `3a8c83ba…` 1,333行、
  主Lean `157eeeb4…` 33,979行）。
  宣言スナップショットは 1050/742/54/44/1 = 1,891。
- semantic71単体（22,018行）Lean 4.22.0コンパイルは
  timeout 60秒で未完了・成功未確認。主Lean全体単一ファイルも
  未実施、義務矛盾不在は未証明。
- 残る未裁定層: 共有なし異節・距離170以上
  主40,001／曖昧10,939、素のマーカーなし義務、マーク付き
  曖昧形式の独立義務ペアリング、may/shouldペアリング、
  df境界依存（既存スライス）。

## 統合回帰

- 統合回帰は `logs/compiler64-integration-regression.log`
  （前弾126スイート＋新規2スイート＝128スイート逐次、
  全てexit 0）。受け入れは PASS 31 / FAIL 0 / 全31件
  （分母は31件のみ、他スイートと合算しない）。
  UNINTEGRATEDのFAIL表示は維持されている。

## 残FAIL

- UNINTEGRATED 3件、K04性能保証なし・他書体未測定・
  臨界集合完全性未証明、K05 tz_*最終値・注釈なし素通り・
  型証明不能WS[]・入口未証明経路等のMayLeak過剰近似・
  区間の証明できない動的点番号/RP間接参照のZone0計上・
  負/無界CVT添字・CVT規範の本文明記・保持上限超過・
  両方とも無い `hhea`／`hmtx` の直接TTFont・実体化済み
  metrics辞書のグリフ欠落等、
  K06総命令数上限、
  K08義務矛盾不在未証明・未裁定層（共有なし異節・距離170以上
  40,001/10,939等）・df境界依存、
  semantic71現行版Leanコンパイル未確認・Lean全体未完、
  CFF/TTC/可変フォント未対応、serif系TH067（緩和には
  ユーザー裁定が必要）、DSIG暗号検証なし、
  Python 3.14以降未検証、fontTools 4.46未満未検証。
  rc64凍結版は不変。rc64・アーカイブへのApache-2.0
  遡及適用は未決定。
