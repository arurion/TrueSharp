# TrueSharp 7.1.0（正式版）

TrueSharp（True#）は、TrueType 仮想マシンを対象に、フォントの
ヒンティングと、その中で動く計算を記述するための言語です。
このリポジトリ／作業場には、正式版 7.1.0 として固定した
言語仕様と参照コンパイラ CLI が入っています。

> **状態: TrueSharp 7.1.0（正式版、2026-12-30宣言）。**
> パッケージ版は `7.1.0` です。前版 7.1.0-beta2
> （2026-12-25 宣言、実用完成ベータ／保守移行点）は
> 実用ベータの区切りであり完全版ではありません。
> 7.0.0-rc64 は安全中核仕様として限定凍結されています。
> 2026-12-30 に正式完成基準（修正条項込み）を採用して
> 正式完成Trackを経て、本人の承認により
> 2026-12-30 に正式完成を宣言しました。
> 対応範囲は現行 `glyf`／CLI 限定（単一 `glyf`／CLI／
> Standalone UPEM 2048）であり、新機能はありません。
> 宣言の意味は正式完成基準どおり、対応範囲内で
> 既知 FAIL がなく、範囲外は診断で安全に止まり、
> 主張は証拠の範囲内にあることです。
> 配布はタグ `v7.1.0` の GitHub Release のみです。
> 対応・主張範囲外の未実装・未検証・既知の残制限は残っており、
> 本書でも隠さず書きます。現状の正は [`STATUS.md`](STATUS.md)、
> 言語の正は
> [`spec/truesharp-spec-7.1.0.md`](spec/truesharp-spec-7.1.0.md)
> です。ライセンスは Apache-2.0 です（[`LICENSE`](LICENSE) /
> [`NOTICE`](NOTICE)）。リポジトリは公開していますが、PyPI 等の
> 公開インデックスへは出していません。

## 対応・保証範囲と制限（要約）

この版は **TrueSharp 7.1.0（正式版、2026-12-30宣言）**です。
beta2 宣言後は保守モードでしたが、2026-12-30 に正式完成基準を
採用して正式完成Trackへ移行し、ゲート F1〜F10 を閉じて
宣言に至りました（判定は
[`docs/formal-acceptance.md`](docs/formal-acceptance.md)、基準は
`docs/formal-completion-criteria.md`、
決定記録は
[`docs/formal-completion-decisions.md`](docs/formal-completion-decisions.md)）。
能動的な FAIL 掘り（K08 感度確認の範囲拡大・敵対的
オブジェクト探索）は停止したままです。
診断契約面（診断コードIDの意味・終了コード・単一エラー時の
発火条件・CLI正式名と値分類・受理範囲と生成意味論）は
凍結しました。診断文言・複合エラー時の優先順位・
診断位置の細部・CLI略記は凍結外です。互換性の約束は
宣言時点（2026-12-30）から効きます。
互換性方針と非推奨化手順は
[`docs/compatibility.md`](docs/compatibility.md) にあります。
仕様の義務矛盾の不在は未証明で、Lean 形式化も
選択した抽象モデルと抽出表の内部整合性検査にとどまり、
仕様全体の形式化や end-to-end 証明は未完です。正式完成基準の修正条項5により、Leanは正式版の必須
ゲートから外れ、非保証・主張対象外の参考資産として
隔離・凍結されています。正式版配布物には含めず、
仕様編集への追随も行いません。
正式完成宣言をもってそれらを主張しません。完成後の保守はベストエフォートであり、不具合修正中心です。次期版の約束はありません。
詳細は
[`docs/release-notes.md`](docs/release-notes.md) と
[`STATUS.md`](STATUS.md) を参照してください。制限の網羅一覧は
[`LIMITATIONS.md`](LIMITATIONS.md)、beta2 完成基準は
[`docs/beta2-completion-criteria.md`](docs/beta2-completion-criteria.md)
を参照してください。

対応範囲と既知の制限の要約は次のとおりです。対応範囲外の入力では、
黙って壊れた出力を出さず、診断で止まることを原則とします。

- **対応フォント**: Modify は単一の TrueType 輪郭（`glyf`）
  フォントのみ。CFF／CFF2、TTC、WOFF／WOFF2、可変フォントは
  `TH070` で停止します。カラー／SVG テーブルは保持しますが、
  カラーグリフへの幾何操作は対象外です。
