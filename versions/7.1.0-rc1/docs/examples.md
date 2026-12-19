# examples/ の説明

同梱の使用例ファイルの索引です。すべて作業場ルートから
実行できます（インストール済みなら `python3 truesharp.py` を
`truesharp` に読み替え）。手順の解説は
[`tutorial.md`](tutorial.md)、オプションの詳細は
[`cli-reference.md`](cli-reference.md) を参照してください。
TrueSharp 7.1.0-rc1 は未凍結ドラフトであり、GA・完了宣言では
ありません。

## 一覧

| ファイル | 種類 | 何を示すか |
|---|---|---|
| [`../examples/hello.tsharp`](../examples/hello.tsharp) | Standalone ソース | 最小のグリフ宣言とセレクタ拘束 |
| [`../examples/standalone-H.tsharp`](../examples/standalone-H.tsharp) | Standalone ソース | 実輪郭入力と組み合わせる宣言（`H`＋`space`） |
| [`../examples/outline-H.json`](../examples/outline-H.json) | 輪郭 JSON | 仕様 1.1.2 の正規スキーマの実例 |
| [`../examples/hint-H.tsharp`](../examples/hint-H.tsharp) | Modify ソース | 既存フォントの `H` へのヒンティング追加 |
| [`../examples/compute.trs`](../examples/compute.trs) | ソース（短形拡張子） | `tape`／`fpgm` 関数／`prep`／`compute` の計算 |
| [`../examples/truesharp.toml.example`](../examples/truesharp.toml.example) | 設定雛形 | `truesharp.toml` の全項目コメント付き雛形 |

## hello.tsharp

```sh
python3 truesharp.py examples/hello.tsharp -o hello.ttf
```

グリフ `A` に `VerticalPair.Leftmost` と
`HorizontalBar.Middle` の拘束を付けた最小例です。
輪郭入力が無いため、生成グリフの輪郭は参照モデルの
プレースホルダであり、描画された字形ではありません。
コンパイル経路の確認用です。

## standalone-H.tsharp と outline-H.json

```sh
python3 truesharp.py examples/standalone-H.tsharp \
  --outline-json examples/outline-H.json -o H.ttf

# UPEM 2048 の既存フォントから輪郭だけ借りる形
python3 truesharp.py examples/standalone-H.tsharp \
  --outline-font /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf -o H.ttf
```

ソースはグリフ `H`（`VerticalPair.Leftmost` と `Baseline` の
拘束）と空白グリフ `space`（空宣言）を宣言します。
`outline-H.json` は `unitsPerEm: 2048` で、`H` の輪郭
（12頂点・1輪郭）と `space` の `"contours": []` を持ちます。
頂点は `x`／`y`／`onCurve` の3字段です。輪郭入力なしで
実行するとプレースホルダ輪郭になります。`--outline-font` は
輪郭のみ借用で、メトリクス・カーニングは借りません。
UPEM が 2048 でないフォントは `TH070` です。

## hint-H.tsharp

```sh
python3 truesharp.py examples/hint-H.tsharp \
  --input-font /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf \
  -o DejaVuSans-hinted.ttf

# 検証のみ
python3 truesharp.py examples/hint-H.tsharp \
  --input-font /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf --check
```

Modify の基本例です。既定モード `keep-append` で、既存
フォントのグリフ `H` に拘束を追加します。入力フォントは
上書きされません。対象は `glyf` 輪郭の単体 TrueType
フォントのみで、CFF／可変フォント等は `TH070` です。
`--mode replace` や孤立参照の扱いは
[`tutorial.md`](tutorial.md) 第3.1節を参照してください。
フォントのパスは環境に合わせて読み替えてください。

## compute.trs

```sh
python3 truesharp.py examples/compute.trs --check
```

短形拡張子 `.trs` の実例で、`.tsharp` と同一言語です。
`tape<int, 8>` のメモリ、`fpgm` の関数 `dbl`、`prep` での
初期化、グリフ内 `compute` ブロックの `while` ループを
組み合わせ、計算結果がヒンティング側の文脈に置かれる形を
示します。輪郭入力が無いため Standalone 出力の輪郭は
プレースホルダです。再帰は禁止で、停止性は保証されません。

## truesharp.toml.example

設定ファイルの雛形です。`truesharp.toml` にコピーして
使います（カレントディレクトリとソースのディレクトリから
上方探索されます）。トップレベル項目、`[modify]`、
`[modify.components]`、`[[modify.glyphs]]` の全項目が
コメント付きで書かれています。優先順位は CLI 引数 ＞
設定ファイル ＞ 既定値、相対パスは設定ファイルの
ディレクトリ基準です。詳細は
[`cli-reference.md`](cli-reference.md) の設定節を参照して
ください。
