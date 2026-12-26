"""Diffuse contrast after per-branch normal storage."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import numpy as np
import offset_material_score as continuous
from offset_codes import encode
from offset_light import energy, lamps, margin

TOL = 1e-12


def contrast(n):
    return (n[1,1]-n[1,0])-(n[0,1]-n[0,0])


def direct(n, lamp):
    light = np.maximum(0, n @ lamp)
    return (light[1,1]-light[0,1])-(light[1,0]-light[0,0])


def score(fields, inside):
    assert fields.shape == (2,2,len(inside),4) and inside.dtype == np.bool_
    assert inside.any()
    n = fields[...,:3]
    coded = (2*encode(fields)[...,:3]-255)/255
    q = coded/np.linalg.norm(coded,axis=-1,keepdims=True)
    bound = min(margin(n),margin(q))
    for vectors in (n,q):
        np.testing.assert_array_equal(contrast(vectors[::-1]),-contrast(vectors))
        assert not contrast(vectors[[0,0]]).any()
    d,s = contrast(n),contrast(q)
    changes = np.stack([d,s,s-d])
    assert np.all(np.abs(changes[:,~inside]) <= TOL)
    expected = energy(changes)
    samples = []
    for lamp in lamps():
        u,v = direct(n,lamp), direct(q,lamp)
        samples.append(np.stack([u,v,v-u]))
    actual = np.array(samples)
    projected = np.einsum('ijk,lk->lij',changes,np.stack(list(lamps())))
    np.testing.assert_allclose(actual,projected,rtol=0,atol=TOL)
    np.testing.assert_allclose(expected,np.mean(actual**2,axis=0),rtol=0,atol=TOL)
    rms = np.sqrt(np.mean(expected[:,inside],axis=1))
    check = np.sqrt(np.mean(actual[:,:,inside]**2,axis=(0,2)))
    np.testing.assert_allclose(rms,check,rtol=0,atol=TOL)
    gap = rms[2]-rms[0]
    assert abs(gap-(check[2]-check[0])) <= TOL
    assert (gap>TOL)==(check[2]-check[0]>TOL)
    return bound,*rms,gap


def collect():
    rows = {}
    def observe(order,name,z,fields,other,inside,emerged):
        assert inside.sum()==73 and len(inside)==221
        for label,source in [('Primary',fields),('Independent',other)]:
            result = score(source,inside)
            if name=='linear':
                assert max(map(abs,result[1:])) <= TOL
            rows[label,order,name] = result
    prior = continuous.collect(observe)
    out = StringIO()
    with redirect_stdout(out):
        continuous.report(prior)
    assert out.getvalue()==Path(__file__).with_name('OffsetMaterialResults.md').read_text()
    assert len(rows)==12
    return rows


def report(rows):
    print('# Diffuse response to the seven-second offset\n')
    print('The [protocol](OffsetLightPlan.md) averages squared projections over the 73 stamped sites '
          'and a 45-degree cone. D uses continuous normals and Q uses decoded bytes. '
          'The gap is RMS(Q−D) minus RMS(D). The bound is the minimum guaranteed lamp dot product.\n')
    print('| Evaluator | Order | Material | Bound | RMS D | RMS Q | RMS error | Gap | Dominates |')
    print('|---|---|---|---:|---:|---:|---:|---:|---|')
    for key,metrics in rows.items():
        verdict = 'yes' if metrics[-1]>TOL else 'no'
        print('| '+' | '.join([*key,*(f'{x:.12f}' for x in metrics),verdict])+' |')
    for label in ('Primary','Independent'):
        passed = all(rows[label,o,'neural'][-1]>TOL for o in ('stamp first','wash first'))
        print(f'\n{label} neural evaluation {"met" if passed else "missed"} the two-order dominance criterion.')
    changes = sum((row[-1]>TOL)!=(rows['Independent',o,m][-1]>TOL)
                  for (label,o,m),row in rows.items() if label=='Primary')
    print(f'\nEvaluator decisions differed in {changes} of six comparisons. '
          'This synthetic test excludes specular response and perceptual judgments.\n')
    print('Run `python contact/offset_light_score.py`.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    report(collect())
