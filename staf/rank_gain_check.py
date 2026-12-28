"""Independent inversion of the byte rounding cells, without sweeping global events."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import numpy as np
from rank_time import panels,TIMES

P = (3,4,6,21,40,41,53)
L,U = F(999,1000),F(1001,1000)
NAMES = ('central','common','independent')


def byte(x):
    return (510*x.numerator+x.denominator)//(2*x.denominator)


def cut(slope,value):
    return F(2*value-1,510)/slope


def merge(cells):
    out = []
    for a,b in sorted(cells):
        if a>=b:
            continue
        if out and out[-1][1]>=a:
            out[-1] = out[-1][0],max(out[-1][1],b)
        else:
            out.append((a,b))
    return out


def invert(X,Y):
    # The two predictions can share v if the larger lower endpoint
    # rounds at most to v and the smaller upper endpoint at least to v.
    intervals = [(L,U)]
    for (a,b),(c,d) in zip(X,Y,strict=True):
        lo,hi = max(a,c),min(b,d)
        possible = [(cut(hi,v),cut(lo,v+1)) for v in range(byte(L*lo),byte(U*hi)+1)]
        intervals = merge((max(l,s),min(r,t)) for l,r in intervals for s,t in possible)
        if not intervals:
            break
    return intervals


def toy():
    # One reading is always code 60. The other leaves that code at g=0.9995.
    limit = F(1999,2000)
    x = F(60,255)
    y = F(121,510)/limit
    assert byte(x*limit)==60 and byte(y*limit)==61
    assert invert([(x,x)],[(y,y)])==[(L,limit)]
    assert byte(y*(limit-F(1,10**12)))==60
    assert not merge([(limit,limit)])
    assert merge([(L,limit),(limit,U)])==[(L,U)]


def screen(data,lo,hi):
    boxes = np.empty(data.shape,dtype=np.int16)
    for idx in np.ndindex(data.shape):
        boxes[idx] = byte(data[idx]*(lo,hi)[idx[-1]])
    for a,b in product(range(5),repeat=2):
        x,y = boxes[a,0],boxes[b,1]
        possible = np.minimum(x[:,None,:,1],y[:,:,1])>=np.maximum(x[:,None,:,0],y[:,:,0])
        for i,j in np.argwhere(possible.all(axis=-1)):
            yield TIMES[a],TIMES[b],int(i),int(j)


def scope(row):
    a,b = row[:2]
    return 0 if a==b==120 else 1 if a==b else 2


def main():
    toy()
    report = Path(__file__).with_name('rank-gain.txt').read_text().splitlines()
    bank = panels()
    data = np.array([[[[r[-1][p][1] for p in P] for r in side]
                      for side in bank[t]] for t in TIMES],dtype=object)
    for line in report[:3]:
        _,g,*expected = line.split()
        keys = list(screen(data,F(g),F(g)))
        assert [len({v[2:] for v in keys if scope(v)<=k}) for k in range(3)]==list(map(int,expected))
    below = max(cut(x,byte(x)) for x in data.flat)
    above = min(cut(x,byte(x)+1) for x in data.flat)
    print('constant_boxes',below,above)
    assert L<below<1<above<U
    rows = list(screen(data,L,U))
    found = []
    for row in rows:
        a,b,i,j = row
        for left,right in invert(data[TIMES.index(a),0,i],data[TIMES.index(b),1,j]):
            assert right<1 or left>1
            boundary = right if right<1 else left
            found.append((abs(1-boundary),boundary,row,left,right))
    print('screened_in',len(rows),'intervals',len(found))
    for k,line in enumerate(report[4:]):
        name,d,g,status,probe,*rest = line.split()
        assert name==NAMES[k]
        delta,bound,point = F(d),F(g),F(probe)
        admissible = [r for r in found if scope(r[2])<=k]
        dist,limit,key,start,end = min(admissible)
        assert (dist,limit,key)==(delta,bound,tuple(map(int,rest[:4])))
        assert dist<U-1 and start<=point<end
        attained = any(t==dist and b==l for t,b,r,l,h in admissible)
        assert attained==(status=='closed')
        if not attained:
            # Direct predecessor over all quantizer endpoints, excluding bound.
            prev = max(cut(x,(510*(x*bound).numerator+(x*bound).denominator-1)//
                              (2*(x*bound).denominator)) for x in data.flat)
            assert point==(prev+bound)/2
        else:
            assert point==bound
        a,b,i,j = key
        for index,h,index2 in [(a,0,i),(b,1,j)]:
            values = data[TIMES.index(index),h,index2]
            for v,(lo,hi) in zip(map(int,rest[4:-1]),values,strict=True):
                x = max(lo,F(2*v-1,510)/point)
                assert lo<=x<=hi and byte(x*point)==v
        tiny = min(end-start,dist)/10**6
        for step,want in [(-tiny,False),(F(0),attained),(tiny,True)]:
            test = 1+(dist+step)*(1 if limit>1 else -1)
            assert any(l<=test<r for _,_,_,l,r in admissible)==want
        print(name,'ppm',f'{float(delta*10**6):.9f}',status,'first',*key)


if __name__=='__main__':
    main()
