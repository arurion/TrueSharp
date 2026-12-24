"""K08 compiler105 system 1: df-boundary-dependent pairs,
membership determination and full re-adjudication of all
201 pairs (reports/compiler105-k08-df.md).

Definition (generator ``boundary_dependent`` in
extract_semantic71.py, round 10): a pair already inside an
enumerated token channel whose every shared channel token
sits at a df boundary value, so one clause edit moving the
token across the boundary moves the pair to another channel
(or out of the channel enumeration).  df is document
frequency among code-less must/mustNot clauses
(``codeless_eligible``: live, no thEmit/thMention).
Boundary values: specific backtick / surface tokens df 2
(lower edge of the df 2..5 dictionary) or df 5 (upper
edge); generic backtick tokens df 6 (lower edge of
df > 5).  The ambiguous strong channel counts only pairs
with a shared specific token and no shared thEmit code
(a thEmit code anchors membership independently of df);
at the current spec no strong pair shares both, so the
exclusion removes nothing.

Membership at the current spec (clauses 527, ambiguous
segments 70), reproduced below with the generator's own
functions: main specific 22 of 65, main generic 0 of 241,
main surface 102 of 292 (main total 124); ambiguous
strong 15 of 76, weak-generic 10 of 355, weak-surface
52 of 212 (ambiguous total 77).  These are subsets of the
``channel`` category of the compiler22 partition of the
whole opposite-modality universes (main 58500 = channel
2899 + ...; ambiguous 16080 = channel 1825 + ...), which
compiler95 records as enumerated and adjudicated; they
are not a separate unadjudicated pair layer, and they do
not overlap the plain (12133), may/should (626) or
marked-ambiguous-occurrence (1431) layers, which are
different universes.  The residual was membership
instability under a future df crossing, not missing
adjudication of the current pairs.  To close it
mechanically this test pins the exact 201-pair set and
re-adjudicates every pair by reading the current text.

Adjudication criteria: C = confirmed contradiction (same
actor, condition and object; a must requires the very act
a mustNot / ambProhib prohibits or declares impossible,
or an ambPermit/ambShould permits/recommends the very act
a mustNot prohibits, with no exception/priority rule).
T = normative tension in the same scope short of a strict
contradiction.  D = no contradiction (object, condition,
stage or scope differ, an exception/priority rule
separates them, the two sides are complementary halves of
one rule, or the ambiguous form is a condition/capability
description not acting as an independent
permit/prohibition/recommendation).  H = held.
Result in these 201 pairs only: C 0, T 0, D 201, H 0.
Absence of obligation contradictions is NOT proven; the
share-nothing layers remain unadjudicated.
No GA / freeze / completion declaration.
"""

import collections
import hashlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import extract_semantic71 as ex

SPEC_SHA256 = ("e0de0fb6c29f511037a21d472e27336cab04a15a13e8"
               "d2028955f5260cf06955")

