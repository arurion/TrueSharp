"""stage4 vs geo extractor agreement on real-font contours."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fontTools.ttLib import TTFont
import stage4_cases as st, geo

_cache={}
def contours(font, name):
    f=_cache.setdefault(font,TTFont(font)); name=f.getBestCmap().get(ord(name),name); g=f['glyf'][name]
    if g.isComposite(): return None
    coords,end,flags=g.getCoordinates(f['glyf']); out=[]; s=0
    for e in end:
        out.append([(coords[i][0],coords[i][1],flags[i]&1) for i in range(s,e+1)]); s=e+1
    return out

def norm_stage(c, which):
    try:
        r = st.sel_bar(c,'Middle',(1,1)) if which=='Middle' else st.sel_pair(c,which,(1,1))
        a,b = (r['bottom'],r['top']) if which=='Middle' else (r['left'],r['right'])
        return ('ok',tuple(a['pts']),a['coord'],tuple(b['pts']),b['coord'])
    except st.Diag as d: return (d.args[0],)
def norm_geo(c, which):
    try:
        r=geo.Glyph(c).sel_stem(which)
        return ('ok',tuple(r['lo']['pts']),float(r['lo']['coord']),tuple(r['hi']['pts']),float(r['hi']['coord']))
    except geo.Undef: return ('TH004',)
    except geo.Ambiguous: return ('TH067',)

FONTS=["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
       "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"]
GLYPHS=list("HEFILTZOAaegmnorstuvx0123456789")
fails=checked=0
for font in FONTS:
    for name in GLYPHS:
        c=contours(font,name)
        if not c: continue
        for which in ('Leftmost','Rightmost','Middle'):
            a,b=norm_stage(c,which),norm_geo(c,which); checked+=1
            # constituent pts may differ on curves (geo maximal runs vs
            # stage4 segments); coords+diagnostic must agree, pts checked
            # only when both resolved on rectilinear H-class glyphs below
            agree = a[0]==b[0] and (a[0]!='ok' or (a[2]==b[2] and a[4]==b[4]))
            if not agree:
                fails+=1; print('MISMATCH',font.split('/')[-1],name,which,a,b)
# H exact constituent agreement (the reported case)
c=contours(FONTS[0],'H')
for which in ('Leftmost','Rightmost','Middle'):
    a,b=norm_stage(c,which),norm_geo(c,which)
    assert a==b,(which,a,b); print('H',which,a)
print(f'checked={checked} mismatch={fails}')
sys.exit(1 if fails else 0)
