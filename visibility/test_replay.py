"""Constructed checks for a complete replay with no training data."""
from contextlib import redirect_stdout
from fractions import Fraction as Q
from io import StringIO
from unittest.mock import patch
import numpy as np
import measure as M


def test():
    # Invented event. Probe both intervals by placing heat at their centres.
    w = np.tile([.2,.5,1920.,-3.,1.,0.,0.,0.,0.,80.,0.],(6,1))
    a,b,d,k = (v[0] for v in M.cell.rates(w))
    assert a<0 and 0<d<1 and 0<k<1
    x,y = 8/60,24/60
    lo,mid,hi = -a*x,-a*y,-a*(x+y+b*x*y)
    z = np.array([[(lo+mid)/2,0],[(mid+hi)/2,0],[-2,.2],[-1.,.1],[2*hi,0],[3*hi,0]])
    original = (w.copy(),z.copy())
    records,arrays,depth = M.replay(z,w)
    assert [r[0] for r in records]==['first','second']+['outside']*4
    assert records[0][1][2]<records[0][2][2]
    assert records[1][1][2]>records[1][2][2]
    assert all(record[1][1:]==record[2][1:] for record in records[2:])
    assert np.array_equal(w,original[0]) and np.array_equal(z,original[1])
    assert depth.shape==(3,2,2) and arrays[0].shape==depth.shape
    for history,(_,early,late,g) in enumerate(records):
        pair,order = divmod(history,2)
        for schedule,state in enumerate((early,late)):
            loc = pair,order,schedule
            assert abs(float(state[1])-depth[loc])<1e-12
            assert abs(float(state[3])-arrays[0][loc])<1e-12
            assert abs(float(g)-arrays[2][loc])<1e-12
    summary = M.summarize(records)
    M.verify(records,summary)
    fields = M.evaluate(*arrays,M.surface.material)
    assert len(fields)==16 and summary[0]['all']['both']==2
    assert summary[2][0][0]==2 and summary[2][1][0]==1
    out = StringIO()
    with redirect_stdout(out):
        M.emit(summary,fields)
    lines = out.getvalue().splitlines()
    assert sum(s.startswith('render ') for s in lines)==16
    assert sum(s.startswith('input ') for s in lines)==4
    assert 'all 6 2 2 2 2' in lines
    # A corrupted mask byte on the zero plateau must fail even if it
    # produces exactly the same clipped mask.
    original_pack = M.surface.packed
    assert original_pack(M.cell.advance(z,w,10))[-1,0]==0
    def corrupt(state):
        packed = original_pack(state)
        if state.ndim==2:
            packed[-1,0]=1
        return packed
    with patch.object(M.surface,'packed',corrupt):
        try:
            M.replay(z,w)
        except AssertionError:
            pass
        else:
            raise AssertionError('accepted a changed coverage byte')
    def changed(*args):
        band,early,late = original_step(*args)
        return band,early,(*late[:-1],Q(1))
    original_step = M.exact
    with patch.object(M,'exact',changed):
        try:
            M.replay(z,w)
        except AssertionError:
            pass
        else:
            raise AssertionError('accepted corrupted frost')


if __name__=='__main__':
    test()
    print('PASS fabricated histories, schedule orientation and corruptions')