GROUPS = {
    'ms-a': '同一セグメント内の相補対。条項6（StandaloneのUPEMは2048でなければならない）と7（異なる値の黙った換算・丸め禁止）、9（頂点はx・y・onCurve必須）と10（onCurve省略をon-curveとみなす禁止）、331（昇格SHPIX変位は一時スロットへ事前格納して分割出力）と330（同変位の直接インラインpush禁止）はいずれも同一規則の肯定面と否定面であり、要求と禁止の対象が分かれる。',
    'ms-b': '幾何セレクタの範囲。条項35（Contour[expr]のインデックスは定数整数必須）・100（Baseline・CapHeight等の代表点定義）・160（EdgeRef構成頂点の定義）・209（組み込み識別子のIdentパースと意味解析検証）は単純グリフ側の定義・条件であり、条項34（トポロジー中間構造の単独評価禁止）・382（複合グリフでの直接幾何セレクタ・raw_pt・when・stab禁止）・447（Phantom PointsをModifyのContour・セレクタ抽出に含めない禁止）はいずれも単独評価・複合グリフ・Phantom Pointsという別範囲の禁止で、定義自体を禁じていない。',
    'ms-c': '条項45（tapeインデックス式はスカラー整数int必須）に対し条項40はtape識別子の単独評価・代入・返却・引数渡しと型注釈へのtape記述の禁止であり、インデックス式の型要求とは対象が異なる。',
    'ms-d': 'AlignToGrid統合の定義と省略禁止。条項122（同点判定は使用部分単位）・160（構成頂点の定義）・162（主境界は常に.Outer、副は.Inner）・165（軸省略Shiftの方向マッピング）・317（MIRP[0x00]形式で出力）は定義・形式の規定であり、条項159（.Outer.AlignToGrid統合は同一ペアのConstrainTo・StemPair.AlignToGridに対してのみ行い別ペアを理由に省略しない）と条項318（同MIRP[0x00]形式の禁止面）は統合の省略とフラグ形式の限定で、定義と矛盾しない。',
    'ms-e': 'バッチ発行形式。条項207（PUSHB[n]・PUSHW[n]の受理形式）・309/310（EdgeRef Shiftの変位格納と254頂点バッチ分割）・315/369（prep先頭のPUSHB[1] 4, 3; INSTCTRL発行）に対し条項163は非代表点数0の場合のSLOOP・SHP[1/0]出力禁止と255頂点以上の254頂点バッチ分割義務であり、点数条件で切り分けられる相補規定である。',
    'ms-f': '条項399（inject_bytecode_glitch右辺は定数bool必須）に対し条項417はstab確保量を他のローカル・スクラッチ・tapeと重ねる禁止であり、定数検証とは対象が異なる。',
    'sf-a': '入力と抽出の推測禁止。条項3（同一入力に対する適合実装の一致）・151（精密化下限未満では推測決定せずundetermined）・9（頂点必須項目）・446（無変更グリフのアウトライン保持）に対し条項5（輪郭入力を宣言から推測補完しない）・142（浮動小数点近似で被覆率結論を変えない）・97（曲線区間候補を弦の両端へ切り詰めない）はいずれも同方向の限定であり、要求を禁じていない。',
    'sf-b': '抽出候補の定義と対形成・統合の禁止。条項88（off-curve区間候補辺）・89（共線同方向弦候補列の統合）・90/91（候補辺の同一性と別候補保持）・98（共線中間頂点分割辺の構成頂点）・107（候補対形成）・110（走査線材料同一性）・117/118（同点対の1候補統合）・122（同点判定は使用部分単位）は定義であり、条項10（onCurve省略の既定解釈禁止）・92（丸めで判定を変えない）・95（座標一致だけの統合禁止）・99（構成頂点集合の変更禁止）・103/104（所属区間・構成頂点集合が交わる候補辺同士の対形成禁止）・114（空洞・空隙を挟む対の候補化禁止）・149（結果を変えないundetermined対を診断理由にしない）・159（AlignToGrid統合省略禁止）・318（MIRP[0x00]形式）は定義の条件を満たさない場合の禁止・別段階の形式であり、同一範囲で衝突しない。統合は連続・共線・同方向・同一輪郭対等の条件付きで、座標一致のみの統合禁止とは条件が分かれる。',
    'sf-c': '条項18（BOMは無視して処理）・199（Render属性省略時のgasp既定処理）・293（ヘッダ固定値）・355（continue時のupdate処理のためのラベル配置）に対し条項419/420（Modify Profileの処理に5.2節の固定値を適用しない）はModify側の限定であり、Standalone側の固定値・既定処理や字句・制御構文の処理を禁じていない。',
    'sf-d': '型と代入。条項23（組み込み識別子はIdent生成・文脈キーワード照合）・31（Unicodeスカラーの16進エスケープ対応）・45（tapeインデックスはスカラー整数必須）・57（単位型とスカラーの演算表）・189（複合代入の右辺型は宣言型と一致）・213（左辺値はvarまたはtapeインデックス式）・388（スカラー整数算術等のエミュレーション展開）に対し条項72（定数性要求の文脈拡張禁止）・68（単位型変数へのスカラー整数0の直接代入禁止）・190（右辺副作用で左辺アドレスを変えない）は別対象の禁止であり、スカラー整数の使用一般を禁じていない。',
    'sf-e': 'tape割当・アクセスと資源判定の不変性。条項47（兄弟tapeの非共有割当）・54（unsafe内では証明の有無にかかわらずクランプ省略）・309/310/331（Shift・SHPIX変位の格納とバッチ分割、ピーク算定）・354（for変数の生存期間はループ内部に限定）に対し条項180（ブロックスコープ・シャドーイング規則を実装間で変えない）・229（任意最適化等で受理可否・ピーク・サイズ等の判定を変えない）・50（範囲外動的添字の隣接スロットアクセス禁止。通常コード側の規定でunsafeの未定義動作とは条件が分かれる）・376（複合グリフ輪郭点への暗黙アクセス禁止）・350（シャドーイング禁止）は同方向または条件の異なる限定である。',
    'sf-f': '同一セグメント内の相補対。条項137/138（検証経路と生成経路は同一抽出規則、生成段の再抽出で結果を変えない）と230/231（実生成は正規算定値を超えず、小さい実生成は許すが上限超過プログラムを受理しない）は同一規則の肯定面と否定面である。',
    'sf-g': '受理と正規算定。条項90（候補辺同一性の定義）・199（Render省略時の既定処理）・207（PUSHB形式の受理）・323（WhenBlock配置可能範囲）・230（実生成は正規算定値以下）・399（inject_bytecode_glitch定数bool）・459（注釈なし従来形式も受理）・461（型不一致は計画・生成前に診断）・469（Storage等の量の判定）に対し条項231（正規算定で上限を超えるプログラムの受理禁止）と368（受け入れテストで未実装・不一致を成功扱いしない）は上限超過・未実装という別条件の禁止であり、適格な入力の受理や定義を禁じていない。',
    'sf-h': '生成・配置・除去の別対象禁止。条項224（GPOS/GSUBレコードのタグ昇順整列）・249（非フォールスルー文等の本体走査）・319（SCANCTRL再設定列の再発行）・332（シャドウスロット割当と算入）・338（生バイト列の正規ガード列置換）・340（ガード列バイト長の命令長算入）・346（fpgmスロット番号の文脈独立性）・353（代入の評価・格納列）・389（シフト量有効範囲の定義）・421（入出力指定はCLI側）・438/439（中間積オーバーフロー防止の等価コード生成）・456（明示設定時のみ参照グリフを自動追加し既存命令を除去、報告必須）・522（符号付き整数寄与分の算出）に対し条項94（辺の整列で同座標頂点を引き裂かない）・187（本体走査外でも名前解決を省略しない）・486（輪郭数0グリフの生成・直接Payload命令を算入しない）・343（命令長算入を最適化で変えない）・211（パス依存スタック深度を残さない）・318（MIRP[0x00]形式）・143（しきい値への追加許容誤差禁止）・330（SHPIX変位の直接インラインpush禁止）・463（注釈除去で生成バイト列を変えない。対象は注釈であり参照グリフ除去とは異なる）・152（表現の正規化を勝手に行わない）はいずれも対象・条件が異なる。',
    'sf-i': '実行時スロットガードと返却。条項335/336（実行時スロットの範囲内読み・書込みと範囲外の定義済み挙動）・390/394/518（範囲外シフト・剰余特例で0等を返却）に対し条項33（幾何ハンドルの実行時メモリ格納禁止。対象はハンドルでありスカラースロットではない）・83（オーバーフロー挙動の実装依存禁止）・40（tape識別子の単独返却禁止。返却するのはスカラー値）・507（実行時エラーを通常完了扱いしない）は対象が異なる。',
    'sf-j': 'Keep・Appendと既存値。条項415（stab確保量は20スロット固定）・466（Keep+Appendの割当開始基準値）・469（量の判定）・470/471（Keep+Append突入直前の正規初期化列）に対し条項485（既存値より小さくしない。対象は既存の上限値でありstab確保量・割当開始位置とは別の量）・156（軸推論・Phase割当等をエイリアス経由で変えない）・479（再配置先を他用途と重ねない）・486（輪郭数0グリフの生成命令を算入しない）・318（MIRP[0x00]形式）・211（パス依存深度を残さない）は相補または別対象である。',
    'as-a': '曖昧形2件。amb25の「維持できる」はPreserveClearTypeV40指定時にv40の平滑化を維持できるという能力・条件記述であり、条項372（prep・fpgm・トップレベルでの幾何操作・ShiftY等TH022）は配置コンテキストの禁止で対象が異なる。amb27の「受理する」はGlyphMember構文が再代入・stabの直交配置を構文上受理する記述であり、条項304（静的トポロジー操作・whenはグリフ直下等のみ合法、compute・制御構文内はTH056）は意味解析上の配置制限で、構文受理と切り分けられる。',
    'as-b': '推奨と別対象禁止。amb35（metrics宣言の推奨）・amb36/69（大規模フォントでのUnicode BMP昇順宣言の推奨）に対し条項7（StandaloneのUPEM 2048と異なる値の換算・丸め禁止）と284（U+FFFFをcmapへ格納しない）は推奨される宣言自体を禁じていない。',
    'as-c': 'amb54の「証明できない場合はTH073」は保持FDEFの確定IDが証明できない場合の診断停止の条件記述であり、条項192/193/239/360（未到達関数のFDEF除外とID割当）・241（呼出深度上限）・248（引数消費前の活性基底算定）・346（スロット番号の文脈独立性）・363（PUSH FunctionID・CALL発行）・364（asm含有関数のGS退避・復元）・525（後方ジャンプ上限等の参照手順）はいずれも証明可能な通常経路の規定であり、証明不能時の停止と条件が分かれる。',
    'aw-a': 'amb67の「同一視できず」は既存CALL・LOOPCALLの絶対Function IDをStandalone共有ヘルパと同一視できずMayLeakAsm未知としてTH073で止める条件記述であり、条項210（合流点のスタック深度一致）・236（localsへの退避スロット計上）・247（MayLeakAsm式のオペランド保護）・308/309/310/311（Shift生成とGS状態）・352（オペランド保護コード列）・361/362（引数評価順序と逆順配置）はMayLeakAsmが判定できる通常式の規定であり、未知の場合の停止とは条件が分かれる。',
    'aws-a': '字句の禁止と別対象の義務。amb1（認めない空白はTH001）・amb4（認められない非ASCII文字はTH001）・amb10（先行ドット小数は認めずTH001）に対し条項25（単位リテラルは空白を挟まない単一トークン）・31（Unicodeスカラーのエスケープ対応）・248/257（活性基底・ループ合流の算定）・283（重複UnicodeマッピングTH040）・285（cmap Format 4/12双方出力）・291（バウンディングボックス検査）・293（ヘッダ固定値）・324（when配置の診断優先順位）・286/288（Format 12収録と収録数上限）・436（グリフ名解決）・19/21/32/69/71/79/214（TH001・TH034・定数式・PPEM・左辺値等の診断義務）はいずれも字句禁止と同方向または対象が異なる。',
    'aws-b': '幾何定義と別対象禁止。amb16（対形成の定義）・amb20（全off-curve輪郭は対形成できない場合があるという例示）・amb21（連鎖補間は許容され依存グラフ順に実行）に対し条項318（MIRP[0x00]形式）・9（頂点必須項目）・446（無変更グリフのアウトライン保持）・11（依存する幾何診断の推測送出禁止）・141（候補走査順への依存禁止）・211（パス依存スタック深度を残さない）は対象が異なる。補間の依存グラフ実行は走査順依存や診断推測とは別である。',
    'aws-c': '構文受理と正規算定。amb27/28/29（GlyphMember・ComputeMember・UnsafeMemberが配置・権限違反を意味解析で検出できるよう構文上受理する）・amb61（スタック効果と型由来が証明できるrawは型検証で同一性を決め付けない）に対し条項231（正規算定で上限を超えるプログラムの受理禁止）は上限超過という別条件の禁止であり、構文受理や型検証の扱いを禁じていない。',
    'aws-d': 'スカラー・単位型。amb35（無輪郭グリフの既定advanceWidthとmetrics推奨）・amb46（複合グリフ内の純粋計算は合法）・amb58（スカラー単位型注釈を付けることができる）・amb59（voidはreturn_typeにのみ書くことができる）に対し条項60（スカラー整数式と単位型の比較禁止TH038）・68（単位型変数へのスカラー整数0直接代入禁止）・59（単位型同士等の比較禁止TH023）は比較・代入の禁止であり、注釈・宣言・純粋計算自体を禁じていない。',
    'aws-e': '別対象の禁止。amb39（複合グリフは直接Payload経路でも命令列を保存できる）・amb44（単一グリフ宣言内の複数composeは記述できずTH050）・amb47（多頂点グリフへの運用推奨）・amb56（複合グリフへ追加できるのは純粋計算等の合法な命令のみ）・amb58（単位型注釈を付けることができる）に対し条項0（再帰呼出禁止）・283（重複UnicodeマッピングTH040）・61（bool演算禁止TH104）・501（致命的エラー時の出力生成禁止）・121（同点候補への追加キー選択禁止）・143（追加許容誤差禁止）・486（輪郭数0グリフの生成命令算入禁止）は対象が異なる。',
    'aws-f': '注釈推論の受理範囲。amb63（最終値が追跡できない書込みは伝播対象外で従来どおり受理する）・amb66（推論不能な注釈不一致等は不整合として扱わない範囲の列挙）に対し条項69（定数式要求文脈の列挙）・207（PUSHB形式の受理）・228（Storage上限の受理・診断判定）・323（WhenBlock配置可能範囲）・399（inject_bytecode_glitch定数bool）・459（注釈なし従来形式も受理）・354（for変数の生存期間限定）はいずれも別文脈の受理条件・範囲規定であり、注釈推論の対象外範囲と衝突しない。',
}

