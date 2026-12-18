# ref6 残件解消試行（C10 Modify動的Shift／E14残件3件）

- 日付: 2026-12-18
- 対象:
  - C10残件「Modifyでは動的Shift変位式が直接・別名ともTH073」
    （`reports/ref6-a06-c10-c11.md`）
  - E14残件3件（`reports/ref6-e14.md`）:
    兄弟ブロック同名tape `.length` 可視性、注釈なし `var`
    動的オペランドの内部型エラー、`Tokens.const` 長tape
    `.length` の設計文脈TH044
- 原本 `~/workspace/projects/truesharp/rc64-pre6/` は未変更
  （`reports/original-hashes.txt` の3ファイルSHA-256照合OK）。
- 台帳・ZIPは編集していない（統合は親）。外部出力なし。
- GA・凍結宣言はしていない。新規テストはacceptance31件へ
  算入しない。

## 結論

4件とも仕様根拠で修正できた。範囲内の既知残FAILはない
（分類繰り上げの判定は親に委ねる）。

| 残件 | 結果 |
|---|---|
| C10 Modify動的Shift | 直接・別名とも生成接続。バイト同一、FreeType両ビルドerr=0、ppem32で定数1.pxと座標一致。条件付きは条件内生成、補間参照はIP前にSHPIX |
| E14-1 兄弟tape `.length` | 終了した兄弟ブロックの参照はTH010（tape長式内含む）。同ブロック・内側再宣言は正常解決。設計文脈からグリフ局所tape参照もTH010 |
| E14-2 注釈なしvar内部型エラー | 設計文脈でTH104（比較はTH023）。連鎖・Tokens.const初期化・関数戻り型経由も判定。動的式自体は従来どおりTH044 |
| E14-3 Tokens.const長tape `.length` | metrics／kerning設計文脈で定数解決（値まで確認） |

## C10: Modify動的変位の接続

仕様根拠: 3.6 EdgeRef/PointRef Shift(px)（引数は一般の
px式）、5.3(3) Phase 3動的変位（単点は
SVTCA; pt; dx; SHPIX、多点はdx単回評価をs_tmpへ退避して
最大254点SLOOPバッチ、MayLeakAsm時はdx先行評価＋SWAP、
直接asm時はSZPS/SLOOPリセット）、3.6.1(3) 無条件Shiftを
基準点拘束として数える述語。

従来Modifyはscalar文ストリームの `('shift', ...)` を捨て、
幾何op変換で定数pxだけをop化し、動的式を `_px_value` が
TH073で止めていた。条件付き定数Shiftも幾何op化により
無条件化されていた（述語判定TH055自体は一致していた）。

修正:

- `modify/source.py`: Shift文（定数・動的を問わず）を
  その位置の別名束縛で解決し、scalar文ストリーム内の
  位置のまま `('dyn_shift', pts, axis, arg_ast, direct_asm)`
  へ変換。幾何op変換側はShiftを出現数照合のため数える
  だけでop化しない。Shift出現数とdyn_shift変換数の不一致
  はTH073で止める（黙った落下・二重生成防止）。
- `modify/generate.py`: `_GenComp` がdyn_shiftを5.3(3)の
  形で生成（単点／多点s_tmpバッチ／MayLeakAsm SWAP／
  直接asmリセット）。多点dyn_shiftは割当計画のshift一時
  スロットを要求し（`_glyph_needs_shift`）、DoF touchedへ
  算入。scalar文ストリーム全体をPhase 3としてPhase 2後・
  Phase 5 IP前へ配置（`kit/patched/geo.py` compile_geoの
  phase3断片）。これにより無条件Shift基準点がIP実行時に
  変位済みとなり、述語と生成順序が一致する。when/curve
  のextraは従来どおりIUP前（Post-IP）。
- `modify/modify-profile.md` へ接続と配置を明記。

## E14: 3件の修正（`kit/patched/fullpath.py`）

仕様根拠: 3.4.3帰納的定義3（宣言済みの可視tapeの
`.length`）、同節E14裁定（内部型エラーは定数性違反に
優先）、3.7スコープ規則（ブロック終了後参照TH010、
E16(6) tape長位置でも名前解決を省略しない）。

1. **兄弟ブロック可視性**: tape宣言ごとに可視区間
   （宣言位置〜 enclosing blockの閉じ波括弧。大域tapeは
   無期限）を記録し、`_const_eval` の `.length` 解決を
   区間内に限定。あわせて `_scope_walk` がtape長式内の
   `ident.length` を検査し、以前に宣言されたが現在
   可視でないtapeへの参照をTH010とした（自己・前方参照
   は従来どおりTH044）。設計文脈の名前検査は大域tape
   （トップレベル＋prep/top直下）のみ可視とし、グリフ・
   関数局所tape参照をTH010とした。
