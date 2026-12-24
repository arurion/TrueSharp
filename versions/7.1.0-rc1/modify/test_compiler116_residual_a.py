#!/usr/bin/env python3
"""compiler116 系統A: CLI 出力先 IO エラーの終了コード。

Gemini 独立検証 [C2]（reports/gemini-verification-2026-12-24.md）
と前任実測の是正。対象は truesharp.py（CLI 本体）のみ。

実測（是正前）: standalone/modify とも `-o <既存ディレクトリ>`
で internal error: IsADirectoryError、exit 3（--format json
でも exit 3）。隣接形も同じ根（書き込み時 OSError が汎用
except Exception に落ちて exit 3 化）: 親が通常ファイル
（-o afile/out.ttf）FileExistsError、ファイル名300字
OSError（ENAMETOOLONG）、-o /proc/out.ttf FileNotFoundError、
いずれも exit 3。さらに出力先が FIFO の場合は原子的置換で
黙って通常ファイルに置き換わり exit 0 だった（特殊ファイル
置換。前任実測では /dev 配下のデバイスでも置換が起きた。
本テストは /dev 配下を出力先に使わない）。

是正: (1) 出力先が既存ディレクトリ／特殊ファイル
（シンボリックリンクでない）ならコンパイル前に使用法・IO
エラー exit 2。(2) 競合・権限・容量・名前長等で書き込み時
に出る OSError は、汎用例外ハンドラで TH コード判定の後に
IO エラー exit 2 へ写像する（契約: 0成功/1診断/2使用法・
IO/3内部エラー）。standalone の原子的書き込みは置換直前に
も再確認する。

既存の意図的挙動は維持する: 親ディレクトリ不在は自動作成
して exit 0、シンボリックリンク→ディレクトリ／通常
ファイル／FIFO・ぶら下がりリンクは os.replace がリンク自体
を置換して exit 0（リンク先不変）、--check / --list-references
では -o <ディレクトリ> でも exit 0、一時ファイル残骸なし。
正常入力の生成バイトは不変（standalone hello
9d2643200f39…、DejaVuSans Modify hint-H a44655de8212… は
是正前実測および compiler83〜115 の固定値と一致）。

残FAIL: 事前確認から置換までの競合で特殊ファイルが差し
込まれた場合、Modify 経路（modify_proto 内で書き込むため
CLI 側に置換直前フックがない）では置換を防げない。
standalone も再確認から置換までの微小な競合窓は残る。
容量不足（ENOSPC）・権限不足は実 FS では再現せず
（root 実行・/dev 使用禁止）、ハンドラ単体で固定する。
失敗は FAIL 明示・非0終了。GA・凍結・完了宣言ではない。
"""
from __future__ import annotations

import contextlib
import errno
import hashlib
import io
import json
import os
import socket
import stat
import subprocess
import sys
import tempfile
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
HELLO = str(ROOT / "examples/hello.tsharp")
HINT_H = str(ROOT / "examples/hint-H.tsharp")
DEJAVU = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
HELLO_SHA256 = ("9d2643200f39f2b7356ff70b84173395e4befa2e69"
                "bff87dfb8edf9a2f4a2004")
MODIFY_SHA256 = ("a44655de8212ebc828373a292d1b7892f679649248"
                 "b79b774a2f53856833b55c")
RESULTS: list[tuple[str, bool, str]] = []


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def run(args, stdin=None, cwd=None):
    r = subprocess.run(CLI + args, input=stdin, capture_output=True,
                       text=True, cwd=cwd)
    return r.returncode, r.stdout, r.stderr


