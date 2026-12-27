"""Explicit five- and six-site census with an independent signed energy calculation."""
from itertools import product,combinations
from pathlib import Path
from math import fsum,sqrt
import numpy as np
from storm_sites import ALL,PANEL,EPS,collect,evaluate
from moving_sites import POLICIES,extrema,report


def matrix(sites,k):
    idx=np.array(list(combinations(sites,k)))
    return idx


def rms_range(x,y,sites,k):
    idx=matrix(sites,k)
    a,b=[np.sqrt(v[idx].mean(axis=1)) for v in (x,y)]
    delta=b-a
    return delta,(int(sum(delta< -EPS)),int(sum(abs(delta)<=EPS)),int(sum(delta>EPS)))


def check_fixed(x,y,output):
    full,six,loss,five_count,six_count,span=output
    for selection,result in [(ALL,full),(PANEL,six)]:
        a,b=[np.sqrt(np.mean(v[list(selection)])) for v in (x,y)]
        np.testing.assert_allclose([a,b,b-a],result,rtol=1e-10,atol=1e-17)
    drop,_=rms_range(x,y,PANEL,5)
    # Lexicographic five-element subsets omit the last site first.
    np.testing.assert_allclose([min(drop),max(drop)],loss[:2],rtol=1e-10)
    assert loss[2]==PANEL[::-1][drop.argmin()] and loss[3]==sum(drop>EPS)
    for k,expected in [(5,five_count),(6,six_count)]:
        assert rms_range(x,y,ALL,k)[1]==expected==(0,0,len(matrix(ALL,k)))
    np.testing.assert_allclose([min(y-x),max(y-x)],span,rtol=1e-10)
    assert span[0]/(sqrt(max(x))+sqrt(max(y)))>EPS


def check_moving(x,y,u,v):
    for label,sites,k in POLICIES:
        cols=matrix(sites,k)
        # Enumerate each admissible subset in each storm. Use separate
        # per-method sums before differencing the subset scores.
        brute=np.array([v[i,cols].mean(axis=1)-u[i,cols].mean(axis=1) for i in range(len(u))])
        low,high=extrema(x,y,sites,k)
        for (delta,rms,idx),target in zip((low,high),(brute.min(axis=1),brute.max(axis=1))):
            assert idx.shape==(164,k)
            assert all(len(set(s))==k and set(s)<=set(sites) for s in idx)
            actual=[fsum(v[i,j]-u[i,j] for j in row)/k for i,row in enumerate(idx)]
            np.testing.assert_allclose(actual,target,rtol=1e-9,atol=1e-18)
            np.testing.assert_allclose(delta,fsum(target)/164,rtol=1e-10,atol=1e-18)
            a,b=[sqrt(fsum(w[i,j] for i,row in enumerate(idx) for j in row)/(164*k)) for w in (u,v)]
            assert abs(b-a-rms)<1e-15 and abs(rms)>EPS
        if label=='5/6':
            fixed,_=rms_range(x.mean(axis=0),y.mean(axis=0),PANEL,5)
            check=np.sqrt(v[:,cols].mean(axis=(0,2)))-np.sqrt(u[:,cols].mean(axis=(0,2)))
            np.testing.assert_allclose(check,fixed,atol=1e-15)
            assert np.all(brute.mean(axis=0)>0)
    return True


def validate(energies,details):
    fixed=[]
    bounds=[]
    for tag,name in product(('byte','continuous'),('rough','normal')):
        keys=[(m,tag,name) for m in ('main','both')]
        x,y=[energies[key][0] for key in keys]
        u,v=[details[key][1] for key in keys]
        check_fixed(u.mean(axis=0),v.mean(axis=0),evaluate(x,y))
        assert check_moving(*(details[key][0] for key in keys),u,v)
        a,b,l,*_=evaluate(x,y)
        values=' | '.join(f'{z*1e6:.4f}' for z in (*a,*b,*l[:2]))
        fixed.append(f'| {tag} | {name} | {values} | {l[2]} |')
        bound=(y-x).min()/(sqrt(max(x))+sqrt(max(y)))
        bounds.append(f'| {tag} | {name} | {(y-x).min():.6e} | {(y-x).max():.6e} | {bound:.6e} |')
        print('PASS',tag,name)
    moving=[]
    for t,c,label,a,b,u,v in report(details):
        moving.append(f'| {t} | {c} | {label} | {a:.6e} | {b*1e6:.4f} | {u:.6e} | {v*1e6:.4f} |')
        assert u>0 and v>EPS
        reverse=label in ('5/16','1/16') or (label,t,c)==('5/6','continuous','normal')
        assert (a<0)==reverse and (b< -EPS)==reverse
    for doc,rows in [('StormSites.md',fixed+bounds),('MovingSites.md',moving)]:
        text=Path(__file__).with_name(doc).read_text()
        assert rows==[line for line in text.splitlines() if line.startswith(('| byte |','| continuous |'))]


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    details={}
    validate(collect(Path(__file__).resolve().parents[1],details),details)
    from test_storm_switch import validate as switches
    switches(details)
    import influence
    from test_group_sites import validate as categories
    categories(details,influence.audit.POND.generate('train')[1])
    from test_joint_sites import validate as joint,extensions
    root=Path(__file__).resolve().parents[1]
    joint(root,details)
    extensions(root,details)
    from test_pool_sites import validate as pooling
    pooling(root,details)
