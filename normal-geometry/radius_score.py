"""Forecast-specific bounds for worst-case mismatched observation counts."""
from fractions import Fraction as Q
import numpy as np
from radius import cover,packing
from radius_audit import verify
from cadence_changes import changes,direct
from trace_capacity_score import isolate,partition
from trace_capacity_audit import packed


def bounds(rows,limit):
    assert all(rows)
    stats = []
    lower = 0
    upper = None
    for r in (0,1,2):
        blocks,selected = cover(rows,r),packing(rows,r)
        verify(rows,r,blocks,selected)
        stats.append((r,len(selected),len(blocks)))
        if len(selected)>limit:
            lower = r+1
        if len(blocks)<=limit and upper is None:
            upper = r
    assert upper is None or lower<=upper
    return stats,lower,upper


def collect():
    limit,roots = isolate(Q(1,10**11))
    groups = partition(limit,roots,range(0,7201,10))
    reps = np.array([float((l+r)/2) for l,r in zip(
        [0]+[g[1] for g in groups],[g[0] for g in groups]+[limit[0]],strict=True)])
    assert np.all(np.diff(reps)>0)
    data = changes(packed(np.array([0.]))[0],groups)
    assert data==direct(reps,packed)
    results = {}
    for name,events,total in zip(('Raw','Grouped'),data,(95333,86748),strict=True):
        rows = [row for row in events if row]
        assert len(rows)+1==total
        extras = sum(len(row)>1 for row in rows)
        stats,lo,hi = bounds(rows,45247)
        assert stats[0]==(0,total,total)
        if not extras:
            assert hi is not None
        results[name] = total,extras,stats,lo,hi
    return results


def report(results):
    print('# How many sampled timestamps must change?\n')
    print('The [protocol](RadiusPlan.md) allows 45,247 forecast records and counts a timestamp once '
          'if either input differs. The packing bounds every decoder from below. The cover uses '
          'reachable sequences and supplies an upper bound on the number of records needed.\n')
    print('| Trace | Sequences | Multi-time boundaries | Radius | Packing | Reachable cover |')
    print('|---|---:|---:|---:|---:|---:|---:|')
    for name,(total,extra,stats,_,_) in results.items():
        for r,low,high in stats:
            print(f'| {name} | {total:,} | {extra:,} | {r} | {low:,} | {high:,} |')
    for name,(_,_,_,lo,hi) in results.items():
        print()
        if hi==lo:
            print(f'{name} sequences have optimal worst-case radius {lo}.')
        else:
            print(f'{name} sequences have optimal radius at least {lo}.')
        if hi is None:
            print('No tested reachable cover fits.')
        else:
            print(f'The first reachable cover that fits has radius {hi}.')
    print('\nThis is a count over 721 sampled times with known future cooling. It does not bound '
          'the size or visibility of a mismatch, account for codebook storage, or handle a new forecast. '
          'Run `python normal-geometry/radius_score.py`.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    report(collect())
