# TrueSharp 7.1.0-rc1 コンパイラ第二弾 B: Modify replace モード TH073 範囲

日付: 2026-12-19 (JST)
rc64 限定凍結版は不触。GA・凍結・完了宣言ではない。
push / ZIP はしていない。

## 判定

仕様5.7.6.1 は元々「静的走査で参照の無さを証明できない場合は
TH073」と定めており、証明できた場合の受理は仕様の範囲内である。
従来実装（`modify/modify_proto.py: make_plan`）は証明を実装せず、
保持命令があれば一律 TH073 だった。今回はその証明を実装し、
証明できた範囲だけ緩和した。あわせて従来判定の穴2件
（keep-append 対象グリフの旧命令、保持 fpgm 本体内の CVT 参照が
判定対象外）を塞いだ。

## 実装（modify/modify_proto.py）

`_check_orphan_references` が保持コード＝出力に残る既存命令列の
全部を列挙し（keep/keep-append の fpgm・prep、keep-append 対象
グリフの旧命令前置、replace の非対象グリフ、keep/keep-append の
全グリフ、輪郭数0埋め込み命令）、PUSH オペランドを実デコードして
読み飛ばしながら走査する。受理条件は次の全てを満たすこと:

- fpgm 置換時: 保持コードに CALL/LOOPCALL が無く、保持 fpgm 自身の
  外に FDEF が無い（新 FDEF 番号 0 起点との衝突・上書き防止）。
- cvt 置換時: 保持コードに CVT 参照命令
  （RCVT/WCVTP/WCVTF/MIAP/MIRP/DELTAC1-3）が無い。保持 fpgm 本体内
  も含む。
- Storage 割当が 0 へ戻る場合（fpgm/prep/glyph_instr 全て replace
  かつ既存 maxStorage>0 か新規割当・stab あり）: 保持コードに
  WS/RS が無い。旧スロットは新規割当と重なり maxStorage も
  縮み得るため。
- 証明不能として常に TH073: IDEF（opcode 再定義）、DEBUG、
  GETVARIATION、予約 opcode、切断した PUSH オペランド、対応しない
  FDEF/ENDF、WE_HAVE_INSTRUCTIONS フラグのみで命令列が読めない
  複合グリフ。

PUSH オペランド値が CALL 等の opcode 値と一致しても参照とは
みなさない。到達可能性は解析しないため、到達不能コード内の参照
でも TH073 になる（保守的）。診断メッセージには最初の違反箇所
（グリフ名/gid・命令名・理由）を含める。

仕様ドラフト5.7.6.1 と `modify/modify-profile.md` §6.1 に
「静的証明の範囲」を明記し、README の限界記述を更新した。

## 実フォント実測（modify/test_compiler2_replace.py、42件）

参照分類はテスト側の独立走査による（対象＝CALL/CVT/Storage/IDEF/
FDEF を含む命令ありグリフ、保持＝命令はあるが参照なし）。

| フォント | 参照あり | 参照なし保持 | H のみ部分 replace | 参照全対象 replace |
|---|---|---|---|---|
| DejaVuSans | 1015 | 115 | TH073（.notdef の MIRP） | 成功 |
| NotoSans-Regular | 2589 | 0 | TH073（.notdef の CALL） | 成功 |
| LiberationSans-Regular | 2026 | 307 | TH073（.notdef の MIAP） | 成功 |

- 成功ケースは fpgm/prep/glyph_instr=replace、cvt=keep-append、
  参照グリフは空列で明示除去、参照なしグリフは保持。
  全てチェックサム正常（0xB1B0AFBA）、保持命令バイト列同一、
  UPEM・グリフ順・cmap 保持、OTS（ots-sanitize）受理、
  FreeType（ftrun、interp 35、ppem 12/32）保持標本＋H で err=0。
- つまり素の実フォントで一部グリフだけを対象にする replace は
  依然 TH073 である（参照が実際に残るため）。緩和が効くのは
  保持側が参照なしの場合に限る。
- CLI 経路: 参照ありグリフの命令だけ除去した派生 DejaVu
  （保持は参照なし115グリフ）へ `examples/hint-H.ts --mode replace`
  が成功し、保持115グリフの描画点列は ppem 12/32 で派生入力と
  全一致、OTS 受理、チェックサム正常。
- 合成ケース: 参照クラス別 TH073（CALL/LOOPCALL/RCVT/WCVTP/
  WCVTF/MIAP/MIRP/DELTAC1/WS/RS）、証明不能（IDEF/予約/DEBUG/
  GETVARIATION/切断 PUSH/保持内 FDEF/ENDF 不対応）、保持 prep の
  CALL、keep-append 対象の旧 CALL、保持 fpgm 内 RCVT、輪郭数0
  埋め込み CALL を固定。受理側は参照なし保持（PUSH オペランドの
  opcode 値含む）、WS 保持＋Storage 非リセット、MIRP 保持＋
  cvt keep-append、保持 fpgm 参照なし＋cvt replace。

## 既存テストの更新

- `modify/test_round6_k06.py`: SVTCA のみの輪郭数0埋め込みは
  参照なしを証明できるため、fpgm/cvt 置換でも保持して受理する
  期待へ更新（保持・チェックサムも確認）。旧期待は保守判定の
  固定であり、仕様5.7.6.1 の証明範囲に反するものではない。

## 回帰

全て exit 0（分母は各スイートのみ。受け入れ31件へ合算しない）:

- 新規 `modify/test_compiler2_replace.py` 42/42 PASS
- `test_cli.py` 56/56、`modify/test_modify.py` 74/74
- `modify/test_integration.py` 23/23、`test_integration2.py` 39/39、
  `test_integration3.py` 31/31、`test_integration4.py` 38/38、
  `test_integration5.py` 75/75
- `modify/test_round5_zero_contour.py` PASS 26/FAIL 0、
  `test_round6_k06.py` PASS 40/FAIL 0（更新後の期待含む）
- `modify/test_round8_fullpath_modify_entry.py` 27/27
  （UNINTEGRATED 3件の FAIL 行表示は継続し、成功扱いにしていない）
- `modify/test_d03_shadow_modify.py` 78/78、
  `modify/test_storage_plan.py` 39/39

## 残FAIL・限界（解消していない）

- prep 置換に伴う Graphics State・初期化副作用への依存
  （旧 prep が設定した丸め/DELTA ベース・シフト/CVT カットイン等、
  旧 prep が Storage/CVT へ書いた初期値）は孤立参照ではなく
  replace 指定自体の意味論であり、証明の範囲外。保持グリフが
  それらに依存していても受理され、描画が変わり得る。派生
  DejaVu の実測では保持115グリフの点列は一致したが、一般の
  保証ではない。
- 到達可能性を解析しないため、到達不能な参照でも TH073 になる。
  参照の自動書き換え（旧 FDEF/CVT 番号の付け替え）も未実装で、
  仕様5.7.11 の次版送りのまま。
- 保持 prep/glyph 内の FDEF は、fpgm が保持される場合
  （keep-append）は従来どおり受理する。新規 FDEF 番号は既存
  fpgm の最大 ID の後ろから振るため、prep/glyph 側 FDEF 番号が
  その範囲と衝突する入力では従来から上書きが起こり得る
  （本変更で悪化はしていないが、未解消）。
- UNINTEGRATED 3件ほか既存の残FAILは不変。
