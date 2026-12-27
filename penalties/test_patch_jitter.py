"""Invert adjacent melt intervals, check a cover and certify its size."""
from math import ceil
from pathlib import Path
import numpy as np
from patch_guard import fixture,load_model,N,GRID
from test_patch_timing import crossing
from cell import advance


def independent(events,step):
    best = [(31,0,0,0)]*N
    for j,event in enumerate(events):
        unit = crossing((-1.,0.),event)
        stride = step or 1
        lo = stride*ceil(1.6*unit/stride)
        for k in range(1,N):
            hi = stride*ceil((1600+k)*unit/(1000*stride))
            if lo>11040:
                break
            for sec in range(lo,min(hi,11041)):
                r = min(sec%60,60-sec%60)
                best[k] = min(best[k],(r,sec,step,j))
            lo = hi
    return best


def certify(mask):
    regions = np.cumsum(mask)
    boundaries = np.r_[0,np.where(mask)[0],N]
    # Choose groups starting at the right end of each region.
    right = boundaries[regions+1]-1
    start = boundaries[regions]
    group = right-7*((right-GRID)//7)
    centres = np.maximum(start,group-3)
    assert (regions==regions[centres]).all() and abs(centres-GRID).max()<=3
    # A subset from each region with separation seven cannot share a centre.
    separated = GRID[(GRID-start)%7==0]
    assert len(np.unique(centres))==len(separated)
    assert np.all((np.diff(separated)>=7)|(np.diff(regions[separated])>0))
    return len(boundaries)-1,len(separated)


def check():
    e = fixture(load_model())[2]
    assert (advance(np.tile([-1.6,1.],(26,1)),e['cold'],0)[:,0]<-1.6).all()
    a,b = [independent(e['thaw'],s) for s in (0,10)]
    root = Path(__file__).parent
    rows = iter((root/'patch-jitter.txt').read_text().splitlines())
    endpoints = (root/'patch-offset.txt').read_text().splitlines()
    old = (root/'patch-guard.txt').read_text().splitlines()
    for name,data in [('continuous',a),('held',b),('joint',list(map(min,a,b)))]:
        bits = []
        for radius in range(31):
            flag = np.array([v[0]<=radius for v in data])
            regions,count = certify(flag)
            width = (count-1).bit_length()
            extra = [-1]*4
            if bits and bits[-1]<width:
                k = next(i for i,x in enumerate(data) if x[0]==radius)
                _,sec,step,j = data[k]
                extra = [k,sec,step,j]
                z = np.array([[-(1599+k)/1000,1.],[-(1600+k)/1000,1.]])
                forcing = np.tile(e['thaw'][j],(2,1))
                forcing[:,2] = sec-sec%step if step else sec
                np.testing.assert_array_equal(advance(z,forcing,step)[:,0]<0,[False,True])
            bits.append(width)
            assert next(rows).split()==[name,*map(str,[radius,regions,count,width,*extra])]
            if not radius:
                assert next(x for x in old if x.startswith('minute ')).split()[1]==str(count)
            if radius==30:
                if name=='joint':
                    assert int(endpoints[-1].split()[1])==regions
                    assert next(x for x in old if x.startswith('second ')).split()[1]==str(count)
                else:
                    key = 'summary '+('0' if name=='continuous' else '10')+' thaw '
                    assert int(next(x for x in endpoints if x.startswith(key)).split()[8])==regions
        assert bits==sorted(bits)
        assert next(rows).split()==['last',name,*(str(sum(v<=limit for v in bits)-1) for limit in (12,13))]
    assert not list(rows)


if __name__=='__main__':
    check()
