"""Common threshold offsets, sweeping exact dyadic breakpoints."""
from collections import defaultdict
from foot_boundary_bits import HERE,sha256,frames,np

PLAN='5b0647a0d3d575456c75b223292665c5b857c6b0e2e062596ca3eba151d7a0ec'
D=2**60
BITS=(4,5,6,7,8,10)

from foot_boundary_fixture import inputs

def phase(pairs,L,up):
    values=[]
    events=defaultdict(list)
    for i,(lo,hi) in enumerate(pairs):
        values.append((hi*L)//D-(lo*L)//D)
        for value,sign in ((lo,-1),(hi,1)):
            threshold=(-value*L)%D
            if threshold:
                events[threshold].append((i,sign))
    earlier,later=sum(values[:41]),sum(values[41:])
    end=0
    total=kept=obs=within=0
    prev=(0,0)
    changes=[]
    for stop in sorted(events)+[D]:
        width=stop-end
        a=110*later-56*earlier
        b=later-sum(values[:24])
        increased=any(values[41+i]>values[i] for i in range(24))
        ok=int(a>0>b)
        joint=int(ok and increased==up)
        if (ok,joint)!=prev:
            changes.append((end,ok-prev[0],joint-prev[1]))
            prev=ok,joint
        total+=width*ok
        kept+=width*int(ok and not increased)
        obs+=width*a
        within+=width*b
        for i,sign in events[stop]:
            values[i]+=sign
            if i<41:
                earlier+=sign
            else:
                later+=sign
        end=stop
    actual=[v-u for u,v in pairs]
    assert obs==L*(110*sum(actual[41:])-56*sum(actual[:41]))
    assert within==L*(sum(actual[41:])-sum(actual[:24]))
    return total,kept,changes

def sweep(cases,bits):
    updates=defaultdict(lambda:[0,0])
    lengths=[]
    zeros=[]
    for pairs,up in cases:
        area,kept,changes=phase(pairs,2**bits-1,up)
        lengths.append(area)
        zeros.append(kept)
        for u,i,j in changes:
            updates[u][0]+=i
            updates[u][1]+=j
    current=joint=area=0
    points=sorted({0,D//2,D,*updates})
    counts=[]
    for start,end in zip(points,points[1:]):
        a,b=updates[start]
        current+=a
        joint+=b
        counts.append((current,joint,start))
        area+=current*(end-start)
    assert area==sum(lengths)
    minimum=min(counts,key=lambda row:row[0])
    maximum=max(counts,key=lambda row:row[0])
    best=max(counts,key=lambda row:row[1])
    center=next(row[0] for row in counts if row[2]==D//2)
    return (bits,minimum[0],minimum[2],maximum[0],maximum[2],center,
            f'{area/D:.8f}',lengths.count(D),best[1],best[2],f'{lengths[100]/D:.8f}',f'{sum(zeros)/D:.8f}')

def main():
    assert __debug__ and sha256((HERE/'BoundaryOffsetPlan.md').read_bytes()).hexdigest()==PLAN
    up={int(r[0]):int(r[4])>0 for r in map(str.split,(HERE/'foot-boundary-phase.txt').read_text().splitlines()[1:]) if r[1]=='rough'}
    cases=[(inputs(i),up[i]) for i in range(201)]
    print('bits min at_min max at_max center average always joint_max at_joint phase100 average_no_up')
    for bits in BITS:
        print(*sweep(cases,bits))

if __name__=='__main__':
    main()
