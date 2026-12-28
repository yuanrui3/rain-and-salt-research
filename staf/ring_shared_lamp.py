"""Distinguish one vertical calibration per panel from one per collection."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from collections import defaultdict
import runpy
from ring_decode import make,margin,minimum,category

LO,HI = F(99,100),F(101,100)


def quant(x):
    assert 0<x<1
    return int(255*x+F(1,2))


def events(raw):
    out = defaultdict(list)
    out[LO],out[HI] = [],[]
    for j,x in enumerate(raw):
        for new in range(quant(x*LO)+1,quant(x*HI)+1):
            time = F(2*new-1,510)/x
            assert LO<time<=HI
            out[time].append((j,new))
    return out


def direct(raw,t):
    result = []
    for x in raw:
        a = x.numerator*t.numerator
        d = x.denominator*t.denominator
        result.append((510*a+d)//(2*d))
    return result


def sweep(raw):
    codes = [quant(x*LO) for x in raw]
    prior = LO
    for t,edits in sorted(events(raw).items()):
        assert codes==direct(raw,(prior+t)/2)
        for j,c in edits:
            assert codes[j]+1==c
            codes[j] = c
        assert codes==direct(raw,t)
        yield t,tuple(codes)
        prior = t


def controls():
    half = F(1,2)
    v = (half/LO,half/HI,half,half)
    rows = dict(sweep(v))
    assert rows[LO]==(128,125,126,126)
    assert rows[LO][0]==128 and rows[HI][1]==128
    assert rows[F(1)][2:]==(128,128)
    assert list(rows.values())[-2][1]==127
    assert len(events(v)[F(1)])==2


def trace(panel,h,s,m,bank):
    raw = tuple(map(F,panel[h,2*s+m,:,4].tolist()))
    center,box,_ = make(panel[h,2*s+m])
    own,other = [[make(panel[k,2*j+bank])[0] for j in range(3)] for k in (h,1-h)]
    fixed = tuple(bounds if j%5==4 else (v,v) for j,(bounds,v) in enumerate(zip(box,center)))
    independent = minimum(fixed,own,other)[0]
    # Cache the four fixed lamp contributions to each maximum distance.
    side = [max(abs(u-v) for i,(u,v) in enumerate(zip(center,row)) if i%5!=4)
            for row in own+other]
    def slow(t):
        mixed = list(center)
        mixed[4::5] = direct(raw,t)
        return margin(mixed,own,other)
    results = {}
    for t,codes in sweep(raw):
        scores = [max(d,max(abs(x-y) for x,y in zip(codes,row[4::5])))
                  for d,row in zip(side,own+other)]
        value = min(scores[3:])-min(scores[:3])
        assert value==slow(t) and value>=independent
        results[t] = value
    assert slow(F(1))>0
    return results,independent,slow


def aggregate(panels):
    delta = defaultdict(int)
    for results,_,_ in panels:
        old = 0
        for t,v in results.items():
            new = int(v<0)
            delta[t] += new-old
            old = new
    best = count = 0
    first = LO
    for t,d in sorted(delta.items()):
        count += d
        assert 0<=count<=len(panels)
        if count>best:
            best,first = count,t
    def at(t):
        return sum(slow(t)<0 for _,_,slow in panels)
    assert at(first)==best and at(HI)==count
    return best,first,at(LO),at(F(1)),at(HI)


def main():
    from ring_phase import build
    here = Path(__file__).resolve().parent
    study = runpy.run_path(str(here.parent/'acquisition/study.py'))
    model = study['load_model']()
    rime = study['observations']()[:,0,:]
    data = [build(study,model,rime,i) for i in range(16)]
    rows = [line.split() for line in (here/'ring-box-decode.txt').read_text().splitlines()]
    print('actual bank correct tie wrong independent_wrong either_endpoint interior_only peak first low unit high')
    for m,b in product(range(2),repeat=2):
        labels = ['RN'[m],'RN'[b]]
        items = {(i,h,s):trace(data[i],h,s,m,b) for i,h,s in product(range(16),range(2),range(3))}
        panels = list(items.values())
        counts = [sum(category(min(r.values()))==j for r,_,_ in panels) for j in range(3)]
        expected, = [row[5:] for row in rows if row[:5]==['point','vertical','only']+labels]
        assert [sum(category(v)==j for _,v,_ in panels) for j in range(3)]==list(map(int,expected))
        interior = [key for key,(r,_,_) in items.items() if min(r.values())<0<=min(r[LO],r[HI])]
        peak = aggregate(panels)
        assert peak[0]<=counts[2] and sum(counts)==96
        print(*labels,*counts,expected[2],counts[2]-len(interior),len(interior),*peak)
        if interior:
            print('interior',*('/'.join(map(str,k)) for k in interior))
        for k,(r,_,_) in items.items():
            if min(r.values())<0:
                print('first',*k,min(t for t,v in r.items() if v<0))
                break
        for k,(r,_,_) in items.items():
            print('panel',*labels,*k,min(r.values()))


if __name__=='__main__':
    controls()
    main()
