import os, tempfile
import sys,random; _BASE=os.environ.get('TS_VT_DIR',os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,_BASE)
from gposspec import *
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables.DefaultTable import DefaultTable
def run(label,glyph_count,pairs_dict,seed=1,nprobe=600):
    random.seed(seed)
    NG=glyph_count+1
    mapping={0x4E00+g:g for g in range(1,NG)}
    _fd,path=tempfile.mkstemp(prefix='t_gpos-',suffix='.ttf'); os.close(_fd)
    build_font(path,None,npts=4,ng=NG-1)
    f=TTFont(path)
    t=DefaultTable('cmap'); t.data=cmap_table(mapping); f['cmap']=t
    gb,m,single=gpos(sorted(pairs_dict.items()))
    t=DefaultTable('GPOS'); t.data=gb; f['GPOS']=t
    f.save(path)
    face=hb.Face(hb.Blob.from_file_path(path)); font=hb.Font(face)
    keys=list(pairs_dict)
    probe=random.sample(keys,min(len(keys),nprobe))+[(random.randint(1,NG-1),random.randint(1,NG-1)) for _ in range(300)]
    bad=0;n=0;empty=0
    for (a,b) in probe:
        buf=hb.Buffer(); buf.add_codepoints([0x4E00+a,0x4E00+b]); buf.guess_segment_properties()
        hb.shape(font,buf,{'kern':True})
        if len(buf.glyph_positions)<2: empty+=1; continue
        adv=buf.glyph_positions[0].x_advance-font.get_glyph_h_advance(a)
        exp=pairs_dict.get((a,b),0); n+=1
        if adv!=exp:
            bad+=1
            if bad<5: print('MISMATCH',(a,b),adv,exp)
    print(f'{label}: pairs={len(pairs_dict)} lookups={m} single={single} gpos_bytes={len(gb)} checked={n} empty={empty} mismatches={bad}')
    os.unlink(path)
    return (bad,empty,n)
if __name__=='__main__':
    random.seed(20261217)  # I03: seed before pair generation
    _results=[]
    pd={}
    for _ in range(300): pd[(random.randint(1,60),random.randint(1,60))]=random.choice([-1000,-50,-1,1,25,300,32767,-32768])
    _results.append(run('small random',60,pd))
    G=20000
    pd={(1,b):random.choice([-300,-20,40,200]) for b in range(1,G+1)}
    _results.append(run('chunked: 1 first glyph x 20000 seconds',G,pd))
    pd={}
    for a in range(1,9000):
        pd[(a,random.randint(1,9000))]=random.choice([-300,-20,40,200])
    _results.append(run('chunked: 9000 first glyphs x 1',9000,pd))
    _bad=sum(r[0] for r in _results); _empty=sum(r[1] for r in _results); _n=sum(r[2] for r in _results)
    print(f'TOTAL checked={_n} empty={_empty} mismatches={_bad}')
    sys.exit(1 if (_bad or _empty or _n==0) else 0)  # I01