# (channel, left index, right clause index, verdict, group)
# left is a clause index for main_* and an ambiguous-segment
# index for amb_*; in generator channel order (main_specific,
# main_surface, amb_strong, amb_weak_generic,
# amb_weak_surface), each in generator pair order.
ADJ = [
    ('main_specific', 6, 7, 'D', 'ms-a'),
    ('main_specific', 9, 10, 'D', 'ms-a'),
    ('main_specific', 35, 34, 'D', 'ms-b'),
    ('main_specific', 35, 382, 'D', 'ms-b'),
    ('main_specific', 35, 447, 'D', 'ms-b'),
    ('main_specific', 45, 40, 'D', 'ms-c'),
    ('main_specific', 100, 382, 'D', 'ms-b'),
    ('main_specific', 122, 159, 'D', 'ms-d'),
    ('main_specific', 160, 159, 'D', 'ms-d'),
    ('main_specific', 160, 382, 'D', 'ms-b'),
    ('main_specific', 162, 159, 'D', 'ms-d'),
    ('main_specific', 162, 318, 'D', 'ms-d'),
    ('main_specific', 165, 159, 'D', 'ms-d'),
    ('main_specific', 207, 163, 'D', 'ms-e'),
    ('main_specific', 209, 447, 'D', 'ms-b'),
    ('main_specific', 309, 163, 'D', 'ms-e'),
    ('main_specific', 310, 163, 'D', 'ms-e'),
    ('main_specific', 315, 163, 'D', 'ms-e'),
    ('main_specific', 317, 159, 'D', 'ms-d'),
    ('main_specific', 331, 330, 'D', 'ms-a'),
    ('main_specific', 369, 163, 'D', 'ms-e'),
    ('main_specific', 399, 417, 'D', 'ms-f'),
    ('main_surface', 3, 5, 'D', 'sf-a'),
    ('main_surface', 9, 97, 'D', 'sf-a'),
    ('main_surface', 18, 419, 'D', 'sf-c'),
    ('main_surface', 18, 420, 'D', 'sf-c'),
    ('main_surface', 23, 72, 'D', 'sf-d'),
    ('main_surface', 31, 68, 'D', 'sf-d'),
    ('main_surface', 45, 68, 'D', 'sf-d'),
    ('main_surface', 47, 180, 'D', 'sf-e'),
    ('main_surface', 47, 229, 'D', 'sf-e'),
    ('main_surface', 54, 50, 'D', 'sf-e'),
    ('main_surface', 54, 376, 'D', 'sf-e'),
    ('main_surface', 57, 68, 'D', 'sf-d'),
    ('main_surface', 88, 10, 'D', 'sf-b'),
    ('main_surface', 89, 95, 'D', 'sf-b'),
    ('main_surface', 89, 159, 'D', 'sf-b'),
    ('main_surface', 90, 99, 'D', 'sf-b'),
    ('main_surface', 90, 103, 'D', 'sf-b'),
    ('main_surface', 90, 104, 'D', 'sf-b'),
    ('main_surface', 90, 149, 'D', 'sf-b'),
    ('main_surface', 90, 231, 'D', 'sf-g'),
    ('main_surface', 91, 103, 'D', 'sf-b'),
    ('main_surface', 98, 103, 'D', 'sf-b'),
    ('main_surface', 107, 92, 'D', 'sf-b'),
    ('main_surface', 110, 114, 'D', 'sf-b'),
    ('main_surface', 110, 318, 'D', 'sf-b'),
    ('main_surface', 117, 95, 'D', 'sf-b'),
    ('main_surface', 117, 103, 'D', 'sf-b'),
    ('main_surface', 117, 159, 'D', 'sf-b'),
    ('main_surface', 117, 318, 'D', 'sf-b'),
    ('main_surface', 118, 95, 'D', 'sf-b'),
    ('main_surface', 118, 103, 'D', 'sf-b'),
    ('main_surface', 118, 159, 'D', 'sf-b'),
    ('main_surface', 118, 318, 'D', 'sf-b'),
    ('main_surface', 122, 99, 'D', 'sf-b'),
    ('main_surface', 122, 104, 'D', 'sf-b'),
    ('main_surface', 122, 149, 'D', 'sf-b'),
    ('main_surface', 137, 138, 'D', 'sf-f'),
    ('main_surface', 151, 5, 'D', 'sf-a'),
    ('main_surface', 151, 142, 'D', 'sf-a'),
    ('main_surface', 189, 190, 'D', 'sf-d'),
    ('main_surface', 199, 231, 'D', 'sf-g'),
    ('main_surface', 199, 368, 'D', 'sf-g'),
    ('main_surface', 199, 419, 'D', 'sf-c'),
    ('main_surface', 199, 420, 'D', 'sf-c'),
    ('main_surface', 207, 231, 'D', 'sf-g'),
    ('main_surface', 213, 68, 'D', 'sf-d'),
    ('main_surface', 224, 94, 'D', 'sf-h'),
    ('main_surface', 230, 231, 'D', 'sf-f'),
    ('main_surface', 230, 368, 'D', 'sf-g'),
    ('main_surface', 249, 187, 'D', 'sf-h'),
    ('main_surface', 293, 419, 'D', 'sf-c'),
    ('main_surface', 293, 420, 'D', 'sf-c'),
    ('main_surface', 309, 229, 'D', 'sf-e'),
    ('main_surface', 310, 229, 'D', 'sf-e'),
    ('main_surface', 319, 486, 'D', 'sf-h'),
    ('main_surface', 323, 231, 'D', 'sf-g'),
    ('main_surface', 331, 229, 'D', 'sf-e'),
    ('main_surface', 332, 486, 'D', 'sf-h'),
    ('main_surface', 335, 33, 'D', 'sf-i'),
    ('main_surface', 335, 83, 'D', 'sf-i'),
    ('main_surface', 336, 33, 'D', 'sf-i'),
    ('main_surface', 338, 486, 'D', 'sf-h'),
    ('main_surface', 340, 343, 'D', 'sf-h'),
    ('main_surface', 346, 211, 'D', 'sf-h'),
    ('main_surface', 353, 486, 'D', 'sf-h'),
    ('main_surface', 354, 350, 'D', 'sf-e'),
    ('main_surface', 355, 419, 'D', 'sf-c'),
    ('main_surface', 355, 420, 'D', 'sf-c'),
    ('main_surface', 388, 68, 'D', 'sf-d'),
    ('main_surface', 389, 318, 'D', 'sf-h'),
    ('main_surface', 390, 33, 'D', 'sf-i'),
    ('main_surface', 390, 40, 'D', 'sf-i'),
    ('main_surface', 390, 507, 'D', 'sf-i'),
    ('main_surface', 394, 40, 'D', 'sf-i'),
    ('main_surface', 394, 507, 'D', 'sf-i'),
    ('main_surface', 399, 231, 'D', 'sf-g'),
    ('main_surface', 415, 485, 'D', 'sf-j'),
    ('main_surface', 421, 143, 'D', 'sf-h'),
    ('main_surface', 438, 330, 'D', 'sf-h'),
    ('main_surface', 439, 330, 'D', 'sf-h'),
    ('main_surface', 446, 97, 'D', 'sf-a'),
    ('main_surface', 456, 463, 'D', 'sf-h'),
    ('main_surface', 459, 231, 'D', 'sf-g'),
    ('main_surface', 461, 368, 'D', 'sf-g'),
    ('main_surface', 466, 156, 'D', 'sf-j'),
    ('main_surface', 466, 479, 'D', 'sf-j'),
    ('main_surface', 466, 485, 'D', 'sf-j'),
    ('main_surface', 466, 486, 'D', 'sf-j'),
    ('main_surface', 469, 231, 'D', 'sf-g'),
    ('main_surface', 469, 318, 'D', 'sf-j'),
    ('main_surface', 469, 368, 'D', 'sf-g'),
    ('main_surface', 470, 211, 'D', 'sf-j'),
    ('main_surface', 470, 479, 'D', 'sf-j'),
    ('main_surface', 470, 485, 'D', 'sf-j'),
    ('main_surface', 470, 486, 'D', 'sf-j'),
    ('main_surface', 471, 211, 'D', 'sf-j'),
    ('main_surface', 471, 479, 'D', 'sf-j'),
    ('main_surface', 471, 485, 'D', 'sf-j'),
    ('main_surface', 471, 486, 'D', 'sf-j'),
    ('main_surface', 518, 40, 'D', 'sf-i'),
    ('main_surface', 518, 507, 'D', 'sf-i'),
    ('main_surface', 522, 152, 'D', 'sf-h'),
    ('amb_strong', 25, 372, 'D', 'as-a'),
    ('amb_strong', 27, 304, 'D', 'as-a'),
    ('amb_strong', 35, 7, 'D', 'as-b'),
    ('amb_strong', 36, 284, 'D', 'as-b'),
    ('amb_strong', 54, 192, 'D', 'as-c'),
    ('amb_strong', 54, 193, 'D', 'as-c'),
    ('amb_strong', 54, 239, 'D', 'as-c'),
    ('amb_strong', 54, 241, 'D', 'as-c'),
    ('amb_strong', 54, 248, 'D', 'as-c'),
    ('amb_strong', 54, 346, 'D', 'as-c'),
    ('amb_strong', 54, 360, 'D', 'as-c'),
    ('amb_strong', 54, 363, 'D', 'as-c'),
    ('amb_strong', 54, 364, 'D', 'as-c'),
    ('amb_strong', 54, 525, 'D', 'as-c'),
    ('amb_strong', 69, 284, 'D', 'as-b'),
    ('amb_weak_generic', 67, 210, 'D', 'aw-a'),
    ('amb_weak_generic', 67, 236, 'D', 'aw-a'),
    ('amb_weak_generic', 67, 247, 'D', 'aw-a'),
    ('amb_weak_generic', 67, 308, 'D', 'aw-a'),
    ('amb_weak_generic', 67, 309, 'D', 'aw-a'),
    ('amb_weak_generic', 67, 310, 'D', 'aw-a'),
    ('amb_weak_generic', 67, 311, 'D', 'aw-a'),
    ('amb_weak_generic', 67, 352, 'D', 'aw-a'),
    ('amb_weak_generic', 67, 361, 'D', 'aw-a'),
    ('amb_weak_generic', 67, 362, 'D', 'aw-a'),
    ('amb_weak_surface', 1, 25, 'D', 'aws-a'),
    ('amb_weak_surface', 1, 31, 'D', 'aws-a'),
    ('amb_weak_surface', 1, 248, 'D', 'aws-a'),
    ('amb_weak_surface', 1, 257, 'D', 'aws-a'),
    ('amb_weak_surface', 1, 283, 'D', 'aws-a'),
    ('amb_weak_surface', 1, 285, 'D', 'aws-a'),
    ('amb_weak_surface', 1, 291, 'D', 'aws-a'),
    ('amb_weak_surface', 1, 293, 'D', 'aws-a'),
    ('amb_weak_surface', 1, 324, 'D', 'aws-a'),
    ('amb_weak_surface', 4, 286, 'D', 'aws-a'),
    ('amb_weak_surface', 4, 288, 'D', 'aws-a'),
    ('amb_weak_surface', 4, 436, 'D', 'aws-a'),
    ('amb_weak_surface', 10, 19, 'D', 'aws-a'),
    ('amb_weak_surface', 10, 21, 'D', 'aws-a'),
    ('amb_weak_surface', 10, 32, 'D', 'aws-a'),
    ('amb_weak_surface', 10, 69, 'D', 'aws-a'),
    ('amb_weak_surface', 10, 71, 'D', 'aws-a'),
    ('amb_weak_surface', 10, 79, 'D', 'aws-a'),
    ('amb_weak_surface', 10, 214, 'D', 'aws-a'),
    ('amb_weak_surface', 10, 283, 'D', 'aws-a'),
    ('amb_weak_surface', 16, 318, 'D', 'aws-b'),
    ('amb_weak_surface', 20, 9, 'D', 'aws-b'),
    ('amb_weak_surface', 20, 446, 'D', 'aws-b'),
    ('amb_weak_surface', 21, 11, 'D', 'aws-b'),
    ('amb_weak_surface', 21, 141, 'D', 'aws-b'),
    ('amb_weak_surface', 21, 211, 'D', 'aws-b'),
    ('amb_weak_surface', 27, 231, 'D', 'aws-c'),
    ('amb_weak_surface', 28, 231, 'D', 'aws-c'),
    ('amb_weak_surface', 29, 231, 'D', 'aws-c'),
    ('amb_weak_surface', 35, 60, 'D', 'aws-d'),
    ('amb_weak_surface', 35, 68, 'D', 'aws-d'),
    ('amb_weak_surface', 39, 0, 'D', 'aws-e'),
    ('amb_weak_surface', 44, 283, 'D', 'aws-e'),
    ('amb_weak_surface', 46, 68, 'D', 'aws-d'),
    ('amb_weak_surface', 47, 61, 'D', 'aws-e'),
    ('amb_weak_surface', 47, 501, 'D', 'aws-e'),
    ('amb_weak_surface', 56, 121, 'D', 'aws-e'),
    ('amb_weak_surface', 56, 143, 'D', 'aws-e'),
    ('amb_weak_surface', 58, 0, 'D', 'aws-e'),
    ('amb_weak_surface', 58, 59, 'D', 'aws-d'),
    ('amb_weak_surface', 58, 60, 'D', 'aws-d'),
    ('amb_weak_surface', 58, 68, 'D', 'aws-d'),
    ('amb_weak_surface', 58, 486, 'D', 'aws-e'),
    ('amb_weak_surface', 59, 60, 'D', 'aws-d'),
    ('amb_weak_surface', 61, 231, 'D', 'aws-c'),
    ('amb_weak_surface', 63, 69, 'D', 'aws-f'),
    ('amb_weak_surface', 63, 207, 'D', 'aws-f'),
    ('amb_weak_surface', 63, 228, 'D', 'aws-f'),
    ('amb_weak_surface', 63, 323, 'D', 'aws-f'),
    ('amb_weak_surface', 63, 399, 'D', 'aws-f'),
    ('amb_weak_surface', 63, 459, 'D', 'aws-f'),
    ('amb_weak_surface', 66, 354, 'D', 'aws-f'),
]


