# コンパイラ第三十七弾 系統A 報告（2026-12-20）

K05残FAIL縮小。compiler38残FAILの「ModifyグリフPhase3
末尾復元欠落（実測済み・未着手）」を主対象として是正した。
GA・凍結・完了宣言ではない。UNINTEGRATED 3件ほか既知
残FAILは未解消（FAIL表示を維持）。rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を照合した。`ga-lean/` と生成表には触れていない。
ZIP・push・統合回帰・STATUS/README/朝統合報告の更新は
統合側に残す。余力の追加縮小は行わず主対象に絞った。

## 仕様規定と再現（実測）

- 仕様5.3節3項(ii): 当該グリフのPhase 3に直接 `asm` が
  1つ以上含まれる場合、Phase 3完了直後（Phase 4開始直前）に
  完全Graphics State復元列 `RestoreDefaultGS`（42バイト、
  現在深度 `d_cur` に対し相対一時追加スタック `+1`、
  `BytecodeLen_g`/TH111および `MaxExprStackDepth`/TH102
  算入）を自動挿入しなければならない。目的は後続Phase 4〜7
  の全Graphics Stateデフォルト状態の物理保証である。
  5.3.1節2項の `[PreserveNativeOutlines]` SCANCTRL再発行は
  Modify生成が同列自体を出さないため本経路では対象外。
- 是正前の実測（DejaVuSans、グリフH）:
  - Standalone ROFF+when+Align: 119バイト、復元列1回
    （ROFF後・IUP前）。従来から正しい。
  - Modify replace ROFF+Align: 43バイト、GS_INIT 0回、
    末尾 `7a 00 01 30 31`。欠落。
  - Modify keep-append ROFF+Align: 129バイト、GS_INIT
    1回のみ（追加部先頭の初期化列）。Phase3末尾は欠落。
  - Modify ROFF+when も replace/keep-append とも同様で、
    `asm` が変えた loop/ZP/丸め/delta_base等がwhen
    （Phase 4）・IP（Phase 5）・IUP（Phase 6）・stab
    （Phase 7）へ漏れていた。解析側（fullpath）はPhase 3
    出口復元を前提にwhen/stabを恒等遷移として扱うため
    （compiler36）、生成だけが前提と食い違う安全側でない
    既存受理だった。

## 生成経路の棚卸し

- Standalone（fullpath）: Phase3直接asmで復元あり、
  asm無し・関数内asmのみでは無し。仕様どおりで不変。
- Modifyソース keep-append / replace: 欠落。是正対象。
  複数・条件付き・空のasmブロックでもPhase3末尾に1回。
- Modifyソース 関数内asmのみ: 関数入口/出口復元
  （compiler38）で完結し、グリフ側挿入は仕様上不要。
- Modifyソース prep内asmのみ: prep末尾復元
  （compiler38）で完結し、グリフ側挿入は不要。
- Modify glyph keep: 対象命令と競合してTH073のまま
  （生成自体が無く、欠落ではない）。
- 直接Program APIのrawグリフ: 出力指定そのもの
  （仕様5.7.6.4）なので、compiler38のraw関数/prep裁定と
  同形に復元を足さず従来バイトのまま。明示フラグを
  立てた場合のみ挿入する。
- 直接Payloadの命令列: 指定バイトそのままで不変。

## 是正内容

- `modify/generate.py`: `GlyphProgram` に `asm_restore`
  フラグ（既定False）を追加し、検証（bool必須、TH073）と
  追加属性検査へ配線した。生成段はPhase 3断片
  （scalar文ストリーム）の末尾、すなわちPhase 5 IP・
  when extra・IUP・stabより前へ `GS_INIT`
  （RestoreDefaultGS 42バイト）を挿入する。フラグ単独
  （scalar無し）でも空操作対象へ落とさず復元列を出す。
  深度中立（+1ピーク）でStorageは消費しない。
- `modify/source.py`: ソース経路がPhase 3直接asmの
  あるグリフへ `asm_restore` を立てる（dyn_shiftの
  SZPS/SLOOP前置判定と同一の `_direct_asm` 検出）。
- peak/資源算定: 復元列は生成列そのものに含まれるため、
  静的スタックピーク（残余深度+1）・命令長TH111/TH113・
  `maxSizeOfInstructions` へ自動で算入される。境界を
  テストで固定した（残余1+復元でピーク2、max_stack=1は
  TH073。replace命令長65,535ちょうど受理・+1でTH111。
  keep-append総量65,535ちょうど受理・+1でTH113。
  maxSizeへ復元込み1,049バイト反映）。
