"""An exact adversarial test of a specified weather-order decoder."""
from fractions import Fraction as F
from itertools import product
from math import prod
from pathlib import Path
import runpy


def intersect(box,y,r):
    return tuple((max(lo,v-r),min(hi,v+r)) for (lo,hi),v in zip(box,y,strict=True))


def volume(box):
    return prod(max(0,hi-lo+1) for lo,hi in box)


def score(x,centers):
    return min(max(abs(v-c) for v,c in zip(x,y,strict=True)) for y in centers)


def margin(x,own,other):
    return score(x,other)-score(x,own)


def span(box,y):
    bounds = [(max(0,lo-v,v-hi),max(hi-v,v-lo)) for (lo,hi),v in zip(box,y,strict=True)]
    return max(l for l,h in bounds),max(h for l,h in bounds)


def witness(box,own,t):
    # Which correct-order templates already differ by at least t
    # in one of the coordinates assigned so far?
    paths = {0:()}
    for i,(lo,hi) in enumerate(box):
        choices = {}
        for v in range(lo,hi+1):
            hit = sum(1<<j for j,z in enumerate(own) if abs(v-z[i])>=t)
            choices.setdefault(hit,v)
        nxt = {}
        for mask,prefix in paths.items():
            for hit,v in choices.items():
                nxt.setdefault(mask|hit,prefix+(v,))
        paths = nxt
    return paths.get((1<<len(own))-1)


def minimum(box,own,other):
    best = None
    for y in other:
        low,high = span(box,y)
        for r in range(low,high+1):
            allowed = intersect(box,y,r)
            limit = min(span(allowed,z)[1] for z in own)
            if best is not None and r-limit>=best[0]:
                continue
            for t in range(limit,-1,-1):
                x = witness(allowed,own,t)
                if x is not None:
                    v = margin(x,own,other)
                    assert v<=r-t
                    if best is None or v<best[0]:
                        best = v,x
                    break
    return best


def count_outside(box,own,d):
    # Number of integer vectors outside the union of closed own-template balls.
    total = 0
    for mask in range(1<<len(own)):
        rect = box
        for j,y in enumerate(own):
            if mask>>j&1:
                rect = intersect(rect,y,d)
        total += (-1)**mask.bit_count()*volume(rect)
    assert 0<=total<=volume(box)
    return total


def oracle(box,own,other):
    # Is there a site vector with opposing score minus own score <= m?
    def possible(m):
        high = min(max(max(abs(a-v),abs(b-v)) for (a,b),v in zip(box,z))
                   for z in own)
        for r in range(high+m+1):
            for y in other:
                limited = intersect(box,y,r)
                if volume(limited) and count_outside(limited,own,r-m-1):
                    return True
        return False
    l,h = -256,255
    while h-l>1:
        mid = (l+h)//2
        if possible(mid):
            h = mid
        else:
            l = mid
    return h


def overlap(box,other):
    return all(a<=d and c<=b for (a,b),(c,d) in zip(box,other,strict=True))


def controls():
    def brute(box,u,v):
        values = product(*(range(a,b+1) for a,b in box))
        actual = min(margin(x,u,v) for x in values)
        found,x = minimum(box,u,v)
        assert found==actual==oracle(box,u,v)==margin(x,u,v)
        return found,x
    points = list(product(range(3),repeat=2))
    for i,j in product(range(9),repeat=2):
        u = [points[i],points[(i+1)%9],points[(i+2)%9]]
        v = [points[j],points[j],points[(j+4)%9]]
        for box in [((0,2),(0,2)),((1,1),(1,2)),((0,1),(1,1))]:
            brute(box,u,v)
    assert brute(((0,4),),[(0,),(4,)],[(2,)])==(-2,(2,))
    assert brute(((1,1),),[(1,)],[(1,)])[0]==0
    left,right = ((0,6),(0,0)),((5,9),(1,1))
    assert not overlap(left,right) and brute(left,[(3,0)],[(7,1)])[0]<0


def quant(x):
    assert 0<x<1
    return int(255*x+F(1,2))


def make(row):
    p = tuple(map(F,row.ravel().tolist()))
    intervals = tuple((v*F(99,100),v*F(101,100)) for v in p)
    box = tuple((quant(a),quant(b)) for a,b in intervals)
    return tuple(map(quant,p)),box,intervals


def category(v):
    return 0 if v>0 else 1 if v==0 else 2


def measure(panel,n):
    data = {(h,s,m):make(panel[h,2*s+m,:,:n]) for h,s,m in product(range(2),range(3),range(2))}
    for (h,s,m),(center,box,intervals) in data.items():
        common = [any(overlap(box,d[1]) for (k,j,f),d in data.items()
                      if h!=k and (both or f==m)) for both in (False,True)]
        for bank in range(2):
            own,opp = [[data[k,j,bank][0] for j in range(3)] for k in (h,1-h)]
            nominal = margin(center,own,opp)
            worst,x = minimum(box,own,opp)
            assert worst==oracle(box,own,opp)<=nominal
            assert worst==margin(x,own,opp)
            for (a,b),c in zip(intervals,x,strict=True):
                z = max(a,F(2*c-1,510))
                assert a<=z<=b and quant(z)==c
            yield m,bank,h,s,nominal,worst,*common


def main():
    from ring_phase import build
    study = runpy.run_path(str(Path(__file__).resolve().parents[1]/'acquisition/study.py'))
    model = study['load_model']()
    rime = study['observations']()[:,0,:]
    data = [build(study,model,rime,i) for i in range(16)]
    prior = {}
    print('lamps actual bank nominal_C_T_W worst_C_T_W all_correct_instances min first overlap_same overlap_either')
    for n in (4,5):
        groups = {(m,b):{} for m,b in product(range(2),repeat=2)}
        for i,panel in enumerate(data):
            for m,b,h,s,*row in measure(panel,n):
                groups[m,b][i,h,s] = row
        for (m,b),rows in groups.items():
            assert len(rows)==96
            freq = [sum(category(v[j])==k for v in rows.values())
                    for j in (0,1) for k in range(3)]
            safe = sum(all(v[1]>0 for key,v in rows.items() if key[0]==i) for i in range(16))
            key = min(rows,key=lambda k:rows[k][1])
            print(n,'RN'[m],'RN'[b],*freq,safe,rows[key][1],'/'.join(map(str,key)),
                  *[sum(v[j] for v in rows.values()) for j in (2,3)])
        for m in range(2):
            u,v = groups[m,m],groups[m,1-m]
            print(n,'same_to_other','RN'[m],*[sum(category(u[k][1])==i and
                category(v[k][1])==j for k in u) for i,j in product(range(3),repeat=2)])
        if prior:
            for (m,b),rows in groups.items():
                diffs = [v[1]-prior[m,b][key][1] for key,v in rows.items()]
                print('fifth','RN'[m],'RN'[b],*[sum(category(x)==j for x in diffs) for j in range(3)])
        prior = groups


if __name__=='__main__':
    controls()
    main()
