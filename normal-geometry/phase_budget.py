"""Uniform phase grids, shifted grids and independent repeats."""
from math import ceil
import numpy as np
from panel_phase import variance, scores
from panel_quant import panels, contrast, decode
from score import observations

SIZES = tuple(2**i for i in range(9))


def nearest(x,m):
    y = x*m
    return (np.floor(y)+(y-np.floor(y)>.5))/m


def study(field):
    lights = panels()['ring']
    x = 255*(field @ lights.T)
    raw,default,shared,_ = scores(field)
    w = (np.linalg.inv(lights)**2).sum(axis=0)
    values = []
    for m in SIZES:
        chords = decode('ring',lights,contrast(nearest(x,m))/255)[0]
        fixed = np.mean(((chords[:,0]-chords[:,1])**2).sum(axis=-1))
        extra = variance(np.moveaxis(x*m,1,-1),[1,-1,-1,1])
        shifted = raw+np.mean(extra @ w)/(255*m)**2
        independent = raw+(shared-raw)/m
        values.append((fixed,shifted,independent))
    rms = np.sqrt(np.array(values))
    assert abs(rms[0,0]-np.sqrt(default)) <= 1e-12
    repeats = max(1,ceil((shared-raw)/(.21*raw)))
    assert raw+(shared-raw)/repeats <= 1.21*raw
    assert repeats==1 or raw+(shared-raw)/(repeats-1) > 1.21*raw
    return np.sqrt(raw),rms,repeats


def main():
    passed = []
    counts = []
    print('arm frost raw minimum_independent')
    print('M fixed shifted independent pass_flags')
    for arm,kind,field,_ in observations():
        raw,rms,n = study(field)
        ok = abs(rms/raw-1)<=.1
        passed.append(ok)
        counts.append(n)
        print(arm,kind,f'{raw:.10f}',n)
        for m,row,mask in zip(SIZES,rms,ok,strict=True):
            print(m,*(f'{s:.10f}' for s in row),''.join('Y' if k else '-' for k in mask))
    for label,mask in zip(('fixed','shifted','independent'),np.all(passed,axis=0).T,strict=True):
        print(label,*(np.array(SIZES)[mask].tolist() or ['none']))
    print('minimum_independent',max(counts))


if __name__=='__main__':
    main()
