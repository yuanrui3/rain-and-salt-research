"""Registered distances after canonicalizing the support and frost bytes."""
from fractions import Fraction as Q
import numpy as np
from effective_trace import symbol,walk
from effective_trace_audit import lookup,audit
from trace_capacity_score import isolate,partition
from trace_capacity_audit import packed
from state_replay import support
from state_replay_score import material


def check_table(table):
    forward,backward = {},{}
    for w,code in enumerate(table):
        key = symbol(*divmod(w,256))
        assert forward.setdefault(key,code)==code
        assert backward.setdefault(code,key)==key


def separate(n,r,ids):
    values = []
    for k,i in enumerate(ids[1:],1):
        earlier = ids[:k]
        chord = np.linalg.norm(n[earlier]-n[i],axis=-1)
        rough = abs(r[earlier]-r[i])
        values.extend(np.maximum(chord,rough).max(axis=1))
    d = np.asarray(values)
    assert len(d)==len(ids)*(len(ids)-1)//2
    if np.any(abs(d-1e-10)<=1e-12):
        raise ValueError('Unresolved pair near threshold')
    return d


def fields(reached):
    pairs = sorted(reached)
    f = np.array([b/255. for _,b in pairs])
    g = np.array([support(j) for j,_ in pairs])
    first = {}
    rep = [first.setdefault(symbol(*p),i) for i,p in enumerate(pairs)]
    ids = list(first.values())
    results = []
    for path in ('First','Second'):
        n,r = material(f,g,path)
        assert n.shape==(len(f),16,3) and r.shape==(len(f),16)
        np.testing.assert_allclose(np.linalg.norm(n,axis=-1),1,atol=1e-12,rtol=0)
        for x in (n,r):
            np.testing.assert_allclose(x,x[rep],atol=1e-12,rtol=0)
        results.append(separate(n,r,ids))
    np.testing.assert_array_equal(results[0]<=1e-10,results[1]<=1e-10)
    return len(ids),[(float(d.min()),int((d<=1e-10).sum())) for d in results]


def collect():
    table = lookup()
    check_table(table)
    limit,roots = isolate(Q(1,10**11))
    groups = partition(limit,roots,range(0,7201,10))
    assert len(groups)+1==95333
    initial = packed(np.array([0.]))[0]
    flags,reached,final = walk(initial,groups)
    audit(limit,groups,table,flags,reached,initial,final)
    count,results = fields(reached)
    return len(groups)+1,sum(flags)+1,len(reached),count,results


def report(raw,n,pairs,count,results):
    print('# Which sampled changes survive the material gate?\n')
    print('The [protocol](EffectiveTracePlan.md) uses two hours of known cooling and 721 observations. '
          f'The walk reached {pairs:,} byte pairs and {count:,} canonical symbols. '
          f'The gate removed {raw-n:,} boundaries from the [raw comparison](TraceCapacityResults.md).\n')
    print('| Sequence | Records | Minimum bits | 45,247 minus records | 65,536 minus records |')
    print('|---|---:|---:|---:|---:|')
    for name,size in [('Raw',raw),('Canonical',n)]:
        print(f'| {name} | {size:,} | {(size-1).bit_length()} | {45247-size:+,} | {65536-size:+,} |')
    fits = 'fit' if n<=45247 else 'do not fit'
    print(f'\nThe canonical sequences {fits} within the reserved liquid range. '
          f'We compared all {count*(count-1)//2:,} unordered pairs of representative fields.\n')
    print('| Evaluator | Smallest separation | Pairs at or below 10⁻¹⁰ |')
    print('|---|---:|---:|')
    for name,(d,k) in zip(('First','Second'),results,strict=True):
        print(f'| {name} | {d:.12e} | {k} |')
    if any(k for _,k in results):
        print('\nWe withhold the inference from symbols to numerical fields.')
    else:
        print('\nBoth evaluators distinguished every representative at the specified threshold.')
    print('This is a numerical comparison at 16 registered sites. It does not establish visibility '
          'or exact network injectivity. Run `python normal-geometry/effective_trace_score.py`.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    report(*collect())
