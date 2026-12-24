# コンパイラ compiler116 系統A 報告（2026-12-24）

残FAIL「CLI 出力先 IO エラーの終了コード」（Gemini 独立検証
[C2]、`reports/gemini-verification-2026-12-24.md`）を是正した。
対象は `truesharp.py`（CLI 本体）のみ。kit/fullpath 系・
仕様・統合報告・生成表には触れていない（系統Bが編集中）。
出力先が既存ディレクトリ／特殊ファイル（シンボリック
リンクでない）ならコンパイル前に使用法・IO エラー exit 2、
書き込み時に出る OSError は汎用例外ハンドラで TH コード
判定の後に IO エラー exit 2 へ写像する（契約: 0成功/
1診断/2使用法・IO/3内部エラー）。特殊ファイル置換は
今回の是正範囲に含めた（判断理由は下記）。正常入力の
生成バイトは不変、旧期待追随・期待緩和なし。
GA・凍結・完了宣言ではない。UNINTEGRATED 3件ほか既知
残FAILは未解消（FAIL表示を維持）。仕様変更履歴116・
統合回帰・ZIP・pushは統合担当が直列実施する。
serif系TH067緩和はユーザー裁定が必要なため触れていない。
受け入れ31件は分母分離のため統合報告側で単独実行する。

## 実測（是正前）

前任実測を引き継ぎ、本系統でも再現を確認した。

- standalone/modify とも `-o <既存ディレクトリ>` で
  `internal error: IsADirectoryError`、exit 3。
  `--format json` でも exit 3（summary の error が
  internal error）。
- 隣接形も同じ根（書き込み時 OSError が汎用
  `except Exception` に落ちて exit 3 化）で、両経路とも
  exit 3: 親が通常ファイル（`-o afile/out.ttf`）
  FileExistsError、ファイル名300字 OSError
  （ENAMETOOLONG）、`-o /proc/out.ttf`
  FileNotFoundError。
- 出力先が FIFO の場合は原子的置換（`os.replace`）で
  黙って通常ファイルに置き換わり exit 0 だった。前任
  実測では `/dev/null` と `/dev/full` がこの置換で
  削除され、現在この VM では `/dev/null` は通常ファイル
  化し `/dev/full` は存在しない。本系統では `/dev` 配下
  を出力先に一切使っていない。復旧も範囲外として
  行っていない。
- 既存の意図的挙動: 親ディレクトリ不在は自動作成して
  exit 0（両経路）、シンボリックリンク→ディレクトリ／
  ぶら下がりリンクは `os.replace` がリンク自体を置換
  して exit 0（リンク先ディレクトリは空のまま）、
  `--check -o <ディレクトリ>` は exit 0、一時ファイル
  残骸なし。

## 是正内容

すべて `truesharp.py` 内。

1. `_output_rejection(path)` を新設。`os.lstat` で出力先
   を見て、既存ディレクトリなら
   `output path is a directory: ...`、FIFO・ソケット・
   デバイス等の特殊ファイルなら
   `output path is not a regular file: ...` を返す。
   シンボリックリンク（リンク先がディレクトリ・FIFO・
   不在でも）と通常ファイルは拒否しない（リンク自体の
   置換という既存挙動を維持）。不在パスと lstat 自体の
   失敗（親が通常ファイル、名前長超過等）は書き込み
   本体に委ね、そちらの OSError を下記2で写像する。
2. `main()` の出力先確定部（入力フォント・ソース・
   輪郭入力との同一パス拒否の後）で事前確認し、拒否
   対象なら `usage_error` で exit 2。`--check` /
   `--list-references` では出力先が確定しないため
   確認自体を行わず、従来どおり `-o` を無視して
   exit 0 になる。既定出力名・設定ファイルの output・
   stdin ソース・相対パス・`-o .` も同じ経路で exit 2。
   事前確認はコンパイルより前なので、診断のある
   ソースでも出力先ディレクトリが先に exit 2 になる
   （是正方針(1)どおり。テストで固定）。