- **DSIG**: 実署名付き DSIG は `TH070` で拒否します
  （署名数0のダミーは保持）。署名の暗号検証はしません。
- **セレクタの曖昧さ**: serif 系などでセレクタが真に曖昧な
  場合は `TH067` で停止し、`Contour[i].Extremes` 等の代替指定へ
  誘導します。タイブレークで黙って選びません。
- **複合グリフ**: 複合グリフへの幾何操作は `TH032` です
  （コンポーネント側グリフで指定してください）。
- **replace**: 孤立参照が無いことを静的走査で証明できない
  置換は `TH073` で拒否します。参照命令自体の自動書き換えは
  未実装です。
- **Standalone**: 輪郭入力なしではグリフ輪郭はプレースホルダで、
  字形になりません。実輪郭には `--outline-json` /
  `--outline-font`（UPEM 2048 のみ）を使ってください。
- **性能**: セレクタ抽出の性能保証はありません。全グリフ一括
  適用のような用途では実用にならない水準です。暴走防止の
  安全上限（公開抽出1回あたり作業量80,000,000単位・頂点数
  16,384、超過は診断 `TH075`）はありますが、性能保証でも
  フォント全体の総時間の上限でもありません。
- **`stab select = All`**: 総命令数上限の完走保証はなく、
  `TH238` は stab All 断片単独の超過、`TH239` は実行単位
  ごとの合算推定（他コード・既存命令を含む）の超過の
  警告です（いずれも FreeType 上限 1,000,000 超過の警告で
  出力は生成し、終了コードは変わりません。推定は CLI の
  テキスト／JSON 要約にも出ます。誤差帯と途中打ち切りは
  保証外です。仕様 5.6.2節3項・7.2節2項）。
- **Python**: `requires-python >=3.10,<3.14`。主張範囲は
  Python 3.10〜3.13 で、6組合せ（3.10.22+fontTools 4.46.0／
  4.65.0、3.11.18+4.69.1、3.12.3+4.46.0／4.69.1、
  3.13.18+4.69.1）をクリーン環境で実測し、代表実行10件が
  全組合せで通り出力はバイト同一でした。3.14 以降と
  fontTools 4.46 未満・4.70 以降は主張外です。詳細は
  [`docs/compatibility.md`](docs/compatibility.md)。

**公開 API は CLI と TrueSharp ソース言語だけです。**
Modify 直接 `generate.Program` API を含む Python 側の内部
モジュールは内部 API であり、予告なく変わります。注釈なしの
単位不一致が素通りする既知の問題があるため、公開面には
含めず、信頼境界の外に置きます。`strict_types=True` は
明示オプトインの実験的扱いで、既定化しません。ソース内
`asm` の単位型と型証明不能な `WS[]` 書込み値は `unsafe`
境界として型保証の対象外です（スロットの生成時ガードと
既知禁止スロットの `TH116` は維持します）。`compute` 内の
未使用 `raw_pt` 束縛自体は権限診断を出さず、変位時に
`TH007` とします。ソース言語の文書化された受理範囲と
生成意味論は上記の診断契約面として凍結し、互換版では
破壊的に変更しません（変更する場合は非推奨化手順を踏みます）。

## できること（2つのプロファイル）

| プロファイル | 入力 | 出力 | 用途 |
|---|---|---|---|
| **Standalone** | TrueSharp ソース（＋任意で輪郭入力） | 新規合成した `.ttf` | ソースからフォントを作る、計算で遊ぶ |
| **Modify** | TrueSharp ソース＋既存 TrueType フォント | ヒンティングを追加／置換した `.ttf` | 既存フォントを改造する |

どちらになるかは、入力フォントを与えるかどうかで決まります
（`--input-font` があれば Modify、無ければ Standalone。
`--profile` で明示もできます）。入力フォントは上書きしません。

注意が1つあります。Standalone で輪郭入力を与えない場合、
グリフ輪郭は参照モデルの**プレースホルダ**であり、描画された
字形ではありません。実輪郭が要る場合は `--outline-json` か
`--outline-font` を使ってください（後述）。

## インストール

