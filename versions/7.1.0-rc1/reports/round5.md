# TrueSharp 7.1.0-rc1 round5 統合報告

日付: 2026-12-19 (JST)
対象: round4.md 残FAILのうち、輪郭0グリフ直接命令黙殺、
仕様への型注釈形式反映、実在グリフ性能測定、Lean本体統合可否
再判定。あわせて STATUS 追随と ZIP 再梱包。
rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
不変を作業前後で照合した。rc64凍結版は変更していない。
GA・完了・凍結宣言はしていない。外部出力なし。期待値の
書き換えは、生成表件数スナップショットの理由コメント付き追随を
除き行っていない。FAIL・未完は明記する。
詳細: `round5-zero-contour.md` / `round5-spec-types.md` /
`round5-real-glyph-perf.md` / `round5-lean-spec.md`。

## 輪郭0グリフ直接命令の黙殺修正（TH069）

- 判断: 仕様5.3節「空白グリフの副作用禁止」と同一条件
  （保存されず副作用が消える）であり、生成経路も TH069 のため、
  TH073 には潰さず TH069 を採用。フェーズ順により資源算定
  TH111 より先に判定する。
- 実装: `modify/modify_proto.py` に
  `_check_zero_contour_glyph_instr` を新設し、`make_plan` 冒頭と
  `apply_modify` 冒頭で判定。実効追加長が正なら診断
  （Replace 空列は受理、Keep+Append は GS初期化列42B込みで
  空列でも TH069、Keep は TH073、複合グリフは対象外）。
  `maxSizeOfInstructions` 算定から保存されない輪郭0グリフ
  program を除外した。
- 仕様反映: 5.3節・5.7.1.3節・7.1.1節TH069行・5.7.8節・
  変更履歴7.4項目5へ反映済み（`round5-lean-spec.md`）。
- 新規 `modify/test_round5_zero_contour.py` 25/25 PASS。
  modify 配下全18本逐次実行で全て終了コード0。
- 残FAIL: maxSize の prep 算入は仕様5.2節と5.7.8節で矛盾し
  未決定（仕様内に FAIL 明記）。入力側の輪郭0グリフ埋め込み
  命令の保持未対応、コンポーネント0個複合は未検証。

## 仕様への型注釈形式反映（K05）

- 仕様5.7.6.4節に4段落追記（新節なし）: 任意注釈形式表
  （decl/lit/tape/top_tapes末尾要素、関数 param_types/
  return_type、assign に注釈位置なし、void は return_type のみ、
  None=型不明を int と決め付けない MUST NOT）、型確定アンカー
  推論と診断コード、束縛規則（大域共有、prep再宣言の型置き換え
  とその代償、分岐内確定型の非伝播、未注釈シグネチャ/hcall/raw
  対象外）、ソース経路の型注釈付きAST（ゼロ多相の素の0は無注釈、
  注釈除去で生成バイト列不変 MUST NOT）、限界FAIL。
  変更履歴7.4項目4も追記。`modify/modify-profile.md` §6.4 に
  要約版を追記。
- 生成表追随: 相互参照454→460、MUST出現405→410、意味論条項
  484→489。義務矛盾候補は従来10コードのままで新規なし。
- テスト逐次全て緑: 生成器 `--check`、ga-lean round3_lean 16/16、
  round4_semantic 16/16、kit k08_ga_lean 39/39、modify
  k05_modify_types 49/49、k05_round4_source_types 27/27、
  k05_modify_api 110/110。
- 残FAIL: 注釈もアンカーも無い直接API単位不一致の素通り
  （仕様・profile に FAIL 明記済み）、推論不能decl・分岐内確定型・
  未注釈シグネチャ・hcall・raw asm の不完全さ、prep再宣言競合の
  宣言時点非診断。K05完了とは主張しない。

## 実在グリフ性能測定（K04）

- 条件: 既存フォントのみ6書体（DejaVu Sans、Sazanami Gothic、
  Noto Serif Tangut、Noto Nastaliq Urdu、Noto Sans Egyptian
  Hieroglyphs、Noto Sans Symbols2）。単一API両軸、冷キャッシュ、
  CPU時間主指標、頂点数ビン層化サンプル、測定側打切り20秒
  （censored記録）。複合グリフは展開輪郭でのAPI水準測定。
  再現スクリプト `kit/patched/bench_real_glyphs.py`、生データ
  `reports/round5-real-glyph-perf.json`。
