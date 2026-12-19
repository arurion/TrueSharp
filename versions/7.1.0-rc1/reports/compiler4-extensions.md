# TrueSharp 拡張子 .tsharp / .trs 両対応（2026-12-19）

ユーザー決定: ソースファイル拡張子は `.tsharp`（長形）と
`.trs`（短形）の両方。GA・凍結・完了宣言ではない。
rc64凍結版は不触。

## 反映

- 仕様1.2節に拡張子の定義を追加（両者は同一言語・同一
  ソース形式、拡張子で字句・構文・意味論・診断は不変）。
  5.7節系の `.tsharp` 言及も両形表記へ。`modify-profile.md`
  も追随。
- examples を改名: `hello.tsharp` / `hint-H.tsharp` /
  `standalone-H.tsharp`（長形）と `compute.trs`（短形の実例）。
  旧 `.ts`（TypeScriptと衝突）は使用例から廃止。
- CLI `--help`（説明・使用例・source引数）に両拡張子を明記。
  CLIは拡張子で受理可否を変えず、どちらも同じ経路で処理する。
- README・setup.py allowlist・MANIFEST.in・関連テストの
  examples参照を追随。

## 検証

- `test_cli.py` に両拡張子テスト4件を追加し **60/60 PASS**:
  同一ソースを `.tsharp` / `.trs` でコンパイルして出力TTFが
  バイト同一、helpに両拡張子明記。
- 主要回帰（逐次、全てexit 0、分母は各スイートのみ）:
  test_outline_cli 38/38、modify/test_compiler2_replace 42/42、
  kit/patched/test_k08_ga_lean 39/39、
  ga-lean/test_k08_round5_lean_spec 20/20、
  kit/patched/test_fullpath（UNINTEGRATED FAIL表示継続）、
  modify/test_modify 74/74、modify/test_integration4 38/38、
  受け入れハーネス PASS 31 / FAIL 0 / 全31件。
- 仕様編集に伴いLean生成表2件を再生成・本体へ再syncし、
  GA報告の仕様／Leanハッシュを追随。意味論条項は519→521件
  （may 8→10件。増分はコンパイラ第二弾の replace 受理条件
  2条項で、拡張子定義自体は条項を増やしていない）。
  候補ペア件数は不変、新規候補なし。義務矛盾の不在は
  依然未証明。

## 残FAIL

- UNINTEGRATED 3件ほか既知の残FAILは不変。
- 拡張子のMIMEタイプ・editor連携（シンタックスハイライト等）は
  未整備。