3. 汎用例外ハンドラで、TH コード判定の後に
   `isinstance(e, OSError)` を IO エラー exit 2 へ
   写像する（text は stderr に
   `truesharp: error: I/O error: ...`、JSON は summary
   の error に同じ文面、ok は false）。TH コードを
   持つ OSError は従来どおり診断 exit 1。`--verbose`
   でも IO エラーは再送出せず exit 2（内部エラーでは
   ないため）。OSError 以外の例外は従来どおり
   internal error exit 3（`--verbose` で再送出）。
   この写像は書き込み時だけでなく、輪郭入力・入力
   フォントの読み込み時に出る OSError（競合・権限等）
   にも及ぶが、いずれも IO エラーとして exit 2 が
   契約に合う。
4. standalone の `_atomic_write` は `os.replace` 直前
   にも `_output_rejection` を再確認し、拒否対象に
   なっていたら OSError（ディレクトリは EISDIR、
   特殊ファイルは EINVAL）を投げて一時ファイルを
   片付ける。事前確認からコンパイル完了までの間に
   出力先が差し替えられた場合の窓を狭めるため。
   Modify 経路は `modify_proto` 内で書き込むため
   CLI 側に置換直前フックがなく、この再確認は
   できない（残FAIL）。

特殊ファイル置換を範囲に含めた理由: ディレクトリと
同じ `_output_rejection` の一分岐で閉じられ、FIFO で
実測した「黙って置換して exit 0」は `/dev/null` 削除
と同型の破壊であり、exit 2 化だけでは防げないため。
シンボリックリンク経由はリンク自体の置換でリンク先
（ディレクトリ・FIFO・通常ファイル）を壊さないことを
実測し、既存挙動として維持した。

## テスト

- 新規 `modify/test_compiler116_residual_a.py`
  53/53 PASS（分母は本スイート53件のみ）。
  standalone: `-o` ディレクトリ text/JSON、親が通常
  ファイル、300字名、`/proc/out.ttf` text/JSON、
  `--verbose` でも exit 2、FIFO・ソケット intact、
  `--check -o` ディレクトリ exit 0、親自動作成、
  シンボリックリンク→ディレクトリ／ぶら下がり／
  通常ファイル／FIFO（リンク先不変）、正常バイト
  sha256 固定（hello `9d2643200f39…`、是正前実測と
  一致）、既存通常ファイル上書き、既定出力名が
  ディレクトリ、設定 output がディレクトリ、stdin
  ソース、相対パス、`-o .`、診断ソース＋ディレクトリ
  出力の優先順、診断 exit 1 TH104 維持。
  modify: `-o` ディレクトリ text/JSON、親が通常
  ファイル、300字名、`/proc/out.ttf`、FIFO intact、
  `--check` / `--list-references` で `-o` ディレクトリ
  exit 0、親自動作成、ぶら下がりリンク、正常バイト
  sha256 固定（DejaVuSans hint-H `a44655de8212…`、
  compiler83〜115 の固定値と一致）、既存通常ファイル
  上書き、非フォント入力の TH 診断 exit 1 維持。
  単体: `_output_rejection` の受理／拒否／委譲、
  `_atomic_write` のディレクトリ EISDIR・FIFO EINVAL
  （対象 intact）、自動作成＋上書き、ハンドラ写像
  順序（ENOSPC・PermissionError → exit 2、RuntimeError
  → exit 3、TH 例外・TH 付き OSError → exit 1、
  `--verbose` の扱い）、一時ファイル残骸なしを含む。
  `/dev` 配下は出力先に使っていない。
- 関連回帰（分母は各スイート単独、合算しない）:
  `test_cli.py` 60/60 PASS、`test_outline_cli.py`
  38/38 PASS。旧期待の追随は不要だった（exit 3 を
  期待する既存テストなし）。
- 未検証: 容量不足（ENOSPC）・権限不足（EACCES）は
  実 FS では再現していない（root 実行のため読み取り
  専用ディレクトリが効かず、`/dev/full` は使用禁止
  かつ不在）。ハンドラ単体で写像のみ固定した。
  キャラクタ／ブロックデバイスへの `-o` は直接
  検証していない（`/dev` 使用禁止、一時ディレクトリ
  内の mknod は Operation not permitted）。FIFO・
  ソケットと同じ「通常ファイルでない」分岐である。