要件は Python 3.10〜3.13（`>=3.10,<3.14`）と
`fonttools>=4.46,<4.70` です（Python 3.10 では設定ファイル
読み取り用に `tomli` も必要で、パッケージ依存として宣言済み
です）。6組合せのクリーン環境実測で代表実行10件が全て通り、
出力はバイト同一でした（`reports/compiler180-b.md`）。
3.14 以降は主張外です。対応環境と互換性方針は
[`docs/compatibility.md`](docs/compatibility.md) を参照して
ください。

いちばん手軽なのは、インストールせず作業場から直接実行する
方法です。

```sh
python3 truesharp.py --help
python3 truesharp.py --version
```

仮想環境へ入れて `truesharp` コマンドにする方法もあります
（ローカル／private インストール専用です）。

```sh
python3 -m venv .venv
. .venv/bin/activate
pip install .
truesharp --help
```

開発用には editable install（`pip install -e .`）も使えます。
作業場ソースの編集がそのまま効きます。パッケージの詳細と
実測記録は [`docs/development.md`](docs/development.md) と
`reports/compiler5-packaging.md` を参照してください。
以下の例では `python3 truesharp.py` と書きますが、インストール
済みなら `truesharp` に読み替えられます。

## クイックスタート

同梱の [`examples/`](examples/README.md) をそのまま実行できます。
詳しい手順と読み方は [`docs/tutorial.md`](docs/tutorial.md) にあります。

```sh
# 1. Standalone: ソースからフォントを合成（輪郭はプレースホルダ）
python3 truesharp.py examples/hello.tsharp -o hello.ttf

# 2. Standalone + 実輪郭（JSON で輪郭を与える。unitsPerEm は 2048 固定）
python3 truesharp.py examples/standalone-H.tsharp \
  --outline-json examples/outline-H.json -o H.ttf

# 2'. Standalone + 実輪郭（UPEM 2048 の既存フォントから輪郭だけ借用）
python3 truesharp.py examples/standalone-H.tsharp \
  --outline-font /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf -o H.ttf

# 3. Modify: 既存フォントのグリフ H にヒンティングを追加
python3 truesharp.py examples/hint-H.tsharp \
  --input-font /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf \
  -o DejaVuSans-hinted.ttf

# 4. 検証のみ（出力ファイルを作らない）
python3 truesharp.py examples/hint-H.tsharp \
  --input-font /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf --check
```

成功すると `ok: <ソース> -> <出力> (standalone, N bytes)` の
ような1行が出ます（バイト数は入力と版で変わります）。
フォントのパスは環境に合わせて読み替えてください。
Modify の入力は `glyf` 輪郭を持つ単体 TrueType フォントのみ
対応で、CFF／TTC／WOFF／可変フォント等は診断 `TH070` で
安全に止まります（黙って変換しません）。

`-o` を省略すると、出力はカレントディレクトリではなく
**ソースと同じディレクトリ**に `<ソース名>.ttf` で書かれ、
既存の出力ファイルは上書きされます。入力フォント・ソース・
輪郭入力は上書きされません（同じパスを指定すると終了コード 2）。
Modify の試行錯誤では毎回原本を入力にしてください。
`keep-append` は冪等ではなく、出力フォントへ再適用すると
命令が積み上がります。安全な手順と詰まりどころは
[`docs/faq.md`](docs/faq.md) にまとめています。

## ソースファイル: `.tsharp` と `.trs`

拡張子は `.tsharp`（長形）と `.trs`（短形）の両方を使えます。
同一言語の同一形式で、拡張子で字句・構文・意味論・診断は
変わりません。使用例では主に長形を使い、
[`examples/compute.trs`](examples/compute.trs) が短形の実例です。
ソースは UTF-8 です（BOM は許容され、無視されます）。
標準入力からも読めます（その場合は `-o` が必須です）。

```sh
cat prog.trs | python3 truesharp.py - -o prog.ttf
```

最小のソースは、グリフ宣言とセレクタへの拘束だけです。

```text
glyph("H") {
  VerticalPair.Leftmost.AlignToGrid();
  Baseline.AlignToGrid();
}
```

