# 第百八十一弾（compiler183）統合報告

正式完成宣言と 7.1.0 公開。本人が 2026-12-30 に
正式完成宣言と 7.1.0 公開を承認した。

## 宣言

- 状態表記は「TrueSharp 7.1.0（正式版、2026-12-30宣言）」。
- 宣言の意味は正式完成基準
  （`docs/formal-completion-criteria.md`、修正条項優先）
  どおり、対応範囲（単一 `glyf`／CLI `.tsharp`・`.trs`／
  Standalone UPEM 2048）内で既知 FAIL がなく、範囲外は
  診断で安全に止まり、主張は証拠の範囲内にあること。
- ゲート F1〜F10 はすべて閉じた（F3〜F8 は主張を絞って。
  判定は `docs/formal-acceptance.md`）。
- 完成後の保守はベストエフォート・不具合修正中心であり、
  次期版の約束はない。配布はタグ `v7.1.0` の GitHub
  Release のみで、PyPI 等の公開インデックスへは出さない。

## 版上げと文書

- 版を 7.1.0rc2 → 7.1.0 へ上げた（pyproject、setup.py、
  packaging、`truesharp.py` の VERSION と help）。
  Development Status classifier は `4 - Beta` から
  `5 - Production/Stable` へ（`6 - Mature` は既知制限の
  残存・ベストエフォート保守・限定範囲と釣り合わないため
  不採用）。`Private :: Do Not Upload` は維持。
- README・LIMITATIONS・release-notes・tutorial・faq・
  cli-reference・examples・compatibility・development・
  formal-acceptance・formal-completion-decisions・
  examples/README・仕様ヘッダと変更履歴を宣言文面へ更新。
  LIMITATIONS の残 FAIL・既知制限は消していない。
  歴史的記録（beta2・RC1・RC2 節、reports/、STATUS.md）は
  当時の記録として保持した。
- 生成意味論・受理範囲は RC2 から変更していない。代表例の
  生成バイトは RC2 時点と同一であることをハッシュ固定で
  確認した（hello `9d264320…a2004`、standalone-H
  `ef754e1d…08e0c`、compute `44429d53…75c75`。
  新規 `test_compiler183_integration.py` 32件）。

## 成果物とクリーン環境実測

- `TrueSharp-7.1.0.zip`、`truesharp-7.1.0-py3-none-any.whl`、
  `truesharp-7.1.0.tar.gz`、`SHA256SUMS-7.1.0.txt` を作成。
  チェックサムは `SHA256SUMS-7.1.0.txt` が正。
- クリーン環境（新規 venv、Python 3.12.3）で成果物のみから
  必須3用途を実測した。wheel 経路: hello 968B、compute
  1,172B、turing-sieve 9,180B、standalone-H（輪郭JSON）
  988B、hint-H を DejaVuSans へ Modify 752,812B。
  sdist 経路でも `--version` と hello が通り、hello 出力は
  wheel 経路とバイト同一。実測はこの1組合せで、環境主張は
  F8 の6組合せのまま。
- beta2・RC1・RC2 成果物と rc64 凍結 ZIP は上書きせず、
  不変照合済み。

## 最終全分母再確認

- 本体回帰405スイート全 exit 0（ga-lean 290件は凍結資産
  として分母分離。初回 FAIL 2件は compiler177 系の旧ピン
  （「宣言ではない」前提）を宣言文面へ追随させ、個別
  再実行で全 PASS。期待緩和なし。実行は進捗記録からの
  再開を含む）。
- 受け入れ PASS 31 / FAIL 0 / 全31件（分母分離）。
- 正式版受け入れ主分母 PASS 44 / FAIL 0 / 全44件、
  実フォント分母 PASS 2 / FAIL 0 / 全2件。

## 公開

- public main へ push し、タグ `v7.1.0` を作成して push した。
- GitHub Release 用リリースノート完成文を用意した。
  Release 自体の作成・公開は本人の承認に基づき別途行う
  （本弾では行っていない）。

## 残 FAIL・既知制限（正直に残す）

型検査網羅性未証明、内部 API 側 `tz_*`・型代替和集合256
超過の素通り（主張範囲外）、K04 性能保証なし・臨界集合
完全性未証明・上限内でも秒級〜数十秒級、K06 完走保証
なし、K08 義務矛盾不在未証明、Lean 未完（隔離・凍結）、
CFF/TTC/可変フォント未対応、保持テーブル内部破損の OTS
通過は主張しない、未実測 OS・版・組合せは保証外等は
LIMITATIONS.md のとおり。宣言はこれらを消すものではない。
