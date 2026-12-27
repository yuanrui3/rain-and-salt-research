"""Audit the saved-state controls and conditional two-point radius."""
from math import floor
from pathlib import Path
import numpy as np
from patch_memory import alternatives,features,probes
from test_patch_return import path,smooth,clip,scalar,scan,fixture,load_model,states,pixels,MODES


def codes(z):
    h,r = z
    den = 216.75*smooth(-h/1.6)
    f = floor(.5+r*den)
    c = floor(.5+255*smooth(-h/1.25))
    return c,f,den


def restart(z,name):
    for i,(h,r) in enumerate(z):
        if name=='copy':
            yield z[i-i%2]
            continue
        c,f,den = codes((h,r))
        if name=='zero':
            r = 0
        elif name=='mean':
            r = (r+z[i^1,1])/2 if h<0 else 0
        elif name=='inverse':
            r = clip(f/den) if den else 0
        else:
            assert name=='identity'
        yield h,r


def render(state,base,triple):
    c,f,_ = codes(state)
    g = smooth((c/255-.04)/.90)
    idx = (f,max(0,f-1),min(217,f+1)) if triple else (f,)
    return [[floor(.5+255*(.09+g*x)) for x in base[i]] for i in idx]


def check():
    model = load_model()
    z,_,e = fixture(model)
    lines = []
    for mode in MODES:
        base = scalar(model,mode,100)
        for name,start in alternatives(z).items():
            direct = np.array(list(restart(z,name)))
            np.testing.assert_allclose(start,direct,rtol=0,atol=1e-12)
            scalar_path = np.stack([list(path(a,b,0)) for a,b in zip(direct,e['cold'])],axis=1)
            actual = states(start,e['cold'],0)
            np.testing.assert_allclose(scalar_path,actual,atol=1e-9,rtol=0)
            y = np.array([render(v,base,False) for v in scalar_path.reshape(-1,2)]).reshape(184,13,2,16)
            np.testing.assert_array_equal(y,pixels(actual,mode,model))
            p = np.array([render(v,base,True) for v in direct]).reshape(13,2,3,16)
            np.testing.assert_array_equal(p,probes(start,mode,model))
            times,_,_ = scan(y)
            if name=='identity':
                ref,init,first = y,p,times
                labels = [dict(cover=c,frost=f,ice=h<0,heat=h,rime=r,both=(c,f))
                          for (h,r),(c,f,_) in zip(z,map(codes,z))]
                for key,v in features(z).items():
                    ties = [a[key]==b[key] for a,b in zip(labels[::2],labels[1::2])]
                    np.testing.assert_array_equal(ties,v[::2]==v[1::2])
                    a,b = y[:,ties,0],y[:,ties,1]
                    middle = (a+b)//2
                    radius = max(abs(middle-x).max(initial=0) for x in (a,b))
                    peak = abs(a-b).max(initial=0)
                    assert radius*2>=peak and (radius-1)*2<peak
                    lines.append([mode,'lookup',key,sum(ties),peak,radius])
            if name=='copy':
                assert not any(times)
            changed = sum(not np.array_equal(a,b) for a,b in zip(init.reshape(26,-1),p.reshape(26,-1)))
            peaks = [abs(a-b).max() for a,b in zip(y.swapaxes(0,1),ref.swapaxes(0,1))]
            contrast = abs((y[:,:,0]-y[:,:,1])-(ref[:,:,0]-ref[:,:,1])).max()
            lines.append([mode,'restart',name,changed,sum(t>0 for t in times),
                          sum(i!=j for i,j in zip(times,first)),max(peaks),f'{sum(peaks)/13:.9f}',peaks.count(0),contrast])
    assert [' '.join(map(str,line)) for line in lines]==Path(__file__).with_name('patch-memory.txt').read_text().splitlines()


if __name__=='__main__':
    check()
