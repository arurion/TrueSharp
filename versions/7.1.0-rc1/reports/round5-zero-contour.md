# TrueSharp 7.1.0-rc1 round5 輪郭数0グリフ直接命令の黙殺修正

日付: 2026-12-18 (JST)
対象: `reports/round4.md` 末尾の残件「輪郭数0グリフ（space 等）への
直接 Payload 命令は長さによらず黙って落ちる。maxSizeOfInstructions
算定も保存されない命令列を含み得る」。
rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
不変を照合した。rc64凍結版は変更していない。GA・完了・凍結宣言は
していない。外部出力なし。

## 修正前の再現

DejaVuSans（space = gid 3、輪郭数0）へ直接 Payload で命令を与えると、
Replace 1B・5000B・65535B、Keep+Append 1B・空列のいずれも成功し、
出力グリフに命令は保存されなかった。Replace 5000B では
`maxSizeOfInstructions` が 5000、Keep+Append 5000B では 5042
（GS初期化列42B込み）となり、保存されない命令列で膨らんでいた。
65536B のみ TH111 で止まっていた。

## 診断コードの判断: TH069

`TH069: EmptyGlyphSideEffectDisallowed` を採用し、`TH073` には
しなかった。根拠:

- 仕様5.3節「空白グリフの副作用禁止」は、輪郭数0単純グリフ内の
  `compute`／`asm`／`when`／`stab` 等を、副作用が黙って消える
  ことを避けるため TH069 と定める。直接 Payload の命令列は
  その生成結果そのものであり、消える理由（glyf に置き場が無い）
  も同じである。
- 生成経路 `modify/generate.py` の `extract_outline` も輪郭数0で
  TH069 を送出する。経路でコードが変わる理由がない。
- `TH073: ModifyProfileConflict` はモード競合・孤立参照・
  Storage[0]/stab 共存・オプション競合用（仕様5.7.1.3節、
  modify-profile.md §1.3）であり、本件は競合ではない。
- フェーズ順（仕様7.1節）では TH069 は型検査・静的意味解析
  フェーズ、TH111 は資源算定、TH073／TH113 はプロファイル検証
  フェーズである。よって長さによらず TH069 を先に判定する
  （65536B でも TH111 ではなく TH069）。

判定条件は「適用されれば消える実効追加長が正」とした:

- Replace: 指定命令列自体。空列は命令長0そのもので副作用が
  ないため受理する（仕様5.5.1節の `BytecodeLen_g = 0` と一致）。
- Keep+Append: GS初期化列42Bが常に追加されるため、指定命令列が
  空でも実効追加長42Bで TH069 とし、対象指定自体を取り除くよう
  誘導する。
- Keep: 命令列は適用されず消えもしないため本件の対象とせず、
  従来どおり対象指定競合として TH073 とする。
- 複合グリフは対象外（仕様5.3節の複合例外と一致。
  `WE_HAVE_INSTRUCTIONS` で保存できる。構成要素が空白グリフ
  のみの複合でも受理・保存されることをテストで固定した）。

## 変更ファイル

- `modify/modify_proto.py`
  - `TH069` 定数を追加。
  - `_check_zero_contour_glyph_instr(font, mode, payload)` を新設。
    `make_plan` の冒頭（資源算定・プロファイル検証より前）と、
    `apply_modify` の冒頭（変更開始前。`make_plan` を経ない直接
    呼び出しへの防御であり、部分変更を残さない）で判定する。
    範囲外 gid は既存の TH071、不正モードは既存の TH073 に委ねる。
  - `apply_modify` 冒頭で keep の対象指定競合 TH073 も変更前に
    判定するよう前倒しした（コード・文面は従来どおり。直接
    呼び出し時の部分変更防止）。
  - `maxSizeOfInstructions` 算定から輪郭数0グリフの program を
    除外した（保存されないため。直接 Payload は TH069 で止まるが、
    入力由来・手作業で付いた program への防御）。
  - `Payload.glyph_instr` のコメントに規則を明記。
- `modify/modify-profile.md`（触ってよい範囲）
  - §1.3 診断表に TH069 行を追加し、「本プロファイルでは
    TH069、TH070、TH071、TH072、TH073、TH113 を使う」へ更新。
  - §6.5「輪郭数0グリフへの命令列」を新設（上記判定条件・
    フェーズ順・複合例外）。
  - §8 の `maxSizeOfInstructions` に輪郭数0グリフ不算入を明記。
