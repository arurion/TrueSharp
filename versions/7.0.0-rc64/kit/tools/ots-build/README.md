# ots-sanitize 9.2.0

公開配布物 https://github.com/khaledhosny/ots/releases/download/v9.2.0/ots-9.2.0.tar.xz
から構築した `build/ots-sanitize`（M07 の OTS 受理検証用）。
構築には pip の meson / ninja を使い、依存（woff2、lz4、gtest）は
meson wrap で取得した。配布 tarball と構築中間物は削除済みで、
ソース（tests/ と subprojects/ を除く）とバイナリのみ残してある。
再構築する場合は上記 tarball を展開し `meson setup build && ninja -C build ots-sanitize`。
