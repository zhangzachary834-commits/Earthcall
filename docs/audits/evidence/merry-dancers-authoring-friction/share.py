"""share.py <in dir> <out dir>: the same WGSL, with every subexpression a statement repeats worked out once, in a `let` just before it.
Text only: no operation is changed or dropped. A probe for docs/audits/MERRY_DANCERS_AUTHORING_FRICTION_2026-12-31.md, not a proposed implementation."""
import re,sys,pathlib
CALL=re.compile(r'(?:[A-Za-z_]\w*(?:<[\w<>, ]*>)?)$'); KEY={'if','for','while','switch','return','fn','else','let','var'}
PH=re.compile('\x01(\\d+)\x02')
def share(expr,k):
    """expr -> (lets, expr)"""
    ids={}; texts=[]; out=[[]]; starts=[]
    for tok in re.split(r'([()])',expr):
        if tok=='(':
            cur=out[-1]; m=CALL.search(cur[-1]) if cur and '\x02' not in cur[-1][-1:] and cur[-1] else None
            fn=m.group(0) if m and m.group(0) not in KEY else ''
            if fn: cur[-1]=cur[-1][:-len(fn)]
            starts.append(fn); out.append([''])
        elif tok==')':
            inner=''.join(out.pop()); fn=starts.pop(); t=fn+'('+inner+')'
            if t not in ids: ids[t]=len(texts); texts.append(t)
            out[-1].append(f'\x01{ids[t]}\x02'); out[-1].append('')
        else: out[-1].append(tok)
    top=''.join(out[0]); refs=[0]*len(texts)
    for t in texts+[top]:
        for m in PH.finditer(t): refs[int(m.group(1))]+=1
    size=[0]*len(texts); val=[None]*len(texts); lets=[]
    fill=lambda t:PH.sub(lambda m:val[int(m.group(1))],t)
    for j,t in enumerate(texts):
        e=fill(t); work=len(PH.findall(t))>0 or len(re.findall(r' [-+*/] ',t))>0 or not t.startswith('(')
        if refs[j]>1 and work and len(e)>24 and not re.match(r'^(u|inst|params?)\b',t):
            nm=f'sh{k[0]}'; k[0]+=1; lets.append(f'let {nm} = {e};'); val[j]=nm
        else: val[j]=e
    return lets,fill(top)
def statements(code):
    """(start,end) of the expression of each long statement, and where a let may go before it"""
    for m in re.finditer(r'(?m)(?<=[;{}\n])([ \t]*)(return |let \w+(?:: ?[\w<>]+)? = |var \w+(?:: ?[\w<>]+)? = |[\w.]+ [-+*]?= |if (?=\())',code): yield m
def whole(code):
    out=[]; at=0; k=[0]; did=0
    for m in statements(code):
        if m.start()<at: continue
        s=m.end(); isif=m.group(2).startswith('if'); d=0; e=s
        while e<len(code):
            c=code[e]
            if c=='(' : d+=1
            elif c==')':
                d-=1
                if isif and d==0: e+=1; break
                if d<0: break
            elif c in ';{}' and d==0: break
            e+=1
        x=code[s:e]
        if len(x)<200 or (not isif and code[e:e+1]!=';') or '//' in x: continue
        before=code[max(0,m.start()-8):m.start()+len(m.group(1))].rstrip()
        if before.endswith('else'): continue
        if isif: lets,y=share(x[1:-1],k); y='('+y+')'
        else: lets,y=share(x,k)
        if not lets: continue
        did+=len(lets); out.append(code[at:m.start()]); out.append('\n'+m.group(1)+('\n'+m.group(1)).join(lets)+'\n'+m.group(1)+m.group(2)+y); at=e
    out.append(code[at:]); return ''.join(out),did
if __name__=='__main__':
    a,b=map(pathlib.Path,sys.argv[1:3]); b.mkdir(exist_ok=True)
    noise=lambda c:len(re.findall(r'(?i)\w*(?:perlin|noise)\w*\(',c))
    for f in sorted(a.glob('*.wgsl')):
        c=f.read_text(); y,did=whole(c)
        if did: (b/f.name).write_text(y); print(f'{f.stem} {len(c)/1000:8.0f} KB -> {len(y)/1000:6.0f} KB  {did:5d} named once   noise calls written {noise(c)} -> {noise(y)}')
