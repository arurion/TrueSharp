# 正規Storage会計と生成割当の一致（TH101二重計上回避の解消）

2026-12-17。参照モデル範囲。GA・凍結宣言ではない。
受け入れ見出し（PASS 24 / 参照モデル範囲 7 / FAIL 0 / 全31件）は不変で、
本件のケースは見出しへ加算しない。原本3ファイルのハッシュ不変を確認済み。

## 問題（修正前）

`kit/patched/fullpath.py` の正規会計と生成割当が別々に数えられており、
生成側から `TH101` を出すと二重計上になるため意図的に出していなかった
（`_generated_accounting` の旧コメント、`UNINTEGRATED` 項目）。

実測例（修正前）:

| 入力 | 正規 `storage` | 生成 `generated_storage` | 診断 |
|---|---:|---:|---|
| `tape<int, 65534> a;` | 65535（上限ちょうど） | 65653 | なし（生成は上限超過なのに無診断） |
| prep変数+Align | 2 | 120 | なし |
| `f(a,b)=a/b` を prep から呼ぶ | 4 | 123 | なし |

乖離要因: 未参照ヘルパ119スロットを生成側が常時確保・出力、参照ヘルパ
フレームを正規側が未計上、グリフ一時領域を正規は最大・生成は合計、
関数フレームを正規は呼出連鎖最大・生成は全関数合計（dead関数のtape含む）、
呼出引数spill scratch・stab変数を正規が未計上、shadowを生成が未確保、
`generated_storage` が最大スロット番号（予約0含む総数より1小さい）。

## 修正

単一の正規割当計画（`Compiler._allocation_plan`）を生成前に作り、
`TH101` 判定と生成割当の両方が同じ計画を消費する。

- 領域順は仕様書ドラフト §5.2: 予約0 → prep大域 → prep scratch+shadow →
  大域tape → グリフ共有一時領域（全グリフ最大、同一ベースへ重ねる）→
  統合フレーム空間。
- フレーム空間: 到達可能なユーザー関数と**参照された**共有ヘルパのみ。
  各フレームのオフセットは呼出元連鎖の最長路（干渉割当）。同時に生きる
  フレームは重ならず、兄弟呼出は共有する。ヘルパ依存閉包
  （signed_tdiv→tdiv_pos 等）込み。
- scratch: 多引数呼出の引数spillを文脈ごとのプールで確保し、需要量
  （ネスト呼出で同時に生きるspill数）をASTから数えて計画へ入れる。
  評価中の式自身のspillは未確保として数える（需要式と生成の深度管理を一致）。
- stab変数（基礎14 + Continuous時フィールド変数）をグリフ一時領域へ計上。
  shadowは asm がある場合 prep大域数ぶん確保。
- dead関数は割当・出力しない。未参照ヘルパは出力も計上もしない
  （tzヘルパは長さ17以上のtapeがある場合のみ出力、スロット0）。
- ヘルパは計画フレーム位置へ再配置して出力（FID不変、`s_mmd_rem`
  絶対参照も書換え）。スロット番号32768超でも壊れないよう
  `vthelpers.py` のスロットpushを PushConst32 化（32767以下では
  従来と同一バイト列。ヘルパサイズ監査12行は不変）。
- `generated_storage` は予約0を含むスロット総数に定義を統一。
  計画外割当は `unplanned_slots` に記録され `storage_match=False` になる
  （黙って吸収しない）。`maxp.maxStorage` はこの総数。
- `TH101` は計画総量で一度だけ判定する。二重計上回避のための
  「生成側では判定しない」特例は削除した。

## 境界確認（`kit/patched/test_storage_accounting.py`、24/24 PASS）

| ケース | 結果 |
|---|---|
| tape 65534（総量65535） | 受理、`storage=generated_storage=65535`、`storage_match=True` |
| tape 65534 + prep変数（総量65536） | `TH101` のみ、総量65536を報告 |
| tape 65533 + prep変数（総量65535） | 受理、一致、`maxp.maxStorage=65535` |
| tape 65516 + prep除算（ヘルパ17含み総量65535） | 受理、一致。参照ヘルパは signed_tdiv/tdiv_pos のみ |
| tape 65517 + prep除算（総量65536） | `TH101` のみ |
| 未参照ヘルパ | `helper_slots=0`、fpgm空、総量1で一致 |
| グリフ2件 tape 500/300 | 一時領域500（合計800でない）、総量501で一致 |
| 兄弟関数（引数10×2） | フレーム10（共有） |
| 連鎖関数 f→g（引数10） | フレーム29（f: 引数10+spill9、g: 10） |
| ネスト多引数 `f(g(1,2,3),h(4,5))` | prep scratch 2を計上、一致 |
| asmあり prep変数2 | shadow 2を計上、総量5で一致 |
| stab Continuous | グリフ一時領域30（基礎14+フィールド16）、一致 |
| dead関数 tape 60000 | 割当なし、総量2で受理 |
| 再配置ヘルパ除算 | FreeType両ビルドで座標一致 |

## 回帰

- `test_storage_accounting.py` 24/24、`test_fullpath.py` 39/39、
  `test_fullpath2.py` 50/50、`test_fullpath3.py` 43/43
  （未参照ヘルパ計上を前提にした旧期待2件は新意味へ更新）、
  `test_refparser.py` 133/133、`e01_e10_cases.py` 40/40、
  `d_i_tightening.py` 35/35、`helper_size_audit.py` 12行0 FAIL。
- 受け入れハーネス単独実行: PASS 24 / 参照モデル範囲 7 / FAIL 0 / 全31件。
- Modify: `test_modify.py` 74/74、`test_integration.py` 23/23、
  `test_integration2.py` 39/39、`test_integration3.py` 31/31。
- 原本3ファイル SHA-256 は `reports/original-hashes.txt` と一致。

## 残るFAIL・未検証

- asm の `WS[]` 絶対スロット書込みは計画に含まれない（shadow確保のみで、
  退避・復元バイトコード生成は未実装）。`UNINTEGRATED` に明記。
- Modify Profile の `BaseStorage` オフセット付き計画は未接続
  （Modify側は従来の逐次割当。境界一致はStandalone計画のみ）。
- 既に致命診断があるプログラムでは計画を作らず旧式で総量を報告する
  （棄却済み入力の総量表示のみ。受理判定には影響しない）。
- ローカル変数の生存区間による再利用（宣言順・liveness着色）は
  フレーム干渉・グリフ重ね・scratchプール以外は行っていない。
  同名シャドウイングは1スロット共有のまま。
- ヘルパ再配置は `vthelpers` のスロット辞書を一時的に書き換える方式で、
  同一プロセス内並行生成では競合しうる（テストは逐次実行）。
- 参照モデル範囲であり、完全な型検査・全診断・他ラスタライザの
  保証ではない。P0台帳の分類は本件では昇格させていない。
