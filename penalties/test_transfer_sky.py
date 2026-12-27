"""Project each cell before subtracting and compare against the exact curves."""
from fractions import Fraction as F
from pathlib import Path
import numpy as np
import transfer_sky as sky


def controls():
    assert sky.brackets((0,0,0))==[]
    assert sky.brackets((1,-1,0))==[]
    half = F(1,2)
    assert sky.brackets((4,-4,1))==[(half,half)]
    assert sky.brackets((0,2,-1))==[(half,half)]
    assert sky.mismatch((0,0,0),(1,0,1))==(0,0)
    assert sky.mismatch((4,-4,1),(0,0,-1))==(1,1)
    # Higher arm has contrasts +1 and -1, lower has +1/2 in both.
    p,q = (4,-4,F(3,4)),(0,0,F(3,4))
    assert sky.mismatch(p,q)==(half,half)
    assert sky.brackets(p)==[(F(1,4),F(1,4)),(F(3,4),F(3,4))]


def direct(fields,weights,lamp,t):
    def score(light):
        energies = []
        for normals in fields:
            image = np.maximum(0,normals@light)
            change = (image[:,2]-image[:,0])-(image[:,3]-image[:,1])
            energies.append(np.average(np.mean(change**2,axis=1),weights=np.asarray(weights,float)))
        return energies[1]-energies[0]
    z = np.array([0.,0.,1.])
    v = np.array(lamp)/5.
    return score(z*(1-t)+v*t),score(z)*(1-t)+score(v)*t


def verify():
    controls()
    rows = []
    for mode,kind,tag,polys,fields,weights,lamp in sky.cases():
        samples = [F(0),F(1,2),F(1)]
        p,q = polys
        if mode=='continuous' and kind=='transfer':
            (a,b), = sky.brackets(p)
            (c,d), = sky.brackets(q)
            assert d<a and max(b-a,d-c)<=F(1,10**16)
            mid = (a+d)/2
            assert sky.poly(p,mid)>0>sky.poly(q,mid)
            assert d<F(1,20)<a
            samples.extend((mid,F(1,20)))
        else:
            assert not sky.brackets(p) and not sky.brackets(q)
            assert all(sky.poly(x,0)>0 for x in polys)
        for t in samples:
            for result,curve in zip(direct(fields,weights,lamp,float(t)),polys,strict=True):
                ref = float(sky.poly(curve,t))
                assert abs(result-ref)<1e-18 and result*ref>0
        line = sky.format_row(mode,kind,tag,polys)
        # Both directed endpoints round to the reported decimal in each column.
        for curve,word in zip(polys,line.split()[5:7],strict=True):
            for lo,hi in sky.brackets(curve):
                assert all(abs(F(word)-v)<F(1,2*10**10) for v in (lo,hi))
        assert all(abs(F(line.split()[-1])-v)<F(1,2*10**10) for v in sky.mismatch(p,q))
        rows.append(line)
    assert len(set(rows))==16
    return rows


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    output = '\n'.join(verify())
    assert output in Path(__file__).with_name('TransferSky.md').read_text()
    print(output)
