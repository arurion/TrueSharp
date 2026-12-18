# Reference lexer+parser for TrueSharp per spec section 2 / 4 EBNF (+ '>>' splitting rule of 4.x)
import re
KW=set("advance asm bool break cast compose compute const continue default displacement else exceptions false fn for fpgm frames glyph if in inject_bytecode_glitch int interval kerning lsb metrics pair ppem prep px return rsb select stab stepping tape tokens true unsafe val var when while funits".split())
class SynErr(Exception): pass
OPS=['<<=','>>=','<<','>>','<=','>=','==','!=','&&','||','+=','-=','*=','/=','%=','&=','|=','^=','=>','->','..']
SING=set('{}()[];,.:<>=+-*/%&|^!~@')
def lex(s):
    i=0;n=len(s);out=[]
    if s.startswith('\ufeff'): i=1
    while i<n:
        c=s[i]
        if c in ' \t\n\r': i+=1; continue
        if s.startswith('//',i):
            j=s.find('\n',i); i=n if j<0 else j; continue
        if s.startswith('/*',i):
            j=s.find('*/',i+2)
            if j<0: raise SynErr('TH034')
            i=j+2; continue
        m=re.match(r'[A-Za-z_][A-Za-z0-9_]*',s[i:])
        if m:
            w=m.group(); out.append(('kw' if w in KW else 'id',w)); i+=len(w); continue
        m=re.match(r'0x[0-9a-fA-F]+|[0-9]+',s[i:])
        if m:
            num=m.group(); j=i+len(num); hexa=num.startswith('0x')
            def unit_at(k):
                for u in ('px','funits','frames'):
                    if s.startswith('.'+u,k) and not re.match(r'[A-Za-z0-9_]',s[k+1+len(u):k+2+len(u)] or ' '):
                        return u
                return None
            if s.startswith('..',j): out.append(('int',num)); i=j; continue
            u=unit_at(j)
            if u: out.append((u+'lit',num)); i=j+1+len(u); continue
            if s.startswith('.',j) and re.match(r'[0-9]',s[j+1:j+2] or ' '):
                if hexa: raise SynErr('TH001 hex fraction')
                m2=re.match(r'\.([0-9]+)',s[j:]); k=j+len(m2.group())
                u=unit_at(k)
                if u=='px': out.append(('pxlit',num+m2.group())); i=k+3; continue
                raise SynErr('TH029')
            out.append(('int',num)); i=j; continue
        if c=='"':
            j=i+1
            while j<n and s[j]!='"':
                if s[j] in '\n\r': raise SynErr('TH001 newline in string')
                if s[j]=='\\':
                    m=re.match(r'\\(u\{[0-9a-fA-F]{1,6}\}|[nt"\\])',s[j:])
                    if not m: raise SynErr('TH001 bad escape')
                    j+=len(m.group())
                else: j+=1
            if j>=n: raise SynErr('TH001 unterminated string')
            out.append(('str',s[i:j+1])); i=j+1; continue
        for op in OPS:
            if s.startswith(op,i): out.append(('op',op)); i+=len(op); break
        else:
            if c in SING: out.append(('op',c)); i+=1
            else: raise SynErr('TH001 bad char %r'%c)
    out.append(('eof',''))
    return out
