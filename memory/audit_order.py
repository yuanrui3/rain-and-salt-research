"""Reuse fitted endpoints, independently reconstruct joint scores and decisions."""
from math import tanh, fsum, sqrt, floor
from pathlib import Path
import sys
from chord_score import coefficients

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'forecast'))
import study


def response(pair,sites):
    u,v = map(float,pair)
    def rough(x,h,b):
        return .09+x*(b+.1088*tanh(h+1.8*x))
    return [v-u]+[(rough(v,h,b)-rough(u,h,b))/8 for h,b in sites]


def distance(a,b):
    return sqrt(fsum((x-y)**2 for x,y in zip(a,b,strict=True)))


def mean(xs):
    return fsum(xs)/len(xs)


def rows(name):
    return [s.split() for s in (ROOT/'memory'/name).read_text().splitlines()[1:]]


def audit():
    sites = [list(zip(*coefficients(uv,100+j))) for j,uv in
             enumerate(study.base.trial.pairs.coordinates())]
    targets = study.base.inputs()
    for step,record in zip((2,10),rows('order.txt'),strict=True):
        assert int(record[0])==step
        w,z = study.inputs(step)
        y = targets[step]
        fits = [study.forecast(w,z,y,m,8)[0] for m in ('uniform','ordered')]
        intervals = {int(r[1]):list(map(float,r[2:5])) for r in rows('radius.txt')
                     if int(r[0])==step}
        losses = [[],[]]
        buckets = [[],[]]
        lower,upper = [],[]
        counts = [0,0,0]
        for i in range(512):
            same = len({min(255,floor(x*256)) for x in z[i]})==1
            assert same==(i in intervals)
            buckets[int(same)].append(i)
            a,b = [response(p,sites[i%4]) for p in y[i]]
            for values,pred in zip(losses,fits):
                x,t = [response(p,sites[i%4]) for p in pred[i]]
                values.append(max(distance(a,x),distance(b,t)))
            if same:
                base,l,h = intervals[i]
                assert abs(distance(a,b)/2-base)<1e-12
                lower.append(base+l)
                upper.append(base+h)
                o = losses[1][-1]
                counts[0 if o<base+l-1e-10 else 1 if o>base+h+1e-10 else 2]+=1
        def group(ids):
            return [mean([v[i] for i in ids]) for v in losses]
        values = group(buckets[1])+[mean(lower),mean(upper)]+group(buckets[0])+group(range(512))
        assert all(abs(x-float(s))<5.01e-10 for x,s in zip(values,record[1:9],strict=True))
        assert counts==list(map(int,record[9:12]))
        assert values[1]>values[3]+1e-10 and record[-1]=='worse'


if __name__=='__main__':
    audit()
    print('PASS scalar material replay, group means and oracle decisions')
