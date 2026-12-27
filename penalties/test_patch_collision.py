"""Scalar reconstruction and independent threshold sweep."""
from pathlib import Path
from statistics import median
import numpy as np
from test_patch_storm import audit_source,scalar
from patch_collision import MODES,load_model,readings,length,tied,study,source


def sweep(x):
    q = x*255
    points = sorted({0.,1.,*(float(-v%1) for v in q.flat)})
    mass = 0.
    for a,b in zip(points,points[1:]):
        y = np.floor(q+(a+b)/2)
        if np.array_equal(*y):
            mass += b-a
    return mass


if __name__=='__main__':
    gate,c = audit_source()
    raw,_,_ = source()
    z = np.minimum(1,np.maximum(0,-raw[:,0]/1.25))
    byte = np.floor(255*z*z*(3-2*z)+.5)
    np.testing.assert_array_equal(byte,study.SURFACE.packed(raw)[:,0])
    mask = c[::2]!=c[1::2]
    assert mask.sum()==98
    model = load_model()
    hits = []
    lines = Path(__file__).with_name('patch-collision.txt').read_text().splitlines()
    assert lines[0]=='different 98' and lines[11]=='actual intersection 13' and lines[-1]=='unit intersection 0'
    def check_summary(row,label,values,count):
        key,*numbers,total = row.split()
        assert key==label and int(total)==count
        np.testing.assert_allclose(list(map(float,numbers)),[min(values),median(values),max(values)],atol=1e-9,rtol=0)
    for mode in MODES:
        base = scalar(model,mode,100)
        for g in (gate,np.ones_like(gate)):
            y = np.array([[.09+v*base[i] for i in (x,max(x-1,0),min(x+1,217))] for x,v in zip(c,g)]).reshape(164,2,3,16)
            r = readings(c,g,mode,model)
            np.testing.assert_allclose(y,r,atol=1e-12,rtol=0)
            for bits in (8,10,12,16):
                a = np.trunc(y*((1<<bits)-1)+.5)
                for n in (1,3):
                    ok = (a[:,0,:n]==a[:,1,:n]).all(axis=(1,2))
                    np.testing.assert_array_equal(ok,tied(r[:,:,:n],bits))
            use = mask&tied(r,8)
            j = MODES.index(mode)
            current = sum(mask&tied(y[:,:,:1],8))
            idx = 1+5*j if g is gate else 12+j
            name = 'actual' if g is gate else 'unit'
            assert lines[idx]==f'{name} {mode} current {current} triple {use.sum()}'
            if g is gate:
                covered = g.reshape(-1,2)[use]
                zeros = [sum(x==0 for x in row) for row in covered]
                same = sum(a==b for a,b in byte.reshape(-1,2)[use])
                assert lines[idx+1]==f'gates {zeros.count(0)} {zeros.count(1)} {zeros.count(2)} same_byte {same}'
                gaps = [float(abs(a-b).max()*255) for a,b in y[use]]
                spans = [sweep(pair) for pair in y[use]]
                check_summary(lines[idx+2],'gap',gaps,sum(v<=1e-10 for v in gaps))
                assert [v<=1e-10 for v in gaps]==[not pair.any() for pair in covered]
                check_summary(lines[idx+4],'shift',spans,sum(v==1 for v in spans))
                counts = [sum(tied(y[use],b)) for b in (10,12,16)]
                assert lines[idx+3]=='precision '+' '.join(map(str,counts))
                hits.append(use)
                assert use.sum()==13
                for p,q in zip(y[use],r[use]):
                    err = np.max(abs(p[0]-p[1]))*255
                    assert abs(err-np.max(abs(q[0]-q[1]))*255)<1e-9
                    assert (err<=1e-10)==(length(q)==1.)
                    assert abs(sweep(p)-length(q))<1e-9
            else:
                assert not use.any()
    np.testing.assert_array_equal(*hits)
