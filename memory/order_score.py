"""Frozen comparison of a correct order flag to an order-blind oracle."""
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'forecast'))
import study as fit


def vector(x):
    rough = fit.material(x,'reference')[...,3]
    return np.concatenate((x[...,None],rough/8),axis=-1)


def run():
    archive = np.loadtxt(ROOT/'memory/radius.txt',skiprows=1)
    scores = (ROOT/'forecast/results.txt').read_text().splitlines()
    states = fit.base.inputs()
    for step in (2,10):
        w,z = fit.inputs(step)
        y = states[step]
        target = vector(y)
        a = archive[archive[:,0]==step]
        lo,hi = a[:,2]+a[:,3],a[:,2]+a[:,4]
        losses = []
        for mode in ('uniform','ordered'):
            pred,same = fit.forecast(w,z,y,mode,8)
            if mode=='uniform':
                mask = same.copy()
                np.testing.assert_array_equal(np.flatnonzero(mask),a[:,1])
                assert mask.sum()==121
                np.testing.assert_allclose(pred[mask,0],pred[mask,1],rtol=0,atol=1e-12)
            else:
                assert not same.any()
            row, = [s.split() for s in scores if s.split()[:2]==[str(step),mode+'8']]
            scalar = fit.response(pred)-fit.response(y)
            assert abs(np.abs(scalar).mean()-float(row[4]))<1e-10
            p = vector(pred)
            error = fit.response(p)-fit.response(target)
            d = np.linalg.norm(error,axis=-1)
            residual = (p-target)[...,1:]*8
            rough = residual[:,:,1]-residual[:,:,0]
            direct = np.sqrt(scalar**2+np.mean(rough**2,axis=-1))
            np.testing.assert_allclose(d,direct,atol=1e-12,rtol=0)
            loss = d.max(axis=1)
            assert abs(loss.mean()-(121*loss[mask].mean()+391*loss[~mask].mean())/512)<1e-12
            losses.append(loss)
        u,o = losses
        assert np.all(u[mask]>=lo-1e-10)
        win = o[mask]<lo-1e-10
        lose = o[mask]>hi+1e-10
        outcome = 'better' if o[mask].mean()<lo.mean()-1e-10 else (
            'worse' if o[mask].mean()>hi.mean()+1e-10 else 'unresolved')
        means = [v.mean() for v in (u[mask],o[mask],lo,hi,u[~mask],o[~mask],u,o)]
        print(step,*[f'{v:.9f}' for v in means],win.sum(),lose.sum(),
              (~(win|lose)).sum(),outcome)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('enable assertions')
    print('step U O L H U_other O_other U_all O_all better worse unresolved decision')
    run()
