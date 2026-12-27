"""Independent chronological gathering, scalar paths and common dropouts."""
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from itertools import product
from math import sqrt
from pathlib import Path
import numpy as np
import speed,verify
import sweep_slots as q


def scalar(mode,byte,t):
    value = np.zeros((16,4))
    for schedule,ab in product(('one','four'),(True,False)):
        sign = 1 if (schedule=='four')==ab else -1
        f = verify.frost(ab,schedule,t)
        if byte:
            f = round(255*f)/255
        for i,(u,v) in enumerate(product((.125,.375,.625,.875),repeat=2)):
            x,y,z,r = verify.material((u,v),f,mode)
            for lamp,c in enumerate((x,-x,y,-y)):
                value[i,lamp] += sign*max(0,(3*c+4*z)/5)*(.3+.5*max(0,(c+3*z)/sqrt(10))**(2/r**2-2))
    return value


def check(mode,byte,scale,values,err,result):
    target = scalar(mode,byte,120)
    slots = [scalar(mode,byte,120+scale*t)-target for t in (-105,-35,35,105)]
    np.testing.assert_allclose(err,slots,rtol=0,atol=1e-12)
    np.testing.assert_allclose(q.errors(mode,np.repeat(values[:,:1],5,axis=1)),0,rtol=0,atol=1e-14)
    observed = set()
    groups = Counter()
    for design,(kind,scores) in result.items():
        observed.add(tuple(sorted(design)))
        assert all(sorted(row)==[0,1,2,3] for row in design)
        for a,b in (design[:2],design[2:]):
            assert all(i+j==3 for i,j in zip(a,b))
        outer = [{i for i,t in enumerate(row) if t in (0,3)} for row in design]
        assert kind==('covered' if outer[0].isdisjoint(outer[2]) else
                      'repeat' if len(set(design))==2 else 'other')
        groups[kind] += 1
        rows = []
        for row in design:
            data = np.zeros_like(target)
            for time,img in enumerate(slots):
                j = row.index(time)
                data[:,j] = img[:,j]
            rows.append(data)
        def mix(skip):
            return np.mean([x for i,x in enumerate(rows) if i!=skip],axis=0)
        if kind=='covered':
            np.testing.assert_allclose(mix(None),np.mean(slots,axis=0),rtol=0,atol=1e-14)
        direct = [np.linalg.norm(mix(skip))/8 for skip in (None,0,1,2,3)]
        np.testing.assert_allclose(scores,[direct[0],max(direct[1:])],rtol=0,atol=1e-12)
    assert len(observed)==78 and groups==dict(covered=12,repeat=12,other=54)
    first = ((0,1,2,3),(3,2,1,0))*2
    expected = np.linalg.norm(speed.contrasts(values,mode)[1])/8
    assert abs(result[first][1][0]-expected)<1e-12


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    out = StringIO()
    with redirect_stdout(out):
        q.report(check)
    print(out.getvalue(),end='')
    assert out.getvalue() in Path(__file__).with_name('SweepSlots.md').read_text()
