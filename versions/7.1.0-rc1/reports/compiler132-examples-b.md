# compiler132 系統B 報告（例・チュートリアル・FAQ）

beta2 保守モード。compiler131 系統Eで修正された
compose（複合レコード生成）と cmap（AGL バインド）の
例・説明追加を中心に、実際に CLI で実行し出力フォントを
fontTools で読み戻して確認したものだけを文書化した。
編集範囲は `examples/`・`docs/`・`MANIFEST.in`・
`setup.py` の例リスト追随のみ。コード本体・仕様・STATUS・
LIMITATIONS は触っていない。版番号は上げていない。
GA・凍結・完了宣言ではない。push・ZIP・統合回帰は
していない。

## 追加した例（1件＋輪郭JSON 1件）

### `examples/compose-acute.tsharp`＋`examples/outline-compose.json`

`A`（外形＋カウンターの2輪郭）と原点付近に描いた
`acute` を成分とし、`compose` で `Aacute` を作る
Standalone 例。複合グリフ自身の輪郭項目は輪郭JSONに
置いていない。

```sh
python3 truesharp.py --no-config examples/compose-acute.tsharp \
  --outline-json examples/outline-compose.json -o /tmp/Aacute.ttf
# ok: ... (standalone, 1112 bytes), exit 0
```

読み戻し確認（SHA-256 `f42ba1e7…`）:

- グリフ順 `['.notdef', 'A', 'acute', 'Aacute', 'space']`
- `Aacute` は複合レコード（`isComposite()` 真、
  `numberOfContours = -1`）、成分 `A@(0, 0)`／
  `acute@(400, 1550)`、展開後 BBox (100, 0, 1300, 1800)
- `hmtx`: `Aacute = (1400, 100)`（展開後 BBox からの
  補完）、`A = (1400, 100)`、`acute = (450, 0)`、
  `space = (512, 0)`
- `maxp` 複合欄: maxCompositePoints 15／
  maxCompositeContours 3／maxComponentElements 2／
  maxComponentDepth 1。全体チェックサム `0xB1B0AFBA`
- cmap Format 4／12 とも
  `{U+0020: space, U+0041: A, U+00B4: acute,
  U+00C1: Aacute}`

## 文書の追記・同期

- `examples/README.md`: 一覧へ2件追加。
- `docs/examples.md`: 一覧へ2件追加、
  `compose-acute.tsharp` 節を新設（実行コマンド、
  読み戻し値、Modify との意味の違い）。
  `standalone-H` 節へ cmap 2件
  （U+0020→space、U+0048→H。再実行で確認）の明記を追加。
- `docs/tutorial.md`: 第2.6節「複合グリフと cmap」を
  新設（既存の節番号は不変）。
- `docs/faq.md`: 「複合グリフ（compose）の書き方と
  止まり方」「文字が cmap に入らない／入る名前
  （Standalone）」を新設し、診断早見表へ
  `TH028`／`TH063`／`TH040` の行を追加。
- `MANIFEST.in`／`setup.py`: examples include 行と
  `EXAMPLES` リストへ2件追随（例リストのみ）。

## 文書に書いた挙動の実測一覧

すべて本系統で実際に発火・読み戻しして確認した:

| 確認した挙動 | 結果 |
|---|---|
| `compose` の `@(x, y)` 省略 | (0, 0) に配置、exit 0 |
| `metrics("Aacute") { advance = 1500 }` | `hmtx` (1500, 100) に上書き、exit 0 |
| 複合グリフ内の幾何セレクタ | `TH032`、exit 1 |
| 複合グリフ内の純粋 `compute` | 成功、命令列7バイト保持、exit 0 |
| 未宣言成分 `compose("nosuch" ...)` | `TH028`、exit 1 |
| 展開後 BBox の int16 超過（offset 32500） | `TH063`、exit 1 |
| cmap: 単一文字 `B`／AGL `Alpha`／`"\u{3042}"` | U+0042／U+0391／U+3042 が登録 |
| cmap: `uni0043`／`u1F600`／`base_stem` | いずれも未登録 |
| cmap: 字面 `"\uffff"` | 未登録（post 名 `uniFFFF`） |
| `acute` と字面 `´` の二重宣言 | `TH040`、exit 1 |
| Modify `compose` が既存構造と一致（DejaVu Sans `Aacute`＝`A@(0,0)`／`Acute@(1212,373)`） | 成功、成分・hmtx (1401, 16)・cmap U+00C1・グリフ数6253を保持 |
| Modify `compose` の不一致（`acute` 小文字・オフセット違い） | `TH073`（構造変更は未対応）、exit 1 |
| `standalone-H`＋`outline-H.json` の cmap | Format 4／12 とも `{U+0020: space, U+0048: H}` |

文書では、AGL 判定表が fontTools の `AGL2UV`（586件）で
AGL 2.0 `glyphlist.txt` との完全一致は未検証であること、
表に無い名前は開発用名扱いで cmap に入らないことを
FAQ に明記した（系統E報告の残制限の利用者向け言い換え）。
単一グリフ内の複数 `compose` 文については、仕様の
`TH050` と実装の受理が食い違う既知の残制限のため、
「1グリフに1つ書く」という書き方だけを示し、診断の
有無は主張していない。

## 既存例の再実行（回帰確認）

全例を `--no-config` で再実行し、すべて exit 0・警告なしを
確認した: `hello`、`standalone-H`（`--outline-json` と
`--outline-font` の両方）、`font-metrics`、
`explicit-points`、`compose-acute`（新規）、`hint-ppem`、
`compute --check`、`turing-sieve`（実輪郭）、`hint-H` と
`modify-capitals`（DejaVu Sans への Modify）。

梱包追随の確認として `test_compiler9_sdist.py` を単独実行し
14/14 PASS（sdist 内の相対リンク94件が全て解決、wheel は
runtime-only のまま）。統合回帰全体は統合担当の範囲で
本系統では未実行。

## 申し送り・残制限

- コード本体のバグは本系統では踏んでいない（上表の
  診断はいずれも仕様・系統E報告と一致する挙動）。
- 新規例は Standalone＋輪郭JSONでのみ確認した。
  `--outline-font` で成分輪郭を借りる compose の形と、
  入れ子複合（複合の成分が複合）の例は置いていない
  （系統Eのテストでは確認済みだが、例としての実測は
  本系統ではしていないため文書化していない）。
- 生成フォントの描画（ラスタライザでの見え方）は
  確認していない。確認範囲は CLI の終了コード・診断と
  fontTools 読み戻し（成分・cmap・hmtx・maxp・
  チェックサム）までである。
- 既存の残 FAIL・既知制限は `LIMITATIONS.md` のとおり
  残る。本系統の変更で解消したものはない。
