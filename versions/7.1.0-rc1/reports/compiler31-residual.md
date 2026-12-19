# TrueSharp 7.1.0-rc1 compiler31: K05 残FAIL縮小 (系統A)

日付: 2026-12-20 (JST)。作業場
`~/workspace/projects/truesharp/7.1.0-rc1/`。
対象は compiler30 残FAILのうち、誤拒否・安全側でない受理を
生まずに縮小できる範囲である。入口 loop=1 の仮定のような
保証弱化はしていない。tz_*・注釈なし素通りは現裁定どおり
FAIL 維持である (理由と疑い直す条件は後述)。
GA・完了・凍結宣言はしていない。ZIP 再梱包・push・統合
回帰・STATUS／README 追随・Lean 生成表の再生成／sync は
統合側に委ねる (本弾では触れていない。並行系統の K08
作業ファイル `ga-lean/`・生成表には触れていない)。
仕様編集に伴い Lean 生成表は stale である。rc64 凍結版は
不変である (凍結 ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
を再確認)。

## 是正した部分

### 介在文経由の loop 持ち越し (MayLeak 導出)

- `tsc.may_leak_fns` と複写 `storage_plan._derive_may_leak_fns`
  は、トップレベル raw 文の間に介在文があると連鎖を切って
  いた。loop 不変と証明できるスカラー文 (decl／assign／
  tape 書込み／expr-pop と、その上の if／while／for 制御
  構造。ユーザー呼出・raw・幾何 shift／dyn_shift・tape
  宣言・未知ノードを含まないもの) を跨いでも証明済み出口
  loop を持ち越すようにした (`_stmt_preserves_loop` /
  `_ml_stmt_preserves_loop`)。根拠: 生成スカラー列
  (tsc.Comp／generate._GenComp／fullpath._FullComp) は
  これらの文で SLOOP／SZP／loop 消費命令を発行せず、
  発行され得る呼出は共有スカラーヘルパ (二項演算・cast
  ローワリングと既知ヘルパへの hcall) のみで、その本体は
  スカラー算術のみから構成される (vthelpers に raw・loop
  消費／設定命令は無い。tz_* も同様)。
- ユーザー呼出介在は連鎖を切る。被呼出出口 loop は任意で
  あり得て、単体／Modify 生成には関数出口 GS 復元が無い
  (fullpath の direct-asm 関数だけが復元するが、本導出は
  経路共有である) ためである。入れ子 raw・shift・return・
  未知文・未知ヘルパ hcall も切る。関数入口 loop=1 は
  従来どおり仮定しない。
- 旧期待の追随 1件: `modify/test_compiler30_k05.py` の
  「介在文で連鎖切断」(decl 介在均衡形を MayLeak と固定)
  は本是正で分類が変わるため「介在decl均衡」非 MayLeak
  へ期待を更新した。

### ODD/EVEN 由来個数の定数解決 (三者統一)

- ODD/EVEN は round_state で丸めてから偶奇判定する
  (OpenType 指示セット文面で確認)。列内 setter で証明
  できた平坦モード (RTG／RTHG／RTDG／RUTG／RDTG／ROFF)
  の下で、丸め同点でない定数だけ畳み込むようにした
  (`tsc._round_value`／`storage_plan._ml_round_value`／
  `fullpath.Compiler._asm_round_value`、判定は三者同一)。
  入口モードは仮定せず、SROUND／S45ROUND はモード未知へ
  戻し、IF 合流でモードが一致しない場合も未知になる。
  同点 (RTG: 値 mod 64 = 32、RTHG: mod 64 = 0、RTDG:
  mod 32 = 16) は同点方向が文面で固定されないため未知の
  ままである。非同点の最近接グリッド値と方向性モード
  (RUTG 天井／RDTG 床／ROFF 恒等) は数学的に一意である。
- ROUND/NROUND は証明済みモード下でも畳み込まない。両者
  ともエンジン特性補償 (距離型 gray／black／white) を
  加算し、その量は指示セット文面で固定されないため、
  gray を含め補償ゼロと証明できるフラグが無いからである。
  疑い直す条件: 補償量が仕様で一意化される場合。

