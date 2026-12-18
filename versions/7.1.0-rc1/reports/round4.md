# TrueSharp 7.1.0-rc1 round4 統合報告

日付: 2026-12-18 (JST)
対象: round3.md 残FAILのうち着手可能なもの（K05/K04/K08）と
UNINTEGRATED 3件の棚卸し、および統合で実施した Modify グリフ
命令 splice 修正と STATUS 追随。
rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
不変を作業前後で照合した。rc64凍結版は変更していない。
GA・完了・凍結宣言はしていない。外部出力なし。期待値の
書き換えはしていない。FAIL・未完は明記する。
詳細: `round4-k05.md` / `round4-k04.md` / `round4-k08.md` /
`round4-unintegrated.md`。仕様SHA-256は round4-k08 時点と同一
`b28df17702fc6c15b8909577e7a648a73d7515dab5d02c9de7dd62c083292687`
で、本統合では仕様を編集していない。

## K05 ソース経路の型注釈付き AST

- fullpath `_scalar_stmts(typed=True)` と関数シグネチャ・
  top_tapes 要素型の伝播により、ソース由来 Program が下流でも
  単位整合を再検査されるようになった。内部計画・生成経路は
  untyped のままで AST・生成バイト列は不変。ゼロ多相の素の `0`
  は無注釈（`px == 0` の誤拒否回避）。prep 兄弟ブロック再宣言の
  平坦化に合わせ prep decl 再宣言は型置き換えとし、直接APIの
  同名異型 prep decl 競合が宣言時点では診断されなくなった代償を
  明記した。
- 新規 `modify/test_k05_round4_source_types.py` 27/27 PASS。
- 残FAIL: 直接APIで注釈も確定アンカーも無い単位不一致は依然
  素通りする（意図的受理としてテストに明示）。推論不能な decl、
  分岐内確定型、未注釈シグネチャ、hcall、raw asm は対象外。
  仕様5.7.6.4・`modify-profile.md` への反映は未実施（統合でも
  入れていない。仕様が動くと K08 生成表の再生成・再裁定が要る
  ため、反映は仕様が落ち着いた時点の判断とする）。
  K05完了とは主張しない。

## K04 200頂点性能

- 結果不変の高速化のみ（走査線キャッシュへの prefix 同梱、
  直線キー等値判定、臨界列の平行リスト化、材料コンテキスト
  共有等、`kit/patched/extraction.py` のみ）。規範上限・
  時間切れ診断は新設していない。
- 200頂点 seed0 両軸 CPU時間 12.29秒→3.6〜4.0秒、seed0/1/2
  合計 CPU 33.86秒→11.93秒（約2.8倍）。壁時計は競合下で
  10秒を超え得るため性能保証はしない。
- 新規 `kit/patched/test_k04_round4.py` 35/35 PASS
  （brute 参照一致、round3 スナップショットハッシュ一致）。
- 残FAIL: 200頂点級は依然超線形（300頂点 seed0 CPU 18.6秒）。
  実在グリフ性能未測定。曲線被覆の帯端極端近接、2^52超座標、
  `stage2_cases.py` 残置等は round3 から不変。K04完了ではない。

## K08 意味論的条項分割・GPOS 1件差

- 生成器 `ga-lean/extract_semantic71.py` で484条項
  （must 319・mustNot 150・may 8・should 6・shouldNot 1）を
  抽出。旧表（rc63基盤204件）は禁止条項を大量に取りこぼして
  いたことが数値で分かった。義務矛盾検査は診断コード thEmit
  共起による候補生成＋人手裁定へ再設計し、候補10コード全件
  裁定・確定矛盾0件。ただし**矛盾の不在は証明していない**
  （コード無し義務同士・条件重なり・行為同一性は未実施）。
- 本体＋生成表2件の連結コンパイル試行は成功したが、本体統合は
  未実施（ヘッダ開示更新・旧表の扱い等の前提4点を round4-k08
  §3に明記。仕様が落ち着いた時点でまとめて行う判断）。
- GPOS 2,389 vs GA 2,390 の1件差は、small の相異なるペア数 D の
  抽選揺らぎで機構を特定した（固定seed 20261217 で D=289、
  GA には D−empty=290 が必要。P(D=290)=0.105）。GA実行の記録が
  無く証明はできず、行は部分対応（GA-FAIL）のまま。期待値は
  書き換えていない。7.1 の決定的条件は「seed 20261217 で
  checked=2,389・empty=0・mismatches=0」を GA 行と別に立てるのが
  妥当（未実施）。
- 新規テスト 16/16・ラッパ9/9 PASS（GA-FAIL 1行別計上）。
- 残FAIL: 意味論分割は下限、subject 手分類・閾値言及・用語DAG・
  代表点・全面形式化は未完。未再現2行・ネイティブIA32実機
  未確認・ミニコンパイラ実行数等は対象外で残る。K08完了・GA・
  凍結とは主張しない。

## UNINTEGRATED 3件と splice 修正（統合実施分）

棚卸し（`round4-unintegrated.md`）の結論は「3件とも削除・
成功扱いは不可。文面を具体的な残件へ狭める」で、統合でも
3件・FAIL表示を維持する。

1. 型検査網羅性: round3・round4 で直接API注釈検査とソース経路
   型注釈付き AST が入った分を文面へ反映済み。残件は
   トークン走査の網羅性未証明と、注釈もアンカーも無い直接API
   単位不一致の素通り。
2. stab select=All 総命令数上限: TH238 が両プロファイル・
   両経路に入り係数共有・Modify実測約1%であること、断片単独
   推定で無警告が完走保証でないことを文面へ反映済み。完走自体は
   意味論上 O(P) で原理的に不可のまま。
