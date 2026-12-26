"""Exact archive sizes for shared and optional-action queries."""
from functools import lru_cache
from pathlib import Path
import sys
from action_count import count
from action_raw import raw_count
from horizon import counts
from shaded_score import quantize


@lru_cache(None)
def paired(table):
    n = len(table)-1
    ceiling = n+1+n*(n+1)*(2*n+1)//6
    shared = counts(table,(0,1))
    rows = []
    for h in (0,1):
        extra = count(table,h,check=True)
        assert extra==raw_count(table,h)
        assert 1<=shared[h]<=extra<=ceiling
        rows.append((shared[h],extra))
    assert all(a<=b for a,b in zip(*rows))
    return tuple(rows)


def width(value):
    if type(value) is not int or value<1:
        raise ValueError('Expected a positive integer')
    return (value-1).bit_length()


def summarize(rows):
    assert len(rows)==16
    return (sum(b>a for a,b in rows),sum(width(b)>width(a) for a,b in rows),
            sum(width(a)==23 for a,b in rows),sum(width(b)==23 for a,b in rows))


def collect():
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scope'))
    from material_bound import decode
    previous = Path(__file__).with_name('HorizonResults.md').read_text().splitlines()
    data = {}
    for mode in ('neural','analytic','base'):
        raw = decode(mode)
        assert len(raw)==16 and all(len(row)==256 for row in raw)
        for bits in (8,12):
            sites = [paired(tuple(quantize(x,bits)[0] for x in row)) for row in raw]
            for h in (0,1):
                data[mode,bits,h] = [site[h] for site in sites]
            prior = [r for r in previous if r.startswith(f'| {mode} | {bits} |')]
            assert len(prior)==1 and int(prior[0].split('|')[3])==summarize(data[mode,bits,1])[2]
    return data


def report(data):
    print('# Exact archive width with an optional final action\n')
    print('The [protocol](ActionCountPlan.md) compares shared updates alone (A) '
          'with the same updates plus an optional final action on one branch (B). '
          'The horizon h counts shared steps only. Each row summarizes 16 sites. '
          'Widths exclude the decoder and describe exact queries in a synthetic model.\n')
    print('| Decoder | Precision | h | More classes | More bits | A at 23 bits | B at 23 bits |')
    print('|---|---:|---:|---:|---:|---:|---:|')
    def line(values):
        print('| '+' | '.join(map(str,values))+' |')
    for key,rows in data.items():
        line((*key,*summarize(rows)))
    n = summarize(data['neural',8,0])[1]
    outcome = 'met' if n>=9 else 'missed'
    print(f'\nThe eight-bit neural comparison at h = 0 {outcome} the criterion '
          f'({n} of 16 sites required more bits).\n')
    print('| Decoder | Precision | h | Site | A classes | B classes | A bits | B bits |')
    print('|---|---:|---:|---:|---:|---:|---:|---:|')
    for key,rows in data.items():
        for i,(a,b) in enumerate(rows):
            line((*key,i,a,b,width(a),width(b)))
    print('\nRun `python contact/action_count_score.py` and `python contact/action_count_audit.py` from the repository root.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    report(collect())
