"""Check every constant-code interval using a direct matrix of endpoints."""
from fractions import Fraction as F
from collections import Counter
from itertools import pairwise
from contextlib import redirect_stdout
from io import StringIO
from test_foot_boundary import HERE,oracle,evaluate,NET
from foot_boundary_offset import main,D,BITS,np

archived=[]
for seed,line in enumerate((HERE/'foot-boundary-snapshot.txt').read_text().splitlines()):
    nums=list(map(int,line.split()))
    assert len(nums)==131 and nums[0]==seed
    archived.append([(nums[j],nums[j+1]) for j in range(1,131,2)])
assert len(archived)==201

def independent(seed,t):
    grid=[(x,y) for y in range(-6,7) for x in range(-8,9)]
    uv=[[(x+8.5)/17,(y+6.5)/13] for x,y in grid]
    a,b=[[oracle(x,y,t,True,k)/32 for x,y in grid] for k in (0,1)]
    r,s=[evaluate(uv,v,seed,[q>0 for q in v],NET)[:,3] for v in (a,b)]
    keys={pt for pt,i,j in zip(grid,a,b,strict=True) if i*j and i!=j}
    retained=sorted(pt for pt in keys if min(oracle(*pt,12,True,k) for k in (0,1))>0)
    departing=sorted(keys-set(retained))
    assert len(retained)==24 and len(departing)==(17 if t==11 else 0)
    start=0 if t==11 else 41
    locations=retained+departing
    frozen={pt:(F(x,D),F(y,D)) for pt,(x,y) in zip(locations,archived[seed][start:start+len(locations)],strict=True)}
    for pt,x,y in zip(grid,r,s,strict=True):
        if pt in keys:
            for v,saved in zip((x,y),frozen[pt],strict=True):
                actual=F(float(v))
                assert abs(actual-saved)<=F(1,10**12)
                if actual!=saved:
                    for bits in range(4,17):
                        L=2**bits-1
                        assert round(actual*L)==round(saved*L)
    return frozen

def direct(a,b,L):
    order=list(b)+[k for k in a if k not in b]
    assert len(b)==24 and len(order)==41 and b.keys()<a.keys()
    numbers=[v*L for k in order for v in a[k]]+[v*L for k in b for v in b[k]]
    assert all(D%v.denominator==0 for v in numbers)
    base=np.array([int(v) for v in numbers],dtype=np.int64)
    rem=np.array([int((v-int(v))*D) for v in numbers],dtype=np.int64)
    points=np.unique(np.r_[0,D-rem,D])
    starts=points[:-1]
    codes=base[None,:]+(starts[:,None]+rem[None,:]>=D)
    d=abs(codes[:,::2]-codes[:,1::2])
    later=d[:,41:]
    seen=later.sum(axis=1)*110>d[:,:41].sum(axis=1)*56
    delta=later-d[:,:24]
    good=seen&(delta.sum(axis=1)<0)
    return points.tolist(),good.tolist(),(delta.max(axis=1)>0).tolist()

def scalar(a,b,L,start):
    u=F(start,D)
    def query(rows):
        return {k:abs(int(p*L+u)-int(q*L+u)) for k,(p,q) in rows.items()}
    x,y=query(a),query(b)
    return (F(sum(x.values()),110)<F(sum(y.values()),56)<F(sum(x[k] for k in y),56),
            any(y[k]>x[k] for k in y))

assert __debug__ and BITS==(4,5,6,7,8,10) and D==2**60
with redirect_stdout(StringIO()) as buf:
    main()
assert buf.getvalue()==(HERE/'foot-boundary-offset.txt').read_text()
cases=[(independent(i,11),independent(i,12)) for i in range(201)]
centered={int(row[0]):int(row[4]) for row in map(str.split,(HERE/'foot-boundary-bits.txt').read_text().splitlines()[1:])}
for bits,row in zip(BITS,map(str.split,buf.getvalue().splitlines()[1:]),strict=True):
    L=2**bits-1
    pool=Counter()
    correct=Counter()
    lengths=[]
    none=0
    for seed,(a,b) in enumerate(cases):
        points,good,up=direct(a,b,L)
        raw=any(abs(b[k][0]-b[k][1])-abs(a[k][0]-a[k][1])>F(1,10**12) for k in b)
        length=0
        for (start,end),ok,rise in zip(pairwise(points),good,up,strict=True):
            if seed==100:
                assert scalar(a,b,L,start)==scalar(a,b,L,(start+end)//2)==(ok,rise)
            if ok:
                length+=end-start
                if not rise:
                    none+=end-start
                pool[start]+=1
                pool[end]-=1
                if rise==raw:
                    correct[start]+=1
                    correct[end]-=1
        lengths.append(length)
    counts={}
    joint={}
    n=j=0
    for p in sorted({0,D//2,*pool,*correct}-{D}):
        n+=pool[p]
        j+=correct[p]
        counts[p]=n
        joint[p]=j
    assert int(row[0])==bits and counts[D//2]==int(row[5])==centered[bits]
    for idx,values,fn in [(1,counts,min),(3,counts,max),(8,joint,max)]:
        extreme=fn(values.values())
        offset=int(row[idx+1])
        assert int(row[idx])==extreme==values[offset]
        assert offset==min(p for p in values if values[p]==extreme)
    assert int(row[7])==lengths.count(D)
    for k,total in [(6,sum(lengths)),(10,lengths[100]),(11,none)]:
        assert row[k]==f'{total/D:.8f}'
