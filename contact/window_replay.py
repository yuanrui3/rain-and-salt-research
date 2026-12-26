"""Partition validated flag streams without dropping edge ticks."""
from functools import reduce
from window_summary import Window, pack

PERIODS = (1,8,9,10,16,17,33,50)


def direct(flags, floor):
    active = [t for t,c in enumerate(flags) if c == 'L']
    if not active:
        return None,None,0,0,None
    gaps = sum(b-a > 1 for a,b in zip(active,active[1:]))
    stop = len(flags)
    start = stop
    while start > floor and flags[start-1] == 'C':
        start -= 1
    return active[0],active[-1],len(active),gaps,start if start < stop else None


def replay(flags, floor):
    if type(floor) is not int or floor < 0:
        raise ValueError('Invalid cutoff')
    full = pack(0,flags)
    expected = direct(flags,floor)
    assert full.events(floor) == expected
    n = len(flags)
    checked = 0
    for k in PERIODS:
        for p in range(k):
            cuts = [0,*range(p or k,n,k),n]
            blocks = [pack(a,flags[a:b]) for a,b in zip(cuts,cuts[1:])]
            left = reduce(Window.append,blocks)
            while len(blocks)>1:
                blocks = [a.append(b) for a,b in zip(blocks[::2],blocks[1::2])] + (
                    blocks[-1:] if len(blocks)%2 else [])
            assert left == blocks[0] == full, (k,p)
            assert left.events(floor) == blocks[0].events(floor) == expected, (k,p)
            checked += 1
    return checked,expected
