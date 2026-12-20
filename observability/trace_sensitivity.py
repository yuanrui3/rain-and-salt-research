"""Trace-level loss bounds under known phase, probe and frost inputs."""
from pathlib import Path
import sys
import numpy as np

EPS = 1e-12
SIGNS = np.array([-1., 1., 1., -1.])


def same(x, y):
    np.testing.assert_allclose(x, y, atol=EPS, rtol=0, equal_nan=False)


def sign(x):
    return int(x > EPS) - int(x < -EPS)


def validate(a):
    assert np.isfinite(a).all()
    if a.shape[-1] == 3:
        same(np.linalg.norm(a, axis=-1), 1)
        assert a[...,2].min() >= 0
    else:
        assert a.shape[-1] == 1 and a.min() >= 0 and a.max() <= 1


def contrast(a):
    out = np.einsum('k,inkd->ind', SIGNS, a)
    same(out, (a[:,:,1]-a[:,:,0]) - (a[:,:,3]-a[:,:,2]))
    return out


def direct(model, truth):
    # Start from branch errors, square only after forming both differences.
    e = model - truth
    delta = (e[:,:,1]-e[:,:,3]) - (e[:,:,0]-e[:,:,2])
    return np.sum(delta**2, axis=-1).mean(axis=1)


def maximize(c):
    if c.shape[-1] == 1:
        return np.maximum(c[...,0], 0), (c > 0).astype(float)
    # Project onto the upper half-space and normalize, using a tangent
    # witness when the projection is zero.
    a = c.copy()
    a[...,2] = np.maximum(a[...,2], 0)
    length = np.linalg.norm(a, axis=-1)
    a[length == 0] = (1,0,0)
    return length, a / np.where(length > 0, length, 1)[...,None]


def extreme(coeff, values, ids, direction):
    # One independent optimization per site, even if sites share a phase.
    n, nights, cells, dim = coeff.shape
    weights = direction*coeff.reshape(n,nights*cells,dim)
    merged = np.zeros((n,ids.max()+1,dim))
    np.add.at(merged, (np.arange(n)[:,None], ids[None,:]), weights)
    norms, solution = maximize(merged)
    expanded = solution[:,ids].reshape(coeff.shape)
    validate(expanded)
    change = direction*norms.sum(axis=1) - (coeff*values).sum(axis=(1,2,3))
    same(change, (coeff*(expanded-values)).sum(axis=(1,2,3)))
    return change, expanded


def envelope(ref, a, b, z, repeated):
    # Each trace retains all its nights. Different phases need not share inputs.
    phases, nights, cells = z.shape
    assert a.shape == b.shape == ref.shape and cells == 4
    assert ref.shape[1:3] == (nights, cells) and len(ref)%phases == 0
    assert np.isfinite(z).all()
    for v in (ref,a,b):
        validate(v)
    probes = len(ref)//phases
    p, q, r = map(contrast, (a,b,ref))
    la, lb = direct(a,ref), direct(b,ref)
    same(la, ((p-r)**2).sum(axis=2).mean(axis=1))
    same(lb, ((q-r)**2).sum(axis=2).mean(axis=1))
    coeff = -2*(p-q)[:,:,None,:]*SIGNS[None,None,:,None]/nights
    constant = (p*p-q*q).sum(axis=-1).mean(axis=1)
    same(la-lb, constant+(coeff*ref).sum(axis=(1,2,3)))
    changes = np.empty((2,len(ref)))
    completions = np.empty((2,)+ref.shape)
    for f in range(phases):
        rows = slice(f*probes,(f+1)*probes)
        values = ref[rows].reshape(probes,-1,ref.shape[-1])
        _, first, inv = np.unique(z[f].ravel(), return_index=True, return_inverse=True)
        same(values, values[:,first][:,inv])
        ids = inv if repeated else np.arange(inv.size)
        for i,d in enumerate((-1,1)):
            change, sol = extreme(coeff[rows],ref[rows],ids,d)
            changes[i,rows] = change
            completions[i,rows] = sol
            if repeated:
                flat = sol.reshape(values.shape)
                same(flat, flat[:,first][:,inv])
    for i,sol in enumerate(completions):
        same(la-lb+changes[i], direct(a,sol)-direct(b,sol))
    assert changes[0].max() <= EPS and changes[1].min() >= -EPS
    return la.mean(), lb.mean(), changes, completions


