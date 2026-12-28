"""Decompose shared means by membership and changes at the surviving sites."""
from itertools import pairwise
from foot_boundary import HERE,sha256,TIMES,endpoint,shade,np

PLAN='682a777be2303be186f70ce8f0f4c13b10a7d3a85eaa4f72509d3fc2a4658413'

def features(t):
    a,b=[endpoint(t,8,True,first)[-1] for first in (False,True)]
    d=shade(b,b>0)-shade(a,a>0)
    return (a>0)&(b>0),np.column_stack((abs(d[:,3]),np.linalg.norm(d[:,:3],axis=1)))

def main():
    assert __debug__ and sha256((HERE/'BoundaryCohortPlan.md').read_bytes()).hexdigest()==PLAN
    print('from to field retained observed selection within up down tie reversal')
    for t,u in pairwise(TIMES):
        old,x=features(t)
        keep,y=features(u)
        assert not np.any(keep&~old)
        for i,name in enumerate(('rough','normal')):
            if not keep.any():
                print(t,u,name,0,*(['NA']*7))
                continue
            early=x[old,i].mean()
            aligned=x[keep,i].mean()
            late=y[keep,i].mean()
            observed=late-early
            selection=aligned-early
            within=late-aligned
            drift=y[keep,i]-x[keep,i]
            assert abs(observed-selection-drift.mean())<=1e-12
            up=(drift>1e-12).sum()
            down=(drift< -1e-12).sum()
            reverse=observed*within<0 and min(abs(observed),abs(within))>1e-12
            print(t,u,name,len(drift),*(f'{z:.12f}' for z in (observed,selection,within)),
                  up,down,len(drift)-up-down,int(reverse))

if __name__=='__main__':
    main()
