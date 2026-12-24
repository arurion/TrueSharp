# Gemini独立検証トラック報告（2026-12-24）

compiler114と並行する読み取り専用トラック。コード修正なし、
public mainへのpushなし。

## 結果: Gemini応答を取得できず（未検証）

- gemini-4-hydrogen へ1回依頼: HTTP 200だが本文が空
  （usage: prompt 1,833 tokens、thoughts 8,192 tokens、
  total 10,025。出力上限を思考が消費したとみられる）。
- 出力上限を広げて再試行: HTTP 503 UNAVAILABLE
  （high demand）。
- 規定の振替で gemini-3.8-flash へ1回: 同じく HTTP 503。
- 指示どおり、ここでGeminiなしとして打ち切った。
  したがって盲点指摘・敵対的テスト入力は未取得であり、
  実行したテストは0件、再現数も0件（未検証であって
  「問題なし」ではない）。

## 検証環境

- 作業場を一時ディレクトリへコピー（logs/build除外）し、
  コピー上で実行する形を用意した。compiler114の
  作業ファイルには触れていない。
- 環境の疎通確認: `--version` は
  `TrueSharp 7.1.0-beta1 (practical beta, reference compiler; not GA)`、
  `examples/hello.tsharp --check` は exit 0
  （968 bytes would be written）。

## 再試行のために残すもの

依頼文は下に全文を残す。Geminiが回復したら、同じ依頼文を
gemini-4-hydrogen へ `--max-output-tokens 32768` 付きで
1回送り、返ってきたテスト入力をコピー環境で実行して
実測すること。依頼文にはローカルファイルパス・個人情報・
秘密を含めていない。

---

あなたは独立検証者です。あるコンパイラの検証範囲の盲点と、実行可能な敵対的テスト入力を提案してください。提案は後で実際に実行して裏を取ります。推測で「バグがある」と断言せず、「こういう入力でこうなったら問題」という形で書いてください。

# 対象: TrueSharp (True#)

TrueType VM（フォントヒンティングのバイトコード）向けの静的型付け高水準言語と、そのコンパイラ（Python実装、CLIあり）。7.1.0-beta1公開済みの実用ベータで、GAではない。仕様書（約1700行）＋Lean形式化＋コンパイラ実装がある。

必須用途3つ:
1. チューリング完全で遊ぶ（tape・while/for・非再帰関数・整数/ビット演算、結果はグリフ変形で観測）
2. フォントのヒンティングを楽にする（セマンティックセレクタでステム等を指定、ppem帯ごとのwhen、stab）
3. 既存フォントを改造する（Modify: 既存TrueTypeフォントへヒンティング追加/置換、未変更テーブル・グリフ保持）

ソース例:
```
// compute.trs
tape<int, 8> t;
fpgm {
  fn dbl(p: int) -> int { return p * 2; }
}
prep {
  t[0] = dbl(21);
}
glyph("H") {
  VerticalPair.Leftmost.AlignToGrid();
  Baseline.AlignToGrid();
  compute {
    var x: int = t[0] + 1;
    while (x > 0) { x = x - 1; }
  }
}
```
他に: glyph("A") { VerticalPair.Leftmost.AlignToGrid(); HorizontalBar.Middle.AlignToGrid(); }、型は int/funits/px/bool/frames 等の単位型、cast<px>(...)、asm { ... } 生バイトコードブロック、unsafe、when ppem帯、stab、セレクタ（VerticalPair.Leftmost、Baseline、CapHeight、Contour[i].Extremes、raw_pt(n)）、幾何メソッド（AlignToGrid, ShiftX/ShiftY, Touch, ConstrainTo, InterpolateBetween）。診断コードは TH001〜TH238 の92コード。CLIは --check、--format json、--mode keep-append|replace、--input-font、--outline-json、設定ファイル truesharp.toml。終了コード 0成功/1診断/2使用法・IO/3内部エラー。入力フォント上書き拒否、原子的書き込み。