- 結果: 支配要因は病理多角形ではなく認定曲線経路。off-curveが
  1点でもあれば全判定が認定経路を通り、曲線グリフ中央値は
  多角形グリフの約150〜370倍。通常グリフでも両軸0.1〜1秒級。
  サンプル中央値0.18〜0.62秒、全グリフ加重推定（下限）は
  書体あたり180〜8,294秒。最悪完了は274頂点で6.46秒、
  20秒打切りは計41件。エラー0件。
- 結果不変の剪定3点（`extraction.py` のみ）を実施し、加重推定
  1.52〜2.08倍改善。等価性テスト新規
  `kit/patched/test_k04_round5.py` 12/12 PASS、関連回帰緑
  （extractor_unify 186 mismatch=0 等）。
- 残FAIL: 実在グリフ性能は依然重く性能保証なし（真の最悪値は
  打切り観測のみ）、全グリフ実測未実施（層化推定の下限のみ）、
  Noto CJK（CFF）未測定・漢字はSazanami 1書体のみ、複合は
  展開測定、高速化は定数因子のみで構造不変。K04完了ではない。

## Lean本体統合（K08）

- TH069仕様反映後に生成表を再生成: NormativeLaw71 は節115・
  相互参照463・MUST出現413・優先順位56、NormativeSemantic71 は
  条項492。義務矛盾候補は従来10コードのままで新規なし
  （矛盾不在は未証明のまま）。
- 再判定: 統合可能と判定し実施した。前提4点を充足
  （本体ヘッダ開示＋宣言数更新、旧 `NormativeLaw` は歴史表として
  残置、生成表2件を本体末尾GENERATEDマーカー区間へ逐語埋め込み
  ＋手編集禁止・生成器再実行運用を明記し
  `ga-lean/sync_generated_into_main.py` を新設、意味論層は
  候補生成＋裁定で矛盾不在証明でない旨の開示）。
- 統合後本体12,014行・827,304B。Lean 4.22.0 警告なし終了0
  （2分7.8秒）、Lean 4.15.0 警告なし終了0（5分42.9秒）。
- テスト逐次全て緑: 生成器・sync `--check`、round2_lean 17/17、
  round3_lean 16/16、round4_semantic 16/16、新規
  round5_lean_spec 20/20、kit k08_ga_lean 39/39。
- 残FAIL: 義務矛盾不在は未証明（subject分類・閾値・用語DAG・
  代表点は未完、統合で解消しない）。旧 NormativeLaw は歴史表
  として残る。未再現2行・ネイティブIA32実機未確認・GPOS件数差
  は従来どおり。K08完了・GA・凍結とは主張しない。

## STATUS 追随と ZIP 再梱包

- `STATUS.md` を round5 実態へ追随させた（型注釈仕様反映済み、
  実在グリフ性能測定値、輪郭0 TH069、Lean本体統合済み、
  prep算入矛盾の未決定明記）。
- ZIP を round5 時点で再梱包した。作成記録（サイズ・ハッシュ・
  マニフェスト照合）は `reports/package-7.1.md`（ZIP外）を正とする。
  同梱・除外方針は前回と同じ（ELFバイナリ・`__pycache__`・
  生成途中 `*.ttf` を除外。実機系・qemu系テストはZIP単体では
  実行できない）。

## 残FAILまとめ

- UNINTEGRATED 3件は FAIL 表示のまま（型検査網羅性・直接API
  注釈なし素通り、stab select=All 上限超過時の完走不可、
  Modify表合成の fullpath 外配置）。
- K04: 実在曲線グリフ抽出は依然重く性能保証なし。200頂点級
  超線形、Noto CJK未測定、帯端近接・2^52超座標の厳密主張外。
- K05: 注釈もアンカーも無い直接API単位不一致、未注釈
  シグネチャ・hcall・raw asm の不完全さ。
- K06: TH238 は警告であり完走保証でない。fontTools 読み戻し
  制限、maxSize prep算入の仕様矛盾（未決定）、入力側輪郭0
  命令保持未対応。
- K08: 義務矛盾の不在未証明、旧 NormativeLaw 歴史表残置、
  GPOS件数差（部分対応）、未再現2行、ネイティブIA32実機未確認。
- GA・完了・凍結の宣言はしない。
