"""Measure when bounded continuation reaches the full storage cost."""
from functools import lru_cache
from itertools import accumulate
from pathlib import Path
from statistics import median
import sys
from horizon import refine
from horizon_distance import full_horizon
from shaded_window import differences, word_count, prefix_count
from shaded_score import measure, quantize


def partition(labels):
    groups = {}
    for edge,label in enumerate((*labels,0)):
        groups.setdefault(label,set()).add(edge)
    return frozenset(map(frozenset,groups.values()))


def split(groups,n):
    # State n denotes a collapsed edge. Split each old group by the two
    # successor groups. Edges hit a boundary before they can return.
    owner = {edge:i for i,g in enumerate(groups) for edge in g}
    result = set()
    for g in groups:
        parts = {}
        for edge in g:
            left = edge-1 if 0<edge<n else n
            right = edge+1 if edge<n else n
            parts.setdefault((owner[left],owner[right]),set()).add(edge)
        result.update(map(frozenset,parts.values()))
    return frozenset(result)


@lru_cache(maxsize=128)
def profile(table):
    colors = differences(table)
    n = len(colors)
    if not any(colors):
        raise ValueError('Expected a nonconstant observation')
    full = 1+sum(k*k for k in range(1,n+1))
    groups = partition(colors)
    values = []
    histories = []
    for h in range(n):
        assert groups == partition(colors)
        levels = tuple(accumulate(colors,initial=0))
        histories.append(levels)
        count = prefix_count(levels)
        assert (values[-1] if values else 1) <= count <= full
        values.append(count)
        if len(groups)==n+1:
            assert count==full
            break
        groups = split(groups,n)
        colors = refine(colors)
    assert len(groups)==n+1 and values[-1]==full
    first = next(i for i,v in enumerate(values) if (v-1).bit_length()==(full-1).bit_length())
    last = values.index(full)
    assert last == full_horizon(table)
    for h in {first-1,first,first+1,last-1,last,last+1,0}:
        if 0<=h<len(histories):
            assert word_count(histories[h])==values[h]
    return tuple(values+[full]*(n-len(values)))


def milestones(row,bits):
    table = tuple(quantize(x,bits)[0] for x in row)
    series = profile(table)
    assert series[0] == measure(row,bits)[0]
    assert len(series)==255 and series[-1]==5559681
    return next(h for h,c in enumerate(series) if c>2**22),series.index(5559681)


def summarize(pairs):
    assert len(pairs)==16 and all(0<=a<=b<=254 for a,b in pairs)
    first,last = zip(*pairs)
    def triple(seq):
        return f'{min(seq)} / {median(seq):.1f} / {max(seq)}'
    early = sum(v<=1 for v in first)
    return early,f'{early} | {triple(first)} | {triple(last)}'


def report():
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scope'))
    from material_bound import decode
    print('# How many further steps require 23 bits?\n')
    print('The [protocol](HorizonPlan.md) considers every shared sequence of up to h unit steps. '
          'The two horizon columns give minimum / median / maximum over 16 sites. '
          'Horizon zero allows only the terminal query.\n')
    print('| Decoder | Output bits | 23 bits by h = 1 | First 23 bits | First 5,559,681 classes |')
    print('|---|---:|---:|---|---|')
    for mode in ('neural','analytic','base'):
        tables = decode(mode)
        for bits in (8,12):
            early,text = summarize([milestones(row,bits) for row in tables])
            if mode=='neural' and bits==8:
                primary = early
            print(f'| {mode} | {bits} | {text} |')
    decision = 'met' if primary>=9 else 'missed'
    print(f'\nThe eight-bit neural output {decision} the strict majority criterion ({primary} of 16).')
    print('\nA horizon counts unit changes in an invented model. It does not measure seconds, '
          'visual error or typical storage in a game.')
    print('\nRun `python contact/horizon_score.py` from the repository root.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    report()
