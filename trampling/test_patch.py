"""Direct loss updates against a mixture argument for arbitrary exponents."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path

from patch import HISTORIES,CLOCKS,average,channels,decompose
from visits import replay


def check():
    batch,spaced = (channels(HISTORIES[k]) for k in ('batch','spaced'))
    assert batch==((1,1),(F(1,2),F(1,4)))
    assert spaced==((F(59,62),F(115,124)),(F(55,62),F(103,124)))
    page = Path(__file__).with_name('Patch.md').read_text()
    for title,sites in (('Batch',batch),('Spaced',spaced)):
        assert decompose(sites)[:3]==(F(17,18),F(11,12),F(2,81))
        values = sites[0]+sites[1]+decompose(sites)[:2]
        assert '| '+title+' | '+' | '.join(map(str,values))+' |' in page
    assert decompose(batch)[3]==0
    assert decompose(spaced)[3]==F(70,2883)
    assert decompose(spaced)[4]==F(32,77841)
    assert decompose(batch)[5]-decompose(spaced)[5]==F(70,2883)
    # Changing the weights alone removes the cancellation.
    equal = (F(1,2),F(1,2))
    assert decompose(batch,equal)[0]!=decompose(spaced,equal)[0]
    cases = 0
    for p,r,k in product((F(1,4),F(1,2),F(2,3),F(7,8)),
                         (F(1,5),F(1,2),F(4,5),F(1)),range(1,9)):
        # Total pre-recovery contribution of passes 1 and 2 at A,
        # versus contribution of passes 4 and 5 after recovery at B.
        mass_a = p**3*(1-p*p)
        mass_b = 1-p*p
        w = mass_b/(mass_a+mass_b)
        weights = w,1-w
        clocks = tuple(tuple(r if t==F(1,2) else F(1) for t in c) for c in CLOCKS)
        expected = (1-p**5)*(w+(1-w)*r**k)
        for history in HISTORIES.values():
            signals = [replay(history,c,p,k) for c in clocks]
            assert average(signals,weights)==expected
            # One shared recovery, another pass, then a second recovery.
            future = [replay(history+(5,),c+(F(3,5),F(4,5)),p,k) for c in clocks]
            assert average(future,weights)==((1-p)+p*expected*F(3,5)**k)*F(4,5)**k
        cases+=1
    assert cases==128
    print('PASS exact collision, unequal and equal weights, 128 continuations')


if __name__=='__main__':
    check()
