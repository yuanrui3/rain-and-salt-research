"""Compare normalized shading and roughness using the very same storm weight."""
from pathlib import Path
import numpy as np
from storm_score import cases,archive,close,errors,optimize
from blend import common


def shape(q):
    return q.reshape(2,164,16,4)


def per_pair(q,t):
    residual=q-t
    stack=np.stack([*residual,residual[0]-residual[1]])
    return np.vstack([abs(stack[...,3]).mean(2),np.linalg.norm(stack[...,:3],axis=-1).mean(2)])


def mix(u,v,w):
    assert np.min(w)>=-1e-13 and np.max(w)<=1+1e-13
    q=u+(v-u)*w[None,:,None,None]
    n=q[...,:3]
    lens=np.linalg.norm(n,axis=-1,keepdims=True)
    assert lens.min()>0
    n/=lens
    close(np.linalg.norm(n,axis=-1),1.)
    return q


def verify(u,v,t,w,score):
    r=w[None,:,None,None]
    p=(1-r)*u+r*v
    n=p[...,:3]
    n/=np.sqrt(np.sum(n*n,axis=-1,keepdims=True))
    out=[]
    for cols in [slice(3,4),slice(0,3)]:
        a,b=p[...,cols]
        c,d=t[...,cols]
        for delta in [a-c,b-d,(a-b)-(c-d)]:
            out.append(np.sqrt((delta**2).sum(-1)).mean())
    close(out,score)


def floors(u,v,t):
    a,b=[p[...,:3]-t[...,:3] for p in (u,v)]
    sag=np.maximum(0.,1-np.linalg.norm((u[...,:3]+v[...,:3])/2,axis=-1))
    out=[]
    for x,y,s in [(a[0],b[0],sag[0]),(a[1],b[1],sag[1]),
                  (a[0]-a[1],b[0]-b[1],sag.sum(0))]:
        lo=[max(0.,common(i,j)[1]-k.mean()) for i,j,k in zip(x,y,s,strict=True)]
        out.append(np.mean(lo))
    return np.array(out)


def main():
    log=(Path(__file__).with_name('storm-score.txt')).read_text().splitlines()
    keys={(int(r[0]),int(r[1]),r[2]):np.array(r[3:6],float) for r in map(str.split,log[1:])
          if r[-1]=='rough_pass'}
    assert len(keys)==2
    limits=archive()[0]
    goals=np.r_[limits['rough'],limits['normal']]
    def fmt(values):
        return ' '.join(f'{x:.15f}' for x in values)
    for key,a,b,c in cases(keys):
        _,_,w,_=optimize(errors(a,c),errors(b,c),limits['rough'])
        u,v,t=map(shape,[a,b,c])
        first=per_pair(mix(u,v,w),t).mean(1)
        close(first[:3],keys[key])
        verify(u,v,t,w,first)
        print('fit',*key)
        print('initial',fmt(first))
        lo=floors(u,v,t)
        print('normal_floor',fmt(lo))
        assert np.all(first[3:]>=lo-1e-11)
        if np.all(first<goals-1e-11):
            print('initial_pass')
            continue
        grid=np.arange(101)/100
        losses=np.array([per_pair(mix(u,v,np.full(164,z)),t)[3:].mean(0) for z in grid])
        target=grid[losses.argmin(0)]
        passed=[]
        for j,z in enumerate(grid):
            coeff=w+(target-w)*z
            values=per_pair(mix(u,v,coeff),t).mean(1)
            assert np.all(values[3:]>=lo-1e-11)
            if np.all(values<goals-1e-11):
                if not passed:
                    verify(u,v,t,coeff,values)
                    print('witness',j,fmt(values))
                passed.append(j)
        print('passing',len(passed),','.join(map(str,passed)) or '-')
        if not passed:
            print('excluded' if np.any(lo>goals[3:]+1e-11) else 'unresolved')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main()
