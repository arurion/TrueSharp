# compiler131 系統E 報告（実バグ修正）

beta2 保守モード。系統B報告 `reports/compiler131-examples-b.md`
申し送り2件を実測検証し、どちらも仕様違反の実バグと確認して
最小修正した。版番号は上げていない。GA・凍結・完了宣言では
ない。仕様・STATUS・LIMITATIONS・MANIFEST.in・setup.py は
触っていない（新規テストは既存の compiler131 系テストと同様
梱包対象外のため追随不要。`fullfont.py`／`fullpath.py` は
既に梱包対象）。

## 再現（修正前実測）

### (a) compose が複合レコードにならない（仕様5.5.6）

系統Bの最小再現どおり、輪郭入力なしでは `C` が
`isComposite()=False`・1輪郭4頂点のプレースホルダ矩形
（hmtx 1000/100、オフセット500未反映）。`--outline-json` で
`A`＋`acute`→`Aacute` を与えると `Aacute` は輪郭数0の空
グリフで advance は空白既定の2048。さらに複合内の純粋
`compute` は輪郭入力ありでは黙って消えていた（直接輪郭が
空のため命令生成自体がスキップされていた）。

### (b) space/acute 等が cmap に入らない（仕様5.2.5(3)）

`standalone-H`＋`outline-H.json` の cmap は Format 4／12 とも
`{72:'H'}` のみで `space` の U+0020 が無かった。切り分けの
結果、空白だけの問題ではなく AGL バインド全般が欠落して
いた: `acute`（U+00B4）・`Aacute`（U+00C1）・`Alpha`
（U+0391）等いずれも未登録で、登録されるのは字面どおりの
単一文字名だけだった。逆に字面の単一文字 `U+FFFF` は
センチネル規則（5.2.5(3) MUST NOT）に反して Format 12 に
入っており、エスケープ書きの単一文字名（`"\u{3042}"`）は
未登録だった。

## 原因

どちらも Standalone 合成の入口にあった。検証側
（TH040 重複マッピング、空白 advance 既定、compose グラフ・
maxp 平坦化計数）は既に AGL／展開後形状を見ていたが、
合成側がそれを使っていなかった。

- `fullpath._synthesize_tables` が codepoint として
  `ord(name) if len(name)==1 else None` だけを渡し、
  既存の `_unicode_of_glyph`（単一文字＋AGL、U+FFFF 除外）を
  使っていなかった。グリフ名のデコードもしていなかった。
- 同入口が compose グリフにも直接輪郭（プレースホルダ／
  空項目）だけを渡し、`fullfont.make` には複合レコードを
  作る経路自体が無かった（maxp 複合欄も0固定）。
- メトリクス補完（`design_stage`）が複合でも直接輪郭の
  幅で計算していたため、advance/lsb がプレースホルダ基準
  （1000/100）か空白既定（2048/0）になっていた。
- 命令生成（`generate`）が「直接輪郭が空なら命令なし」と
  していたため、複合内の合法な `compute`/`asm` が輪郭入力
  ありで消えていた。

## 修正

- `kit/patched/fullpath.py`
  - `_compose_components(body)`: compose の成分列
    （名前・オフセット値）を既存の定数評価で読み戻す。
    オフセット省略は (0,0)。複数 compose 文がある場合は
    既存の compose グラフ／maxp 平坦化と同じく全成分を
    集める（下記残制限参照）。
  - `_expanded_bbox(name)`: 成分を再帰展開・オフセット
    合成した外接矩形。空白は `()`、証明できない形
    （輪郭欠落・未宣言成分・循環・評価不能オフセット）は
    `None` で既存フォールバックと既存診断を維持。
  - `design_stage` のメトリクス補完: 複合は展開後 BBox
    基準（仕様5.2.2）。展開後 BBox が int16 を超える形は
    `TH063`（5.5.6(1)／5.2.6。従来は黙って受理され、
    プレースホルダ出力になっていた）。空白 advance 既定の
    codepoint 判定もデコード済み名で行うよう統一。
  - `generate`: 直接輪郭が空でも compose グリフは命令生成
    を行う（幾何操作・when・stab は従来どおり TH032 で
    先に止まる）。
  - `_synthesize_tables`: codepoint はデコード済み名の
    `_unicode_of_glyph`（`.notdef` は常に未登録）、compose
    グリフは成分列を渡す。Modify（`known_glyph_names`
    あり）では従来形を維持する。Modify の出力は入力構造の
    保持で決まり、成分が入力フォント側にしか無い形も
    あるため、合成側の変更を波及させない。
- `kit/patched/fullfont.py`
  - 4要素タプル `(name, cp, [], [(成分, x, y), ...])` で
    Composite Glyph レコードを生成。成分フラグは
    5.5.6(1) どおり（XY 常時1、WORDS は int8 範囲外のみ、
    MORE は最終以外、WE_HAVE_INSTRUCTIONS は命令ありの
    最終成分のみ、他は0）。成分名は post 名リネームに追随。
  - 展開後 BBox を head／hhea／OS2（sxHeight・sCapHeight
    含む）の導出に使う。全空白複合は空白扱い。
  - maxp の `maxCompositePoints`／`maxCompositeContours`／
    `maxComponentElements`／`maxComponentDepth` を実態値に
    する（従来0固定）。
  - 複合の命令長 32768〜65535 も単純グリフと同じ
    uint16 スプライスで出力する（fontTools の符号付き
    `>h` 回避）。U+FFFF の post 名 `uniFFFF` は維持。

## 修正後の実測

