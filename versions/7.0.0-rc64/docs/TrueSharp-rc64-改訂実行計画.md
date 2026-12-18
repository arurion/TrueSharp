# TrueSharp rc64 改訂実行計画

- 開始日: 2026-12-17
- 担当: Muse
- 理由: Claude の無料枠が少ないため、rc64 改訂作業を Muse 環境で進める。
- 原本: `~/workspace/projects/truesharp/rc64-pre6/` は書き換えない。
- 作業場: `~/workspace/projects/truesharp/rc64-revision/`
- 差分リスト: `TrueSharp-rc64-修正差分リスト.md`

## 進め方

Claude への引き継ぎ前提ではなく、Muse 環境で改訂案、検証、受け入れテストまで進める。

ただし、Claude 的な「看板だけ盛る」進め方はしない。未実装、未検証、失敗は FAIL または未対応として明示する。P0 が残る間は凍結可能とは言わない。

## 作業系統

1. **仕様中核**
   - 対象: A群、C群、D群、E群、F群
   - 成果物: 仕様改訂ドラフト、節ごとの差分説明、診断コード割当案
   - 作業場: `~/workspace/projects/truesharp/rc64-revision/spec/`

2. **Modify Profile**
   - 対象: B群、I08
   - 成果物: Modify Profile 仕様案、最小プロトタイプ、既存フォント保持／置換／追加テスト
   - 作業場: `~/workspace/projects/truesharp/rc64-revision/modify/`

3. **GA・Lean主張範囲**
   - 対象: G群、H群、J群の一部
   - 成果物: GA報告改訂ドラフト、Lean説明・表現修正案、未形式化範囲の明記
   - 作業場: `~/workspace/projects/truesharp/rc64-revision/ga-lean/`

4. **検証キット・受け入れテスト**
   - 対象: I群、D02、D04、I06、I07
   - 成果物: 失敗時終了コード、絶対パス除去、GPOS決定性、ミニコンパイラ呼出分岐、ジオメトリ比較範囲、3用途受け入れテスト
   - 作業場: `~/workspace/projects/truesharp/rc64-revision/kit/`

## 凍結判定

次を満たすまで rc64 凍結可能とは判定しない。

1. P0項目が対応済みである。
2. 3用途の受け入れテストが、参照インタプリタと実機で通る。通らないものは FAIL として残る。
3. GA報告と Lean の主張範囲が証拠範囲へ合っている。
4. 原本ハッシュが不変である。
5. 改訂ドラフトとの差分が分類されている。

## 報告方針

- 進捗はこのサイドチャットで報告する。
- メインチャットには重要結果だけ戻す。
- 途中経過で「完成」「全件一致」「矛盾0」とは言わない。件数、分母、除外条件、失敗を併記する。
