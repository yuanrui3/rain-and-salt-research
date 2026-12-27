"""Least mass moved to tie two fixed weighted RMS scores."""
from fractions import Fraction as F
import fold_mass as folds
import influence


def groups(labels):
    return [[i for i,x in enumerate(labels) if x==g] for g in sorted(set(labels))]


def solve(d,labels):
    """Return a closest tie, final marginal gain and strict reversal feasibility."""
    if not d or len(d)!=len(labels):
        raise ValueError('one label per coefficient')
    unit = F(1,len(d))
    q = [unit]*len(d)
    if sum(d)==0:
        return q,F(0),False
    sign = 1 if sum(d)>0 else -1
    left = abs(sum(d))*unit
    steps = []
    for block in groups(labels):
        order = sorted(block,key=lambda i:sign*d[i])
        for j in range(len(order)//2):
            src,dst = order[-1-j],order[j]
            gain = sign*(d[src]-d[dst])
            if gain>0:
                steps.append((gain,src,dst))
    available = sum(gain for gain,_,_ in steps)*unit
    strict = available>left
    for gain,src,dst in sorted(steps,reverse=True):
        amount = min(unit,left/gain)
        q[src] -= amount
        q[dst] += amount
        left -= amount*gain
        if left==0:
            return q,gain,strict
    return None,None,False


def check(d,labels,solution):
    """Capacity fill for feasibility and a separable upper bound on improvement."""
    q,slope,strict = solution
    n = len(d)
    unit = F(1,n)
    base = [unit]*n
    if not sum(d):
        assert q==base and not strict and slope==0
        return F(0)
    signed = list(d) if sum(d)>0 else [-v for v in d]
    blocks = groups(labels)
    minimum = F(0)
    for block in blocks:
        values = sorted(signed[i] for i in block)
        # Fill each lowest-cost bin with two units until the block is exhausted.
        minimum += sum(values[j//2] for j in range(len(values)))*unit
    assert strict==(minimum<0)
    assert (q is None)==(minimum>0)
    if q is None:
        return None
    assert slope>0 and len(q)==n and min(q)>=0 and max(q)<=2*unit
    assert sum(q)==1 and folds.dot(q,d)==0
    distance = folds.tv(base,q)
    bound = slope*distance
    for block in blocks:
        assert sum(q[i] for i in block)==len(block)*unit
        half = slope/2
        ends = sorted(signed[i]+s*half for i in block for s in (-1,1))
        center = ends[len(block)-1]
        bound += unit*sum(max(0,abs(signed[i]-center)-half) for i in block)
    assert bound == sum(signed)*unit
    return distance


def compare():
    labels,scores,images = influence.predictions()
    labels = tuple(map(int,labels))
    values = influence.collect(scores,images)
    blocks = groups(labels)
    assert tuple(map(len,blocks))==folds.COUNTS
    for name,printed in folds.data():
        a,b = [[F(float(x)) for x in values[model,name]] for model in ('main','both')]
        d = [y-x for x,y in zip(a,b,strict=True)]
        full = [sum(d[i] for i in block)/len(block) for block in blocks]
        p = folds.ORIGINAL
        old = folds.tv(p,folds.nearest(p,printed))
        new = folds.tv(p,folds.nearest(p,full))
        estimates = []
        for keys in (labels,(0,)*len(labels)):
            result = solve(d,keys)
            distance = check(d,keys,result)
            if distance is not None:
                assert folds.dot(result[0],a)==folds.dot(result[0],b)
            estimates.append((distance,result[2]))
        yield name,old,new,estimates


def report():
    for name,old,new,estimates in compare():
        print(name,f'{float(new):.8f}',f'{float(new-old):+.4e}',
              *(('unavailable' if dist is None else f'{float(dist):.10f}')+
                (' yes' if strict else ' no') for dist,strict in estimates))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    report()
