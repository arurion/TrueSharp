# コンパイラ第五弾1系統: Modify replace 参照自動列挙／自動除去（2026-12-19）

ユーザー承認範囲内で実施。GA・凍結・完了宣言ではない。
UNINTEGRATED 3件ほか既知の残FAILは未解消のまま。

## 検討結果

参照グリフの自動列挙は可能だった。既存の孤立参照証明
（`_scan_retained_chunk` / `_retained_chunks` / FDEF ID 範囲証明）は
保持コードを実デコード走査しており、最初の1件で止めていた点を
全件収集へ変えるだけで、判定範囲を広げずに列挙できる。
候補 (a)(b)(c) は全て安全に実装できたため全て入れた。
参照命令自体の書き換え（旧 FDEF 番号・旧 CVT インデックス・
旧 Storage スロットの付け替え）は入れていない。理由:
CALL 先 ID や CVT 索引はスタック経由で動的に決まり得て、
静的確定できる部分集合だけ書き換えると「書き換えたつもりで
残る参照」を生む。健全性を証明できる範囲が実用上ほぼ空であり、
除去（命令列ごと落とす）なら健全性が自明なため、そちらに寄せた。

## 実装した範囲

1. **全件列挙（コア）** `modify/modify_proto.py`
   - `_collect_orphan_references`: 原因保持コードを全件列挙する。
     各件は `{kind: glyph|prep|fpgm, gid, name, label,
     categories: [fpgm|cvt|storage|fdef|unprovable], reasons,
     removable}`。判定範囲は従来と同一（置換 fpgm への
     CALL/LOOPCALL、置換 cvt への CVT 参照、Storage 割当リセット
     時の WS/RS、証明不能 opcode 等、保持 FDEF の衝突・証明不能）。
     参照の無い保持グリフは列挙しない（誤除去防止）。
     到達可能性は従来どおり解析しない（到達不能参照も列挙・除去
     対象になる保守側）。
   - `removable` は `glyph_instr=replace` のグリフのみ True。
     保持 prep/fpgm、keep/keep-append のグリフは False。
   - 公開 API `list_orphan_references(font, config, payload=None)`
     と `glyphs_config_snippet(gids)` を追加。フォント・payload は
     変更しない。
   - TH073 に `references`（全件）と `target_gids` 属性を付け、
     メッセージに「全N件、参照グリフM件」を含める。
2. **(a) TH073 具体策** `truesharp.py` / `diag_catalog.py`
   - テキスト `具体策:` に件数と次の一手を表示。対象＋参照が
     20件以下なら `[[modify.glyphs]]` へ貼れるスニペット
     （宣言グリフ＋参照グリフ、gid 指定）をその場に出す。
     多い場合は `--list-references` へ誘導する。
   - JSON 診断に `references` / `reference_count` /
     `target_gids` / `glyphs_snippet`（全件分）/ `context_hint`。
3. **(b) `--list-references`** `truesharp.py`
   - Modify 専用。出力ファイルを書かず、原因全件と貼り付け可能な
     対象リストを標準出力へ出す。参照が残れば exit 1、無ければ
     exit 0。JSON では `references` / `reference_count` /
     `glyphs_snippet`。自動除去フラグと併用しても除去せず列挙する
     （診断専用）。Standalone では exit 2。
4. **(c) 自動除去の明示オプトイン**
   - 設定 `[modify] auto_remove_referencing_glyphs = true` /
     CLI `--auto-remove-referencing-glyphs`
     （`--no-...` で設定 true を上書き可）/
     `ModifyConfig.auto_remove_referencing_glyphs`（既定 False）。
   - True の場合のみ、原因が全て除去可能な参照グリフであるときに
     それらを空操作対象として自動追加し既存命令を除去する。
     解消できない原因（保持 prep/fpgm、keep 系グリフ）が1件でも
     混ざれば部分除去せず TH073（理由をメッセージに明記）。
   - 除去 gid は `Payload.auto_removed_gids` /
     `Generated.auto_removed_gids` / CLI JSON
     `auto_removed_gids`・`auto_removed_count` とテキスト注記で
     報告する。`[[modify.glyphs]]` 対象リスト併用時はリスト外へ
     拡張する（どちらも明示指定であり、拡張分は報告される）。
   - 自動除去したグリフの保持 FDEF は `maxFunctionDefs` 算定から
     外す。
5. **実測（DejaVuSans、H のみ宣言、mode=replace）**
   - 参照グリフ 1014件を列挙（カテゴリ別延べ cvt 905 / fpgm 107 /
     storage 3）。貼り付けスニペットは宣言 H 込み 1015件。
   - スニペット貼り付けでも自動除去でも replace 成功。
     参照なしで命令を持つ115グリフは除去されずバイト同一で保持
     （誤除去なしを実測）。

## 仕様反映（最小限、K08 再裁定の可能性あり）

- `spec/truesharp-spec-7.1.0-rc1-draft.md`:
  5.7.2 設定例へ `auto_remove_referencing_glyphs = false` の1行、
  5.7.6.1 末尾へ「参照列挙と自動除去の明示オプトイン」1段落。
- `modify/modify-profile.md`: §2 設定例へ同1行（参照先は §6.1）、
  §6.1 末尾へ同一趣旨の1段落。
- 上記2ファイルの表層トークンが動くため、K08 側で再裁定が要る
  可能性がある（本系統では Lean 生成表の再生成・再sync はして
  いない）。
- `README.md` と `examples/truesharp.toml.example` にも利用者向け
  説明を追記（仕様ではない）。

## テスト（分母は各スイートのみ、受け入れ31件へ合算しない）

- 新規 `test_compiler5_refs.py` 25/25 PASS
  （実フォント列挙・誤除去なし・スニペット貼り付け成功・
  自動除去フラグ/設定/上書き・list-references・保持 prep と
  keep-append の解消不能・FDEF 衝突の列挙と自動除去を含む）
- 回帰: `test_cli.py` 60/60、`modify/test_modify.py` 74/74、
  `modify/test_compiler2_replace.py` 42/42、
  `test_compiler4.py` 34/34、
  `modify/test_integration4.py` 38/38

## 残FAIL（正直に残す）

- 参照命令自体の自動書き換えは未実装（上記理由）。自動除去は
  ヒントを落とす操作であり、除去グリフの描画は未ヒント状態に
  なる。オプトインと報告で明示するが、描画等価性は保証しない。
- GS 依存（prep 置換時の Graphics State・初期化副作用への依存）は
  従来どおり検出も保証もしていない。列挙にも現れない。
- 到達不能コード内の参照も列挙・自動除去対象になる（保守的）。
  到達可能性解析による絞り込みはしていない。
- 保持 prep/fpgm が参照する場合は自動除去では解消できず TH073 の
  まま（モード変更か keep-append が必要）。
- 直接 Payload API で `apply_modify` を `make_plan` なしに呼ぶ
  経路は従来どおり孤立参照検査自体を行わない（自動除去もしない）。
- K08 表層ペアの再裁定は未実施（仕様2ファイルを変更したため）。
- UNINTEGRATED 3件、K04 性能、K05 注釈なし素通り、K06 完走
  保証なし、ライセンス未宣言（private 前提）は不変。
