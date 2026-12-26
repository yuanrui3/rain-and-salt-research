"""Compare state and edge separation horizons for exact table differences."""
from functools import lru_cache
from pathlib import Path
from statistics import median
import sys
from action_distance import witness
from action_probe import first_full
from horizon import refine
from horizon_distance import full_horizon
from shaded_window import differences
from shaded_score import quantize


@lru_cache(None)
def horizons(table):
    n = len(table)-1
    if n<1 or len(set(table))==1:
        raise ValueError('Expected a nonconstant table')
    s = first_full(table)
    pair,word = witness(table)
    assert len(word)==s
    def replay(i):
        for d in word:
            assert d in (-1,1)
            i = max(0,min(n,i+d))
        return table[min(i+1,n)]-table[i]
    assert replay(pair[0])!=replay(pair[1])
    e = full_horizon(table)
    labels = differences(table)
    for h in range(n):
        if len(set(labels))==n and 0 not in labels:
            break
        labels = refine(labels)
    else:
        raise AssertionError('Edge partition incomplete')
    assert e==h and 0<=s<n
    return e,s


def span(seq):
    return f'{min(seq)} / {median(seq):.1f} / {max(seq)}'


def summarize(rows):
    assert len(rows)==16
    e,s = zip(*rows)
    change = [b-a for a,b in rows]
    return (sum(x<0 for x in change),change.count(0),sum(x>0 for x in change),
            span(e),span(s),span(change))


def collect():
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scope'))
    from material_bound import decode
    old = Path(__file__).with_name('HorizonResults.md').read_text().splitlines()
    data = {}
    for mode in ('neural','analytic','base'):
        raw = decode(mode)
        assert len(raw)==16 and all(len(row)==256 for row in raw)
        for bits in (8,12):
            rows = [horizons(tuple(quantize(x,bits)[0] for x in row)) for row in raw]
            previous = [line for line in old if line.startswith(f'| {mode} | {bits} |')]
            assert len(previous)==1 and previous[0].split('|')[-2].strip()==summarize(rows)[3]
            data[mode,bits] = rows
    return data


def report(data):
    print('# Shared steps needed to separate update maps\n')
    print('The [protocol](ActionProbePlan.md) compares the shared-only horizon E '
          '(all constant maps count as one) with S (all maps distinct after allowing '
          'a final action on one branch). The action is outside the shared step count. '
          'Triples give minimum, median and maximum over 16 sites.\n')
    print('| Decoder | Bits | S earlier | Equal | S later | E | S | Paired S − E |')
    print('|---|---:|---:|---:|---:|---|---|---|')
    for (mode,bits),rows in data.items():
        print('| '+' | '.join(map(str,(mode,bits,*summarize(rows))))+' |')
    k = summarize(data['neural',8])[1]
    outcome = 'met' if k>=9 else 'missed'
    print(f'\nUsing E to predict S {outcome} the eight-bit neural criterion '
          f'({k} exact matches out of 16). These worst-case steps have no time units.\n')
    print('| Decoder | Bits | Site | E | S | S − E |')
    print('|---|---:|---:|---:|---:|---:|')
    for (mode,bits),rows in data.items():
        for i,(e,s) in enumerate(rows):
            print(f'| {mode} | {bits} | {i} | {e} | {s} | {s-e} |')
    print('\nRun `python contact/action_probe_score.py` from the repository root.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    report(collect())
