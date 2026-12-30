#!/usr/bin/env python3
"""compiler180 Track A (F7): fixed broken-font corpus FAIL fixes.

Regression pins for the FAIL groups found by the single fixed
corpus execution (layer A 1,200 / layer B 1,870, seed 2026123007;
reports/compiler180-a.md) and closed fail-closed, plus the
documented-policy acceptances that were judged not-a-bug
(checkSumAdjustment exclusion per spec 1.4, numberOfHMetrics
unique repair per compiler62, post extra-name == standard name
name-preserving normalization found as an IPA-font mis-rejection
in layer B). Counts are this suite only; not added to acceptance
31, the corpus denominators, or the regression-suite count.
Not a GA/freeze/completion declaration.
"""
import io
import os
import struct
import subprocess
import sys
import tempfile
from array import array

ROOT = os.path.dirname(os.path.abspath(__file__))
PASS = FAIL = 0


def check(name, cond, detail=''):
    global PASS, FAIL
    if cond:
        PASS += 1
    else:
        FAIL += 1
        print(f'FAIL {name} {detail}')


# --- synthetic base font (deterministic, .notdef/space/H/I) -------
def make_font(extra_name_standard=False):
    from fontTools.fontBuilder import FontBuilder
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    from fontTools.ttLib import newTable
    from fontTools.ttLib.tables import ttProgram

    def rect(pen, x0, y0, x1, y1):
        pen.moveTo((x0, y0))
        pen.lineTo((x1, y0))
        pen.lineTo((x1, y1))
        pen.lineTo((x0, y1))
        pen.closePath()

    order = ['.notdef', 'space', 'H', 'I']
    if extra_name_standard:
        order = ['.notdef', '.null', 'space', 'H', 'I']
    fb = FontBuilder(2048, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap({0x20: 'space', 0x48: 'H', 0x49: 'I'})
    fb.font['cmap'].tables = [
        t for t in fb.font['cmap'].tables if t.format == 4]
    glyphs = {}
    pen = TTGlyphPen(None)
    rect(pen, 100, 0, 900, 1400)
    glyphs['.notdef'] = pen.glyph()
    if extra_name_standard:
        glyphs['.null'] = TTGlyphPen(None).glyph()
    glyphs['space'] = TTGlyphPen(None).glyph()
    pen = TTGlyphPen(None)
    rect(pen, 200, 0, 450, 1400)
    rect(pen, 1050, 0, 1300, 1400)
    rect(pen, 450, 600, 1050, 800)
    glyphs['H'] = pen.glyph()
    pen = TTGlyphPen(None)
    rect(pen, 400, 0, 650, 1400)
    glyphs['I'] = pen.glyph()
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(
        {name: (1500, 200) for name in order})
    fb.setupHorizontalHeader(ascent=1600, descent=-400)
    fb.setupNameTable({'familyName': 'F7Test', 'styleName': 'Regular',
                       'uniqueFontIdentifier': 'F7Test',
                       'fullName': 'F7 Test', 'psName': 'F7Test'})
    fb.setupOS2(sTypoAscender=1600, sTypoDescender=-400,
                usWinAscent=1600, usWinDescent=400)
    fb.setupPost()
    fb.font['post'].formatType = 2.0
    if extra_name_standard:
        # glyphNameIndex for '.null' as an extra name (index >= 258),
        # the IPA-font shape: fontTools would write the standard
        # index on save, but the raw file carries the extra name.
        post = fb.font['post']
        post.extraNames = ['.null', 'space', 'H', 'I']
        post.mapping = {}
    fb.setupMaxp()
    fb.setupHead(unitsPerEm=2048)
    fb.font['head'].created = 3800000000
    fb.font['head'].modified = 3800000000
    fpgm = newTable('fpgm')
    fpgm.program = ttProgram.Program()
    fpgm.program.fromAssembly(['PUSHB[ ]', '1', 'SCANCTRL[ ]'])
    fb.font['fpgm'] = fpgm
    cvt = newTable('cvt ')
    cvt.values = array('h', [0, 100])
    fb.font['cvt '] = cvt
    buf = io.BytesIO()
    fb.font.save(buf)
    data = buf.getvalue()
    if extra_name_standard:
        # Force the raw extra-name encoding: rewrite post so the
        # '.null' glyph uses index 258 with a Pascal extra name.
        data = force_extra_standard_name(data)
    return data


def parse_dir(data):
    num = struct.unpack('>H', data[4:6])[0]
    records = {}
    for i in range(num):
        off = 12 + 16 * i
        tag = data[off:off + 4].decode('latin-1')
        _cs, offset, length = struct.unpack('>III', data[off + 4:off + 16])
        records[tag] = (i, offset, length)
    return records


def table_checksum(data):
    data = data + b'\0' * ((-len(data)) % 4)
    return sum(struct.unpack('>%dI' % (len(data) // 4), data)) & 0xFFFFFFFF


def repair(data):
    data = bytearray(data)
    records = parse_dir(bytes(data))
    head_off = None
    for tag, (i, offset, length) in records.items():
        payload = bytearray(data[offset:offset + length])
        if tag == 'head' and length >= 12:
            head_off = offset
            payload[8:12] = b'\0\0\0\0'
        struct.pack_into('>I', data, 12 + 16 * i + 4,
                         table_checksum(bytes(payload)))
    if head_off is not None:
        data[head_off + 8:head_off + 12] = b'\0\0\0\0'
        struct.pack_into(
            '>I', data, head_off + 8,
            (0xB1B0AFBA - table_checksum(bytes(data))) & 0xFFFFFFFF)
    return bytes(data)


def rebuild_with_table(data, new_tag, new_payload):
    version = struct.unpack('>I', data[:4])[0]
    tables = {}
    for tag, (_i, offset, length) in parse_dir(data).items():
        tables[tag] = bytes(data[offset:offset + length])
    tables[new_tag] = new_payload
    tags = sorted(tables)
    num = len(tags)
    max_pow, selector = 1, 0
    while max_pow * 2 <= num:
        max_pow *= 2
        selector += 1
    out = struct.pack('>IHHHH', version, num, max_pow * 16, selector,
                      num * 16 - max_pow * 16)
    offset = 12 + 16 * num
    recs = body = b''
    for tag in tags:
        payload = tables[tag]
        pad = (-len(payload)) % 4
        recs += tag.encode('latin-1') + struct.pack(
            '>III', 0, offset, len(payload))
        body += payload + b'\0' * pad
        offset += len(payload) + pad
    return repair(out + recs + body)


def force_extra_standard_name(data):
    records = parse_dir(data)
    _i, off, length = records['post']
    post = bytearray(data[off:off + length])
    num = struct.unpack('>H', post[32:34])[0]
    indices = [struct.unpack('>H', post[34 + 2 * i:36 + 2 * i])[0]
               for i in range(num)]
    # glyph order: .notdef, .null, space, H, I -> make .null extra
    extra = [b'.null']
    new_indices = []
    for idx in indices:
        new_indices.append(idx)
    new_indices[1] = 258
    new_post = bytes(post[:32]) + struct.pack('>H', num)
    for idx in new_indices:
        new_post += struct.pack('>H', idx)
    for name in extra:
        new_post += bytes([len(name)]) + name
    return rebuild_with_table(data, 'post', new_post)


SOURCE = 'unsafe(IgnoreDof) glyph("H") {\n  Baseline.AlignToGrid();\n}\n'


def run_cli(tmp, font_bytes, path_kind):
    src = os.path.join(tmp, 'src.tsharp')
    font = os.path.join(tmp, 'input.ttf')
    out = os.path.join(tmp, 'output.ttf')
    with open(src, 'w', encoding='utf-8') as fh:
        fh.write(SOURCE)
    with open(font, 'wb') as fh:
        fh.write(font_bytes)
    if os.path.exists(out):
        os.remove(out)
    flag = '--input-font' if path_kind == 'modify' else '--outline-font'
    proc = subprocess.run(
        [sys.executable, os.path.join(ROOT, 'truesharp.py'), src,
         '--no-config', flag, font, '-o', out],
        cwd=ROOT, capture_output=True, timeout=30)
    text = (proc.stdout + proc.stderr).decode('utf-8', 'replace')
    return proc.returncode, text, out


def expect_th070(name, font_bytes, path_kind):
    with tempfile.TemporaryDirectory() as tmp:
        rc, text, out = run_cli(tmp, font_bytes, path_kind)
        check(name, rc == 1 and 'TH070' in text
              and not os.path.exists(out),
              f'rc={rc} text={text[:160]}')


def expect_ok(name, font_bytes, path_kind):
    with tempfile.TemporaryDirectory() as tmp:
        rc, text, out = run_cli(tmp, font_bytes, path_kind)
        ok = rc == 0 and os.path.exists(out)
        check(name, ok, f'rc={rc} text={text[:160]}')
        return open(out, 'rb').read() if ok else b''


base = make_font()
records = parse_dir(base)

# unmutated bases pass both paths
expect_ok('base-modify-ok', base, 'modify')
expect_ok('base-outline-ok', base, 'outline')

# cmap version != 0: silent corrupt output before, TH070 now (both)
for path_kind in ('modify', 'outline'):
    data = bytearray(base)
    struct.pack_into('>H', data, records['cmap'][1], 9)
    expect_th070(f'cmap-version-9-{path_kind}-th070',
                 repair(bytes(data)), path_kind)

# maxp version 0.5: uncaught AssertionError before, TH070 now
data = bytearray(base)
struct.pack_into('>I', data, records['maxp'][1], 0x00005000)
expect_th070('maxp-version-0.5-modify-th070', repair(bytes(data)),
             'modify')
expect_th070('maxp-version-0.5-outline-th070', repair(bytes(data)),
             'outline')

# sfnt searchRange contradiction: accepted before, TH070 now
for path_kind in ('modify', 'outline'):
    data = bytearray(base)
    struct.pack_into('>H', data, 6, 12345)
    expect_th070(f'searchRange-{path_kind}-th070', bytes(data), path_kind)

# outline gate: DSIG real signature, checksum mismatch, truncation,
# post format corruption were accepted / uncaught before
dsig = struct.pack('>IHH', 1, 1, 0) + struct.pack(
    '>III', 1, 16, 20) + b'\0' * 16
expect_th070('outline-dsig-th070',
             rebuild_with_table(base, 'DSIG', dsig), 'outline')
data = bytearray(base)
data[records['glyf'][1] + 12] ^= 0xFF     # payload flip, raw checksum
expect_th070('outline-checksum-mismatch-th070', bytes(data), 'outline')
expect_th070('outline-truncated-th070', base[:len(base) // 4], 'outline')
data = bytearray(base)
struct.pack_into('>I', data, records['post'][1], 0x00090000)
expect_th070('outline-post-format-th070', repair(bytes(data)), 'outline')
data = bytearray(base)
struct.pack_into('>H', data, records['head'][1] + 18, 1000)
expect_th070('outline-upem1000-th070', repair(bytes(data)), 'outline')

# documented policy: checkSumAdjustment-only mismatch is excluded
# from the checksum gate (spec 1.4); output checksums recomputed
data = bytearray(base)
data[records['head'][1] + 8] ^= 0xFF
out = expect_ok('checkSumAdjustment-only-accepted', bytes(data),
                'modify')
check('checkSumAdjustment-output-whole-checksum',
      bool(out) and table_checksum(out) == 0xB1B0AFBA)

# documented policy: numberOfHMetrics uniquely determined by hmtx
# length is repaired (compiler62), output metrics readable
data = bytearray(base)
struct.pack_into('>H', data, records['hhea'][1] + 34, 0)
out = expect_ok('numberOfHMetrics-0-repaired', repair(bytes(data)),
                'modify')
if out:
    rec = parse_dir(out)
    n = struct.unpack('>H', out[rec['hhea'][1] + 34:
                                 rec['hhea'][1] + 36])[0]
    check('numberOfHMetrics-output-in-range', 1 <= n <= 4, str(n))

# layer B mis-rejection fix: post extra name == standard name
# ('.null', IPA-font shape) is name-preserving normalization
out = expect_ok('post-extra-standard-name-accepted',
                make_font(extra_name_standard=True), 'modify')
if out:
    from fontTools.ttLib import TTFont
    order = TTFont(io.BytesIO(out)).getGlyphOrder()
    check('post-extra-standard-name-order-preserved',
          order == ['.notdef', '.null', 'space', 'H', 'I'], str(order))

print(f'PASS {PASS} / FAIL {FAIL} / total {PASS + FAIL}')
raise SystemExit(1 if FAIL else 0)
