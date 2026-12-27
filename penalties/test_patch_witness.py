"""Scalar bracket search, component checks and an independent radius calculation."""
from bisect import bisect_left,bisect_right
from pathlib import Path
from statistics import median
from test_patch_memory import codes,render,restart
from test_patch_return import path,scalar
from patch_witness import np,fixture,load_model,MODES,states,pixels,endpoints


def bracket(state):
    h,r = state
    cover,f,den = codes(state)
    label = (cover,int(255*min(max(-h,0)/10,1)+.5),f)
    if h>=0:
        assert r==0
        return 1,0.,0.,label
    def level(i):
        return codes((h,i/65535))[1]
    a = bisect_left(range(65536),f,key=level)
    b = bisect_right(range(65536),f,key=level)
    extra = int(round(r*65535)/65535!=r)
    assert b>a
    return b-a+extra,min(a/65535,r),max((b-1)/65535,r),label


def series(z,e,base):
    return np.array([render(p,base,False)[0] for p in path(z,e,False)])


def check():
    model = load_model()
    z,_,events = fixture(model)
    cold = events['cold']
    rows = [bracket(a) for a in z]
    counts,bounds = endpoints(z)
    assert counts==[a[0] for a in rows]
    log = [['candidates',min(counts),median(counts),max(counts),sum(k>1 for k in counts)]]
    for mode in MODES:
        base = scalar(model,mode,100)
        slope = np.diff(base,axis=0).min()
        assert slope>0
        saved = []
        worst = -1
        radius = varied = error = 0
        for i,(state,e,inv) in enumerate(zip(z,cold,restart(z,'inverse'))):
            _,lo,hi,packed = rows[i]
            h,r = state
            assert lo<=r<=hi
            assert render((h,lo),base,True)==render(state,base,True)==render((h,hi),base,True)
            assert tuple(bounds[i,:,1])==(lo,hi)
            x,y = [series((h,u),e,base) for u in (lo,hi)]
            original = series(state,e,base)
            assert ((x<=original)&(original<=y)).all()
            error = max(error,np.abs(series(inv,e,base)-original).max())
            saved.append(np.stack([x,y],axis=1))
            gap = y-x
            varied += int(gap.max()>0)
            middle = (x+y)//2
            radius = max(radius,(y-middle).max(),(middle-x).max())
            if gap.max()>worst:
                worst = gap.max()
                t,j = np.argwhere(gap==worst)[0]
                witness = ['witness',i,t+1,j,*[f'{v:.17g}' for v in (h,lo,hi)],*packed,x[t,j],y[t,j]]
        actual = states(bounds.reshape(-1,2),np.repeat(cold,2,axis=0),0)
        np.testing.assert_array_equal(pixels(actual,mode,model),np.stack(saved,axis=1))
        assert 2*(radius-1)<worst<=2*radius
        log.extend([[mode,'slope',f'{slope:.12f}','range',varied,len(z)-varied,worst,radius,error],witness])
    assert [' '.join(map(str,r)) for r in log]==Path(__file__).with_name('patch-witness.txt').read_text().splitlines()


if __name__=='__main__':
    check()
