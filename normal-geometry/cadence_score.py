"""Minimum record counts over known observation schedules."""
from fractions import Fraction as Q
import numpy as np
from cadence import counts,schedules,summary,union_counts
from cadence_changes import changes,direct
from trace_capacity_score import isolate,partition
from trace_capacity_audit import packed

STRIDES = (1,2,3,6,12,30,60,120,360,720)


def compare(primary,reference,last,strides,limit):
    assert primary==reference
    first = {}
    out = {}
    for m in strides:
        values = counts(primary,last,m)
        other = union_counts(reference,last,m)
        assert values==other
        for p,indices in enumerate(schedules(last,m)):
            assert indices=={i for i in range(last+1) if i in (0,last) or i%m==p}
        for prior,v in first.items():
            if m%prior==0:
                assert values[0]<=v
        first[m] = values[0]
        out[m] = summary(values,limit)
        assert out[m]==(min(other),other.index(min(other)),max(other),other.index(max(other)),
                        m-sum(v>limit for v in other))
    return out


def collect():
    limit,roots = isolate(Q(1,10**11))
    groups = partition(limit,roots,range(0,7201,10))
    initial = packed(np.array([0.]))[0]
    main = changes(initial,groups)
    reps = np.array([float((l+r)/2) for l,r in zip(
        [0]+[g[1] for g in groups],[g[0] for g in groups]+[limit[0]],strict=True)])
    assert np.all(np.diff(reps)>0)
    audit = direct(reps,packed)
    results = {}
    for name,a,b,expected in zip(('Raw','Canonical'),main,audit,(95333,86748),strict=True):
        rows = compare(a,b,720,STRIDES,45247)
        assert rows[1]==(expected,0,expected,0,0)
        results[name] = rows
    return results


def report(results):
    print('# Exact records when only selected observations must survive\n')
    print('The [protocol](CadencePlan.md) retains both endpoints and one phase of each stride. '
          'Phase is a zero-based offset in ten-second units. The decoder knows the phase. '
          'The last column counts how many phases individually fit 45,247 liquid records.\n')
    print('| Trace | Seconds | Phases | Min | First min phase | Max | First max phase | Fit |')
    print('|---|---:|---:|---:|---:|---:|---:|---:|')
    for name,rows in results.items():
        for m,(lo,p,hi,q,n) in rows.items():
            print(f'| {name} | {10*m} | {m} | {lo:,} | {p} | {hi:,} | {q} | {n} |')
    print()
    for name in ('Canonical','Raw'):
        rows = results[name]
        first = next((m for m in STRIDES if rows[m][-1]==m),None)
        if first is None:
            print(f'{name} sequences did not fit for all phases at any tested stride.')
        else:
            print(f'{name} sequences first fit for every phase separately at {10*first} seconds.')
    print('\nIf phase is chosen after saving, the union recovers the full schedule. '
          'One record that must answer every phase still requires 95,333 raw or 86,748 canonical choices. '
          'The continuous dynamics are unchanged. This does not test interpolation, visibility or frame rate. '
          'Run `python normal-geometry/cadence_score.py`.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    report(collect())
