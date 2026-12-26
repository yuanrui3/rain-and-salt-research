"""Registered fields from two histories with matching save-time appearance."""
import numpy as np
from restart_distance import distance,events,timing
from restart_score import replay,surface
from state_replay_score import material
from state_replay import support


def compare(fields,active):
    a,b,reset = fields
    np.testing.assert_array_equal(a[0],b[0])
    np.testing.assert_array_equal(a[0],reset[0])
    inst,total = distance(a,b)
    flags = events(inst)
    assert not flags[~active[:2].any(axis=0)].any()
    mid = (a+b)/2
    for x in (a,b):
        assert abs(distance(x,mid)[1]-total/2)<=1e-12
    errors = [distance(x,reset)[1] for x in (a,b)]
    assert max(errors)+1e-12>=total/2
    return flags,(total,total/2,*errors)


def evaluate(f,g):
    active = (f*g)>0
    results = []
    for method in ('First','Second'):
        n,r = material(f,g,method)
        assert n.shape==(*f.shape,16,3) and r.shape==(*f.shape,16)
        np.testing.assert_allclose(np.linalg.norm(n,axis=-1),1,atol=1e-12,rtol=0)
        np.testing.assert_array_equal(r[~active],.09)
        np.testing.assert_array_equal(n[~active],np.broadcast_to([0,0,1],n[~active].shape))
        results.append((compare(n,active),compare(r[...,None],active)))
    for (flags,x),(other,y) in zip(*results,strict=True):
        np.testing.assert_array_equal(flags,other)
        np.testing.assert_allclose(x,y,atol=1e-12,rtol=0)
    (nf,ns),(rf,rs) = results[0]
    return ([timing(row)[0] for row in active],timing(nf),timing(rf),timing(nf&rf),ns,rs)


def collect():
    rows = {}
    for step in (0,10):
        records = replay(step)
        q = np.stack([row[0] for row in records])
        codes = np.stack([row[1] for row in records])
        g = np.array([[support(int(j)) for j in row] for row in codes[...,0]])
        continuous = .85*q[...,1]*surface.smooth(np.maximum(-q[...,0],0.)/1.6)
        np.testing.assert_array_equal(np.floor(255*continuous+.5),codes[...,2])
        for kind,f in [('Byte',codes[...,2]/255.),('Continuous',continuous)]:
            rows['Exact' if step==0 else '10 s',kind] = evaluate(f,g)
    return rows


def report(rows):
    def line(*cells):
        print('| '+' | '.join('missing' if v is None else str(v) for v in cells)+' |')
    print('# Shading after identical liquid saves\n')
    print('The [protocol](RestartMaterialPlan.md) uses the [two warm orders](RestartResults.md) '
          'and a zero-heat reset. Times in seconds start at the save. Mild and strong name the first warm hour. '
          'The first three times measure positive support times frost. The remaining columns compare the two histories '
          'at 721 observations, with a distance threshold of 10⁻¹⁰.\n')
    line('Solver','Frost','Mild','Strong','Reset','Normal first','Count','Roughness first','Count','Both first','Count')
    line('---','---',*(['---:']*9))
    for (solver,kind),(active,n,r,both,_,_) in rows.items():
        line(solver,kind,*active,*n,*r,*both)
    passed = all(row[3][1]>0 for key,row in rows.items() if key[1]=='Byte')
    print('\nBoth channels separated simultaneously with byte frost under both solvers' if passed else
          '\nSimultaneous separation failed for at least one solver with byte frost',end='.\n\n')
    print('Distances below are RMS over time and registered sites. Normal distances use chord length. '
          'The floor applies to the larger of the two errors of any common deterministic trajectory.\n')
    line('Solver','Frost','Channel','Distance','Floor','Reset vs mild','Reset vs strong')
    line('---','---','---','---:','---:','---:','---:')
    for key,row in rows.items():
        for channel,stats in zip(('Normal','Roughness'),row[-2:],strict=True):
            line(*key,channel,*(f'{x:.9f}' for x in stats))
    print('\nThis synthetic comparison does not measure visibility. Keeping heat can distinguish the two saves. '
          'Run `python normal-geometry/restart_material_score.py`.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    report(collect())