2. **注釈なしvar**: 設計文脈はtype_stageより前に走るため、
   prep/top直下の注釈なし `var`/`val` の推論型をソース順に
   先行登録（大域連鎖・`Tokens.const` 初期化・関数戻り型
   経由を含む）。動的オペランドの型が確定し、内部演算子
   エラー（TH104／TH023等）がTH044に優先する。
3. **Tokens.const長**: design_stageでtokens評価直後に
   tape宣言を再解決し、metrics／kerning／composeの設計
   検査より前に `.length` が定数になるようにした
   （従来はdesign_stage末尾の再解決のみで、設計文脈では
   TH044だった）。

仕様ドラフト3.4.3 E14裁定段落へ、推論型も「型が宣言から
確定する範囲」に含むこと、兄弟・局所tape参照のTH010、
Tokens.const長tapeの設計文脈定数性を明記した。

## テスト・回帰

- 新規 `kit/patched/test_ref6_residual_fix.py`:
  **39/39 PASS**（exit 0）。単一入口（動的Shift述語・
  SHPIX<IP順序・条件付きTH055・対象TH062、E14各件の
  正常／診断／値）とModify入口（直接・別名バイト同一、
  SHPIX+MPPEM、FreeType両ビルドerr=0、ppem32で定数と
  座標一致、条件付きIF内生成、補間参照SHPIX<IP、
  var／Baseline／raw_pt／compute／関数呼出／直接asm）。
  acceptance31件へ算入しない。
- 既存テストの残件表明を更新:
  `test_ref6_a06_c10_c11.py` のTH073残件2件を生成成功・
  別名同一のケースへ（148/148 PASS）、
  `test_ref6_e14.py` の残件印字3件をassertケースへ
  （189/189 PASS）。
- 回帰（逐次実行、いずれもexit 0。UNINTEGRATED／residual
  の既存正直表示は成功扱いにしない）:
  test_scope_diagnostics 43/43、test_geometry_typing、
  test_fullpath／2／3、test_fail7_e16 132/132、
  test_fail11_group1 132/132、test_fail11_group2 106/106、
  test_promotion_c07 53/53、test_promotion_c05_f01 123/123、
  test_refparser 133/133、test_e15_residual 31/31、
  modify: test_modify 74/74、test_storage_plan 39/39、
  test_stackpeak 55/55、test_integration 23/23、
  test_integration2 39/39、test_integration3 31/31、
  test_integration4 38/38、test_integration5 75/75。
- acceptance単独実行: PASS 31／参照モデル範囲0／FAIL 0／
  全31件（exit 0）。新規テストは算入していない。
- 原本3ファイルSHA-256一致。

## 残件（正直に残す）

- スカラー＋幾何ハンドル部分集合を超えるフル型推論・
  全診断の完全検証はK05次版送りのまま（E14の範囲外）。
- `ident.length` の位置規則は従来どおり「宣言が使用位置
  より前」を維持した。大域tapeが使用より後にテキスト
  出現する場合（グリフがprepより前、tokensがprepより前
  等）はTH044のままである。3.7(4)の「ブロック出現順に
  よらず可視」との関係は今回の残件範囲外として未変更。
- MayLeakAsm（直接asm関数呼出を変位式に含む形）の
  SWAP生成は実装したが、ソース形では当該関数自体が
  TH115等で止まる形しか確認できておらず、Modify入口の
  実証ケースはない（直接Program API経路のみ）。
- フルコンパイラ全体の完成、他ラスタライザでの一致は
  従来どおり主張しない。GA・凍結宣言はしていない。

## 変更ファイル

- `kit/patched/fullpath.py`（E14 3件）
- `kit/patched/geo.py`（compile_geo phase3断片）
- `modify/source.py`（Shift→dyn_shift変換・出現数照合）
- `modify/generate.py`（dyn_shift生成・s_tmp計画・
  Phase 3配置・DoF touched）
- `spec/truesharp-spec-7.0.0-rc64-draft.md`（3.4.3明記）
- `modify/modify-profile.md`（動的Shift接続の明記）
- `kit/patched/test_ref6_residual_fix.py`（新規39件）
- `kit/patched/test_ref6_a06_c10_c11.py`（残件ケース更新）
- `kit/patched/test_ref6_e14.py`（残件assert化）
- `reports/ref6-residual-fix.md`（本書）
