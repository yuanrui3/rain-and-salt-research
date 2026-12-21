"""Synthetic path agreement and rejection checks. No archived data."""
from fractions import Fraction as F
import sys

import numpy as np
from concavity_score import close_roots, compare, sample


def check_sample():
    # Each synthetic row identifies its position, path and arm by construction.
    inputs = {}
    for arm,key in enumerate(('main','both')):
        paths = []
        for path in range(2):
            frost = np.array([[i,path,arm,255] for i in range(164)],float)/255
            mask = np.array([[(i+1)/256,(i+2)/256]*2 for i in range(164)])
            paths.append((None,frost,mask))
        inputs[key] = paths
    for path in (0,1):
        full = sample(inputs,path,False)
        reduced = sample(inputs,path,True)
        for arm,rows in enumerate(full):
            assert len(rows) == 164
            assert reduced[arm] == rows[:30]+rows[31:]
            for i,(f,m) in enumerate(rows):
                assert tuple(round(255*x) for x in f) == (i,path,arm,255)
                assert tuple(256*x for x in m) == (i+1,i+2,i+1,i+2)
    for kind in (1,2):
        array = inputs['both'][1][kind]
        saved = array[0,0]
        array[0,0] = .125
        try:
            sample(inputs,1,False)
        except AssertionError:
            pass
        else:
            raise AssertionError('non-byte or changed mask accepted')
        array[0,0] = saved


def check():
    d = F(1,10**12)
    for x in (F(0), F(1,5), F(3)):
        for scale in (F(0), F(1,2), F(1), F(1001,1000)):
            y = x+scale*d
            assert close_roots(x*x,y*y) == close_roots(y*y,x*x) == (scale <= 1)
    def example(weight):
        m = [weight,F(1)]*2
        return [[([F(0)]*4,m)],[([F(0),F(0),F(1),F(0)],m)]]
    a = example(F(1))
    records = compare([a,example(1-d)])
    assert len(records) == 2
    for i,text in enumerate(records):
        row = text.split()
        assert len(row) == 20 and row[:3] == ['1',str(i),'2']
        assert row[16:] == ['positive','entries','-','-']
    try:
        compare([a,example(F(1,2))])
    except AssertionError:
        pass
    else:
        raise AssertionError('large path difference accepted')
    assert 'ranking_inputs' not in sys.modules
    print('PASS exact RMS tolerance, both witnesses and rejection of a path discrepancy')


if __name__ == '__main__':
    check_sample()
    check()
