"""Acceptance tests for refparser.py (subset reference checker).

Run: python3 test_refparser.py   (exit 0 = all pass, 1 = any fail)
Scope: lexical boundaries, zero polymorphism, unary-minus exception,
diagnostic ordering incl. TH002/TH068, ConstExpr table. This does not
cover the full grammar/type checker and does not change the existing
acceptance headline (PASS 24 / reference-model 7 / FAIL 0).
"""
import sys

from refparser import (
    Diagnostic, check_constexpr, check_literal_range, check_unit_assignment,
    check_unit_comparison, first_diagnostic, is_zero_polymorphic, lex,
    order_diagnostics, check_stray_comment_close,
)

RESULTS = []


def check(name, got, want):
    RESULTS.append((name, got == want, got, want))


def lex_code(src: bytes):
    r = lex(src)
    return r.first_error.code if r.errors else None


def lex_kinds(src: bytes):
    r = lex(src)
    return [t.kind for t in r.tokens] if not r.errors else r.first_error.code


# --- lexical boundaries (2.1-2.3) ---
check("BOM head ok", lex_code(b"\xef\xbb\xbfvar x;"), None)
check("BOM double", lex_code(b"\xef\xbb\xbf\xef\xbb\xbfvar x;"), "TH001")
check("BOM mid-file", lex_code("var x;\ufeff".encode()), "TH001")
check("invalid UTF-8", lex_code(b"var \xff;"), "TH001")
check("invalid UTF-8 in comment", lex_code(b"// \xff\nvar x;"), "TH001")
check("invalid UTF-8 in string", lex_code(b'"\xff"'), "TH001")
check("CRLF ok", lex_code(b"var x;\r\nvar y;"), None)
check("lone CR", lex_code(b"var x;\rvar y;"), "TH001")
check("vertical tab", lex_code(b"var\x0bx;"), "TH001")
check("form feed", lex_code(b"var\x0cx;"), "TH001")
check("NBSP", lex_code("var\u00a0x;".encode()), "TH001")
check("line comment", lex_code(b"// hi\nvar x;"), None)
check("block comment", lex_code(b"/* hi */ var x;"), None)
check("nested comment residue", check_stray_comment_close(b"/* /* */ */").code, "TH001")
check("nested comment residue phase", check_stray_comment_close(b"/* /* */ */").phase, "syntax")
check("unterminated comment", lex_code(b"var x; /* hi"), "TH034")
check("unterminated comment after lex error",
      first_diagnostic(b"0X10 /* hi").code, "TH001")
check("unterminated comment before lex error",
      first_diagnostic(b"/* hi 0X10").code, "TH034")

# --- numbers / units (2.6.1) ---
check("int", lex_kinds(b"10"), ["int"])
check("leading zeros decimal", lex(b"00").tokens[0].value, 0)
check("leading zeros not octal", lex(b"010").tokens[0].value, 10)
check("hex", lex(b"0x10").tokens[0].value, 16)
check("0X rejected", lex_code(b"0X10"), "TH001")
check("0x no digits", lex_code(b"0x;"), "TH001")
check("exponent rejected", lex_code(b"1e3"), "TH001")
check("digit separator rejected", lex_code(b"1_000"), "TH001")
check("ident glued", lex_code(b"123abc"), "TH001")
check("funits literal", lex_kinds(b"10.funits"), ["funits"])
check("hex funits literal", lex(b"0x80.funits").tokens[0].value, 128)
check("unit space split", lex_kinds(b"10 .funits"), ["int", "op", "keyword"])
check("px_foo split", lex_kinds(b"10.px_foo"), ["int", "op", "ident"])
check("funits2 split", lex_kinds(b"0x10.funits2"), ["int", "op", "ident"])
check("member split", lex_kinds(b"0x10.foo"), ["int", "op", "ident"])
check("range dec", lex_kinds(b"10..20"), ["int", "op", "int"])
check("range hex", lex_kinds(b"0x10..0x20"), ["int", "op", "int"])
check("hex fraction", lex_code(b"0x10.5"), "TH001")
check("hex fraction px", lex_code(b"0x10.5.px"), "TH001")
check("px float", lex(b"10.5.px").tokens[0].value, 672)
check("px int form", lex(b"1.px").tokens[0].value, 64)
check("px rounding half away", lex(b"0.0078125.px").tokens[0].value, 1)
check("bare float", lex_code(b"10.5"), "TH029")
check("float funits", lex_code(b"10.5.funits"), "TH029")
check("float px2", lex_code(b"10.5.px2"), "TH029")

