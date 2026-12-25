"""K08 compiler104 system 4/4: marked ambiguous-form
occurrence pairs, token-sharing ranks 1074-1430 of 1431
(reports/compiler104-k08-ambocc-1074-1430.md).

Unit decision: independent pairing of marked ambiguous
forms uses the occurrence unit (23 segments, 24
occurrences; one segment carries both a dekiru and a
dekinai form, so a segment-level priority kind would drop
one side).  Population: the 24 occurrences of
marked_amb_analysis (ambProhib 11 / ambPermit 11 /
ambShould 2) against opposite-modality live clauses
(ambProhib -> must 325, ambPermit/ambShould -> mustNot
180) = 5915 pairs.  The 10 same-segment co-occurring
opposite pairs were adjudicated in compiler39 and are
excluded, leaving 5905 unadjudicated.  Token sharing is
the negation of shares_no_token; the occurrence side is
judged by its segment's surface_tokens / object_tokens /
th_emit.  Shared pairs among the unadjudicated are 1431
(independently reproduced here).  Order is (occurrence
index 0..23, opposite clause index) ascending.  The
assigned slice is shared ranks [1074, 1431), 357 pairs:
occurrence 20 (ambPermit, 75 of its 86 shared pairs, ranks
1074-1148; the first 11 belong to the previous slice),
21 (ambProhib, all 123, ranks 1149-1271), 22 (ambProhib,
all 155, ranks 1272-1426) and 23 (ambProhib, all 4, ranks
1427-1430), against 245 distinct opposite clauses.  This
is the final slice; there is no rank 1431.

Adjudication criteria (fixed across the four systems):
C = confirmed contradiction (same actor, condition and
object; the very act an ambiguous form permits/recommends
is prohibited by a mustNot with no exception/priority
rule, or an act an ambProhib makes impossible is required
by a must in the same scope).  T = normative tension (not
a strict contradiction, but tension remains in the same
scope).  D = no contradiction (object/condition/stage
differ, an exception/priority rule separates them, or the
ambiguous form is a condition/capability description and
does not act as an independent permission, prohibition or
recommendation).  H = held (undecidable from the text).
Every pair was read; rationale groups are named in GROUPS,
each pair's group is pinned in ADJ and mechanically
checked for exact coverage with zero omission/duplication.
Result in this slice only: C 0, T 0, D 357, H 0.
Absence of obligation contradictions is NOT proven; all
other slices and the share-nothing layer remain
unadjudicated here.
No GA / freeze / completion declaration.  Spec SHA-256
d46f7e44dfe66ba29f9b886948199748394094c04539f216861baa1abcdd590f.
"""

import collections
import hashlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import extract_semantic71 as ex

SPEC_SHA256 = ("0aa1cb93dbc31fc2241f45a03c253bb340d87c46b610"
               "4318392c1e2ea54225f2")
RANK_LO, RANK_HI = 1074, 1431  # slice is [1074, 1431)
OPPOSITE = {"ambProhib": "must", "ambPermit": "mustNot",
            "ambShould": "mustNot"}
EXCLUDED = [(7, 73), (9, 144), (10, 147), (11, 151),
            (14, 223), (17, 289), (21, 448), (21, 449),
            (22, 464), (22, 465)]


