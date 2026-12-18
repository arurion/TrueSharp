# A01 semantics不一致3件の裁定・修正

対象: `kit/patched/test_a01_blind2_semantics.py` の残り3件
（curved CapHeight / curved predict / metrics既定advance）。
原本（rc64-pre6）は変更していない（`original-hashes.txt` 照合OK）。
台帳（`p0-final-ledger.md`）には触れていない。本書はGA・凍結の宣言ではない。

## 結論

| # | 不一致 | 裁定 | 誤り側 |
|---|---|---|---|
| 1 | curved CapHeight: blind2 TH004 対 fullpath受理 | 3.6.1節9項（候補辺平均Yの帯域所属）が正。帯域内の頂点のみでは所属しない | fullpath（stage4 Checker＋生成側抽出） |
| 2 | curved predict: blind2 TH068 | 軸競合ではない。単一 `StemPair.AlignToGrid` 内の構成頂点共有を、全構成頂点への主拘束として数えたことが原因。代表点のみ主拘束・非代表点はSHP追従が正 | blind2拘束モデル |
| 3 | metrics既定advance: blind2 600 対 fullpath辞書に項目なし | 5.2.2全体省略時の600が正。生成hmtx実値は修正前1024で、fullpath生成側の既定値が誤り | fullpath（metrics補完＋hmtx合成） |

修正後ハーネスは抽出36件＋predict 4件の全40件一致
（`agree=40 disagree=0 undetermined=0`）。

## 1. curved CapHeight

輪郭 `[(100,0,on),(100,700,off),(300,1400,on),(500,700,off),(500,0,on)]` では、
両曲線区間の割線は垂直候補辺（|Δx|=200 ≤ 0.25|Δy|=350）であり、
水平候補辺は底辺（平均Y=0）のみ。CapHeight基準値1400・帯域[1380,1420]内に
平均Yを持つ水平候補辺はないため、3.6.1節9項により和集合は空でTH004。
頂点(300,1400)が帯域内にあることは所属理由にならない。

fullpath側は2箇所とも「グリフ自身のymin/ymaxから±20以内の頂点」という
頂点ベース抽出だった（stage4 `Checker.resolve_chain` と fullpath
`_geo_object`）。これは所属規則だけでなく基準値も誤りで、
Baselineはy0=0、CapHeightは「輪郭あり'H'のymax、無ければhead.yMax」が正しい。

修正:

- `stage4_cases.baseline_cap_pts(contours, name, cap_ref, band=20)` を新設し、
  水平候補辺（3.6.1節1〜2項）のうち平均Yが帯域内にあるものすべての
  構成頂点和集合を返す。空ならTH004。材料側・所属輪郭・正確なY値での
  部分選択はしない。
- `Checker` に `cap_ref` を追加。fullpathは宣言グリフから
  「輪郭あり'H'のymax、無ければ宣言グリフ全体＋自動.notdef（ymax1400）の
  head.yMax」を計算してCheckerと生成側の双方へ渡す
  （輪郭項目だけあって宣言のない'H'は数えない）。
- 生成側 `_geo_object` も同じ抽出を使い、診断側と生成側の構成頂点を一致させた。
  空和集合時は生成オブジェクトなし（TH004診断が既に出ている）。

仕様文面の緊張解消（`spec/truesharp-spec-7.0.0-rc64-draft.md`）:

- 6.1節 `Baseline`/`CapHeight` の「帯域に位置する実頂点群」
  「適合する実頂点が存在しない場合はTH004」を、
  3.6.1節9項の候補辺和集合規則の明示へ置き換え、
  「帯域内に頂点が位置するだけでは所属しない」例を追記した。
  6.1節冒頭が既に「本節のセレクタ抽出は3.6.1節の正規手順に従う」と
  宣言しているため、これは規則変更ではなく下位記述の整合化である。
- 5.3節DoF算定の「該当実頂点が1つも存在しない場合はTH004」も
  「和集合が空の場合はTH004」へ揃えた。

確認: curved CapHeightはblind2/fullpathともTH004、curved Baselineは
両者とも受理（構成頂点(0,4)）。底辺が頂点のみの下端尖点輪郭でも
BaselineはTH004になることを単体確認した。

残る近似: 'H'の展開後ymax・head.yMaxは頂点ymaxで計算している
（複合'H'の展開bbox・曲線極値は未対応）。既存実装全体の近似範囲であり、
本件の不一致とは別件として残す。

## 2. curved predict（TH068）

当初の見立て「軸が違うのに競合」は正確ではなかった。
`VerticalPair.Leftmost.AlignToGrid()` 単独でもblind2はTH068を出していた。
抽出結果は Outer=(0,1,2)・Inner=(2,3,4) で頂点2を共有し、
blind2は全構成頂点を主拘束として登録していたため、
頂点2に mdap（Outer側）と mdrp（Inner側）が同一軸で重なった。

仕様では主拘束（MDAP/MDRP/MIRP）の対象は代表点のみで、
非代表点はSHP追従である（3.6.1節1項の構成頂点・代表点定義、5.3節正規形
(1)Outer代表点MDAP→(2)Outer非代表点SHP[1]→(3)Inner代表点MDRP→
(4)Inner非代表点SHP[0]）。本件ではOuter代表点0、Inner代表点2であり、
頂点2はOuter非代表点としてSHP[1]で先に移動した後、MDRPが原距離から
確定させる。距離拘束対象も参照点最終状態も変わらないため、
5.3節の重なり条項によるTH068には当たらない。
Baseline（Y軸、構成頂点(0,4)）との間にも同一軸競合はない
（3.6節: TH068は同一頂点・同一軸への異なる静的拘束）。

修正（`a01_blind2._ck_glyph_geometry`）:

