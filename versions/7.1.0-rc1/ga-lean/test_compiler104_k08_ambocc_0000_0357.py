"""K08 compiler104 system 1/4: marked ambiguous-form
occurrences x opposite-modality live clauses, token-sharing
ranks 0-357 of 1431
(reports/compiler104-k08-ambocc-0000-0357.md).

Unit decision: independent pairing of marked ambiguous forms
uses the occurrence unit (23 segments / 24 occurrences; one
segment carries both できる and できない, so a segment-level
priority kind would drop one side).  Population: the 24
occurrences of ex.marked_amb_analysis (ambProhib 11 /
ambPermit 11 / ambShould 2) x opposite-modality live clauses
(ambProhib -> must 325, ambPermit/ambShould -> mustNot 180)
= 5915 pairs.  The 10 same-segment co-occurring opposite
pairs were adjudicated at compiler39 and are excluded,
leaving 5905 unadjudicated.  Token sharing is the negation
of ex.shares_no_token, the occurrence side judged by its
segment's surface_tokens / obj_tokens / th_emit (identical
for every clause row of a segment, verified below); sharing
pairs in the unadjudicated set are 1431 (ambProhib 837 /
ambPermit 474 / ambShould 120), independently reproduced
here.  Order is (occurrence index 0..23, opposite clause
index) ascending.  The assigned slice is sharing ranks
[0, 358): occurrences 0-7 in full (8/36/94/28/36/30/52/60)
plus the first 14 of occurrence 8's 36 sharing pairs,
against 233 distinct opposite clauses.

Adjudication criteria (fixed across the four systems):
C = confirmed contradiction (same actor, condition and
object; the very act an ambiguous form permits/recommends
is prohibited by a mustNot with no exception/priority rule,
or an act an ambProhib declares impossible is required by
a must in the same scope).  T = normative tension (not a
strict contradiction, but tension remains in the same
scope).  D = no contradiction (object/condition/stage
differ, an exception/priority rule separates them, or the
ambiguous form is a condition/capability description not
acting as an independent permit/prohibition/recommendation).
H = held.  Every pair was read; rationale groups are named
in GROUPS, each pair's group is pinned in ADJ and
mechanically checked for exact coverage with zero
omission/duplication.
Result in this slice only: C 0, T 0, D 358, H 0.
Absence of obligation contradictions is NOT proven; all
other slices and the share-nothing pairs remain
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

SPEC_SHA256 = ("89d6bf8242b13a8c9177df922113b2a446428575388b"
               "62a7d68d577482f3a910")
RANK_LO, RANK_HI = 0, 358  # slice is [0, 358)
OPP = {"ambProhib": "must", "ambPermit": "mustNot",
        "ambShould": "mustNot"}
EXCLUDED = [(7, 73), (9, 144), (10, 147), (11, 151),
            (14, 223), (17, 289), (21, 448), (21, 449),
            (22, 464), (22, 465)]

GROUPS = {
    '0a': '出現0はBOMの許容（次文でファイル先頭1個のみ・トークンとして扱わないと限定され、コンパイラは無視処理が必須）である。条項73（tape動的インデックスへのTH044送出禁止）、109（同順位高位辺の走査順絞り込み禁止）、306（SHPバッチ形式）、330（昇格SHPIXへの変位直接合成禁止）、344（asm前後のシャドウ退避・復元禁止）、382（複合グリフの直接幾何アクセス禁止）、419/420（Modifyへの§5.2固定値適用禁止）はいずれも字句エンコーディングを対象とせず、BOM許容を禁止していない。',
    '1a': '近接候補群。出現1は2.5.1節の言語予約語をユーザー定義識別子として使用できないとする（同セグメントのMUST NOTが本体）。条項23（2.5.2節の組み込み識別子はIdentトークンとして生成され文脈キーワードとして照合される）は予約語とは別の識別子集合の字句扱いであり、ユーザー定義を要求しない。条項204（asmブロック内では予約語キーワードを識別子トークンとして緩和受理する）はasm内部に限定された明示的例外であり、ユーザー定義識別子の宣言を許可するものではない。条項209（組み込み識別子のPrimaryExpr単一規則パースと意味解析検証）・349（prep内未宣言識別子参照TH010）も予約語のユーザー定義使用を要求しない。',
    '1b': '条項28（不正浮動小数点リテラルTH029）、58（ゼロ多相性の適用境界）、70（動的式の定数要求文脈TH044）、215（ExprStmtとして記述可能な式の限定）、217（ForUpdateとして記述可能な式の限定）、321（PointRefへの軸明示ShiftX/ShiftY必須）、389（シフト量有効範囲）、412（stab exceptions左辺セレクタの限定）は式・文形式の規則であり、予約語をユーザー定義識別子として使うことを要求しない。',
    '1c': '条項125（抽出APIは使用メンバーを受け取れる形）、160（EdgeRef構成頂点・代表点の定義）、162（主境界Outer・副Innerの割り当て）、374（複合グリフへの輪郭セレクタ等TH032）は幾何抽出・複合グリフの規則であり、予約語の識別子使用とは対象が異なる。',
    '1d': '条項38（仮想アンカー使用前のZone0.org初期化）、192/193（未到達fpgm関数の除外と空fpgm出力スキップ）、236/237/238（localsへのスクラッチ計上と生存期間重複スロットの分離）、239（未到達関数のFDEF除外）、241（呼出深度上限TH112）、260/261（asmスタック深度算定）、263（バイトコード長TH111）、346（fpgmパラメータ・ローカルのスロット番号の文脈独立性）、360（Function ID割り当てと未到達除外）、363（PUSH FunctionID・CALL発行）、370/371（prep終了前のシャドウ保存・Graphics State復元）、403（stab展開のTH111回避）、475（stabと既存maxStorage共存不可TH073）、504（診断コード表と本文の一致）、516（数学的動作との完全一致）は生成・資源・整合性の規則であり、予約語のユーザー定義使用を要求しない。',
    '2a': '近接候補群。出現2は幾何ハンドル型をTrueType VM実行時メモリ（var・tape・fpgm関数引数・戻り値）へ格納・受け渡しできないとする（同セグメントのMUST NOTが本体）。条項35（Contourインデックスの定数必須）・36（raw_pt引数の定数必須）・205（WhenArm変位引数の定数px必須）・266/270/275（tokens・metrics・kerning右辺の定数funits必須）・322（when変位引数の定数px必須）・378（composeオフセットの定数funits必須）・398/399/411（stab interval・inject_bytecode_glitch・displacementの定数必須）・498/500（輪郭・point_indexの定数必須）はスカラー定数の要求であり、ハンドルの格納・受け渡しではない。条項39（tape宣言診断優先順位。prep/fpgm内幾何ハンドル型はTH022）・216（raw_pt文の診断優先順位）・324（when配置の診断優先順位）・326（when競合規則）・397（stab配置診断優先順位）・499（コンテキスト・権限検証優先順位）は同方向の禁止・優先順位である。条項69（ConstExpr定義）・70/71（動的式TH044と定数性優先順位）は定数式の範囲限定であり、条項359（関数パラメータ型・戻り値型はスカラープリミティブ型に限定）はハンドル受け渡し禁止と同方向である。条項464/465（注釈必須モードの型注釈要求）は型注釈の要求であり実行時格納ではない。',
    '2b': '条項37/244（仮想アンカーの非重複配置）、42/43/45（tape長・宣言スコープ・インデックス型）、47/48/56（tape非共有割当・ゼロ初期化）、49（定数インデックス範囲外TH025）、172（ブロックスコープ可視範囲）、179（void関数の暗黙returnとENDF出力）、188（複合代入左辺副作用の単回実行保証）、202/203（tape型引数の山括弧解析）、213（左辺値はvarまたはtapeインデックス式）、218（ForUpdate単独参照TH027）、236（localsへのスクラッチ計上）、243（スタックピーク算定）、308/309/310（Shiftローワリング。一時スロットへ格納するのは変位量dxというスカラーでありハンドルではない）、331（昇格SHPIX変位合成）、335/336（asm WS/RS生成時ガード）、345（Storage Area決定論的管理）、346（fpgmスロット番号）、349（未宣言識別子TH010）、360/363/364（Function ID・CALL・fpgm内asmの状態復元）、369/371（prep末尾のGraphics State復元等）、377（composeの複合グリフ生成）、384（除算ゼロガードの単一配置）、388/390/391/392/393（算術・シフト展開とガード）、403（stab TH111回避）、410（安全線形補間）、415（stab確保量会計）はスカラー値・生成・資源の規則であり、幾何ハンドルの実行時格納・受け渡しを要求しない。',
    '2c': '条項21（未終了ブロックコメントTH034）、32（16進エスケープ範囲外TH001）、76（cast正規アルゴリズム）、192/193/194（未到達fpgm除外・prep自動合成）、239/241（FDEF除外・呼出深度TH112）、245/246/247/248（asm抽象状態走査・fpgm事前解析・MayLeakAsm退避・呼出ピーク算入）、251/252/256/257（ループスタック成長判定とワークリスト）、261/263（asm深度算定・TH111）、312/315/319（PreserveNativeOutlines・INSTCTRL・Phase 3 asm条件）、506（静的資源超過の診断拒否）、519/520/524/525/526（tdiv_pos・補間・cast・後方ジャンプ・ビット選択展開の参照手順）は字句・生成・資源の規則であり対象が異なる。',
    '3a': '近接候補群。出現3はトポロジー中間エンティティ（Tokens・VerticalPair・HorizontalBar・Contour[expr]・Contour[expr].Extremes・StemPair.Width/Height）を単独の式や変数束縛の値として評価できないとする（同セグメントのMUST NOTが本体）。条項35（Contourインデックス定数必須）は中間構造へのインデックス指定の条件であり単独評価の要求ではない。条項165（軸省略Shiftの方向マッピング）は導出されたEdgeRefへのメソッド適用であり、条項209（組み込み識別子のIdentパースと意味解析検証）は中間構造の単独評価を許可しない。条項216（raw_pt文の診断優先順位）・218（ForUpdateでの単独変数参照・定数式・プロパティ参照TH027）・268（トップレベル宣言内の幾何セレクタTH022）は同方向の禁止・診断である。',
    '3b': '条項26（単位サフィックス境界）、28（不正浮動小数点TH029）、45（tapeインデックスint必須）、49（定数インデックスTH025）、62（定数剰余の特例ゼロ評価）、69（ConstExpr定義）、174（制御構文条件bool必須）、177（確定的リターン解析）、188（複合代入単回実行）、203（>>山括弧分割）、208（式の優先度・結合規則）、325（whenブロック単位First-Match）、327（when区間の閉区間評価）、353（代入の右辺評価と格納列）、361/362（引数評価順序と逆順スタック配置）は型・定数・式形式の規則であり、トポロジー中間構造の単独評価を要求しない。',
    '3c': '条項246（fpgm事前解析）、250（asm物理展開の4段階遷移）、308/309/310（Shiftローワリング。対象はPointRef・EdgeRefという具象ターゲットであり中間構造の単独評価ではない）、517（除算極値判定の排他評価）は生成手順の規則であり対象が異なる。',
    '4a': '近接候補群。出現4の「証明できる」はSafeモードでクランプを省略してよいのは添字が範囲内と静的に証明できる場合に限るというmay条項53の条件記述であり、独立した許可として働いていない。条項50（範囲外動的添字の隣接スロットアクセス禁止）は証明により範囲外でない場合と条件が分かれ、条項55（証明できないSafeアクセスを診断方式へ実装ごとに切り替える禁止）に対して証明不能時は正規クランプ列生成が必須のままである。条項73（動的インデックスへのTH044送出禁止）は省略が診断送出ではないため抵触せず、条項82（unsafe/asm由来非0/1値の波及禁止）・387（unsafe外へのガード省略波及禁止）はunsafe由来の規則でありSafe側の証明に基づく省略とは条件が異なる。条項424（ModifyでもSafeクランプ列等をそのまま適用）は同方向の規定である。',
    '4b': '「省略」の対象が異なる群。条項10（onCurve省略をon-curveとみなす禁止）は頂点入力の既定解釈、159（別ペアConstrainToを理由にAlignToGrid統合を省略する禁止）は静的拘束の統合、187（本体走査外でも名前解決を省略する禁止）は名前解決であり、範囲内証明時のtapeクランプ列省略とは対象が異なる。',
    '4c': '条項86（冪等重複へのTH203送出禁止）、97（曲線区間候補切り詰め禁止）、121/123/124（同点候補の追加キー選択・TH067化・未使用側選択使用禁止）、134（浮動小数点近似で抽出結論を変える禁止）、141（走査順依存禁止）、147（推定値の近さだけでundeterminedとする禁止）、272（ゼロ幅グリフへのTH201送出禁止）、300（TH068同時成立時のTH002報告禁止）、413（stab例外アーム脱落禁止）、496（輪郭項目不正の診断化け禁止）、497（曖昧抽出の黙った選択禁止）は幾何抽出・別診断の規則であり対象が異なる。',
    '4d': '条項223（列挙外配置・形式変更は意味論的等価性が個別に証明できる場合を除き禁止）に対し、範囲内証明時はクランプが恒等であり等価性がその証明で担保されるうえ、本許可自体が列挙された正規規則である。条項333/337（区間解析で絞れても未知書き込み分類・ガードを変える禁止）はasm WS[]の分類・生成時ガードの規則であり言語レベルtape添字のクランプ省略とは対象が異なる。条項163/306（SHPバッチ形式）、178（return整合性TH021）、212（効果不確定時の生成継続禁止。範囲内証明時は着地が確定する）、304（静的操作配置TH056）、318（MIRP形式）、357（TH019位置不変性）は段階・対象が異なる。',
    '4e': '条項491/492（部分出力残置禁止）、501（致命的エラー時の出力生成禁止）、507（実行時エラーの通常完了扱い禁止）は出力・完了扱いの限定であり、範囲内証明に基づくクランプ省略は致命的エラーや実行時エラーの黙認ではない。',
    '5a': '近接候補群。出現5の「証明できない」は証明できないSafeアクセスを診断で止める方式へ実装ごとに切り替えてはならないというmustNot条項55の条件記述であり、独立した禁止として働いていない。条項49（定数インデックス範囲外TH025）・51/52（Safeモードでは正規クランプ列生成が必須で添字は飽和する）は同段落の補完規則であり、条項54（unsafeスコープ内では証明の有無にかかわらずクランプを省略しなければならない）はunsafe内に限定された別条件である。条項448/449（保持コードの孤立参照を静的走査で証明できない場合はTH073で診断停止）はModify保持コード検査の規則であり、Safeアクセスの方式切替とは対象が異なる。',
    '5b': '条項132（抽出高速化は結果が数学的定義と一致する場合に限る）、151（精密化下限未満では推測決定せずundeterminedとする）、221（Modify未規定入力は診断停止）、425/426（Modify必須対応外は診断停止）、440/441（UPEM範囲外はTH070診断停止）、461（型不一致は計画・生成前に診断）、475（stab共存不可TH073）、506（静的資源超過の診断拒否）、515（保証対象外でも生成結果へ影響する曖昧さは診断）は実装裁量の限定・診断停止の規則であり、いずれもSafeアクセスを診断方式へ切り替えることを要求・許可していない。',
    '5c': '条項38（仮想アンカー初期化）、39（tape宣言診断優先順位）、70（動的式TH044）、77/78（UPEM cast実装とTH070）、349（未宣言識別子TH010）、384（除算ゼロガード単一配置）、390/393（シフトガード・オーバーフロー防止）、397（stab配置診断優先順位）、410（安全線形補間）、504（診断コード表一致）、516（数学的動作完全一致）は型・生成・整合性の規則であり対象が異なる。',
    '6a': '近接候補群。出現6の「認められる」はコンパイル時定数式として適格と認められる式集合ConstExprの帰納的定義の記述であり、定義自体が厳密に限定される（同セグメントのMUST）ため、任意文脈での使用許可として働いていない。条項33（幾何ハンドルの実行時格納禁止）・34（トポロジー中間構造の単独評価禁止）・40（tapeの値式単独評価・型注釈禁止）・44（tape宣言スコープ禁止）・46（tapeインデックスへの単位型・bool指定禁止）・68（単位型変数へのスカラー0直接代入禁止）はConstExpr適格性とは別の型・文脈禁止である。条項73（tapeインデックスは動的式を許容しTH044を送出しない）はConstExpr要求文脈ではない隣接文脈の明示的切り分けである。条項80/81（必須静的解析範囲の漏れ・範囲外解析根拠の診断禁止）は解析範囲の限定、267/372/382/383（トップレベル・prep/fpgm・複合グリフでの幾何操作禁止）はコンテキスト禁止、269（ConstrainTo引数への定数トークンTH036）はCVT文脈固有の禁止でありConstExpr適格性がこれを許可しない。条項422/423（Modify導入による予約語・EBNF・診断優先順位変更禁止）・424（Modifyでもtape規則をそのまま適用）は同方向の不変性規定である。',
    '6b': '条項0（再帰呼出禁止TH019）、5（輪郭入力の推測補完禁止）、11（幾何・資源診断の推測送出禁止）、24（保護識別子の宣言禁止）、59/60/61（単位型比較・ゼロ比較・bool演算禁止）、170（範囲外raw_ptの拘束述語救済禁止）、171（val再代入禁止）、173（シャドーイング禁止）、175（条件の暗黙真偽解釈禁止）、178（return整合性禁止）、180（ブロックスコープ・シャドーイング規則の実装間不変性）、187（名前解決省略禁止）、197（ブロック重複宣言禁止）、350（同名宣言・シャドーイング禁止）は型・名前・スコープの禁止であり、ConstExprの定義記述とは対象が異なる。',
    '6c': '条項86/87（静的拘束競合・Phase 3競合禁止）、101（候補にしない対の列挙）、129（Baseline/CapHeight同順位TH067禁止）、163/306（SHPバッチ形式）、168（軸跨ぎ参照のTH064化禁止）、226（保持GPOS/GSUB Lookup順序変更禁止）、227（tapeスロット重ね禁止）、231/232（正規算定上限の受理・診断禁止）、272（TH201送出禁止）、304（静的操作配置TH056）、330（昇格SHPIX変位合成禁止）、417（stab確保量の他用途流用禁止）、447（Phantom Points除外）、501（致命的エラー時出力禁止）、503（TH114送出禁止）、507（実行時エラー通常完了扱い禁止）は幾何・生成・資源・出力の禁止であり対象が異なる。',
    '7a': '近接候補群。出現7はtape要素アクセスのインデックスは動的式を許容し、定数インデックスが範囲外の場合のみTH025とする（同セグメントのmustNot条項73が動的インデックスへのTH044送出を禁止する）。条項40（tape識別子の単独評価・代入・返却・引数渡し禁止）・44（tape宣言スコープ禁止）はtape自体の扱いの禁止でありインデックス式の動的性とは対象が異なる。条項46（インデックスへの単位型・bool指定禁止TH104）に対し動的式許容はint型の範囲内であり非int型を許可しない。条項50（範囲外動的添字の隣接スロットアクセス禁止）に対してはSafeクランプ飽和・unsafe未定義動作の切り分けがあり、条項55（証明できないSafeアクセスの診断方式切替禁止）は同方向の限定である。条項82（非0/1値波及禁止）、212（効果不確定時の生成継続禁止）、223（列挙外配置・形式変更禁止）、227（tapeスロット重ね禁止）、232（正規算定上限以下のプログラムへの資源診断禁止）、240（定数・恒等式を理由とする参照取消し禁止）、333/337（区間解析で分類・ガードを変える禁止）は生成・解析の限定であり動的インデックス自体を禁止していない。条項424（Modifyでもtape規則をそのまま適用）は同方向である。',
    '7b': '条項0（再帰禁止）、11（診断推測送出禁止）、24（保護識別子宣言禁止）、33（幾何ハンドル実行時格納禁止）、59/60/61（比較・bool演算禁止）、80/81（必須静的解析範囲）、170（raw_pt救済禁止）、171（val再代入禁止）、173（シャドーイング禁止）、175（暗黙真偽解釈禁止）、178（return整合性禁止）、187（名前解決省略禁止）、197（重複宣言禁止）、267/372/382（幾何操作コンテキスト禁止）、269（定数トークンCVT文脈禁止）、350（同名宣言禁止）、357（TH019位置不変性）、376（複合グリフ輪郭点への暗黙アクセス禁止）は型・名前・コンテキストの禁止であり、tapeインデックスの動的式許容とは対象が異なる。',
    '7c': '条項86（TH203送出禁止）、97（曲線区間候補切り詰め禁止）、121/123/124（同点候補の扱い禁止）、129（Baseline/CapHeight TH067禁止）、134（近似で抽出結論を変える禁止）、141（走査順依存禁止）、147（undetermined化禁止）、163/306（SHPバッチ形式）、272（TH201送出禁止）、300（TH002報告禁止）、318（MIRP形式）、413（stab例外アーム脱落禁止）、417（stab確保量流用禁止）、491/492（部分出力禁止）、496（診断化け禁止）、497（曖昧抽出の黙った選択禁止）、501（致命的エラー時出力禁止）、503（TH114送出禁止）、507（実行時エラー通常完了扱い禁止）は幾何抽出・生成・出力の禁止であり対象が異なる。',
    '8a': '近接候補群。出現8の「保証できる」は浮動小数点や区間演算を用いる場合はしきい値との距離より小さい誤差が保証できるまで精密化し、保証できない境界では厳密演算へ切り替えなければならないというmust条項144の条件記述であり、独立した許可として働いていない。条項92（浮動小数点丸めで順序・同点・重なり判定を変える禁止）、97（曲線区間候補切り詰め禁止）、102（同一区間候補辺同士の対形成禁止）、113（数値近似誤差でしきい値結論を変える禁止）、121/123/124（同点候補の追加キー選択・TH067化・未使用側選択使用禁止）、134（浮動小数点事前判定では境界近傍を厳密判定へ落とし近似で結論を変える禁止）、141（走査順依存禁止）、142（浮動小数点近似誤差で被覆率結論を変える禁止）はすべて誤差保証・厳密演算切替の条件の内側で守られる抽出定義の限定であり、同方向である。',
    '8b': '条項50（範囲外動的添字アクセス禁止）、73（動的インデックスへのTH044送出禁止）、82（非0/1値波及禁止）、86（冪等重複へのTH203送出禁止）はtape・unsafe・静的拘束の規則であり、曲線材料判定の誤差保証条件とは対象が異なる。',
}

# (occurrence index, opposite clause index, verdict, group)
# in slice-rank order; verdict C/T/D/H as in the docstring
# (all D in this slice).
ADJ = [
    (0, 73, 'D', '0a'),
    (0, 109, 'D', '0a'),
    (0, 306, 'D', '0a'),
    (0, 330, 'D', '0a'),
    (0, 344, 'D', '0a'),
    (0, 382, 'D', '0a'),
    (0, 419, 'D', '0a'),
    (0, 420, 'D', '0a'),
    (1, 23, 'D', '1a'),
    (1, 28, 'D', '1b'),
    (1, 38, 'D', '1d'),
    (1, 58, 'D', '1b'),
    (1, 70, 'D', '1b'),
    (1, 125, 'D', '1c'),
    (1, 160, 'D', '1c'),
    (1, 162, 'D', '1c'),
    (1, 192, 'D', '1d'),
    (1, 193, 'D', '1d'),
    (1, 204, 'D', '1a'),
    (1, 209, 'D', '1a'),
    (1, 215, 'D', '1b'),
    (1, 217, 'D', '1b'),
    (1, 236, 'D', '1d'),
    (1, 237, 'D', '1d'),
    (1, 238, 'D', '1d'),
    (1, 239, 'D', '1d'),
    (1, 241, 'D', '1d'),
    (1, 260, 'D', '1d'),
    (1, 261, 'D', '1d'),
    (1, 263, 'D', '1d'),
    (1, 321, 'D', '1b'),
    (1, 346, 'D', '1d'),
    (1, 349, 'D', '1a'),
    (1, 360, 'D', '1d'),
    (1, 363, 'D', '1d'),
    (1, 370, 'D', '1d'),
    (1, 371, 'D', '1d'),
    (1, 374, 'D', '1c'),
    (1, 389, 'D', '1b'),
    (1, 403, 'D', '1d'),
    (1, 412, 'D', '1b'),
    (1, 475, 'D', '1d'),
    (1, 504, 'D', '1d'),
    (1, 516, 'D', '1d'),
    (2, 21, 'D', '2c'),
    (2, 32, 'D', '2c'),
    (2, 35, 'D', '2a'),
    (2, 36, 'D', '2a'),
    (2, 37, 'D', '2b'),
    (2, 39, 'D', '2a'),
    (2, 42, 'D', '2b'),
    (2, 43, 'D', '2b'),
    (2, 45, 'D', '2b'),
    (2, 47, 'D', '2b'),
    (2, 48, 'D', '2b'),
    (2, 49, 'D', '2b'),
    (2, 56, 'D', '2b'),
    (2, 69, 'D', '2a'),
    (2, 70, 'D', '2a'),
    (2, 71, 'D', '2a'),
    (2, 76, 'D', '2c'),
    (2, 172, 'D', '2b'),
    (2, 179, 'D', '2b'),
    (2, 188, 'D', '2b'),
    (2, 192, 'D', '2c'),
    (2, 193, 'D', '2c'),
    (2, 194, 'D', '2c'),
    (2, 202, 'D', '2b'),
    (2, 203, 'D', '2b'),
    (2, 205, 'D', '2a'),
    (2, 213, 'D', '2b'),
    (2, 216, 'D', '2a'),
    (2, 218, 'D', '2b'),
    (2, 236, 'D', '2b'),
    (2, 239, 'D', '2c'),
    (2, 241, 'D', '2c'),
    (2, 243, 'D', '2b'),
    (2, 244, 'D', '2b'),
    (2, 245, 'D', '2c'),
    (2, 246, 'D', '2c'),
    (2, 247, 'D', '2c'),
    (2, 248, 'D', '2c'),
    (2, 251, 'D', '2c'),
    (2, 252, 'D', '2c'),
    (2, 256, 'D', '2c'),
    (2, 257, 'D', '2c'),
    (2, 261, 'D', '2c'),
    (2, 263, 'D', '2c'),
    (2, 266, 'D', '2a'),
    (2, 270, 'D', '2a'),
    (2, 275, 'D', '2a'),
    (2, 308, 'D', '2b'),
    (2, 309, 'D', '2b'),
    (2, 310, 'D', '2b'),
    (2, 312, 'D', '2c'),
    (2, 315, 'D', '2c'),
    (2, 319, 'D', '2c'),
    (2, 322, 'D', '2a'),
    (2, 324, 'D', '2a'),
    (2, 326, 'D', '2a'),
    (2, 331, 'D', '2b'),
    (2, 335, 'D', '2b'),
    (2, 336, 'D', '2b'),
    (2, 345, 'D', '2b'),
    (2, 346, 'D', '2b'),
    (2, 349, 'D', '2b'),
    (2, 359, 'D', '2a'),
    (2, 360, 'D', '2b'),
    (2, 363, 'D', '2b'),
    (2, 364, 'D', '2b'),
    (2, 369, 'D', '2b'),
    (2, 371, 'D', '2b'),
    (2, 377, 'D', '2b'),
    (2, 378, 'D', '2a'),
    (2, 384, 'D', '2b'),
    (2, 388, 'D', '2b'),
    (2, 390, 'D', '2b'),
    (2, 391, 'D', '2b'),
    (2, 392, 'D', '2b'),
    (2, 393, 'D', '2b'),
    (2, 397, 'D', '2a'),
    (2, 398, 'D', '2a'),
    (2, 399, 'D', '2a'),
    (2, 403, 'D', '2b'),
    (2, 410, 'D', '2b'),
    (2, 411, 'D', '2a'),
    (2, 415, 'D', '2b'),
    (2, 464, 'D', '2a'),
    (2, 465, 'D', '2a'),
    (2, 498, 'D', '2a'),
    (2, 499, 'D', '2a'),
    (2, 500, 'D', '2a'),
    (2, 506, 'D', '2c'),
    (2, 519, 'D', '2c'),
    (2, 520, 'D', '2c'),
    (2, 524, 'D', '2c'),
    (2, 525, 'D', '2c'),
    (2, 526, 'D', '2c'),
    (3, 26, 'D', '3b'),
    (3, 28, 'D', '3b'),
    (3, 35, 'D', '3a'),
    (3, 45, 'D', '3b'),
    (3, 49, 'D', '3b'),
    (3, 62, 'D', '3b'),
    (3, 69, 'D', '3b'),
    (3, 165, 'D', '3a'),
    (3, 174, 'D', '3b'),
    (3, 177, 'D', '3b'),
    (3, 188, 'D', '3b'),
    (3, 203, 'D', '3b'),
    (3, 208, 'D', '3b'),
    (3, 209, 'D', '3a'),
    (3, 216, 'D', '3a'),
    (3, 218, 'D', '3a'),
    (3, 246, 'D', '3c'),
    (3, 250, 'D', '3c'),
    (3, 268, 'D', '3a'),
    (3, 308, 'D', '3c'),
    (3, 309, 'D', '3c'),
    (3, 310, 'D', '3c'),
    (3, 325, 'D', '3b'),
    (3, 327, 'D', '3b'),
    (3, 353, 'D', '3b'),
    (3, 361, 'D', '3b'),
    (3, 362, 'D', '3b'),
    (3, 517, 'D', '3c'),
    (4, 10, 'D', '4b'),
    (4, 50, 'D', '4a'),
    (4, 55, 'D', '4a'),
    (4, 73, 'D', '4a'),
    (4, 82, 'D', '4a'),
    (4, 86, 'D', '4c'),
    (4, 97, 'D', '4c'),
    (4, 121, 'D', '4c'),
    (4, 123, 'D', '4c'),
    (4, 124, 'D', '4c'),
    (4, 134, 'D', '4c'),
    (4, 141, 'D', '4c'),
    (4, 147, 'D', '4c'),
    (4, 159, 'D', '4b'),
    (4, 163, 'D', '4d'),
    (4, 178, 'D', '4d'),
    (4, 187, 'D', '4b'),
    (4, 212, 'D', '4d'),
    (4, 223, 'D', '4d'),
    (4, 272, 'D', '4c'),
    (4, 300, 'D', '4c'),
    (4, 304, 'D', '4d'),
    (4, 306, 'D', '4d'),
    (4, 318, 'D', '4d'),
    (4, 333, 'D', '4d'),
    (4, 337, 'D', '4d'),
    (4, 357, 'D', '4d'),
    (4, 387, 'D', '4a'),
    (4, 413, 'D', '4c'),
    (4, 424, 'D', '4a'),
    (4, 491, 'D', '4e'),
    (4, 492, 'D', '4e'),
    (4, 496, 'D', '4c'),
    (4, 497, 'D', '4c'),
    (4, 501, 'D', '4e'),
    (4, 507, 'D', '4e'),
    (5, 38, 'D', '5c'),
    (5, 39, 'D', '5c'),
    (5, 49, 'D', '5a'),
    (5, 51, 'D', '5a'),
    (5, 52, 'D', '5a'),
    (5, 54, 'D', '5a'),
    (5, 70, 'D', '5c'),
    (5, 77, 'D', '5c'),
    (5, 78, 'D', '5c'),
    (5, 132, 'D', '5b'),
    (5, 151, 'D', '5b'),
    (5, 221, 'D', '5b'),
    (5, 349, 'D', '5c'),
    (5, 384, 'D', '5c'),
    (5, 390, 'D', '5c'),
    (5, 393, 'D', '5c'),
    (5, 397, 'D', '5c'),
    (5, 410, 'D', '5c'),
    (5, 425, 'D', '5b'),
    (5, 426, 'D', '5b'),
    (5, 440, 'D', '5b'),
    (5, 441, 'D', '5b'),
    (5, 448, 'D', '5a'),
    (5, 449, 'D', '5a'),
    (5, 461, 'D', '5b'),
    (5, 475, 'D', '5b'),
    (5, 504, 'D', '5c'),
    (5, 506, 'D', '5b'),
    (5, 515, 'D', '5b'),
    (5, 516, 'D', '5c'),
    (6, 0, 'D', '6b'),
    (6, 5, 'D', '6b'),
    (6, 11, 'D', '6b'),
    (6, 24, 'D', '6b'),
    (6, 33, 'D', '6a'),
    (6, 34, 'D', '6a'),
    (6, 40, 'D', '6a'),
    (6, 44, 'D', '6a'),
    (6, 46, 'D', '6a'),
    (6, 59, 'D', '6b'),
    (6, 60, 'D', '6b'),
    (6, 61, 'D', '6b'),
    (6, 68, 'D', '6a'),
    (6, 73, 'D', '6a'),
    (6, 80, 'D', '6a'),
    (6, 81, 'D', '6a'),
    (6, 86, 'D', '6c'),
    (6, 87, 'D', '6c'),
    (6, 101, 'D', '6c'),
    (6, 129, 'D', '6c'),
    (6, 163, 'D', '6c'),
    (6, 168, 'D', '6c'),
    (6, 170, 'D', '6b'),
    (6, 171, 'D', '6b'),
    (6, 173, 'D', '6b'),
    (6, 175, 'D', '6b'),
    (6, 178, 'D', '6b'),
    (6, 180, 'D', '6b'),
    (6, 187, 'D', '6b'),
    (6, 197, 'D', '6b'),
    (6, 226, 'D', '6c'),
    (6, 227, 'D', '6c'),
    (6, 231, 'D', '6c'),
    (6, 232, 'D', '6c'),
    (6, 267, 'D', '6a'),
    (6, 269, 'D', '6a'),
    (6, 272, 'D', '6c'),
    (6, 304, 'D', '6c'),
    (6, 306, 'D', '6c'),
    (6, 330, 'D', '6c'),
    (6, 350, 'D', '6b'),
    (6, 372, 'D', '6a'),
    (6, 382, 'D', '6a'),
    (6, 383, 'D', '6a'),
    (6, 417, 'D', '6c'),
    (6, 422, 'D', '6a'),
    (6, 423, 'D', '6a'),
    (6, 424, 'D', '6a'),
    (6, 447, 'D', '6c'),
    (6, 501, 'D', '6c'),
    (6, 503, 'D', '6c'),
    (6, 507, 'D', '6c'),
    (7, 0, 'D', '7b'),
    (7, 11, 'D', '7b'),
    (7, 24, 'D', '7b'),
    (7, 33, 'D', '7b'),
    (7, 40, 'D', '7a'),
    (7, 44, 'D', '7a'),
    (7, 46, 'D', '7a'),
    (7, 50, 'D', '7a'),
    (7, 55, 'D', '7a'),
    (7, 59, 'D', '7b'),
    (7, 60, 'D', '7b'),
    (7, 61, 'D', '7b'),
    (7, 80, 'D', '7b'),
    (7, 81, 'D', '7b'),
    (7, 82, 'D', '7a'),
    (7, 86, 'D', '7c'),
    (7, 97, 'D', '7c'),
    (7, 121, 'D', '7c'),
    (7, 123, 'D', '7c'),
    (7, 124, 'D', '7c'),
    (7, 129, 'D', '7c'),
    (7, 134, 'D', '7c'),
    (7, 141, 'D', '7c'),
    (7, 147, 'D', '7c'),
    (7, 163, 'D', '7c'),
    (7, 170, 'D', '7b'),
    (7, 171, 'D', '7b'),
    (7, 173, 'D', '7b'),
    (7, 175, 'D', '7b'),
    (7, 178, 'D', '7b'),
    (7, 187, 'D', '7b'),
    (7, 197, 'D', '7b'),
    (7, 212, 'D', '7a'),
    (7, 223, 'D', '7a'),
    (7, 227, 'D', '7a'),
    (7, 232, 'D', '7a'),
    (7, 240, 'D', '7a'),
    (7, 267, 'D', '7b'),
    (7, 269, 'D', '7b'),
    (7, 272, 'D', '7c'),
    (7, 300, 'D', '7c'),
    (7, 306, 'D', '7c'),
    (7, 318, 'D', '7c'),
    (7, 333, 'D', '7a'),
    (7, 337, 'D', '7a'),
    (7, 350, 'D', '7b'),
    (7, 357, 'D', '7b'),
    (7, 372, 'D', '7b'),
    (7, 376, 'D', '7b'),
    (7, 382, 'D', '7b'),
    (7, 413, 'D', '7c'),
    (7, 417, 'D', '7c'),
    (7, 424, 'D', '7a'),
    (7, 491, 'D', '7c'),
    (7, 492, 'D', '7c'),
    (7, 496, 'D', '7c'),
    (7, 497, 'D', '7c'),
    (7, 501, 'D', '7c'),
    (7, 503, 'D', '7c'),
    (7, 507, 'D', '7c'),
    (8, 50, 'D', '8b'),
    (8, 73, 'D', '8b'),
    (8, 82, 'D', '8b'),
    (8, 86, 'D', '8b'),
    (8, 92, 'D', '8a'),
    (8, 97, 'D', '8a'),
    (8, 102, 'D', '8a'),
    (8, 113, 'D', '8a'),
    (8, 121, 'D', '8a'),
    (8, 123, 'D', '8a'),
    (8, 124, 'D', '8a'),
    (8, 134, 'D', '8a'),
    (8, 141, 'D', '8a'),
    (8, 142, 'D', '8a'),
]


def population(spec, clauses):
    live = [(i, c) for i, c in enumerate(clauses)
            if not c["mention"] and not c["historical"]]
    marked = ex.marked_amb_analysis(spec, clauses)
    occ = []
    for r in marked:
        for name, text in r["amb_forms"]:
            occ.append((len(occ), name, text, r))
    pairs, excluded, shared = [], [], []
    for oi, name, _text, r in occ:
        carrier = clauses[r["clause_idxs"][0]]
        # segment token sets are row-invariant
        for cidx in r["clause_idxs"]:
            row = clauses[cidx]
            assert row["surface_tokens"] == \
                carrier["surface_tokens"]
            assert row["obj_tokens"] == carrier["obj_tokens"]
            assert row["th_emit"] == carrier["th_emit"]
        for j, c in live:
            if c["modality"] != OPP[name]:
                continue
            pairs.append((oi, j))
            if j in r["clause_idxs"]:
                excluded.append((oi, j))
                continue
            if not ex.shares_no_token(carrier, c):
                shared.append((oi, j))
    return live, marked, occ, pairs, excluded, sorted(shared)


def validate(adj, want_pairs):
    assert len(adj) == 358, len(adj)
    got = [(oi, j) for oi, j, _v, _g in adj]
    assert len(set(got)) == 358, "duplicate pair"
    assert got == want_pairs, "coverage/order mismatch"
    counts = collections.Counter(v for _oi, _j, v, _g in adj)
    assert counts == {"D": 358}, counts
    used = set()
    for oi, _j, _v, gid in adj:
        assert gid in GROUPS and GROUPS[gid].strip(), gid
        assert int(gid.rstrip("abcdefghijklmnopqrstuvwxyz")) == oi, (oi, gid)
        used.add(gid)
    assert used == set(GROUPS), "unused rationale group"
    return counts


def main():
    checks = 0
    spec = open(ex.SPEC, encoding="utf-8").read()
    assert hashlib.sha256(spec.encode()).hexdigest() == SPEC_SHA256
    checks += 1
    # 1: clause / occurrence population denominators
    _ch, _sections, clauses = ex.extract(spec)
    assert len(clauses) == 527
    assert collections.Counter(c["modality"] for c in clauses) == {
        "must": 326, "mustNot": 182, "may": 12, "should": 6,
        "shouldNot": 1}
    live, marked, occ, pairs, excluded, shared = \
        population(spec, clauses)
    assert collections.Counter(c["modality"] for _i, c in live) == {
        "must": 325, "mustNot": 180, "may": 11, "should": 5}
    assert len(marked) == 23 and len(occ) == 24
    assert collections.Counter(name for _oi, name, _t, _r
                               in occ) == {
        "ambProhib": 11, "ambPermit": 11, "ambShould": 2}
    assert occ[8][1] == "ambPermit" and occ[9][1] == "ambProhib"
    assert occ[8][3] is occ[9][3]  # same segment, both forms
    checks += 1
    # 2: pair universe, compiler39 exclusion, sharing layer
    assert len(pairs) == 5915
    assert 11 * 325 == 3575 and 13 * 180 == 2340
    assert 3575 + 2340 == 5915
    assert excluded == EXCLUDED and len(excluded) == 10
    assert len(pairs) - len(excluded) == 5905
    assert len(shared) == 1431
    assert collections.Counter(occ[oi][1] for oi, _j
                               in shared) == {
        "ambProhib": 837, "ambPermit": 474, "ambShould": 120}
    assert 5905 - 1431 == 4474  # share-nothing remainder
    checks += 1
    # 3: assigned slice identity
    sl = shared[RANK_LO:RANK_HI]
    assert len(sl) == 358
    assert sl[0] == (0, 73) and sl[-1] == (8, 142)
    assert shared[RANK_HI] == (8, 145)
    assert collections.Counter(oi for oi, _j in sl) == {
        0: 8, 1: 36, 2: 94, 3: 28, 4: 36, 5: 30, 6: 52,
        7: 60, 8: 14}
    assert collections.Counter(oi for oi, _j in shared)[8] == 36
    assert len(set(j for _oi, j in sl)) == 233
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
        bads.append([(oi, j, flipped if k == 0 else v, g)
                     for k, (oi, j, v, g) in enumerate(ADJ)])
    bads.append([(oi, j, v, "99z" if k == 0 else g)
                 for k, (oi, j, v, g) in enumerate(ADJ)])
    for bad in bads:
        try:
            validate(bad, sl)
        except AssertionError:
            pass
        else:
            raise AssertionError("negative control accepted")
    shifted = shared[1:359]
    try:
        validate(ADJ, shifted)
    except AssertionError:
        pass
    else:
        raise AssertionError("rank-shifted slice accepted")
    checks += 1
    print(f"PASS {checks} checks: occurrences 24 "
          f"(ambProhib 11 / ambPermit 11 / ambShould 2), "
          f"pairs 5915 - excluded 10 = 5905, shared 1431, "
          f"slice ranks 0-357 (358), verdicts {dict(counts)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
