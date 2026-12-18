"""Compare a fitted lookup and an MLP under matched weather and actions."""
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "coupled"))
import run as pairs
from ice import _features, _target, _basis, _unit, evaluate, load_model

KNOTS = 24
STATES = ('finer', 'coarse', 'stream')
RENDERERS = ('procedural', 'lookup', 'neural')


def ridge(x, y):
    return np.linalg.solve(x.T @ x + .001*np.eye(x.shape[1]), x.T @ y)


def basis(x, direction):
    # Dense training design. At inference only two affine terms are needed.
    axis = np.linspace(-1, 1, KNOTS)
    t = np.clip(x @ direction, -1, 1)
    hats = np.maximum(0., 1 - abs(t[:,None] - axis) * ((KNOTS-1)/2.))
    np.testing.assert_allclose(hats.sum(1), 1., atol=1e-12, rtol=0)
    local = hats[:,:,None] * _basis(x, False)[:,None,:]
    return np.column_stack([_basis(x, True), local.reshape(len(x), -1)])


def fit(x, y):
    direction = ridge(_basis(x, False), y[:, 2])[:-1]
    direction /= np.abs(direction).sum()
    coeff = ridge(basis(x, direction), y)
    return direction, coeff


def training():
    rng = np.random.default_rng(7331)
    x = np.vstack([_features(rng.random((256, 2)), np.full(256, state), seed)
                   for seed in range(16) for state in (.1, .25, .4, .6, .8, 1.)])
    assert x.shape == (24576,9)
    y = _target(x)
    return x, y


def table_response(x, table):
    direction, coeff = table
    t = np.clip((x @ direction + 1.) * ((KNOTS-1)/2.), 0., KNOTS-1)
    left = np.minimum(t.astype(int), KNOTS-2)
    mix = (t-left)[:,None]
    knots = coeff[55:].reshape(KNOTS,10,3)
    affine = _basis(x, False)
    def sample(i):
        return np.einsum('bi,bij->bj', affine, knots[i])
    a, b = sample(left), sample(left+1)
    return _basis(x, True) @ coeff[:55] + a + (b-a)*mix


def lookup(uv, frost, seed, mask, table):
    f = _unit(frost, len(uv), 'frost')
    weight = f * _unit(mask, len(uv), 'mask')
    signal = table_response(_features(uv, f, seed), table)
    delta = np.clip(signal, -1.5, 1.5) * weight[:,None]
    n = np.column_stack((.14*delta[:,:2], np.ones(len(uv))))
    n /= np.linalg.norm(n,axis=1,keepdims=True)
    rough = np.clip(.09 + .42*weight + .16*delta[:,2], .04, 1.)
    return np.column_stack([n,rough])


def table_surface(f, ids, table):
    out = np.empty((*f.shape,64,4))
    for offset, uv in enumerate(pairs.coordinates()):
        take = ids % 4 == offset
        state = f[take].ravel()
        obs = lookup(np.tile(uv,(len(state),1)),np.repeat(state,64),100+offset,1.,table)
        out[take] = obs.reshape(take.sum(),2,2,64,4)
    assert np.isfinite(out).all() and np.all((out[...,3] >= .04) & (out[...,3] <= 1))
    np.testing.assert_allclose(np.linalg.norm(out[...,:3],axis=-1),1,rtol=0,atol=1e-12)
    return out


def canonical_quadratic(coeff):
    """Eliminate the four redundant cos² columns using cos² = 1 - sin²."""
    out = coeff.copy()
    i, j = np.triu_indices(9)
    diag = 10 + np.flatnonzero(i == j)
    for sin2, cos2 in zip(diag[:4], diag[4:8]):
        out[9] += out[cos2]
        out[sin2] -= out[cos2]
        out[cos2] = 0
    return out


def check_quadratic(x, y, saved):
    design = _basis(x, True)
    rebuilt = ridge(design, y)
    # Retain the release-wide coefficient bound, then check both the identifiable
    # coefficients and every unmasked output at the stricter original precision.
    np.testing.assert_allclose(rebuilt, saved, atol=2e-6, rtol=1e-5)
    np.testing.assert_allclose(canonical_quadratic(rebuilt), canonical_quadratic(saved),
                               rtol=0, atol=1e-10)
    np.testing.assert_allclose(design @ rebuilt, design @ saved, rtol=0, atol=1e-10)