CHANNELS = ("main_specific", "main_surface", "amb_strong",
            "amb_weak_generic", "amb_weak_surface")
EXPECTED = {"main_specific": 22, "main_surface": 102,
            "amb_strong": 15, "amb_weak_generic": 10,
            "amb_weak_surface": 52}
CHANNEL_TOTALS = {"main_specific": 65, "main_generic": 241,
                  "main_surface": 292, "main_overflow": 2301,
                  "amb_strong": 76, "amb_weak_generic": 355,
                  "amb_rare": 19, "amb_weak_surface": 212,
                  "amb_overflow": 1163}


def boundary_pairs(clauses, amb, analysis, amb_analysis):
    """Reproduce the generator's boundary classification,
    keeping the pairs (the generator returns only counts)."""
    def pick(pairs, dfmap, values):
        return [(a, b, ts) for a, b, ts in pairs
                if ts and all(dfmap.get(t, 0) in values
                              for t in ts)]
    strong_noth = [(a, b, ss)
                   for a, b, ss, st in amb_analysis["strong"]
                   if ss and not st]
    return {
        "main_specific": pick(analysis["pairs"],
                              analysis["df"], (2, 5)),
        "main_generic": pick(analysis["generic_pairs"],
                             analysis["df"], (6,)),
        "main_surface": pick(analysis["surface_pairs"],
                             analysis["sdf"], (2, 5)),
        "amb_strong": pick(strong_noth, analysis["df"],
                           (2, 5)),
        "amb_weak_generic": pick(
            amb_analysis["weak_generic_pairs"],
            analysis["df"], (6,)),
        "amb_weak_surface": pick(
            amb_analysis["weak_surface_pairs"],
            analysis["sdf"], (2, 5)),
    }


