"""Scalar enumeration of cut values and direct half-step witnesses."""
import math
from pathlib import Path
import numpy as np
import joint_budget as jb


def independent(x,y,limits):
    base=[]
    capacities=[[],[],[]]
    for col in range(x.shape[1]):
        l,h=sorted([float(x[0,col]),float(y[0,col])])
        m,n=sorted([float(x[1,col]),float(y[1,col])])
        a=min(h,max(l,0.))
        b=min(n,max(m,0.))
        base.append([a,b])
        distance=abs(a-b)
        wet=min(distance,h-a if a<b else a-l)
        dry=min(distance,b-m if a<b else n-b)
        for totals,v in zip(capacities,[wet,dry,min(distance,wet+dry)],strict=True):
            totals.append(v)
    p,q=zip(*base)
    size=len(base)
    A,B=[size*limit-math.fsum(map(abs,col)) for limit,col in zip(limits[:2],[p,q],strict=True)]
    X,Y,Z=map(math.fsum,capacities)
    upper=min(A+B,A+Y,B+X,Z)
    floor=(math.fsum(abs(a-b) for a,b in base)-upper)/size
    return np.array(base).T,floor


def main():
    limits,minima,keys=jb.archive()
    read=lambda name:[s.split() for s in (Path(__file__).parent/name).read_text().splitlines()]
    old={tuple(r[:3]):r[3:] for r in read('joint-budget.txt')[2:]}
    records={tuple(r[:3]):r[3:] for r in read('normal-pair.txt')[1:]}
    print('seed partition arm rough_bound wet dry contrast minimum_margin above_tie')
    for key,u,v,t in jb.cases(keys):
        k=tuple(map(str,key))
        record=old[k]
        a,b,c=u[...,3],v[...,3],t[...,3]
        start,floor=independent(a-c,b-c,limits['rough'])
        jb.close(floor,float(record[1]))
        if k not in records:
            assert record[-2]=='excluded' and floor>limits['rough'][2]+jb.GUARD
            print(*key,f'{floor:.15f}','excluded')
            continue
        assert record[-2]=='pass'
        first,count=int(records[k][1]),int(records[k][2])
        passed=list(map(int,records[k][-1].split(',')))
        assert first==passed[0] and len(passed)==count and passed==sorted(set(passed))
        assert min(passed)>=0 and max(passed)<=100
        flow_w,full=jb.rough(a,b,c,limits['rough'],minima[key]['rough'],True)
        jb.close(full,np.array(record[2:5],float))
        near=np.clip(jb.divide(start-(a-c),b-a),0.,1.)
        w=(near+flow_w)/2
        residual=(1-w)*a+w*b-c
        score=jb.score(residual[...,None])
        jb.close(score,(jb.score(start[...,None])+full)/2)
        normal=np.array(records[k][3:6],float)
        margins=np.r_[limits['rough']-score,limits['normal']-normal]
        gap=margins.min()+jb.TIE
        print(*key,*(f'{x:.15f}' for x in [floor,*score,gap,gap-jb.TIE]))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main()