- 分類変化は無い。TH115形（ROFF後ODDリーク、
  prep keep+glyph replace単独SHP1）はTH115のまま、
  受理形（単独ODD等）は受理のままである。誤拒否は
  増やしていない（長さ・ピーク上限に触れる形だけが
  仕様どおりの算入で診断になる）。

## 生成バイト

- 変化はModifyソース経路でPhase 3直接asmを含む対象
  グリフへの復元列42バイト挿入のみ。例: replace
  ROFF+Align 43→85バイト（GS_INIT 0→1回）、
  keep-append ROFF+Align 129→171バイト（1→2回）、
  ROFF+when replace 111→153バイト、keep-append
  197→239バイト。挿入位置はasm列の直後でwhen/IP/IUP/
  stabより前であることをテストで固定した。
- 分類不変形はハッシュ一致: Standalone単独SHP1
  `a3b67c187929913b`、Modify asm無しwhen命令列
  `789f270e28f9ad93`（196バイト）、Modify関数内asmのみ
  `d290b1c7f15cc546`（134バイト）、直接API raw
  `df1c00881cb509ed`（`0000017a00013031`）。
- compiler38のModify既定SHP1ピンは直接asmグリフのため
  本是正で変わり、理由コメント付きで
  `36355e63d8f19f02`（173バイト）へ追随した。

## テスト

- 新規 `modify/test_compiler39_k05.py` 33/33 PASS
  （分母は本スイート33件のみ）。
- 旧期待追随（理由コメント付き）:
  `test_compiler38_k05.py` のModify既定SHP1ハッシュ
  1件のみ。payloadハッシュピンの追随は不要だった
  （直接API rawに復元を足さないため）。
- 関連回帰を逐次実行し全てexit 0（分母は各スイート
  単独、合算しない）: compiler39 33/33、38 46/46、
  37 56/56、36 44/44、35 52/52、34 44/44、33 56/56、
  32 56/56、31 65/65、30 52/52、29 60/60、28 42/42、
  k05_modify_api 110/110、k06_when_modify 33/33、
  k06_modify 56/56、round11 45/45、round12 45/45、
  integration 23/23、integration2 39/39、
  integration3 31/31、integration4 38/38、
  integration5 75/75、d03_shadow_modify 78/78、
  round4_glyph_instr_splice 31/31、storage_plan 39/39、
  gs_errata fails=0、test_modify・test_stackpeak・
  phase_test・round8_fullpath_modify_entry・
  kit test_k06_when/test_k06_stab はexit 0
  （UNINTEGRATEDのFAIL表示は維持）。
  受け入れ31件は統合側で確認する（他スイートと
  合算しない）。

## 仕様・文書

- 仕様は変更履歴38追記のみ、条項新設なし、MUST行
  300・出現423不変を実測。編集後仕様SHA-256
  `e928153ffeef211c9cf8f5da022a70aed132be69f9e0fc69a2f103e36aab26cb`。
- `modify/modify-profile.md` の compiler38 文の後に
  compiler39 追随文を追加。

## 変更ファイル

- `modify/generate.py`
- `modify/source.py`
- `modify/test_compiler39_k05.py`（新規）
- `modify/test_compiler38_k05.py`（旧期待追随1件）
- `spec/truesharp-spec-7.1.0-rc1-draft.md`（変更履歴38）
- `modify/modify-profile.md`（追随文）
- `reports/compiler39-residual.md`（本報告）

## 残FAIL

- 入口に依存する単独raw（tsc入口未知）、入口未証明
  経路（保持prep上のglyph等）の単独ブロック、
  SROUND下/同点ODD・EVEN、ROUND/NROUND由来個数、
  非exact MUL/DIV、証明不能推移呼出may合流、
  到達不能入れ子ブロック入口証明、動的点番号
  Zone0計上、tz_*、注釈なし素通り、型証明不能WS[]、
  保持上限超過。
- ModifyグリフPhase3末尾復元欠落は本弾で是正済みで
  残FAILから外れる。ただし複合グリフへの直接asmは
  従来どおり生成段TH032で止まり（本弾では広げていない）、
  `[PreserveNativeOutlines]` 自体のModify生成対応も
  従来どおり無い。
- UNINTEGRATED 3件はFAIL維持。GA・凍結・完了宣言
  なし。rc64凍結版は不変。
