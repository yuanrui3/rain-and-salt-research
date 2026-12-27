"""Lower bounds when the two time schedules share one weight across a storm."""
from pathlib import Path
import math
import numpy as np
from joint_budget import cases,archive,close


def minimum(x,y):
    d=y-x
    candidates=np.r_[0.,1.,np.clip(np.divide(-x,d,out=np.zeros_like(x),where=d!=0),0,1)]
    best=np.min(abs(x+candidates[:,None]*d).mean(1))
    roots=sorted((-float(a)/float(b),abs(float(b))) for a,b in zip(x,d,strict=True) if b!=0)
    target=math.fsum(w for _,w in roots)/2
    running=0.
    choice=0.
    for z,w in roots:
        running+=w
        if running>=target:
            choice=min(1.,max(0.,z))
            break
    alt=math.fsum(abs((1-choice)*a+choice*b) for a,b in zip(x,y,strict=True))/len(x)
    assert abs(best-alt)<1e-11
    return best


def test():
    for x,y,value in [([1.,-2.],[1.,-2.],1.5),([1.,0.],[0.,1.],.5),
                      ([1.,2.],[2.,2.],1.5),([-2.],[-1.],1.),([-1.,2.],[1.,2.],1.),
                      ([-1.,-3.],[1.,1.],.25)]:
        for u,v in [(x,y),(y,x)]:
            close(minimum(np.array(u),np.array(v)),value)


def surviving():
    lines=Path(__file__).with_name('normal-pair.txt').read_text().splitlines()
    keys=[(int(s),int(k),a) for s,k,a,_,_,count,*rest in map(str.split,lines[1:]) if int(count)>0]
    assert len(keys)==3
    return keys


def main():
    test()
    limits,_,_=archive()
    print('seed partition arm wet dry contrast wet_pass dry_pass contrast_pass decision')
    for key,u,v,t in cases(surviving()):
        def errors(p):
            a,b=(p[...,3]-t[...,3]).reshape(2,164,16)
            return np.stack([a,b,a-b])
        values=np.array([np.mean([minimum(x,y) for x,y in zip(a,b,strict=True)])
                         for a,b in zip(errors(u),errors(v),strict=True)])
        assert min(abs(values-limits['rough']))>1e-11
        passed=values<limits['rough']
        print(*key,*(f'{v:.15f}' for v in values),*map(int,passed),
              'unresolved' if passed.all() else 'excluded')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main()