def order(gain):
    ids = np.argsort(-gain, kind='stable')
    prefix = np.r_[0.,np.cumsum(np.maximum(0,gain[ids]))]
    # Dynamic program for the best movement at every at-most-k budget.
    best = np.zeros(len(prefix))
    for g in gain:
        best[1:] = np.maximum(best[1:],best[:-1]+g)
    same(best,prefix)
    return ids,prefix


def measure(ref, a, b, z, repeated):
    la, lb, movement, completions = envelope(ref,a,b,z,repeated)
    start = la-lb
    n = len(ref)
    paths = []
    for i,d in enumerate((-1,1)):
        ids,prefix = order(d*movement[i]/n)
        paths.append((ids,start+d*prefix))
    lo,hi = (v for _,v in paths)
    toward = lo if start > 0 else hi
    first = 0 if sign(start) == 0 else next(
        (k for k,v in enumerate(toward) if sign(v) != sign(start)), None)
    checkpoints = {0,1,n}
    if first:
        checkpoints.update((first-1,first))
    for i,(ids,curve) in enumerate(paths):
        for k in checkpoints:
            actual = ref.copy()
            actual[ids[:k]] = completions[i,ids[:k]]
            score = (direct(a,actual)-direct(b,actual)).mean()
            same(score,curve[k])
            assert sign(score) == sign(curve[k])
    result = 'unavailable' if first is None else 'tie' if not sign(toward[first]) else 'reversal'
    return (la,lb,start,lo[1],hi[1],lo[-1],hi[-1],first,result),movement


def pack(a):
    assert a.shape == (512,2,2,64,4)
    return a.reshape(128,4,4,64,4).transpose(1,3,0,2,4).reshape(256,128,4,4)


def run():
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'sensitivity'))
    import transfer as t
    states = t.base.inputs()
    table = t.base.trial.fit(*t.base.trial.training())
    rows = ['phase step id distinct largest_multiplicity']
    scores = ['loss step channel constraint neural table difference one_low one_high all_low all_high first status']
    for step in (2,10):
        y = states[step]
        z = np.stack([y[i::4].reshape(128,4) for i in range(4)])
        for phase,v in enumerate(z):
            _,counts = np.unique(v,return_counts=True)
            rows.append(f'phase {step} {phase} {len(counts)} {counts.max()}')
        raw = (t.study.material(y,'reference'), t.study.material(y,'neural'),
               t.base.trial.table_surface(y,t.study.IDS,table))
        packed = list(map(pack,raw))
        for original,arr in zip(raw,packed,strict=True):
            for j in range(4):
                block = arr[64*j:64*(j+1)]
                same(block.transpose(1,2,0,3).reshape(128,2,2,64,4),original[j::4])
                same(contrast(block).transpose(1,0,2),t.contrast(original[j::4]))
        for label,cols in [('normal',slice(3)),('roughness',slice(3,4))]:
            ref,a,b = (arr[...,cols] for arr in packed)
            for shared in (False,True):
                result,movement = measure(ref,a,b,z,shared)
                if not shared:
                    outer = movement
                else:
                    assert (movement[0] >= outer[0]-EPS).all()
                    assert (movement[1] <= outer[1]+EPS).all()
                numbers = [f'{v:.14e}' for v in result[:7]]
                mode = 'repeated' if shared else 'independent'
                k = '-' if result[7] is None else str(result[7])
                scores.append(' '.join(['loss',str(step),label,mode,*numbers,k,result[8]]))
    return '\n'.join(rows+scores)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    print(run())
