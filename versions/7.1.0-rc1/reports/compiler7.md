# コンパイラ第五弾 統合報告（2026-12-19）

GA・凍結・完了宣言ではない。UNINTEGRATED 3件ほか既知残FAILは未解消。

## 3系統

1. **K08新規表層ペア裁定**（`reports/compiler7-k08.md`）
   - `ga-lean/test_k08_round12_k08.py` 13/18（FAIL 5件）→ **18/18 PASS**。
   - 新規125件を全件人手裁定（相補6・行為相違119、確定矛盾0件）。
     条項519→524、曖昧形62→64。生成表再生成・本体再sync、
     Lean 4.22.0で意味論表単体・本体全体とも警告なし。
   - オーバーフロー残件 本体1,685・曖昧形885ペアは未裁定。
     **義務矛盾の不在は未証明**。
2. **参照自動列挙／自動除去**（`reports/compiler7-refs.md`）
   - 孤立参照を全件列挙（`list_orphan_references()`）、TH073具体策に
     件数と `[[modify.glyphs]]` スニペット、JSON診断に参照一覧。
   - `--list-references`（列挙のみ、参照残存でexit 1）。
   - 自動除去は明示オプトインのみ
     （`auto_remove_referencing_glyphs`、既定False）。原因が全て
     glyph命令replaceの参照グリフだけを空操作対象化し、除去gidを報告。
     DejaVuSans Hのみreplaceで参照1,014件列挙、自動除去成功、
     参照なし115グリフはバイト同一保持。
   - 参照命令自体の自動書き換えは健全性証明不能のため未実装。
3. **CJK・可変フォント**（`reports/compiler7-fonts.md`）
   - 実在確認: Sazanami Gothic（glyf、UPEM1024）で漢・日・鬱の
     全量Modify成功（Extremes方式、OTS成功、FreeType両ビルドerr=0）。
     Noto CJK TTC（CFF）と実在可変フォント（fvar+gvar）はTH070安全停止。
   - 穴修正: fvarだけ除去した派生（gvar/HVAR/MVAR/avar＋GDEF
     VarStore残存）が成功してOTS拒否出力を出していたのをTH070化。
     `unsafe(IgnoreDof)` のModify生成側伝播、`glyph("漢")` の
     uniXXXX写像も修正。
   - CFF CJK本体・可変フォントへのヒント付与は未対応（TH070のみ）。
     全量CJK Modify 31–37秒の性能は未改善。

## 統合回帰（逐次、全てexit 0、分母は各スイートのみ）

- test_cli 60/60、test_outline_cli 38/38、test_compiler4 34/34
- test_compiler5_refs 25/25、test_compiler5_fonts 26/26
- modify/test_modify 74/74、modify/test_compiler2_replace 42/42、
  modify/test_integration4 38/38
- ga-lean/test_k08_round12_k08 18/18
- 受け入れハーネス PASS 31 / FAIL 0 / 全31件（他スイートと合算しない）

## 残FAIL

- UNINTEGRATED 3件、K04性能・K05注釈なし素通り・K06完走保証なし、
  K08義務矛盾不在未証明・オーバーフロー残件1,685/885ペア。
- 参照命令の自動書き換え未実装、GS依存未検出、到達不能参照も
  列挙・除去対象（保守的）。
- CFF/可変フォントへのヒント付与未対応、CJK性能、ライセンス未宣言。
- rc64凍結版は不変（記録のみの欠陥含む）。
