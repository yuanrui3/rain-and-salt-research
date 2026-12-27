"""Paired gain sensitivity at a common closing time."""
from collections import Counter
from pathlib import Path
import numpy as np
import study
import window_grid as grid
from window_scores import INDICES, direction

GROUPS = dict(common='0000', history='0101', schedule='0011', row='0123')
BUDGETS = (0.,.0001,.001,.01)
MODES = ('reference','neural')
KINDS = ('interaction','pooled')


def images(k, mode, model):
    z = grid.saved(k)
    times,_ = grid.crossings(k,z)
    def image(t,byte=False):
        f = grid.sample(k,z,t)
        if byte:
            f = np.rint(255*f)/255
        m = np.stack([study.evaluate(study.UV,x,0,1,model,mode) for x in f])
        return study.shade(m).reshape(4,64)
    obs = [grid.trailing.integrate(h,times,image,lambda t:image(t,True))[0]
           for h in (90,120)]
    return obs[0],obs[1],image(0)


def project(x,kind):
    if kind=='pooled':
        return x
    assert kind=='interaction'
    return np.array([-1,1,1,-1])@x


def rms(x):
    return np.sqrt(np.mean(x*x))


def interval(fields,kind,key,e):
    a,b,t = fields
    u,v = project(a-t,kind),project(b-t,kind)
    delta = np.mean((v-u)*(v+u))
    rate = 0.
    for label in sorted(set(key)):
        group = np.array([c==label for c in key])[:,None]
        rate += abs(2*np.mean((u-v)*project(t*group,kind)))
    return delta-e*rate,delta+e*rate


def classify(nominal,lo,hi):
    assert np.isfinite([lo,hi]).all() and lo<=hi
    left,right = lo < -1e-16,hi > 1e-16
    if nominal=='tie':
        return ('tie-both' if left and right else 'tie-lower' if left
                else 'tie-higher' if right else 'tie')
    if left and right:
        return 'both'
    if (nominal=='higher' and lo>1e-16) or (nominal=='lower' and hi< -1e-16):
        return 'retain'
    return 'unresolved'


def run(oracle=None):
    path = Path(grid.__file__).with_name('window.txt')
    baseline = {(m,int(k),int(h)):tuple(map(float,values[:2]))
                for m,k,h,ref,*values in map(str.split,path.read_text().splitlines())
                if ref=='close'}
    model = study.load_model()
    for mode in MODES:
        counts = Counter()
        for k in INDICES:
            fields = images(k,mode,model)
            direct = oracle(k,mode,fields) if oracle else None
            for j,kind in enumerate(KINDS):
                errors = [rms(project(x-fields[2],kind)) for x in fields[:2]]
                expected = [baseline[mode,k,h][j] for h in (90,120)]
                study.same(errors,expected)
                nominal = direction(errors[1]-errors[0])
                assert nominal==direction(expected[1]-expected[0])
                for group,key in GROUPS.items():
                    for e in BUDGETS:
                        lo,hi = interval(fields,kind,key,e)
                        outcome = classify(nominal,lo,hi)
                        if direct:
                            pair = direct(kind,group,e)
                            np.testing.assert_allclose(pair,[lo,hi],atol=1e-17,rtol=0)
                            assert classify(nominal,*pair)==outcome
                        counts[kind,group,e,outcome]+=1
                        if k==10 and j==0 and e==.001:
                            print(mode,k,group,f'{lo:.8e}',f'{hi:.8e}')
        for (kind,group,e,outcome),n in sorted(counts.items()):
            print(mode,kind,group,e,outcome,n)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
