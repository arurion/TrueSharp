"""K08 compiler103 system 4/4: may/should x mustNot token-sharing
pairs, ranks 470-625 of 626
(reports/compiler103-k08-mayshould-470-625.md).

Self-contained: live clauses are recomputed from the spec with
extract_semantic71.extract() (mention/historical excluded):
may 11, should 5, mustNot 180.  Token sharing is the negation
of ex.shares_no_token.  Shared pairs are may x mustNot 424 of
1980 and should x mustNot 202 of 900, total 626, sorted by
(modality order may=0/should=1, may/should clause index in
extract order, mustNot clause index in extract order).  The
assigned slice is ranks 470-625 inclusive ([470, 626)): 156
pairs, all should x mustNot -- should154 (33 of its 36 shared
pairs; the first 3 belong to the previous slice), should296
(58, all), should375 (29, all), should512 (36, all) --
against 63 distinct mustNot clauses.

Adjudication criteria (fixed across the four systems):
C = confirmed contradiction (same actor, same condition, same
object; for should, following the recommendation necessarily
violates mustNot in the same scope); T = normative tension
(same-scope recommendation of a prohibited act that is not a
strict contradiction, including avoidable tension); D = no
contradiction (object/condition/stage differ, or an exception
or priority rule separates them); H = held (undecidable from
the text).  Every pair was read; rationale groups are named
in GROUPS and each pair group is pinned in ADJ, mechanically
checked for exact coverage with zero omission/duplication:
C 0; T 0; D 156; H 0 -- within this slice only.  Absence of
obligation contradictions is NOT proven; all other slices
remain unadjudicated here.  No GA / freeze / completion
declaration.  Spec SHA-256
d46f7e44dfe66ba29f9b886948199748394094c04539f216861baa1abcdd590f.
"""

import collections
import hashlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import extract_semantic71 as ex

SPEC_SHA256 = ("e0de0fb6c29f511037a21d472e27336cab04a15a13e8"
               "d2028955f5260cf06955")
RANK_LO, RANK_HI = 470, 626  # slice is [470, 626), ranks 470-625

