"""Verify alternative targets by original shading, subset DP and small exhaustive cases."""
from coupled_audit_switch_fixture import stored
from itertools import product
from io import StringIO
from contextlib import redirect_stdout
from fractions import Fraction as F
from coupled_audit_switch import main,scores,envelope,HERE,ROOT,np
import run

def minima(pairs):
    best=[0]
    for a,b in pairs:
        stay=[z+a for z in best]
        change=[z+b for z in best]
        best=[stay[0]]+[min(x,y) for x,y in zip(stay[1:],change[:-1],strict=True)]+[change[-1]]
    return best

def check(pairs,prev,margin,chosen):
    best=minima(pairs)
    k=next((i for i,v in enumerate(best) if v<0),None)
    assert chosen==sorted(set(chosen)) and set(chosen)<=set(range(len(pairs)))
    assert sum(p[i in chosen] for i,p in enumerate(pairs))==margin
    assert prev==(best[k-1] if k else None)
    if k is None:
        assert margin==min(best)
    else:
        assert len(chosen)==k and margin==best[k]

def fixtures():
    for n in (1,2,3,4):
        for p in product([(1,0),(1,-1),(-1,2),(0,0),(2,1)],repeat=n):
            best=minima(p)
            brute=[min(sum(a[x] for a,x in zip(p,z,strict=True)) for z in product(range(2),repeat=n)
                       if sum(z)==k) for k in range(n+1)]
            assert best==brute
            check(p,*envelope(p))

def independently(data,split):
    mask=data['split']==split
    weights=run.load_model()
    def state(key):
        return data[key][mask,1:].reshape(128,2,2)
    def loss(z,y):
        err=z-y
        return abs(err[:,:,1]-err[:,:,0]).mean(axis=1)
    targets=['finer','fine']
    yield 'scalar',np.stack([loss(state('stream'),state(y))-loss(state('coarse'),state(y))
                             for y in targets],axis=1)[:,:,None]
    def field(key,mode):
        return run.surface(state(key).repeat(4,axis=0),np.arange(512),mode,weights)
    for mode in ('reference','neural'):
        a,b=field('stream',mode),field('coarse',mode)
        gap=[]
        for key in targets:
            t=field(key,'reference')
            gap.append((run.errors(a,t)[:,3]-run.errors(b,t)[:,3]).reshape(128,4))
        yield mode,np.stack(gap,axis=1)

def close(row,values):
    np.testing.assert_allclose([float(x) for x in row],[float(x) for x in values],atol=1e-12,rtol=0)

def verify(split,mode,grid,lines):
    n,_,m=grid.shape
    rows=[[[F(float(x)) for x in v] for v in r] for r in grid]
    def read(tag):
        line=next(lines).split()
        assert line[:3]==[split,mode,tag]
        return line[3:]
    home=[[v[i%m] for v in r] for i,r in enumerate(rows)]
    direction=1 if sum(r[0] for r in home)>0 else -1
    for j,tag in enumerate(('2s','10s')):
        line=read(tag)
        close(line,[sum(r[j] for r in home)/n]+[sum(f(r[j]) for r in rows)/n for f in (min,max)])
        if mode!='scalar' and j==0:
            key=split+(' D ' if mode=='reference' else ' N ')
            prior,=[r.split()[2:] for r in (HERE/'coupled-audit-transfer.txt').read_text().splitlines()
                    if r.startswith(key)]
            assert line==prior
    close(read('mixed'),[sum(f(f(a),f(b)) for a,b in rows)/n for f in (min,max)])
    for tag in ('fixed','some','every'):
        count,prev,last,ids=read(tag)
        chosen=[] if ids=='-' else list(map(int,ids.split(',')))
        if tag=='fixed':
            p=[[direction*x for x in r] for r in home]
        else:
            op=min if tag=='some' else max
            p=[[op(direction*x for x in v) for v in r] for r in rows]
        curve=minima(p)
        k=next((i for i,v in enumerate(curve) if v<0),None)
        assert count==('none' if k is None else str(k))
        margin=curve[k] if k is not None else min(curve)
        check(p,curve[k-1] if k else None,margin,chosen)
        close([last],[margin/n])
        if k:
            close([prev],[curve[k-1]/n])
        else:
            assert prev=='-'

assert __debug__
fixtures()
with redirect_stdout(StringIO()) as buf:
    main()
assert buf.getvalue()==(HERE/'coupled-audit-switch.txt').read_text()
lines=iter(buf.getvalue().splitlines())
with np.load(ROOT/'dynamics/predictions.npz',allow_pickle=False) as raw:
    data=dict(raw)
for split,start in [('test',512),('longer',640)]:
    matrices=stored(start)
    for key,v in scores(data,start).items():
        np.testing.assert_allclose(v,matrices[key],atol=1e-12,rtol=0)
    for mode,grid in independently(data,split):
        np.testing.assert_allclose(grid,matrices[mode],atol=1e-12,rtol=0)
        verify(split,mode,matrices[mode],lines)
assert next(lines,None) is None
