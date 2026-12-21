"""Build survey graphs directly, check spectra, attain both endpoints."""
from itertools import combinations
from math import cos, pi, sqrt
from statistics import mean, stdev

import numpy as np

from bounds import HERE, check_moments, schedules, spectrum, interval


def graph_edges(name, observed):
    expected = {
        'all': [1,2,3,4,5,10,15,20,25,30,35,40],
        'next': [1,2,3,4,5,10,15,20,25,30,35,40],
        'table9': [1,5,10,15,20,25,30,35,40],
        'tens': [10,20,30,40]
    }
    assert list(observed) == expected[name]
    v = expected[name]
    return list(combinations(v,2)) if name == 'all' else list(zip(v, v[1:]))


def incidence(edges, ids):
    mat = np.zeros((len(edges),len(ids)))
    for row,(i,j) in zip(mat,edges,strict=True):
        assert 0 < i < j and i in ids and j in ids
        row[ids.index(i)],row[ids.index(j)] = -1,1
    return mat


def rms(x, edges):
    return sqrt(mean((x[j]-x[i])**2 for i,j in edges))


def replay():
    ids = [1,2,3,4]+list(range(5,41,5))
    mu, _ = check_moments()
    # Orthonormal basis of the zero-mean space from an independent QR.
    basis, _ = np.linalg.qr(np.ones((12,1)), mode='complete')
    q = basis[:,1:]
    saved = (HERE/'results.txt').read_text().splitlines()[2:]
    assert len(saved) == 4
    for (name, visits), row in zip(schedules(), saved, strict=True):
        edges = graph_edges(name,visits)
        mat = incidence(edges,ids)
        L = mat.T @ mat
        eig = np.linalg.eigvalsh(q.T @ L @ q)
        k, a, b = spectrum(name,visits)
        assert k == len(edges) and len(eig) == 11
        np.testing.assert_allclose(eig[[0,-1]], [a,b], atol=1e-11, rtol=0)
        m = len(visits)
        analytic = [12]*11 if name=='all' else [0]*(12-m)+[
            2-2*cos(pi*j/m) for j in range(1,m)]
        np.testing.assert_allclose(eig, analytic, rtol=0, atol=1e-11)
        assert row.split()[:3] == [name,str(len(visits)),str(k)]
        values = interval(name,visits)[1:]
        np.testing.assert_allclose(list(map(float,row.split()[3:])),values,rtol=0,atol=5.1e-10)
        for upper,target in enumerate(values[:2]):
            # Explicit cosine histories, or one isolated impulse for zero.
            n = len(visits)
            if not upper and n < len(ids):
                z = [float(p == 2) for p in ids]
                assert 2 not in visits
            else:
                freq = n-1 if upper else 1
                z = [cos(pi*freq*(visits.index(p)+.5)/n) if p in visits else 0. for p in ids]
            y = [mu + .044903*1000*(v-mean(z))/stdev(z) for v in z]
            assert abs(mean(y)-mu) < 1e-10 and abs(stdev(y)-44.903) < 1e-10
            assert abs(mean(y)*sqrt(12)/stdev(y) - 5.033778) < 1e-10
            for shift in (0,-mu,123):
                h = {p:v+shift for p,v in zip(ids,y,strict=True)}
                assert abs(rms(h,edges)-target) <= 1e-9
    print('PASS incidence spectra, eight attaining histories and constant shifts')


def tests():
    edges = [(1,2),(2,3),(3,4)]
    assert rms(dict.fromkeys(range(1,5),3),edges) == 0
    assert rms({i: (-1)**i for i in range(1,5)},edges) == 2
    assert rms({1:0,2:5,3:0,4:0},[(1,3),(3,4)]) == 0
    for altered in [(0,10,20,30,40),(0,10,20,30),(10,20,40),(10,30,20,40)]:
        try:
            graph_edges('tens',altered)
        except AssertionError:
            continue
        raise AssertionError(altered)
    print('PASS flat, alternating, isolated and four incorrect supports')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    tests()
    replay()
