"""Invented inputs only. Check both decoders and exact support loss."""
import numpy as np
from state_replay import support
from state_replay_score import collisions,records,roughness,material

assert collisions([0,1,11,12,12])==(4,4,1,5)
j = np.array([[11,12,11,12],[0,255,0,255]])
f = np.array([[1.,1.,0.,0.],[0.,128/255,1.,128/255]])
g = np.array([[support(int(x)) for x in row] for row in j])
for fmt in ('G8','J8','J16'):
    x,y,stream = records(f,g,j,fmt)
    np.testing.assert_array_equal(x,f)
    assert len(b''.join(stream))==(24 if fmt=='J16' else 16)
    if fmt=='G8':
        assert not y[0].any()
    else:
        np.testing.assert_array_equal(y,g)
    n,r = material(x,y,'First')
    v,t = material(x,y,'Second')
    np.testing.assert_allclose(n,v,rtol=0,atol=1e-12)
    np.testing.assert_allclose(r,t,rtol=0,atol=1e-12)
    assert (np.max(abs(r[0,0]-r[0,1]))==0)==(fmt=='G8')
    assert roughness(r,r)[2]==0
a = np.zeros((1,4,16))
a[0,0] = .25
assert roughness(a,2*a)==(.25,.5,.25)
print('Invented replay, collision counts, decoder agreement and roughness checks passed.')

from state_replay_audit import reconstruct,independently
from storage_score import measure
for fmt in ('G8','J8','J16'):
    x,y = reconstruct(f,g,j,fmt)
    s,t,_ = records(f,g,j,fmt)
    np.testing.assert_array_equal(x,s)
    np.testing.assert_array_equal(y,t)
    n0,r0 = material(f,g,'First')
    n1,r1 = material(s,t,'First')
    rows = list(independently(np.concatenate((n0,r0[...,None]),axis=-1),
                              np.concatenate((n1,r1[...,None]),axis=-1)))
    check = np.array([measure(n0,n1)[:3],roughness(r0,r1)])*1e6
    np.testing.assert_allclose(rows,check,atol=1e-9,rtol=0)
print('Independent ring integration on invented inputs passed.')