### fullpath asm ブロック間状態の合流判定と else 入口是正

- 従来は構造を出た後 (合流後) の loop/ZP を一律未知化
  していた。枝出口の合流判定を入れた
  (`_asm_block_entry` の書き換え):
  - if/else 両枝出口、else 無し if の skip 経路 (入口
    状態) との合流を成分ごとに判定し、両経路で一致する
    成分だけ持ち越す。else 枝に asm ブロックが無い場合は
    入口状態を else 内トークン越しに、then 枝に無い場合
    (最初のブロックが else 内) は入口状態を then 内
    トークン越しに、それぞれ枝出口として合流させる。
  - while/for は枝出口が入口状態と完全一致する不動点の
    場合のみ入口状態を持ち越す (成分ごと合流は、他成分
    の変化が次反復の変換を変え得るため使わない)。
  - 構造入口状態はヘッダ後 (条件評価込み、枝内トークン
    除外) で記録する。あわせて、従来の記録が then 枝
    先頭トークン込みだったため、then 枝先頭の Shift／
    asm 関数呼出によるリセットが else 入口へ漏れる
    安全側でない食い違いを是正した (実測: 証明済み
    loop=2 下で then 枝 Shift 後の else SHP 1点形を
    受理し均衡な2点形を TH115 にしていた。是正後は
    1点形 TH115・2点形受理)。
  - ギャップ遷移の制御構造免除を、個数 (`allow_control`)
    から構造ヘッダ位置の明示 (`skip`) へ替えた。従来は
    進入構造より前に現れた無関係な完結制御構造まで
    免除され得た。
  - when／stab／compose の合流、else-if 連鎖、asm
    ブロックを含まない制御構造を挟んだ合流は未知のまま
    である (条件付き Shift／asm 関数呼出を合流判定
    していないため)。

### 補助解析の定数畳み込み統一 (安全側是正)

調査の過程で、補助解析側に丸めモードと一致しない畳み
込みが残っていることを実測で確認し、compiler30 の
exact 統一へ揃えた。いずれも未知化方向であり、誤拒否は
当該形に限る。

- `generate._raw_may_write`: 非 exact MUL/DIV の切り捨て
  畳み込みと ODD/EVEN の LSB 判定 (`v & 1`、どの丸め
  モードとも不一致) を、exact のみ／未知へ統一した
  (ODD/EVEN の書込み値型 bool は従来どおり証明できる)。
- `storage_plan.analyze_raw_access`: 非 exact MUL/DIV の
  切り捨て畳み込みを exact のみへ統一し、ADD/SUB/NEG/ABS
  の32bitラップと FLOOR/CEILING 畳み込みを揃えた。
  WS[] スロットの取り違え方向を塞ぐ。
- `modify/stackpeak.py`: MUL 畳み込みが `>>6` を欠いて
  `a*b` そのものを返していた点と DIV 切り捨て、ODD/EVEN
  の整数部判定 (ROFF 下でしか一致しない) を、exact のみ／
  未知へ統一した。

## 生成バイトの変化と不変範囲 (実測)

二項右辺で raw 関数を呼ぶ形で `sha256(repr(payload))`
を測った。

- 変化 (保護列が外れる是正そのもの): 介在 decl 均衡
  `ba07fcd8…`、RTG 下 ODD 均衡 `f71367cd…`。
- 不変 (分類不変形、compiler30 ハッシュと一致): 連続
  raw `1d96be84…`、CLEAR `46678748…`、均衡 PUSH/POP
  `2428a9df…`。
- fullpath 診断変化: if/else 両枝一致合流形・if 無 else
  不変合流形・while 不動点合流形・RTG 下 ODD 形が受理化。
  else 入口汚染形は安全側変化 (リーク形 TH115 化・均衡形
  受理化)。枝不一致合流・同点 ODD・setter 無し ODD・
  ROUND 形・asm 無し制御介在形は TH115 のまま。ZP 合流形
  は twilight 要求 6 を計上する (両枝 SZP2=0 でも片枝
  のみでも、後者は ZP 未知として安全側計上)。

