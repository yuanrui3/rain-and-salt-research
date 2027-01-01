"""Separate the slot key from the actual capture clock on invented streams."""
from dataclasses import replace
from fractions import Fraction as F
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_windows import fixture, A, S, MS
from bridge import replay
from clearance import bounds

C = 6*S + 25*MS
P = (1,1,0,0)
Q = (1,0,0,1)


def clocks(d6, d8):
    def shift(i, name, row):
        j = max(0,min(i-60,40))
        dt = ((40-j)*d6 + j*d8)*MS//40
        fields = dict(eof=row.eof+dt, logged=row.logged+dt)
        if name != 'model':
            fields['sof'] = row.sof+dt
        return replace(row, **fields)

    rows = fixture(last=100, transform=shift)
    n,w,m = ([row for k,row in rows if k==kind] for kind in ('narrow','wide','model'))
    end = m[-1].logged
    assert end >= C+2*S
    slots = [s for group,_ in replay(n,w,m,A,end) for s in group]
    assert len(slots)==4 and all(s.status=='ready' for s in slots)
    assert [s.anchor.ordinal for s in slots]==[40,60,80,100]
    assert all(s.anchor.available==s.anchor.capture+55*MS for s in slots)
    expected = (5*S,6*S,7*S,8*S)
    tick = tuple(s.tick for s in slots)
    actual = tuple(s.anchor.capture for s in slots)
    assert tick==expected
    assert actual==tuple(t+d for t,d in zip(tick,(d6*MS,d6*MS,(d6+d8)*MS//2,d8*MS)))
    return tick,actual,end


def hand(clock,end):
    members = tuple(i for i,t in enumerate(clock) if C <= t < C+2*S)
    # Only slots 1 and 3 disagree. Their signed errors depend on the actual label.
    fp = F(int(1 in members)-int(3 in members),len(members))
    brier = F(0 if clock[1]>=C else -1,2)
    assert bounds(clock,C-1,C,end,P,Q)==((C,C,fp,brier),)
    return members,fp,brier


def check():
    early = ((2,3),F(-1,2),F(-1,2))
    late = ((1,2),F(1,2),F(0))
    for a,b,expected in ((0,0,early),(24,24,early),(25,25,late),(49,49,late),
                         (0,49,((2,),0,F(-1,2))),(49,0,((1,2,3),0,0))):
        tick,actual,end = clocks(a,b)
        assert hand(tick,end)==early
        result = hand(actual,end)
        assert result==expected
        print(a,b,result)
    print('PASS clock substitution, exact boundaries, unequal sampling and independent counts')


if __name__=='__main__':
    assert __debug__
    check()
