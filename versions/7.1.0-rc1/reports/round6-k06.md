# TrueSharp 7.1.0-rc1 round6 K06/Modify 報告

日付: 2026-12-19 (JST)
対象: (1) `maxSizeOfInstructions` の prep 算入に関する仕様5.2節／
5.7.8節の矛盾の裁定と仕様・実装・テスト整合、(2) 入力側の輪郭数0
グリフ埋め込み命令の保持。
rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
不変を照合した。rc64凍結版は変更していない。GA・完了・凍結宣言は
していない。外部出力なし。

## (1) maxSizeOfInstructions 裁定: グリフ命令列のみ (5.2節が規範)

裁定: `maxSizeOfInstructions` は全グリフ命令列の最大長とし、
`prep`・`fpgm` は算入しない。5.7.8節と modify-profile §8 の
「prep と全グリフ命令列の最大長」は誤りとして是正した。

根拠:

- OpenType maxp の定義は "Maximum byte count for glyph
  instructions" であり、隣の `maxStackElements` が fpgm・prep・
  グリフ命令を通算すると明記するのと対照的に、グリフ命令に
  限定されている。
- 既存 Standalone 実装 `kit/patched/fullfont.py` は既にグリフ
  命令のみで算定しており、仕様5.2節の式とも一致していた。
  矛盾していたのは Modify 実装と 5.7.8節だけである。
- 実フォント実測: ローカル書体30件で入力 `maxSizeOfInstructions`
  は全件グリフ命令最大長と一致した。DejaVuSans はグリフ最大534・
  prep 1384・fpgm 171 で入力値は534、LiberationSans-Regular は
  グリフ最大516・prep 835・fpgm 1972 で入力値は516である。
  旧 Modify 実装は無変更に近い変換でも DejaVuSans の値を
  534 から1384へ膨らませていた。
- FreeType 実挙動: `maxSizeOfInstructions` を信頼せず、グリフ
  命令は実命令長で確保し、fpgm/prep は別サイズで扱う
  (「Don't trust maxp's maxSizeOfInstructions」)。OTS もグリフ
  命令長が申告値を超える場合にのみ問題にする。したがって prep
  算入は過大申告になるだけで、安全側の利点はない。歴史的には
  VTT 等が fpgm/prep を含めて算定していた時期があり値の二義性が
  指摘されてきたが、現行定義・実フォント・既存算定の三者が
  グリフのみで一致するため、こちらを規範とする。

変更:

- `modify/modify_proto.py`: `apply_modify` の maxSize 算定から
  prep を除去した。輪郭数0グリフは、保持されて実際に保存される
  入力埋め込み命令だけを数え、保存されない手作業 program は
  数えない (round5 の防御を維持)。
- 仕様5.7.8節と modify-profile §8 を上記へ統一し、変更履歴
  7.1.0-rc1 項目5の「未決定 FAIL」記述を裁定済みへ更新した。
  仕様編集は最小限とし、MUST/MUST NOT 出現数は変えていない。
- `modify/test_round5_zero_contour.py` の maxSize 期待値2件を
  prep 長から既存グリフ最大長へ、理由コメント付きで追随させた
  (裁定に伴う期待値変更であり、黙った書き換えではない)。

## (2) 入力側輪郭数0グリフ埋め込み命令の保持

発見: 「glyf 形式には置き場がない」という round5 時点の前提は
生形式については誤りである。単純グリフ形式は輪郭数0でも
10バイトヘッダ＋`instructionLength` (uint16)＋命令列を持てる。
fontTools が展開時に捨て、compile で空バイト列にするため、
Modify 経路では黙って消えていた。

実機確認 (DejaVuSans space へ命令を埋め込んだ探査フォント):

- fontTools 読み戻しでは命令は見えない (展開で破棄)。
- FreeType 両ビルド (ftrun/ftrun2121、pedantic) は err=0 だが
  命令を実行しない。POP 単独・未定義 CALL でも err=0、phantom
  点への SHPIX でも advance 不変。有輪郭グリフへ同じ命令を
  入れると err=129/134 になるため、輪郭数0では実行自体が
  スキップされている。保持はバイト列・意味論的保持であり、
  実行保証ではない。
- ローカル OTS は受理するが、サニタイズ出力では埋め込み命令を
  除去する。仕様5.3節の「OTS / FontVal の拒否回避」注記と
  合わせ、True# 生成分を輪郭数0へ出さない規則 (TH069) は
  従来どおり維持する。保持対象は入力側の既存命令のみである。
- ローカル実フォント全件走査では、輪郭数0で非空 glyf データを
  持つグリフは存在しなかった。実在性は低く、破損・特殊入力
  寄りの保持である。

実装 (`modify/modify_proto.py`):

