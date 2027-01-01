"""Direct exact scores of a synthetic menu. No study code or fitted predictions."""
from fractions import Fraction as F
from collections import Counter


def score(truth,candidate):
    # In order, negative single, negative split, positive single, positive split.
    def cell(y,p):
        ref=(F(1,16),F(1,16),y,y)
        pred=(F(1,16),F(1,16),y,p)
        e=tuple(a-b for a,b in zip(pred,ref))
        endpoint=sum(x*x for x in e)/4
        contrast=((e[2]-e[0])**2+(e[3]-e[1])**2)/2
        repeat=((pred[1]-pred[0])**2+(pred[3]-pred[2])**2)/2
        modes=tuple((sum(x*k for x,k in zip(e,pattern))/4)**2 for pattern in
                    ((1,1,1,1),(-1,-1,1,1),(-1,1,-1,1),(1,-1,-1,1)))
        assert sum(modes)==endpoint
        assert 4*(modes[1]+modes[3])==contrast
        assert 4*(modes[2]+modes[3])==repeat
        return endpoint,contrast,repeat,modes,sum(map(abs,e))/4
    assert len(truth)==len(candidate)==3
    return Counter(cell(y,p) for y,p in zip(truth,candidate))


def choose(truth,pred):
    best=max(pred)
    if best<=F(1,2):
        return None,F(0)
    assert pred.count(best)==1
    i=pred.index(best)
    return i,2*truth[i]-1


def check():
    q,x,y=(tuple(F(v,16) for v in row) for row in ((12,2,7),(11,7,3),(7,3,11)))
    assert sorted(x)==sorted(y) and sum(x)==sum(y)==sum(q)
    assert score(q,x)==score(q,y)
    assert score(q,x)==Counter((e*e/4,e*e/2,e*e/2,(e*e/16,)*4,e/4)
                               for e in map(lambda k:F(k,16),(1,4,5)))
    assert choose(q,x)==choose(q,q)==(0,F(1,2))
    assert choose(q,y)==(2,F(-1,8))
    assert choose(q,q)[1]-choose(q,y)[1]==F(5,8)
    low=(F(1,16),)*3
    assert choose(low,low)==(None,0)
    rotated=q[1:]+q[:1]
    assert choose(rotated,y)==(2,F(1,2)) and score(rotated,y)==score(q,x)
    assert [abs(a-b) for a,b in zip(q,x)]!=[abs(a-b) for a,b in zip(q,y)]
    # The expectation of (predicted probability - Bernoulli observation)^2
    # includes an irreducible term at each site.
    def brier(p):
        return sum(t*(1-a)**2+(1-t)*a*a for t,a in zip(q,p))/3
    assert brier(x)==brier(y)==brier(q)+F(7,128)
    print('PASS equal joint loss, excess Brier',brier(x)-brier(q),'absolute Brier',brier(x),
          'chosen reference utilities',choose(q,x)[1],choose(q,y)[1])


if __name__=='__main__':
    assert __debug__
    check()
