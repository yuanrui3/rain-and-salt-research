"""Exact counts for a constructed scalar response and three actions."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations_with_replacement
from math import comb


def score(x):
    return 10-abs(x-7)


def action(k,n):
    return (2*k>n)-(2*k<n)


def histogram_counts(row):
    # Prefix entries give the mass strictly below the index.
    prefix=[0]*12
    for x in row:
        prefix[x+1]+=1
    for j in range(11):
        prefix[j+1]+=prefix[j]
    for t in range(11):
        # |x-7| < 10-t, intersected with the input grid.
        first=max(0,t-2)
        stop=min(11,17-t)
        yield prefix[stop]-prefix[first] if first<stop else 0


def check(n):
    vectors={}
    outcomes={}
    middles={}
    total=0
    for row in combinations_with_replacement(range(11),n):
        total+=1
        values=sorted(map(score,row))
        hist=Counter(values)
        key=tuple(hist[i] for i in range(3,11))
        counts=tuple(sum(v>t for v in values) for t in range(11))
        assert counts==tuple(histogram_counts(row))
        assert counts==tuple(sum(key[max(0,t-2):]) for t in range(11))
        assert vectors.setdefault(key,counts)==counts
        assert tuple(counts[t-1]-counts[t] for t in range(3,11))==key
        left,right=values[(n-1)//2],values[n//2]
        decisions=tuple(action(k,n) for k in counts)
        assert decisions==tuple(1 if t<left else -1 if t>=right else 0 for t in range(11))
        assert outcomes.setdefault(decisions,(left,right))==(left,right)
        assert middles.setdefault((left,right),decisions)==decisions
    assert total==comb(10+n,n)
    assert len(vectors)==len(set(vectors.values()))==comb(7+n,n)
    assert len(outcomes)==len(middles)==(8 if n%2 else comb(9,2))
    print(n,total,len(vectors),len(set(vectors.values())),len(outcomes))


def example():
    rows=[[0]+[4]*20+[9]*5+[10],[0]*3+[5]*21+[10]*3]
    def mean(a):return F(sum(a),len(a))
    gains=[]
    for row in rows:
        m=mean(row)
        assert (m,mean([(x-m)**2 for x in row]),min(row),max(row))==(5,F(50,9),0,10)
        k=sum(score(x)>7 for x in row)
        assert k==tuple(histogram_counts(row))[7]
        gains.append(F(2*k,len(row))-1)
        print('event count and A payoff',k,gains[-1])
    print('full, shared, plug-in',mean(list(map(abs,gains))),abs(mean(gains)),
          (1 if score(m)>7 else -1)*mean(gains))
    for pairs in (((0,0),(7,7)),((0,7),(7,0))):
        print('paired event probability',mean([score(x)+score(y)>13 for x,y in pairs]))


if __name__=='__main__':
    assert __debug__
    example()
    for size in (5,6):
        check(size)
