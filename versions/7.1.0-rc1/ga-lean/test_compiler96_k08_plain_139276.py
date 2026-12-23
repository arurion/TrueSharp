"""K08 compiler96 plain marker-less segment classification,
system 2/4: occurrence indices 139..276 (138 segments) of the
554-segment population defined in reports/compiler95-k08.md
"K08残余の全体像" 1 (normative body before the 7.4 changelog
heading, fenced code excluded, section 1.2 excluded, existing
segmentation on "。" and table-cell "|", no MARKERS main marker
and no AMB_MARKERS ambiguous form, segment ending in plain
"する" or "とする").

Self-contained: the population is recomputed from the spec
(SHA-256 pinned below) using only extract_semantic71's HEADING /
segments / markers_in / MARKERS / AMB_MARKERS definitions; no
generator tier, Lean table, or other system's file is read.
Classification data (index, line, section, segment SHA-256
prefix, category, polarity, subject, one-line rationale) is
pinned here and mechanically checked for exact coverage of
139..276, category/polarity/subject aggregates, and rationale
presence (mandatory reason for every 判定不能).  Negative
controls check that dropping, duplicating, renumbering, or
re-categorizing a row is rejected by the validator.

Categories: 義務 (normative requirement on compiler /
implementation / generated output, with polarity 肯定 / 禁止的 /
複合 and subject), 定義 (term / value / form / predicate /
accounting / abstract-state transition definition), 説明
(reason, background, example, consequence, editorial note),
判定不能 (undecidable; reason required).  Borderline segments
were not pushed to 義務.  This classification does not claim
all 554 segments are duties, does not claim a confirmed
contradiction, and does not prove absence of obligation
contradictions.  No GA / freeze / completion claim.
"""
import collections
import hashlib
import importlib.machinery
import os
import re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SPEC = os.path.join(ROOT, "spec", "truesharp-spec-7.1.0-rc1-draft.md")
SPEC_SHA256 = "dfa39858fa042619481d9fac767283772d1010d08d5d9e3668b103adb46599ed"
LO, HI, TOTAL = 139, 276, 554
EXPECTED_CATEGORIES = {"義務": 85, "定義": 46, "説明": 5, "判定不能": 2}
EXPECTED_POLARITY = {"肯定": 76, "禁止的": 6, "複合": 3}
EXPECTED_SUBJECTS = {"コンパイラ": 82, "実装": 3}

