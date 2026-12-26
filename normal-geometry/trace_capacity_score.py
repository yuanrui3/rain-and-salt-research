"""Certified cuts in time to freezing, with independent packed-trace checks."""
from fractions import Fraction as Q
from trace_capacity import bits
from trace_enclosure import decay,smooth,invert
from trace_capacity_audit import audit

A,B = Q(5243,8500),Q(41652,104650)


def compare(u,channel,target):
    if channel=='limit':
        for degree in (20,36,60):
            lo,hi = decay(B*u/3600,degree)
            if hi<target:
                return 1
            if lo>target:
                return -1
    else:
        x = A*u/3600
        if channel==0:
            v = smooth(4*x/5)
            return (v>target)-(v<target)
        scale = Q(17,25)*smooth(5*x/8)
        if not scale:
            return -1
        for degree in (20,36,60):
            lo,hi = decay(Q(23,100)*u/3600,degree)
            if scale*(1-hi)>target:
                return 1
            if scale*(1-lo)<target:
                return -1
    raise ArithmeticError('Unresolved exponential comparison')


def isolate(eps):
    limit = invert(lambda u:compare(u,'limit',A/(A+B)),7200,eps)
    roots = []
    for c in (0,1):
        delays = []
        for j in range(255):
            threshold = Q(2*j+1,510)
            br = invert(lambda u:compare(u,c,threshold),7200,eps)
            if br is not None:
                assert j==len(delays)
                delays.append(br)
        roots.append(delays)
    return limit,roots


def partition(limit,roots,times):
    out = []
    for c,delays in enumerate(roots):
        for j,(lo,hi) in enumerate(delays):
            for k,t in enumerate(times):
                if t<lo or t-hi>=limit[1]:
                    continue
                left,right = t-hi,t-lo
                if left<0 or right>=limit[0]:
                    raise ArithmeticError('Ambiguous domain edge')
                out.append((left,right,k,c,j))
    out.sort()
    groups = []
    for l,r,k,c,j in out:
        if groups and groups[-1][1]>=l:
            a,b,items = groups[-1]
            if not a==b==l==r:
                raise ArithmeticError('Ambiguous cut order')
            items.append((k,c,j))
        else:
            groups.append((l,r,[(k,c,j)]))
    return groups


def collect():
    for places in (11,17,25):
        try:
            limit,roots = isolate(Q(1,10**places))
            groups = partition(limit,roots,range(0,7201,10))
            break
        except ArithmeticError:
            if places==25:
                raise
    spacing = min(y[0]-x[1] for x,y in zip(groups,groups[1:]))
    assert spacing>0
    counts = [sum(any(event[1]==c for event in g[2]) for g in groups) for c in (0,1)]
    audit(limit,groups,counts)
    return [len(r) for r in roots],counts+[len(groups)],spacing,places


def report(roots,counts,spacing,places):
    print('# Exact storage for two hours of sampled byte inputs\n')
    print('The [protocol](TraceCapacityPlan.md) fixes the continuous cooling law and 721 timestamps. '
          f'The reachable delays number {roots[0]} for coverage and {roots[1]} for frost. '
          f'Root brackets have width at most 10⁻{str(places).translate(str.maketrans("0123456789","⁰¹²³⁴⁵⁶⁷⁸⁹"))} seconds. '
          f'The smallest spacing between distinct joint cuts is at least {int(spacing*10**12)} picoseconds.\n')
    print('| Trace | Cuts | Liquid records | Spare minus needed | Liquid bits | Bits with frozen reservation |')
    print('|---|---:|---:|---:|---:|---:|')
    for name,c in zip(('Coverage','Frost','Joint'),counts,strict=True):
        n = c+1
        print(f'| {name} | {c} | {n} | {45247-n:+d} | {bits(n)} | {bits(n+20289)} |')
    fits = 'fits' if counts[-1]+1<=45247 else 'does not fit'
    print(f'\nThe joint trace {fits} within the reserved liquid range. '
          'This count concerns exact decoder inputs across all initial heats. It does not count '
          'distinct rendered appearances or measure visible error. Run `python normal-geometry/trace_capacity_score.py`.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    report(*collect())