- `modify/test_round5_zero_contour.py`（新規、25件）
- 仕様本文 `spec/truesharp-spec-7.1.0-rc1-draft.md` は編集して
  いない（他担当との競合回避。下記「仕様への提案」参照）。
  作業開始時点の仕様SHA-256は round4 時点と同一
  `b28df17702fc6c15b8909577e7a648a73d7515dab5d02c9de7dd62c083292687`
  で、作業中に他担当の編集で変わっているため現在の値はここに
  固定しない。

## テスト結果（分母明記）

新規 `modify/test_round5_zero_contour.py` **25/25 PASS**:

- TH069: Replace space 1B／65535B／65536B（TH111 でなく TH069）、
  nonbreakingspace 1B、Keep+Append space 1B／空列、有輪郭と混在。
  いずれも出力ファイルなし。
- 受理境界: Replace space 空列（出力でも輪郭数0・命令なし、
  maxSize は prep 長1384と一致）、space 空列 + A 5000B
  （maxSize=5000、A の命令列保存を確認）。
- 従来挙動の維持: Keep space 1B／空列は TH073、範囲外 gid は
  TH071、入力ファイル不変。
- 経路防御: `make_plan` 単体で TH069、`apply_modify` 直接
  （make_plan 迂回）で TH069 かつ fpgm 部分変更なし。
- maxSize 防御: 輪郭数0グリフに手作業で付けた program 9000B は
  数えず、maxSize=1384（prep 長）。
- 複合例外: A を space のみの複合へ差し替えた入力（展開座標0）へ
  Replace 5000B が受理され、保存・maxSize=5000 を確認。

関連回帰は modify 配下全18本を逐次実行し、すべて終了コード0:

- test_modify 74/74、test_gs_errata fails=0、test_stackpeak 55/55、
  test_storage_plan 39/39、test_integration 23/23・39/39・31/31・
  38/38・75/75、test_d03_shadow_modify 78/78、
  test_k05_modify_api 110/110、test_k05_modify_types 49/49、
  test_k05_round4_source_types 27/27、test_k06_modify 56/56、
  test_k06_when_modify 32/32、test_k06_round3 41/41、
  test_round4_glyph_instr_splice 31/31、
  test_round5_zero_contour 25/25。

kit／ga-lean 側は本担当では未実行（modify 配下の変更のみのため。
統合時の回帰に委ねる）。

## 仕様への提案（未編集・統合時に反映）

仕様本文は編集していないため、現時点では実装と modify-profile.md
が仕様ドラフトより先行している。統合時に次を反映すること:

1. 5.3節「空白グリフの副作用禁止」段落へ、Modify Profile の
   直接 Payload 経路でも輪郭数0単純グリフへの実効追加長が正の
   命令列指定は TH069 とすること（Replace 空列は受理、
   Keep+Append は GS初期化列分を含むため空列でも TH069、
   Keep は TH073）を追記する。
2. 5.7.1.3節の診断表へ TH069 行を追加し、直後の「本プロファイル
   では TH070、TH071、TH072、TH073、TH113 を使う」を TH069 込み
   へ更新する。
3. 7.1.1節の TH069 登録行の条件へ、直接 Payload 経路の上記条件を
   追記する。
4. 5.7.8節の `maxSizeOfInstructions` へ、輪郭数0グリフの命令列は
   保存されないため算入しないことを明記する。

## 残FAIL・未対応

- 仕様ドラフトへの上記4点の反映は未実施（提案に留めた）。
  反映までは仕様本文と実装の記述が食い違う状態が残る。
- `maxSizeOfInstructions` の prep 算入は仕様内で矛盾している:
  5.2節は「prep および fpgm のバイトコード長は規格に基づき
  maxSizeOfInstructions の算定対象外」とする一方、5.7.8節と
  modify-profile.md §8 は「prep と全グリフ命令列の最大長」と
  する。現実装は後者に従い、DejaVuSans では入力 maxSize=534
  （グリフ最大）・prep=1384 のため、無変更に近い Modify でも
  出力 maxSize は1384になる。本担当では保存されない命令列の
  除外のみを行い、prep 算入の是非は仕様判断として残す
  （FAIL として明記。期待値は書き換えていない）。
- 入力フォント側で輪郭数0グリフの glyf データに命令バイト列が
  埋まっている場合、fontTools の展開時点で捨てられ保持されない
  （孤立参照判定でも見えない）。入力保持の問題として未対応。
- コンポーネント0個の複合グリフ（破損入力寄り）への命令列の
  保存可否は未検証。本件の範囲（輪郭数0単純グリフ）外として残す。
- Keep+Append で全グリフに空列エントリを渡す呼び出し側は、
  空白グリフ分で TH069 になる（従来は GS初期化列ごと黙って
  消えていた）。対象指定を取り除く必要がある旨を診断文面に
  含めたが、呼び出し側の移行確認は未実施。