GROUPS = {
    '154a': '近接候補群。should154はTH004／TH067診断で、方向メンバー付きPointRefとしてのContour[i].Extremes、unsafe(RawPoints)のraw_pt、コンポーネント側グリフへのヒント付与など明示指定への誘導を含める推奨である。条項170（範囲外raw_ptを拘束述語で救済する禁止）、267（トップレベル幾何TH022・複合TH032）、304（静的操作配置TH056／TH022／TH032）、372（prep／fpgm／トップレベル幾何TH022）、376（複合グリフ輪郭点への暗黙アクセス禁止）、382／383（複合グリフ直接幾何・compose前幾何TH032）、447（Phantom PointsをContour・抽出等へ含める禁止）、486（輪郭数0グリフの生成命令を保存・算入する禁止）に対し、誘導は合法な文脈・範囲・対象を前提とし、禁止文脈では文脈禁止診断が先行する。コンポーネント側への誘導は複合グリフ直接アクセスの回避先であり、範囲外参照・Phantom算入・輪郭数0への生成命令保存を推奨するものではない。したがって推奨に従うことが必然的に禁止違反になる同一範囲の衝突はなく、禁止行為そのものを推奨する緊張もない。',
    '154b': '条項55（証明できないSafeアクセス方式を実装ごとに切り替える禁止）、135（作業量上限で受理可否・診断を変える禁止）、149（結果を変えないundetermined対を診断理由にする禁止）、152（表現の正規化を実装が勝手に行う禁止）、232（正規算定で上限以下への資源診断送出禁止）、272（ゼロ幅グリフへのTH201送出禁止）、300（TH068同時成立時のTH002報告禁止）、333（解析方法でSや診断を変える禁止）は診断の確定方法・別診断の規則である。should154は確定した診断文面へ誘導を含める推奨であり、アクセス方式・受理可否・診断コード・抽出結果を変更せず、効果のないundetermined対を診断理由にもしない。明示指定は利用者のソース変更であって実装による表現正規化ではない。',
    '154c': '条項82（unsafe／asm由来の非0/1値を通常コード意味論へ影響させる禁止）、173／350（シャドーイング禁止）、184（unsafeフラグを関数呼出先・グリフ境界を越えて自動継承する禁止）、186（輪郭数0グリフで抽出省略を理由に素通りさせる禁止）、187（本体走査外の文法位置で名前解決を省略する禁止）、387（unsafe外の通常コードへガード省略を波及させる禁止）、424（tape階層ゼロ初期化を後方ジャンプ・ループ列で代替する禁止等）はunsafe・スコープ・名前解決の規則である。unsafe(RawPoints)への誘導は明示権限の使用であり、非0/1波及・ガード省略波及・フラグ自動継承・シャドーイング・名前解決省略・抽出省略を推奨しない。移行先では権限・名前解決をその文脈で満たすことが前提である。',
    '154d': '条項86（静的拘束競合の上書き・冪等重複へのTH203送出禁止）、197（tokens／prep／fpgm／kerning等の重複宣言禁止）、227（グローバルtapeとグリフtapeのスロット重ね禁止）、284（U+FFFFのcmap格納禁止）、343（復元対象部分集合のみの復元最適化禁止）、368（受け入れテストで未実装・不一致を成功扱いする禁止）、417（stab確保量を他のローカル・tape等と重ねる禁止）、514（壊れたフォント・部分出力の生成禁止）は対象・段階が異なる。診断への誘導文追加はこれらの行為を推奨せず、生成・出力を許可するものでもない。',
    '296a': '近接候補群。should296は輪郭数0の単純グリフで計算結果を使いたい場合に、有輪郭グリフ、prep、または明示的に対象を持つ別グリフへ移すよう診断で誘導する推奨である。条項5（輪郭入力をソース宣言から推測補完する禁止）、44（fn内部・ネスト制御構文・prep／compute内・unsafe内部でのtape宣言禁止）、186（輪郭数0グリフの抽出省略素通り禁止）、223（列挙外の配置・形式変更禁止）、267／372（トップレベル・prep・fpgm幾何TH022）、304（静的操作配置TH056／TH022／TH032）、376／382／383（複合グリフ輪郭点暗黙アクセス・直接幾何・compose前幾何の禁止TH032）、447（Phantom Points算入禁止）、486（輪郭数0生成命令の保存・算入禁止）に対し、移行先は計算の性質に応じた選択肢の列挙であり、幾何依存の計算は有輪郭・コンポーネント側単純グリフ、純粋計算はprep等、合法な対象へ移すことが前提である。明示的対象への移行は推測補完ではなく、prepでのtape宣言・幾何記述、複合グリフ直接幾何、Phantom算入、輪郭数0への保存を推奨しない。推奨に従うと必然的に違反する同一範囲の衝突はなく、禁止行為そのものの推奨でもない。',
    '296b': '条項11（輪郭項目欠落等に依存する幾何・資源診断の推測送出禁止）、55（Safeアクセス方式の実装間切替禁止）、97（曲線区間候補の切り詰め禁止）、121（同点候補を追加キーで選ぶ禁止）、123／124（使用メンバー一致時のTH067化・未使用側選択結果の使用禁止）、134（浮動小数点近似で結論を変える禁止）、135（作業量上限で受理可否・診断を変える禁止）、141（候補の走査順依存禁止）、147（浮動小数点推定値の近さだけでundeterminedとする禁止）、149（結果を変えないundetermined対を診断理由にする禁止）、152（表現正規化禁止）、232（上限以下への資源診断送出禁止）、272（ゼロ幅グリフへのTH201送出禁止）、300（TH068同時成立時のTH002報告禁止）、333／337（解析方法・区間解析で分類・診断・ガードを変える禁止）、357（TH019位置を走査順・宣言順で変える禁止）、413（stab例外アームを黙って落とす禁止）、496（輪郭項目不正をTH004／TH067へ化けさせる禁止）、497（曖昧抽出をヒューリスティックで黙って選ぶ禁止）は抽出・診断確定の規則である。should296はTH069文脈の診断誘導であり、抽出候補・診断コード・分類・ガードを変更せず、推測診断や曖昧選択を行わない。',
    '296c': '条項50（動的添字範囲外で隣接スロットへ黙ってアクセスする禁止）、73（tape動的インデックスへのTH044送出禁止）、82（unsafe／asm由来非0/1値の通常意味論への波及禁止）、168（軸跨ぎ参照の輪をTH064にする禁止）、173／350（シャドーイング禁止）、178（return整合性TH021）、184（unsafeフラグ自動継承禁止）、197（重複宣言禁止）、227（tapeスロット重ね禁止）、284（U+FFFFのcmap格納禁止）、417（stab確保量重ね禁止）は移行先でも適用されるスコープ・型・割当の規則である。計算の移行推奨はこれらの違反を推奨せず、移行先の文脈で満たすことが前提である。',
    '296d': '条項86（静的拘束競合の上書き・冪等重複へのTH203送出禁止）、163／306（SHP／SLOOP出力形式）、212（効果不確定時の生成継続・未定義動作への逃避禁止）、318（MIRP／MDRPフラグ0x00形式）、330（SHPIX変位量のインラインプッシュ禁止）、343（部分復元最適化禁止）、368（受け入れテスト成功扱い禁止）、491／492（部分出力を残す禁止）、501（致命的エラー時の出力生成禁止）、507（実行時エラーの通常完了扱い禁止）、514（壊れたフォント・部分出力生成禁止）は生成・出力段階の限定である。診断で移行を誘導することは生成継続や出力を許可せず、移行後の合法なプログラムにも形式・出力規則が適用される。',
    '375a': '近接候補群。should375は複合グリフへの直接輪郭セレクタ・raw_pt・when・stab使用時のTH032診断で、コンポーネント側の単純グリフへヒントを付与するよう誘導する推奨である。条項267／372（トップレベル・prep・fpgm幾何TH022）、304（静的操作配置TH056／TH022／TH032）、376（複合グリフ輪郭点への暗黙アクセス禁止）、382／383（複合グリフ直接幾何・compose前幾何TH032）、447（Phantom Points算入禁止）、486（輪郭数0生成命令の保存・算入禁止）に対し、コンポーネント側単純グリフへの誘導は禁止の回避先そのものであり同方向である。禁止文脈での幾何記述、暗黙アクセス、Phantom算入、輪郭数0への保存を推奨しない。したがって同一範囲の衝突も禁止行為推奨の緊張もない。',
    '375b': '条項55（Safeアクセス方式の実装間切替禁止）、135（作業量上限で受理可否・診断を変える禁止）、149（結果を変えないundetermined対を診断理由にする禁止）、152（表現正規化禁止）、232（上限以下への資源診断送出禁止）、272（ゼロ幅グリフへのTH201送出禁止）、300（TH068同時成立時のTH002報告禁止）、333（解析方法でSや診断を変える禁止）は診断確定・別診断の規則である。should375はTH032診断文面への誘導追加であり、診断コード・受理可否・抽出結果を変更しない。',
    '375c': '条項44（tape宣言スコープ禁止）、184（unsafeフラグ自動継承禁止）、186（輪郭数0グリフの抽出省略素通り禁止）、197（重複宣言禁止）、227（tapeスロット重ね禁止）、350（シャドーイング禁止）はコンポーネント側でも適用される規則である。ヒント付与先の誘導はtape宣言違反・フラグ継承・抽出省略・重複宣言・スロット重ね・シャドーイングを推奨せず、対象グリフの文脈で権限と名前解決を満たすことが前提である。',
    '375d': '条項11（輪郭項目依存の推測診断禁止）、86（静的拘束競合の上書き・冪等重複へのTH203送出禁止）、284（U+FFFFのcmap格納禁止）、343（部分復元最適化禁止）、368（受け入れテスト成功扱い禁止）、417（stab確保量重ね禁止）、514（壊れたフォント・部分出力生成禁止）は対象・段階が異なる。TH032診断への誘導は推測診断・生成・出力を許可しない。',
    '512a': '近接候補群。should512は7.2節10項のセレクタ抽出保証範囲で、診断にContour[i].Extremes、unsafe(RawPoints)のraw_pt、コンポーネント側グリフへのヒント付与など明示指定への誘導を含める推奨であり、should154と同文である。条項34（Contour[expr].Extremes等の中間構造を単独の式や変数束縛の値として評価する禁止）に対し、誘導のContour[i].Extremesは方向メンバー付きPointRef（Contour[i].Extremes.Top等）への明示指定の略記であり、中間構造の単独評価・束縛を推奨しない。条項170（範囲外raw_pt救済禁止）、267／372（トップレベル・prep・fpgm幾何TH022）、304（静的操作配置TH056／TH022／TH032）、376／382／383（複合グリフ暗黙アクセス・直接幾何・compose前幾何の禁止）、447（Phantom Points算入禁止）、486（輪郭数0生成命令の保存・算入禁止）に対しても、誘導は合法な文脈・範囲・対象を前提とし、禁止文脈では文脈禁止が先行する。コンポーネント側への誘導は回避先であり、推奨に従うと必然的に違反する衝突も禁止行為推奨の緊張もない。',
    '512b': '条項11（輪郭項目欠落等に依存する幾何・資源診断の推測送出禁止）、55（Safeアクセス方式の実装間切替禁止）、135（作業量上限で受理可否・診断を変える禁止）、149（結果を変えないundetermined対を診断理由にする禁止）、152（表現正規化禁止）、232（上限以下への資源診断送出禁止）、272（ゼロ幅グリフへのTH201送出禁止）、300（TH068同時成立時のTH002報告禁止）、333（解析方法でSや診断を変える禁止）は診断確定・別診断の規則である。should512は確定した抽出診断への誘導文追加であり、推測診断・診断コード変更・表現正規化を行わない。',
    '512c': '条項44（tape宣言スコープ禁止）、82（unsafe／asm由来非0/1値の通常意味論への波及禁止）、173／350（シャドーイング禁止）、184（unsafeフラグ自動継承禁止）、186（輪郭数0グリフの抽出省略素通り禁止）、187（本体走査外で名前解決を省略する禁止）、387（unsafe外へのガード省略波及禁止）、424（tape階層ゼロ初期化の代替禁止等）はunsafe・スコープ・名前解決の規則である。明示指定への誘導はこれらの違反を推奨せず、移行先・対象文脈で権限と名前解決を満たすことが前提である。',
    '512d': '条項86（静的拘束競合の上書き・冪等重複へのTH203送出禁止）、197（重複宣言禁止）、227（tapeスロット重ね禁止）、284（U+FFFFのcmap格納禁止）、343（部分復元最適化禁止）、368（受け入れテスト成功扱い禁止）、417（stab確保量重ね禁止）、514（壊れたフォント・部分出力生成禁止）は対象・段階が異なる。診断への誘導文追加はこれらの行為・生成・出力を推奨しない。',
}

