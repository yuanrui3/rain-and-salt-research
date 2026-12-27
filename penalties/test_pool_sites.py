"""Directly enumerate within-row deletions and optimize counts by recurrence."""
from itertools import combinations
from fractions import Fraction as Q
from math import sqrt
from pathlib import Path
from collections import Counter
import numpy as np
from pool_sites import study,CASES


def alternate(a,b):
    n,k=a.shape
    choices=np.array(list(combinations(range(k),k-1)))
    x,y=[t[:,choices].sum(axis=2) for t in (a,b)]
    u,v=[t.sum(axis=1) for t in (a,b)]
    partial=np.stack([y-x,-x,-y],axis=1).min(axis=2)
    complete=np.stack([v-u,-u,-v],axis=1)
    dp=np.zeros((3,1))
    empty=np.full((3,1),np.inf)
    for p,q in zip(partial,complete):
        dp=np.minimum(np.hstack((dp+p[:,None],empty)),np.hstack((empty,dp+q[:,None])))
    return dp/(n*(k-1)+np.arange(n+1))


def check_panel(details,panel,results):
    k=len(panel)
    for (tag,c),(label,minimum,rms,mask,curves) in zip(CASES,results):
        a,b=[details[m,tag,c][1][:,panel] for m in ('main','both')]
        dp=alternate(a,b)
        np.testing.assert_allclose(dp,np.array(curves,float),rtol=1e-11,atol=1e-20)
        d,x,y=dp.min(axis=1)
        assert d!=0 and abs(d)>1e-20
        assert label==('negative' if d<0 else 'pass' if d/(sqrt(-x)+sqrt(-y))>1e-9 else 'weak')
        assert len(mask)==164 and all(i is None or 0<=i<k for i in mask)
        keep=np.array([[j!=i for j in range(k)] for i in mask])
        p,q=[v[keep].mean() for v in (a,b)]
        assert abs(q-p-float(minimum))<1e-20
        assert abs(dp[0,mask.count(None)]-(q-p))<1e-20
        assert abs(sqrt(q)-sqrt(p)-rms)<1e-15
        # Reweight the very same observed readings by storm.
        equal=[np.mean(np.where(keep,v,0).sum(axis=1)/keep.sum(axis=1)) for v in (a,b)]
        assert sqrt(equal[1])-sqrt(equal[0])>1e-9
        if tag=='continuous' and c=='normal':
            paired=sqrt(equal[1])-sqrt(equal[0])
        if label=='negative':
            print('reversal',panel,tag,c,float(minimum),rms,mask.count(None),sqrt(equal[1])-sqrt(equal[0]))


    return paired


def validate(root,details):
    text=Path(__file__).with_name('PoolSites.md').read_text().splitlines()
    output=[]
    for k in range(2,17):
        assert sum(Q(j!=0,k-1) for j in range(k))/k==Q(1,k)
    assert (Q(11,10)-1)/2==Q(1,20)
    assert (5*Q(11,10)-6)/11==Q(-1,22)
    for k,designs in study(root,details):
        paired={s:check_panel(details,s,v) for s,v in designs.items()}
        ok=sum(all(t[0]=='pass' for t in v) for v in designs.values())
        n=len(designs)
        assert f'| {k} | {n} | {n} | {ok} | {n-ok} |' in text
        choices=sorted(designs,key=lambda s:(designs[s][-1][1],s))
        for s in choices[:2 if k==7 else 1]:
            _,value,rms,mask,_=designs[s][-1]
            name=' '.join(map(str,s))
            output.append(f'| {name} | {mask.count(None)} | {float(value):.6e} | {rms*1e6:.6f} | {paired[s]*1e6:.6f} |')
        counts=[Counter(v[0] for v in col) for col in zip(*designs.values())]
        assert counts[:3]==[{'pass':len(designs)}]*3
        assert counts[-1]==({'pass':100,'negative':2} if k==7 else {'pass':16})
        panel=min(designs,key=lambda p:(designs[p][-1][1],p))
        status,minimum,rms,mask,_=designs[panel][-1]
        print('PASS',k,len(designs),panel,float(minimum),rms,mask.count(None))
    assert [row for row in text if row.startswith('| 0 ')]==output