GROUPS = {
    '20a': '近接候補群。出現20は`PreserveClearTypeV40 = true`明示指定時に限り`INSTCTRL[4, 3]`を省略し、v40上でX軸ヒント・`SHPIX`、Phase 7 `stab`（両軸）、Y軸未Touch頂点のPhase 3 `ShiftY`・Phase 4 `when (ppem)` `DELTAP`が無視されることを許容する。条項159（別ペアへの`ConstrainTo`を理由に`.Outer.AlignToGrid`統合を省略する禁止）は省略の対象が異なり、条項223（列挙外の順序・形式変更禁止）に対して`INSTCTRL`省略は4.1.1節・5.5.4節に明示列挙された例外であり列挙外変更ではない。条項372（`prep`/`fpgm`/トップレベルでの`ShiftY`・`when`・`stab`使用禁止）・382/383（複合グリフ内`when`・`stab`配置禁止）は記述場所の禁止であり、合法に生成された変位が明示オプトイン下でラスタライザに無視されることの許容とは対象・段階が異なる。条項387（`unsafe`外通常コードへのガード省略波及禁止）はtapeガード、424（Safeクランプ列と`unsafe`内クランプ省略の適用、tz階層ゼロ初期化の代替禁止）はクランプの規則であり、`INSTCTRL`省略とは異なる。',
    '20b': '生成形式・解析分類群。条項163/306（SHPバッチ形式）、318（`MDAP[0]`と`MDRP`/`MIRP`フラグ`0x00`）、330（`SHPIX`変位のインラインプッシュ禁止と一時スロット格納）、333/337（区間解析で未知書き込み分類・`L = G`・ガードを変える禁止）、343（復元部分集合最適化で復元列・算入を変える禁止）、344（`asm`前後の退避・復元禁止）はいずれも生成命令列の形式・解析分類・復元列の規則である。出現20の許容は生成形式を変えず、`INSTCTRL`出力有無とラスタライザ側無視の明示受容に限る。318のTouch保持は、未Touch頂点ではY軸変位が無視され得るという条件記述と矛盾しない（Touchされた頂点はその条件の外にある）。',
    '20c': '幾何抽出・診断群。条項97（曲線区間候補切り詰め禁止）、99（構成頂点集合変更禁止）、106（共有頂点禁止の範囲）、121/123/124（同点候補の扱い）、128（一部だけの選択禁止）、129（`TH067`送出禁止）、134（近似で抽出結論を変える禁止）、139（`curve_extreme`経路別意味論禁止）、140（自己同点競合禁止）、141（走査順依存禁止）、143（追加許容誤差禁止）、147（undetermined化禁止）、152（表現の勝手な正規化禁止）、156（軸推論・Phase割当・診断優先順位のエイリアス依存禁止）、158（静的拘束競合への`TH203`使用禁止）、413（例外アーム脱落禁止）、496（診断化け禁止）、497（曖昧抽出の黙った選択禁止）は抽出・診断の規則であり、明示オプトイン下の変位無視許容とは対象が異なる。',
    '20d': '名前・宣言・配置群。条項173/350（シャドーイング禁止）、178（return整合性`TH021`）、184（関数呼出先・グリフ境界越えの自動継承禁止）、186（輪郭数0グリフの抽出省略素通り禁止）、187（本体走査外文法位置での名前解決省略禁止）、197（重複宣言`TH050`）、267（トップレベル宣言内幾何セレクタ禁止`TH022`）、304（静的操作配置`TH056`）、357（`TH019`位置を走査順で変える禁止）、376（複合グリフ輪郭点への暗黙アクセス禁止）は名前解決・宣言・配置の規則であり、v40許容とは対象が異なる。187の省略は名前解決の省略であり`INSTCTRL`省略ではない。',
    '20e': '出力・致命的エラー・受け入れ群。条項212（効果不確定時の生成継続・未定義動作への逃避禁止）、227（グローバル/グリフ`tape`スロット重ね禁止）、231（小さい実生成を理由とする上限超過受理禁止）、233（上限超過フォントの黙った出力禁止）、234（Dead関数出力禁止）、368（受け入れテストで未実装・不一致を成功扱いする禁止）、427/428（壊れたフォント出力禁止）、429（DSIG保持・黙った除去禁止）、486（輪郭数0グリフ命令の算入禁止）、488/489（入力ファイル書換え禁止）、491/492（部分出力残置禁止）、501（致命的エラー時の出力生成禁止）、507（実行時エラーの通常完了扱い禁止）、514（壊れたフォント・部分出力生成禁止と未対応形式列挙）に対し、v40は明示指定された合法モードであり、未知効果・致命的エラー・壊れた出力の黙認ではない。368についても、指定モードの規定挙動を受け入れることは未実装・不一致を成功として扱うことではない。',
    '20f': '条項220（Standalone固定値のModify入力への自動適用禁止）、240（定数・代数恒等式を理由とする参照取消し禁止）、272（ゼロ幅グリフへの`TH201`送出禁止）、284（`U+FFFF`のcmap格納禁止）、300（`TH068`同時成立時の`TH002`報告禁止）、416（変位場全体のStorage保持禁止）、417（`stab`確保量と他スロットの重ね禁止）、447（Phantom Points算入禁止）、463（注釈有無で生成バイト列を変える禁止。`PreserveClearTypeV40`は注釈ではなく`[Render(...)]`属性であり、生成バイト列が変わること自体が規定である）、472/473（初期化列の実装間変更禁止）、479（再配置先と他用途の重ね禁止）は対象が異なる。',
    '21a': '近接候補群。出現21の「証明できない」は独立した禁止ではなく、Replace時に保持コードが旧FDEF番号・旧CVTインデックス・旧Storageスロットを参照しないことを静的走査で証明できない場合に`TH073`で診断して停止する条件記述である。条項54（`unsafe`内では証明の有無にかかわらずクランプを省略する義務）は添字範囲証明が対象で異なる。条項132（高速化は結果一致が条件）、133（境界近傍は厳密判定へ落とす義務）、144（誤差保証できない境界では厳密演算へ切り替える義務）、146（認定できる場合は帯内/帯外を決定する義務）、148（結果が変わり得るundetermined対の`TH067`義務）、151（認定できない場合はundeterminedとして扱う義務）は幾何抽出の精度・フォールバックであり、証明を要求せず保守的扱いを定める点で同方向である。条項221（未規定Modify入力・操作の診断停止）、425/426（必須対応外の診断停止）、440/441（UPEM範囲外の`TH070`停止）、475（`stab`共存不可の`TH073`停止）、513（未対応入力の`TH070`停止）は診断停止義務で同方向である。条項456（`auto_remove_referencing_glyphs = true`明示時、原因が全て非対象グリフの場合の自動除去と報告義務）は明示的代替経路の報告義務であり、証明不能な保持コードの黙った継続を要求しない。条項515（保証対象外でも結果へ影響する曖昧さの診断義務）・516（数学的動作との完全一致義務）は`TH073`停止という規定挙動と矛盾しない。',
    '21b': '別トリガーの診断・解析群。条項19/21/32（字句・構文エラー診断）、26（単位サフィックス識別子境界）、27（数値部と`..`の切出し）、28（不正浮動小数点リテラル`TH029`）、39（`tape`宣言診断優先順位）、70/71（定数性・診断優先順位）、198（`[Render(...)]`引数限定）、202/203（`tape<...>`山括弧解析）、214（左辺値違反診断）、218（`ForUpdate`式文`TH027`）、324（`when`不正配置の診断優先順位）、374（複合グリフ幾何操作`TH032`）、397（`stab`配置診断優先順位）、398（`stab` interval診断）、464/465（`strict_types`注釈必須・`TH104`。注釈欠落と`raw`/`raw_rs`が対象で参照証明とは異なる）、498（輪郭インデックス診断）、500（`point_index`引数検証）、504（診断コード一致）は解析・別診断の規則であり、参照の無さの証明を要求しない。',
    '21c': '幾何・変位生成群。条項88（候補辺の条件）、93（重複頂点群についての閉包）、122（同点判定の使用部分単位）、157（拘束競合`TH068`）、161（決定論的抽出）、164/307（SHPバッチ形式）、166（基準点拘束検査`TH055`）、167（循環参照`TH064`）、301（拘束算入条件）、314（`when`デルタの依存実行順序）、325（`when`ブロック単位First-Match）、326（頂点競合`TH203`と順次加算適用）、329（`DELTAP`バッチ分割）、510（複数候補選択で結果が変わる場合の`TH067`）は幾何抽出・生成の規則であり、孤立参照の証明不能時停止とは対象が異なる。',
    '21d': '割当・資源・prep生成群。条項37（仮想アンカーポイント配置）、47（`tape`非共有割当）、77（非2冪UPEMの除算実装）、78（UPEM範囲外`TH070`停止）、179（void関数暗黙return）、192/193（Dead関数除外と`fpgm`スキップ）、194（`prep`自動合成と`INSTCTRL`出力、`PreserveClearTypeV40`例外付き）、195（0バイト`prep`スキップ）、199（`[Render(...)]`省略時既定）、228（Storage上限判定順序）、237/238（スクラッチスロット非重複割当）、239（Dead関数除外）、241（呼出深度`TH112`）、244（TwilightPoints非衝突配置）、246（`fpgm`関数事前解析）、247（`MayLeakAsm`ローワリング適用）、251/252/254（スタック無界成長判定とワイドニング）、259（`asm`深度検査・更新）、261（リセット時出口深度定義）、262（`TH112`）、263（`TH111`）、264（`TH063`）は割当・資源・生成の規則であり、証明不能時停止と対象が異なる。194/195/199は`prep`/`INSTCTRL`の条件であり孤立参照とは無関係である。',
    '21e': 'テーブル・コード生成群。条項274（GPOS出力）、276（kerningグリフ不在`TH033`）、277（GPOS上限`TH063`）、280（`.notdef`自動合成）、283（重複Unicode`TH040`）、286（Format 12完全収録）、288（cmap上限`TH063`）、291（バウンディングボックス範囲）、293（ヘッダ固定値）、297（輪郭数0 Payload`TH069`）、303（無ヒントグリフ`BytecodeLen_g = 0`）、311/312/319（Graphics State復元と`SCANCTRL`再発行）、315（`stab`時`INSTCTRL`発行、`PreserveClearTypeV40`例外付き）、316（`[PreserveNativeOutlines]`コード生成調整）、317（`MDAP[0]`・`MIRP[0x00]`形式）、349（宣言・初期化完了前参照`TH060`）、351（スクラッチ非重複割当）、360（Function ID割当）、362（引数逆順配置と退避）、364（`fpgm`入口・出口GS復元）、366（関数呼出結果の参照インタプリタ・ラスタライザ一致。受理されたプログラムの結果一致であり`TH073`停止と矛盾しない）、369（`INSTCTRL`自動出力、v40例外付き）、371（`prep`末尾GS復元）、379/380（複合グリフbbox`TH063`）はテーブル・生成の規則であり対象が異なる。',
    '21f': '条項390/391/394（動的シフト・剰余のガードと展開）、404（`stab`推定命令数`TH238`警告）、409/410（Continuous補間算出）、433/434（複数指定の同一GID）、436（グリフ名解決範囲）、442（再構築時の意味論的等価性。停止を免除しない）、461（注釈型不一致の事前診断）、477/478（ホスト時間書込み責任の明記）、506（静的資源超過の診断拒否）、523（解像度変換アルゴリズム）は対象が異なるか、診断・拒否の方向で同方向である。',
    '22a': '近接候補群。出現22の「単位を検査できない」は`raw`/`raw_rs`文の性質記述であり、`strict_types=True`明示指定時に限り注釈欠落とともに`TH104`とする条件である。条項459（注釈は任意であり注釈なし従来形式も受理する義務）は既定モードの規定であり、同節が既定（`strict_types=False`）では従来形式を受理し続け、必須化は明示オプトインに限ると切り分けるため条件が分離する。条項461（注釈と型確定アンカーの型不一致を計画・生成前に診断する義務）は同方向である。条項25（単位リテラル単一トークン）、26（単位サフィックス境界）、28（不正浮動小数点`TH029`）、57（単位型算術表）はソース側の単位規則であり、検査できない`raw`をstrict時に弾くことと矛盾しない。条項39（`tape`診断優先順位、`TH104`を含む）、41（`tape`要素型限定）、45（`tape`添字`int`型）、71（定数性・期待型・値域の優先順位）、359（関数パラメータ・戻り値型のスカラー限定）は型規則であり、`param_types`の`None`不可はstrict時の追加条件である。条項125（抽出APIのメンバー指定）は別APIの規則である。条項338（未知`WS[]`/`RS[]`の生成時ガード置換、直接Program API生バイト列を含む）は受理された生成コードのガード規則であり、strict時に`raw`文自体を`TH104`で弾くことと両立する（ガード対象として受理を要求しない）。条項448/449（参照証明不能時`TH073`停止）は別トリガーである。',
    '22b': '言語・配置群。条項1（再帰禁止`TH019`）、8（各グリフ`contours`必須）、9（頂点`x`/`y`/`onCurve`必須）、19/21/32（字句・構文エラー診断）、27（数値部と`..`切出し）、66（算術右シフト）、69（`ConstExpr`限定）、70（動的式の定数文脈使用`TH044`）、172（ローカル可視スコープ限定）、176/183（戻り値型関数の全パス終端）、179（void暗黙return）、188（複合代入左辺の1回評価）、202/203（`tape<...>`解析）、213（左辺値条件）、214（左辺値違反診断）、218（`ForUpdate`式文）、374（複合グリフ`TH032`）、384（除算ガード配置）、396（`stab`配置と`AllowCorruptor`必須）、398（interval診断）、414（`inject_bytecode_glitch`生成）は言語・配置の規則であり、注釈必須モードとは対象が異なる。8/9/396の「必須」は別対象の必須条件である。',
    '22c': '割当・資源群。条項37（仮想アンカー配置）、43（`tape`宣言スコープ）、47（非共有割当）、48（ゼロ初期化列）、49（定数添字範囲外`TH025`）、51/52（Safeクランプ列生成必須。クランプの必須であり注釈とは別対象）、56（ゼロ初期化完了時点）、236（`locals`算入）、237/238（スクラッチ非重複）、239（Dead関数除外）、241（呼出深度`TH112`）、243（シャドウ復元列・ゼロ初期化列の算入）、244（Twilight非衝突）、246（関数事前解析）、247（`MayLeakAsm`ローワリング）、251/252/254/255/256/259/261（スタック深度解析・ワイドニング・深度更新）、262/263/264（`TH112`/`TH111`/`TH063`）は割当・資源の規則であり対象が異なる。',
    '22d': '幾何抽出・変位生成群。条項77（非2冪UPEM除算）、78（UPEM範囲外`TH070`）、88（候補辺条件）、93（重複頂点群閉包）、122（同点判定単位）、132（高速化結果一致条件）、133（境界厳密判定）、144/146/148/151（精密化とundeterminedフォールバック）、157（拘束競合`TH068`）、161（決定論的抽出）、164/307（SHPバッチ）、166（基準点拘束`TH055`）、167（循環`TH064`）、301（拘束算入条件）、308（単一頂点`ShiftX`/`ShiftY`生成）、314（`when`デルタ依存順序）、324（`when`配置診断優先順位）、325（First-Match）、326（頂点競合適用）、329（`DELTAP`バッチ）は幾何・生成の規則であり、単位注釈検査とは対象が異なる。',
    '22e': 'テーブル・コード生成群。条項192/193（Dead関数除外・`fpgm`スキップ）、194（`prep`自動合成）、195（0バイト`prep`スキップ）、198（`[Render(...)]`引数限定）、199（Render省略時既定）、228（Storage上限判定）、274（GPOS出力）、276（`TH033`）、277（GPOS上限`TH063`）、280（`.notdef`自動合成）、283（`TH040`）、286（Format 12完全収録）、288（cmap上限`TH063`）、289（cmap固定値規則）、290（必須OpenTypeテーブル導出・出力。テーブルの必須であり注釈とは別対象）、291（bbox範囲）、293（ヘッダ固定値）、297（`TH069`）、303（`BytecodeLen_g = 0`）、311/312/319（GS復元・`SCANCTRL`再発行）、315（`INSTCTRL`発行）、316（`[PreserveNativeOutlines]`調整）、317（`MDAP`/`MIRP`形式）は対象が異なる。',
    '22f': '条項346（関数スロット固定アドレス）、347（フレーム衝突防止）、349（宣言前参照`TH060`）、351（スクラッチ非重複）、353（代入生成順序）、360（Function ID）、362（引数逆順配置）、364（`fpgm` GS復元）、369（`INSTCTRL`自動出力）、371（`prep` GS復元）、379/380（複合bbox`TH063`）、390/391/394（シフト・剰余ガード）、404/405/406/407（`TH238`警告。405-407は直接Program APIでも警告する義務であり、strict時に弾かれる入力の受理を要求せず受理プログラムへの警告義務である）、409/410（Continuous補間）、415（`stab`確保量20スロット固定）、433/434（同一GID）、442（再構築意味論等価性）、456（auto_remove報告）、466（Keep+Append基準値）、470/471（初期化列出力）、475（`TH073`共存不可停止）、477/478（ホスト時間明記）、498/500（引数・インデックス診断）、510（`TH067`）、513（`TH070`）、516（数学的動作一致）、523（解像度変換）は対象が異なる。',
    '23a': '近接候補群。出現23の「利用できない」はHarfBuzz/OTS等の検証手段が利用できない場合に「未検証」と明記し合格として扱わないという条件記述である。条項195（0バイト`prep`スキップ。「利用」は`.notdef`自動合成の推奨文脈の語）、367（計算結果が描画として観測できる形で利用できること）、477/478（ホスト時間書込み責任を設定プロファイルと出力レポートに明記する義務。明記の対象はホスト時間であり検証結果ではない）はいずれも、利用できない検証手段の使用や未検証の合格扱いを要求せず対象が異なる。',
}

