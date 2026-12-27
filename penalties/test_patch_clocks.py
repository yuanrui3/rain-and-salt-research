"""Accumulate rectangles of equal frozen-sample counts by crossing second."""
from pathlib import Path
import numpy as np
from test_patch_timing import crossing
from patch_clocks import dictionary,N,matrices,fixture,load_model
from cell import advance


def grouped(t,u):
    # Each path has one extra frozen sample at offsets below its remainder.
    base,r = np.divmod(t,60)
    other,s = np.divmod(u,60)
    result = np.zeros((61,61),np.int64)
    for l,h,c in ((r,60,base),(0,r,base+1)):
        for x,y,d in ((s,60,other),(0,s,other+1)):
            active = c==d
            def ix(a):
                return np.broadcast_to(a,t.shape)[active]
            for i,j,w in ((l,x,1),(l,y,-1),(h,x,-1),(h,y,1)):
                np.add.at(result,(ix(i),ix(j)),w)
    return t.size-result.cumsum(0).cumsum(1)[:60,:60]


def check():
    starts,reps = dictionary()
    grid = np.arange(N)
    decoded = np.array(reps)[np.searchsorted(starts,grid,side='right')-1]
    _,_,events = fixture(load_model())
    rows = iter(Path(__file__).with_name('patch-clocks.txt').read_text().splitlines())
    offset = Path(__file__).with_name('patch-offset.txt').read_text().splitlines()
    for name,e in events.items():
        for step in (0,10):
            if name=='thaw':
                raw = (1.6+grid[:,None]/1000)*np.array([crossing((-1.,0.),q) for q in e])
                t = np.minimum(np.ceil(raw/(step or 1))*(step or 1),11040).astype(int)
            else:
                t = np.full((N,len(e)),11040,int)
            for i in (0,27,5508,N-1):
                for j in (0,18):
                    seconds = np.arange(11040)
                    if step:
                        seconds = np.arange(0,11040,10)
                    forcing = np.tile(e[j],(len(seconds),1))
                    forcing[:,2] = seconds
                    z = np.tile([-(1600+i)/1000,0.],(len(seconds),1))
                    actual = advance(z,forcing,0)[:,0]<0
                    np.testing.assert_array_equal(actual,seconds<t[i,j])
                    if step:
                        for tick in [max(t[i,j]-10,0),min(t[i,j],11030)]:
                            q = e[j].copy()
                            q[2] = tick
                            assert (advance(z[:1],q[None],10)[0,0]<0)==(tick<t[i,j])
            a,b = grouped(t,t),grouped(t,t[decoded])
            np.testing.assert_array_equal([a,b],matrices(e,step,decoded))
            k = next(i for i,s in enumerate(offset) if s.startswith(f'summary {step} {name} '))
            prior = [int(x.split()[2]) for x in offset[k+3:k+63]]
            np.testing.assert_array_equal(np.diag(b),prior)
            shifts = []
            for d in range(60):
                cols = [(i+d)%60 for i in range(60)]
                assert sorted(cols)==list(range(60))
                shifts.append(sum(int(b[i,j]-a[i,j]) for i,j in enumerate(cols))/60)
            def verify(label,values):
                row = next(rows).split()
                assert row[:3]==[name,str(step),label]
                np.testing.assert_allclose(list(map(float,row[3:])),values,atol=1e-9,rtol=0)
            for tag,fun in [('matched',lambda x:x.trace()/60),('reflected',lambda x:x[:,::-1].trace()/60),
                            ('half',lambda x:np.roll(x,30,axis=1).trace()/60),('independent',lambda x:x.sum()/3600)]:
                verify(tag,[fun(a),fun(b),fun(b-a)])
            assert abs(sum(shifts)/60-(b-a).mean())<1e-9
            verify('cyclic',[np.argmin(shifts),min(shifts),np.argmax(shifts),max(shifts)])
    assert not list(rows)


if __name__=='__main__':
    check()
