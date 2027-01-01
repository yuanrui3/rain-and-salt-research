"""Exact three-point transition examples, no recordings or weather data."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from clearance import bounds,SECOND as S
from fractions import Fraction as F


def check():
    t=(S,2*S,3*S)
    a=(F(3,4),F(1,4),F(1,4))
    b=a[::-1]
    lo,hi=S//4,5*S//4
    result=bounds(t,lo,hi,hi+2*S,a,b)
    assert result==((lo+1,S,F(1,2),F(0)),(S+1,hi,-F(1,2),-F(1,3))),result
    for c,expected in ((S,result[0]),(S+1,result[1])):
        assert bounds(t,c-1,c,hi+2*S,a,b)==((c,c,*expected[2:]),)
    same=(F(1,2),0,0)
    assert all(x[2:]==(0,0) for x in bounds(t,lo,hi,hi+2*S,same,same))
    assert bounds(t,lo,hi,hi+2*S,same,(0,0,0))[0][2]==F(1,2)
    for stop,scores in ((hi+2*S-1,a),(4*S,(None,0,0)),(4*S,(0,0))):
        try:
            bounds(t,lo,hi,stop,scores,b)
        except ValueError:
            continue
        raise AssertionError('accepted missing support')
    # Deterministic interior case where endpoint-only checks miss the highest rate.
    mid=bounds((S,2*S,3*S,4*S),0,3*S,5*S,(0,1,1,0),(0,0,0,0))
    assert [v[2] for v in mid]==[F(1,2),1,F(1,2)]
    print('PASS paired recovery, integer boundaries, shared nuisance and censoring',result)


if __name__=='__main__':
    assert __debug__
    check()
