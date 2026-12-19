# コンパイラ第七弾（フォント系統）: CJK／可変フォント検証手段（2026-12-19）

ユーザー承認範囲内で実施。GA・凍結・完了宣言ではない。
UNINTEGRATED 3件ほか既知の残FAILは未解消のまま。
実フォントは検証利用のみで、リポジトリへコピーしていない。
合成・派生入力はその旨を明記し、実在検証とは主張しない。

## 棚卸し結果（compiler6 の「実在せず」を是正）

- システム `/usr/share/fonts`: 1,849ファイル（TTF 1,845＋TTC 4）、
  `fc-list` 1,875行。glyf 持ち 1,844件、`fvar`／`gvar` 持ち 0件。
- システム CJK は実在するが全て TTC＋CFF:
  `NotoSansCJK-{Regular,Bold}.ttc`（各10書体）、
  `NotoSerifCJK-{Regular,Bold}.ttc`（各5書体）。全メンバー
  OTTO・`CFF `・UPEM 1000・65,535グリフで、glyf は無い。
  IPA／Sazanami はシステムに無い（`fc-list` 一致0件）。
  U+6F22 等の漢字・かなを収録するのは上記 TTC のみだった。
- ワークスペース内に実在 CJK glyf があった:
  `projects/github-review/OpenSyobonAction/res/sazanami-gothic.ttf`
  （Sazanami Gothic、glyf、UPEM 1024、13,584グリフ、複合0件、
  既存 prep/fpgm/cvt/グリフ命令なし、EBDT/EBLC・GSUB・GDEF 保持対象）。
  漢 U+6F22=uni6F22（7輪郭・91点）、鬱 U+9B31（5輪郭・211点）、
  最大26輪郭（uni9C7B）・最大274点（uni9EA4）。
- ワークスペース内に実在可変フォントがあった: Gradle キャッシュの
  layoutlib 同梱 `*-VF.ttf` 39件（全て glyf＋`fvar`＋`gvar`、
  多くは `HVAR`/`MVAR`/`avar`/`STAT` 付き、UPEM 1000）。
  代表として NotoSansTamilUI-VF（wght 400–700）で実測した。
- システム glyf の複雑輪郭として NotoSerifTangut（UPEM 1000、
  最大13輪郭・323点）と複合グリフ持ち NotoSansYi（複合4件）も使った。
- よって合成フォント生成は不要だった。ネットワーク取得もしていない。
  テスト内のサブセット・テーブル除去版は実フォントからの派生入力であり、
  その範囲でのみ主張する。

## 実測結果

### CJK glyf（Sazanami、全量＋サブセット）

- 全量 Modify（13,584グリフ、7.7MB）: 漢（7輪郭）・日（3輪郭）・
  鬱（5輪郭）へ全輪郭 `Contour[i].Extremes.Left/Top.AlignToGrid()`
  で成功。各31–37秒（fontTools の全量読込・書出が支配的）。
  出力はチェックサム正常、UPEM 1024・グリフ数・テーブル集合保持、
  対象グリフ命令91バイト（漢）、輪郭座標不変、他グリフ命令なし。
- OTS: 全量出力3件とも sanitize 成功。ただし入力自体に
  「Glyph bbox was incorrect」警告3,297件があり、出力でも同種警告が
  出る（入力由来で、本変更の新規破損ではない）。
- FreeType（ftrun／ftrun2121 両ビルド、ppem16）: 漢 gid=5979
  err=0、91点、ヒントで格子方向へ点移動を確認。
- DoF は輪郭単位: 漢へ `Baseline.AlignToGrid()` のみでは TH002。
  全輪郭を両軸アンカーするか `unsafe(IgnoreDof)` が必要。
  日は Baseline 帯域（UPEM1024 で band=10）内に水平辺が無く TH004。
  Sazanami の H も yMin=-12 で Baseline が TH004 になる。
  Latin 前提の Baseline/CapHeight セレクタは CJK では使えない場面が
  多く、Extremes 方式が実用経路である（仕様の既存注記と一致）。
- Tangut u1850A（13輪郭）全輪郭アンカーで Modify 成功。
- Yi 複合 uniA2B1: 幾何操作は TH032（下記修正後）、
  既存構造と完全一致する `compose(...)` は無操作で成功。

### CJK TTC＋CFF（Noto CJK）

- Modify 入力は TH070（TTC）で安全停止し、出力ファイルを作らない。
  CFF 輪郭への対応は未実装のまま（必須対応外、仕様どおり）。

### 可変フォント（実在 VF＋派生）