def verify(x, y, table, net):
    n_mlp = sum(v.size for key,v in net.items() if key.startswith(('w','b')))
    assert n_mlp == 915 and sum(a.size for a in table) == 894
    check_quadratic(x, y, net['procedural'])
    rng = np.random.default_rng(9182)
    uv = rng.random((2048,2))
    f = rng.random(2048)
    points = _features(uv,f,100)
    test = np.vstack((points,np.sign(table[0]),-np.sign(table[0])))
    compare = basis(test,table[0]) @ table[1]
    np.testing.assert_allclose(table_response(test,table), compare, rtol=0,atol=1e-10)
    for state,mask in ((0.,1.),(f,0.)):
        np.testing.assert_array_equal(lookup(uv,state,100,mask,table),evaluate(uv,state,100,mask,net,'base'))
    mask = (uv[:,0] < .5).astype(float)
    obs = lookup(uv,f,100,mask,table)
    np.testing.assert_array_equal(obs[mask==0],evaluate(uv,f,100,mask,net,'base')[mask==0])
    idx = rng.permutation(len(f))
    np.testing.assert_allclose(obs[idx],lookup(uv[idx],f[idx],100,mask[idx],table),atol=1e-10,rtol=0)
    print('PASS same training quadratic, 894 vs 915 scalars, dense vs indexed, order, mask and melt.')


def old_results():
    values = {}
    for line in (ROOT/'coupled/results.txt').read_text().splitlines():
        if line.startswith(('test:', 'longer:')):
            split = line.split(':')[0]
        parts = line.split()
        if len(parts)==6 and parts[0] in STATES and parts[1] in ('neural','procedural'):
            values[split,parts[0],parts[1]] = np.array(parts[2:],dtype=float)
    assert len(values)==12
    return values


def compare(data, net, table):
    np.testing.assert_array_equal(data['group'],np.repeat(np.arange(768),2))
    np.testing.assert_array_equal(data['split'],np.repeat(['train','test','longer'],[1024,256,256]))
    np.testing.assert_array_equal(data['wet_first'],np.tile([True,False],768))
    previous = old_results()
    print('Columns: idle roughness MAE, idle angular MAE (degrees), order effect MAE, heater effect MAE')
    for split in ('test','longer'):
        use = data['split']==split
        ids = data['group'][use][::2]
        states = {s: data[s][use,1:].reshape(128,2,2) for s in (*STATES, 'unordered')}
        unordered = table_surface(states['unordered'],ids,table)
        np.testing.assert_allclose(unordered[:,0],unordered[:,1],rtol=0,atol=1e-12)
        target = pairs.surface(states['finer'],ids,'reference',net)
        e = {}
        print(f'\n{split}: 128 nights')
        def fmt(v):
            return ' '.join(f'{x:+.8f}' for x in v)
        for state in STATES:
            for renderer in RENDERERS:
                sample = (table_surface(states[state],ids,table) if renderer=='lookup' else
                          pairs.surface(states[state],ids,renderer,net))
                errors = pairs.errors(sample,target)
                e[state,renderer] = errors
                if renderer!='lookup':
                    np.testing.assert_allclose(errors.mean(0),previous[split,state,renderer],rtol=0,atol=5.0001e-8)
                print(f'{state:7} {renderer:10} {fmt(errors.mean(0))}')
        change = (e['stream','neural']-e['finer','neural']).mean(0)
        print('Streaming minus 2s with neural',fmt(change))
        ix = np.random.default_rng(5517).integers(0,128,(5000,128))
        for state in STATES:
            d = e[state,'neural']-e[state,'lookup']
            lo, hi = np.quantile(d[ix].mean(axis=1),[.025,.975],axis=0)
            print(state,'neural minus lookup')
            print('  mean ',fmt(d.mean(0)))
            print('  2.5% ',fmt(lo))
            print(' 97.5% ',fmt(hi))
            print('  Renderer difference smaller than state change:',abs(d.mean(0)) < abs(change))
            print('  All four favor neural with intervals:',np.all(hi<0))
    print('PASS unordered input, bounded output, unit normals, pair order, 12 published means x 4 measures.')


if __name__=='__main__':
    model = load_model()
    x, y = training()
    fitted = fit(x,y)
    verify(x,y,fitted,model)
    with np.load(ROOT/'dynamics/predictions.npz',allow_pickle=False) as archive:
        compare(archive,model,fitted)
