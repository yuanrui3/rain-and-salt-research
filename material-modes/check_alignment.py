"""Check the cancellation account from the original matched material scores."""
from fractions import Fraction as F
from pathlib import Path
from itertools import product


ROOT = Path(__file__).parent
ERR = F(1,10**15)


def ratio(c,d):
    if c==0:
        return None
    return 1-d/(2*c)


def test():
    # Swapping schedules is a permutation of each population.
    for n in range(2,7):
        for one in (False,True):
            quads = {(x,y,u,v) for x,y,u,v in product(range(n),repeat=4)
                     if x+v==y+u and (not one or abs(x-u)==1)}
            assert {(u,v,x,y) for x,y,u,v in quads}==quads
            if n>4:
                continue
            for f in product([-1,0,1],repeat=n):
                e = [(f[y]-f[x],f[v]-f[u]) for x,y,u,v in quads]
                p = sum(x*x for x,y in e)
                q = sum(y*y for x,y in e)
                s = sum(x*y for x,y in e)
                d = sum((x-y)**2 for x,y in e)
                assert p==q and d==p+q-2*s
                assert ratio(F(p),F(d))==(F(s,p) if p else None)
    for b in [-1,0,1]:
        assert ratio(F(1),F(2-2*b))==b
    # Collinear nonzero arrays of unequal length have cosine 1 anyway.
    assert ratio(F(5,2),F(1))!=1


def test_reflection():
    # Directly enumerate both subsets on small invented scalar fields.
    for n in range(2,7):
        full = [(x,y,u,v) for x,y,u,v in product(range(n),repeat=4) if x+v==y+u]
        one = [q for q in full if abs(q[0]-q[2])==1]
        for r in product((-1,0,1),repeat=n):
            numerator = sum((r[y]-r[x])*(r[v]-r[u]) for x,y,u,v in full)
            tail = 0
            total = 0
            for i in range(n-1):
                tail += r[-1-i]-r[i]
                total += tail*tail
            assert numerator==2*total
            assert (numerator==0)==(r==r[::-1])
            increments = [b-a for a,b in zip(r,r[1:])]
            drift = sum((r[v]-r[u]-r[y]+r[x])**2 for x,y,u,v in one)
            assert drift==4*((n-1)*sum(x*x for x in increments)-sum(increments)**2)
            if r==(0,1,0):
                assert 2*sum((r[y]-r[x])*(r[v]-r[u]) for x,y,u,v in one)==-len(one)


def check(raw):
    records = [line.split() for line in raw.splitlines()]
    note = (ROOT/'Alignment.md').read_text()
    for pop,channel in product(('all','one'),('normal','roughness')):
        terms = []
        for method in ('neural','lookup'):
            row, = [r for r in records if r[:3]==[pop,channel,method]]
            level,h,s,i,e,c,d = map(F,row[3:])
            assert min(h,i,c,d)>ERR
            g = c-d/2
            assert abs(g-4*(h-i))<=ERR
            r = ratio(c,d)
            limits = [ratio(c-ERR,d+ERR),ratio(c+ERR,d-ERR)]
            assert -1<=limits[0]<=r<=limits[1]<=1
            assert limits[0]<=(h-i)/(h+i)<=limits[1]

            terms.append((c,g,d,r,limits))
        n,t = terms
        left,right = 2*(t[0]-n[0]),-2*(t[1]-n[1])
        assert left+right==t[2]-n[2]
        assert min(abs(left),abs(right),abs(t[2]-n[2]))>10*ERR
        name = 'All' if pop=='all' else 'One-code'
        row, = [line for line in note.splitlines() if line.startswith('| '+name+' | '+channel.capitalize()+' |')]
        cells = [cell.strip().replace('−','-') for cell in row.split('|')[3:-1]]
        assert len(cells)==5
        for text,term in zip(cells[:2],terms,strict=True):
            assert all(abs(F(text)-v)<F(5,10**6) for v in term[-1])
        # 2 delta C moves by at most 4 eps, -2 delta G by 6 eps.
        for text,x,k in zip(cells[2:],[left,right,left+right],[4,6,2],strict=True):
            assert abs(F(text)-x*10**9)+k*ERR*10**9<F(5,10000)
        assert left<0<right and ((left+right>0)==(channel=='normal'))
        if pop=='one' and channel=='normal':
            assert all(t[-1][0]>F(999,1000) for t in terms)
            assert min(abs(left),abs(right))>F(450,10**9)
        assert t[-1][1]<n[-1][0] or t[-1][0]>n[-1][1]


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    test()
    test_reflection()
    check((ROOT/'results.txt').read_text())
    print('PASS alignment identities and four rows with rounding tolerance')
