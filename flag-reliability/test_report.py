"""Construct a full invented report and check detection of deliberate damage."""
import numpy as np

from reliability import HEADER, QUESTION, BASES, analyse
from check_curves import read, tables


def run():
    g = np.array([1,-1,0])
    x = np.zeros((3,6,4))
    x[:,:2] = [0,1,1,2]
    x[:,2:] = [0,1,1,0]
    x[1,2:] = [1,0,0,1]
    x[2,2:] = [0,0,0,0]
    bases = {name:np.full((3,6),.4) for name in BASES}
    directions = np.zeros((6,3))
    changed = directions.copy()
    changed[1,1] = 1
    details,questions,counts = [HEADER],[QUESTION],['sign_changes 00 10 01 11 adaptive uniform']
    for step in (2,10):
        d,q,c = analyse(step,g,(x,bases,directions),(x,bases,changed))
        details.extend(d)
        questions.extend(q)
        counts.append(c)
    sample = '\n'.join(details+questions+counts)
    result,decision = read(sample)
    assert len(list(tables(result,decision)))==9
    assert result['2','uniform','sign'][-1]=='unresolved'
    assert decision['2','adaptive','interaction']==('103','410','none','0','agree')
    for a,b in (('103 410','104 410'),('unresolved','agree'),('none','1'),
                ('exclusive','shared'),('2 adaptive','2 uniform')):
        assert a in sample
        try:
            read(sample.replace(a,b,1))
        except AssertionError:
            continue
        raise AssertionError('accepted corrupted '+a)
    print('PASS synthetic end-to-end decisions, sign disagreement and five faults')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
