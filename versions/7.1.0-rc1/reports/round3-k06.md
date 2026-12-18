# K06 round3: Modify TH238 実装と実コスト係数検証（7.1.0-rc1）

日付: 2026-12-18
対象: round2 残FAIL「Modify直接APIではTH238なし、推定係数は
Standalone基準でModify実コスト未測定」。
rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
は不変を確認した。GA・完了・凍結の宣言はしていない。
K06完了とも主張しない（残FAILは末尾）。外部出力なし。

## 結論

- Modify 経路（直接 `generate.Program` API・ソース経路とも）に
  TH238 `StabAllInstructionCapRisk` を実装した。グリフごとに
  1件、警告であり生成は続行する。致命診断時は例外で生成自体が
  止まるため警告は残らない（仕様7.1の抑制規則と整合）。
- ただし警告を足すだけでは到達不能だった（下記発見）。
  Modify の select=All 生成を仕様5.6.2(3) の16倍アンロール
  ループ＋共有ヘルパ形へ揃えた上で、Standalone と同一の
  固定係数で判定する。係数は Modify 実生成の INSCNT 実測で
  検証し、約1%以内で一致したため**係数調整は不要**と判断し、
  仕様には「両プロファイルで係数共有・Modify実測検証済み」を
  明記した（5.6.2節3項・冒頭ステータス）。

## 発見: 旧Modify生成はTH238到達前にコード量で死んでいた

旧 `modify/generate.py` の select=All は RNG進行
（Schrage算術）と変位式を頂点ごとにインライン展開していた。
合成輪郭（矩形分割、Replace、直接API）＋ `ftruncnt` INSCNT
実測（旧生成、P=4/12/20 の傾き）:

| 条件 | 実行命令/点 | コード量/点 |
|---|---|---|
| Discrete 振幅32 | 約9,650 | 約1,068B |
| Discrete 振幅0 | 約4,542 | 約534B |
| Discrete 巨大振幅 | 約7,258 | 約1,058B |
| Continuous k=10 r=5 | 約23,264 | 約2,144B |
| Continuous k=10^9+7 r≈k/2 | 約55,492 | 約2,170B |

帰結: Discrete P≧31 / Continuous P≧15 で glyph命令長が
32,767B を超え、fontTools の符号付き pack が未捕捉
`struct.error` でクラッシュした（診断ですらなかった）。
65,535B（TH111）到達は Discrete P≈62 相当で、総命令数上限
（Discrete P≈104 相当）より先にコード量が binding constraint
だった。つまり旧生成のまま TH238 を実装しても、警告が発火
する前にクラッシュ／TH111 で死ぬ到達不能な警告になる。
また仕様5.6.2(3) は16倍アンロール＋共有ヘルパ使用を MUST と
しており、旧Modify生成はその規範形からも逸脱していた。

## 実装

`modify/generate.py`:

1. `stab_all_estimate()` を追加。係数は仕様5.6.2(3) 固定値
   （軸・フィールドあたり通常3,650／振幅0・巨大2,450、
   lerp32 `700+300·bitlen(k)+1600·max(0,bitlen(k)-25)`、
   基礎5,600/フィールド、例外区間20/区間/点）と同一で、
   `fullpath.stab_all_estimate` と同値であることをテストで
   照合する（mask は Modify 側 None/0/1）。
2. `_stab_code_inner`: 例外を (振幅,マスク) の連続run区間へ
   まとめ、select=All かつ推定 > 1,000,000 で `TH238` を
   warnings へ1件追加。ソース経路では fullpath 検証段の
   TH238 と生成段分が既存の多重集合最大合流で相殺され、
   二重警告にならないことを実測確認した（P140で1件）。
3. select=All 生成を16倍アンロールループ化（fullpath
   `_stab_fragment` と同形）: 例外振幅・マスクはループ内で
   区間比較により選択、Continuous k≧2 は並行RNG
   （`__x`=D_s、`__x1`=D_{s+1}）＋ r_t=0 分岐付き lerp32、
   端数ガードで P 超過頂点は乱数を消費しない。変数は固定部
   16スロットちょうど（確保は一律20のまま）。
4. RNG進行を全モードで共有ヘルパ `schrage` 呼出へ変更
   （RandomSinglePoint も含む。意味論は同一遷移）。
   `_program_helpers` の stab 依存閉包へ `schrage` を追加し、
   必要ヘルパ検査にも入れた。変位は動的振幅形
   （`disp_assign`、巨大振幅ガードは論理 or で bitop を
   呼ばない。round2 の教訓を Modify 側にも適用）。

副作用: stab を使う Modify フォントのヘルパ集合に `schrage`
が増え、FDEF番号・Storageフレーム配置・生成バイト列が変わる
（7.1未凍結ドラフト内の変更。意味論・変位場は不変で、
モデル照合テストで確認）。コード量は P によらず一定
（Discrete 5,367B、Continuous 10,538B。いずれも geo IUP
7B込み、例外区間数には依存する）。

## Modify実コスト測定（新生成、係数検証）

合成輪郭・Replace・直接API、ホスト時刻は prep 末尾 WS[] で
注入、INSCNT は glyf 範囲（geo IUP 7命令込み）:

| 条件 | P | INSCNT実測 | 推定 | 比 | TH238 / err |
|---|---|---|---|---|---|
| Discrete 振幅32 | 136 | 988,366 | 998,400 | 0.990 | なし / 0 |
| Discrete 振幅32 | 140 | 1,000,001（打切） | 1,027,600 | — | あり / 139 |
| Continuous k=10 r=5 | 52 | 962,847 | 968,000 | 0.995 | なし / 0 |
| Continuous k=10 r=5 | 56 | 打切 | 1,041,600 | — | あり / 139 |
| Continuous k=10^9+7 r≈k/2 | 16 | 816,792 | 811,200 | 1.007 | なし / 0 |
| Continuous k=10^9+7 r≈k/2 | 20 | 打切 | 1,011,200 | — | あり / 139 |
| Discrete 振幅0 | 200 | 985,442 | 985,600 | 1.000 | なし / 0 |
| Discrete 振幅0 | 212 | 打切 | 1,044,400 | — | あり / 139 |
| Discrete 巨大振幅 | 200 | 974,242 | 985,600 | 0.988 | なし / 0 |
| Continuous k=2 r=1 | 52 | 897,253 | 905,600 | 0.991 | なし / 0 |
| Continuous k=100000 r=50000 | 20 | 530,111 | 535,200 | 0.990 | なし / 0 |
| Discrete 例外全点128（default0） | 100 | 731,014 | 737,600 | 0.991 | なし / 0 |
| Discrete 例外Xマスク128（default0） | 100 | 614,353 | 617,600 | 0.995 | なし / 0 |
| Discrete 例外10区間（default32） | 100 | 736,658 | 755,600 | 0.975 | なし / 0 |

err は FreeType 両ビルド（ftrun / ftrun2121）で対応を確認。
境界は Standalone 実測（Discrete 138、Continuous r=5 で54、
k=10^9+7 で19）と整合する。例外区間が多い場合は選択比較の
実コストが推定20/区間/点よりやや安く、推定は安全側
（早めに警告）に寄る。係数調整は行わない。

## 仕様反映

`spec/truesharp-spec-7.1.0-rc1-draft.md` 5.6.2節3項 TH238
箇条へ追記: 本項は Modify Profile にも同一適用（MUST）、
Modify 生成も16倍アンロール＋共有ヘルパ形、ソース経路・
直接APIともグリフごと1件、Modify推定は既存ヒント命令を
含めない（無警告でも既存分で超過し得る）、係数は Modify
実測で検証済み（数値明記）、両プロファイルで係数共有し
プロファイル別表は持たない。冒頭ステータスの変更一覧にも
同趣旨を追記した。

## テスト・回帰

新規 `modify/test_k06_round3.py`: **41/41 PASS**
（推定式の fullpath 同値、TH238境界11条件×両FreeType
err対応、無警告時の推定近接5%以内、コード量O(1)・確保20・
schrage含む、変位場モデル一致7条件×両ビルド（例外マスク・
負振幅・巨大振幅±・振幅0例外・k=1 t=2^31-1・端数ガード）、
グリフごと発火、致命時抑制、ソース経路の単一警告）。

関連回帰（逐次実行、すべて終了コード0）:
modify/test_k06_modify 56/56、test_k06_when_modify 32/32、
test_storage_plan 39/39、test_stackpeak 55/55、
test_modify 74/74、test_integration 23/23、
test_integration2 39/39、test_integration3 31/31、
test_integration4 38/38、test_integration5 75/75、
test_k05_modify_api 110/110、test_gs_errata fails=0、
test_d03_shadow_modify 78/78、
kit/test_k06_round2 36/36、kit/test_k06_stab 64/64。
UNINTEGRATED 3件の FAIL 行は表示継続（成功扱いにしていない）。

## 残FAIL・未完

- select=All の上限超過時の完走自体は依然できない
  （UNINTEGRATED に FAIL 表示のまま。TH238は警告であり
  完走させるものではない）。Modify でも同じ。
- 推定は stab断片単独で、既存ヒント（Keep+Append保持部）・
  整列・when・compute・IUP は含まない。無警告は完走保証では
  なく、境界付近の誤警告・見逃しもあり得る（推定誤差約1〜
  2.5%）。診断位置は Modify では警告コードのみで位置情報なし
  （Standalone の pos=0 と同水準の限界）。
- glyph命令長 32,768〜65,535B の Modify 表合成は依然
  fontTools の符号付き pack 制限で未捕捉例外になり得る
  （stab は O(1) 化で到達しなくなったが、when多重・asm等
  他経路では残る。UNINTEGRATED「Modify表合成」の範囲で、
  本ラウンドでは未修正）。
- RandomSinglePoint の変位式は定数振幅形のまま
  （実行O(1)・例外点数依存のコード量。意味論はモデル一致
  確認済みだが、例外が極端に多い場合のコード量上限は
  未測定）。
- v40インタプリタ、ppem変更時のstab座標は未検証
  （従来どおり）。既存UNINTEGRATED 3件はFAIL表示のまま。

K06は本ラウンドで「Modify TH238＋生成の規範形化＋係数の
Modify実測検証」を実装したが、完了とは主張しない。