# (occurrence_idx, opposite_clause_idx, verdict, group)
# in slice-rank order (ranks 1074-1430); verdict
# C/T/D/H as in the docstring (all D in this slice).
ADJ = [
    (20, 97, 'D', '20c'),
    (20, 99, 'D', '20c'),
    (20, 106, 'D', '20c'),
    (20, 121, 'D', '20c'),
    (20, 123, 'D', '20c'),
    (20, 124, 'D', '20c'),
    (20, 128, 'D', '20c'),
    (20, 129, 'D', '20c'),
    (20, 134, 'D', '20c'),
    (20, 139, 'D', '20c'),
    (20, 140, 'D', '20c'),
    (20, 141, 'D', '20c'),
    (20, 143, 'D', '20c'),
    (20, 147, 'D', '20c'),
    (20, 152, 'D', '20c'),
    (20, 156, 'D', '20c'),
    (20, 158, 'D', '20c'),
    (20, 159, 'D', '20a'),
    (20, 163, 'D', '20b'),
    (20, 173, 'D', '20d'),
    (20, 178, 'D', '20d'),
    (20, 184, 'D', '20d'),
    (20, 186, 'D', '20d'),
    (20, 187, 'D', '20d'),
    (20, 197, 'D', '20d'),
    (20, 212, 'D', '20e'),
    (20, 220, 'D', '20f'),
    (20, 223, 'D', '20a'),
    (20, 227, 'D', '20e'),
    (20, 231, 'D', '20e'),
    (20, 233, 'D', '20e'),
    (20, 234, 'D', '20e'),
    (20, 240, 'D', '20f'),
    (20, 267, 'D', '20d'),
    (20, 272, 'D', '20f'),
    (20, 284, 'D', '20f'),
    (20, 300, 'D', '20f'),
    (20, 304, 'D', '20d'),
    (20, 306, 'D', '20b'),
    (20, 318, 'D', '20b'),
    (20, 330, 'D', '20b'),
    (20, 333, 'D', '20b'),
    (20, 337, 'D', '20b'),
    (20, 343, 'D', '20b'),
    (20, 344, 'D', '20b'),
    (20, 350, 'D', '20d'),
    (20, 357, 'D', '20d'),
    (20, 368, 'D', '20e'),
    (20, 372, 'D', '20a'),
    (20, 376, 'D', '20d'),
    (20, 382, 'D', '20a'),
    (20, 383, 'D', '20a'),
    (20, 387, 'D', '20a'),
    (20, 413, 'D', '20c'),
    (20, 416, 'D', '20f'),
    (20, 417, 'D', '20f'),
    (20, 424, 'D', '20a'),
    (20, 427, 'D', '20e'),
    (20, 428, 'D', '20e'),
    (20, 429, 'D', '20e'),
    (20, 447, 'D', '20f'),
    (20, 463, 'D', '20f'),
    (20, 472, 'D', '20f'),
    (20, 473, 'D', '20f'),
    (20, 479, 'D', '20f'),
    (20, 486, 'D', '20e'),
    (20, 488, 'D', '20e'),
    (20, 489, 'D', '20e'),
    (20, 491, 'D', '20e'),
    (20, 492, 'D', '20e'),
    (20, 496, 'D', '20c'),
    (20, 497, 'D', '20c'),
    (20, 501, 'D', '20e'),
    (20, 507, 'D', '20e'),
    (20, 514, 'D', '20e'),
    (21, 19, 'D', '21b'),
    (21, 21, 'D', '21b'),
    (21, 26, 'D', '21b'),
    (21, 27, 'D', '21b'),
    (21, 28, 'D', '21b'),
    (21, 32, 'D', '21b'),
    (21, 37, 'D', '21d'),
    (21, 39, 'D', '21b'),
    (21, 47, 'D', '21d'),
    (21, 54, 'D', '21a'),
    (21, 70, 'D', '21b'),
    (21, 71, 'D', '21b'),
    (21, 77, 'D', '21d'),
    (21, 78, 'D', '21d'),
    (21, 88, 'D', '21c'),
    (21, 93, 'D', '21c'),
    (21, 122, 'D', '21c'),
    (21, 132, 'D', '21a'),
    (21, 133, 'D', '21a'),
    (21, 144, 'D', '21a'),
    (21, 146, 'D', '21a'),
    (21, 148, 'D', '21a'),
    (21, 151, 'D', '21a'),
    (21, 157, 'D', '21c'),
    (21, 161, 'D', '21c'),
    (21, 164, 'D', '21c'),
    (21, 166, 'D', '21c'),
    (21, 167, 'D', '21c'),
    (21, 179, 'D', '21d'),
    (21, 192, 'D', '21d'),
    (21, 193, 'D', '21d'),
    (21, 194, 'D', '21d'),
    (21, 195, 'D', '21d'),
    (21, 198, 'D', '21b'),
    (21, 199, 'D', '21d'),
    (21, 202, 'D', '21b'),
    (21, 203, 'D', '21b'),
    (21, 214, 'D', '21b'),
    (21, 218, 'D', '21b'),
    (21, 221, 'D', '21a'),
    (21, 228, 'D', '21d'),
    (21, 237, 'D', '21d'),
    (21, 238, 'D', '21d'),
    (21, 239, 'D', '21d'),
    (21, 241, 'D', '21d'),
    (21, 244, 'D', '21d'),
    (21, 246, 'D', '21d'),
    (21, 247, 'D', '21d'),
    (21, 251, 'D', '21d'),
    (21, 252, 'D', '21d'),
    (21, 254, 'D', '21d'),
    (21, 259, 'D', '21d'),
    (21, 261, 'D', '21d'),
    (21, 262, 'D', '21d'),
    (21, 263, 'D', '21d'),
    (21, 264, 'D', '21d'),
    (21, 274, 'D', '21e'),
    (21, 276, 'D', '21e'),
    (21, 277, 'D', '21e'),
    (21, 280, 'D', '21e'),
    (21, 283, 'D', '21e'),
    (21, 286, 'D', '21e'),
    (21, 288, 'D', '21e'),
    (21, 291, 'D', '21e'),
    (21, 293, 'D', '21e'),
    (21, 297, 'D', '21e'),
    (21, 301, 'D', '21c'),
    (21, 303, 'D', '21e'),
    (21, 307, 'D', '21c'),
    (21, 311, 'D', '21e'),
    (21, 312, 'D', '21e'),
    (21, 314, 'D', '21c'),
    (21, 315, 'D', '21e'),
    (21, 316, 'D', '21e'),
    (21, 317, 'D', '21e'),
    (21, 319, 'D', '21e'),
    (21, 324, 'D', '21b'),
    (21, 325, 'D', '21c'),
    (21, 326, 'D', '21c'),
    (21, 329, 'D', '21c'),
    (21, 349, 'D', '21e'),
    (21, 351, 'D', '21e'),
    (21, 360, 'D', '21e'),
    (21, 362, 'D', '21e'),
    (21, 364, 'D', '21e'),
    (21, 366, 'D', '21e'),
    (21, 369, 'D', '21e'),
    (21, 371, 'D', '21e'),
    (21, 374, 'D', '21b'),
    (21, 379, 'D', '21e'),
    (21, 380, 'D', '21e'),
    (21, 390, 'D', '21f'),
    (21, 391, 'D', '21f'),
    (21, 394, 'D', '21f'),
    (21, 397, 'D', '21b'),
    (21, 398, 'D', '21b'),
    (21, 404, 'D', '21f'),
    (21, 409, 'D', '21f'),
    (21, 410, 'D', '21f'),
    (21, 425, 'D', '21a'),
    (21, 426, 'D', '21a'),
    (21, 433, 'D', '21f'),
    (21, 434, 'D', '21f'),
    (21, 436, 'D', '21f'),
    (21, 440, 'D', '21a'),
    (21, 441, 'D', '21a'),
    (21, 442, 'D', '21f'),
    (21, 456, 'D', '21a'),
    (21, 461, 'D', '21f'),
    (21, 464, 'D', '21b'),
    (21, 465, 'D', '21b'),
    (21, 475, 'D', '21a'),
    (21, 477, 'D', '21f'),
    (21, 478, 'D', '21f'),
    (21, 498, 'D', '21b'),
    (21, 500, 'D', '21b'),
    (21, 504, 'D', '21b'),
    (21, 506, 'D', '21f'),
    (21, 510, 'D', '21c'),
    (21, 513, 'D', '21a'),
    (21, 515, 'D', '21a'),
    (21, 516, 'D', '21a'),
    (21, 523, 'D', '21f'),
    (22, 1, 'D', '22b'),
    (22, 8, 'D', '22b'),
    (22, 9, 'D', '22b'),
    (22, 19, 'D', '22b'),
    (22, 21, 'D', '22b'),
    (22, 25, 'D', '22a'),
    (22, 26, 'D', '22a'),
    (22, 27, 'D', '22b'),
    (22, 28, 'D', '22a'),
    (22, 32, 'D', '22b'),
    (22, 37, 'D', '22c'),
    (22, 39, 'D', '22a'),
    (22, 41, 'D', '22a'),
    (22, 43, 'D', '22c'),
    (22, 45, 'D', '22a'),
    (22, 47, 'D', '22c'),
    (22, 48, 'D', '22c'),
    (22, 49, 'D', '22c'),
    (22, 51, 'D', '22c'),
    (22, 52, 'D', '22c'),
    (22, 56, 'D', '22c'),
    (22, 57, 'D', '22a'),
    (22, 66, 'D', '22b'),
    (22, 69, 'D', '22b'),
    (22, 70, 'D', '22b'),
    (22, 71, 'D', '22a'),
    (22, 77, 'D', '22d'),
    (22, 78, 'D', '22d'),
    (22, 88, 'D', '22d'),
    (22, 93, 'D', '22d'),
    (22, 122, 'D', '22d'),
    (22, 125, 'D', '22a'),
    (22, 132, 'D', '22d'),
    (22, 133, 'D', '22d'),
    (22, 144, 'D', '22d'),
    (22, 146, 'D', '22d'),
    (22, 148, 'D', '22d'),
    (22, 151, 'D', '22d'),
    (22, 157, 'D', '22d'),
    (22, 161, 'D', '22d'),
    (22, 164, 'D', '22d'),
    (22, 166, 'D', '22d'),
    (22, 167, 'D', '22d'),
    (22, 172, 'D', '22b'),
    (22, 176, 'D', '22b'),
    (22, 179, 'D', '22b'),
    (22, 183, 'D', '22b'),
    (22, 188, 'D', '22b'),
    (22, 192, 'D', '22e'),
    (22, 193, 'D', '22e'),
    (22, 194, 'D', '22e'),
    (22, 195, 'D', '22e'),
    (22, 198, 'D', '22e'),
    (22, 199, 'D', '22e'),
    (22, 202, 'D', '22b'),
    (22, 203, 'D', '22b'),
    (22, 213, 'D', '22b'),
    (22, 214, 'D', '22b'),
    (22, 218, 'D', '22b'),
    (22, 228, 'D', '22e'),
    (22, 236, 'D', '22c'),
    (22, 237, 'D', '22c'),
    (22, 238, 'D', '22c'),
    (22, 239, 'D', '22c'),
    (22, 241, 'D', '22c'),
    (22, 243, 'D', '22c'),
    (22, 244, 'D', '22c'),
    (22, 246, 'D', '22c'),
    (22, 247, 'D', '22c'),
    (22, 251, 'D', '22c'),
    (22, 252, 'D', '22c'),
    (22, 254, 'D', '22c'),
    (22, 255, 'D', '22c'),
    (22, 256, 'D', '22c'),
    (22, 259, 'D', '22c'),
    (22, 261, 'D', '22c'),
    (22, 262, 'D', '22c'),
    (22, 263, 'D', '22c'),
    (22, 264, 'D', '22c'),
    (22, 274, 'D', '22e'),
    (22, 276, 'D', '22e'),
    (22, 277, 'D', '22e'),
    (22, 280, 'D', '22e'),
    (22, 283, 'D', '22e'),
    (22, 286, 'D', '22e'),
    (22, 288, 'D', '22e'),
    (22, 289, 'D', '22e'),
    (22, 290, 'D', '22e'),
    (22, 291, 'D', '22e'),
    (22, 293, 'D', '22e'),
    (22, 297, 'D', '22e'),
    (22, 301, 'D', '22d'),
    (22, 303, 'D', '22e'),
    (22, 307, 'D', '22d'),
    (22, 308, 'D', '22d'),
    (22, 311, 'D', '22e'),
    (22, 312, 'D', '22e'),
    (22, 314, 'D', '22d'),
    (22, 315, 'D', '22e'),
    (22, 316, 'D', '22e'),
    (22, 317, 'D', '22e'),
    (22, 319, 'D', '22e'),
    (22, 324, 'D', '22d'),
    (22, 325, 'D', '22d'),
    (22, 326, 'D', '22d'),
    (22, 329, 'D', '22d'),
    (22, 338, 'D', '22a'),
    (22, 346, 'D', '22f'),
    (22, 347, 'D', '22f'),
    (22, 349, 'D', '22f'),
    (22, 351, 'D', '22f'),
    (22, 353, 'D', '22f'),
    (22, 359, 'D', '22a'),
    (22, 360, 'D', '22f'),
    (22, 362, 'D', '22f'),
    (22, 364, 'D', '22f'),
    (22, 369, 'D', '22f'),
    (22, 371, 'D', '22f'),
    (22, 374, 'D', '22b'),
    (22, 379, 'D', '22f'),
    (22, 380, 'D', '22f'),
    (22, 384, 'D', '22b'),
    (22, 390, 'D', '22f'),
    (22, 391, 'D', '22f'),
    (22, 394, 'D', '22f'),
    (22, 396, 'D', '22b'),
    (22, 398, 'D', '22b'),
    (22, 404, 'D', '22f'),
    (22, 405, 'D', '22f'),
    (22, 406, 'D', '22f'),
    (22, 407, 'D', '22f'),
    (22, 409, 'D', '22f'),
    (22, 410, 'D', '22f'),
    (22, 414, 'D', '22b'),
    (22, 415, 'D', '22f'),
    (22, 433, 'D', '22f'),
    (22, 434, 'D', '22f'),
    (22, 442, 'D', '22f'),
    (22, 448, 'D', '22a'),
    (22, 449, 'D', '22a'),
    (22, 456, 'D', '22f'),
    (22, 459, 'D', '22a'),
    (22, 461, 'D', '22a'),
    (22, 466, 'D', '22f'),
    (22, 470, 'D', '22f'),
    (22, 471, 'D', '22f'),
    (22, 475, 'D', '22f'),
    (22, 477, 'D', '22f'),
    (22, 478, 'D', '22f'),
    (22, 498, 'D', '22f'),
    (22, 500, 'D', '22f'),
    (22, 510, 'D', '22f'),
    (22, 513, 'D', '22f'),
    (22, 516, 'D', '22f'),
    (22, 523, 'D', '22f'),
    (23, 195, 'D', '23a'),
    (23, 367, 'D', '23a'),
    (23, 477, 'D', '23a'),
    (23, 478, 'D', '23a'),
]