`VerticalPair.Leftmost` や `Baseline` は、頂点番号ではなく
幾何的な意味で輪郭要素を選ぶ組み込みセレクタです。計算は
`tape`（メモリ）、`fpgm`（関数）、`prep`（初期化）、
グリフ内の `compute` ブロックで書けます
（[`examples/compute.trs`](examples/compute.trs) 参照）。
再帰呼出は禁止で、停止性は保証されません。言語の全体は
正式版 7.1.0 仕様を参照してください。
本書は言語リファレンスではありません。

## 設定ファイル

繰り返すオプションは `truesharp.toml` に書けます。カレント
ディレクトリとソースのディレクトリから上方探索し、
`--config PATH` で明示、`--no-config` で無効化できます。
優先順位は **CLI 引数 ＞ 設定ファイル ＞ 既定値** です。
相対パスは設定ファイルのディレクトリ基準で解決されます。
未知キー・型不正・列挙値不正はキー名付きで終了コード 2 に
なります。雛形は
[`examples/truesharp.toml.example`](examples/truesharp.toml.example)、
全項目は [`docs/cli-reference.md`](docs/cli-reference.md) にあります。

```toml
[modify]
input  = "input.ttf"
output = "output.ttf"
mode   = "keep-append"    # keep-append | replace
```

`mode` は Modify で既存命令をどう扱うかです。既定の
`keep-append` は保持して追加し、`replace` は置換します。
`replace` は、保持される既存命令が置換対象（fpgm／cvt、
割当が戻る Storage）を参照しないことを静的走査で証明できた
範囲だけ受理し、証明できない場合は `TH073` で拒否します。
その場合の参照列挙（`--list-references`）や、明示オプトインの
自動除去（`--auto-remove-referencing-glyphs`）も用意されています。
参照命令自体の自動書き換えは未実装です。

## 診断と終了コード

エラーは位置・コード・名前・説明・修正提案付きで出ます。

```text
bad.tsharp:1:14: error: TH004 UndefinedSelector [geometry]
  glyph("A") { Nope.AlignToGrid(); }
               ^
  説明: 指定されたトポロジー要素がグリフ内に存在しない
  修正提案: セレクタ名の綴りと、そのトポロジー要素がグリフ内に存在するか確認してください（存在しない要素は指定できません）。
  具体策: その要素が輪郭に無い場合は、Contour[i].Extremes.* または unsafe(RawPoints) の raw_pt(...) で直接指定できます。
```

`--format json` では、診断ごとに `code`／`name`／`severity`／
`phase`／`line`／`column`／`message`（説明本文）／`hint`
（修正提案）／`context_hint`（文脈で確定できる場合の具体策）／
`detail`（Modify 側の具体的理由、ある場合）を含む機械可読
サマリを標準出力へ1オブジェクトで出します。診断コードは
仕様 7.1 節の全94コード分の説明・提案を同梱し、網羅を
テストで機械確認しています。ただし「説明がある」ことと
「全診断の発火条件が完全である」ことは別で、後者は
保証範囲外です。

| 終了コード | 意味 |
|---|---|
| 0 | 成功（警告が出ている場合を含む） |
| 1 | コンパイル診断（致命的 `THxxx`）／Modify プロファイルエラー |
| 2 | 使用法・I/O・設定ファイルのエラー |
| 3 | 内部エラー（`--verbose` でトレースバック表示） |

詰まったら、まず終了コードで大分類し、意図しない
`truesharp.toml`（上方探索）が効いていないかを `--no-config` と
`--format json` の `config` フィールドで切り分けてください。
よくあるエラー（`TH004`／`TH067`、`TH070`〜`TH073`、`TH238` 等）の
判別と対処、Modify の安全な手順は [`docs/faq.md`](docs/faq.md) に
あります。

## 制限と残 FAIL（正直に）

初見で踏みやすいものから挙げます。網羅的な台帳は
[`STATUS.md`](STATUS.md) です。

- **Standalone のプレースホルダ輪郭**: 輪郭入力なしでは字形に
  なりません。`--outline-font` は UPEM 2048 のフォントから
  宣言グリフの輪郭だけを借ります（メトリクス・カーニングは
  借りません）。UPEM が違うフォントは黙って換算せず `TH070`
  で拒否します。そのフォント自体をヒントするなら Modify を
  使ってください。
