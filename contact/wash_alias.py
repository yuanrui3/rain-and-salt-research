"""Equal dry endpoints, unequal responses to a changed starting state."""
from pathlib import Path
import sys
import numpy as np
from local_record import Record,check
from test_local_record import site,realize
from offset_material_score import neural
import reference
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'footprint'))
import replay

POINTS = [(-1,0),(0,0),(1,0),(0,1)]
TOL = 1e-12


def transfers():
    r = Record(255,4)
    def interval(i):
        inputs = tuple(site(tuple(x//(2 if j==i else 1) for x in range(256))) for j in range(4))
        stored = check(r,inputs)
        return np.array([realize(255,c) for c in r.decode(stored)])
    first,second = interval(0),interval(1)
    both = np.take_along_axis(second,first,axis=1)
    try:
        r.encode(tuple(site(row) for row in both))
    except ValueError as exc:
        assert str(exc)=='incompatible'
    else:
        raise AssertionError('unexpected admission')
    x = np.arange(256)
    np.testing.assert_array_equal(first,[x//2,x,x,x])
    np.testing.assert_array_equal(both,[x//2,x//2,x,x])
    return np.stack((both,first))


def material(mode,points,z):
    ids = [reference.POINTS.index(x) for x in points]
    np.testing.assert_array_equal(replay.XY[ids],points)
    y = replay.evaluate(replay.UV[ids],z,100,z>0,replay.NET,mode=mode)
    if mode=='neural':
        direct = neural(points,z,replay.NET)
    elif mode=='reference':
        direct = [reference.surface(x,y,t) for (x,y),t in zip(points,z,strict=True)]
    else:
        assert mode=='base'
        direct = [(0.,0.,1.,.09+.42*t) for t in z]
    np.testing.assert_allclose(y,direct,rtol=0,atol=TOL,equal_nan=False)
    assert np.isfinite(y).all() and np.all((0<=y[:,3])&(y[:,3]<=1))
    np.testing.assert_allclose(np.linalg.norm(y[:,:3],axis=1),1,rtol=0,atol=TOL)
    return y


def main():
    table = transfers()
    difference = table[1]-table[0]
    print('byte mismatches by site',*np.count_nonzero(difference,axis=1))
    print('peak excess units',difference.max())
    starts = np.arange(17)
    index = starts[None,:]+np.array([[0],[8]])
    z = table[:,1,index]
    np.testing.assert_array_equal(z,[index//2,index])
    print('start omitted_exact shortcut stamped_exact shortcut')
    for i in starts:
        print(i,*z[:,:,i].T.flat)
    print('mode start omitted_normal rough stamped_normal rough contrast_normal rough')
    for mode in ('neural','reference','base'):
        dry = material(mode,POINTS,np.zeros(4))
        np.testing.assert_array_equal(dry,np.tile([0,0,1,.09],(4,1)))
        fields = material(mode,[POINTS[1]]*36,z[:,:,:9].reshape(-1)/16).reshape(2,2,9,4)
        np.testing.assert_array_equal(fields[0,0,0],fields[1,0,0])
        e = fields[1]-fields[0]
        contrast = (fields[1,1]-fields[1,0])-(fields[0,1]-fields[0,0])
        np.testing.assert_allclose(contrast,e[1]-e[0],atol=TOL,rtol=0)
        for i in range(9):
            values = [v for row in (e[0,i],e[1,i],contrast[i]) for v in (np.linalg.norm(row[:3]),row[3])]
            print(mode,i,*(f'{v:.12f}' for v in values))


if __name__=='__main__':
    main()
