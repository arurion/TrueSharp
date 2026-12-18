# K05続き: test_fail11 旧仕様ファイル名参照の修正（7.1.0-rc1）

日付: 2026-12-18
対象: `kit/patched/test_fail11_group1.py` / `test_fail11_group2.py` /
`test_fail11_group3.py`
現行仕様: `spec/truesharp-spec-7.1.0-rc1-draft.md`
（SHA-256 `c4a3fdbc3ec865331de7a4748d6e45d99e623ab6ae889c9e9750b4ad482a3031`、
実行時点）
rc64凍結版は変更していない。`fullpath.py` は編集していない（別作業中）。
GA/完了宣言はしていない。残FAILは下記の通り正直に残す。

## 修正前（再現）

```
cd ~/workspace/projects/truesharp/7.1.0-rc1/kit/patched
python3 test_fail11_group1.py   # exit 1, FileNotFoundError:
                                #   ../../spec/truesharp-spec-7.0.0-rc64-draft.md
python3 test_fail11_group3.py   # exit 1, 同上（spec読み込みで即死）
python3 test_fail11_group2.py   # exit 0, 106/106 PASS（仕様ファイル参照なし）
```

group2 は仕様ファイル名を参照しておらず、修正不要だった。

## 変更内容

### group1: 参照先修正のみで完了

- 仕様パス `truesharp-spec-7.0.0-rc64-draft.md` →
  `truesharp-spec-7.1.0-rc1-draft.md` の1箇所のみ。
- 期待値は一切変更していない。仕様文面チェック
  （D05/D06/E11/E15-spec-text の各トークン）は現行仕様に全て存在し、
  全ケースがそのまま通った。

### group3: 参照先修正だけでは済まなかった

仕様パスを付け替えただけでは、次の FileNotFound で再び死ぬことを実測した:

```
FileNotFoundError: .../7.1.0-rc1/ga-lean/GA-readiness-report-rc64-draft.md
```

理由: group3 は元々 rc64-revision 作業場の構成
（`spec/` + `ga-lean/` + `reports/original-hashes.txt`）を前提としており、
7.1.0-rc1 作業場には `ga-lean/`（GA報告・Leanドラフト）自体が
コピーされていない。rc64凍結側のファイルを借用して指すことはせず
（凍結成果物を7.1の検証として数えることになるため）、
GA/Lean ファイルを捏造もしていない。

最小限の構造修正（期待値の緩和なし）:

1. 仕様パスを現行名へ付け替え。あわせて「G06 spec draft filename」
   チェック内の期待文字列も旧名→現行名へ付け替え（参照先修正の
   一部。GA入力が無い現状ではどちらでもFAIL）。
2. GA入力が無い場合は空文字列として読み進め、欠落を
   `G06 GA input exists` / `G06 Lean input exists` の明示FAIL 2件として
   数える（分母は元の63→65）。セクション分割・ハッシュ計算にも
   欠落ガードを入れ、クラッシュではなくFAILとして報告される形にした。
3. 入力欠落時に空集合で真になってしまう空虚なPASS 3件
   （G06 no fabricated report date、I09 regions match、
   I09 every row states driver and verdict）に非空条件を追加した。
   これは期待値の緩和ではなく厳格化である。

それ以外の期待値（J01の版・日付・凍結日未確定、J02番号列、I09の24行等）
は変更していない。

## 実行結果（修正後）

```
cd ~/workspace/projects/truesharp/7.1.0-rc1/kit/patched
python3 test_fail11_group1.py   # exit 0
python3 test_fail11_group2.py   # exit 0
python3 test_fail11_group3.py   # exit 1
```

| テスト | 結果 | 備考 |
|---|---|---|
| group1 | **132/132 PASS** | 分母外の残FAIL表示3件（D06 unsafeガード省略未実装、E11実行時オーバーフロー未定義で値未検証、D05 FreeType以外のラスタライザ未検証）は従来通り |
| group2 | **106/106 PASS** | 変更なし。分母外の残FAIL表示1件（幾何op無しグリフ等）は従来通り |
| group3 | **40/65 PASS、25 FAIL** | 下記内訳。FileNotFoundクラッシュは解消 |

group3 の PASS 40件内訳: J01 3件、J02仕様側7件
（rc64変更履歴の番号列 `[1,2,3,4,5,7,8,9,10,11,12,13,14,15,16,6]` と
対応注記6件は現行仕様でも成立）、I09の算術6件・ドライバ存在13件・
ライブラリ性4件・トークン7件。

## 残FAIL（group3、25件）

1. **入力欠落 2件**: `ga-lean/GA-readiness-report-rc64-draft.md` と
   `ga-lean/truesharp-rc64-lean4-all-draft.lean` が7.1作業場に無い。
2. **GA入力依存 20件**: G06の対象版・ファイル名・スナップショット
   ハッシュ・凍結日未確定等9件、J02のGA§1番号列と対応行5件、
   I09のGA§2/対応表6件。GA報告が無い以上、検証不能としてFAILのまま。
   7.1向けGA報告/Leanを用意するか、group3自体をrc64専用として
   切り離すかは方針判断待ち。
3. **J01 3件**: 現行仕様ヘッダは
   「最終更新日: 2026-12-18（限定凍結日）」「凍結日: 2026-12-18（…）」
   であり、group3の期待（改訂ドラフト日・凍結日未確定）と一致しない。
   これはテスト側の期待が凍結前の前提のままであることと、
   ファイル名は7.1.0-rc1なのにヘッダのバージョン表記が
   `7.0.0-rc64` のまま（J01 version がPASSするのはこのため）である
   ことの両方を示す。仕様ヘッダを7.1表記へ更新するか、group3の
   J01期待を限定凍結後の前提へ書き換えるかは、根拠を伴う方針判断が
   必要なため、今回はどちらも行わずFAILとして残した。

なお `reports/original-hashes.txt` も7.1作業場に無いが、元コードが
存在チェック付きのためスキップされ、件数には入っていない
（原稿不変チェックは未実施）。

## 結論

- group1/group2 は参照先修正のみ（group2は無修正）で全PASS。
- group3 はクラッシュ解消まで。25 FAILは入力欠落と凍結前前提の
  期待によるもので、期待値を書き換えて消すことはしていない。
- K05全体の完了とは主張しない。