## 仕様・文書（統合担当への明記）

- 仕様変更履歴116に、CLI の出力先が既存ディレクトリ／
  特殊ファイル（シンボリックリンクでない）の場合は
  コンパイル前に使用法・IO エラー exit 2 になること
  （従来はディレクトリで internal error exit 3、
  FIFO 等の特殊ファイルは黙って置換され exit 0）、
  書き込み時の OSError（親が通常ファイル・名前長・
  権限・容量・競合等）は TH コード判定の後に IO
  エラー exit 2 へ写像されること（従来 exit 3）、
  親ディレクトリ自動作成・シンボリックリンク自体の
  置換・`--check` / `--list-references` での `-o`
  無視・診断 exit 1・内部エラー exit 3 の既存挙動は
  維持すること、事前確認から置換までの競合で特殊
  ファイルが差し込まれた場合の Modify 経路が残FAIL
  であること、正常入力バイト不変、旧期待追随なしを
  明記すること。
- CLI リファレンス（`docs/cli-reference.md`）の終了
  コード節に、出力先ディレクトリ／特殊ファイルと
  書き込み IO エラーが exit 2 である旨を追記するか
  統合担当で判断すること（本系統は文書に触れて
  いない）。

## 変更ファイル

- `truesharp.py`（`_output_rejection` 新設、出力先
  事前確認、`_atomic_write` 置換直前再確認、汎用
  ハンドラの OSError 写像、`errno` / `stat` import）
- `modify/test_compiler116_residual_a.py`（新規）
- `reports/compiler116-residual-a.md`（本報告）

## 残FAIL

- 事前確認から置換までの競合（TOCTOU）: 出力先が
  事前確認後にディレクトリへ差し替えられた場合は
  書き込み時 OSError として exit 2 になるが、特殊
  ファイルへ差し替えられた場合、Modify 経路では
  `modify_proto` 内の原子的置換でその特殊ファイルを
  置き換えてしまう可能性がある（CLI 本体のみの編集
  範囲では置換直前フックを置けない）。standalone は
  置換直前再確認で窓を狭めたが、再確認から
  `os.replace` までの微小な窓は残る。
- 容量不足・権限不足の実 FS 再現は未検証（上記）。
  キャラクタ／ブロックデバイスへの直接 `-o` も
  未検証（FIFO・ソケットで同分岐を確認）。
- この VM の `/dev/null` 通常ファイル化と `/dev/full`
  不在は前任実測の副作用であり、本系統では復旧して
  いない（範囲外。統合担当・ユーザー判断）。
- 既知残FAIL（UNINTEGRATED 3件、K04/K05/K06/K08 の
  未解消分、serif系TH067緩和の裁定待ち等）は本系統
  では触れていない。
- GA・凍結・完了宣言なし。rc64凍結版は不変。

## 仕様変更履歴116 追記文案

CLI の出力先が既存ディレクトリ／特殊ファイル
（FIFO・ソケット・デバイス等、シンボリックリンクで
ない）の場合は、コンパイル前に使用法・IO エラー
exit 2 になる。従来はディレクトリで internal error
exit 3、特殊ファイルは原子的置換で黙って通常ファイル
に置き換わり exit 0 だった。書き込み時に出る OSError
（親が通常ファイル、ファイル名長超過、権限、容量、
競合等）は、汎用例外ハンドラで TH コード判定の後に
IO エラー exit 2 へ写像される（従来は internal error
exit 3）。TH コードを持つエラーは診断 exit 1 のまま、
OSError 以外の例外は内部エラー exit 3 のままである。
親ディレクトリ不在の自動作成、シンボリックリンク
（リンク先がディレクトリ・FIFO・不在を含む）自体の
置換、`--check` / `--list-references` での `-o` 無視
は既存挙動を維持する。事前確認から置換までの競合で
特殊ファイルが差し込まれた場合の Modify 経路は
残FAILである。正常入力バイトは不変、旧期待追随なし。
