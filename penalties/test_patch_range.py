"""Forward sampling at every active grid depth and reverse interval cover."""
import numpy as np
from pathlib import Path
from patch_range import groups,fixture,load_model
from test_patch_normal import path


def direct(e,step,r):
    z = np.array([list(path((-20.,r),q,bool(step))) for q in e]).reshape(-1,2)
    left = np.zeros((3,11017),int)
    for h,f in z:
        loss = 20+h
        if loss<0:
            continue
        i = max(0,int(1000*loss)-1602)
        x = (1600+np.arange(i,min(11017,i+1606)))/1000-loss
        for tag,(scale,amp) in enumerate(((1.25,255),(1.6,f*216.75),(0,0))):
            if tag==2:
                value = x>0
            else:
                u = np.clip(x/scale,0,1)
                value = np.trunc(.5+amp*(3*u*u-2*u**3))
            cuts = i+1+np.flatnonzero(value[1:]!=value[:-1])
            if tag==2:
                np.maximum.at(left[2],cuts,cuts)
            else:
                np.maximum.at(left[0],cuts,cuts)
                np.maximum.at(left[1],cuts[1:],cuts[:-1])
    return np.maximum.accumulate(left,axis=1)


def reverse(x,y):
    end = len(x)-1
    count = 0
    while end>=0:
        centre = x[end]
        low = x[centre]
        assert low<=centre<=end and y[low]>=centre and y[centre]>=end
        end = low-1
        count += 1
    for b in range(1,15):
        centres = np.floor(.5+np.linspace(0,11016,2**b)).astype(int)
        starts = np.r_[0,np.ceil((centres[1:]+centres[:-1])/2).astype(int)]
        ends = np.r_[starts[1:]-1,11016]
        keep = ends>=starts
        if ((x[ends[keep]]<=centres[keep])&(y[starts[keep]]>=centres[keep])).all():
            return [count,(count-1).bit_length(),b]
    raise AssertionError


def check():
    rows = iter(Path(__file__).with_name('patch-range.txt').read_text().splitlines())
    model = load_model()
    events = fixture(model)[2]
    joint = np.zeros((3,11017),int)
    for name,step,r,right in groups(model):
        if name=='joint':
            left = joint
        else:
            left = direct(events['cold'],step,r)
            if name=='both':
                left = np.maximum(left,direct(events['thaw'],step,r))
                joint = np.maximum(joint,left)
        for a,b in zip(left,right):
            np.testing.assert_array_equal(np.searchsorted(b,np.arange(11017)),a)
        for label,k in zip(('exact','one','flag','exact_flag','one_flag'),([0],[1],[2],[0,2],[1,2])):
            row = next(rows).split()
            assert row[:4]==[name,str(step),str(r),label]
            assert list(map(int,row[4:]))==reverse(left[k].max(axis=0),right[k].min(axis=0))
    assert not list(rows)


if __name__=='__main__':
    check()
