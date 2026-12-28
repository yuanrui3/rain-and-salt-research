"""Verify lower and upper limits on the minimum raw record length."""
from bisect import bisect_left
from fractions import Fraction as F
from pathlib import Path
from rank_time import panels
from rank_budget import data_for
from rank_budget_check import possible,reject
from rank_gain_check import byte,cut
from rank_frontier import births


def conflict(x,y,g):
    value = 0
    for p,(a,b) in enumerate(zip(x,y,strict=True)):
        if byte(g*max(a[0],b[0]))>byte(g*min(a[1],b[1])):
            value |= 1<<p
    return value


def bound(raw,birth,points,radius,down,target):
    available = [m for m,(key,ij) in birth.items() if key<=(radius,down)]
    certified = set()
    for m in sorted(available,key=lambda x:(x.bit_count(),x)):
        if any(n&m==n for n in certified):
            continue
        (d,lower),(i,j) = birth[m]
        if lower:
            threshold = 1-d
            prev = points[bisect_left(points,threshold)-1]
            gain = (threshold+max(prev,1-radius))/2
            if d==radius:
                assert down
                gain = (threshold+prev)/2
                # This constraint must persist arbitrarily near the open cut.
                for x in (raw[0,i],raw[1,j]):
                    for a,b in x:
                        for v in (a,b):
                            assert cut(v,byte(v*gain)+1)>=threshold
        else:
            gain = 1+d
        assert abs(1-gain)<=radius or (down and d==radius)
        assert conflict(raw[0,i],raw[1,j],gain)==m
        certified.add(m)
    if target is None:
        assert 0 in certified
    else:
        assert reject(certified,target-1)
    return len(certified)


def main():
    raw = data_for(panels())
    birth,points = births(raw)
    lines = Path(__file__).with_name('rank-frontier.txt').read_text().splitlines()
    previous = None
    for line in lines[1:]:
        radius,ppm,start,n,*ids = line.split()
        d = F(radius)
        down = start=='after'
        target = int(n) if n!='impossible' else None
        count = bound(raw,birth,points,d,down,target)
        if previous is not None:
            first = possible(raw,1-d,1+d)(previous,True)
            if down:
                assert first is None
                threshold = 1-d
                mid = (threshold+points[bisect_left(points,threshold)-1])/2
                assert possible(raw,mid,mid)(previous) is not None
            else:
                assert first is not None and first[0]==1+d
        if target is not None:
            previous = tuple(map(int,ids))
            assert len(set(previous))==target
        print(ppm,start,n,'verified_constraints',count)


if __name__=='__main__':
    main()
