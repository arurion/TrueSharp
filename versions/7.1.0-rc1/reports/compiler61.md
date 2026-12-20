# コンパイラ第五十九弾 統合報告（2026-12-20）

ライセンス決定（Apache-2.0）と、公開可否・版番号の委任
（「任意」→「公開して 7.1.0-beta1」）を適用した。
GA・凍結・完了宣言ではない。実用ベータ基準 B1〜B7 は
すべて閉じたため、基準上「実用ベータ完成」と宣言できるが、
GA・義務矛盾不在の証明・Lean 全体証明は主張しない。
UNINTEGRATED 3件ほか既知残 FAIL は未解消（FAIL 表示維持）。
rc64 凍結 ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を照合した。

## ライセンス（Apache-2.0、2026-12-20 ユーザー決定）

- 作業場ルートとリポジトリルートに `LICENSE`（Apache-2.0 全文、
  Copyright 2026 arurion）と `NOTICE` を追加。
- pyproject に `license = {text = "Apache-2.0"}` と Apache
  classifier を追加。`Private :: Do Not Upload` は PyPI 誤投稿
  防止として維持（リポジトリ公開とは別）。
- README・`docs/release-notes.md` にライセンス明記と
  「TrueSharp で生成・改造したフォントの権利は利用者に帰属し、
  本ライセンスの対象外」の一文を追加。NOTICE にも英文で明記。
- wheel / sdist への LICENSE・NOTICE 同梱と METADATA の
  `License: Apache-2.0` / `License-File` を実測確認。
- 新規 `test_compiler61_license.py` 23/23 PASS。既存テストの
  期待追随は決定への追随であり緩和ではない
  （test_compiler60_beta のライセンス未宣言前提、
  test_cli の --version 表記、test_compiler9_sdist の
  wheel 同梱範囲＝制限一覧 release-notes のみ許可）。
- **遡及適用**: rc64 凍結版と過去版アーカイブには触れていない。
  Apache-2.0 をそれらへ遡及適用するかは未決定であり、
  リポジトリルート NOTICE・README にその旨を明記した。
  要ユーザー判断。

## 版番号 7.1.0-beta1

- 仕様ヘッダ（バージョン・最終更新日・ステータス）、
  pyproject（`7.1.0b1`、Development Status :: 4 - Beta）、
  `truesharp.py` VERSION（--version）、
  `packaging/truesharp/__init__.py`、README 題名・状態ブロック、
  リリースノートを beta1 へ更新。作業場・リポジトリ内の
  ディレクトリ名と仕様ファイル名は作業名 7.1.0-rc1 のまま
  （改称は版番号のみ。パス変更はリンク・生成器を壊すため）。
- 仕様ヘッダ変更で生成表が stale になったため
  normative71 / semantic71 を再生成し本体へ再 sync。
  条項527・曖昧70・候補集合は不変（ヘッダのみの変更）。
- リリース成果物 ZIP / wheel / sdist に制限一覧
  （`docs/release-notes.md`）を同梱し、チェックサムを
  `SHA256SUMS.txt` に記録した。

## 公開前チェック

リポジトリ全履歴（73コミット、blob 2,163件）を走査した。

- GitHub トークン・API キー・秘密鍵・AWS キーの混入: 0件
- メールアドレス（本文）: 0件。コミット著者には
  `arurion-muse@muse.ai` 等が含まれる（Muse Mail の
  公開前提アドレスと noreply アドレスのみ）
- UNDERTALE 実データ（data.win / UNDERTALE.exe）: 0件。
  実行ファイル・フォント・ZIP 等のバイナリも履歴に無い
- Tailscale IP・個人情報（注文番号等）: 0件
- `/home/hatch/...` という VM 内パスが報告 JSON 5件
  （うち1件は rc64 側）に残る。秘密情報ではないが、
  公開後に見える点として記録する

問題は見つからなかったため、`arurion/TrueSharp` を
public 化した（確認結果は統合報告の追記・朝統合報告参照）。

## 統合回帰

- 統合回帰は `logs/compiler61-integration-regression.log`
  （前弾121スイート＋新規1スイート＝122スイート逐次）。
  ライセンス適用直後の回帰は全 exit 0。beta1 改称直後は
  仕様ヘッダ stale 等で K08 系ほか44スイートが FAIL となり、
  生成表再生成・期待追随後に再実行した。
  受け入れは PASS 31 / FAIL 0 / 全31件（分母は31件のみ）。
- `kit/patched/test_k08_ga_lean.py` は統合回帰の対象外で、
  宣言スナップショット等の歴史的ピンが stale なまま
  5件 FAIL する（本弾以前からの状態。本弾では触れていない）。

## 残FAIL

- UNINTEGRATED 3件、K04性能保証なし・他書体未測定・
  臨界集合完全性未証明、K05注釈なし素通り（内部 API 化したが
  素通り自体は残る）・型証明不能WS[]・tz_*最終値・
  保持上限超過等、K06総命令数上限（TH238は警告で完走保証なし）、
  K08義務矛盾不在未証明・未裁定層（共有なし異節・距離140以上
  41,049/11,264等）・df境界依存、
  semantic71現行版Leanコンパイル未確認・Lean全体未完、
  CFF/TTC/可変フォント未対応、serif系TH067
  （緩和にはユーザー裁定が必要）、DSIG暗号検証なし、
  Python 3.14以降未検証、fontTools 4.46未満未検証。
  rc64凍結版は不変。ライセンス未宣言は解消した。
