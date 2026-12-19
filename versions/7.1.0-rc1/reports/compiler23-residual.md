# TrueSharp 7.1.0-rc1 compiler23: K05 未知書込み最終値の縮小 (残FAIL系統)

日付: 2026-12-20 (JST)。作業場
`~/workspace/projects/truesharp/7.1.0-rc1/`。
対象は `reports/compiler22.md` の残FAILのうち K08 以外の
「K05 保持上限超過・未知書込み最終値・注釈なし素通り等」
から、未知書込み最終値の1件である。GA・完了・凍結宣言は
していない。ZIP 再梱包・push・STATUS／README 追随は統合側に
委ねる (本弾では触れていない)。仕様編集に伴い Lean 生成表は
stale であり、統合時の再生成・再裁定確認が前提である
(本弾では生成表に触れていない。K08 系統には触れていない)。
rc64 凍結版は不変である (凍結 ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
を再確認)。

## 裁定 (何が安全に閉じられるか)

優先順位 (1) の「未知書込み最終値まわりで誤拒否なし・生成
バイト不変で追跡可能にできる形」として、**WS[] を含まない
raw** を閉じた。従来 raw 文は一律「任意スロットの未知
書込み」として最終値代替・等式 epoch・選言シグネチャ・
到達定義・大域書込み集合の追跡を切っていた。しかし次の
条件を全て満たす raw は Storage スロットを一切書かず次文へ
落ちることが証明できる。

- `storage_plan.raw_bypass_reason` が None (CALL／LOOPCALL・
  JMPR／JROT／JROF・FDEF／IDEF／ENDF・DEBUG／
  GETVARIATION・未知／予約 opcode・切断 push・IF 不整合を
  含まない。生成時ガード迂回として既に TH073 で止まる形は
  証明対象に入れないため、診断の前倒し・変更は起きない)。
- IF／ELSE／EIF が厳密に対応する (ELSE 単独・ELSE 重複・
  IF 未閉は、実行が対応 EIF まで後続生成列を飛ばし得る
  ため証明対象から外す。`raw_bypass_reason` は ELSE 単独を
  検出しないため本弾で別途走査する)。
- `storage_plan.analyze_raw_access` のアクセス列に WS[] が
  1つも無い (動的スロット・条件分岐内 WS[] も含む。push
  オペランド中の 0x42 は命令として数えない)。

空・SVTCA・PUSH/POP・RS/POP・WCVTP・対応の取れた
IF/ELSE/EIF 等が該当する。CVT・点・図形状態・スタックへの
作用はスロットの単位型を変えないため、型追跡の観点では
書込み無しとして扱って誤拒否にならない。述語
`_raw_no_storage_write` (バイト列単位キャッシュ付き) と
`_is_unknown_raw` を追加し、未知書込み扱いの5箇所へ適用
した: 大域書込み走査 (`_scan_global_writes` の 'ALL')、
選言シグネチャ射影と到達定義の raw/tz 判定
(`_contains_raw_tz`)、文検証の等式 epoch 切断
(`_validate_stmts`)、最終値代替 (`_final_write_alternatives`
では状態不変)、到達定義 (`_reaching_defs` では状態不変)。
生成段・計画段には触れていないため生成バイト列は不変で
ある (下記ハッシュ参照)。`strict_types=True` の raw 拒否は
従来どおり (raw 内の単位自体は検査対象外のため)。

閉じた例 (いずれも TH104、型の合う使用は受理ガードで
確認): 条件付き WS[] 無し raw が残る最終値 (呼出前 px
アンカー付き、return 経路含む)、raw 後の確定書込み・
枝違い・ループ内 raw・戻り値、推移的呼出経由の条件付き
最終値、空 raw・PUSH/POP raw、グリフ内コピー等式の raw
跨ぎ、`prep_call` 注釈アンカー (raw 本体でも frames/int
仮引数の戻り値 CVT 格納を診断)。

保持上限 (優先順位 (2)) は拡張していない。互いに素129枝・
代替257個のプログラム形は保持上限より先に静的スタック
ピーク・入れ子の深さの上限 (TH073) に当たるため
(compiler22 実測)、上限を 256→512 へ広げても到達可能な
プログラム形は閉じず、端点×代替の作業量 (高々 65,536 →
262,144) だけが増える。総可能性 16,384 は不変のままである。

注釈なし素通り (優先順位 (3)) は縮小していない。素の lit は
直接 API では単位リテラル等も素の lit であり得るため int と
決め付けると後方互換を壊し、`prep_call` 生値境界へ注釈
アンカー無し推論型を適用することも生値境界の互換を壊す。
必須注釈化は `Program(strict_types=True)` の明示
オプトインとして既にある。

## K05 残FAIL (正直に残す)

- WS[] を含む raw (動的スロット・条件分岐内含む)・tz_* が
  最終値として残る経路は依然として制約を作らない
  (意図的受理)。型が確定する後続書込みで上書きされる場合
  だけ追跡する (compiler12 の範囲)。
- ELSE 単独等、後続生成列を飛ばし得る raw、呼出・ジャンプ・
  再定義を含む raw は証明対象外であり、未知書込みとして
  扱う (迂回命令は生成段で TH073 のまま)。
- 代替和集合として保持する上限 (端点256・代替256・総
  可能性16,384) を超える形は従来の射影弱化へ倒し、射影で
  弱めた範囲を超える分は未追跡である。プログラム形では
  先に TH073 に当たるため、本弾でも `_alts_part` の境界
  (代替257個は None) のみ固定し、プログラム形の残FAIL
  としては主張しない。
