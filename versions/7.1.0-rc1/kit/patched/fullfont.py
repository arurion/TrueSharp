import os
import sys,struct,array,math
_BASE=os.environ.get('TS_VT_DIR',os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,_BASE)
from vtlib import *
from gposspec import gpos
from cmapspec import cmap_table
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables.DefaultTable import DefaultTable
from fontTools.ttLib.tables import ttProgram
from fontTools.ttLib.tables.O_S_2f_2 import Panose
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphComponent
def make(path,glyphs,advances,lsbs=None,kern=None,hint_prog=None,prep_code=None,fpgm_code=None,cvt_values=None,max_storage=0,max_stack=32,max_fdefs=0,gasp_value=0x000F,notdef_advance=1024,notdef_lsb=100,max_twilight=0):
    """glyphs: list of (name, codepoint or None, [contours as point lists])
    or (name, codepoint or None, [], [(component, x, y), ...]) for a
    composite glyph (spec 5.5.6); GID0 = .notdef auto per spec 5.2.5.
    advances/lsbs are the completed metrics (spec 5.2.2) aligned with
    glyphs; lsbs=None falls back to bbox xmin per glyph."""
    # post format 2.0 names are latin-1 Pascal strings: a CJK
    # char-literal glyph name (e.g. glyph("漢")) cannot be stored
    # as-is and used to fail synthesis, surfacing as a spurious
    # TH111. Map such names to uniXXXX/uXXXXX (single char) or an
    # ASCII-folded form, keeping hint_prog/kern keys consistent.
    def _post_safe(name, cp):
        try:
            name.encode('latin-1')
            if len(name) <= 63:
                return name
        except (UnicodeEncodeError, AttributeError):
            pass
        if len(name) == 1:
            # cp is None for the U+FFFF cmap sentinel (5.2.5(3));
            # its post name is still uniFFFF (5.2.7).
            c = cp if cp is not None else ord(name)
            return ('uni%04X' % c) if c <= 0xFFFF else ('u%05X' % c)
        folded = ''.join(
            ch if ord(ch) < 128 else '_%04X' % ord(ch) for ch in name)
        return folded[:63] or 'glyph'
    _rename = {}
    _used = {'.notdef'}
    _glyphs = []
    for _g in glyphs:
        _name, _cp, _ct = _g[0], _g[1], _g[2]
        _comps = _g[3] if len(_g) > 3 else None
        _safe = _post_safe(_name, _cp)
        _base, _i = _safe, 1
        while _safe in _used:
            _i += 1
            _safe = '%s.%d' % (_base, _i)
        _used.add(_safe)
        _rename[_name] = _safe
        _glyphs.append((_safe, _cp, _ct, _comps))
    glyphs = _glyphs
    # Component references follow the same post-name renaming;
    # '.notdef' names the auto-synthesized GID 0 unless it was
    # itself declared (then _rename holds its stored name).
    glyphs = [(n, cp, ct,
               [(_rename.get(cn, cn), x, y) for cn, x, y in comps]
               if comps else None)
              for n, cp, ct, comps in glyphs]
    if hint_prog:
        hint_prog = {_rename.get(k, k): v for k, v in hint_prog.items()}
    if kern:
        kern = {(_rename.get(a, a), _rename.get(b, b)): v
                for (a, b), v in kern.items()}
    notdef=[[(100,0),(100,1400),(924,1400),(924,0)][::-1][::-1],[(164,64),(860,64),(860,1336),(164,1336)]]
    # outer clockwise: (100,0)->(100,1400)->(924,1400)->(924,0) is clockwise in y-up; inner counter-clockwise
    allg=[('.notdef',None,notdef,None)]+glyphs
    adv=[notdef_advance]+advances
    order=[g[0] for g in allg]
    fb=FontBuilder(2048,isTTF=True); fb.setupGlyphOrder(order)
    gl={}
    for name,cp,contours,comps in allg:
        if comps:
            # Composite Glyph record (spec 5.5.6(1)): component
            # flags are ARGS_ARE_XY_VALUES always, WORDS only
            # outside int8, MORE_COMPONENTS except on the last,
            # WE_HAVE_INSTRUCTIONS only on the last when this
            # glyph carries bytecode, everything else 0.
            # fontTools derives WORDS/MORE/INSTRUCTIONS at
            # compile time from the offsets, position and
            # program; the explicit values keep the record
            # correct independent of that derivation.
            g=Glyph(); g.numberOfContours=-1; g.components=[]
            prog=(hint_prog or {}).get(name)
            for ci,(cn,x,y) in enumerate(comps):
                if cn not in order:
                    raise ValueError(
                        f'component glyph {cn!r} of {name!r} '
                        'is not in the glyph order')
                c=GlyphComponent(); c.glyphName=cn; c.x=x; c.y=y
                c.flags=0x0002 \
                    | (0x0001 if not (-128<=x<=127
                                      and -128<=y<=127) else 0) \
                    | (0x0020 if ci<len(comps)-1 else 0) \
                    | (0x0100 if ci==len(comps)-1 and prog else 0)
                g.components.append(c)
        else:
            pen=TTGlyphPen(None)
            for c in contours:
                # points are (x,y) on-curve or (x,y,oncurve) quadratic;
                # preserve off-curve points via qCurveTo, inserting
                # implied on-curve midpoints between consecutive
                # off-curve points (TrueType quadratic rule).
                pts=[(q[0],q[1],q[2] if len(q)>2 else 1) for q in c]
                if not pts: continue
                if pts[0][2]:
                    start=(pts[0][0],pts[0][1]); rest=pts[1:]
                elif pts[-1][2]:
                    start=(pts[-1][0],pts[-1][1]); rest=pts[:-1]
                else:
                    start=((pts[0][0]+pts[-1][0])//2,(pts[0][1]+pts[-1][1])//2)
                    rest=pts
                pen.moveTo(start)
                off=[]
                for q in rest:
                    if q[2]:
                        if off: pen.qCurveTo(*[(o[0],o[1]) for o in off],(q[0],q[1])); off=[]
                        else: pen.lineTo((q[0],q[1]))
                    else:
                        off.append(q)
                if off: pen.qCurveTo(*[(o[0],o[1]) for o in off],start)
                pen.closePath()
            g=pen.glyph()
        if hint_prog and name in hint_prog:
            prog=hint_prog[name]
            if len(prog)>65535:
                # glyf instructionLength is uint16; longer programs
                # are TH111 in the caller and must not be truncated
                # or silently dropped here.
                raise ValueError(
                    f'glyph {name!r} instruction length {len(prog)} '
                    'exceeds uint16 glyf instructionLength (65535)')
            g.program=ttProgram.Program(); g.program.fromBytecode(prog)
            if len(prog)>32767:
                # fontTools 4.46 packs instructionLength as signed
                # '>h' in Glyph.compileCoordinates /
                # compileComponents (and unpacks it signed on
                # read), so a legal uint16 length in
                # (32767, 65535] raises struct.error on save.
                # Compile with an empty program, then splice the
                # real length as '>H' and the instructions in:
                # simple glyphs after the endPts, composites in
                # place of the trailing 2-byte length.  Only this
                # glyph's compile is patched; shorter programs
                # keep the stock fontTools bytes.
                if comps:
                    orig_compile=g.compileComponents
                    def compile_components(glyfTable, g=g,
                                           prog=prog,
                                           orig=orig_compile):
                        saved=g.program
                        g.program=ttProgram.Program()
                        g.program.fromBytecode(b'')
                        try:
                            raw=orig(glyfTable)
                        finally:
                            g.program=saved
                        return (raw[:-2]
                                +struct.pack('>H',len(prog))+prog)
                    g.compileComponents=compile_components
                else:
                    orig_compile=g.compileCoordinates
                    def compile_coordinates(g=g, prog=prog,
                                            orig=orig_compile,
                                            **kwargs):
                        saved=g.program
                        g.program=ttProgram.Program()
                        g.program.fromBytecode(b'')
                        try:
                            try:
                                raw=orig(**kwargs)
                            except TypeError as exc:
                                if 'unexpected keyword' not in str(exc):
                                    raise
                                raw=orig()
                        finally:
                            g.program=saved
                        head=2*g.numberOfContours
                        return (raw[:head]
                                +struct.pack('>H',len(prog))
                                +prog+raw[head+2:])
                    g.compileCoordinates=compile_coordinates
        gl[name]=g
    fb.setupGlyf(gl)
    # bounds: a composite's box is its components expanded and
    # offset (spec 5.2.6 / 5.5.6), recursively; an all-blank
    # composite is blank.  has_outline keeps the historical
    # simple-glyph test (non-empty contours list) and adds
    # composites with a non-blank expansion, so head/hhea/OS2
    # derivations see the composite's geometry.
    _by_name={g[0]:g for g in allg}
    _bb_memo={}
    def _expanded(name,seen=()):
        if name in _bb_memo: return _bb_memo[name]
        if name in seen:
            raise ValueError(f'cyclic composite glyph {name!r}')
        _n,_cp,_ct,_comps=_by_name[name]
        if _comps:
            boxes=[]
            for cn,x,y in _comps:
                sub=_expanded(cn,seen+(name,))
                if sub is not None:
                    boxes.append((sub[0]+x,sub[1]+y,sub[2]+x,sub[3]+y))
            result=(min(b[0] for b in boxes),min(b[1] for b in boxes),
                    max(b[2] for b in boxes),max(b[3] for b in boxes)) \
                if boxes else None
        else:
            pts=[p for c in _ct for p in c]
            result=(min(p[0] for p in pts),min(p[1] for p in pts),
                    max(p[0] for p in pts),max(p[1] for p in pts)) \
                if pts else None
        _bb_memo[name]=result
        return result
    bb={}; has_outline={}
    for name,cp,contours,comps in allg:
        exp=_expanded(name)
        bb[name]=exp if exp is not None else (0,0,0,0)
        has_outline[name]=bool(contours) or exp is not None
    # Flattened composite counts for maxp (spec 5.2): points and
    # contours summed over the component DAG, depth 0 for
    # simple/blank and 1+max(child) for composite.
    _flat_memo={}
    def _flattened(name,seen=()):
        if name in _flat_memo: return _flat_memo[name]
        if name in seen:
            raise ValueError(f'cyclic composite glyph {name!r}')
        _n,_cp,_ct,_comps=_by_name[name]
        if _comps:
            subs=[_flattened(cn,seen+(name,)) for cn,x,y in _comps]
            result=(sum(s[0] for s in subs),sum(s[1] for s in subs),
                    1+max(s[2] for s in subs))
        else:
            result=(sum(len(c) for c in _ct),len(_ct),0)
        _flat_memo[name]=result
        return result
    _comp_stats=[_flattened(n) for n,cp,ct,comps in allg if comps]
    _max_comp_elems=max([len(comps) for n,cp,ct,comps in allg
                         if comps] or [0])
    lsb={n:bb[n][0] for n in order}
    lsb['.notdef']=notdef_lsb
    if lsbs is not None:
        for (n,cp,contours,comps),v in zip(glyphs,lsbs):
            if v is not None: lsb[n]=v
    fb.setupHorizontalMetrics({n:(adv[i],lsb[n]) for i,n in enumerate(order)})
    allx=[bb[n] for n in order if has_outline[n]]
    xMin=min(b[0] for b in allx);yMin=min(b[1] for b in allx);xMax=max(b[2] for b in allx);yMax=max(b[3] for b in allx)
    fb.setupHorizontalHeader(ascent=max(0,yMax),descent=min(0,yMin))
    f=fb.font
    mapping0={cp:n for (n,cp,_,_) in allg if cp is not None}
    fb.setupCharacterMap(mapping0)
    fb.setupNameTable({})
    fb.setupOS2(); fb.setupPost()
    # cmap per spec
    mapping={cp:i for i,(n,cp,_,_) in enumerate(allg) if cp is not None}
    t=DefaultTable('cmap'); t.data=cmap_table(mapping); f['cmap']=t
    # head
    h=f['head']; h.unitsPerEm=2048; h.flags=0x0007 if all(lsb[n]==bb[n][0] for n in order) else 0x0005
    h.xMin,h.yMin,h.xMax,h.yMax=xMin,yMin,xMax,yMax
    from fontTools.misc.fixedTools import floatToFixed
    h.fontRevision=7.0; h.macStyle=0; h.lowestRecPPEM=8; h.created=0; h.modified=0; h.fontDirectionHint=2; h.indexToLocFormat=0
    # hhea
    hh=f['hhea']; hh.ascent=max(0,yMax); hh.descent=min(0,yMin); hh.lineGap=0
    hh.advanceWidthMax=max(adv)
    hh.minLeftSideBearing=min(lsb[n] for n in order if has_outline[n])
    rsb=[adv[i]-lsb[n]-(bb[n][2]-bb[n][0]) for i,n in enumerate(order) if has_outline[n]]
    hh.minRightSideBearing=min(rsb)
    hh.xMaxExtent=max(lsb[n]+(bb[n][2]-bb[n][0]) for n in order if has_outline[n])
    hh.caretSlopeRise=1;hh.caretSlopeRun=0;hh.caretOffset=0;hh.metricDataFormat=0;hh.numberOfHMetrics=len(order)
    # OS/2 v4
    o=f['OS/2']; o.version=4
    pos=[a for a in adv if a>0]
    o.xAvgCharWidth=int((sum(pos)/len(pos))+0.5)
    o.usWeightClass=400;o.usWidthClass=5;o.fsType=0
    o.ySubscriptXSize=1331;o.ySubscriptYSize=1434;o.ySubscriptXOffset=0;o.ySubscriptYOffset=287
    o.ySuperscriptXSize=1331;o.ySuperscriptYSize=1434;o.ySuperscriptXOffset=0;o.ySuperscriptYOffset=983
    o.yStrikeoutSize=102;o.yStrikeoutPosition=530;o.sFamilyClass=0
    o.panose=Panose(); 
    for k in o.panose.__dict__: setattr(o.panose,k,0)
    o.achVendID='TRSH'
    cps=sorted(mapping)
    ur=[0,0,0,0]
    def setbit(b): ur[b//32]|=1<<(b%32)
    for c in cps:
        if 0<=c<=0x7F: setbit(0)
        elif 0x80<=c<=0xFF: setbit(1)
        elif 0x3040<=c<=0x309F: setbit(49)
        elif 0x30A0<=c<=0x30FF: setbit(50)
        elif 0x4E00<=c<=0x9FFF: setbit(59)
        if c>=0x10000: setbit(57)
    o.ulUnicodeRange1,o.ulUnicodeRange2,o.ulUnicodeRange3,o.ulUnicodeRange4=ur
    o.fsSelection=0x0040
    bmp=[c for c in cps if c<=0xFFFE]; smp=[c for c in cps if c>=0x10000]
    o.usFirstCharIndex=min(bmp) if bmp else (0xFFFF if smp else 0)
    o.usLastCharIndex=0xFFFF if smp else (max(bmp) if bmp else 0)
    o.sTypoAscender=max(0,yMax);o.sTypoDescender=min(0,yMin);o.sTypoLineGap=0
    o.usWinAscent=max(0,yMax);o.usWinDescent=max(0,-yMin)
    cp1=0
    if any(0x21<=c<=0x7E or 0xA1<=c<=0xFF for c in cps): cp1|=1
    if any(0x21<=c<=0x7E for c in cps): cp1|=1<<29
    if any(0x3040<=c<=0x30FF or 0x4E00<=c<=0x9FFF for c in cps): cp1|=1<<17
    if any(0x4E00<=c<=0x9FFF or 0x3105<=c<=0x312F for c in cps): cp1|=(1<<18)|(1<<20)
    o.ulCodePageRange1=cp1;o.ulCodePageRange2=0
    def ymax_of(cp):
        for i,(n,c,ct,comps) in enumerate(allg):
            if c==cp and has_outline[n]: return bb[n][3]
        return 0
    o.sxHeight=ymax_of(0x78);o.sCapHeight=ymax_of(0x48)
    o.usDefaultChar=0;o.usBreakChar=0x20 if 0x20 in mapping else 0;o.usMaxContext=2 if kern else 0
    # name
    nm=newTable('name'); nm.names=[]
    from fontTools.ttLib.tables._n_a_m_e import NameRecord
    fam='TrueSharpFont'
    for nid,s in ((1,fam),(2,'Regular'),(3,f'TrueSharp:{fam}:7.0.0'),(4,f'{fam} Regular'),(5,'Version 7.000'),(6,f'{fam}-Regular')):
        r=NameRecord(); r.nameID=nid;r.platformID=3;r.platEncID=1;r.langID=0x409;r.string=s; nm.names.append(r)
    f['name']=nm
    # post 2.0
    p=f['post']; p.formatType=2.0; p.italicAngle=0; p.underlinePosition=-150; p.underlineThickness=100
    p.isFixedPitch=1 if len(set(adv))==1 else 0; p.minMemType42=p.maxMemType42=p.minMemType1=p.maxMemType1=0
    p.extraNames=[]; p.mapping={}; p.glyphOrder=order
    # gasp v1 default 0x000F
    # gasp Version 1 raw (fontTools would downgrade to v0 when no
    # symmetric flags are set; spec 5.2.3 requires Version 1)
    g=DefaultTable('gasp'); g.data=struct.pack('>HHHH',1,1,0xFFFF,gasp_value); f['gasp']=g
    # maxp
    mp=f['maxp']; mp.tableVersion=0x00010000
    npts=[sum(len(c) for c in ct) for n,cp,ct,comps in allg]; nct=[len(ct) for n,cp,ct,comps in allg]
    # maxTwilightPoints is the analysed Zone 0 requirement
    # (spec 3.2.2/5.2, compiler40); it was hard-coded 0, so
    # even a counted SHP Zone 0 reference shipped with no
    # twilight points allocated.  maxZones stays 2 (the
    # twilight=0 formula value 1 is a safe-side over-count
    # left unchanged to keep classification-invariant bytes).
    mp.maxZones=2;mp.maxTwilightPoints=max_twilight;mp.maxStorage=max_storage;mp.maxFunctionDefs=max_fdefs;mp.maxInstructionDefs=0;mp.maxStackElements=max_stack
    mp.maxSizeOfInstructions=max([len(hint_prog[n]) for n in (hint_prog or {})] or [0]);mp.maxComponentElements=_max_comp_elems;mp.maxComponentDepth=max([s[2] for s in _comp_stats] or [0])
    mp.maxPoints=max(npts);mp.maxContours=max(nct);mp.maxCompositePoints=max([s[0] for s in _comp_stats] or [0]);mp.maxCompositeContours=max([s[1] for s in _comp_stats] or [0])
    if prep_code:
        pr=ttProgram.Program(); pr.fromBytecode(prep_code); t=newTable('prep'); t.program=pr; f['prep']=t
    if fpgm_code:
        pr=ttProgram.Program(); pr.fromBytecode(fpgm_code); t=newTable('fpgm'); t.program=pr; f['fpgm']=t
    if cvt_values:
        t=DefaultTable('cvt '); t.data=b''.join(struct.pack('>h',max(-32768,min(32767,int(v)))) for v in cvt_values); f['cvt ']=t
    if kern:
        idx={n:i for i,n in enumerate(order)}
        prs=sorted(((idx[a],idx[b]),v) for (a,b),v in kern.items())
        gb,m,single=gpos(prs); t=DefaultTable('GPOS'); t.data=gb; f['GPOS']=t
    f.save(path)
