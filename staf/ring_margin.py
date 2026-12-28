"""One-code robust separation under bounded ambiguity in the reported gain."""
from fractions import Fraction as F
from math import lcm
from itertools import product
from pathlib import Path
import runpy
from ring_phase import build
from ring_reference import shared
from ring_codes import FREE,L,U

ROOT = Path(__file__).resolve().parent
LO,HI = FREE
RATIOS = [F(1),F(201,200),F(101,100),F(51,50)]
M = 255


def vertices(r):
    assert 1<=r<=HI/LO
    pts = [(LO,LO),(LO,LO*r),(HI/r,HI),(HI,HI),(HI,HI/r),(LO*r,LO)]
    # Multiply through by one common denominator.
    rows = [(g*L*M,h*U*M) for g,h in pts]
    d = lcm(*(x.denominator for row in rows for x in row))
    return [(int(a*d),int(b*d),d) for a,b in rows]


TESTS = [(r,vertices(r)) for r in RATIOS]


def certificate(x,y):
    a,b = max(x,y),min(x,y)
    bound = (a*L-1/(M*LO))/(b*U)
    d = max(a.denominator,b.denominator)
    i,j = int(d*a),int(d*b)
    assert d*a==i and d*b==j
    for r,rows in TESTS:
        allowed = min(g*i-h*j-k*d for g,h,k in rows)>=0
        assert (bound>=r)==allowed
    return bound


def summarize(rows,n):
    def coord(i):
        return '%d.%d'%divmod(i,n)
    worst = min(rows,key=lambda k:max(rows[k]))
    top = max(rows[worst])
    fixed = [min(col) for col in zip(*rows.values())]
    best = max(fixed)
    j = fixed.index(best)
    low = min(rows,key=lambda k:rows[k][j])
    assert best<=top
    def tag(t):
        return 'full' if t>=HI/LO else '%.8f'%t
    print(tag(top),'/'.join(map(str,worst)),coord(rows[worst].index(top)),
          tag(best),'/'.join(map(str,low)),coord(j))
    return top,best


def main():
    study = runpy.run_path(str(ROOT.parent/'acquisition/study.py'))
    model = study['load_model']()
    rime = study['observations']()[:,0,:]
    data = [build(study,model,rime,i) for i in range(16)]
    print('lamps instance matches uncertified pair_bound limiting_pair coord fixed_bound limiting_pair coord')
    previous = {}
    for n in (4,5):
        allrows = {}
        limits = []
        for i,panel in enumerate(data):
            a,b = [[tuple(map(F,row[:,:n].ravel().tolist())) for row in family]
                   for family in panel]
            rows = {}
            matches = 0
            for j,k in product(range(6),repeat=2):
                row = [certificate(x,y) for x,y in zip(a[j],b[k],strict=True)]
                can = shared(a[j],b[k],M) is not None
                assert not can or max(row)<1
                matches += can
                rows[i,j,k] = row
                if n==5:
                    assert previous[i,j,k]==[x for t,x in enumerate(row) if t%5!=4]
            assert i!=0 or matches==0
            allrows.update(rows)
            print(n,i,matches,sum(max(v)<1 for v in rows.values()),end=' ')
            limits.append(summarize(rows,n))
        assert len(allrows)==576
        print(n,'global - -',end=' ')
        top,best = summarize(allrows,n)
        assert top==min(a for a,b in limits) and best<=min(b for a,b in limits)
        for r in RATIOS:
            print(n,'ratio',r,'instances pair/fixed',sum(a>=r for a,b in limits),
                  sum(b>=r for a,b in limits),'pairs',sum(max(v)>=r for v in allrows.values()))
        previous = allrows


if __name__=='__main__':
    main()
