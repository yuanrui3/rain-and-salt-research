"""Independent affine support enumeration. Keep the test to short invented profiles."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from redistribution import affine,clipped

R=F(50,51)
CAP=F(297,5)


def oracle(x,y,hours,domain):
    # Build all affine upper supports of each post-recharge stock.
    supports=[(F(x),F(0))]
    terms=[]
    const=F(y+x)
    slope=F(0)
    for i,(p,a,r) in enumerate(hours):
        known=[(r*CAP,F(0))]
        for c,m in supports:
            known.extend(((r*(c+p),r*(m+a)),(r*(c+10),r*m)))
        supports=known
        const+=p
        slope+=a
        k=1/r-int(i+1<len(hours))
        if k:
            terms.append([(k*c,k*m) for c,m in supports])
    # All soil supports must be >=50. Each selection of one support per
    # prefix gives a separate necessary upper bound on runoff.
    half=[(c-50,m) for c,m in supports]
    for seq in product(*terms):
        half.append((5-const+sum(c for c,m in seq),sum(m for c,m in seq)-slope))
    low,high=map(F,domain)
    for c,m in half:
        if m>0:low=max(low,-c/m)
        if m<0:high=min(high,-c/m)
        if not m and c<0:return ()
    return () if low>high else ((low,high),)


def run():
    assert __debug__
    profiles=[
      (((10,-1),(0,1)),(0,10)),
      (((10,-1),(10,1)),(-10,10)),
      (((5,1),(5,-1),(6,0)),(-5,5)),
      (((10,1),(8,-2),(3,1)),(-3,4)),
      (((5,0),(9,1),(10,0)),(-4,6)),
      (((8,-1),(4,2)),(0,0))]
    tests=empty=single=wide=peak=0
    for (profile,domain),x,y,var in product(profiles,(36,42,55),(0,5),(0,1)):
        hours=[(F(p),F(a),(F(1),R,F(9,10))[i] if var else R)
               for i,(p,a) in enumerate(profile)]
        result,knots=affine(x,y,hours,domain)
        assert result==oracle(x,y,hours,domain)==clipped(x,y,hours,domain)
        tests+=1
        peak=max(peak,len(knots))
        if not result:empty+=1
        elif result[0][0]==result[0][1]:single+=1
        else:wide+=1
    assert affine(42,5,[(10,-1,R),(0,1,R)],(0,10))[0]==((1,10),)
    assert affine(36,5,[(10,-1,R),(10,1,R)],(-10,10))[0]==((0,0),)
    signed=((0,-1,R),(2,0,R),(0,1,R))
    try:affine(42,0,signed,(-10,10))
    except ValueError:pass
    else:raise AssertionError('negative raw rain accepted')
    answer=clipped(42,0,signed,(-10,10))
    assert answer==((-10,-F(22551,2500)),(F(7517,867),10))
    left=oracle(42,0,[(0,-1,R),(2,0,R),(0,0,R)],(-10,0))
    right=oracle(42,0,[(0,0,R),(2,0,R),(0,1,R)],(0,10))
    assert answer==left+right
    print('PASS',tests,'affine profiles, empty',empty,'singletons',single,'positive lengths',wide,'peak knots',peak)
    print('PASS two clipped components, negative raw refusal and both hand witnesses')


if __name__=='__main__':
    run()
