# TrueSharp 7.1.0-rc1 compiler25: K05 WS[] 入り raw 最終値の縮小 (残FAIL系統)

日付: 2026-12-20 (JST)。作業場
`~/workspace/projects/truesharp/7.1.0-rc1/`。
対象は compiler24 残FAILの「K05 WS[]入りraw・tz_*最終値・
保持上限超過・注釈なし素通り等」のうち WS[] 入り raw と
tz_* である。GA・完了・凍結宣言はしていない。ZIP 再梱包・
push・STATUS／README 追随は統合側に委ねる (本弾では触れて
いない)。仕様編集に伴い Lean 生成表は stale であり、統合時
の再生成・再裁定確認が前提である (本弾では生成表に触れて
いない)。rc64 凍結版は不変である (凍結 ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
を再確認)。

## 裁定 (何が安全に閉じられるか)

既知 WS[] スロットの論理同一性 (どの大域・仮引数・局所・
tape 要素を書くか) は、型検証が割当計画より前であるため
型検証時点では決まらない。絶対スロット番号の対応は
BaseStorage (フォント依存)・shadow サイズ s の不動点・
scratch 需要・フレーム干渉割当に依存する。実測でも、同じ
プログラム形でスロット153が DejaVu (BaseStorage=153) では
大域 g そのものであり、スロット0〜152は既存スロットとして
TH116、154は shadow、155〜157は文脈非所有、158〜159は
仮引数フレーム、160以上は範囲外であった。同一性を決め
付ける追跡は割当が変わるフォント・プログラムで誤拒否に
なるため採らない。

代わりに sound な弱化として、**書込み値の型由来が証明
できる WS[] 入り raw を型付き may-write 代替**として追跡
した。解析器 `_raw_may_write` (バイト列単位キャッシュ付き)
は抽象スタック (定数値・型) を追跡し、次の条件を全て満たす
場合に (書込み値型集合, スロット集合) を返す。スロット
集合は既知番号と動的スロット (None) を記録するが、型追跡
では同一性を使わない。

- `storage_plan.raw_bypass_reason` が None (CALL／LOOPCALL・
  ジャンプ・FDEF／IDEF／ENDF・DEBUG／GETVARIATION・未知／
  予約 opcode・切断 push・IF 不整合なし)。
- IF／ELSE／EIF が厳密に対応し、分岐合流でスタック深度が
  一致する (要素は定数・型とも一致する場合だけ保持)。
- 入口スタックへの underflow が無く、loop 個数依存命令
  (SHP／SHPIX／IP／ALIGNRP／FLIPPT／DELTAP／DELTAC) が
  無い。固定効果 opcode の表は stackpeak._EFFECT と同じ値。
- 全 WS[] の書込み値型が証明できる: MPPEM／MPS／DEPTH は
  int、RCVT は px、比較・論理・ODD／EVEN／NOT は bool、
  加減算・MIN／MAX は同型同士または型付き値と定数、乗算は
  int 型または定数のスカラー倍、除算は int 型または定数の
  除数、NEG／ABS／FLOOR／CEILING／ROUND／NROUND は型保存。
  DUP／SWAP／ROLL／CINDEX／MINDEX／CLEAR の由来も追跡する。
- 常時 TH116 になる既知スロット (0 以下・65535 超) への
  WS[] と範囲外既知 RS[] は、計画段の TH116 を型診断で
  前倒ししないため追跡対象から外す (スロット0形は従来
  どおり TH116 になることをテストで固定)。

適用は2箇所である。最終値代替 (`_final_write_alternatives`)
では入力代替と ('fixed', 型) 代替の和集合、到達定義
(`_reaching_defs`／`_def_alt_part`) では従来定義と
('rawdef', キー, 型集合) 定義の和集合とする。動的スロット
WS[] は生成時ガードで許可区間外が no-op になるため、書か
ない代替を含むこの和集合で sound である。条件分岐内の
WS[]・複数 WS[] も和集合に含まれる。等式 epoch 切断・
大域書込み集合 'ALL'・選言シグネチャ射影の除外は従来
どおり保守的に保った (弱化方向のみ)。生成段・計画段には
触れていないため生成バイト列は不変である (下記ハッシュ)。

閉じた例 (いずれも TH104、型の合う使用は受理ガードで
確認): 条件付き既知スロット WS[] (int／px／bool 書込み)・
動的スロット WS[]・複数 WS[] が残る最終値 (呼出前 px
アンカー付き)、確定書込み後の WS[]、WS[] 後の確定書込み
(到達定義で仮引数上書き代替)、raw 内条件 WS[]、ループ内
WS[]、推移的呼出経由、WS[] 後の戻り値。

