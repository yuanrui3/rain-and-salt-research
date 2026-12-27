"""Matched headers for horizontal and transported coordinates on five paths."""
from motion_paths import poses,NAMES
from transport_hold import transport
from frame_hold import count,contrast,observations,metrics,step
import numpy as np


def measure(field,path,hold):
    previous = None
    switches = 0
    jumps,errors = [],[]
    for r in poses(path):
        x = field @ r.T
        assert x[...,2].min()>0
        h,basic = step(x,'slope_delta',previous,hold)
        record = h.copy()
        other = transport(x,h)
        assert np.array_equal(h,record)
        errors.append([metrics(x,y)[::2] for y in (basic,other)])
        pair = np.stack((basic,other)) @ r
        if previous is None:
            first,start = h,pair
        else:
            switches += count(previous,h)
            d = np.stack([contrast(z) for z in pair-last])
            jumps.append((d*d).sum(axis=-1))
        last,previous = pair,h
    j = np.array(jumps)
    a,d = np.moveaxis(np.array(errors),-1,0)
    assert j.shape==(80,2,164,2,16)
    return (switches,count(first,previous)),np.stack([
        np.sqrt(j.mean(axis=(0,2,3,4))),np.sqrt(j.max(axis=(0,2,3,4))),
        a.max(axis=0),d.max(axis=0),((a>.01)|(d>.1)).sum(axis=0),
        np.sqrt(((last-start)**2).sum(axis=-1).mean(axis=(1,2,3)))],axis=1)


def tally(d):
    return sum(v < -1e-12 for v in d),sum(abs(v)<=1e-12 for v in d),sum(v>1e-12 for v in d)


def main():
    data = list(observations())
    print('path arm frost hold changes return_headers code rms peak angle relative failed return_rms')
    for path in NAMES:
        differences,held = [],[]
        failures = [0,0]
        for arm,frost,field,_ in data:
            results = []
            for hold in (0,1):
                try:
                    info,table = measure(field,path,hold)
                except ValueError as error:
                    print(path,arm,frost,hold,'rejected',error)
                    continue
                for i,(r,p,a,d,n,e) in enumerate(table):
                    print(path,arm,frost,hold,*info,('horizontal','transport')[i],
                          *(f'{x:.14f}' for x in (r,p,a,d)),int(n),f'{e:.14f}')
                    failures[i] += int(n)
                differences.append(table[1,0]-table[0,0])
                results.append(table[1,0])
            if len(results)==2:
                held.append(results[1]-results[0])
        print('summary',path,'transport',*tally(differences),'retain',*tally(held),'failures',*failures,flush=True)


if __name__=='__main__':
    main()
