"""Independent cost reconstruction, dual feasibility and exhaustive small cases."""
from itertools import permutations
from pathlib import Path
import numpy as np
from patch_coupling import minimize,dictionary,N,fixture,load_model
from test_patch_clocks import grouped,crossing


def check():
    rows = iter(Path(__file__).with_name('patch-coupling.txt').read_text().splitlines())
    starts,reps = dictionary()
    grid = np.arange(N)
    labels = np.searchsorted(starts,grid,side='right')-1
    indices = np.array(reps)[labels]
    _,_,events = fixture(load_model())
    for weather in ('thaw','cold'):
        for step in (0,10):
            if weather=='thaw':
                raw = (1.6+grid[:,None]/1000)*[crossing((-1.,0.),q) for q in events[weather]]
                t = np.minimum(11040,np.ceil(raw/(step or 1))*(step or 1)).astype(int)
            else:
                t = np.full((N,26),11040)
            d = grouped(t,t[indices])-grouped(t,t)
            cyclic = [np.roll(d,-i,axis=1).trace() for i in range(60)]
            for label,sign in [('min',1),('max',-1)]:
                header = next(rows).split()
                assert header[:3]==[weather,str(step),label]
                def vector(tag):
                    row = next(rows).split()
                    assert row[0]==tag and len(row)==61
                    return np.array(list(map(int,row[1:])))
                p,u,v = vector('columns'),vector('row'),vector('col')
                assert sorted(p)==list(range(60))
                slack = sign*(d-u[:,None]-v[None,:])
                assert slack.min()>=0 and (slack[np.arange(60),p]==0).all()
                total = d[np.arange(60),p].sum()
                assert total==sum(u)+sum(v)
                target = sign*min(sign*x for x in cyclic)
                assert list(map(int,header[3:]))==[total,cyclic.index(target),target,abs(total-target),sum(cyclic)]
                sub = sign*d[:7,:7]
                q,_,_ = minimize(sub)
                assert sub[np.arange(7),q].sum()==min(sum(sub[i,j] for i,j in enumerate(x))
                                                      for x in permutations(range(7)))
    assert not list(rows)


if __name__=='__main__':
    check()