- 拘束エントリに操作番号と「代表点（主拘束）かSHP追従か」を保持する。
  辺の拘束種別（mdap/mdap0/mdrp/mirp）は従来どおり保持し、
  異なる操作間では従来の競合規則を維持する
  （mdap対mdrp/mirp、mdrp対mirp、mirpトークン相違はTH068。
  mdap対mdap0はOuter.Align＋ConstrainTo統合として非競合）。
- 同一操作内では、Inner代表点がOuter非代表点に含まれる場合と
  非代表点同士の共有は正規列として受理する。
  Outer代表点がInner構成頂点に含まれる場合（代表点一致を含む）は、
  参照点そのものがMDAP後に移動するためTH068とする。
  ConstrainTo（MDAP[0]＋SHP[1]→MIRP＋SHP[0]）でも同じ判定。
- DoF算定・補間基準点の拘束述語は従来どおり全構成頂点の
  Touchを数える（cmapのキー集合は不変）。

仕様文面（5.3節重なり条項）も上記判定を明示する形へ明確化した。

確認: curved-alignはblind2受理・fullpath受理でphase列[2,2,6]一致。
代表点同士が一致する尖点輪郭（Outer=(0,3,4), Inner=(0,1,2)）では
blind2/fullpathともTH068。`StemPair.AlignToGrid`＋`Width.ConstrainTo` は
TH068のまま、`Outer.AlignToGrid`＋`Width.ConstrainTo` は受理のまま。

## 3. metrics既定advance

RECT（xmin=100, xmax=500）全体省略時のadvanceは5.2.2により
max(0, xmax + min(|xmin|,32767)) = 600。blind2 predictの600が正しい。

生成フォントhmtxを実測したところ、修正前はGID1（'A'）のadvanceが
1024だった。原因は2段重ねで、(a) fullpath `design_stage` が
明示metricsブロックのあるグリフしか補完せず辞書に項目が無く、
(b) hmtx合成側が欠落時に1024を既定値として書いていた
（1024は自動.notdefの既定値であり、通常グリフの既定値ではない）。

修正:

- `design_stage` で全宣言グリフ＋.notdefについて5.2.2の補完を行う。
  全体省略・部分省略とも同じ規則（lsb省略時xmin/空白0、
  advance省略時rsb明示ならlsb+W+rsb、輪郭ありなら
  min(65535, max(0, lsb+W+min(|lsb|,32767)))、
  空白ならコードポイント別既定0/512/2048）。
  .notdefは自動形状（x 100..924）から1024/100/100に補完され、
  `metrics(".notdef")` 明示時はその値で上書きされる。
  TH201/TH202警告は明示metrics時のみに限定した（全体省略で
  新規警告を出さないため）。TH063範囲検査は補完後値へ従来どおり適用。
- hmtx合成は補完済みmetricsのadvance/lsbをそのまま書き、
  合成側の既定advanceは撤去した。`fullfont.make` の `lsbs` 引数
  （従来未使用）と.notdef advance/lsb上書きを実装し、
  明示lsbもhmtxへ反映されるようにした。
- ハーネス側の比較を、fullpathのmetrics辞書ではなく
  生成hmtx実値（hhea.numberOfHMetrics圧縮を考慮してGID1を読む）
  との比較へ変更し、辞書値とhmtx実値の一致も同時に要求する。
  あわせてpredict拒否時に例外で落ちずDISAGREEとして数えるよう直した
  （修正前はcurved-alignでKeyErrorにより異常終了していた）。

確認: align-only/align-when/curved-alignともpred_adv=600・hmtx_adv=600、
tokens-metricsは1000/1000。単体では明示lsb=50でadvance500・hmtx(500,50)、
空白' 'で512、metrics(".notdef") advance=700でhmtx GID0=(700,100)を確認。

## 変更ファイル

- `kit/patched/stage4_cases.py` — `baseline_cap_pts` 新設、Checkerへcap_ref
- `kit/patched/fullpath.py` — CapHeight基準値の算出・配線、生成側抽出統一、
  metrics全グリフ補完、hmtx合成へ補完値受け渡し
- `kit/patched/fullfont.py` — lsbs／.notdefメトリクス上書きの実装
- `kit/patched/a01_blind2.py` — 拘束モデルの代表点/SHP追従区別
- `kit/patched/test_a01_blind2_semantics.py` — hmtx実値比較、拒否時処理
- `spec/truesharp-spec-7.0.0-rc64-draft.md` — 6.1節・5.3節の文面整合化
- `kit/results/acceptance.{md,json}` — acceptance再実行による再生成（件数不変）

## 検証結果

- `test_a01_blind2_semantics.py`: agree=40 / disagree=0 / undetermined=0
  （抽出36件＋predict 4件、全件一致）
- blind2自己テスト（`a01_blind2.py`）: 108件PASS、
  coverage 91/91、failures=[]
- acceptance（`kit/harness/acceptance.py`）:
  PASS 31 / PASS（参照モデル範囲）0 / FAIL 0（不変）
- stage4単体 T07/H04/H05/H08: PASS
- `test_fullpath2.py` / `test_fullpath3.py` / `test_geometry_typing.py` /
  `test_unintegrated.py`: exit 0
- `test_a01_blind2_compare.py`（全91件）:
  agree=87 / disagree=0 / skipped=4（exit 0、約429秒）

本件と無関係の既存不一致（今回の変更前から存在し、未修正）:

- `test_fullpath.py` は37/39 PASS。geo-composite 2件は
  compose先"B"未宣言のためTH028が正しく、期待値TH032が古い
  （`reports/a01-disagree-fix.md` に既記）。
  `test_a01_blind_compare.py` のdisagree 2件も同じ複合ケース。
