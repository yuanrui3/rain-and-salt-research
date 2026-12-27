"""Reconstruct matched endpoint and contrast witnesses for the surviving fits."""
from pathlib import Path
import numpy as np
import joint_budget as jb
from normal_pair import tests,closest


def rebuild(a,b,m):
    # Invert the blend using the coordinate with the largest displacement.
    d=b-a
    major=np.argmax(abs(d),axis=-1)[...,None]
    pick=lambda v:np.take_along_axis(v,major,axis=-1)[...,0]
    w=np.clip(jb.divide(pick(m-a),pick(d)),0,1)[...,None]
    value=a*(1-w)+b*w
    jb.close(value,m)
    return value


def audit(u,v,t,rough_mix,normal_mix):
    r=rebuild(u[...,3:],v[...,3:],rough_mix[...,None])
    n=rebuild(u[...,:3],v[...,:3],normal_mix)
    n=n/np.sqrt(np.sum(n*n,axis=-1,keepdims=True))
    jb.close(np.linalg.norm(n,axis=-1),1)
    def distances(q,target):
        f=lambda x:np.sqrt((x*x).sum(-1)).mean()
        return np.array([f(q[0]-target[0]),f(q[1]-target[1]),
                         f(q[0]-q[1]-(target[0]-target[1]))])
    return distances(r,t[...,3:]),distances(n,t[...,:3])


def main():
    tests()
    limits,prior,_=jb.archive()
    old=Path(__file__).with_name('joint-budget.txt').read_text().splitlines()
    selected={(int(s),int(k),arm):np.array(v[5:8],float)
              for s,k,arm,*v in map(str.split,old[2:]) if v[-2]=='pass'}
    assert len(selected)==3
    fmt=lambda v:f'{v:.15f}'
    print('seed partition arm lower first count wet dry contrast passing')
    for key,u,v,t in jb.cases(selected):
        rw,rs=jb.rough(u[...,3],v[...,3],t[...,3],limits['rough'],prior[key]['rough'],True)
        rm=u[...,3]+rw*(v[...,3]-u[...,3])
        a,b,target=[q[...,:3] for q in (u,v,t)]
        start=jb.normals(a,b,target,limits['normal'],prior[key]['normal'],True)
        d=b-a
        p=a[0]-a[1]-(target[0]-target[1])
        end,bound=closest(p,d[0],-d[1],start)
        sag=np.maximum(0.,1-jb.length((a+b)/2))
        lower=np.maximum(0.,bound-sag.sum(0)).mean()
        passed=[]
        best=None
        for j in range(101):
            w=start+(end-start)*(j/100)
            assert w.min()>=-1e-14 and w.max()<=1+1e-14
            m=a+w[...,None]*d
            n=m/jb.length(m)[...,None]
            values=jb.score(n-target)
            assert values[2]>=lower-1e-11
            if j==0:
                jb.close(values,selected[key])
            if np.all(values<limits['normal']-jb.GUARD):
                r,z=audit(u,v,t,rm,m)
                jb.close(r,rs)
                jb.close(z,values)
                assert np.all(r<limits['rough']) and np.all(z<limits['normal'])
                if not passed:
                    best=z
                passed.append(j)
        if passed:
            print(*key,fmt(lower),passed[0],len(passed),*map(fmt,best),','.join(map(str,passed)))
        else:
            status='excluded' if lower>limits['normal'][2]+jb.GUARD else 'open'
            print(*key,fmt(lower),status,0,'- - - -')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main()