新規テストは上記 payload ハッシュ5件を固定する。分類が
変わる形以外で生成バイトが変わる経路は無い (保護列・
scratch 計上は MayLeak 集合からのみ決まり、集合の変化は
上記分類変化の形に限る。補助解析の未知化はスロット・
ピーク計上の安全側変化であり、生成バイト自体は変えない)。

## 是正しなかった部分と疑い直す条件

- 入口 loop に依存する単独 raw、動的・範囲外の
  loop/デルタ個数: 保守的 MayLeakAsm／TH115 のまま。
  個数が一意確定しない限り純増減も確定しない。疑い直す
  条件: 導出が生成経路ごとに分かれ、入口 GS 復元の保証が
  経路側で証明できる場合 (入口 loop=1 仮定はしない)。
- 非 exact MUL/DIV: 丸めが仕様で一意化される場合に
  疑い直す。
- 入口モード未証明・SROUND/S45ROUND 下・同点の
  ODD/EVEN、ROUND/NROUND 由来個数: 上記のとおり。
  ブロックを跨いだ丸めモード追跡 (fullpath の状態へ
  round 成分追加。Shift リセット列は SZPS/SLOOP のみで
  丸めモードを戻さない点に注意) と SROUND の
  period/phase/threshold 追跡は残す。
- asm ブロックを含まない制御構造を挟んだ合流、else-if
  連鎖の合流、when/stab/compose 合流: 未知化のまま
  (誤拒否方向)。疑い直す条件: 枝内トークンの条件付き
  遷移を両枝分評価して合流させる場合。
- 動的点番号の Zone 0 計上、ISECT/ALIGNPTS 等の
  ZP 参照命令の twilight 計上範囲: 従来範囲のまま残す。
- tz_*・注釈なし素通り: 現裁定どおり FAIL 維持。tz_* は
  ゼロ多相・存在量化のため最終値型を一意化できず、
  注釈なし素通りは後方互換のため既定受理で
  `strict_types` オプトインのみ必須化している。疑い直す
  条件: tz_* は型推論側で存在量化を解消できる表現が
  入る場合、注釈なし素通りは後方互換を切る裁定が
  ユーザーから出た場合。

## 仕様・Lean (K08 統合への影響)

- 仕様の変更履歴に 7.1.0-rc1 項目30を追加した。条項の
  新設は無く、既存規定 (5.1 E09 の定数 loop/デルタ解決と
  効果未確定の TH115、5.2 の GS 復元) への実装追随で
  ある。MUST を含む行数は300・MUST 出現数は423で編集
  前後とも不変を実測した。文面が動くため Lean 生成表は
  stale であり、再生成は統合側で確認すること (編集後
  仕様 SHA-256
  `a8492a2c8af2ad724e03ef7222da8ef21f78dca7e44d1603c3a2d75a31a1077f`)。
- `modify/modify-profile.md` の該当段落へ是正範囲を
  追記した。

## テスト結果 (分母明記、逐次実行)

- 新規 `modify/test_compiler31_k05.py`: **65/65 PASS**
  (may_leak_fns 介在文16件、ODD/EVEN 非 MayLeak 9件・
  MayLeak 維持10件・畳み込み値1件、payload ハッシュ
  5件、ソース asm ODD 5件、合流13件、twilight 2件、
  補助解析畳み込み4件。分母は本スイートのみ)。
- K05 関連回帰 (分母は各スイートのみで合算しない):
  `test_compiler30_k05.py` 52/52 (旧期待追随1件、上記)、
  `test_compiler29_k05.py` 60/60、
  `test_compiler28_k05.py` 42/42、
  `test_compiler27_k05.py` 23/23、
  `test_compiler26_k05.py` 26/26、
  `test_compiler25_k05.py` 30/30、
  `test_compiler23_k05.py` 33/33、
  `test_compiler22_k05.py` 30/30、
  `test_compiler21_k05.py` 34/34、
  `test_compiler20_k05.py` 35/35、
  `test_compiler18_k05.py` 41/41、
  `test_compiler17_k05.py` 32/32、
  `test_compiler13_k05.py` 45/45、
  `test_compiler12_k05.py` 40/40、
  `test_compiler11_k05.py` 41/41、
  `test_compiler10_k05.py` 39/39、
  `test_compiler8_k04k05.py` 41/41、
  `test_k05_round7_types.py` 41/41、
  `test_k05_round8_types.py` 50/50、
  `test_k05_round9_types.py` 48/48、
  `test_k05_round10_types.py` 56/56、
  `test_k05_modify_api.py` 110/110、
  `test_round11_k05k06.py` 45/45、
  `test_round12_k05k06.py` 45/45、
  `test_d03_shadow_modify.py` 78/78、
  `test_storage_plan.py` 39/39、
  `test_stackpeak.py` 55/55、
  `modify/test_k06_round10.py` 8/8、
  `test_k06_modify.py` 56/56、
  `test_integration.py` 23/23、`test_integration2.py`
  39/39、`test_integration3.py` 31/31、
  `test_integration4.py` 38/38、`test_integration5.py`
  75/75、`test_k05_modify_types.py` 49/49、
  `test_modify.py` 74/74。全て終了コード0。