# (should_idx, mustNot_idx, verdict, group) in slice-rank order;
# verdict C/T/D/H as in the module docstring (all D here).
ADJ = [
    (154, 55, 'D', '154b'),
    (154, 82, 'D', '154c'),
    (154, 86, 'D', '154d'),
    (154, 135, 'D', '154b'),
    (154, 149, 'D', '154b'),
    (154, 152, 'D', '154b'),
    (154, 170, 'D', '154a'),
    (154, 173, 'D', '154c'),
    (154, 184, 'D', '154c'),
    (154, 186, 'D', '154c'),
    (154, 187, 'D', '154c'),
    (154, 197, 'D', '154d'),
    (154, 227, 'D', '154d'),
    (154, 232, 'D', '154b'),
    (154, 267, 'D', '154a'),
    (154, 272, 'D', '154b'),
    (154, 284, 'D', '154d'),
    (154, 300, 'D', '154b'),
    (154, 304, 'D', '154a'),
    (154, 333, 'D', '154b'),
    (154, 343, 'D', '154d'),
    (154, 350, 'D', '154c'),
    (154, 368, 'D', '154d'),
    (154, 372, 'D', '154a'),
    (154, 376, 'D', '154a'),
    (154, 382, 'D', '154a'),
    (154, 383, 'D', '154a'),
    (154, 387, 'D', '154c'),
    (154, 417, 'D', '154d'),
    (154, 424, 'D', '154c'),
    (154, 447, 'D', '154a'),
    (154, 486, 'D', '154a'),
    (154, 514, 'D', '154d'),
    (296, 5, 'D', '296a'),
    (296, 11, 'D', '296b'),
    (296, 44, 'D', '296a'),
    (296, 50, 'D', '296c'),
    (296, 55, 'D', '296b'),
    (296, 73, 'D', '296c'),
    (296, 82, 'D', '296c'),
    (296, 86, 'D', '296d'),
    (296, 97, 'D', '296b'),
    (296, 121, 'D', '296b'),
    (296, 123, 'D', '296b'),
    (296, 124, 'D', '296b'),
    (296, 134, 'D', '296b'),
    (296, 135, 'D', '296b'),
    (296, 141, 'D', '296b'),
    (296, 147, 'D', '296b'),
    (296, 149, 'D', '296b'),
    (296, 152, 'D', '296b'),
    (296, 163, 'D', '296d'),
    (296, 168, 'D', '296c'),
    (296, 173, 'D', '296c'),
    (296, 178, 'D', '296c'),
    (296, 184, 'D', '296c'),
    (296, 186, 'D', '296a'),
    (296, 197, 'D', '296c'),
    (296, 212, 'D', '296d'),
    (296, 223, 'D', '296a'),
    (296, 227, 'D', '296c'),
    (296, 232, 'D', '296b'),
    (296, 267, 'D', '296a'),
    (296, 272, 'D', '296b'),
    (296, 284, 'D', '296c'),
    (296, 300, 'D', '296b'),
    (296, 304, 'D', '296a'),
    (296, 306, 'D', '296d'),
    (296, 318, 'D', '296d'),
    (296, 330, 'D', '296d'),
    (296, 333, 'D', '296b'),
    (296, 337, 'D', '296b'),
    (296, 343, 'D', '296d'),
    (296, 350, 'D', '296c'),
    (296, 357, 'D', '296b'),
    (296, 368, 'D', '296d'),
    (296, 372, 'D', '296a'),
    (296, 376, 'D', '296a'),
    (296, 382, 'D', '296a'),
    (296, 383, 'D', '296a'),
    (296, 413, 'D', '296b'),
    (296, 417, 'D', '296c'),
    (296, 447, 'D', '296a'),
    (296, 486, 'D', '296a'),
    (296, 491, 'D', '296d'),
    (296, 492, 'D', '296d'),
    (296, 496, 'D', '296b'),
    (296, 497, 'D', '296b'),
    (296, 501, 'D', '296d'),
    (296, 507, 'D', '296d'),
    (296, 514, 'D', '296d'),
    (375, 11, 'D', '375d'),
    (375, 44, 'D', '375c'),
    (375, 55, 'D', '375b'),
    (375, 86, 'D', '375d'),
    (375, 135, 'D', '375b'),
    (375, 149, 'D', '375b'),
    (375, 152, 'D', '375b'),
    (375, 184, 'D', '375c'),
    (375, 186, 'D', '375c'),
    (375, 197, 'D', '375c'),
    (375, 227, 'D', '375c'),
    (375, 232, 'D', '375b'),
    (375, 267, 'D', '375a'),
    (375, 272, 'D', '375b'),
    (375, 284, 'D', '375d'),
    (375, 300, 'D', '375b'),
    (375, 304, 'D', '375a'),
    (375, 333, 'D', '375b'),
    (375, 343, 'D', '375d'),
    (375, 350, 'D', '375c'),
    (375, 368, 'D', '375d'),
    (375, 372, 'D', '375a'),
    (375, 376, 'D', '375a'),
    (375, 382, 'D', '375a'),
    (375, 383, 'D', '375a'),
    (375, 417, 'D', '375d'),
    (375, 447, 'D', '375a'),
    (375, 486, 'D', '375a'),
    (375, 514, 'D', '375d'),
    (512, 11, 'D', '512b'),
    (512, 34, 'D', '512a'),
    (512, 44, 'D', '512c'),
    (512, 55, 'D', '512b'),
    (512, 82, 'D', '512c'),
    (512, 86, 'D', '512d'),
    (512, 135, 'D', '512b'),
    (512, 149, 'D', '512b'),
    (512, 152, 'D', '512b'),
    (512, 170, 'D', '512a'),
    (512, 173, 'D', '512c'),
    (512, 184, 'D', '512c'),
    (512, 186, 'D', '512c'),
    (512, 187, 'D', '512c'),
    (512, 197, 'D', '512d'),
    (512, 227, 'D', '512d'),
    (512, 232, 'D', '512b'),
    (512, 267, 'D', '512a'),
    (512, 272, 'D', '512b'),
    (512, 284, 'D', '512d'),
    (512, 300, 'D', '512b'),
    (512, 304, 'D', '512a'),
    (512, 333, 'D', '512b'),
    (512, 343, 'D', '512d'),
    (512, 350, 'D', '512c'),
    (512, 368, 'D', '512d'),
    (512, 372, 'D', '512a'),
    (512, 376, 'D', '512a'),
    (512, 382, 'D', '512a'),
    (512, 383, 'D', '512a'),
    (512, 387, 'D', '512c'),
    (512, 417, 'D', '512d'),
    (512, 424, 'D', '512c'),
    (512, 447, 'D', '512a'),
    (512, 486, 'D', '512a'),
    (512, 514, 'D', '512d'),
]


