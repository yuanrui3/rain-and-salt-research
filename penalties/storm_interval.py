"""Fixed-fold replay. One interval per storm and model, both schedules included."""
from pathlib import Path
from math import fsum
import numpy as np
import study

TOL = 1e-9


def sign(x):
    return (x > TOL).astype(int) - (x < -TOL).astype(int)


def calculate(q, ref):
    p = study.SURFACE.mm(q)
    z = study.SURFACE.mm(ref)
    target = z[:,0]-z[:,1]
    early, late = p[:,0]-p[:,1], p[:,2]-p[:,3]
    d = abs(early-late)
    gap = np.maximum(0, np.maximum(np.minimum(early,late)-target, target-np.maximum(early,late)))
    ae, al = abs(early-target), abs(late-target)
    mean = (ae+al)*.5
    out = np.column_stack((d,gap,mean,ae,al))
    assert np.isfinite(out).all()
    for row,cells,reference in zip(out,q,ref,strict=True):
        a,b,c,e = [min(float(cell[0]),0) for cell in cells]
        u,v = [min(float(cell[0]),0) for cell in reference]
        left = fsum((b,-a,u,-v))
        right = fsum((e,-c,u,-v))
        width = abs(left-right)
        outside = min(abs(left),abs(right)) if left*right>0 else 0
        oracle = [width,outside,width/2+outside,abs(left),abs(right)]
        assert max(abs(row-oracle)) <= 1e-12
    return out


def compare(high,base):
    delta = high-base
    x,y = sign(delta[:,0]),sign(delta[:,2])
    cells = (x+1)*3+y+1
    mask = cells==2
    assert np.all(delta[mask,1] > -delta[mask,0]/2)
    rms = lambda a: np.sqrt(np.mean(a[:,0]**2))
    shifts = [rms(high)-rms(base), delta[:,0].mean()/2, delta[:,1].mean(), delta[:,2].mean()]
    contributions = [fsum(delta[x==k,2])/len(x) for k in (-1,0,1)]
    assert abs(sum(shifts[1:3])-shifts[3]) < 1e-12
    assert abs(fsum(contributions)-shifts[3]) < 1e-12
    return cells, np.array(shifts+contributions)*1000


def replay():
    x,folds,ref,fine,models = study.inputs()
    models.update(study.crossfit(x,folds,ref))
    data = [r.split() for r in (Path(study.__file__).parent/'weather.txt').read_text().splitlines()]
    def lookup(*keys):
        values, = [r[len(keys):] for r in data if r[:len(keys)]==list(keys)]
        return list(map(float,values))
    results = {}
    for label,target,col in [('10s',ref,3),('2s',fine,8)]:
        scores = {}
        for name in ('both','main','scaled','coarse'):
            a = calculate(models[name],target)
            assert a.shape==(164,5)
            rms = np.sqrt(np.mean(a[:,0]**2))
            assert abs(rms-lookup('modes',name,'ice')[-1]) <= 1.01e-9
            for i,t in enumerate(('average','early','late')):
                assert abs(a[:,2+i].mean()-lookup('errors',name,t)[col]) <= 1.01e-9
            scores[name] = a
        for control in ('main','scaled','coarse'):
            results[label,control] = compare(scores['both'], scores[control])
    return results


def report(results):
    yield 'ref control D_A_cells_LL_to_HH delta_RMS_D half_mean_D mean_G mean_A by_D_L_T_H_um'
    for (label,control),(cells,shifts) in results.items():
        counts = np.bincount(cells,minlength=9)
        yield ' '.join([label,control,*map(str,counts),*(f'{v:.8f}' for v in shifts)])
    for control in ('main','scaled','coarse'):
        a,b = [results[k,control][0] for k in ('10s','2s')]
        assert np.array_equal(a//3,b//3)
        yield f'changed {control} {np.count_nonzero(a!=b)}'


if __name__=='__main__':
    print(*report(replay()),sep=chr(10))
