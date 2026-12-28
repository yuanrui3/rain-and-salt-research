"""Independent integer oracle and scalar scoring at the fixed material queries."""
from math import dist,fsum
from contextlib import redirect_stdout
from io import StringIO
from foot_boundary import HERE,TIMES,endpoint,score,main
from replay import evaluate,NET

def oracle(x,y,t,stamp,wash_first):
    if t>=14:
        return 0
    u=0 if y<0 else 4 if x<=0 else 8
    if stamp and 4*x*x+9*y*y<=144:
        u+=16 if wash_first or x>0 else 8
    return max(0,u-int(2*(t-8)))

def expected(t,stamp):
    delta=[]
    rough=[]
    normals=[]
    lost=0
    changed=0
    counts=[0]*4
    for x in range(-8,9):
        for y in range(-6,7):
            a,b=[oracle(x,y,t,stamp,first) for first in (False,True)]
            delta.append(b-a)
            counts[2*(a>0)+(b>0)]+=1
            if min(a,b)==0:
                lost+=abs(b-a)
                continue
            changed+=a!=b
            uv=[[(2*x+17)/34,(2*y+13)/26]]
            p,q=[evaluate(uv,z/32,100,1.,NET)[0] for z in (a,b)]
            rough.append(abs(p[3]-q[3]))
            normals.append(dist(p[:3],q[:3]))
    def mean(vals):
        return fsum(vals)/len(vals) if vals else None
    total=sum(map(abs,delta))
    clear,wash,stamp_only,shared=counts
    return (sum(delta)/(32*221),sum(x!=0 for x in delta),shared,wash,stamp_only,
            clear,changed,mean(rough),mean(normals),lost/total if total else None)

def reject(left,right):
    try:
        score(left,right)
    except ValueError:
        return
    raise AssertionError('accepted invalid pairing')

assert __debug__ and TIMES==(10,11,12,13,13.5,14,16)
with redirect_stdout(StringIO()) as output:
    main()
assert output.getvalue()==(HERE/'foot-boundary.txt').read_text()
original={row.split()[0]:row.split()[1:] for row in (HERE/'results.txt').read_text().splitlines()[2:6]}
for t in TIMES:
    for stamp in (False,True):
        want=expected(t,stamp)
        for n in (1,2,4,8):
            a,b=[endpoint(t,n,stamp,f) for f in (False,True)]
            for first,row in enumerate((a,b)):
                assert row[:2]==((t,n,stamp),bool(first))
                assert len(set(row[2]))==221
                for (x,y),z in zip(row[2],row[3],strict=True):
                    assert z*32==oracle(x,y,t,stamp,first)
            got=score(a,b)
            for i,(u,v) in enumerate(zip(got,want,strict=True)):
                if i in (7,8) and v is not None:
                    assert abs(u-v)<=1e-12
                else:
                    assert u==v
            reject(b,a)
    if str(t) in original:
        line=next(r.split() for r in output.getvalue().splitlines() if r.split()[0]==str(t))
        assert line[1:4]+[str(int(line[4])+int(line[5])),line[6]]+line[8:10]==original[str(t)]

a,b=[endpoint(12,1,True,f) for f in (False,True)]
for key in [(13,1,True),(12,2,True),(12,1,False)]:
    reject(a,(key,*b[1:]))
ids=b[2]
for sites in (ids[::-1],ids[1:],ids[:-1]+ids[:1]):
    reject(a,(b[0],True,sites,b[3]))
assert score(a,b)[3:5]==(17,0)
assert score(a,b)[-1]==17/41
