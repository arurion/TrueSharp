# コンパイラ第五十八弾 実用ベータ基準 B1/B3/B4/B5（2026-12-20）

実用ベータ完成基準
（goals files `TrueSharp-実用ベータ完成基準-2026-12-20.md`）の
未了のうち、ユーザー決定不要な B1（Python 対応範囲）、
B3（制限一覧の README 冒頭集約）、B4（ベータ・GA でない旨の
明記）、B5（公開 API 線引き明記）を閉じた。
ライセンス・公開可否・版番号は決めていない。
GA・凍結・完了宣言ではない。UNINTEGRATED 3件ほか既知残 FAIL は
未解消（FAIL 表示を維持）。

## B1. Python 対応範囲: 実測で確定（狭めていない）

`requires-python >=3.10` はそのまま維持した。根拠は実測である。
公開配布物（PyPI の uv 経由で取得した python-build-standalone）
で CPython 3.10.22／3.11.18 を用意し、現行作業場からビルドした
wheel（`truesharp-7.1.0rc1-py3-none-any.whl`）を各版の素の
venv へ依存込みでインストールして、作業場外 cwd で実行した。
Python 3.12.3 も同条件で再実測した。

各版10ケース（分母は各版10件のみ）:

- `--help`／`--version` 終了コード0
- examples: hello（Standalone）、standalone-H（--outline-json）、
  compute.trs、hint-H（Modify、DejaVuSans）すべて終了コード0
- 設定ファイル `truesharp.toml` 経由の Modify
  （3.10 は `tomli` 経路、3.11／3.12 は標準 `tomllib`）
- 診断ケース終了コード1、使用法エラー終了コード2
- `python -m truesharp --version` 終了コード0

結果: 3版とも10/10。hello／standalone-H／compute／
hint-H Modify／設定経由 Modify の出力5件は3版でバイト同一
（SHA-256 一致）だった。解決された fontTools は
3.10 で 4.65.0、3.11／3.12 で 4.69.1。3.10 の `tomli` は
2.5.0 が解決され、設定読み取りが実際に通った。

追加確認（分母は各々のみ）:

- `test_cli.py` を 3.10.22／3.11.18 の venv Python で実行し、
  どちらも 60/60 PASS。
- sdist（`truesharp-7.1.0rc1.tar.gz`）を 3.10.22 の素の venv へ
  インストールし、hello 出力が wheel 版とバイト同一。
- Python 3.13.18 は Modify 1ケースのみ確認し、出力は
  3.12.3 とバイト同一。3.14 以降は未検証であり、README・
  リリースノートにその旨を明記した（対応を名乗らない）。

これにより「3.10／3.11 未検証」という従来の残 FAIL 表記は
解消した。残るのは 3.14 以降未検証と、fontTools 4.46 未満
未検証である。

## B3. 制限一覧の README 冒頭集約

README の状態ブロック直後、インストール節の前に
「実用ベータとしての位置づけと制限（要約）」節を新設し、
対応範囲と既知の制限を一覧化した: glyf 単体のみ／
CFF・TTC・可変・カラーは TH070、実署名 DSIG は TH070 で
暗号検証なし、セレクタ曖昧は TH067 で代替指定へ誘導、
複合幾何操作 TH032、証明不能 replace は TH073、
Standalone プレースホルダ輪郭、性能保証なし、
`stab select = All` の TH238 は警告、Python 実測範囲。
詳細な「制限と残 FAIL」節は後段に残し、冒頭要約から
リリースノートと STATUS へ誘導する。後段の仕様整合性
項目に残っていた古い未裁定ペア数は現行値
（共有なし異節・距離140以上 主41,049／曖昧11,264）へ
追随させた。

## B4. ベータ・GA でない旨の明記

README 冒頭要約と、新設した `docs/release-notes.md`
（ドラフト、版番号未確定と明記）の両方に次を明記した:
実用ベータであり GA ではないこと、仕様・CLI・診断の意味は
破壊的変更を含めて変更され得ること、義務矛盾不在は未証明で
Lean 全体証明・end-to-end 証明は未完であること、
semantic71 現行版の Lean 確認も未完であること。
リリースノートは README のドキュメント一覧からリンクし、
sdist の `MANIFEST.in` にも追加した（相対リンク解決は
既存 sdist テストが機械照合する）。

## B5. 公開 API の線引き

README 冒頭要約、リリースノート、`docs/development.md` に
明記した: 公開 API は CLI と TrueSharp ソース言語だけ。
Modify 直接 `generate.Program` API を含む Python 内部
モジュールは内部 API で予告なく変わる。注釈なし単位不一致の
素通りが残るため公開面に含めない。`strict_types=True` は
実験的扱い。ソース言語自体もベータ期間中は破壊的変更が
あり得る。

## 付随する追随

- `docs/tutorial.md`、`docs/cli-reference.md`、
  `docs/development.md` の Python 実測表記を B1 実測へ追随。
- `examples/truesharp.toml.example` の「Requires Python 3.11+」
  という古い表記を、tomllib／tomli 両経路の実態へ修正。

## 機械照合

新規 `test_compiler60_beta.py` 43/43 PASS。README 冒頭要約の
存在と制限トークン、B4 明記が README とリリースノートの
両方にあること、リリースノートのリンクと MANIFEST.in 収録、
B5 線引き文言、`requires-python >=3.10` 維持、各ドキュメントに
3.10.22 実測記録があり古い未検証表記が残っていないこと、
3.14 以降未検証の明記を照合する。

## 残FAIL

- UNINTEGRATED 3件、K04 性能保証なし・他書体未測定・
  臨界集合完全性未証明、K05 注釈なし素通り（B5 で内部 API 化
  したが素通り自体は残る）・型証明不能 WS[]・tz_* 等、
  K06 総命令数上限、K08 義務矛盾不在未証明・未裁定層
  （共有なし異節・距離140以上 41,049/11,264 等）、
  semantic71 現行版 Lean 未確認・Lean 全体未完、
  CFF/TTC/可変フォント未対応、serif 系 TH067、
  DSIG 暗号検証なし、Python 3.14 以降未検証、
  fontTools 4.46 未満未検証、ライセンス未宣言。
- 実用ベータ基準の残りは B6（ライセンス・公開可否）と
  B7 の版番号確定、およびリリース成果物へのチェックサムと
  制限一覧同梱であり、いずれもユーザー決定または公開判断に
  紐づくため本弾では決めていない。
