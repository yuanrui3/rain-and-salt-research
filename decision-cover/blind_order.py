"""Exact information costs for two equally represented storm directions."""
from fractions import Fraction as F
from itertools import product

BITS=tuple(product((0,1),repeat=2))
WEIGHTS=(F(1,4),F(1,2),F(3,4))


def account(y,p):
    """Per issue within a three-weight block. Both arguments are bit pairs."""
    assert y in BITS and p in BITS
    diff=y[0]-y[1]
    other=p[0]-p[1]
    if diff:
        label='aligned' if other==diff else 'reversed' if other else 'collapsed'
        units=diff*other
    elif other:
        label='split success' if sum(y) else 'split failure'
        units=-4 if sum(y) else -2
    else:
        label='unchanged' if y==p else 'flipped'
        units=0 if y==p else -6
    level=F((sum(y)-sum(p))**2,4)
    contrast=F((diff-other)**2,24)
    floor=F(abs(diff),6)
    bfloor=F(abs(diff),24)
    return label,dict(mixed=abs(diff),floor=floor,bfloor=bfloor,
                      regret=floor-F(units,6),gain=F(units,6),
                      level=level,contrast=contrast,brier=level+contrast,
                      bgain=bfloor-level-contrast)


def direct(y,p):
    """Independently score realized outcomes, without using the decomposition."""
    regret=brier=F(0)
    for a in WEIGHTS:
        w=(a,1-a)
        mean=lambda z:sum(i*j for i,j in zip(w,z))
        q,r=mean(y),mean(p)
        for mass,observed in zip(w,y):
            regret+=mass*(2*observed-1)*((q>F(1,2))-(r>F(1,2)))
            brier+=mass*((r-observed)**2-(q-observed)**2)
    return regret/3,brier/3


def ranges(options,preds):
    """Two repeated blocks share one truth. Return sums over both."""
    assert len(preds)==2
    rows=[]
    for truth in product(*options):
        a,b=[account(truth,p)[1] for p in preds]
        rows.append({k:a[k]+b[k] for k in a})
    return {k:(min(r[k] for r in rows),max(r[k] for r in rows)) for k in rows[0]}


def hand():
    assert __debug__
    seen=set()
    for y,p in product(BITS,repeat=2):
        tag,row=account(y,p)
        seen.add(tag)
        r,b=direct(y,p)
        assert (r,b)==(row['regret'],row['brier'])
        assert account(y[::-1],p[::-1])==(tag,row)
        assert row['gain']==row['floor']-r and row['bgain']==row['bfloor']-b
        avg=F(sum(y),2)
        assert direct(y,(avg,avg))==(row['floor'],row['bfloor'])
        constant=[direct(y,(i,i)) for i in (0,1)]
        assert min(x for x,_ in constant)==row['floor']
        assert min(x for _,x in constant)==7*row['bfloor']
    assert len(seen)==7
    levels=[F(i,4) for i in range(5)]
    for y in BITS:
        for p in product(levels,repeat=2):
            d0,d1=(x-z for x,z in zip(y,p))
            r,b=direct(y,p)
            assert b==(d0+d1)**2/4+(d0-d1)**2/24
            if p[0]==p[1]:
                assert r>=F(abs(y[0]-y[1]),6)
                assert b>=F(abs(y[0]-y[1]),24)
    # Unknown forward, known reverse failure. Always-home regret varies,
    # yet the gain over the oracle is identically zero.
    r=ranges(((0,1),(0,)),[(0,0)]*2)
    assert r['regret']==r['floor']==(0,F(1,3)) and r['gain']==(0,0)
    # Independent truth assignments would overstate uncertainty.
    r=ranges(((0,1),(0,1)),[(0,1),(1,0)])
    assert r['gain']==(F(-4,3),0)
    assert direct((1,0),(0,1))==(F(1,3),F(1,6))
    assert direct((1,0),(0,0))==(F(1,6),F(7,24))
    assert 4*account((1,0),(1,0))[1]['gain']+account((1,1),(1,0))[1]['gain']==0
    print('PASS 16 binary comparisons, 100 probability pairs by truth, constant floor and shared ambiguity')


if __name__=='__main__':
    hand()
