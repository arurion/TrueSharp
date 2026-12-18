# ftruncnt32（32bit FreeType計装ビルド）構築可否と実測

- 担当範囲: `kit/tools/ftruncnt/` と `reports/d-i-tightening.md` の
  「`ftruncnt32`（32-bit）は依然欠落」部分のみ。仕様・fullpath・
  modify は触っていない。原本3ファイルのSHA-256不変を照合済み
  （`reports/original-hashes.txt` 全OK）。
- GA・凍結・完了の宣言ではない。受け入れ見出しへの算入はしない。
- 結論: **構築できた。ただしこのVMではネイティブ実行できず、
  実行は qemu-i386 ユーザエミュレーション経由**（下記FAIL参照）。

## 環境確認（multilib / -m32）

- Ubuntu 24.04.5 LTS、x86_64、gcc 13.3.0。multilib は**無い**:
  `gcc-multilib` / `libc6-dev-i386` / `libc6-i386` 未導入、
  `/usr/lib32` は空、`/lib/ld-linux.so.2` 無し、
  `/usr/include/gnu/stubs-32.h` 無し。
- 素の `cc -m32` はコンパイル段階で失敗:
  `bits/libc-header-start.h: No such file or directory`
  （-m32 では multiarch ヘッダ経路 `/usr/include/x86_64-linux-gnu`
  が検索対象から外れる）。libcヘッダを使わない翻訳単位だけなら
  `-m32 -c` は通り、ELF32 オブジェクトは生成できる。
- 動的リンクはさらに `libgcc_s.so.1`（32bit版、lib32gcc-s1相当）
  が無く失敗する。よって**静的リンク**を採用した。

## 構築方法（公開配布元のみ、システム導入なし）

依存は Ubuntu 公式アーカイブ（noble-updates）の公開パッケージのみ。
`apt-get download` で取得し、導入せずローカル sysroot へ展開した:

| パッケージ | 版 | 用途 |
|---|---|---|
| libc6-dev-i386 | 2.39-0ubuntu8.13 | crtファイル、libc.a/libm.a、`gnu/stubs-32.h` |
| libc6-i386 | 2.39-0ubuntu8.13 | 32bit libc 本体 |
| lib32gcc-13-dev | 13.3.0-6ubuntu2~24.04.2 | 32bit libgcc、crtbegin等 |
| qemu-user-static | 1:8.2.2+ds-0ubuntu1.20 | 実行用 `qemu-i386-static` のみ抽出 |

- 新規スクリプト `kit/tools/ftruncnt/build_ftruncnt32.py`:
  既存 `build_ftruncnt.py` の `patch()`（TT_RunIns へ maxtop 計装）を
  そのまま import し、FreeType 2.12.1 の全43モジュール＋`ftrun.c` を
  `-m32` でコンパイルして静的リンクする。64bit版と違い既存 `objs/`
  （64bit）は再利用せず全モジュール再コンパイルする。対象構成は
  system zlib/bzip2/png/harfbuzz/brotli 無し（内蔵gzip）なので
  追加の32bitライブラリは不要だった。
  - `SYSROOT32=<展開先>` 指定時は上記 sysroot を使う（multiarch
    glibcヘッダは語長条件付きで64/32共用のためシステム側を再利用し、
    stubs-32・crt・32bitアーカイブだけ sysroot から取る）。
  - `SYSROOT32` 無しではシステム multilib 前提の素の `-m32 -static`。
- 成果物:
  - `kit/patched/ftruncnt32.elf` — ELF32、Intel 80386、静的リンク、
    1.5MB、SHA-256 `0b728b8a…c5fce9`。再構築で同一ハッシュを再現。
  - `kit/patched/ftruncnt32` — ラッパー（sh）。ネイティブ実行可なら
    直接、不可なら qemu-i386 へフォールバックする
    （`QEMU_I386` 環境変数で上書き可）。tsdrive が期待する名前・
    引数・INSCNT環境変数の受け渡しはそのまま。
  - `kit/tools/ftruncnt/qemu-i386-static` — 上記 qemu-user-static
    から抽出した単体バイナリ（3.6MB、SHA-256 `8f30e402…c624`）。
    システムに qemu-i386 がある／ネイティブ実行できる環境では不要で、
    削除してよい。

## 実行可否（FAILとして残す部分）

- **ネイティブ実行はこのVMでは不可能**: 静的32bit hello も
  `ftruncnt32.elf` も `Bad system call`（SIGSYS、終了コード159）で
  即死する。`/proc/self/status` は `Seccomp: 2`（フィルタ5個）で、
  i386 システムコールが seccomp に殺されているとみられる。
  `setarch i386` でも同じ。カーネル自体の IA32 対応可否までは
  切り分けていない（seccomp の内側からは判別できない）。
- 代替として qemu-i386-static 経由では正常実行できる
  （`ptr=4 long=4` を確認）。**32bit実測値は実ハードウェアではなく
  qemu-user エミュレーションの結果である**点は主張範囲として明記する。
  インタプリタのスタック要素自体は32bit値であり maxtop（要素数）は
  ホスト語長に依存しないが、FT_Long が32bitになることによる
  演算オーバーフロー挙動の差は、まさに32bitビルドで見るべきもので、
  下記代表範囲でしか確認していない。

## 実測検証（push-N maxtop、64bit版と対照）

`d_i_tightening.py` と同じ生成法（`vtlib.build_font`、push N＋CLEAR、
maxstack=512、ppem16、interp35、flags 8088、INSCNT=1）:

| ケース | 32bit maxtop (range=3) | 64bit maxtop | stdout一致 | 判定 |
|---|---|---|---|---|
| push-1 | 1 | 1 | 一致 | PASS |
| push-5 | 5 | 5 | 一致 | PASS |
| push-50 | 50 | 50 | 一致 | PASS |
| push-256 | 256 | 256 | 一致 | PASS |
| push-300 | 300 | 300 | 一致 | PASS |
| counter（コンパイル済） | 3 | 3 | 一致 | PASS（静的上限3以下） |
| primes30（コンパイル済） | 6 | 6 | 一致 | PASS（静的上限7以下） |

- 静的上限との関係: 32bit実測も64bit実測と完全一致し、静的上限
  （`pk_main`）を超えない。32bit化でピーク会計の結論は変わらない
  （代表2プログラム範囲）。
- tsdrive 統合確認: `python3 tsdrive.py 0 2 20` →
  実行120件（40プログラム×3ランナー: ftrun / ftrun2121 /
  **ftruncnt32 が SKIP されず参加**）、値不一致0、VMエラー0、
  実測ピークが静的上限を超えたプログラム0（slack min0 / max67 /
  avg31.9）、終了コード0。生成した一時フォントは削除済み。

## 残るFAIL・未検証（正直表示）

- ネイティブ i386 実行は未確認（このVMでは seccomp により不可）。
  実機・IA32許可環境での再確認が残る。
- 計装ビルドはローカルの FreeType 2.12.1 ソースツリー依存のまま
  （64bit版と同じ制限）。自己完結ではない。
- sysroot と qemu は作業用に取得した公開パッケージ由来で、再構築には
  同パッケージの再取得が要る（版と取得元は上表）。同梱 qemu は
  バイナリ同梱であり、ソースからの再現ではない。
- maxtop は命令ごとのスタックトップ最大値で、呼出深度を別途報告
  しない（64bit版と同じ）。
- 本件は D03/E01/E03 の繰り上げ判定そのものではない。台帳・仕様への
  反映は親側の判断に委ねる。
