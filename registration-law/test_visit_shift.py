"""Enumerate four-cell couplings and rebuild the three archival area intervals."""
from fractions import Fraction as F
from itertools import permutations,product,combinations
from pathlib import Path
from contextlib import redirect_stdout
from io import StringIO
import visit_shift as a


def tiny():
    for x,y in product(product((0,1),repeat=4),repeat=2):
        def rate(p):
            return F(sum(x[i]*y[j] for i,j in enumerate(p)),4)
        pairs = {(F(sum(i!=j for i,j in enumerate(p)),4),rate(p)) for p in permutations(range(4))}
        for d in (*a.BUDGETS,F(3,8),F(7,8)):
            choices = [v for cost,v in pairs if cost<=d]
            for (i,v),(j,w) in combinations(sorted(pairs),2):
                if i<d<j:
                    choices.append(((j-d)*v+(d-i)*w)/(j-i))
            args = F(sum(x),4),F(sum(y),4),rate(range(4)),d
            assert a.extremes(*args)==(min(choices),max(choices))
            assert a.enclose(*[(v,v) for v in args[:3]],d)==((min(choices),)*2,(max(choices),)*2)


def audit(root):
    records = [s.split() for s in (root/'shared-shift/results.txt').read_text().splitlines()]
    bins = {r[1]:int(r[2]) for r in records if len(r)==3 and r[0]=='12'}
    assert sum(bins.values())==4**13
    for name,areas in a.archive(root).items():
        target = '-' if name=='neural' else '+'
        for indices,bounds in zip(((0,1),(2,3),range(4)),areas,strict=True):
            certain = possible = 0
            for pattern,count in bins.items():
                hits = {pattern[i] for i in indices}
                certain += count*(hits=={target})
                possible += count*(hits<={target,'?'})
            assert (F(certain,4**13),F(possible,4**13))==bounds


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    tiny()
    assert a.decision((F(1,10),F(2,10)))=='yes'
    assert a.decision((F(0),F(1,10)))=='open'
    assert a.decision((F(0),F(9,100)))=='no'
    root = Path(__file__).resolve().parents[1]
    audit(root)
    out = StringIO()
    with redirect_stdout(out):
        a.report(root)
    print(out.getvalue(),end='')
    assert out.getvalue() in Path(__file__).with_name('VisitShift.md').read_text()