- **Modify の対応範囲**: CFF／CFF2、TTC、WOFF／WOFF2、
  可変フォント、カラー／SVG グリフへの幾何操作は未対応で、
  `TH070` で止まります。輪郭そのものの編集、グリフの
  追加・削除・並べ替えもできません。複合グリフへの幾何操作は
  `TH032` です（コンポーネント側グリフへ誘導されます）。
- **replace の保守性**: 証明できない孤立参照は `TH073` で
  拒否します。到達不能な参照も列挙・除去対象になるなど、
  保守側に倒れています。GS 依存は未検出です。
- **性能**: セレクタ抽出は実在グリフで重く、性能保証は
  ありません。全グリフ一括適用のような用途では実用に
  ならない水準です。CJK 全量 Modify も数十秒級で未改善です。
  暴走防止として公開抽出1回ごとの決定的安全上限（作業量
  80,000,000単位・頂点数16,384、超過は `TH075`、仕様
  3.6.1節11項）がありますが、上限内でも秒級から数十秒級
  かかり得ます。フォント全体の総時間への集約上限はなく、
  一括適用の総時間は保証しません。臨界点修正の影響測定は
  Tangut／Sazanami の全輪郭グリフを含む6書体累計31,398件で
  署名変化0件まで進みましたが、他書体は未測定であり、
  臨界集合の完全性は未証明です。K04完了の主張では
  ありません。
- **型検査の素通り**: 注釈もアンカーも無い Modify 直接 API の
  単位不一致などは依然素通りします。WS[] を含まない `raw`
  asm は未知書込み扱いから外れて最終値まで追跡されますが、
  書込み値の型が証明できる WS[] 入り `raw` は型付き
  may-write 代替として追跡されます（GC/MD 由来・同単位
  除算・分岐合流型集合・同一 raw 内既知スロット RS 由来・
  動的 CINDEX/MINDEX 候補型和集合・GETINFO由来intまで）が、型証明不能
  WS[]（GPV/GFV 由来等）は `unsafe` 境界として型保証の
  対象外です。`tz_*` 最終値・型代替和集合256超過は直接
  Program API（内部API・信頼境界外）側の既知制限であり、
  公開CLI経路では再現しません（LIMITATIONS.md 参照）。型検査の網羅性は
  プローブ裏付けのみで未証明です。なお固定効果表6件は
  全256 opcodeでVM意味論と照合済みで食い違い0件です
  （迂回形12件はTH116、予約opcodeはTH073）。
  MayLeak表の欠落は是正済みで、MUL/DIV由来個数は
  数学的exactかつ中間積32bit内のみ畳み込み、連続raw文と
  asmブロック間の証明済みloop/ZP状態も持ち越しますが、
  入口loop単独raw・介在文経由・動的個数・非exact
  MUL/DIV・合流後未知化等は保守的過剰近似のままです）。
- **`stab select = All` の完走**: 総命令数上限は保証外です
  （仕様 5.6.2節3項・7.2節2項）。`TH238` は stab All
  断片単独、`TH239` は実行単位ごとの合算推定（stab 断片＋
  他コード・既存命令）の警告であり、完走保証は行いません。
  推定の区間・上限不明の理由は生成結果の合算報告と CLI
  要約（`instruction_estimate`）に残ります。
- **仕様の整合性**: 義務矛盾の不在は未証明です。素の
  マーカーなし対向77,795ペアは裁定済みで確定矛盾・緊張0件
  ですが、各裁定範囲内のみの主張であり、母集団定義・分類
  代替読解等の感度確認の残りがあります（現状は
  [`STATUS.md`](STATUS.md)）。感度確認の範囲拡大は beta2
  方針として停止しています。
  Lean 形式化は選択した抽象モデルと抽出表の内部整合性検査で
  あり、仕様全体の形式化や end-to-end 証明ではありません。
  semantic71 現行版の Lean コンパイル確認も未完です。
- **UNINTEGRATED は0件**です（compiler127 で決着。型検査は
  安全側クローズ＋仕様3.9節の既知制限明記、stab 総命令数は
  保証外明文化（仕様5.6.2節3項・7.1.3節・7.2節2項）、Modify
  表合成は単一入口 `compile_entry(profile="modify")` への
  統合完成。合成実装が `modify/` モジュールにあること自体は
  未統合の経路ではありません）。決着は「制限が消えた」意味
  ではなく、残る制限は [`LIMITATIONS.md`](LIMITATIONS.md) と
  上記各項のとおり残ります。
