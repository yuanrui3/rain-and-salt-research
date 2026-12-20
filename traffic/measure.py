"""Worst incompatible pair or chord for a recorded surface-volume history."""
import csv
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent


def interval(s, rounding):
    # The table is in cubic metres. One thousandth is a litre.
    assert re.fullmatch(r'[0-9]+\.[0-9]{2,3}',s)
    scale = 10**len(s.split('.')[1])
    half = F(500,scale) if rounding else F()
    value = F(s)*1000
    return value-half,value+half


def read():
    with (HERE/'volumes.csv').open(newline='',encoding='utf8') as f:
        rows = list(csv.reader(f))
    assert len(rows)==4 and rows[0][0]=='plot'
    passes = list(map(int,rows[0][1:]))
    assert passes==[0,1,5,10,15,20,25,30,35,40]
    assert [r[0] for r in rows[1:]]==['HSM','LKT','UAT']
    for name,*volumes in rows[1:]:
        assert len(volumes)==len(passes)
        series = dict(zip(passes,volumes))
        assert [p for p,v in series.items() if v=='-']==([35] if name=='HSM' else [])
        yield name,{p:v for p,v in series.items() if v!='-'}


def discrepancy(data,convex):
    """Return minimal additional half width and first maximizing witness."""
    t = sorted(data)
    candidates = []
    for j,i in combinations(t,2):
        candidates.append(((data[i][0]-data[j][1])/2,(j,i)))
    if convex:
        for j,i,k in combinations(t,3):
            chord = ((k-i)*data[j][1]+(i-j)*data[k][1])/(k-j)
            candidates.append(((data[i][0]-chord)/2,(j,i,k)))
    delta,witness = max(candidates,key=lambda item:item[0])
    return (delta,witness) if delta>0 else (F(),())


def analyze(series):
    for rounded in (False,True):
        data = {p:interval(v,rounded) for p,v in series.items()}
        for grid,test in [('all',lambda p:True),('ten',lambda p:p%10==0),('odd',lambda p:p%2)]:
            a = {p:v for p,v in data.items() if test(p)}
            for convex in (False,True):
                d,w = discrepancy(a,convex)
                shifted = {p:(lo+123,hi+123) for p,(lo,hi) in a.items()}
                assert discrepancy(shifted,convex)==(d,w)
                yield ('rounded' if rounded else 'printed',grid,
                       'convex' if convex else 'monotone'),(len(a),d,w)


def main():
    print('plot precision grid shape n delta_L witness_passes')
    for name,series in read():
        results = dict(analyze(series))
        assert len(results)==12
        for (mode,grid,shape),(n,d,w) in results.items():
            assert d>=results['rounded',grid,shape][1]
            assert d>=results[mode,grid,'monotone'][1]
            assert d<=results[mode,'all',shape][1]
            print(name,mode,grid,shape,n,d,','.join(map(str,w)) or '-')
        for mode in ('printed','rounded'):
            for shape in ('monotone','convex'):
                diff = results[mode,'all',shape][1]-results[mode,'ten',shape][1]
                print('hidden',name,mode,shape,diff)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    main()