def nothing_category(x, y):
    if x["line"] == y["line"]:
        return "nothing_same_line"
    if x["sec_idx"] is not None and \
            x["sec_idx"] == y["sec_idx"]:
        return "nothing_same_section"
    return "nothing_diff_section"


def migration(clauses, amb, analysis, bp):
    """Destination channel if every shared boundary token
    crosses in one direction at once (for the 193
    single-token pairs one edit suffices; the 8
    multi-token pairs need every shared token to cross).
    Returns (up, down) counters keyed by channel."""
    up, down = {}, {}
    for chan in CHANNELS:
        cu, cd = collections.Counter(), collections.Counter()
        for a, b, ts in bp[chan]:
            x = clauses[a] if chan.startswith("main") \
                else amb[a]
            y = clauses[b]
            if chan.endswith("surface"):
                shared = x["surface_tokens"] & \
                    y["surface_tokens"]
                sdf = analysis["sdf"]
                rem_up = [t for t in shared
                          if 2 <= sdf[t] <= 4
                          or (sdf[t] == 5 and t not in ts)]
                over_up = [t for t in shared
                           if sdf[t] > 5
                           or (t in ts and sdf[t] == 5)]
                cu["surface" if rem_up else
                   "overflow" if over_up else
                   nothing_category(x, y)] += 1
                rem_dn = [t for t in shared
                          if 3 <= sdf[t] <= 5
                          or (sdf[t] == 2 and t not in ts)]
                over_dn = [t for t in shared if sdf[t] > 5]
                cd["surface" if rem_dn else
                   "overflow" if over_dn else
                   nothing_category(x, y)] += 1
            elif chan in ("main_specific", "amb_strong"):
                dfs = {analysis["df"][t] for t in ts}
                if dfs == {5}:
                    cu["generic" if chan == "main_specific"
                       else "weak_generic"] += 1
                    cd["stay"] += 1
                elif dfs == {2}:
                    cu["stay"] += 1
                    if chan == "amb_strong":
                        cd["rare"] += 1
                    else:
                        other = (x["obj_tokens"]
                                 & y["obj_tokens"]) - set(ts)
                        if set(x["th_emit"]) & \
                                set(y["th_emit"]):
                            cd["th_emit"] += 1
                        elif other:
                            cd["gated_shared_obj"] += 1
                        elif x["surface_tokens"] & \
                                y["surface_tokens"]:
                            cd["gated_shared_surface"] += 1
                        else:
                            cd[nothing_category(x, y)] += 1
                else:
                    cu["mixed"] += 1
                    cd["mixed"] += 1
            else:  # amb_weak_generic, df 6
                cu["stay"] += 1
                cd["strong"] += 1
        up[chan], down[chan] = dict(cu), dict(cd)
    return up, down


