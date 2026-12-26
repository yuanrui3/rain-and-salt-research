"""Compare one uniform heat reconstruction over the complete heat domain."""
from fractions import Fraction as Q
from decimal import Decimal as D,localcontext
from pathlib import Path
import sys
import numpy as np
from bounds import certify
from intervals import histogram
from sweep import encode,sweep,peaks
from replay_audit import audit
from mean_check import integrate
sys.path.append(str(Path(__file__).resolve().parents[1]/'normal-geometry'))
from trace_capacity_score import A,B,isolate,partition
from trace_capacity_audit import packed
from effective_trace import symbol
from effective_trace_audit import lookup
from state_replay_score import material
from state_replay import support

N = 45247


def partition_heat():
    times = range(0,7201,10)
    limit,roots = isolate(Q(1,10**25))
    groups = partition(limit,roots,times)
    assert len(groups)==95332
    spans,slots,error = certify(A,B,N,times,roots,groups,48,32)
    assert error*721<Q(1,10**13)
    cuts = [(l+r)/2 for l,r in spans]
    bounds = sorted(cuts+[Q(k,N) for k in range(N+1)])
    assert all(a<b for a,b in zip(bounds,bounds[1:]))
    # Independently map cut times in binary64 and merge the two sorted grids.
    t = np.array([float((x+y)/2) for x,y,_ in groups])
    a,b = float(A),float(B)
    independent = np.sort(np.r_[a/b*np.expm1(b*t/3600),np.arange(N+1)/N])
    np.testing.assert_allclose(independent,np.array(bounds,float),atol=2e-15,rtol=0)
    assert np.all(np.diff(independent)>0)
    return bounds,groups,slots,np.diff(independent)


def magnitudes(reached,rows):
    pairs = sorted(reached)
    f = np.array([k/255 for _,k in pairs])
    g = np.array([support(j) for j,_ in pairs])
    best = []
    for path in ('First','Second'):
        n,r = material(f,g,path)
        np.testing.assert_allclose(np.linalg.norm(n,axis=-1),1.,rtol=0,atol=1e-12)
        rep = {}
        ix = [rep.setdefault(symbol(*p),i) for i,p in enumerate(pairs)]
        for field in (n,r):
            np.testing.assert_allclose(field,field[ix],atol=1e-12,rtol=0)
        fields = dict(zip(pairs,zip(n,r,strict=True),strict=True))
        best.append(peaks((row[3] for row in rows),fields))
    for x,y in zip(*best,strict=True):
        assert abs(x[0]-y[0])<=1e-12
    return best[0]


def collect():
    edges,groups,slots,widths = partition_heat()
    rows = list(sweep(packed(np.array([0.]))[0],groups,slots,N,symbol))
    heats = [(a+b)/2 for a,b in zip(edges,edges[1:])]
    centers = [Q(2*encode(h,N)+1,2*N) for h in heats]
    assert all(i==encode(h,N) and set(g)<=raw for h,(i,_,raw,g) in zip(heats,rows,strict=True))
    reached = audit(heats,centers,rows,lookup())
    assert len(reached)==311
    outcomes = []
    for channel in (2,3):
        values = [len(row[channel]) for row in rows]
        hist = histogram(values,edges)
        mean = sum(k*v for k,v in hist.items())
        assert sum(hist.values())==1
        via = np.bincount(values,weights=widths)
        for i,x in enumerate(via):
            assert abs(x-float(hist.get(i,0)))<=1e-9
        assert abs(float(mean)-np.dot(via,np.arange(len(via))))<=1e-9
        outcomes.append((hist,mean,values.index(max(values))))
    independent = integrate(edges,groups,packed(np.array([0.]))[0],lookup(),N)
    assert independent==[item[1] for item in outcomes]
    return edges,rows,outcomes,magnitudes(reached,rows)


def report(edges,rows,results,highest):
    def number(q):
        return f'{D(q.numerator)/D(q.denominator):.12f}'
    def interval(i):
        a,b = edges[i:i+2]
        left = '[' if (a*N).denominator==1 else '('
        right = ']' if b==1 or (b*N).denominator!=1 else ')'
        return f'{left}{number(a)}, {number(b)}{right}'
    print('# One uniform heat save over the full initial domain\n')
    print(f'The [protocol](Plan.md) partitions initial heat into {len(rows):,} intervals. '
          'Lengths weight heat uniformly. Each mismatch counts one timestamp among 721.\n')
    print('| Mismatches | Raw length | Grouped length |')
    print('|---:|---:|---:|')
    for k in range(1+max(max(h) for h,_,_ in results)):
        print(f'| {k} | '+ ' | '.join(number(h.get(k,Q(0))) for h,_,_ in results)+' |')
    print('\n| Trace | Mean | Any change | Maximum | First heat interval |')
    print('|---|---:|---:|---:|---|')
    for name,(h,mean,i) in zip(('Raw','Grouped'),results,strict=True):
        print(f'| {name} | {number(mean)} | {number(1-h.get(0,Q(0)))} | {max(h)} | {interval(i)} |')
    worst = max(results[1][0])
    assert worst>=1
    decision = 'matches' if worst==1 else 'exceeds'
    print(f'\nThe grouped maximum {decision} the [forecast-specific optimum of one](../normal-geometry/RadiusResults.md).\n')
    print('| Channel | Largest error | First heat interval | Time (s) | Site (zero-based) |')
    print('|---|---:|---|---:|---:|')
    for name,(value,i,k,s) in zip(('Normal chord','Roughness'),highest,strict=True):
        print(f'| {name} | {value:.12f} | {interval(i)} | {10*k} | {s} |')
    print('\nBrackets show endpoint ownership before rounding. The experiment uses one synthetic '
          'forecast and measures numerical differences. It does not measure visibility or gameplay frequency. '
          'Run `python heat-replay/score_heat.py`.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    with localcontext() as ctx:
        ctx.prec = 60
        report(*collect())
