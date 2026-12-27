"""Minimum whole-pair removals at two gain endpoints and uniform checks."""
from itertools import combinations
from clip_delete import groups,bounds,direct,segments,F


def extremes(data,unit):
    mn,mx = [],[]
    for l,r,p in segments(data,unit//64,unit//60):
        lo,hi = bounds(l,r,p)
        mn.append(lo)
        mx.append(hi)
    return min(mn),max(mx)


def endpoint(data,unit,g):
    t = unit//g
    assert t*g==unit
    scores = [direct(block,t) for block in data]
    order = sorted(range(164),key=lambda i:(-scores[i],i))
    total = sum(scores)
    assert total>0
    for name,test in [('nonpositive',lambda v:v<=0),('negative',lambda v:v<0)]:
        left = total
        for k,i in enumerate(order[:-1],1):
            left -= scores[i]
            if test(left):
                break
        else:
            raise AssertionError('no witness')
        exclude = order[:k]
        kept = [row for j,block in enumerate(data) if j not in exclude for row in block]
        assert left==direct(kept,t)
        scale = (164-k)*256*unit**2
        print(g,name,k,*exclude,'difference %.12e'%(left/scale))
        if k<=2:
            losses = [total-sum(scores[j] for j in ids) for ids in combinations(range(164),k)]
            assert min(losses)==left
            print('counts',len(losses),sum(x<=0 for x in losses),sum(x<0 for x in losses))
        low,high = extremes(kept,unit)
        for value,x in (low,high):
            assert value==direct(kept,x)
        print('range','%.12e'%F(low[0],scale),'%.12e'%F(high[0],scale),
              'uniform-nonpositive',int(high[0]<=0))
        yield k


def certify(data,unit,count):
    # The individual maxima may occur at different ceilings. Their sum
    # overestimates how much those deletions could remove simultaneously.
    lo,hi = unit//64,unit//60
    whole = [row for block in data for row in block]
    streams = [iter(segments(block,lo,hi)) for block in data]
    current = [next(it) for it in streams]
    floors = []
    for l,r,p in segments(whole,lo,hi):
        for j,it in enumerate(streams):
            if current[j][1]==l:
                current[j] = next(it)
        assert all(a<=l<r<=b for a,b,_ in current)
        assert tuple(map(sum,zip(*(q for _,_,q in current))))==p
        minimum = bounds(l,r,p)[0][0]
        upper = sorted([bounds(l,r,q)[1][0] for _,_,q in current],reverse=True)
        floors.append(minimum-sum(max(0,x) for x in upper[:count]))
    return min(floors)


if __name__=='__main__':
    unit,data = groups()
    counts = [list(endpoint(data,unit,g)) for g in (60,64)]
    k = min(min(c) for c in counts)
    assert any(a==b==k for a,b in counts)
    floor = certify(data,unit,k-1)
    print('lower bound on sum through',k-1,'deletions','%.12e'%F(floor,unit**2))
    assert floor>0