tz_* は閉じていない。tz_j はカーソル先から連続スロットを
0 で書き換えるが、書込み値 0 はゼロ多相で自由型であり、
int と決め付けると正当な単位ゼロ書込み (例: frames の
大域を 0 に戻して frames として使う形) を誤って弾く。
カーソル範囲と論理スロットの対応も割当計画依存である。
したがって tz_* が最終値として残る経路は、ゼロ多相の
和集合意味論では制約を作れない残FAILとして残す
(条件付き tz_* 最終値の受理とバイト不変をテストで固定)。

## K05 残FAIL (正直に残す)

- 書込み値の型が証明できない WS[] (定数・RS[] 由来・
  GC／MD／GETINFO 由来・異型加算等。定数 0 はゼロ多相で
  自由型) を含む raw が最終値として残る経路は依然として
  制約を作らない (意図的受理)。
- 既知スロットの論理同一性そのものは追跡しない。書込み先
  が当該大域か否かは決め付けないため、型の合う代替が
  1つでも残れば受理する (may-write 弱化の代償)。正確な
  同一性追跡には計画段情報の型検証への持込みが必要で、
  診断順序 (型は計画・生成の前) との裁定を要するため
  本弾では行っていない。
- スタック効果が証明できない raw (underflow・合流深度
  不一致・loop 個数依存命令)、ELSE 単独等後続生成列を
  飛ばし得る raw、呼出・ジャンプ・再定義を含む raw は
  証明対象外であり、未知書込みとして扱う。
- tz_* が最終値として残る経路 (上記ゼロ多相の理由)。
- 等式 epoch・選言シグネチャ射影は型付き may-write raw
  でも従来どおり切る／除外する。
- 代替和集合の保持上限 (端点256・代替256・総可能性
  16,384) 超過、注釈なし素通り、prep_call 生値境界の
  注釈アンカー無し推論型、raw asm 内の単位対象外は不変。
  UNINTEGRATED 3件は FAIL 表示を継続する。K05 完了とは
  主張しない。

## 仕様・Lean

- 仕様 5.7.6.4 節へ型付き may-write 代替の証明範囲
  (同一性を決め付けない弱化であること、動的スロット・
  条件内 WS[] の和集合、書込み値型が証明できない raw・
  tz_* の残FAIL、常時 TH116 スロットの対象外) を追随し、
  限界項と変更履歴 7.1.0-rc1 項目24を追加した。MUST を
  含む行数は300・MUST 出現数は423で、本弾の編集前後とも
  不変である (編集前・編集後とも実測)。
- `modify/modify-profile.md` の該当段落も同範囲へ追随した。
- Lean 生成表の再生成・再裁定は統合側で行うこと
  (本弾では生成表に触れていない)。仕様文面が動いている
  ため生成表は stale であり、ペア集合の移動確認が前提に
  なる。

## テスト結果 (分母明記、逐次実行)

- 新規 `modify/test_compiler25_k05.py`: **30/30 PASS**
  (解析器6件、条件付き・確定前後・raw内条件・ループ・
  推移的・戻り値の閉じた形と受理ガード、残FAIL 明示と
  TH116 診断不変、生成バイト不変11件は受理ガードと兼用。
  分母は本スイートのみ)。
- K05 関連回帰 (いずれも分母は各スイートのみで合算
  しない): `test_compiler23_k05.py` 33/33、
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
  `test_storage_plan.py` 39/39。全て終了コード0で、旧期待
  の追随は不要だった。
- 受け入れ `kit/harness/acceptance.py` は
  PASS 31 / FAIL 0 / 全31件 (他スイートと合算しない)。
- 生成バイト不変: 代表11件 (条件付き int／px／動的 WS
  最終値の型適合使用、確定書込み前後、ループ内、推移的、
  戻り値、定数値 WS・RS 由来 WS・tz_* の残FAIL形) の
  payload ハッシュが本弾開始時点の値と一致することを
  新規テストで固定した。生成段・計画段は無変更であり、
  型検査の受理・診断範囲だけが動いている。

## 変更ファイル

- `modify/generate.py` (`_raw_may_write` 解析器と固定効果
  表の追加、最終値代替・到達定義・到達定義 part への適用、
  関連コメント追随)
- `modify/test_compiler25_k05.py` (新規)
- `spec/truesharp-spec-7.1.0-rc1-draft.md` (5.7.6.4・
  限界項・変更履歴24)、`modify/modify-profile.md` (追随)
- 本報告 `reports/compiler25-residual.md`
- STATUS.md / README.md / ZIP / Lean 生成表は編集して
  いない (統合側で追随のこと)。push もしていない。
