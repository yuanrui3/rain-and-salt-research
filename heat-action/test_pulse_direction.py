"""Guard branch direction independently of symmetric expected costs."""
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
from pathlib import Path
from pulse_menu import simulate
from pulse_clock import bin_loss

ROOT = Path(__file__).resolve().parent


def check():
    mean = (ROOT/'PulseMean.md').read_text()
    clock = (ROOT/'PulseClock.md').read_text()
    assert 'The warm sequence occurs if q ≥ t.' in mean
    assert 'The warm sequence occurs for q ≥ t' in clock
    assert 'predicting warm in the first i bins and cold in the rest' in clock
    for n in range(1,12):
        for q in range(4*n+1):
            for i in range(n):
                warm_mass = sum(F(8*i+2*j+1,2)<=q for j in range(4))
                assert bin_loss(q,i,True)==4-warm_mass
                assert bin_loss(q,i,False)==warm_mass
    # Algebraic tie. The direct numerical routine deliberately excludes ties.
    assert [F(6343,8500)*(F(1800)-t)/3600>=0
            for t in (F(1799999,1000),F(1800),F(1800001,1000))]==[True,True,False]
    with localcontext() as ctx:
        ctx.prec = 55
        q = D(1800)
        early = tuple(simulate(q,q-D('.0005'),False))
        late = tuple(simulate(q,q+D('.0005'),True))
        assert len(early)==len(late)==541
        assert sum(x!=y for x,y in zip(early,late))==351
        assert sum(v for u,v in early)<sum(v for u,v in late)


if __name__=='__main__':
    check()
