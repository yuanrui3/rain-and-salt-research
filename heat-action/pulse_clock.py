"""Expected timestamp mistakes with a quantized pulse clock."""
from fractions import Fraction as F
from itertools import combinations,product
from heapq import heapify,heappop,heappush
from math import inf
from pathlib import Path

WRONG = 351


def design(b,k):
    """Centers in clock-bin units, with the expected count under uniform times."""
    assert b>0 and k>0
    k = min(k,b+1)
    weight = [2]+[1]*(k-1)+[2]
    gaps = [0]+[1]*(k-1)+[0]
    heap = [(w*(2*g+1),i) for i,(g,w) in enumerate(zip(gaps,weight))]
    heapify(heap)
    for _ in range(b-k+1):
        cost,i = heappop(heap)
        gaps[i] += 1
        heappush(heap,(cost+2*weight[i],i))
    total = sum(w*g*g for w,g in zip(weight,gaps))
    points = [gaps[0]]
    for g in gaps[1:-1]:
        points.append(points[-1]+g)
    assert len(points)==k and points[-1]+gaps[-1]==b
    return points,F(WRONG*total,4*b*b)


def exact(b,k):
    centers,err = design(b,k)
    # Evaluate each triangle by its base and height in the unit square.
    area = F(0)
    start = F(0)
    for i,c in enumerate(centers):
        end = F(c+centers[i+1],2*b) if i+1<len(centers) else F(1)
        z = F(c,b)
        assert start<=z<=end
        area += ((z-start)**2+(end-z)**2)/2
        start = end
    assert err==WRONG*area
    return err


def dynamic(b):
    costs = [2*i*i for i in range(b+1)]
    for k in range(1,b+2):
        val = min(costs[i]+2*(b-i)**2 for i in range(k-1,b+1))
        assert F(WRONG*val,4*b*b)==exact(b,k)
        costs = [min((costs[j]+(i-j)**2 for j in range(i)),default=inf) for i in range(b+1)]


def bin_loss(q,i,warm):
    before = min(4,max(0,q-4*i))
    return 4-before if warm else before


def strings(b):
    # For each possible response pattern compute conditional errors on the
    # midpoints of half bins. Each error is in quarter-bin units.
    costs = []
    for pattern in product((False,True),repeat=b):
        row = []
        for q in range(1,4*b,2):
            loss = 0
            for i,warm in enumerate(pattern):
                loss += bin_loss(q,i,warm)
            row.append(loss)
        costs.append(row)
    for k in range(1,b+2):
        best = min(sum(map(min,zip(*subset))) for subset in combinations(costs,k))
        assert F(WRONG*best,8*b*b)==exact(b,k)


def least(b):
    if design(b,b+1)[1]>1:
        return None
    left,right = 0,b+1
    while right-left>1:
        mid = (left+right)//2
        if design(b,mid)[1]<=1:
            right = mid
        else:
            left = mid
    assert exact(b,right)<=1
    assert left==0 or exact(b,left)>1
    return right


def report():
    assert 'different 351' in Path(__file__).with_name('delayed-time.txt').read_text().splitlines()
    for b in range(1,33):
        dynamic(b)
        if b<=4:
            strings(b)
    print('bins K1 K88 KB KB+1 same-grid least')
    for b in (1,2,16,87,88,89,128,176,256,2000):
        print(b,*(exact(b,k) for k in (1,88,b,b+1)),F(WRONG,2*b),least(b))
    results = {b:exact(b,88) for b in range(1,257)}
    assert all(design(b,b+1)[1]==F(WRONG,4*b) for b in results)
    print('first any and K88',next(b for b in results if least(b) is not None),
          next(b for b in results if results[b]<=1))
    for name,pairs in [('next',[(b,b+1) for b in range(1,256)]),
                       ('double',[(b,2*b) for b in range(1,129)])]:
        rises = [(a,b) for a,b in pairs if results[a]<results[b]]
        print(name,'rises',len(rises),'of',len(pairs))
        if rises:
            a,b = rises[0]
            print('first',a,b,results[a],results[b])


if __name__=='__main__':
    report()
