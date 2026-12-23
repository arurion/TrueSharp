# コンパイラ compiler96 系統A 報告（2026-12-23）

残FAIL「必須テーブル内容の構造不正全般の残り」の候補を
実測比較し、保持テーブル `kern` の構造・参照先不正を
是正した。`kern` は未判定で、グリフ順に無い名を指す
ペアは全入口を受理して保存時に未捕捉例外となり、生
`kern` の存在しない gid へのペアは壊れた出力のまま
素通りしていた。`_check_kern_table` を新設し、全入口
（`open_input`・`plan_bases`・`make_plan`・
`apply_modify`、`modify_file` は `open_input` 経由、
`generate_payload`・`program_from_source`）で
glyphOrder 検査の後に既存コード `TH070`（新規診断
なし）で部分変更前に止める。あわせて、format 0
サブテーブルが無い `kern`（未知形式のみ・空）への明示
kerning が反映されず黙って消えていた形は、version に
合う format 0 サブテーブルを追加して反映するよう
直した。正常入力バイトは不変、誤拒否は追加して
いない。GA・凍結・完了宣言ではない。UNINTEGRATED
3件ほか既知残FAILは未解消（FAIL表示を維持）。
仕様変更履歴96・統合回帰・ZIP・pushは統合担当が
直列実施する。仕様・STATUS・統合報告・kit系・
ga-leanには触れていない。serif系TH067緩和は
ユーザー裁定が必要なため触れていない。受け入れ31件は
分母分離のため統合報告側で単独実行する。

## 候補比較と選定理由

- 再導出名一致の形式3.0変更形、宣言を消し切った WOFF
  由来形・`sfntVersion` 書換え形、生 `post` の欄・
  内容そのものが落ちた構築形は、正常形と区別できず
  名前・内容も保持されるため、閉じれば誤拒否になる
  （既存結論どおり選んでいない）。
- 予約フラグビット・scale 0・特異な2x2・OVERLAP
  両立て等は意味が定まり保持される形であり、閉じれば
  保持を壊す（既存境界）。
- 保持テーブルの候補実測では、`name` 重複レコードは
  両方保持され出力が定まる形、`OS/2` version 9 は
  未捕捉例外になるが版数欄の意味論で閉じると将来版を
  壊し得る形、`gasp` version 7 は 1 へ黙って正規化
  されるが範囲内容は保持される形だった。`kern` の
  参照先不正だけが、存在しないグリフへの参照という
  構造不正として証明でき、未捕捉例外・壊れた出力・
  別グリフへの化け・明示 kerning の消失まで伴い、
  正常形と区別でき実フォントにも実在しないため、
  閉じられる最重クラスとして選んだ。

## 実測（是正前）

- 3グリフ合成フォント（H・A で輪郭が異なる形）を
  全テーブル実体化した構築形と reader 残存形で、
  format 0 ペア `('EXTRA', 'A')` は `plan_bases`・
  `make_plan`・`apply_modify`・`generate_payload`・
  `program_from_source` の全入口を受理し、保存時に
  未捕捉 `KeyError` となった。`('glyph00003', 'A')` は
  存在しない gid 3 のまま出力され、
  `('glyph00002', 'A')` は別名の `('A', 'A')` へ黙って
  化けた。
- 値の int16 範囲外（99999）・bool/float、ペア形不正
  （非文字列・要素数1/3・文字列）、coverage 256・
  欠落、version 2・0.0・文字列・欠落、`kernTables`
  欠落（空へ黙って正規化）・None・辞書、`kernTable`
  欠落・list、未知形式サブテーブルの data 欠落・
  文字列、Apple 形式1.0 と非 apple サブテーブル／
  version 0 と apple サブテーブルの不整合も全入口を
  素通りし、保存時に未捕捉例外か別形式として読まれる
  壊れた出力となった。