def validate(adj, want):
    assert len(adj) == 201, len(adj)
    got = [(c, a, b) for c, a, b, _v, _g in adj]
    assert len(set(got)) == 201, "duplicate pair"
    assert got == want, "coverage/order mismatch"
    counts = collections.Counter(v for _c, _a, _b, v, _g
                                 in adj)
    assert counts == {"D": 201}, counts
    per = collections.Counter(c for c, _a, _b, _v, _g in adj)
    assert per == EXPECTED, per
    used = set()
    for c, _a, _b, _v, gid in adj:
        assert gid in GROUPS and GROUPS[gid].strip(), gid
        prefix = {"main_specific": "ms-",
                  "main_surface": "sf-",
                  "amb_strong": "as-",
                  "amb_weak_generic": "aw-",
                  "amb_weak_surface": "aws-"}[c]
        assert gid.startswith(prefix), (c, gid)
        used.add(gid)
    assert used == set(GROUPS), "unused rationale group"
    return counts


def main():
    checks = 0
    spec = open(ex.SPEC, encoding="utf-8").read()
    assert hashlib.sha256(spec.encode()).hexdigest() == \
        SPEC_SHA256
    checks += 1
    # 1: population denominators
    _ch, _sections, clauses = ex.extract(spec)
    assert len(clauses) == 527
    assert collections.Counter(c["modality"]
                               for c in clauses) == {
        "must": 326, "mustNot": 182, "may": 12,
        "should": 6, "shouldNot": 1}
    amb, _in_marked, _in_mention = \
        ex.extract_ambiguous(spec)
    assert len(amb) == 70
    assert collections.Counter(a["amb_name"] for a in amb) \
        == {"ambPermit": 34, "ambProhib": 24,
            "ambShould": 7, "ambDuty": 5}
    analysis = ex.codeless_analysis(clauses)
    amb_analysis = ex.ambiguous_analysis(clauses, amb,
                                         analysis)
    totals = {
        "main_specific": len(analysis["pairs"]),
        "main_generic": len(analysis["generic_pairs"]),
        "main_surface": len(analysis["surface_pairs"]),
        "main_overflow": len(analysis["overflow_pairs"]),
        "amb_strong": len(amb_analysis["strong"]),
        "amb_weak_generic": len(
            amb_analysis["weak_generic_pairs"]),
        "amb_rare": len(amb_analysis["rare_pairs"]),
        "amb_weak_surface": len(
            amb_analysis["weak_surface_pairs"]),
        "amb_overflow": len(amb_analysis["overflow_pairs"]),
    }
    assert totals == CHANNEL_TOTALS, totals
    checks += 1
    # 2: generator boundary counts, reproduced pair-wise
    assert analysis["boundary"] == {
        "specific": 22, "generic": 0, "surface": 102}
    assert amb_analysis["boundary"] == {
        "strong": 15, "weak_generic": 10,
        "weak_surface": 52}
    bp = boundary_pairs(clauses, amb, analysis,
                        amb_analysis)
    assert bp["main_generic"] == []
    for chan in CHANNELS:
        assert len(bp[chan]) == EXPECTED[chan], chan
        # the generator's own counter agrees pair-wise
        dfmap = analysis["sdf"] if chan.endswith("surface") \
            else analysis["df"]
        values = (6,) if chan == "amb_weak_generic" \
            else (2, 5)
        assert ex.boundary_dependent(
            [ts for _a, _b, ts in bp[chan]], dfmap,
            values) == EXPECTED[chan]
    assert sum(EXPECTED.values()) == 201
    assert 22 + 0 + 102 == 124 and 15 + 10 + 52 == 77
    # no strong pair shares both a specific token and a
    # thEmit code, so the th anchor exclusion is empty
    assert not [(a, b) for a, b, ss, st
                in amb_analysis["strong"] if ss and st]
    checks += 1
    # 3: df shape (single-token pairs need one crossing)
    shapes = {}
    for chan in CHANNELS:
        dfmap = analysis["sdf"] if chan.endswith("surface") \
            else analysis["df"]
        shapes[chan] = collections.Counter(
            tuple(sorted(dfmap[t] for t in ts))
            for _a, _b, ts in bp[chan])
    assert shapes["main_specific"] == {
        (5,): 13, (2,): 5, (5, 5): 4}, shapes
    assert shapes["main_surface"] == {
        (5,): 78, (2,): 21, (2, 2): 1,
        (2, 2, 2, 2, 2): 1, (2, 5): 1}, shapes
    assert shapes["amb_strong"] == {(2,): 14, (5,): 1}
    assert shapes["amb_weak_generic"] == {(6,): 10}
    assert shapes["amb_weak_surface"] == {
        (2,): 29, (5,): 22, (2, 5): 1}
    ntok = collections.Counter(
        len(ts) for chan in CHANNELS
        for _a, _b, ts in bp[chan])
    assert ntok == {1: 193, 2: 7, 5: 1}, ntok
    assert collections.Counter(
        amb[a]["amb_name"] for chan in CHANNELS[2:]
        for a, _b, _ts in bp[chan]) == {
        "ambProhib": 50, "ambPermit": 20, "ambShould": 7}
    checks += 1
    # 4: belonging -- subsets of the compiler22 channel
    # category of each whole universe, disjoint from the
    # other categories by construction of the partition
    outside = ex.outside_same_line_analysis(
        clauses, amb, analysis, amb_analysis)
    assert outside["main_universe"] == 58500
    assert outside["amb_universe"] == 16080
    assert outside["main_partition"]["channel"] == 2899
    assert outside["amb_partition"]["channel"] == 1825
    main_channel = {(a, b) for rows in (
        analysis["pairs"], analysis["generic_pairs"],
        analysis["surface_pairs"],
        analysis["overflow_pairs"])
        for a, b, _t in rows}
    amb_channel = {(a, b) for rows in (
        amb_analysis["strong"],
        amb_analysis["weak_generic_pairs"],
        amb_analysis["rare_pairs"],
        amb_analysis["weak_surface_pairs"],
        amb_analysis["overflow_pairs"])
        for a, b, *_t in rows}
    assert len(main_channel) == 2899
    assert len(amb_channel) == 1825
    for chan in CHANNELS[:2]:
        assert {(a, b) for a, b, _ts in bp[chan]} \
            <= main_channel
    for chan in CHANNELS[2:]:
        assert {(a, b) for a, b, _ts in bp[chan]} \
            <= amb_channel
    checks += 1
    # 5: migration destinations under a simultaneous
    # crossing of every shared boundary token
    up, down = migration(clauses, amb, analysis, bp)
    assert up == {
        "main_specific": {"generic": 17, "stay": 5},
        "main_surface": {"overflow": 78, "surface": 24},
        "amb_strong": {"weak_generic": 1, "stay": 14},
        "amb_weak_generic": {"stay": 10},
        "amb_weak_surface": {"overflow": 22,
                             "surface": 30}}, up
    assert down == {
        "main_specific": {"gated_shared_surface": 2,
                          "gated_shared_obj": 2,
                          "nothing_same_section": 1,
                          "stay": 17},
        "main_surface": {"overflow": 4, "surface": 79,
                         "nothing_diff_section": 14,
                         "nothing_same_section": 4,
                         "nothing_same_line": 1},
        "amb_strong": {"rare": 14, "stay": 1},
        "amb_weak_generic": {"strong": 10},
        "amb_weak_surface": {"nothing_diff_section": 26,
                             "overflow": 3,
                             "surface": 23}}, down
    checks += 1
    # 6: adjudication coverage / counts / groups
    want = [(chan, a, b) for chan in CHANNELS
            for a, b, _ts in bp[chan]]
    counts = validate(ADJ, want)
    checks += 1
    # 7: negative controls -- dropped, duplicated,
    # verdict-flipped, unknown-group, channel-swapped and
    # order-shifted data must be rejected
    bads = [ADJ[:-1], ADJ[:-1] + [ADJ[0]]]
    for flipped in ("C", "T", "H"):
        bads.append([(c, a, b,
                      flipped if k == 0 else v, g)
                     for k, (c, a, b, v, g)
                     in enumerate(ADJ)])
    bads.append([(c, a, b, v, "zz-z" if k == 0 else g)
                 for k, (c, a, b, v, g) in enumerate(ADJ)])
    bads.append([("main_surface", ADJ[0][1], ADJ[0][2],
                  ADJ[0][3], ADJ[0][4])] + ADJ[1:])
    for bad in bads:
        try:
            validate(bad, want)
        except AssertionError:
            pass
        else:
            raise AssertionError("negative control accepted")
    try:
        validate(ADJ, want[1:] + want[:1])
    except AssertionError:
        pass
    else:
        raise AssertionError("shifted order accepted")
    checks += 1
    # 8: synthetic boundary definition
    dfmap = {"a": 2, "b": 5, "c": 3, "d": 6, "e": 1}
    assert ex.boundary_dependent(
        [["a"], ["b"], ["a", "b"]], dfmap, (2, 5)) == 3
    assert ex.boundary_dependent(
        [["c"], ["d"], ["e"], []], dfmap, (2, 5)) == 0
    assert ex.boundary_dependent(
        [["d"], ["b"], ["a"]], dfmap, (6,)) == 1
    checks += 1
    print(f"PASS {checks} checks: df-boundary pairs "
          f"main 124 (specific 22 / generic 0 / surface "
          f"102) + ambiguous 77 (strong 15 / weak-generic "
          f"10 / weak-surface 52) = 201, subsets of the "
          f"channel category (2899 / 1825) of universes "
          f"58500 / 16080, verdicts {dict(counts)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
