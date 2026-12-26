"""Compare fixed and minimum partitions. No simulation runs on import."""
from choices import minimum,violations,events
from audit_choices import verify,recount,regroup,translated
from typing import NamedTuple

MODES = ('original','separate','paired')


class Summary(NamedTuple):
    label: str
    records: object
    size: object
    conflict: object
    baseline: tuple


def compare(branches,points,m,s):
    source,other = [],[]
    for branch,(cuts,steps,_,histories) in sorted(branches.items()):
        source.extend((int(l*m),branch,k)
                      for (l,h),step in zip(cuts,steps,strict=True) for k,x,y in step)
        other.extend(translated(branch,cuts,steps,histories,m,s))
    summaries = []
    overlay = tuple(sorted(set(points)|{q-s for q in points if q>s}))
    for mode in MODES:
        rows = events(source,m,s,mode)
        alternate = regroup(other,mode)
        assert rows==alternate
        plan = minimum(rows)
        if mode=='original':
            assert plan.obstruction is None and plan.points==points
        size = verify(alternate,plan,m)
        stats = violations(rows,points)
        assert stats==recount(alternate,points)
        if size is None:
            assert mode=='paired'
            records = None
        else:
            records = 1+len(plan.points)
            assert size==4*(records-1)
            assert violations(rows,plan.points)[1]==0
            assert recount(alternate,plan.points)[1]==0
            if summaries:
                assert records>=summaries[-1].records
            if mode=='separate':
                assert recount(alternate,overlay)[1]==0
                assert records<=1+len(overlay)<=2*len(points)+1
        summaries.append(Summary(mode,records,size,plan.obstruction,stats))
        del rows,alternate
    return summaries,len(overlay)+1


def describe(summaries,bound,capacity):
    out = ['# Saving before an optional heat pulse','',
           'The [protocol](Plan.md) compares the original save with a pulse added immediately after loading. Counts describe changes of canonical symbols. No shading errors were evaluated.','',
           '| Criterion | Minimum records | Shared bytes | Fits | Largest count on original | Violating combinations on original |',
           '| --- | --- | --- | --- | --- | --- |']
    explain = []
    for name,n,size,bad,(worst,count,first) in summaries:
        if bad is None:
            result = 'yes' if n<=capacity else 'no'
            fields = f'{n:,} | {size:,} | {result}'
        else:
            fields = 'infeasible | — | no'
            explain.append(f'The {name} condition fails at grid cell {bad[0]} for key {bad[1]}. Two distinct changes cannot be separated there.')
        out.append(f'| {name} | {fields} | {worst} | {count:,} |')
        if first is not None:
            i,key,x,y = first
            explain.append(f'First {name} violation on the original grid in record {i}, key {key}, cells {x} and {y}.')
    out.extend(['',f'Superimposing the original boundaries and their positive shifted copies yields {bound:,} records for the separate condition. The liquid capacity is {capacity:,} records with two bytes per cell.','',
                'Records and cells start at zero. Keys give the magnitude of the negative temperature in °C and the ten-second observation index. Separate keys add 0 for no pulse or 1 for a pulse.'])
    for line in explain:
        out.extend(['',line])
    out.extend(['','Paired success would suffice for the [majority argument](README.md) for a fixed readout of the two symbols. Failure need not imply a change in that readout. The test covers one constructed intervention and the sampled times only.'])
    return '\n'.join(out)
