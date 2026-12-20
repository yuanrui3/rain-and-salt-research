"""Check the archived table by projection and independent direct cell evaluation."""
from fractions import Fraction as F
from pathlib import Path

import numpy as np

from hinge_check import audit
from test_triangle import projected


def direct(arms,k,t):
    a = F(33,50) if k<0 else F(9,50)
    b = (1+k)*a
    scores = []
    for f,m in arms:
        y = .09+m*(float(a)*f+float(b-a)*np.maximum(f-float(t),0.))
        diff = y @ np.array([-1.,1.,1.,-1.])
        scores.append(np.sqrt(np.mean(diff**2)))
    x,y = scores
    return a,b,x,y,y-x


def reconstruct(inputs,subset,channel,path):
    keep = np.arange(164)!=30 if subset=='omit30' else np.ones(164,dtype=bool)
    arms = [(inputs[label][path][channel][keep],inputs[label][path][2][keep])
            for label in ('main','both')]
    rows = [[(tuple(map(F,f)),tuple(map(F,m))) for f,m in zip(*arm,strict=True)]
            for arm in arms]
    pieces = audit(*rows)
    candidates = {}
    for name,K in (('decreasing_slope',F(-8,11)),('increasing_slope',F(8,3))):
        candidates[name] = [x for (l,h),p in pieces.items() for x in projected(p,K,l,h)]
    candidates['either'] = sum(candidates.values(),[])
    records = {}
    for name,pts in candidates.items():
        ends = min(pts),min(pts,key=lambda z:(-z[0],z[1:]))
        lo,hi = [np.sign(x[0]) for x in ends]
        result = {(0,0):'zero',(0,1):'nonnegative',(-1,0):'nonpositive',
                  (-1,1):'mixed',(1,1):'positive',(-1,-1):'negative'}[lo,hi]
        records[name] = (str(len(pieces)),result,ends)
    return arms,records


def verify(inputs,lines):
    assert len(lines)==38
    assert lines[0]=='subset input class n_primary n_alternate primary alternate decision'
    assert lines[13]=='subset input class end Q k t A B main_rms both_rms delta_rms'
    pos = 0
    for subset in ('all','omit30'):
        for channel,tag in enumerate(('continuous','byte')):
            arms,first = reconstruct(inputs,subset,channel,0)
            _,second = reconstruct(inputs,subset,channel,1)
            for name,(n,s,ends) in first.items():
                m,r,_ = second[name]
                row = lines[1+pos].split()
                assert row==[subset,tag,name,n,m,s,r,s if s==r else 'sensitive']
                for j,(gap,k,t) in enumerate(ends):
                    values = lines[14+2*pos+j].split()
                    assert values[:4]==[subset,tag,name,('min','max')[j]]
                    for val,expected in zip(values[4:],(gap,k,t,*direct(arms,k,t)),strict=True):
                        assert abs(float(val)-float(expected))<=1e-14+1e-12*abs(float(expected))
                pos += 1


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    from ranking_inputs import recover
    verify(recover(),Path(__file__).with_name('hinge.txt').read_text().splitlines())
    print('Projected extrema, table decisions and all 24 hinge witnesses verified')