- 実在 VF は TH070（`fvar`）で安全停止し、出力作らない（従来どおり）。
- **穴を発見**: 実在 VF から `fvar` だけ除去した派生入力
  （`gvar`/`HVAR`/`MVAR`/`avar`＋GDEF Item Variation Store 残存）は
  従来 Modify が成功し、OTS に
  「GDEF: Invalid item variation store」で拒否される出力を出した。
  `gvar` のみ残存、`HVAR` のみ残存でも同様に成功していた。
  入力自体が軸定義を欠く不正形とはいえ、壊れた出力を無言で出すのは
  §5.7.1.2「黙って変換して壊れたフォントを出力してはならない」に反する。
- 修正後は上記派生3形とも TH070 で安全停止・出力なし。
  全バリエーションテーブルと VarStore を除去し `STAT` のみ残した
  派生（静的フォントとして正当）は Modify 成功し OTS も通る。

## 修正（3件＋仕様最小反映）

1. **`unsafe(IgnoreDof)` が Modify 生成側へ伝播していなかった**
   （`modify/source.py`）。fullpath 診断は免除されるのに生成側の
   輪郭別 DoF 判定で TH002 になり、多輪郭 CJK の文書化された
   逃げ道が使えなかった。`comp.glyph_flags` から
   `GlyphProgram.ignore_dof` へ伝播するよう修正。仕様変更なし
   （5.3節の既存規定どおり）。
2. **バリエーションテーブル単独残存を TH070 化**
   （`modify/modify_proto.py`）。`UNSUPPORTED_TAGS` に
   `gvar`/`cvar`/`avar`/`HVAR`/`VVAR`/`MVAR` を追加し、
   GDEF Item Variation Store（version 1.3 ヘッダの offset32）を
   生バイト列で検査する。lazy フォントの GDEF を展開すると
   B04/B14 バイト保持が壊れるため展開はしない（回帰で検出・是正済み）。
   `STAT` 単独は対象外。仕様は §5.7.1.2 と modify-profile §1.2 の
   可変フォント項へ1文追加のみ。Lean 生成表の再生成・再sync は
   統合担当へ委ねる（本系統では未実施）。
3. **CJK 文字リテラル宣言が誤 TH111 になっていた**
   （`kit/patched/fullfont.py`）。`glyph("漢")` は検証用 standalone
   合成で post format 2.0 名（latin-1）へ漢字を書けず、合成失敗が
   TH111 に化けていた。非 latin-1 名を `uniXXXX`/`uXXXXX` 等へ
   写像するよう修正し、Modify でも文字リテラル漢字宣言が通る。
   あわせて複合グリフへの `Contour[i]` 操作が TH108 で出ていたのを
   仕様5.7.5.2どおり TH032 へ振り替えた（`modify/source.py`、
   既存の TH004→TH032/TH069 振替の拡張。輪郭数0の TH108 は不変）。

## テスト（分母は各スイートのみ、受け入れ31件へ合算しない）

- 新規 `test_compiler5_fonts.py` **26/26 PASS**（約24秒）。
  内訳: CJK TTC 3、Sazanami 棚卸し・サブセット Modify・OTS・
  FreeType両ビルド・TH002/IgnoreDof/TH004/文字リテラル 11、
  Tangut 2、Yi 複合 3、可変フォント 7。
  全量 Sazanami Modify は時間のためスイート外の手動実測（上記）。
  フォント不在環境では該当チェックが FAIL として数えられる
  （黙って skip しない）。
- 関連回帰: `test_compiler4.py` 34/34、`modify/test_modify.py` 74/74
  （GDEF 展開版では B04/B14 が 73/74 となり、生バイト検査へ是正後に
  74/74 へ回復）、`modify/test_integration4.py` 38/38、
  `modify/test_integration5.py` 75/75。
- 受け入れハーネス全31件は統合担当の範囲のため本系統では未実行。

## 残FAIL・未検証（正直に残す）

- CFF 輪郭 CJK（Noto CJK TTC 本体）へのヒント付与は未対応・未検証。
  TH070 安全停止のみ確認。TTC の単体メンバー抽出入力も未実測
  （OTTO 判定は既存テストで確認済みの経路）。
- 可変フォントへのヒント付与（軸保持・gvar 整合）は未対応・未検証。
  TH070 安全停止のみ確認。CFF2 可変フォントは環境に無く未実測。
- Sazanami は既存ヒント命令を持たないため、既存命令付き CJK glyf
  （prep/fpgm 保持＋keep-append/replace 孤立参照）の実測は未実施。
  Tangut/Yi も同様に命令なし側の確認に限る。
- 全量 CJK Modify は1グリフでも31–37秒かかる。性能改善は未実施
  （K04 性能保証なしの既存残FAILに含まれる）。
- Baseline/CapHeight が CJK で TH004 になる場面の誘導改善
  （hint 文面の CJK 向け具体策）は未実施。Extremes 方式の案内は
  既存 hint の範囲。
- UNINTEGRATED 3件、K04 性能、K05 注釈なし素通り、K06 完走保証なし、
  K08 義務矛盾不在未証明、ライセンス未宣言（private 前提）は不変。