def occurrences(spec, clauses):
    marked = ex.marked_amb_analysis(spec, clauses)
    occ = []
    for row in marked:
        carrier = {
            "surface_tokens": ex.surface_tokens(row["segment"]),
            "obj_tokens": ex.object_tokens(row["segment"]),
            "th_emit": ex.th_roles(row["segment"])[0],
        }
        # The segment token sets equal those of every clause
        # extract() emitted for the same segment.
        for ci in row["clause_idxs"]:
            assert carrier["surface_tokens"] == \
                clauses[ci]["surface_tokens"]
            assert carrier["obj_tokens"] == \
                clauses[ci]["obj_tokens"]
            assert carrier["th_emit"] == clauses[ci]["th_emit"]
        for name, text in row["amb_forms"]:
            occ.append({
                "occ_idx": len(occ), "seg_idx": row["idx"],
                "name": name, "text": text,
                "line": row["line"], "sec": row["sec"],
                "clause_idxs": row["clause_idxs"],
                "carrier": carrier,
            })
    return marked, occ


def population(spec, clauses):
    live = [(i, c) for i, c in enumerate(clauses)
            if not c["mention"] and not c["historical"]]
    marked, occ = occurrences(spec, clauses)
    total, excluded, unadj, shared = [], [], [], []
    for o in occ:
        opp = OPPOSITE[o["name"]]
        for j, c in live:
            if c["modality"] != opp:
                continue
            pair = (o["occ_idx"], j)
            total.append(pair)
            if j in o["clause_idxs"]:
                excluded.append(pair)
                continue
            unadj.append(pair)
            if not ex.shares_no_token(o["carrier"], c):
                shared.append(pair)
    return live, marked, occ, total, excluded, unadj, shared