# 現在の残FAIL（既知、ここは提案不要）
- UNINTEGRATED 3件（型検査完全性/直接API制限、stab select=All総命令数上限、Modify表合成のfullpath未統合）
- K04抽出: 性能保証なし、他書体未測定、臨界集合完全性未証明
- K05型検査: 注釈なし素通り（後方互換裁定）、型証明不能WS[]、tz_*最終値、保持上限超過、必須テーブル構造不正の残り（未知版OS/2生バイト保持、テーブル内部部品のcompile上書き等）、plain350/358文面重なりの裁定自体
- K06: 総命令数上限（TH238は警告で完走保証なし）
- K08: 義務矛盾不在未証明、未裁定33,466ペア（共有なし遠距離層）
- semantic71現行版Leanコンパイル未確認、Lean全体未完
- CFF/TTC/可変フォント未対応（TH070で安全停止）、serif系TH067（曖昧抽出、緩和は裁定待ち）、DSIG暗号検証なし（実署名はTH070拒否）、Python 3.14以降・fontTools 4.46未満未検証

# 失敗の仕方の型（これが繰り返し見つかってきた）
直近100弾以上の修正はほぼ全て次の4型のどれかで、毎弾2系統で新規50〜200件のテストが付く頻度で見つかり続けている:
1. 素通り受理: 不正な入力が診断なしに受理され、黙って落ちる/別物に化ける/壊れた出力になる。例: 関数識別子のメンバー形 my_fn.length が int定数0として生成されていた、添字形レシーバの幾何メソッド呼出文 arr[0].AlignToGrid(); がno-opとして黙って落ちていた、空グリフ名 glyph("") が合成名に化けて重複検出を回避していた、必須テーブル欠落フォントが欠落したまま出力されていた。
2. 診断化け: 本来THxxxであるべきエラーが別のコード（特に汎用のTH004や定数文脈のTH044）になる。例: void同士の比較が定数文脈でTH044化、stab例外左辺の未知メンバーがTH014化。
3. 未捕捉例外: 壊れたフォント/構築形入力でPython例外が漏れる（KeyError/IndexError等）。例: 範囲外gid、cmap実体None、post形式別内容の切断。
4. 黙った正規化: 入力の不正部分が保存時に黙って消える/書き換わる。例: 余分なglyf辞書項目・metrics項目・kernペアが保存で消失、post内部名が再読込で化ける。

入口が複数ある（CLIソース経路、直接API、対象限定入口 extract_outline/cap_height_ref/glyph_point_count/resolve_glyph、Standalone/Modify、Replace/Keep+Append）ため、ある入口で止めても別入口が素通る、という形も頻出。

# 試した手法と限界
- K08義務ペア裁定: 仕様の義務文同士の矛盾をペア単位で読解裁定（累計10万ペア超、確定矛盾は裁定範囲内0件。ただし未裁定層が残る）
- 必須テーブル構造不正の系統的潰し: テーブルごとに生形式/実体化形/構築形の不正を列挙してTH070停止（head/maxp/post/cmap/glyf/loca/hhea/hmtx/name/OS2/gasp/kern/prep/fpgm/cvt等を一巡）
- 統合回帰415スイート全exit 0、受け入れ31件（必須用途3つの受け入れ、PASS 31/FAIL 0）
- 実フォント掃引: システムフォント1,849件で誤拒否0、Modify成功分のチェックサム/OTS確認
- 限界: テストは「思いついた不正形」の列挙であり、生成的なファジングや差分検証（FreeType実機との生成コード意味論照合）は代表範囲のみ。型検査は注釈なし素通りを裁定で残している。

# 依頼
次の3点を出してください。
(a) 現在の検証範囲の盲点: 上記の手法・残FAILでカバーされていない領域を、理由付きで。既知残FAILの言い換えは不要。
(b) 実行可能な具体的敵対的テスト入力を15〜25件。各件に: 分類（ソース断片 / フォント変異手順 / CLI操作列）、入力そのもの（ソースはそのままファイルに書ける完全な断片、フォント変異はfontToolsで実行できる手順を具体的に、CLIは引数列）、期待される正しい挙動、問題が起きた場合の見え方（素通り/診断化け/未捕捉例外/黙った正規化のどれか）。文法の細部が不明な場合は推測でよいが、その旨を明記すること。既知の残FAIL・上記の具体例そのものの再提案は避け、隣接する未試行の形を狙うこと。
(c) 優先順位: (b)のうち先に実行すべき順と理由を簡潔に。

出力は日本語で、テスト入力はコードブロックでそのままコピーできる形にしてください。
