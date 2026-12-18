# TrueSharp 7.1.0-rc1 round8: UNINTEGRATED Modify表合成の縮小

日付: 2026-12-19 (JST)
対象: UNINTEGRATED 3件のうち「Modify表合成が fullpath 外」。
rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
不変を照合した。rc64凍結版は変更していない。
GA・完了・凍結の宣言はしない。外部出力なし。仕様ドラフトは
変更していない（本件は実装の入口配置であり言語規則の変更では
ないため。仕様最小編集の範囲で無編集を選択）。

## 結論

fullpath 単一入口から Modify Profile 表合成へ到達できるように
なった。ただし全面統合ではない: 合成本体の実装は `modify/` に
残り、fullpath 側は遅延委譲である。UNINTEGRATED は3件のまま
FAIL 表示を継続し、第3件の文面を到達範囲と残りへ具体化した。
成功扱いにはしていない。

## 設計・実装（`kit/patched/fullpath.py`）

- `compile_entry(src, *, profile='standalone', contours=None,
  input_path=None, output_path=None, config=None)` を単一入口と
  して追加。`standalone`（既定）は従来 `compile_source` そのもの
  （`Result` を返す）。`modify` は下記経由で Modify 表合成へ
  到達し `generate.Generated` を返して出力フォントを書く。
- `compile_modify_source(src, input_path, output_path, config)`
  が `modify/source.modify_source` へ無変更で委譲する（検証・
  生成・オフセット計画・原子書出しは既存経路のまま）。
  `config` は `None`（既定 `ModifyConfig`）／dict（キーワード
  引数）／`ModifyConfig` 実体の3形式を受け、呼出側が `modify/`
  を import しなくても使える。
- 遅延ロード（`_load_modify_source`）: トップレベル import は
  循環（`modify/source` が `fullpath.Compiler` を使う）かつ
  Standalone コンパイルへ fontTools/Modify の読込コストを
  持ち込むため、Modify 要求時にのみ `../../modify/source.py`
  を私的名 `_ts_modify_source` で読み込む。`modify/` 欠落時は
  黙って Standalone へ落とさず `ImportError` で止まる。
- 引数規律: 未知 profile、modify の入出力欠落・contours 指定
  （Modify の輪郭は入力フォント由来）、standalone への
  input/output/config 指定はすべて `ValueError`。黙って無視
  しない。
- 診断は既存経路どおり `ModifyError`（THコード付き）で伝播する。

## 生成結果一致テスト

新規 `modify/test_round8_fullpath_modify_entry.py` 27/27 PASS
（UNINTEGRATED 3件の FAIL 行印字は分母外で継続）。

- standalone: entry 既定と `compile_source` で ok・診断・
  bytecode・font_bytes・tables が一致。TH002 診断も同一。
- modify（DejaVuSans 入力、既存 `modify_source` と比較）:
  tokens/fpgm/when（config=None）、metrics/kerning、
  stab（dict config の relocate）、glyph_instr replace
  （config 実体）の4系統で、出力フォントのバイト列完全一致
  （例 tokens-when 753,220B sha256 先頭 `b679683c99d69639`）、
  payload（fpgm/prep/cvt/glyph_instr/gasp/metrics/kerning 等）・
  plan（base_fdef/base_cvt/base_storage/stab_slot/modes）・
  warnings/helpers/peak/glyph_gids の一致を確認。
  なお全面 `mode="replace"` はヒント付き DejaVu では設計どおり
  TH073 のため、replace 系は glyph_instr 単位で検証した。
- `compile_modify_source` と entry の出力一致、TH019 再帰診断の
  伝播と出力ファイル無生成、新規プロセスで fullpath のみ
  import した状態から standalone では modify を読み込まず
  modify 指定で遅延到達すること、引数規律5件。

## 関連回帰（逐次実行）

- kit: `test_fullpath.py` 39/39、`test_unintegrated.py`
  終了コード0（PASS 33行、UNINTEGRATED FAIL行3件表示継続）、
  `test_i06_i07_single_entry.py` 7/7。
- modify: `test_integration3.py` 31/31、
  `test_k06_when_modify.py` 33/33。
- 上記以外は本作業では未実行（変更は fullpath への入口追加と
  UNINTEGRATED 文面のみで、既存生成経路は無変更）。

## 到達範囲と残り（正直な区切り）

到達したもの: ソース文字列から単一入口 `compile_entry` で
両プロファイルへ分岐でき、Modify 側は既存合成とバイト同一の
結果が得られる。「fullpath から Modify 表合成へ到達できない」
という配置の穴は閉じた。

残るもの（UNINTEGRATED 第3件として FAIL 継続）:

- 合成本体の実装統合は未実施。Standalone 合成は fullpath
  （`_synthesize_tables`/`fullfont`）、Modify 合成は `modify/`
  （source/generate/modify_proto）のまま二重配置である。
  コード移動・共通化はしていない。
- 直接 `generate.Program` API は単一入口を迂回する
  （型関連 UNINTEGRATED 第1件とも重なる既知範囲）。
- 戻り型がプロファイルで異なる（`Result` vs `Generated`）。
  統一ラッパは作っていない。
- `modify/` ツリーが無い配置では modify プロファイルは
  `ImportError` で使えない（単体 fullpath 配布では到達不可）。
- fontTools TTFont 読み戻しの 32,768〜65,535B 制限など従来の
  Modify 側制限は不変。
- 一致検証は DejaVuSans・上記4系統の範囲であり、全入力・
  全モードの一致証明ではない（委譲である以上、既存経路との
  差は入口の引数変換部分に限られるが、その主張はテスト範囲
  内に置く）。
