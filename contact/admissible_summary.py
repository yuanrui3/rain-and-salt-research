"""Summarize the fixed observations and list every maximizer and two-point set."""
from collections import defaultdict
from fractions import Fraction as Q
from pathlib import Path

MODES = ('levels','final','change','moved','located')
ERRORS = ('1','0','1/4','4')


def load():
    data = {}
    for line in Path(__file__).with_name('admissible.txt').read_text().splitlines():
        tag,e,x,m,s,r,p,c,t,u = line.split()
        key = e,m,int(x)
        assert tag == 'case' and key not in data
        spans = tuple(tuple(map(Q,piece.split(':'))) for piece in s.split(','))
        data[key] = spans,Q(r),Q(p),Q(c)
    assert set(data) == {(e,m,x) for e in ERRORS for m in MODES for x in range(-6,7)}
    return data


def summarize(data):
    # Each row counts observations. A singleton belongs to the connected count.
    counts = defaultdict(lambda: [0]*8)
    ratios = {'path':{},'consistent':{}}
    for (e,m,x),(s,r,p,c) in data.items():
        zero = s[0][0] == s[-1][1]
        pair = len(s)==2 and all(a==b for a,b in s)
        if zero:
            assert r == p == c == 0
        metrics = (len(s)==1,len(s)>1,zero,not zero,p-r>Q('1e-9'),c-p>Q('1e-9'),
                   pair,not zero and r<=Q('1e-10'))
        for group in [(e,m),('all','all')]:
            for i,flag in enumerate(metrics):
                counts[group][i] += flag
        if r > Q('1e-10'):
            ratios['path'][e,m,x] = p/r
            ratios['consistent'][e,m,x] = c/r
    return counts, ratios


def run():
    data = load()
    counts,ratios = summarize(data)
    print('group e mode connected disconnected zero positive path_increase consistency_increase two_points withheld_positive')
    for (e,m),values in counts.items():
        print('group',e,m,*values)
    for (e,m,x),(s,*_) in data.items():
        if len(s)==2 and all(a==b for a,b in s):
            print('points',e,m,x,s[0][0],s[1][0])
    for label,values in ratios.items():
        # Use 9 decimal places for reported ratios so roundoff does not split exact ties.
        peak = max(round(value,9) for value in values.values())
        for e,m,x in values:
            if round(values[e,m,x],9) == peak:
                print('peak',label,f'{float(peak):.9f}',e,m,x)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
