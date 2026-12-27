"""Feasibility of a common material coefficient after certified screening."""
from contextlib import redirect_stdout
from io import StringIO
from itertools import islice,product
from pathlib import Path
from unittest.mock import patch
import numpy as np
from vector_gap import S,fd

TOL=1e-9


def interval(f,target,expected):
    lo,hi=0.,1.
    for _ in range(90):
        a,b=(2*lo+hi)/3,(lo+2*hi)/3
        if f(a)<=f(b):
            hi=b
        else:
            lo=a
    p=(lo+hi)/2
    assert abs(f(p)-expected)<1e-11 and f(p)<target
    def edge(end):
        if f(end)<target:
            return end,end
        out,inside=end,p
        for _ in range(38):
            m=(out+inside)/2
            if f(m)<target:
                inside=m
            else:
                out=m
        assert abs(out-inside)<1e-10 and f(out)>=target>f(inside)
        return out,inside
    return (*edge(0.),*edge(1.))


def main():
    check=interval(lambda a:abs(a-.3),.2,0.)
    assert check[0]<=.1+1e-14 and check[1]>=.1-1e-14 and check[2]>=.5>=check[3]
    rows=(Path(__file__).with_name('blend.txt')).read_text().splitlines()
    records={}
    for line in rows[1:391]:
        s,k,arm,name,_,_,best,dual,_,_,coarse,_=line.split()
        records[int(s),int(k),arm,name]=tuple(map(float,(best,dual,coarse)))
    names=['rough','normal']
    keys=[(s,k,arm) for s,k in [(18023,0),*product(range(18024,18040),range(4))]
          for arm in fd.base.ARMS]
    survivors=[]
    for key in keys:
        vals=[records[key+(n,)] for n in names]
        if any(d>c-TOL+1e-13 for b,d,c in vals):
            continue
        assert all(b<c-TOL-1e-13 for b,d,c in vals)
        survivors.append(key)
    print('screened',len(keys),'survive',len(survivors))
    with redirect_stdout(StringIO()):
        x,fold,ref,_,_=fd.study.inputs()
    packed=S.packed(ref)
    gate=S.smooth((packed[...,0]/255.-.04)/.90)
    target=fd.study.material(packed[...,2],gate,'reference')
    for s,k,arm in survivors:
        _,labels,_=next(islice(fd.score.assignments(),k,None))
        with patch.object(fd.study,'features',lambda x,t:fd.features(x,t,s)):
            state=fd.score.fit(x,ref,labels)[list(fd.base.ARMS).index(arm)]
        p=np.stack([fd.study.material(S.packed(state[:,j])[...,2],gate[:,j%2],'neural')
                    for j in range(4)])
        early,late=p[0]-p[1],p[2]-p[3]
        truth=target[:,0]-target[:,1]
        def scores(a):
            e=early+a*(late-early)-truth
            return np.array([np.abs(e[...,3]).mean(),np.sqrt((e[...,:3]**2).sum(-1)).mean()])
        bounds=[]
        limits=[]
        print('fit',s,k,arm)
        for j,n in enumerate(names):
            best,dual,coarse=records[s,k,arm,n]
            limits.append(coarse-TOL)
            bounds.append(interval(lambda a:scores(a)[j],limits[j],best))
            print(n,'left_out left_in right_out right_in',*(f'{z:.14f}' for z in bounds[-1]))
        a,b=max(v[1] for v in bounds),min(v[3] for v in bounds)
        valid=[i for i in range(1001) if np.all(scores(i/1000)<limits)]
        print('grid',len(valid),min(valid,default='-'),max(valid,default='-'))
        if a<b:
            witness=(a+b)/2
            assert np.all(scores(witness)<limits)
            print('witness',*(f'{v:.14f}' for v in [witness,*scores(witness)]))
        elif max(v[0] for v in bounds)>min(v[2] for v in bounds):
            assert not valid
            print('disjoint')
        else:
            print('unresolved')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main()