def validate(adj, want_pairs):
    assert len(adj) == 357, len(adj)
    got = [(o, j) for o, j, _v, _g in adj]
    assert len(set(got)) == 357, "duplicate pair"
    assert got == want_pairs, "coverage/order mismatch"
    counts = collections.Counter(v for _o, _j, v, _g in adj)
    assert counts == {"D": 357}, counts
    used = set()
    for o, _j, _v, gid in adj:
        assert gid in GROUPS and GROUPS[gid].strip(), gid
        assert int(gid.rstrip("abcdefghijklmnopqrstuvwxyz")) == o, \
            (o, gid)
        used.add(gid)
    assert used == set(GROUPS), "unused rationale group"
    return counts


def main():
    checks = 0
    spec = open(ex.SPEC, encoding="utf-8").read()
    assert hashlib.sha256(spec.encode()).hexdigest() == SPEC_SHA256
    checks += 1
    # 1: clause and occurrence population denominators
    _ch, _sections, clauses = ex.extract(spec)
    assert len(clauses) == 527
    assert collections.Counter(c["modality"] for c in clauses) == {
        "must": 326, "mustNot": 182, "may": 12, "should": 6,
        "shouldNot": 1}
    live, marked, occ, total, excluded, unadj, shared = \
        population(spec, clauses)
    assert collections.Counter(c["modality"] for _i, c in live) == {
        "must": 325, "mustNot": 180, "may": 11, "should": 5}
    assert len(marked) == 23 and len(occ) == 24
    assert collections.Counter(o["name"] for o in occ) == {
        "ambProhib": 11, "ambPermit": 11, "ambShould": 2}
    # Segment 8 carries both forms: occurrences 8 and 9.
    assert occ[8]["seg_idx"] == occ[9]["seg_idx"] == 8
    assert (occ[8]["name"], occ[9]["name"]) == \
        ("ambPermit", "ambProhib")
    assert marked[8]["amb_name"] == "ambProhib"
    assert [(o["occ_idx"], o["seg_idx"], o["name"], o["line"])
            for o in occ[20:]] == [
        (20, 19, "ambPermit", 1258),
        (21, 20, "ambProhib", 1567),
        (22, 21, "ambProhib", 1610),
        (23, 22, "ambProhib", 1716)]
    checks += 1
    # 2: pair universe, compiler39 exclusion, sharing layers
    assert len(total) == 5915 == 11 * 325 + 13 * 180
    assert excluded == EXCLUDED and len(excluded) == 10
    assert len(unadj) == 5905 == 5915 - 10
    assert len(shared) == 1431
    assert len(unadj) - len(shared) == 4474
    assert shared == sorted(shared)
    assert collections.Counter(o for o, _j in shared) == {
        0: 8, 1: 36, 2: 94, 3: 28, 4: 36, 5: 30, 6: 52,
        7: 60, 8: 36, 9: 124, 10: 33, 11: 115, 12: 77,
        13: 49, 14: 30, 15: 80, 16: 43, 17: 48, 18: 59,
        19: 25, 20: 86, 21: 123, 22: 155, 23: 4}
    checks += 1
    # 3: assigned slice identity (final slice, no rank 1431)
    sl = shared[RANK_LO:RANK_HI]
    assert len(sl) == 357 and RANK_HI == len(shared)
    assert sl[0] == (20, 97) and sl[-1] == (23, 478)
    assert shared[RANK_LO - 1] == (20, 94)
    assert collections.Counter(o for o, _j in sl) == {
        20: 75, 21: 123, 22: 155, 23: 4}
    assert len(set(j for _o, j in sl)) == 245
    checks += 1
    # 4: adjudication coverage / counts / groups
    counts = validate(ADJ, sl)
    checks += 1
    # 5: negative controls -- dropped, duplicated,
    #    verdict-flipped (C/T/H), unknown-group and
    #    rank-shifted data must be rejected
    bads = [ADJ[:-1],
            ADJ[:-1] + [ADJ[0]]]
    for flipped in ("C", "T", "H"):
        bads.append([(o, j, flipped if k == 0 else v, g)
                     for k, (o, j, v, g) in enumerate(ADJ)])
    bads.append([(o, j, v, "99z" if k == 0 else g)
                 for k, (o, j, v, g) in enumerate(ADJ)])
    for bad in bads:
        try:
            validate(bad, sl)
        except AssertionError:
            pass
        else:
            raise AssertionError("negative control accepted")
    shifted = shared[RANK_LO - 1:RANK_HI - 1]
    try:
        validate(ADJ, shifted)
    except AssertionError:
        pass
    else:
        raise AssertionError("rank-shifted slice accepted")
    checks += 1
    print(f"PASS {checks} checks: marked 23 segments / "
          f"24 occurrences, pairs 5915 - excluded 10 = 5905, "
          f"shared 1431, slice ranks 1074-1430 (357), "
          f"verdicts {dict(counts)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
