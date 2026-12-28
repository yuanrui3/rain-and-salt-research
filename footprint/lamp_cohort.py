"""Common lighting for two orders on the same fixed footprint."""
import sys
from foot_boundary import HERE,sha256,np,endpoint
from replay import NET,UV,evaluate
sys.path.insert(0,str(HERE.parent/'area-average'))
from signal_controls import ANGLES,inputs

PLAN='fd25f88fde420b5dceac74716da3c9771907eb77acc7045f978631e072c28c5f'
TOL=1e-12
LABELS=[str(i) for i in range(1,13)]+['mix']

def render(z,seed):
    lamp,view=np.array(inputs('Full')[0]).transpose(1,0,2)
    halfway=lamp+view
    halfway/=np.linalg.norm(halfway,axis=1)[:,None]
    field=evaluate(UV,z,seed,z>0,NET)
    n,r=field[:,:3],field[:,3:]
    assert np.all((r>0)&(r<1))
    value=np.maximum(n@lamp.T,0)*(.3+.5*np.maximum(n@halfway.T,0)**(2/r**2-2))
    return np.column_stack((value,value.mean(axis=1)))

def contrast(t,seed):
    a,b=[endpoint(t,8,True,f)[3] for f in (False,True)]
    return (a>0)&(b>0),abs(render(a,seed)-render(b,seed))

def measure(seed):
    old,x=contrast(11,seed)
    keep,y=contrast(12,seed)
    assert old.sum()==110 and keep.sum()==56 and not (keep&~old).any()
    observed=y[keep].mean(axis=0)-x[old].mean(axis=0)
    delta=y[keep]-x[keep]
    within=delta.mean(axis=0)
    selection=x[keep].mean(axis=0)-x[old].mean(axis=0)
    assert np.max(abs(observed-within-selection))<TOL
    for t in (14,16):
        support,values=contrast(t,seed)
        assert not support.any() and not values.any()
    return np.stack((observed,within,(y-x).mean(axis=0),selection,(delta>TOL).sum(axis=0)))

def main():
    assert __debug__ and sha256((HERE/'LampCohortPlan.md').read_bytes()).hexdigest()==PLAN
    data=np.array([measure(i) for i in range(201)])
    print('lamp theta az up_down down_up shared_ties retained_ties up_down_no_increase all_up all_down all_ties')
    for label,angle,part in zip(LABELS,ANGLES+[('na','na')],data.T,strict=True):
        a,b,c,_,up=part
        primary=(a>TOL)&(b< -TOL)
        other=(a< -TOL)&(b>TOL)
        print(label,*angle,primary.sum(),other.sum(),(abs(a)<=TOL).sum(),(abs(b)<=TOL).sum(),
              (primary&(up==0)).sum(),(c>TOL).sum(),(c< -TOL).sum(),(abs(c)<=TOL).sum())
    print('phase100 lamp observed within all selection increasing_sites')
    for name,row in zip(LABELS,data[100].T,strict=True):
        print('phase100',name,*(f'{x:.14f}' for x in row[:4]),int(row[4]))
    print('cleared 14 16 observed na within na all 0')

if __name__=='__main__':
    main()