# (index, line, section, segment sha256[:16], category,
#  polarity or "-", subject or "-", one-line rationale)
ROWS = [
    (139, 480, '3.6.1', '9dda30d80c213e30', '義務', '肯定', 'コンパイラ', '固有軸へのIP[]実行を生成側に課す'),
    (140, 480, '3.6.1', '9957469d4463f727', '義務', '肯定', 'コンパイラ', '共通拘束軸へのIP[]実行を生成側に課す'),
    (141, 482, '3.6.1', 'c2bcdc1b7d8b108b', '義務', '肯定', 'コンパイラ', '依存関係の軸別判定を課す'),
    (142, 484, '3.6.1', '8ca7e9e26a64b659', '義務', '肯定', 'コンパイラ', '拘束述語表による判定を課す'),
    (143, 496, '3.6.1', 'ef8880801ed23a8a', '義務', '肯定', 'コンパイラ', '退化・未拘束時の診断を課す（コードは次文）'),
    (144, 496, '3.6.1', '84fda1325bea8ad5', '義務', '肯定', 'コンパイラ', '条件成立時のTH055/TH064/TH068診断を課す'),
    (145, 496, '3.6.1', '5dfce58b151abe10', '義務', '肯定', 'コンパイラ', '条件成立時のTH068診断を課す'),
    (146, 496, '3.6.1', '7eeb0de91e464f1e', '義務', '肯定', 'コンパイラ', 'TH064/TH068の診断優先順位を課す'),
    (147, 501, '3.7', 'f4a26a0a26632438', '義務', '肯定', 'コンパイラ', '条件成立時のTH010診断を課す'),
    (148, 503, '3.7', '86e2444347d7eeea', '義務', '肯定', 'コンパイラ', '条件成立時のTH010診断を課す'),
    (149, 503, '3.7', '8b5de00af89c4016', '義務', '肯定', 'コンパイラ', 'tape物理スロットの非共有・総和割当を課す'),
    (150, 506, '3.7', '3dc760cd5b058f36', '義務', '肯定', 'コンパイラ', '条件成立時のTH020診断を課す'),
    (151, 508, '3.7', '90612cbb84b3babf', '定義', '-', '-', '「確実にリターンする」述語の基底ケース定義'),
    (152, 509, '3.7', '6949a0c5caae32e3', '定義', '-', '-', '「確実にリターンする」述語のブロックケース定義'),
    (153, 512, '3.7', 'e9e09dc80226e43a', '義務', '肯定', 'コンパイラ', '条件成立時のTH017診断を課す'),
    (154, 516, '3.7', '9539251bb7aa4b30', '義務', '肯定', 'コンパイラ', '条件成立時のTH011診断を課す'),
    (155, 516, '3.7', '5cd6efbb689005ef', '義務', '肯定', 'コンパイラ', '条件成立時のTH011診断を課す'),
    (156, 517, '3.7', '5a751439724689bd', '定義', '-', '-', '可視開始位置の定義'),
    (157, 517, '3.7', '687077405fc9b15c', '義務', '肯定', 'コンパイラ', '条件成立時のTH010診断を課す'),
    (158, 517, '3.7', '2c0404a3d242ac1c', '義務', '肯定', 'コンパイラ', 'TH011の診断優先順位を課す'),
    (159, 518, '3.7', '91dde1fa04b29702', '定義', '-', '-', '兄弟ブロック再宣言の合法性定義'),
    (160, 519, '3.7', '123799998bdf240d', '義務', '肯定', 'コンパイラ', '条件成立時のTH010診断を課す'),
    (161, 524, '3.7', '26d5c5a6015afc87', '定義', '-', '-', '関数名の名前空間占有という状態定義'),
    (162, 524, '3.7', 'c9fddb2ee3194b1f', '義務', '肯定', 'コンパイラ', 'TH011/TH019/TH065の診断優先順位を課す'),
    (163, 524, '3.7', 'd83ef23eebe70a17', '義務', '肯定', 'コンパイラ', '条件成立時のTH011/TH018診断を課す'),
    (164, 525, '3.7', '0cc96df89b95b9cd', '義務', '肯定', 'コンパイラ', '条件成立時のTH011診断を課す'),
    (165, 525, '3.7', 'be028f1129510f58', '定義', '-', '-', '大域スカラーのスロット消費量の会計定義'),
    (166, 525, '3.7', '8d6f784fb96cd0a3', '義務', '肯定', 'コンパイラ', 'トップレベル初期化式の評価順を課す'),
    (167, 526, '3.7', '408bd5bb58df54c8', '義務', '肯定', 'コンパイラ', 'valのスロット格納を初期化時に課す'),
    (168, 526, '3.7', '5ea43db039e9da65', '定義', '-', '-', '未使用スカラーのスロット消費の会計定義'),
    (169, 527, '3.7', 'e4d0df80d033a96a', '義務', '肯定', 'コンパイラ', '条件成立時のTH011診断を課す'),
    (170, 529, '3.7', 'b783c84160898da7', '定義', '-', '-', '内側宣言の可視範囲の定義'),
    (171, 529, '3.7', '4685c6520ad25dc7', '定義', '-', '-', '確定的リターン解析の正規規則の指定（定義）'),
    (172, 529, '3.7', '2121f624adbb6708', '判定不能', '-', '-', '主体不明: 各文脈で明示する主体がソース作者か仕様記述か決められない'),
    (173, 531, '3.7', '76faf4f30f11b3df', '義務', '肯定', 'コンパイラ', '条件成立時のTH010診断を課す'),
    (174, 531, '3.7', '6c53909a2b7a1aea', '義務', '肯定', 'コンパイラ', '条件成立時のTH010診断を課す'),
    (175, 531, '3.7', '064ac7f571ef3e50', '義務', '肯定', 'コンパイラ', '条件成立時のTH004診断を課す'),
    (176, 531, '3.7', 'ff2ac5144ce44c98', '義務', '肯定', 'コンパイラ', 'TH014/TH032/TH056の診断優先順位を課す'),
    (177, 531, '3.7', '9538ce02bfad2e2f', '義務', '肯定', 'コンパイラ', '条件成立時のTH004診断を課す'),
    (178, 531, '3.7', '52187f2e8fb45cc5', '義務', '肯定', 'コンパイラ', 'TH010/TH022の診断優先順位を課す'),
    (179, 531, '3.7', '301531207360bb2e', '義務', '肯定', 'コンパイラ', '条件成立時のTH022診断を課す'),
    (180, 531, '3.7', '15fc267a001ebd04', '義務', '肯定', 'コンパイラ', '条件成立時のTH010診断を課す'),
    (181, 531, '3.7', '8b0bb808eb737faa', '義務', '肯定', 'コンパイラ', 'TH022/TH058の診断優先順位を課す'),
    (182, 537, '3.8', '563a7c9b1b66961e', '義務', '肯定', 'コンパイラ', '条件成立時のTH104診断を課す'),
    (183, 541, '3.8', '2e36a213da1c0be8', '定義', '-', '-', '複合代入評価順序という形式の固定（定義）'),
    (184, 541, '3.8', 'c741a4bc65a203f8', '義務', '肯定', 'コンパイラ', '複合代入でアドレス式を1回だけ評価させる'),
    (185, 541, '3.8', 'c03db0756369ba81', '義務', '肯定', 'コンパイラ', '複合代入で右辺評価の段を課す'),
    (186, 541, '3.8', '7d031ee905bb42bd', '義務', '肯定', 'コンパイラ', '複合代入で演算の段を課す'),
    (187, 541, '3.8', 'a45d678018f5a001', '義務', '肯定', 'コンパイラ', '複合代入で左辺格納の段を課す'),
    (188, 546, '4.1', 'be55f93149b304d7', '義務', '複合', 'コンパイラ', '空白・無ヒントグリフのBytecodeLen 0化とボイラープレート不出力を課す'),
    (189, 549, '4.1', '0e3beb6bcb80bfc9', '義務', '肯定', 'コンパイラ', '条件成立時のTH039診断を課す'),
    (190, 551, '4.1', '9c2fcf12ed7530f6', '義務', '肯定', 'コンパイラ', '条件成立時のTH050診断を課す'),
    (191, 552, '4.1', 'f08f393ab7246829', '義務', '肯定', 'コンパイラ', '条件成立時のTH011診断を課す'),
    (192, 553, '4.1', '44af15d1fc0b63d3', '義務', '肯定', 'コンパイラ', '条件成立時のTH001診断を課す'),
    (193, 588, '4.1.1', '663cdcaff25d6064', '義務', '肯定', 'コンパイラ', '条件成立時のTH030診断を課す'),
    (194, 594, '4.1.1', 'cf6e734996e7dee3', '義務', '禁止的', 'コンパイラ', 'true時にINSTCTRL出力を抑止させる'),
    (195, 601, '4.2', '4815a6f8fb948054', '義務', '肯定', 'コンパイラ', '条件成立時のTH050診断を課す'),
    (196, 624, '4.3', 'b010567986f62ade', '義務', '肯定', 'コンパイラ', 'TH051の診断優先順位を課す'),
    (197, 674, '4.4', 'd60a7da2d3a934a0', '義務', '肯定', 'コンパイラ', '条件成立時のTH001診断を課す'),
    (198, 674, '4.4', 'c35a64b830e9999b', '義務', '複合', 'コンパイラ', '重複フラグの合法受理と未知フラグのTH012化を課す'),
    (199, 678, '4.4', 'd612ef8dcaf75df8', '義務', '肯定', 'コンパイラ', '条件成立時のTH001診断を課す'),
    (200, 776, '5.1', '94ee16079e2cf574', '義務', '肯定', 'コンパイラ', '関数引数の左から右への評価を課す'),
    (201, 776, '5.1', 'f91836198ffc640e', '義務', '禁止的', '実装', '逆順評価最適化の無効化を課す'),
    (202, 776, '5.1', 'd6c7d6c135bb2c84', '義務', '肯定', 'コンパイラ', '条件成立時のTH115診断を課す'),
    (203, 776, '5.1', '752a14be70f9f83b', '義務', '禁止的', 'コンパイラ', '静的純増減0・無アンダーフロー時のみasm受理させる'),
    (204, 776, '5.1', 'd76d11c71dc380df', '定義', '-', '-', '動的WS/RS着地の安全側の地位定義'),
    (205, 782, '5.1', '6d60b2922e5f4e7b', '説明', '-', '-', '戻り値残留という帰結の説明'),
    (206, 789, '5.2', '42c54484a9eb3e6d', '義務', '肯定', 'コンパイラ', '上限判定に正規算定基準の使用を課す'),
    (207, 793, '5.2', 'cd7984ec80be8cec', '義務', '肯定', 'コンパイラ', 'スロット0の予約確保を課す'),
    (208, 793, '5.2', 'afaea73d8a8db25e', '定義', '-', '-', 'Base_g等の割当量の式定義'),
    (209, 793, '5.2', '8a88ece3f037e0d1', '定義', '-', '-', '共有単一領域とそのサイズ式の定義'),
    (210, 793, '5.2', 'ae70515bbd4ed760', '義務', '肯定', 'コンパイラ', 'フレームの非重複割当を課す'),
    (211, 793, '5.2', '59730c407af2f5da', '義務', '禁止的', '実装', 'スロット番号が変わる任意最適化の無効化を課す'),
    (212, 793, '5.2', '698a1ad1a9ebe517', '義務', '肯定', 'コンパイラ', 'Storage上限診断を2量で一意判定させる'),
    (213, 793, '5.2', '5ac2a32bc1480716', '義務', '肯定', 'コンパイラ', '同時成立時のTH101優先を課す'),
    (214, 795, '5.2', '9e191a2514d83cea', '義務', '肯定', 'コンパイラ', '資源上限診断に正規割当・保守的基準の使用を課す'),
    (215, 795, '5.2', '48dc2134b4bcb70f', '義務', '禁止的', '実装', '任意版・拡張版ヘルパ等の無効化を課す'),
    (216, 799, '5.2', 'd7622bb718383475', '義務', '肯定', 'コンパイラ', 'Dead関数を構文・型・スコープ・再帰検査の対象にさせる'),
    (217, 799, '5.2', '1fcfce904a004221', '義務', '肯定', 'コンパイラ', '資源診断の対象を到達可能要素に限って判定させる'),
    (218, 799, '5.2', '757f3e9e49726092', '義務', '肯定', 'コンパイラ', '関数総数等を出力実体基準で算定させる'),
    (219, 807, '5.2', '3987e46b15a4a93e', '定義', '-', '-', 'need(E)の定義'),
    (220, 811, '5.2', '0fa8e8e27a3196bc', '定義', '-', '-', '退避経路でのneed式定義'),
    (221, 811, '5.2', '108ed13c36ee7d07', '定義', '-', '-', '非退避経路でのneed式定義'),
    (222, 814, '5.2', 'e900bc42aa329864', '定義', '-', '-', '追加スクラッチ量0の値定義'),
    (223, 817, '5.2', '93d57b4de61413f7', '定義', '-', '-', 'locals_g・funcStorage_fの式定義'),
    (224, 864, '5.2', '3f6a8be33981b2b7', '定義', '-', '-', 'ヘルパ依存閉包の定義'),
    (225, 868, '5.2', 'f713afd4fe4eddbf', '説明', '-', '-', '定量値が検証キット実測と一致するという事実説明'),
    (226, 885, '5.2', '21d77b5157972a6b', '説明', '-', '-', '旧未照合値の撤回という編集上の説明'),
    (227, 886, '5.2', '0d2d1148f6c8ebf8', '判定不能', '-', '-', '分割断片: 「)$ とする」のみで定義対象の左辺が前セグメントにあり単体で決められない'),
    (228, 886, '5.2', '652b36d2db727083', '義務', '肯定', 'コンパイラ', '剰余スロット参照の実割当番号への調整を課す'),
    (229, 886, '5.2', '2e7c7f98c1965c6d', '義務', '肯定', 'コンパイラ', 'tz系FID参照の実割当番号への調整を課す'),
    (230, 886, '5.2', 'f219b03be2c99b4c', '義務', '肯定', 'コンパイラ', 'BytecodeLen_fpgmを生成列長とS_h和で判定させる'),
    (231, 890, '5.2', '32b7f396d925dd09', '定義', '-', '-', 'MaxExprStackDepthへの算入式の定義'),
    (232, 896, '5.2', '01b84c781afb6e5c', '義務', '禁止的', 'コンパイラ', 'Dead関数をmaxTwilightPoints・TH109判定対象に含めさせない'),
    (233, 901, '5.2', 'f6d10fa88fa6ea6e', '定義', '-', '-', 'MayLeakAsm述語の明示的定義'),
    (234, 904, '5.2', 'a5f25247f845e155', '定義', '-', '-', '抽象解釈の状態遷移・合流規則の定義'),
    (235, 905, '5.2', 'a312e6b88a52da32', '定義', '-', '-', '抽象解釈の状態遷移・合流規則の定義'),
    (236, 906, '5.2', '4b84e90962367641', '定義', '-', '-', '抽象解釈の状態遷移・合流規則の定義'),
    (237, 911, '5.2', 'b9e172e308c757f7', '定義', '-', '-', '抽象解釈の状態遷移・合流規則の定義'),
    (238, 913, '5.2', '5ea9f8210d05cf4a', '定義', '-', '-', '抽象解釈の状態遷移・合流規則の定義'),
    (239, 913, '5.2', 'f458686a5fd16f00', '義務', '肯定', 'コンパイラ', 'Phase 3末尾へのRestoreDefaultGS自動挿入を課す'),
    (240, 915, '5.2', '2c14ce2efa9349ff', '定義', '-', '-', '抽象解釈の状態遷移・合流規則の定義'),
    (241, 917, '5.2', '5f44e5a93f07cb45', '定義', '-', '-', '抽象解釈の状態遷移・合流規則の定義'),
    (242, 920, '5.2', 'ca4086dcd2212e03', '定義', '-', '-', '抽象解釈の状態遷移・合流規則の定義'),
    (243, 929, '5.2', 'ee6900d72e98a4ed', '定義', '-', '-', '抽象解釈の状態遷移・合流規則の定義'),
    (244, 929, '5.2', 'e31674b136978360', '定義', '-', '-', '抽象解釈の状態遷移・合流規則の定義'),
    (245, 930, '5.2', '662085e975a1f8ce', '定義', '-', '-', '抽象解釈の状態遷移・合流規則の定義'),
    (246, 932, '5.2', 'fa8c11a919380917', '定義', '-', '-', '抽象解釈の状態遷移・合流規則の定義'),
    (247, 933, '5.2', '41cc1ac58b7a151c', '定義', '-', '-', '抽象解釈の状態遷移・合流規則の定義'),
    (248, 934, '5.2', 'b6e85e64763ad21e', '定義', '-', '-', '抽象解釈の状態遷移・合流規則の定義'),
    (249, 938, '5.2', 'af6df69df94f6b1c', '定義', '-', '-', '抽象解釈の状態遷移・合流規則の定義'),
    (250, 939, '5.2', '76605de107426e71', '定義', '-', '-', '抽象解釈の状態遷移・合流規則の定義'),
    (251, 946, '5.2', 'f62585c0a11b8226', '定義', '-', '-', '抽象解釈の状態遷移・合流規則の定義'),
    (252, 947, '5.2', 'f659a6193b426a3f', '定義', '-', '-', '抽象解釈の状態遷移・合流規則の定義'),
    (253, 949, '5.2', '6ee6e3af5a6ab640', '定義', '-', '-', '抽象解釈の状態遷移・合流規則の定義'),
    (254, 959, '5.2', 'ea34ea7263b6777e', '定義', '-', '-', '抽象解釈の状態遷移・合流規則の定義'),
    (255, 961, '5.2', '71cdd02161812e9c', '定義', '-', '-', '抽象解釈の状態遷移・合流規則の定義'),
    (256, 962, '5.2', 'a70f3223e63ab4d2', '定義', '-', '-', '抽象解釈の状態遷移・合流規則の定義'),
    (257, 962, '5.2', '274e4dee0d7ad72c', '定義', '-', '-', '抽象解釈の状態遷移・合流規則の定義'),
    (258, 964, '5.2', '882a6fff50031d56', '義務', '複合', 'コンパイラ', 'Storage超過時のTH101/TH113送出と65535受理を課す'),
    (259, 964, '5.2', 'feca50e235f6f860', '義務', '肯定', 'コンパイラ', '条件成立時のTH102診断を課す'),
    (260, 964, '5.2', 'b808275ec46c61f0', '義務', '肯定', 'コンパイラ', '単純グリフ不在時のmaxPoints/maxContours 0出力を課す'),
    (261, 964, '5.2', 'a2a34279115a01a5', '義務', '肯定', 'コンパイラ', '複合グリフ不在時の関連フィールド0出力を課す'),
    (262, 967, '5.2.1', '4f4134846cf52282', '義務', '肯定', 'コンパイラ', '条件成立時のTH105診断を課す'),
    (263, 967, '5.2.1', '00d026d5087046a7', '説明', '-', '-', 'ラスタライザ側の自動スケーリングの説明'),
    (264, 968, '5.2.1', '776cafe9234b427a', '義務', '肯定', 'コンパイラ', '条件成立時のTH044診断を課す'),
    (265, 975, '5.2.1', 'e8d77a4d1a09f876', '義務', '肯定', 'コンパイラ', '条件成立時のTH005診断を課す'),
    (266, 979, '5.2.2', '18793d95dacb07b0', '説明', '-', '-', 'hmtxの物理格納形式の説明'),
    (267, 981, '5.2.2', '75c7ebf769824fb9', '義務', '肯定', 'コンパイラ', '条件成立時のTH042診断を課す'),
    (268, 984, '5.2.2', '2582c9b697e6aa86', '義務', '肯定', 'コンパイラ', '条件成立時のTH201診断を課す'),
    (269, 985, '5.2.2', '907cd2e02e853426', '義務', '肯定', 'コンパイラ', '条件成立時のTH202診断を課す'),
    (270, 990, '5.2.2', '948da539a5d74cf9', '定義', '-', '-', 'advanceWidth導出式の定義'),
    (271, 991, '5.2.2', '4321f0eb95c6995d', '定義', '-', '-', 'rsb補完式の定義'),
    (272, 998, '5.2.4', '3c4d193cbfe4d726', '義務', '肯定', 'コンパイラ', '条件成立時のTH050診断を課す'),
    (273, 1000, '5.2.4', 'd5dc88f29e73e7a6', '義務', '肯定', 'コンパイラ', '条件を満たす場合の単一PairPos Lookup出力を課す'),
    (274, 1015, '5.2.5', 'e0804859e640f2cd', '義務', '肯定', 'コンパイラ', '条件成立時のTH050診断を課す'),
    (275, 1017, '5.2.5', 'bb5d80829a72fd22', '義務', '肯定', 'コンパイラ', '単一UTF-8文字グリフ名のコードポイントへのバインドを課す'),
    (276, 1018, '5.2.5', '6c92842f1132983f', '義務', '肯定', 'コンパイラ', 'AGL合致グリフ名のUnicodeへのバインドを課す'),
]