- 系統B再現: `C` は `numberOfContours=-1` の複合、
  成分 `A@(0,0)`・`B@(500,0)`、生フラグ `0x22`／`0x03`、
  BBox (100,0,1400,1400)、hmtx (1500,100)、
  maxp 複合欄 (8,2,2,1)。
- `Aacute`: 複合、hmtx (1000,100)（2048ではない）、
  BBox ymax 1600、head ymax 1600。cmap 両形式に
  `A`／`acute`(U+00B4)／`Aacute`(U+00C1)。OTS 通過。
- `standalone-H`: cmap 両形式 `{0x20:'space', 0x48:'H'}`、
  `usBreakChar=0x20`、space hmtx (512,0) のまま。
- AGL 集合: `space`・`acute`・`Aacute`・`Alpha`・
  エスケープ `"\u{3042}"` が登録され、開発用名
  `uni0042`・`u1F600`・`base_stem` と字面 `U+FFFF` は
  未登録（post 名は `uniFFFF` のまま）。
- 複合内 `compute`（輪郭入力あり）: 最終成分フラグ
  `0x102`、命令長7・命令列保持。
- 入れ子複合・`.notdef` 成分・オフセット省略・
  `Tokens` オフセット・明示 advance・空白成分、
  全空白複合（複合レコード＋空白 advance 2048）を確認。
- 展開後 BBox 超過（offset 32000＋矩形900）は `TH063`。
- `acute` と字面 `´` の重複は従来どおり `TH040`。
- Modify: DejaVuSans の既存複合 `Aacute` へ一致する
  compose を宣言する形は、成分・hmtx・cmap とも入力どおり
  保持されることを確認。

## 影響範囲（正常入力バイト不変）

バイトが変わるのは、compose グリフ・AGL 名／エスケープ
書き名・字面 U+FFFF のいずれかを宣言する Standalone
フォントだけである（いずれも従来は仕様違反の出力だった
形）。それ以外は不変であることを実測した:

- `examples/hello.tsharp` と単一文字＋開発用名のみの
  ソースは修正前ハッシュと完全一致
  （`9d264320…`／`b5649064…`、新規テストに固定）。
- `standalone-H`／`font-metrics`／`explicit-points` は
  `space` 宣言を含むため変わるが、差分テーブルは cmap
  （U+0020 追加）・OS/2（`usBreakChar` 0→0x20）・head
  （チェックサム調整）のみで、glyf／hmtx 等は不変。
- 旧バイト列を固定していた既存テスト3件の期待ハッシュを
  追随した（いずれも compose のプレースホルダ出力を固定
  していたもの）: `kit/patched/test_compiler89_residual_b.py`
  複合2件、`kit/patched/test_compiler126_residual_b.py`
  compose 1件、`modify/test_compiler85_k05b.py` Standalone
  複合2件（追随前に、3成分・maxCompositePoints=65535・
  compute 保持という正しい出力であることを確認済み）。

## テスト

- 新規 `test_compiler131_bugfix_e.py`: 20/20 PASS
  （上記実測の固定、正常入力ハッシュ、Modify 保持、
  複合命令長40000の生バイト確認を含む）。
- 既存回帰: `kit/patched/test_compiler*_residual_b.py`
  全39件、`modify/test_compiler12*_residual_*.py` 12件、
  `modify/test_compiler130/131_perf_c.py`、
  `test_cli.py`（60/60）、`test_outline_cli.py`（38/38）、
  `test_compiler130/131_realuse_a.py`、
  `test_compiler131_cli_d.py`（51/51）、
  `kit/patched/test_fullpath.py`・`test_unintegrated.py`・
  `test_promotion_c05_f01/c06_c03/d01.py`・
  `test_i06_i07_single_entry.py`・`test_k06_stab.py`、
  `modify/test_compiler85_k05b.py`（35/35）が PASS。
  例（hello／standalone-H／font-metrics／explicit-points／
  hint-ppem／hint-H）も再実行し全て exit 0。
- `kit/patched/test_a01_gpos.py` は従来どおりの limitation
  FAIL（23/28）で、本修正とは無関係。

## 残制限・未検証（残FAILとして残す）

- AGL 表は既存検証（TH040 等）と同じ fontTools の
  `AGL2UV`（586件）である。仕様の言う AGL 2.0
  `glyphlist.txt` との完全一致は未検証で、表に無い名前は
  従来どおり開発用グリフ扱いになる。表の差し替えは
  TH040・空白 advance 既定にも波及するため本系統では
  行っていない。
- 明示宣言した `glyph(".notdef")` は従来どおり自動合成
  `.notdef` と並んで `.notdef.2` になる（仕様5.2.5(1) は
  GID 0 配置を求める。compiler115 で既知の保持形として
  固定されている）。本修正では触っていない。
- 単一グリフ内の複数 `compose` 文は仕様5.5.6 が
  `TH050` と定めるが、実装は従来から成分列として受理
  しており（maxp 計数もその前提）、本修正もその意味論を
  維持した。診断化は別途判断が要る。
- Modify 経路のメトリクス警告（TH201/TH202）は、成分が
  入力フォント側にしか無い形で展開後幅を証明できない
  ため従来の直接輪郭基準のままである。Modify の出力
  フォント自体（構造保持・cmap）は本修正で変わらない。
- 生成フォントのラスタライザ描画は確認していない。
  確認範囲は CLI 終了コード・診断と fontTools 読み戻し
  （成分・生フラグ・cmap・hmtx・maxp・head）と OTS まで。
