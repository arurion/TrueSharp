#!/usr/bin/env python3
"""compiler178 B系統: F3境界確定と診断化け是正。

対象は compiler177-c 台帳の公開経路4件 (P6〜P9):
- P6 括弧なし幾何メンバー呼出形の定数文脈化け:
  tape長等の e.Foo() / vp.Outer() が TH044 (値文脈 TH014)、
  cast<int>(e.AlignToGrid()) / e.AlignToGrid().Foo が
  TH044/TH001 (値文脈 TH104) だった。是正後は値文脈と同じ
  TH014 / TH104。幾何メソッド呼出は void 型付けし、裸の
  正当な呼出は定数文脈で従来どおり TH044 (動的式)。
- P7 未知名前の括弧形 (zz)() / (zz).Foo の when変位等
  TH001 化け (値文脈 TH010)。是正後は TH010。
- P8 メンバー参照形の振分け: Baseline.AlignToGrid().Foo;
  は式文 TH027、VerticalPair.Leftmost.Foo; は TH014 という
  文脈差を規範として固定 (値文脈は TH104 / TH014)。
- P9 宣言が確定しない設定中の format はエラーを形作らない
  境界を規範として固定 (重複キーはテキスト exit 2、宣言が
  確定する設定は JSON)。

あわせて境界確定 (asm単位型・型証明不能WS[]はunsafe境界で
生成時ガード維持、未使用raw_pt束縛は変位時にTH007、
strict_types既定化なし、直接Program APIは内部APIで信頼
境界外) の現行挙動と文書一致、必須3用途の代表例実行を
固定する。受け入れ31件の分母には混ぜない。
版番号は 7.1.0-beta2 のまま。GA・凍結・完了宣言ではない。
失敗は FAIL 明示・非0終了。
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "kit" / "patched"))
import fullpath  # noqa: E402

RESULTS: list[tuple[str, bool, str]] = []
ALIGN = ("VerticalPair.Leftmost.AlignToGrid(); "
         "HorizontalBar.Middle.AlignToGrid(); ")
TOK = "tokens { val W = 800.funits; const C = 5; } "
FN = ("fpgm { fn f() -> int { return 3; } fn fv() { } "
      "fn g(a: int) -> int { return a; } } ")
DECLS = ("val vp = VerticalPair.Leftmost; "
         "val e: EdgeRef = VerticalPair.Leftmost.Outer; "
         "val t: TokenRef = Tokens.W; tape<int,3> arr; "
         "var xi: int = 1; ")


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def glyph(body, prefix=TOK + FN):
    return prefix + f'glyph("A") {{ {ALIGN}{DECLS}{body} }}'


def stab(expr):
    return (TOK + FN + "unsafe(AllowCorruptor, RawPoints) "
            f'glyph("A") {{ {ALIGN}{DECLS}'
            "stab { interval = 1.frames; displacement "
            "{ default = 0.px; exceptions = "
            f"{{ VerticalPair.Leftmost.Outer => "
            f"cast<px>({expr}) }}; }} }} }}")


CONTEXTS = (
    ("tape長", lambda f: glyph(f"tape<int, {f}> u;")),
    ("when変位", lambda f: glyph(
        "when (ppem) { in 9..56 => "
        "VerticalPair.Leftmost.Outer.ShiftX"
        f"(cast<px>({f})); }}")),
    ("stab右辺", stab),
    ("Contour[]", lambda f: glyph(
        f"val q = Contour[{f}].Extremes.Top;")),
    ("raw_pt", lambda f: glyph(
        f"unsafe(RawPoints) {{ val q = raw_pt({f}); }}")),
    ("値文脈", lambda f: glyph(f"val x = {f};")),
)


def expect(name, src, codes):
    r = fullpath.compile_source(src)
    ok = r.codes == codes and bool(r.font_bytes) == (not codes)
    check(name, ok, f"({r.codes} want={codes})")
    return r


def cli(args, **kw):
    return subprocess.run(
        [sys.executable, str(ROOT / "truesharp.py"), *args],
        capture_output=True, text=True, cwd=ROOT, **kw)


def main() -> int:
    # --- P6: 定数文脈の幾何メンバー呼出化け是正 ---
    for form, code in (
            ("e.Foo()", "TH014"), ("vp.Outer()", "TH014"),
            ("vp.Foo()", "TH014"), ("vp.Width()", "TH014"),
            ("vp.Foo.AlignToGrid()", "TH014"),
            ("t.AlignToGrid()", "TH014"),
            ("vp.ShiftX(1.px)", "TH014"),
            ("e.ConstrainTo(Tokens.W)", "TH014"),
            ("cast<int>(e.AlignToGrid())", "TH104"),
            ("e.AlignToGrid().Foo", "TH104"),
            ("e.AlignToGrid()[0]", "TH104"),
            ("vp.Width.ConstrainTo(Tokens.W).Foo", "TH104"),
            ("e.AlignToGrid() + 1", "TH104"),
            ("g(e.AlignToGrid())", "TH104")):
        for cname, mk in CONTEXTS:
            expect(f"P6 {cname} {form} => {code}",
                   mk(form), [code])
    # 括弧付き形も同じ分類
    for form, code in (("(e).Foo()", "TH014"),
                       ("(vp).Outer()", "TH014"),
                       ("(t).AlignToGrid()", "TH014"),
                       ("(vp).Foo.AlignToGrid()", "TH014"),
                       ("(e).AlignToGrid().Foo", "TH104")):
        for cname, mk in CONTEXTS:
            expect(f"P6括弧 {cname} {form} => {code}",
                   mk(form), [code])
    # 正例: 裸の正当な幾何メソッド呼出は動的式のまま
    # (tape長/Contour/raw_pt は TH044、cast文脈は void
    # 値使用 TH104、文としては合法)
    for cname, mk, code in (
            ("tape長", CONTEXTS[0][1], "TH044"),
            ("Contour[]", CONTEXTS[3][1], "TH044"),
            ("raw_pt", CONTEXTS[4][1], "TH044"),
            ("when変位cast", CONTEXTS[1][1], "TH104")):
        expect(f"P6正例 {cname} e.AlignToGrid() => {code}",
               mk("e.AlignToGrid()"), [code])
        expect(f"P6正例 {cname} vp.Width.ConstrainTo => {code}",
               mk("vp.Width.ConstrainTo(Tokens.W)"), [code])
    expect("P6正例 文 e.AlignToGrid(); 受理",
           glyph("e.AlignToGrid();"), [])
    expect("P6正例 文 vp.Outer.ShiftX(1.px); 受理",
           glyph("vp.Outer.ShiftX(1.px);"), [])
    # 引数内部エラー優先は不変
    for cname, mk in CONTEXTS:
        expect(f"P6優先 {cname} e.Foo(zz) => TH010",
               mk("e.Foo(zz)"), ["TH010"])

    # --- P7: 未知名前の括弧形 ---
    for form in ("(zz)()", "(zz).Foo", "((zz))()",
                 "(zz).Foo()", "(zz.Foo)()", "(zz[0])()"):
        for cname, mk in CONTEXTS:
            expect(f"P7 {cname} {form} => TH010",
                   mk(form), ["TH010"])
    # 境界不変: 未知呼出 TH057、未知メンバー TH010、
    # 既知スカラー呼出 TH065、幾何別名呼出 TH065
    for form, code in (("zz()", "TH057"), ("zz.Foo", "TH010"),
                       ("zz.Foo()", "TH010"),
                       ("(xi)()", "TH065"), ("(e)()", "TH065"),
                       ("(vp)()", "TH065")):
        for cname, mk in CONTEXTS:
            expect(f"P7境界 {cname} {form} => {code}",
                   mk(form), [code])

    # --- P8: メンバー参照形の振分け (文脈差を規範化) ---
    expect("P8 文 Baseline.AlignToGrid().Foo; => TH027",
           glyph("Baseline.AlignToGrid().Foo;"), ["TH027"])
    expect("P8 文 e.AlignToGrid().Foo; => TH027",
           glyph("e.AlignToGrid().Foo;"), ["TH027"])
    expect("P8 文 VerticalPair.Leftmost.Foo; => TH014",
           glyph("VerticalPair.Leftmost.Foo;"), ["TH014"])
    expect("P8 文 Baseline.Foo; => TH014",
           glyph("Baseline.Foo;"), ["TH014"])
    expect("P8 値 Baseline.AlignToGrid().Foo => TH104",
           glyph("val x = Baseline.AlignToGrid().Foo;"),
           ["TH104"])
    expect("P8 値 VerticalPair.Leftmost.Foo => TH014",
           glyph("val x = VerticalPair.Leftmost.Foo;"),
           ["TH014"])
    expect("P8正例 文 Baseline.AlignToGrid(); 受理",
           glyph("Baseline.AlignToGrid();"), [])

    # --- 境界確定の現行挙動 ---
    expect("境界 asm未知スロットWS[] ガード付き受理",
           glyph("unsafe(AllowStackGlitch) { asm { "
                 "MPPEM[]; PUSHB[0] 100; WS[]; } }"), [])
    expect("境界 asm GPV由来WS[] unsafe境界で受理",
           glyph("unsafe(AllowStackGlitch) { asm { "
                 "MPPEM[]; GPV[]; POP[]; WS[]; } }"), [])
    expect("境界 asm既知禁止スロットWS[] => TH116",
           glyph("unsafe(AllowStackGlitch) { asm { "
                 "PUSHB[0] 0; PUSHB[0] 100; WS[]; } }"),
           ["TH116"])
    expect("境界 compute未使用raw_pt束縛 受理",
           glyph("compute { val p = raw_pt(0); }"), [])
    expect("境界 compute raw_pt変位 => TH007",
           glyph("compute { val p = raw_pt(0); "
                 "p.ShiftX(1.px); }"), ["TH007"])
    expect("境界 glyph直下raw_pt束縛 => TH007 (従来規則)",
           glyph("val p = raw_pt(0);"), ["TH007"])
    expect("境界 unsafe raw_pt変位 受理",
           TOK + FN + "unsafe(RawPoints) "
           f'glyph("A") {{ {ALIGN}{DECLS}'
           "val p = raw_pt(0); p.ShiftX(1.px); }", [])
    expect("境界 ソース単位不一致 => TH104",
           glyph("compute { var a: px = 1.px; "
                 "var b: funits = 2.funits; "
                 "var c: px = a + b; }"), ["TH104"])

    # 正常入力バイト不変 (compiler126 実測ハッシュ)
    for name, src, want in (
            ("align", f'glyph("A") {{ {ALIGN} }}',
             "9d2643200f39f2b7"),
            ("tokens", TOK + f'glyph("A") {{ {ALIGN} }}',
             "7387261af72cc611")):
        r = expect(f"バイト不変 {name}", src, [])
        got = hashlib.sha256(
            r.font_bytes or b"").hexdigest()[:16]
        check(f"バイト不変 {name} hash", got == want,
              f"({got} want={want})")

    # --- P9: 設定 format の形作り境界 (CLI) ---
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        (td / "dup.toml").write_text(
            'format = "json"\nformat = "json"\n',
            encoding="utf-8")
        (td / "unknown.toml").write_text(
            'format = "json"\nunknown_key = 1\n',
            encoding="utf-8")
        (td / "ok.toml").write_text(
            'format = "json"\n', encoding="utf-8")
        hello = str(ROOT / "examples" / "hello.tsharp")
        p = cli([hello, "--config", str(td / "dup.toml"),
                 "--check"])
        check("P9 重複キーformatはテキストexit2",
              p.returncode == 2 and p.stdout == ""
              and "truesharp: error:" in p.stderr,
              f"(exit={p.returncode})")
        p = cli([hello, "--config", str(td / "unknown.toml"),
                 "--check"])
        try:
            summary = json.loads(p.stdout)
        except ValueError:
            summary = {}
        check("P9 宣言確定formatはJSON exit2",
              p.returncode == 2 and summary.get("ok") is False
              and "error" in summary,
              f"(exit={p.returncode})")
        p = cli([hello, "--config", str(td / "ok.toml"),
                 "--check"])
        try:
            summary = json.loads(p.stdout)
        except ValueError:
            summary = {}
        check("P9 正常format=jsonはJSON exit0",
              p.returncode == 0 and summary.get("ok") is True,
              f"(exit={p.returncode})")
        p = cli([hello, "--config", str(td / "dup.toml"),
                 "--format", "json", "--check"])
        try:
            summary = json.loads(p.stdout)
        except ValueError:
            summary = {}
        check("P9 CLI --format jsonは重複キーでもJSON",
              p.returncode == 2 and summary.get("ok") is False,
              f"(exit={p.returncode})")

    # --- 必須3用途の代表例 (CLI、受け入れ31件とは別) ---
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        for name, src, extra in (
                ("必須1 turing-sieve",
                 "examples/turing-sieve.trs", ()),
                ("必須1 compute", "examples/compute.trs", ()),
                ("必須2 hint-ppem",
                 "examples/hint-ppem.tsharp",
                 ("--outline-json", "examples/outline-H.json")),
                ("hello", "examples/hello.tsharp", ())):
            out = td / (Path(src).stem + ".ttf")
            p = cli([src, "--no-config", *extra,
                     "-o", str(out)])
            check(f"{name} CLI exit0・生成あり",
                  p.returncode == 0 and out.is_file()
                  and out.stat().st_size > 0,
                  f"(exit={p.returncode} "
                  f"{p.stderr.strip()[:120]})")
        dejavu = Path(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
        if dejavu.is_file():
            out = td / "capitals.ttf"
            p = cli(["examples/modify-capitals.tsharp",
                     "--no-config",
                     "--input-font", str(dejavu),
                     "-o", str(out)])
            check("必須3 modify-capitals CLI exit0・生成あり",
                  p.returncode == 0 and out.is_file()
                  and out.stat().st_size > 0,
                  f"(exit={p.returncode} "
                  f"{p.stderr.strip()[:120]})")
        else:
            print("SKIP: 必須3 modify-capitals "
                  "(DejaVuSans.ttf が無い環境)")

    # --- 文書一致 (境界確定) ---
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    limitations = (ROOT / "LIMITATIONS.md").read_text(
        encoding="utf-8")
    spec = (ROOT / "spec" /
            "truesharp-spec-7.1.0-rc1-draft.md").read_text(
                encoding="utf-8")
    cliref = (ROOT / "docs" / "cli-reference.md").read_text(
        encoding="utf-8")
    for name, doc, phrases in (
            ("README", readme,
             ("信頼境界の外に置きます", "既定化しません",
              "`unsafe`\n境界として型保証の対象外",
              "変位時に\n`TH007`")),
            ("LIMITATIONS", limitations,
             ("境界確定（compiler178", "一律には診断化しません",
              "変位時に `TH007`", "既定化せず明示",
              "信頼境界外です", "文脈差を規範とします",
              "推測で JSON 化せず")),
            ("spec", spec,
             ("境界確定（compiler178）",
              "一律には診断化しない", "変位時に `TH007`",
              "`strict_types` は既定化せず",
              "内部APIであり信頼境界外",
              "文脈差を規範とする（compiler178")),
            ("cli-reference", cliref,
             ("宣言自体が一意に確定する場合だけ",
              "推測で JSON 化"))):
        for phrase in phrases:
            check(f"文書 {name} 「{phrase[:24]}」",
                  phrase in doc)
    check("版番号 7.1.0-beta2 のまま",
          readme.startswith("# TrueSharp 7.1.0-beta2"))

    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"{passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
