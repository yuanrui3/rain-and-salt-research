"""Independent synthetic control for the published angular solver."""
from fractions import Fraction as F
from itertools import combinations
from decimal import localcontext
from shape import evaluate,CUTS,Root,weights,ZERO

assert __debug__
# At a fractional tolerance p the common corrected reading is 1-p². Necessity
# requires every signed coefficient to push its reading to that endpoint.
with localcontext() as ctx:
    ctx.prec=90
    for cut in CUTS:
        levels=[1+(-1 if i%2==0 else 1)*cut.a for i in range(7)]
        assert {y*(2-y) for y in levels}=={1-cut.a**2}
        scores=evaluate(levels)
        ns=[]
        for k in range(1,7):
            expected=[ids for ids in combinations(range(7),k+1)
                      if all(i%2==j%2 for j,i in enumerate(reversed(ids)))]
            assert scores[k]==(cut,expected)
            ns.append(len(expected))
        print(cut,ns)
    # Five equally spaced x nodes in the seven-position instrument.
    grid=(0,2,3,4,6)
    def curve(i):
        x=F(grid.index(i),2)
        return Root((1+x*x-x**3/8)/10)
    ans=[]
    for group in combinations(grid,4):
        terms=[a*curve(i) for i,a in zip(group,weights(group))]
        num=-sum(terms,ZERO)
        assert num==Root(F(1,80))
        v=num/sum(map(abs,terms),ZERO)
        assert v.b==0
        ans.append((v.a,group))
    strongest=max(ans)
    windows=max(ans[0],ans[-1])
    assert strongest==(F(1,70),(0,2,4,6))
    assert windows[0]==F(3,421)<F(1,100)<strongest[0]
    print('complete',strongest,'consecutive',windows)
    coef=weights((0,1,3))
    terms=[a*Root(F(t)) for a,t in zip(coef,[1,2,2])]
    value=-sum(terms,ZERO)/sum(map(abs,terms),ZERO)
    assert value==Root(F(3,61),F(8,61))
    print('irrational',value)
