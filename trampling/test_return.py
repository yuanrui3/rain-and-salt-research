"""Exact replay of a hidden contrast under later local recovery."""
from fractions import Fraction as F
from itertools import product

from patch import HISTORIES, channels

HALF, ONE, ZERO = F(1,2), F(1), F(0)
A = HALF, ONE, ZERO, ZERO
B = ONE, HALF, ZERO, ZERO
PASS = HALF, HALF, HALF, HALF
CLEAR = ZERO, ZERO, ZERO, ZERO
ID = ONE, ONE, ZERO, ZERO


def compose(first, second):
    a,b,c,d = first
    x,y,z,w = second
    return x*a, y*b, x*c+z, y*d+w


def update(pair, event):
    x,y = pair
    a,b,c,d = event
    return a*x+c, b*y+d


def encode(pair):
    x,y = pair
    return (8*x+y)/9, x-y


def propagate(summary, event):
    mean, contrast = summary
    a,b,c,d = event
    return (((8*a+b)*mean+8*(a-b)*contrast/9+8*c+d)/9,
            (a-b)*mean+(a+8*b)*contrast/9+c-d)


def run():
    start = []
    for key in ('batch','spaced'):
        pair = channels(HISTORIES[key])
        start.append(tuple(signal*F(31,32) for signal,_ in pair))
    assert start == [(F(31,32), F(31,64)), (F(59,64), F(55,64))]
    def assess(event):
        return tuple(encode(update(p,event))[0] for p in start)
    assert assess(ID) == (F(527,576),)*2
    assert assess(A) == (F(31,64), F(97,192))
    assert assess(compose(A,B)) == (F(527,1152),)*2
    assert assess(B)[1]-assess(B)[0] == -F(1,48)
    assert assess(compose(A,PASS))[1]-assess(compose(A,PASS))[0] == F(1,96)
    midpoint = sum(assess(A))/2
    assert all(abs(x-midpoint) == F(1,96) for x in assess(A))

    for events in product((A,B,ID,PASS,CLEAR), repeat=4):
        current = start[:]
        saved = list(map(encode,start))
        combined = ID
        for event in events:
            combined = compose(combined,event)
            current = [update(site,event) for site in current]
            assert current == [update(site,combined) for site in start]
            saved = [propagate(pair,event) for pair in saved]
            assert saved == list(map(encode,current))
            assert saved[1][0]-saved[0][0] == (combined[1]-combined[0])/24
            assert (current[0] == current[1]) == (combined[:2] == (0,0))
    print('625 follow-up sequences checked at every prefix')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run()
