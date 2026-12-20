# コンパイラ第四十二弾 統合報告（2026-12-20）

K05残FAIL縮小（系統A）とK08共有なし同一節・行距離35–60層の
全件裁定（系統B）を統合した。GA・凍結・完了宣言ではない。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示を維持）。
rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を照合した。

## 系統A（`reports/compiler44-residual.md`）

- 区間演算の片側端点を完成させた（区間規則3複写:
  `kit/patched/fullpath.py` / `kit/patched/tsc.py` /
  `modify/storage_plan.py`）。未証明端は「超えられない
  int32極値」として巻き戻り・中間積の検査にだけ使い、
  極値自体は端点として主張しない（`MPPEM`そのものの
  上界は残FAILのまま、入口・測定値の仮定追加なし）。
- 是正前の安全側でない受理（twilight計上0）:
  `MAX(5-MPPEM,0)`、`MAX(MIN(MPPEM,5)+MIN(MPS,0),0)`、
  `MIN(MIN(MPPEM,1)*MPPEM,5)`の`ABS`をZone0点とするGC
  （点最大5）、`MIN(MPPEM,5)/MAX(MPPEM,1)` GC（点最大
  320）。SRP1・DELTAP・BYTE・Modify経路も同様。是正後は
  計上6/6/6/321、Modify `MAX(100-MPPEM,0)`は要求101。
  `MAX(5-MPPEM,5)=5`等の単点個数のTH115/MayLeak誤拒否も
  解消した。
- 新規`modify/test_compiler44_k05.py` 54/54、旧期待追随
  0件。生成バイト変化は片側端点でZone0要求が正になる形の
  `maxTwilightPoints`（+チェックサム）、単点個数で
  受理化する形、raw個数確定でMayLeak保護列が外れる形に
  限定。分類不変形はcompiler40/41ピン4件でハッシュ一致。
- 仕様は変更履歴43追記のみ、条項新設なし、MUST行300・
  出現423不変。編集後仕様SHA-256
  `8cc7d0061ca5c6c34da40f4f7291fc2db8ae67d941f5e49d7276269c025a2102`。
  `modify/modify-profile.md`へ追随文を追加。
- 残FAIL: MPS/GETINFO/GC/MD/RS/RCVT由来とMPPEMそのもの
  の動的点番号、暗黙極値の大きさに依存する端、
  巻き戻り・中間積溢れ排除不能のADD/SUB/MUL、被除数
  未証明DIV・符号未証明除数、証明できないRP間接参照、
  上界65,534超の頭打ち分、単独raw入口依存・入口未証明
  経路、SROUND下/同点ODD・EVEN、ROUND/NROUND個数、
  tz_*最終値、注釈なし素通り（意図的維持）、型証明不能
  WS[]、保持上限超過、UNINTEGRATED 3件。

## 系統B（`reports/compiler44-k08.md`）

- 共有なし同一節・距離35以上（主587／曖昧86）から
  行距離35–60層 主334／曖昧74（計408ペア）を選定し
  全件裁定した（主C1/D333、曖昧C1/D73、確定矛盾0件は
  このスライス内のみ、義務矛盾不在は未証明）。根拠名指し
  機械照合欠落0、分割算術（主宇宙58,500・曖昧宇宙
  16,080、距離35–60＋距離61以上＝前弾残余587/86等）と
  compiler22分割カテゴリとのペア単位一致（順序含む）、
  マスク述語と`shares_no_token`の両宇宙等価性（不一致0）を
  機械検証した。
- 生成器へ取り込み済み（`share_nothing_near_analysis`
  拡張、生成時assert付き、Lean述語・ペア表334/74・
  非空虚性定理追加）。新規`ga-lean/test_compiler44_k08.py`
  18/18。系統Aの仕様編集でハッシュが移動したため現行
  仕様で生成表を再生成・syncし、条項527・曖昧70・
  全ペア集合は不変（差分は仕様ハッシュ行のみ）、
  生成器2件・syncの`--check` PASSを統合時点でも
  再確認した。lean_splitのmain_sha256ピンは実測値へ
  追随（期待緩和なし）。
- semantic71単体（10,404行）のLeanコンパイルは
  timeout 60秒で未完了・成功未確認。主Lean全体
  単一ファイルも未実施、義務矛盾不在は未証明。
- 残る未裁定層: 共有なし同一節・距離61以上
  主253／曖昧12、共有なし異節 主46,086／曖昧12,741、
  素のマーカーなし義務、マーク付き曖昧形式の独立義務
  ペアリング、may/shouldペアリング、df境界依存
  （既存スライス）。

## 統合回帰

- 統合回帰は`logs/compiler44-integration-regression.log`
  （前弾88スイート＋新規2スイート＝90スイート逐次、
  全てexit 0）。受け入れは PASS 31 / FAIL 0 / 全31件
  （分母は31件のみ、他スイートと合算しない）。
  UNINTEGRATEDのFAIL表示は維持されている。

## 残FAIL

- UNINTEGRATED 3件、K04性能保証なし・他書体未測定・
  臨界集合完全性未証明、K05 tz_*最終値・注釈なし素通り・
  型証明不能WS[]・入口未証明経路等のMayLeak過剰近似・
  区間の証明できない動的点番号/RP間接参照のZone0計上・
  保持上限超過等、K06総命令数上限、
  K08義務矛盾不在未証明・未裁定層・df境界依存、
  semantic71現行版Leanコンパイル未確認・Lean全体未完、
  CFF/TTC/可変フォント未対応、serif系TH067、
  DSIG暗号検証なし、Python 3.10/3.11未検証、
  ライセンス未宣言。rc64凍結版は不変。
