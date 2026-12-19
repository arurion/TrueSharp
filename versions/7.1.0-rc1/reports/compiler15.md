# コンパイラ第十三弾 統合報告（2026-12-20）

2track（K04 censored継続・K08次帯）を統合した。GA・凍結・
完了宣言ではない。UNINTEGRATED 3件ほか既知残FAILは未解消
（3件ともFAIL表示を維持）。rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を照合した。仕様本文・抽出実装は本弾では無編集である。

## 2系統

1. **K04 censored継続測定**（`reports/compiler15-k04.md`）
   - 同条件1回で新規解決2,160グリフ（Tangut 720／Sazanami
     1,440）、署名変化0件、打切り・エラー・unknown 0件、
     pending 0件維持。6書体累計29,293件で署名変化0件
     （分母は測定範囲のみ）。
   - censored 4,265→2,105件（Tangut 1,420／Sazanami 685、
     全件未開始の固有輪郭）。被覆 Tangut 79.4%・Sazanami
     94.9%。性能保証なし、他書体・Noto CJK未測定、
     rc64側同欠陥は記録のみ・無修正。
2. **K08次帯 df15〜16 裁定**（`reports/compiler15-k08.md`）
   - 本体76・曖昧形22ペアを全件裁定し確定矛盾0件
     （テスト層のみ、生成器帯は据え置き）。
   - 残件1,685/921のうちdf>=17の1,307/762は未裁定。
     テスト層裁定済み合計378/159だが生成ヘッダは依然
     1,685/921をUNADJUDICATED計数。義務矛盾不在は未証明。
     次帯候補df17〜18（162/30）だが費用対効果は逓減。

## 統合回帰

ログは `logs/compiler15-integration-regression.log`
（compiler14の32スイート＋compiler15-k08追加＋acceptance、
逐次）。結果はログ末尾TOTAL参照。受け入れは
PASS 31 / FAIL 0 / 全31件（他スイートと合算しない）。

## 残FAIL

- UNINTEGRATED 3件、K04性能・censored 2,105件、
  K05注釈なし素通り等、K08義務矛盾不在未証明・
  オーバーフロー未裁定1,307/762ペア、Lean全体未完、
  CFF/可変フォント未対応、Python 3.10/3.11未検証、
  ライセンス未宣言。rc64凍結版は不変。
