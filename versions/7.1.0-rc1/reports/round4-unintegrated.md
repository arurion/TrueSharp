# TrueSharp 7.1.0-rc1 round4: UNINTEGRATED 3件の棚卸しと縮小可否判定

日付: 2026-12-18 (JST)
対象: `kit/patched/fullpath.py` の `UNINTEGRATED` 3件
（型検査網羅性、stab select=All 総命令数上限、Modify表合成）。
他系統並行編集中のためコード変更は最小限とし、本作業の変更は
`UNINTEGRATED` の文面・コメント更新のみ（挙動変更なし）。
rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
不変を確認した。GA・完了・凍結の宣言はしない。外部出力なし。
**結論: 3件とも削除・成功扱いは不可。件数は3件のまま FAIL 表示を
継続する。ただし3件とも旧文面が実態より広く／古く、範囲を
具体的な残件へ狭めて書き換えた。**

## 1. 型検査網羅性

旧文面後半「Modify direct generate.Program API bypasses source
type checking」は round3 K05（`reports/round3-k05.md`）で実態と
ずれていた。現在は直接APIでも、任意注釈（decl/lit/tape/
top_tapes 末尾要素、関数 param_types/return_type）と型確定
アンカー（cast2・旧cast形式・rcvt・ppem・比較/論理結果）から
決まる範囲では単位型を検査する（`modify/generate.py` 冒頭
docstring にも明記済み）。本作業で
`modify/test_k05_modify_types.py` を再実行し 49/49 PASS
（「残FAIL(意図的受理): 注釈なし単位不一致は検査不能」を含む）
を確認した。

残件（縮小不可の理由）:

- (a) ソース型検査はトークン走査ベースで、全プログラムに対する
  網羅性はプローブ実測（k05-4 の約250ケース等）の裏付けであり
  証明ではない。`_infer` で未知になる部分式は名前・幾何
  ステージの診断に依存する。AST化なしに閉じない。
- (b) 直接APIは注釈も確定アンカーも無い単位不一致を依然
  素通りさせる。未注釈の関数シグネチャ、hcall、raw asm 内の
  単位、分岐内でのみ確定した型も対象外。閉じるには注釈必須化
  （従来形式と、型注釈を落としたASTを渡すソース経路を壊す）
  か、fullpath `_scalar_stmts` が型注釈付きASTを出す変更が要る。
  どちらも並行編集中に本作業で踏み込む範囲ではない。

文面更新: 後半を「unit checking limited to annotated/anchored
nodes (unannotated unit mismatch still passes; not a substitute
for source type checking)」へ差し替え、コメントにも (b) の
現状と閉じ方を明記した。

未反映（統合側判断、本作業では未実施）: 仕様ドラフト 5.7.6.4
と `modify/modify-profile.md` への注釈形式反映（round3-k05
残FAILのまま）。

## 2. stab select=All 総命令数上限

旧文面は TH238 警告の存在までは書けていたが、round3 K06
（`reports/round3-k06.md`）で Modify 側（直接API・ソース経路
とも）にも TH238 が入り、生成も16倍アンロール＋共有ヘルパ形へ
揃い、係数が Modify 実測で約1%以内一致を確認済みである点が
反映されていなかった。

現状の到達点: コード量・Storage は P に対して O(1)
（Discrete 5,367B／Continuous 10,538B、確保一律20）、
完走境界は実測 Discrete P<=138、Continuous P<=54
（r=5/k=10）・P<=68（r=0）・P<=19（k=1e9+7, r~k/2）。
上限超過時は仕様7.2(2) の実行時停止（pedantic err=139）で、
TH238 は両プロファイルでグリフごと警告する。

残件（縮小不可の理由）:

- 実行命令数は意味論上 O(P)（全頂点が RNG 進行2回＋変位を
  消費）であり、生成形の工夫では FreeType 1M 総命令数上限を
  超えた完走は原理的にできない。TH238 は警告であり完走させる
  ものではない。
- 推定は stab 断片単独で、既存ヒント保持部・整列・when・
  compute・IUP を含まない。無警告は完走保証ではなく、推定誤差
  約1〜2.5% による境界付近の誤警告・見逃しがあり得る。
  診断位置も Standalone pos=0／Modify 位置なしの水準。