- `open_input` が生 sfnt の glyf/loca を走査し、輪郭数0埋め込み
  命令を font へ捕捉する (`_scan_zero_contour_embedded`)。
  解釈できない埋め込み (`instructionLength` が範囲超過、命令列
  後の非ゼロ余分バイト、ヘッダ欠落等) は黙って捨てず `TH070`
  で止める。命令長0のヘッダのみは命令なしとして空グリフへ
  正規化する。
- `apply_modify` は、対象指定がない限り捕捉した正規化生データ
  (ヘッダ＋長さ＋命令列) を splice で出力へそのまま保存し、
  `program` 属性も付けて既存命令として可視化する。再入力しても
  保持が続く (往復確認済み)。32,768B 超 (40,000B で確認) も
  保持する。
- 孤立参照判定 `has_existing_instructions` と `make_plan` の
  既存長算定に埋め込み命令を含めた。fpgm/cvt 置換時に非対象の
  埋め込み命令が残れば `TH073` で止まる。
- True# 生成分の追加は従来どおり `TH069` (Keep+Append 空列・
  Replace 非空とも)。Replace 空列の明示対象指定のみ、明示削除
  として埋め込み命令を除去する。
- 仕様5.7.5.2節1項・5.3節・変更履歴、modify-profile §5.2・
  §6.5 へ、保持対象であることと生成禁止とは別であることを
  最小限反映した。

## テスト結果 (分母明記)

新規 `modify/test_round6_k06.py` **38/38 PASS**:

- maxSize: 無変更 Modify で534 (prep1384 不算入)、prep 5000B
  追加後も534、fpgm 5000B 追加後も534、A 6000B Replace で6000。
- 保持: 6000B 埋め込み＋ヘッダ保持、maxSize=6000、全体
  チェックサム正、FreeType 両ビルド pedantic err=0、往復保持、
  他グリフ追加と併存、40,000B 保持と maxSize=40000。
- 診断: 埋め込みありでも追加は TH069、Replace 空列は明示削除、
  fpgm 置換時の非対象埋め込みで TH073、命令長範囲超過と
  非ゼロ余分バイトは TH070、命令長0は正規化。

関連回帰 (逐次実行):

- `test_modify.py` 74/74、`test_round4_glyph_instr_splice.py`
  31/31、`test_round5_zero_contour.py` 25/25、
  `test_round6_k06.py` 38/38、`test_integration.py` 23/23、
  `test_d03_shadow_modify.py` 78/78、`test_gs_errata.py`
  fails=0、`test_k06_modify.py` 56/56、
  `test_k06_when_modify.py` 32/32、`test_k06_round3.py` 41/41、
  `test_stackpeak.py` 55/55、`test_storage_plan.py` 39/39 は緑。
- modify 配下全件の逐次実行は途中で打ち切られた
  (SIGTERM)。その時点で `test_integration2.py` と
  `test_integration3.py` が並行作業中の K05 round6 型検査変更
  (`prep_call` 戻り値型の TH104) で失敗していた。これは本担当の
  変更範囲外であり、統合時に再実行して切り分けること。
  本担当範囲の主要回帰は上記のとおり個別に緑を確認した。

## 残FAIL・未対応

- 保持した埋め込み命令は FreeType では実行されず、OTS
  サニタイズでは除去される。保持はバイト列保持であり、
  ラスタライザ実行・外部ツール往復の保証ではない。
- `open_input` を経ず直接 TTFont を渡され、fontTools 展開で
  既に捨てられた埋め込み命令は検出できない (未展開の
  `glyph.data` が残る場合のみ捕捉する)。直接 API 経路の
  この穴は FAIL として残る。
- 命令長0ヘッダのみの輪郭数0グリフは空グリフへ正規化され、
  ヘッダの bbox は保持されない (命令がないため意味論的には
  空グリフと等価と判断した)。
- 仕様編集に伴い生成表を一度再生成し本体へ同期したが、並行する
  K05 round6 の仕様編集で仕様ハッシュが動いており、宣言数
  スナップショットもずれている。統合時に生成器再実行・同期・
  ヘッダ更新と Lean コンパイル確認が必要である
  (`ga-lean/test_k08_round5_lean_spec.py` の旧矛盾期待は本担当で
  裁定後文面へ更新済みだが、生成表鮮度と宣言数の2件は統合待ち)。
- STATUS.md は並行作業との競合回避のため本担当では更新して
  いない。K06 残FAIL の「入力側保持未対応・prep 算入未決定」は
  本報告をもって解消扱いとし、統合時に STATUS へ反映すること。
- select=All 総命令数上限、fontTools 読み戻し制限など従来の
  K06 残FAIL は不変。K06 完了・GA・凍結とは主張しない。
