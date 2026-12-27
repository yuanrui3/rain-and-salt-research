"""Independent binomial sums, dependent-group checks and threshold probes."""
from fractions import Fraction as F
from itertools import product
from math import comb
from io import StringIO
from contextlib import redirect_stdout
from pathlib import Path
import shift_clusters as c


def pmf(n,p):
    a,d = p.numerator,p.denominator
    return [F(comb(n,k)*a**k*(d-a)**(n-k),d**n) for k in range(n+1)]


def tiny():
    # Each row is a distribution over two readings. All have expected mean 1/2.
    groups = [((0,0),(1,1)),((0,1),(1,0)),((0,0),(0,1),(1,0),(1,1))]
    for pattern in product(groups,repeat=3):
        sums = [sum(F(sum(row),2) for row in draw) for draw in product(*pattern)]
        for hinge in range(3):
            empirical = sum(max(F(0),v-hinge) for v in sums)/len(sums)
            bound = sum(max(0,j-hinge)*p for j,p in enumerate(pmf(3,F(1,2))))
            assert empirical<=bound


def check():
    for (name,p,alt,k,cut,naive,single),target in zip(c.rules(),('no','yes'),strict=True):
        null = pmf(32,p)
        choices = [sum(max(0,j-i)*v for j,v in enumerate(null)) for i in range(32)]
        assert k==min(range(32),key=lambda i:i+40*choices[i])
        assert F(cut-1,8)<k+40*choices[k]<=F(cut,8)
        assert F(cut,8)>k
        for q in (p,alt):
            small,large = pmf(32,q),pmf(256,q)
            expected = [sum(small[(naive+7)//8:]),sum(small[single:]),
                        sum(small[(cut+7)//8:]),sum(large[naive:]),sum(large[cut:])]
            assert expected==c.cases(q,cut,naive,single)
            assert expected[1]==expected[2] and 0<expected[4]<expected[3]
            if q==p:
                assert expected[0]>F(1,40)>=max(expected[1:])
                assert expected[1]+small[single-1]>F(1,40)
                assert expected[3]+large[naive-1]>F(1,40)
        for number in (cut-1,cut):
            labels = [target]*number+['uncertain']*(256-number)
            grouped = [labels[j:j+8] for j in range(0,256,8)]
            assert c.decide(grouped)==(name if number==cut else 'unresolved')
    for invalid in ([],[['yes']*7]*32,[['unknown']*8]*32):
        try:
            c.decide(invalid)
        except ValueError:
            continue
        raise AssertionError('invalid group')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    tiny()
    check()
    out = StringIO()
    with redirect_stdout(out):
        c.report()
    print(out.getvalue(),end='')
    assert out.getvalue() in Path(__file__).with_name('ShiftClusters.md').read_text()
