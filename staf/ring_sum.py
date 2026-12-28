"""An exact robust comparison for the weighted absolute sum."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import runpy
from ring_decode import make,quant,category
from ring_weight import CHECKS,probes,merged


def distance(x,y,v,w):
    return sum((w.numerator if j in v else w.denominator)*abs(a-b)
               for j,(a,b) in enumerate(zip(x,y,strict=True)))


def score(x,own,opp,v,w):
    return min(distance(x,y,v,w) for y in opp)-min(distance(x,y,v,w) for y in own)


def profiles(box,own,opp,v,intervals=None):
    lines = []
    for y in opp:
        x = tuple(min(b,max(a,t)) for (a,b),t in zip(box,y,strict=True))
        if intervals is not None:
            for c,(l,u) in zip(x,intervals,strict=True):
                value = max(l,F(2*c-1,510))
                assert l<=value<=u and quant(value)==c
        slopes = []
        for z in own:
            parts = [0,0]
            for i,(a,b) in enumerate(box):
                diff = abs(x[i]-y[i])-abs(x[i]-z[i])
                assert diff==min(abs(c-y[i])-abs(c-z[i]) for c in range(a,b+1))
                parts[int(i in v)] += diff
            slopes.append(tuple(parts))
        lines.append(slopes)
    for w in CHECKS:
        candidates = [tuple(min(b,max(a,t)) for (a,b),t in zip(box,y)) for y in opp]
        assert value_at(lines,w)==min(score(x,own,opp,v,w) for x in candidates)
    return lines


def value_at(lines,w):
    return min(max(a*w.denominator+b*w.numerator for a,b in group) for group in lines)


def intervals(lines,strict):
    # Opponent wins (or ties) when all its linear inequalities hold.
    for group in lines:
        low,high = F(0),F(1)
        for a,b in group:
            if b<0:
                low = max(low,F(-a,b))
            elif b>0:
                high = min(high,F(-a,b))
            elif a>0 or (a==0 and strict):
                break
        else:
            if low>high:
                continue
            def allowed(x):
                return not strict or all(a+b*x<0 for a,b in group)
            yield low,high,allowed(low),allowed(high)


def inside(w,ranges):
    return any((l<w or (l==w and a)) and (w<h or (w==h and b)) for l,h,a,b in ranges)


def controls():
    small = ((0,1),(1,3))
    pts = list(product(range(4),repeat=2))
    allowed = list(product(range(2),range(1,4)))
    for i,j in product(range(len(pts)),repeat=2):
        own = [pts[i],pts[(i+1)%16]]
        opp = [pts[j],pts[j],pts[(j+4)%16]]
        data = profiles(small,own,opp,{1})
        for w in (*CHECKS,F(1,2),F(3,4)):
            truth = min(score(x,own,opp,{1},w) for x in allowed)
            assert truth==value_at(data,w)
            assert (truth<0)==inside(w,intervals(data,True))
            assert (truth<=0)==inside(w,intervals(data,False))


def analyze(lines,ticks):
    neg = list(intervals(lines,True))
    nonpos = list(intervals(lines,False))
    result = []
    for w in ticks:
        s = value_at(lines,w)
        assert (s<0)==inside(w,neg) and (s<=0)==inside(w,nonpos)
        result.append(category(s))
    return result


def main():
    from ring_phase import build
    study = runpy.run_path(str(Path(__file__).resolve().parents[1]/'acquisition/study.py'))
    model = study['load_model']()
    rime = study['observations']()[:,0,:]
    groups = {a+b:[] for a,b in product('RN',repeat=2)}
    cuts = set(CHECKS)
    v = set(range(4,80,5))
    for i in range(16):
        panel = build(study,model,rime,i)
        data = {(h,s,m):make(panel[h,2*s+m]) for h,s,m in product(range(2),range(3),range(2))}
        for (h,s,m),(center,box,allowed) in data.items():
            for bank in range(2):
                name = 'RN'[m]+'RN'[bank]
                own,opp = [[data[t,j,bank][0] for j in range(3)] for t in (h,1-h)]
                lines = profiles(box,own,opp,v,allowed)
                for group in lines:
                    cuts.update(F(-a,b) for a,b in group if b and 0<=F(-a,b)<=1)
                groups[name].append((lines,[category(score(center,own,opp,v,w)) for w in CHECKS]))
    ticks = list(probes(cuts))
    totals = []
    print('group weight worst_C_T_W nominal_C_T_W')
    for name,rows in groups.items():
        assert len(rows)==96
        cats = [analyze(lines,ticks) for lines,_ in rows]
        totals.extend(cats)
        for j,w in enumerate(CHECKS):
            freq = [row[ticks.index(w)] for row in cats]
            nominal = [r[j] for _,r in rows]
            print(name,w,*[freq.count(k) for k in range(3)],*[nominal.count(k) for k in range(3)])
    results = [tuple(row.count(k) for k in range(3)) for row in zip(*totals)]
    print('all interval correct tie wrong')
    for item in merged(results,cuts):
        print('all',*item)
    peak = max((c for c,t,e in results if not e),default=None)
    print('best without errors',peak)
    flags = [(e==0 and c==peak,) for c,t,e in results]
    for interval,ok in merged(flags,cuts):
        if ok:
            print('best interval',interval)
    print('improves without errors',any(c>results[0][0] and not e for c,t,e in results))


if __name__=='__main__':
    controls()
    main()