- **実フォント範囲**: システムフォント1,849ファイルへの
  Modifyスイープで適応型3グリフ形はglyf持ち1,844件
  全件PASS・内部エラー0件でしたが、CFF/TTC/可変
  フォントはTH070安全停止のままで未対応です。
- **検証範囲**: 受け入れハーネスは PASS 31／FAIL 0／全31件
  ですが、これは31ケースの範囲の主張です。他スイートの件数を
  合算した見出し化はしません。ZIP 単体では ELF 除外のため
  ハーネスを PASS まで実行できません。
- **前版の欠陥**: rc64 凍結版には記録のみで無修正の欠陥が
  あります（凍結のため）。7.1 側で直したものが rc64 へ
  遡及することはありません。

## ドキュメント

- [`docs/tutorial.md`](docs/tutorial.md) — 手を動かす入門
  （Standalone／Modify／設定／診断の読み方）
- [`docs/cli-reference.md`](docs/cli-reference.md) — CLI 全
  オプション、設定ファイル全項目、JSON 出力、終了コード
- [`docs/faq.md`](docs/faq.md) — FAQ／トラブルシューティング
  （切り分け、Modify の安全な手順、よくあるエラーと対処）
- [`docs/examples.md`](docs/examples.md) — `examples/` 各ファイルの説明
- [`docs/release-notes.md`](docs/release-notes.md) — 正式版
  7.1.0 の追記と beta2・RC1／RC2 の記録、公開 API・制限・
  実測範囲
- [`LIMITATIONS.md`](LIMITATIONS.md) — 対応範囲と保証範囲、
  既知の制限の網羅一覧
- [`docs/beta2-completion-criteria.md`](docs/beta2-completion-criteria.md)
  — 7.1.0-beta2 完成基準（G1〜G6）と達成状況
- [`docs/beta2-decisions.md`](docs/beta2-decisions.md) — beta2
  保留判断の記録（serif系 TH067 確定、Apache-2.0 遡及適用は
  遡及しないことで確定）
- [`docs/formal-completion-criteria.md`](docs/formal-completion-criteria.md)
  — 正式完成基準（2026-12-30確定、修正条項優先）
- [`docs/development.md`](docs/development.md) — 作業場の構成、
  テスト、受け入れハーネス、パッケージ
- [`STATUS.md`](STATUS.md) — 現状と残 FAIL の台帳
- [`spec/truesharp-spec-7.1.0.md`](spec/truesharp-spec-7.1.0.md)
  — 言語仕様（正式版 7.1.0、2026-12-30宣言）
- `reports/` — 各弾の報告・台帳

## 作業場について

- 開始日: 2026-12-18。前版 7.0.0-rc64（限定凍結）
  の凍結版 ZIP SHA-256 は
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  で、凍結版は変更しません。本作業場は旧作業名 7.1.0-rc1 の
  作業場であり、正式版 7.1.0 はここで作成しました。
- ディレクトリ: `spec/` 言語仕様、`kit/` 検証キット、
  `modify/` Modify Profile、`examples/` 使用例、`docs/` 本書群、
  `reports/` 報告・台帳、`logs/` 実行ログ。
- キックオフ計画は goals files の
  `TrueSharp-7.1.0-rc1-キックオフ.md` を参照してください。

## ライセンス

TrueSharp 7.1.0-rc1（7.1.0-beta1・7.1.0-beta2 を含む）以降は
Apache License, Version 2.0（Apache-2.0）で提供されます。
2026-12-25 の確定により、凍結版 7.0.0-rc64 と過去版アーカイブ
（TypeHint 1.0 〜 rc63）には Apache-2.0 は遡及適用されません。
全文は [`LICENSE`](LICENSE)、適用範囲の正本は [`NOTICE`](NOTICE)
を参照してください（決定記録は
[`docs/beta2-decisions.md`](docs/beta2-decisions.md) §2）。

TrueSharp で生成・改造したフォントの権利は利用者に帰属し、
本ライセンスの対象外です。