# --- strings (2.6.2) ---
check("string ok", lex_code(rb'"a\n\t\"\\A"'), None)
check("string unicode escape", lex_code(rb'"\u{1F600}"'), None)
check("string bad escape", lex_code(rb'"\r"'), "TH001")
check("string empty unicode escape", lex_code(rb'"\u{}"'), "TH001")
check("string 7-digit unicode escape", lex_code(rb'"\u{1234567}"'), "TH001")
check("string surrogate escape", lex_code(rb'"\u{D800}"'), "TH001")
check("string out of range escape", lex_code(rb'"\u{110000}"'), "TH001")
check("string raw newline", lex_code(b'"a\nb"'), "TH001")
check("string raw tab ok", lex_code(b'"a\tb"'), None)
check("string unterminated", lex_code(b'"abc'), "TH001")

# --- zero polymorphism (2.6.1 / 3.4) ---
for form in ["0", "00", "0x0", "0x00", "+0", "-0", "-0x0", "(0)", "-(0)",
             "+(0)", "((0))", "- /*c*/ ( 0 )"]:
    check(f"zero-poly {form}", is_zero_polymorphic(form), True)
for form in ["--0", "-(-0)", "(((0)))", "0.px", "0.0.px", "0.funits",
             "1-1", "0+0", "x"]:
    check(f"not zero-poly {form}", is_zero_polymorphic(form), False)
check("unit == 0", check_unit_comparison("funits", "0"), None)
check("unit == -(0)", check_unit_comparison("px", "-(0)"), None)
check("unit == 1", check_unit_comparison("funits", "1"), "TH038")
check("unit == --0", check_unit_comparison("funits", "--0"), "TH038")
check("unit == other unit", check_unit_comparison("funits", "0.px", "px"), "TH023")
check("unit == same unit", check_unit_comparison("funits", "0.funits", "funits"), None)
check("assign 0 to unit", check_unit_assignment("funits", "0"), "TH104")
check("assign unit literal", check_unit_assignment("funits", "0.funits", "funits"), None)

# --- unary-minus exception (2.6.1) ---
check("-2147483648 ok", check_literal_range("-2147483648"), None)
check("- 2147483648 ok", check_literal_range("- 2147483648"), None)
check("-0x80000000 ok", check_literal_range("-0x80000000"), None)
check("-02147483648 ok", check_literal_range("-02147483648"), None)
check("-2147483648.funits ok", check_literal_range("-2147483648.funits"), None)
check("-33554432.0.px ok", check_literal_range("-33554432.0.px"), None)
check("+2147483648 overflow", check_literal_range("+2147483648"), "TH049")
check("-(2147483648) overflow", check_literal_range("-(2147483648)"), "TH049")
check("-((2147483648)) overflow", check_literal_range("-((2147483648))"), "TH049")
check("--2147483648 overflow", check_literal_range("--2147483648"), "TH049")
check("bare 2147483648 overflow", check_literal_range("2147483648"), "TH049")
check("bare max ok", check_literal_range("2147483647"), None)
check("-2147483649 overflow", check_literal_range("-2147483649"), "TH049")

# --- diagnostic ordering (7.1) ---
D = Diagnostic
check("lexical beats earlier syntax",
      first_diagnostic(b"var ; 0X10", [D("TH001", 4, "syntax")]).phase, "lexical")
check("name beats earlier type",
      order_diagnostics([D("TH104", 0), D("TH051", 100)])[0].code, "TH051")
check("same phase source order",
      order_diagnostics([D("TH104", 50), D("TH023", 10)])[0].code, "TH023")
check("same pos code order",
      order_diagnostics([D("TH104", 10), D("TH023", 10)])[0].code, "TH023")
check("profile last",
      order_diagnostics([D("TH070", 0), D("TH104", 100)])[0].code, "TH104")