def shared_pairs(clauses):
    live = [(i, c) for i, c in enumerate(clauses)
            if not c["mention"] and not c["historical"]]
    pairs = []
    for order, mod in enumerate(("may", "should")):
        for i, c in live:
            if c["modality"] != mod:
                continue
            for j, d in live:
                if d["modality"] != "mustNot":
                    continue
                if not ex.shares_no_token(c, d):
                    pairs.append((order, i, j))
    pairs.sort()
    return live, pairs


def validate(adj, want_pairs):
    assert len(adj) == 156, len(adj)
    got = [(a, b) for a, b, _v, _g in adj]
    assert len(set(got)) == 156, "duplicate pair"
    assert set(got) == want_pairs, "coverage mismatch"
    counts = collections.Counter(v for _a, _b, v, _g in adj)
    assert counts == {"D": 156}, counts
    used = set()
    for a, _b, _v, gid in adj:
        assert gid in GROUPS and GROUPS[gid].strip(), gid
        assert int(gid.rstrip("abcdefghijklmnopqrstuvwxyz")) == a, (a, gid)
        used.add(gid)
    assert used == set(GROUPS), "unused rationale group"
    return counts


def main():
    checks = 0
    spec = open(ex.SPEC, encoding="utf-8").read()
    assert hashlib.sha256(spec.encode()).hexdigest() == SPEC_SHA256
    _ch, _sections, clauses = ex.extract(spec)
    # 1: clause population (live = mention/historical excluded)
    assert len(clauses) == 527
    assert collections.Counter(c["modality"] for c in clauses) == {
        "must": 326, "mustNot": 182, "may": 12, "should": 6,
        "shouldNot": 1}
    live, pairs = shared_pairs(clauses)
    assert collections.Counter(c["modality"] for _i, c in live) == {
        "must": 325, "mustNot": 180, "may": 11, "should": 5}
    checks += 1
    # 2: shared-pair population by modality
    assert len(pairs) == 626
    assert collections.Counter(p[0] for p in pairs) == {0: 424, 1: 202}
    assert 11 * 180 == 1980 and 1980 - 424 == 1556
    assert 5 * 180 == 900 and 900 - 202 == 698
    checks += 1
    # 3: assigned slice identity
    sl = pairs[RANK_LO:RANK_HI]
    assert len(sl) == 156 and all(p[0] == 1 for p in sl)
    assert sl[0] == (1, 154, 55) and sl[-1] == (1, 512, 514)
    assert collections.Counter(p[1] for p in sl) == {
        154: 33, 296: 58, 375: 29, 512: 36}
    assert len(set(p[2] for p in sl)) == 63
    assert collections.Counter(
        clauses[p[1]]["modality"] for p in sl) == {"should": 156}
    assert collections.Counter(
        clauses[p[2]]["modality"] for p in sl) == {"mustNot": 156}
    # should154 is cut by the slice start; the rest are whole.
    assert collections.Counter(
        p[1] for p in pairs if p[0] == 1) == {
        136: 43, 154: 36, 296: 58, 375: 29, 512: 36}
    # channel split by priority thEmit > obj > surface (bookkeeping)
    def channel(i, j):
        c, d = clauses[i], clauses[j]
        if set(c["th_emit"]) & set(d["th_emit"]):
            return "thEmit"
        if c["obj_tokens"] & d["obj_tokens"]:
            return "obj"
        return "surface"
    assert collections.Counter(
        channel(p[1], p[2]) for p in sl) == {
        "obj": 35, "surface": 121}
    checks += 1
    # 4: adjudication coverage / counts / groups
    want = {(a, b) for _o, a, b in sl}
    counts = validate(ADJ, want)
    checks += 1
    # 5: negative controls -- dropped, duplicated, verdict-flipped,
    #    unknown-group and rank-shifted data must be rejected
    bads = [ADJ[:-1],
            ADJ[:-1] + [ADJ[0]],
            [(a, b, "T" if i == 0 else v, g)
             for i, (a, b, v, g) in enumerate(ADJ)],
            [(a, b, v, "99z" if i == 0 else g)
             for i, (a, b, v, g) in enumerate(ADJ)]]
    for bad in bads:
        try:
            validate(bad, want)
        except AssertionError:
            pass
        else:
            raise AssertionError("negative control accepted")
    shifted = {(a, b) for _o, a, b in pairs[469:625]}
    try:
        validate(ADJ, shifted)
    except AssertionError:
        pass
    else:
        raise AssertionError("rank-shifted slice accepted")
    checks += 1
    print(f"PASS {checks} checks: live may 11, should 5, "
          f"mustNot 180, shared 626 (424/202), "
          f"slice ranks 470-625 (156), verdicts {dict(counts)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