- kit 側 (kit/patched を cwd として実行):
  `test_promotion_e09.py` 82/82、
  `test_e03_guard.py` 失敗0件、
  `test_fail7_e16.py` 132/132、
  `test_k06_round10.py` 31/31、
  `test_k06_round9.py` 17/17、
  `test_k06_round8.py` 25/25、
  `test_k06_round7.py` 34/34、
  `test_d03_e03_shadow.py` 失敗0件、
  `test_storage_accounting.py` 24/24。
  `test_fullpath2.py`・`test_fullpath3.py`・
  `test_unintegrated.py`・`test_k05_typecheck.py` は
  終了コード0で UNINTEGRATED FAIL 表示を維持。
- 受け入れ `kit/harness/acceptance.py` は
  PASS 31 / FAIL 0 / 全31件 (他スイートと合算しない)。

## K05 残FAIL (正直に残す)

- tz_* が最終値として残る経路 (ゼロ多相・存在量化。
  現裁定のまま)。
- 注釈なし素通り (後方互換のため既定受理、
  `strict_types` オプトインのみ必須化。現裁定のまま)。
- 書込み値の型が証明できない WS[] (定数・未知 RS[] 由来・
  GPV/GFV 由来・異型加算等) を含む raw が最終値として
  残る経路。
- 入口 loop 依存の単独 raw・ユーザー呼出介在の持ち越し・
  動的個数の loop/デルタ・非 exact MUL/DIV・入口/
  SROUND 下/同点の ODD/EVEN・ROUND/NROUND 由来個数の
  MayLeak 過剰近似 (上記疑い直す条件参照)。fullpath
  asm 解析の asm 無し制御介在・else-if 連鎖・when 等の
  合流未知化 (誤拒否方向)、ブロック跨ぎ丸めモード未追跡、
  動的点番号の Zone 0 計上なし。
- 既知スロットの論理同一性そのものは追跡しない
  (may-write 弱化の代償)。スタック効果が証明できない
  raw、保持上限超過等も不変。UNINTEGRATED 3件は FAIL
  表示を継続する。K05 完了とは主張しない。

## 変更ファイル

- `kit/patched/tsc.py` (丸めモード追跡と ODD/EVEN
  畳み込み、介在スカラー文跨ぎ loop 持ち越し)
- `modify/storage_plan.py` (同複写の同期、
  `analyze_raw_access` の exact 統一)
- `kit/patched/fullpath.py` (ブロック内丸めモード追跡と
  ODD/EVEN 畳み込み、合流判定・else 入口是正・
  ギャップ免除の位置明示化)
- `modify/generate.py` (非 exact MUL/DIV・ODD/EVEN
  畳み込みの exact/未知統一)
- `modify/stackpeak.py` (同上、MUL `>>6` 欠落是正)
- `modify/test_compiler31_k05.py` (新規)、
  `modify/test_compiler30_k05.py` (旧期待追随1件)
- `spec/truesharp-spec-7.1.0-rc1-draft.md` (変更履歴30)、
  `modify/modify-profile.md` (追随)
- 本報告 `reports/compiler31-residual.md`
- STATUS.md / README.md / ZIP / Lean 生成表 / `ga-lean/` は
  編集していない (統合側で追随のこと)。push もしていない。