文面更新: TH238 が両プロファイル（直接API・ソース経路とも、
係数共有・Modify実測約1%）であること、断片単独推定で無警告が
完走保証でないことを明記した。

## 3. Modify表合成

旧文面「Modify Profile table synthesis from fullpath
(Standalone font synthesis only...)」は、Modify表合成そのものが
無いかのように読めたが、実態は合成が `modify/` 側
（`source.py`＋`generate.py`＋`modify_proto.py` の
`apply_modify`/`modify_file`: fpgm/prep/cvt/gasp/glyf命令/
metrics/kerning/maxp、保持規則・オフセット・原子書出し）に
存在し、fullpath 内の合成が Standalone 専用という配置の話で
ある。ただし具体的な残件が1つ実在し、本作業で再現確認した。

残件（実測、2026-12-18、DejaVuSans 入力・直接 Payload）:

- グリフ命令総量（Keep+Append では既存＋GS_INIT 42B＋追加、
  Replace では置換総量）が **32,768〜65,535B** のとき、
  `modify_file` が未捕捉 `struct.error`
  （`'h' format requires -32768 <= number <= 32767`）で落ちる。
  仕様上は 65,535 ちょうどまで受理が正（超過は TH111／
  オフセット総量超過は TH113、5.7.7.2節）であり、診断ですら
  ないクラッシュである。
- 境界確認: Replace 総量 32,767B は成功し読み戻し長も一致、
  32,768B と 65,535B は上記例外。単純グリフ（A）・複合
  グリフ（Agrave、Keep+Append 40,002B）とも同じ。
- prep／fpgm の 40,002B は Modify でも成功する（uint16
  命令長フィールドを持たないため）。Standalone も成功する:
  `kit/patched/fullfont.py` が fontTools の符号付き `>h`
  instructionLength pack を避ける splice（空プログラムで
  compileCoordinates し `>H` 長＋命令列を差し込む）を単純
  グリフについて実装済み。`modify_proto.py` には同等の
  splice が無い。
- stab 経路は round3 で O(1) 化されこの範囲へ到達しなくなった
  が、when 多重展開・asm 等の他経路では残る
  （round3-k06 残FAILどおり）。

縮小可否: この残件は原理的上限ではなく実装の穴であり、
fullfont 方式の splice を Modify 側へ移植すれば閉じ得る
（複合グリフでは命令列配置位置が異なるため単純グリフ用の
splice をそのまま使えるかは要確認。fontTools の読み戻し側
符号付き unpack による検証経路への影響も要確認）。
ただし他系統並行編集中のため本作業では実装せず、文面を
「合成は modify/ に存在する。残件はグリフ命令総量
32,768〜65,535B の未捕捉 struct.error」へ具体化するに留めた。
修正する場合は上記境界（32,767/32,768/65,535、単純・複合、
Keep+Append/Replace、読み戻し・FreeType 実行）をテストで
固定すること。

なお Modify の他の未対応（compose 構造変更 TH073、曲線
ステム抽出の全面規範化、孤立参照の保守的 TH073、対応外
プロファイル TH070 等）は `modify/generate.py`・
`modify/source.py`・`modify/modify_proto.py` の docstring に
既に明記されており、本 UNINTEGRATED 項目の範囲には含めない。

## 変更・検証

- 変更: `kit/patched/fullpath.py` の `UNINTEGRATED` 3件の
  文面と付随コメントのみ。件数3件・FAIL行印字は不変
  （import して3件の FAIL 行を確認）。挙動変更なしのため
  回帰は上記 `test_k05_modify_types.py` 49/49 と import 確認
  のみで、他テストは未実行（文面のみの変更であることを明記）。
- `STATUS.md` は round3 以前の記述（Modify直接APIは型検査を
  通らない、等）が残っており、本棚卸しと食い違う箇所がある。
  並行編集との衝突を避けるため本作業では触っておらず、
  統合時に round3＋本報告へ追随させる必要がある。
- 残FAILは上記3件すべて。いずれも成功扱いにしていない。