3. Modify表合成: 合成は `modify/` に存在し fullpath 内が
   Standalone 専用という配置が残件。棚卸しで具体化された
   グリフ命令総量 32,768〜65,535B の未捕捉 `struct.error`
   （単純・複合とも、仕様上は 65,535 まで受理が正）は、本統合で
   修正した。

splice 修正の内容:

- Standalone `kit/patched/fullfont.py` 方式（空プログラムで
  compile し `>H` 長＋命令列を差し込む）を
  `modify/modify_proto.py` の `_install_glyph_instruction_splice`
  へ移植。単純グリフは endPtsOfContours 直後、複合グリフは
  命令列が末尾配置のため `compileComponents` の末尾
  （空プログラムの `>h` 0）を置き換える。32,767B 以下は
  stock fontTools のバイト列のまま触らない。同一 glyph への
  再適用は holder 差し替えで二重に包まない。
- 修正前に再現確認: DejaVuSans、Replace 総量32,767B 成功、
  32,768B・65,535B は単純 A・複合 Agrave とも `struct.error`。
  修正後は下記境界テストで全て成功。
- 新規 `modify/test_round4_glyph_instr_splice.py` **31/31 PASS**:
  Replace 単純・複合 × 総量32,767/32,768/65,535B、
  Keep+Append 単純・複合 × 総量32,768/65,535B
  （既存＋GS_INIT 42B＋追加）、生 glyf の uint16 解析による
  命令列完全一致、全体チェックサム、maxSizeOfInstructions=65535、
  FreeType pedantic 実行（65,535B 各形）、超過時
  Replace 65,536B=TH111・Keep+Append 総量65,536B=TH113 で
  出力なし、入力ファイル不変。
- 読み戻し注意: fontTools の decompile 側も `>h` unpack のため、
  32,768B 超グリフを TTFont で展開すると命令列・座標が壊れて
  見える（実測: 40,000B の A が program 長14,510B と読めた）。
  生成側の問題ではなく、検証は生 glyf 解析か FreeType で行う。
  この注意は実装コメント・テスト冒頭・UNINTEGRATED 文面に明記。
- `kit/patched/fullpath.py` の UNINTEGRATED 第3件の文面・
  コメントを修正後の実態へ更新した（件数3件・FAIL表示は不変）。
- 新たに確認した残件（本統合では未修正、FAILとして残す）:
  輪郭0グリフ（space 等）への直接 Payload 命令は、長さによらず
  黙って落ちる（glyf 形式に命令列の置き場が無い。生成経路は
  TH069 で止まるが、直接 Payload の診断化は診断コードの仕様
  判断が要るため未実施）。maxSizeOfInstructions 算定も保存
  されない命令列を含み得る。

## STATUS 追随

- `STATUS.md` を round3・round4 実態へ追随させた: K05
  （任意注釈・型注釈付き AST・残FAIL）、K04（別名遅延・認定
  区間・200頂点性能の現在値）、K06（Modify TH238・O(1)生成・
  splice 修正）、K08（機械目録・意味論分割・GPOS機構）、
  UNINTEGRATED 3件の現在形。旧記述（「Modify直接APIは型検査を
  通らない」「曲線被覆は float 推定」「200頂点約25秒」等）は
  上書きした。
- `reports/package-7.1.md` の ZIP は round3 以前の
  スナップショットであり、再梱包は未実施であることを STATUS に
  明記した。

## 統合回帰（逐次実行）

統合後に主要回帰を逐次実行した（並行実行なし）。

- modify 全17本、すべて終了コード0: test_modify 74/74、
  gs_errata fails=0、stackpeak 55/55、storage_plan 39/39、
  integration 23/23・39/39・31/31・38/38・75/75、
  d03_shadow_modify 78/78、k05_modify_api 110/110、
  k05_modify_types 49/49、k05_round4_source_types 27/27、
  k06_modify 56/56、k06_when_modify 32/32、k06_round3 41/41、
  round4_glyph_instr_splice 31/31。
- kit 主要9本、すべて終了コード0: k04_round4 35/35、
  k05_typecheck 154/154、fullpath 39/39・50/50・43/43、
  unintegrated（0 failures）、k06_when 71/71、k06_stab 64/64、
  k08_ga_lean 39/39。UNINTEGRATED 3件の FAIL 行は各テストで
  表示継続し、成功扱いにしていない。
- ga-lean: round4_semantic 16/16、round3_lean 16/16、
  round4_gpos は監査venv（uharfbuzz入り）でラッパ9/9 PASS・
  GA-FAIL 1行別計上。システムpythonでは uharfbuzz が無く
  ドライバ脚未実行で 7/8・終了コード1になる（黙って通らない
  設計どおり。依存取得はしていない）。
- 上記以外の全テスト（kit の残り等）は本統合では未実行。
  各系統報告の回帰記録を正とする。

## 残FAILまとめ

- UNINTEGRATED 3件は FAIL 表示のまま（型検査網羅性・直接API
  注釈なし素通り、stab select=All 上限超過時の完走不可、
  Modify表合成の fullpath 外配置）。
- K05: 注釈もアンカーも無い直接API単位不一致、仕様・
  modify-profile への注釈形式反映未実施。
- K04: 200頂点級超線形性能、実在グリフ性能未測定、帯端近接・
  2^52超座標の厳密主張外、その他 round3 残件。
- K06: TH238 は警告であり完走保証でない。fontTools 読み戻し
  制限、輪郭0グリフ直接 Payload の黙殺。
- K08: 義務矛盾の不在未証明、生成表本体未統合、GPOS 件数差
  （部分対応）、未再現2行、ネイティブIA32実機未確認。
- ZIP 再梱包未実施。GA・完了・凍結の宣言はしない。