- 枝違いコピーで仮引数同士・大域同士が等式化される既存の
  過大近似は不変である。
- 注釈もアンカーも無い直接 API 単位不一致の素通り、
  `prep_call` 生値境界の注釈アンカー無し推論型の不適用、
  raw asm 内の単位対象外は不変。UNINTEGRATED 3件は
  FAIL 表示を継続する。K05 完了とは主張しない。

## 仕様・Lean

- 仕様 5.7.6.4 節へ WS[] 無し raw の証明範囲 (未知書込みと
  して扱わず等式・最終値代替・選言シグネチャ・到達定義の
  追跡を切らないこと、WS[] 入り raw・tz_* の残FAIL) を
  追随し、変更履歴 7.1.0-rc1 に項目23を追加した。MUST を
  含む行数は300・MUST 出現数は423で、本弾の編集前後とも
  不変である (編集前・編集後とも実測)。
- `modify/modify-profile.md` の該当段落 (§6.4 相当の型検査
  段落と限界項) も同範囲へ追随した。
- Lean 生成表の再生成・再裁定は統合側で行うこと
  (本弾では生成表に触れていない。並行する K08 系統との
  競合回避のため)。仕様文面が動いているため、生成表は
  stale であり、ペア集合の移動確認が前提になる。

## テスト結果 (分母明記、逐次実行)

- 新規 `modify/test_compiler23_k05.py`: **33/33 PASS**
  (証明述語5件、条件付き・確定・枝違い・ループ・戻り値・
  推移的・空/PUSH-POP raw・コピー等式・prep_call 注釈の
  閉じた形と受理ガード、残FAIL 明示6件、保持上限不変、
  生成バイト不変9件は受理ガードと兼用。分母は本スイート
  のみ)。
- 旧期待の追随 (いずれも理由コメント付き、分母不変):
  WS[] 無し raw (SVTCA) を未知書込みの代用にしていた
  残FAIL・ガード期待を TH104 期待へ改めた。
  `test_compiler8_k04k05.py` 41/41、
  `test_compiler10_k05.py` 39/39、
  `test_compiler11_k05.py` 41/41、
  `test_compiler12_k05.py` 40/40、
  `test_compiler13_k05.py` 45/45 (以上3件は生成バイト
  不変の raw_mul_px 形が TH104 になるため、型の合う
  raw_mul_fu 形へ替え、compiler23 開始時点ハッシュで
  固定)、`test_compiler21_k05.py` 34/34、
  `test_compiler22_k05.py` 30/30、
  `test_k05_round7_types.py` 41/41、
  `test_k05_round8_types.py` 50/50、
  `test_k05_round9_types.py` 48/48、
  `test_k05_round10_types.py` 56/56。
- modify 全45スイート (新規追加前) を逐次実行し、上記
  追随対象以外は全て終了コード0だった (性能スイート
  `test_compiler8_cjk_perf.py` 29/29・
  `test_compiler9_save_perf.py` 34/34、
  `test_compiler8_unintegrated.py` 31/31 で UNINTEGRATED
  3件の FAIL 行は意図どおり表示。K05 代表は
  `test_compiler17_k05.py` 32/32、
  `test_compiler18_k05.py` 41/41、
  `test_compiler20_k05.py` 35/35、
  `test_k05_modify_api.py` 110/110、
  `test_round11_k05k06.py` 45/45、
  `test_round12_k05k06.py` 45/45。いずれも分母は各
  スイートのみで合算しない。並行する他系統の変更も同じ
  作業場に入っているため、統合側の回帰を正とすること)。
  追随した11スイートは追随後に再実行し全て緑を確認した。
- 受け入れ `kit/harness/acceptance.py` は
  PASS 31 / FAIL 0 / 全31件 (他スイートと合算しない)。
- 生成バイト不変: 代表9件 (条件付き raw 最終値 funits
  使用、raw 後確定・枝違い・ループ・戻り値、空 raw 枝違い、
  PUSH/POP raw、WS[] 入り raw 残FAIL形、ELSE 単独 raw
  残FAIL形) の payload ハッシュが本弾開始時点の値と
  一致することを新規テストで固定した。生成段・計画段は
  無変更であり、型検査の受理・診断範囲だけが動いている。

## 変更ファイル

- `modify/generate.py` (`_raw_no_storage_write` /
  `_is_unknown_raw` 追加、未知書込み扱い5箇所への適用、
  関連コメント追随)
- `modify/test_compiler23_k05.py` (新規)
- `modify/test_compiler8_k04k05.py`、
  `modify/test_compiler10_k05.py`、
  `modify/test_compiler11_k05.py`、
  `modify/test_compiler12_k05.py`、
  `modify/test_compiler13_k05.py`、
  `modify/test_compiler21_k05.py`、
  `modify/test_compiler22_k05.py`、
  `modify/test_k05_round7_types.py`、
  `modify/test_k05_round8_types.py`、
  `modify/test_k05_round9_types.py`、
  `modify/test_k05_round10_types.py`
  (旧残FAIL・ガード期待を TH104 期待へ追随、理由
  コメント付き。分母不変)
- `spec/truesharp-spec-7.1.0-rc1-draft.md` (5.7.6.4・
  変更履歴23)、`modify/modify-profile.md` (追随)
- 本報告 `reports/compiler23-residual.md`
- STATUS.md / README.md / ZIP / Lean 生成表は編集して
  いない (統合側で追随のこと)。push もしていない。
