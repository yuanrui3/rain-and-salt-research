"""Evaluate the seven-second offset after the material protocol is public."""
from math import sin, cos, tau
from pathlib import Path
import sys
import numpy as np
from offset_metrics import verify, TOL


def neural(points,z,net):
    waves = [(3.1,1.7),(-1.9,5.7),(7.9,-2.3),(6.4,8.2)]
    phases = tau*np.random.default_rng(100).random(4)
    features = []
    for (x,y),f in zip(points,z,strict=True):
        uv = ((2*x+17)/34,(2*y+13)/26)
        angles = [tau*(a*uv[0]+b*uv[1])+p for (a,b),p in zip(waves,phases)]
        features.append([sin(t) for t in angles]+[cos(t) for t in angles]+[2*f-1])
    hidden = np.array(features)
    for k in ('1','2','3'):
        hidden = np.einsum('ij,jk->ik',hidden,net['w'+k])+net['b'+k]
        if k!='3':
            hidden = np.tanh(hidden)
    dx,dy,r = np.clip(hidden,-1.5,1.5).T
    a,b = .14*z*dx,.14*z*dy
    inv = 1/np.sqrt(1+a*a+b*b)
    return np.column_stack((a*inv,b*inv,inv,np.clip(.09+z*(.42+.16*r),.04,1)))


def films(replay,ref,first):
    data = np.empty((2,2,221))
    for hit in (False,True):
        values,flag = replay.replay(first,hit,7,1)
        assert flag==hit
        for i,(x,y) in enumerate(ref.POINTS):
            base = 4 if y>=0 else 0
            dose = 8 if hit and ref.inside(x,y) else 0
            divisor = 2 if x<=0 else 1
            units = base//divisor+dose if first else (base+dose)//divisor
            assert values[i]==units/16
            data[0,int(hit),i] = values[i]
            data[1,int(hit),i] = replay.scalar(x,y,first,hit,7)
    assert np.all((data>=0)&(data<=1)) and np.all(data[1]-data[0]==1/16)
    np.testing.assert_array_equal(data[1,1]-data[1,0],data[0,1]-data[0,0])
    return data


def collect(observer=None):
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'footprint'))
    import replay
    import reference as ref
    assert tuple(map(tuple,replay.XY))==tuple(ref.POINTS)
    inside = np.array([ref.inside(x,y) for x,y in ref.POINTS])
    results = {}
    for first in (False,True):
        depths = films(replay,ref,first)
        emerged = (depths[0,0]==0)&(depths[0,1]>0)
        assert np.array_equal(inside,depths[0,1]>depths[0,0])
        for name,mode in [('neural','neural'),('analytic','reference'),('linear','base')]:
            fields = np.empty((2,2,len(inside),4))
            other = np.empty_like(fields)
            for i,j in np.ndindex(2,2):
                z = depths[i,j]
                fields[i,j] = replay.evaluate(replay.UV,z,100,z>0,replay.NET,mode=mode)
                if mode=='neural':
                    other[i,j] = neural(ref.POINTS,z,replay.NET)
                elif mode=='reference':
                    other[i,j] = [ref.surface(x,y,f) for (x,y),f in zip(ref.POINTS,z)]
                else:
                    other[i,j] = [(0,0,1,.09+.42*f) for f in z]
            r,n,joint = verify(fields,other,inside,emerged)
            if mode=='base':
                assert max(r[1],n[1])<=TOL
            if observer is not None:
                observer('wash first' if first else 'stamp first',name,
                         depths.copy(),fields.copy(),other.copy(),inside.copy(),emerged.copy())
            results['wash first' if first else 'stamp first',name] = (
                int(inside.sum()),int(emerged.sum()),r,n,joint)
    return results


def report(data):
    print('# Does the offset cancel after shading?\n')
    print('The [protocol](OffsetMaterialPlan.md) compares stamped minus omitted '
          'at seven seconds with and without the common 1/16 mm offset. '
          'RMS and maxima use all 221 sites. The subgroup counts sites that '
          'were dry without the stamp and wet with it before the offset. '
          'The last column counts sites where the roughness and normal contrasts both changed by more than 10⁻¹².\n')
    print('| Order | Material | Channel | RMS | Maximum | Changed / ellipse | Changed / subgroup | Both / ellipse |')
    print('|---|---|---|---:|---:|---:|---:|---:|')
    for (order,name),(total,sub,r,n,both) in data.items():
        for channel,(rms,peak,count,new) in [('roughness',r),('normal',n)]:
            print(f'| {order} | {name} | {channel} | {rms:.12f} | {peak:.12f} | '
                  f'{count} / {total} | {new} / {sub} | {both} / {total} |')
    verdicts = []
    for order in ('stamp first','wash first'):
        total,_,_,_,both = data[order,'neural']
        verdicts.append(2*both>total)
    verdict = 'met' if all(verdicts) else 'missed'
    print(f'\nThe neural comparison {verdict} the two-order majority criterion. '
          'The test measures numerical sensitivity and does not assess visibility.\n')
    print('Run `python contact/offset_material_score.py` from the repository root.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    report(collect())
