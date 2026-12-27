"""Re-evaluate representability after changing the coverage input."""
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch
import numpy as np
import storm_support_score as solver
from storm_normals import mix,per_pair
from witness_coverage import inputs,score,replay,close


def problem():
    with redirect_stdout(StringIO()):
        data,target,weights=inputs()
    coarse=data['coarse','predicted']
    baseline=(score(coarse[:,:2],target)+score(coarse[:,2:],target))/2
    p=data['fit','predicted']
    u,v,t=[q.transpose(1,0,2,3) for q in [p[:,:2],p[:,2:],target]]
    for w in weights.values():
        prior=replay(p.transpose(1,0,2,3),target,w)
        close(per_pair(mix(u,v,w),t).mean(1),prior)
        assert np.array_equal((prior<baseline-1e-9),[True,True,False,True,True,False])
    sag=np.maximum(0.,1.-np.linalg.norm((u[...,:3]+v[...,:3])/2,axis=-1)).mean((1,2))
    return u,v,t,baseline-1e-9,np.r_[0.,0.,0.,sag,sag.sum()]


def grid(u,v,t,q,goals,sag):
    x,y=solver.fields(u,t),solver.fields(v,t)
    steps=np.arange(4097)[:,None,None]/4096
    total=[]
    for i in range(164):
        weighted=np.zeros(4097)
        rate=0.
        for j,weight in enumerate(q):
            if weight==0:
                continue
            a=x[j,i]
            d=y[j,i]-a
            rate+=weight*np.linalg.norm(d,axis=-1).mean()
            weighted+=weight*np.linalg.norm(a+d*steps,axis=-1).mean(1)
        total.append(weighted.min()-rate/8192)
    return np.mean(total)-q @ (goals+sag)


def main():
    u,v,t,goals,sag=problem()
    with patch.object(solver,'inputs',lambda:(u,v,t,goals,sag)),redirect_stdout(StringIO()) as log:
        solver.main()
    print(log.getvalue(),end='')
    lines=log.getvalue().splitlines()
    fields={r[0]:np.array(r[1:],float) for r in map(str.split,lines[1:])}
    q=fields['support']
    assert min(q)>=0 and abs(q.sum()-1)<1e-13
    if lines[0].startswith('pass '):
        pred=[*u,*v]
        target=t.transpose(1,0,2,3)
        w=fields['coefficients']
        for label,a in [('original',w),('byte',np.floor(255*w+.5)/255)]:
            values=replay(pred,target,a)
            if label=='original':
                close(values,fields['scores'])
                assert (goals-values).min()>1e-11
            print(label,*(f'{z:.16f}' for z in values),f'{min(goals-values):.16f}')
    else:
        print('grid_lower',f'{grid(u,v,t,q,goals,sag):.16f}')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main()
