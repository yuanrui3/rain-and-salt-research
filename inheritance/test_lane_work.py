"""Rebuild costs and count each occupied group on every iteration."""
from itertools import permutations
from pathlib import Path
import numpy as np
import lane_work as lw


def charge(order,cost,w):
    return w*sum(len({j//w for j,i in enumerate(order) if cost[i]>level})
                 for level in range(max(cost)))


def check():
    for costs in ([0,1,3,1,4],[3,3,3,0],[0,0,0],[1,1,2,2,3]):
        ids = range(len(costs))
        for w in range(1,7):
            exact = min(charge(p,costs,w) for p in permutations(ids))
            assert lw.price(np.array(costs),w,np.array(costs))==exact
    rows = lw.batches()
    result = lw.compute(rows)
    expected = {k:[0,0] for k in result}
    for duration,base,product,z,event in rows:
        costs = [[],[]]
        for (h,_),e in zip(z,event,strict=True):
            t = int(e[2])
            a = float(lw.fp.fs.rates(e[None,:])[0][0])
            n = 0
            remain = t
            while remain>0:
                n += 1
                remain -= 1800
            costs[0].append(n)
            costs[1].append(1 if n>1 and h<0 and h+a*t/3600<0 else n)
        assert costs==[base.tolist(),product.tolist()]
        assert np.array_equal(duration,event[:,2])
        for (width,scheme),totals in expected.items():
            for k,c in enumerate(costs):
                key = dict(input=[0]*164,duration=duration,updates=c)[scheme]
                ids = sorted(range(164),key=lambda i:(-key[i],i))
                totals[k] += charge(ids,c,width)
    assert set(result)=={(w,s) for w in [8,16,32,64] for s in ['input','duration','updates']}
    article = Path(__file__).with_name('LaneWork.md').read_text().splitlines()
    for (w,s),(a,b) in result.items():
        assert expected[w,s]==[a,b]
        assert article.count(f'| {w} | {s} | {a} | {b} | {a-b} | {(a-b)/3280:.4f} |')==1
    lw.report(result)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
