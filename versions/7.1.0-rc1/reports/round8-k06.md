# TrueSharp 7.1.0-rc1 round8 K06 報告

日付: 2026-12-19 (JST)
対象: round7 残件のうち (1) 静的 peak 算入の不均一
（式・tape フロアへの asm 残余合成、stabRelPeak フロア
未算入等）の棚卸しと均一化、(2) TH238 Continuous 中域 k
誤警告帯の係数改善可否の実測判定。
rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
不変を照合した。rc64凍結版は変更していない。
GA・完了・凍結宣言はしていない。TH238 は警告であり
完走保証とは主張しない。外部出力なし。仕様編集は
5.6.2節3項（lerp 係数・最悪 r_t・実測帯）と 5.2節
stabRelPeak 算入明記の最小限とし、MUST 出現数は
変えていない。

## (1) 静的 peak 算入の棚卸しと均一化

### 棚卸し結果（round7 時点）

| 成分 | Standalone (fullpath) | Modify |
|---|---|---|
| asm 本体 | 逐次合成で絶対深度 ✓（round7） | CFG 解析 ✓ |
| when バッチ | Phase3 出口残余へ合成 ✓（round7） | CFG 解析 ✓ |
| 式フロア | decl/assign RHS のみ・入口深度0・slot 先積み +1 なし。条件・return・Shift 変位・複合代入・式文・for 条件・fn 本体は未算入 | CFG 解析 ✓（ただし下記 fn CALL） |
| tape 初期化 | 入口深度0（prep/グリフ頭で発行されるため正しい） | CFG 解析 ✓ |
| tape アクセス | 入口深度0（残余未合成） | CFG 解析 ✓ |
| stab 本体 | **stabRelPeak 9 が未算入**（peak 1 と報告） | CFG 解析 ✓ |
| ユーザー fn CALL | fn 本体フロア自体が未算入 | **一律 peak 16**（本体が 64 でも 16、小さくても 16） |
| align/interpolate/shadow 復元/GS 復元列 | フロアなし | CFG 解析 ✓ |
| 既存グリフ命令 (Keep+Append) | 対象外（Standalone 生成のみ） | 既存部 peak は maxp へ max 合流するが、既存部出口残余→追加部の合成はなし（既存部は均衡前提） |

再現例（round7）: asm リーク249＋`x >> 3` 代入
（relPeak 64）は peak 249・TH102 なし。リーク249＋stab は
peak 249。条件式・return 式の `>>` は peak 1。

### 是正

- **Standalone**: asm ブロックごとの残余タイムラインを
  記録し、各フロアを実行時点の $d_{cur}$ へ合成する。
  Phase 3 スカラー（代入・複合代入 RHS は slot 先積み
  $1+\mathrm{relPeak}$、条件、for 条件、return、Shift
  変位、式文、fn 本体）は同一文脈で直前に現れた asm
  ブロックの残余、Phase 4 when と Phase 7 stab
  （stabRelPeak 9 を新規算入）は Phase 3 出口残余を使う。
  式がリークより前にある場合は合成しない（偽 TH102 を
  出さない）。CLEAR は合成をリセットする。tape アクセス
  フロアはアクセス出現位置の残余へ合成し、tape 初期化は
  発行位置（prep/グリフ頭・fn 入口）どおり入口深度0の
  まま理由を明記した。TH102 の位置は超過成分の位置とし、
  先行 asm の TH115 とソース順で競合させる。
  既存テスト `res-peak-256-ok` は旧フロア（+1 なし）を
  前提にしていたため、仕様5.5.1の slot 先積み式に合わせ
  nest(254)=peak256 受理・nest(255)=257 TH102 へ理由
  コメント付きで追随させた。
- **Modify**: ユーザー関数の CALL peak 一律16を廃止し、
  関数ごとの CFG peak を呼出グラフ上で固定点反復して
  呼出箇所へ合成する。`>>` 本体は peak 67、asm 残余100
  上の呼出は 167、残余190では 257 で TH073（旧: 受理され
  max_stack 過小申告）。小さい本体は 3 と過大評価も解消。
  入れ子呼出も合成される。呼出循環は既存 TH019 で止まる
  （固定点の 257 上限は防御）。

### 残る不均一（残FAILとして明記）

- Standalone の fn 本体フロアは fn 入口相対であり、
  呼出箇所の基底深度へ合成していない（呼出式フロアは
  引数評価のみ）。Modify 側は合成済みで、ここは
  プロファイル間で依然不均一である。
- Standalone の align/interpolate/shadow 復元/GS 復元列に
  フロアがなく、MayLeakAsm オペランド保護列も未モデル化。
  非ゼロ残余自体は TH115 で止まるが、peak 値・TH102
  判定はその分だけ過小であり得る。
- Modify の既存命令部出口残余→追加部の合成なし、
  共有ヘルパ peak は表値信頼（本体 CFG 未解析）。
- 静的 peak の網羅性はプローブ裏付けのみで未証明。

## (2) TH238 中域 k 誤警告帯: 係数改善は可能（実測判定）

### 機構と実測

`mod_mul_div` は重み $w \in \{r_t, k-r_t\}$ の半減ごとに
`tdiv_pos(w, 2)` を呼び、DIV 高速パスは $w > 2^{25}-1$ で
外れる。したがって高コスト段数は $\log_2 k$ に対して
連続に増え、取られる分岐数は重みのビットパターンに
依存する。実測（合成輪郭、$P=8/16$ の INSCNT 傾きから
点あたりコストを分離）で確認したこと:

- 旧式 $1600 \cdot \max(0, \mathrm{bitlen}(k)-25)$ は
  $k=2^{25}$ で跳ぶが、実測コストは連続である。これが
  中域 k 誤警告帯（最大約15%過大）の主因。
- 最悪 $r_t$ は $k/2$ ではなく $k/3$〜$0.45k$ 付近である
  （$k=10^9+7$ では $r_t=k/3$ が $r_t=k/2$ より約7%重く、
  round7 の「$r_t=0.4k$ は約1〜2%上」は最悪点を見て
  いなかった）。$r_t=k/2$ 基準で係数を下げると見逃し側に
  なるため、改善は最悪標本 $r_t$ への当てはめで行った。
- $k$ の仮数部が大きいほど重く、旧式は高仮数部で
  過小推定していた（lerp 項比 0.87）。

格子実測 $k=m \cdot 2^e$（$e=20$〜$30$、
$m \in \{1,1.25,1.5,1.75,1.99\}$、55点、
$r_t \in \{k/3,0.4k,k/2\}$ の最悪標本）で lerp 項の
推定／実測比は旧式 $0.87$〜$1.23$（平均絶対偏差
$5.6\%$）。

### 採用した係数

両プロファイル共有で
$\mathrm{lerp} = 700 + 300\,\mathrm{bitlen}(k) +
(\log_2 k > 25$ のとき
$\mathrm{round}(2050 \max(0,\log_2 k - 25.5) +
900 \{\log_2 k\})$、それ以外 0$)$ とした
（仕様5.6.2節3項へ反映）。同格子で推定／実測比は
$0.96$〜$1.10$（平均絶対偏差 $2.8\%$、
$\mathrm{bitlen}(k) \ge 26$ では $0.98$〜$1.10$）。
断片全体では誤差は概ねその半分程度になる。

境界の変化（警告開始 P）:

- $k=33{,}554{,}432$: $P=29 \to 32$。最悪標本 $r_t$ では
  $P=32$ で上限超過、$r_t=k/2$ では $P=32$ まで完走する
  （警告は最悪時刻基準であり、特定時刻の完走と両立する）。
- $k=10^9+7$: $P=20 \to 19$。$r_t=k/3$ では $P=19$ で
  上限超過、$r_t \approx k/2$ では完走する。
- $k=10$・Discrete・振幅依存・例外選択の係数は不変。

既存テストの追随（理由コメント付き）: kit round7 の
アンカー推定値と境界2条件、kit round2 と Modify round3
の $k=10^9+7$ 実測時刻を最悪標本 $t=k/3$ へ変更した。

### 残FAIL

- $r_t$ の真の最悪点は未標本であり、未標本の $r_t$・
  仮数部で数%の見逃し側誤差が残り得る。推定は stab
  断片単独で、無警告は完走保証ではない（従来どおり）。
- select=All 総命令数上限自体は未解消（TH238 は警告で
  あり完走させるものではない。UNINTEGRATED FAIL 継続）。

## テスト結果（分母明記、逐次実行）

新規:

- `kit/patched/test_k06_round8.py` **25/25 PASS**
  （式・複合代入・条件・for 条件・return・Shift 変位・
  prep の残余合成、CLEAR リセット、式が先行する場合の
  非合成、tape アクセス合成、stab フロア9と合成、
  係数単体・$2^{25}$ 連続性・仮数部 dip 上限、
  5条件の実測傾き対推定傾き比 0.95〜1.08）。
- `modify/test_k06_round8.py` **10/10 PASS**
  （推定式 fullpath 同値、fn peak 67・残余合成167・
  257 TH073・小本体3・入れ子合成・循環 TH019・
  ソース経路 peak 67）。

関連回帰（逐次実行、すべて終了コード0）:

- kit: test_k06_round7 33/33、test_k06_round2 36/36、
  test_k06_when 71/71、test_k06_stab 64/64、
  test_fullpath 39/39（上記 res-peak 追随後）、
  test_fullpath2 50/50、test_fullpath3 43/43、
  test_k05_typecheck 154/154、test_unintegrated
  （FAIL行3件表示継続）。
- modify: test_k06_round7 16/16、test_k06_round3、
  test_k06_modify、test_k06_when_modify、
  test_stackpeak 55/55、test_integration2 39/39、
  test_integration3、test_round6_k06、test_modify 74/74
  （件数表示のないものは終了コード0のみ確認）。

## 残FAIL・統合待ち

- select=All 総命令数上限自体は未解消（TH238 は警告で
  あり完走保証でない。UNINTEGRATED FAIL 継続）。
  未標本 $r_t$ での数%の見逃し側誤差。
- 静的 peak の残不均一: Standalone fn 呼出基底未合成、
  align/interpolate/shadow/GS 復元フロアなし、
  MayLeakAsm 保護列未モデル化、Modify 既存部残余未合成、
  ヘルパ peak 表値信頼。網羅性は未証明。
- fontTools 読み戻し制限、保持した輪郭数0埋め込み命令の
  実行・往復保証なし等、従来 K06 残FAIL は不変。
- 仕様編集に伴う Lean 生成表の再生成・再裁定・本体 sync、
  STATUS.md 追随、ZIP 再梱包、リポジトリ取り込みは
  並行作業との競合回避のため本担当では行っていない。
  統合時に実施すること。
- K06 完了・GA・凍結とは主張しない。