def sha256(path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def json_doc(out: str) -> dict:
    try:
        return json.loads(out)
    except Exception:
        return {}


def main() -> int:
    check("DejaVuSans present (missing = FAIL, no skip)",
          DEJAVU.is_file(), str(DEJAVU))
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        outdir = tmp / "outdir"
        outdir.mkdir()
        afile = tmp / "afile"
        afile.write_text("keep me")
        long_out = tmp / ("a" * 300 + ".ttf")
        has_proc = Path("/proc").is_dir()

        # --- standalone: 出力先ディレクトリ（事前確認） ---
        rc, out, err = run([HELLO, "--no-config", "-o", str(outdir)])
        check("standalone -o dir exit2 (not internal 3)",
              rc == 2 and "output path is a directory" in err
              and "internal error" not in err
              and list(outdir.iterdir()) == [],
              f"rc={rc} {err.strip()[:120]}")
        rc, out, err = run([HELLO, "--no-config", "--format", "json",
                            "-o", str(outdir)])
        doc = json_doc(out)
        check("standalone -o dir json exit2",
              rc == 2 and doc.get("ok") is False
              and "directory" in str(doc.get("error"))
              and doc.get("diagnostics") == []
              and doc.get("output") == str(outdir),
              f"rc={rc} {out.strip()[:160]}")

        # --- standalone: 書き込み時 OSError の写像 ---
        rc, out, err = run([HELLO, "--no-config",
                            "-o", str(afile / "out.ttf")])
        check("standalone parent-is-file exit2 I/O error",
              rc == 2 and "I/O error" in err
              and "internal error" not in err
              and afile.read_text() == "keep me",
              f"rc={rc} {err.strip()[:120]}")
        rc, out, err = run([HELLO, "--no-config", "-o", str(long_out)])
        check("standalone 300-char name exit2 I/O error",
              rc == 2 and "I/O error" in err
              and "internal error" not in err,
              f"rc={rc} {err.strip()[:120]}")
        if has_proc:
            rc, out, err = run([HELLO, "--no-config",
                                "-o", "/proc/out.ttf"])
            check("standalone -o /proc/out.ttf exit2 I/O error",
                  rc == 2 and "I/O error" in err
                  and "internal error" not in err,
                  f"rc={rc} {err.strip()[:120]}")
            rc, out, err = run([HELLO, "--no-config",
                                "--format", "json",
                                "-o", "/proc/out.ttf"])
            doc = json_doc(out)
            check("standalone write OSError json exit2",
                  rc == 2 and doc.get("ok") is False
                  and str(doc.get("error", "")).startswith("I/O error"),
                  f"rc={rc} {out.strip()[:160]}")
        else:
            check("standalone -o /proc/out.ttf exit2 I/O error",
                  False, "/proc absent in this environment")
            check("standalone write OSError json exit2",
                  False, "/proc absent in this environment")
        rc, out, err = run([HELLO, "--no-config", "--verbose",
                            "-o", str(afile / "out.ttf")])
        check("standalone --verbose I/O error still exit2, no traceback",
              rc == 2 and "Traceback" not in err,
              f"rc={rc} {err.strip()[:120]}")

        # --- standalone: 特殊ファイルは置換しない ---
        fifo = tmp / "fifo"
        os.mkfifo(fifo)
        rc, out, err = run([HELLO, "--no-config", "-o", str(fifo)])
        check("standalone -o FIFO exit2, FIFO intact",
              rc == 2 and "not a regular file" in err
              and stat.S_ISFIFO(os.lstat(fifo).st_mode),
              f"rc={rc} {err.strip()[:120]}")
        sock_path = tmp / "sock"
        sock = socket.socket(socket.AF_UNIX)
        try:
            sock.bind(str(sock_path))
            rc, out, err = run([HELLO, "--no-config",
                                "-o", str(sock_path)])
            check("standalone -o socket exit2, socket intact",
                  rc == 2 and "not a regular file" in err
                  and stat.S_ISSOCK(os.lstat(sock_path).st_mode),
                  f"rc={rc} {err.strip()[:120]}")
        finally:
            sock.close()

        # --- standalone: 既存挙動の維持 ---
        rc, out, err = run([HELLO, "--no-config", "--check",
                            "-o", str(outdir)])
        check("standalone --check -o dir exit0 (unchanged)",
              rc == 0 and "check only" in out, f"rc={rc} {out.strip()}")
        auto = tmp / "new" / "sub" / "out.ttf"
        rc, out, err = run([HELLO, "--no-config", "-o", str(auto)])
        check("standalone parent auto-create exit0 (unchanged)",
              rc == 0 and auto.is_file()
              and sha256(auto) == HELLO_SHA256,
              f"rc={rc} {(out + err).strip()[:120]}")
        realdir = tmp / "realdir"
        realdir.mkdir()
        linkdir = tmp / "linkdir"
        os.symlink(realdir, linkdir)
        rc, out, err = run([HELLO, "--no-config", "-o", str(linkdir)])
        check("standalone symlink->dir exit0, link replaced, "
              "target dir untouched (unchanged)",
              rc == 0 and not linkdir.is_symlink()
              and linkdir.is_file()
              and list(realdir.iterdir()) == [],
              f"rc={rc} {(out + err).strip()[:120]}")
        dangle = tmp / "dangle"
        os.symlink(tmp / "nonexistent", dangle)
        rc, out, err = run([HELLO, "--no-config", "-o", str(dangle)])
        check("standalone dangling symlink exit0 (unchanged)",
              rc == 0 and not dangle.is_symlink() and dangle.is_file(),
              f"rc={rc} {(out + err).strip()[:120]}")
        target = tmp / "target.ttf"
        target.write_bytes(b"original target bytes")
        linkfile = tmp / "linkfile.ttf"
        os.symlink(target, linkfile)
        rc, out, err = run([HELLO, "--no-config", "-o", str(linkfile)])
        check("standalone symlink->regular exit0, target unchanged",
              rc == 0 and not linkfile.is_symlink()
              and target.read_bytes() == b"original target bytes"
              and sha256(linkfile) == HELLO_SHA256,
              f"rc={rc} {(out + err).strip()[:120]}")
        linkfifo = tmp / "linkfifo"
        os.symlink(fifo, linkfifo)
        rc, out, err = run([HELLO, "--no-config", "-o", str(linkfifo)])
        check("standalone symlink->FIFO exit0, FIFO intact",
              rc == 0 and not linkfifo.is_symlink()
              and linkfifo.is_file()
              and stat.S_ISFIFO(os.lstat(fifo).st_mode),
              f"rc={rc} {(out + err).strip()[:120]}")
        fresh = tmp / "hello.ttf"
        rc, out, err = run([HELLO, "--no-config", "-o", str(fresh)])
        check("standalone normal bytes unchanged (sha256 pin)",
              rc == 0 and sha256(fresh) == HELLO_SHA256,
              f"rc={rc} {sha256(fresh) if fresh.is_file() else '-'}")
        fresh.write_bytes(b"garbage" * 1000)
        rc, out, err = run([HELLO, "--no-config", "-o", str(fresh)])
        check("standalone overwrite existing regular file exit0",
              rc == 0 and sha256(fresh) == HELLO_SHA256,
              f"rc={rc} {(out + err).strip()[:120]}")

        # --- standalone: 隣接する出力先指定形 ---
        prog = tmp / "prog.trs"
        prog.write_text(Path(HELLO).read_text())
        (tmp / "prog.ttf").mkdir()
        rc, out, err = run([str(prog), "--no-config"], cwd=tmp)
        check("standalone default output is dir exit2",
              rc == 2 and "output path is a directory" in err,
              f"rc={rc} {err.strip()[:120]}")
        proj = tmp / "proj"
        (proj / "cfgdir").mkdir(parents=True)
        (proj / "hello.tsharp").write_text(Path(HELLO).read_text())
        (proj / "truesharp.toml").write_text('output = "cfgdir"\n')
        rc, out, err = run(["hello.tsharp"], cwd=proj)
        check("standalone config output is dir exit2",
              rc == 2 and "output path is a directory" in err,
              f"rc={rc} {err.strip()[:120]}")
        rc, out, err = run(["-", "--no-config", "-o", str(outdir)],
                           stdin=Path(HELLO).read_text())
        check("standalone stdin source -o dir exit2",
              rc == 2 and "output path is a directory" in err,
              f"rc={rc} {err.strip()[:120]}")
        rc, out, err = run([HELLO, "--no-config", "-o", "outdir"],
                           cwd=tmp)
        check("standalone relative -o dir exit2",
              rc == 2 and "output path is a directory" in err,
              f"rc={rc} {err.strip()[:120]}")
        rc, out, err = run([HELLO, "--no-config", "-o", "."],
                           cwd=tmp)
        check("standalone -o . exit2",
              rc == 2 and "output path is a directory" in err,
              f"rc={rc} {err.strip()[:120]}")

        # 事前確認はコンパイルより前: 診断のあるソースでも
        # 出力先ディレクトリが先に exit 2 になる（是正方針(1)）。
        bad = tmp / "bad.tsharp"
        bad.write_text('glyph("A") { var x: int = 1.px; }\n')
        rc, out, err = run([str(bad), "--no-config", "-o", str(outdir)])
        check("standalone bad source + -o dir exit2 (pre-check first)",
              rc == 2 and "output path is a directory" in err,
              f"rc={rc} {err.strip()[:120]}")
        rc, out, err = run([str(bad), "--no-config",
                            "-o", str(tmp / "bad.ttf")])
        check("standalone diagnostic still exit1 TH104",
              rc == 1 and "TH104" in err
              and not (tmp / "bad.ttf").exists(),
              f"rc={rc} {err.strip().splitlines()[0] if err else ''}")

        # --- modify 経路 ---
        mod = [HINT_H, "--no-config", "--input-font", str(DEJAVU)]
        rc, out, err = run(mod + ["-o", str(outdir)])
        check("modify -o dir exit2 (not internal 3), dir intact",
              rc == 2 and "output path is a directory" in err
              and "internal error" not in err
              and list(outdir.iterdir()) == [],
              f"rc={rc} {err.strip()[:120]}")
        rc, out, err = run(mod + ["--format", "json",
                                  "-o", str(outdir)])
        doc = json_doc(out)
        check("modify -o dir json exit2",
              rc == 2 and doc.get("ok") is False
              and "directory" in str(doc.get("error"))
              and doc.get("diagnostics") == [],
              f"rc={rc} {out.strip()[:160]}")
        rc, out, err = run(mod + ["-o", str(afile / "out.ttf")])
        check("modify parent-is-file exit2 I/O error",
              rc == 2 and "I/O error" in err
              and "internal error" not in err
              and afile.read_text() == "keep me",
              f"rc={rc} {err.strip()[:120]}")
        rc, out, err = run(mod + ["-o", str(long_out)])
        check("modify 300-char name exit2 I/O error",
              rc == 2 and "I/O error" in err
              and "internal error" not in err,
              f"rc={rc} {err.strip()[:120]}")
        if has_proc:
            rc, out, err = run(mod + ["-o", "/proc/out.ttf"])
            check("modify -o /proc/out.ttf exit2 I/O error",
                  rc == 2 and "I/O error" in err
                  and "internal error" not in err,
                  f"rc={rc} {err.strip()[:120]}")
        else:
            check("modify -o /proc/out.ttf exit2 I/O error",
                  False, "/proc absent in this environment")
        fifo2 = tmp / "fifo2"
        os.mkfifo(fifo2)
        rc, out, err = run(mod + ["-o", str(fifo2)])
        check("modify -o FIFO exit2, FIFO intact",
              rc == 2 and "not a regular file" in err
              and stat.S_ISFIFO(os.lstat(fifo2).st_mode),
              f"rc={rc} {err.strip()[:120]}")
        rc, out, err = run(mod + ["--check", "-o", str(outdir)])
        check("modify --check -o dir exit0 (unchanged)",
              rc == 0 and "check only" in out, f"rc={rc} {out.strip()}")
        rc, out, err = run(mod + ["--list-references",
                                  "-o", str(outdir)])
        check("modify --list-references -o dir exit0 (unchanged)",
              rc == 0 and "orphan references: 0" in out,
              f"rc={rc} {(out + err).strip()[:120]}")
        auto2 = tmp / "new2" / "sub" / "out.ttf"
        rc, out, err = run(mod + ["-o", str(auto2)])
        check("modify parent auto-create exit0 (unchanged)",
              rc == 0 and auto2.is_file()
              and sha256(auto2) == MODIFY_SHA256,
              f"rc={rc} {(out + err).strip()[:120]}")
        dangle2 = tmp / "dangle2"
        os.symlink(tmp / "nonexistent2", dangle2)
        rc, out, err = run(mod + ["-o", str(dangle2)])
        check("modify dangling symlink exit0 (unchanged)",
              rc == 0 and not dangle2.is_symlink()
              and dangle2.is_file(),
              f"rc={rc} {(out + err).strip()[:120]}")
        mod_out = tmp / "mod.ttf"
        rc, out, err = run(mod + ["-o", str(mod_out)])
        check("modify normal bytes unchanged (sha256 pin)",
              rc == 0 and sha256(mod_out) == MODIFY_SHA256,
              f"rc={rc} {sha256(mod_out) if mod_out.is_file() else '-'}")
        mod_out.write_bytes(b"garbage" * 1000)
        rc, out, err = run(mod + ["-o", str(mod_out)])
        check("modify overwrite existing regular file exit0",
              rc == 0 and sha256(mod_out) == MODIFY_SHA256,
              f"rc={rc} {(out + err).strip()[:120]}")
        notfont = tmp / "not.ttf"
        notfont.write_bytes(b"not a font at all")
        rc, out, err = run([HINT_H, "--no-config",
                            "--input-font", str(notfont),
                            "-o", str(tmp / "x.ttf")])
        check("modify non-font input still exit1 TH diagnostic",
              rc == 1 and "TH" in err,
              f"rc={rc} {err.strip()[:120]}")

        # --- 単体: _output_rejection / _atomic_write ---
        sys.path.insert(0, str(ROOT))
        import truesharp as cli  # noqa: E402

        check("_output_rejection None for missing/regular",
              cli._output_rejection(tmp / "missing.ttf") is None
              and cli._output_rejection(fresh) is None)
        linkdir2 = tmp / "linkdir2"
        os.symlink(realdir, linkdir2)
        check("_output_rejection None for symlink->dir",
              cli._output_rejection(linkdir2) is None)
        check("_output_rejection dir/FIFO messages",
              "directory" in str(cli._output_rejection(outdir))
              and "not a regular file"
              in str(cli._output_rejection(fifo)))
        check("_output_rejection defers lstat failures to write",
              cli._output_rejection(afile / "out.ttf") is None
              and cli._output_rejection(long_out) is None)
        try:
            cli._atomic_write(outdir, b"font bytes")
            atomic_dir = "no exception"
        except OSError as e:
            atomic_dir = e.errno
        check("_atomic_write dir raises EISDIR, dir intact",
              atomic_dir == errno.EISDIR
              and list(outdir.iterdir()) == [],
              f"errno={atomic_dir}")
        try:
            cli._atomic_write(fifo, b"font bytes")
            atomic_fifo = "no exception"
        except OSError as e:
            atomic_fifo = e.errno
        check("_atomic_write FIFO raises, FIFO intact",
              atomic_fifo == errno.EINVAL
              and stat.S_ISFIFO(os.lstat(fifo).st_mode),
              f"errno={atomic_fifo}")
        atomic_out = tmp / "atomic" / "sub" / "out.ttf"
        cli._atomic_write(atomic_out, b"first")
        cli._atomic_write(atomic_out, b"second")
        check("_atomic_write auto-create + overwrite bytes",
              atomic_out.read_bytes() == b"second")

        # --- 単体: 汎用ハンドラの写像順序 ---
        # 実 FS で再現できない容量・権限不足と、TH 判定が
        # OSError 写像より先であることを固定する。
        saved_fullpath = sys.modules.get("fullpath")

        def call_main(exc, extra=()):
            fake = types.ModuleType("fullpath")

            def compile_entry(*a, **k):
                raise exc
            fake.compile_entry = compile_entry
            sys.modules["fullpath"] = fake
            stdout, stderr = io.StringIO(), io.StringIO()
            try:
                with contextlib.redirect_stdout(stdout), \
                        contextlib.redirect_stderr(stderr):
                    rc = cli.main([HELLO, "--no-config",
                                   "-o", str(tmp / "unit.ttf"),
                                   *extra])
            finally:
                if saved_fullpath is None:
                    sys.modules.pop("fullpath", None)
                else:
                    sys.modules["fullpath"] = saved_fullpath
            return rc, stdout.getvalue(), stderr.getvalue()

        rc, out, err = call_main(
            OSError(errno.ENOSPC, "No space left on device"),
            extra=("--format", "json"))
        doc = json_doc(out)
        check("handler ENOSPC OSError -> exit2 json I/O error",
              rc == 2 and doc.get("ok") is False
              and "I/O error" in str(doc.get("error"))
              and "internal error" not in str(doc.get("error")),
              f"rc={rc} {out.strip()[:160]}")
        rc, out, err = call_main(
            PermissionError(errno.EACCES, "Permission denied"))
        check("handler PermissionError -> exit2, no internal error",
              rc == 2 and "I/O error" in err
              and "internal error" not in err,
              f"rc={rc} {err.strip()[:120]}")
        rc, out, err = call_main(RuntimeError("boom"))
        check("handler RuntimeError still exit3 internal error",
              rc == 3 and "internal error: RuntimeError" in err,
              f"rc={rc} {err.strip()[:120]}")

        class THError(Exception):
            code = "TH070"
            message = "synthetic TH diagnostic"

        rc, out, err = call_main(THError("x"),
                                 extra=("--format", "json"))
        doc = json_doc(out)
        check("handler TH-coded error still exit1",
              rc == 1 and doc.get("diagnostics", [{}])[0].get("code")
              == "TH070",
              f"rc={rc} {out.strip()[:160]}")

        class THOSError(OSError):
            code = "TH070"
            message = "synthetic TH diagnostic on OSError"

        rc, out, err = call_main(THOSError("x"),
                                 extra=("--format", "json"))
        doc = json_doc(out)
        check("handler TH-coded OSError -> exit1 (TH before I/O map)",
              rc == 1 and doc.get("diagnostics", [{}])[0].get("code")
              == "TH070",
              f"rc={rc} {out.strip()[:160]}")
        rc, out, err = call_main(
            OSError(errno.ENOSPC, "No space left on device"),
            extra=("--verbose",))
        check("handler --verbose OSError -> exit2 (no re-raise)",
              rc == 2 and "I/O error" in err, f"rc={rc}")
        try:
            call_main(RuntimeError("boom"), extra=("--verbose",))
            verbose_raised = False
        except RuntimeError:
            verbose_raised = True
        check("handler --verbose RuntimeError re-raises (unchanged)",
              verbose_raised)

        leftovers = sorted(str(p) for p in tmp.rglob("*.tmp*"))
        check("no temp-file leftovers", leftovers == [],
              str(leftovers))

    passed = sum(1 for _, ok, _ in RESULTS if ok)
    print(f"test_compiler116_residual_a: {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