- 生 `kern` でも gid 99・gid 3（=numGlyphs）のペアは
  `open_input`・`modify_file` を素通りして存在しない
  グリフを指す出力となり、重複ペアは後の値へ黙って
  畳まれた。ペア切断・nPairs/nTables 宣言不一致・
  空テーブルは再読込で未捕捉例外となる壊れた出力
  だった。
- format 0 サブテーブルが無い `kern`（未知形式のみ・
  空 `kernTables`）への明示 kerning は、`kern`
  テーブルへ反映されず黙って消えていた（GPOS が無い
  場合は完全に消失）。

## 是正内容

- `modify/modify_proto.py` に `_check_kern_table` を
  新設した。実体化済み形では version が 0（Microsoft
  形式）または 1.0（Apple 形式、int 1 は compile が
  Apple 形式として書くためサブテーブル側の apple
  整合で判定）であること、`kernTables` が列である
  こと、format 0 サブテーブルの apple が version と
  合うこと・coverage が uint8・Apple 形式の
  tupleIndex が uint16 または None・`kernTable` が
  辞書でペアがグリフ順にあるグリフ名の対・値が
  int16・ペア数が uint16 に収まること（複数
  サブテーブルでは長さ欄も）を要求し、未知形式
  サブテーブルは保持バイト列 data の長さ・形式欄が
  保存・再読込で同じサブテーブルとして読める形だけを
  受理する。ペアの参照先を補完・繰り入れる修復は
  一意に定まらず、落とせばカーニング実体が消える
  ため既存 `TH070` とする。
- 未実体化の lazy 入力は `kern` を実体化せず生
  バイト列だけを見る。生判定は fontTools の展開規則
  （Microsoft 形式 version 0、Apple 形式 version 1.0、
  単一 format 0 サブテーブルの length 欄が実長と
  食い違う既知書体の再計算、未知形式サブテーブルの
  バイト保持）を鏡写しにし、ヘッダ・ペア表の切断、
  サブテーブル長・nPairs/nTables の宣言不一致、
  グリフ数以上の gid へのペア、重複ペアを止める。
  DefaultTable の生バイト保持形も同じ生判定に通す
  （`kern` クラスへ data 属性を置いた形は生保持に
  ならないため実体化形として判定する）。
- 判定は全入口で glyphOrder 検査の後・既存構造診断
  （metrics 余分項目等）の後に行い、`make_plan` 後に
  壊された形や `make_plan` を経ない直接
  `apply_modify` でも部分変更前に止める。未知形式
  サブテーブル（Apple 形式2 等）のバイト保持、Apple
  形式1.0・tupleIndex None、coverage 予約ビット、
  searchRange 等の参照先と無関係な欄、生形式の
  余分・末尾バイトとペア並び順、単一 Microsoft 形式
  format 0 の length 宣言ずれ、グリフ順が証明
  できない stub 形（既存 `TH070` 判定へ委譲）、
  `extract_outline`・`cap_height_ref` の対象限定
  受理は維持する。
- `_apply_kerning` で format 0 サブテーブルが無い
  `kern` へは version に合う format 0 サブテーブルを
  追加して明示 kerning を反映する（既存の未知形式
  サブテーブルはバイト保持のまま残す。format 0 が
  ある正常入力の出力は不変）。
- 正常入力バイトは不変である（合成正常入力の
  `modify_source` 出力ハッシュ `673015a6643118e7…`、
  DejaVuSans Modify Align の出力ハッシュ
  `a44655de8212…` は compiler83〜95 と一致）。
  システムフォント1,849ファイル（TTC 4件は読込
  対象外、`kern` 持ち12件は全件 Microsoft 形式
  format 0・coverage 1・ペア13,931件が全てグリフ順
  内）を lazy で本判定に通し、誤拒否0件だった
  （判定で `kern` は実体化しない）。
- 旧期待追随は無い（既存テストに `kern` 構造・
  参照先不正の受理期待は無かった。期待緩和ではない）。

## テスト

