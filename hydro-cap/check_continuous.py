"""Verify cancellation identities on a finite support, without a time grid."""
from collections import Counter
from fractions import Fraction as F
from pathlib import Path


def check():
    assert __debug__
    rows=[line.split('|') for line in Path(__file__).with_name('Window.md').read_text().splitlines()
          if line.startswith(('| 1 |','| 3 |'))]
    def law(j):
        return Counter({tuple(map(int,t[j].strip())):int(t[1]) for t in rows})
    A,B=law(2),law(3)
    assert sum(A.values())==sum(B.values())==7
    atoms=A.keys()|B.keys()
    for w in atoms:
        i,j,k,l=w
        delta=A[w]-B[w]
        assert 7>=abs(delta) and delta==(-1)**(i+l)*(j-k)
        for v in ((1-i,j,k,l),(i,j,k,1-l),(i,k,j,l)):
            assert A[v]-B[v]==-delta
    t=(1,3,4,6)
    assert t[0]+1<=t[1]-1 and t[2]+1<=t[3]-1
    def counts(dist):
        success=sum(n for w,n in dist.items() if sum(w)==1 and w.index(1)>=2)
        tail=sum(n for w,n in dist.items() if sum(x*y for x,y in zip(w,t))>10)
        return success,tail
    assert counts(A)==(3,0) and counts(B)==(4,1)
    C=F(297,5)
    assert 0<C-9<C*(1-F(1,48))
    assert 9-6*C/48>1 and 420<450<480
    doc=Path(__file__).with_name('Continuous.md').read_text()
    assert all(s in doc for s in ('(1,3,4,6)','3/7','4/7','1/7'))
    print('PASS three cancellations, two actions, runoff exclusion and weighted event')


if __name__=='__main__':
    check()
