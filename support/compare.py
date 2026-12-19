"""Decompose changing-set means on an existing synthetic action fixture."""
import math
from pathlib import Path
import sys
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'footprint'))
import replay as f

EPS=1e-12


def split(a,b,x,y):
    if a.dtype!=bool or b.dtype!=bool or a.ndim!=1 or not a.shape==b.shape==x.shape==y.shape:
        raise ValueError('Require aligned masks and scores')
    common=a & b
    if not common.any() or not np.isfinite(x[a]).all() or not np.isfinite(y[b]).all():
        return None
    xa,yb=x[a].mean(),y[b].mean()
    xc,yc=x[common].mean(),y[common].mean()
    parts=np.array([xc-xa,yc-xc,yb-yc])
    out,inc=a & ~b,b & ~a
    def avg(values):
        return math.fsum(values)/len(values)
    delta=y[common]-x[common]
    alt=[(avg(x[common])-avg(x[out]))*out.sum()/a.sum() if out.any() else 0.,
         avg(delta),
         (avg(y[inc])-avg(y[common]))*inc.sum()/b.sum() if inc.any() else 0.]
    np.testing.assert_allclose(parts,alt,rtol=0,atol=EPS)
    assert abs(parts.sum()-(yb-xa))<=EPS
    counts=[(delta>EPS).sum(),(delta < -EPS).sum(),(abs(delta)<=EPS).sum()]
    return np.array([xa,yb,yb-xa,*parts,delta.min(),delta.max()]),counts


def controls():
    a=np.array([True,True,False])
    b=np.array([False,True,True])
    x=np.array([2.,4.,np.nan])
    y=np.array([np.nan,5.,9.])
    vals,num=split(a,b,x,y)
    np.testing.assert_array_equal(vals,[3,7,4,1,1,2,1,1])
    assert num==[1,0,0]
    const=np.ones(3)
    assert not split(a,b,const,const)[0][2:].any()
    assert split(a,~a,const,const) is None
    for missing in (np.nan,np.inf):
        assert split(a,b,np.array([missing,4.,0.]),y) is None
        assert split(a,b,x,np.array([0.,missing,9.])) is None
    try:
        split(a,b,x[:-1],y)
    except ValueError:
        return
    raise AssertionError('lost anchor accepted')


def scores(t):
    z=f.verify(t)
    a,b=z
    support=(a>0)&(b>0)
    change=f.shade(b,b>0)-f.shade(a,a>0)
    fields=(abs(b-a),abs(change[:,3]),np.linalg.norm(change[:,:3],axis=1))
    row=next(s.split() for s in (ROOT/'footprint/results.txt').read_text().splitlines()
             if s.startswith(str(t)+' '))
    assert int(row[3])==support.sum() and abs(float(row[1])-(b-a).mean())<=5.1e-9
    for v,expected in zip(fields[1:],row[6:8],strict=True):
        if support.any():
            assert abs(v[support].mean()-float(expected))<=5.1e-9
        else:
            assert expected=='NA'
    print(t,'seconds signed mm all',f'{(b-a).mean():.9f}','shared',support.sum())
    return support,fields


def main():
    if not __debug__:
        raise SystemExit('Enable assertions')
    controls()
    (a,x),(b,y),(c,z),(d,w)=map(scores,(8,10,14,16))
    print('common exit entry', (a & b).sum(),(a & ~b).sum(),(b & ~a).sum())
    print('channel early late total remove-exits within add-entries min-change max-change up down flat')
    for name,m,n in zip(('mm','roughness','normal'),x,y,strict=True):
        v,counts=split(a,b,m,n)
        back,_=split(b,a,n,m)
        np.testing.assert_allclose(v[3:6],-back[3:6][::-1],rtol=0,atol=EPS)
        print(name,*(f'{k:.9f}' for k in v),*counts)
    for old,new in [((b,y),(c,z)),((c,z),(d,w))]:
        for i,j in zip(old[1],new[1],strict=True):
            assert split(old[0],new[0],i,j) is None
    print('10 to 14 and 14 to 16 unavailable. Signed all-site state retained.')
    print('PASS strata, reversal, original means, missing, disjoint and empty controls')


if __name__=='__main__':
    main()