def load_extractor():
    loader = importlib.machinery.SourceFileLoader(
        "extract_semantic71",
        os.path.join(ROOT, "ga-lean", "extract_semantic71.py"))
    return loader.load_module()


def population(ext, spec_text):
    """Recompute denominators and the 554 plain segments."""
    rows, cur_sec, in_fence = [], None, False
    for i, line in enumerate(spec_text.splitlines(), 1):
        if line.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = ext.HEADING.match(line)
        if m:
            if m.group(2) == "7.4":
                break
            cur_sec = m.group(2)
            continue
        for seg in ext.segments(line):
            rows.append((i, cur_sec, seg))
    no_main = [r for r in rows if not ext.markers_in(r[2])]
    no_both = [r for r in no_main
               if not any(p.search(r[2]) for _n, p in ext.AMB_MARKERS)]
    no_both_ex12 = [r for r in no_both if r[1] != "1.2"]

    def ends(seg, endings):
        s = seg.strip()
        if s.endswith("。"):
            s = s[:-1].rstrip()
        return s.endswith(endings)

    plain = [r for r in no_both_ex12 if ends(r[2], ("する", "とする"))]
    stats = {
        "all": len(rows), "no_main": len(no_main),
        "no_both": len(no_both), "no_both_ex12": len(no_both_ex12),
        "plain": len(plain),
        "plain_sareru": len([r for r in no_both_ex12
                             if ends(r[2], ("する", "とする", "される"))]),
        "containing": len([r for r in no_both_ex12
                           if "する" in r[2] or "とする" in r[2]]),
        "historical_in_plain": len(
            [r for r in plain
             if "rc64 では" in r[2] and "だった" in r[2]]),
    }
    return stats, plain


