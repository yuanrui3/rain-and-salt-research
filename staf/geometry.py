"""View-independent lower bounds on directional span. No image inputs."""
import itertools
import math
import numpy as np

EPS = 1e-10
RADII = (0., .01, .05)


def unit(rows):
    lengths = np.linalg.norm(rows, axis=-1, keepdims=True)
    if not np.isfinite(lengths).all() or np.any(lengths == 0):
        raise ValueError('undefined direction')
    return rows/lengths


def smallest(rows):
    return np.linalg.svd(rows, compute_uv=False)[-1]


def centered_min(rows):
    # The centered Gram matrix equals the sum of unordered pairwise
    # outer products divided by row count.
    delta = rows-rows.mean(axis=0)
    gram = sum(np.outer(a-b,a-b) for a,b in itertools.combinations(rows,2))/len(rows)
    values = np.linalg.svd(delta,compute_uv=False)
    independent = np.linalg.eigvalsh(gram)[::-1]
    np.testing.assert_allclose(values**2, independent, atol=2e-13, rtol=1e-12)
    return values[-1]


def validate(points):
    if points.ndim != 2 or points.shape[1] != 3 or not np.isfinite(points).all():
        raise ValueError('invalid coordinates')
    if len(np.unique(points,axis=0)) != len(points):
        raise ValueError('coincident sources')
    unit(points)


def certify(points):
    if points.shape != (5,3):
        raise ValueError('expected five lamps')
    validate(points)
    radii = np.linalg.norm(points,axis=1)
    scale = radii.max()
    a = centered_min(points/scale)
    s = centered_min(unit(points))
    result = []
    for e in RADII:
        movement = 2*math.sin(math.asin(e)/2)
        raw = a/(1+e*radii.min()/scale)
        half = max(0., s-math.sqrt(len(points))*movement)/2
        result.append((raw,half))
    return a,s,np.array(result)


def report(ids,points):
    if points.shape != (6,3) or len(ids)!=6 or len(set(ids))!=6:
        raise ValueError('need six distinct labels')
    validate(points)
    print('excluded centered_position centered_direction light0 half0 light1 half1 light5 half5 positive_LH_0_1_5')
    for k,label in enumerate(ids):
        a,s,bounds = certify(np.delete(points,k,axis=0))
        values = [a,s,*bounds.ravel()]
        print(label,*(f'{x:.10f}' for x in values),''.join('Y' if v>EPS else 'N' for v in bounds.ravel()))
