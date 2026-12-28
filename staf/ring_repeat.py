"""Nested restrictions on two synchronized sweeps of one registered fixture."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import runpy
import numpy as np
from ring_sweep import collect,EPS
from ring_sites import threshold

HERE = Path(__file__).resolve().parent
IDS = ('1r','1n','4r','4n','Cr','Cn')


def pooled(a,b):
    assert a.shape==b.shape==(2,64)
    logratio = np.log(a)-np.log(b)
    separate = np.tanh(np.ptp(logratio,axis=1)/4)
    combined = np.tanh(np.ptp(logratio)/4)
    assert combined>=max(separate)-EPS
    for x,y,val in zip(a,b,separate,strict=True):
        assert abs(threshold(x,y)-val)<EPS
        assert abs(threshold(np.tile(x,2),np.tile(y,2))-val)<EPS
    assert abs(threshold(a,b)-combined)<EPS
    exact = [[F(float(x))/F(float(y)) for x,y in zip(u,v,strict=True)]
             for u,v in zip(a,b,strict=True)]
    for row,val in zip(exact+[exact[0]+exact[1]],[*separate,combined],strict=True):
        assert (max(row)*99**2>min(row)*101**2)==(val>.01)
    return [*separate,max(separate),combined]


def condition(data):
    a,b = data[:,1:].transpose(0,2,1,3)
    return np.array([pooled(x,y) for x,y in product(a,b)])


def winners(column):
    ids = np.flatnonzero(column<=min(column)+EPS)
    return ','.join(IDS[k//6]+'/'+IDS[k%6] for k in ids)


def main():
    study = runpy.run_path(str(HERE.parent/'acquisition/study.py'))
    prior = (HERE/'ring-sweep.txt').read_text().splitlines()[1:17]
    assert len(prior)==16
    print('instance free fixed shared increases fixed-pairs shared-pairs')
    rows = []
    for i,line in enumerate(prior):
        x = condition(collect(study,i))
        assert x.shape==(36,4)
        f,r,linked,shared = x.min(axis=0)
        np.testing.assert_allclose([f,r],list(map(float,line.split()[2:4])),atol=EPS,rtol=0)
        baseline = max(f,r)
        assert baseline<=linked+EPS and linked<=shared+EPS
        rows.append([baseline,linked,shared])
        print(i,*('%.12f'%v for v in rows[-1]),int(sum(x[:,3]>x[:,2]+EPS)),
              winners(x[:,2]),winners(x[:,3]))
    result = np.array(rows)
    print('separate-at-one',*np.sum(result>.01,axis=0))
    for col in (0,1):
        a,b = result[:,col],result[:,col+1]
        delta = b-a
        print(col+1,col+2,'increases',sum(delta>EPS),'gains',sum((a<=.01)&(b>.01)),
              'losses',sum((b<=.01)&(a>.01)),'max %.12f'%max(delta),'first',int(delta.argmax()))


if __name__=='__main__':
    main()