def validate(rows):
    """Return list of problems; empty means valid."""
    problems = []
    idx = [r[0] for r in rows]
    if idx != list(range(LO, HI + 1)):
        problems.append("coverage/order is not exactly 139..276")
    if len(rows) != HI - LO + 1:
        problems.append("row count is not 138")
    cats = collections.Counter(r[4] for r in rows)
    if dict(cats) != EXPECTED_CATEGORIES:
        problems.append(f"category aggregate {dict(cats)}")
    pol = collections.Counter(r[5] for r in rows if r[4] == "義務")
    if dict(pol) != EXPECTED_POLARITY:
        problems.append(f"polarity aggregate {dict(pol)}")
    subj = collections.Counter(r[6] for r in rows if r[4] == "義務")
    if dict(subj) != EXPECTED_SUBJECTS:
        problems.append(f"subject aggregate {dict(subj)}")
    for r in rows:
        if r[4] not in EXPECTED_CATEGORIES:
            problems.append(f"{r[0]}: unknown category {r[4]}")
        if r[4] == "義務" and (r[5] not in EXPECTED_POLARITY
                               or r[6] not in EXPECTED_SUBJECTS):
            problems.append(f"{r[0]}: duty lacks polarity/subject")
        if r[4] != "義務" and (r[5] != "-" or r[6] != "-"):
            problems.append(f"{r[0]}: non-duty carries polarity/subject")
        if not r[7].strip() or "\n" in r[7]:
            problems.append(f"{r[0]}: rationale missing or multi-line")
        if r[4] == "判定不能" and len(r[7]) < 10:
            problems.append(f"{r[0]}: undecidable without a reason")
    return problems


