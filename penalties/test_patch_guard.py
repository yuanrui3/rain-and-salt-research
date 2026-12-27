"""Independent constant-flag cells and two scalar witness checks."""
from pathlib import Path
import numpy as np
from patch_guard import dictionary,N,GRID,fixture,load_model,guards,groups
from test_patch_timing import crossing
from test_patch_normal import scalar
from test_patch_reset import code
from test_patch_silent import rime


def check():
    model = load_model()
    e = fixture(model)[2]['thaw']
    original = dictionary()
    rows = iter(Path(__file__).with_name('patch-guard.txt').read_text().splitlines())
    assert next(rows)=='direct 114692'
    assert next(rows)=='original 2464 12 99686 101064'
    flag = list(groups(model))[-1][-1][2]
    x = (1600+GRID)/1000
    bases = [np.vstack([scalar(model,m,p).reshape(-1,3) for p in (100,0,142,251)]).reshape(4,-1,16,3)
             for m in ('neural','reference')]
    def labels(pair):
        return np.asarray(pair[1])[np.searchsorted(pair[0],GRID,side='right')-1]
    for name,right,pair in guards(e,flag):
        cuts = {0,N}
        if name!='none':
            for event in e:
                seconds = np.arange(0,11041,60 if name=='minute' else 1)
                cuts.update(np.searchsorted(x,seconds/crossing((-1.,0.),event),side='right'))
        cuts = sorted(cuts)
        minimum = sum((int(b-a)+6)//7 for a,b in zip(cuts,cuts[1:]))
        assert minimum==len(pair[0])
        def valid(y):
            return abs(y-GRID).max()<=3 and np.array_equal(np.searchsorted(cuts,y,side='right'),
                                                           np.searchsorted(cuts,GRID,side='right'))
        assert valid(labels(pair))
        for bits in range(1,15):
            centres = np.floor(.5+np.linspace(0,N-1,2**bits)).astype(int)
            starts = np.r_[0,np.ceil((centres[1:]+centres[:-1])/2)]
            if valid(labels((starts,centres))):
                break
        width = (minimum-1).bit_length()
        total = 4+width*8192+1378
        assert next(rows).split()==[name,*map(str,(minimum,width,total,total+1378,bits))]
        if name=='minute':
            changes = [sum(labels(pair)!=labels(original))]
            for a,b in zip(pair,original):
                changes.append(sum(np.isin(GRID,a)!=np.isin(GRID,b)))
            assert next(rows).split()==['changes',*map(str,changes)]
            for t,r in ((11036,0.),(11039,.5)):
                event = e[18]
                for tag,table in [('original',original),('guard',pair)]:
                    idx = labels(table)[10671]
                    codes = [code((-x[k]+t/crossing((-1.,0.),event),rime(event,0,r)(t)))
                             for k in (10671,idx)]
                    assert all(c==255 for c,f in codes)
                    values = [idx,*codes[0],*codes[1]]
                    for basis in bases:
                        def shade(f):
                            u = basis[:,f].reshape(-1,3)
                            n = np.column_stack((.14*u[:,:2],np.ones(len(u))))
                            n /= np.linalg.norm(n,axis=1)[:,None]
                            return np.trunc(.5+255*(.09+.42*f/255+.16*u[:,2])),np.trunc(128+127.5*n)
                        values.extend(int(abs(a-b).max()) for a,b in zip(*(shade(f) for c,f in codes)))
                    assert next(rows).split()==[str(t),tag,*map(str,values)]
    assert not list(rows)


if __name__=='__main__':
    check()