- 新規 `modify/test_compiler96_residual_a.py` 110/110
  PASS（分母は本スイート110件のみ）。実体化済み不正
  14形×直接3入口 `TH070`、apply_modify 拒否時の
  テーブル集合・グリフ順・ペア不変、reader 残存形、
  generate/program 同一境界3形×2入口、生不正8形の
  open_input・modify_file 出力なし、正常8形×直接
  3入口（Apple 形式・未知形式バイト保持・coverage
  予約ビット・空含む）、明示 kerning の format 0
  追加反映3件、生正常7形の open_input 受理・未実体化、
  modify_file ペア保持、lazy 未実体化、stub 3件、
  extract/cap 既存受理、metrics 診断優先、実フォント
  5件（DejaVuSans・LiberationSerif は `kern` 持ち、
  DejaVuSansMono・NotoMono・Sazanami）の本判定・
  plan_bases 受理、出力バイト不変2件を含む。
- 関連回帰は下記のとおり実行し全て PASS（分母は各
  スイート単独、合算しない）:
  `modify/test_compiler89_residual_a.py` 73/73、
  90残A 93/93、91残A 81/81、92残A 68/68、93残A
  77/77、94残A 109/109、95残A 71/71、96残A 110/110
  （本スイート）、k05_modify_api 110/110、test_modify
  74/74、integration 23/23、integration3 31/31、
  integration4 38/38、round8_fullpath 27/27、
  compiler25_dsig 37/37、compiler9_save_perf 34/34
  （16スイート全 exit 0）。

## 仕様・文書（統合担当への明記）

- 仕様変更履歴96に、`kern` テーブルの構造・参照先
  不正（実体化済み format 0 ペアがグリフ順に無い名を
  指す形・値の int16 範囲外・ペア形不正・coverage／
  version／kernTables／kernTable の形不正・Apple
  形式とサブテーブルの apple 不整合・未知形式
  サブテーブルの保持バイト列不正、生 `kern` の
  グリフ数以上の gid へのペア・重複ペア・切断・
  nPairs/nTables 宣言不一致）が全入口
  （open_input・plan_bases・make_plan・apply_modify、
  generate_payload・program_from_source）で既存
  コード `TH070`（新規診断なし）になることを明記
  すること。未知形式サブテーブルのバイト保持、Apple
  形式1.0・tupleIndex None、coverage 予約ビット、
  searchRange 等の無関係な欄、生形式の余分・末尾
  バイトとペア並び順、単一 Microsoft 形式 format 0
  の length 宣言ずれ、lazy 未実体化・
  extract_outline・cap_height_ref の既存受理、既存
  構造診断の優先、format 0 サブテーブルが無い kern
  への明示 kerning の format 0 追加反映、正常入力
  バイト不変も併記すること。
- 旧期待追随が無いことも併記すること。

## 変更ファイル

- `modify/modify_proto.py`
- `modify/generate.py`・`modify/source.py`
  （入口への判定追加のみ。判定は `modify_proto`
  側で共通）
- `modify/test_compiler96_residual_a.py`（新規）
- `reports/compiler96-residual-a.md`（本報告）

## 残FAIL

- 再導出名と一致する内部名の形式3.0への変更形
  （正規の形式3.0と区別できず名前も保持される既存
  受理）、宣言を消し切った WOFF 由来形・
  `sfntVersion` を対応値へ書き換えた形、生 `post` の
  欄・内容そのものが落ちた構築形、予約フラグ
  ビット・scale 0・特異な2x2・OVERLAP 両立て等の
  意味が定まる保持形、パディング配分の範囲内で
  境界をずらした形、区間が偶然有効な別グリフとして
  読める形、`name`/`OS/2`/`gasp` 等の他保持テーブル
  内容の構造不正、必須テーブル内容の構造不正全般の
  残り、後方ジャンプ越し保持状態、上界証明不能な
  動的添字/点番号、非単点 FDEF ID、CVT 規範の
  本文明記、注釈なし素通り（意図的維持）、
  UNINTEGRATED 3件。
- GA・凍結・完了宣言なし。rc64凍結版は不変。