ASSIGN={'=','+=','-=','*=','/=','%=','&=','|=','^=','<<=','>>='}
class P:
    def __init__(s,toks): s.t=toks;s.i=0;s.nogt=0
    def pk(s,k=0): return s.t[min(s.i+k,len(s.t)-1)]
    def nx(s): x=s.t[s.i]; s.i+=1; return x
    def is_(s,v,k=0): x=s.pk(k); return x[1]==v and x[0] in ('op','kw','id')
    def eat(s,v):
        if s.is_(v): return s.nx()
        raise SynErr('expected %r got %r at %d'%(v,s.pk()[1],s.i))
    def ident(s):
        x=s.pk()
        if x[0]=='id': return s.nx()
        raise SynErr('expected identifier got %r'%(x,))
    def accept(s,v):
        if s.is_(v): s.nx(); return True
        return False
    def eat_gt(s):
        x=s.pk()
        if x==('op','>'): s.nx(); return
        if x==('op','>>'): s.t[s.i]=('op','>'); return      # split: consume first '>', leave second
        if x==('op','>='): s.t[s.i]=('op','='); return
        if x==('op','>>='): s.t[s.i]=('op','>='); return
        raise SynErr("expected '>' got %r"%(x,))
    # ---- types
    def type_name(s):
        x=s.pk()
        if x[1] in ('int','bool','funits','px','frames') and x[0]=='kw': s.nx(); return 'T'
        if x==('kw','tape'):
            s.nx()
            if s.is_('<'):
                s.nx(); s.type_name(); s.eat(','); s.nogt+=1; s.expr(); s.nogt-=1; s.eat_gt()
            return 'T'
        if x[0]=='id': s.nx(); return 'T'
        raise SynErr('type expected got %r'%(x,))
    # ---- expressions (precedence climbing as per EBNF levels)
    LEVELS=[['||'],['&&'],['|'],['^'],['&'],['==','!='],['<','<=','>','>='],['<<','>>'],['+','-'],['*','/','%']]
    def expr(s,lv=0):
        if lv==len(s.LEVELS): return s.unary()
        l=s.expr(lv+1)
        while True:
            x=s.pk()
            if x[0]=='op' and x[1] in s.LEVELS[lv]:
                if s.nogt>0 and x[1] in ('>','>>','>=','>>='): break
                s.nx(); s.expr(lv+1); l=('bin',)
            else: break
        return l
    def unary(s):
        x=s.pk()
        if x[0]=='op' and x[1] in '+-!~' and len(x[1])==1: s.nx(); s.unary(); return ('un',)
        if x==('kw','cast'):
            s.nx(); s.eat('<'); s.type_name(); s.eat_gt(); s.eat('('); sv=s.nogt; s.nogt=0; s.expr(); s.nogt=sv; s.eat(')'); return ('cast',)
        return s.postfix()
    def postfix(s):
        e=s.primary()
        while True:
            if s.is_('.') and s.pk(1)[0]=='id': s.nx(); s.nx(); e=('post',)
            elif s.is_('['):
                s.nx(); sv=s.nogt; s.nogt=0; s.expr(); s.nogt=sv; s.eat(']'); e=('post',)
            elif s.is_('('):
                s.nx(); sv=s.nogt; s.nogt=0
                if not s.is_(')'):
                    s.expr()
                    while s.accept(','): s.expr()
                s.nogt=sv; s.eat(')'); e=('post',)
            else: break
        return e
    def primary(s):
        x=s.pk()
        if x[0] in ('int','funitslit','frameslit','pxlit'): s.nx(); return ('lit',)
        if x[0]=='kw' and x[1] in ('true','false','ppem'): s.nx(); return ('lit',)
        if x[0]=='id': s.nx(); return ('id',)
        if x==('op','('):
            s.nx(); sv=s.nogt; s.nogt=0; s.expr(); s.nogt=sv; s.eat(')'); return ('paren',)
        raise SynErr('primary expected got %r'%(x,))
    # ---- statements
    def block(s):
        s.eat('{')
        while not s.is_('}'): s.member('compute')
        s.eat('}')
    def var_decl_nosemi(s):
        s.nx(); s.ident()
        if s.accept(':'): s.type_name()
        s.eat('='); s.expr()
    def assign_or_expr_stmt(s,semi=True):
        e=s.expr()
        if s.pk()[0]=='op' and s.pk()[1] in ASSIGN:
            if e[0] not in ('id','post'): raise SynErr('bad assignment target')
            s.nx(); s.expr()
        if semi: s.eat(';')
    def member(s,ctx):
        x=s.pk()
        k=x[1]
        if k in ('var','val') and x[0]=='kw': s.var_decl_nosemi(); s.eat(';'); return
        if k=='tape' and x[0]=='kw' and s.is_('<',1):
            s.nx(); s.eat('<'); s.type_name(); s.eat(','); s.nogt+=1; s.expr(); s.nogt-=1; s.eat_gt(); s.ident(); s.eat(';'); return
        if k=='compose' and x[0]=='kw':
            if ctx!='glyph': raise SynErr('compose only in glyph')
            s.nx(); s.eat('(')
            while True:
                if s.pk()[0]!='str': raise SynErr('string expected')
                s.nx()
                if s.accept('@'): s.eat('('); s.expr(); s.eat(','); s.expr(); s.eat(')')
                if not s.accept(','): break
            s.eat(')'); s.eat(';'); return
        if k=='compute' and x[0]=='kw':
            if ctx!='glyph': raise SynErr('compute only in glyph')
            s.nx(); s.block(); return
        if k=='when' and x[0]=='kw': s.when(); return
        if k=='stab' and x[0]=='kw': s.stab(); return
        if k=='asm' and x[0]=='kw': s.asm(); return
        if k=='unsafe' and x[0]=='kw': s.unsafe(); return
        if ctx=='glyph':
            s.assign_or_expr_stmt(); return
        # compute-level statements
        if k=='if' and x[0]=='kw': s.if_stmt(); return
        if k=='while' and x[0]=='kw': s.nx(); s.eat('('); s.expr(); s.eat(')'); s.block(); return
        if k=='for' and x[0]=='kw':
            s.nx(); s.eat('(')
            if not s.is_(';'):
                if s.pk()[1] in ('var','val') and s.pk()[0]=='kw': s.var_decl_nosemi()
                else: s.assign_or_expr_stmt(semi=False)
            s.eat(';')
            if not s.is_(';'): s.expr()
            s.eat(';')
            if not s.is_(')'): s.assign_or_expr_stmt(semi=False)
            s.eat(')'); s.block(); return
        if k=='break' and x[0]=='kw': s.nx(); s.eat(';'); return
        if k=='continue' and x[0]=='kw': s.nx(); s.eat(';'); return
        if k=='return' and x[0]=='kw':
            s.nx()
            if not s.is_(';'): s.expr()
            s.eat(';'); return
        s.assign_or_expr_stmt()
    def if_stmt(s):
        s.nx(); s.eat('('); s.expr(); s.eat(')'); s.block()
        if s.accept('else'):
            if s.is_('if'): s.if_stmt()
            else: s.block()
    def when(s):
        s.nx(); s.eat('('); s.eat('ppem'); s.eat(')'); s.eat('{')
        while not s.is_('}'):
            if s.accept('in'):
                if s.pk()[0]!='int': raise SynErr('int expected')
                s.nx(); s.eat('..')
                if s.pk()[0]!='int': raise SynErr('int expected')
                s.nx()
            elif s.pk()[0]=='op' and s.pk()[1] in ('<','<=','>','>=','=='):
                s.nx()
                if s.pk()[0]!='int': raise SynErr('int expected')
                s.nx()
            else: raise SynErr('match range expected got %r'%(s.pk(),))
            s.eat('=>')
            if s.is_('{'):
                s.nx()
                while not s.is_('}'): s.postfix(); s.eat(';')
                s.eat('}')
            else: s.postfix()
            s.accept(',')
        s.eat('}')
    def stab(s):
        s.nx(); s.eat('{')
        while not s.is_('}'):
            x=s.pk()
            if x==('kw','interval') or x==('kw','inject_bytecode_glitch'): s.nx(); s.eat('='); s.expr(); s.eat(';')
            elif x==('kw','select'): s.nx(); s.eat('='); s.ident(); s.eat(';')
            elif x==('kw','stepping'): s.nx(); s.eat('='); s.ident(); s.eat(';')
            elif x==('kw','displacement'):
                s.nx(); s.eat('{')
                while not s.is_('}'):
                    if s.accept('default'): s.eat('='); s.expr(); s.eat(';')
                    elif s.accept('exceptions'):
                        s.eat('='); s.eat('{')
                        if not s.is_('}'):
                            s.postfix(); s.eat('=>'); s.expr()
                            while s.accept(','):
                                if s.is_('}'): break
                                s.postfix(); s.eat('=>'); s.expr()
                        s.eat('}'); s.eat(';')
                    else: raise SynErr('disp property expected got %r'%(s.pk(),))
                s.eat('}')
            else: raise SynErr('stab property expected got %r'%(x,))
        s.eat('}')
    def asm(s):
        s.nx(); s.eat('{')
        while not s.is_('}'):
            s.ident() if s.pk()[0]=='id' else (_ for _ in ()).throw(SynErr('asm mnemonic expected'))
            if s.accept('['):
                if s.pk()[0]=='int': s.nx()
                s.eat(']')
            if s.pk()[0] in ('int',) or s.is_('-'):
                while True:
                    s.accept('-')
                    if s.pk()[0]!='int': raise SynErr('asm int arg expected')
                    s.nx()
                    if not s.accept(','): break
            s.eat(';')
        s.eat('}')
    def unsafe(s):
        s.nx()
        if s.accept('('):
            s.ident()
            while s.is_(',') or s.is_('|'): s.nx(); s.ident()
            s.eat(')')
        s.eat('{')
        while not s.is_('}'): s.member('compute')
        s.eat('}')
    # ---- top level
    def program(s):
        while s.pk()[0]!='eof': s.top()
    def top(s):
        x=s.pk()
        if x==('kw','tokens'):
            s.nx(); s.eat('{')
            while not s.is_('}'):
                if s.pk()[1] not in ('val','const'): raise SynErr('val/const expected')
                s.nx(); s.ident(); s.eat('='); s.expr(); s.eat(';')
            s.eat('}'); return
        if x==('kw','metrics'):
            s.nx(); s.eat('('); s.nx() if s.pk()[0]=='str' else (_ for _ in ()).throw(SynErr('string')); s.eat(')'); s.eat('{')
            while not s.is_('}'):
                if s.pk()[1] not in ('advance','lsb','rsb'): raise SynErr('metric property expected')
                s.nx(); s.eat('='); s.expr(); s.eat(';')
            s.eat('}'); return
        if x==('kw','kerning'):
            s.nx(); s.eat('{')
            while not s.is_('}'):
                s.eat('pair'); s.eat('('); s.nx(); s.eat(','); s.nx(); s.eat(')'); s.eat('=>'); s.expr(); s.eat(';')
            s.eat('}'); return
        if x==('op','['):
            s.nx()
            if s.is_('Render'):
                s.nx(); s.eat('(')
                while True:
                    s.ident(); s.eat('='); s.primary(); 
                    if not s.accept(','): break
                s.eat(')'); s.eat(']'); return
            if s.is_('PreserveNativeOutlines'): s.nx(); s.eat(']'); s.glyph(); return
            raise SynErr('unknown attribute')
        if x==('kw','prep'): s.nx(); s.eat('{'); 
        if x==('kw','prep'):
            while not s.is_('}'): s.member('compute')
            s.eat('}'); return
        if x==('kw','fpgm'):
            s.nx(); s.eat('{')
            while not s.is_('}'):
                s.eat('fn'); s.ident(); s.eat('(')
                if not s.is_(')'):
                    while True:
                        s.ident(); s.eat(':'); s.type_name()
                        if not s.accept(','): break
                s.eat(')')
                if s.accept('->'): s.type_name()
                s.block()
            s.eat('}'); return
        s.glyph()
    def glyph(s):
        if s.is_('unsafe'):
            s.nx()
            if s.accept('('):
                s.ident()
                while s.is_(',') or s.is_('|'): s.nx(); s.ident()
                s.eat(')')
        s.eat('glyph'); s.eat('('); 
        if s.pk()[0]!='str': raise SynErr('string expected')
        s.nx(); s.eat(')'); s.eat('{')
        while not s.is_('}'): s.member('glyph')
        s.eat('}')
def parse(src,entry='program'):
    p=P(lex(src))
    if entry=='program': p.program()
    elif entry=='glyphbody':
        while p.pk()[0]!='eof': p.member('glyph')
    elif entry=='computebody':
        while p.pk()[0]!='eof': p.member('compute')
    elif entry=='expr': p.expr()
    else: raise ValueError
    if p.pk()[0]!='eof': raise SynErr('trailing %r'%(p.pk(),))
    return True
