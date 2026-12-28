"""Continuous slope coverage by nested four-coordinate rectangles."""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
from pathlib import Path
import runpy
import numpy as np
from ring_envelope import END,SCALE,edge
from ring_gap import power,threshold
from ring_bands import upper,CUTS


def site_table(depth):
    step = END/2**depth

    @lru_cache(None)
    def site(i,j,smooth):
        if i<j or (i*i+j*j)*step**2>Q(1,99):
            return None
        if smooth:
            z2 = max(Q(99,100),1/(1+((i+1)**2+(j+1)**2)*step**2))
            k = power(z2,21,4)[0]
        else:
            z2 = 1/(1+(i*i+j*j)*step**2)
            k = power(z2,16,9)[1]
        return tuple(edge(t*step,k,smooth) for v in (i,j)
                     for t in (v+int(smooth),-v-int(not smooth)))
    return site


def controls(site,depth,shader):
    step = float(END)/2**depth
    for smooth in (True,False):
        for a,b in ((0.,0.),(.071,.071),(.1,0.),(.062,.027),(.09,.044)):
            assert a*a+b*b<=1/99
            bounds = np.array(site(int(a/step),int(b/step),smooth))/SCALE
            z = 1/np.sqrt(1+a*a+b*b)
            for p in ((10.5,13.,16.) if smooth else (9/8,2.,32/9)):
                data = np.array([[z*a,z*b,z,np.sqrt(2/(p+2))]])
                row = shader(data)[0]/(z*(.3+.5*z**p))
                diff = bounds-row if smooth else row-bounds
                assert diff.min()>=-1e-11


def search(shader):
    prior = max(upper(a,b) for a,b in zip(CUTS[2:],CUTS[3:]))/Q(705,1000)
    el,eh = Q('0.04777775795'),Q('0.04777775796')
    record = Path(__file__).with_name('ring-tilt.txt').read_text().splitlines()
    assert record[-2].split()[0]=='0.100'
    estimate = Q(record[-2].split()[3])
    assert el<estimate-Q(2,10**12)<estimate+Q(2,10**12)<eh
    cutoff = ((1-el)/(1+el))**2
    print('witness upper numerator denominator',cutoff.numerator,cutoff.denominator)
    print('depth cumulative geometry cutoff live ratio-cap floor-times-1e10')
    old = Q(0)
    parents = [(0,0,0,0)]
    seen = 0
    for depth in range(1,13):
        table = site_table(depth)
        controls(table,depth,shader)
        live = []
        cap = max(prior,cutoff)
        excluded = bounded = 0
        for parent in parents:
            for bits in product((0,1),repeat=4):
                if seen==100000:
                    print('incomplete',depth,seen)
                    return
                seen += 1
                box = tuple(2*x+y for x,y in zip(parent,bits))
                a = table(*box[:2],True)
                b = table(*box[2:],False)
                if not a or not b:
                    excluded += 1
                    continue
                val = min(Q(x,y) for x,y in zip(a,b))
                if val<=cutoff:
                    bounded += 1
                    continue
                live.append(box)
                cap = max(cap,val)
        assert len(live)+excluded+bounded==16*len(parents)
        floor = threshold((cap,cap),(Q(1),Q(1)))[0] if cap<1 else Q(0)
        assert old<=floor<=el
        print(depth,seen,excluded,bounded,len(live),'%.12f'%float(cap),int(floor*10**10))
        parents,old = live,floor
        if not live or len(live)>25000 or seen>=100000:
            break


if __name__=='__main__':
    search(runpy.run_path(str(Path(__file__).resolve().parents[1]/'acquisition/study.py'))['shade'])
