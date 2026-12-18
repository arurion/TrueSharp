# TrueSharp 7.1.0-rc1 round2 統合報告

日付: 2026-12-18 (JST)
対象: STATUS.md残FAILのうち着手可能なもの（K05/K04/K06/K08）。
rc64凍結ZIP SHA-256 `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574` 不変。
GA・完了・凍結宣言はしていない。外部出力なし。
詳細: `round2-k05.md` / `round2-k04.md` / `round2-k06.md` / `round2-k08.md` / `round2-integration.md`。

## K05 Modify直接API型検査

- `modify/generate.py` 入口に Program/config 全体検証を追加。型・未知フィールド、
  ops全種別、関数形・呼出整合、スカラーAST全種別を計画段前に診断化
  （原則TH073、固有コード優先）。循環ASTもTH073化。
- 付随修正: hcallヘルパ依存閉包漏れ（未生成FIDをCALLする誤生成）、
  prep_call引数のPushConst32化、重複gid上書き診断化など。
- 新規 `modify/test_k05_modify_api.py` 110/110 PASS。不正プローブ約175件で
  診断169件・意図的受理6件・生例外なし。
- 残FAIL: スカラー単位型（int/funits/px/frames/bool）はASTに型情報が無く
  検査不能で単位不一致は素通り。ソース型検査の代替ではない。

## K04 curve_extreme統一・未規定表

- `extraction.curve_extreme` を正規実装とし geo/generate が委譲。
  旧Modify実装の誤り（平坦極値TH067、implied欠落、全off極値誤り、
  空IndexError、未知方向黙認）を修正。
- 候補同一性属性、重複/退化/共有頂点診断表、ov併合=和集合測度、
  使用部分タイ（member=）を仕様3.6.1へ規範化し実装。
  coord/lo/hi/ov等をFraction厳密比較化。
- c02独立実装Bとblind2へ共有頂点除外を追随（fuzz 240/240、blind agree 87/0）。
- 新規 `test_k04_round2.py` 47/47 PASS（統合後）。
- 残FAIL: ペア別名経由Outerは宣言時判定のためTH067（保守側）。
  200頂点性能、曲線被覆float推定、stage2暫定抽出は従来どおり。

## K06 select=All上限・Storage算定

- 実行命令数O(1)化は意味論上不可能と判断し、推定がFreeType上限
  1,000,000超で警告TH238 `StabAllInstructionCapRisk` を出す形に規範化
  （仕様5.6.2(3)・7.1登録、係数は仕様固定）。
- boolean条件のbitopヘルパ誤用を修正し完走境界が回復
  （Discrete P136、Continuous r=0 P68等、仕様実測と整合）。
- Continuous Storage算定を `max(20,16+4P)` から一律20へO(1)化
  （仕様5.6.2(8)改訂、破壊的変更明記）。Modify生成も並行RNG化して追随。
- 新規 `test_k06_round2.py` 36/36 PASS。
- 残FAIL: 上限超過時の完走自体は不可（UNINTEGRATED FAIL表示継続）。
  Modify直接APIではTH238なし、推定係数はStandalone基準でModify実コスト未測定。

## K08 Lean再抽出・部分対応8行

- Leanへ7.1変更を反映: 保護識別子45件（Touch）、診断92件
  （TH067–074・113・115・116・238）、GS初期化42バイト列、
  .Touch認可・TH068分離・TH112ヘルパ深度。Lean 4.22.0警告なしコンパイル。
- 部分対応8行: 4行を7.1新規固定実測として記録、4行はGA-FAIL残置
  （GPOS uharfbuzz欠落、全体HarfBuzz脚未実行、ミニコンパイラ件数不一致、
  幾何分母定義不一致）。期待値不変更。
- 新規テスト 17/17・12/12、`test_k08_ga_lean` 39/39。
- 残FAIL: NormativeLaw条項表等の全面再抽出は未完。未再現2行、
  ネイティブIA32未確認は従来どおり。

## 回帰

逐次実行で kit 29本・modify 13本・ga-lean 2本すべて終了コード0
（詳細は `round2-integration.md`）。UNINTEGRATED 3件のFAIL行は表示継続し
成功扱いにしていない。期待値変更は理由コメント付きのもののみ。
