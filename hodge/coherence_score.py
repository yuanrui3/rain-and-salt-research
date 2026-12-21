"""Recover within- and across-block products on the fixed stamp archive."""
from itertools import product
import numpy as np
from coherence import decision,decompose
import block_score as s


def direct(linear,chart,origin):
    # Order is centre, then axial and diagonal neighbours. Block identity
    # uses an explicit pair of integer coordinates for each footprint sample.
    x,y = origin
    offsets = sorted(product((-1,0,1),repeat=2),key=lambda z:sum(map(abs,z)))
    centres = list(product(range(1,16),range(1,12)))
    sites = [[(i+di,j+dj) for di,dj in offsets] for i,j in centres]
    rows = np.array([[13*i+j for i,j in row] for row in sites])
    ids = np.array([[(i+x)//4*4+(j+y)//4 for i,j in row] for row in sites])
    factors = np.array([196,14,14,14,14,1,1,1,1],float)/256
    centre = np.mean(linear[rows[:,0]]**2-chart[rows[:,0]]**2)
    parts = np.zeros(3)
    for i in range(9):
        for j in range(i+1):
            p,q = rows[:,i],rows[:,j]
            gap = (linear[p]*linear[q]-chart[p]*chart[q]).mean(axis=1)
            z = factors[i]*factors[j]*gap/165
            if i==j:
                parts[0] += z.sum()
            else:
                same = ids[:,i]==ids[:,j]
                parts[1] += 2*z[same].sum()
                parts[2] += 2*z[~same].sum()
    return centre,*parts


def summary(linear,chart,origin):
    point = decompose(linear,chart,origin,0)
    assert all(point[i]==0 for i in (1,2,5,6))
    terms = decompose(linear,chart,origin,5)
    np.testing.assert_allclose([point[0],*terms[:3]],direct(linear,chart,origin),
                               atol=1e-16,rtol=1e-10)
    return point[0],*terms


def prior():
    out = {}
    for line in (s.HERE/'block.txt').read_text().splitlines():
        p = line.split()
        if p[:2]==['light','8'] and p[3] in ('Chart','Linear'):
            key = p[2],p[3],(int(p[4]),int(p[5])),int(p[6]),p[7]
            assert key not in out
            out[key] = float(p[-1])
    assert len(out)==384
    return out


def run(material,source,archive):
    from coherence import weights
    from pair_light_controls import comparison
    normals,rough = source[:,:,:3],source[:,:,3]
    target,_ = s.light(normals,rough)
    for origin in s.codec.ORIGINS:
        residual = {}
        for mode in ('Linear','Chart'):
            data = s.codec.encode(normals,mode,origin)
            uv,result = s.codec.decode(data,mode,origin)
            s.verify(data,mode,origin,uv,result)
            img,_ = s.light(result,rough)
            residual[mode] = ((img[1]-img[0])-(target[1]-target[0])).reshape(221,12)
        for group,ids in s.GROUPS.items():
            pair = [residual[m][:,ids] for m in ('Linear','Chart')]
            values = summary(*pair,origin)
            old = []
            for width,diff in ((0,values[0]),(5,values[5])):
                rms = [np.sqrt(np.mean((weights(width)@e)**2)) for e in pair]
                stored = [archive[material,m,origin,width,group] for m in ('Linear','Chart')]
                np.testing.assert_allclose(rms,stored,atol=1e-12,rtol=0)
                np.testing.assert_allclose(diff,rms[0]**2-rms[1]**2,atol=1e-16,rtol=1e-10)
                assert comparison(*rms)==comparison(*stored)
                old.append(comparison(*stored))
            yield (material,*origin,group,*map(s.fmt,values),
                   *(decision(values[k]) for k in (0,1,4,5)),*old)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    from pair_light_score import references
    stored = prior()
    records = [row for t,m,source,_ in references() if t==8 for row in run(m,source,stored)]
    assert len(records)==96
    for row in records:
        print(*row)
