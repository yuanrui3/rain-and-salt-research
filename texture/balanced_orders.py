"""Exact dependence bounds at fixed tile and weather marginals."""
from fractions import Fraction as Q
from pathlib import Path
from check_alignment import verify, ORIGINS, PHASES, EPS

HALF = Q(1,2)


def envelope(pairs):
    if len(pairs)!=8:
        raise ValueError("expected eight tiles")
    a = sum(r+c for r,c in pairs)/16
    slopes = [r-c for r,c in pairs]
    order = sorted(range(8),key=slopes.__getitem__)
    high = tuple(sorted(order[4:]))
    h = sum(v if i in high else -v for i,v in enumerate(slopes))/8
    limit = None
    if a >= -EPS:
        limit = Q(0)
    elif a+HALF*h >= -EPS:
        limit = (-EPS-a)/h
    return a,h,limit,high


def load():
    text = Path(__file__).with_name("aligned.txt").read_text()
    verify(text)
    rows = {}
    for line in text.splitlines()[1:]:
        f = line.split()
        if f[0]=="all":
            break
        if f[2]=="mean":
            continue
        rows[tuple(map(int,f[:3]))] = tuple(map(Q,f[5:7]))
    return {o:[rows[(*o,t)] for t in PHASES] for o in ORIGINS}


if __name__=="__main__":
    for origin,pairs in load().items():
        a,h,b,high = envelope(pairs)
        print(origin, float(a*10**6), float(h*10**6), b, tuple(PHASES[i] for i in high))
