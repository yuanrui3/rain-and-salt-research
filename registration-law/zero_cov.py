"""Construct uncorrelated joint registration laws from certified permutations."""
from fractions import Fraction as F
from calibrate import HERE,controls
from cells import envelopes


def starts():
    out = {}
    for line in (HERE/'results.txt').read_text().splitlines()[13:]:
        key,n,family,mode,_,_,cols = line.split()
        if key=='neural' and family=='any':
            assert n=='128'
            out[mode] = tuple(map(int,cols.split(',')))
    assert set(out)=={'low','high'}
    return out


def moment(p):
    n = len(p)
    return sum((2*i+1-n)*(2*j+1-n) for i,j in enumerate(p))


def mix(p,lo,hi,visit=None):
    n = len(p)
    assert sorted(p)==list(range(n)) and all(lo[i][j]==hi[i][j] for i,j in enumerate(p))
    if visit:
        visit(p)
    start = moment(p)
    if start==0:
        return 0,'initial',p,p,F(1)
    direction = -1 if start>0 else 1
    q = list(p)
    for k in range(256):
        best = 0
        for i,a in enumerate(q):
            for j in range(i+1,n):
                b = q[j]
                gain = direction*4*(j-i)*(a-b)
                if gain<=best or lo[i][b]!=hi[i][b] or lo[j][a]!=hi[j][a]:
                    continue
                if lo[i][a]+lo[j][b]==lo[i][b]+lo[j][a]:
                    best,u,v = gain,i,j
        if not best:
            break
        old = tuple(q)
        q[u],q[v] = q[v],q[u]
        if visit:
            visit(tuple(q))
        m = moment(q)
        assert m-moment(old)==direction*best
        if direction*m>=0:
            return k+1,'bracket',old,tuple(q),F(m,m-moment(old))
    return k+int(bool(best)),'fallback',p,tuple(n-1-j for j in p),F(1,2)


def report(check=None):
    fields,_,_ = controls()
    grids = envelopes(fields,128,-1)
    for key,p in starts().items():
        result = mix(p,*grids)
        k,kind,a,b,w = result
        n = len(a)
        assert w*moment(a)+(1-w)*moment(b)==0
        band = tuple(sum(w*g[i][a[i]]+(1-w)*g[i][b[i]] for i in range(n))/n for g in grids)
        print(key,k,kind,moment(p),moment(a),moment(b),w,*band)
        if check:
            check(fields,key,result,band)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    report()
