"""Invented controls for a single movable crest. No terrain or storm inputs."""
from fractions import Fraction as F
from itertools import product


def forward(levels,opening,closed,opened):
    m = F(0)
    for tick,z in enumerate(levels,1):
        crest = closed if opening and tick<4 else opened
        m = F(1) if z>=crest else m/2
    return m


def backward(levels,closed,opened):
    if max(levels[3:])>=opened:
        return F(0)
    def age(threshold):
        for i in range(2,-1,-1):
            if levels[i]>=threshold:
                return F(1,2**(len(levels)-1-i))
        return F(0)
    return age(opened)-age(closed)


def changed(events,c,o):
    return {j for j,z in enumerate(events) if forward(z,False,c,o)!=forward(z,True,c,o)}


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    # Always-open versus delayed opening. Two alternative pulses at tick 3.
    pulses = [(0,0,z,0,0,0) for z in (1,3)]
    valid = [changed(pulses,3+b,1+b) for b in (0,1)]
    assert valid==[{0},{1}]
    assert min(map(len,valid))==max(map(len,valid))==1
    assert not set.intersection(*valid) and set.union(*valid)=={0,1}
    assert changed(pulses,3,2)==set() and changed(pulses,4,1)=={0,1}
    assert changed(pulses,3,2) not in valid and changed(pulses,4,1) not in valid
    for h,offset,z in product((1,2,3),(-F(99,100),0,F(1,100),F(99,100)),range(5)):
        assert (z>=h+offset)==(z>=h+(offset>0))
    count = 0
    for c in range(1,5):
        for o in range(1,c+1):
            for levels in product(range(5),repeat=4):
                gap = forward(levels,False,c,o)-forward(levels,True,c,o)
                assert gap==backward(levels,c,o) and gap>=0
                count += 1
    print(count,'invented pulse comparisons and shared-offset controls passed')