def main():
    checks = []
    spec_bytes = open(SPEC, "rb").read()
    spec_text = spec_bytes.decode("utf-8")
    checks.append(("spec sha256 pin",
                   hashlib.sha256(spec_bytes).hexdigest() == SPEC_SHA256))
    ext = load_extractor()
    stats, plain = population(ext, spec_text)
    checks.append(("denominators 3781/3301/3231/3221",
                   (stats["all"], stats["no_main"], stats["no_both"],
                    stats["no_both_ex12"]) == (3781, 3301, 3231, 3221)))
    checks.append(("plain population is 554", stats["plain"] == TOTAL))
    checks.append(("sensitivity 608 / 860, historical 0",
                   (stats["plain_sareru"], stats["containing"],
                    stats["historical_in_plain"]) == (608, 860, 0)))
    assigned = plain[LO:HI + 1]
    checks.append(("assigned slice has 138 segments",
                   len(assigned) == 138))
    identity_ok = all(
        row[0] == LO + k and row[1] == seg[0] and row[2] == seg[1]
        and row[3] == hashlib.sha256(
            seg[2].strip().encode()).hexdigest()[:16]
        for k, (row, seg) in enumerate(zip(ROWS, assigned)))
    checks.append(("row identity (index/line/section/hash) matches "
                   "recomputed slice", identity_ok))
    checks.append(("classification data valid", validate(ROWS) == []))
    # Negative controls: each mutation must be rejected.
    checks.append(("negative: dropped row rejected",
                   validate(ROWS[:-1]) != []))
    checks.append(("negative: duplicated row rejected",
                   validate(ROWS[:-1] + [ROWS[0]]) != []))
    renumbered = [(r[0] + 1,) + r[1:] for r in ROWS]
    checks.append(("negative: renumbered rows rejected",
                   validate(renumbered) != []))
    flipped = [ROWS[0][:4] + ("定義", "-", "-") + ROWS[0][7:]] + ROWS[1:]
    checks.append(("negative: category flip rejected",
                   validate(flipped) != []))
    no_reason = [r[:7] + ("",) if r[4] == "判定不能" else r
                 for r in ROWS]
    checks.append(("negative: undecidable reason removal rejected",
                   validate(no_reason) != []))
    failed = [name for name, ok in checks if not ok]
    for name, ok in checks:
        print(("PASS " if ok else "FAIL ") + name)
    print(f"categories={dict(collections.Counter(r[4] for r in ROWS))} "
          f"polarity={dict(collections.Counter(r[5] for r in ROWS if r[4] == "義務"))}")
    if failed:
        raise SystemExit(f"FAILED: {failed}")
    print(f"ALL {len(checks)} CHECKS PASS")


if __name__ == "__main__":
    main()
