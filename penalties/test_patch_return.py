"""Check all samples using scalar event physics, polynomial packing and a time scan."""
from math import exp,log,floor
from statistics import median
from pathlib import Path
import numpy as np
from test_patch_storm import scalar
from patch_return import fixture,load_model,states,MODES,pixels


def clip(x):
    return max(0.,min(1.,x))


def smooth(x):
    t = clip(x)
    return 3*t*t-2*t**3


def path(z,e,stepped):
    off,fetch,duration,air,water,sun,sky,wind,rain,rh,frost = e
    assert duration==184*60
    flow = wind*(.12+.88*(off+fetch-off*fetch))
    liquid = rain*smooth(.5+.5*air)
    tr = 11+.34*flow+1.16*liquid
    mix = .57+2.15*off+.34*flow+.9*liquid
    day = max(sun,0)
    night = 1-smooth(6*day)
    net = 224*day*(1-.72*sky)-20*night*(1-.84*sky)+tr*air+mix*water
    a = net/306000
    b = (tr+mix)/(4186000*(.025+.255*off*off))
    target = clip(rh*.01*night*smooth(-air/3)+.4*(rain-liquid)+frost)
    k = (.23+.8*day+.22*liquid+.12*max(air,0))/3600
    h,r = z
    assert a!=0 and (h<0 or r==0)
    for _ in range(184):
        if stepped:
            for _ in range(6):
                h += 10*a
                if h>=0:
                    h /= 1+10*b
                    r = 0
                else:
                    r = (1-10*k)*r+10*k*target
        elif h>=0 and a<0:
            delay = log(1-b*h/a)/b
            if delay>=60:
                h = a/b+(h-a/b)*exp(-b*60)
                r = 0
            else:
                h = a*(60-delay)
                r = target*(1-exp(-k*(60-delay)))
        elif h<0 and h+60*a<0:
            h += 60*a
            r = target+(r-target)*exp(-60*k)
        else:
            assert a>0
            liquid_seconds = 60+min(0,h)/a
            h = a/b+(max(0,h)-a/b)*exp(-b*liquid_seconds)
            r = 0
        yield h,r


def bytes_at(z,base):
    h,r = z
    f = floor(.5+255*.85*r*smooth(-h/1.6))
    v = floor(.5+255*smooth(-h/1.25))
    gate = smooth((v/255-.04)/.9)
    return [floor(255*(.09+gate*x)+.5) for x in base[f]]


def scan(array):
    onset,again,peak = [],0,0
    for pair in array.transpose(1,0,2,3):
        seq = [int(max(abs(a-b))) for a,b in pair]
        peak = max(peak,max(seq))
        first = next((j+1 for j,x in enumerate(seq) if x),0)
        onset.append(first)
        again += bool(first and 0 in seq[first:])
    return onset,again,peak


if __name__=='__main__':
    model = load_model()
    z,zero,events = fixture(model)
    assert tuple(np.bincount(zero))==(3,7,3)
    archive = []
    for name,e in events.items():
        paths = {}
        for step in (0,10):
            expected = np.stack([list(path(a,b,step)) for a,b in zip(z,e)],axis=1)
            actual = states(z,e,step)
            np.testing.assert_allclose(actual,expected,atol=1e-9,rtol=0)
            paths[step] = expected,actual
        masks = []
        for mode in MODES:
            base = scalar(model,mode,100)
            for step,(expected,actual) in paths.items():
                y = np.array([bytes_at(p,base) for p in expected.reshape(-1,2)]).reshape(184,13,2,16)
                np.testing.assert_array_equal(y,pixels(actual,mode,model))
                times,again,peak = scan(y)
                ids = {i for i,x in enumerate(times) if x}
                if step==0:
                    initial = times
                    masks.append(ids)
                    positive = [x for x in times if x]
                    dates = [min(positive),float(median(positive)),max(positive)] if ids else ['-']*3
                    final = sum(any(a!=b) for a,b in y[-1])
                    counts = [sum(zero[i]==n for i in ids) for n in range(3)]
                    archive.append([name,mode,len(ids),*dates,final,again,peak,*counts])
                else:
                    archive.append(['step10',len(ids),len(masks[-1]^ids),sum(a!=b for a,b in zip(initial,times))])
        archive.append(['both',len(masks[0]&masks[1])])
    assert [' '.join(map(str,row)) for row in archive]==Path(__file__).with_name('patch-return.txt').read_text().splitlines()
