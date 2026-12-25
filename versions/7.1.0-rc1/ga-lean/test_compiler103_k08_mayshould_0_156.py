"""K08 compiler103 system 1/4: token-sharing may/should x
mustNot pairs, ranks 0-156 of 626
(reports/compiler103-k08-mayshould-0-156.md).

Self-contained: live (mention/historical excluded) may 11 /
should 5 / mustNot 180 clauses are recomputed from
ex.extract; token sharing is the negation of
ex.shares_no_token (surface token, backtick object token or
thEmit code shared).  Shared pairs are may x mustNot 424 and
should x mustNot 202, total 626 (of 1980 + 900 = 2880 pairs;
share-nothing 1556 + 698 = 2254).  Deterministic order is
(modality rank may=0 / should=1, may/should clause index in
ex.extract order, mustNot clause index in ex.extract order).
The assigned slice is ranks 0-156 (157 pairs), all may side:
clause 53 (36 pairs, ranks 0-35), 131 (55, 36-90),
431 (37, 91-127), 443 (2, 128-129) and 452 (27 of its 47
shared pairs, ranks 130-156; the remaining 20 belong to the
next slice), against 76 distinct mustNot clauses.  No should
pair falls in this slice.

Adjudication criteria (fixed across the four systems):
C = confirmed contradiction (same actor, same condition,
same object; the very act a may permits is prohibited by a
mustNot with no exception/priority rule; for should, a
same-scope collision where following the recommendation
necessarily violates the mustNot is also C, while avoidable
tension where the recommendation stays optional is counted
separately as T).  T = normative tension (not a strict
contradiction, e.g. a should recommending a prohibited act
in the same scope, but tension remains).
D = no contradiction (object/condition/stage differ, or an
exception/priority rule separates them).
H = held (undecidable from the text).
Every pair was read; rationale groups are named in GROUPS,
each pair's group is pinned in ADJ and mechanically checked
for exact coverage with zero omission/duplication.
Result in this slice only: C 0, T 0, D 157, H 0.
Absence of obligation contradictions is NOT proven; all
other slices remain unadjudicated here.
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
RANK_LO, RANK_HI = 0, 157  # slice is [0, 157)

GROUPS = {
    '53a': '近接候補群。may53はSafeモードで添字が範囲内であることを静的に証明できる場合に限りクランプ省略を許可する。条項50（範囲外動的添字で黙って隣接スロットへアクセスする禁止）は証明により範囲外でない場合と条件が分かれ、条項55（証明できないSafeアクセスを診断で止める方式へ実装ごとに切り替える禁止）に対して証明不能時は正規クランプ列生成が必須のままで診断方式への切替は許可されていない。条項73（動的インデックスへTH044を送出する禁止）は省略が診断送出ではないため抵触せず、条項82（unsafe/asm由来の非0/1値の通常意味論への波及禁止）・387（unsafe外の通常コードへガード省略を波及させる禁止）はunsafe由来の省略・波及の規則であり、Safe側で範囲内証明に基づく省略とは条件が異なる。条項424（ModifyでもSafeクランプ列とunsafe内クランプ省略をそのまま適用し、tz階層ゼロ初期化を後方ジャンプ・ループ列で代替する禁止）は本許可を含む既存規則の適用を明示する同方向の規定である。',
    '53b': '「省略」の対象が異なる群。条項10（onCurve省略をon-curveとみなす禁止）は頂点入力の既定解釈、条項159（別ペアへのConstrainToを理由に.Outer.AlignToGrid統合を省略する禁止）は静的拘束の統合、条項187（本体走査外の文法位置でも名前解決を省略する禁止）は名前解決であり、いずれも範囲内証明時のtapeクランプ列省略とは対象が異なる。',
    '53c': '条項86（冪等重複へのTH203送出禁止）、97（曲線区間候補の切り詰め禁止）、121/123/124（同点候補の追加キー選択・TH067化・未使用側選択の生成使用禁止）、134（浮動小数点近似で抽出結論を変える禁止）、141（候補の走査順依存禁止）、147（浮動小数点推定の近さだけでundeterminedとする禁止）、272（ゼロ幅グリフへのTH201送出禁止）、300（TH068同時成立時のTH002報告禁止）、413（stab例外アームを黙って落とす禁止）、496（輪郭項目不正をTH004/TH067へ化けさせる禁止）、497（曖昧抽出をヒューリスティックで黙って選ぶ禁止）は幾何抽出・別診断の規則であり、tape添字の範囲内証明と対象が異なる。',
    '53d': '近接候補を含む生成・解析不変性群。条項223（列挙外の順序・形式変更は意味論的等価性が個別に証明できる場合を除き禁止）に対し、範囲内証明時はクランプが恒等であり等価性がその証明で担保されるうえ、本許可自体が列挙された正規規則である。条項333（区間解析等で範囲を絞れても未知書き込みとして扱い実装ごとにSや診断を変える禁止）・337（区間解析で絞れてもUnknown分類・L=G・ガード挿入を変える禁止）はasm WS[]の未知書き込み分類・シャドウ対象・生成時ガードの規則であり、言語レベルtape添字のクランプ省略とは対象が異なる。条項163/306（SHPバッチ形式）、178（return整合性TH021）、212（効果不確定時の生成継続禁止TH115。範囲内証明時は当該アクセスの着地が確定する）、304（静的操作配置TH056）、318（MIRP/MDRPフラグ0x00形式）、357（TH019位置を走査順で変える禁止）は段階・対象が異なる。',
    '53e': '条項491/492（失敗時の部分出力残置禁止）、501（致命的エラー時の出力生成禁止）、507（実行時エラーを通常完了として扱う禁止）は出力・完了扱いの限定であり、範囲内証明に基づくクランプ省略は致命的エラーや実行時エラーの黙認ではない。',
    '131a': '近接候補群。may131はキャッシュ・枝刈り・早期終了・浮動小数点事前判定等による高速化を、結果（候補・構成頂点・代表点・診断）が数学的定義と一致する場合に限って許可する。条項92（浮動小数点丸めで順序・同点・重なり判定を変える禁止）、95（座標一致だけで頂点を統合する禁止）、97（曲線区間候補の切り詰め禁止）、99（原座標不一致を理由に構成頂点集合を変える禁止）、101/108/114（候補にしない対の列挙）、109（同順位高位辺を走査順で1つに絞る禁止）、111（近似で被覆率結論を変える禁止）、115/116（確定しきい値・数値の変更禁止）、121/123/124（同点候補の追加キー選択・TH067化・未使用側選択使用禁止）、134（浮動小数点事前判定では境界近傍を厳密判定へ落とし近似で結論を変える禁止。本許可の一致条件と同方向の限定）、135（作業量上限で受理可否・診断を変える禁止。早期終了は結果一致が条件であり上限による打切りではない）、138（生成段で再抽出して結果を変える禁止）、139（curve_extremeの経路別意味論禁止）、140（平坦片の自己同点競合禁止）、141（走査順依存禁止）、143（追加許容誤差禁止）、147（推定値の近さだけでundeterminedとする禁止）、149（結果を変えないundetermined対を診断理由にする禁止）、150（帯幅規範値の変更禁止）、152（表現の勝手な正規化禁止）、413（例外アーム脱落禁止）、496（輪郭項目不正の診断化け禁止）、497（曖昧抽出の黙った選択禁止）はすべて結果一致条件の内側で守られるべき抽出定義・診断の限定であり、高速化許可はこれらに反する結果変更を許可していない。',
    '131b': '実装間一致の近接群。条項4（保証対象外を理由に曖昧入力を実装依存結果へ変換する禁止）・55（証明できないSafeアクセスの方式を実装ごとに切り替える禁止）・72（表にない文脈へ定数性要求を拡張する禁止）・80/81（必須静的解析範囲で確定するものを漏らす禁止／範囲外解析だけを根拠にTH074・TH049を送出する禁止）に対し、may131の高速化は結果が数学的定義と一致する場合に限られ、実装依存の結果・受理可否・診断の相違を生む方式選択は許可範囲外である。対象もセレクタ抽出の内部計算であり、Safeアクセス方式・定数性文脈・必須静的解析範囲とは異なる。',
    '131c': '条項50（範囲外動的添字の隣接スロットアクセス禁止）、73（動的インデックスへのTH044送出禁止）、82（非0/1値の波及禁止）、163/306（SHPバッチ形式）、178（return整合性TH021）、212（効果不確定時の生成継続禁止）、223（列挙外配置・形式変更禁止。内部高速化は配置・形式の変更ではなく結果一致が条件）、232（正規算定で上限以下のプログラムへの資源診断送出禁止）・233（上限超過フォントの黙った出力禁止。抽出高速化は資源算定・出力上限を変えない）、272（TH201送出禁止）、300（TH002報告禁止）、318（MIRP形式）、333/337（解析方法・区間解析で分類・診断・ガードを変える禁止。対象はasm未知書き込みであり抽出内部計算とは異なる）、357（TH019位置不変性）、368（受け入れテストで未実装・不一致を成功扱いする禁止）は対象・段階が異なる。',
    '131d': '条項491/492（部分出力残置禁止）、501（致命的エラー時の出力生成禁止）、507（実行時エラーの通常完了扱い禁止）は出力段階の限定であり、結果一致を条件とする抽出高速化とは対象が異なる。',
    '431a': '近接候補群。may431はチェックサム不一致のみで構造が読める場合に、設定プロファイルで明示的に許可された場合に限り処理継続を許可し、その場合も出力チェックサムを再計算する。条項5（輪郭入力をソース宣言から推測して補う禁止）に対し本継続は欠落情報の推測補完ではなく、条項212（効果不確定時の生成継続・未定義動作への逃避禁止）に対しても構造が読めることと明示許可が条件であり未知効果の黙認ではない。条項491/492（部分出力残置禁止）、501（致命的エラー時の出力生成禁止）に対しては、構造として読めない入力はTH070で止まる明示的切り分けがあり、チェックサム不一致のみの明示許可継続はその例外として規定されている。条項496（輪郭項目不正をTH004/TH067へ化けさせる禁止）・497（曖昧抽出の黙った選択禁止）は、チェックサム以外の構造不正が混ざれば「不一致のみ」の条件を満たさず継続許可の範囲外である。条項507（実行時エラーの通常完了扱い禁止）はラスタライザ実行時エラーの扱いであり、入力検証段階の明示許可継続と再計算とは対象が異なる。',
    '431b': 'Modify Profile不変性の群。条項416（Continuous変位場全体をStorageへ保持する禁止）、419/420（Modify処理へ§5.2固定値を適用する禁止）、422/423（Modify導入により予約語・既存EBNF・既存診断優先順位を変更する禁止）に対し、チェックサム不一致のみの明示許可継続は固定値の適用でも言語定義・診断優先順位の変更でもなく、stab生成規則とも対象が異なる。',
    '431c': '条項86（TH203送出禁止）、97（曲線区間候補切り詰め禁止）、109（同順位高位辺の走査順絞り込み禁止）、121/123/124（同点候補の扱い）、134（近似で抽出結論を変える禁止）、141（走査順依存禁止）、147（undetermined化禁止）、272（TH201送出禁止）、300（TH002報告禁止）、413（例外アーム脱落禁止）は幾何抽出・別診断の規則であり、入力フォントのチェックサム検証と対象が異なる。',
    '431d': '条項50（範囲外添字アクセス禁止）、73（TH044送出禁止）、82（非0/1波及禁止）、163/306（SHP形式）、178（return整合性TH021）、223（列挙外配置・形式変更禁止。処理継続は配置・形式の変更ではなく出力チェックサム再計算を伴う）、318（MIRP形式）、333/337（解析不変性）、357（TH019位置不変性）、368（受け入れテスト成功扱い禁止）は対象・段階が異なる。',
    '443a': 'may443は意味論的保持（再構築可）分類のglyf/loca/hmtx/post/maxp/headを5.7.5.2・5.7.8の規則で再構築してよいとする（無変更グリフの輪郭・メトリクス・グリフ名は保持）。条項127（Outerを常に左境界とする禁止）は幾何セレクタの左右判定、条項182（シャドーイング可否を文脈で変える禁止）は名前解決の規則であり、テーブル再構築の許可とは対象が異なる。',
    '452a': '近接候補群。may452は保持コードをPUSHオペランド実デコード走査で検査し、(i)CALL/LOOPCALL・FDEF範囲、(ii)CVT参照命令、(iii)Storage割当が0へ戻る場合のWS/RS、(iv)IDEF/DEBUG/GETVARIATION/予約opcode/切断PUSH/対応しないFDEF・ENDF/読めない複合グリフ命令列の不在等を全て満たす場合に限り受理を許可する（オペランド値がopcode値と一致しても参照とはみなさない）。条項95（座標一致だけで頂点を統合する禁止）は幾何頂点の同一性であり、デコード上のオペランド/opcode区別とは対象が異なる。条項211（パス依存スタック深度を黙って残す禁止）・212（効果不確定時の生成継続禁止）に対し、証明不能・条件不充足はTH073で止まるため未知の黙認ではない。条項222（物理配置選択で受理可否・資源診断・生成意味論を変える禁止）・223（列挙外配置・形式変更禁止）に対し本受理条件は配置選択ではなく列挙された静的証明範囲そのものである。条項226（保持GPOS/GSUBのLookup順序変更禁止）は整形テーブル保持の規則、条項231（小さい実生成を理由に正規算定で上限超過のプログラムを受理する禁止）は資源上限判定であり、本許可は資源診断を免除せず孤立参照の有無だけを対象とする。条項240（定数オペランド・代数恒等式を理由に参照を取り消す禁止）に対し、PUSHオペランド値の一致を参照とみなさないのは実デコードによる命令境界の確定であり、実在するCALL/CVT/WS/RS等の参照の取消しではない。',
    '452b': '条項86（TH203送出禁止）、97（曲線区間候補切り詰め禁止）、99（構成頂点集合変更禁止）、121/123/124（同点候補の扱い）、134（近似で抽出結論を変える禁止）、141（走査順依存禁止）、147（undetermined化禁止）、168（軸跨ぎ参照の輪をTH064とする禁止）、272（TH201送出禁止）、300（TH002報告禁止）は幾何抽出・別診断の規則であり、保持コードの孤立参照検査と対象が異なる。',
    '452c': '条項50（範囲外添字アクセス禁止）、73（TH044送出禁止）、82（非0/1波及禁止）、84（通常コードでの非0/1生成禁止。保持コードの受理検査は非0/1値を生成しない）、163/306（SHPバッチ形式）、178（return整合性TH021）は対象・段階が異なる。',
}

# (modality_rank, may/should_idx, mustNot_idx, verdict, group)
# in slice-rank order; verdict C/T/D/H as in the docstring
# (all D in this slice).
ADJ = [
    (0, 53, 10, 'D', '53b'),
    (0, 53, 50, 'D', '53a'),
    (0, 53, 55, 'D', '53a'),
    (0, 53, 73, 'D', '53a'),
    (0, 53, 82, 'D', '53a'),
    (0, 53, 86, 'D', '53c'),
    (0, 53, 97, 'D', '53c'),
    (0, 53, 121, 'D', '53c'),
    (0, 53, 123, 'D', '53c'),
    (0, 53, 124, 'D', '53c'),
    (0, 53, 134, 'D', '53c'),
    (0, 53, 141, 'D', '53c'),
    (0, 53, 147, 'D', '53c'),
    (0, 53, 159, 'D', '53b'),
    (0, 53, 163, 'D', '53d'),
    (0, 53, 178, 'D', '53d'),
    (0, 53, 187, 'D', '53b'),
    (0, 53, 212, 'D', '53d'),
    (0, 53, 223, 'D', '53d'),
    (0, 53, 272, 'D', '53c'),
    (0, 53, 300, 'D', '53c'),
    (0, 53, 304, 'D', '53d'),
    (0, 53, 306, 'D', '53d'),
    (0, 53, 318, 'D', '53d'),
    (0, 53, 333, 'D', '53d'),
    (0, 53, 337, 'D', '53d'),
    (0, 53, 357, 'D', '53d'),
    (0, 53, 387, 'D', '53a'),
    (0, 53, 413, 'D', '53c'),
    (0, 53, 424, 'D', '53a'),
    (0, 53, 491, 'D', '53e'),
    (0, 53, 492, 'D', '53e'),
    (0, 53, 496, 'D', '53c'),
    (0, 53, 497, 'D', '53c'),
    (0, 53, 501, 'D', '53e'),
    (0, 53, 507, 'D', '53e'),
    (0, 131, 4, 'D', '131b'),
    (0, 131, 50, 'D', '131c'),
    (0, 131, 55, 'D', '131b'),
    (0, 131, 72, 'D', '131b'),
    (0, 131, 73, 'D', '131c'),
    (0, 131, 80, 'D', '131b'),
    (0, 131, 81, 'D', '131b'),
    (0, 131, 82, 'D', '131c'),
    (0, 131, 86, 'D', '131a'),
    (0, 131, 92, 'D', '131a'),
    (0, 131, 95, 'D', '131a'),
    (0, 131, 97, 'D', '131a'),
    (0, 131, 99, 'D', '131a'),
    (0, 131, 101, 'D', '131a'),
    (0, 131, 108, 'D', '131a'),
    (0, 131, 109, 'D', '131a'),
    (0, 131, 111, 'D', '131a'),
    (0, 131, 114, 'D', '131a'),
    (0, 131, 115, 'D', '131a'),
    (0, 131, 116, 'D', '131a'),
    (0, 131, 121, 'D', '131a'),
    (0, 131, 123, 'D', '131a'),
    (0, 131, 124, 'D', '131a'),
    (0, 131, 134, 'D', '131a'),
    (0, 131, 135, 'D', '131a'),
    (0, 131, 138, 'D', '131a'),
    (0, 131, 139, 'D', '131a'),
    (0, 131, 140, 'D', '131a'),
    (0, 131, 141, 'D', '131a'),
    (0, 131, 143, 'D', '131a'),
    (0, 131, 147, 'D', '131a'),
    (0, 131, 149, 'D', '131a'),
    (0, 131, 150, 'D', '131a'),
    (0, 131, 152, 'D', '131a'),
    (0, 131, 163, 'D', '131c'),
    (0, 131, 178, 'D', '131c'),
    (0, 131, 212, 'D', '131c'),
    (0, 131, 223, 'D', '131c'),
    (0, 131, 232, 'D', '131c'),
    (0, 131, 233, 'D', '131c'),
    (0, 131, 272, 'D', '131c'),
    (0, 131, 300, 'D', '131c'),
    (0, 131, 306, 'D', '131c'),
    (0, 131, 318, 'D', '131c'),
    (0, 131, 333, 'D', '131c'),
    (0, 131, 337, 'D', '131c'),
    (0, 131, 357, 'D', '131c'),
    (0, 131, 368, 'D', '131c'),
    (0, 131, 413, 'D', '131a'),
    (0, 131, 491, 'D', '131d'),
    (0, 131, 492, 'D', '131d'),
    (0, 131, 496, 'D', '131a'),
    (0, 131, 497, 'D', '131a'),
    (0, 131, 501, 'D', '131d'),
    (0, 131, 507, 'D', '131d'),
    (0, 431, 5, 'D', '431a'),
    (0, 431, 50, 'D', '431d'),
    (0, 431, 73, 'D', '431d'),
    (0, 431, 82, 'D', '431d'),
    (0, 431, 86, 'D', '431c'),
    (0, 431, 97, 'D', '431c'),
    (0, 431, 109, 'D', '431c'),
    (0, 431, 121, 'D', '431c'),
    (0, 431, 123, 'D', '431c'),
    (0, 431, 124, 'D', '431c'),
    (0, 431, 134, 'D', '431c'),
    (0, 431, 141, 'D', '431c'),
    (0, 431, 147, 'D', '431c'),
    (0, 431, 163, 'D', '431d'),
    (0, 431, 178, 'D', '431d'),
    (0, 431, 212, 'D', '431a'),
    (0, 431, 223, 'D', '431d'),
    (0, 431, 272, 'D', '431c'),
    (0, 431, 300, 'D', '431c'),
    (0, 431, 306, 'D', '431d'),
    (0, 431, 318, 'D', '431d'),
    (0, 431, 333, 'D', '431d'),
    (0, 431, 337, 'D', '431d'),
    (0, 431, 357, 'D', '431d'),
    (0, 431, 368, 'D', '431d'),
    (0, 431, 413, 'D', '431c'),
    (0, 431, 416, 'D', '431b'),
    (0, 431, 419, 'D', '431b'),
    (0, 431, 420, 'D', '431b'),
    (0, 431, 422, 'D', '431b'),
    (0, 431, 423, 'D', '431b'),
    (0, 431, 491, 'D', '431a'),
    (0, 431, 492, 'D', '431a'),
    (0, 431, 496, 'D', '431a'),
    (0, 431, 497, 'D', '431a'),
    (0, 431, 501, 'D', '431a'),
    (0, 431, 507, 'D', '431a'),
    (0, 443, 127, 'D', '443a'),
    (0, 443, 182, 'D', '443a'),
    (0, 452, 50, 'D', '452c'),
    (0, 452, 73, 'D', '452c'),
    (0, 452, 82, 'D', '452c'),
    (0, 452, 84, 'D', '452c'),
    (0, 452, 86, 'D', '452b'),
    (0, 452, 95, 'D', '452a'),
    (0, 452, 97, 'D', '452b'),
    (0, 452, 99, 'D', '452b'),
    (0, 452, 121, 'D', '452b'),
    (0, 452, 123, 'D', '452b'),
    (0, 452, 124, 'D', '452b'),
    (0, 452, 134, 'D', '452b'),
    (0, 452, 141, 'D', '452b'),
    (0, 452, 147, 'D', '452b'),
    (0, 452, 163, 'D', '452c'),
    (0, 452, 168, 'D', '452b'),
    (0, 452, 178, 'D', '452c'),
    (0, 452, 211, 'D', '452a'),
    (0, 452, 212, 'D', '452a'),
    (0, 452, 222, 'D', '452a'),
    (0, 452, 223, 'D', '452a'),
    (0, 452, 226, 'D', '452a'),
    (0, 452, 231, 'D', '452a'),
    (0, 452, 240, 'D', '452a'),
    (0, 452, 272, 'D', '452b'),
    (0, 452, 300, 'D', '452b'),
    (0, 452, 306, 'D', '452c'),
]


def population(clauses):
    live = [(i, c) for i, c in enumerate(clauses)
            if not c["mention"] and not c["historical"]]
    may = [(i, c) for i, c in live if c["modality"] == "may"]
    should = [(i, c) for i, c in live
              if c["modality"] == "should"]
    must_not = [(i, c) for i, c in live
                if c["modality"] == "mustNot"]
    pairs = []
    for rank, group in ((0, may), (1, should)):
        for i, c in group:
            for j, d in must_not:
                if not ex.shares_no_token(c, d):
                    pairs.append((rank, i, j))
    return live, may, should, must_not, sorted(pairs)


def validate(adj, want_pairs):
    assert len(adj) == 157, len(adj)
    got = [(r, i, j) for r, i, j, _v, _g in adj]
    assert len(set(got)) == 157, "duplicate pair"
    assert got == want_pairs, "coverage/order mismatch"
    counts = collections.Counter(v for _r, _i, _j, v, _g in adj)
    assert counts == {"D": 157}, counts
    used = set()
    for _r, i, _j, _v, gid in adj:
        assert gid in GROUPS and GROUPS[gid].strip(), gid
        assert int(gid.rstrip("abcdefghijklmnopqrstuvwxyz")) == i, (i, gid)
        used.add(gid)
    assert used == set(GROUPS), "unused rationale group"
    return counts


def main():
    checks = 0
    spec = open(ex.SPEC, encoding="utf-8").read()
    assert hashlib.sha256(spec.encode()).hexdigest() == SPEC_SHA256
    checks += 1
    # 1: clause population denominators
    _ch, _sections, clauses = ex.extract(spec)
    assert len(clauses) == 527
    assert collections.Counter(c["modality"] for c in clauses) == {
        "must": 326, "mustNot": 182, "may": 12, "should": 6,
        "shouldNot": 1}
    live, may, should, must_not, shared = population(clauses)
    assert collections.Counter(c["modality"] for _i, c in live) == {
        "must": 325, "mustNot": 180, "may": 11, "should": 5}
    assert [i for i, _c in may] == [
        53, 131, 431, 443, 452, 453, 454, 455, 474, 476, 487]
    assert [i for i, _c in should] == [136, 154, 296, 375, 512]
    assert len(must_not) == 180
    checks += 1
    # 2: shared / share-nothing layer counts
    assert len(shared) == 626
    assert collections.Counter(p[0] for p in shared) == {
        0: 424, 1: 202}
    assert 11 * 180 == 1980 and 5 * 180 == 900
    assert 1980 - 424 == 1556 and 900 - 202 == 698
    assert 1556 + 698 == 2254 and 626 + 2254 == 2880
    checks += 1
    # 3: assigned slice identity
    sl = shared[RANK_LO:RANK_HI]
    assert len(sl) == 157 and all(p[0] == 0 for p in sl)
    assert sl[0] == (0, 53, 10) and sl[-1] == (0, 452, 306)
    assert shared[RANK_HI] == (0, 452, 318)
    assert collections.Counter(p[1] for p in sl) == {
        53: 36, 131: 55, 431: 37, 443: 2, 452: 27}
    assert collections.Counter(p[1] for p in shared
                               if p[0] == 0)[452] == 47
    assert len(set(p[2] for p in sl)) == 76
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
        bads.append([(r, i, j, flipped if k == 0 else v, g)
                     for k, (r, i, j, v, g) in enumerate(ADJ)])
    bads.append([(r, i, j, v, "99z" if k == 0 else g)
                 for k, (r, i, j, v, g) in enumerate(ADJ)])
    for bad in bads:
        try:
            validate(bad, sl)
        except AssertionError:
            pass
        else:
            raise AssertionError("negative control accepted")
    shifted = shared[1:158]
    try:
        validate(ADJ, shifted)
    except AssertionError:
        pass
    else:
        raise AssertionError("rank-shifted slice accepted")
    checks += 1
    print(f"PASS {checks} checks: live may 11 / should 5 / "
          f"mustNot 180, shared 626 (may 424 + should 202), "
          f"slice ranks 0-156 (157, all may), "
          f"verdicts {dict(counts)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