check("warnings suppressed by fatal",
      [d.code for d in order_diagnostics([D("TH206", 0), D("TH104", 5)])], ["TH104"])
check("warnings code order",
      [d.code for d in order_diagnostics([D("TH237", 0), D("TH206", 9)])],
      ["TH206", "TH237"])

# --- TH002 / TH068 (5.3) ---
check("same glyph TH068 beats TH002",
      order_diagnostics([D("TH002", 0, glyph=0), D("TH068", 50, glyph=0)])[0].code,
      "TH068")
check("earlier glyph TH002 beats later TH068",
      order_diagnostics([D("TH068", 0, glyph=1), D("TH002", 50, glyph=0)])[0].code,
      "TH002")
check("multiple TH068 first by source",
      order_diagnostics([D("TH068", 50, glyph=0), D("TH068", 10, glyph=0)])[0].pos, 10)
check("TH002 alone",
      order_diagnostics([D("TH002", 0, glyph=0)])[0].code, "TH002")

# --- ConstExpr table (3.4.3) ---
C = check_constexpr
check("tokens.val ok", C("tokens.val", is_const=True, expr_type="funits", value=100), None)
check("tokens.val range", C("tokens.val", is_const=True, expr_type="funits", value=32768), "TH063")
check("tokens.val dynamic", C("tokens.val", is_const=False, expr_type="funits"), "TH044")
check("tokens.val type", C("tokens.val", is_const=True, expr_type="int", value=1), "TH104")
check("constancy beats type", C("tokens.val", is_const=False, expr_type="int"), "TH044")
check("internal beats constancy",
      C("tokens.val", is_const=False, expr_type="int", internal_error="TH049"), "TH049")
check("forbidden beats internal",
      C("tokens.val", is_const=False, expr_type="int",
        internal_error="TH049", context_forbidden="TH022"), "TH022")
check("tokens.const no range", C("tokens.const", is_const=True, expr_type="int", value=10**9), None)
check("tokens.const bad type", C("tokens.const", is_const=True, expr_type="tape"), "TH104")
check("advance negative", C("metrics.advance", is_const=True, expr_type="funits", value=-1), "TH063")
check("advance max ok", C("metrics.advance", is_const=True, expr_type="funits", value=65535), None)
check("lsb range", C("metrics.lsb", is_const=True, expr_type="funits", value=-32769), "TH063")
check("rsb range", C("metrics.rsb", is_const=True, expr_type="funits", value=32768), "TH063")
check("kerning range", C("kerning.pair", is_const=True, expr_type="funits", value=40000), "TH063")
check("compose dynamic TH041", C("compose.offset", is_const=False, expr_type="funits"), "TH041")
check("compose range", C("compose.offset", is_const=True, expr_type="funits", value=-40000), "TH063")
check("tape length zero", C("tape.length", is_const=True, expr_type="int", value=0), "TH031")
check("tape length max ok", C("tape.length", is_const=True, expr_type="int", value=65534), None)
check("tape length over", C("tape.length", is_const=True, expr_type="int", value=65535), "TH031")
check("contour index ok",
      C("contour.index", is_const=True, expr_type="int", value=1, contour_count=2), None)
check("contour index over",
      C("contour.index", is_const=True, expr_type="int", value=2, contour_count=2), "TH108")
check("raw_pt no range", C("raw_pt.index", is_const=True, expr_type="int", value=99999), None)
check("when shift type", C("when.shift", is_const=True, expr_type="funits", value=1), "TH104")
check("stab interval zero", C("stab.interval", is_const=True, expr_type="frames", value=0), "TH052")
check("stab interval ok", C("stab.interval", is_const=True, expr_type="frames", value=1), None)
check("stab inject ok", C("stab.inject", is_const=True, expr_type="bool", value=True), None)
check("stab displacement ok", C("stab.displacement", is_const=True, expr_type="px", value=-5), None)

fails = [r for r in RESULTS if not r[1]]
for name, ok, got, want in RESULTS:
    print(f"{'PASS' if ok else 'FAIL'}: {name}" + ("" if ok else f" got={got!r} want={want!r}"))
print(f"\n{len(RESULTS) - len(fails)}/{len(RESULTS)} PASS, {len(fails)} FAIL")
sys.exit(1 if fails else 0)
